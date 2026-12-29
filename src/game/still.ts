import * as THREE from 'three';
import { clamp, wrapAngle } from '../rng';
import type { Sound } from '../audio/sound';
import type { Floor } from '../world/floor';
import type { ModelName, Placed } from '../world/models';
import type { Paths } from '../world/paths';
import type { Solid } from '../world/solids';
import { Actor } from './actor';
import type { Eye } from './wraith';
export const STILL = { speed: 2.1, catchM: 1.0, hurry: 3.4, wake: 17, beamM: 13 };
/** What she can see with now: her eyes, the lamps, and the beam of her flashlight. */
export interface Sight extends Eye {
  /** the lamps are out for a moment */ dark: boolean;
  torch: boolean;
}
/** One of the grey people. It never moves in front of her eyes. */
export class Still {
  x: number;
  z: number;
  yaw: number;
  pose = 0;
  held = false;
  /** it has begun to follow her */ awake = false;
  path: [number, number][] = [];
  repath = 0;
  /** the last search found a way */ found = true;
  wait = 0;
  moved = 0;
  scrape = 0.4;
  readonly actor: Actor;
  readonly placed: Placed;
  solid: Solid;
  taking = false;
  constructor(
    private level: Floor,
    readonly id: number,
    model: ModelName,
    readonly home: readonly [number, number, number],
    pose: number,
    /** only plaster: it will never move */ readonly plain = false,
  ) {
    this.x = home[0];
    this.z = home[1];
    this.yaw = home[2];
    this.placed = level.models.place(model, level.scene, [this.x, 0, this.z], { rot: this.yaw });
    this.actor = new Actor(this.placed.root, this.placed.clips);
    this.solid = level.solids.add(this.x, this.z, 0.22, 0.2, this.yaw, 0, 1.7, 'still');
    this.set(pose);
  }
  set(p: number): void {
    this.pose = p;
    this.actor.play(`p${p}`, { fade: 0, restart: true });
    this.actor.update(0.02);
  }
  /** The box she can bump into goes with it. */
  settle(): void {
    this.level.solids.drop(this.solid);
    this.solid = this.level.solids.add(this.x, this.z, 0.22, 0.2, this.yaw, 0, 1.7, 'still');
    const r = this.placed.root;
    r.position.set(this.x, 0, this.z);
    r.rotation.y = this.yaw;
  }
  reset(): void {
    [this.x, this.z, this.yaw] = this.home;
    this.awake = false;
    this.path = [];
    this.taking = false;
    this.moved = 0;
    this.set(this.id % 2);
    this.settle();
  }
}
/** The whole crowd: only a few come at once, always the nearest. */
export class Crowd {
  readonly all: Still[] = [];
  onCatch: (s: Still) => void = () => {};
  onNear: (s: Still) => void = () => {};
  /** her father still helps her */ onBehind: (s: Still) => void = () => {};
  private warned = 0;
  enabled = false;
  private quiet = 0;
  constructor(
    private level: Floor,
    private paths: Paths,
    private sound: Sound,
  ) {}
  add(model: ModelName, x: number, z: number, yaw: number, pose: number, plain = false): Still {
    const s = new Still(this.level, this.all.length, model, [x, z, yaw], pose, plain);
    this.all.push(s);
    return s;
  }
  reset(held: readonly number[]): void {
    for (const s of this.all) {
      s.reset();
      s.held = held.includes(s.id);
    }
  }
  /** Can she see any part of it? Generous, so that it never moves at the edge of the picture. */
  seen(s: Still, e: Sight): boolean {
    if (e.blind) return false;
    const dx = s.x - e.pos.x,
      dz = s.z - e.pos.z,
      d = Math.hypot(dx, dz);
    if (d < 0.35) return true;
    const a = Math.abs(wrapAngle(Math.atan2(dx, dz) - Math.atan2(e.dir.x, e.dir.z)));
    if (a > 1.02 + 0.3 / d) return false;
    if (e.dark && !(e.torch && a < 0.42 && d < STILL.beamM)) return false;
    const S = this.level.solids;
    for (const [y, o] of [
      [1.55, 0],
      [0.9, 0.25],
      [0.9, -0.25],
      [0.35, 0],
    ] as const)
      if (S.clear(e.pos.x, e.pos.y, e.pos.z, s.x + (dz / d) * o, y, s.z - (dx / d) * o, 'still')) return true;
    return false;
  }
  danger(p: { x: number; z: number }): number {
    let v = 0;
    for (const s of this.all) if (s.awake && !s.held) v = Math.max(v, clamp(1.1 - Math.hypot(s.x - p.x, s.z - p.z) / 9, 0, 1));
    return v;
  }
  update(dt: number, e: Sight, most: number, hurry: boolean): void {
    this.warned -= dt;
    this.quiet -= dt;
    const p = e.pos,
      haven = this.level.havenAt(p.x, p.z),
      list = this.all
        .filter((s) => !s.plain && !s.held)
        .map((s) => ({ s, d: Math.hypot(s.x - p.x, s.z - p.z) }))
        .sort((a, b) => a.d - b.d);
    let n = 0;
    for (const { s, d } of list) {
      s.wait -= dt;
      s.repath -= dt;
      if (!this.enabled || (d > STILL.wake && !hurry) || n >= most) continue;
      if (this.seen(s, e)) {
        s.awake = true;
        s.wait = 0.35 + Math.random() * 0.35;
        n++;
        continue;
      }
      if (!s.awake && d > 9 && !hurry) continue;
      n++;
      s.awake = true;
      if (s.wait > 0 || haven) continue;
      if (d < STILL.catchM) {
        this.take(s, e);
        return;
      }
      if (s.repath < 0 || (s.found && !s.path.length)) {
        const w = this.paths.find(s.x, s.z, p.x, p.z);
        /* no way now: do not ask again at once */ s.found = !!w && w.length > 1;
        s.repath = s.found ? 0.5 : 0.9;
        s.path = w ? w.slice(1) : [];
        if (d < 2.2) s.path = [[p.x, p.z]];
      }
      const q = s.path[0];
      if (!q) continue;
      const dx = q[0] - s.x,
        dz = q[1] - s.z,
        l = Math.hypot(dx, dz) || 1,
        k = Math.min(l, (hurry ? STILL.hurry : STILL.speed) * dt),
        x = s.x + (dx / l) * k,
        z = s.z + (dz / l) * k;
      if (l < 0.2) {
        s.path.shift();
        continue;
      }
      if (
        this.level.havenAt(x, z, 0.4) ||
        this.all.some(
          (o) =>
            o !== s && Math.hypot(o.x - x, o.z - z) < 0.55 && Math.hypot(o.x - x, o.z - z) < Math.hypot(o.x - s.x, o.z - s.z),
        )
      )
        continue;
      s.x = x;
      s.z = z;
      s.yaw = Math.atan2(p.x - x, p.z - z);
      s.moved += k;
      const pose = d > 8 ? 1 : d > 4.5 ? 2 : 3;
      if (pose !== s.pose) s.set(pose);
      s.settle();
      if ((s.scrape -= k) < 0) {
        s.scrape = 0.75 + Math.random() * 0.3;
        this.sound.play('still_scrape', { pos: [x, 0.1, z] });
      }
      if (d < 5 && this.warned < 0) {
        this.warned = 5;
        this.onBehind(s);
      }
      if (d < 6 && s.moved > 2 && this.quiet < 0) {
        this.quiet = 1;
        this.onNear(s);
      }
    }
  }
  /** A photo makes it so: it stays where it is, for good. */
  hold(s: Still): void {
    s.held = true;
    this.sound.play('still_crack', { pos: [s.x, 1.4, s.z] });
    this.level.effects.burst('powder', 10, new THREE.Vector3(s.x, 1.4, s.z), 0.5, 0.1);
  }
  private take(s: Still, e: Sight): void {
    const dx = s.x - e.pos.x,
      dz = s.z - e.pos.z,
      d = Math.hypot(dx, dz) || 1;
    s.x = e.pos.x + (dx / d) * 0.95;
    s.z = e.pos.z + (dz / d) * 0.95;
    s.yaw = Math.atan2(-dx, -dz);
    s.taking = true;
    s.settle();
    s.solid.on = false;
    s.actor.play('take', { once: true, restart: true, fade: 0 });
    this.sound.play('still_take', { pos: [s.x, 1.5, s.z] });
    this.onCatch(s);
  }
}
