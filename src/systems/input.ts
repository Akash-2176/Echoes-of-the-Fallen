/* Input system (§10 order: first). Collects keyboard, mouse and gamepad state between steps and
   publishes one Controls snapshot per simulation step; later systems read only the snapshot.
   Bindings are tables (§16 "every binding can be remapped"): KEY_BINDINGS and
   GAMEPAD_BINDINGS in tuning.ts are the defaults. Tools and tests can drive the snapshot
   through `script` without a keyboard. */

import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { KEY_BINDINGS, KEY_LOOK, PLAYER_RIG } from '../core/tuning';
import type { GamepadReader } from './gamepad';

/** Actions that happen once per press. */
export type PressAction = 'flashlight' | 'interact' | 'back' | 'shutter' | 'journal' | 'menu';
export type KeyAction = keyof typeof KEY_BINDINGS;

export interface Controls {
  /** Strafe, -1 (left) .. 1 (right). */
  moveX: number;
  /** Forward, -1 (back) .. 1 (forward). */
  moveY: number;
  /** Look change this step in radians: yaw positive turns left, pitch positive looks up. */
  lookYaw: number;
  lookPitch: number;
  sprint: boolean;
  /** Interact is held down (hold-to-use). */
  interactHeld: boolean;
  /** Camera raised (held). */
  raise: boolean;
  /** Actions pressed since the previous step. */
  pressed: Set<PressAction>;
  /** Which device moved last, for prompts. */
  device: 'keyboard' | 'gamepad';
}

/** Anything that offers a Controls snapshot (InputSystem, or a scripted source in tests). */
export interface ControlSource { readonly controls: Controls }

export function emptyControls(): Controls {
  return { moveX: 0, moveY: 0, lookYaw: 0, lookPitch: 0, sprint: false, interactHeld: false, raise: false, pressed: new Set(), device: 'keyboard' };
}

/** Scripted input: values override the devices while set. */
export interface ScriptedControls {
  moveX?: number;
  moveY?: number;
  lookYaw?: number;
  lookPitch?: number;
  sprint?: boolean;
  interactHeld?: boolean;
  press?: PressAction[];
}

/** A virtual device (automated play-through): merges with the real devices while set.
    `look` is in raw mouse counts per step, so it goes through sensitivity and inversion like the
    mouse. `held` takes held actions ('sprint', 'interact', 'raise', and the movement actions
    'forward' | 'backward' | 'left' | 'right'); `pressed` takes one-step presses (PressAction
    names) and is emptied after the step that reads it. */
export interface VirtualInput {
  move?: readonly [number, number];
  look?: readonly [number, number];
  held?: ReadonlySet<string>;
  pressed?: Set<string>;
}

const PRESS_ACTIONS: readonly PressAction[] = ['flashlight', 'interact', 'back', 'shutter', 'journal', 'menu'];

export class InputSystem implements System, ControlSource {
  readonly name = 'input';
  readonly phase = 'input' as const;
  readonly down = new Set<string>();
  /** Mouse movement since the previous simulation step, in raw counts. */
  lookX = 0;
  lookY = 0;
  readonly controls: Controls = emptyControls();
  /** Remappable key table: action to key codes ('Mouse0'..'Mouse4' for mouse buttons). */
  readonly bindings: Record<KeyAction, string[]> = Object.fromEntries(
    Object.entries(KEY_BINDINGS).map(([k, v]) => [k, [...v]]),
  ) as Record<KeyAction, string[]>;
  /** Look sensitivity multiplier and inversion (§16 settings). */
  sensitivity = 1;
  invertY = false;
  /** §16 "Shift (hold or toggle)". */
  sprintToggle = false;
  /** Overrides the devices while non-null (lab tools, tests, demos). */
  script: ScriptedControls | null = null;
  private gamepad: GamepadReader | null = null;
  private virtual: VirtualInput | null = null;
  private sprintLatched = false;
  private pendingX = 0;
  private pendingY = 0;
  private readonly pendingPress = new Set<PressAction>();
  private readonly detach: Array<() => void> = [];

  constructor(private readonly target: HTMLElement, events: EventBus) {
    const on = <K extends keyof DocumentEventMap>(type: K, fn: (e: DocumentEventMap[K]) => void): void => {
      document.addEventListener(type, fn);
      this.detach.push(() => document.removeEventListener(type, fn));
    };
    on('keydown', (e) => {
      this.down.add(e.code);
      if (e.code === 'Escape' && !e.repeat) events.emit('input:escape', {});
      if (!e.repeat) this.codePressed(e.code);
      if (this.isBound(e.code)) this.controls.device = 'keyboard';
    });
    on('keyup', (e) => this.down.delete(e.code));
    on('mousedown', (e) => {
      const code = `Mouse${e.button}`;
      this.down.add(code);
      this.codePressed(code);
    });
    on('mouseup', (e) => this.down.delete(`Mouse${e.button}`));
    /* A trackpad's two-finger click is the right button (raise the camera), never a browser menu. */
    on('contextmenu', (e) => e.preventDefault());
    on('mousemove', (e) => {
      if (document.pointerLockElement === this.target) {
        this.pendingX += e.movementX;
        this.pendingY += e.movementY;
        this.controls.device = 'keyboard';
      }
    });
    on('pointerlockchange', () => {
      events.emit('input:pointer-lock', { locked: document.pointerLockElement === this.target });
    });
    const blur = (): void => { this.down.clear(); this.sprintLatched = false; };
    window.addEventListener('blur', blur);
    this.detach.push(() => window.removeEventListener('blur', blur));
  }

