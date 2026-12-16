/* P1 voice evidence (§17 P1 gate: "Klatt voice speaking 'I remember you. Let me out.' with lip
   sync"; §18 "voice golden renders").
   1. Starts the Vite dev server and opens lab/voice.html in the installed Chrome.
   2. Renders every P1 line through the shipped AudioWorklet in an OfflineAudioContext.
   3. Renders the same jobs in Node with the same code and checks the samples are identical.
   4. Writes evidence/p1/voice/<id>.wav (48 kHz, 16-bit, stereo), <id>.lips.json (12-viseme
      timeline and word timings), <id>.png (spectrogram), golden.json (SHA-256 of the samples)
      and report.json, including the worklet's CPU cost per second of audio (§8 budget).
   5. Runs the offline speech-recognizer proxy (tools/asr-check.ps1) on 16 kHz copies.
   Usage: node tools/p1-voice.mjs [--update-golden]   Exits non-zero if a check fails. */
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';
import { spectrogramPng } from './lib/spectrogram.mjs';
import { toMono16k, writeWav } from './lib/wav.mjs';

const OUT = 'evidence/p1/voice';
const GOLDEN = 'tests/golden/voice.json';
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const UPDATE = process.argv.includes('--update-golden');
mkdirSync(`${OUT}/asr`, { recursive: true });
mkdirSync('tests/golden', { recursive: true });

/* Chrome and Node run different V8 versions whose Math.exp/pow/tanh can differ in the last
   bit, so the worklet is compared with Node to a tolerance; golden hashes are per engine. */
const WORKLET_TOLERANCE = 1e-6;
const sha = (f32) => createHash('sha256').update(Buffer.from(f32.buffer, f32.byteOffset, f32.byteLength)).digest('hex');
const fromB64 = (s) => { const b = Buffer.from(s, 'base64'); return new Float32Array(b.buffer, b.byteOffset, b.byteLength / 4); };

/* Distractors for the closed-set check: confusable sentences, plus the other lines. */
const DISTRACTORS = [
  'I remember you. Let me in.', 'I remember Ruth. Let me out.', 'I remember who let me out.', 'I resemble you. Let me out.',
  'I remember you. Get me out.', 'I remember you. Let him out.', 'I am a member too. Let me out.', 'Remember me. Let you out.',
  'Thanks. Now keep your light on. They follow it.', 'Thanks. Now keep your head low. They follow it.', 'Thanks. Now keep your light low. They saw it.',
  'Are you real? We are all real down here.', 'Are you ready? We are all ready down here.', 'Are you here? We are all here down there.',
  "The Echo isn't a prison. It's a cathedral.", "The Echo is a prison. It's a cathedral.", "The echo isn't a person. It's a cathedral.",
  'You took my water.', 'The facility is dark and something is wrong with the air.',
];

const server = await createServer({ server: { port: 5199, strictPort: true }, logLevel: 'error' });
await server.listen();
const browser = await puppeteer.launch({
  executablePath: CHROME, headless: true,
  userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p1v-')),
  args: ['--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required'],
});
const report = { startedAt: new Date().toISOString(), chrome: await browser.version(), hostGpus: hostGpus(), lines: [], checks: {} };
let failed = false;
const check = (name, pass, detail = {}) => { report.checks[name] = { pass, ...detail }; if (!pass) failed = true; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };

