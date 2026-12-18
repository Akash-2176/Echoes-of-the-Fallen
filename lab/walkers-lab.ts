/* Development page: the Shadow Walkers on the Ridge. The real terrain, navmesh, AI system and
   instanced bodies, run against a scripted player and a scripted flashlight. A debug overlay
   shows the navmesh's dark (blue) and lit (amber) polygons.

   window.__walkerLab drives it for tools and automated checks:
     set(view)      camera, player, flashlight, night, overlay, ink stage, showcase pose
     settle()       renders a few frames without advancing the simulation
     step(seconds)  advances the simulation at the fixed step, then renders
     spawn(x, z)    a Walker at a point; cross() the scripted fence crossing
     stats()        draw calls, triangles, walkers and their states, navmesh numbers
     trace          every 'walker:state' / 'walker:caught' event with its simulation time
   Not part of the build. */

import {
  BufferAttribute, BufferGeometry, Color, DirectionalLight, HemisphereLight, Mesh, MeshBasicMaterial, PointLight, SpotLight, Vector3, DoubleSide,
} from 'three';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { requestedPowerPreference } from '../src/boot/capability';
import { generateRidge, heightAt } from '../src/gen/terrain';
import { TerrainLod } from '../src/render/terrain-lod';
import { World } from '../src/core/ecs';
import { FIXED_DT_S, EYE_HEIGHT_M, FLASHLIGHT_HALF_ANGLE_DEG, FLASHLIGHT_RANGE_M } from '../src/core/tuning';
import { GeneratorCache, opfsStore } from '../src/gen/opfs-cache';
import { buildWalkerPartsCached, poseTick, walkerPose, WalkerBodies, WALKER_POSE_HZ, type Gait } from '../src/gen/walker';
import { initNavigation, litBy, WalkerNavMesh, type LightSource, type XYZ } from '../src/systems/ai/navmesh';
import { coneFlashlight, WalkerRenderSystem, WalkerSystem, WALKER, type WalkerData } from '../src/systems/ai/walkers';

/** Lab lamps on the grounds: the guard hut, the facility door and two yard poles. */
const LAMP_SPOTS: ReadonlyArray<readonly [number, number, number]> = [
  [9.6, -269.2, 9], [0, -428, 11], [-62, -372, 9], [64, -372, 9],
];

