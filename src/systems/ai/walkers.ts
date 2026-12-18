/* Shadow Walker AI (§4 Enemies "Exist only in unlit space. Move at 3.2 m/s and recoil from the
   light cone"; §11 "Shadow Walker: Idle, then Wander (dark navmesh cells only), then Stalk (sees
   Maren in the dark), then Flee (in light), then Despawn (lit for 10 s)"; §11 Repel "held in the
   cone for 0.3 s, with clear line of sight, flees"; §11 Hearing "room noise above -30 dBFS
   alerts Walkers within 15 m"; §4 Lost thread; §13 beat 2 "the first Shadow Walker crosses a
   fence line far away, never close").

   The state machine, per Walker:
     idle    stands for a moment, then wanders.
     wander  walks to a random dark point; its path keeps to dark polygons.
     stalk   seen Maren in the dark (or heard her room): runs at her along dark polygons.
     flee    lit by a lamp, or held in the flashlight cone with line of sight for
             FLASHLIGHT_REPEL_HOLD_S: runs to a dark point away from Maren.
     despawn lit for WALKER_DESPAWN_LIT_S in total (cumulative over its life), caught her, or
             a scripted crossing ended: dissolves, then is removed.

   Maren and the light (a decision, recorded in DECISIONS): Maren is "in the dark" when she is
   not inside a lit volume (isLitAt). Her own flashlight does not make her safe: it gives her
   away (Walkers see her from WALKER_AI.visionRangeLightM instead of visionRangeDarkM), and it
   repels only the Walkers held in its cone. A Walker behind her can still catch her. Inside a
   lamp's light she cannot be seen or caught.

   Everything the AI needs from other systems is injected (WalkerDeps), so it runs the same
   against the game, the lab's scripted player and the Node tests. Randomness comes from the
   seeded 'walkers' stream. Poses are snapshot on the 12 Hz grid of the simulation clock, so
   the body moves on twos (§5); WalkerRenderSystem draws the snapshots. */

import { defineComponent, type Entity, type System, type World } from '../../core/ecs';
import { stream, type Pcg32 } from '../../core/rng';
import {
  FLASHLIGHT_HALF_ANGLE_DEG, FLASHLIGHT_RANGE_M, FLASHLIGHT_REPEL_HOLD_S, RIDGE_LAYOUT, WALKER_AI as A,
  WALKER_DESPAWN_LIT_S, WALKER_MIC_ALERT_DBFS, WALKER_MIC_RADIUS_M, WALKER_SPEED_MPS,
} from '../../core/tuning';
import type { WalkerNavMesh, XYZ } from './navmesh';
import { poseTick, walkerPose, WALKER_POSE_HZ, WALKER_CYCLE_M, type Gait, type WalkerBodies } from '../../gen/walker';

export const VERSION = 1;

export type WalkerState = 'idle' | 'wander' | 'stalk' | 'flee' | 'despawn';
export type DespawnReason = 'lit' | 'caught' | 'scripted' | 'too-close' | 'cleared';

declare module '../../core/events' {
  interface EventMap {
    /** A Walker changed state (prev null when it has just appeared). */
    'walker:state': { id: number; state: WalkerState; prev: WalkerState | null; reason: string; x: number; z: number };
    /** A Walker reached Maren in the dark: the lead tears the image to static and respawns her. */
    'walker:caught': { id: number; x: number; y: number; z: number };
    /** The nearest Walker within WALKER_AI.nearRadiusM, at WALKER_AI.nearHz; id null and
        distance Infinity once none is near. For audio and haptics. */
    'walker:near': { id: number | null; distance: number; state: WalkerState | null };
  }
}

/** The flashlight as the AI sees it this tick. */
export interface FlashlightQuery {
  on: boolean;
  /** Inside the beam's cone and range. */
  inCone(p: XYZ): boolean;
  /** Nothing solid between the lens and p. */
  hasLineOfSight(p: XYZ): boolean;
}

