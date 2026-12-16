/* P1 document evidence (§17 P1 "one HTML-in-Canvas document"; §9 feature 9: selectable, read
   by screen readers, searchable with Ctrl+F).
   Uses lab/ink.html (the ward room with Maren's journal open on the bed) and writes
   evidence/p1/documents/:
     write-on-*.png, write-on.webm   the page written on stroke by stroke (first 6 s, 30 fps)
     selection.png                   a real mouse drag across the 3D page, and the DOM selection
     find.png                        Blink's find (window.find) landing on a phrase on the page
     report.json                     checks, the accessibility-tree text, paint counts
   Usage: node tools/p1-documents.mjs   Exits non-zero if a check fails. */
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';
import { decodePng } from './lib/png.mjs';

const OUT = 'evidence/p1/documents';
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const W = 1920, H = 1080;
mkdirSync(`${OUT}/frames`, { recursive: true });
const JOURNAL = { eye: [-2.06, 0.93, 0.33], yawDeg: 26.6, pitchDeg: -44.4, mode: 'default', stage: 9, debugView: 0 };

const report = { startedAt: new Date().toISOString(), hostGpus: hostGpus(), checks: {} };
let failed = false;
const check = (name, pass, detail = {}) => { report.checks[name] = { pass, ...detail }; if (!pass) failed = true; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };

