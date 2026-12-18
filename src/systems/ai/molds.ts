/* Flesh Molds (§4, §11): Disguised, then Breathing (Maren within 6 m, a 0.25 Hz pulse), then
   Lunge (within 2 m), then back to Disguised after 8 s. The first one in the Labs is harmless:
   it lunges and stops short, so the second one hurts (§13 Level 2 beat 4). */

import { Vector3 } from 'three';
import type { System, World } from '../../core/ecs';
import type { EventBus } from '../../core/events';
import { MOLD, MOLD_BREATH_RADIUS_M, MOLD_LUNGE_RADIUS_M, MOLD_RESET_S } from '../../core/tuning';
import { moldTime, type MoldMesh } from '../../gen/cast';

export const VERSION = 1;

declare module '../../core/events' {
  interface EventMap {
    'mold:state': { id: string; state: MoldState };
    'mold:caught': { id: string };
  }
}

export type MoldState = 'disguised' | 'breathing' | 'lunge' | 'recover';

export interface MoldAgent {
  id: string;
  mesh: MoldMesh;
  home: Vector3;
  rotY: number;
  harmless: boolean;
  state: MoldState;
  t: number;
  sinceLunge: number;
  dir: Vector3;
}

/** Next state from the distance to Maren (pure, §11). */
export function moldNext(state: MoldState, distM: number, t: number, sinceLunge: number): MoldState {
  switch (state) {
    case 'disguised': return distM < MOLD_BREATH_RADIUS_M && sinceLunge >= MOLD_RESET_S ? 'breathing' : 'disguised';
    case 'breathing': return distM < MOLD_LUNGE_RADIUS_M ? 'lunge' : distM >= MOLD_BREATH_RADIUS_M ? 'disguised' : 'breathing';
    case 'lunge': return t >= MOLD.lungeS ? 'recover' : 'lunge';
    case 'recover': return t >= MOLD.recoverS ? 'disguised' : 'recover';
  }
}

export class MoldSystem implements System {
  readonly name = 'molds';
  readonly phase = 'ai' as const;
  readonly agents: MoldAgent[] = [];
  private timeS = 0;

  constructor(private readonly events: EventBus, private readonly maren: () => Vector3, private readonly catchMaren: (id: string) => void) {}

  add(id: string, mesh: MoldMesh, home: Vector3, rotY: number, harmless: boolean): MoldAgent {
    mesh.mesh.position.copy(home);
    mesh.mesh.rotation.y = rotY;
    const a: MoldAgent = { id, mesh, home: home.clone(), rotY, harmless, state: 'disguised', t: 0, sinceLunge: MOLD_RESET_S, dir: new Vector3() };
    this.agents.push(a);
    return a;
  }

  update(_w: World, dt: number): void {
    this.timeS += dt;
    moldTime.value = this.timeS;
    const m = this.maren();
    for (const a of this.agents) {
      const d = Math.hypot(m.x - a.home.x, m.z - a.home.z);
      a.t += dt;
      a.sinceLunge += dt;
      const next = moldNext(a.state, d, a.t, a.sinceLunge);
      if (next !== a.state) {
        if (next === 'lunge') { a.dir.set(m.x - a.home.x, 0, m.z - a.home.z).normalize(); a.sinceLunge = 0; }
        a.state = next;
        a.t = 0;
        this.events.emit('mold:state', { id: a.id, state: next });
      }
      const breathTarget = a.state === 'disguised' ? 0 : 1;
      a.mesh.breath.value += (breathTarget - a.mesh.breath.value) * Math.min(1, dt * 2);
      a.mesh.rate.value = a.state === 'lunge' ? 4 : 1;
      /* The lunge: out along the line to Maren and back. The harmless one stops short of her. */
      let out = 0;
      if (a.state === 'lunge') out = MOLD.lungeM * Math.sin(Math.min(1, a.t / MOLD.lungeS) * Math.PI / 2);
      else if (a.state === 'recover') out = MOLD.lungeM * (1 - Math.min(1, a.t / MOLD.recoverS));
      if (a.harmless) out = Math.min(out, Math.max(0, d - MOLD.harmlessStopM));
      a.mesh.mesh.position.copy(a.home).addScaledVector(a.dir, out);
      if (a.state === 'lunge' && !a.harmless) {
        const p = a.mesh.mesh.position;
        if (Math.hypot(m.x - p.x, m.z - p.z) < MOLD.catchRadiusM) {
          a.state = 'recover';
          a.t = 0;
          this.events.emit('mold:caught', { id: a.id });
          this.catchMaren(a.id);
        }
      }
    }
  }
}
