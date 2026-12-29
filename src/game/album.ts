/** Every photo she has taken, developed, with a line about what it did. Kept in the browser. */
export interface Print {
  src: string;
  text: string;
  at: string;
}
const KEY = 'echoes.album.1',
  MOST = 24;
export class Album {
  prints: Print[] = [];
  onChange: () => void = () => {};
  constructor() {
    try {
      const l = JSON.parse(localStorage.getItem(KEY) ?? '[]') as Print[];
      if (Array.isArray(l)) this.prints = l.filter((p) => typeof p?.src === 'string' && p.src.startsWith('data:image/jpeg'));
    } catch {
      /* unreadable: start with an empty album */
    }
  }
  add(src: string, text: string, seconds: number): Print {
    const p = { src, text, at: `${Math.floor(seconds / 60)}:${String(Math.floor(seconds % 60)).padStart(2, '0')}` };
    this.prints.unshift(p);
    this.prints.length = Math.min(this.prints.length, MOST);
    this.store();
    this.onChange();
    return p;
  }
  clear(): void {
    this.prints = [];
    this.store();
    this.onChange();
  }
  private store(): void {
    for (let n = this.prints.length; n >= 0; n -= 4) {
      try {
        localStorage.setItem(KEY, JSON.stringify(this.prints.slice(0, n)));
        return;
      } catch {
        /* full: keep fewer */
      }
    }
  }
}