  /** Reads the gamepad every step (gamepad.ts). */
  attachGamepad(reader: GamepadReader): void {
    this.gamepad = reader;
  }

  /** Sets (or clears, with null) the virtual device. */
  setVirtual(state: VirtualInput | null): void {
    this.virtual = state;
  }

  private isBound(code: string): boolean {
    return Object.values(this.bindings).some((codes) => codes.includes(code));
  }

  private codePressed(code: string): void {
    for (const a of PRESS_ACTIONS) if (this.bindings[a].includes(code)) this.pendingPress.add(a);
    if (this.sprintToggle && this.bindings.sprint.includes(code)) this.sprintLatched = !this.sprintLatched;
  }

  private held(action: KeyAction): boolean {
    return this.bindings[action].some((c) => this.down.has(c)) || (this.virtual?.held?.has(action) ?? false);
  }

  update(_world: World, dt: number): void {
    const v = this.virtual;
    this.lookX = this.pendingX + (v?.look?.[0] ?? 0);
    this.lookY = this.pendingY + (v?.look?.[1] ?? 0);
    this.pendingX = 0;
    this.pendingY = 0;
    const c = this.controls;
    const sens = PLAYER_RIG.lookRadPerCount * this.sensitivity;
    const inv = this.invertY ? -1 : 1;
    c.moveX = (this.held('right') ? 1 : 0) - (this.held('left') ? 1 : 0);
    c.moveY = (this.held('forward') ? 1 : 0) - (this.held('backward') ? 1 : 0);
    c.lookYaw = -this.lookX * sens + ((this.held('lookLeft') ? 1 : 0) - (this.held('lookRight') ? 1 : 0)) * KEY_LOOK.yawRadPerS * this.sensitivity * dt;
    c.lookPitch = -this.lookY * sens * inv + ((this.held('lookUp') ? 1 : 0) - (this.held('lookDown') ? 1 : 0)) * KEY_LOOK.pitchRadPerS * this.sensitivity * inv * dt;
    c.sprint = this.sprintToggle ? this.sprintLatched : this.held('sprint');
    c.interactHeld = this.held('interact');
    c.raise = this.held('raise');
    c.pressed.clear();
    for (const a of this.pendingPress) c.pressed.add(a);
    this.pendingPress.clear();
    if (v) {
      if (v.move) { c.moveX = clampUnit(c.moveX + v.move[0]); c.moveY = clampUnit(c.moveY + v.move[1]); }
      if (v.pressed) {
        for (const a of v.pressed) if ((PRESS_ACTIONS as readonly string[]).includes(a)) c.pressed.add(a as PressAction);
        v.pressed.clear();
      }
    }

    const pad = this.gamepad?.poll(dt);
    if (pad) {
      if (pad.active) c.device = 'gamepad';
      c.moveX = clampUnit(c.moveX + pad.moveX);
      c.moveY = clampUnit(c.moveY + pad.moveY);
      c.lookYaw += pad.lookYaw * this.sensitivity;
      c.lookPitch += pad.lookPitch * this.sensitivity * inv;
      if (pad.sprint) c.sprint = true;
      if (pad.interactHeld) c.interactHeld = true;
      for (const a of pad.pressed) c.pressed.add(a);
    }
    /* A toggled sprint ends when she stops moving. */
    if (this.sprintToggle && c.moveX === 0 && c.moveY === 0) this.sprintLatched = false;

    const s = this.script;
    if (s) {
      if (s.moveX !== undefined) c.moveX = s.moveX;
      if (s.moveY !== undefined) c.moveY = s.moveY;
      if (s.lookYaw !== undefined) c.lookYaw = s.lookYaw;
      if (s.lookPitch !== undefined) c.lookPitch = s.lookPitch;
      if (s.sprint !== undefined) c.sprint = s.sprint;
      if (s.interactHeld !== undefined) c.interactHeld = s.interactHeld;
      if (s.press) { for (const a of s.press) c.pressed.add(a); s.press = undefined; }
    }
  }

  dispose(): void {
    for (const d of this.detach) d();
  }
}

const clampUnit = (v: number): number => Math.max(-1, Math.min(1, v));