export interface WalkerDeps {
  nav: WalkerNavMesh;
  /** Maren's feet and her horizontal facing (unit). */
  player(): { position: XYZ; forward: XYZ };
  /** Inside a lit volume (lamps, lit rooms): not the flashlight. */
  isLitAt(p: XYZ): boolean;
  flashlight(): FlashlightQuery;
  /** True when the segment from a to b is blocked by solid geometry. */
  raycast(a: XYZ, b: XYZ): boolean;
  /** 0 day .. 1 full night. */
  nightAmount(): number;
  /** Room loudness in dBFS when the microphone sense is on (§9 feature 8), else null. */
  micLevelDbfs?(): number | null;
  /** Ground height; feet stand on it. Without it the navmesh's height is used. */
  groundHeight?(x: number, z: number): number;
}

/** A Walker's pose, sampled on the 12 Hz grid and held between samples. */
export interface PoseSnapshot { tick: number; x: number; y: number; z: number; yaw: number; gait: Gait; phase: number; t: number; presence: number }

export interface WalkerData {
  id: Entity;
  slot: number;
  seed: number;
  state: WalkerState;
  stateTime: number;
  pos: XYZ;
  yaw: number;
  phase: number;
  gait: Gait;
  speed: number;
  path: XYZ[];
  pathIndex: number;
  repathIn: number;
  idleFor: number;
  litTotal: number;
  coneHold: number;
  calmFor: number;
  lastSeen: XYZ | null;
  lostFor: number;
  presence: number;
  scripted: { to: XYZ } | null;
  despawnReason: DespawnReason | null;
  pose: PoseSnapshot;
}

export const WALKER = defineComponent<WalkerData>('walker');

const dist2 = (a: XYZ, b: XYZ): number => Math.hypot(a.x - b.x, a.z - b.z);
const dist3 = (a: XYZ, b: XYZ): number => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z);
const up = (p: XYZ, h: number): XYZ => ({ x: p.x, y: p.y + h, z: p.z });

/** A cone flashlight (§11 "35 degree half-angle, 14 m") for deps built from a position and
    direction; line of sight goes through the raycast. */
export function coneFlashlight(origin: XYZ, dir: XYZ, on: boolean, raycast: (a: XYZ, b: XYZ) => boolean): FlashlightQuery {
  const len = Math.hypot(dir.x, dir.y, dir.z) || 1;
  const d = { x: dir.x / len, y: dir.y / len, z: dir.z / len };
  const cosHalf = Math.cos((FLASHLIGHT_HALF_ANGLE_DEG * Math.PI) / 180);
  return {
    on,
    inCone(p) {
      if (!on) return false;
      const vx = p.x - origin.x, vy = p.y - origin.y, vz = p.z - origin.z;
      const r = Math.hypot(vx, vy, vz);
      if (r > FLASHLIGHT_RANGE_M) return false;
      if (r < 1e-6) return true;
      return (vx * d.x + vy * d.y + vz * d.z) / r >= cosHalf;
    },
    hasLineOfSight(p) { return !raycast(origin, p); },
  };
}

export class WalkerSystem implements System {
  readonly name = 'walkers';
  readonly phase = 'ai' as const;
  /** Simulation clock, seconds. */
  time = 0;
  /** Spawn on its own at night (the open Ridge). Level 1's first act uses crossFence only. */
  autoSpawn = true;
  private readonly rng: Pcg32;
  private spawnIn: number;
  private nearIn = 0;
  private nearShown = false;
  private readonly freeSlots: number[] = [];
  private world: World | null = null;

  constructor(private readonly deps: WalkerDeps, opts: { seedStream?: string; capacity?: number } = {}) {
    this.rng = stream(opts.seedStream ?? 'walkers');
    for (let s = (opts.capacity ?? A.capacity) - 1; s >= 0; s--) this.freeSlots.push(s);
    this.spawnIn = this.rng.range(A.spawnIntervalS[0], A.spawnIntervalS[1]);
  }

