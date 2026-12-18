/* P2 Shadow Walker evidence: drives lab/walkers.html through window.__walkerLab.
   usage: node evidence/p2/walkers/capture.mjs [base url]   (default http://localhost:5185)
   Writes into this folder: silhouette stills and their 40 px versions, the walking sequence
   (frames, a strip and a webm when ffmpeg is present), the navmesh overlay, a scripted
   state-machine trace and the measured numbers (report.json). */
import puppeteer from 'puppeteer-core';
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync, rmSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const OUT = dirname(fileURLToPath(import.meta.url));
const base = process.argv[2] ?? 'http://localhost:5185';
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, defaultViewport: { width: 1280, height: 720 }, args: ['--no-first-run'] });
const page = await browser.newPage();
const consoleLines = [];
page.on('console', (m) => { const t = m.text(); if (!t.startsWith('[vite]')) consoleLines.push(t.slice(0, 300)); });
page.on('pageerror', (e) => consoleLines.push('pageerror: ' + e.message));
await page.goto(`${base}/lab/walkers.html`, { waitUntil: 'load' });
await page.waitForFunction('window.__walkerLab || window.__ridgeLabError', { timeout: 180000 });
const err = await page.evaluate('window.__ridgeLabError');
if (err) { console.log('ERR', err); await browser.close(); process.exit(1); }

const lab = (fn, ...args) => page.evaluate(fn, ...args);
const set = (v) => lab((v) => window.__walkerLab.set(v), v);
const settle = () => lab(() => window.__walkerLab.settle());
const step = (s) => lab((s) => window.__walkerLab.step(s), s);
const shot = async (name) => { await page.screenshot({ path: join(OUT, name) }); return join(OUT, name); };
const ffmpeg = (args) => { try { execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...args]); return true; } catch { return false; } };
const report = { lab: await lab(() => ({ genMs: window.__walkerLab.genMs, ...window.__walkerLab.report })) };

/* ---------- 1. Silhouette stills (posed by hand) and the 40 px test ---------- */
const poses = [
  ['walk', { gait: 'walk', phase: 0.15, t: 0, yawDeg: 90 }],
  ['stalk', { gait: 'stalk', phase: 0.3, t: 0.25, yawDeg: 90 }],
  ['flee', { gait: 'flee', phase: 0.35, t: 0.5, yawDeg: 60 }],
  ['idle', { gait: 'idle', phase: 0, t: 1, yawDeg: 20 }],
];
for (const stage of [9, 1]) {
  for (const [name, p] of poses) {
    await set({ camera: 'follow', showcase: { ...p, x: 0, z: -380 }, yawDeg: 0, followDistM: 6, eyeM: 0.6, followSide: 0.2, night: 0.3, stage, overlay: false });
    await settle();
    const file = await shot(`silhouette-${name}${stage === 1 ? '-stage1' : ''}.png`);
    if (stage === 9) {
      /* The figure fills about 300 of 720 px here; 40 px tall means 0.133 of that crop. */
      ffmpeg(['-i', file, '-vf', 'crop=400:400:440:160,scale=54:54:flags=area', join(OUT, `silhouette-${name}-40px.png`)]);
      ffmpeg(['-i', join(OUT, `silhouette-${name}-40px.png`), '-vf', 'scale=432:432:flags=neighbor', join(OUT, `silhouette-${name}-40px-zoom.png`)]);
    }
  }
}
ffmpeg(['-i', join(OUT, 'silhouette-walk.png'), '-i', join(OUT, 'silhouette-stalk.png'), '-i', join(OUT, 'silhouette-flee.png'), '-i', join(OUT, 'silhouette-idle.png'),
  '-filter_complex', '[0]crop=400:400:440:160[a];[1]crop=400:400:440:160[b];[2]crop=400:400:440:160[c];[3]crop=400:400:440:160[d];[a][b][c][d]hstack=4', join(OUT, 'silhouette-strip.png')]);
