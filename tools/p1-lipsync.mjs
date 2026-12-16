/* P1 lip-sync evidence (§17 P1 "Klatt voice speaking 'I remember you. Let me out.' with lip
   sync"; §7 "12 procedural mouth shapes (visemes) driven by the speech synthesizer"; §8 "The same
   phoneme timeline drives the 12 mouth shapes").
   Uses lab/face.html (a head from src/gen/faces.ts under the ink pipeline) and writes
   evidence/p1/lipsync/:
     visemes.png         the 12 mouth shapes on Maren's head, rest first, in VISEMES order
     cast.png            the six speaking characters' heads from the 30-control generator
     maren-lipsync.webm  Maren's line, 30 fps, with the rendered voice WAV as its soundtrack
     report.json         per-frame lip gap, mouth-box ink, voice loudness, and the checks
   Checks: the frames follow the face model (ink between the lips tracks the modelled gap), and
   the mouth follows the voice (the opening correlates with loudness, best at zero lag).
   Usage: node tools/p1-lipsync.mjs   Exits non-zero if a check fails. */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';
import { decodePng } from './lib/png.mjs';
import { readWavMono } from './lib/wav.mjs';

const OUT = 'evidence/p1/lipsync';
const VOICE = 'evidence/p1/voice';
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const W = 1280, H = 720, FPS = 30;
const CAST = ['maren', 'tess', 'carl', 'thomas', 'vorne', 'ruth'];
const VISEME_NAMES = ['rest', 'MBP', 'FV', 'TH', 'LTDN', 'KG', 'SZ', 'R', 'OO', 'AA', 'OH', 'EE'];
const tmp = mkdtempSync(join(tmpdir(), 'echoes-lips-'));
mkdirSync(OUT, { recursive: true });

const report = { startedAt: new Date().toISOString(), hostGpus: hostGpus(), checks: {} };
let failed = false;
const check = (name, pass, detail = {}) => { report.checks[name] = { pass, ...detail }; if (!pass) failed = true; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };
const pearson = (a, b) => {
  const n = a.length, ma = a.reduce((s, v) => s + v, 0) / n, mb = b.reduce((s, v) => s + v, 0) / n;
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { sab += (a[i] - ma) * (b[i] - mb); saa += (a[i] - ma) ** 2; sbb += (b[i] - mb) ** 2; }
  return sab / Math.sqrt(saa * sbb || 1);
};
const ffmpeg = (args) => execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...args]);

const server = await createServer({ server: { port: 5198, strictPort: true }, logLevel: 'error' });
await server.listen();
const browser = await puppeteer.launch({
  executablePath: CHROME, headless: true, defaultViewport: { width: W, height: H },
  userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p1l-')),
  args: ['--no-first-run', '--no-default-browser-check'],
});
const consoleLines = [];
const open = async (who) => {
  const page = await browser.newPage();
  page.on('console', (m) => { const t = m.text(); if (!t.startsWith('[vite]') && !t.includes('powerPreference option is currently ignored')) consoleLines.push(`${m.type()}: ${t}`); });
  page.on('pageerror', (e) => consoleLines.push(`pageerror: ${e.message}`));
  await page.goto(`http://localhost:5198/lab/face.html?who=${who}`, { waitUntil: 'load' });
  await page.waitForFunction(() => document.title.startsWith('face lab'), { timeout: 180000 });
  const err = await page.evaluate(() => window.__faceLabError ?? null);
  if (err) throw new Error(err);
  return page;
};

