import type { Action, Input } from '../input';
/** What the buttons need to know about the moment. */
export interface Moment {
  /** she can act: not a cut scene, not paused */ free: boolean;
  driving: boolean;
  camera: boolean;
  finder: boolean;
  shots: number;
  rolls: number;
  use: boolean;
}
const ICON: Record<string, string> = {
  raise: '<path d="M3 8h4l2-3h6l2 3h4v11H3z"/><circle cx="12" cy="13" r="3.6"/>',
  shoot: '<circle cx="12" cy="12" r="8.6"/><circle cx="12" cy="12" r="5.4" class="full"/>',
  lower: '<path d="M6 6l12 12M18 6L6 18"/>',
  use: '<path d="M8.5 12.5V6a1.6 1.6 0 0 1 3.2 0v5M11.700 10.500V4.800a1.6 1.6 0 0 1 3.200 0V11M14.900 11V7a1.600 1.600 0 0 1 3.100 0v7.500c0 4-2.300 6.500-5.700 6.500-3 0-4.300-1.400-6-4.600L4.600 13c-.7-1.500 1.100-2.500 2.100-1.300l1.800 2.200"/>',
  light: '<path d="M4 9.500h8l4.500-3v11l-4.500-3H4zM19 9l2-1M19 12h2.500M19 15l2 1"/>',
  sneak:
    '<path d="M8 4.500c2.400 0 3.200 2.600 2.800 5.200-.3 2-1 3-1 4.300H6.200C6.200 12.500 5 11 5 8.500 5 6 6 4.500 8 4.500zM6.300 16.200h3.400c0 2-.5 3.300-1.700 3.300s-1.700-1.300-1.700-3.300zM16.500 7.500c-2 0-2.600 2-2.300 4 .2 1.500.9 2.400.9 3.500h3c0-1.200 1-2.500 1-4.300 0-2-.9-3.200-2.600-3.200z"/>',
  load: '<path d="M5 6h9v13H5zM8 3.500h3V6M14 8h6v9h-6M17 10v1M17 14v1"/>',
  guide: '<path d="M12 3l7 17-7-4-7 4z"/>',
  album: '<path d="M4 7h12v13H4zM8 4h12v12M6.500 17l3-4 2 2.200 1.500-1.700 2 3.500"/>',
  pause: '<path d="M8.500 5v14M15.500 5v14"/>',
};
const NAME: Record<string, string> = {
  raise: 'Raise the camera',
  shoot: 'Take the photo',
  lower: 'Lower the camera',
  use: 'Use',
  light: 'Flashlight',
  sneak: 'Walk quietly',
  load: 'Put in a new roll',
  guide: 'Show the way',
  album: 'Your photos',
  pause: 'Pause',
};
/** A thumb on the left walks, a thumb on the right looks, and round buttons do the rest. The stick appears where the thumb lands. */
export class Touch {
  x = 0;
  y = 0;
  private lx = 0;
  private ly = 0;
  private root = document.getElementById('touch')!;
  private stick: HTMLElement;
  private knob: HTMLElement;
  private b = new Map<string, HTMLButtonElement>();
  private left: { id: number; x: number; y: number } | null = null;
  private right: { id: number; x: number; y: number; t: number; far: number } | null = null;
  private quiet = false;
  private usable = false;
  /** once pressed, a short tap must last until the next picture */ private brief: Action[] = [];
  constructor(
    private input: Input,
    canvas: HTMLElement,
  ) {
    this.stick = document.createElement('div');
    this.stick.id = 'stick';
    this.knob = document.createElement('i');
    this.stick.append(this.knob);
    this.root.append(this.stick);
    for (const k of Object.keys(ICON)) {
      const e = document.createElement('button');
      e.id = `t-${k}`;
      e.type = 'button';
      e.hidden = true;
      e.setAttribute('aria-label', NAME[k]!);
      e.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[k]}</svg>`;
      e.addEventListener('pointerdown', (v) => {
        v.preventDefault();
        v.stopPropagation();
        e.setPointerCapture(v.pointerId);
        e.classList.add('down');
        this.down(k);
      });
      const up = (): void => {
        e.classList.remove('down');
        if (k === 'use' || k === 'shoot') this.brief.push(k);
      };
      e.addEventListener('pointerup', up);
      e.addEventListener('pointercancel', up);
      this.b.set(k, e);
      this.root.append(e);
    }
    canvas.addEventListener('pointerdown', (e) => {
      if (e.pointerType !== 'touch') return;
      if (e.clientX < innerWidth * 0.42 && !this.left) {
        this.left = { id: e.pointerId, x: e.clientX, y: e.clientY };
        this.stick.style.transform = `translate(${e.clientX}px,${e.clientY}px)`;
        this.stick.classList.add('on');
      } else if (!this.right) this.right = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), far: 0 };
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener('pointermove', (e) => {
      if (this.left?.id === e.pointerId) this.lean(e.clientX - this.left.x, e.clientY - this.left.y);
      else if (this.right?.id === e.pointerId) {
        const R = this.right,
          k = 2.1 / Math.min(innerWidth, innerHeight),
          dx = e.clientX - R.x,
          dy = e.clientY - R.y;
        this.lx += dx * k;
        this.ly += dy * k;
        R.far += Math.hypot(dx, dy);
        R.x = e.clientX;
        R.y = e.clientY;
      }
    });
    const end = (e: PointerEvent): void => {
      if (this.left?.id === e.pointerId) this.drop();
      else if (this.right?.id === e.pointerId) {
        /* a short tap on the thing she looks at uses it */
        if (this.usable && this.right.far < 9 && performance.now() - this.right.t < 260 && e.type === 'pointerup') {
          this.input.press('use');
          this.brief.push('use');
        }
        this.right = null;
      }
    };
    canvas.addEventListener('pointerup', end);
    canvas.addEventListener('pointercancel', end);
    const say = document.getElementById('say')!,
      ask = document.getElementById('prompt')!,
      only = (f: () => void) => (e: PointerEvent) => {
        if (e.pointerType === 'touch') f();
      };
    say.addEventListener(
      'pointerdown',
      only(() => {
        this.input.press('skip');
        this.brief.push('skip');
      }),
    );
    ask.addEventListener(
      'pointerdown',
      only(() => this.input.press('use')),
    );
    const off = only(() => this.brief.push('use'));
    for (const n of ['pointerup', 'pointercancel', 'pointerleave'] as const) ask.addEventListener(n, off);
    /* no magnifier, no scrolling, no zoom by a double tap */
    for (const e of [canvas, this.root])
      e.addEventListener(
        'touchstart',
        (v) => {
          if (v.cancelable) v.preventDefault();
        },
        { passive: false },
      );
  }
  private down(k: string): void {
    const I = this.input;
    if (k === 'raise') I.press('raise');
    else if (k === 'lower') I.held.delete('raise');
    else if (k === 'sneak') {
      this.quiet = !this.quiet;
      if (this.quiet) I.held.add('sneak');
      else I.held.delete('sneak');
    } else {
      I.press(k as Action);
      if (k !== 'use' && k !== 'shoot') I.held.delete(k as Action);
    }
    navigator.vibrate?.(8);
  }
  private lean(dx: number, dy: number): void {
    const R = 52,
      d = Math.hypot(dx, dy) || 1,
      k = Math.min(1, d / R),
      dead = k < 0.14 ? 0 : (k - 0.14) / 0.86;
    this.x = (dx / d) * dead;
    this.y = (dy / d) * dead;
    /* pushed well past the ring and forwards: she runs */
    const run = dy < 0 && d > R * (this.input.held.has('run') ? 1.25 : 1.6);
    if (run) this.input.held.add('run');
    else this.input.held.delete('run');
    this.stick.classList.toggle('run', run);
    const s = Math.min(1.25, d / R) * R;
    this.knob.style.transform = `translate(${(dx / d) * s}px,${(dy / d) * s}px)`;
  }
  private drop(): void {
    this.left = null;
    this.x = this.y = 0;
    this.input.held.delete('run');
    this.stick.classList.remove('on', 'run');
    this.knob.style.transform = '';
  }
  /** Everything is let go: the game is paused, or another way to play is used. */
  release(): void {
    this.drop();
    this.right = null;
    this.quiet = false;
    this.brief = [];
    this.lx = this.ly = 0;
  }
  look(): [number, number] {
    const r: [number, number] = [this.lx, this.ly];
    this.lx = this.ly = 0;
    return r;
  }
  /** After a picture: short taps end, and the buttons that have no meaning now go away. */
  update(m: Moment): void {
    for (const a of this.brief.splice(0)) this.input.held.delete(a);
    if (!m.free) this.input.held.delete('raise');
    this.usable = m.use && !m.finder;
    const on: Record<string, boolean> = {
      raise: m.free && m.camera && !m.finder,
      shoot: m.free && m.finder,
      lower: m.free && m.finder,
      use: m.use && !m.finder,
      light: m.free && !m.finder && !m.driving,
      sneak: m.free && !m.finder && !m.driving,
      load: m.free && !m.finder && m.camera && m.shots === 0 && m.rolls > 0,
      guide: m.free && !m.finder,
      album: m.free && !m.finder && m.camera,
      pause: true,
    };
    for (const [k, e] of this.b) if (e.hidden === on[k]) e.hidden = !on[k];
    this.b.get('sneak')!.classList.toggle('kept', this.quiet);
  }
}
