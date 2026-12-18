/* Development page used by tools/p1-ink.mjs: the §5 ink pipeline on the P1 test scene.
   window.__inkLab drives it deterministically (time, stage, mode, yaw) so the evidence tool can
   take stills, step frames for the boil video, render the hatching rotation pair and measure
   frame times. Not part of the production build. */

import { PCFShadowMap, Vector3 } from 'three';
import { createRenderer } from '../src/render/renderer';
import { InkPipeline } from '../src/render/ink/pipeline';
import { buildWardRoom } from '../src/levels/wards';
import { LivePage, MAREN_JOURNAL_P1, attachPagePointer } from '../src/text/documents';
import { requestedPowerPreference } from '../src/boot/capability';
import { ACCENT_KIND, INK_TEST_ZONE } from '../src/core/tuning';
import { buildAngel } from '../src/gen/characters';

export type InkMode = 'default' | 'viewfinder' | 'echo' | 'lowResolve';

interface LabState {
  stage: number;
  mode: InkMode;
  yawDeg: number;
  pitchDeg: number;
  timeS: number;
  debugView: number;
  /** Evidence control: hatching pinned to the camera instead of the world. */
  hatchScreenSpace: number;
  /** Reduced motion (§16): boil frozen. */
  reducedMotion: boolean;
  /** Eye position; defaults to the room view. */
  eye: [number, number, number];
}

async function main(): Promise<void> {
  const canvas = document.getElementById('gpu') as HTMLCanvasElement;
  const power = requestedPowerPreference();
  const rc = await createRenderer(canvas, power, { trackTimestamp: new URLSearchParams(location.search).has('timestamps') });
  rc.renderer.shadowMap.enabled = true;
  rc.renderer.shadowMap.type = PCFShadowMap;
  const figure = await buildAngel(rc.renderer);
  const page = new LivePage(MAREN_JOURNAL_P1);
  const scene = buildWardRoom(rc.scene, figure.mesh, page);
  if (scene.notebook) attachPagePointer(canvas, rc.camera, scene.notebook.rightPage, page);
  const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
  ink.setZone(INK_TEST_ZONE);
  ink.bleed.position.value.copy(scene.echoAt);
  ink.bleed.setAccent(ACCENT_KIND);

  const state: LabState = { stage: 9, mode: 'default', yawDeg: 22, pitchDeg: -6, timeS: 0, debugView: 0, hatchScreenSpace: 0, reducedMotion: false, eye: [2.1, 1.52, 2.0] };
  const eye = new Vector3();

  const apply = (): void => {
    const cam = rc.camera;
    cam.position.copy(eye.fromArray(state.eye));
    cam.rotation.order = 'YXZ';
    cam.rotation.set((state.pitchDeg * Math.PI) / 180, (state.yawDeg * Math.PI) / 180, 0);
    cam.updateMatrixWorld();
    ink.stage.value = state.stage;
    ink.debugView.value = state.debugView;
    ink.hatching.screenSpaceControl.value = state.hatchScreenSpace;
    ink.setReducedMotion(state.reducedMotion);
    ink.bleed.strength.value = state.mode === 'echo' ? 1 : 0;
    ink.viewfinder.snap(state.mode === 'viewfinder');
  };
  const resolveFor = (m: InkMode): number => (m === 'lowResolve' ? 0.08 : 1);

  const renderOnce = (dt = 1 / 60): void => {
    apply();
    ink.render({ timeS: state.timeS, dt, resolve: resolveFor(state.mode) });
  };

  const onResize = (): void => { rc.resize(); ink.resize(); };
  window.addEventListener('resize', onResize);
  onResize();

  /** Frame times over n real frames (requestAnimationFrame), with GPU time when the adapter
      offers timestamp queries. */
  const frameTimes = async (n: number): Promise<{ cpuMs: number[]; intervalsMs: number[]; gpuMs: number[] }> => {
    const cpuMs: number[] = [], intervalsMs: number[] = [], gpuMs: number[] = [];
    let last = 0;
    const t0 = performance.now();
    for (let i = 0; i < n; i++) {
      await new Promise<void>((r) => requestAnimationFrame(() => r()));
      const now = performance.now();
      if (last) intervalsMs.push(now - last);
      last = now;
      state.timeS = (now - t0) / 1000;
      const a = performance.now();
      renderOnce();
      cpuMs.push(performance.now() - a);
      const r = rc.renderer as unknown as { hasFeature(f: string): boolean; resolveTimestampsAsync(t?: string): Promise<number | undefined>; info: { render: { timestamp: number } } };
      if (r.hasFeature('timestamp-query')) {
        await r.resolveTimestampsAsync('render');
        gpuMs.push(r.info.render.timestamp);
      }
    }
    return { cpuMs, intervalsMs, gpuMs };
  };

  const adapter = await navigator.gpu.requestAdapter(power ? { powerPreference: power } : undefined);
  const lab = {
    set(p: Partial<LabState>): void { Object.assign(state, p); },
    render(): void { renderOnce(); },
    async settle(): Promise<void> {
      /* Two frames so shadow maps and lazily built pipelines are in place before a still. */
      for (let i = 0; i < 3; i++) { renderOnce(); await new Promise<void>((r) => requestAnimationFrame(() => r())); }
    },
    frameTimes,
    camera(): { fov: number; aspect: number; near: number; far: number; width: number; height: number } {
      const c = rc.camera;
      return { fov: c.fov, aspect: c.aspect, near: c.near, far: c.far, width: canvas.width, height: canvas.height };
    },
    adapter: adapter ? { vendor: adapter.info.vendor, architecture: adapter.info.architecture, description: adapter.info.description } : null,
    figure: figure.report,
    page: {
      mode: page.mode,
      writeDuration: page.writeDuration,
      setWrite: (s: number): void => page.setWriteProgress(s),
      text: (): string => page.plainText(),
      selected: (): string => page.selectedText(),
      paints: (): number => page.paintCount,
      find: (q: string): boolean => { getSelection()?.removeAllRanges(); return (window as unknown as { find(s: string): boolean }).find(q); },
      clearSelection: (): void => { getSelection()?.removeAllRanges(); },
      /** Screen position (CSS px) of a point on the page given as page fractions (0..1, top left). */
      screenOf: (fx: number, fy: number): { x: number; y: number } | null => {
        if (!scene.notebook) return null;
        const m = scene.notebook.rightPage;
        m.updateWorldMatrix(true, false);
        const w = scene.notebook.userData.pageW as number, h = scene.notebook.userData.pageH as number;
        const p = new Vector3((fx - 0.5) * w, (0.5 - fy) * h, 0).applyMatrix4(m.matrixWorld).project(rc.camera);
        return { x: (p.x + 1) / 2 * canvas.clientWidth, y: (1 - p.y) / 2 * canvas.clientHeight };
      },
      /** A word's box as page fractions (top left origin), for picking drag targets. */
      wordBox: (word: string): { fx: number; fy: number; fw: number; fh: number } | null => {
        const el = [...page.article.querySelectorAll('span:not(.l)')].find((s) => s.textContent === word);
        if (!el) return null;
        const r = el.getBoundingClientRect();
        const a = page.article.getBoundingClientRect();
        return { fx: (r.left - a.left) / page.widthCss, fy: (r.top - a.top) / page.heightCss, fw: r.width / page.widthCss, fh: r.height / page.heightCss };
      },
    },
    errors: [] as string[],
  };
  (window as unknown as Record<string, unknown>).__inkLab = lab;
  await lab.settle();
  document.title = 'ink lab ready';
  if (new URLSearchParams(location.search).has('live')) startLive(lab, state);
}

