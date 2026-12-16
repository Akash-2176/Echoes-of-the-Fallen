/* P0 gate evidence (§17: "Boots to a drawn consent form in under 2 s; save and reload round-trip
   passes"). Drives the installed Google Chrome against `npm run preview`, with a fresh profile,
   the cache disabled and the network throttled to 50 Mbps (§10 first-frame condition).
   Writes screenshots and evidence/p0/report.json. Exits non-zero if the gate fails.
   Usage: node tools/p0-evidence.mjs [url] [--headful] [--low-power [--force-low-power]]   (preview must be running)
   --low-power puts ?power=low-power in the page, which passes powerPreference 'low-power' to
   requestAdapter; --force-low-power also adds Chrome's switch that enforces it. The report
   records the adapter granted (report.gpu) and the host's physical GPUs (report.hostGpus). */
import { mkdirSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { isDeepStrictEqual } from 'node:util';
import puppeteer from 'puppeteer-core';
import { hostGpus } from './host-gpus.mjs';

const HEADFUL = process.argv.includes('--headful');
const LOW_POWER = process.argv.includes('--low-power');
const BASE = process.argv.find((a) => a.startsWith('http')) ?? 'http://localhost:4173/';
const URL = LOW_POWER ? `${BASE}${BASE.includes('?') ? '&' : '?'}power=low-power` : BASE;
const CHROME = process.env.CHROME_PATH ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const FORCED = LOW_POWER && process.argv.includes('--force-low-power');
const MODE = `${HEADFUL ? 'headful' : 'headless'}${LOW_POWER ? '-lowpower' : ''}${FORCED ? '-forced' : ''}`;
const OUT = MODE === 'headless' ? 'evidence/p0' : `evidence/p0/${MODE}`;
const FIRST_FRAME_LIMIT_MS = 2000; // FIRST_FRAME_MS, §10
mkdirSync(OUT, { recursive: true });

const report = { url: URL, mode: MODE, startedAt: new Date().toISOString(), checks: {}, console: [] };
const check = (name, pass, detail) => { report.checks[name] = { pass, ...detail }; console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail)}`); };

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: !HEADFUL,
  userDataDir: mkdtempSync(join(tmpdir(), 'echoes-p0-')),
  args: [
    '--no-first-run', '--no-default-browser-check', '--window-size=1600,1000',
    // Chrome on Windows ignores requestAdapter's powerPreference (crbug.com/369219127).
    // --force-low-power adds the switch that does force it; on a machine without an
    // integrated GPU that switch leaves WebGPU with no adapter (recorded in DECISIONS #23).
    ...(FORCED ? ['--use-webgpu-power-preference=force-low-power'] : []),
  ],
  defaultViewport: { width: 1600, height: 1000, deviceScaleFactor: 1 },
});

try {
  report.chromeVersion = await browser.version();
  const page = await browser.newPage();
  page.on('console', (m) => report.console.push(`${m.type()}: ${m.text()}`));
  page.on('pageerror', (e) => report.console.push(`pageerror: ${e.message}`));
  const cdp = await page.createCDPSession();
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions', {
    offline: false, latency: 20, downloadThroughput: 50e6 / 8, uploadThroughput: 10e6 / 8,
  });
  await page.setCacheEnabled(false);

  /* 1. First frame of the consent form, cold, at 50 Mbps. */
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__echoesBoot?.firstFrameMs !== undefined, { timeout: 15000 });
  await page.waitForFunction(
    () => window.__echoesBoot.renderer !== undefined || window.__echoesBoot.errors.length > 0,
    { timeout: 20000 },
  );
  const boot1 = await page.evaluate(() => ({
    firstFrameMs: window.__echoesBoot.firstFrameMs,
    capability: window.__echoesBoot.capability,
    renderer: window.__echoesBoot.renderer,
    errors: window.__echoesBoot.errors,
    crossOriginIsolated: window.crossOriginIsolated,
  }));
  report.boot = boot1;
  check('first frame under 2 s (cold, 50 Mbps)', boot1.firstFrameMs < FIRST_FRAME_LIMIT_MS, { ms: Math.round(boot1.firstFrameMs) });
  check('WebGPU renderer started (no fallback)', boot1.renderer?.backend === 'webgpu', { adapter: boot1.renderer?.adapter, errors: boot1.errors });
  check('cross-origin isolated (COOP + COEP)', boot1.crossOriginIsolated === true, {});
  await page.screenshot({ path: `${OUT}/01-consent-form.png` });

  /* 2. Toggle a row by clicking the drawing; the accessible checkbox must follow. */
  const areas = await page.evaluate(() => window.__echoesBoot.hitAreas());
  const row = areas.rows.find((r) => r.key === 'controllerLight');
  await page.mouse.click(row.rect.x + row.rect.w / 2, row.rect.y + row.rect.h / 2);
  const lightChecked = await page.$eval('input[name="controllerLight"]', (i) => i.checked);
  check('canvas click toggles the accessible checkbox', lightChecked === true, { controllerLight: lightChecked });
  await page.screenshot({ path: `${OUT}/02-row-toggled.png` });

  /* 3. Sign. */
  await page.mouse.click(areas.sign.x + areas.sign.w / 2, areas.sign.y + areas.sign.h / 2);
  await page.waitForFunction(() => window.__echoesBoot.running === true, { timeout: 15000 });
  await new Promise((r) => setTimeout(r, 2500));
  const boot2 = await page.evaluate(() => ({
    audio: window.__echoesBoot.audio,
    immersion: window.__echoesBoot.immersion,
    frameStats: window.__echoesBoot.frameStats(),
    saveError: window.__echoesBoot.saveError ?? null,
    /* What the browser actually holds now, not just what the request promises said. */
    actual: {
      fullscreen: document.fullscreenElement !== null,
      pointerLocked: document.pointerLockElement !== null,
    },
  }));
  report.afterSign = boot2;
  report.gpu = boot1.renderer?.adapter ?? null;
  report.hostGpus = hostGpus();
  check('sign starts the frame loop', boot2.frameStats.frames > 30, boot2.frameStats);
  check('audio unlocked by the Sign click', boot2.audio === 'running', { audio: boot2.audio });
  if (HEADFUL) {
    check('fullscreen granted in a visible window', boot2.immersion.fullscreen && boot2.actual.fullscreen, { ...boot2.actual });
    check('keyboard lock granted', boot2.immersion.keyboardLock === true, { notes: boot2.immersion.notes });
    check('raw (unadjusted) pointer lock granted', boot2.immersion.pointerLock === 'unadjusted' && boot2.actual.pointerLocked,
      { pointerLock: boot2.immersion.pointerLock, ...boot2.actual });
  } else {
    report.checks['immersion requests (informational, headless)'] = { pass: true, ...boot2.immersion, actual: boot2.actual };
  }
  await page.screenshot({ path: `${OUT}/03-after-sign.png` });

  /* 4. Read IndexedDB directly, independent of the game's own save code. */
  const readRaw = () => page.evaluate(() => new Promise((resolve, reject) => {
    const r = indexedDB.open('echoes-of-the-fallen');
    r.onerror = () => reject(r.error);
    r.onsuccess = () => {
      const db = r.result;
      const tx = db.transaction(['saves', 'meta'], 'readonly');
      const save = tx.objectStore('saves').get('auto');
      const consent = tx.objectStore('meta').get('consent');
      tx.oncomplete = () => { resolve({ save: save.result, consent: consent.result }); db.close(); };
    };
  }));
  const raw1 = await readRaw();
  check('autosave and consent written to IndexedDB', Boolean(raw1.save && raw1.consent?.controllerLight === true),
    { level: raw1.save?.level, checkpoint: raw1.save?.checkpoint, consent: raw1.consent });

  /* 5. Reload: the game must load the same save and restore the consent choices. */
  await page.reload({ waitUntil: 'load' });
  await page.waitForFunction(
    () => window.__echoesBoot?.loadedSave !== undefined || window.__echoesBoot?.saveError !== undefined,
    { timeout: 15000 },
  );
  const boot3 = await page.evaluate(() => ({
    loadedSave: window.__echoesBoot.loadedSave,
    storedConsent: window.__echoesBoot.storedConsent,
    saveError: window.__echoesBoot.saveError ?? null,
  }));
  const restoredLight = await page.$eval('input[name="controllerLight"]', (i) => i.checked);
  check('save and reload round-trip', isDeepStrictEqual(boot3.loadedSave, raw1.save) && boot3.saveError === null,
    { reloadedSave: boot3.loadedSave, saveError: boot3.saveError });
  check('consent choices restored after reload', restoredLight === true && isDeepStrictEqual(boot3.storedConsent, raw1.consent),
    { controllerLight: restoredLight });
  await page.screenshot({ path: `${OUT}/04-after-reload.png` });

  /* 6. A browser without WebGPU gets the ink-drawn requirement page. */
  const page2 = await browser.newPage();
  await page2.evaluateOnNewDocument(() => {
    Object.defineProperty(Navigator.prototype, 'gpu', { get: () => undefined, configurable: true });
  });
  await page2.goto(URL, { waitUntil: 'load' });
  await page2.waitForFunction(() => window.__echoesBoot?.firstFrameMs !== undefined, { timeout: 15000 });
  const live = await page2.$eval('#live', (e) => e.textContent);
  check('unsupported browser sees the requirement page', /Chrome 157/.test(live) && /WebGPU/.test(live), { live });
  await page2.screenshot({ path: `${OUT}/05-unsupported.png` });
} catch (err) {
  check('evidence run completed', false, { error: String(err) });
} finally {
  await browser.close();
  report.finishedAt = new Date().toISOString();
  report.gatePassed = Object.values(report.checks).every((c) => c.pass);
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
  console.log(`gate ${report.gatePassed ? 'PASSED' : 'FAILED'}; report at ${OUT}/report.json`);
  process.exit(report.gatePassed ? 0 : 1);
}
