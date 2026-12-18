/* P2 Ridge audio evidence (§8, §6, §13 Level 1; P2 budget "full audio mix under 15 % of one CPU
   core").
   1. Starts its own Vite server (no file watching, no HMR) and opens lab/audio.html in Chrome.
   2. Renders each evidence scene offline (OfflineAudioContext, the shipped modules and the Klatt
      AudioWorklet) and writes evidence/p2/audio/<scene>.wav (48 kHz, 16-bit stereo, mix level as
      rendered) and <scene>.png (spectrogram).
   3. Measures: the §8 mix levels (dialogue vs drone: -12 dB; the duck: a further -4 dB), the radio
      band (energy below 300 Hz and above 3.4 kHz attenuated), the rain following the dread stem,
      heartbeat timing, the generated rooms' decay times, and the audio CPU cost of the full Ridge
      mix rendered for 60 s (wall time / audio time = fraction of one core), plus the live
      AudioContext.renderCapacity load where Chrome provides it.
   4. Writes evidence/p2/audio/report.json. Exits non-zero if a check fails.
   Usage: node tools/p2-audio.mjs [--port 5184] [--skip-live] */
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { spectrogramPng } from './lib/spectrogram.mjs';
import { writeWav } from './lib/wav.mjs';

const OUT = 'evidence/p2/audio';
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const argPort = process.argv.indexOf('--port');
const PORT = argPort > 0 ? Number(process.argv[argPort + 1]) : 5184;
const SKIP_LIVE = process.argv.includes('--skip-live');
mkdirSync(OUT, { recursive: true });

const EVIDENCE = ['ridge-drone-night', 'dread-ramp', 'foley-steps', 'rain-and-wind', 'radio-broadcast', 'radio-tuning-sweep', 'heartbeat', 'car-drive'];
const fromB64 = (s) => { const b = Buffer.from(s, 'base64'); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const db = (p) => 10 * Math.log10(Math.max(p, 1e-20));

/* ---------- signal measures ---------- */
function mono(l, r) { const m = new Float32Array(l.length); for (let i = 0; i < l.length; i++) m[i] = 0.5 * (l[i] + r[i]); return m; }
function power(x, a = 0, b = x.length) { let s = 0; for (let i = a; i < b; i++) s += x[i] * x[i]; return s / Math.max(1, b - a); }
/** Stereo power (mean of both channels). */
function power2(l, r, a, b) { return 0.5 * (power(l, a, b) + power(r, a, b)); }
/** Voiced power: 20 ms windows within 30 dB of the loudest window. */
function voicedPower(l, r, fs) {
  const w = Math.round(0.02 * fs);
  const wins = [];
  for (let i = 0; i + w <= l.length; i += w) wins.push(power2(l, r, i, i + w));
  const max = Math.max(...wins);
  const v = wins.filter((p) => p > max * 1e-3);
  return v.reduce((a, b) => a + b, 0) / v.length;
}
function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) { let bit = n >> 1; for (; j & bit; bit >>= 1) j ^= bit; j ^= bit; if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; } }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = -2 * Math.PI / len;
    for (let i = 0; i < n; i += len) for (let k = 0; k < len / 2; k++) {
      const wr = Math.cos(ang * k), wi = Math.sin(ang * k);
      const ar = re[i + k + len / 2], ai = im[i + k + len / 2];
      const xr = ar * wr - ai * wi, xi = ar * wi + ai * wr;
      re[i + k + len / 2] = re[i + k] - xr; im[i + k + len / 2] = im[i + k] - xi; re[i + k] += xr; im[i + k] += xi;
    }
  }
}
/** Welch power spectrum (Hann, 4096). */
function spectrum(x, fs, a = 0, b = x.length, n = 4096) {
  const acc = new Float64Array(n / 2);
  let frames = 0;
  for (let o = a; o + n <= b; o += n / 2) {
    const re = new Float64Array(n), im = new Float64Array(n);
    for (let i = 0; i < n; i++) re[i] = x[o + i] * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / (n - 1)));
    fft(re, im);
    for (let k = 0; k < n / 2; k++) acc[k] += re[k] * re[k] + im[k] * im[k];
    frames++;
  }
  for (let k = 0; k < n / 2; k++) acc[k] /= Math.max(1, frames);
  return { psd: acc, hzPerBin: fs / n };
}
/** Mean power density (dB) in a band. */
function bandDb(sp, lo, hi) {
  let s = 0, c = 0;
  for (let k = Math.ceil(lo / sp.hzPerBin); k <= Math.floor(hi / sp.hzPerBin); k++) { s += sp.psd[k]; c++; }
  return db(s / Math.max(1, c));
}
function bandEnergyShare(sp, lo, hi) {
  let s = 0, t = 0;
  for (let k = 1; k < sp.psd.length; k++) { const f = k * sp.hzPerBin; t += sp.psd[k]; if (f >= lo && f <= hi) s += sp.psd[k]; }
  return s / t;
}
function pearson(a, b) {
  const n = a.length, ma = a.reduce((x, y) => x + y, 0) / n, mb = b.reduce((x, y) => x + y, 0) / n;
  let sab = 0, saa = 0, sbb = 0;
  for (let i = 0; i < n; i++) { sab += (a[i] - ma) * (b[i] - mb); saa += (a[i] - ma) ** 2; sbb += (b[i] - mb) ** 2; }
  return sab / Math.sqrt(saa * sbb);
}

