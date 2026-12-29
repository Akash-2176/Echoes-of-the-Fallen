export type Action =
  | 'forward'
  | 'back'
  | 'left'
  | 'right'
  | 'run'
  | 'use'
  | 'light'
  | 'raise'
  | 'shoot'
  | 'brake'
  | 'pause'
  | 'guide'
  | 'skip'
  | 'load'
  | 'album'
  | 'sneak';
const KEYS: Record<string, Action> = {
  KeyW: 'forward',
  ArrowUp: 'forward',
  KeyS: 'back',
  ArrowDown: 'back',
  KeyA: 'left',
  ArrowLeft: 'left',
  KeyD: 'right',
  ArrowRight: 'right',
  ShiftLeft: 'run',
  ShiftRight: 'run',
  KeyE: 'use',
  Enter: 'use',
  KeyF: 'light',
  KeyQ: 'raise',
  Space: 'shoot',
  Escape: 'pause',
  KeyP: 'pause',
  KeyH: 'guide',
  KeyX: 'skip',
  KeyR: 'load',
  KeyJ: 'album',
  Tab: 'album',
  KeyC: 'sneak',
};
/** Keyboard, mouse and gamepad, reduced to actions held and actions just pressed. */
export class Input {
  readonly held = new Set<Action>();
  private hit = new Set<Action>();
  private mx = 0;
  private my = 0;
  private pad = new Set<Action>();
  moveX = 0;
  moveY = 0;
  lookX = 0;
  lookY = 0;
  usingPad = false;
  locked = false;
  onUnlock: () => void = () => {};
  constructor(private el: HTMLElement) {
    addEventListener('keydown', (e) => {
      const a = KEYS[e.code];
      if (!a || e.ctrlKey || e.metaKey || e.altKey) return;
      if (this.locked && a !== 'pause') e.preventDefault();
      this.usingPad = false;
      if (!e.repeat) this.press(a);
    });
    addEventListener('keyup', (e) => {
      const a = KEYS[e.code];
      if (a) this.held.delete(a);
    });
    addEventListener('mousedown', (e) => {
      if (!this.locked) return;
      this.usingPad = false;
      if (e.button === 0) this.press('shoot');
      if (e.button === 2) this.press('raise');
    });
    addEventListener('mouseup', (e) => {
      if (e.button === 0) this.held.delete('shoot');
      if (e.button === 2) this.held.delete('raise');
    });
    addEventListener('contextmenu', (e) => e.preventDefault());
    addEventListener('mousemove', (e) => {
      if (this.locked) {
        this.mx += e.movementX;
        this.my += e.movementY;
      }
    });
    addEventListener('blur', () => this.held.clear());
    document.addEventListener('pointerlockchange', () => {
      const was = this.locked;
      this.locked = document.pointerLockElement === this.el;
      if (was && !this.locked) {
        this.held.clear();
        this.onUnlock();
      }
    });
  }
  private press(a: Action): void {
    this.held.add(a);
    this.hit.add(a);
  }
  async lock(): Promise<void> {
    try {
      await this.el.requestPointerLock();
    } catch {
      /* The browser refuses for a moment after Esc; the next click tries again. */
    }
  }
  unlock(): void {
    if (document.pointerLockElement) document.exitPointerLock();
  }
  /** True once per press. */
  take(a: Action): boolean {
    return this.hit.delete(a);
  }
  poll(dt: number): void {
    this.lookX = this.mx * 0.0021;
    this.lookY = this.my * 0.0021;
    this.mx = this.my = 0;
    this.moveX = (this.held.has('right') ? 1 : 0) - (this.held.has('left') ? 1 : 0);
    this.moveY = (this.held.has('forward') ? 1 : 0) - (this.held.has('back') ? 1 : 0);
    const p = navigator.getGamepads?.().find((g) => g?.connected && g.mapping === 'standard');
    if (!p) return;
    const dead = (v: number): number => (Math.abs(v) < 0.16 ? 0 : (v - Math.sign(v) * 0.16) / 0.84),
      now = new Set<Action>();
    const map: [number, Action][] = [
      [0, 'use'],
      [1, 'skip'],
      [2, 'light'],
      [3, 'guide'],
      [6, 'raise'],
      [7, 'shoot'],
      [9, 'pause'],
      [10, 'run'],
      [5, 'run'],
      [11, 'sneak'],
      [4, 'load'],
      [8, 'album'],
    ];
    for (const [i, a] of map) if ((p.buttons[i]?.value ?? 0) > 0.4) now.add(a);
    const lx = dead(p.axes[0] ?? 0),
      ly = dead(p.axes[1] ?? 0),
      rx = dead(p.axes[2] ?? 0),
      ry = dead(p.axes[3] ?? 0);
    if (now.size || lx || ly || rx || ry) this.usingPad = true;
    for (const a of now) if (!this.pad.has(a)) this.press(a);
    for (const a of this.pad) if (!now.has(a)) this.held.delete(a);
    this.pad = now;
    if (lx || ly) {
      this.moveX = lx;
      this.moveY = -ly;
    }
    this.lookX += rx * Math.abs(rx) * 2.6 * dt;
    this.lookY += ry * Math.abs(ry) * 1.9 * dt;
  }
  endFrame(): void {
    this.hit.clear();
  }
}
