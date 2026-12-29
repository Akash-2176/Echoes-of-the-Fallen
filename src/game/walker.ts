import { WALKER } from '../config';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { Sound, LoopHandle } from '../audio/sound';
import { canalMid, YARD } from '../world/land';
import type { Level } from '../world/level';
import { LAYER, setLayer, type Placed } from '../world/models';
import type { Paths } from '../world/paths';
import { Actor } from './actor';
/** away: not here. coming: goes to a sound. search: looks around where it lost her. stalk: follows her unseen. notice: has seen her. chase. wait: walks round the edge of the light. lurk: stands in the dark and watches. leave. frozen: by a photo. rim, leap, pit: she is in the canal, and it is coming down to her. */
export type WalkerState =
  'away' | 'coming' | 'search' | 'stalk' | 'notice' | 'chase' | 'wait' | 'lurk' | 'leave' | 'frozen' | 'rim' | 'leap' | 'pit';
/** What the Walker can know about her: where she is, how loud, whether she shines a light, where she looks. */
export interface Prey {
  x: number;
  y: number;
  z: number;
  noise: number;
  torch?: boolean;
  yaw?: number;
  vx?: number;
  vz?: number;
}
/** The Walker. Unseen by the eye until photographed; it leaves footprints, it can be heard, and it cannot enter warm light. */
export class Walker {
  state: WalkerState = 'away';
  x = 0;
  z = 0;
  y = 0;
  yaw = 0;
  seen = false;
  readonly actor: Actor;
  /** 0 unaware, 1 it knows where she is */
  aware = 0;
  /** how often light or film has beaten it: it learns */
  tricked = 0;
  shots = 0;
  private path: [number, number][] = [];
  private goal: [number, number] = [0, 0];
  private t = 0;
  private repath = 0;
  private stride = 0;
  private foot = 1;
  private back: WalkerState = 'search';
  private breath: LoopHandle | null = null;
  private wander = 0;
  private speed = 0;
  private pending: [number, number] | null = null;
  private pendingT = 0;
  private round = 1;
  private last = { x: 0, z: 0, vx: 0, vz: 0 };
  private bored = 40;
  private weave = 0;
  private hop = { x: 0, y: 0, z: 0, tx: 0, tz: 0, k: 0 };
  private spots: [number, number][] = [];
  onCatch: () => void = () => {};
  onChase: () => void = () => {};
  enabled = true;
  /** it may also come without a sound: only after the bridge */ restless = false;
  constructor(
    readonly model: Placed,
    private level: Level,
    private paths: Paths,
    private sound: Sound,
  ) {
    this.actor = new Actor(model.root, model.clips);
    this.actor.play('idle');
    model.root.visible = false;
    setLayer(model.root, LAYER.finder);
  }
  private get below(): boolean {
    return this.state === 'rim' || this.state === 'leap' || this.state === 'pit';
  }
  /** A loud thing happened here. */
  hear(x: number, z: number, from?: [number, number]): void {
    if (!this.enabled || this.below) return;
    if (this.state === 'frozen') {
      this.goal = [x, z];
      return;
    }
    if (this.state === 'chase' || this.state === 'notice') return;
    if (this.state === 'away') {
      if (from) this.start(from[0], from[1], x, z);
      else {
        this.pending = [x, z];
        this.pendingT = WALKER.arriveS;
      }
      return;
    }
    this.aware = Math.max(this.aware, 0.45);
    this.goal = [x, z];
    this.state = 'coming';
    this.route(x, z);
  }
  private start(sx: number, sz: number, x: number, z: number): void {
    this.x = sx;
    this.z = sz;
    this.y = this.paths.ground(sx, sz);
    this.yaw = Math.atan2(x - sx, z - sz);
    this.goal = [x, z];
    this.state = 'coming';
    this.seen = false;
    this.aware = 0;
    setLayer(this.model.root, LAYER.finder);
    this.model.root.visible = true;
    this.route(x, z);
    this.breath?.stop(0.1);
    this.breath = this.sound.loop('walker_breath', { pos: [sx, 2.2, sz], gain: 0 });
    this.breath.setGain(1, 1.5);
    this.sound.play('trees_creak', { pos: [sx, 3, sz] });
  }
  private arrive(p: Prey, x: number, z: number): void {
    let best: [number, number] | null = null,
      score = -1e9;
    for (let i = 0; i < 40; i++) {
      const a = i * 2.399,
        r = WALKER.spawnMin + (WALKER.spawnMax - WALKER.spawnMin) * ((i * 0.618) % 1),
        sx = x + Math.cos(a) * r,
        sz = z + Math.sin(a) * r;
      if (
        !this.paths.isOpen(sx, sz) ||
        Math.abs(sx) > YARD.x - 1 ||
        sz < YARD.north + 1 ||
        this.level.havenAt(sx, sz, 3) ||
        Math.hypot(sx - p.x, sz - p.z) < WALKER.spawnMin - 3
      )
        continue;
      const way = this.paths.find(sx, sz, x, z);
      if (!way) continue;
      const s = (this.sees(p.x, p.y + 1.6, p.z, sx, sz) ? 0 : 8) - Math.abs(r - 30);
      if (s > score) {
        score = s;
        best = [sx, sz];
      }
    }
    if (best) this.start(best[0], best[1], x, z);
  }
  private sees(ax: number, ay: number, az: number, x: number, z: number): boolean {
    return this.level.solids.clear(ax, ay, az, x, this.level.land.height(x, z) + 1.8, z);
  }
  private route(x: number, z: number): boolean {
    const p = this.paths.find(this.x, this.z, x, z);
    this.path = p ? p.slice(1) : [];
    if (p) this.path[Math.max(0, this.path.length - 1)] = [x, z];
    this.repath = 0.4;
    return !!p;
  }
  freeze(sec: number): void {
    if (this.state === 'away') return;
    if (this.state !== 'frozen') {
      this.back = this.state;
      this.shots++;
    }
    this.state = 'frozen';
    this.t = sec;
    this.speed = 0;
    this.reveal();
    this.actor.play('frozen', { fade: 0.08 });
    this.sound.play('walker_freeze', { pos: [this.x, this.y + 1.8, this.z] });
  }
  reveal(): void {
    this.seen = true;
    setLayer(this.model.root, LAYER.both);
  }
  vanish(): void {
    this.state = 'away';
    this.pending = null;
    this.model.root.visible = false;
    this.seen = false;
    this.aware = 0;
    this.bored = 55 + Math.random() * 45;
    this.breath?.stop(0.8);
    this.breath = null;
  }
  forget(): void {
    this.tricked = this.shots = 0;
  }
  dist(p: { x: number; z: number }): number {
    return this.state === 'away' ? 1e9 : Math.hypot(p.x - this.x, p.z - this.z);
  }
  /** 0 calm, 1 about to be caught. */
  danger(p: Prey): number {
    const d = this.dist(p);
    if (d > 60) return 0;
    const hot = this.state === 'chase' || this.below,
      base = hot
        ? 0.55
        : this.state === 'frozen' || this.state === 'leave'
          ? 0.12
          : this.state === 'wait'
            ? 0.3
            : this.state === 'stalk'
              ? 0.24
              : 0.16;
    return clamp(base + (1 - clamp((d - 2) / 22, 0, 1)) * (hot ? 0.45 : 0.3) + 0.12 * this.aware, 0, 1);
  }
  /** She is down in the canal. Whatever it was doing, it comes to the edge and jumps in after her. */
  trap(p: Prey): void {
    if (this.below || this.state === 'frozen') return;
    const side = p.x > 8 ? -1 : p.x < -8 ? 1 : Math.random() < 0.5 ? -1 : 1,
      near = this.state !== 'away' && this.dist(p) < 26;
    if (!near) {
      const x = clamp(p.x + side * 17, -31, 31);
      this.start(x, canalMid(x) - 4.2, p.x, p.z);
    }
    this.state = 'rim';
    this.path = [];
    this.aware = 1;
    this.t = 9;
    this.hop.tz = Math.sign(this.z - canalMid(this.x)) || -1;
    this.sound.play('walker_scream', { pos: [this.x, this.y + 2, this.z] });
  }
  /** How fast it becomes sure of her, per second. Sight needs a clear line and the front of its head; hearing needs neither. Snowfall hides her, a lit flashlight gives her away. */
  private sense(p: Prey, d: number, safe: boolean): number {
    const storm = this.level.weather.storm;
    let v = 0;
    const angle = Math.abs(wrapAngle(Math.atan2(p.x - this.x, p.z - this.z) - this.yaw)),
      far =
        ((p.noise > 0.8 ? WALKER.seeRun : p.noise > 0.1 ? WALKER.seeWalk : WALKER.seeStill) +
          (p.torch ? WALKER.seeTorch : 0) +
          (safe ? 6 : 0)) *
        this.level.sight;
    if (d < far && angle < 1.35 && this.sees(this.x, this.y + 2.2, this.z, p.x, p.z)) v = Math.max(v, 0.5 + 2.4 * (1 - d / far));
    const ear = (p.noise > 0.8 ? 15 : p.noise > 0.3 ? 7 : p.noise > 0.05 ? 2.6 : 0) * (1 - 0.65 * storm);
    if (d < ear) v = Math.max(v, 0.35 + 1.5 * (1 - d / ear));
    if (d < WALKER.feel) v = 5;
    return v;
  }
  update(dt: number, p: Prey): void {
    if (this.pending && (this.pendingT -= dt) < 0) {
      const [x, z] = this.pending;
      this.pending = null;
      this.arrive(p, x, z);
    }
    const low = p.y < -2.4 && Math.abs(p.z - canalMid(p.x)) < 3.2,
      haven = low ? null : this.level.havenAt(p.x, p.z);
    if (this.state === 'away') {
      if (this.restless && this.enabled && !haven && (this.bored -= dt) < 0) {
        this.bored = 60 + Math.random() * 50;
        this.hear(p.x + (Math.random() - 0.5) * 22, p.z + (Math.random() - 0.5) * 22);
      }
      return;
    }
    const d = this.dist(p);
    let want = 0;
    this.t -= dt;
    this.repath -= dt;
    const s = this.state === 'frozen' || this.below ? 0 : this.sense(p, d, !!haven);
    this.aware = clamp(this.aware + (s > 0 ? s : -0.16) * dt, 0, 1);
    if (s > 0) this.last = { x: p.x, z: p.z, vx: p.vx ?? 0, vz: p.vz ?? 0 };
    const knows = this.aware >= 1 && !haven;
    switch (this.state) {
      case 'coming':
        want = WALKER.walk * (this.aware > 0.4 ? 1.25 : 1);
        if (knows) this.notice();
        else if (this.canStalk(p, d, haven)) ((this.state = 'stalk'), (this.t = 9 + Math.random() * 9));
        else if (this.follow(dt, want)) this.look();
        break;
      case 'search':
        if (knows) {
          this.notice();
          break;
        }
        if (this.path.length) {
          want = WALKER.walk;
          this.follow(dt, want);
          if (!this.path.length) this.wander = 1.6;
        } else if ((this.wander -= dt) < 0) {
          const n = this.spots.shift();
          if (n) this.route(n[0], n[1]);
          else if (this.t < 0 || this.tricked > 1) this.withdraw(p);
          else this.wander = 1;
        } else this.yaw += Math.sin(this.wander * 3.1) * dt * 1.5;
        break;
      case 'stalk': {
        /* Follows while her back is turned, stands still when she turns round. */
        if (haven) {
          this.state = 'wait';
          this.t = WALKER.waitS;
          break;
        }
        const watched = this.watched(p) && d < 26;
        if (d < 5.5 || this.t < 0 || (p.noise > 0.8 && d < 14)) {
          this.aware = 1;
          this.notice();
          break;
        }
        if (!watched) {
          const gap = 6.5 + Math.max(0, this.t) * 0.5;
          if (d > gap) {
            want = clamp((p.noise > 0.05 ? 2.3 : 1.2) + (d - gap) * 0.25, 1, 3.1);
            if (this.repath < 0) this.route(p.x, p.z);
            this.follow(dt, want);
          } else this.face(p.x, p.z, dt, 5);
        }
        if (d > 34) this.look();
        break;
      }
      case 'notice':
        this.face(p.x, p.z, dt, 9);
        if (this.t < 0) {
          this.state = 'chase';
          this.weave = 0;
          this.route(p.x, p.z);
        }
        break;
      case 'chase': {
        want = WALKER.run + Math.min(0.35, this.tricked * 0.12);
        this.weave += dt;
        if (haven) {
          const e = Math.hypot(this.x - haven.x, this.z - haven.z);
          if (e < haven.r + WALKER.edgeM + 0.4) {
            this.tricked++;
            this.state = 'wait';
            this.t = WALKER.waitS * (0.7 + Math.random() * 0.7);
            this.round = Math.random() < 0.5 ? -1 : 1;
            break;
          }
        }
        if (d < WALKER.catchM && !haven) {
          this.grab(p);
          this.onCatch();
          return;
        }
        const clear = s > 0 && this.sees(this.x, this.y + 2.2, this.z, p.x, p.z);
        if (clear && d < 8 && !haven) {
          /* After it has been photographed twice it no longer comes straight. */ const w =
              this.shots > 1 && d > 3.2 ? Math.sin(this.weave * 3.4) * 1.9 : 0,
            nx = (p.x - this.x) / d,
            nz = (p.z - this.z) / d;
          this.step(p.x - nz * w, p.z + nx * w, want, dt);
        } else if (s > 0 || this.aware > 0.55) {
          /* Runs to where she will be, not to where she is. */ if (this.repath < 0) {
            const lead = clamp(d / WALKER.run, 0, 1.6) * (s > 0 ? 0.75 : 0.4),
              gx = this.last.x + this.last.vx * lead,
              gz = this.last.z + this.last.vz * lead,
              ok =
                this.paths.isOpen(gx, gz) && !this.level.havenAt(gx, gz)
                  ? this.route(gx, gz)
                  : this.route(this.last.x, this.last.z);
            if (!ok) {
              this.withdraw(p);
              break;
            }
          }
          if (this.follow(dt, want) && s <= 0) this.look();
        } else this.look();
        break;
      }
      case 'wait': {
        /* Walks round the edge of the light, and is on her the moment she steps out. */
        if (!haven) {
          if (d < 24) {
            this.aware = 1;
            this.notice(0.3);
          } else this.look();
          break;
        }
        if (this.t < 0) {
          this.withdraw(p);
          break;
        }
        const a = Math.atan2(this.x - haven.x, this.z - haven.z) + this.round * 0.35,
          R = haven.r + WALKER.edgeM + 0.5,
          nx = haven.x + Math.sin(a) * R,
          nz = haven.z + Math.cos(a) * R,
          stand = Math.sin(this.t * 0.9) > 0.35 || !this.paths.isOpen(nx, nz);
        if (!this.paths.isOpen(nx, nz)) this.round *= -1;
        if (stand) this.face(p.x, p.z, dt, 4);
        else {
          want = WALKER.walk * 0.7;
          this.step(nx, nz, want, dt);
        }
        break;
      }
      case 'lurk':
        /* Seems to be gone. It is not. */ if (knows) {
          if (d > 9 && !this.watched(p)) {
            this.state = 'stalk';
            this.t = 7 + Math.random() * 8;
          } else this.notice(d < 5 ? 0.35 : undefined);
          break;
        }
        if (this.path.length) {
          want = WALKER.walk * 1.15;
          this.follow(dt, want);
          break;
        }
        this.face(p.x, p.z, dt, 2);
        if (this.t < 0) this.go();
        break;
      case 'leave':
        want = WALKER.walk * 1.2;
        if (knows && d < 16) this.notice();
        else if (this.follow(dt, want) || this.t < 0) this.vanish();
        break;
      case 'frozen':
        if (this.t < 0) {
          if (low) {
            this.state = this.back === 'pit' ? 'pit' : 'rim';
            this.t = 9;
          } else if (d < 22) {
            this.aware = 1;
            this.state = 'chase';
            this.route(p.x, p.z);
            this.last = { x: p.x, z: p.z, vx: 0, vz: 0 };
          } else this.look();
        }
        break;
      case 'rim': {
        if (!low) {
          this.look();
          break;
        }
        const side = Math.sign(this.hop.tz) || 1,
          rz = canalMid(this.x) + side * 4.1;
        want = 6;
        this.step(p.x + clamp(this.x - p.x, -4.5, 4.5), rz, want, dt, true);
        if ((Math.abs(this.x - p.x) < 6.5 && Math.abs(this.z - rz) < 1.4) || this.t < 0) {
          const dir = Math.sign(this.x - p.x) || 1,
            tx = clamp(p.x + dir * 5, -32.5, 32.5);
          this.hop = { x: this.x, y: this.y, z: this.z, tx, tz: canalMid(tx), k: 0 };
          this.state = 'leap';
          this.sound.play('walker_near', { gain: 0.8 });
        }
        break;
      }
      case 'leap': {
        const h = this.hop;
        h.k += dt / 0.95;
        const k = Math.min(1, h.k),
          y1 = this.level.land.height(h.tx, h.tz);
        this.x = h.x + (h.tx - h.x) * k;
        this.z = h.z + (h.tz - h.z) * k;
        this.y = h.y + (y1 - h.y) * k + Math.sin(k * Math.PI) * 1.5;
        this.face(p.x, p.z, dt, 8);
        if (k >= 1) {
          this.y = y1;
          this.state = 'pit';
          this.sound.play('fall_thud', { pos: [this.x, this.y, this.z], gain: 1.1 });
          this.sound.play('ice', { pos: [this.x, this.y, this.z] });
          this.level.effects.burst('powder', 26, this.model.root.position, 2.4, 1.2);
        }
        break;
      }
      case 'pit':
        if (!low) {
          this.look();
          break;
        }
        want = WALKER.run + 0.5;
        if (d < WALKER.catchM) {
          this.grab(p);
          this.onCatch();
          return;
        }
        this.step(p.x, Math.abs(p.x - this.x) < 3 ? p.z : canalMid(this.x + Math.sign(p.x - this.x)), want, dt, true);
        break;
    }
    if (this.state === 'notice' || (this.state === 'rim' && this.t > 8.1))
      this.actor.play('scream', { once: true, fade: 0.08, rate: this.state === 'notice' ? Math.min(2.2, 0.9 / this.cry) : 1 });
    else if (this.state !== 'frozen') {
      const v = this.speed;
      if (this.state === 'leap' || v > 2.8)
        this.actor.play('run', { fade: 0.2, rate: this.state === 'leap' ? 0.5 : v / WALKER.run });
      else if (v > 0.25) this.actor.play('walk', { fade: 0.3, rate: v / WALKER.walk });
      else this.actor.play('idle', { fade: 0.4 });
    }
    if (!want) this.speed = damp(this.speed, 0, 8, dt);
    if (this.state !== 'leap') {
      const g = this.floor();
      this.y = Math.abs(g - this.y) > 2 ? g : damp(this.y, g, 14, dt);
    }
    const r = this.model.root;
    r.position.set(this.x, this.y, this.z);
    r.rotation.y = this.yaw;
    this.actor.update(dt);
    this.breath?.setPos([this.x, this.y + 2.2, this.z]);
    this.breath?.setGain(this.state === 'stalk' ? 0.45 : this.state === 'lurk' ? 0.25 : 1, 0.6);
  }
  private floor(): number {
    return this.state === 'pit' || (this.state === 'frozen' && this.back === 'pit')
      ? this.level.land.height(this.x, this.z)
      : this.paths.ground(this.x, this.z);
  }
  /** Is she looking its way? */
  private watched(p: Prey): boolean {
    if (p.yaw === undefined) return false;
    return (
      Math.abs(wrapAngle(Math.atan2(-(this.x - p.x), -(this.z - p.z)) - p.yaw)) < 0.85 &&
      this.sees(p.x, p.y + 1.6, p.z, this.x, this.z)
    );
  }
  private canStalk(p: Prey, d: number, haven: unknown): boolean {
    return !haven && this.aware > 0.3 && this.aware < 1 && d > 8 && d < 24 && !this.watched(p);
  }
  /** Goes over the places she may have gone to: on along her way, and behind the nearest cover. */
  private look(): void {
    this.state = 'search';
    this.t = WALKER.searchS;
    this.wander = 0;
    this.path = [];
    const l = this.last.x || this.last.z ? this.last : { x: this.goal[0], z: this.goal[1], vx: 0, vz: 0 },
      v = Math.hypot(l.vx, l.vz),
      a = v > 0.3 ? Math.atan2(l.vx, l.vz) : this.yaw;
    this.spots = [];
    for (const [k, r] of [
      [0, 9],
      [0.9, 7],
      [-0.9, 7],
      [2.4, 6],
    ] as const) {
      const x = l.x + Math.sin(a + k) * r,
        z = l.z + Math.cos(a + k) * r;
      if (this.paths.isOpen(x, z) && !this.level.havenAt(x, z)) this.spots.push([x, z]);
    }
    this.aware = Math.min(this.aware, 0.6);
    this.last = { x: 0, z: 0, vx: 0, vz: 0 };
  }
  /** Walks off into the dark, but stays where it can see the way out of the light. */
  private withdraw(p: Prey): void {
    let best: [number, number] | null = null,
      score = -1e9;
    for (let i = 0; i < 26; i++) {
      const a = i * 2.399,
        r = 13 + ((i * 0.618) % 1) * 11,
        x = p.x + Math.cos(a) * r,
        z = p.z + Math.sin(a) * r;
      if (!this.paths.isOpen(x, z) || this.level.havenAt(x, z, 2.5) || Math.abs(x) > YARD.x - 1.5 || z < YARD.north + 1.5)
        continue;
      const s = (this.sees(p.x, p.y + 1.6, p.z, x, z) ? 0 : 4) - Math.hypot(x - this.x, z - this.z) * 0.15;
      if (s > score && this.paths.find(this.x, this.z, x, z)) {
        score = s;
        best = [x, z];
      }
    }
    if (!best || !this.route(best[0], best[1])) {
      this.go();
      return;
    }
    this.state = 'lurk';
    this.t = 24 + Math.random() * 20;
    this.aware = 0;
    this.seen = false;
    setLayer(this.model.root, LAYER.finder);
  }
  private vanishSoon(): void {
    this.back = this.state;
    this.state = 'frozen';
    this.t = 99;
  }
  /** It has her: it stands right in front of her, for both eyes to see, and reaches. */
  grab(p: Prey, x = this.x, z = this.z): void {
    this.enabled = true;
    if (this.state === 'away') {
      this.start(x, z, p.x, p.z);
      this.breath?.stop(0.1);
      this.breath = null;
    }
    const dx = x - p.x,
      dz = z - p.z,
      d = Math.hypot(dx, dz) || 1,
      r = clamp(d, 1.5, 1.75);
    this.x = p.x + (dx / d) * r;
    this.z = p.z + (dz / d) * r;
    this.vanishSoon();
    this.y = this.floor();
    this.yaw = Math.atan2(-dx, -dz);
    this.path = [];
    this.reveal();
    const m = this.model.root;
    m.position.set(this.x, this.y, this.z);
    m.rotation.y = this.yaw;
    this.actor.play('reach', { once: true, restart: true, fade: 0.05 });
  }
  private cry = 0.9;
  private notice(sec: number = WALKER.noticeS): void {
    this.cry = sec;
    this.state = 'notice';
    this.t = sec;
    this.speed = 0;
    this.path = [];
    this.sound.play('walker_scream', { pos: [this.x, this.y + 2.2, this.z] });
    this.onChase();
  }
  private go(): void {
    this.state = 'leave';
    this.t = WALKER.leaveS;
    const a = Math.atan2(this.x, this.z + 40);
    for (let i = 0; i < 12; i++) {
      const b = a + (i % 2 ? 1 : -1) * i * 0.25,
        x = clamp(this.x + Math.sin(b) * 24, -32, 32),
        z = clamp(this.z + Math.cos(b) * 24, -82, 8);
      if (this.paths.isOpen(x, z) && this.route(x, z)) return;
    }
    this.path = [];
  }
  private face(x: number, z: number, dt: number, rate: number): void {
    this.yaw += wrapAngle(Math.atan2(x - this.x, z - this.z) - this.yaw) * Math.min(1, rate * dt);
  }
  private follow(dt: number, v: number): boolean {
    const n = this.path[0];
    if (!n) return true;
    if (Math.hypot(n[0] - this.x, n[1] - this.z) < 0.55) {
      this.path.shift();
      return !this.path.length;
    }
    this.step(n[0], n[1], v, dt);
    return false;
  }
  private step(x: number, z: number, v: number, dt: number, free = false): void {
    this.face(x, z, dt, 7);
    this.speed = damp(this.speed, v, 4, dt);
    const dx = x - this.x,
      dz = z - this.z,
      d = Math.hypot(dx, dz) || 1,
      k = Math.min(d, this.speed * dt),
      p = { x: this.x + (dx / d) * k, z: this.z + (dz / d) * k };
    if (!free) this.level.solids.push(p, 0.32, this.y + 0.6, this.y + 2.2);
    /* Warm light: it goes around the edge, never in. */
    if (!free)
      for (const h of this.level.havens) {
        if (!h.on) continue;
        const ex = p.x - h.x,
          ez = p.z - h.z,
          e = Math.hypot(ex, ez),
          R = h.r + WALKER.edgeM * 0.6;
        if (e < R && e > 0.01) {
          p.x = h.x + (ex / e) * R;
          p.z = h.z + (ez / e) * R;
          const side = Math.sign(ex * dz - ez * dx) || 1;
          p.x += (-ez / e) * k * side * -0.7;
          p.z += (ex / e) * k * side * -0.7;
        }
      }
    const m = Math.hypot(p.x - this.x, p.z - this.z);
    this.x = p.x;
    this.z = p.z;
    this.stride += m;
    const L = this.speed > 2.8 ? WALKER.strideRun : WALKER.strideWalk;
    if (this.stride > L) {
      this.stride = 0;
      this.foot = -this.foot;
      const k2 = 0.17 * this.foot;
      this.level.prints.add(this.x - Math.cos(this.yaw) * k2, this.z + Math.sin(this.yaw) * k2, this.yaw, 1, 0.34, 0.6);
      this.level.drifts.tread(this.x, this.z, 0.3, 0.25);
      this.sound.play('walker_step', {
        pos: [this.x, this.y, this.z],
        gain:
          (this.speed > 2.8 ? 1.25 : this.state === 'stalk' ? 0.5 : 0.95) * (1 - 0.4 * smooth(0.2, 1, this.level.weather.storm)),
      });
    }
  }
}
