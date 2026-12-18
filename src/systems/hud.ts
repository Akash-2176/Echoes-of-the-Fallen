/* The HUD (§14 "Subtitles name the speaker, and Echo lines carry a shape mark as well as a
   colour"; §16 "Two ink marks only: a battery needle bottom left and a heartbeat line bottom
   right ... Subtitles on by default, with speaker names, in adjustable size (100 to 200%) and
   background opacity ... Echo accents never rely on colour alone: kind is a circle, cruel a
   triangle, absorbed a spiral").

   Everything is drawn on the 2D overlay canvas #ink with Hershey pen strokes; no system font is
   ever painted. Every subtitle is mirrored as plain text into the aria-live region #live, so
   screen readers speak it.

   Drawn here:
     - subtitles: the speaker's name, then the line, on a paper band; a small mark names the
       source (radio waves, a tape reel, an intercom grille, a page) or the Echo's accent shape;
       timed from the voice ('voice:started' / 'voice:ended'), or by reading speed;
     - the interaction prompt: a short verb under the screen centre, and a hold ring;
     - the battery needle (bottom left) while the flashlight is on or its level changes;
     - full-screen ink cards: the "lost thread" tear (static scribble) and end-of-build cards;
     - the desktop-radio offer (§9 feature 1), with a real button for keyboards and readers. */

import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import type { StoryLine } from '../story/bridge';
import type {} from './interact';
import type {} from './flashlight';
import type {} from './player';
import { stream } from '../core/rng';
import { ACCENT_ABSORBED, ACCENT_CRUEL, ACCENT_KIND, PAPER_BONE, UI_INK } from '../core/tuning';
import { HUD, PROMPT_KEYS } from '../core/tuning';
import { fillPaper } from '../render/ink/paper';
import { drawInk, drawText, getFont, measureText, wrapText, type Stroke } from '../text/hershey-render';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    /** The voice engine began speaking a story line (id from 'story:line'); durationS is the
        rendered speech length. */
    'voice:started': { lineId: string; durationS: number };
    /** The voice for that line has finished. */
    'voice:ended': { lineId: string };
  }
}

/* ---------- Strings (§14 Localisation: interface text lives in one string table) ---------- */

export const HUD_STRINGS = {
  speakers: {
    maren: 'MAREN', tess: 'TESS', vorne: 'VORNE', presenter: 'HOLLOW COUNTY RADIO', carl: 'CARL', ruth: 'RUTH', helen: 'HELEN MARSH', cell: 'THE FIGURE',
    thomas: 'THOMAS', echo: 'THE ECHO', archivist: 'THE ARCHIVIST', vorneTape: 'VORNE',
  } as Record<string, string>,
  via: { radio: 'on the radio', tape: 'on tape', intercom: 'on the intercom', page: 'written', person: '' } as Record<string, string>,
  accents: { kind: 'kind', cruel: 'cruel', absorbed: 'absorbed' } as Record<string, string>,
  holdPrompt: 'hold',
} as const;

export type EchoAccent = 'kind' | 'cruel' | 'absorbed';
export type SourceMark = 'radio' | 'tape' | 'intercom' | 'page' | EchoAccent | 'echo' | null;

export interface Subtitle {
  id: string;
  speaker: string;
  text: string;
  mark: SourceMark;
  /** What the aria-live region says. */
  aria: string;
}

export function speakerName(who: string): string {
  return HUD_STRINGS.speakers[who] ?? who.toUpperCase();
}

/** A story line as a subtitle: who speaks, what they say, the source mark and the spoken text
    for screen readers. Echo lines take the current accent's shape. */
export function formatSubtitle(raw: StoryLine, accent: EchoAccent | null = null): Subtitle {
  /* Carl's voice-switch markup ({0}..{3}, §14) is for the voice, not the page. */
  const line = { ...raw, text: raw.text.replace(/\{\d\}/g, '') };
  const speaker = speakerName(line.who);
  const echo = line.who === 'echo' || line.who === 'archivist';
  const mark: SourceMark = echo ? (accent ?? 'echo') : line.via === 'person' ? null : line.via;
  const via = HUD_STRINGS.via[line.via] ?? '';
  const name = speaker.charAt(0) + speaker.slice(1).toLowerCase();
  const tone = echo && accent ? `, ${HUD_STRINGS.accents[accent]}` : '';
  const aria = `${name}${via ? `, ${via}` : ''}${tone}: ${line.text}`;
  return { id: line.id, speaker, text: line.text, mark, aria };
}

