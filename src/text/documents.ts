/* Live documents (§9 feature 9 "Living documents": every journal page, terminal and letter is
   real HTML drawn inside the 3D world; text is selectable, read by screen readers, searchable
   with Ctrl+F in the open journal and translatable by Chrome).

   How a page is built:
     - An <article> holds the page as real text: one transparent span per word and per space,
       absolutely placed over the ink, inside <p> elements, so selection, Ctrl+F, copy and the
       accessibility tree all see ordinary prose. The text is never visible: it is sized to the
       Hershey word widths only so that selection highlights land on the handwriting.
     - The visible writing is an inline SVG of Hershey pen paths (§5 Lettering: no font files),
       one <path> per stroke, written on stroke by stroke by moving each path's dash offset.
     - The article lives in a canvas with content="drawable" (Chrome's HTML-in-Canvas). On every
       paint the canvas draws paper, then drawElementImage(article), which renders the SVG ink
       and the live selection highlight; the canvas is the texture on the 3D page.
     - Pointing at the 3D page is mapped from the hit's texture coordinate to the article and
       resolved with caretPositionFromPoint, so dragging across the page makes a real selection.
   When HTML-in-Canvas is missing (§17 risks), the ink is drawn straight into the canvas and the
   article stays in the page for find and screen readers, without the on-page highlight. */

import { BoxGeometry, CanvasTexture, Group, LinearFilter, Mesh, PlaneGeometry, Raycaster, SRGBColorSpace, Vector2, type Camera } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { documentMaterial } from '../render/ink/gbuffer';
import { ValueNoise1D, stream } from '../core/rng';
import { DOCUMENT_PAGE, NOTEBOOK, UI_INK } from '../core/tuning';
import { fillPaper, paperTile } from '../render/ink/paper';
import { drawInk, getFont, measureText, strokesLength, textStrokes, wrapText, type FontName, type Stroke } from './hershey-render';

export const DOCUMENTS_VERSION = 1;

interface DrawableContext extends CanvasRenderingContext2D {
  drawElementImage(el: Element, x: number, y: number, dw?: number, dh?: number): void;
}
interface PaintableCanvas extends HTMLCanvasElement {
  requestPaint(): void;
  onpaint: ((ev: Event) => void) | null;
}

/** HTML-in-Canvas: a 2D context that can draw a drawable child element. */
export function htmlInCanvasSupported(): boolean {
  return typeof CanvasRenderingContext2D !== 'undefined'
    && 'drawElementImage' in CanvasRenderingContext2D.prototype
    && 'requestPaint' in HTMLCanvasElement.prototype;
}

export interface DocumentSpec {
  id: string;
  /** Accessible name and the page heading. */
  heading: string;
  dateline?: string;
  paragraphs: string[];
  font: FontName;
}

interface InkPath {
  el: SVGPathElement;
  strokes: Stroke[];
  start: number;
  dur: number;
  shown: number;
}

const SVG_NS = 'http://www.w3.org/2000/svg';

export class LivePage {
  readonly host: HTMLCanvasElement;
  readonly article: HTMLElement;
  readonly texture: CanvasTexture;
  readonly mode: 'html-in-canvas' | 'canvas-fallback';
  /** Seconds of pen time to write the whole page. */
  readonly writeDuration: number;
  readonly widthCss: number;
  readonly heightCss: number;
  private readonly ctx: CanvasRenderingContext2D;
  private readonly svg: SVGSVGElement;
  private readonly paths: InkPath[] = [];
  private progressS = Infinity;
  private dirty = true;
  private paints = 0;
  private anchor: { node: Node; offset: number } | null = null;

