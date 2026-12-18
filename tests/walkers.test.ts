/* Shadow Walkers: navmesh, state machine, body and on-twos posing (§4, §5, §7, §11, §13). */
import { beforeAll, describe, expect, it } from 'vitest';
import { Matrix4, Vector3 } from 'three';
import { World } from '../src/core/ecs';
import { generateRidge, heightAt, type RidgeTerrain } from '../src/gen/terrain';
import { stream } from '../src/core/rng';
import {
  FIXED_DT_S, FLASHLIGHT_REPEL_HOLD_S, WALKER_AI, WALKER_DESPAWN_LIT_S, WALKER_NAV, WALKER_SPEED_MPS, WALKER_BODY,
} from '../src/core/tuning';
import { initNavigation, litBy, WalkerNavMesh, type LightSource, type XYZ } from '../src/systems/ai/navmesh';
import { coneFlashlight, WalkerSystem, WALKER, type FlashlightQuery, type WalkerData, type WalkerState } from '../src/systems/ai/walkers';
import { buildWalkerParts, PIECES, poseTick, walkerPose, type WalkerBodyData } from '../src/gen/walker';
import { isWatertight } from '../src/gen/mesher';

let terrain: RidgeTerrain;
let nav: WalkerNavMesh;
let body: WalkerBodyData;
const ground = (x: number, z: number): number => heightAt(terrain, x, z);
const at = (x: number, z: number): XYZ => ({ x, y: ground(x, z), z });

beforeAll(async () => {
  terrain = generateRidge();
  await initNavigation();
  nav = WalkerNavMesh.build(terrain);
  body = buildWalkerParts();
}, 120000);

/* ---------- A scripted world around the AI ---------- */

interface Script {
  player: XYZ;
  forward: XYZ;
  lamps: LightSource[];
  night: number;
  /** null: no flashlight; otherwise a fixed answer for every point. */
  beam: { on: boolean; inCone: boolean; los: boolean } | null;
  blocked: boolean;
  mic: number | null;
}

function harness(script: Partial<Script> = {}, opts: { seedStream?: string } = {}) {
  const s: Script = {
    player: at(0, -380), forward: { x: 0, y: 0, z: -1 }, lamps: [], night: 1, beam: null, blocked: false, mic: null, ...script,
  };
  const world = new World();
  const ai = new WalkerSystem({
    nav,
    player: () => ({ position: s.player, forward: s.forward }),
    isLitAt: (p) => litBy(s.lamps, p),
    flashlight: (): FlashlightQuery => (s.beam
      ? { on: s.beam.on, inCone: () => !!s.beam?.on && !!s.beam.inCone, hasLineOfSight: () => !!s.beam?.los }
      : { on: false, inCone: () => false, hasLineOfSight: () => false }),
    raycast: () => s.blocked,
    nightAmount: () => s.night,
    micLevelDbfs: () => s.mic,
    groundHeight: ground,
  }, opts);
  ai.autoSpawn = false;
  world.addSystem(ai);
  const events: Array<{ t: number; name: string; state?: WalkerState; prev?: WalkerState | null; reason?: string; id: number | null }> = [];
  world.events.on('walker:state', (e) => events.push({ t: ai.time, name: 'state', state: e.state, prev: e.prev, reason: e.reason, id: e.id }));
  world.events.on('walker:caught', (e) => events.push({ t: ai.time, name: 'caught', id: e.id }));
  const run = (seconds: number, each?: () => void): void => {
    const n = Math.round(seconds / FIXED_DT_S);
    for (let i = 0; i < n; i++) { each?.(); world.frame(1, FIXED_DT_S, 0); }
  };
  const walker = (id: number): WalkerData | undefined => world.get(id, WALKER);
  return { s, world, ai, events, run, walker };
}

/** Spawns a walker facing a direction (yaw radians, 0 = +z). */
function spawnFacing(h: ReturnType<typeof harness>, x: number, z: number, yaw: number): WalkerData {
  const w = h.ai.spawnAt(h.world, at(x, z)) as WalkerData;
  expect(w).toBeTruthy();
  w.yaw = yaw;
  return w;
}

/* ---------- Navmesh ---------- */