export interface SubtitleLayout {
  /** Wrapped lines; line 0 begins with the speaker's name. */
  lines: string[];
  /** Characters of line 0 that are the name (drawn with the heavier pen). */
  nameChars: number;
  width: number;
  height: number;
  sizePx: number;
}

/** Wraps "NAME  text" to a width in px at a cap height. */
export function layoutSubtitle(sub: Subtitle, sizePx: number, maxWidthPx: number): SubtitleLayout {
  const font = getFont('simplex');
  const head = `${sub.speaker}  `;
  const lines = wrapText(font, `${head}${sub.text}`, sizePx, maxWidthPx);
  /* wrapText collapses the double space; put it back after the name. */
  const name = sub.speaker;
  if (lines[0]?.startsWith(`${name} `)) lines[0] = `${name}  ${lines[0].slice(name.length + 1)}`;
  const width = Math.max(0, ...lines.map((l) => measureText(font, l, sizePx)));
  return { lines, nameChars: name.length, width, height: lines.length * sizePx * HUD.subtitleLineGap, sizePx };
}

/** How long a subtitle stays: its voice plus a tail, or reading time when it has no voice. */
export function subtitleDurationS(text: string, voiceS?: number): number {
  if (voiceS !== undefined) return voiceS + HUD.subtitleTailS;
  const words = text.split(/\s+/).filter(Boolean).length;
  return Math.max(HUD.readingMinS, words / HUD.readingWordsPerS);
}

/** One subtitle at a time, in story order, timed by the voice when there is one. */
export class SubtitleQueue {
  private readonly queue: { sub: Subtitle; at: number }[] = [];
  private cur: { sub: Subtitle; endAt: number; voiced: boolean } | null = null;
  private nowS = 0;
  /** Called with each subtitle as it comes on screen. */
  onShow: ((s: Subtitle) => void) | null = null;

  get current(): Subtitle | null { return this.cur?.sub ?? null; }
  get pending(): number { return this.queue.length; }

  push(sub: Subtitle): void { this.queue.push({ sub, at: this.nowS }); }

  voiceStarted(lineId: string, durationS: number): void {
    if (this.cur?.sub.id === lineId) {
      this.cur.endAt = this.nowS + subtitleDurationS(this.cur.sub.text, durationS);
      this.cur.voiced = true;
      return;
    }
    const i = this.queue.findIndex((q) => q.sub.id === lineId);
    if (i < 0) return;
    /* The voice has moved on: lines before it are done. */
    const [item] = this.queue.splice(0, i + 1).slice(-1);
    this.show(item!.sub, subtitleDurationS(item!.sub.text, durationS), true);
  }

  voiceEnded(lineId: string): void {
    if (this.cur?.sub.id === lineId) this.cur.endAt = Math.min(this.cur.endAt, this.nowS + HUD.subtitleTailS);
  }

  clear(): void { this.queue.length = 0; this.cur = null; }

  update(nowS: number): Subtitle | null {
    this.nowS = nowS;
    if (this.cur && nowS >= this.cur.endAt) this.cur = null;
    const head = this.queue[0];
    if (!this.cur && head && nowS - head.at >= HUD.voiceWaitS) {
      this.queue.shift();
      this.show(head.sub, subtitleDurationS(head.sub.text), false);
    }
    return this.current;
  }

  private show(sub: Subtitle, durS: number, voiced: boolean): void {
    this.cur = { sub, endAt: this.nowS + durS, voiced };
    this.onShow?.(sub);
  }
}

/* ---------- Drawing helpers ---------- */

const TAU = Math.PI * 2;
const arcStroke = (cx: number, cy: number, r: number, a0: number, a1: number, steps = 24): Stroke =>
  Array.from({ length: steps + 1 }, (_, i) => { const a = a0 + (a1 - a0) * (i / steps); return [cx + Math.cos(a) * r, cy + Math.sin(a) * r] as [number, number]; });