  /* ---------- Public API ---------- */

  /** Living Walkers (including ones dissolving). */
  walkers(world: World): WalkerData[] {
    return world.query(WALKER).map((e) => world.get(e, WALKER) as WalkerData);
  }

  /** Spawns a Walker at a point (snapped to the navmesh); null when no slot or no mesh there. */
  spawnAt(world: World, p: XYZ, reason = 'spawn'): WalkerData | null {
    if (this.freeSlots.length === 0) return null;
    const near = this.deps.nav.closestPoint(p);
    if (!near) return null;
    const slot = this.freeSlots.pop() as number;
    const id = world.createEntity();
    const pos = { x: near.point.x, y: this.ground(near.point), z: near.point.z };
    const w: WalkerData = {
      id, slot, seed: this.rng.int(1, 0x7fffffff), state: 'idle', stateTime: 0, pos,
      yaw: this.rng.range(-Math.PI, Math.PI), phase: 0, gait: 'idle', speed: 0, path: [], pathIndex: 0, repathIn: 0,
      idleFor: this.rng.range(A.idleS[0], A.idleS[1]), litTotal: 0, coneHold: 0, calmFor: 0, lastSeen: null, lostFor: 0,
      presence: 1, scripted: null, despawnReason: null,
      pose: { tick: -1, x: pos.x, y: pos.y, z: pos.z, yaw: 0, gait: 'idle', phase: 0, t: 0, presence: 1 },
    };
    world.add(id, WALKER, w);
    world.events.emit('walker:state', { id, state: 'idle', prev: null, reason, x: pos.x, z: pos.z });
    this.snapshot(w, true);
    return w;
  }

  /** §13 beat 2: one Walker walks a straight line across the fence from `from` to `to`, far
      from Maren, and dissolves at the end. It never stalks; if Maren comes within
      WALKER_AI.crossMinDistanceM it dissolves early ("never close"). */
  crossFence(world: World, from: XYZ, to: XYZ): WalkerData | null {
    const w = this.spawnAt(world, from, 'cross-fence');
    if (!w) return null;
    w.scripted = { to: { x: to.x, y: this.ground(to), z: to.z } };
    w.idleFor = 0;
    this.setState(world, w, 'wander', 'cross-fence');
    w.path = [w.scripted.to];
    w.pathIndex = 0;
    return w;
  }

  /** A crossing of the grounds' fence in front of Maren, between crossMinDistanceM and
      crossMaxDistanceM away, walking from outside to inside; null when none fits. */
  pickFenceCrossing(player: XYZ, forward: XYZ): { from: XYZ; to: XYZ } | null {
    const f = RIDGE_LAYOUT.fence;
    const sides: Array<{ a: [number, number]; b: [number, number]; out: [number, number] }> = [
      { a: [f.minX, f.minZ], b: [f.maxX, f.minZ], out: [0, -1] },
      { a: [f.maxX, f.minZ], b: [f.maxX, f.maxZ], out: [1, 0] },
      { a: [f.minX, f.maxZ], b: [f.maxX, f.maxZ], out: [0, 1] },
      { a: [f.minX, f.minZ], b: [f.minX, f.maxZ], out: [-1, 0] },
    ];
    const cosView = Math.cos((A.playerViewHalfDeg * Math.PI) / 180);
    const fl = Math.hypot(forward.x, forward.z) || 1;
    const cands: Array<{ from: XYZ; to: XYZ }> = [];
    for (const s of sides) {
      const len = Math.hypot(s.b[0] - s.a[0], s.b[1] - s.a[1]);
      for (let d = A.fenceSampleM; d < len; d += A.fenceSampleM) {
        const t = d / len;
        const x = s.a[0] + (s.b[0] - s.a[0]) * t, z = s.a[1] + (s.b[1] - s.a[1]) * t;
        /* The gate is where the road comes in: a crossing there would be on the player's path. */
        if (s.out[1] === 1 && Math.abs(x - f.gateX) < f.gateWidthM * 2) continue;
        const r = Math.hypot(x - player.x, z - player.z);
        if (r < A.crossMinDistanceM + A.crossHalfM || r > A.crossMaxDistanceM) continue;
        if (((x - player.x) * forward.x + (z - player.z) * forward.z) / (r * fl) < cosView) continue;
        const from = { x: x + s.out[0] * A.crossHalfM, y: 0, z: z + s.out[1] * A.crossHalfM };
        const to = { x: x - s.out[0] * A.crossHalfM, y: 0, z: z - s.out[1] * A.crossHalfM };
        if (!this.deps.nav.closestPoint({ ...from, y: this.ground(from) }) || !this.deps.nav.closestPoint({ ...to, y: this.ground(to) })) continue;
        cands.push({ from: { ...from, y: this.ground(from) }, to: { ...to, y: this.ground(to) } });
      }
    }
    if (cands.length === 0) return null;
    return cands[this.rng.int(0, cands.length - 1)] as { from: XYZ; to: XYZ };
  }