describe('Walker navmesh', () => {
  it(`builds the 700 m region under ${WALKER_NAV.buildBudgetMs} ms and round-trips through bytes`, () => {
    const r = nav.report;
    console.log('navmesh', JSON.stringify(r));
    /* Best of three builds: the build's own cost, not the parallel suite's contention
       (the cast test meshes on the CPU in another worker; DECISIONS 108). */
    const best = Math.min(r.buildMs, ...[0, 1].map(() => WalkerNavMesh.build(terrain).report.buildMs));
    expect(best).toBeLessThan(WALKER_NAV.buildBudgetMs);
    expect(r.tiles).toBeGreaterThan(100);
    expect(r.connected).toBeGreaterThan(1000);
    expect(r.areaM2).toBeGreaterThan(200000);
    const bytes = nav.toBytes();
    const copy = WalkerNavMesh.fromBytes(bytes);
    expect(copy.polygonCount).toBe(nav.polygonCount);
    console.log('navmesh bytes', bytes.length, 'import ms', copy.report.buildMs.toFixed(1));
    copy.destroy();
  });

  it('finds paths and closest points on the grounds', () => {
    const p = nav.path(at(-40, -330), at(60, -400), false);
    expect(p.length).toBeGreaterThanOrEqual(2);
    const end = p[p.length - 1] as XYZ;
    expect(Math.hypot(end.x - 60, end.z + 400)).toBeLessThan(1);
    const c = nav.closestPoint(at(10, -300));
    expect(c).not.toBeNull();
    expect(Math.abs((c as { point: XYZ }).point.y - ground(10, -300))).toBeLessThan(1.5);
  });

  it('obstacle boxes block the ground and their roofs are pruned', () => {
    const box = { center: [0, ground(0, -380) + 4, -380] as const, halfExtents: [10, 4, 6] as const, rotY: 0.4 };
    const small = WalkerNavMesh.build(terrain, { region: { centerX: 0, centerZ: -380, sizeM: 120 }, boxes: [box], seed: [0, -340] });
    const inv = new Matrix4().makeRotationY(box.rotY).setPosition(box.center[0], 0, box.center[2]).invert();
    for (const ref of small.polygonRefs()) {
      const v = small.polygonVerts(ref) as Float64Array;
      let cx = 0, cz = 0;
      for (let i = 0; i < v.length; i += 3) { cx += v[i] as number; cz += v[i + 2] as number; }
      const local = new Vector3(cx / (v.length / 3), 0, cz / (v.length / 3)).applyMatrix4(inv);
      expect(Math.abs(local.x) < box.halfExtents[0] - 0.5 && Math.abs(local.z) < box.halfExtents[2] - 0.5).toBe(false);
    }
    small.destroy();
  });

  it('classifies polygons by the lamps, and wander targets and dark paths never enter light', () => {
    const lamps: LightSource[] = [[0, -380, 12], [30, -350, 9], [-25, -410, 10]].map(([x, z, r]) => ({ x: x!, y: ground(x!, z!) + 4, z: z!, radius: r! }));
    const c = nav.classify(lamps);
    try {
    expect(c.lit).toBeGreaterThan(0);
    const rng = stream('walkers-test');
    let n = 0;
    for (let i = 0; i < 500; i++) {
      const p = nav.randomDarkPoint(rng, { near: at(0, -380), maxM: 60 });
      if (!p) continue;
      n++;
      expect(litBy(lamps, p)).toBe(false);
      expect(litBy(lamps, { ...p, y: p.y + WALKER_AI.chestM })).toBe(false);
      expect(nav.darkAt(p)).toBe(true);
    }
    expect(n).toBeGreaterThan(450);
    /* A dark path between two dark points on opposite sides of the lamps keeps out of the light. */
    const path = nav.path(at(-60, -380), at(60, -380), true);
    expect(path.length).toBeGreaterThanOrEqual(2);
    for (let i = 0; i + 1 < path.length; i++) {
      const a = path[i] as XYZ, b = path[i + 1] as XYZ;
      for (let t = 0; t <= 1; t += 0.05) {
        const q = { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t, z: a.z + (b.z - a.z) * t };
        expect(litBy(lamps, q)).toBe(false);
      }
    }
    } finally { nav.classify([]); }
  });
});

/* ---------- State machine ---------- */

