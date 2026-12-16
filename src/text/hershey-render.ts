/* Hershey stroke lettering (§5 "Lettering"): parse the embedded .jhf data, lay out text,
   and draw it as pen strokes with uneven ink pressure and a slight hand wobble.
   No font files are used anywhere: every letter on screen is a pen path from this module. */

import { HERSHEY_SCRIPT, HERSHEY_SIMPLEX, HERSHEY_TRIPLEX } from './hershey-data';
import { ValueNoise1D, stream } from '../core/rng';

export type FontName = 'simplex' | 'script' | 'triplex';

export interface Glyph {
  left: number;
  right: number;
  /** Polylines in glyph units (y grows downward, baseline at y = 9). */
  strokes: Array<Array<[number, number]>>;
}

export interface HersheyFont {
  name: FontName;
  glyphs: Glyph[];
}

const R = 'R'.charCodeAt(0);
/** Glyph units from cap top (-12) to baseline (+9) in the Hershey roman sets. */
export const CAP_UNITS = 21;
export const BASELINE_Y = 9;

export function parseGlyph(line: string): Glyph {
  const count = parseInt(line.slice(5, 8), 10);
  const data = line.slice(8);
  if (Number.isNaN(count) || data.length !== count * 2) {
    throw new Error(`parseGlyph: malformed line "${line.slice(0, 12)}"`);
  }
  const left = data.charCodeAt(0) - R;
  const right = data.charCodeAt(1) - R;
  const strokes: Glyph['strokes'] = [];
  let current: Array<[number, number]> = [];
  for (let i = 2; i < data.length; i += 2) {
    if (data[i] === ' ' && data[i + 1] === 'R') {
      if (current.length > 0) strokes.push(current);
      current = [];
      continue;
    }
    current.push([data.charCodeAt(i) - R, data.charCodeAt(i + 1) - R]);
  }
  if (current.length > 0) strokes.push(current);
  return { left, right, strokes };
}

const cache = new Map<FontName, HersheyFont>();
const SOURCES: Record<FontName, readonly string[]> = {
  simplex: HERSHEY_SIMPLEX,
  script: HERSHEY_SCRIPT,
  triplex: HERSHEY_TRIPLEX,
};

export function getFont(name: FontName): HersheyFont {
  let font = cache.get(name);
  if (!font) {
    font = { name, glyphs: SOURCES[name].map(parseGlyph) };
    cache.set(name, font);
  }
  return font;
}

function glyphFor(font: HersheyFont, ch: string): Glyph {
  const code = ch.charCodeAt(0);
  const g = code >= 32 && code < 128 ? font.glyphs[code - 32] : undefined;
  return g ?? (font.glyphs['?'.charCodeAt(0) - 32] as Glyph);
}

/** Width in pixels of `text` drawn with cap height `size`. */
export function measureText(font: HersheyFont, text: string, size: number): number {
  const scale = size / CAP_UNITS;
  let w = 0;
  for (const ch of text) {
    const g = glyphFor(font, ch);
    w += (g.right - g.left) * scale;
  }
  return w;
}

/** Greedy word wrap to `maxWidth` pixels. */
export function wrapText(font: HersheyFont, text: string, size: number, maxWidth: number): string[] {
  const words = text.split(/\s+/).filter(Boolean);
  const lines: string[] = [];
  let line = '';
  for (const word of words) {
    const candidate = line ? `${line} ${word}` : word;
    if (line && measureText(font, candidate, size) > maxWidth) {
      lines.push(line);
      line = word;
    } else {
      line = candidate;
    }
  }
  if (line) lines.push(line);
  return lines;
}

export type Stroke = Array<[number, number]>;

/** Absolute pen paths for `text` with its baseline at (x, y). */
export function textStrokes(font: HersheyFont, text: string, x: number, y: number, size: number): Stroke[] {
  const scale = size / CAP_UNITS;
  const out: Stroke[] = [];
  let pen = x;
  for (const ch of text) {
    const g = glyphFor(font, ch);
    const ox = pen - g.left * scale;
    for (const s of g.strokes) {
      out.push(s.map(([gx, gy]) => [ox + gx * scale, y + (gy - BASELINE_Y) * scale]));
    }
    pen += (g.right - g.left) * scale;
  }
  return out;
}

