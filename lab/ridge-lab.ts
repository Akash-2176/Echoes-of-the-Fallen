/* Development page: the Ridge's generators under the ink pipeline, with a free camera.
   window.__ridgeLab lets tools place the camera and take stills. Not part of the build. */
import { PCFShadowMap, Vector3 } from 'three';
import { RidgeSky, InkRain, rainForDread } from '../src/render/weather';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { requestedPowerPreference } from '../src/boot/capability';
import { generateRidge, heightAt } from '../src/gen/terrain';
import { TerrainLod } from '../src/render/terrain-lod';
import { LakeWater } from '../src/render/water';

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  const t0 = performance.now();
  const terrain = generateRidge();
  const genMs = performance.now() - t0;
  const lod = new TerrainLod(terrain);
  rc.scene.add(lod.mesh);
  rc.renderer.shadowMap.enabled = true;
  rc.renderer.shadowMap.type = PCFShadowMap;
  const sky = new RidgeSky(rc.scene);
  const rain = new InkRain(rc.scene);
  const lake = new LakeWater(rc.scene);
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone((new URLSearchParams(location.search).get('zone') ?? 'ridge') as 'ridge');
  const cam = rc.camera;
  cam.far = 3000;
  const state = { x: -10, z: -220, yawDeg: 180, pitchDeg: -2, eyeM: 1.52, t: 0, stage: 9, hide: false, far: 3000, duskS: 0, dread: 0 };
  const apply = (): void => {
    const y = heightAt(terrain, state.x, state.z) + state.eyeM;
    cam.position.set(state.x, y, state.z);
    cam.rotation.order = 'YXZ';
    cam.rotation.set(state.pitchDeg * Math.PI / 180, state.yawDeg * Math.PI / 180, 0);
    cam.updateMatrixWorld();
    lod.update(cam);
    ink.stage.value = state.stage;
    lod.mesh.visible = !state.hide;
    sky.update(state.duskS, ink, cam.position);
    rain.update(state.t, cam, rainForDread(state.dread));
    lake.update(state.t, rainForDread(state.dread));
    if (cam.far !== state.far) { cam.far = state.far; cam.updateProjectionMatrix(); }
  };
  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();
  const keys = new Set<string>();
  addEventListener('keydown', (e) => keys.add(e.code));
  addEventListener('keyup', (e) => keys.delete(e.code));
  canvas.addEventListener('mousemove', (e) => { if (e.buttons) { state.yawDeg -= e.movementX * 0.2; state.pitchDeg = Math.max(-80, Math.min(80, state.pitchDeg - e.movementY * 0.2)); } });
  const live = new URLSearchParams(location.search).has('live');
  let last = performance.now();
  const frame = (now: number): void => {
    const dt = Math.max(0, Math.min(0.1, (now - last) / 1000)); last = now;
    state.t += dt;
    const sp = (keys.has('ShiftLeft') ? 60 : 8) * dt;
    const yaw = state.yawDeg * Math.PI / 180;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
    if (keys.has('KeyW')) { state.x += fx * sp; state.z += fz * sp; }
    if (keys.has('KeyS')) { state.x -= fx * sp; state.z -= fz * sp; }
    if (keys.has('KeyA')) { state.x += fz * sp; state.z -= fx * sp; }
    if (keys.has('KeyD')) { state.x -= fz * sp; state.z += fx * sp; }
    if (keys.has('KeyE')) state.eyeM += 20 * dt;
    if (keys.has('KeyQ')) state.eyeM = Math.max(1.52, state.eyeM - 20 * dt);
    apply();
    ink.render({ timeS: state.t, dt, resolve: 1 });
    if (live) requestAnimationFrame(frame);
  };
  const lab = {
    genMs, report: terrain.report,
    set(p: Partial<typeof state>): void { Object.assign(state, p); },
    async settle(): Promise<void> { for (let i = 0; i < 3; i++) { frame(performance.now()); await new Promise((r) => requestAnimationFrame(r)); } },
    stats: () => ({ ...lod.stats, info: rc.renderer.info.render }),
    pos: () => new Vector3().copy(cam.position),
    ink,
  };
  (window as unknown as { __ridgeLab: typeof lab }).__ridgeLab = lab;
  requestAnimationFrame(frame);
}
main().catch((e) => { console.error(e); (window as unknown as { __ridgeLabError: string }).__ridgeLabError = String(e?.stack ?? e); });
