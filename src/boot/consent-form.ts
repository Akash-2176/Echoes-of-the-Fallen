/* The Ashmoor Research Consent Form (§9 "First launch"): drawn in ink on paper, it sets every
   immersion option at once. A visually hidden HTML form mirrors it, so keyboard and screen-reader
   users get real checkboxes and a real button; the canvas drawing is aria-hidden. */

import { CONSENT_DEFAULTS, UI_INK } from '../core/tuning';
import { fillPaper } from '../render/ink/paper';
import {
  drawInk, drawRule, drawText, getFont, measureText, textStrokes, wrapText, type FontName,
} from '../text/hershey-render';

export type ConsentKey = keyof typeof CONSENT_DEFAULTS;
export type ConsentSettings = { [K in ConsentKey]: boolean };

interface RowSpec { key: ConsentKey; title: string; detail: string }

/* Each line says what is read and that nothing leaves the device (§9). */
const ROWS: readonly RowSpec[] = [
  { key: 'headphones', title: 'Headphones (recommended)',
    detail: 'Sound tells you where things are. Nothing is read.' },
  { key: 'immersion', title: 'Full immersion mode',
    detail: 'Fullscreen, keyboard lock and raw mouse input. Esc goes to the game; hold Esc to leave. Nothing is read.' },
  { key: 'haptics', title: 'Controller haptics',
    detail: 'A heartbeat in your hands if a gamepad is connected. Reads button presses only. Nothing leaves this device.' },
  { key: 'controllerLight', title: 'Controller light',
    detail: 'Lights a DualSense in the colour of your choices. Chrome asks you to pick the device. Nothing leaves this device.' },
  { key: 'blink', title: 'Camera blink',
    detail: 'Reads only whether your eyes are closed. Frames never leave this device.' },
  { key: 'microphone', title: 'Microphone',
    detail: 'Reads only loudness and pitch. No audio is stored or sent.' },
  { key: 'hauntedTab', title: 'Haunted tab',
    detail: 'When you switch tabs, this tab changes its title and icon. It never touches history. Nothing is read.' },
];

const TITLE = 'ASHMOOR RESEARCH FACILITY';
const SUBTITLE = 'Participant Consent Form';
const INTRO = 'Tick what you allow. Every line can be changed later. Nothing on this form leaves this device.';
const SIGNATURE = 'Maren Cole';

interface Rect { x: number; y: number; w: number; h: number }
interface TextItem { font: FontName; text: string; x: number; y: number; size: number; weight: number; seed: string }
interface RowLayout { key: ConsentKey; rect: Rect; box: Rect }
interface Layout {
  texts: TextItem[];
  rules: Array<{ x0: number; y0: number; x1: number; y1: number; weight: number; seed: string }>;
  rows: RowLayout[];
  sign: Rect;
  sigLine: { x0: number; x1: number; y: number; size: number };
  height: number;
}

function buildLayout(vw: number, vh: number): Layout {
  let s = 1;
  for (let attempt = 0; attempt < 3; attempt++) {
    const L = layoutAt(vw, s);
    const avail = vh - 24;
    if (L.height <= avail || attempt === 2) {
      const dy = Math.max(12, (vh - L.height) / 2);
      return shift(L, dy);
    }
    s *= avail / L.height;
  }
  throw new Error('unreachable');
}