ffmpeg(['-i', join(OUT, 'silhouette-walk-40px-zoom.png'), '-i', join(OUT, 'silhouette-stalk-40px-zoom.png'), '-i', join(OUT, 'silhouette-flee-40px-zoom.png'), '-i', join(OUT, 'silhouette-idle-40px-zoom.png'),
  '-filter_complex', 'hstack=4', join(OUT, 'silhouette-40px-strip.png')]);

/* ---------- 2. Navmesh overlay ---------- */
await set({ showcase: null, camera: 'free', x: 0, z: -300, eyeM: 140, yawDeg: 180, pitchDeg: -48, overlay: true, stage: 1, night: 0 });
await settle();
await shot('navmesh-overlay.png');
await set({ x: 0, z: -330, eyeM: 45, pitchDeg: -55 });
await settle();
await shot('navmesh-overlay-lamps.png');
await set({ overlay: false, stage: 9, night: 1 });

/* ---------- 3. Walking on twos: one Walker wandering, filmed at 60 frames a second ---------- */
const frames = join(OUT, 'walk-frames'); // deleted after the webm and strip are made
rmSync(frames, { recursive: true, force: true });
mkdirSync(frames, { recursive: true });
await lab(() => window.__walkerLab.clear());
await set({ player: { x: 300, z: -650, yawDeg: 0 }, flashlight: { on: false, target: null } });
const wid = await lab(() => window.__walkerLab.spawn(20, -380, 90));
await step(4.5); // idle, then wander
await set({ camera: 'follow', followId: wid, followDistM: 7, eyeM: 0.9, followSide: 0.2, yawDeg: 0, night: 0.3 });
const poseTicks = [];
for (let f = 0; f < 72; f++) {
  await step(1 / 60);
  const w = await lab((id) => window.__walkerLab.walkers().find((x) => x.id === id), wid);
  poseTicks.push(w ? `${f} ${w.state} tick=${w.poseTick} x=${w.x} z=${w.z}` : `${f} gone`);
  await page.screenshot({ path: join(frames, `f${String(f).padStart(3, '0')}.png`) });
}
writeFileSync(join(OUT, 'walk-frames.txt'), poseTicks.join('\n') + '\n');
report.walkWebm = ffmpeg(['-framerate', '60', '-i', join(frames, 'f%03d.png'), '-c:v', 'libvpx-vp9', '-b:v', '2M', '-pix_fmt', 'yuv420p', join(OUT, 'walk-on-twos.webm')]);
/* Twelve consecutive frames side by side, cropped on the figure: holds of five frames. */
ffmpeg(['-start_number', '20', '-i', join(frames, 'f%03d.png'), '-vf', 'crop=260:420:510:150,tile=12x1', '-frames:v', '1', join(OUT, 'walk-frames-strip.png')]);
rmSync(frames, { recursive: true, force: true });

/* ---------- 4. State-machine trace with a scripted player and flashlight ---------- */
await lab(() => { window.__walkerLab.clear(); window.__walkerLab.trace.length = 0; });
const log = [];
const note = async (text) => { const t = await lab(() => window.__walkerLab.stats().time); log.push(`# t=${t} ${text}`); };
const walkersNow = () => lab(() => window.__walkerLab.walkers());

/* a. Seen in the dark, stalks; the flashlight held on it repels it; chased with the beam until
      10 s of light in total dissolve it. */
await set({ player: { x: 0, z: -380, yawDeg: 0 }, flashlight: { on: false, target: null }, night: 1 });
await note('scene A: Maren at (0, -380) in the dark facing north; Walker A spawned 15 m north facing her');
const a = await lab(() => window.__walkerLab.spawn(0, -395, 0));
await step(1.0);
await note('flashlight on, aimed at Walker A, held on it; Maren follows it at up to 4 m/s');
let px = 0, pz = -380;
for (let i = 0; i < 260; i++) {
  const w = (await walkersNow()).find((x) => x.id === a);
  if (!w) break;
  const dx = w.x - px, dz = w.z - pz, d = Math.hypot(dx, dz);
  if (d > 7) { const s = Math.min(0.4, d - 7); px += (dx / d) * s; pz += (dz / d) * s; }
  const yawDeg = (Math.atan2(-dx, -dz) * 180) / Math.PI;
  await lab(({ x, z, p }) => { const s = window.__walkerLab; s.set({ player: p, flashlight: { on: true, target: [x, s.groundAt(x, z) + 1.3, z] } }); }, { x: w.x, z: w.z, p: { x: px, z: pz, yawDeg } });
  await step(0.1);
}
await note('Walker A gone; flashlight off');
await set({ flashlight: { on: false, target: null } });