/* ?live: a hand-driven view for people checking progress. The evidence tools never pass it. */
function startLive(lab: { render(): void; set(p: Partial<LabState>): void }, state: LabState): void {
  const views: Record<string, Partial<LabState>> = {
    r: { eye: [2.1, 1.52, 2.0], yawDeg: 22, pitchDeg: -6 },
    a: { eye: [1.55, 1.45, 0.35], yawDeg: 12, pitchDeg: -4 },
    w: { eye: [0.2, 1.6, 0.9], yawDeg: 75, pitchDeg: 4 },
    j: { eye: [-2.06, 0.93, 0.33], yawDeg: 26.6, pitchDeg: -44.4 },
  };
  const modes: Record<string, InkMode> = { '1': 'default', '2': 'viewfinder', '3': 'echo', '4': 'lowResolve' };
  const help = document.createElement('div');
  help.style.cssText = 'position:fixed;left:12px;bottom:12px;z-index:5;font:13px/1.5 monospace;color:#ECE5D3;background:rgba(17,20,23,.78);padding:8px 12px;border-radius:4px;pointer-events:none;white-space:pre';
  const show = (): void => { help.textContent = `INK LAB (development page)   mode: ${state.mode}
1 default  2 viewfinder  3 Echo bleed  4 low Resolve
R room  A Angel  W trace wall  J journal (drag to select, Ctrl+F to find)
arrows turn   M reduced motion: ${state.reducedMotion ? 'on' : 'off'}   H hide this`; };
  document.body.appendChild(help);
  show();
  window.addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    if (e.ctrlKey || e.metaKey) return;
    if (modes[k]) state.mode = modes[k]!;
    else if (views[k]) Object.assign(state, views[k]);
    else if (k === 'arrowleft') state.yawDeg += 3;
    else if (k === 'arrowright') state.yawDeg -= 3;
    else if (k === 'arrowup') state.pitchDeg = Math.min(80, state.pitchDeg + 3);
    else if (k === 'arrowdown') state.pitchDeg = Math.max(-80, state.pitchDeg - 3);
    else if (k === 'm') state.reducedMotion = !state.reducedMotion;
    else if (k === 'h') help.hidden = !help.hidden;
    else return;
    e.preventDefault();
    show();
  });
  const t0 = performance.now();
  const loop = (now: number): void => {
    state.timeS = (now - t0) / 1000;
    lab.render();
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
}

main().catch((err: unknown) => {
  console.error('[ink-lab]', err);
  document.title = 'ink lab failed';
  (window as unknown as Record<string, unknown>).__inkLabError = String(err instanceof Error ? err.stack ?? err.message : err);
});
