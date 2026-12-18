/* Resolve (§4, §11): a dread meter instead of a health bar. It falls by 6 per second per Echo
   voice within 12 m, scaled by (1 - distance / 12) and capped at 18 per second in all; it
   recovers 8 per second in a lit room with no Echo voice in range, and 4 per second within 5 m
   of Tess (helped only). At 0, Maren is Harmonized for 10 s (her controls drift and a second
   voice speaks over her thoughts), then Resolve resets to 15. */

import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import {
  HARMONIZED_DURATION_S, HARMONIZED_RESET_RESOLVE, RESOLVE_DRAIN_CAP_PER_S, RESOLVE_DRAIN_PER_VOICE_PER_S, RESOLVE_DRAIN_RADIUS_M,
  RESOLVE_MAX, RESOLVE_RECOVER_LIT_PER_S, RESOLVE_RECOVER_TESS_PER_S, RESOLVE_TESS_RADIUS_M,
} from '../core/tuning';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'resolve:harmonized': { on: boolean };
  }
}

export interface Point { x: number; y: number; z: number }
export interface EchoVoice { id: string; position: () => Point; active: () => boolean }

export interface ResolveInputs {
  /** Distances to every active Echo voice, metres. */
  voiceDistances: readonly number[];
  inLitRoom: boolean;
  /** Distance to Tess when she is with Maren (helped), else null. */
  tessDistance: number | null;
}

/** Resolve change per second (pure, §11). */
export function resolveRate(i: ResolveInputs): number {
  let drain = 0;
  for (const d of i.voiceDistances) if (d < RESOLVE_DRAIN_RADIUS_M) drain += RESOLVE_DRAIN_PER_VOICE_PER_S * (1 - d / RESOLVE_DRAIN_RADIUS_M);
  drain = Math.min(RESOLVE_DRAIN_CAP_PER_S, drain);
  const anyInRange = i.voiceDistances.some((d) => d < RESOLVE_DRAIN_RADIUS_M);
  let recover = 0;
  if (i.inLitRoom && !anyInRange) recover += RESOLVE_RECOVER_LIT_PER_S;
  if (i.tessDistance !== null && i.tessDistance <= RESOLVE_TESS_RADIUS_M) recover += RESOLVE_RECOVER_TESS_PER_S;
  return recover - drain;
}

export interface ResolveOptions {
  events: EventBus;
  feet: () => Point;
  inLitRoom: (p: Point) => boolean;
  tess: () => Point | null;
}

export class ResolveSystem implements System {
  readonly name = 'resolve';
  readonly phase = 'resolve' as const;
  /** Off until Level 3 (§13 Level 3 beat 1 "Resolve begins to drain"). */
  enabled = false;
  value = RESOLVE_MAX;
  harmonizedS = 0;
  rate = 0;
  private readonly voices = new Map<string, EchoVoice>();

  constructor(private readonly o: ResolveOptions) {}

  addVoice(v: EchoVoice): void { this.voices.set(v.id, v); }
  removeVoice(id: string): void { this.voices.delete(id); }
  get harmonized(): boolean { return this.harmonizedS > 0; }

  update(_w: World, dt: number): void {
    if (!this.enabled) return;
    if (this.harmonizedS > 0) {
      this.harmonizedS -= dt;
      if (this.harmonizedS <= 0) {
        this.harmonizedS = 0;
        this.value = HARMONIZED_RESET_RESOLVE;
        this.o.events.emit('resolve:harmonized', { on: false });
      }
      return;
    }
    const f = this.o.feet();
    const dists: number[] = [];
    for (const v of this.voices.values()) {
      if (!v.active()) continue;
      const p = v.position();
      dists.push(Math.hypot(p.x - f.x, p.y - f.y, p.z - f.z));
    }
    const t = this.o.tess();
    this.rate = resolveRate({ voiceDistances: dists, inLitRoom: this.o.inLitRoom(f), tessDistance: t ? Math.hypot(t.x - f.x, t.z - f.z) : null });
    this.value = Math.min(RESOLVE_MAX, Math.max(0, this.value + this.rate * dt));
    if (this.value <= 0) {
      this.harmonizedS = HARMONIZED_DURATION_S;
      this.o.events.emit('resolve:harmonized', { on: true });
    }
  }
}
