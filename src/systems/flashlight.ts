/* The flashlight (§4, §11). A spot light held in Maren's left hand, a little below and left of
   her eye, aimed where she looks with a slight lag. FLASHLIGHT_HALF_ANGLE_DEG cone, out to
   FLASHLIGHT_RANGE_M, inverse-square falloff (three.js decay 2). The battery drains
   FLASHLIGHT_DRAIN_PER_S while on; below FLASHLIGHT_FLICKER_BELOW the beam flickers at
   FLASHLIGHT_FLICKER_HZ. The flicker is a brightness modulation plus occasional dropouts;
   dropouts count as flashes and never exceed FLASHES_MAX_PER_S (§16), and flicker can be
   switched off (§16 accessibility).
   inCone() is the gameplay test (cone, range, clear line of sight through physics). Tracked
   targets accumulate continuous lit time, and 'flashlight:repel' fires once a target has been
   held in the beam for FLASHLIGHT_REPEL_HOLD_S (§11 Shadow Walkers flee). */

import { Color, Object3D, SpotLight, Vector3 } from 'three';
import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { stream } from '../core/rng';
import {
  BATTERY_MAX, FLASHES_MAX_PER_S, FLASHLIGHT_DRAIN_PER_S, FLASHLIGHT_FLICKER_BELOW, FLASHLIGHT_FLICKER_HZ,
  FLASHLIGHT_HALF_ANGLE_DEG, FLASHLIGHT_RANGE_M, FLASHLIGHT_REPEL_HOLD_S, FLASHLIGHT_RIG as F,
} from '../core/tuning';
import type { ControlSource } from './input';
import type { PhysicsWorld } from './physics';
import type { ViewSource } from './player';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    /** Every press of the switch (the click is felt in the left trigger). `on` is the new state;
        `empty` is true when the battery is flat, so the click does nothing. */
    'flashlight:toggle': { on: boolean; battery: number; empty: boolean };
    /** When the whole-number battery level changes (the battery needle, §16). */
    'flashlight:battery': { level: number };
    /** A tracked target has been held in the beam for FLASHLIGHT_REPEL_HOLD_S. */
    'flashlight:repel': { id: string; litS: number };
  }
}

export interface FlashlightOptions {
  input: ControlSource;
  view: ViewSource;
  events: EventBus;
  /** For line of sight; without it the cone test ignores occlusion. */
  physics?: PhysicsWorld;
  /** Where the light and its target are added (the scene). */
  parent?: Object3D;
  battery?: number;
  on?: boolean;
}

interface Tracked { pos: () => Vector3; litS: number; repelled: boolean }

const COS_HALF = Math.cos(FLASHLIGHT_HALF_ANGLE_DEG * Math.PI / 180);
const WORLD_UP = new Vector3(0, 1, 0);

export class FlashlightSystem implements System {
  readonly name = 'flashlight';
  readonly phase = 'light' as const;
  readonly light: SpotLight;
  /** Beam origin (the bulb) and unit direction, updated every step. */
  readonly origin = new Vector3();
  readonly direction = new Vector3(0, 0, -1);
  on: boolean;
  battery: number;
  /** In the flicker regime (on, below the threshold). */
  flickering = false;
  /** Brightness this step, 0..1, after flicker. */
  brightness = 1;
  /** §16: flicker can be switched off. */
  flickerEnabled = true;
  /** Dropouts so far (each counts as a flash). */
  dropouts = 0;
  private readonly rng = stream('flashlight-flicker');
  private flickerPhase = 0;
  private cycle = -1;
  private cycleIsDropout = false;
  private lastDropoutS = -Infinity;
  private timeS = 0;
  private lastLevel: number;
  private readonly tracked = new Map<string, Tracked>();
  private readonly eye = new Vector3();
  private readonly fwd = new Vector3();
  private readonly right = new Vector3();
  private readonly upCam = new Vector3();
  private readonly aim = new Vector3();
  private readonly tmp = new Vector3();
  private aimed = false;
  private readonly input: ControlSource;
  private readonly view: ViewSource;
  private readonly events: EventBus;
  private readonly physics: PhysicsWorld | null;

