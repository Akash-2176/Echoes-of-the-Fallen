/* Gamepad (§16 controls, §9 feature 5 "A heartbeat in your hands").
   GamepadReader reads the Gamepad API (standard mapping) into the same actions as the keyboard:
   left stick moves, right stick looks (radial dead zone and a response curve), the left
   trigger or LB works the flashlight, the right trigger is the camera shutter, A interacts,
   B is back, the left stick click sprints. InputSystem merges it every step.
   HapticsSystem plays Maren's heartbeat as a lub-dub through 'dual-rumble', faster and
   stronger as her heart rate climbs (sprinting, being stalked), and clicks the triggers with
   'trigger-rumble': the flashlight in the left, the shutter in the right. It honours the
   consent form's haptics setting and the intensity slider. Every capability is
   feature-detected; nothing here throws when a pad, an actuator or an effect is missing. */

import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { CAMERA_EXPOSURE_S, CONSENT_DEFAULTS, GAMEPAD_BINDINGS, GAMEPAD_RIG as G, HAPTICS_RIG as H, PLAYER_RIG } from '../core/tuning';
import type { PressAction } from './input';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    /** A pad was connected or lost (prompts can switch glyph sets). */
    'gamepad:connected': { id: string; dualRumble: boolean; triggerRumble: boolean };
    'gamepad:disconnected': { id: string };
    /** The camera system emits this when the shutter fires: two clicks in the right trigger. */
    'haptics:shutter': Record<string, never>;
  }
}

export type PadAction = keyof typeof GAMEPAD_BINDINGS;

export interface PadSnapshot {
  /** The pad was touched this step (moves the prompt glyphs to the pad). */
  active: boolean;
  moveX: number;
  moveY: number;
  /** Radians this step, same signs as Controls. */
  lookYaw: number;
  lookPitch: number;
  sprint: boolean;
  interactHeld: boolean;
  pressed: PressAction[];
}

/** Radial dead zone, rescaled so output starts at 0 at the edge of the zone, then a power curve. */
export function shapeStick(x: number, y: number, deadzone: number, curve = 1): [number, number] {
  const mag = Math.hypot(x, y);
  if (mag <= deadzone) return [0, 0];
  const scaled = Math.min(1, (mag - deadzone) / (1 - deadzone));
  const k = Math.pow(scaled, curve) / mag;
  return [x * k, y * k];
}

const PRESS_FROM_PAD: ReadonlyArray<PressAction> = ['flashlight', 'interact', 'back', 'shutter', 'journal', 'menu'];
const TRIGGERS = new Set([6, 7]);

type PadSource = () => ReadonlyArray<Gamepad | null>;
const browserPads: PadSource = () => (typeof navigator !== 'undefined' && navigator.getGamepads ? navigator.getGamepads() : []);

export class GamepadReader {
  /** Remappable: action to standard-mapping button indices. */
  readonly bindings: Record<PadAction, number[]> = Object.fromEntries(
    Object.entries(GAMEPAD_BINDINGS).map(([k, v]) => [k, [...v]]),
  ) as Record<PadAction, number[]>;
  private prev: boolean[] = [];
  private pad: Gamepad | null = null;

  constructor(private readonly source: PadSource = browserPads) {}

  /** The pad in use: the first connected one, preferring the standard mapping. */
  current(): Gamepad | null {
    return this.pad;
  }

  private pick(): Gamepad | null {
    let any: Gamepad | null = null;
    for (const p of this.source()) {
      if (!p || !p.connected) continue;
      if (p.mapping === 'standard') return p;
      any ??= p;
    }
    return any;
  }

  /** Digital state of a button, with hysteresis on the analog triggers. */
  private isDown(p: Gamepad, i: number): boolean {
    const b = p.buttons[i];
    if (!b) return false;
    if (!TRIGGERS.has(i)) return b.pressed;
    return b.value >= (this.prev[i] ? G.triggerOff : G.triggerOn);
  }