  /** Removes every Walker at once (after Maren is caught and wakes at the checkpoint). */
  clear(world: World): void {
    for (const w of this.walkers(world)) {
      if (w.state !== 'despawn') this.setState(world, w, 'despawn', 'cleared');
      this.remove(world, w);
    }
    this.spawnIn = this.rng.range(A.spawnIntervalS[0], A.spawnIntervalS[1]);
  }

  /* ---------- Update ---------- */

  update(world: World, dt: number): void {
    this.world = world;
    this.time += dt;
    const deps = this.deps;
    const pl = deps.player();
    const light = deps.flashlight();
    const playerLit = deps.isLitAt(up(pl.position, A.chestM));
    const mic = deps.micLevelDbfs?.() ?? null;
    this.spawnTick(world, dt, pl.position, pl.forward);
    for (const w of this.walkers(world)) {
      w.stateTime += dt;
      if (w.state === 'despawn') {
        w.presence = Math.max(0, w.presence - dt / A.despawnFadeS);
        this.snapshot(w);
        if (w.presence <= 0) this.remove(world, w);
        continue;
      }
      /* Light: lamps, and the flashlight cone with a clear line of sight. */
      const chest = up(w.pos, A.chestM);
      const inLamp = deps.isLitAt(chest);
      const inBeam = light.on && light.inCone(chest) && light.hasLineOfSight(chest);
      w.coneHold = inBeam ? w.coneHold + dt : 0;
      if (inLamp || inBeam) w.litTotal += dt;
      if (w.litTotal >= WALKER_DESPAWN_LIT_S) { this.despawn(world, w, 'lit'); continue; }
      if (w.state !== 'flee' && (inLamp || w.coneHold >= FLASHLIGHT_REPEL_HOLD_S)) {
        this.startFlee(world, w, pl.position, inLamp ? 'lamp' : 'flashlight');
      }

      const d = dist3(w.pos, pl.position);
      if (w.scripted && w.state !== 'flee') {
        if (dist2(w.pos, pl.position) < A.crossMinDistanceM) { this.despawn(world, w, 'too-close'); continue; }
        this.follow(w, dt, WALKER_SPEED_MPS * A.crossSpeedFactor);
        if (w.pathIndex >= w.path.length) this.despawn(world, w, 'scripted');
        this.snapshot(w);
        continue;
      }

      const sees = !playerLit && this.canSee(w, pl.position, light.on);
      const hears = mic !== null && mic >= WALKER_MIC_ALERT_DBFS && d <= WALKER_MIC_RADIUS_M && !playerLit;
      switch (w.state) {
        case 'idle':
          if (sees || hears) { this.startStalk(world, w, pl.position, sees ? 'sight' : 'hearing'); break; }
          if (w.stateTime >= w.idleFor) this.startWander(world, w);
          break;
        case 'wander':
          if (sees || hears) { this.startStalk(world, w, pl.position, sees ? 'sight' : 'hearing'); break; }
          this.follow(w, dt, WALKER_SPEED_MPS * A.wanderSpeedFactor);
          if (w.pathIndex >= w.path.length) this.toIdle(world, w, 'arrived');
          break;
        case 'stalk': {
          if (sees || hears) { w.lastSeen = { ...pl.position }; w.lostFor = 0; } else w.lostFor += dt;
          if (w.lostFor >= A.loseSightS) { this.startWander(world, w, 'lost-sight'); break; }
          w.repathIn -= dt;
          if (w.repathIn <= 0 && w.lastSeen) {
            w.path = deps.nav.path(w.pos, w.lastSeen, true);
            w.pathIndex = w.path.length > 1 ? 1 : 0;
            w.repathIn = A.repathS;
          }
          this.follow(w, dt, WALKER_SPEED_MPS);
          if (d <= A.catchM && !playerLit) {
            world.events.emit('walker:caught', { id: w.id, x: w.pos.x, y: w.pos.y, z: w.pos.z });
            this.despawn(world, w, 'caught');
            continue;
          }
          break;
        }
        case 'flee': {
          this.follow(w, dt, WALKER_SPEED_MPS);
          w.calmFor = inLamp || inBeam ? 0 : w.calmFor + dt;
          const arrived = w.pathIndex >= w.path.length;
          if (w.calmFor >= A.calmS && (arrived || w.stateTime >= A.fleeMaxS)) {
            if (w.scripted) { this.despawn(world, w, 'scripted'); continue; }
            this.toIdle(world, w, 'calm');
          } else if (arrived && (inLamp || inBeam)) {
            /* Still lit at the end of the run: run again. */
            this.startFlee(world, w, pl.position, 'still-lit');
          }
          break;
        }
      }
      this.snapshot(w);
    }
    this.nearTick(world, dt, pl.position);
  }

