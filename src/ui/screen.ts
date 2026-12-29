import type { Sound, Voice } from '../audio/sound';
import type { Album, Print } from '../game/album';
import { unwear, type Quality } from '../render/tier';
export interface Settings {
  master: number;
  music: number;
  letters: number;
  speed: number;
  sens: number;
  invert: boolean;
  toggle: boolean;
  calm: boolean;
  /** auto: the test at the start decides */ quality: 'auto' | Quality;
  /** the player has chosen the quality */ picked: boolean;
  grain: boolean;
}
export const DEFAULTS: Settings = {
  master: 0.9,
  music: 0.8,
  letters: 0.7,
  speed: 1,
  sens: 1,
  invert: false,
  toggle: false,
  calm: false,
  quality: 'auto',
  picked: false,
  grain: true,
};
export interface Line {
  who: Voice;
  name: string;
  text: string;
  pos?: readonly [number, number, number];
  wrong?: boolean;
  after?: () => void;
  hold?: number;
}
const $ = <T extends HTMLElement>(id: string): T => {
  const e = document.getElementById(id);
  if (!e) throw new Error(`missing #${id}`);
  return e as T;
};
export function readSettings(): Settings {
  let saved: Partial<Settings> = {};
  try {
    saved = JSON.parse(localStorage.getItem('echoes.settings') ?? '{}') as Partial<Settings>;
  } catch {
    /* unreadable settings: use the defaults */
  }
  const s = { ...DEFAULTS, ...saved };
  /* older versions wrote "high" for everybody */ if (!s.picked) s.quality = 'auto';
  return s;
}
/** Everything written on the screen. */
export class Screen {
  private queue: Line[] = [];
  private line: Line | null = null;
  private shown = 0;
  private wait = 0;
  private count = 0;
  private goalText = '';
  private hintT = 0;
  private promptText = '';
  private goalT = 0;
  onSettings: (s: Settings) => void = () => {};
  constructor(
    private sound: Sound,
    readonly settings: Settings,
    /** the level that was built */ private built: Quality,
  ) {}
  /** Something can be used now. */
  get asking(): boolean {
    return this.promptText !== '' && !this.promptText.startsWith('Film|');
  }
  say(...l: Line[]): void {
    this.queue.push(...l);
  }
  /** Something new happened: lines that are still waiting are out of date, and the present one is cut short. */
  interrupt(): void {
    this.queue = [];
    if (this.line) {
      if (this.shown < this.line.text.length) this.line = null;
      else this.wait = Math.min(this.wait, 0.25);
    }
  }
  hush(): void {
    this.queue = [];
    this.line = null;
    $('say').classList.remove('on');
  }
  get speaking(): Line | null {
    return this.line && this.shown < this.line.text.length ? this.line : null;
  }
  get busy(): boolean {
    return !!this.line || this.queue.length > 0;
  }
  skip(): boolean {
    if (!this.line) return false;
    if (this.shown < this.line.text.length) this.reveal(this.line.text.length);
    else this.wait = 0;
    return true;
  }
  private reveal(n: number): void {
    this.shown = n;
    const t = this.line!.text;
    $('said').textContent = t.slice(0, n);
    $('unsaid').textContent = t.slice(n);
  }
  goal(t: string): void {
    if (t === this.goalText) return;
    this.goalText = t;
    const g = $('goal');
    g.textContent = t;
    g.classList.remove('new');
    void g.offsetWidth;
    g.classList.toggle('on', !!t);
    g.classList.add('new');
    this.goalT = 7;
  }
  remind(): void {
    this.goalT = 5;
    $('goal').classList.add('on');
  }
  prompt(key: string, t: string): void {
    const s = t ? `${key}|${t}` : '';
    if (s === this.promptText) return;
    this.promptText = s;
    const p = $('prompt');
    p.classList.toggle('on', !!t);
    if (t) ((p.innerHTML = `<kbd>${key}</kbd><span></span>`), (p.querySelector('span')!.textContent = t));
  }
  hint(keys: string, t: string, sec = 7): void {
    const h = $('hint');
    h.innerHTML = `${keys
      .split('+')
      .map((k) => `<kbd>${k}</kbd>`)
      .join('')}<span></span>`;
    h.querySelector('span')!.textContent = t;
    h.classList.add('on');
    this.hintT = sec;
  }
  clearHint(): void {
    this.hintT = 0;
    $('hint').classList.remove('on');
  }
  /** Six frames of the roll in the camera: full or used. */
  private frames(left: number): string {
    return Array.from({ length: 6 }, (_, i) => `<i class="${i < left ? 'f' : 'u'}"></i>`).join('');
  }
  finder(on: boolean, shots: number): void {
    const f = $('finder');
    f.classList.toggle('on', on);
    if (!on) return;
    const s = String(shots);
    if ($('shots').dataset['n'] !== s) {
      $('shots').dataset['n'] = s;
      $('shots').innerHTML = this.frames(shots);
      $('left').textContent = shots ? `${shots} ${shots === 1 ? 'photo' : 'photos'} left` : 'Roll is empty';
    }
  }
  private filmKey = '';
  /** The film counter: the roll in the camera, and the spare rolls she carries. */
  film(f: { left: number; rolls: number; loading: number } | null): void {
    const e = $('film');
    e.classList.toggle('on', !!f);
    if (!f) return;
    const k = `${f.left}|${f.rolls}|${Math.round(f.loading * 12)}`;
    if (k === this.filmKey) return;
    const was = this.filmKey;
    this.filmKey = k;
    const full = f.loading > 0 ? Math.floor((1 - f.loading) * 6.99) : f.left;
    e.innerHTML = `<div class="roll${f.left === 0 && f.loading <= 0 ? ' empty' : ''}">${this.frames(full)}</div><div class="count"><b>${f.loading > 0 ? 'Loading' : f.left}</b> ${f.loading > 0 ? 'film' : f.left === 1 ? 'photo left' : 'photos left'}</div><div class="spare">${'<i></i>'.repeat(f.rolls)}<span>${f.rolls === 0 ? 'no spare roll' : f.rolls === 1 ? '1 spare roll' : `${f.rolls} spare rolls`}</span></div>`;
    if (was) {
      e.classList.remove('pulse');
      void e.offsetWidth;
      e.classList.add('pulse');
    }
  }
  /** Paints every part of the screen once behind the loading picture: the first painting of some of them takes a quarter of a second. */
  async warm(): Promise<void> {
    const blank = document.createElement('canvas');
    blank.width = 48;
    blank.height = 32;
    const p = { src: blank.toDataURL('image/jpeg'), text: 'Nothing changed.', at: '0:00' } as Print;
    const two = (): Promise<void> =>
      new Promise((r) => {
        const t = setTimeout(r, 400);
        requestAnimationFrame(() =>
          requestAnimationFrame(() => {
            clearTimeout(t);
            r();
          }),
        );
      });
    const hud = $('hud');
    hud.style.transition = 'none';
    hud.style.opacity = '0.02';
    this.finder(true, 3);
    this.film({ left: 0, rolls: 2, loading: 0 });
    this.dot(true, true);
    this.hint('E+R', 'Ready');
    this.prompt('E', 'Ready');
    this.print(p);
    await two();
    await new Promise((r) => setTimeout(r, 120));
    this.finder(true, 6);
    await two();
    this.finder(false, 0);
    this.film(null);
    this.dot(false);
    this.clearHint();
    this.prompt('', '');
    this.noPrint();
    this.filmKey = '';
    hud.style.opacity = '';
    hud.style.transition = '';
  }
  private printT = 0;
  /** The photo she just took slides in, developed, with what it did. */
  print(p: Print): void {
    const e = $('print');
    e.innerHTML = `<img alt=""><span></span>`;
    e.querySelector('img')!.src = p.src;
    e.querySelector('span')!.textContent = p.text;
    e.classList.remove('on');
    void e.offsetWidth;
    e.classList.add('on');
    this.printT = 5;
  }
  noPrint(): void {
    this.printT = 0;
    $('print').classList.remove('on');
  }
  /** The album: all photos, the newest first. */
  album(a: Album, back: () => void): void {
    const g = $('prints'),
      big = $('big');
    g.innerHTML = '';
    big.hidden = true;
    $('noprints').hidden = a.prints.length > 0;
    $('albumback').onclick = back;
    for (const p of a.prints) {
      const b = document.createElement('button'),
        i = document.createElement('img'),
        t = document.createElement('span');
      i.src = p.src;
      i.alt = p.text;
      t.textContent = p.text;
      b.append(i, t);
      b.onclick = () => {
        big.hidden = false;
        big.innerHTML = '<img alt=""><span></span>';
        big.querySelector('img')!.src = p.src;
        big.querySelector('span')!.textContent = `${p.text}  (${p.at} into the night)`;
      };
      g.append(b);
    }
    big.onclick = () => {
      big.hidden = true;
    };
  }
  marker(x: number, y: number, on: boolean, text = ''): void {
    const m = $('marker');
    m.classList.toggle('on', on);
    if (on) {
      m.style.transform = `translate(${x}px,${y}px)`;
      m.dataset['m'] = text;
    }
  }
  dot(on: boolean, aim = false): void {
    $('dot').classList.toggle('on', on);
    $('dot').classList.toggle('aim', aim);
  }
  fade(to: number, sec: number): void {
    const f = $('fade');
    f.style.transitionDuration = `${sec}s`;
    f.style.opacity = String(to);
  }
  /** alone: covers everything below it and takes the taps */
  card(html: string | null, alone = false): void {
    const c = $('card');
    c.classList.toggle('alone', alone);
    c.classList.toggle('on', html !== null);
    if (html !== null) c.innerHTML = html;
  }
  loading(f: number, text: string): void {
    $('bar').style.transform = `scaleX(${f})`;
    $('loadtext').textContent = text;
  }
  show(id: 'menu' | 'pause' | 'settings' | 'loading' | 'album' | null): void {
    for (const n of ['menu', 'pause', 'settings', 'loading', 'album']) $(n).classList.toggle('on', n === id);
    document.body.classList.toggle('playing', id === null);
  }
  update(dt: number): void {
    if (this.printT > 0 && (this.printT -= dt) <= 0) $('print').classList.remove('on');
    if (this.hintT > 0 && (this.hintT -= dt) <= 0) $('hint').classList.remove('on');
    if (this.goalT > 0 && (this.goalT -= dt) <= 0) $('goal').classList.remove('on');
    if (!this.line) {
      const n = this.queue.shift();
      if (!n) return;
      this.line = n;
      this.shown = 0;
      this.count = 0;
      this.wait = 0;
      $('who').textContent = n.name;
      $('say').dataset['voice'] = n.who;
      $('say').classList.add('on');
      this.reveal(0);
    }
    const l = this.line,
      T = l.text;
    if (this.shown < T.length) {
      /* Typed by hand: quick runs inside a word, a breath between words, a stop after a sentence. Fast or upset typing is louder. */
      this.wait -= dt;
      while (this.wait <= 0 && this.shown < T.length) {
        const ch = T[this.shown]!,
          last = this.shown === T.length - 1,
          letter = /[\p{L}\p{N}]/u.test(ch),
          same = this.shown > 0 && T[this.shown - 1]!.toLowerCase() === ch.toLowerCase();
        this.reveal(this.shown + 1);
        if (letter) this.count++;
        const gap =
          (/[.?!]/.test(ch)
            ? 0.36
            : /[,:;]/.test(ch)
              ? 0.19
              : ch === ' '
                ? 0.05 + Math.random() * 0.05
                : same
                  ? 0.055
                  : 0.026 + Math.random() * Math.random() * 0.06) / this.settings.speed;
        this.wait += gap;
        const loud = /[!]/.test(T) ? 0.3 : 0,
          force =
            0.32 +
            0.3 * Math.min(1, 0.03 / gap) +
            0.12 * (this.settings.speed - 1) +
            loud +
            (this.shown === 1 || /[A-Z]/.test(ch) ? 0.16 : 0) +
            Math.random() * 0.14;
        this.sound.letter(l.who, ch, {
          ...(l.pos ? { pos: l.pos } : {}),
          wrong: letter && !!l.wrong && this.count % 9 === 5,
          force,
          end: last && T.length > 30,
        });
      }
      if (this.shown >= T.length) this.wait = l.hold ?? 1.1 + T.length * 0.026;
    } else if ((this.wait -= dt) <= 0) {
      this.line = null;
      if (!this.queue.length) $('say').classList.remove('on');
      l.after?.();
    }
  }
  buildSettings(back: () => void): void {
    const box = $('fields'),
      s = this.settings,
      save = (): void => {
        try {
          localStorage.setItem('echoes.settings', JSON.stringify(s));
        } catch {
          /* private window: they last until the page is closed */
        }
        this.onSettings(s);
      };
    box.innerHTML = '';
    const row = (label: string, el: HTMLElement): void => {
      const l = document.createElement('label');
      const t = document.createElement('span');
      t.textContent = label;
      l.append(t, el);
      box.append(l);
    };
    const range = (label: string, k: 'master' | 'music' | 'letters' | 'speed' | 'sens', a: number, b: number): void => {
      const i = document.createElement('input');
      i.type = 'range';
      i.min = String(a);
      i.max = String(b);
      i.step = '0.05';
      i.value = String(s[k]);
      i.oninput = () => {
        s[k] = Number(i.value);
        save();
      };
      row(label, i);
    };
    const check = (label: string, k: 'invert' | 'toggle' | 'calm' | 'grain'): void => {
      const i = document.createElement('input');
      i.type = 'checkbox';
      i.checked = s[k];
      i.onchange = () => {
        s[k] = i.checked;
        save();
      };
      row(label, i);
    };
    range('Volume', 'master', 0, 1);
    range('Music', 'music', 0, 1);
    range('Typing sounds (0 = off)', 'letters', 0, 1);
    range('Text speed', 'speed', 0.6, 3);
    range('Look speed', 'sens', 0.3, 2.5);
    const q = document.createElement('select');
    for (const [v, t] of [
      ['auto', 'Automatic'],
      ['high', 'High'],
      ['medium', 'Medium'],
      ['low', 'Low'],
      ['least', 'Very low'],
    ] as const) {
      const o = document.createElement('option');
      o.value = v;
      o.textContent = t;
      q.append(o);
    }
    q.value = s.quality;
    q.onchange = () => {
      s.quality = q.value as Settings['quality'];
      s.picked = s.quality !== 'auto';
      if (!s.picked) unwear();
      save();
      tell();
    };
    row('Picture', q);
    const note = document.createElement('p'),
      LEVEL: Record<Quality, string> = { high: 'high', medium: 'medium', low: 'low', least: 'very low' },
      tell = (): void => {
        note.textContent =
          s.quality === 'auto'
            ? `This device now plays with the ${LEVEL[this.built]} picture.`
            : s.quality === this.built
              ? ''
              : 'You see a part of the change now, and all of it when you open the game again.';
      };
    note.className = 'note';
    box.append(note);
    tell();
    check('Press once to raise the camera (no holding)', 'toggle');
    check('Turn look up/down around', 'invert');
    check('Less camera movement', 'calm');
    check('Film grain', 'grain');
    $('back').onclick = back;
  }
  on(id: string, f: () => void): void {
    $(id).addEventListener('click', f);
  }
  enable(id: string, on: boolean): void {
    $(id).toggleAttribute('hidden', !on);
  }
}
