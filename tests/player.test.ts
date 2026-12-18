/* Player rig (§4, §9 feature 5, §11, §16): physics, controller, flashlight, batteries,
   interaction and haptics, run in Node on the real Rapier compat build. */
import { beforeAll, describe, expect, it } from 'vitest';
import { Vector3 } from 'three';
import { World } from '../src/core/ecs';
import { EventBus, type EventMap } from '../src/core/events';
import { stream } from '../src/core/rng';
import {
  BATTERY_MAX, BATTERY_PICKUP_AMOUNT, EYE_HEIGHT_M, FIXED_DT_S, FLASHES_MAX_PER_S, FLASHLIGHT_FLICKER_BELOW,
  FLASHLIGHT_FLICKER_HZ, FLASHLIGHT_HALF_ANGLE_DEG, FLASHLIGHT_RANGE_M, FLASHLIGHT_REPEL_HOLD_S, HAPTICS_RIG,
  PLAYER_RIG, RIDGE_MAP_M, ROOM_RECHARGE_CAP, SPRINT_DURATION_S, SPRINT_RECOVERY_S, SPRINT_SPEED_MPS, WALK_SPEED_MPS,
} from '../src/core/tuning';
import { generateRidge, heightAt, type RidgeTerrain } from '../src/gen/terrain';
import { PhysicsSystem, PhysicsWorld, initRapier } from '../src/systems/physics';
import { PlayerSystem, type ViewSource } from '../src/systems/player';
import { FlashlightSystem } from '../src/systems/flashlight';
import { BatterySystem, placeBatteries } from '../src/systems/batteries';
import { InteractSystem } from '../src/systems/interact';
import { GamepadReader, HapticsSystem, dubDelayS, heartbeatMagnitude, heartbeatPulses, shapeStick } from '../src/systems/gamepad';
import { emptyControls, type ControlSource, type Controls } from '../src/systems/input';

const N = RIDGE_MAP_M + 1;
const ORIGIN = -RIDGE_MAP_M / 2;

/** A synthetic Ridge-shaped field: heights from fn(x, z), surface bytes from surf(x, z). */
function field(fn: (x: number, z: number) => number, surf?: (x: number, z: number) => [number, number, number, number]): RidgeTerrain {
  const heights = new Float32Array(N * N);
  const surface = new Uint8Array(N * N * 4);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const x = ORIGIN + i, z = ORIGIN + j;
    heights[j * N + i] = fn(x, z);
    if (surf) surface.set(surf(x, z), (j * N + i) * 4);
  }
  return { n: N, cellM: 1, origin: ORIGIN, heights, surface, road: new Float32Array(0), pads: {}, report: { genMs: 0, erodeMs: 0, droplets: 0, minM: 0, maxM: 0 } };
}

interface Rig {
  world: World;
  events: EventBus;
  physics: PhysicsWorld;
  input: ControlSource & { controls: Controls };
  player: PlayerSystem;
  flashlight: FlashlightSystem;
  batteries: BatterySystem;
  interact: InteractSystem;
  step(n?: number): void;
  run(seconds: number, each?: (t: number) => void): void;
  log: Array<{ name: keyof EventMap; payload: unknown; t: number }>;
  t: number;
}

function rig(terrain: RidgeTerrain, spawn: { x: number; z: number; yaw?: number }): Rig {
  const world = new World();
  const events = world.events;
  const physics = new PhysicsWorld();
  physics.setTerrain(terrain);
  const input = { controls: emptyControls() };
  const player = new PlayerSystem({ physics, input, events, spawn, terrain });
  const flashlight = new FlashlightSystem({ input, view: player, events, physics });
  const interact = new InteractSystem({ input, view: player, events, physics });
  const batteries = new BatterySystem({ flashlight, events, feet: () => player.feet, interact });
  world.addSystem(new PhysicsSystem(physics, () => player.feet));
  world.addSystem(player);
  world.addSystem(interact);
  world.addSystem(flashlight);
  world.addSystem(batteries);
  const r: Rig = {
    world, events, physics, input, player, flashlight, batteries, interact, log: [], t: 0,
    step(n = 1) {
      for (let i = 0; i < n; i++) {
        world.frame(1, FIXED_DT_S, FIXED_DT_S);
        r.t += FIXED_DT_S;
        input.controls.pressed.clear();
        input.controls.lookYaw = 0;
        input.controls.lookPitch = 0;
      }
    },
    run(seconds, each) {
      const steps = Math.round(seconds / FIXED_DT_S);
      for (let i = 0; i < steps; i++) { r.step(); each?.(r.t); }
    },
  };
  const names: Array<keyof EventMap> = [
    'player:footstep', 'player:breath', 'player:land', 'player:ladder', 'player:respawned', 'flashlight:toggle', 'flashlight:repel',
    'battery:pickup', 'room:enter', 'room:leave', 'interact:focus', 'interact:blur', 'interact:use', 'interact:reach', 'interact:progress', 'interact:cancel',
  ];
  for (const name of names) events.on(name, (payload: unknown) => r.log.push({ name, payload, t: r.t }));
  return r;
}

