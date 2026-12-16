/* The one ink-drawn page an unsupported browser sees (§10). It names the requirement and what
   was found. The same words go into a live region for screen readers. Drawn with a 2D canvas,
   since this page must work exactly where WebGPU does not. */

import { MIN_CHROME_MAJOR, UI_INK } from '../core/tuning';
import { fillPaper } from '../render/ink/paper';
import { drawText, getFont, measureText, wrapText } from '../text/hershey-render';

export function showUnsupported(canvas: HTMLCanvasElement, live: HTMLElement, problems: string[]): void {
  const requirement = `Echoes of the Fallen needs desktop Google Chrome ${MIN_CHROME_MAJOR} or later, with WebGPU.`;
  live.textContent = `${requirement} ${problems.join(' ')}`;

  const ctx = canvas.getContext('2d');
  if (!ctx) return;
  const draw = (): void => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const vw = window.innerWidth, vh = window.innerHeight;
    canvas.width = Math.round(vw * dpr);
    canvas.height = Math.round(vh * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    fillPaper(ctx, vw, vh);
    const W = Math.min(vw - 48, 760);
    const u = W / 760;
    const x0 = (vw - W) / 2;
    let y = Math.max(40, vh / 2 - 120 * u);
    const title = 'ECHOES OF THE FALLEN';
    const ts = 30 * u;
    drawText(ctx, 'triplex', title, x0 + (W - measureText(getFont('triplex'), title, ts)) / 2, y, ts,
      { color: UI_INK, weight: 2.6 * u, seed: 'unsupported-title' });
    y += 56 * u;
    const simplex = getFont('simplex');
    const body = 15 * u;
    for (const [i, line] of wrapText(simplex, requirement, body, W).entries()) {
      drawText(ctx, 'simplex', line, x0, y, body, { color: UI_INK, weight: 1.5 * u, seed: `req-${i}` });
      y += body * 1.8;
    }
    y += 12 * u;
    const small = 12 * u;
    for (const [i, line] of problems.flatMap((p) => wrapText(simplex, p, small, W)).entries()) {
      drawText(ctx, 'simplex', line, x0, y, small, { color: UI_INK, weight: 1.15 * u, seed: `problem-${i}` });
      y += small * 1.8;
    }
  };
  draw();
  window.addEventListener('resize', draw);
}