  poll(dt: number): PadSnapshot | null {
    const p = this.pick();
    this.pad = p;
    if (!p) { this.prev = []; return null; }
    const ax = (i: number): number => p.axes[i] ?? 0;
    const [mx, my] = shapeStick(ax(0), ax(1), G.moveDeadzone);
    const [lx, ly] = shapeStick(ax(2), ax(3), G.lookDeadzone, G.lookCurve);
    const now: boolean[] = [];
    for (let i = 0; i < p.buttons.length; i++) now[i] = this.isDown(p, i);
    const held = (a: PadAction): boolean => this.bindings[a].some((i) => now[i] === true);
    const pressed: PressAction[] = [];
    for (const a of PRESS_FROM_PAD) {
      if (this.bindings[a].some((i) => now[i] === true && this.prev[i] !== true)) pressed.push(a);
    }
    const anyButton = now.some((d, i) => d && this.prev[i] !== true);
    this.prev = now;
    return {
      active: anyButton || mx !== 0 || my !== 0 || lx !== 0 || ly !== 0,
      moveX: mx,
      moveY: -my,
      lookYaw: -lx * G.lookYawRadPerS * dt,
      lookPitch: -ly * G.lookPitchRadPerS * dt,
      sprint: held('sprint'),
      interactHeld: held('interact'),
      pressed,
    };
  }
}

/* ---------- The heartbeat ---------- */

export interface HeartPulse { atS: number; kind: 'lub' | 'dub' }

/** Delay of the second heart sound after the first, for a heart rate. */
export function dubDelayS(bpm: number): number {
  return Math.max(H.dubDelayMinS, H.dubDelayFraction * 60 / bpm);
}

/** The lub-dub pulses in [fromS, toS) for a steady heart rate, with the first lub at 0. */
export function heartbeatPulses(bpm: number, fromS: number, toS: number): HeartPulse[] {
  const period = 60 / bpm;
  const out: HeartPulse[] = [];
  const first = Math.max(0, Math.floor((fromS - dubDelayS(bpm)) / period));
  for (let k = first; k * period < toS; k++) {
    const lub = k * period, dub = lub + dubDelayS(bpm);
    if (lub >= fromS && lub < toS) out.push({ atS: lub, kind: 'lub' });
    if (dub >= fromS && dub < toS) out.push({ atS: dub, kind: 'dub' });
  }
  return out;
}

/** Rumble strength (0..1, before the intensity slider) for a heart rate: faint at rest,
    full when stalked. */
export function heartbeatMagnitude(bpm: number): number {
  const t = Math.min(1, Math.max(0, (bpm - PLAYER_RIG.heartRestBpm) / (PLAYER_RIG.heartStressBpm - PLAYER_RIG.heartRestBpm)));
  return H.restMagnitude + (H.peakMagnitude - H.restMagnitude) * t;
}

export interface HapticCapabilities { connected: boolean; id: string; dualRumble: boolean; triggerRumble: boolean }

/** The subset of GamepadHapticActuator this module uses; Chrome adds `effects`. */
interface Actuator {
  playEffect(type: string, params: Record<string, number>): Promise<unknown>;
  effects?: readonly string[];
}

export function hapticCapabilities(pad: Gamepad | null): HapticCapabilities {
  if (!pad) return { connected: false, id: '', dualRumble: false, triggerRumble: false };
  const act = (pad as unknown as { vibrationActuator?: Actuator | null }).vibrationActuator ?? null;
  const can = !!act && typeof act.playEffect === 'function';
  const effects = act?.effects;
  return {
    connected: true,
    id: pad.id,
    dualRumble: can && (effects ? effects.includes('dual-rumble') : true),
    triggerRumble: can && !!effects && effects.includes('trigger-rumble'),
  };
}