const FLAT_Y = 100;
let flat: RidgeTerrain;

beforeAll(async () => {
  await initRapier();
  flat = field(() => FLAT_Y, (x) => (x > 40 && x < 46 ? [255, 0, 0, 0] : [0, 0, 0, 0]));
});

describe('physics: terrain heightfield', () => {
  let ridge: RidgeTerrain;
  beforeAll(() => { ridge = generateRidge(); }, 60000);

  it('matches heightAt at every sample and the render mesh triangles anywhere, within 2 cm', () => {
    const physics = new PhysicsWorld();
    physics.setTerrain(ridge);
    const rng = stream('test:heightfield');
    const H = (i: number, j: number): number => ridge.heights[j * ridge.n + i]!;
    /* terrain-lod.ts splits each 1 m cell along the (i+1, j)-(i, j+1) diagonal. */
    const renderTri = (x: number, z: number): number => {
      const gx = x - ridge.origin, gz = z - ridge.origin;
      const i = Math.floor(gx), j = Math.floor(gz), u = gx - i, v = gz - j;
      const a = H(i, j), b = H(i + 1, j), c = H(i, j + 1), d = H(i + 1, j + 1);
      return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
    };
    let maxGrid = 0, maxTri = 0;
    const bilinear: number[] = [];
    /* Around the gate and around the lake house: two different 3 x 3 blocks. */
    for (const [cx, cz] of [[0, -262], [-405, 96]] as const) {
      physics.streamAround(cx, cz);
      expect(physics.loadedChunks().length).toBe(9);
      for (let k = 0; k < 500; k++) {
        const gx = Math.round(cx + rng.range(-250, 250)), gz = Math.round(cz + rng.range(-250, 250));
        const hit = physics.raycast({ x: gx, y: 2000, z: gz }, { x: 0, y: -1, z: 0 }, 4000)!;
        maxGrid = Math.max(maxGrid, Math.abs(hit.point.y - heightAt(ridge, gx, gz)));
        const x = cx + rng.range(-250, 250), z = cz + rng.range(-250, 250);
        const y = physics.raycast({ x, y: 2000, z }, { x: 0, y: -1, z: 0 }, 4000)!.point.y;
        maxTri = Math.max(maxTri, Math.abs(y - renderTri(x, z)));
        bilinear.push(Math.abs(y - heightAt(ridge, x, z)));
      }
    }
    bilinear.sort((a, b) => a - b);
    const q = (f: number): string => (bilinear[Math.floor(f * (bilinear.length - 1))]! * 100).toFixed(2);
    console.log(`heightfield: max error at samples ${(maxGrid * 100).toFixed(3)} cm, vs render triangles ${(maxTri * 100).toFixed(3)} cm; ` +
      `bilinear heightAt between samples differs by median ${q(0.5)} cm, p99 ${q(0.99)} cm, max ${q(1)} cm`);
    expect(maxGrid).toBeLessThan(0.02);
    expect(maxTri).toBeLessThan(0.02);
    physics.dispose();
  });

  it('walks the real grounds pad at a steady 2.4 m/s, never stalling at triangle edges', () => {
    const r = rig(ridge, { x: 140, z: -330, yaw: Math.PI / 2 });
    r.input.controls.moveY = 1;
    r.run(1);
    let minV = Infinity, last = r.player.feet.clone();
    const a = last.clone();
    r.run(60, () => {
      minV = Math.min(minV, Math.hypot(r.player.feet.x - last.x, r.player.feet.z - last.z) / FIXED_DT_S);
      last.copy(r.player.feet);
    });
    const v = Math.hypot(r.player.feet.x - a.x, r.player.feet.z - a.z) / 60;
    console.log(`grounds pad: ${v.toFixed(4)} m/s over 60 s, slowest step ${minV.toFixed(3)} m/s`);
    expect(Math.abs(v - WALK_SPEED_MPS)).toBeLessThan(0.01);
    expect(minV).toBeGreaterThan(WALK_SPEED_MPS - 0.05);
  });

  it('streams the 3 x 3 block around the player and drops chunks left behind', () => {
    const physics = new PhysicsWorld();
    physics.setTerrain(ridge);
    physics.streamAround(0, 0);
    expect(physics.loadedChunks()).toEqual(['2,2', '2,3', '2,4', '3,2', '3,3', '3,4', '4,2', '4,3', '4,4']);
    physics.streamAround(-890, -890);
    expect(physics.loadedChunks()).toEqual(['0,0', '0,1', '1,0', '1,1']);
    console.log(`chunk load ${physics.lastChunkLoadMs.toFixed(1)} ms`);
    physics.dispose();
  });
});

