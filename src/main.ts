/* Boot (§10 "Start-up sequence"): capability check, consent form within 2 s, renderer and save
   store opened behind it. Signing unlocks audio, requests fullscreen, keyboard lock and pointer
   lock, writes the new-game autosave, and starts the frame loop. */

import { quickCheck, fullCheck, requestedPowerPreference, type CapabilityReport } from './boot/capability';
import { HERSHEY_ACKNOWLEDGEMENT } from './text/hershey-data';
import { mountConsentForm, type ConsentSettings } from './boot/consent-form';
import { showUnsupported } from './boot/unsupported';
import { AudioEngine } from './audio/engine';
import { World } from './core/ecs';
import { FixedClock } from './core/time';
import { UI_INK } from './core/tuning';
import type { RenderContext } from './render/renderer';
import type { RenderSystem } from './render/render-system';
import { InputSystem } from './systems/input';
import { enterImmersion, lockPointer, type ImmersionReport } from './systems/immersion/immersion-mode';
import { SaveStore, newGameSave, type SaveData } from './systems/save';
import { drawText } from './text/hershey-render';

const AUTOSAVE_SLOT = 'auto';

interface GpuStack {
  rc: RenderContext;
  makeRenderSystem: (rc: RenderContext) => RenderSystem;
}

/** Boot facts, readable by the automated evidence run (tools/p0-evidence.mjs). */
interface BootState {
  firstFrameMs?: number;
  capability?: CapabilityReport;
  renderer?: { backend: 'webgpu'; adapter: CapabilityReport['adapter'] };
  storedConsent?: Partial<ConsentSettings> | null;
  loadedSave?: SaveData | null;
  saveError?: string;
  signed?: boolean;
  audio?: string;
  immersion?: ImmersionReport;
  running?: boolean;
  frameStats?: () => { frames: number; meanMs: number; p95Ms: number };
  hitAreas?: () => unknown;
  /** Licence acknowledgements that must travel with bundled data (Hershey use restriction). */
  credits: { hershey: string };
  errors: string[];
}
const boot: BootState = { errors: [], credits: { hershey: HERSHEY_ACKNOWLEDGEMENT } };
(window as unknown as { __echoesBoot: BootState }).__echoesBoot = boot;

function el<T extends HTMLElement>(id: string): T {
  const e = document.getElementById(id);
  if (!e) throw new Error(`missing #${id}`);
  return e as T;
}

