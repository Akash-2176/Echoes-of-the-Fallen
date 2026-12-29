import * as THREE from 'three';
import { damp, wrapAngle } from '../rng';
import type { Placed } from '../world/models';
import type { Paths } from '../world/paths';
import { Actor } from './actor';
/** Somebody who is with Maren: walks where they are sent, turns to who they talk to, and does not walk into monsters or through people. */
export class Mate {
  readonly actor: Actor;
  yaw = 0;
  v = 0;
  way: [number, number][] = [];
  talking = false;
  /** plays this instead of standing */ pose: string | null = null;
  private wait = 0;
  private met = 0;
  private side = 1;
  constructor(
    readonly name: string,
    readonly placed: Placed,
    private paths: Paths,
    private clips: {
      idle: string;
      walk: string;
      talk: string;
      /** metres a second at which the walk looks right */ pace: number;
    },
  ) {
    this.actor = new Actor(placed.root, placed.clips);
    this.actor.play(clips.idle);
  }
  get pos(): THREE.Vector3 {
    return this.placed.root.position;
  }
  get there(): boolean {
    return this.way.length === 0;
  }
  put(x: number, z: number, yaw: number): void {
    this.pos.set(x, 0, z);
    this.yaw = yaw;
    this.way = [];
    this.v = 0;
    this.placed.root.rotation.y = yaw;
  }
  go(x: number, z: number): void {
    const w = this.paths.find(this.pos.x, this.pos.z, x, z);
    this.way = w ? [...w.slice(1), [x, z]] : [[x, z]];
  }
  /** `near`: who they look at when they stand. `others`: monsters and people to keep away from. */
  update(dt: number, speed: number, near: { x: number; z: number }, others: readonly { x: number; z: number }[]): void {
    const r = this.placed.root,
      n = this.way[0];
    this.wait -= dt;
    if (n) {
      let dx = n[0] - r.position.x,
        dz = n[1] - r.position.z;
      const d = Math.hypot(dx, dz) || 1e-6,
        meets = (o: { x: number; z: number }, reach: number): boolean => {
          const ox = o.x - r.position.x,
            oz = o.z - r.position.z,
            l = Math.hypot(ox, oz);
          return l < reach && (ox * dx + oz * dz) / (l * d + 1e-6) > 0.3;
        },
        person = meets(near, 1.25);
      this.met = person ? this.met + dt : Math.max(0, this.met - dt * 0.5);
      /* Waits a moment for Maren to step aside, then walks round her. In front of anything else she stays where she is. */ if (
        person &&
        this.met > 0.8
      ) {
        const c = Math.cos(1.15),
          q = Math.sin(1.15),
          turn = (k: number): [number, number] => [dx * c - dz * q * k, dx * q * k + dz * c],
          open = (v: [number, number]): boolean =>
            this.paths.isOpen(r.position.x + (v[0] / d) * 0.55, r.position.z + (v[1] / d) * 0.55);
        if (!open(turn(this.side))) this.side = -this.side;
        [dx, dz] = turn(this.side);
      } else if (person || others.some((o) => o !== near && meets(o, 1.25))) this.wait = 0.5;
      this.v = damp(this.v, this.wait > 0 ? 0 : speed, 5, dt);
      const k = Math.min(d, this.v * dt);
      r.position.x += (dx / d) * k;
      r.position.z += (dz / d) * k;
      if (d < 0.18 || (this.way.length > 1 && d < 0.4)) this.way.shift();
      this.yaw += wrapAngle(Math.atan2(dx, dz) - this.yaw) * Math.min(1, dt * 5);
      if (this.v > 0.25) this.actor.play(this.clips.walk, { rate: this.v / this.clips.pace, fade: 0.25 });
      else this.actor.play(this.clips.idle, { fade: 0.3 });
    } else {
      this.v = 0;
      if (this.pose) this.actor.play(this.pose, { fade: 0.4 });
      else {
        if (Math.hypot(near.x - r.position.x, near.z - r.position.z) < 7)
          this.yaw += wrapAngle(Math.atan2(near.x - r.position.x, near.z - r.position.z) - this.yaw) * Math.min(1, dt * 2.2);
        this.actor.play(this.talking ? this.clips.talk : this.clips.idle, { fade: 0.3 });
      }
    }
    r.rotation.y = this.yaw;
    this.actor.update(dt);
  }
}