describe('player controller', () => {
  it('walks at 2.4 m/s on flat ground', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.input.controls.moveY = 1;
    r.run(1);
    const a = r.player.feet.clone();
    r.run(2);
    const v = Math.hypot(r.player.feet.x - a.x, r.player.feet.z - a.z) / 2;
    console.log(`walk ${v.toFixed(4)} m/s`);
    expect(Math.abs(v - WALK_SPEED_MPS)).toBeLessThan(0.05);
    expect(Math.abs(r.player.feet.y - FLAT_Y)).toBeLessThan(0.05);
    /* Head bob: HEAD_BOB_HZ strides a second, two steps a stride. */
    const steps = r.log.filter((e) => e.name === 'player:footstep' && e.t > 1).length;
    expect(steps).toBeGreaterThanOrEqual(5);
    expect(steps).toBeLessThanOrEqual(7);
  });

  it('sprints at 4.2 m/s for 3 s, then walks until stamina is back 5 s later', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.input.controls.moveY = 1;
    r.input.controls.sprint = true;
    let sprintS = 0;
    let p0: Vector3 | null = null, p1: Vector3 | null = null;
    let k = 0;
    r.run(SPRINT_DURATION_S + 0.5, () => {
      k++;
      if (r.player.sprinting) sprintS += FIXED_DT_S;
      if (k === 48) p0 = r.player.feet.clone(); // 0.8 s
      if (k === 168) p1 = r.player.feet.clone(); // 2.8 s
    });
    const v = Math.hypot(p1!.x - p0!.x, p1!.z - p0!.z) / 2;
    console.log(`sprint ${v.toFixed(4)} m/s for ${sprintS.toFixed(3)} s`);
    expect(Math.abs(v - SPRINT_SPEED_MPS)).toBeLessThan(0.05);
    expect(Math.abs(sprintS - SPRINT_DURATION_S)).toBeLessThanOrEqual(FIXED_DT_S + 1e-9);
    expect(r.player.exhausted).toBe(true);
    const ex = r.log.find((e) => e.name === 'player:breath' && (e.payload as { kind: string }).kind === 'exhausted')!;
    expect(ex).toBeDefined();
    /* Forced walk with sprint still held. */
    const a = r.player.feet.clone();
    r.run(2);
    const vw = Math.hypot(r.player.feet.x - a.x, r.player.feet.z - a.z) / 2;
    expect(Math.abs(vw - WALK_SPEED_MPS)).toBeLessThan(0.05);
    r.run(SPRINT_RECOVERY_S);
    const rec = r.log.find((e) => e.name === 'player:breath' && (e.payload as { kind: string }).kind === 'recovered')!;
    console.log(`exhausted at ${ex.t.toFixed(3)} s, recovered at ${rec.t.toFixed(3)} s`);
    expect(Math.abs(rec.t - ex.t - SPRINT_RECOVERY_S)).toBeLessThanOrEqual(FIXED_DT_S + 1e-9);
    expect(r.player.heartBpm).toBeGreaterThan(PLAYER_RIG.heartRestBpm + 20);
    r.run(0.2);
    expect(r.player.sprinting).toBe(true);
  });

  it('climbs a 30 degree slope and is stopped by a 55 degree one', () => {
    for (const [deg, climbs] of [[30, true], [55, false]] as const) {
      const tan = Math.tan(deg * Math.PI / 180);
      const terrain = field((x) => FLAT_Y + tan * Math.max(0, x - 5));
      const r = rig(terrain, { x: 0, z: 0, yaw: -Math.PI / 2 }); // facing +x
      r.input.controls.moveY = 1;
      r.run(6);
      const rise = r.player.feet.y - FLAT_Y;
      console.log(`${deg} deg slope: rose ${rise.toFixed(2)} m, reached x ${r.player.feet.x.toFixed(2)}`);
      if (climbs) expect(rise).toBeGreaterThan(2);
      else expect(rise).toBeLessThan(0.6);
    }
  });

  it('steps up a kerb and is stopped by a wall-high box', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.physics.addBoxes([
      { center: [0, FLAT_Y + 0.12, -3], halfExtents: [2, 0.12, 0.5], material: 'concrete' }, // 0.24 m kerb
      { center: [0, FLAT_Y + 0.6, -8], halfExtents: [2, 0.6, 0.5] }, // 1.2 m wall
    ]);
    r.input.controls.moveY = 1;
    r.run(2);
    expect(r.player.feet.z).toBeLessThan(-3);
    r.run(4);
    expect(r.player.feet.z).toBeGreaterThan(-8 + 0.5 - 0.01);
    expect(r.player.feet.z).toBeLessThan(-6);
    expect(r.log.some((e) => e.name === 'player:footstep' && (e.payload as { surface: string }).surface === 'concrete')).toBe(true);
  });

  it('reads footstep surfaces from colliders and the terrain mask', () => {
    const r = rig(flat, { x: 30, z: 0, yaw: -Math.PI / 2 });
    r.physics.addBoxes([{ center: [34, FLAT_Y - 0.48, 0], halfExtents: [1.5, 0.5, 2], material: 'metal' }]);
    r.input.controls.moveY = 1;
    r.run(8);
    const kinds = new Set(r.log.filter((e) => e.name === 'player:footstep').map((e) => (e.payload as { surface: string }).surface));
    expect([...kinds].sort()).toEqual(['grass', 'gravel', 'metal']);
  });

  it('climbs a ladder onto a roof and climbs back down from the top', () => {
    const r = rig(flat, { x: 0, z: 0 });
    /* A 3 m block whose south face (z = -2) carries a ladder; the climber stands south of it. */
    r.physics.addBoxes([{ center: [0, FLAT_Y + 1.5, -4], halfExtents: [2, 1.5, 2] }]);
    r.player.addLadder({ id: 'L', x: 0, z: -2, baseY: FLAT_Y, topY: FLAT_Y + 3, rotY: 0, widthM: 0.6 });
    r.input.controls.moveY = 1;
    /* Climb until she steps off at the top, then half a second onto the roof. */
    let offAt = -1;
    r.run(8, (t) => {
      if (offAt < 0 && r.log.some((e) => e.name === 'player:ladder' && !(e.payload as { on: boolean }).on)) offAt = t;
      if (offAt > 0 && t > offAt + 0.5) r.input.controls.moveY = 0;
    });
    console.log(`ladder: feet at y ${(r.player.feet.y - FLAT_Y).toFixed(2)} m, z ${r.player.feet.z.toFixed(2)}`);
    expect(r.log.some((e) => e.name === 'player:ladder' && (e.payload as { on: boolean }).on)).toBe(true);
    expect(r.player.mode).toBe('walk');
    expect(Math.abs(r.player.feet.y - (FLAT_Y + 3))).toBeLessThan(0.1);
    expect(r.player.feet.z).toBeLessThan(-2.2);
    const rungs = r.log.filter((e) => e.name === 'player:footstep' && (e.payload as { ladder: boolean }).ladder).length;
    expect(rungs).toBeGreaterThanOrEqual(9);
    /* Turn round, walk back to the edge and over: she takes the ladder down. */
    r.input.controls.moveY = 0;
    r.input.controls.lookYaw = Math.PI;
    r.step();
    r.input.controls.moveY = 1;
    r.run(8);
    expect(Math.abs(r.player.feet.y - FLAT_Y)).toBeLessThan(0.1);
    expect(r.log.filter((e) => e.name === 'player:ladder').length).toBe(4);
  });

  it('keeps the look free within limits while controls are locked, and hands back on unlock', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.player.lockControls();
    r.player.setExternalPose({ x: 10, y: FLAT_Y + 1.3, z: 5 }, 0.5, 0);
    r.input.controls.lookYaw = 3;
    r.input.controls.moveY = 1;
    r.step();
    const lim = PLAYER_RIG.lockedYawLimitDeg * Math.PI / 180;
    expect(r.player.viewAngles().yaw).toBeCloseTo(0.5 + lim, 6);
    const eye = r.player.eyePosition(new Vector3());
    expect([eye.x, eye.y, eye.z]).toEqual([10, FLAT_Y + 1.3, 5]);
    r.player.unlockControls();
    expect(r.player.mode).toBe('walk');
    expect(r.player.feet.x).toBeCloseTo(10, 6);
    expect(Math.abs(r.player.feet.y - FLAT_Y)).toBeLessThan(0.05);
    expect(r.player.yaw).toBeCloseTo(0.5 + lim, 6);
  });

  it('loses the thread: static, then wakes at the checkpoint', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.player.setCheckpoint('guard_hut', { x: 9.6, z: -269.2 }, Math.PI);
    r.input.controls.moveY = 1;
    r.run(1);
    r.events.emit('player:lost-thread', { cause: 'walker' });
    r.run(PLAYER_RIG.lostThreadStaticS - 0.1);
    expect(r.player.mode).toBe('lost');
    r.run(0.2);
    const ev = r.log.find((e) => e.name === 'player:respawned')!;
    expect(ev.payload).toMatchObject({ checkpoint: 'guard_hut' });
    expect(r.player.feet.x).toBeCloseTo(9.6, 1);
    expect(r.player.feet.z).toBeLessThan(-268);
  });
});