const server = await createServer({ server: { port: 5196, strictPort: true }, logLevel: 'error' });
await server.listen();
const browser = await puppeteer.launch({
  executablePath: CHROME, headless: true, defaultViewport: { width: W, height: H },
  userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p1d-')),
  args: ['--no-first-run', '--no-default-browser-check'],
});
const consoleLines = [];
try {
  const page = await browser.newPage();
  page.on('console', (m) => { const t = m.text(); if (!t.startsWith('[vite]') && !t.includes('powerPreference option is currently ignored')) consoleLines.push(`${m.type()}: ${t}`); });
  page.on('pageerror', (e) => consoleLines.push(`pageerror: ${e.message}`));
  await page.goto('http://localhost:5196/lab/ink.html', { waitUntil: 'load' });
  await page.waitForFunction(() => document.title.startsWith('ink lab'), { timeout: 120000 });
  report.chrome = await browser.version();
  report.adapter = await page.evaluate(() => window.__inkLab.adapter);
  const info = await page.evaluate(() => ({ mode: window.__inkLab.page.mode, writeDuration: window.__inkLab.page.writeDuration, text: window.__inkLab.page.text() }));
  report.page = info;
  check('the page is live HTML drawn with HTML-in-Canvas', info.mode === 'html-in-canvas', { mode: info.mode });

  const set = (p) => page.evaluate(async (q) => { window.__inkLab.set(q); await window.__inkLab.settle(); }, p);

  /* ---- Write-on ---- */
  const inkCount = async (path) => {
    const img = decodePng(Buffer.from(await page.screenshot({ path, type: 'png' })));
    /* Dark pixels inside the page's screen rectangle. */
    const tl = await page.evaluate(() => window.__inkLab.page.screenOf(0.08, 0.06));
    const br = await page.evaluate(() => window.__inkLab.page.screenOf(0.95, 0.6));
    let n = 0;
    for (let y = Math.floor(Math.min(tl.y, br.y)); y < Math.max(tl.y, br.y); y++) for (let x = Math.floor(Math.min(tl.x, br.x)); x < Math.max(tl.x, br.x); x++) {
      const i = (y * img.width + x) * 4;
      if (img.data[i] < 90 && img.data[i + 1] < 90) n++;
    }
    return n;
  };
  const counts = [];
  for (const [i, frac] of [0, 0.1, 0.3, 0.6, 1].entries()) {
    await page.evaluate((s) => window.__inkLab.page.setWrite(s), info.writeDuration * frac + (frac === 1 ? 1 : 0));
    await set(JOURNAL);
    counts.push({ frac, inkPx: await inkCount(`${OUT}/write-on-${i}-${Math.round(frac * 100)}pct.png`) });
  }
  /* The measured box also holds the ruled lines and the page edge, so the 0% frame is the
     baseline: ink must grow at every step and the written page must add most of the ink. */
  const grown = counts.map((c) => c.inkPx - counts[0].inkPx);
  check('writing appears stroke by stroke (ink grows with pen time)', counts.every((c, i) => i === 0 || c.inkPx > counts[i - 1].inkPx) && grown[1] < grown[4] * 0.2 && grown[4] > counts[0].inkPx, { counts, inkAddedOverBaseline: grown });
  for (let f = 0; f < 180; f++) {
    await page.evaluate((s) => window.__inkLab.page.setWrite(s), f / 30);
    await set(JOURNAL);
    await page.screenshot({ path: `${OUT}/frames/w${String(f).padStart(3, '0')}.png`, type: 'png', clip: { x: 360, y: 180, width: 1200, height: 720 } });
  }
  try {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '30', '-i', `${OUT}/frames/w%03d.png`, '-c:v', 'libvpx-vp9', '-b:v', '0', '-crf', '30', '-pix_fmt', 'yuv420p', `${OUT}/write-on.webm`]);
    rmSync(`${OUT}/frames`, { recursive: true, force: true }); // the video holds them
  } catch (e) { check('write-on video encoded', false, { error: String(e) }); }
  await page.evaluate(() => window.__inkLab.page.setWrite(1e9));
  await set(JOURNAL);

  /* ---- Selection by dragging on the 3D page ---- */
  const paints0 = await page.evaluate(() => window.__inkLab.page.paints());
  const a = await page.evaluate(() => window.__inkLab.page.wordBox('flashlight,'));
  const b = await page.evaluate(() => window.__inkLab.page.wordBox('batteries'));
  const pa = await page.evaluate((x, y) => window.__inkLab.page.screenOf(x, y), a.fx + a.fw * 0.05, a.fy + a.fh * 0.6);
  const pb = await page.evaluate((x, y) => window.__inkLab.page.screenOf(x, y), b.fx + b.fw * 0.97, b.fy + b.fh * 0.6);
  await page.mouse.move(pa.x, pa.y);
  await page.mouse.down();
  for (let i = 1; i <= 12; i++) await page.mouse.move(pa.x + (pb.x - pa.x) * i / 12, pa.y + (pb.y - pa.y) * i / 12);
  await page.mouse.up();
  await set(JOURNAL);
  const selected = await page.evaluate(() => window.__inkLab.page.selected());
  const paints1 = await page.evaluate(() => window.__inkLab.page.paints());
  await page.screenshot({ path: `${OUT}/selection.png`, type: 'png' });
  check('dragging across the 3D page selects the real text', /flashlight,\s+two\s+batteries/.test(selected), { selected, from: pa, to: pb });
  check('the selection repaints the page texture (live)', paints1 > paints0, { paintsBefore: paints0, paintsAfter: paints1 });
  /* The highlight is visible on the 3D page: amber pixels near the selected words. */
  const amber = async () => {
    const img = decodePng(Buffer.from(await page.screenshot({ type: 'png' })));
    let n = 0;
    for (let i = 0; i < img.data.length; i += 4) { const r = img.data[i], g = img.data[i + 1], bl = img.data[i + 2]; if (r > 150 && r - bl > 45 && g > 100) n++; }
    return n;
  };
  const amberSelected = await amber();
  await page.evaluate(() => window.__inkLab.page.clearSelection());
  await set(JOURNAL);
  const amberNone = await amber();
  check('the selection highlight is drawn on the 3D page', amberSelected > amberNone + 300, { amberPixelsSelected: amberSelected, amberPixelsCleared: amberNone });

  /* ---- Find (Blink's find; the find bar itself is browser UI, checked in the human kit) ---- */
  const lines = await page.evaluate(() => [...document.querySelectorAll('article span.l')].map((l) => l.textContent));
  report.pageLines = lines;
  const PHRASE = 'thirty-nine years';
  check('the find phrase sits within one written line', lines.some((l) => l.includes(PHRASE)), { phrase: PHRASE });
  const found = await page.evaluate((q) => window.__inkLab.page.find(q), PHRASE);
  await set(JOURNAL);
  const foundSel = await page.evaluate(() => window.__inkLab.page.selected());
  await page.screenshot({ path: `${OUT}/find.png`, type: 'png' });
  check('find locates a phrase on the page and highlights it', found && foundSel === PHRASE, { found, selection: foundSel, amberPixels: await amber() });

  /* ---- Screen readers: the page is in the accessibility tree ---- */
  /* The full accessibility tree over CDP: the page's static text, in document order. */
  const cdp = await page.createCDPSession();
  const { nodes } = await cdp.send('Accessibility.getFullAXTree');
  const staticText = nodes.filter((n) => n.role?.value === 'StaticText' && !n.ignored).map((n) => n.name?.value ?? '');
  const axText = staticText.join('').replace(/\s+/g, ' ');
  const roles = [...new Set(nodes.filter((n) => !n.ignored).map((n) => n.role?.value))];
  report.axText = axText;
  check('screen readers get the page text', axText.includes('You came for him.') && axText.includes('Ashmoor') && roles.includes('heading') && roles.includes('paragraph'), { roles, sample: axText.slice(0, 160) });
  check('console clean', consoleLines.length === 0, { lines: consoleLines.slice(0, 10) });
} catch (e) {
  check('documents evidence run', false, { error: String(e?.stack ?? e) });
} finally {
  await browser.close();
  await server.close();
  report.finishedAt = new Date().toISOString();
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
}
process.exit(failed ? 1 : 0);
