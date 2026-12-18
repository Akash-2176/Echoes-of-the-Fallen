/* Physical interaction (§16 "Prompt only when a document or choice object is in reach"). No
   menus: objects register a position (or an Object3D), a radius and a short verb; the object
   nearest the centre of view, within reach and in clear sight, takes focus. The HUD draws the
   verb from 'interact:focus'. E or gamepad A uses it. Objects with holdS > 0 need the button
   held (tower repair), with progress events; §16 "hold actions can be switched to toggles" is
   holdAsToggle. 'interact:reach' fires when a use starts, so Maren's hands can animate. */

import { Vector3, type Object3D } from 'three';
import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import { INTERACT_RIG as I } from '../core/tuning';
import type { ControlSource } from './input';
import type { PhysicsWorld, Triple } from './physics';
import type { ViewSource } from './player';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'interact:focus': { id: string; verb: string; holdS: number };
    'interact:blur': { id: string };
    /** A use starts: her hand goes to (x, y, z). */
    'interact:reach': { id: string; x: number; y: number; z: number };
    'interact:use': { id: string };
    'interact:progress': { id: string; progress: number };
    'interact:cancel': { id: string; progress: number };
  }
}

export interface Interactable {
  id: string;
  /** World position, or use object3D (its world position is read every step). */
  position?: Triple | Vector3;
  object3D?: Object3D;
  /** Size of the object around its position, in metres. */
  radius: number;
  /** The prompt, a short verb ("take", "read", "repair"). */
  verb: string;
  /** Seconds the button must be held; 0 or absent for a press. */
  holdS?: number;
  onUse?: () => void;
  onProgress?: (progress: number) => void;
  enabled?: boolean;
}

export interface InteractOptions {
  input: ControlSource;
  view: ViewSource;
  events: EventBus;
  physics?: PhysicsWorld;
}

export class InteractSystem implements System {
  readonly name = 'interact';
  readonly phase = 'player' as const;
  /** §16: hold actions as toggles (press to start, press again to stop). */
  holdAsToggle = false;
  private readonly items = new Map<string, Interactable>();
  private readonly progressById = new Map<string, number>();
  private focus: string | null = null;
  private holding: string | null = null;
  private lastProgressEmit = 0;
  private readonly eye = new Vector3();
  private readonly fwd = new Vector3();
  private readonly p = new Vector3();
  private readonly v = new Vector3();

  constructor(private readonly opts: InteractOptions) {}

  register(item: Interactable): () => void {
    this.items.set(item.id, item);
    return () => this.unregister(item.id);
  }

  unregister(id: string): void {
    this.items.delete(id);
    this.progressById.delete(id);
    if (this.holding === id) this.holding = null;
    if (this.focus === id) {
      this.focus = null;
      this.opts.events.emit('interact:blur', { id });
    }
  }

  setEnabled(id: string, enabled: boolean): void {
    const it = this.items.get(id);
    if (it) it.enabled = enabled;
  }

  focused(): string | null {
    return this.focus;
  }

  progress(id: string): number {
    return this.progressById.get(id) ?? 0;
  }

  private positionOf(it: Interactable, out: Vector3): Vector3 {
    if (it.object3D) return it.object3D.getWorldPosition(out);
    const p = it.position;
    if (!p) return out.set(NaN, NaN, NaN);
    if (p instanceof Vector3) return out.copy(p);
    return out.set(p[0], p[1], p[2]);
  }

  /** The object that would take focus now, or null. */
  pick(): string | null {
    const { view, physics } = this.opts;
    view.eyePosition(this.eye);
    view.viewDirection(this.fwd).normalize();
    const cone = I.focusConeDeg * Math.PI / 180;
    let best: string | null = null;
    let bestScore = Infinity;
    for (const it of this.items.values()) {
      if (it.enabled === false) continue;
      const p = this.positionOf(it, this.p);
      if (!Number.isFinite(p.x)) continue;
      const v = this.v.subVectors(p, this.eye);
      const dist = v.length();
      if (dist > I.reachM + it.radius) continue;
      const along = v.dot(this.fwd);
      let score: number;
      if (dist <= it.radius) score = 0;
      else {
        if (along <= 0) continue;
        const perp = Math.sqrt(Math.max(0, dist * dist - along * along));
        score = Math.atan2(Math.max(0, perp - it.radius), along);
        if (score > cone) continue;
      }
      if (score >= bestScore) continue;
      if (physics && !physics.lineOfSight(this.eye, p, it.radius)) continue;
      best = it.id;
      bestScore = score;
    }
    return best;
  }

  update(_world: World, dt: number): void {
    const { input, events } = this.opts;
    const c = input.controls;
    const next = this.pick();
    if (next !== this.focus) {
      if (this.focus) events.emit('interact:blur', { id: this.focus });
      this.focus = next;
      if (next) {
        const it = this.items.get(next)!;
        events.emit('interact:focus', { id: next, verb: it.verb, holdS: it.holdS ?? 0 });
      }
    }
    const pressed = c.pressed.has('interact');

    /* A hold in progress. */
    if (this.holding) {
      const id = this.holding;
      const it = this.items.get(id);
      const stillHeld = this.holdAsToggle ? !pressed : c.interactHeld;
      if (!it || this.focus !== id || !stillHeld) {
        this.holding = null;
        events.emit('interact:cancel', { id, progress: this.progress(id) });
        return;
      }
      const prog = Math.min(1, this.progress(id) + dt / (it.holdS ?? 1));
      this.progressById.set(id, prog);
      it.onProgress?.(prog);
      if (prog >= 1 || prog - this.lastProgressEmit >= I.progressEventStep) {
        this.lastProgressEmit = prog;
        events.emit('interact:progress', { id, progress: prog });
      }
      if (prog >= 1) {
        this.holding = null;
        this.progressById.set(id, 0);
        this.use(it);
      }
      return;
    }

    if (!pressed || !this.focus) return;
    const it = this.items.get(this.focus)!;
    const p = this.positionOf(it, this.p);
    events.emit('interact:reach', { id: it.id, x: p.x, y: p.y, z: p.z });
    if ((it.holdS ?? 0) > 0) {
      this.holding = it.id;
      this.lastProgressEmit = this.progress(it.id);
    } else {
      this.use(it);
    }
  }

  private use(it: Interactable): void {
    this.opts.events.emit('interact:use', { id: it.id });
    it.onUse?.();
  }
}