/** A fixed view for flashlight and interaction tests. */
function fixedView(eye: Vector3, dir: Vector3): ViewSource {
  return { eyePosition: (o) => o.copy(eye), viewDirection: (o) => o.copy(dir).normalize() };
}

describe('flashlight', () => {
  it('drains 0.1 per second while on, and only while on', () => {
    const events = new EventBus();
    const input = { controls: emptyControls() };
    const f = new FlashlightSystem({ input, view: fixedView(new Vector3(), new Vector3(0, 0, -1)), events, on: true });
    const w = new World();
    for (let i = 0; i < 100 / FIXED_DT_S; i++) f.update(w, FIXED_DT_S);
    expect(f.battery).toBeCloseTo(BATTERY_MAX - 10, 6);
    f.setOn(false);
    for (let i = 0; i < 600; i++) f.update(w, FIXED_DT_S);
    expect(f.battery).toBeCloseTo(BATTERY_MAX - 10, 6);
  });

  it('flickers at 6 Hz below 20, with dropouts capped at 3 a second, and dies at 0', () => {
    const events = new EventBus();
    const input = { controls: emptyControls() };
    const f = new FlashlightSystem({ input, view: fixedView(new Vector3(), new Vector3(0, 0, -1)), events, on: true, battery: FLASHLIGHT_FLICKER_BELOW + 0.05 });
    const w = new World();
    f.update(w, FIXED_DT_S);
    expect(f.flickering).toBe(false);
    expect(f.brightness).toBe(1);
    for (let i = 0; i < 60; i++) f.update(w, FIXED_DT_S);
    expect(f.flickering).toBe(true);
    /* Deep in the flicker: count modulation cycles (brightness peaks) and dropouts over 10 s. */
    f.addCharge(-0); f.battery = 4;
    const d0 = f.dropouts;
    let peaks = 0, prev = 0, rising = false;
    for (let i = 0; i < 10 / FIXED_DT_S; i++) {
      f.update(w, FIXED_DT_S);
      if (f.brightness > prev) rising = true;
      else if (f.brightness < prev && rising) { peaks++; rising = false; }
      prev = f.brightness;
    }
    const dropouts = f.dropouts - d0;
    console.log(`flicker: ${(peaks / 10).toFixed(1)} peaks/s, ${(dropouts / 10).toFixed(1)} dropouts/s`);
    expect(dropouts / 10).toBeLessThanOrEqual(FLASHES_MAX_PER_S);
    expect(dropouts).toBeGreaterThan(0);
    expect(peaks / 10).toBeGreaterThanOrEqual(FLASHLIGHT_FLICKER_HZ - 0.5);
    expect(peaks / 10).toBeLessThanOrEqual(FLASHLIGHT_FLICKER_HZ * 2);
    /* Flicker off (§16): steady light. */
    f.flickerEnabled = false;
    f.update(w, FIXED_DT_S);
    expect(f.brightness).toBe(1);
    /* Run flat: it turns itself off and will not switch on. */
    for (let i = 0; i < 60 / FIXED_DT_S; i++) f.update(w, FIXED_DT_S);
    expect(f.battery).toBe(0);
    expect(f.on).toBe(false);
    expect(f.setOn(true)).toBe(false);
  });

  it('cone test: 35 degree half-angle, 14 m, blocked by cover', () => {
    const physics = new PhysicsWorld();
    physics.setTerrain(flat);
    physics.streamAround(0, 0);
    const events = new EventBus();
    const eye = new Vector3(0, FLAT_Y + EYE_HEIGHT_M, 0);
    const f = new FlashlightSystem({ input: { controls: emptyControls() }, view: fixedView(eye, new Vector3(0, 0, -1)), events, physics, on: true });
    const o = f.origin, d = f.direction;
    const axisPoint = (deg: number, dist: number): Vector3 => {
      /* Rotate the beam axis about a perpendicular in the horizontal plane. */
      const perp = new Vector3().crossVectors(d, new Vector3(0, 1, 0)).normalize();
      const a = deg * Math.PI / 180;
      return o.clone().addScaledVector(d, Math.cos(a) * dist).addScaledVector(perp, Math.sin(a) * dist);
    };
    expect(f.inCone(axisPoint(0, 5))).toBe(true);
    expect(f.inCone(axisPoint(FLASHLIGHT_HALF_ANGLE_DEG - 1, 6))).toBe(true);
    expect(f.inCone(axisPoint(-(FLASHLIGHT_HALF_ANGLE_DEG - 1), 6))).toBe(true);
    expect(f.inCone(axisPoint(FLASHLIGHT_HALF_ANGLE_DEG + 1, 6))).toBe(false);
    expect(f.inCone(axisPoint(0, FLASHLIGHT_RANGE_M - 0.1))).toBe(true);
    expect(f.inCone(axisPoint(0, FLASHLIGHT_RANGE_M + 0.1))).toBe(false);
    expect(f.inCone(axisPoint(180, 3))).toBe(false);
    /* Inverse-square: 4 times less light at twice the distance. */
    expect(f.lightAt(axisPoint(0, 4)) / f.lightAt(axisPoint(0, 8))).toBeCloseTo(4, 6);
    /* A wall between: no line of sight. */
    const target = axisPoint(0, 8);
    const mid = o.clone().lerp(target, 0.5);
    physics.addBoxes([{ center: [mid.x, mid.y, mid.z], halfExtents: [1, 1, 0.1] }]);
    expect(f.inCone(target)).toBe(false);
    expect(f.inCone(target, false)).toBe(true);
    f.setOn(false);
    expect(f.inCone(axisPoint(0, 3), false)).toBe(false);
    physics.dispose();
  });

  it('fires repel after the target is held in the beam for 0.3 s, and resets when it leaves', () => {
    const events = new EventBus();
    const f = new FlashlightSystem({ input: { controls: emptyControls() }, view: fixedView(new Vector3(0, 1.5, 0), new Vector3(0, 0, -1)), events, on: true });
    const w = new World();
    const target = new Vector3(0, 1.4, -6);
    f.track('walker-1', () => target);
    let repelAt = -1, t = 0;
    events.on('flashlight:repel', () => { repelAt = t; });
    for (let i = 0; i < 30; i++) { f.update(w, FIXED_DT_S); t += FIXED_DT_S; }
    expect(Math.abs(repelAt - FLASHLIGHT_REPEL_HOLD_S)).toBeLessThanOrEqual(FIXED_DT_S + 1e-9);
    target.set(20, 1.4, 6);
    f.update(w, FIXED_DT_S);
    expect(f.litTime('walker-1')).toBe(0);
  });
});

