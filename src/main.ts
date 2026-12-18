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
import { FRAME_WINDOW, RIDGE_CAMERA_FAR_M } from './core/tuning';
import type { RenderContext } from './render/renderer';
import { InputSystem } from './systems/input';
import { enterImmersion, lockPointer, type ImmersionReport } from './systems/immersion/immersion-mode';
import { SaveStore, newGameSave, type SaveData } from './systems/save';
import { generateRidgeInWorker, type TerrainResult } from './gen/world-client';

const AUTOSAVE_SLOT = 'auto';

interface GpuStack {
  rc: RenderContext;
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
  generation?: { terrainMs: number; workerMs: number; cached: boolean };
  levelSetupMs?: number;
  firstPlayableMs?: number;
  renderInfo?: () => unknown;
  /** Level 1, for the automated evidence run (tools/p2-evidence.mjs). */
  gate?: import('./levels/gate').GateLevel;
  /** Levels 2 and 3, once built (tools/p3-evidence.mjs). */
  facility?: import('./levels/facility').FacilityLevel;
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
  const ink2d = ink;
  const gpuCanvas = el<HTMLCanvasElement>('gpu');
  const form = el<HTMLFormElement>('consent');
  const live = el<HTMLElement>('live');

  const quick = quickCheck();
  if (quick.problems.length > 0) {
    showUnsupported(ink, live, quick.problems);
    requestAnimationFrame(() => { boot.firstFrameMs = performance.now(); });
    return;
  }

  /* §10: generation runs in a worker behind the consent form. */
  const terrainP: Promise<TerrainResult> = generateRidgeInWorker();
  const tGen = performance.now();
  void terrainP.then((r) => { boot.generation = { terrainMs: performance.now() - tGen, workerMs: r.workerMs, cached: r.cached }; }, (err: unknown) => { boot.errors.push(`generation: ${String(err)}`); });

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
    const { createRenderer } = await import('./render/renderer');
    const rc = await createRenderer(gpuCanvas, power);
    boot.renderer = { backend: 'webgpu', adapter: report.adapter };
    return { rc };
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
    /* Level 1 builds while the signature is still being written; the loop starts when both are done. */
    const formDone = consent.signatureWritten().then(() => consent.destroy());
    start(gpu, settings, boot.loadedSave ?? newGameSave(), store, formDone);
  }

  function start(gpu: GpuStack, settings: ConsentSettings, save: SaveData, store: SaveStore | null, formDone: Promise<void>): void {
    const { rc } = gpu;
    const world = new World();
    const input = new InputSystem(gpuCanvas, world.events);
    world.addSystem(input);
    ink2d.style.pointerEvents = 'none';
    const ctx = audio.context, out = audio.output;
    void (async () => {
      const [{ InkPipeline }, { GateLevel }] = await Promise.all([import('./render/ink/pipeline'), import('./levels/gate')]);
      const { terrain } = await terrainP;
      rc.renderer.shadowMap.enabled = true;
      const ink = new InkPipeline(rc.renderer, rc.scene, rc.camera);
      rc.camera.far = RIDGE_CAMERA_FAR_M;
      rc.camera.updateProjectionMatrix();
      const onResize = (): void => { rc.resize(); ink.resize(); };
      window.addEventListener('resize', onResize);
      onResize();
      const tLevel = performance.now();
      const gate = await GateLevel.create({
        renderer: rc.renderer, scene: rc.scene, camera: rc.camera, ink, terrain, world, input,
        hudCanvas: ink2d, live, audio: ctx && out ? { ctx, out } : null, store, save, haptics: settings.haptics,
      });
      boot.levelSetupMs = performance.now() - tLevel;
      await formDone;
      world.events.on('level:error', (e) => boot.errors.push(`level: ${e.message}`));
      boot.gate = gate;
      /* The facility builds behind Level 1 (its cast in a worker); the door leads into it. */
      const inside = save.level === 'labs' || save.level === 'wards';
      if (inside) gate.resumeInside();
      const facP = gate.ready.then(async () => {
        const { FacilityLevel } = await import('./levels/facility');
        const f = await FacilityLevel.create(gate, { hauntedTab: settings.hauntedTab });
        boot.facility = f;
        return f;
      });
      gate.onDoor = () => { void facP.then((f) => f.enter()); };
      if (inside) void facP.then((f) => f.resume());
      facP.catch((err: unknown) => boot.errors.push(`facility: ${err instanceof Error ? err.stack ?? err.message : String(err)}`));

      /* If the browser refused pointer lock in the Sign gesture, the next click on the game asks again. */
      ink.resize();
      gpuCanvas.addEventListener('click', () => {
        if (settings.immersion && document.pointerLockElement !== gpuCanvas) void lockPointer(gpuCanvas);
      });
      const frames = new Float32Array(FRAME_WINDOW);
      let count = 0, last = 0;
      boot.frameStats = () => {
        const n = Math.min(count, FRAME_WINDOW);
        if (n === 0) return { frames: 0, meanMs: 0, p95Ms: 0 };
        const arr = Array.from(frames.subarray(0, n)).sort((a, b) => a - b);
        return { frames: count, meanMs: arr.reduce((a, b) => a + b, 0) / n, p95Ms: arr[Math.min(n - 1, Math.floor(n * 0.95))] ?? 0 };
      };
      boot.renderInfo = () => ({ ...rc.renderer.info.render, memory: { ...rc.renderer.info.memory } });
      const clock = new FixedClock();
      const loop = (now: number): void => {
        if (last > 0) frames[count++ % FRAME_WINDOW] = now - last;
        last = now;
        const t = clock.tick(now);
        world.frame(t.steps, clock.fixedDt, t.frameDt);
        requestAnimationFrame(loop);
      };
      requestAnimationFrame(loop);
      boot.running = true;
      boot.firstPlayableMs = performance.now();
    })().catch((err: unknown) => {
      boot.errors.push(`level: ${err instanceof Error ? err.stack ?? err.message : String(err)}`);
      console.error('[echoes] Level 1 failed to start', err);
    });

  }
}

function isReport(x: unknown): x is CapabilityReport {
  return typeof x === 'object' && x !== null && 'problems' in x && Array.isArray((x as CapabilityReport).problems);
}

try {
  main();
} catch (err) {
  boot.errors.push(String(err));
  console.error('[echoes] boot failed', err);
}
