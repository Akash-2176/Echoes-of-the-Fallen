/* Development page: the Ridge buildings, towers, fence, lamps and props on the generated terrain,
   under the ink pipeline (zone 'ridge'), with a free camera. window.__bldLab lets
   tools/dev-shot.mjs place the camera and take stills. Not part of the build. */
import { DirectionalLight, HemisphereLight, PointLight, Vector3, type Group } from 'three';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { addContourHull } from '../src/render/ink/gbuffer';
import { requestedPowerPreference } from '../src/boot/capability';
import { generateRidge, heightAt } from '../src/gen/terrain';
import { TerrainLod } from '../src/render/terrain-lod';
import { generateRidgeBuildings, ridgeBuildingsToThree, placePoint, type Anchor, type Vec3 } from '../src/gen/buildings';
import { buildRidgeProps, propToThree, type PropData } from '../src/gen/props';

interface View {
  x: number; z: number; yawDeg: number; pitchDeg: number; eyeM: number; stage: number;
  /** Absolute eye height (overrides terrain + eyeM). */
  yM: number | null;
  /** Aim at a world point (x, y, z); y null aims level. */
  lookAt: [number, number | null, number] | null;
  /** 'car': the driver's eye in the parked car. */
  preset: 'car' | null;
  hideTerrain: boolean;
  fovDeg: number;
}

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  const t0 = performance.now();
  const terrain = generateRidge();
  const terrainMs = performance.now() - t0;
  const lod = new TerrainLod(terrain);
  rc.scene.add(lod.mesh);
  const t1 = performance.now();
  const ridge = generateRidgeBuildings(terrain);
  const props = buildRidgeProps();
  const genMs = performance.now() - t1;
  rc.scene.add(ridgeBuildingsToThree(ridge));

  /* Props where the story puts them. */
  const place = (p: PropData, pos: Vec3, rotY: number): Group => {
    const g = propToThree(p);
    g.position.set(pos[0], pos[1], pos[2]);
    g.rotation.y = rotY;
    addContourHull(g);
    rc.scene.add(g);
    return g;
  };
  const hut = ridge.byName['guardHut']!;
  const at = (a: Anchor | undefined): [Vec3, number] => [a?.pos ?? [0, 0, 0], a?.rotY ?? 0];
  const [radioPos, radioRot] = at(hut.anchors['radioAnchor']);
  place(props.deadRadio, radioPos, radioRot);
  const [cardPos] = at(hut.anchors['keycardAnchor']);
  place(props.keycard, [cardPos[0] + 0.05, cardPos[1], cardPos[2] - 0.12], 0.3);
  place(props.battery, [radioPos[0] - 0.75, radioPos[1], radioPos[2] - 0.15], 0);
  const [counterPos, counterRot] = at(ridge.byName['diner']!.anchors['counterAnchor']);
  place(props.portableRadio, [counterPos[0], counterPos[1] + 1.05, counterPos[2]], counterRot);
  const carX = -3.2, carZ = -246;
  const carRot = Math.atan2(-(0 - carX), -(-262 - carZ)); // nose (-z) toward the gate
  const carY = heightAt(terrain, carX, carZ);
  const car = place(props.car, [carX, carY, carZ], carRot);
  const packY = heightAt(terrain, 2.4, -259.5);
  place(props.pack, [2.4, packY, -259.5], 0.6);

  /* Light: a low dusk sun and sky, the hut lamp and the wrong-coloured lamp. */
  const sun = new DirectionalLight('#ffd9a8', 2.2);
  sun.position.set(-300, 80, 200);
  rc.scene.add(sun, sun.target, new HemisphereLight('#c9d2d6', '#3a3a34', 0.6));
  for (const b of ridge.buildings) for (const l of b.lights) {
    if (!l.on) continue;
    const pl = new PointLight(l.colour, l.intensity, l.rangeM, 2);
    pl.position.set(l.pos[0], l.pos[1], l.pos[2]);
    rc.scene.add(pl);
  }
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone('ridge');
  const cam = rc.camera;
  cam.far = 3000;
  const state: View = { x: -6, z: -250, yawDeg: 180, pitchDeg: 0, eyeM: 1.52, stage: 9, yM: null, lookAt: null, preset: null, hideTerrain: false, fovDeg: 70 };
  const apply = (): void => {
    let pos: Vec3;
    let yaw = state.yawDeg * Math.PI / 180, pitch = state.pitchDeg * Math.PI / 180;
    if (state.preset === 'car') {
      const e = props.car.anchors['driverEye']!;
      pos = placePoint([carX, carY, carZ], carRot, e.pos);
      yaw += carRot;
    } else {
      pos = [state.x, state.yM ?? heightAt(terrain, state.x, state.z) + state.eyeM, state.z];
    }
    if (state.lookAt) {
      const [lx, ly, lz] = state.lookAt;
      const dx = lx - pos[0], dz = lz - pos[2];
      yaw = Math.atan2(-dx, -dz);
      if (ly !== null) pitch = Math.atan2(ly - pos[1], Math.hypot(dx, dz));
    }
    cam.position.set(pos[0], pos[1], pos[2]);
    cam.rotation.order = 'YXZ';
    cam.rotation.set(pitch, yaw, 0);
    if (cam.fov !== state.fovDeg) { cam.fov = state.fovDeg; cam.updateProjectionMatrix(); ink.resize(); }
    cam.updateMatrixWorld();
    lod.update(cam);
    lod.mesh.visible = !state.hideTerrain;
    ink.stage.value = state.stage;
  };
  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();
  const keys = new Set<string>();
  addEventListener('keydown', (e) => keys.add(e.code));
  addEventListener('keyup', (e) => keys.delete(e.code));
  canvas.addEventListener('mousemove', (e) => { if (e.buttons) { state.lookAt = null; state.yawDeg -= e.movementX * 0.2; state.pitchDeg = Math.max(-80, Math.min(80, state.pitchDeg - e.movementY * 0.2)); } });
  const live = new URLSearchParams(location.search).has('live');
  let last = performance.now(), timeS = 0;
  const frame = (now: number): void => {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    timeS += dt;
    const sp = (keys.has('ShiftLeft') ? 40 : 6) * dt, yaw = state.yawDeg * Math.PI / 180;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
    if (keys.has('KeyW')) { state.x += fx * sp; state.z += fz * sp; }
    if (keys.has('KeyS')) { state.x -= fx * sp; state.z -= fz * sp; }
    if (keys.has('KeyA')) { state.x += fz * sp; state.z -= fx * sp; }
    if (keys.has('KeyD')) { state.x -= fz * sp; state.z += fx * sp; }
    apply();
    ink.render({ timeS, dt, resolve: 1 });
    if (live) requestAnimationFrame(frame);
  };
  const lab = {
    genMs, terrainMs, report: { gaps: ridge.fenceGaps.map((g) => g.center.map((v) => Math.round(v))), wrongLamp: ridge.wrongLamp, pads: terrain.pads, buildings: ridge.stats, props: Object.fromEntries(Object.values(props).map((p) => [p.name, p.stats])) },
    set(p: Partial<View>): void { Object.assign(state, { yM: null, lookAt: null, preset: null, hideTerrain: false, stage: 9, fovDeg: 70, ...p }); },
    async settle(): Promise<void> { for (let i = 0; i < 4; i++) { frame(performance.now()); await new Promise((r) => requestAnimationFrame(r)); } },
    stats: () => ({ terrain: lod.stats, render: { ...rc.renderer.info.render }, cam: new Vector3().copy(cam.position).toArray().map((v) => Math.round(v * 10) / 10) }),
    car,
  };
  (window as unknown as { __bldLab: typeof lab }).__bldLab = lab;
  requestAnimationFrame(frame);
}
main().catch((e) => { console.error(e); (window as unknown as { __ridgeLabError: string }).__ridgeLabError = String(e?.stack ?? e); });