  /* ---------- Perception ---------- */

  /** Vision: within range (longer when her flashlight is on), inside the Walker's view cone
      (or within the sense radius), and a clear line from its head to her chest. */
  canSee(w: WalkerData, player: XYZ, flashlightOn: boolean): boolean {
    const d = dist3(w.pos, player);
    if (d > (flashlightOn ? A.visionRangeLightM : A.visionRangeDarkM)) return false;
    if (d > A.senseM) {
      const fx = Math.sin(w.yaw), fz = Math.cos(w.yaw);
      const r = dist2(w.pos, player) || 1;
      if (((player.x - w.pos.x) * fx + (player.z - w.pos.z) * fz) / r < Math.cos((A.visionHalfDeg * Math.PI) / 180)) return false;
    }
    return !this.deps.raycast(up(w.pos, A.eyeM), up(player, A.playerChestM));
  }

  /** Whether Maren could see a point (spawns happen out of her sight). */
  private playerSees(p: XYZ, player: XYZ, forward: XYZ): boolean {
    const r = dist2(p, player) || 1;
    const fl = Math.hypot(forward.x, forward.z) || 1;
    if (((p.x - player.x) * forward.x + (p.z - player.z) * forward.z) / (r * fl) < Math.cos((A.playerViewHalfDeg * Math.PI) / 180)) return false;
    return !this.deps.raycast(up(player, A.playerEyeM), up(p, A.chestM));
  }

  /* ---------- Transitions ---------- */

  private setState(world: World, w: WalkerData, state: WalkerState, reason: string): void {
    const prev = w.state;
    w.state = state;
    w.stateTime = 0;
    if (state !== 'despawn') w.gait = state === 'wander' ? 'walk' : state === 'idle' ? 'idle' : state;
    if (state === 'idle') w.speed = 0;
    world.events.emit('walker:state', { id: w.id, state, prev, reason, x: w.pos.x, z: w.pos.z });
  }