export class HapticsSystem implements System {
  readonly name = 'haptics';
  readonly phase = 'immersion' as const;
  /** Consent form "controller haptics" (§9 First launch). */
  enabled: boolean = CONSENT_DEFAULTS.haptics;
  /** §9 feature 5 intensity slider, 0..1. */
  intensity: number = H.defaultIntensity;
  heartBpm: number = PLAYER_RIG.heartRestBpm;
  /** Effects actually sent, for evidence and tests. */
  played = 0;
  private timeS = 0;
  private nextLubS = 0;
  private pendingDubS = Infinity;
  private pendingDubMag = 0;
  private pendingClicks: Array<{ atS: number; side: 'left' | 'right' }> = [];
  private caps: HapticCapabilities = hapticCapabilities(null);

  constructor(private readonly reader: GamepadReader, private readonly events: EventBus) {
    events.on('consent:signed', ({ settings }) => { this.enabled = settings.haptics; });
    events.on('player:vitals', (v) => { this.heartBpm = v.heartBpm; });
    events.on('flashlight:toggle', () => this.triggerClick('left'));
    events.on('haptics:shutter', () => {
      this.triggerClick('right');
      this.pendingClicks.push({ atS: this.timeS + CAMERA_EXPOSURE_S, side: 'right' });
    });
  }

  capabilities(): HapticCapabilities {
    return this.caps;
  }

  update(_world: World, dt: number): void {
    this.timeS += dt;
    const pad = this.reader.current();
    const caps = hapticCapabilities(pad);
    if (caps.id !== this.caps.id || caps.connected !== this.caps.connected) {
      if (caps.connected) this.events.emit('gamepad:connected', { id: caps.id, dualRumble: caps.dualRumble, triggerRumble: caps.triggerRumble });
      else if (this.caps.connected) this.events.emit('gamepad:disconnected', { id: this.caps.id });
    }
    this.caps = caps;
    for (const c of this.pendingClicks.filter((p) => p.atS <= this.timeS)) this.triggerClick(c.side);
    this.pendingClicks = this.pendingClicks.filter((p) => p.atS > this.timeS);
    if (this.timeS >= this.nextLubS) {
      const mag = heartbeatMagnitude(this.heartBpm);
      this.rumble(H.lubMs, mag);
      this.pendingDubS = this.timeS + dubDelayS(this.heartBpm);
      this.pendingDubMag = mag * H.dubLevel;
      this.nextLubS = this.timeS + 60 / this.heartBpm;
    }
    if (this.timeS >= this.pendingDubS) {
      this.rumble(H.dubMs, this.pendingDubMag);
      this.pendingDubS = Infinity;
    }
  }

  private actuator(): Actuator | null {
    if (!this.enabled || this.intensity <= 0) return null;
    const pad = this.reader.current();
    return (pad as unknown as { vibrationActuator?: Actuator | null } | null)?.vibrationActuator ?? null;
  }

  private send(act: Actuator, type: string, params: Record<string, number>): void {
    try {
      const p = act.playEffect(type, params);
      this.played++;
      if (p && typeof (p as Promise<unknown>).catch === 'function') (p as Promise<unknown>).catch(() => undefined);
    } catch {
      /* An actuator that rejects an effect is treated as not having it. */
    }
  }

  private rumble(ms: number, magnitude: number): void {
    const act = this.actuator();
    if (!act || !this.caps.dualRumble) return;
    const strong = Math.min(1, magnitude * this.intensity);
    this.send(act, 'dual-rumble', { duration: ms, startDelay: 0, strongMagnitude: strong, weakMagnitude: strong * H.weakRatio });
  }

  /** A short click in one trigger's motor (falls back to a weak body tick without trigger motors). */
  triggerClick(side: 'left' | 'right'): void {
    const act = this.actuator();
    if (!act) return;
    const m = Math.min(1, H.triggerClickMagnitude * this.intensity);
    if (this.caps.triggerRumble) {
      this.send(act, 'trigger-rumble', {
        duration: H.triggerClickMs, startDelay: 0, strongMagnitude: 0, weakMagnitude: 0,
        leftTrigger: side === 'left' ? m : 0, rightTrigger: side === 'right' ? m : 0,
      });
    } else if (this.caps.dualRumble) {
      this.send(act, 'dual-rumble', { duration: H.triggerClickMs, startDelay: 0, strongMagnitude: 0, weakMagnitude: m });
    }
  }
}
