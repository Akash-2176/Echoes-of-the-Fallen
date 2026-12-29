import * as THREE from 'three';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Sound } from '../audio/sound';
import type { Floor } from '../world/floor';
import { dissolvable, LAYER, setLayer, type Cut, type ModelName, type Placed } from '../world/models';
import { Actor } from './actor';
/** How she sees: where her eye is, which way it looks, and whether anything is in front of it. */
export interface Eye {
  pos: THREE.Vector3;
  dir: THREE.Vector3;
  blind: boolean;
}
export type WraithState = 'off' | 'stand' | 'edge' | 'burnt' | 'held';
export const WRAITH = {
  slow: 0.7,
  fast: 2.9,
  catchM: 0.98,
  far: 22,
  burntS: 26,
  faces: ['tess', 'thomas', 'helen'] as ModelName[],
};
/** An Echo. To the eye it is a person she knows; the finder shows the empty gown. It comes for as long as she looks at it, and only then. */
export class Wraith {
  state: WraithState = 'off';
  x = 0;
  z = 0;
  yaw = 0;
  t = 0;
  /** how strongly she looks at it now, 0 to 1 */ pull = 0;
  /** how long she has looked at it in all */ looked = 0;
  face: ModelName = 'tess';
  readonly actor: Actor;
  readonly body: Placed;
  private masks = new Map<ModelName, { p: Placed; cut: Cut; a: Actor }>();
  shown = false;
  private bob = Math.random() * 6;
  near: LoopHandle | null = null;
  ang = 0;
  /** seconds nobody has seen it */ unseen = 0;
  constructor(
    level: Floor,
    readonly id: number,
    faces: readonly ModelName[] = WRAITH.faces,
  ) {
    this.body = level.models.place('wraith', level.scene, [0, -30, 0]);
    this.actor = new Actor(this.body.root, this.body.clips);
    this.actor.play('drift');
    setLayer(this.body.root, LAYER.finder);
    this.body.root.visible = false;
    for (const f of faces) {
      const p = level.models.place(f, level.scene, [0, -30, 0]),
        a = new Actor(p.root, p.clips);
      a.play(f === 'thomas' ? 'sit' : 'idle');
      setLayer(p.root, LAYER.eye);
      p.root.visible = false;
      this.masks.set(f, { p, cut: dissolvable(p.root), a });
    }
  }
  get cuts(): Cut[] {
    return [...this.masks.values()].map((m) => m.cut);
  }
  /** any of the faces it can wear */ pick(): ModelName {
    const f = [...this.masks.keys()];
    return f[Math.floor(Math.random() * f.length)]!;
  }
  get here(): boolean {
    return this.state !== 'off';
  }
  stand(x: number, z: number, face: ModelName, to: { x: number; z: number }, state: 'stand' | 'edge' = 'stand'): void {
    this.x = x;
    this.z = z;
    this.state = state;
    this.shown = false;
    this.looked = 0;
    this.pull = 0;
    this.unseen = 0;
    this.face = this.masks.has(face) ? face : [...this.masks.keys()][0]!;
    this.yaw = Math.atan2(to.x - x, to.z - z);
    for (const [n, m] of this.masks) {
      m.cut.value = 0;
      m.p.root.visible = n === this.face;
    }
    setLayer(this.body.root, LAYER.finder);
    this.body.root.visible = true;
    this.actor.play('drift', { fade: 0.2 });
    this.place(0);
  }
  off(): void {
    this.state = 'off';
    this.body.root.visible = false;
    for (const m of this.masks.values()) m.p.root.visible = false;
    this.near?.stop(0.4);
    this.near = null;
  }
  /** The face burns away. What is under it is seen by both eyes from now on. */
  reveal(): void {
    if (this.shown) return;
    this.shown = true;
    setLayer(this.body.root, LAYER.both);
  }
  place(dt: number): void {
    this.bob += dt;
    const r = this.body.root;
    r.position.set(this.x, 0.02 + Math.sin(this.bob * 1.4) * 0.03, this.z);
    r.rotation.y = this.yaw;
    const m = this.masks.get(this.face)!;
    m.p.root.position.set(this.x, 0, this.z);
    m.p.root.rotation.y = this.yaw;
    if (m.p.root.visible) m.a.update(dt * 0.6);
    const to = this.shown ? 1 : 0;
    m.cut.value = clamp(m.cut.value + Math.sign(to - m.cut.value) * dt * 1.9, 0, 1);
    if (m.cut.value >= 1) m.p.root.visible = false;
    this.actor.update(dt);
  }
  /** Turns to her, but only while she does not see it turn: seen, it stands as still as a picture. */
  face2(x: number, z: number, k: number): void {
    this.yaw += wrapAngle(Math.atan2(x - this.x, z - this.z) - this.yaw) * Math.min(1, k);
  }
}
/** All Echoes of a floor. */
export class Haunt {
  readonly all: Wraith[];
  onCatch: (w: Wraith) => void = () => {};
  /** she looks at one for the first time, or has just looked away from one that was coming */ onLook: (w: Wraith) => void =
    () => {};
  onAway: (w: Wraith) => void = () => {};
  onCall: (w: Wraith) => void = () => {};
  enabled = false;
  private rest = 8;
  /** how fast they come: less for someone who carries one of them */ ease = 1;
  private callT = 6;
  constructor(
    private level: Floor,
    private sound: Sound,
    count: number,
    private spots: readonly (readonly [number, number])[],
    faces?: readonly ModelName[],
  ) {
    this.all = Array.from({ length: count }, (_, i) => new Wraith(level, i, faces));
  }
  get cuts(): Cut[] {
    return this.all.flatMap((w) => w.cuts);
  }
  clear(): void {
    for (const w of this.all) w.off();
    this.rest = 8;
  }
  /** How directly she looks at it: 1 in the middle of the view, 0 at its edge or behind something. */
  gaze(w: Wraith, e: Eye): number {
    if (e.blind) return 0;
    const dx = w.x - e.pos.x,
      dy = 1.45 - e.pos.y,
      dz = w.z - e.pos.z,
      d = Math.hypot(dx, dy, dz) || 1;
    if (d > WRAITH.far) return 0;
    const a = Math.acos(clamp((dx * e.dir.x + dy * e.dir.y + dz * e.dir.z) / d, -1, 1)),
      k = smooth(0.66, 0.36, a);
    if (k <= 0) return 0;
    const S = this.level.solids;
    return S.clear(e.pos.x, e.pos.y, e.pos.z, w.x, 1.5, w.z, 'mold') || S.clear(e.pos.x, e.pos.y, e.pos.z, w.x, 0.9, w.z, 'mold')
      ? k
      : 0;
  }
  danger(p: { x: number; z: number }): number {
    let v = 0;
    for (const w of this.all) {
      if (w.state !== 'stand') continue;
      const d = Math.hypot(w.x - p.x, w.z - p.z);
      if (d < 13) v = Math.max(v, clamp(1.15 - d / 11, 0, 1) * (0.35 + 0.65 * w.pull));
    }
    return v;
  }
  burn(w: Wraith): void {
    w.reveal();
    w.state = 'burnt';
    w.t = WRAITH.burntS;
    w.actor.play('burnt', { once: true, restart: true, fade: 0.06 });
    this.sound.play('wraith_burn', { pos: [w.x, 1.5, w.z] });
    this.level.effects.burst('soot', 14, new THREE.Vector3(w.x, 1.5, w.z), 0.7, 0.5);
    this.rest = 14;
  }
  /** Finds a place where she will meet it: in front of her, out of her sight, not too near. */
  private spot(e: Eye): readonly [number, number] | null {
    let best: readonly [number, number] | null = null,
      bs = 0;
    for (const s of this.spots) {
      const d = Math.hypot(s[0] - e.pos.x, s[1] - e.pos.z);
      if (
        d < 6.5 ||
        d > 24 ||
        this.level.havenAt(s[0], s[1], 1) ||
        this.all.some((o) => o.here && Math.hypot(o.x - s[0], o.z - s[1]) < 3)
      )
        continue;
      const seen = this.level.solids.clear(e.pos.x, 1.5, e.pos.z, s[0], 1.5, s[1], 'mold');
      if (seen && ((s[0] - e.pos.x) * e.dir.x + (s[1] - e.pos.z) * e.dir.z) / d > 0.3) continue;
      const v =
        1.4 -
        Math.abs(d - 12) * 0.05 +
        (((s[0] - e.pos.x) * e.dir.x + (s[1] - e.pos.z) * e.dir.z) / d) * 0.5 +
        Math.random() * 0.7;
      if (v > bs) {
        bs = v;
        best = s;
      }
    }
    return best;
  }
  update(dt: number, e: Eye, active: number): void {
    const haven = this.level.havenAt(e.pos.x, e.pos.z);
    this.rest -= dt;
    this.callT -= dt;
    for (const w of this.all) {
      if (w.state === 'off') continue;
      w.t -= dt;
      const dx = e.pos.x - w.x,
        dz = e.pos.z - w.z,
        d = Math.hypot(dx, dz) || 1;
      if (w.state === 'burnt') {
        if (w.t < WRAITH.burntS - 1.15) w.off();
        else w.place(dt);
        continue;
      }
      if (w.state === 'held' || w.state === 'edge') {
        w.place(dt);
        continue;
      }
      const g = this.gaze(w, e),
        was = w.pull;
      w.pull = g > w.pull ? damp(w.pull, g, 2.6, dt) : damp(w.pull, g, 7, dt);
      if (g > 0.3) {
        if (w.looked === 0) this.onLook(w);
        w.looked += dt;
        w.unseen = 0;
      } else {
        w.unseen += dt;
        if (was > 0.35 && w.pull <= 0.35 && w.looked > 1) this.onAway(w);
        if (!w.shown) w.face2(e.pos.x, e.pos.z, dt * 3);
      }
      if (w.pull > 0.06) {
        const v = (WRAITH.slow + (WRAITH.fast - WRAITH.slow) * w.pull * smooth(0, 1.6, w.looked)) * w.pull * this.ease,
          k = Math.min(d, v * dt),
          nx = w.x + (dx / d) * k,
          nz = w.z + (dz / d) * k;
        if (!this.level.havenAt(nx, nz, 0.45)) {
          w.x = nx;
          w.z = nz;
        }
        w.face2(e.pos.x, e.pos.z, dt * 6);
        if (w.shown) w.actor.play('call', { fade: 0.4 });
      } else if (w.shown) w.actor.play('drift', { fade: 0.5 });
      if (d < WRAITH.catchM && !haven && w.pull > 0.05) {
        this.take(w, e);
        return;
      }
      /* Forgotten: it goes, and will stand somewhere else. */ if (w.unseen > 9 && (d > 5 || w.unseen > 16) && w.id < active) {
        w.off();
        this.rest = 3 + Math.random() * 6;
        continue;
      }
      if (d < 9) {
        w.near ??= this.sound.loop('wraith_near', { pos: [w.x, 1.4, w.z], gain: 0 });
        w.near.setPos([w.x, 1.4, w.z]);
        w.near.setGain(clamp(1.1 - d / 9, 0, 1) * (0.35 + 0.65 * w.pull), 0.2);
      } else if (w.near) {
        w.near.stop(0.6);
        w.near = null;
      }
      w.place(dt);
    }
    if (!this.enabled) return;
    const there = this.all.filter((w) => w.state === 'stand');
    if (there.length < active && this.rest < 0 && !haven) {
      const w = this.all.find((k) => k.state === 'off'),
        s = this.spot(e);
      this.rest = 2;
      if (w && s) {
        w.stand(s[0], s[1], w.pick(), { x: e.pos.x, z: e.pos.z });
        this.rest = 10 + Math.random() * 8;
      }
    }
    if (this.callT < 0) {
      this.callT = 11 + Math.random() * 10;
      const w = there.find((k) => k.pull < 0.1 && Math.hypot(k.x - e.pos.x, k.z - e.pos.z) < 16);
      if (w) this.onCall(w);
    }
  }
  take(w: Wraith, e: Eye): void {
    const dx = w.x - e.pos.x,
      dz = w.z - e.pos.z,
      d = Math.hypot(dx, dz) || 1;
    w.reveal();
    w.x = e.pos.x + (dx / d) * 1.1;
    w.z = e.pos.z + (dz / d) * 1.1;
    w.yaw = Math.atan2(-dx, -dz);
    w.state = 'held';
    w.near?.stop(0.2);
    w.near = null;
    for (const c of w.cuts) c.value = Math.max(c.value, 0.55);
    w.actor.play('take', { once: true, restart: true, fade: 0.05 });
    w.place(0);
    this.sound.play('wraith_take', { pos: [w.x, 1.5, w.z] });
    this.onCatch(w);
  }
}