  private toIdle(world: World, w: WalkerData, reason: string): void {
    w.idleFor = this.rng.range(A.idleS[0], A.idleS[1]);
    w.path = []; w.pathIndex = 0;
    this.setState(world, w, 'idle', reason);
  }

  private startWander(world: World, w: WalkerData, reason = 'rested'): void {
    const target = this.deps.nav.randomDarkPoint(this.rng, { near: w.pos, minM: A.wanderMinM, maxM: A.wanderRadiusM });
    const path = target ? this.deps.nav.path(w.pos, target, true) : [];
    if (path.length < 2) { w.idleFor = this.rng.range(A.idleS[0], A.idleS[1]); w.stateTime = 0; return; }
    w.path = path; w.pathIndex = 1; w.lastSeen = null;
    this.setState(world, w, 'wander', reason);
  }

  private startStalk(world: World, w: WalkerData, player: XYZ, reason: string): void {
    w.lastSeen = { ...player }; w.lostFor = 0; w.repathIn = 0;
    this.setState(world, w, 'stalk', reason);
  }

  private startFlee(world: World, w: WalkerData, player: XYZ, reason: string): void {
    const away = { x: w.pos.x - player.x, z: w.pos.z - player.z };
    const al = Math.hypot(away.x, away.z) || 1;
    const light = this.deps.flashlight();
    const target = this.deps.nav.randomDarkPoint(this.rng, {
      near: w.pos, minM: A.fleeMinM, maxM: A.fleeMaxM,
      accept: (p) => ((p.x - w.pos.x) * away.x + (p.z - w.pos.z) * away.z) / al > 0 && !this.deps.isLitAt(up(p, A.chestM)) && !light.inCone(up(p, A.chestM)),
    });
    w.path = target ? this.deps.nav.path(w.pos, target, false) : [];
    w.pathIndex = w.path.length > 1 ? 1 : w.path.length;
    w.calmFor = 0;
    if (w.state !== 'flee') this.setState(world, w, 'flee', reason);
    else w.stateTime = 0;
  }

  private despawn(world: World, w: WalkerData, reason: DespawnReason): void {
    w.despawnReason = reason;
    this.setState(world, w, 'despawn', reason);
    this.snapshot(w);
  }

  private remove(world: World, w: WalkerData): void {
    world.destroyEntity(w.id);
    this.freeSlots.push(w.slot);
  }

  /* ---------- Movement ---------- */

  private ground(p: XYZ): number {
    if (this.deps.groundHeight) return this.deps.groundHeight(p.x, p.z);
    return this.deps.nav.heightAt(p.x, p.y, p.z) ?? p.y;
  }

  /** Walks along the path at a speed, turning toward the next corner. */
  private follow(w: WalkerData, dt: number, speed: number): void {
    let step = speed * dt;
    let moved = 0;
    while (step > 0 && w.pathIndex < w.path.length) {
      const c = w.path[w.pathIndex] as XYZ;
      const dx = c.x - w.pos.x, dz = c.z - w.pos.z;
      const d = Math.hypot(dx, dz);
      if (d <= A.waypointM) { w.pathIndex++; continue; }
      const go = Math.min(step, d);
      w.pos.x += (dx / d) * go;
      w.pos.z += (dz / d) * go;
      step -= go; moved += go;
      const want = Math.atan2(dx, dz);
      let dy = want - w.yaw;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      w.yaw += Math.max(-A.turnRadPerS * dt, Math.min(A.turnRadPerS * dt, dy));
    }
    w.pos.y = this.ground(w.pos);
    w.speed = dt > 0 ? moved / dt : 0;
    w.phase += moved / WALKER_CYCLE_M;
  }

  /* ---------- Pose on twos ---------- */