export interface InkStyle {
  color: string;
  /** Mean line width in CSS pixels. */
  weight: number;
  /** Seed name for this item's pressure and wobble, so redraws are identical. */
  seed: string;
  /** Wobble amplitude in CSS pixels (§5 hand wobble is about 1 px). */
  wobble?: number;
}

/** Total polyline length, used to write strokes on progressively. */
export function strokesLength(strokes: Stroke[]): number {
  let total = 0;
  for (const s of strokes) {
    for (let i = 1; i < s.length; i++) {
      const a = s[i - 1] as [number, number];
      const b = s[i] as [number, number];
      total += Math.hypot(b[0] - a[0], b[1] - a[1]);
    }
  }
  return total;
}

/** Draws strokes as ink. `progress` in [0, 1] draws only that fraction of the total length,
    in pen order, so text can be written on stroke by stroke. */
export function drawInk(ctx: CanvasRenderingContext2D, strokes: Stroke[], style: InkStyle, progress = 1): void {
  const rng = stream(`ink:${style.seed}`);
  const pressure = new ValueNoise1D(rng, 128);
  const wobX = new ValueNoise1D(rng, 128);
  const wobY = new ValueNoise1D(rng, 128);
  const wob = style.wobble ?? 0.6;
  const budget = progress >= 1 ? Infinity : strokesLength(strokes) * Math.max(0, progress);
  let travelled = 0;
  ctx.strokeStyle = style.color;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  const jitter = (p: [number, number], t: number): [number, number] => [
    p[0] + (wobX.sample(t * 0.04) - 0.5) * 2 * wob,
    p[1] + (wobY.sample(t * 0.04 + 50) - 0.5) * 2 * wob,
  ];
  for (const s of strokes) {
    if (s.length === 1) {
      const p = s[0] as [number, number];
      ctx.fillStyle = style.color;
      ctx.beginPath();
      ctx.arc(p[0], p[1], style.weight * 0.5, 0, Math.PI * 2);
      ctx.fill();
      continue;
    }
    for (let i = 1; i < s.length; i++) {
      const a = s[i - 1] as [number, number];
      const b = s[i] as [number, number];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (travelled >= budget) return;
      const frac = Math.min(1, (budget - travelled) / (len || 1));
      const end: [number, number] = [a[0] + (b[0] - a[0]) * frac, a[1] + (b[1] - a[1]) * frac];
      const w = style.weight * (0.72 + 0.56 * pressure.sample(travelled * 0.08));
      const pa = jitter(a, travelled);
      const pb = jitter(end, travelled + len * frac);
      ctx.lineWidth = Math.max(0.5, w);
      ctx.beginPath();
      ctx.moveTo(pa[0], pa[1]);
      ctx.lineTo(pb[0], pb[1]);
      ctx.stroke();
      travelled += len;
    }
  }
}

/** Convenience: draw a line of text in ink with its baseline at (x, y). */
export function drawText(
  ctx: CanvasRenderingContext2D,
  fontName: FontName,
  text: string,
  x: number,
  y: number,
  size: number,
  style: InkStyle,
  progress = 1,
): number {
  const font = getFont(fontName);
  drawInk(ctx, textStrokes(font, text, x, y, size), style, progress);
  return measureText(font, text, size);
}

/** A hand-ruled straight line: a two-point stroke drawn with wobble and pressure. */
export function drawRule(
  ctx: CanvasRenderingContext2D,
  x0: number, y0: number, x1: number, y1: number,
  style: InkStyle,
): void {
  const steps = Math.max(2, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 6));
  const pts: Stroke = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    pts.push([x0 + (x1 - x0) * t, y0 + (y1 - y0) * t]);
  }
  drawInk(ctx, [pts], style);
}