describe('batteries', () => {
  it('a pickup adds 35, clamped to 100, and is taken once', () => {
    const events = new EventBus();
    const f = new FlashlightSystem({ input: { controls: emptyControls() }, view: fixedView(new Vector3(), new Vector3(0, 0, -1)), events, battery: 50 });
    const b = new BatterySystem({ flashlight: f, events, feet: () => new Vector3() });
    b.addPickup('c1', [0, 0, 0]);
    b.addPickup('c2', [5, 0, 0]);
    expect(b.take('c1')).toBe(true);
    expect(f.battery).toBe(50 + BATTERY_PICKUP_AMOUNT);
    expect(b.take('c1')).toBe(false);
    expect(b.take('c2')).toBe(true);
    expect(f.battery).toBe(BATTERY_MAX);
  });

  it('a powered lit room recharges to 40 at 1 per second, never higher', () => {
    const events = new EventBus();
    const feet = new Vector3(0, 0, 0);
    const f = new FlashlightSystem({ input: { controls: emptyControls() }, view: fixedView(new Vector3(), new Vector3(0, 0, -1)), events, battery: 10 });
    const b = new BatterySystem({ flashlight: f, events, feet: () => feet });
    b.addRoom({ id: 'hut', center: [0, 1, 0], halfExtents: [2, 1.5, 3], rotY: 0.6, powered: true });
    const w = new World();
    for (let i = 0; i < 10 / FIXED_DT_S; i++) b.update(w, FIXED_DT_S);
    expect(f.battery).toBeCloseTo(20, 6);
    for (let i = 0; i < 60 / FIXED_DT_S; i++) b.update(w, FIXED_DT_S);
    expect(f.battery).toBe(ROOM_RECHARGE_CAP);
    f.addCharge(15);
    for (let i = 0; i < 10 / FIXED_DT_S; i++) b.update(w, FIXED_DT_S);
    expect(f.battery).toBe(ROOM_RECHARGE_CAP + 15);
    /* Unpowered, or outside: nothing. */
    f.battery = 10;
    b.setRoomPowered('hut', false);
    for (let i = 0; i < 60; i++) b.update(w, FIXED_DT_S);
    expect(f.battery).toBe(10);
    b.setRoomPowered('hut', true);
    feet.set(2.5, 0, 0); // outside the rotated box's short side
    for (let i = 0; i < 60; i++) b.update(w, FIXED_DT_S);
    expect(b.currentRoom()).toBe(null);
    expect(f.battery).toBe(10);
  });

  it('places 2 to 4 cells per zone, deterministically and spread out', () => {
    const anchors = Array.from({ length: 30 }, (_, i) => [Math.cos(i) * 80, 0, Math.sin(i * 1.3) * 80] as const);
    const counts = new Set<number>();
    for (const zone of ['ridge-south', 'ridge-road', 'grounds', 'lake', 'towers', 'diner']) {
      const a = placeBatteries(zone, anchors);
      expect(placeBatteries(zone, anchors)).toEqual(a);
      expect(a.length).toBeGreaterThanOrEqual(2);
      expect(a.length).toBeLessThanOrEqual(4);
      counts.add(a.length);
      for (let i = 0; i < a.length; i++) for (let j = i + 1; j < a.length; j++) {
        expect(Math.hypot(a[i]![0] - a[j]![0], a[i]![2] - a[j]![2])).toBeGreaterThanOrEqual(24);
      }
    }
    expect(counts.size).toBeGreaterThan(1);
    expect(placeBatteries('one', [[1, 2, 3]])).toEqual([[1, 2, 3]]);
  });
});