  private snapshot(w: WalkerData, force = false): void {
    const tick = poseTick(this.time);
    if (!force && tick === w.pose.tick) return;
    w.pose = { tick, x: w.pos.x, y: w.pos.y, z: w.pos.z, yaw: w.yaw, gait: w.speed > A.standStillMps || w.state === 'flee' ? w.gait : 'idle', phase: w.phase, t: tick / WALKER_POSE_HZ, presence: w.presence };
  }

  /* ---------- Spawning and proximity ---------- */

  private spawnTick(world: World, dt: number, player: XYZ, forward: XYZ): void {
    const night = this.deps.nightAmount();
    if (!this.autoSpawn || night < A.spawnNightMin) return;
    this.spawnIn -= dt * night;
    if (this.spawnIn > 0) return;
    this.spawnIn = this.rng.range(A.spawnIntervalS[0], A.spawnIntervalS[1]);
    const live = this.walkers(world).filter((w) => w.state !== 'despawn').length;
    if (live >= A.maxConcurrent || this.freeSlots.length === 0) return;
    const p = this.deps.nav.randomDarkPoint(this.rng, {
      near: player, minM: A.spawnMinM, maxM: A.spawnMaxM,
      accept: (q) => !this.deps.isLitAt(up(q, A.chestM)) && !this.playerSees(q, player, forward),
    });
    if (p) this.spawnAt(world, p, 'night');
  }

  private nearTick(world: World, dt: number, player: XYZ): void {
    this.nearIn -= dt;
    if (this.nearIn > 0) return;
    this.nearIn = 1 / A.nearHz;
    let best: WalkerData | null = null, bestD = Infinity;
    for (const w of this.walkers(world)) {
      if (w.state === 'despawn') continue;
      const d = dist3(w.pos, player);
      if (d < bestD) { bestD = d; best = w; }
    }
    if (best && bestD <= A.nearRadiusM) {
      world.events.emit('walker:near', { id: best.id, distance: bestD, state: best.state });
      this.nearShown = true;
    } else if (this.nearShown) {
      world.events.emit('walker:near', { id: null, distance: Infinity, state: null });
      this.nearShown = false;
    }
  }

  stats(): { walkers: number; free: number; time: number } {
    const n = this.world ? this.walkers(this.world).length : 0;
    return { walkers: n, free: this.freeSlots.length, time: this.time };
  }
}

/** Draws every Walker's held pose into the instanced bodies (render phase). Matrices are only
    recomputed when a Walker's 12 Hz snapshot changes. */
export class WalkerRenderSystem implements System {
  readonly name = 'walkers-render';
  readonly phase = 'render' as const;
  private readonly cache = new Map<number, { tick: number; m: Float32Array; presence: number }>();
  /** Pose recomputations so far (tests: one per 12 Hz tick per Walker). */
  poseUpdates = 0;

  constructor(private readonly bodies: WalkerBodies, private readonly ground?: (x: number, z: number) => number) {}

  update(world: World): void {
    const seen = new Set<number>();
    for (const e of world.query(WALKER)) {
      const w = world.get(e, WALKER) as WalkerData;
      seen.add(w.id);
      let c = this.cache.get(w.id);
      if (!c || c.tick !== w.pose.tick) {
        const p = w.pose;
        const m = walkerPose({ x: p.x, y: p.y, z: p.z, yaw: p.yaw, gait: p.gait, phase: p.phase, t: p.t, seed: w.seed, ...(this.ground ? { ground: this.ground } : {}) }, c?.m);
        c = { tick: p.tick, m, presence: p.presence };
        this.cache.set(w.id, c);
        this.poseUpdates++;
      }
      this.bodies.setPose(w.slot, c.m, c.presence);
    }
    for (const id of [...this.cache.keys()]) if (!seen.has(id)) this.cache.delete(id);
    this.bodies.commit();
  }
}