try {
  report.chrome = await browser.version();
  const page = await open('maren');
  report.head = await page.evaluate(() => window.__faceLab.report);
  const box = await page.evaluate(() => window.__faceLab.mouthBox());
  const pad = 70;
  const crop = { x: Math.round(box.x + box.w / 2 - 170), y: Math.round(box.y + box.h / 2 - 150), width: 340, height: 300 };
  const mouthInk = (png) => {
    const img = decodePng(png);
    let n = 0;
    for (let y = Math.floor(box.y); y < box.y + box.h; y++) for (let x = Math.floor(box.x); x < box.x + box.w; x++) {
      const i = (y * img.width + x) * 4;
      if (img.data[i] + img.data[i + 1] + img.data[i + 2] < 150) n++;
    }
    return n;
  };

  /* ---- The 12 mouth shapes ---- */
  const shapeGaps = {};
  for (let v = 0; v < 12; v++) {
    shapeGaps[VISEME_NAMES[v]] = +(await page.evaluate(async (i) => { const g = window.__faceLab.viseme(i); await window.__faceLab.settle(); return g; }, v)).toFixed(2);
    await page.screenshot({ path: `${tmp}/v${String(v).padStart(2, '0')}.png`, clip: crop });
  }
  ffmpeg(['-i', `${tmp}/v%02d.png`, '-filter_complex', 'tile=6x2:padding=6:color=0x1d1614', '-frames:v', '1', `${OUT}/visemes.png`]);
  report.visemeLipGapMm = shapeGaps;
  check('12 distinct mouth shapes: lips shut for M/B/P, widest for AA', shapeGaps.MBP < 1.5 && shapeGaps.AA === Math.max(...Object.values(shapeGaps)) && new Set(Object.values(shapeGaps)).size >= 8, shapeGaps);

  /* ---- Maren's line ---- */
  const lips = JSON.parse(readFileSync(`${VOICE}/maren-let-me-out.lips.json`, 'utf8'));
  const { samples, sampleRate } = readWavMono(`${VOICE}/maren-let-me-out.wav`);
  const frames = Math.ceil((lips.durationS + 0.4) * FPS);
  const gaps = [], ink = [], rms = [];
  await page.evaluate(() => window.__faceLab.viseme(0));
  for (let f = 0; f < frames; f++) {
    const t = f / FPS;
    const r = await page.evaluate((keys, tt, d) => { const s = window.__faceLab.speak(keys, tt, d); window.__faceLab.render(); return s.gapMm; }, lips.visemes, t, lips.durationS);
    await page.evaluate(() => new Promise((res) => requestAnimationFrame(() => res())));
    const png = await page.screenshot({ type: 'png' });
    writeFileSync(`${tmp}/f${String(f).padStart(3, '0')}.png`, png);
    gaps.push(r);
    ink.push(mouthInk(png));
    /* Voice loudness over this frame's 33 ms. */
    const a = Math.floor(t * sampleRate), b = Math.min(samples.length, Math.floor((t + 1 / FPS) * sampleRate));
    let s = 0;
    for (let i = a; i < b; i++) s += samples[i] * samples[i];
    rms.push(b > a ? Math.sqrt(s / (b - a)) : 0);
  }
  ffmpeg(['-framerate', String(FPS), '-i', `${tmp}/f%03d.png`, '-i', `${VOICE}/maren-let-me-out.wav`, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '32', '-pix_fmt', 'yuv420p', '-c:a', 'libopus', '-b:a', '96k', `${OUT}/maren-lipsync.webm`]);
  report.frames = gaps.map((g, f) => ({ t: +(f / FPS).toFixed(3), gapMm: +g.toFixed(2), mouthInkPx: ink[f], voiceRms: +rms[f].toFixed(4) }));

  const rImage = pearson(gaps, ink);
  check('the frames follow the face model (ink between the lips tracks the modelled gap)', rImage > 0.8, { r: +rImage.toFixed(3) });
  /* Lag scan: positive lag = mouth after voice. */
  const lagR = [];
  for (let lag = -4; lag <= 4; lag++) {
    const a = [], b = [];
    for (let f = 0; f < frames; f++) { const g = f + lag; if (g >= 0 && g < frames) { a.push(rms[f]); b.push(gaps[g]); } }
    lagR.push({ lagFrames: lag, r: +pearson(a, b).toFixed(3) });
  }
  const best = lagR.reduce((m, x) => (x.r > m.r ? x : m));
  report.voiceToMouthLag = lagR;
  check('the mouth follows the voice (opening correlates with loudness, best within one frame of zero lag)', best.r > 0.4 && Math.abs(best.lagFrames) <= 1, { best, zeroLag: lagR.find((x) => x.lagFrames === 0) });
  const closed = lips.visemes.filter((k) => k.v === 1).map((k, i, arr) => {
    const next = lips.visemes[lips.visemes.indexOf(k) + 1];
    const f = Math.round(((k.t + next.t) / 2) * FPS);
    return { t: +k.t.toFixed(3), frame: f, gapMm: +gaps[f].toFixed(2) };
  });
  check('lips shut on every M, B and P of the line', closed.length >= 3 && closed.every((c) => c.gapMm < 2), { closed });
  await page.close();

  /* ---- The cast ---- */
  for (const [i, who] of CAST.entries()) {
    const p = await open(who);
    report[`head-${who}`] = await p.evaluate(() => window.__faceLab.report);
    await p.screenshot({ path: `${tmp}/c${i}.png`, clip: { x: (W - 520) / 2, y: 20, width: 520, height: 680 } });
    await p.close();
  }
  ffmpeg(['-i', `${tmp}/c%d.png`, '-filter_complex', 'tile=3x2:padding=6:color=0x1d1614', '-frames:v', '1', `${OUT}/cast.png`]);
  check('console clean', consoleLines.length === 0, { lines: consoleLines.slice(0, 10) });
} catch (e) {
  check('lip-sync evidence run', false, { error: String(e?.stack ?? e) });
} finally {
  await browser.close();
  await server.close();
  rmSync(tmp, { recursive: true, force: true });
  report.finishedAt = new Date().toISOString();
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
}
process.exit(failed ? 1 : 0);
