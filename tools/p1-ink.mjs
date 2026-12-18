/* P1 ink evidence (§17 P1 "the full ink pipeline on a test scene"; gate "a still frame reads as
   pen and ink in a blind test").
   Drives lab/ink.html in the installed Chrome through Vite and writes evidence/p1/ink/:
     stills/       default, viewfinder (room and the Echo trace wall), Echo bleed, low Resolve,
                   an Angel close-up, and the chain cut after each of the nine passes
     boil/         120 frames at 60 fps (2 s) stepped deterministically, encoded to boil.webm
                   (ffmpeg); frames f000-f003 are kept as stills, and
                   the line-mask change count per frame: lines may change only on boil steps
                   (every 5th frame at 12 Hz) and never with reduced motion
     hatching/     a rotation pair (yaw +4 degrees) of the hatch layer, world-pinned and a
                   screen-space control, with reprojection agreement for both
     frametimes    600 real frames at 1920 x 1080 with ?power=low-power: frame interval, CPU
                   encode and GPU time (timestamp queries), headless and headful
     report.json   all of the above plus the adapter and the host's GPUs
   Usage: node tools/p1-ink.mjs [--skip-headful]   Exits non-zero if a check fails. */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';
import { decodePng } from './lib/png.mjs';

/* --out <dir> writes elsewhere (the P2 regression run keeps the committed P1 evidence). */
const outAt = process.argv.indexOf('--out');
const OUT = outAt > 0 ? process.argv[outAt + 1] : 'evidence/p1/ink';
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const SKIP_HEADFUL = process.argv.includes('--skip-headful');
const W = 1920, H = 1080;
for (const d of ['stills', 'boil/frames', 'hatching']) mkdirSync(`${OUT}/${d}`, { recursive: true });

const VIEWS = {
  room: { eye: [2.1, 1.52, 2.0], yawDeg: 22, pitchDeg: -6 },
  angel: { eye: [1.55, 1.45, 0.35], yawDeg: 12, pitchDeg: -4 },
  wall: { eye: [0.2, 1.6, 0.9], yawDeg: 75, pitchDeg: 4 },
};

const platformNotices = new Set();
const report = { startedAt: new Date().toISOString(), hostGpus: hostGpus(), checks: {}, stills: [], frameTimes: {} };
let failed = false;
const check = (name, pass, detail = {}) => { report.checks[name] = { pass, ...detail }; if (!pass) failed = true; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };
const pct = (arr, p) => { const s = [...arr].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * p))] : null; };
const stats = (arr) => ({ n: arr.length, p50: pct(arr, 0.5), p95: pct(arr, 0.95), max: arr.length ? Math.max(...arr) : null });