describe('Walker state machine (§11)', () => {
  it('idle turns to wander in the dark; a Walker spawned in lamplight flees instead', () => {
    const h = harness({ player: at(300, -650) });
    const w = spawnFacing(h, 0, -380, 0);
    h.run(WALKER_AI.idleS[1] + 0.5);
    expect(h.events.find((e) => e.id === w.id && e.state === 'wander')).toBeTruthy();
    expect(h.walker(w.id)?.state).toBe('wander');

    const lamps = [{ x: 40, y: ground(40, -380) + 4, z: -380, radius: 10 }];
    nav.classify(lamps);
    try {
      const lit = harness({ player: at(300, -650), lamps });
      const v = spawnFacing(lit, 40, -380, 0);
      lit.run(WALKER_AI.idleS[1] + 0.5);
      const states = lit.events.filter((e) => e.id === v.id && e.prev !== null).map((e) => e.state);
      expect(states[0]).toBe('flee');
      expect(states).not.toContain('wander');
    } finally { nav.classify([]); }
  });

  it('wander walks at the prowl speed; stalk runs at 3.2 m/s (§4)', () => {
    const h = harness({ player: at(300, -650) });
    const w = spawnFacing(h, 0, -380, 0);
    h.run(WALKER_AI.idleS[1] + 0.5);
    const speeds: number[] = [];
    h.run(3, () => { const x = h.walker(w.id); if (x?.state === 'wander' && x.speed > 0) speeds.push(x.speed); });
    expect(Math.max(...speeds)).toBeCloseTo(WALKER_SPEED_MPS * WALKER_AI.wanderSpeedFactor, 5);

    const s = harness({ player: at(0, -400) });
    const v = spawnFacing(s, 0, -385, Math.PI);
    s.run(0.2);
    expect(s.walker(v.id)?.state).toBe('stalk');
    const p0 = { ...(s.walker(v.id) as WalkerData).pos };
    s.run(1);
    const p1 = (s.walker(v.id) as WalkerData).pos;
    const moved = Math.hypot(p1.x - p0.x, p1.z - p0.z);
    expect(moved).toBeLessThanOrEqual(WALKER_SPEED_MPS + 1e-6);
    expect(moved).toBeGreaterThan(WALKER_SPEED_MPS * 0.9);
  });

  it('stalks on sight only when Maren is in the dark, in view and in line of sight', () => {
    const seen = harness({ player: at(0, -392) });
    const a = spawnFacing(seen, 0, -380, Math.PI); // facing -z, toward her
    seen.run(0.1);
    expect(seen.events.find((e) => e.id === a.id && e.state === 'stalk')?.reason).toBe('sight');

    const lamps = [{ x: 0, y: ground(0, -392) + 3, z: -392, radius: 4 }];
    const lit = harness({ player: at(0, -392), lamps });
    const b = spawnFacing(lit, 0, -380, Math.PI);
    lit.run(1);
    expect(lit.events.some((e) => e.id === b.id && e.state === 'stalk')).toBe(false);

    const behind = harness({ player: at(0, -392) });
    const c = spawnFacing(behind, 0, -380, 0); // facing away, 12 m: outside the sense radius
    behind.run(1);
    expect(behind.events.some((e) => e.id === c.id && e.state === 'stalk')).toBe(false);

    const wall = harness({ player: at(0, -392), blocked: true });
    const d = spawnFacing(wall, 0, -380, Math.PI);
    wall.run(1);
    expect(wall.events.some((e) => e.id === d.id && e.state === 'stalk')).toBe(false);

    /* Her flashlight gives her away from further: 25 m is beyond dark sight, inside lit sight. */
    const far = harness({ player: at(0, -405) });
    const e1 = spawnFacing(far, 0, -380, Math.PI);
    far.run(0.5);
    expect(far.events.some((e) => e.id === e1.id && e.state === 'stalk')).toBe(false);
    far.s.beam = { on: true, inCone: false, los: true };
    far.run(0.2);
    expect(far.events.some((e) => e.id === e1.id && e.state === 'stalk')).toBe(true);
  });

  it('hears a loud room within 15 m when the microphone sense is on (§11)', () => {
    const near = harness({ player: at(0, -392), mic: -20 });
    const a = spawnFacing(near, 0, -380, 0);
    near.run(0.1);
    expect(near.events.find((e) => e.id === a.id && e.state === 'stalk')?.reason).toBe('hearing');
    const quiet = harness({ player: at(0, -392), mic: -40 });
    const b = spawnFacing(quiet, 0, -380, 0);
    quiet.run(1);
    expect(quiet.events.some((e) => e.id === b.id && e.state === 'stalk')).toBe(false);
    const far = harness({ player: at(0, -400), mic: -20 });
    const c = spawnFacing(far, 0, -380, 0);
    far.run(1);
    expect(far.events.some((e) => e.id === c.id && e.state === 'stalk')).toBe(false);
  });

  it(`flees after ${FLASHLIGHT_REPEL_HOLD_S} s held in the cone with line of sight, never without it`, () => {
    const h = harness({ player: at(300, -650), beam: { on: true, inCone: true, los: true } });
    const w = spawnFacing(h, 0, -380, 0);
    const t0 = h.ai.time;
    h.run(1);
    const flee = h.events.find((e) => e.id === w.id && e.state === 'flee');
    expect(flee?.reason).toBe('flashlight');
    expect((flee as { t: number }).t - t0).toBeGreaterThanOrEqual(FLASHLIGHT_REPEL_HOLD_S - 1e-9);
    expect((flee as { t: number }).t - t0).toBeLessThanOrEqual(FLASHLIGHT_REPEL_HOLD_S + FIXED_DT_S + 1e-9);

    const blocked = harness({ player: at(300, -650), beam: { on: true, inCone: true, los: false } });
    const v = spawnFacing(blocked, 0, -380, 0);
    blocked.run(3);
    expect(blocked.events.some((e) => e.id === v.id && e.state === 'flee')).toBe(false);
    expect(blocked.walker(v.id)?.litTotal).toBe(0);

    /* Flicking the beam on and off faster than the hold never repels. */
    const flick = harness({ player: at(300, -650), beam: { on: true, inCone: true, los: true } });
    const u = spawnFacing(flick, 0, -380, 0);
    let i = 0;
    flick.run(3, () => { (flick.s.beam as { on: boolean }).on = (i++ % 30) < 15; });
    expect(flick.events.some((e) => e.id === u.id && e.state === 'flee')).toBe(false);
  });

  it(`despawns after ${WALKER_DESPAWN_LIT_S} s of light in total, not in one stretch`, () => {
    const h = harness({ player: at(300, -650), beam: { on: true, inCone: true, los: true } });
    const w = spawnFacing(h, 0, -380, 0);
    let i = 0;
    /* One second in the beam, one second out, repeatedly. */
    h.run(30, () => { (h.s.beam as { on: boolean }).on = Math.floor(i++ * FIXED_DT_S + 1e-9) % 2 === 0; });
    const d = h.events.find((e) => e.id === w.id && e.state === 'despawn');
    expect(d?.reason).toBe('lit');
    /* 10 s lit at one lit second in every two: about 19 s. */
    expect((d as { t: number }).t).toBeGreaterThan(18.5);
    expect((d as { t: number }).t).toBeLessThan(20.5);
    expect(h.walker(w.id)).toBeUndefined(); // removed after the dissolve
  });

  it('never spawns by day; at night spawns out of sight, in the dark, within the cap', () => {
    const day = harness({ night: 0 });
    day.ai.autoSpawn = true;
    day.run(300);
    expect(day.ai.walkers(day.world).length).toBe(0);

    const lamps = [{ x: 0, y: ground(0, -380) + 4, z: -420, radius: 12 }];
    nav.classify(lamps);
    const night = harness({ night: 1, lamps });
    night.ai.autoSpawn = true;
    let maxAlive = 0;
    const spawns: XYZ[] = [];
    night.world.events.on('walker:state', (e) => {
      if (e.prev === null) spawns.push({ ...(night.walker(e.id) as WalkerData).pos });
    });
    night.run(400, () => { maxAlive = Math.max(maxAlive, night.ai.walkers(night.world).filter((w) => w.state !== 'despawn').length); });
    expect(spawns.length).toBeGreaterThan(0);
    expect(maxAlive).toBeLessThanOrEqual(WALKER_AI.maxConcurrent);
    const pl = night.s.player;
    for (const p of spawns) {
      const r = Math.hypot(p.x - pl.x, p.z - pl.z);
      expect(r).toBeGreaterThanOrEqual(WALKER_AI.spawnMinM - 0.5);
      expect(r).toBeLessThanOrEqual(WALKER_AI.spawnMaxM + 0.5);
      expect(litBy(lamps, { ...p, y: p.y + WALKER_AI.chestM })).toBe(false);
      /* Out of her view cone (nothing blocks sight in this harness). */
      const dot = ((p.x - pl.x) * night.s.forward.x + (p.z - pl.z) * night.s.forward.z) / r;
      expect(dot).toBeLessThan(Math.cos((WALKER_AI.playerViewHalfDeg * Math.PI) / 180));
    }
    nav.classify([]);
  });

  it("catches Maren in the dark ('walker:caught'), never inside a lamp's light", () => {
    const h = harness({ player: at(0, -390) });
    const w = spawnFacing(h, 0, -380, Math.PI);
    h.run(6);
    const caught = h.events.find((e) => e.name === 'caught');
    expect(caught?.id).toBe(w.id);
    expect(h.events.find((e) => e.id === w.id && e.state === 'despawn')?.reason).toBe('caught');

    const lamps = [{ x: 0, y: ground(0, -390) + 3, z: -390, radius: 3.5 }];
    nav.classify(lamps);
    const safe = harness({ player: at(0, -390) });
    const v = spawnFacing(safe, 0, -380, Math.PI);
    safe.run(0.5); // stalking begins in the dark
    expect(safe.walker(v.id)?.state).toBe('stalk');
    safe.s.lamps = lamps; // a lamp comes on over her
    safe.run(8);
    expect(safe.events.some((e) => e.name === 'caught')).toBe(false);
    nav.classify([]);
  });

  it('emits walker:near for audio and haptics, then clears', () => {
    const h = harness({ player: at(0, -400) });
    const near: Array<{ id: number | null; distance: number }> = [];
    h.world.events.on('walker:near', (e) => near.push(e));
    const w = spawnFacing(h, 0, -380, 0);
    h.run(1);
    expect(near.length).toBeGreaterThanOrEqual(9);
    expect(near[0]?.id).toBe(w.id);
    expect(near[0]?.distance).toBeCloseTo(20, 0);
    h.ai.clear(h.world);
    h.run(0.2);
    expect(near[near.length - 1]).toEqual({ id: null, distance: Infinity, state: null });
  });

  it('crossFence walks one Walker over the fence far from Maren and dissolves it (§13 beat 2)', () => {
    const h = harness({ player: at(0, -360), forward: { x: 0, y: 0, z: -1 } });
    const c = h.ai.pickFenceCrossing(h.s.player, h.s.forward);
    expect(c).not.toBeNull();
    const { from, to } = c as { from: XYZ; to: XYZ };
    const w = h.ai.crossFence(h.world, from, to) as WalkerData;
    let closest = Infinity;
    h.run(40, () => { const x = h.walker(w.id); if (x) closest = Math.min(closest, Math.hypot(x.pos.x - h.s.player.x, x.pos.z - h.s.player.z)); });
    expect(closest).toBeGreaterThanOrEqual(WALKER_AI.crossMinDistanceM);
    const states = h.events.filter((e) => e.id === w.id).map((e) => e.state);
    expect(states).not.toContain('stalk');
    expect(h.events.find((e) => e.id === w.id && e.state === 'despawn')?.reason).toBe('scripted');
    expect(h.walker(w.id)).toBeUndefined();
    /* Walking toward it ends it early: "never close". */
    const k = harness({ player: at(0, -360) });
    const v = k.ai.crossFence(k.world, from, to) as WalkerData;
    k.run(1);
    k.s.player = at(from.x, from.z + (from.z > -380 ? -WALKER_AI.crossMinDistanceM / 2 : WALKER_AI.crossMinDistanceM / 2));
    k.run(0.1);
    expect(k.events.find((e) => e.id === v.id && e.state === 'despawn')?.reason).toBe('too-close');
  });

  it('is deterministic from the seeded stream', () => {
    const trace = (): string => {
      const h = harness({ player: at(0, -400), beam: { on: false, inCone: true, los: true } });
      h.ai.autoSpawn = true;
      const out: string[] = [];
      h.world.events.on('walker:state', (e) => out.push(`${h.ai.time.toFixed(4)} ${e.id} ${e.state} ${e.reason} ${e.x.toFixed(3)} ${e.z.toFixed(3)}`));
      let i = 0;
      h.run(120, () => { (h.s.beam as { on: boolean }).on = (i++ % 400) < 60; });
      return out.join('\n');
    };
    const a = trace(), b = trace();
    expect(a.length).toBeGreaterThan(0);
    expect(a).toBe(b);
  });
});

