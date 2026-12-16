/* Development page used by tools/p1-lipsync.mjs: one character's head under the §5 ink
   pipeline, its mouth driven by a line's lip timeline (§7, §8). window.__faceLab sets the time
   along the line, or a single viseme, and reports where the mouth is on screen. Not part of
   the production build. */

import { Color, HemisphereLight, Mesh, PlaneGeometry, PointLight, Vector3 } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { addContourHull } from '../src/render/ink/gbuffer';
import { requestedPowerPreference } from '../src/boot/capability';
import { INK_TEST_ZONE } from '../src/core/tuning';
import { buildHead, visemeShape, type Character, type MouthShape } from '../src/gen/faces';
import type { VisemeKey } from '../src/audio/prosody';

const HEAD_AT = new Vector3(0, 1.6, 0);

async function main(): Promise<void> {
  const q = new URLSearchParams(location.search);
  const who = (q.get('who') ?? 'maren') as Character;
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const rc = await createRenderer(canvas, requestedPowerPreference());
  const head = await buildHead(rc.renderer, who);
  head.group.position.copy(HEAD_AT);
  rc.scene.add(head.group);
  addContourHull(head.group);

  const wall = new Mesh(new PlaneGeometry(4, 3), new MeshStandardNodeMaterial({ color: new Color('#8d8576'), roughness: 1 }));
  wall.position.set(0, 1.6, -0.6);
  rc.scene.add(wall);
  const key = new PointLight('#F2C57C', 2.2, 6, 1.6);
  key.position.set(0.55, 2.05, 0.75);
  rc.scene.add(key, new HemisphereLight('#c9c2b4', '#4a4238', 0.55));

  const cam = rc.camera;
  cam.fov = 30;
  cam.position.set(0.16, 1.585, 0.6);
  cam.lookAt(HEAD_AT.x, HEAD_AT.y - 0.015, HEAD_AT.z);

  const ink = new InkPipeline(rc.renderer, rc.scene, cam);
  ink.setZone(INK_TEST_ZONE);
  const onResize = (): void => { rc.resize(); ink.resize(); cam.updateProjectionMatrix(); };
  window.addEventListener('resize', onResize);
  onResize();

  let timeS = 0;
  const render = (): void => { ink.render({ timeS, dt: 1 / 30, resolve: 1 }); };
  const settle = async (): Promise<void> => {
    for (let i = 0; i < 3; i++) { render(); await new Promise<void>((r) => requestAnimationFrame(() => r())); }
  };
  const screenOf = (p: Vector3): { x: number; y: number } => {
    const s = p.clone().project(cam);
    return { x: (s.x + 1) / 2 * canvas.clientWidth, y: (1 - s.y) / 2 * canvas.clientHeight };
  };

  const lab = {
    report: head.report,
    /** The mouth at time t (s) along a lip timeline; returns the shape and the lip gap in mm. */
    speak(keys: VisemeKey[], t: number, durationS: number): { shape: MouthShape; gapMm: number } {
      timeS = t;
      const shape = head.speak(keys, t, durationS);
      return { shape, gapMm: head.gapFor(shape) * 1000 };
    },
    viseme(i: number): number { const s = visemeShape(i); head.setMouth(s); return head.gapFor(s) * 1000; },
    setLids(c: number): void { head.setLids(c); },
    setBrow(raise: number, furrow: number): void { head.setBrow(raise, furrow); },
    render,
    settle,
    /** The mouth's box on screen (CSS px), for measuring the opening in frames. */
    mouthBox(): { x: number; y: number; w: number; h: number } {
      const { y, z, halfW } = head.layout.mouth;
      const a = screenOf(new Vector3(-halfW * 1.1, y + 0.012, z).add(HEAD_AT));
      const b = screenOf(new Vector3(halfW * 1.1, y - 0.016, z).add(HEAD_AT));
      return { x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(b.x - a.x), h: Math.abs(b.y - a.y) };
    },
  };
  (window as unknown as Record<string, unknown>).__faceLab = lab;
  await settle();
  document.title = 'face lab ready';
}

main().catch((err: unknown) => {
  console.error('[face-lab]', err);
  document.title = 'face lab failed';
  (window as unknown as Record<string, unknown>).__faceLabError = String(err instanceof Error ? err.stack ?? err.message : err);
});
