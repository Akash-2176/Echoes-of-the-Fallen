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
import { FACE, INK_TEST_ZONE } from '../src/core/tuning';
import { VoiceEngine } from '../src/audio/engine';
import { p1Line } from '../src/audio/voices';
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
  if (q.has('live')) startLive(head, render, (t) => { timeS = t; }, who);
}

/* ?live: click to hear a line synthesized live by the Klatt AudioWorklet, with the mouth driven
   from the audio clock. The evidence tools never pass it. */
const LIVE_LINES: { key: string; id: string; who: Character }[] = [
  { key: '1', id: 'maren-let-me-out', who: 'maren' },
  { key: '2', id: 'echo-let-me-out', who: 'maren' },
  { key: '3', id: 'thomas-hum', who: 'thomas' },
  { key: '4', id: 'tess-light-low', who: 'tess' },
  { key: '5', id: 'carl-are-you-real', who: 'carl' },
  { key: '6', id: 'vorne-tape-cathedral', who: 'vorne' },
];

function startLive(head: Awaited<ReturnType<typeof buildHead>>, render: () => void, setTime: (t: number) => void, who: Character): void {
  const q = new URLSearchParams(location.search);
  const line = LIVE_LINES.find((l) => l.id === q.get('line')) ?? LIVE_LINES.find((l) => l.who === who) ?? LIVE_LINES[0]!;
  const help = document.createElement('div');
  help.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:5;font:13px/1.5 monospace;color:#ECE5D3;background:rgba(17,20,23,.78);padding:8px 12px;border-radius:4px;white-space:pre';
  help.textContent = `FACE LAB (development page)   ${who}: ${line.id}
click or Space: speak the line (live Klatt synthesis, no audio file)
${LIVE_LINES.map((l) => `${l.key} ${l.id}`).join('   ')}`;
  document.body.appendChild(help);
  let ctx: AudioContext | null = null;
  let engine: VoiceEngine | null = null;
  let speaking: { keys: VisemeKey[]; start: number; dur: number } | null = null;
  let blinkAt = 2;
  const speak = async (): Promise<void> => {
    ctx ??= new AudioContext({ latencyHint: 'interactive' });
    await ctx.resume();
    engine ??= await VoiceEngine.create(ctx, ctx.destination);
    const { job, speech } = p1Line(line.id);
    speaking = { keys: speech.visemes, start: ctx.currentTime + (ctx.outputLatency || 0) + ctx.baseLatency, dur: speech.durationS };
    void engine.play(job);
  };
  window.addEventListener('pointerdown', () => { void speak(); });
  window.addEventListener('keydown', (e) => {
    if (e.key === ' ') { e.preventDefault(); void speak(); return; }
    const pick = LIVE_LINES.find((l) => l.key === e.key);
    if (pick) location.search = `?live&who=${pick.who}&line=${pick.id}`;
  });
  const t0 = performance.now();
  const loop = (now: number): void => {
    const t = (now - t0) / 1000;
    setTime(t);
    if (speaking && ctx) head.speak(speaking.keys, ctx.currentTime - speaking.start, speaking.dur);
    /* A blink every few seconds, so the face is alive between lines. */
    const sinceBlink = t - blinkAt;
    head.setLids(sinceBlink > 0 && sinceBlink < FACE.blinkS ? Math.sin((sinceBlink / FACE.blinkS) * Math.PI) : 0);
    if (sinceBlink > FACE.blinkS) blinkAt = t + 2.5 + (Math.sin(t * 7.3) + 1) * 1.5;
    render();
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}

main().catch((err: unknown) => {
  console.error('[face-lab]', err);
  document.title = 'face lab failed';
  (window as unknown as Record<string, unknown>).__faceLabError = String(err instanceof Error ? err.stack ?? err.message : err);
});