describe('interaction', () => {
  it('focuses what she looks at, uses on E, and holds with progress', () => {
    const events = new EventBus();
    const input = { controls: emptyControls() };
    const dir = new Vector3(0, 0, -1);
    const it = new InteractSystem({ input, view: fixedView(new Vector3(0, 1.5, 0), dir), events });
    const log: string[] = [];
    for (const n of ['interact:focus', 'interact:blur', 'interact:use', 'interact:reach', 'interact:cancel'] as const) events.on(n, (p) => log.push(`${n} ${p.id}`));
    let used = 0;
    it.register({ id: 'note', position: [0, 1.3, -1.2], radius: 0.15, verb: 'read', onUse: () => used++ });
    it.register({ id: 'panel', position: [1.2, 1.5, -0.6], radius: 0.3, verb: 'repair', holdS: 2 });
    const w = new World();
    it.update(w, FIXED_DT_S);
    expect(it.focused()).toBe('note');
    input.controls.pressed.add('interact');
    it.update(w, FIXED_DT_S);
    input.controls.pressed.clear();
    expect(used).toBe(1);
    /* Turn to the panel and hold. */
    dir.set(1.2, 0, -0.6).normalize();
    it.update(w, FIXED_DT_S);
    expect(it.focused()).toBe('panel');
    input.controls.pressed.add('interact');
    input.controls.interactHeld = true;
    it.update(w, FIXED_DT_S);
    input.controls.pressed.clear();
    for (let i = 0; i < 60; i++) it.update(w, FIXED_DT_S);
    input.controls.interactHeld = false;
    it.update(w, FIXED_DT_S);
    expect(log).toContain('interact:cancel panel');
    expect(it.progress('panel')).toBeCloseTo(0.5, 1);
    input.controls.pressed.add('interact');
    input.controls.interactHeld = true;
    it.update(w, FIXED_DT_S);
    input.controls.pressed.clear();
    for (let i = 0; i < 61; i++) it.update(w, FIXED_DT_S);
    expect(log.filter((l) => l === 'interact:use panel').length).toBe(1);
    expect(log).toEqual(expect.arrayContaining(['interact:focus note', 'interact:reach note', 'interact:use note', 'interact:blur note', 'interact:focus panel', 'interact:reach panel']));
    /* Out of reach or behind cover: no focus. */
    dir.set(0, 0, 1);
    it.update(w, FIXED_DT_S);
    expect(it.focused()).toBe(null);
  });

  it('a battery cell is taken by hand through interaction', () => {
    const r = rig(flat, { x: 0, z: 0 });
    r.flashlight.battery = 20;
    r.batteries.addPickup('cell-1', [0, FLAT_Y, -0.9]);
    r.input.controls.lookPitch = -0.9; // look down at it
    r.step();
    expect(r.interact.focused()).toBe('cell-1');
    r.input.controls.pressed.add('interact');
    r.step();
    expect(r.flashlight.battery).toBeCloseTo(55, 1);
    expect(r.batteries.remaining()).toEqual([]);
  });
});

