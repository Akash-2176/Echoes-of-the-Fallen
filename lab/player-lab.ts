/* Development page: Maren on the generated Ridge with the full rig (physics, controller,
   flashlight, batteries, interaction, gamepad and haptics) at night under the ink pipeline.
   Click to take the pointer; WASD, Shift, F, E, or a standard gamepad.
   window.__playerLab lets tools drive it: simulate() scripted input (synchronous fixed steps, or
   in real time through the frame loop), read state(), take stills with set()/settle(), and
   measure the flashlight's shadow cost. Not part of the production build. */

import { BoxGeometry, Group, Mesh, PCFShadowMap, Vector3 } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { addContourHull } from '../src/render/ink/gbuffer';
import { RidgeSky } from '../src/render/weather';
import { requestedPowerPreference } from '../src/boot/capability';
import { generateRidge } from '../src/gen/terrain';
import { TerrainLod } from '../src/render/terrain-lod';
import { World } from '../src/core/ecs';
import { FixedClock } from '../src/core/time';
import { DUSK_TO_NIGHT_S, FIXED_DT_S } from '../src/core/tuning';
import { PhysicsSystem, PhysicsWorld } from '../src/systems/physics';
import { PlayerSystem, type LadderSpec } from '../src/systems/player';
import { FlashlightSystem } from '../src/systems/flashlight';
import { BatterySystem } from '../src/systems/batteries';
import { InteractSystem } from '../src/systems/interact';
import { GamepadReader, HapticsSystem } from '../src/systems/gamepad';
import { InputSystem, type PressAction } from '../src/systems/input';