  constructor(readonly spec: DocumentSpec, mount: HTMLElement = document.body) {
    const P = DOCUMENT_PAGE;
    this.widthCss = P.widthCss;
    this.heightCss = P.heightCss;
    this.mode = htmlInCanvasSupported() ? 'html-in-canvas' : 'canvas-fallback';

    this.host = document.createElement('canvas');
    this.host.width = Math.round(P.widthCss * P.pixelRatio);
    this.host.height = Math.round(P.heightCss * P.pixelRatio);
    this.host.className = 'live-document-host';
    this.host.setAttribute('aria-hidden', 'false');
    /* Invisible on screen (the 3D page shows it), above the game so caret lookups can reach it,
       and click-through except during those lookups. */
    this.host.style.cssText = `position:fixed;left:0;top:0;width:${P.widthCss}px;height:${P.heightCss}px;opacity:0;pointer-events:none;z-index:3`;
    if (this.mode === 'html-in-canvas') this.host.setAttribute('content', 'drawable');
    const ctx = this.host.getContext('2d');
    if (!ctx) throw new Error('LivePage: 2D canvas unavailable');
    this.ctx = ctx;

    this.article = document.createElement('article');
    this.article.id = `doc-${spec.id}`;
    this.article.lang = 'en';
    this.article.setAttribute('aria-label', spec.heading);
    this.article.setAttribute('drawable', '');
    this.article.style.cssText = `position:relative;width:${P.widthCss}px;height:${P.heightCss}px;margin:0;color:transparent;`
      + `font-family:serif;user-select:text;-webkit-user-select:text;caret-color:transparent;`;
    const style = document.createElement('style');
    style.textContent = `#doc-${spec.id} ::selection{background:${P.selection};color:transparent}`
      + `#doc-${spec.id} p,#doc-${spec.id} h1{margin:0;font:inherit}`
      + `#doc-${spec.id} span.l{position:absolute;white-space:pre;}`;
    this.article.appendChild(style);

    this.svg = document.createElementNS(SVG_NS, 'svg');
    this.svg.setAttribute('width', String(P.widthCss));
    this.svg.setAttribute('height', String(P.heightCss));
    this.svg.setAttribute('aria-hidden', 'true');
    this.svg.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;overflow:visible';

    this.writeDuration = this.layout();
    this.article.appendChild(this.svg);
    this.host.appendChild(this.article);
    mount.appendChild(this.host);

    this.texture = new CanvasTexture(this.host);
    this.texture.colorSpace = SRGBColorSpace;
    this.texture.minFilter = LinearFilter;
    this.texture.generateMipmaps = false;
    this.texture.anisotropy = 8;

    if (this.mode === 'html-in-canvas') {
      (this.host as PaintableCanvas).onpaint = () => this.paint();
      document.addEventListener('selectionchange', () => this.invalidate());
    }
    this.setWriteProgress(Infinity);
  }