interface LabState {
  camera: 'free' | 'player' | 'follow';
  x: number; z: number; eyeM: number; yawDeg: number; pitchDeg: number;
  followId: number; followDistM: number; followSide: number;
  player: { x: number; z: number; yawDeg: number };
  flashlight: { on: boolean; target: [number, number, number] | null };
  night: number;
  overlay: boolean;
  stage: number;
  showcase: { gait: Gait; phase: number; t: number; x: number; z: number; yawDeg: number } | null;
}

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  const t0 = performance.now();
  const terrain = generateRidge();
  const terrainMs = performance.now() - t0;
  const ground = (x: number, z: number): number => heightAt(terrain, x, z);
  const lod = new TerrainLod(terrain);
  rc.scene.add(lod.mesh);

  await initNavigation();
  const nav = WalkerNavMesh.build(terrain);
  const lamps: LightSource[] = LAMP_SPOTS.map(([x, z, r]) => ({ x, y: ground(x, z) + 4, z, radius: r }));
  const classified = nav.classify(lamps);
  for (const l of lamps) {
    const pl = new PointLight('#E8A33D', 30, l.radius * 1.6, 1.6);
    pl.position.set(l.x, l.y, l.z);
    rc.scene.add(pl);
  }

  const cache = new GeneratorCache(await opfsStore());
  const body = await buildWalkerPartsCached(cache);
  const bodies = new WalkerBodies(body, 6);
  rc.scene.add(bodies.group);

  const hemi = new HemisphereLight('#c9d2d6', '#3a3a34', 0.6);
  const moon = new DirectionalLight('#b9c6d9', 1.4);
  moon.position.set(-200, 160, -300);
  rc.scene.add(hemi, moon, moon.target);
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone('ridge');
  const cam = rc.camera;
  cam.far = 3000;
  cam.updateProjectionMatrix();

  /* Navmesh overlay: dark polygons blue, lit polygons amber. */
  const dbg = nav.debugGeometry(0.15);
  const colours = new Float32Array(dbg.positions.length);
  const dark = new Color('#2f5fd0'), lit = new Color('#E8A33D');
  for (let t = 0; t < dbg.dark.length; t++) {
    const c = dbg.dark[t] ? dark : lit;
    for (let v = 0; v < 3; v++) colours.set([c.r, c.g, c.b], (t * 3 + v) * 3);
  }
  const og = new BufferGeometry();
  og.setAttribute('position', new BufferAttribute(dbg.positions, 3));
  og.setAttribute('color', new BufferAttribute(colours, 3));
  const overlay = new Mesh(og, new MeshBasicMaterial({ vertexColors: true, wireframe: true, side: DoubleSide }));
  overlay.userData.noInkHull = true;
  overlay.visible = false;
  rc.scene.add(overlay);

  const state: LabState = {
    camera: 'free', x: 0, z: -340, eyeM: 60, yawDeg: 180, pitchDeg: -30,
    followId: 0, followDistM: 7, followSide: 0.6,
    player: { x: 0, z: -380, yawDeg: 180 },
    flashlight: { on: false, target: null },
    night: 1, overlay: false, stage: 9, showcase: null,
  };

  /* Line of sight over the terrain: blocked where the ground rises above the segment. */
  const raycast = (a: XYZ, b: XYZ): boolean => {
    const len = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
    const steps = Math.ceil(len);
    for (let i = 1; i < steps; i++) {
      const t = i / steps;
      const x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t, z = a.z + (b.z - a.z) * t;
      if (ground(x, z) > y) return true;
    }
    return false;
  };
  const playerPos = (): XYZ => ({ x: state.player.x, y: ground(state.player.x, state.player.z), z: state.player.z });
  const playerFwd = (): XYZ => {
    const y = (state.player.yawDeg * Math.PI) / 180;
    return { x: -Math.sin(y), y: 0, z: -Math.cos(y) };
  };
  const lens = (): XYZ => { const p = playerPos(); return { x: p.x, y: p.y + EYE_HEIGHT_M - 0.2, z: p.z }; };
  const beamDir = (): XYZ => {
    const o = lens();
    const t = state.flashlight.target;
    if (!t) { const f = playerFwd(); return { x: f.x, y: -0.05, z: f.z }; }
    return { x: t[0] - o.x, y: t[1] - o.y, z: t[2] - o.z };
  };

  /* The scripted flashlight, drawn as a real spot light so stills show the beam. */
  const torch = new SpotLight('#fff2d8', 0, FLASHLIGHT_RANGE_M * 1.4, (FLASHLIGHT_HALF_ANGLE_DEG * Math.PI) / 180, 0.35, 1.2);
  rc.scene.add(torch, torch.target);
  const aimTorch = (): void => {
    const o = lens(), d = beamDir();
    torch.position.set(o.x, o.y, o.z);
    torch.target.position.set(o.x + d.x, o.y + d.y, o.z + d.z);
    torch.target.updateMatrixWorld();
    torch.intensity = state.flashlight.on ? 120 : 0;
  };

  const world = new World();
  const ai = new WalkerSystem({
    nav,
    player: () => ({ position: playerPos(), forward: playerFwd() }),
    isLitAt: (p) => litBy(lamps, p),
    flashlight: () => coneFlashlight(lens(), beamDir(), state.flashlight.on, raycast),
    raycast,
    nightAmount: () => state.night,
    groundHeight: ground,
  });
  const draw = new WalkerRenderSystem(bodies, ground);
  world.addSystem(ai);
  world.addSystem(draw);
  const trace: Array<Record<string, unknown>> = [];
  world.events.on('walker:state', (e) => trace.push({ t: +ai.time.toFixed(3), event: 'state', ...e }));
  world.events.on('walker:caught', (e) => trace.push({ t: +ai.time.toFixed(3), event: 'caught', ...e }));
  let nearLast: unknown = null;
  world.events.on('walker:near', (e) => { nearLast = e; });

  /* Showcase: one body posed by hand for stills (the AI is not consulted). */
  const showcaseMatrices = new Float32Array(12 * 16);
  const drawShowcase = (): void => {
    const s = state.showcase;
    if (!s) return;
    const t = poseTick(s.t) / WALKER_POSE_HZ;
    walkerPose({ x: s.x, y: ground(s.x, s.z), z: s.z, yaw: (s.yawDeg * Math.PI) / 180, gait: s.gait, phase: s.phase, t, seed: 7, ground }, showcaseMatrices);
    bodies.setPose(0, showcaseMatrices, 1);
    bodies.commit();
  };

  const followTarget = (): WalkerData | null => {
    const ws = ai.walkers(world);
    return ws.find((w) => w.id === state.followId) ?? ws[0] ?? null;
  };

  const apply = (): void => {
    cam.rotation.order = 'YXZ';
    if (state.camera === 'player') {
      const p = playerPos();
      cam.position.set(p.x, p.y + EYE_HEIGHT_M, p.z);
      cam.rotation.set((state.pitchDeg * Math.PI) / 180, (state.player.yawDeg * Math.PI) / 180, 0);
    } else if (state.camera === 'follow') {
      const w = followTarget();
      const s = state.showcase;
      const fx = w ? w.pose.x : s ? s.x : state.x, fz = w ? w.pose.z : s ? s.z : state.z;
      const yaw = (state.yawDeg * Math.PI) / 180;
      const cx = fx + Math.sin(yaw) * state.followDistM, cz = fz + Math.cos(yaw) * state.followDistM;
      cam.position.set(cx, ground(cx, cz) + state.eyeM, cz);
      cam.lookAt(fx, ground(fx, fz) + 1.2 + state.followSide, fz);
    } else {
      cam.position.set(state.x, ground(state.x, state.z) + state.eyeM, state.z);
      cam.rotation.set((state.pitchDeg * Math.PI) / 180, (state.yawDeg * Math.PI) / 180, 0);
    }
    cam.updateMatrixWorld();
    lod.update(cam);
    overlay.visible = state.overlay;
    aimTorch();
    ink.stage.value = state.stage;
    const n = state.night;
    hemi.intensity = 0.6 - 0.35 * n;
    moon.intensity = 1.4 - 0.6 * n;
  };

  let renderTime = 0;
  const render = (dt: number): void => {
    renderTime += dt;
    apply();
    if (state.showcase) drawShowcase();
    else draw.update(world);
    ink.render({ timeS: renderTime, dt, resolve: 1 });
  };
  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();

  const live = new URLSearchParams(location.search).has('live');
  let last = performance.now();
  const loop = (now: number): void => {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (live) {
      world.frame(Math.max(1, Math.round(dt / FIXED_DT_S)), FIXED_DT_S, dt);
      ink.render({ timeS: (renderTime += dt), dt, resolve: 1 });
      apply();
      requestAnimationFrame(loop);
    }
  };

  const lab = {
    genMs: terrainMs,
    report: { nav: nav.report, classified, body: body.report },
    trace,
    set(v: Partial<LabState>): void { Object.assign(state, v); },
    async settle(): Promise<void> {
      for (let i = 0; i < 3; i++) { render(1 / 60); await new Promise((r) => requestAnimationFrame(r)); }
    },
    /** Advances the simulation (fixed step), then draws once. */
    step(seconds: number): void {
      const n = Math.round(seconds / FIXED_DT_S);
      for (let i = 0; i < n; i++) world.frame(1, FIXED_DT_S, 0);
      render(0);
    },
    spawn(x: number, z: number, yawDeg?: number): number | null {
      const w = ai.spawnAt(world, { x, y: ground(x, z), z }, 'lab');
      if (w && yawDeg !== undefined) w.yaw = (yawDeg * Math.PI) / 180;
      return w?.id ?? null;
    },
    cross(): { from: XYZ; to: XYZ; id: number | null } | null {
      const c = ai.pickFenceCrossing(playerPos(), playerFwd());
      if (!c) return null;
      return { ...c, id: ai.crossFence(world, c.from, c.to)?.id ?? null };
    },
    clear(): void { ai.clear(world); },
    groundAt: (x: number, z: number): number => ground(x, z),
    autoSpawn(on: boolean): void { ai.autoSpawn = on; },
    walkers: () => ai.walkers(world).map((w) => ({
      id: w.id, state: w.state, x: +w.pos.x.toFixed(2), z: +w.pos.z.toFixed(2), litTotal: +w.litTotal.toFixed(2),
      coneHold: +w.coneHold.toFixed(2), presence: w.presence, poseTick: w.pose.tick,
    })),
    stats: () => ({
      info: { drawCalls: rc.renderer.info.render.drawCalls, triangles: rc.renderer.info.render.triangles },
      walkerDrawCalls: bodies.drawCalls, poseUpdates: draw.poseUpdates, time: +ai.time.toFixed(3),
      walkers: lab.walkers(), near: nearLast, nav: { polygons: nav.polygonCount, dark: nav.darkCount, lit: nav.litPolygonCount, buildMs: Math.round(nav.report.buildMs) },
      body: body.report,
    }),
    pos: () => new Vector3().copy(cam.position),
    WALKER,
  };
  (window as unknown as { __walkerLab: typeof lab }).__walkerLab = lab;
  requestAnimationFrame(loop);
}
main().catch((e) => {
  console.error(e);
  (window as unknown as { __ridgeLabError: string }).__ridgeLabError = String(e?.stack ?? e);
});