/** The source mark, centred on (x, y), size s (px). */
export function markStrokes(mark: SourceMark, x: number, y: number, s: number): Stroke[] {
  switch (mark) {
    case 'radio': /* a mast with three waves */
      return [[[x - s * 0.5, y + s * 0.5], [x - s * 0.5, y - s * 0.2]], arcStroke(x - s * 0.5, y - s * 0.2, s * 0.35, -0.9, 0.9, 6), arcStroke(x - s * 0.5, y - s * 0.2, s * 0.7, -0.8, 0.8, 8), arcStroke(x - s * 0.5, y - s * 0.2, s * 1.05, -0.7, 0.7, 10)];
    case 'tape': /* two reels and the tape between */
      return [arcStroke(x - s * 0.45, y, s * 0.32, 0, TAU, 12), arcStroke(x + s * 0.45, y, s * 0.32, 0, TAU, 12), [[x - s * 0.45, y + s * 0.32], [x + s * 0.45, y + s * 0.32]]];
    case 'intercom': /* a grille */
      return [arcStroke(x, y, s * 0.55, 0, TAU, 14), [[x - s * 0.3, y - s * 0.15], [x + s * 0.3, y - s * 0.15]], [[x - s * 0.3, y + s * 0.15], [x + s * 0.3, y + s * 0.15]]];
    case 'page': /* a sheet with lines */
      return [[[x - s * 0.4, y - s * 0.55], [x + s * 0.4, y - s * 0.55], [x + s * 0.4, y + s * 0.55], [x - s * 0.4, y + s * 0.55], [x - s * 0.4, y - s * 0.55]], [[x - s * 0.25, y - s * 0.2], [x + s * 0.25, y - s * 0.2]], [[x - s * 0.25, y + s * 0.15], [x + s * 0.25, y + s * 0.15]]];
    case 'kind': return [arcStroke(x, y, s * 0.55, 0, TAU, 20)];
    case 'cruel': return [[[x, y - s * 0.6], [x + s * 0.6, y + s * 0.45], [x - s * 0.6, y + s * 0.45], [x, y - s * 0.6]]];
    case 'absorbed': return [Array.from({ length: 40 }, (_, i) => { const a = (i / 39) * TAU * 2.2; const r = s * 0.62 * (i / 39); return [x + Math.cos(a) * r, y + Math.sin(a) * r] as [number, number]; })];
    case 'echo': return [arcStroke(x, y, s * 0.55, 0, TAU, 20), arcStroke(x, y, s * 0.25, 0, TAU, 12)];
    default: return [];
  }
}

const markColour = (m: SourceMark): string => (m === 'kind' ? ACCENT_KIND : m === 'cruel' ? ACCENT_CRUEL : m === 'absorbed' ? ACCENT_ABSORBED : UI_INK);

/* ---------- The HUD ---------- */

export interface CardSpec {
  kind: 'lost-thread' | 'end-of-build' | 'teach' | 'title';
  lines?: string[];
  /** Seconds the card stays after it is written (default HUD.card.holdS); Infinity holds it. */
  holdS?: number;
}

export interface OfferSpec {
  text: string;
  acceptLabel: string;
  declineLabel: string;
  onAccept: () => void;
  onDecline: () => void;
}

export class Hud implements System {
  readonly name = 'hud';
  readonly phase = 'render' as const;
  readonly subtitles = new SubtitleQueue();
  private readonly ctx: CanvasRenderingContext2D;
  private nowS = 0;
  private scale = 1;
  private bgOpacity: number = HUD.subtitleBgOpacity;
  private subsOn = true;
  private accent: EchoAccent | null = null;
  private prompt: { id: string; verb: string; holdS: number } | null = null;
  /** The device the player is using (the level keeps it current from the input system). */
  device: 'keyboard' | 'gamepad' = 'keyboard';
  private hold: number | null = null;
  private battery = { level: 100, on: false, shownAt: -Infinity };
  private card: { spec: CardSpec; start: number; resolve: () => void; doneAt: number } | null = null;
  private offer: { spec: OfferSpec; button: HTMLButtonElement; decline: HTMLButtonElement } | null = null;
  private readonly offs: (() => void)[] = [];
  private cssW = 1;
  private cssH = 1;
  private dpr = 1;