  constructor(opts: FlashlightOptions) {
    this.input = opts.input;
    this.view = opts.view;
    this.events = opts.events;
    this.physics = opts.physics ?? null;
    this.battery = Math.min(BATTERY_MAX, Math.max(0, opts.battery ?? BATTERY_MAX));
    this.on = (opts.on ?? false) && this.battery > 0;
    this.lastLevel = Math.ceil(this.battery);
    const l = new SpotLight(new Color(F.colour), F.intensityCd, FLASHLIGHT_RANGE_M, FLASHLIGHT_HALF_ANGLE_DEG * Math.PI / 180, F.penumbra, 2);
    l.castShadow = false;
    l.shadow.mapSize.set(F.shadowMapPx, F.shadowMapPx);
    l.shadow.camera.near = 0.1;
    l.shadow.camera.far = FLASHLIGHT_RANGE_M;
    l.name = 'flashlight';
    this.light = l;
    if (opts.parent) opts.parent.add(l, l.target);
    this.pose(0);
    this.applyLight();
  }

  /* ---------- Battery ---------- */

  /** Switches the light; returns the new state. A flat battery cannot be switched on. */
  setOn(on: boolean): boolean {
    const empty = this.battery <= 0;
    this.on = on && !empty;
    this.events.emit('flashlight:toggle', { on: this.on, battery: this.battery, empty: on && empty });
    this.applyLight();
    return this.on;
  }

  toggle(): boolean {
    return this.setOn(!this.on);
  }

  /** Adds charge (a battery cell, §4 +35), clamped to BATTERY_MAX. Returns the new level. */
  addCharge(amount: number): number {
    this.battery = Math.min(BATTERY_MAX, this.battery + Math.max(0, amount));
    this.emitLevel();
    return this.battery;
  }

  /** Raises the charge by up to `amount`, never above `cap` and never lowering it (a powered
      lit room, §4). Returns the new level. */
  rechargeToward(cap: number, amount: number): number {
    if (this.battery < cap) this.battery = Math.min(cap, this.battery + Math.max(0, amount));
    this.emitLevel();
    return this.battery;
  }

  private emitLevel(): void {
    const level = Math.ceil(this.battery);
    if (level !== this.lastLevel) {
      this.lastLevel = level;
      this.events.emit('flashlight:battery', { level });
    }
  }

  /** Shadows from the beam (off by default; lab measures their cost). */
  setShadows(on: boolean): void {
    this.light.castShadow = on;
  }

  /* ---------- Gameplay queries ---------- */

  /** True if `p` is inside the lit cone and range, with a clear line of sight from the bulb. */
  inCone(p: Vector3, checkLineOfSight = true): boolean {
    if (!this.on || this.battery <= 0) return false;
    const d = this.tmp.subVectors(p, this.origin);
    const dist = d.length();
    if (dist > FLASHLIGHT_RANGE_M) return false;
    if (dist > 1e-6 && d.dot(this.direction) / dist < COS_HALF) return false;
    if (checkLineOfSight && this.physics) return this.physics.lineOfSight(this.origin, p, F.losClearanceM);
    return true;
  }

  /** Relative light at `p`: brightness x inverse-square (1 at 1 m), 0 outside the cone or
      behind cover. */
  lightAt(p: Vector3): number {
    if (!this.inCone(p)) return 0;
    const dist = Math.max(1, p.distanceTo(this.origin));
    return this.brightness / (dist * dist);
  }

  /** Follows a target's lit time (a Shadow Walker). */
  track(id: string, pos: () => Vector3): void {
    this.tracked.set(id, { pos, litS: 0, repelled: false });
  }

  untrack(id: string): void {
    this.tracked.delete(id);
  }

  /** Continuous time the target has been in the beam, in seconds (0 if not tracked). */
  litTime(id: string): number {
    return this.tracked.get(id)?.litS ?? 0;
  }

