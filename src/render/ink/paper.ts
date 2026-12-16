/* Procedural paper (§5 ink pipeline step 8): fibres, grain and a faint vignette, generated once
   at load from the world seed. The same tile serves interface pages (consent form, unsupported
   page, journal) through the 2D canvas, and the 3D frame, where the ink pipeline uploads it once
   and multiplies it in screen space. This module stays free of three.js so the consent form
   never waits for the renderer chunk. */

import { stream } from '../../core/rng';
import { PAPER_BONE } from '../../core/tuning';

export const PAPER_VERSION = 1;
const TILE = 512;

function hexToRgb(hex: string): [number, number, number] {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

let tile: HTMLCanvasElement | null = null;

/** The paper tile, generated on first use and kept for the session. Seamless: fibres wrap. */
export function paperTile(): HTMLCanvasElement {
  if (tile) return tile;
  const rng = stream('paper-2d');
  const c = document.createElement('canvas');
  c.width = TILE;
  c.height = TILE;
  const ctx = c.getContext('2d');
  if (!ctx) throw new Error('paperTile: 2D canvas unavailable');

  const [r, g, b] = hexToRgb(PAPER_BONE);
  const img = ctx.createImageData(TILE, TILE);
  /* Grain: per-pixel luminance noise plus a low-frequency mottle so the sheet is not flat. */
  const mottle = new Float32Array(17 * 17);
  for (let i = 0; i < mottle.length; i++) mottle[i] = rng.range(-6, 6);
  const mot = (x: number, y: number): number => {
    const gx = (x / TILE) * 16, gy = (y / TILE) * 16;
    const x0 = Math.floor(gx), y0 = Math.floor(gy);
    const tx = gx - x0, ty = gy - y0;
    const at = (i: number, j: number): number => mottle[(j % 16) * 17 + (i % 16)] ?? 0;
    const top = at(x0, y0) * (1 - tx) + at(x0 + 1, y0) * tx;
    const bot = at(x0, y0 + 1) * (1 - tx) + at(x0 + 1, y0 + 1) * tx;
    return top * (1 - ty) + bot * ty;
  };
  for (let y = 0; y < TILE; y++) {
    for (let x = 0; x < TILE; x++) {
      const n = rng.range(-7, 7) + mot(x, y);
      const o = (y * TILE + x) * 4;
      img.data[o] = r + n;
      img.data[o + 1] = g + n;
      img.data[o + 2] = b + n * 1.1;
      img.data[o + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);

  /* Fibres: short, slightly curved strokes, a few dark and most light, drawn with wrap-around. */
  for (let i = 0; i < 900; i++) {
    const x = rng.range(0, TILE);
    const y = rng.range(0, TILE);
    const len = rng.range(4, 22);
    const ang = rng.range(0, Math.PI * 2);
    const bend = rng.range(-0.6, 0.6);
    const dark = rng.next() < 0.3;
    ctx.strokeStyle = dark ? 'rgba(90,75,55,0.10)' : 'rgba(255,252,240,0.35)';
    ctx.lineWidth = rng.range(0.4, 1.1);
    for (const dx of [-TILE, 0, TILE]) {
      for (const dy of [-TILE, 0, TILE]) {
        const sx = x + dx, sy = y + dy;
        const ex = sx + Math.cos(ang) * len, ey = sy + Math.sin(ang) * len;
        if (Math.max(sx, ex) < -2 || Math.min(sx, ex) > TILE + 2) continue;
        if (Math.max(sy, ey) < -2 || Math.min(sy, ey) > TILE + 2) continue;
        ctx.beginPath();
        ctx.moveTo(sx, sy);
        ctx.quadraticCurveTo(
          (sx + ex) / 2 + Math.cos(ang + Math.PI / 2) * bend * len,
          (sy + ey) / 2 + Math.sin(ang + Math.PI / 2) * bend * len,
          ex, ey,
        );
        ctx.stroke();
      }
    }
  }
  tile = c;
  return c;
}

/** Fills the whole canvas (in CSS pixels) with paper and a faint vignette. */
export function fillPaper(ctx: CanvasRenderingContext2D, width: number, height: number): void {
  const pattern = ctx.createPattern(paperTile(), 'repeat');
  if (pattern) {
    ctx.fillStyle = pattern;
  } else {
    ctx.fillStyle = PAPER_BONE;
  }
  ctx.fillRect(0, 0, width, height);
  const v = ctx.createRadialGradient(
    width / 2, height / 2, Math.min(width, height) * 0.35,
    width / 2, height / 2, Math.hypot(width, height) * 0.6,
  );
  v.addColorStop(0, 'rgba(60,45,25,0)');
  v.addColorStop(1, 'rgba(60,45,25,0.22)');
  ctx.fillStyle = v;
  ctx.fillRect(0, 0, width, height);
}