  constructor(private readonly canvas: HTMLCanvasElement, private readonly live: HTMLElement, events: EventBus) {
    const ctx = canvas.getContext('2d');
    if (!ctx) throw new Error('Hud: 2D canvas unavailable');
    this.ctx = ctx;
    this.subtitles.onShow = (s) => { this.live.textContent = s.aria; };
    this.offs.push(
      events.on('story:line', (l) => this.subtitles.push(formatSubtitle(l, this.accent))),
      events.on('voice:started', (e) => this.subtitles.voiceStarted(e.lineId, e.durationS)),
      events.on('voice:ended', (e) => this.subtitles.voiceEnded(e.lineId)),
      events.on('interact:focus', (e) => { this.prompt = { id: e.id, verb: e.verb, holdS: e.holdS }; this.hold = null; }),
      events.on('interact:blur', (e) => { if (this.prompt?.id === e.id) { this.prompt = null; this.hold = null; } }),
      events.on('interact:progress', (e) => { if (!this.prompt || this.prompt.id === e.id) this.hold = e.progress; }),
      events.on('interact:cancel', () => { this.hold = null; }),
      events.on('interact:use', () => { this.hold = null; }),
      events.on('flashlight:toggle', (e) => this.setBattery(e.battery, e.on)),
      events.on('flashlight:battery', (e) => this.setBattery(e.level, this.battery.on)),
      events.on('player:lost-thread', () => { void this.showCard({ kind: 'lost-thread', holdS: Infinity }); }),
      events.on('player:respawned', () => { if (this.card?.spec.kind === 'lost-thread') this.hideCard(); }),
    );
    const onResize = (): void => this.resize();
    window.addEventListener('resize', onResize);
    this.offs.push(() => window.removeEventListener('resize', onResize));
    this.resize();
  }

  /* ---------- Settings (§16) ---------- */

  /** Subtitle size, 1 (100 %) to 2 (200 %). */
  setSubtitleScale(s: number): void { this.scale = Math.min(HUD.subtitleScaleMax, Math.max(HUD.subtitleScaleMin, s)); }
  /** Opacity of the paper band behind subtitles, 0..1. */
  setSubtitleBackground(opacity: number): void { this.bgOpacity = Math.min(1, Math.max(0, opacity)); }
  /** Subtitles on screen (the aria-live mirror always speaks). */
  setSubtitlesEnabled(on: boolean): void { this.subsOn = on; }
  /** The Echo's accent from the tally (§5): its subtitles carry the matching shape. */
  setEchoAccent(a: EchoAccent | null): void { this.accent = a; }

  /* ---------- Marks ---------- */

  setBattery(level: number, flashlightOn: boolean): void {
    const changed = Math.round(level) !== Math.round(this.battery.level) || flashlightOn !== this.battery.on;
    this.battery.level = Math.min(100, Math.max(0, level));
    this.battery.on = flashlightOn;
    if (changed) this.battery.shownAt = this.nowS;
  }

  /** Hold-to-use progress 0..1 under the prompt; null hides the ring. */
  setHoldProgress(p: number | null): void { this.hold = p === null ? null : Math.min(1, Math.max(0, p)); }
  showPrompt(id: string, verb: string, holdS = 0): void { this.prompt = { id, verb, holdS }; }
  hidePrompt(): void { this.prompt = null; this.hold = null; }

  /** A full-screen ink card. Resolves when it has been written and held (or hidden). */
  showCard(spec: CardSpec): Promise<void> {
    this.card?.resolve();
    const text = (spec.lines ?? []).join(' ');
    if (text) this.live.textContent = text;
    return new Promise<void>((resolve) => {
      const chars = (spec.lines ?? []).reduce((n, l) => n + l.length, 0);
      const writeS = chars / HUD.card.writeCps;
      this.card = { spec, start: this.nowS, resolve, doneAt: this.nowS + writeS + (spec.holdS ?? HUD.card.holdS) };
    });
  }

  hideCard(): void {
    const c = this.card;
    this.card = null;
    c?.resolve();
  }

  get cardShowing(): boolean { return this.card !== null; }

