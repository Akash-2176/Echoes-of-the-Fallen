/* Development page: the Ridge's trees and rocks on the terrain under the ink pipeline, plus a
   specimen row of the six species on flat ground (the §5 rule 1 40 px silhouette check).
   window.__vegLab lets tools place the camera and take stills. Not part of the build. */
import { DirectionalLight, HemisphereLight, Mesh, PlaneGeometry, Vector3, Group, Box3 } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { requestedPowerPreference } from '../src/boot/capability';
import { generateRidge, heightAt } from '../src/gen/terrain';
import { TerrainLod } from '../src/render/terrain-lod';
import { generateKit, vegGeometry, VegetationScatter } from '../src/render/scatter';
import { TERRAIN, TREES } from '../src/core/tuning';

type Mode = 'ridge' | 'specimen';
interface LabState {
  x: number; z: number; yawDeg: number; pitchDeg: number; eyeM: number; stage: number;
  mode: Mode; lod: 'near' | 'far'; variant: number;
}

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  const t0 = performance.now();
  const terrain = generateRidge();
  const terrainMs = performance.now() - t0;
  const kit = generateKit();
  const lod = new TerrainLod(terrain);
  rc.scene.add(lod.mesh);
  const scatter = new VegetationScatter(terrain, kit);
  rc.scene.add(scatter.group);

  /* Specimen row: every species, one variant at a time, near or far LOD, on flat ground. */
  const specimens = new Group();
  const ground = new Mesh(new PlaneGeometry(600, 600), new MeshStandardNodeMaterial({ color: TERRAIN.colours.grass, roughness: 1, metalness: 0 }));
  ground.rotation.x = -Math.PI / 2;
  specimens.add(ground);
  const spacing = 16;
  const rows: Record<'near' | 'far', Mesh[][]> = { near: [], far: [] };
  const species = [...new Set(kit.trees.map((t) => t.species))];
  for (const l of ['near', 'far'] as const) {
    species.forEach((s, i) => {
      const meshes: Mesh[] = [];
      for (const t of kit.trees.filter((k) => k.species === s)) {
        const m = new Mesh(vegGeometry(t[l]), scatter.material);
        m.position.set((i - (species.length - 1) / 2) * spacing, 0, 0);
        m.userData.noInkHull = true;
        meshes.push(m);
        specimens.add(m);
      }
      rows[l].push(meshes);
    });
  }
  rc.scene.add(specimens);

  const sun = new DirectionalLight('#ffd9a8', 2.2);
  sun.position.set(-300, 80, 200);
  rc.scene.add(sun, sun.target);
  rc.scene.add(new HemisphereLight('#c9d2d6', '#3a3a34', 0.6));
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone('ridge');
  const cam = rc.camera;
  cam.far = 3000;
  cam.updateProjectionMatrix();

  const state: LabState = { x: -10, z: -220, yawDeg: 180, pitchDeg: -2, eyeM: 1.52, stage: 9, mode: 'ridge', lod: 'near', variant: 0 };
  let placeMs = -1;
  const apply = (): void => {
    const specimen = state.mode === 'specimen';
    lod.mesh.visible = !specimen;
    scatter.group.visible = !specimen;
    specimens.visible = specimen;
    for (const l of ['near', 'far'] as const) rows[l].forEach((ms) => ms.forEach((m, v) => { m.visible = specimen && l === state.lod && v === state.variant; }));
    const y = specimen ? state.eyeM : heightAt(terrain, state.x, state.z) + state.eyeM;
    cam.position.set(state.x, y, state.z);
    cam.rotation.order = 'YXZ';
    cam.rotation.set(state.pitchDeg * Math.PI / 180, state.yawDeg * Math.PI / 180, 0);
    cam.updateMatrixWorld();
    if (!specimen) {
      lod.update(cam);
      const tp = performance.now();
      const firstTime = placeMs < 0;
      scatter.update(cam);
      if (firstTime) placeMs = performance.now() - tp;
    }
    ink.stage.value = state.stage;
  };
  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();
  const keys = new Set<string>();
  addEventListener('keydown', (e) => keys.add(e.code));
  addEventListener('keyup', (e) => keys.delete(e.code));
  canvas.addEventListener('mousemove', (e) => { if (e.buttons) { state.yawDeg -= e.movementX * 0.2; state.pitchDeg = Math.max(-80, Math.min(80, state.pitchDeg - e.movementY * 0.2)); } });
  const live = new URLSearchParams(location.search).has('live');
  let last = performance.now(), timeS = 0;
  const frame = (now: number): void => {
    const dt = Math.max(0, Math.min(0.1, (now - last) / 1000)); last = now;
    timeS += dt;
    const sp = (keys.has('ShiftLeft') ? 60 : 8) * dt;
    const yaw = state.yawDeg * Math.PI / 180;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
    if (keys.has('KeyW')) { state.x += fx * sp; state.z += fz * sp; }
    if (keys.has('KeyS')) { state.x -= fx * sp; state.z -= fz * sp; }
    if (keys.has('KeyA')) { state.x += fz * sp; state.z -= fx * sp; }
    if (keys.has('KeyD')) { state.x -= fz * sp; state.z += fx * sp; }
    apply();
    ink.render({ timeS, dt, resolve: 1 });
    if (live) requestAnimationFrame(frame);
  };
  /* Screen rectangles (CSS px) of the visible specimens, for silhouette crops. */
  const specimenBoxes = (): Array<{ species: string; x: number; y: number; w: number; h: number }> => {
    const out: Array<{ species: string; x: number; y: number; w: number; h: number }> = [];
    const w = canvas.clientWidth, h = canvas.clientHeight;
    rows[state.lod].forEach((ms, i) => {
      const m = ms[state.variant]!;
      const box = new Box3().setFromObject(m);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (let k = 0; k < 8; k++) {
        const v = new Vector3(k & 1 ? box.max.x : box.min.x, k & 2 ? box.max.y : Math.max(0, box.min.y), k & 4 ? box.max.z : box.min.z).project(cam);
        const px = (v.x * 0.5 + 0.5) * w, py = (-v.y * 0.5 + 0.5) * h;
        x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);
      }
      out.push({ species: species[i]!, x: x0, y: y0, w: x1 - x0, h: y1 - y0 });
    });
    return out;
  };
  const lab = {
    genMs: { terrain: terrainMs, trees: kit.genMs.trees, rocks: kit.genMs.rocks, get placeFirstView() { return placeMs; } },
    report: {
      trees: kit.trees.map((t) => ({ species: t.species, variant: t.variant, heightM: +t.heightM.toFixed(2), crownRadiusM: +t.crownRadiusM.toFixed(2), ...t.stats, ms: +t.stats.ms.toFixed(1) })),
      rocks: kit.rocks.map((r) => ({ cls: r.cls, variant: r.variant, ...r.stats, ms: +r.stats.ms.toFixed(1) })),
      sprayTris: TREES.sprayTris,
    },
    set(p: Partial<LabState>): void { Object.assign(state, p); },
    async settle(): Promise<void> { for (let i = 0; i < 3; i++) { frame(performance.now()); await new Promise((r) => requestAnimationFrame(r)); } },
    stats: () => ({ scatter: { ...scatter.stats }, terrain: lod.stats, info: { ...rc.renderer.info.render } }),
    specimenBoxes,
    pos: () => new Vector3().copy(cam.position),
  };
  (window as unknown as { __vegLab: typeof lab }).__vegLab = lab;
  requestAnimationFrame(frame);
}
main().catch((e) => { console.error(e); (window as unknown as { __ridgeLabError: string }).__ridgeLabError = String(e?.stack ?? e); });