describe('gamepad and haptics', () => {
  it('shapes sticks with a radial dead zone and a curve', () => {
    expect(shapeStick(0.1, 0.05, 0.16)).toEqual([0, 0]);
    const [x] = shapeStick(1, 0, 0.16, 1.8);
    expect(x).toBeCloseTo(1, 6);
    const [hx] = shapeStick(0.58, 0, 0.16, 1.8);
    expect(hx).toBeCloseTo(Math.pow(0.5, 1.8), 6);
  });

  it('reads buttons as edges with trigger hysteresis', () => {
    const buttons = Array.from({ length: 17 }, () => ({ pressed: false, touched: false, value: 0 }));
    const axes = [0, -1, 0.5, 0];
    const pad = { id: 'test pad', connected: true, mapping: 'standard', axes, buttons } as unknown as Gamepad;
    const reader = new GamepadReader(() => [pad]);
    let s = reader.poll(FIXED_DT_S)!;
    expect(s.moveY).toBeCloseTo(1, 6);
    expect(s.lookYaw).toBeLessThan(0);
    buttons[6]!.value = 0.5; // left trigger past triggerOn
    s = reader.poll(FIXED_DT_S)!;
    expect(s.pressed).toEqual(['flashlight']);
    buttons[6]!.value = 0.3; // inside the hysteresis band: still down, no new edge
    s = reader.poll(FIXED_DT_S)!;
    expect(s.pressed).toEqual([]);
    buttons[6]!.value = 0.1;
    reader.poll(FIXED_DT_S);
    buttons[6]!.value = 0.5;
    expect(reader.poll(FIXED_DT_S)!.pressed).toEqual(['flashlight']);
    buttons[0]!.pressed = true;
    buttons[10]!.pressed = true;
    s = reader.poll(FIXED_DT_S)!;
    expect(s.pressed).toEqual(['interact']);
    expect(s.sprint).toBe(true);
    expect(s.interactHeld).toBe(true);
  });

  it('heartbeat: lub-dub timing follows the heart rate', () => {
    const p60 = heartbeatPulses(60, 0, 3);
    expect(p60.map((p) => [p.kind, +p.atS.toFixed(6)])).toEqual([
      ['lub', 0], ['dub', 0.3], ['lub', 1], ['dub', 1.3], ['lub', 2], ['dub', 2.3],
    ]);
    expect(dubDelayS(150)).toBeCloseTo(Math.max(HAPTICS_RIG.dubDelayMinS, 0.12), 9);
    expect(heartbeatMagnitude(PLAYER_RIG.heartRestBpm)).toBeCloseTo(HAPTICS_RIG.restMagnitude, 9);
    expect(heartbeatMagnitude(PLAYER_RIG.heartStressBpm)).toBeCloseTo(HAPTICS_RIG.peakMagnitude, 9);
    expect(heartbeatMagnitude(110)).toBeGreaterThan(heartbeatMagnitude(80));
  });

  it('plays the heartbeat through dual-rumble and clicks the left trigger for the flashlight', () => {
    const calls: Array<{ t: number; type: string; p: Record<string, number> }> = [];
    let t = 0;
    const vibrationActuator = {
      effects: ['dual-rumble', 'trigger-rumble'],
      playEffect: (type: string, p: Record<string, number>) => { calls.push({ t, type, p }); return Promise.resolve('complete'); },
    };
    const pad = { id: 'pad', connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: [], vibrationActuator } as unknown as Gamepad;
    const reader = new GamepadReader(() => [pad]);
    const events = new EventBus();
    const h = new HapticsSystem(reader, events);
    const w = new World();
    const tick = (s: number): void => {
      for (let i = 0; i < Math.round(s / FIXED_DT_S); i++) { reader.poll(FIXED_DT_S); h.update(w, FIXED_DT_S); t += FIXED_DT_S; }
    };
    events.emit('player:vitals', { stamina: 1, heartBpm: 72, stress: 0, sprinting: false, exhausted: false });
    tick(5);
    const lubs = calls.filter((c) => c.type === 'dual-rumble' && c.p.duration === HAPTICS_RIG.lubMs);
    const dubs = calls.filter((c) => c.type === 'dual-rumble' && c.p.duration === HAPTICS_RIG.dubMs);
    expect(lubs.length).toBe(6);
    for (let i = 1; i < lubs.length; i++) expect(Math.abs(lubs[i]!.t - lubs[i - 1]!.t - 60 / 72)).toBeLessThanOrEqual(FIXED_DT_S + 1e-9);
    expect(Math.abs(dubs[0]!.t - lubs[0]!.t - dubDelayS(72))).toBeLessThanOrEqual(FIXED_DT_S + 1e-9);
    const restStrong = lubs[0]!.p.strongMagnitude!;
    expect(restStrong).toBeCloseTo(HAPTICS_RIG.restMagnitude * HAPTICS_RIG.defaultIntensity, 6);
    /* Stalked: faster and stronger. */
    events.emit('player:vitals', { stamina: 1, heartBpm: 150, stress: 1, sprinting: false, exhausted: false });
    calls.length = 0;
    tick(4);
    const fast = calls.filter((c) => c.type === 'dual-rumble' && c.p.duration === HAPTICS_RIG.lubMs);
    expect(fast.length).toBeGreaterThanOrEqual(9);
    expect(fast[1]!.p.strongMagnitude!).toBeGreaterThan(restStrong * 4);
    /* Flashlight click in the left trigger, shutter twice in the right. */
    calls.length = 0;
    events.emit('flashlight:toggle', { on: true, battery: 90, empty: false });
    events.emit('haptics:shutter', {});
    tick(0.3);
    const trig = calls.filter((c) => c.type === 'trigger-rumble');
    expect(trig.length).toBe(3);
    expect(trig[0]!.p.leftTrigger).toBeGreaterThan(0);
    expect(trig[1]!.p.rightTrigger).toBeGreaterThan(0);
    expect(trig[2]!.p.rightTrigger).toBeGreaterThan(0);
    /* Consent says no: silence. */
    events.emit('consent:signed', { settings: { headphones: true, immersion: true, haptics: false, controllerLight: false, blink: false, microphone: false, hauntedTab: true } });
    calls.length = 0;
    tick(3);
    events.emit('flashlight:toggle', { on: false, battery: 90, empty: false });
    expect(calls.length).toBe(0);
  });

  it('never throws without a pad or an actuator', () => {
    const noPad = new HapticsSystem(new GamepadReader(() => []), new EventBus());
    const bare = { id: 'old pad', connected: true, mapping: '', axes: [], buttons: [] } as unknown as Gamepad;
    const r2 = new GamepadReader(() => [bare]);
    const noAct = new HapticsSystem(r2, new EventBus());
    const throwing = { id: 'x', connected: true, mapping: 'standard', axes: [], buttons: [], vibrationActuator: { playEffect: () => { throw new Error('NotSupportedError'); } } } as unknown as Gamepad;
    const r3 = new GamepadReader(() => [throwing]);
    const bad = new HapticsSystem(r3, new EventBus());
    const w = new World();
    expect(() => {
      for (let i = 0; i < 120; i++) {
        r2.poll(FIXED_DT_S); r3.poll(FIXED_DT_S);
        noPad.update(w, FIXED_DT_S); noAct.update(w, FIXED_DT_S); bad.update(w, FIXED_DT_S);
        bad.triggerClick('left');
      }
    }).not.toThrow();
    expect(noAct.capabilities()).toMatchObject({ connected: true, dualRumble: false, triggerRumble: false });
  });
});