/* ---------- run ---------- */
const server = await createServer({ server: { port: PORT, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
const browser = await puppeteer.launch({
  executablePath: CHROME, headless: true,
  userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p2a-')),
  args: ['--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required'],
  protocolTimeout: 600000,
});
const report = { startedAt: new Date().toISOString(), chrome: await browser.version(), scenes: {}, checks: {}, measures: {} };
let failed = false;
const check = (name, pass, detail = {}) => { report.checks[name] = { pass, ...detail }; if (!pass) failed = true; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };

try {
  const page = await browser.newPage();
  const consoleLines = [];
  page.on('console', (m) => { if (!m.text().startsWith('[vite]')) consoleLines.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => consoleLines.push(`pageerror: ${e.message}`));
  await page.goto(`http://localhost:${PORT}/lab/audio.html`, { waitUntil: 'load' });
  await page.waitForFunction(() => document.title === 'audio lab ready', { timeout: 120000 });
  const render = async (name, withAudio = true) => {
    const r = await page.evaluate((n, w) => window.__audioLab.render(n, w), name, withAudio);
    const out = { ...r, l: withAudio ? fromB64(r.left) : null, r: withAudio ? fromB64(r.right) : null };
    delete out.left; delete out.right;
    return out;
  };

  /* Evidence WAVs */
  const rendered = {};
  for (const name of EVIDENCE) {
    const r = await render(name);
    rendered[name] = r;
    let peak = 0;
    for (let i = 0; i < r.length; i++) peak = Math.max(peak, Math.abs(r.l[i]), Math.abs(r.r[i]));
    writeWav(`${OUT}/${name}.wav`, [r.l, r.r], r.sampleRate);
    const m = mono(r.l, r.r);
    writeFileSync(`${OUT}/${name}.png`, spectrogramPng(m, r.sampleRate, { maxHz: name.startsWith('radio') ? 6000 : 8000, hopMs: r.audioS > 20 ? 12 : 6 }));
    report.scenes[name] = { durationS: +r.audioS.toFixed(2), peak: +peak.toFixed(3), peakDbfs: +(20 * Math.log10(peak)).toFixed(1), rmsDbfs: +db(power2(r.l, r.r, 0, r.length)).toFixed(1), renderMs: +r.renderMs.toFixed(0), info: r.info };
    console.log(`${name.padEnd(20)} ${r.audioS.toFixed(1)} s  peak ${report.scenes[name].peakDbfs} dBFS  rms ${report.scenes[name].rmsDbfs} dBFS  render ${r.renderMs.toFixed(0)} ms`);
    check(`${name}: no clipping`, peak < 1, { peak: +peak.toFixed(3) });
  }

  /* §8 mix levels */
  const dlg = await render('level-dialogue');
  const drone = await render('level-drone');
  const ducked = await render('level-drone-ducked');
  const dread = await render('level-dread');
  const fs = dlg.sampleRate;
  const skip = Math.round(5 * fs);
  const pDlg = voicedPower(dlg.l, dlg.r, fs);
  const pDrone = power2(drone.l, drone.r, skip, drone.length);
  const pDucked = power2(ducked.l, ducked.r, skip, ducked.length);
  const pDread = power2(dread.l, dread.r, Math.round(15 * fs), dread.length);
  const levels = {
    dialogueVoicedRmsDbfs: +db(pDlg).toFixed(2),
    droneRmsDbfs: +db(pDrone).toFixed(2),
    droneDuckedRmsDbfs: +db(pDucked).toFixed(2),
    musicAtFullDreadRmsDbfs: +db(pDread).toFixed(2),
    droneUnderDialogueDb: +(db(pDrone) - db(pDlg)).toFixed(2),
    duckDb: +(db(pDucked) - db(pDrone)).toFixed(2),
  };
  report.measures.levels = levels;
  check('§8 drone sits 12 dB under dialogue (±1.5 dB)', Math.abs(levels.droneUnderDialogueDb + 12) <= 1.5, levels);
  check('§8 drone ducks a further 4 dB while anyone speaks (±0.3 dB)', Math.abs(levels.duckDb + 4) <= 0.3, { duckDb: levels.duckDb });

  /* Radio band */
  const band = await render('radio-band');
  const bm = mono(band.l, band.r);
  const sp = spectrum(bm, fs, Math.round(1 * fs));
  const inBand = bandDb(sp, 500, 3000);
  const radioBand = {
    lowDb_60_200Hz: +(bandDb(sp, 60, 200) - inBand).toFixed(1),
    lowDb_150_250Hz: +(bandDb(sp, 150, 250) - inBand).toFixed(1),
    highDb_4500_6000Hz: +(bandDb(sp, 4500, 6000) - inBand).toFixed(1),
    highDb_6000_16000Hz: +(bandDb(sp, 6000, 16000) - inBand).toFixed(1),
    inBandEnergyShare_300_3400: +bandEnergyShare(sp, 300, 3400).toFixed(4),
  };
  const bc = rendered['radio-broadcast'];
  const spb = spectrum(mono(bc.l, bc.r), fs);
  radioBand.broadcastInBandEnergyShare_300_3400 = +bandEnergyShare(spb, 300, 3400).toFixed(4);
  radioBand.broadcastBelow300Db = +(bandDb(spb, 60, 250) - bandDb(spb, 500, 3000)).toFixed(1);
  radioBand.broadcastAbove3400Db = +(bandDb(spb, 4500, 12000) - bandDb(spb, 500, 3000)).toFixed(1);
  report.measures.radioBand = radioBand;
  check('§8 radio band: below 300 Hz attenuated by 20 dB or more (60-200 Hz vs 500-3000 Hz)', radioBand.lowDb_60_200Hz <= -20, radioBand);
  check('§8 radio band: above 3.4 kHz attenuated by 20 dB or more (4.5-6 kHz vs 500-3000 Hz)', radioBand.highDb_4500_6000Hz <= -20, {});
  check('radio broadcast: 95 % of its energy inside 300 Hz-3.4 kHz', radioBand.broadcastInBandEnergyShare_300_3400 >= 0.95, { share: radioBand.broadcastInBandEnergyShare_300_3400 });

  /* Tuning sweep: static at the start, the presenter clear at the end */
  const sw = rendered['radio-tuning-sweep'];
  const swInfo = sw.info;
  const pStart = power2(sw.l, sw.r, 0, Math.round(0.3 * fs));
  const lineEnd = Math.round(swInfo.line.endS * fs);
  const sweepEnd = Math.round(swInfo.sweepEndS * fs);
  const pVoice = voicedPower(sw.l.subarray(sweepEnd, lineEnd), sw.r.subarray(sweepEnd, lineEnd), fs);
  /* static alone at the station: the tail after the line */
  const pTail = power2(sw.l, sw.r, lineEnd + Math.round(0.3 * fs), sw.length);
  report.measures.tuningSweep = { staticBetweenStationsDbfs: +db(pStart).toFixed(1), presenterVoicedDbfs: +db(pVoice).toFixed(1), staticOnStationDbfs: +db(pTail).toFixed(1), voiceOverStaticDb: +(db(pVoice) - db(pTail)).toFixed(1), staticDropDb: +(db(pTail) - db(pStart)).toFixed(1) };
  check('tuning sweep: static falls as the dial reaches the station, voice 10 dB over it', db(pTail) < db(pStart) - 6 && db(pVoice) - db(pTail) > 10, report.measures.tuningSweep);

  /* Rain follows the dread stem (§6): energy above 4 kHz (rain only; the stems sit below) */
  const dr = rendered['dread-ramp'];
  const dm = mono(dr.l, dr.r);
  const segs = [];
  for (let t = 0; t + 2.5 <= dr.audioS; t += 2.5) {
    const s = spectrum(dm, fs, Math.round(t * fs), Math.round((t + 2.5) * fs), 2048);
    const d = Math.max(0, Math.min(1, (t + 1.25 - 5) / 30));
    segs.push({ t, dreadTarget: +d.toFixed(3), rainHfDb: +bandDb(s, 4000, 12000).toFixed(2) });
  }
  const r = pearson(segs.map((s) => s.dreadTarget), segs.map((s) => s.rainHfDb));
  report.measures.rainFollowsDread = { pearsonR: +r.toFixed(3), riseDb: +(segs[segs.length - 1].rainHfDb - segs[0].rainHfDb).toFixed(2), segments: segs };
  check('§6 rain intensity follows the dread stem (r > 0.9 between dread and rain level)', r > 0.9, { r: +r.toFixed(3), riseDb: report.measures.rainFollowsDread.riseDb });

  /* Heartbeat timing */
  const beats = rendered.heartbeat.info.beats;
  let worst = 0;
  for (let i = 1; i < beats.length; i++) worst = Math.max(worst, Math.abs((beats[i].t - beats[i - 1].t) - 60 / beats[i - 1].bpm));
  report.measures.heartbeat = { beats: beats.length, firstBpm: beats[0]?.bpm, lastBpm: beats.at(-1)?.bpm, worstIntervalErrorMs: +(worst * 1000).toFixed(3) };
  const hbm = mono(rendered.heartbeat.l, rendered.heartbeat.r);
  const early = db(power(hbm, 0, Math.round(4 * fs))), late = db(power(hbm, Math.round(17 * fs), Math.round(21 * fs)));
  report.measures.heartbeat.levelRiseDb = +(late - early).toFixed(1);
  check('heartbeat: each beat one period after the last (within 1 ms)', worst < 0.001, report.measures.heartbeat);
  check('§8 heartbeat rises as Resolve falls (20 dB or more from Resolve 100 to 0)', late - early >= 20, { riseDb: +(late - early).toFixed(1) });

  /* Rooms */
  const { generateIR, decayTimeS, ROOM_NAMES } = await server.ssrLoadModule('/src/audio/reverb-ir.ts');
  const { REVERB_ROOMS } = await server.ssrLoadModule('/src/core/tuning.ts');
  const rooms = {};
  for (const room of ROOM_NAMES) {
    const ir = generateIR(room, fs);
    const spec = REVERB_ROOMS[room];
    const mid = decayTimeS(ir, { lowHz: spec.lowHz, highHz: spec.highHz });
    rooms[room] = { targetT60S: spec.t60S, measuredMidT60S: +mid.toFixed(3), broadbandT60S: +decayTimeS(ir).toFixed(3), lengthS: +(ir.channels[0].length / fs).toFixed(3) };
    writeFileSync(`${OUT}/ir-${room}.png`, spectrogramPng(ir.channels[0], fs, { maxHz: 12000, hopMs: Math.max(1, spec.t60S * 2) }));
  }
  report.measures.rooms = rooms;
  check('generated rooms decay at their target T60 (mid band, ±20 %)', Object.values(rooms).every((x) => Math.abs(x.measuredMidT60S / x.targetT60S - 1) <= 0.2), rooms);

  /* CPU: the full Ridge mix, 60 s offline */
  const cpu = await render('cpu-full-mix', false);
  const audioMs = cpu.audioS * 1000;
  report.measures.cpu = {
    scene: cpu.info.scene, audioS: cpu.audioS,
    renderWallMs: +cpu.renderMs.toFixed(0), schedulingJsMs: +cpu.jsMs.toFixed(0),
    fractionOfOneCore: +(cpu.renderMs / audioMs).toFixed(4),
    fractionExcludingMainThreadScheduling: +((cpu.renderMs - cpu.jsMs) / audioMs).toFixed(4),
    budget: 0.15,
    note: 'Wall time of OfflineAudioContext.startRendering for 60 s of audio, including suspend/resume round trips every 0.25 s; the first figure is the conservative one.',
  };
  check('§8 / P2 budget: full Ridge mix under 15 % of one core (offline, 60 s)', cpu.renderMs / audioMs < 0.15, report.measures.cpu);

  if (!SKIP_LIVE) {
    const liveCap = await page.evaluate(() => window.__audioLab.liveCapacity(20));
    const s = liveCap.samples ?? [];
    report.measures.liveRenderCapacity = { ...liveCap, meanAverageLoad: s.length ? +(s.reduce((a, b) => a + b.averageLoad, 0) / s.length).toFixed(4) : null, maxPeakLoad: s.length ? +Math.max(...s.map((x) => x.peakLoad)).toFixed(4) : null };
    console.log('live renderCapacity', JSON.stringify(report.measures.liveRenderCapacity));
  }
  check('lab page console clean', consoleLines.length === 0, { console: consoleLines });
} finally {
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
  await browser.close();
  await server.close();
}
console.log(failed ? 'audio evidence: a check FAILED' : 'audio evidence: all checks passed');
process.exit(failed ? 1 : 0);
