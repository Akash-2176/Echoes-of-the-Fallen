/* P2 evidence (§17 P2 gate: "playable from the consent form to the facility door; 60 fps
   measured on the low-power GPU; all §10 budgets reported").

   Drives the real game (index.html) in the installed Chrome, with the low-power adapter
   requested, from the consent form to the facility door:
     form -> Sign -> the opening drive (radio lines captured) -> arrival -> the guard hut
     (dead radio, keycard, journal) -> Tess, Choice 1 by her hand -> the four relay towers
     (held repairs) -> the desktop-radio offer (declined) -> nightfall and the first Walker ->
     the facility door and the end card.
   Maren is moved between objectives with the level's evidence hooks (teleportLook, setElapsed);
   every action goes through the real input, interaction and story path, and each step is
   checked against the story's own variables. Walking the route is the human kit's job.

   Writes evidence/p2/: report.json, stills/*.png, and prints PASS/FAIL per check.
   usage: node tools/p2-evidence.mjs */
import { mkdirSync, writeFileSync, rmSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';

const OUT = 'evidence/p2';
const STILLS = `${OUT}/stills`;
mkdirSync(STILLS, { recursive: true });
const BUDGET = { frameP95Ms: 16.7, drawCalls: 350, triangles: 1.2e6, gpuMemMB: 900, heapMB: 600, firstFrameMs: 2000, firstPlayableMs: 8000, firstPlayableCachedMs: 3000 };
const report = { when: new Date().toISOString(), host: hostGpus(), checks: {}, beats: [], measures: {} };
let failed = false;
const check = (name, pass, detail = {}) => {
  report.checks[name] = { pass, ...detail };
  if (!pass) failed = true;
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail).slice(0, 300)}`);
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const server = await createServer({ server: { port: 5199, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
const URL = 'http://localhost:5199/?power=low-power';
const profile = mkdtempSync(join(tmpdir(), 'echoes-p2-'));

async function open() {
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, userDataDir: profile,
    defaultViewport: { width: 1920, height: 1080 }, args: ['--autoplay-policy=no-user-gesture-required', '--enable-precise-memory-info'],
  });
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { const t = m.text(); if (m.type() === 'error' || m.type() === 'warning') logs.push(`${m.type()}: ${t.slice(0, 300)}`); });
  page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));
  return { browser, page, logs };
}

async function boot(page) {
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__echoesBoot?.firstFrameMs && window.__echoesBoot.hitAreas, { timeout: 30000 });
  const firstFrameMs = await page.evaluate(() => window.__echoesBoot.firstFrameMs);
  const areas = await page.evaluate(() => window.__echoesBoot.hitAreas());
  const signAt = await page.evaluate(() => performance.now());
  await page.mouse.click(areas.sign.x + areas.sign.w / 2, areas.sign.y + areas.sign.h / 2);
  await page.waitForFunction(() => window.__echoesBoot.firstPlayableMs || window.__echoesBoot.errors.length, { timeout: 120000 });
  const b = await page.evaluate(() => ({ fp: window.__echoesBoot.firstPlayableMs, errors: window.__echoesBoot.errors, gen: window.__echoesBoot.generation, adapter: window.__echoesBoot.capability?.adapter ?? null, setup: window.__echoesBoot.levelSetupMs }));
  return { firstFrameMs, signAt, ...b };
}

const probe = (page) => page.evaluate(() => window.__echoesBoot.gate.probe());
const gate = (page, fn, ...args) => page.evaluate((f, a) => window.__echoesBoot.gate[f](...a), fn, args);
const shot = (page, name) => page.screenshot({ path: `${STILLS}/${name}.png` });
const flags = async (page) => (await probe(page)).flags;
const focus = (page) => page.evaluate(() => window.__echoesBoot.gate.interact.focused());

/** Stands STAND_M short of a target, approaching from `from` (a room, platform or path point
    whose height is the floor's), faces it, waits for the interaction focus, then presses or
    holds interact. Returns the focused id. */
const STAND_M = 0.9;
async function act(page, from, target, holdS = 0) {
  const dx = from.x - target.x, dz = from.z - target.z, d = Math.hypot(dx, dz) || 1;
  const feet = { x: target.x + dx / d * STAND_M, z: target.z + dz / d * STAND_M, ...(from.y !== undefined ? { y: from.y } : {}) };
  await gate(page, 'teleportLook', feet, target);
  await sleep(600);
  await gate(page, 'teleportLook', await page.evaluate(() => { const f = window.__echoesBoot.gate.player.feet; return { x: f.x, y: f.y, z: f.z }; }), target);
  await sleep(300);
  const focused = await focus(page);
  if (holdS > 0) {
    await gate(page, 'setVirtual', { held: ['interact'], pressed: ['interact'] });
    await sleep(holdS * 1000 + 600);
  } else {
    await gate(page, 'setVirtual', { pressed: ['interact'] });
    await sleep(300);
  }
  await gate(page, 'setVirtual', null);
  await sleep(500);
  return focused;
}

try {
  /* ---------- 1. Cold boot: form, Sign, first playable ---------- */
  let { browser, page, logs } = await open();
  const b1 = await boot(page);
  report.measures.coldBoot = b1;
  report.adapter = b1.adapter;
  check('consent form drawn under 2 s', b1.firstFrameMs < BUDGET.firstFrameMs, { ms: Math.round(b1.firstFrameMs) });
  check('Level 1 starts with no errors', b1.errors.length === 0, { errors: b1.errors });
  check('first playable under 8 s on first visit', b1.fp < BUDGET.firstPlayableMs, { msFromLoad: Math.round(b1.fp), msFromSign: Math.round(b1.fp - b1.signAt), terrain: b1.gen });

  /* ---------- 2. The drive and the radio ---------- */
  const radioLines = new Set();
  const driveStart = Date.now();
  while (Date.now() - driveStart < 30000) {
    const t = await page.$eval('#live', (e) => e.textContent ?? '');
    if (t) radioLines.add(t);
    await sleep(250);
  }
  await shot(page, '01-drive');
  const pDrive = await probe(page);
  report.beats.push({ step: 'drive', probe: pDrive, radioLines: [...radioLines] });
  check('the car drives up the road with the radio on', pDrive.drive.s > 0 && radioLines.size > 0, { metres: Math.round(pDrive.drive.s), lines: [...radioLines] });
  await gate(page, 'skipDrive');
  await sleep(2500);
  const pArr = await probe(page);
  await shot(page, '02-arrival');
  check('arrival: out of the car at the gate', pArr.drive.done && pArr.beat !== 'drive', { beat: pArr.beat, feet: pArr.feet });

  /* ---------- 3. The guard hut ---------- */
  await page.waitForFunction(() => window.__echoesBoot.gate.lateDone || window.__echoesBoot.errors.length, { timeout: 180000 });
  const A = await gate(page, 'anchors');
  const inside = A['guardHut.interiorAnchor'];
  const f1 = await act(page, inside, A['guardHut.radioAnchor']);
  const f2 = await act(page, inside, A['guardHut.keycardAnchor']);
  const f3 = await act(page, inside, A['guardHut.journalAnchor']);
  await shot(page, '03-guard-hut');
  const fl1 = await flags(page);
  check('guard hut: radio lifted, keycard taken, journal read', fl1.has_keycard === true && fl1.journal_read === true, { focused: [f1, f2, f3], flags: fl1 });

  /* ---------- 4. Tess and Choice 1 (by her hand) ---------- */
  await gate(page, 'teleportLook', { x: -2.6, z: -262.5 }, { x: -2.6, y: 259, z: -259.5 });
  await sleep(1500);
  const A2 = await gate(page, 'anchors');
  await shot(page, '04-tess');
  const f4 = await act(page, { x: -2.6, z: -262.5 }, A2['tess.hand']);
  await sleep(4000);
  const fl2 = await flags(page);
  const hand = A2['tess.hand'];
  await gate(page, 'teleportLook', { x: hand.x + 0.4, z: hand.z - 3.2 }, { x: hand.x, y: hand.y + 0.6, z: hand.z });
  await sleep(700);
  await shot(page, '05-tess-helped');
  const pT = await probe(page);
  check('Choice 1 made physically: Tess helped by her hand', fl2.tess_helped === true, { focused: f4, beat: pT.beat, mode: pT.mode, eyeY: pT.eyeY, feet: pT.feet, tessHand: A2['tess.hand'], flags: fl2 });

  /* ---------- 5. The four relay towers ---------- */
  const towerFocus = [];
  for (const n of [1, 2, 3, 4]) {
    /* The junction box is at the tower's foot: approach it from outside the legs. */
    const beacon = A[`tower${n}.beaconAnchor`], rep = A[`tower${n}.repairAnchor`];
    const ox = rep.x - beacon.x, oz = rep.z - beacon.z, ol = Math.hypot(ox, oz) || 1;
    /* A player whose hold slips (sliding on the hilltop) holds again: two attempts at most. */
    let tries = 0, done = false, focused = null;
    while (!done && tries < 2) {
      tries++;
      focused = await act(page, { x: rep.x + ox / ol * 3, z: rep.z + oz / ol * 3 }, rep, 2.5);
      done = (await flags(page))[`tower_${n}`] === true;
    }
    towerFocus.push({ focused, tries });
    if (n === 1) await shot(page, '06-tower-1');
  }
  await sleep(1500);
  const fl3 = await flags(page);
  check('all four relay towers repaired by holding interact; the signal completes', [1, 2, 3, 4].every((n) => fl3[`tower_${n}`]) && fl3.signal_complete === true, { focused: towerFocus, flags: fl3 });
  await shot(page, '07-pip-offer');
  const offered = await page.evaluate(() => [...document.querySelectorAll('button')].map((x) => x.textContent));
  await page.evaluate(() => [...document.querySelectorAll('button')].find((x) => x.textContent === 'Leave it')?.click());
  await sleep(800);
  const fl4 = await flags(page);
  check('the desktop radio is offered, with a plain decline', fl4.pip_offered === true, { buttons: offered });

  /* ---------- 6. Nightfall and the first Walker ---------- */
  /* Facing the east fence line, 130 m off: where §13's first crossing can happen. */
  await gate(page, 'teleportLook', { x: 40, z: -330 }, { x: 170, y: 263, z: -330 });
  await gate(page, 'setElapsed', 6 * 60 - 2);
  await sleep(45000);
  const pNight = await probe(page);
  await shot(page, '08-night');
  check('nightfall: the first Walker crosses the fence far off, then they come out', pNight.night > 0.85 && pNight.walkerSpawns > 0 && pNight.firstCrossing === true, { night: pNight.night, alive: pNight.walkers, spawned: pNight.walkerSpawns, firstFenceCrossing: pNight.firstCrossing });

  /* ---------- 7. Frame time and budgets on the low-power adapter (night, grounds) ---------- */
  await gate(page, 'teleportLook', { x: 0, z: -300 }, { x: 0, y: 262, z: -430 });
  await sleep(11000);
  const m = await page.evaluate(() => ({
    frames: window.__echoesBoot.frameStats(), info: window.__echoesBoot.renderInfo(),
    heapMB: performance.memory ? performance.memory.usedJSHeapSize / 1048576 : null,
  }));
  report.measures.night = m;
  check('frame time p95 under 16.7 ms (low-power adapter, 1920 x 1080, night)', m.frames.p95Ms < BUDGET.frameP95Ms, { p95Ms: +m.frames.p95Ms.toFixed(2), meanMs: +m.frames.meanMs.toFixed(2), adapter: b1.adapter });
  check('draw calls within the Ridge budget (350)', m.info.drawCalls <= BUDGET.drawCalls, { drawCalls: m.info.drawCalls });
  check('triangles on screen under 1.2 M', m.info.triangles <= BUDGET.triangles, { triangles: m.info.triangles });
  check('GPU memory under 900 MB', m.info.memory.total / 1048576 < BUDGET.gpuMemMB, { mb: +(m.info.memory.total / 1048576).toFixed(1) });
  check('JS heap under 600 MB', m.heapMB !== null && m.heapMB < BUDGET.heapMB, { mb: m.heapMB && +m.heapMB.toFixed(1) });

  /* ---------- 8. The facility door ---------- */
  const reader = A['facility.readerAnchor'];
  /* At night a Walker can catch Maren on the way (lost thread, back to the checkpoint): she tries again. */
  let f5 = null, doorTries = 0, pEnd = await probe(page);
  while (!pEnd.ended && doorTries < 3) {
    doorTries++;
    if (pEnd.mode === 'lost') await sleep(6000);
    f5 = await act(page, { x: reader.x, z: reader.z + 3 }, reader);
    await sleep(6000);
    pEnd = await probe(page);
  }
  await shot(page, '09-facility-door');
  check('the facility door ends Level 1 (end card)', pEnd.ended === true && pEnd.flags.door_reached === true, { focused: f5, tries: doorTries, beat: pEnd.beat });
  const errs = await page.evaluate(() => window.__echoesBoot.errors);
  check('no runtime errors through the run', errs.length === 0 && !logs.some((l) => l.startsWith('pageerror')), { errors: errs, console: logs.slice(0, 10) });
  await browser.close();

  /* ---------- 9. Second visit: first playable from cache ---------- */
  ({ browser, page, logs } = await open());
  const b2 = await boot(page);
  report.measures.cachedBoot = b2;
  check('first playable under 3 s from cache', b2.fp < BUDGET.firstPlayableCachedMs, { msFromLoad: Math.round(b2.fp), msFromSign: Math.round(b2.fp - b2.signAt), terrain: b2.gen });
  await browser.close();
} catch (err) {
  check('p2 evidence run', false, { error: String(err?.stack ?? err) });
} finally {
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
  await server.close();
  rmSync(profile, { recursive: true, force: true });
}
process.exit(failed ? 1 : 0);