  /* ---------- Simulation ---------- */

  update(_world: World, dt: number): void {
    this.timeS += dt;
    if (this.input.controls.pressed.has('flashlight')) this.toggle();
    if (this.on) {
      this.battery = Math.max(0, this.battery - FLASHLIGHT_DRAIN_PER_S * dt);
      if (this.battery <= 0) {
        this.on = false;
        this.events.emit('flashlight:toggle', { on: false, battery: 0, empty: true });
      }
      this.emitLevel();
    }
    this.flicker(dt);
    this.pose(dt);
    this.applyLight();

    for (const [id, t] of this.tracked) {
      if (this.inCone(t.pos())) {
        t.litS += dt;
        if (!t.repelled && t.litS >= FLASHLIGHT_REPEL_HOLD_S) {
          t.repelled = true;
          this.events.emit('flashlight:repel', { id, litS: t.litS });
        }
      } else if (!(this.on && this.cycleIsDropout)) {
        /* A dropout pauses the count; leaving the beam resets it. */
        t.litS = 0;
        t.repelled = false;
      }
    }
  }

  private flicker(dt: number): void {
    this.flickering = this.on && this.battery < FLASHLIGHT_FLICKER_BELOW;
    if (!this.flickering) {
      this.brightness = 1;
      this.cycleIsDropout = false;
      return;
    }
    this.flickerPhase += dt * FLASHLIGHT_FLICKER_HZ;
    const cycle = Math.floor(this.flickerPhase);
    const depth = 1 - this.battery / FLASHLIGHT_FLICKER_BELOW; // 0 at the threshold, 1 when flat
    if (cycle !== this.cycle) {
      this.cycle = cycle;
      const roll = this.rng.next();
      this.cycleIsDropout = this.flickerEnabled && roll < F.dropoutChanceEmpty * depth && this.timeS - this.lastDropoutS >= 1 / FLASHES_MAX_PER_S;
      if (this.cycleIsDropout) { this.lastDropoutS = this.timeS; this.dropouts++; }
    }
    if (!this.flickerEnabled) { this.brightness = 1; return; }
    const within = this.flickerPhase - cycle;
    if (this.cycleIsDropout && within < 0.5) { this.brightness = 1 - F.dropoutDepth; return; }
    this.brightness = 1 - F.flickerDepth * depth * (0.5 + 0.5 * Math.cos(2 * Math.PI * within));
  }

  /** Hand position from the view, beam converging on what she looks at. */
  private pose(dt: number): void {
    this.view.eyePosition(this.eye);
    this.view.viewDirection(this.fwd).normalize();
    this.right.crossVectors(this.fwd, WORLD_UP);
    if (this.right.lengthSq() < 1e-8) this.right.set(1, 0, 0);
    this.right.normalize();
    this.upCam.crossVectors(this.right, this.fwd).normalize();
    const [ox, oy, oz] = F.handOffsetM;
    this.origin.copy(this.eye).addScaledVector(this.right, ox).addScaledVector(this.upCam, oy).addScaledVector(this.fwd, -oz);
    let reach: number = F.aimDistanceM;
    const hit = this.physics?.raycast(this.eye, this.fwd, F.aimDistanceM);
    if (hit) reach = Math.max(1, hit.distance);
    this.aim.copy(this.eye).addScaledVector(this.fwd, reach);
    const want = this.tmp.subVectors(this.aim, this.origin).normalize();
    if (!this.aimed || dt <= 0) { this.direction.copy(want); this.aimed = true; }
    else this.direction.lerp(want, 1 - Math.exp(-dt / F.aimTauS)).normalize();
  }

  private applyLight(): void {
    const l = this.light;
    /* The light stays in the scene at zero intensity when off: removing it would change the
       light count and recompile every lit material. */
    l.intensity = this.on ? F.intensityCd * this.brightness : 0;
    l.position.copy(this.origin);
    l.target.position.copy(this.origin).add(this.direction);
    l.updateMatrixWorld();
    l.target.updateMatrixWorld();
  }
}