  /** Lays the page out; returns the total pen time in seconds. */
  private layout(): number {
    const P = DOCUMENT_PAGE;
    const font = getFont(this.spec.font);
    const measure = document.createElement('canvas').getContext('2d');
    if (!measure) throw new Error('LivePage: measuring context unavailable');
    const rng = stream(`doc:${this.spec.id}`);
    const pressure = new ValueNoise1D(rng, 256);
    let t = 0;
    let strokeIndex = 0;
    let y = P.marginTop;

    const writeLine = (parent: HTMLElement, text: string, size: number, lineH: number): void => {
      const fontPx = lineH * P.textFontOfLine;
      measure.font = `${fontPx}px serif`;
      const baseline = y;
      let x = P.marginLeft;
      /* One positioned box per line; words and spaces flow inline inside it, so find and
         screen readers see a line as continuous text. */
      const lineEl = document.createElement('span');
      lineEl.className = 'l';
      lineEl.style.cssText = `left:${x}px;top:${baseline - lineH * P.textTopOfLine}px;font-size:${fontPx}px;line-height:${lineH}px;`;
      parent.appendChild(lineEl);
      const words = text.split(' ');
      words.forEach((word, wi) => {
        const w = measureText(font, word, size);
        const span = document.createElement('span');
        span.textContent = word;
        const natural = measure.measureText(word).width;
        span.style.letterSpacing = `${((w - natural) / Math.max(1, word.length)).toFixed(3)}px`;
        lineEl.appendChild(span);
        /* Ink: one path per pen stroke, timed in writing order. */
        for (const s of textStrokes(font, word, x, baseline, size)) {
          const len = strokesLength([s]);
          const dur = Math.max(P.minStrokeS, len / P.penSpeedCssPerS);
          const path = document.createElementNS(SVG_NS, 'path');
          const d = s.length === 1
            ? `M${(s[0] as [number, number])[0].toFixed(2)} ${(s[0] as [number, number])[1].toFixed(2)}l0.01 0`
            : s.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(2)} ${p[1].toFixed(2)}`).join('');
          path.setAttribute('d', d);
          path.setAttribute('pathLength', '1');
          path.setAttribute('fill', 'none');
          path.setAttribute('stroke', UI_INK);
          path.setAttribute('stroke-linecap', 'round');
          path.setAttribute('stroke-linejoin', 'round');
          path.setAttribute('stroke-dasharray', '1 2');
          const weight = P.inkWeight * (size / P.bodySize) * (0.72 + 0.56 * pressure.sample(strokeIndex * 0.35));
          path.setAttribute('stroke-width', weight.toFixed(2));
          this.svg.appendChild(path);
          this.paths.push({ el: path, strokes: [s], start: t, dur, shown: -1 });
          t += dur + P.penLiftS;
          strokeIndex++;
        }
        x += w;
        t += P.wordGapS;
        if (wi < words.length - 1) {
          const space = measureText(font, ' ', size);
          const sp = document.createElement('span');
          sp.textContent = ' ';
          sp.style.letterSpacing = `${(space - measure.measureText(' ').width).toFixed(3)}px`;
          lineEl.appendChild(sp);
          x += space;
        }
      });
      /* A trailing space keeps copied lines from running together. */
      lineEl.appendChild(document.createTextNode(' '));
      y += lineH;
    };

    const heading = document.createElement('h1');
    this.article.appendChild(heading);
    writeLine(heading, this.spec.heading, P.headingSize, P.lineHeight * 1.25);
    if (this.spec.dateline) {
      const dl = document.createElement('p');
      this.article.appendChild(dl);
      writeLine(dl, this.spec.dateline, P.bodySize * 0.85, P.lineHeight);
    }
    y += P.lineHeight * 0.4;
    const maxW = P.widthCss - P.marginLeft - P.marginRight;
    for (const para of this.spec.paragraphs) {
      const p = document.createElement('p');
      this.article.appendChild(p);
      for (const line of wrapText(font, para, P.bodySize, maxW)) writeLine(p, line, P.bodySize, P.lineHeight);
      y += P.lineHeight * P.paragraphGapLines;
    }
    return t;
  }

  /** Puts the pen at `seconds` into the writing (Infinity: all written). */
  setWriteProgress(seconds: number): void {
    this.progressS = seconds;
    for (const p of this.paths) {
      const f = Math.min(1, Math.max(0, (seconds - p.start) / p.dur));
      if (f === p.shown) continue;
      p.shown = f;
      p.el.setAttribute('stroke-dashoffset', (1 - f).toFixed(4));
      p.el.style.visibility = f > 0 ? 'visible' : 'hidden';
      this.dirty = true;
    }
    if (this.dirty) this.invalidate();
  }

  get progress(): number { return this.progressS; }
  /** Number of canvas repaints so far (evidence and tests). */
  get paintCount(): number { return this.paints; }

  invalidate(): void {
    this.dirty = true;
    if (this.mode === 'html-in-canvas') (this.host as PaintableCanvas).requestPaint();
    else this.paint();
  }

  private paint(): void {
    const P = DOCUMENT_PAGE;
    const ctx = this.ctx;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.host.width, this.host.height);
    ctx.setTransform(P.pixelRatio, 0, 0, P.pixelRatio, 0, 0);
    fillPaper(ctx, P.widthCss, P.heightCss);
    /* Faint ruled lines, as in a school exercise book. */
    ctx.strokeStyle = P.ruleColour;
    ctx.lineWidth = 0.8;
    for (let y = P.marginTop + P.lineHeight * 2.65; y < P.heightCss - 20; y += P.lineHeight) {
      ctx.beginPath();
      ctx.moveTo(P.marginLeft - 12, y + 4);
      ctx.lineTo(P.widthCss - 18, y + 4);
      ctx.stroke();
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    if (this.mode === 'html-in-canvas') {
      (ctx as DrawableContext).drawElementImage(this.article, 0, 0);
    } else {
      ctx.setTransform(P.pixelRatio, 0, 0, P.pixelRatio, 0, 0);
      for (const p of this.paths) {
        if (p.shown <= 0) continue;
        drawInk(ctx, p.strokes, { color: UI_INK, weight: P.inkWeight, seed: `${this.spec.id}-${p.start}`, wobble: 0 }, p.shown);
      }
    }
    this.paints++;
    this.dirty = false;
    this.texture.needsUpdate = true;
  }

  /* ---------- Pointing at the 3D page ---------- */

  /** Texture coordinate (three's uv, origin bottom left) to a point in the article. */
  uvToClient(u: number, v: number): { x: number; y: number } {
    return { x: u * this.widthCss, y: (1 - v) * this.heightCss };
  }

  private caretAt(u: number, v: number): { node: Node; offset: number } | null {
    const { x, y } = this.uvToClient(u, v);
    this.host.style.pointerEvents = 'auto';
    try {
      const cp = document.caretPositionFromPoint(x, y);
      if (!cp || !this.article.contains(cp.offsetNode)) return null;
      return { node: cp.offsetNode, offset: cp.offset };
    } finally {
      this.host.style.pointerEvents = 'none';
    }
  }

  /** Starts a selection at a texture coordinate (pointer down on the page). */
  beginSelect(u: number, v: number): void {
    this.anchor = this.caretAt(u, v);
    const sel = getSelection();
    if (sel && this.anchor) sel.collapse(this.anchor.node, this.anchor.offset);
  }

  /** Extends the selection to a texture coordinate (pointer moved with the button held). */
  extendSelect(u: number, v: number): void {
    if (!this.anchor) return;
    const focus = this.caretAt(u, v);
    const sel = getSelection();
    if (sel && focus) sel.setBaseAndExtent(this.anchor.node, this.anchor.offset, focus.node, focus.offset);
  }

  endSelect(): void { this.anchor = null; }

  /** The selected text, if the selection is inside this page. */
  selectedText(): string {
    const sel = getSelection();
    if (!sel || sel.rangeCount === 0) return '';
    const r = sel.getRangeAt(0);
    return this.article.contains(r.commonAncestorContainer) ? sel.toString() : '';
  }

  /** The page's plain text, as a screen reader or Ctrl+F sees it. */
  plainText(): string { return this.article.innerText.replace(/\s+/g, ' ').trim(); }

  dispose(): void {
    this.texture.dispose();
    this.host.remove();
  }
}

/** Maren's first journal page (P1 document; §6 the road to Ashmoor, §3 D-05). */
export const MAREN_JOURNAL_P1: DocumentSpec = {
  id: 'maren-journal-1',
  heading: 'Ashmoor',
  dateline: 'October 2026',
  font: 'script',
  paragraphs: [
    'The road up from Lake Hollow is gravel now. Dad fished that lake every Sunday and never once looked up at this hill.',
    'The gate is open. Nobody shuts a place in 1987 and leaves the gate open for thirty-nine years.',
    'I have the flashlight, two batteries and this book. If I forget why I came, read this. You came for him.',
  ],
};

/** A page that bows up toward the spine. Width w, height h, uv as a plain plane. */
function curledPage(w: number, h: number, towardSpine: 1 | -1): PlaneGeometry {
  const g = new PlaneGeometry(w, h, 24, 2);
  const pos = g.attributes.position;
  if (!pos) return g;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i);
    const t = (x / w + 0.5); // 0 at the left edge, 1 at the right
    const s = towardSpine === 1 ? t : 1 - t; // 1 at the spine
    pos.setZ(i, NOTEBOOK.pageCurlM * s * s);
  }
  g.computeVertexNormals();
  return g;
}

/** An open notebook lying flat (local +y up), with `page` on the right-hand page. The returned
    group's `rightPage` mesh is the one to raycast for selection. */
export function buildNotebook(page: LivePage): Group & { rightPage: Mesh } {
  const w = NOTEBOOK.pageWidthM, h = w * (page.heightCss / page.widthCss);
  const g = new Group() as Group & { rightPage: Mesh };
  const cover = new Mesh(new BoxGeometry(w * 2 + 0.012, 0.006, h + 0.012), new MeshStandardNodeMaterial({ color: NOTEBOOK.coverColour, roughness: 0.9 }));
  cover.position.y = 0.003;
  g.add(cover);
  /* Left page: blank ruled paper. */
  const blank = new CanvasTexture(paperTile());
  blank.colorSpace = SRGBColorSpace;
  const left = new Mesh(curledPage(w, h, 1), documentMaterial(blank));
  left.rotation.x = -Math.PI / 2;
  left.position.set(-w / 2, 0.0075, 0);
  g.add(left);
  const right = new Mesh(curledPage(w, h, -1), documentMaterial(page.texture));
  right.rotation.x = -Math.PI / 2;
  right.position.set(w / 2, 0.0075, 0);
  right.name = `document:${page.spec.id}`;
  g.add(right);
  g.rightPage = right;
  g.userData.pageW = w;
  g.userData.pageH = h;
  return g;
}

/** Lets the pointer select text on a 3D page: a ray from the pointer to the page gives a
    texture coordinate, which the page turns into a real DOM selection. Returns a detach
    function. Only active while the pointer is not locked (the journal is open). */
export function attachPagePointer(canvas: HTMLCanvasElement, camera: Camera, pageMesh: Mesh, page: LivePage): () => void {
  const ray = new Raycaster();
  const ndc = new Vector2();
  let dragging = false;
  const uvAt = (e: PointerEvent): Vector2 | null => {
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObject(pageMesh, false)[0];
    return hit?.uv ?? null;
  };
  const down = (e: PointerEvent): void => {
    if (document.pointerLockElement) return;
    const uv = uvAt(e);
    if (!uv) return;
    dragging = true;
    page.beginSelect(uv.x, uv.y);
    e.preventDefault();
  };
  const move = (e: PointerEvent): void => {
    if (!dragging) return;
    const uv = uvAt(e);
    if (uv) page.extendSelect(uv.x, uv.y);
  };
  const up = (): void => { if (dragging) { dragging = false; page.endSelect(); } };
  canvas.addEventListener('pointerdown', down);
  window.addEventListener('pointermove', move);
  window.addEventListener('pointerup', up);
  return () => {
    canvas.removeEventListener('pointerdown', down);
    window.removeEventListener('pointermove', move);
    window.removeEventListener('pointerup', up);
  };
}