function layoutAt(vw: number, s: number): Layout {
  const W = Math.min(vw - 24, 920 * s);
  const u = (W / 920);
  const x0 = (vw - W) / 2;
  const pad = 52 * u;
  const inner = W - pad * 2;
  const texts: TextItem[] = [];
  const rules: Layout['rules'] = [];
  const rows: RowLayout[] = [];
  const simplex = getFont('simplex');
  let y = 40 * u;

  const titleSize = 30 * u;
  y += titleSize;
  const tw = measureText(getFont('triplex'), TITLE, titleSize);
  texts.push({ font: 'triplex', text: TITLE, x: x0 + (W - tw) / 2, y, size: titleSize, weight: 2.6 * u, seed: 'title' });
  y += 30 * u;
  const subSize = 16 * u;
  const sw = measureText(simplex, SUBTITLE, subSize);
  texts.push({ font: 'simplex', text: SUBTITLE, x: x0 + (W - sw) / 2, y, size: subSize, weight: 1.5 * u, seed: 'subtitle' });
  y += 18 * u;
  rules.push({ x0: x0 + pad, y0: y, x1: x0 + W - pad, y1: y, weight: 1.4 * u, seed: 'rule-top' });
  y += 30 * u;

  const introSize = 12.5 * u;
  for (const [i, line] of wrapText(simplex, INTRO, introSize, inner).entries()) {
    texts.push({ font: 'simplex', text: line, x: x0 + pad, y, size: introSize, weight: 1.15 * u, seed: `intro-${i}` });
    y += introSize * 1.75;
  }
  y += 14 * u;

  const box = 19 * u;
  const titleRow = 15.5 * u;
  const detailSize = 11.5 * u;
  for (const row of ROWS) {
    const top = y;
    const tx = x0 + pad + box + 16 * u;
    const titleBase = top + titleRow;
    texts.push({ font: 'simplex', text: row.title, x: tx, y: titleBase, size: titleRow, weight: 1.6 * u, seed: `row-${row.key}` });
    let dy = titleBase + detailSize * 2.0;
    for (const [i, line] of wrapText(simplex, row.detail, detailSize, inner - box - 16 * u).entries()) {
      texts.push({ font: 'simplex', text: line, x: tx, y: dy, size: detailSize, weight: 1.05 * u, seed: `detail-${row.key}-${i}` });
      dy += detailSize * 1.7;
    }
    const bottom = dy - detailSize * 0.9;
    rows.push({
      key: row.key,
      rect: { x: x0 + pad - 10 * u, y: top - 9 * u, w: inner + 20 * u, h: bottom - top + 16 * u },
      box: { x: x0 + pad, y: top - 2 * u, w: box, h: box },
    });
    y = bottom + 20 * u;
  }

  y += 8 * u;
  rules.push({ x0: x0 + pad, y0: y, x1: x0 + W - pad, y1: y, weight: 1.2 * u, seed: 'rule-bottom' });
  y += 62 * u;
  const sigX1 = x0 + pad + inner * 0.56;
  rules.push({ x0: x0 + pad, y0: y, x1: sigX1, y1: y, weight: 1.1 * u, seed: 'sig-line' });
  const capSize = 10.5 * u;
  texts.push({ font: 'simplex', text: 'Participant signature', x: x0 + pad, y: y + capSize * 2.1, size: capSize, weight: 1 * u, seed: 'sig-caption' });
  const sign: Rect = { x: x0 + W - pad - 168 * u, y: y - 44 * u, w: 168 * u, h: 52 * u };
  const signSize = 21 * u;
  const signW = measureText(getFont('triplex'), 'SIGN', signSize);
  texts.push({
    font: 'triplex', text: 'SIGN', x: sign.x + (sign.w - signW) / 2, y: sign.y + sign.h / 2 + signSize / 2,
    size: signSize, weight: 2.4 * u, seed: 'sign',
  });
  y += 44 * u;
  return { texts, rules, rows, sign, sigLine: { x0: x0 + pad + 6 * u, x1: sigX1, y: y - 50 * u, size: 26 * u }, height: y };
}

function shift(L: Layout, dy: number): Layout {
  const r = (q: Rect): Rect => ({ ...q, y: q.y + dy });
  return {
    texts: L.texts.map((t) => ({ ...t, y: t.y + dy })),
    rules: L.rules.map((q) => ({ ...q, y0: q.y0 + dy, y1: q.y1 + dy })),
    rows: L.rows.map((q) => ({ key: q.key, rect: r(q.rect), box: r(q.box) })),
    sign: r(L.sign),
    sigLine: { ...L.sigLine, y: L.sigLine.y + dy },
    height: L.height,
  };
}

function inkBox(ctx: CanvasRenderingContext2D, q: Rect, weight: number, seed: string): void {
  const o = weight * 0.8; /* slight overshoot at the corners, as a pen would */
  const style = { color: UI_INK, weight, seed };
  drawRule(ctx, q.x - o, q.y, q.x + q.w + o, q.y, { ...style, seed: `${seed}-t` });
  drawRule(ctx, q.x + q.w, q.y - o, q.x + q.w, q.y + q.h + o, { ...style, seed: `${seed}-r` });
  drawRule(ctx, q.x + q.w + o, q.y + q.h, q.x - o, q.y + q.h, { ...style, seed: `${seed}-b` });
  drawRule(ctx, q.x, q.y + q.h + o, q.x, q.y - o, { ...style, seed: `${seed}-l` });
}