try {
  const page = await browser.newPage();
  const consoleLines = [];
  /* The dev server's own client logs "[vite] connecting" at debug level; anything else counts. */
  page.on('console', (m) => { if (!m.text().startsWith('[vite]')) consoleLines.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => consoleLines.push(`pageerror: ${e.message}`));
  await page.goto('http://localhost:5199/lab/voice.html', { waitUntil: 'load' });
  await page.waitForFunction(() => document.title === 'voice lab ready', { timeout: 60000 });
  const lines = await page.evaluate(() => window.__voiceLab.lines);

  /* Node renders with the same modules, through Vite's SSR loader. */
  const { p1Line } = await server.ssrLoadModule('/src/audio/voices.ts');
  const { renderJob } = await server.ssrLoadModule('/src/audio/worklets/voice-mix.ts');
  const T = await server.ssrLoadModule('/src/core/tuning.ts');
  const golden = UPDATE ? {} : JSON.parse(readFileSync(GOLDEN, 'utf8').replace(/^\uFEFF/, '') || '{}');
  const asrJobs = [];

  for (const line of lines) {
    const r = await page.evaluate((id) => window.__voiceLab.renderLine(id), line.id);
    const left = fromB64(r.left);
    const right = fromB64(r.right);
    const [nl, nr] = renderJob(p1Line(line.id).job, r.sampleRate);
    const chromeHash = sha(left) + sha(right);
    const nodeHash = sha(nl) + sha(nr);
    const identical = chromeHash === nodeHash;
    let firstDiff = -1, maxDiff = 0;
    for (let i = 0; i < Math.min(left.length, nl.length); i++) { const d = Math.abs(left[i] - nl[i]); if (d > 0 && firstDiff < 0) firstDiff = i; if (d > maxDiff) maxDiff = d; }
    for (let i = 0; i < Math.min(right.length, nr.length); i++) maxDiff = Math.max(maxDiff, Math.abs(right[i] - nr[i]));
    const sameLength = left.length === nl.length;

    let peak = 0, sum = 0, voiced = 0;
    for (let i = 0; i < left.length; i++) {
      const m = 0.5 * (left[i] + right[i]);
      peak = Math.max(peak, Math.abs(left[i]), Math.abs(right[i]));
      if (Math.abs(m) > 0.003) { sum += m * m; voiced++; }
    }
    const rmsDb = 10 * Math.log10(sum / Math.max(1, voiced));
    /* WAV level: voiced RMS to the target, peaks kept under -1 dBFS. The game itself mixes
       voices at the dialogue reference level; this gain is for listening only. */
    const gain = Math.min(10 ** ((T.VOICE_TARGET_RMS_DB - rmsDb) / 20), 0.891 / peak);
    const outL = left.map((x) => x * gain);
    const outR = right.map((x) => x * gain);
    writeWav(`${OUT}/${line.id}.wav`, [outL, outR], r.sampleRate);
    const mono = outL.map((x, i) => 0.5 * (x + outR[i]));
    writeFileSync(`${OUT}/${line.id}.png`, spectrogramPng(mono, r.sampleRate, { maxHz: 8000 }));
    writeFileSync(`${OUT}/${line.id}.lips.json`, JSON.stringify({ text: r.text, durationS: r.durationS, visemeNames: ['rest', 'MBP', 'FV', 'TH', 'LTDN', 'KG', 'SZ', 'R', 'OO', 'AA', 'OH', 'EE'], visemes: r.visemes, words: r.words }, null, 1));
    writeWav(`${OUT}/asr/${line.id}.wav`, [toMono16k([mono], r.sampleRate)], 16000);
    if (line.speaker !== 'hum') asrJobs.push({ wav: `${OUT}/asr/${line.id}.wav`, expected: line.text.replace(/\{\d\}/g, ''), distractors: DISTRACTORS.filter((d) => d !== line.text.replace(/\{\d\}/g, '')) });

    const audioS = r.length / r.sampleRate;
    const entry = {
      id: line.id, speaker: line.speaker, text: line.text, durationS: +audioS.toFixed(3),
      layers: p1Line(line.id).job.layers.length,
      chromeRenderMs: +r.renderMs.toFixed(1), cpuPercentOfOneCore: +(100 * r.renderMs / 1000 / audioS).toFixed(2),
      peakRaw: +peak.toFixed(4), voicedRmsDbRaw: +rmsDb.toFixed(1), wavGainDb: +(20 * Math.log10(gain)).toFixed(1),
      visemeKeys: r.visemes.length, words: r.words,
      sha256: chromeHash.slice(0, 64), workletBitIdenticalToNode: identical,
      workletVsNodeMaxError: maxDiff, workletVsNodeMaxErrorDb: maxDiff > 0 ? +(20 * Math.log10(maxDiff)).toFixed(1) : null,
      workletMatchesNode: sameLength && maxDiff < WORKLET_TOLERANCE,
    };
    if (UPDATE) golden[line.id] = { chrome: chromeHash, node: nodeHash };
    entry.matchesGolden = golden[line.id]?.chrome === chromeHash;
    report.lines.push(entry);
    console.log(`${line.id.padEnd(22)} ${audioS.toFixed(2)} s  ${entry.layers} layer(s)  worklet ${r.renderMs.toFixed(0)} ms (${entry.cpuPercentOfOneCore}% of a core)  vs node ${identical ? 'bit-identical' : `max error ${entry.workletVsNodeMaxErrorDb} dB`}  golden ${entry.matchesGolden}`);
  }
  if (UPDATE) writeFileSync(GOLDEN, JSON.stringify(golden, null, 2));

  check('every line rendered through the AudioWorklet', report.lines.length === lines.length, { lines: report.lines.length });
  check('worklet output matches the Node render (max error under -120 dB)', report.lines.every((l) => l.workletMatchesNode), { worstDb: Math.max(...report.lines.map((l) => l.workletVsNodeMaxErrorDb ?? -Infinity)) });
  check('renders match the golden hashes', report.lines.every((l) => l.matchesGolden), { updated: UPDATE });
  const single = report.lines.filter((l) => l.layers === 1);
  const worst = Math.max(...single.map((l) => l.cpuPercentOfOneCore));
  check('one voice costs under 15% of one core (§8 mix budget)', worst < 15, { worstPercent: worst });
  const echo = report.lines.find((l) => l.id === 'echo-let-me-out');
  report.checks.echoChorusCost = { percentOfOneCore: echo?.cpuPercentOfOneCore, layers: echo?.layers };
  const gate = report.lines.find((l) => l.id === 'maren-let-me-out');
  check('gate line has a lip timeline', (gate?.visemeKeys ?? 0) >= 8, { visemeKeys: gate?.visemeKeys });
  check('lab page console clean', consoleLines.length === 0, { console: consoleLines });

  /* Recognizer proxy */
  writeFileSync(`${OUT}/asr/jobs.json`, JSON.stringify(asrJobs, null, 1));
  execFileSync('powershell', ['-NoProfile', '-File', 'tools/asr-check.ps1', '-Jobs', `${OUT}/asr/jobs.json`, '-Out', `${OUT}/asr/result.json`], { stdio: 'inherit' });
  report.asr = JSON.parse(readFileSync(`${OUT}/asr/result.json`, 'utf8').replace(/^\uFEFF/, ''));
} finally {
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
  await browser.close();
  await server.close();
}
console.log(failed ? 'voice evidence: a check FAILED' : 'voice evidence: all checks passed');
process.exit(failed ? 1 : 0);