function main(): void {
  const ink = el<HTMLCanvasElement>('ink');
  const gpuCanvas = el<HTMLCanvasElement>('gpu');
  const form = el<HTMLFormElement>('consent');
  const live = el<HTMLElement>('live');

  const quick = quickCheck();
  if (quick.problems.length > 0) {
    showUnsupported(ink, live, quick.problems);
    requestAnimationFrame(() => { boot.firstFrameMs = performance.now(); });
    return;
  }

  /* Started now, finished behind the form. */
  const storeP: Promise<SaveStore | null> = SaveStore.open().catch((err: unknown) => {
    boot.saveError = String(err);
    return null;
  });
  /* three.js lives in a lazy chunk, so the consent form never waits for it to download or parse. */
  const power = requestedPowerPreference();
  const gpuP: Promise<GpuStack> = fullCheck(navigator, power).then(async (report) => {
    boot.capability = report;
    if (!report.ok) throw report;
    const [{ createRenderer }, { RenderSystem }] = await Promise.all([
      import('./render/renderer'),
      import('./render/render-system'),
    ]);
    const rc = await createRenderer(gpuCanvas, power);
    boot.renderer = { backend: 'webgpu', adapter: report.adapter };
    return { rc, makeRenderSystem: (c: RenderContext) => new RenderSystem(c) };
  });
  const audio = new AudioEngine();

  const consent = mountConsentForm({
    canvas: ink,
    form,
    onFirstFrame: (ms) => { boot.firstFrameMs = ms; },
    onSign: (settings) => {
      /* Everything that needs the click's user activation happens before the first await. */
      const audioP = audio.unlock();
      const immersionP = settings.immersion
        ? enterImmersion(gpuCanvas)
        : Promise.resolve<ImmersionReport>({ fullscreen: false, keyboardLock: false, pointerLock: 'none', notes: ['immersion mode off'] });
      void afterSign(settings, audioP, immersionP);
    },
  });
  boot.hitAreas = () => consent.hitAreas();

  void storeP.then(async (store) => {
    if (!store) return;
    try {
      const stored = await store.readMeta<Partial<ConsentSettings>>('consent');
      boot.storedConsent = stored;
      if (stored) consent.applyStored(stored);
      boot.loadedSave = await store.readSave(AUTOSAVE_SLOT);
    } catch (err) {
      boot.saveError = err instanceof Error ? err.message : String(err);
    }
  });

  gpuP.catch((err: unknown) => {
    const problems = isReport(err) ? err.problems : [err instanceof Error ? err.message : String(err)];
    boot.errors.push(...problems);
    consent.destroy();
    showUnsupported(ink, live, problems);
  });

  async function afterSign(settings: ConsentSettings, audioP: Promise<boolean>, immersionP: Promise<ImmersionReport>): Promise<void> {
    boot.signed = true;
    const store = await storeP;
    if (store) {
      try {
        await store.writeMeta('consent', settings);
        const existing = await store.readSave(AUTOSAVE_SLOT);
        if (!existing) await store.writeSave(AUTOSAVE_SLOT, newGameSave());
        boot.loadedSave = await store.readSave(AUTOSAVE_SLOT);
      } catch (err) {
        boot.saveError = err instanceof Error ? err.message : String(err);
      }
    }
    boot.audio = (await audioP) ? 'running' : audio.state;
    boot.immersion = await immersionP;
    let gpu: GpuStack;
    try {
      gpu = await gpuP;
    } catch {
      return; /* the unsupported page is already showing */
    }
    await consent.signatureWritten();
    consent.destroy();
    start(gpu, settings);
  }

  function start(gpu: GpuStack, settings: ConsentSettings): void {
    const { rc } = gpu;
    const world = new World();
    const input = new InputSystem(gpuCanvas, world.events);
    const render = gpu.makeRenderSystem(rc);
    world.addSystem(render);
    world.addSystem(input);
    boot.frameStats = () => render.stats();
    window.addEventListener('resize', rc.resize);

    /* If the browser refused pointer lock in the Sign gesture, the next click on the game asks again. */
    ink.style.pointerEvents = 'none';
    gpuCanvas.addEventListener('click', () => {
      if (settings.immersion && document.pointerLockElement !== gpuCanvas) void lockPointer(gpuCanvas);
    });

    drawFoundationNote(ink, boot.renderer?.adapter ?? null);
    const clock = new FixedClock();
    const loop = (now: number): void => {
      const t = clock.tick(now);
      world.frame(t.steps, clock.fixedDt, t.frameDt);
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop);
    boot.running = true;
  }
}

function isReport(x: unknown): x is CapabilityReport {
  return typeof x === 'object' && x !== null && 'problems' in x && Array.isArray((x as CapabilityReport).problems);
}

/** The foundation build ends after the form: say so plainly, in ink, over the WebGPU frame. */
function drawFoundationNote(ink: HTMLCanvasElement, adapter: CapabilityReport['adapter']): void {
  const ctx = ink.getContext('2d');
  if (!ctx) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.clearRect(0, 0, ink.width, ink.height);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  const size = 12;
  const x = 28;
  let y = window.innerHeight - 64;
  const lines = [
    'P0 FOUNDATION BUILD',
    `WebGPU renderer running on ${adapter ? `${adapter.vendor} ${adapter.architecture}` : 'an unknown adapter'}.`,
    'The road to Ashmoor (Level 1) is built in phase P2.',
  ];
  for (const [i, line] of lines.entries()) {
    drawText(ctx, 'simplex', line, x, y, size, { color: UI_INK, weight: i === 0 ? 1.8 : 1.2, seed: `note-${i}` });
    y += size * 1.9;
  }
}

try {
  main();
} catch (err) {
  boot.errors.push(String(err));
  console.error('[echoes] boot failed', err);
}
