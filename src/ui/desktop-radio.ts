/* SQ-02, the desktop radio (§9 meta feature, §13 "the four relay towers"). Once the signal is
   complete, Maren can take the guard's portable radio "with her": the player is offered a small
   always-on-top window (Document Picture-in-Picture) that keeps playing Ashmoor's broadcast
   while they play. Honesty rules (§9): it opens only from the offer that says what it is, it is
   plainly a radio drawn in the game's ink, it has an Off button, closing it turns it off, and it
   never shows a notification or asks for anything. */

import { DESKTOP_RADIO as D, PAPER_BONE, UI_INK } from '../core/tuning';
import { drawText } from '../text/hershey-render';
import type { Radio, StationId } from '../audio/radio';

export const VERSION = 1;

interface PipWindowApi { requestWindow(opts: { width: number; height: number }): Promise<Window> }
const pipApi = (): PipWindowApi | null =>
  (window as unknown as { documentPictureInPicture?: PipWindowApi }).documentPictureInPicture ?? null;

/** True when this Chrome offers Document Picture-in-Picture. */
export const desktopRadioSupported = (): boolean => pipApi() !== null;

export class DesktopRadio {
  private win: Window | null = null;
  private timer = 0;
  /** Called when the window closes for any reason (Off, the window's close box, the game ending). */
  onClose: (() => void) | null = null;

  constructor(private readonly radio: Radio, private readonly station: StationId) {}

  get open(): boolean { return this.win !== null; }

  /** Must run inside a user gesture (the offer's Accept button). Resolves false if refused. */
  async show(): Promise<boolean> {
    const api = pipApi();
    if (!api || this.win) return false;
    let win: Window;
    try {
      win = await api.requestWindow({ width: D.widthPx, height: D.heightPx });
    } catch {
      return false;
    }
    this.win = win;
    const doc = win.document;
    doc.title = 'Portable radio';
    const style = doc.createElement('style');
    style.textContent = `html,body{margin:0;height:100%;background:${PAPER_BONE};overflow:hidden}
      canvas{display:block;width:100%;height:calc(100% - 44px)}
      button{position:absolute;right:${D.marginPx}px;bottom:10px;font:14px sans-serif;padding:4px 14px;
        background:${PAPER_BONE};color:${UI_INK};border:1.5px solid ${UI_INK};border-radius:3px;cursor:pointer}`;
    doc.head.append(style);
    const canvas = doc.createElement('canvas');
    const off = doc.createElement('button');
    off.type = 'button';
    off.textContent = 'Off';
    off.setAttribute('aria-label', 'Turn the desktop radio off and close it');
    const live = doc.createElement('div');
    live.setAttribute('aria-live', 'polite');
    live.style.cssText = 'position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)';
    doc.body.append(canvas, off, live);
    off.addEventListener('click', () => this.close());
    win.addEventListener('pagehide', () => this.closed());
    this.radio.setPower(true);
    let lastLine = '';
    const draw = (): void => {
      const dpr = win.devicePixelRatio || 1;
      const w = canvas.clientWidth, h = canvas.clientHeight;
      canvas.width = Math.max(1, Math.round(w * dpr));
      canvas.height = Math.max(1, Math.round(h * dpr));
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.fillStyle = PAPER_BONE;
      ctx.fillRect(0, 0, w, h);
      drawText(ctx, 'simplex', 'ASHMOOR RELAY - 1610 kHz', D.marginPx, D.marginPx + D.titlePx, D.titlePx, { color: UI_INK, weight: 1.6, seed: 'pip-title' });
      const line = this.radio.nowPlaying(this.station);
      const text = line ? line.text : '(carrier hiss)';
      const words = text.split(' ');
      let row = '', y = D.marginPx + D.titlePx * 2.6;
      const maxW = w - D.marginPx * 2, charW = D.textPx * 0.62;
      for (const word of words) {
        if ((row + ' ' + word).length * charW > maxW && row) {
          drawText(ctx, 'simplex', row, D.marginPx, y, D.textPx, { color: UI_INK, weight: 1.1, seed: `pip-${row}` });
          row = word; y += D.textPx * 1.7;
        } else row = row ? `${row} ${word}` : word;
      }
      if (row) drawText(ctx, 'simplex', row, D.marginPx, y, D.textPx, { color: UI_INK, weight: 1.1, seed: `pip-${row}` });
      if (text !== lastLine) { live.textContent = text; lastLine = text; }
    };
    draw();
    this.timer = win.setInterval(draw, D.redrawS * 1000);
    return true;
  }

  /** The Off switch. */
  close(): void {
    this.win?.close();
    this.closed();
  }

  private closed(): void {
    if (!this.win) return;
    this.win.clearInterval(this.timer);
    this.win = null;
    this.radio.setPower(false);
    this.onClose?.();
  }
}