/* ---------- Body and on-twos posing ---------- */

describe('Walker body (§7) and posing on twos (§5)', () => {
  it('is about 2.4 m tall, inside the 5 k budget, built from 20 to 40 primitives, every part closed', () => {
    const r = body.report;
    console.log('walker body', JSON.stringify(r));
    expect(r.triangles).toBeLessThanOrEqual(5000);
    expect(r.triangles).toBeGreaterThan(4000);
    expect(r.primitives).toBeGreaterThanOrEqual(20);
    expect(r.primitives).toBeLessThanOrEqual(40);
    for (const m of Object.values(body.parts)) expect(isWatertight(m)).toBe(true);
    /* Height from the idle pose on flat ground. */
    const mats = walkerPose({ x: 0, y: 0, z: 0, yaw: 0, gait: 'idle', phase: 0, t: 0, seed: 3 });
    let top = -Infinity, bottom = Infinity;
    const m = new Matrix4(), v = new Vector3();
    PIECES.forEach((p, i) => {
      m.fromArray(mats, i * 16);
      const pos = body.parts[p.part].positions;
      for (let k = 0; k < pos.length; k += 3) {
        v.set(pos[k]!, pos[k + 1]!, pos[k + 2]!).applyMatrix4(m);
        top = Math.max(top, v.y); bottom = Math.min(bottom, v.y);
      }
    });
    console.log('walker height', top.toFixed(3), 'feet', bottom.toFixed(3));
    expect(top).toBeGreaterThan(2.3);
    expect(top).toBeLessThan(2.5);
    expect(Math.abs(bottom)).toBeLessThan(0.03);
  });

  it(`changes pose exactly ${WALKER_BODY.poseHz} times a second and holds it between`, () => {
    const h = harness({ player: at(0, -400) });
    const w = spawnFacing(h, 0, -380, Math.PI); // stalking: moving every step
    h.run(0.5);
    let changes = 0, steps = 0, heldWhileMoving = 0;
    let last = (h.walker(w.id) as WalkerData).pose;
    const n = Math.round(2 / FIXED_DT_S);
    for (let i = 0; i < n; i++) {
      h.world.frame(1, FIXED_DT_S, 0);
      const x = h.walker(w.id);
      if (!x) break;
      steps++;
      if (x.pose !== last) { changes++; last = x.pose; }
      else if (Math.hypot(x.pos.x - x.pose.x, x.pos.z - x.pose.z) > 0) heldWhileMoving++;
    }
    expect(steps).toBe(n);
    expect(changes).toBe(2 * WALKER_BODY.poseHz);
    expect(heldWhileMoving).toBeGreaterThan(0);
    /* The pose tick grid itself. */
    let ticks = 0, prev = poseTick(0);
    for (let i = 1; i <= 600; i++) { const t = poseTick(i * FIXED_DT_S); if (t !== prev) { ticks++; prev = t; } }
    expect(ticks).toBe(10 * WALKER_BODY.poseHz);
  });

  it('poses come from seeded noise: the same inputs give the same pose, the next tick a new one', () => {
    const base = { x: 0, y: 0, z: 0, yaw: 0, gait: 'idle' as const, phase: 0, seed: 11 };
    const a = walkerPose({ ...base, t: 1 });
    const b = walkerPose({ ...base, t: 1 });
    const c = walkerPose({ ...base, t: 1 + 1 / WALKER_BODY.poseHz });
    const d = walkerPose({ ...base, t: 1, seed: 12 });
    expect(Array.from(a)).toEqual(Array.from(b));
    expect(Array.from(a)).not.toEqual(Array.from(c));
    expect(Array.from(a)).not.toEqual(Array.from(d));
  });

  it('coneFlashlight follows §11 (35 degree half-angle, 14 m) with line of sight from the raycast', () => {
    const f = coneFlashlight({ x: 0, y: 1, z: 0 }, { x: 0, y: 0, z: -1 }, true, () => false);
    expect(f.inCone({ x: 0, y: 1, z: -10 })).toBe(true);
    expect(f.inCone({ x: 0, y: 1, z: -15 })).toBe(false);
    expect(f.inCone({ x: 6.5, y: 1, z: -10 })).toBe(true); // 33 degrees
    expect(f.inCone({ x: 7.5, y: 1, z: -10 })).toBe(false); // 37 degrees
    expect(coneFlashlight({ x: 0, y: 1, z: 0 }, { x: 0, y: 0, z: -1 }, false, () => false).inCone({ x: 0, y: 1, z: -5 })).toBe(false);
    expect(coneFlashlight({ x: 0, y: 1, z: 0 }, { x: 0, y: 0, z: -1 }, true, () => true).hasLineOfSight({ x: 0, y: 1, z: -5 })).toBe(false);
  });
});
