/* The haunted tab (§9 feature 2): switch away and this tab's title becomes 'They remember you'
   and its icon becomes an eye; come back and something in the room has moved. It never touches
   history or the back button, reads nothing, and has its own line on the consent form (its off
   switch). The eye is drawn at run time on a canvas. */

import { HAUNTED_TAB as H, PAPER_BONE, UI_INK } from '../../core/tuning';

export const VERSION = 1;

/** The eye icon as a PNG data URL (drawn, not loaded). */
export function eyeIcon(px = H.faviconPx): string {
  const c = document.createElement('canvas');
  c.width = c.height = px;
  const g = c.getContext('2d');
  if (!g) return '';
  const m = px / 2;
  g.fillStyle = PAPER_BONE;
  g.fillRect(0, 0, px, px);
  g.strokeStyle = UI_INK;
  g.lineWidth = px * 0.07;
  g.beginPath();
  g.moveTo(px * 0.06, m);
  g.quadraticCurveTo(m, px * 0.12, px * 0.94, m);
  g.quadraticCurveTo(m, px * 0.88, px * 0.06, m);
  g.stroke();
  g.fillStyle = UI_INK;
  g.beginPath();
  g.arc(m, m, px * 0.17, 0, Math.PI * 2);
  g.fill();
  return c.toDataURL('image/png');
}

export class HauntedTab {
  private savedTitle = document.title;
  private savedIcon: string | null = null;
  private link: HTMLLinkElement | null = null;
  private hiddenAt = 0;
  private readonly onVis = (): void => this.visibility();
  /** How many times the tab has been haunted (evidence). */
  hauntings = 0;

  constructor(private enabled: boolean, private readonly onReturn: (hiddenS: number) => void) {
    document.addEventListener('visibilitychange', this.onVis);
  }

  setEnabled(on: boolean): void {
    this.enabled = on;
    if (!on) this.restore();
  }

  private visibility(): void {
    if (!this.enabled) return;
    if (document.visibilityState === 'hidden') {
      this.hiddenAt = performance.now();
      this.savedTitle = document.title;
      let link = document.querySelector<HTMLLinkElement>('link[rel="icon"]');
      this.savedIcon = link?.href ?? null;
      if (!link) { link = document.createElement('link'); link.rel = 'icon'; document.head.appendChild(link); }
      this.link = link;
      link.href = eyeIcon();
      document.title = H.title;
      this.hauntings++;
    } else {
      const s = (performance.now() - this.hiddenAt) / 1000;
      this.restore();
      if (s >= H.minHiddenS) this.onReturn(s);
    }
  }

  private restore(): void {
    if (document.title === H.title) document.title = this.savedTitle;
    if (this.link) {
      if (this.savedIcon) this.link.href = this.savedIcon;
      else this.link.remove();
      this.link = null;
    }
  }

  dispose(): void {
    this.restore();
    document.removeEventListener('visibilitychange', this.onVis);
  }
}