interface SimulateOptions {
  forward?: number;
  strafe?: number;
  sprint?: boolean;
  /** Turn rate while simulating, radians per second (positive turns left). */
  turn?: number;
  seconds: number;
  press?: PressAction[];
  /** Run through the live frame loop (real frame times) instead of synchronous fixed steps. */
  realtime?: boolean;
  /** Measure distance and speed only from this time on (skips the ease-in from standing). */
  measureFromS?: number;
}

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  rc.renderer.shadowMap.enabled = true;
  rc.renderer.shadowMap.type = PCFShadowMap;
  const t0 = performance.now();
  const terrain = generateRidge();
  const genMs = performance.now() - t0;
  const lod = new TerrainLod(terrain);
  rc.scene.add(lod.mesh);
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone('ridge');
  const sky = new RidgeSky(rc.scene);
  const cam = rc.camera;
  cam.far = 3000;
  cam.updateProjectionMatrix();

  const world = new World();
  const events = world.events;
  const physics = await PhysicsWorld.create();
  physics.setTerrain(terrain);
  const input = new InputSystem(canvas, events);
  const pad = new GamepadReader();
  input.attachGamepad(pad);
  const spawn = { x: -12, z: -226, yaw: 0.25 };
  const player = new PlayerSystem({ physics, input, events, spawn, terrain, camera: cam });
  const flashlight = new FlashlightSystem({ input, view: player, events, physics, parent: rc.scene, on: true });
  const interact = new InteractSystem({ input, view: player, events, physics });
  const batteries = new BatterySystem({ flashlight, events, feet: () => player.feet, interact, parent: rc.scene });
  const haptics = new HapticsSystem(pad, events);
  world.addSystem(input);
  world.addSystem(new PhysicsSystem(physics, () => player.feet));
  world.addSystem(player);
  world.addSystem(interact);
  world.addSystem(flashlight);
  world.addSystem(batteries);
  world.addSystem(haptics);

  /* Two battery cells by the road, and a test ladder on a 3 m block east of it. */
  const ground = (x: number, z: number): number => player.groundY(x, z);
  batteries.addPickup('cell-a', [-9, ground(-9, -232), -232]);
  batteries.addPickup('cell-b', [-4, ground(-4, -246), -246]);
  const lx = 4, lz = -236;
  const gy = ground(lx, lz);
  const blockTop = gy + 3;
  physics.addBoxes([{ center: [lx, blockTop - 2.5, lz - 1.5], halfExtents: [1.5, 2.5, 1.5], material: 'concrete' }]);
  const ladder: LadderSpec = { id: 'test-ladder', x: lx, z: lz, baseY: gy, topY: blockTop, rotY: 0, widthM: 0.5, material: 'metal' };
  player.addLadder(ladder);
  const concrete = new MeshStandardNodeMaterial({ color: '#8d8a84', roughness: 0.95 });
  const steel = new MeshStandardNodeMaterial({ color: '#5a5f63', roughness: 0.5, metalness: 0.7 });
  const block = new Mesh(new BoxGeometry(3, 5, 3), concrete);
  block.position.set(lx, blockTop - 2.5, lz - 1.5);
  const ladderMesh = new Group();
  const height = blockTop - gy + 0.9;
  for (const side of [-1, 1]) {
    const rail = new Mesh(new BoxGeometry(0.05, height, 0.05), steel);
    rail.position.set(side * ladder.widthM / 2, height / 2, 0.08);
    ladderMesh.add(rail);
  }
  for (let y = 0.3; y < blockTop - gy; y += 0.3) {
    const rung = new Mesh(new BoxGeometry(ladder.widthM, 0.03, 0.03), steel);
    rung.position.set(0, y, 0.08);
    ladderMesh.add(rung);
  }
  ladderMesh.position.set(lx, gy, lz);
  addContourHull(ladderMesh);
  rc.scene.add(block, ladderMesh);
  /* A powered lit room volume around the guard hut's footprint, for the recharge. */
  batteries.addRoom({ id: 'guard-hut', center: [9.6, ground(9.6, -269.2) + 1.2, -269.2], halfExtents: [1.8, 1.5, 1.8], powered: true });

  const counters = { footsteps: 0, breaths: [] as string[], pickups: 0, rumbles: 0 };
  events.on('player:footstep', () => counters.footsteps++);
  events.on('player:breath', (b) => counters.breaths.push(`${b.kind}@${player.heartBpm.toFixed(0)}`));
  events.on('battery:pickup', () => counters.pickups++);

  canvas.addEventListener('click', () => { if (document.pointerLockElement !== canvas) void canvas.requestPointerLock(); });
  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();

  const q = new URLSearchParams(location.search);
  const view = { night: q.has('dusk') ? 0 : 1, stage: 9 };
  let timeS = 0;
  const clock = new FixedClock();
  const frameTimes: number[] = [];
  let lastNow = 0;
  const draw = (dt: number): void => {
    lod.update(cam);
    sky.update(view.night * DUSK_TO_NIGHT_S, ink, player.feet);
    ink.stage.value = view.stage;
    ink.render({ timeS, dt, resolve: 1 });
  };
  const frame = (now: number): void => {
    const tick = clock.tick(now);
    if (lastNow > 0) frameTimes.push(now - lastNow);
    if (frameTimes.length > 600) frameTimes.shift();
    lastNow = now;
    world.frame(tick.steps, FIXED_DT_S, tick.frameDt);
    timeS += tick.frameDt;
    draw(tick.frameDt);
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);

  const state = () => ({
    position: { x: +player.feet.x.toFixed(3), y: +player.feet.y.toFixed(3), z: +player.feet.z.toFixed(3) },
    yaw: player.yaw, pitch: player.pitch, mode: player.mode, grounded: player.grounded,
    speed: player.speed, stamina: player.stamina, sprinting: player.sprinting, exhausted: player.exhausted,
    heartBpm: player.heartBpm, surface: player.surface, footsteps: counters.footsteps, breaths: [...counters.breaths],
    battery: flashlight.battery, flashlightOn: flashlight.on, flickering: flashlight.flickering, brightness: flashlight.brightness,
    focus: interact.focused(), room: batteries.currentRoom(), pickups: counters.pickups, cellsLeft: batteries.remaining().length,
    gamepad: haptics.capabilities(), hapticsSent: haptics.played, chunks: physics.loadedChunks(), colliders: physics.colliderCount(),
  });

  const lab = {
    genMs,
    report: terrain.report,
    spawn,
    ladder,
    state,
    /** Scripted input. Returns distance covered, sim time, average horizontal speed. */
    async simulate(o: SimulateOptions) {
      const from = o.measureFromS ?? 0;
      const start = player.feet.clone();
      let measuredSteps = 0;
      let started = from <= 0;
      input.script = { moveY: o.forward ?? 0, moveX: o.strafe ?? 0, sprint: o.sprint ?? false, press: o.press ? [...o.press] : undefined };
      let steps = 0;
      const wall0 = performance.now();
      /* Called before each fixed step. */
      const beforeStep = (): void => {
        if (!started && steps * FIXED_DT_S >= from - 1e-9) { started = true; start.copy(player.feet); }
        if (started) measuredSteps++;
        if (o.turn && input.script) input.script.lookYaw = o.turn * FIXED_DT_S;
        steps++;
      };
      if (o.realtime) {
        await new Promise<void>((resolve) => {
          const frameOnce = world.frame.bind(world);
          world.frame = (n: number, fixedDt: number, frameDt: number) => {
            for (let i = 0; i < n; i++) {
              beforeStep();
              frameOnce(1, fixedDt, i === n - 1 ? frameDt : 0);
              if (steps * FIXED_DT_S >= o.seconds - 1e-9) { world.frame = frameOnce; input.script = null; resolve(); return; }
            }
            if (n === 0) frameOnce(0, fixedDt, frameDt);
          };
        });
      } else {
        const n = Math.round(o.seconds / FIXED_DT_S);
        for (let i = 0; i < n; i++) { beforeStep(); world.frame(1, FIXED_DT_S, FIXED_DT_S); }
      }
      input.script = null;
      const simS = measuredSteps * FIXED_DT_S;
      const d = Math.hypot(player.feet.x - start.x, player.feet.z - start.z);
      return { distanceM: d, simS, avgSpeed: d / simS, wallS: (performance.now() - wall0) / 1000, rise: player.feet.y - start.y, state: state() };
    },
    teleport(x: number, z: number, yaw = player.yaw): void {
      player.teleport({ x, y: player.groundY(x, z), z }, yaw);
    },
    /** Still-tool hook: { x, z, yaw, pitch, battery, flashlight, stage, night, shadows }. */
    set(v: { x?: number; z?: number; yaw?: number; pitch?: number; battery?: number; flashlight?: boolean; stage?: number; night?: number; shadows?: boolean }): void {
      if (v.x !== undefined && v.z !== undefined) lab.teleport(v.x, v.z, v.yaw ?? player.yaw);
      else if (v.yaw !== undefined) player.yaw = v.yaw;
      if (v.pitch !== undefined) player.pitch = v.pitch;
      if (v.battery !== undefined) flashlight.battery = v.battery;
      if (v.flashlight !== undefined && v.flashlight !== flashlight.on) flashlight.setOn(v.flashlight);
      if (v.stage !== undefined) view.stage = v.stage;
      if (v.night !== undefined) view.night = v.night;
      if (v.shadows !== undefined) flashlight.setShadows(v.shadows);
      world.frame(1, FIXED_DT_S, FIXED_DT_S);
    },
    async settle(): Promise<void> {
      for (let i = 0; i < 4; i++) await new Promise((r) => requestAnimationFrame(r));
    },
    stats: () => ({ ...state(), lod: lod.stats, render: { ...rc.renderer.info.render } }),
    /** Mean frame interval over the last frames (ms). */
    frameStats() {
      const a = [...frameTimes].sort((x, y) => x - y);
      return { frames: a.length, meanMs: a.reduce((s, x) => s + x, 0) / Math.max(1, a.length), p95Ms: a[Math.floor(a.length * 0.95)] ?? 0 };
    },
    /** GPU-complete time of one frame (render submitted to queue done), mean over n frames. */
    async gpuFrameMs(n = 60): Promise<number> {
      const device = (rc.renderer.backend as unknown as { device: GPUDevice }).device;
      let total = 0;
      for (let i = 0; i < n; i++) {
        await new Promise((r) => requestAnimationFrame(r));
        const a = performance.now();
        draw(FIXED_DT_S);
        await device.queue.onSubmittedWorkDone();
        total += performance.now() - a;
      }
      return total / n;
    },
    focusPoint: () => new Vector3().copy(flashlight.direction).multiplyScalar(5).add(flashlight.origin),
  };
  (window as unknown as { __playerLab: typeof lab }).__playerLab = lab;
}
main().catch((e) => { console.error(e); (window as unknown as { __ridgeLabError: string }).__ridgeLabError = String(e?.stack ?? e); });