function inkTick(ctx: CanvasRenderingContext2D, q: Rect, weight: number, seed: string): void {
  drawInk(ctx, [[
    [q.x + q.w * 0.18, q.y + q.h * 0.5],
    [q.x + q.w * 0.42, q.y + q.h * 0.8],
    [q.x + q.w * 1.05, q.y - q.h * 0.2],
  ]], { color: UI_INK, weight, seed, wobble: 0.8 });
}

export interface ConsentFormOptions {
  canvas: HTMLCanvasElement;
  form: HTMLFormElement;
  initial?: Partial<ConsentSettings>;
  onFirstFrame?: (ms: number) => void;
  /** Called synchronously inside the Sign gesture, so it may request fullscreen and pointer lock. */
  onSign: (settings: ConsentSettings) => void;
}

export interface ConsentFormHandle {
  settings(): ConsentSettings;
  /** Applies stored choices, unless the player has already changed something. */
  applyStored(stored: Partial<ConsentSettings>): void;
  /** Resolves when the signature has been written on (instantly with reduced motion). */
  signatureWritten(): Promise<void>;
  /** CSS-pixel hit areas, for automated tests. */
  hitAreas(): { rows: Array<{ key: ConsentKey; rect: Rect }>; sign: Rect };
  destroy(): void;
}

