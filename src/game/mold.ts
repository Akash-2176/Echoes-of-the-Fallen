import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Sound } from '../audio/sound';
import type { Labs } from '../world/labs';
import { dissolvable, LAYER, setLayer, type Cut, type Placed } from '../world/models';
import type { Paths } from '../world/paths';
import type { Solid } from '../world/solids';
import { Actor } from './actor';
import type { Prey } from './walker';
/** Metres, seconds. */
export const MOLD = {
  creep: 1.15,
  crawl: 3.75,
  flee: 5.2,
  wakeRun: 2.5,
  wakeWalk: 1.65,
  wakeStill: 1.25,
  wakeSneak: 0.75,
  windup: 0.62,
  leapS: 0.34,
  leapV: 7.2,
  catchM: 0.92,
  chaseS: 7.5,
  stunS: 5,
  loop: 1.05 / 0.3,
};
export type Guise = 'chair_lab' | 'stool_lab' | 'gas_bottle' | 'trolley' | 'cabinet_file';
const SIZE: Record<Guise, readonly [number, number, number]> = {
  chair_lab: [0.23, 0.25, 0.95],
  stool_lab: [0.2, 0.2, 0.66],
  gas_bottle: [0.13, 0.13, 1.45],
  trolley: [0.41, 0.25, 0.95],
  cabinet_file: [0.23, 0.33, 1.42],
};
export interface Spot {
  x: number;
  z: number;
  rot: number;
  as: readonly Guise[];
}
/** Where a thing of that kind could stand, and nobody would think twice. */
export const SPOTS: readonly Spot[] = [
  { x: 0.75, z: -9.6, rot: -2.4, as: ['chair_lab'] },
  { x: -1.15, z: -4.9, rot: 1.4, as: ['chair_lab', 'stool_lab'] },
  { x: 1.15, z: -13.4, rot: -1.5, as: ['stool_lab', 'chair_lab', 'gas_bottle'] },
  { x: -1.2, z: -17.6, rot: 1.6, as: ['chair_lab', 'gas_bottle'] },
  { x: 1.2, z: -18.6, rot: -1.7, as: ['cabinet_file', 'chair_lab'] },
  { x: -1.15, z: -25.2, rot: 1.2, as: ['chair_lab', 'trolley', 'stool_lab'] },
  { x: -10.6, z: -15.55, rot: 0.6, as: ['stool_lab', 'chair_lab'] },
  { x: -3.2, z: -14.6, rot: 2.2, as: ['stool_lab', 'chair_lab'] },
  { x: -8.3, z: -11.6, rot: 2.8, as: ['stool_lab'] },
  { x: -5.9, z: -18.3, rot: 0.3, as: ['trolley', 'stool_lab'] },
  { x: -11.6, z: -17.6, rot: 1.4, as: ['gas_bottle', 'chair_lab'] },
  { x: 5.1, z: -21.6, rot: 2.6, as: ['chair_lab', 'stool_lab'] },
  { x: 7.4, z: -20.4, rot: -1.2, as: ['stool_lab', 'chair_lab', 'trolley'] },
  { x: 3.0, z: -18.3, rot: 0.9, as: ['trolley', 'chair_lab'] },
  { x: 9.0, z: -25.4, rot: -0.4, as: ['chair_lab', 'gas_bottle'] },
  { x: 2.4, z: -9.7, rot: 0.8, as: ['gas_bottle', 'stool_lab'] },
  { x: -6.3, z: -29.5, rot: 0.1, as: ['gas_bottle', 'cabinet_file', 'chair_lab'] },
  { x: 6.6, z: -27.5, rot: 3.1, as: ['cabinet_file', 'trolley', 'gas_bottle'] },
  { x: 10.6, z: -29.5, rot: 0.1, as: ['gas_bottle', 'chair_lab'] },
  { x: -2.6, z: -27.45, rot: 3.1, as: ['chair_lab', 'gas_bottle'] },
  { x: 11.0, z: -34.8, rot: 0.6, as: ['gas_bottle', 'trolley'] },
  { x: 1.3, z: -32.6, rot: 2.9, as: ['chair_lab', 'gas_bottle'] },
  { x: 4.2, z: -40.6, rot: -1.5, as: ['trolley', 'cabinet_file'] },
  { x: 1.2, z: -42.6, rot: -0.4, as: ['chair_lab'] },
];
/** off: not here. still: a piece of furniture. creep: moves while nobody looks. wake: opens. leap. chase. stun: burned by a photo. flee: runs to hide. settle: becomes furniture again. held: has her. calm: it lets her pass. */
export type MoldState = 'off' | 'still' | 'creep' | 'wake' | 'leap' | 'chase' | 'stun' | 'flee' | 'settle' | 'held' | 'calm';
export class Mold {
  state: MoldState = 'off';
  x = 0;
  z = 0;
  yaw = 0;
  as: Guise = 'chair_lab';
  /** the first one only frightens her */ gentle = false;
  readonly actor: Actor;
  readonly body: Placed;
  private guises = new Map<Guise, { p: Placed; cut: Cut }>();
  solid: Solid | null = null;
  t = 0;
  linger = 0;
  speed = 0;
  path: [number, number][] = [];
  repath = 0;
  stride = 0;
  hide = 0;
  shown = false;
  spot: Spot | null = null;
  scrape = 0;
  vx = 0;
  vz = 0;
  moved = false;
  private phase = Math.random() * 6;
  private cutTo = 0;
  constructor(
    private labs: Labs,
    readonly id: number,
  ) {
    this.body = labs.models.place('mold', labs.scene, [0, -20, 0], {});
    this.actor = new Actor(this.body.root, this.body.clips);
    this.actor.play('fold');
    this.actor.update(id * 1.3);
    this.body.root.visible = false;
    for (const g of Object.keys(SIZE) as Guise[]) {
      const p = labs.models.place(g, labs.scene, [0, -20, 0], {});
      setLayer(p.root, LAYER.eye);
      p.root.visible = false;
      this.guises.set(g, { p, cut: dissolvable(p.root) });
    }
  }
  get cuts(): Cut[] {
    return [...this.guises.values()].map((g) => g.cut);
  }
  get active(): boolean {
    return this.state === 'wake' || this.state === 'leap' || this.state === 'chase';
  }
  get hidden(): boolean {
    return this.state === 'still' || this.state === 'creep';
  }
  /** Stands here as a thing. */
  stand(x: number, z: number, rot: number, as: Guise): void {
    this.x = x;
    this.z = z;
    this.yaw = rot;
    this.as = as;
    this.state = 'still';
    this.path = [];
    this.speed = 0;
    this.linger = 0;
    this.shown = false;
    this.cutTo = 0;
    for (const [n, g] of this.guises) {
      g.p.root.visible = n === as;
      g.cut.value = 0;
    }
    setLayer(this.body.root, LAYER.finder);
    this.body.root.visible = true;
    this.actor.play('fold', { fade: 0.2 });
    this.block(true);
    this.pose(0, 9);
  }
  off(): void {
    this.state = 'off';
    this.body.root.visible = false;
    for (const g of this.guises.values()) g.p.root.visible = false;
    this.block(false);
  }
  /** What a thing of its kind would block, it blocks too. */
  block(on: boolean): void {
    if (this.solid) {
      this.labs.solids.drop(this.solid);
      this.solid = null;
    }
    if (on) {
      const [a, b, h] = SIZE[this.as];
      this.solid = this.labs.solids.add(this.x, this.z, a, b, this.yaw, 0, h, 'mold');
    }
  }
  /** The disguise falls: from now on the eye sees it too. */
  reveal(): void {
    if (this.shown) return;
    this.shown = true;
    this.cutTo = 1;
    setLayer(this.body.root, LAYER.both);
    this.block(false);
  }
  /** It folds up; the thing grows back over it. */
  cover(as: Guise): void {
    this.as = as;
    for (const [n, g] of this.guises) {
      g.p.root.visible = n === as;
      g.cut.value = n === as ? 1 : 0;
    }
    this.cutTo = 0;
  }
  pose(dt: number, d: number): void {
    this.phase += dt;
    const r = this.body.root;
    r.position.set(this.x, 0, this.z);
    r.rotation.y = this.yaw;
    const g = this.guises.get(this.as)!;
    if (g.p.root.visible) {
      g.p.root.position.set(this.x, 0, this.z);
      g.p.root.rotation.y = this.yaw;
      /* A thing does not breathe. */ const k = this.hidden ? 0.013 * smooth(6, 2, d) * Math.sin(this.phase * 1.55) : 0;
      g.p.root.scale.set(1 - k * 0.7, 1 + k, 1 - k * 0.7);
    }
    g.cut.value = clamp(
      g.cut.value +
        Math.sign(this.cutTo - g.cut.value) * Math.min(Math.abs(this.cutTo - g.cut.value), dt * (this.cutTo ? 3.2 : 1.3)),
      0,
      1,
    );
    if (g.cut.value >= 1 && this.cutTo) g.p.root.visible = false;
    if (this.state === 'settle' && g.cut.value <= 0 && this.t < 0) {
      this.stand(this.x, this.z, this.yaw, this.as);
    }
  }
}
/** All of them together. Only one moves at a time, so that she can never be sure how many there are. */
export class Swarm {
  readonly molds: Mold[];
  onCatch: (m: Mold) => void = () => {};
  onWake: (m: Mold) => void = () => {};
  onStir: (m: Mold) => void = () => {};
  /** she came round and it stands closer than before */ onBehind: (m: Mold) => void = () => {};
  /** how often film has beaten them: they get faster */ burned = 0;
  private breath: LoopHandle | null = null;
  private breathAt: Mold | null = null;
  private rest = 12;
  private crawlT = 0;
  constructor(
    private labs: Labs,
    private paths: Paths,
    private sound: Sound,
    count = 5,
  ) {
    this.molds = Array.from({ length: count }, (_, i) => new Mold(labs, i));
  }
  get cuts(): Cut[] {
    return this.molds.flatMap((m) => m.cuts);
  }
  /** The one that is after her, or null. */
  get hunter(): Mold | null {
    return this.molds.find((m) => m.active) ?? null;
  }
  clear(): void {
    for (const m of this.molds) m.off();
    this.breath?.stop(0.3);
    this.breath = null;
    this.breathAt = null;
    this.rest = 12;
  }
  put(i: number, spot: number, as?: Guise): Mold {
    const m = this.molds[i]!,
      s = SPOTS[spot]!;
    m.stand(s.x, s.z, s.rot, as ?? s.as[0]!);
    m.spot = s;
    m.hide = 0;
    return m;
  }
  danger(p: { x: number; z: number }): number {
    let v = 0;
    for (const m of this.molds) {
      if (!m.active) continue;
      const d = Math.hypot(m.x - p.x, m.z - p.z);
      v = Math.max(v, 0.6 + 0.4 * clamp(1 - (d - 1) / 9, 0, 1));
    }
    return v;
  }
  /** Is she looking at it? What stands at the edge of her eye counts as seen. */
  watched(m: { x: number; z: number }, p: Prey): boolean {
    const d = Math.hypot(m.x - p.x, m.z - p.z);
    if (d < 0.5) return true;
    return (
      Math.abs(wrapAngle(Math.atan2(-(m.x - p.x), -(m.z - p.z)) - (p.yaw ?? 0))) < 0.95 &&
      (this.clear2(p, m.x, m.z, 0.9) || this.clear2(p, m.x, m.z, 0.3))
    );
  }
  private clear2(p: Prey, x: number, z: number, y: number): boolean {
    return this.labs.solids.clear(p.x, p.y + 1.6, p.z, x, y, z, 'mold');
  }
  /** A loud thing happened: the nearest one that can get there begins to move. */
  hear(x: number, z: number, reach = 17): void {
    if (this.molds.some((m) => m.state === 'creep' || m.active)) return;
    let best: Mold | null = null,
      bd = reach;
    for (const m of this.molds) {
      if (m.state !== 'still' || m.gentle) continue;
      const w = this.paths.find(m.x, m.z, x, z);
      if (!w) continue;
      let l = 0,
        a = m.x,
        b = m.z;
      for (const [c, e] of w) {
        l += Math.hypot(c - a, e - b);
        a = c;
        b = e;
      }
      if (l < bd) {
        bd = l;
        best = m;
      }
    }
    if (best) this.stir(best);
  }
  private stir(m: Mold): void {
    m.state = 'creep';
    m.t = 14 + Math.random() * 6;
    m.repath = 0;
    m.scrape = 0.1;
    m.moved = false;
    m.block(false);
  }
  /** The photo burns the lie away, and it hurts. */
  burn(m: Mold): void {
    m.reveal();
    m.state = 'stun';
    m.t = MOLD.stunS;
    m.speed = 0;
    m.path = [];
    m.gentle = false;
    this.burned++;
    m.actor.play('flinch', { fade: 0.08 });
    this.sound.play('mold_burn', { pos: [m.x, 0.7, m.z] });
  }
  /** The cell was purged: every one of them knows. */
  rage(p: Prey): void {
    for (const m of this.molds) {
      if (m.state === 'off' || m.state === 'stun') continue;
      m.gentle = false;
      this.wake(m, p, 0.8 + m.id * 0.5);
      m.hide = -10;
    }
  }
  /** The cell was opened: they stand and watch her go. */
  soothe(): void {
    for (const m of this.molds)
      if (m.state !== 'off') {
        m.reveal();
        m.state = 'calm';
        m.path = [];
        m.actor.play('fold', { fade: 0.8, rate: 0.6 });
      }
  }
  private wake(m: Mold, p: Prey, sec = MOLD.windup): void {
    m.reveal();
    m.state = 'wake';
    m.t = sec;
    m.speed = 0;
    m.path = [];
    m.yaw = Math.atan2(p.x - m.x, p.z - m.z);
    m.actor.play('open', { once: true, restart: true, fade: 0.1 });
    this.sound.play('mold_open', { pos: [m.x, 0.7, m.z] });
    this.sound.play('mold_shriek', { pos: [m.x, 0.8, m.z], delay: 0.25 });
    this.onWake(m);
  }
  /** Runs off to a place where such a thing could stand, as far from her eyes as it can get. */
  private flee(m: Mold, p: Prey): void {
    let best: Spot | null = null,
      bs = -1e9;
    for (const s of SPOTS) {
      if (
        this.molds.some((o) => o !== m && o.state !== 'off' && Math.hypot(o.x - s.x, o.z - s.z) < 1.2) ||
        this.labs.havenAt(s.x, s.z, 1)
      )
        continue;
      const d = Math.hypot(s.x - p.x, s.z - p.z),
        own = Math.hypot(s.x - m.x, s.z - m.z);
      if (d < 7 || !this.paths.find(m.x, m.z, s.x, s.z)) continue;
      const v = (this.clear2(p, s.x, s.z, 0.8) ? 0 : 9) - Math.abs(d - 13) * 0.5 - own * 0.15 + Math.random() * 3;
      if (v > bs) {
        bs = v;
        best = s;
      }
    }
    m.state = 'flee';
    m.t = 14;
    m.spot = best;
    m.block(false);
    const w = best && this.paths.find(m.x, m.z, best.x, best.z);
    m.path = w ? [...w.slice(1), [best!.x, best!.z]] : [];
    m.speed = 0;
  }
  update(dt: number, p: Prey, eyes: boolean): void {
    const L = this.labs,
      haven = L.havenAt(p.x, p.z),
      busy = this.molds.some((m) => m.state === 'creep' || m.active);
    this.rest -= dt;
    for (const m of this.molds) {
      if (m.state === 'off') continue;
      const d = Math.hypot(p.x - m.x, p.z - m.z);
      m.t -= dt;
      m.repath -= dt;
      switch (m.state) {
        case 'still': {
          if (haven || !eyes) {
            m.linger = 0;
            break;
          }
          const r = p.noise > 0.8 ? MOLD.wakeRun : p.noise > 0.3 ? MOLD.wakeWalk : p.noise > 0.02 ? MOLD.wakeSneak : 0;
          const see = d < 3 && this.clear2(p, m.x, m.z, 0.8);
          m.linger =
            see && d < 2.7 && p.noise < 0.02 ? m.linger + dt * (d < MOLD.wakeStill ? 2.4 : 1) : Math.max(0, m.linger - dt * 2);
          if (see && (d < r || m.linger > 7)) {
            this.wake(m, p);
            break;
          }
          if (m.moved && d < 6 && this.watched(m, p)) {
            m.moved = false;
            this.onBehind(m);
          }
          /* Left alone for a while, one of them gets curious. */ if (
            !busy &&
            this.rest < 0 &&
            !m.gentle &&
            d > 5 &&
            d < 15 &&
            !this.watched(m, p) &&
            Math.random() < dt * 0.35
          )
            this.stir(m);
          break;
        }
        case 'creep': {
          if (haven || m.t < 0 || !eyes) {
            if (!this.watched(m, p) || m.t < -3) this.stop(m);
            break;
          }
          if (d < 2.3) {
            this.stop(m);
            break;
          }
          if (this.watched(m, p)) {
            m.speed = 0;
            if (m.t < 9 && Math.random() < dt * 0.3) this.stop(m);
            break;
          }
          if (m.repath < 0) {
            m.repath = 0.8;
            const w = this.paths.find(m.x, m.z, p.x, p.z);
            if (!w) {
              this.stop(m);
              break;
            }
            m.path = w.slice(1);
          }
          const go = MOLD.creep * (1 + Math.min(0.5, this.burned * 0.1));
          m.speed = damp(m.speed, go, 5, dt);
          if (this.follow(m, dt, m.speed, false)) m.moved = true;
          if ((m.scrape -= dt) < 0) {
            m.scrape = 1.1 + Math.random() * 1.3;
            this.sound.play('mold_scrape', { pos: [m.x, 0.1, m.z] });
          }
          break;
        }
        case 'wake':
          this.face(m, p.x, p.z, dt, 7);
          if (m.t < 0) {
            if (m.gentle) {
              m.gentle = false;
              this.flee(m, p);
              m.actor.play('crawl', { fade: 0.1 });
              break;
            }
            m.state = 'leap';
            m.t = MOLD.leapS;
            const lead = 0.22,
              ax = p.x + (p.vx ?? 0) * lead - m.x,
              az = p.z + (p.vz ?? 0) * lead - m.z,
              l = Math.hypot(ax, az) || 1;
            m.vx = ax / l;
            m.vz = az / l;
            m.actor.play('grab', { once: true, restart: true, fade: 0.05 });
          }
          break;
        case 'leap': {
          const reach = Math.min(MOLD.leapV, d / MOLD.leapS + 1.5);
          this.shift(m, m.vx * reach * dt, m.vz * reach * dt);
          if (d < MOLD.catchM && !haven) {
            this.take(m, p);
            return;
          }
          if (m.t < 0) {
            m.state = 'chase';
            m.t = MOLD.chaseS + Math.min(3, this.burned * 0.6);
            m.actor.play('crawl', { fade: 0.12 });
            m.repath = 0;
          }
          break;
        }
        case 'chase': {
          if (haven && Math.hypot(m.x - haven.x, m.z - haven.z) < haven.r + 1) {
            this.flee(m, p);
            break;
          }
          if (d < MOLD.catchM && !haven) {
            this.take(m, p);
            return;
          }
          if (m.t < 0 && m.hide > -5) {
            this.flee(m, p);
            break;
          }
          const direct = d < 5 && this.clear2(p, m.x, m.z, 0.5);
          if (direct) m.path = [[p.x + (p.vx ?? 0) * 0.15, p.z + (p.vz ?? 0) * 0.15]];
          else if (m.repath < 0) {
            m.repath = 0.3;
            const w = this.paths.find(m.x, m.z, p.x, p.z);
            if (w) m.path = w.slice(1);
            else {
              this.flee(m, p);
              break;
            }
          }
          m.speed = damp(m.speed, MOLD.crawl + Math.min(0.5, this.burned * 0.08), 6, dt);
          this.follow(m, dt, m.speed, true);
          break;
        }
        case 'stun':
          if (m.t < 0) {
            this.flee(m, p);
            m.actor.play('crawl', { fade: 0.15 });
            this.sound.play('mold_shriek', { pos: [m.x, 0.6, m.z], gain: 0.6 });
          }
          break;
        case 'flee': {
          m.speed = damp(m.speed, MOLD.flee, 5, dt);
          m.actor.play('crawl', { fade: 0.1 });
          if (!m.path.length || m.t < 0) {
            if (!this.watched(m, p) || m.t < 4) {
              const s = m.spot;
              m.yaw = s ? s.rot : m.yaw;
              m.state = 'settle';
              m.t = 0.9;
              m.actor.play('fold', { fade: 0.5 });
              const as = s?.as ?? ['chair_lab' as const];
              m.cover(as[Math.floor(Math.random() * as.length)]!);
              this.sound.play('mold_settle', { pos: [m.x, 0.6, m.z] });
              this.rest = 14;
            }
            break;
          }
          this.follow(m, dt, m.speed, true);
          break;
        }
        case 'calm':
          this.face(m, p.x, p.z, dt, 1.2);
          break;
        case 'settle':
        case 'held':
          break;
      }
      if (m.state === 'chase' || m.state === 'flee') {
        m.actor.rate(clamp(m.speed / MOLD.loop, 0.4, 1.7));
        if ((this.crawlT -= dt) < 0) {
          this.crawlT = 0.17;
          this.sound.play('mold_crawl', { pos: [m.x, 0.05, m.z] });
        }
      }
      if (d < 22 || m.shown) {
        m.actor.update(dt);
        m.pose(dt, d);
      }
    }
    /* What hides nearby can be heard breathing, if she stands still and listens. */
    let near: Mold | null = null,
      nd = 6.5;
    for (const m of this.molds) {
      if (!m.hidden && m.state !== 'calm') continue;
      const d = Math.hypot(p.x - m.x, p.z - m.z);
      if (d < nd) {
        nd = d;
        near = m;
      }
    }
    if (near !== this.breathAt) {
      this.breath?.stop(0.6);
      this.breath = null;
      this.breathAt = near;
      if (near) this.breath = this.sound.loop('mold_breath', { pos: [near.x, 0.6, near.z], gain: 0.8 });
    }
    if (near) this.breath?.setPos([near.x, 0.6, near.z]);
  }
  private stop(m: Mold): void {
    const { x, z, yaw, as, moved } = m;
    m.stand(x, z, yaw, as);
    m.moved = moved;
    this.rest = 16 + Math.random() * 14;
  }
  /** It has her: right in front of her face. */
  private take(m: Mold, p: Prey): void {
    const dx = m.x - p.x,
      dz = m.z - p.z,
      d = Math.hypot(dx, dz) || 1,
      r = 1.12;
    m.reveal();
    m.x = p.x + (dx / d) * r;
    m.z = p.z + (dz / d) * r;
    m.yaw = Math.atan2(-dx, -dz);
    const leapt = m.state === 'leap';
    m.state = 'held';
    m.actor.play('grab', { once: true, restart: !leapt, fade: 0.04 });
    m.pose(0.4, 0);
    this.sound.play('mold_shriek', { pos: [m.x, 1, m.z] });
    this.onCatch(m);
  }
  private face(m: Mold, x: number, z: number, dt: number, rate: number): void {
    m.yaw += wrapAngle(Math.atan2(x - m.x, z - m.z) - m.yaw) * Math.min(1, rate * dt);
  }
  private follow(m: Mold, dt: number, v: number, turn: boolean): boolean {
    const n = m.path[0];
    if (!n) return false;
    const dx = n[0] - m.x,
      dz = n[1] - m.z,
      d = Math.hypot(dx, dz);
    if (d < 0.22) {
      m.path.shift();
      return true;
    }
    if (turn) this.face(m, n[0], n[1], dt, 9);
    const k = Math.min(d, v * dt);
    return this.shift(m, (dx / d) * k, (dz / d) * k);
  }
  /** Moves it, but not through walls and never into warm light. */
  private shift(m: Mold, dx: number, dz: number): boolean {
    const p = { x: m.x + dx, z: m.z + dz };
    this.labs.solids.push(p, 0.24, 0.2, 0.9);
    for (const h of this.labs.havens) {
      if (!h.on) continue;
      const ex = p.x - h.x,
        ez = p.z - h.z,
        e = Math.hypot(ex, ez),
        R = h.r + 0.35;
      if (e < R && e > 0.01 && this.labs.solids.clear(h.x, 1.5, h.z, p.x, 1.2, p.z, 'mold')) {
        p.x = h.x + (ex / e) * R;
        p.z = h.z + (ez / e) * R;
      }
    }
    const was = Math.hypot(p.x - m.x, p.z - m.z);
    m.x = p.x;
    m.z = p.z;
    return was > 1e-4;
  }
}
