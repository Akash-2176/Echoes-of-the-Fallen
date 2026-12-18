/* Echo Wraiths and companions (§3 D-03, §4, §11, §13 Level 3).
   A wraith wears a borrowed face and voice; it hunts along the facility graph (the robbed Tess
   wraith, 'You took my water'), stands where its memory is (the father), or watches from behind
   glass (the cell creature when Maren walked away). Wraiths keep their distance from Tess when
   she walks with Maren. A companion (Tess helped, Carl) follows Maren's own trail. */

import { Vector3 } from 'three';
import type { System, World } from '../../core/ecs';
import { WARDS_BEATS as WB, WRAITH } from '../../core/tuning';
import type { Figure } from '../../gen/cast';
import type { FacilityNav } from './facility-nav';

export const VERSION = 1;

export type WraithMode = 'hunt' | 'stand' | 'watch';

export interface Wraith {
  id: string;
  figure: Figure;
  mode: WraithMode;
  speedMps: number;
  catchM: number;
  /** Called every `sayEveryS` while active and within hearing. */
  say?: () => void;
  sayEveryS?: number;
  active: boolean;
  sayIn: number;
  path: Vector3[];
  repathIn: number;
}

export interface WraithDeps {
  nav: FacilityNav;
  maren: () => Vector3;
  tess: () => Vector3 | null;
  clear: (a: Vector3, b: Vector3) => boolean;
  catchMaren: (id: string) => void;
}

const face = (f: Figure, toward: Vector3): void => {
  const p = f.root.position;
  f.root.rotation.y = Math.atan2(toward.x - p.x, toward.z - p.z);
};

export class WraithSystem implements System {
  readonly name = 'wraiths';
  readonly phase = 'ai' as const;
  readonly wraiths = new Map<string, Wraith>();

  constructor(private readonly d: WraithDeps) {}

  add(w: Omit<Wraith, 'sayIn' | 'path' | 'repathIn'>): Wraith {
    const full: Wraith = { ...w, sayIn: w.sayEveryS ?? 0, path: [], repathIn: 0 };
    this.wraiths.set(w.id, full);
    return full;
  }

  remove(id: string): void {
    const w = this.wraiths.get(id);
    if (w) { w.active = false; w.figure.root.visible = false; }
    this.wraiths.delete(id);
  }

  update(_w: World, dt: number): void {
    const m = this.d.maren();
    const tess = this.d.tess();
    for (const w of this.wraiths.values()) {
      if (!w.active) continue;
      const f = w.figure, p = f.root.position;
      if (w.say && w.sayEveryS && (w.sayIn -= dt) <= 0) { w.sayIn = w.sayEveryS; if (p.distanceTo(m) < 14) w.say(); }
      if (w.mode !== 'hunt') { face(f, m); f.setGait(0); f.update(dt); continue; }
      /* §3 D-03: with Tess beside her, the wraiths keep their distance. */
      if (tess && p.distanceTo(tess) < WB.wraithKeepAwayFromTessM) {
        const away = p.clone().sub(tess).setY(0).normalize();
        p.addScaledVector(away, w.speedMps * 0.5 * dt);
        face(f, m); f.setGait(w.speedMps * 0.5); f.update(dt);
        continue;
      }
      const d = p.distanceTo(m);
      if (d < w.catchM) { this.d.catchMaren(w.id); f.setGait(0); f.update(dt); continue; }
      let target: Vector3 | null = null;
      if (d < 10 && this.d.clear(p.clone().setY(1.2), m.clone().setY(1.2))) { target = m; w.path = []; }
      else {
        if ((w.repathIn -= dt) <= 0 || !w.path.length) { w.path = this.d.nav.path(p, m, this.d.clear); w.repathIn = 1; }
        while (w.path.length && w.path[0]!.distanceTo(p) < 0.4) w.path.shift();
        target = w.path[0] ?? null;
      }
      if (!target) { f.setGait(0); f.update(dt); continue; }
      const step = target.clone().sub(p).setY(0);
      const len = step.length();
      if (len > 1e-3) p.addScaledVector(step, Math.min(1, (w.speedMps * dt) / len));
      face(f, target);
      f.setGait(w.speedMps);
      f.update(dt);
    }
  }
}

/** A companion walking Maren's trail at `keepM` behind her (Tess helped, Carl the escort). */
/** Anything that can walk a trail: a Figure, or Tess. */
export interface Walkable { root: import('three').Object3D; setGait(speedMps: number): void; update(dt: number): void }

export class Follower {
  private readonly crumbs: Vector3[] = [];
  active = true;
  constructor(readonly figure: Walkable, private readonly keepM: number, private readonly speedMps = WB.companionSpeedMps) {}

  /** Puts the companion beside Maren (after a lift or a long gap). */
  place(p: Vector3): void { this.figure.root.position.copy(p); this.crumbs.length = 0; }

  update(dt: number, maren: Vector3): void {
    if (!this.active) return;
    const last = this.crumbs[this.crumbs.length - 1];
    if (!last || last.distanceTo(maren) > 0.5) this.crumbs.push(maren.clone().setY(this.figure.root.position.y));
    const p = this.figure.root.position;
    if (p.distanceTo(maren) > 16) this.place(maren.clone().add(new Vector3(0.8, 0, 0.8)));
    while (this.crumbs.length > 1 && this.crumbs[0]!.distanceTo(p) < 0.3) this.crumbs.shift();
    const far = p.distanceTo(maren) > this.keepM;
    const target = this.crumbs[0];
    let speed = 0;
    if (far && target) {
      const step = target.clone().sub(p).setY(0);
      const len = step.length();
      speed = Math.min(this.speedMps, len / Math.max(dt, 1e-3));
      if (len > 1e-3) { p.addScaledVector(step, Math.min(1, (this.speedMps * dt) / len)); this.figure.root.rotation.y = Math.atan2(step.x, step.z); }
    } else {
      const dx = maren.x - p.x, dz = maren.z - p.z;
      this.figure.root.rotation.y = Math.atan2(dx, dz);
    }
    this.figure.setGait(speed > 0.1 ? this.speedMps : 0);
    this.figure.update(dt);
  }
}

export { WRAITH };