/* b. Lamplight: a Walker spawned under the facility-door lamp flees it at once. */
await note('scene B: Walker B spawned under the facility-door lamp (0, -428); Maren far away');
await set({ player: { x: 120, z: -300, yawDeg: 0 } });
await lab(() => window.__walkerLab.spawn(0, -426, 0));
await step(10);

/* c. The scripted fence crossing of §13 beat 2. */
await lab(() => window.__walkerLab.clear());
await set({ player: { x: 0, z: -360, yawDeg: 0 } });
const cross = await lab(() => window.__walkerLab.cross());
await note(`scene C: crossFence ${JSON.stringify(cross)}`);
let minD = Infinity;
for (let i = 0; i < 400; i++) {
  const w = (await walkersNow()).find((x) => x.id === cross?.id);
  if (!w) break;
  minD = Math.min(minD, Math.hypot(w.x - 0, w.z + 360));
  await step(0.1);
}
await note(`crossing over; closest approach to Maren ${minD.toFixed(1)} m`);

/* d. Lost thread: a Walker behind her in the dark, flashlight off: caught. */
await note('scene D: Walker D spawned 9 m behind Maren facing her, flashlight off');
await set({ player: { x: 0, z: -380, yawDeg: 0 } });
await lab(() => window.__walkerLab.spawn(0, -371, 180));
await step(6);

/* e. Night spawning: none by day, then night. */
await lab(() => { window.__walkerLab.clear(); window.__walkerLab.autoSpawn(true); });
await set({ night: 0, player: { x: 0, z: -380, yawDeg: 0 } });
await note('scene E: autoSpawn on, nightAmount 0 for 120 s');
await step(120);
await note('nightAmount 1 for 120 s (Maren standing still, flashlight off)');
await set({ night: 1 });
await step(120);
await lab(() => window.__walkerLab.autoSpawn(false));

const trace = await lab(() => window.__walkerLab.trace);
const lines = [...log];
for (const e of trace) lines.push(`t=${e.t} ${e.event} id=${e.id}${e.state ? ` ${e.prev ?? '-'} -> ${e.state}` : ''}${e.reason ? ` (${e.reason})` : ''} at (${(e.x ?? 0).toFixed?.(1) ?? e.x}, ${(e.z ?? 0).toFixed?.(1) ?? e.z})`);
lines.sort((p, q) => parseFloat(p.split('t=')[1]) - parseFloat(q.split('t=')[1]));
writeFileSync(join(OUT, 'state-trace.log'), lines.join('\n') + '\n');
writeFileSync(join(OUT, 'state-trace.json'), JSON.stringify(trace, null, 1));

/* ---------- 5. A night still: a Walker in the beam ---------- */
await lab(() => window.__walkerLab.clear());
await set({ night: 1, player: { x: 0, z: -380, yawDeg: 0 }, flashlight: { on: false, target: null }, camera: 'player', pitchDeg: 2 });
await lab(() => window.__walkerLab.spawn(1.5, -392, 0));
await step(0.1);
await settle();
await shot('night-dark.png');
await lab(({ x, z }) => { const s = window.__walkerLab; s.set({ flashlight: { on: true, target: [x, s.groundAt(x, z) + 1.3, z] } }); }, { x: 1.5, z: -392 });
await step(0.2);
await settle();
await shot('night-in-beam.png');

report.stats = await lab(() => window.__walkerLab.stats());
report.fenceClosestM = minD;
report.console = consoleLines;
writeFileSync(join(OUT, 'report.json'), JSON.stringify(report, null, 1));
console.log(JSON.stringify({ nav: report.lab.nav, body: report.lab.body, walkWebm: report.walkWebm, fenceClosestM: minD, consoleLines: consoleLines.length }, null, 1));
await browser.close();