const server = await createServer({ server: { port: 5197, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();

async function openLab(headless, query = '') {
  const browser = await puppeteer.launch({
    executablePath: CHROME, headless,
    userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p1i-')),
    defaultViewport: headless ? { width: W, height: H } : null,
    args: ['--no-first-run', '--no-default-browser-check', ...(headless ? [] : [`--window-size=${W},${H + 120}`])],
  });
  const page = (await browser.pages())[0] ?? await browser.newPage();
  if (!headless) await page.setViewport({ width: W, height: H });
  const consoleLines = [];
  page.on('console', (m) => {
    const t = m.text();
    if (t.startsWith('[vite]')) return;
    /* Chrome's own notice that Windows ignores powerPreference (DECISIONS.md #24); recorded, not an error. */
    if (t.includes('powerPreference option is currently ignored')) { platformNotices.add(t); return; }
    consoleLines.push(`${m.type()}: ${t}`);
  });
  page.on('pageerror', (e) => consoleLines.push(`pageerror: ${e.message}`));
  await page.goto(`http://localhost:5197/lab/ink.html${query}`, { waitUntil: 'load' });
  await page.waitForFunction(() => document.title.startsWith('ink lab'), { timeout: 120000 });
  const err = await page.evaluate(() => window.__inkLabError ?? null);
  if (err) throw new Error(`ink lab failed: ${err}`);
  return { browser, page, consoleLines };
}

const set = (page, p) => page.evaluate(async (q) => { window.__inkLab.set(q); await window.__inkLab.settle(); }, p);
const shot = async (page, path) => { const buf = await page.screenshot({ path, type: 'png' }); return decodePng(Buffer.from(buf)); };

try {
  const { browser, page, consoleLines } = await openLab(true, '?power=low-power');
  report.adapter = await page.evaluate(() => window.__inkLab.adapter);
  report.figure = await page.evaluate(() => window.__inkLab.figure);
  report.chrome = await browser.version();

  /* ---- Stills ---- */
  const stills = [
    ['default', { mode: 'default', ...VIEWS.room }],
    ['viewfinder', { mode: 'viewfinder', ...VIEWS.room }],
    ['viewfinder-trace-wall', { mode: 'viewfinder', ...VIEWS.wall }],
    ['default-trace-wall', { mode: 'default', ...VIEWS.wall }],
    ['echo-bleed', { mode: 'echo', ...VIEWS.room }],
    ['low-resolve', { mode: 'lowResolve', ...VIEWS.room }],
    ['angel-closeup', { mode: 'default', ...VIEWS.angel }],
  ];
  const images = {};
  for (const [name, p] of stills) {
    await set(page, { stage: 9, debugView: 0, timeS: 0.5, hatchScreenSpace: 0, reducedMotion: false, ...p });
    images[name] = await shot(page, `${OUT}/stills/${name}.png`);
    report.stills.push(`stills/${name}.png`);
  }
  for (let s = 1; s <= 9; s++) {
    await set(page, { stage: s, mode: 'default', debugView: 0, timeS: 0.5, ...VIEWS.room });
    await shot(page, `${OUT}/stills/pass-${s}.png`);
  }
  /* The Echo trace is invisible to the eye and glows in the viewfinder: compare the wall
     region's green excess in both. */
  /* Accent pixels: green clearly above both red and blue (the bone paper is warm, never green). */
  const accentPx = (img) => { let n = 0; for (let i = 0; i < img.data.length; i += 4) if (img.data[i + 1] - Math.max(img.data[i], img.data[i + 2]) > 25) n++; return n; };
  const greenExcess = (img) => accentPx(img) / (img.data.length / 4) * 100;
  const gEye = accentPx(images['default-trace-wall']), gVf = accentPx(images['viewfinder-trace-wall']);
  check('Echo trace glows only in the viewfinder', gVf > 2000 && gEye === 0, { accentPixelsEye: gEye, accentPixelsViewfinder: gVf });
  const mean = (img) => { let s = 0; for (let i = 0; i < img.data.length; i += 4) s += (img.data[i] + img.data[i + 1] + img.data[i + 2]) / 3; return s / (img.data.length / 4); };
  /* A negative: per-pixel luminance runs opposite to the eye's view (strong negative correlation),
     and the paper, the commonest tone, goes dark (median). A mean is not used: black creature
     silhouettes turn into large white areas in the negative. */
  const lum = (img) => { const l = new Float32Array(img.data.length / 4); for (let i = 0; i < l.length; i++) l[i] = (img.data[i * 4] + img.data[i * 4 + 1] + img.data[i * 4 + 2]) / 3; return l; };
  const median = (l) => Float32Array.from(l).sort()[l.length >> 1];
  const corr = (a, b) => { let ma = 0, mb = 0; for (let i = 0; i < a.length; i++) { ma += a[i]; mb += b[i]; } ma /= a.length; mb /= b.length; let ab = 0, aa = 0, bb = 0; for (let i = 0; i < a.length; i++) { ab += (a[i] - ma) * (b[i] - mb); aa += (a[i] - ma) ** 2; bb += (b[i] - mb) ** 2; } return ab / Math.sqrt(aa * bb); };
  const lEye = lum(images.default), lVf = lum(images.viewfinder);
  const rNeg = corr(lEye, lVf);
  check('viewfinder is a negative (dark paper)', rNeg < -0.5 && median(lVf) < median(lEye) * 0.7, { luminanceCorrelation: +rNeg.toFixed(3), medianEye: median(lEye), medianViewfinder: median(lVf), meanEye: +mean(images.default).toFixed(1), meanViewfinder: +mean(images.viewfinder).toFixed(1) });
  check('Echo bleed adds the accent colour', greenExcess(images['echo-bleed']) > 2 && greenExcess(images.default) === 0, { accentPercentEye: +greenExcess(images.default).toFixed(2), accentPercentBleed: +greenExcess(images['echo-bleed']).toFixed(2) });

  /* ---- Boil on twos ---- */
  const lineMask = (img) => { const m = new Uint8Array(img.width * img.height); for (let i = 0; i < m.length; i++) m[i] = img.data[i * 4] < 128 ? 1 : 0; return m; };
  const diff = (a, b) => { let n = 0; for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) n++; return n; };
  const boilRun = async (reducedMotion, saveFrames) => {
    const changes = [];
    let prev = null;
    for (let f = 0; f < 120; f++) {
      const t = (f + 0.5) / 60; // mid-frame, so no step lands on a rounding boundary
      if (saveFrames) {
        await set(page, { stage: 9, mode: 'default', debugView: 0, timeS: t, reducedMotion, ...VIEWS.angel });
        await shot(page, `${OUT}/boil/frames/f${String(f).padStart(3, '0')}.png`);
      }
      await set(page, { stage: 9, mode: 'default', debugView: 2, timeS: t, reducedMotion, ...VIEWS.angel });
      const m = lineMask(await shot(page, join(tmpdir(), 'echoes-mask.png')));
      if (prev) changes.push({ frame: f, changedPx: diff(prev, m) });
      prev = m;
    }
    return changes;
  };
  const boil = await boilRun(false, true);
  const stepFrames = boil.filter((c) => c.frame % 5 === 0);
  const holdFrames = boil.filter((c) => c.frame % 5 !== 0);
  check('lines change only on boil steps (12 per second at 60 fps)',
    stepFrames.every((c) => c.changedPx > 200) && holdFrames.every((c) => c.changedPx === 0),
    { stepFramesMinChanged: Math.min(...stepFrames.map((c) => c.changedPx)), holdFramesMaxChanged: Math.max(...holdFrames.map((c) => c.changedPx)), steps: stepFrames.length });
  const still = await boilRun(true, false);
  check('reduced motion freezes the boil', still.every((c) => c.changedPx === 0), { maxChanged: Math.max(...still.map((c) => c.changedPx)) });
  report.boil = { perFrame: boil };
  try {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '60', '-i', `${OUT}/boil/frames/f%03d.png`, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '28', '-pix_fmt', 'yuv420p', `${OUT}/boil/boil.webm`]);
    report.boilVideo = 'boil/boil.webm';
    /* The video holds every frame; keep the first four as stills (one boil step on twos). */
    for (const f of readdirSync(`${OUT}/boil/frames`)) if (!/^f00[0-3]\.png$/.test(f)) rmSync(`${OUT}/boil/frames/${f}`);
  } catch (e) {
    check('boil video encoded', false, { error: String(e) });
  }

  /* ---- Hatching rotation pair ---- */
  const cam = await page.evaluate(() => window.__inkLab.camera());
  const yawA = 22, yawB = 26, pitch = -6;
  const hatchMask = (img) => { const m = new Uint8Array(img.width * img.height); for (let i = 0; i < m.length; i++) m[i] = img.data[i * 4] < 200 ? 1 : 0; return m; };
  /* Map each pixel of frame B to frame A for a pure rotation (same eye). */
  const deg = Math.PI / 180;
  const rotYX = (yaw, pit, v) => { // R = Ry(yaw) * Rx(pitch), as three's 'YXZ' order
    const [x, y, z] = v;
    const cy = Math.cos(pit), sy = Math.sin(pit);
    const y1 = y * cy - z * sy, z1 = y * sy + z * cy;
    const cw = Math.cos(yaw), sw = Math.sin(yaw);
    return [x * cw + z1 * sw, y1, -x * sw + z1 * cw];
  };
  const agreement = (imgA, imgB) => {
    const a = hatchMask(imgA), b = hatchMask(imgB);
    const w = imgA.width, h = imgA.height;
    const t = Math.tan((cam.fov * deg) / 2), asp = w / h;
    let interR = 0, unionR = 0, interS = 0, unionS = 0;
    for (let y = 4; y < h - 4; y += 1) for (let x = 4; x < w - 4; x += 1) {
      const nx = ((x + 0.5) / w) * 2 - 1, ny = 1 - ((y + 0.5) / h) * 2;
      const world = rotYX(yawB * deg, pitch * deg, [nx * t * asp, ny * t, -1]);
      /* Inverse of A: Rx(-pitch) * Ry(-yaw) */
      const cw = Math.cos(-yawA * deg), sw = Math.sin(-yawA * deg);
      const x1 = world[0] * cw + world[2] * sw, z1 = -world[0] * sw + world[2] * cw;
      const cp = Math.cos(-pitch * deg), sp = Math.sin(-pitch * deg);
      const y2 = world[1] * cp - z1 * sp, z2 = world[1] * sp + z1 * cp;
      if (z2 >= 0) continue;
      const ax = ((x1 / -z2) / (t * asp) + 1) / 2 * w, ay = (1 - (y2 / -z2) / t) / 2 * h;
      if (ax < 4 || ay < 4 || ax >= w - 4 || ay >= h - 4) continue;
      const pa = a[Math.floor(ay) * w + Math.floor(ax)], pb = b[y * w + x], ps = a[y * w + x];
      if (pa || pb) { unionR++; if (pa && pb) interR++; }
      if (ps || pb) { unionS++; if (ps && pb) interS++; }
    }
    return { reprojected: +(interR / Math.max(1, unionR)).toFixed(3), samePixel: +(interS / Math.max(1, unionS)).toFixed(3) };
  };
  const pair = async (screenSpace, label) => {
    await set(page, { stage: 9, mode: 'default', debugView: 1, timeS: 0.5, hatchScreenSpace: screenSpace, eye: VIEWS.room.eye, yawDeg: yawA, pitchDeg: pitch });
    const A = await shot(page, `${OUT}/hatching/${label}-yaw${yawA}.png`);
    await set(page, { stage: 9, mode: 'default', debugView: 1, timeS: 0.5, hatchScreenSpace: screenSpace, eye: VIEWS.room.eye, yawDeg: yawB, pitchDeg: pitch });
    const B = await shot(page, `${OUT}/hatching/${label}-yaw${yawB}.png`);
    return agreement(A, B);
  };
  const pinned = await pair(0, 'world-pinned');
  const control = await pair(1, 'screen-space-control');
  /* Full frames of the rotation pair as the player sees them. */
  for (const yaw of [yawA, yawB]) {
    await set(page, { stage: 9, mode: 'default', debugView: 0, timeS: 0.5, hatchScreenSpace: 0, eye: VIEWS.room.eye, yawDeg: yaw, pitchDeg: pitch });
    await shot(page, `${OUT}/hatching/frame-yaw${yaw}.png`);
  }
  report.hatching = { yawA, yawB, worldPinned: pinned, screenSpaceControl: control };
  /* Agreement is intersection-over-union of hatch pixels. Lines are about 1.5 px wide, so even
     a perfect match loses some IoU to nearest-pixel sampling after reprojection; the proof is
     the contrast: world-pinned hatching agrees after reprojection and not in place, and the
     screen-space control does the opposite. */
  check('hatching is pinned to the world under rotation (does not swim)',
    pinned.reprojected > 0.7 && pinned.reprojected > 5 * pinned.samePixel && control.samePixel > 5 * control.reprojected,
    report.hatching);

  /* ---- Frame times, headless ---- */
  await page.close();
  await browser.close();
  const timed = async (headless) => {
    const lab = await openLab(headless, '?power=low-power&timestamps');
    await set(lab.page, { stage: 9, mode: 'default', debugView: 0, ...VIEWS.room });
    const ft = await lab.page.evaluate(() => window.__inkLab.frameTimes(600));
    const adapter = await lab.page.evaluate(() => window.__inkLab.adapter);
    const size = await lab.page.evaluate(() => window.__inkLab.camera());
    const out = { adapter, canvas: [size.width, size.height], frameIntervalMs: stats(ft.intervalsMs), cpuEncodeMs: stats(ft.cpuMs), gpuMs: stats(ft.gpuMs), console: lab.consoleLines };
    await lab.browser.close();
    return out;
  };
  report.frameTimes.headlessLowPower = await timed(true);
  if (!SKIP_HEADFUL) report.frameTimes.headfulLowPower = await timed(false);
  for (const [k, v] of Object.entries(report.frameTimes)) {
    console.log(k, JSON.stringify({ adapter: v.adapter, canvas: v.canvas, interval: v.frameIntervalMs, cpu: v.cpuEncodeMs, gpu: v.gpuMs }));
  }
  const ref = report.frameTimes.headfulLowPower ?? report.frameTimes.headlessLowPower;
  check('ink pipeline GPU time p95 within the 16.7 ms frame (low-power request, 1920 x 1080)',
    ref.gpuMs.n > 0 ? ref.gpuMs.p95 < 16.7 : ref.frameIntervalMs.p95 < 17.5,
    { gpuP95: ref.gpuMs.p95, intervalP95: ref.frameIntervalMs.p95 });
  check('console clean', consoleLines.length === 0 && Object.values(report.frameTimes).every((v) => v.console.length === 0), { lines: consoleLines.slice(0, 10) });
} catch (e) {
  check('ink evidence run', false, { error: String(e?.stack ?? e) });
} finally {
  await server.close();
  rmSync(join(tmpdir(), 'echoes-mask.png'), { force: true });
  report.platformNotices = [...platformNotices];
  report.finishedAt = new Date().toISOString();
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
}
process.exit(failed ? 1 : 0);