export function mountConsentForm(opts: ConsentFormOptions): ConsentFormHandle {
  const { canvas, form } = opts;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('consent form: 2D canvas unavailable');
  const state: ConsentSettings = { ...CONSENT_DEFAULTS, ...opts.initial };
  let touched = false;
  let signed = false;
  let sigProgress = 0;
  let layout: Layout = buildLayout(window.innerWidth, window.innerHeight);
  let focusedKey: ConsentKey | 'sign' | null = null;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let resolveSig: () => void = () => {};
  const sigDone = new Promise<void>((r) => { resolveSig = r; });

  /* ---- accessible mirror ---- */
  form.replaceChildren();
  const h = document.createElement('h1');
  h.textContent = `${TITLE}: ${SUBTITLE}`;
  const intro = document.createElement('p');
  intro.textContent = INTRO;
  form.append(h, intro);
  const inputs = new Map<ConsentKey, HTMLInputElement>();
  for (const row of ROWS) {
    const label = document.createElement('label');
    const input = document.createElement('input');
    input.type = 'checkbox';
    input.name = row.key;
    input.checked = state[row.key];
    input.addEventListener('change', () => {
      state[row.key] = input.checked;
      touched = true;
      draw();
    });
    label.append(input, ` ${row.title}. ${row.detail}`);
    form.append(label);
    inputs.set(row.key, input);
  }
  const button = document.createElement('button');
  button.type = 'submit';
  button.textContent = 'Sign the consent form and begin';
  form.append(button);

  const onFocus = (): void => {
    const el = document.activeElement;
    focusedKey = null;
    if (el instanceof HTMLElement && el.matches(':focus-visible')) {
      if (el === button) focusedKey = 'sign';
      for (const [k, inp] of inputs) if (inp === el) focusedKey = k;
    }
    draw();
  };
  form.addEventListener('focusin', onFocus);
  form.addEventListener('focusout', onFocus);

  const onSubmit = (e: Event): void => {
    e.preventDefault();
    if (signed) return;
    signed = true;
    for (const inp of inputs.values()) inp.disabled = true;
    button.disabled = true;
    canvas.style.cursor = 'default';
    opts.onSign({ ...state });
    animateSignature();
  };
  form.addEventListener('submit', onSubmit);

  /* ---- canvas interaction ---- */
  const inside = (q: Rect, x: number, y: number): boolean => x >= q.x && x <= q.x + q.w && y >= q.y && y <= q.y + q.h;
  const onClick = (e: MouseEvent): void => {
    if (signed) return;
    const r = canvas.getBoundingClientRect();
    const x = e.clientX - r.left, y = e.clientY - r.top;
    if (inside(layout.sign, x, y)) {
      form.requestSubmit();
      return;
    }
    for (const row of layout.rows) {
      if (inside(row.rect, x, y)) {
        const inp = inputs.get(row.key);
        if (inp) {
          inp.checked = !inp.checked;
          inp.dispatchEvent(new Event('change'));
        }
        return;
      }
    }
  };
  const onMove = (e: MouseEvent): void => {
    if (signed) return;
    const r = canvas.getBoundingClientRect();
    const x = e.clientX - r.left, y = e.clientY - r.top;
    const hot = inside(layout.sign, x, y) || layout.rows.some((row) => inside(row.rect, x, y));
    canvas.style.cursor = hot ? 'pointer' : 'default';
  };
  const onResize = (): void => {
    layout = buildLayout(window.innerWidth, window.innerHeight);
    draw();
  };
  canvas.addEventListener('click', onClick);
  canvas.addEventListener('mousemove', onMove);
  window.addEventListener('resize', onResize);

  function draw(): void {
    if (!ctx) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const vw = window.innerWidth, vh = window.innerHeight;
    if (canvas.width !== Math.round(vw * dpr) || canvas.height !== Math.round(vh * dpr)) {
      canvas.width = Math.round(vw * dpr);
      canvas.height = Math.round(vh * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    fillPaper(ctx, vw, vh);
    for (const t of layout.texts) {
      drawText(ctx, t.font, t.text, t.x, t.y, t.size, { color: UI_INK, weight: t.weight, seed: t.seed });
    }
    for (const q of layout.rules) {
      drawRule(ctx, q.x0, q.y0, q.x1, q.y1, { color: UI_INK, weight: q.weight, seed: q.seed });
    }
    const u = layout.sign.w / 168;
    for (const row of layout.rows) {
      inkBox(ctx, row.box, 1.5 * u, `box-${row.key}`);
      if (state[row.key]) inkTick(ctx, row.box, 2.6 * u, `tick-${row.key}`);
      if (focusedKey === row.key) inkBox(ctx, row.rect, 1.1 * u, `focus-${row.key}`);
    }
    inkBox(ctx, layout.sign, (focusedKey === 'sign' ? 2.6 : 1.6) * u, 'sign-box');
    if (sigProgress > 0) {
      const font = getFont('script');
      const sig = textStrokes(font, SIGNATURE, layout.sigLine.x0, layout.sigLine.y - 4 * u, layout.sigLine.size);
      drawInk(ctx, sig, { color: UI_INK, weight: 1.9 * u, seed: 'signature', wobble: 0.4 }, sigProgress);
    }
  }

  function animateSignature(): void {
    if (reducedMotion) {
      sigProgress = 1;
      draw();
      resolveSig();
      return;
    }
    const start = performance.now();
    const duration = 900;
    const step = (now: number): void => {
      sigProgress = Math.min(1, (now - start) / duration);
      draw();
      if (sigProgress < 1) requestAnimationFrame(step);
      else resolveSig();
    };
    requestAnimationFrame(step);
  }

  draw();
  requestAnimationFrame(() => opts.onFirstFrame?.(performance.now()));

  return {
    settings: () => ({ ...state }),
    applyStored(stored) {
      if (touched || signed) return;
      for (const row of ROWS) {
        const v = stored[row.key];
        if (typeof v === 'boolean') {
          state[row.key] = v;
          const inp = inputs.get(row.key);
          if (inp) inp.checked = v;
        }
      }
      draw();
    },
    signatureWritten: () => sigDone,
    hitAreas: () => ({ rows: layout.rows.map((r) => ({ key: r.key, rect: r.rect })), sign: layout.sign }),
    destroy() {
      canvas.removeEventListener('click', onClick);
      canvas.removeEventListener('mousemove', onMove);
      window.removeEventListener('resize', onResize);
      form.removeEventListener('submit', onSubmit);
      form.removeEventListener('focusin', onFocus);
      form.removeEventListener('focusout', onFocus);
      form.replaceChildren();
      canvas.style.cursor = 'default';
    },
  };
}