  /** The desktop-radio offer (§9 feature 1): drawn in ink, with real buttons for keyboards and
      screen readers. The game routes the player's next click to spec.onAccept, which must run
      inside that click (Picture-in-Picture needs the user gesture). */
  showOffer(spec: OfferSpec): void {
    this.hideOffer();
    const mk = (label: string, fn: () => void): HTMLButtonElement => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'sr-only';
      b.textContent = label;
      b.addEventListener('click', () => { this.hideOffer(); fn(); });
      document.body.appendChild(b);
      return b;
    };
    this.offer = { spec, button: mk(spec.acceptLabel, spec.onAccept), decline: mk(spec.declineLabel, spec.onDecline) };
    this.live.textContent = `${spec.text} ${spec.acceptLabel}. ${spec.declineLabel}.`;
  }

  hideOffer(): void {
    if (!this.offer) return;
    this.offer.button.remove();
    this.offer.decline.remove();
    this.offer = null;
  }

  /* ---------- Frame ---------- */

  update(_world: World, dt: number): void { this.tick(dt); }

  /** Advances the clock and redraws (also usable outside the ECS, e.g. a lab page). */
  tick(dt: number): void {
    this.nowS += dt;
    this.subtitles.update(this.nowS);
    if (this.card && Number.isFinite(this.card.doneAt) && this.nowS >= this.card.doneAt) this.hideCard();
    this.draw();
  }

  resize(): void {
    this.dpr = Math.min(window.devicePixelRatio || 1, 2);
    this.cssW = this.canvas.clientWidth || window.innerWidth;
    this.cssH = this.canvas.clientHeight || window.innerHeight;
    this.canvas.width = Math.round(this.cssW * this.dpr);
    this.canvas.height = Math.round(this.cssH * this.dpr);
  }

  dispose(): void {
    for (const off of this.offs) off();
    this.hideOffer();
  }

  draw(): void {
    const ctx = this.ctx;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
    ctx.setTransform(this.dpr, 0, 0, this.dpr, 0, 0);
    if (this.card && this.card.spec.kind !== 'teach') { this.drawCard(); return; }
    this.drawBattery();
    this.drawPrompt();
    this.drawOffer();
    if (this.card) this.drawCard();
    const sub = this.subtitles.current;
    if (sub && this.subsOn) this.drawSubtitle(sub);
  }

  private drawSubtitle(sub: Subtitle): void {
    const ctx = this.ctx;
    const size = HUD.subtitleSizePx * this.scale;
    const L = layoutSubtitle(sub, size, this.cssW * HUD.subtitleMaxWidthFrac);
    const lineH = size * HUD.subtitleLineGap;
    const markW = sub.mark ? HUD.markSizePx * this.scale * 2.2 : 0;
    const x0 = (this.cssW - L.width - markW) / 2 + markW;
    const yLast = this.cssH * (1 - HUD.subtitleBottomFrac);
    const y0 = yLast - (L.lines.length - 1) * lineH;
    const pad = HUD.subtitlePadPx * this.scale;
    if (this.bgOpacity > 0) {
      ctx.globalAlpha = this.bgOpacity;
      ctx.fillStyle = PAPER_BONE;
      ctx.fillRect(x0 - markW - pad, y0 - size - pad, L.width + markW + pad * 2, (L.lines.length - 1) * lineH + size + pad * 2 + size * 0.35);
      ctx.globalAlpha = 1;
    }
    if (sub.mark) drawInk(ctx, markStrokes(sub.mark, x0 - markW * 0.55, y0 - size * 0.45, HUD.markSizePx * this.scale), { color: markColour(sub.mark), weight: HUD.textWeight * this.scale, seed: `mark-${sub.mark}` });
    L.lines.forEach((line, i) => {
      const y = y0 + i * lineH;
      if (i === 0) {
        const name = line.slice(0, L.nameChars);
        const w = drawText(ctx, 'simplex', name, x0, y, size, { color: UI_INK, weight: HUD.speakerWeight * this.scale, seed: `sub-name-${sub.id}` });
        drawText(ctx, 'simplex', line.slice(L.nameChars), x0 + w, y, size, { color: UI_INK, weight: HUD.textWeight * this.scale, seed: `sub-${sub.id}-0` });
      } else {
        drawText(ctx, 'simplex', line, x0, y, size, { color: UI_INK, weight: HUD.textWeight * this.scale, seed: `sub-${sub.id}-${i}` });
      }
    });
  }

  private drawPrompt(): void {
    if (!this.prompt) return;
    const ctx = this.ctx;
    const font = getFont('simplex');
    const size = HUD.promptSizePx * this.scale;
    const cx = this.cssW / 2, cy = this.cssH / 2 + HUD.promptOffsetPx;
    /* The key is named with the verb, so the keyboard alone is enough (and the gamepad's button). */
    const label = `[${PROMPT_KEYS[this.device]}]  ${this.prompt.verb}`;
    const w = measureText(font, label, size);
    ctx.globalAlpha = this.bgOpacity;
    ctx.fillStyle = PAPER_BONE;
    ctx.fillRect(cx - w / 2 - 6, cy - size - 5, w + 12, size + 11);
    ctx.globalAlpha = 1;
    drawText(ctx, 'simplex', label, cx - w / 2, cy, size, { color: UI_INK, weight: HUD.textWeight, seed: `prompt-${this.prompt.verb}` });
    if (this.prompt.holdS > 0 || this.hold !== null) {
      const r = HUD.holdRingRadiusPx * this.scale;
      const ry = cy + size + r * 0.6;
      drawInk(ctx, [arcStroke(cx, ry, r, 0, TAU, 32)], { color: UI_INK, weight: 0.6, seed: 'hold-ring-guide' });
      const p = this.hold ?? 0;
      if (p > 0) drawInk(ctx, [arcStroke(cx, ry, r, -Math.PI / 2, -Math.PI / 2 + TAU * p, Math.max(2, Math.ceil(40 * p)))], { color: UI_INK, weight: 2.4, seed: 'hold-ring' });
    }
  }

  private drawBattery(): void {
    const B = HUD.batteryNeedle;
    const since = this.nowS - this.battery.shownAt;
    const alpha = this.battery.on ? 1 : since < B.showS ? 1 : since < B.showS + B.fadeS ? 1 - (since - B.showS) / B.fadeS : 0;
    if (alpha <= 0) return;
    const ctx = this.ctx;
    ctx.globalAlpha = alpha;
    const cx = B.x, cy = this.cssH - B.y;
    const sweep = (B.sweepDeg * Math.PI) / 180;
    const a0 = -Math.PI / 2 - sweep / 2, a1 = -Math.PI / 2 + sweep / 2;
    const style = (seed: string, weight = 1.2): { color: string; weight: number; seed: string } => ({ color: UI_INK, weight, seed });
    drawInk(ctx, [arcStroke(cx, cy, B.r, a0, a1, 20)], style('batt-arc'));
    const ticks: Stroke[] = [];
    for (let i = 0; i <= 4; i++) {
      const a = a0 + (a1 - a0) * (i / 4);
      const inner = i % 2 === 0 ? B.r * 0.78 : B.r * 0.86;
      ticks.push([[cx + Math.cos(a) * inner, cy + Math.sin(a) * inner], [cx + Math.cos(a) * B.r, cy + Math.sin(a) * B.r]]);
    }
    drawInk(ctx, ticks, style('batt-ticks', 1));
    drawText(ctx, 'simplex', 'E', cx + Math.cos(a0) * B.r * 1.28 - 4, cy + Math.sin(a0) * B.r * 1.28 + 4, 8, style('batt-e', 1));
    drawText(ctx, 'simplex', 'F', cx + Math.cos(a1) * B.r * 1.28 - 3, cy + Math.sin(a1) * B.r * 1.28 + 4, 8, style('batt-f', 1));
    /* A D-cell drawn under the pivot. */
    const bw = B.r * 0.5, bh = B.r * 0.22, by = cy + B.r * 0.18;
    drawInk(ctx, [[[cx - bw / 2, by - bh / 2], [cx + bw / 2, by - bh / 2], [cx + bw / 2, by + bh / 2], [cx - bw / 2, by + bh / 2], [cx - bw / 2, by - bh / 2]], [[cx + bw / 2, by - bh * 0.25], [cx + bw / 2 + 3, by - bh * 0.25], [cx + bw / 2 + 3, by + bh * 0.25], [cx + bw / 2, by + bh * 0.25]]], style('batt-cell', 1));
    const a = a0 + (a1 - a0) * (this.battery.level / 100);
    drawInk(ctx, [[[cx, cy], [cx + Math.cos(a) * B.r * 0.92, cy + Math.sin(a) * B.r * 0.92]]], style('batt-needle', 2));
    ctx.fillStyle = UI_INK;
    ctx.beginPath();
    ctx.arc(cx, cy, 2.2, 0, TAU);
    ctx.fill();
    ctx.globalAlpha = 1;
  }

  private drawOffer(): void {
    if (!this.offer) return;
    const ctx = this.ctx;
    const font = getFont('simplex');
    const size = HUD.offerSizePx * this.scale;
    const maxW = this.cssW * 0.5;
    const lines = wrapText(font, this.offer.spec.text, size, maxW);
    const choice = `${this.offer.spec.acceptLabel}      ${this.offer.spec.declineLabel}`;
    const lineH = size * 1.7;
    const w = Math.max(...lines.map((l) => measureText(font, l, size)), measureText(font, choice, size));
    const x = (this.cssW - w) / 2, y = this.cssH * 0.3;
    ctx.globalAlpha = Math.max(0.75, this.bgOpacity);
    ctx.fillStyle = PAPER_BONE;
    ctx.fillRect(x - 18, y - size - 16, w + 36, lineH * (lines.length + 1) + 26);
    ctx.globalAlpha = 1;
    lines.forEach((l, i) => drawText(ctx, 'simplex', l, x, y + i * lineH, size, { color: UI_INK, weight: HUD.textWeight, seed: `offer-${i}` }));
    drawText(ctx, 'simplex', choice, x, y + lines.length * lineH + 4, size, { color: UI_INK, weight: HUD.speakerWeight, seed: 'offer-choice' });
  }

  private drawCard(): void {
    const c = this.card!;
    const ctx = this.ctx;
    const teach = c.spec.kind === 'teach';
    if (teach) {
      ctx.globalAlpha = HUD.teach.opacity;
      ctx.fillStyle = PAPER_BONE;
      ctx.fillRect(0, this.cssH * HUD.teach.bandTop, this.cssW, this.cssH * HUD.teach.bandHeight);
      ctx.globalAlpha = 1;
    } else fillPaper(ctx, this.cssW, this.cssH);
    if (c.spec.kind === 'lost-thread') this.drawTear(c.start);
    const lines = c.spec.lines ?? [];
    if (lines.length === 0) return;
    const size = HUD.card.textSizePx * this.scale;
    const font = getFont('script');
    const lineH = size * 2;
    let budget = (this.nowS - c.start) * HUD.card.writeCps;
    const mid = teach ? this.cssH * (HUD.teach.bandTop + HUD.teach.bandHeight / 2) : this.cssH / 2;
    const y0 = mid - ((lines.length - 1) * lineH) / 2;
    lines.forEach((line, i) => {
      if (budget <= 0) return;
      const w = measureText(font, line, size);
      const p = Math.min(1, budget / Math.max(1, line.length));
      drawText(ctx, 'script', line, (this.cssW - w) / 2, y0 + i * lineH, size, { color: UI_INK, weight: HUD.speakerWeight, seed: `card-${i}` }, p);
      budget -= line.length;
    });
  }

  /** The "lost thread" tear: the image rips along a ragged line and the paper fills with
      static, as if the pen lost the thread. Seeded, so it is the same tear every time. */
  private drawTear(start: number): void {
    const ctx = this.ctx;
    const rng = stream('hud-lost-thread');
    const W = this.cssW, H = this.cssH;
    const scribbles: Stroke[] = [];
    for (let i = 0; i < HUD.card.scribbleLines; i++) {
      let x = rng.range(-0.1, 1.1) * W, y = rng.range(0, 1) * H;
      const s: Stroke = [[x, y]];
      const steps = rng.int(6, 16);
      let dir = rng.range(0, TAU);
      for (let k = 0; k < steps; k++) {
        dir += rng.range(-1.6, 1.6);
        const len = rng.range(0.01, 0.05) * W;
        x += Math.cos(dir) * len;
        y += Math.sin(dir) * len;
        s.push([x, y]);
      }
      scribbles.push(s);
    }
    /* Boil the static on twos, as the ink does (§5). */
    const boil = Math.floor((this.nowS - start) * 6);
    drawInk(ctx, scribbles, { color: UI_INK, weight: 1.1, seed: `tear-static-${boil % 3}`, wobble: 2.5 });
    const tear: Stroke = [];
    for (let i = 0; i <= 48; i++) tear.push([(i / 48) * W, H * 0.46 + (i / 48 - 0.5) * H * 0.18 + rng.range(-1, 1) * H * 0.025]);
    drawInk(ctx, [tear], { color: UI_INK, weight: 4, seed: 'tear-edge', wobble: 1.5 });
    const shade: Stroke[] = [];
    for (let i = 0; i < 90; i++) {
      const t = i / 90;
      const p = tear[Math.min(48, Math.round(t * 48))]!;
      shade.push([[p[0], p[1] + 3], [p[0] - 9, p[1] + 3 + rng.range(10, 26)]]);
    }
    drawInk(ctx, shade, { color: UI_INK, weight: 1, seed: 'tear-hatch' });
  }
}
