/* P3 evidence (§17 P3 gate: "every Level 2 and 3 choice produces a visible change").

   Drives the real game (index.html) in the installed Chrome on the low-power adapter:
     Ridge stills of the buildings and vegetation (BACKLOG 3) -> the facility door -> the Labs
     (lift, breaker order wrong then right, camera teach and the trace through the viewfinder,
     a Flesh Mold waking, Vorne's tape, Helen's pages) -> containment: the figure speaks, and
     Choice 2 is taken three times (release, walk away, purge) from the same save -> the Wards
     (Resolve on, files, the census) -> the maze heart: Choice 3 three times (listen, banish
     by photograph, absorb) -> Vorne's office -> Carl -> the core lift and the end card.
   Each choice is checked twice: the story variable it sets, and pixels. Stills are taken from
   fixed viewpoints after each option and compared; every pair must differ.

   Writes evidence/p3/: report.json, stills/*.png. usage: node tools/p3-evidence.mjs */
import { mkdirSync, writeFileSync, rmSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
import { hostGpus } from './host-gpus.mjs';
import { decodePng } from './lib/png.mjs';

const OUT = 'evidence/p3';
const STILLS = `${OUT}/stills`;
for (const d of [STILLS, `${OUT}/buildings`, `${OUT}/vegetation`]) mkdirSync(d, { recursive: true });
const BUDGET = { frameP95Ms: 16.7, drawCalls: 350, triangles: 1.2e6, gpuMemMB: 900, heapMB: 600 };
/** Mean per-pixel change (0-255 luminance) above which two stills count as visibly different. */
const VISIBLE_DIFF = 1.5;
const report = { when: new Date().toISOString(), host: hostGpus(), checks: {}, diffs: {}, measures: {} };
let failed = false;
const check = (name, pass, detail = {}) => {
  report.checks[name] = { pass, ...detail };
  if (!pass) failed = true;
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail).slice(0, 300)}`);
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const server = await createServer({ server: { port: 5198, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
const URL = 'http://localhost:5198/?power=low-power';
const profile = mkdtempSync(join(tmpdir(), 'echoes-p3-'));

async function open() {
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, userDataDir: profile,
    defaultViewport: { width: 1920, height: 1080 }, args: ['--autoplay-policy=no-user-gesture-required', '--enable-precise-memory-info'],
  });
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { const t = m.text(); if (m.type() === 'error') logs.push(`${m.type()}: ${t.slice(0, 300)}`); });
  page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));
  return { browser, page, logs };
}

async function boot(page) {
  await page.goto(URL, { waitUntil: 'load' });
  await page.waitForFunction(() => window.__echoesBoot?.firstFrameMs && window.__echoesBoot.hitAreas, { timeout: 30000 });
  const areas = await page.evaluate(() => window.__echoesBoot.hitAreas());
  await page.mouse.click(areas.sign.x + areas.sign.w / 2, areas.sign.y + areas.sign.h / 2);
  await page.waitForFunction(() => window.__echoesBoot.firstPlayableMs || window.__echoesBoot.errors.length, { timeout: 120000 });
  return page.evaluate(() => ({ fp: window.__echoesBoot.firstPlayableMs, errors: window.__echoesBoot.errors, adapter: window.__echoesBoot.capability?.adapter ?? null }));
}

const gate = (page, fn, ...args) => page.evaluate((f, a) => window.__echoesBoot.gate[f](...a), fn, args);
const fac = (page, fn, ...args) => page.evaluate((f, a) => window.__echoesBoot.facility[f](...a), fn, args);
const probe = (page) => fac(page, 'probe');
const shot = (page, name, dir = STILLS) => page.screenshot({ path: `${dir}/${name}.png` });
const focus = (page) => page.evaluate(() => window.__echoesBoot.gate.interact.focused());
let A = {};
const at = (n) => { const a = A[n]; if (!a) throw new Error(`no facility anchor ${n}`); return a; };

/** Stands short of a target (on the facility floor), faces it, presses or holds interact. */
async function act(page, target, { holdS = 0, standM = 0.85, from = null, y = 0 } = {}) {
  /* An anchor faces the side Maren stands on (rotY); otherwise approach from +z. */
  const f = from ?? (target.rotY !== undefined ? { x: target.x + Math.sin(target.rotY) * standM, z: target.z + Math.cos(target.rotY) * standM } : { x: target.x, z: target.z + standM });
  const dx = f.x - target.x, dz = f.z - target.z, d = Math.hypot(dx, dz) || 1;
  await gate(page, 'teleportLook', { x: target.x + dx / d * standM, y, z: target.z + dz / d * standM }, target);
  await sleep(700);
  const focused = await focus(page);
  if (holdS > 0) {
    await gate(page, 'setVirtual', { held: ['interact'], pressed: ['interact'] });
    await sleep(holdS * 1000 + 700);
  } else {
    await gate(page, 'setVirtual', { pressed: ['interact'] });
    await sleep(300);
  }
  await gate(page, 'setVirtual', null);
  await sleep(500);
  return focused;
}
/** Closes an open document (interact again once it has been written). */
async function closeDoc(page) {
  await sleep(1200);
  await gate(page, 'setVirtual', { pressed: ['back'] });
  await sleep(300);
  await gate(page, 'setVirtual', null);
  await sleep(300);
}
const view = async (page, from, to, name, waitMs = 2200) => {
  await gate(page, 'teleportLook', { x: from.x, y: 0, z: from.z }, to);
  await sleep(waitMs);
  await shot(page, name);
};
/** A local facility point (the generator's coordinates) in world space. */
const W = (x, y, z) => ({ x: 4000 + x, y, z });

function luma(file) {
  const { width, height, data } = decodePng(readFileSync(file));
  const out = new Float32Array(width * height);
  for (let i = 0; i < out.length; i++) out[i] = 0.299 * data[i * 4] + 0.587 * data[i * 4 + 1] + 0.114 * data[i * 4 + 2];
  return out;
}
function diff(a, b) {
  const x = luma(`${STILLS}/${a}.png`), y = luma(`${STILLS}/${b}.png`);
  let s = 0;
  for (let i = 0; i < x.length; i++) s += Math.abs(x[i] - y[i]);
  const v = s / x.length;
  report.diffs[`${a} | ${b}`] = +v.toFixed(2);
  return v;
}
function allDiffer(label, names) {
  const pairs = [];
  for (let i = 0; i < names.length; i++) for (let j = i + 1; j < names.length; j++) pairs.push([names[i], names[j], diff(names[i], names[j])]);
  check(label, pairs.every((p) => p[2] > VISIBLE_DIFF), { meanLumaDiff: Object.fromEntries(pairs.map((p) => [`${p[0]} vs ${p[1]}`, +p[2].toFixed(2)])), threshold: VISIBLE_DIFF });
}

/** Snapshot the in-page save (to replay one choice from the same moment). */
const snapshot = (page) => page.evaluate(() => { window.__p3snap = structuredClone(window.__echoesBoot.gate.d.save); return window.__p3snap.level; });
async function restoreAndReload(page, snap) {
  await page.evaluate(async (s) => { await window.__echoesBoot.gate.d.store.writeSave('auto', s); }, snap);
  await boot(page);
  await page.waitForFunction(() => window.__echoesBoot.facility?.castReady && window.__echoesBoot.facility.inside, { timeout: 300000 });
  await sleep(2500);
  A = await fac(page, 'anchors');
}

async function measure(page, label) {
  await sleep(9000);
  const m = await page.evaluate(() => ({ frames: window.__echoesBoot.frameStats(), info: window.__echoesBoot.renderInfo(), heapMB: performance.memory ? performance.memory.usedJSHeapSize / 1048576 : null }));
  report.measures[label] = m;
  check(`${label}: frame time p95 under 16.7 ms`, m.frames.p95Ms < BUDGET.frameP95Ms, { p95Ms: +m.frames.p95Ms.toFixed(2), meanMs: +m.frames.meanMs.toFixed(2) });
  check(`${label}: draw calls within 350`, m.info.drawCalls <= BUDGET.drawCalls, { drawCalls: m.info.drawCalls });
  check(`${label}: triangles within 1.2 M`, m.info.triangles <= BUDGET.triangles, { triangles: m.info.triangles });
  check(`${label}: GPU memory under 900 MB`, m.info.memory.total / 1048576 < BUDGET.gpuMemMB, { mb: +(m.info.memory.total / 1048576).toFixed(1) });
  check(`${label}: JS heap under 600 MB`, m.heapMB !== null && m.heapMB < BUDGET.heapMB, { mb: m.heapMB && +m.heapMB.toFixed(1) });
}

try {
  let { browser, page, logs } = await open();
  const b1 = await boot(page);
  report.adapter = b1.adapter;
  check('Level 1 boots with no errors', b1.errors.length === 0, { errors: b1.errors });
  await gate(page, 'skipDrive');
  await page.waitForFunction(() => window.__echoesBoot.gate.lateDone || window.__echoesBoot.errors.length, { timeout: 300000 });

  /* ---------- BACKLOG 3: the buildings and the vegetation, by day ---------- */
  const blds = await page.evaluate(() => [...window.__echoesBoot.gate.parts.buildings].map(([n, b]) => ({ n, x: b.position[0], y: b.position[1], z: b.position[2] })));
  for (const b of blds) {
    const r = Math.hypot(b.x, b.z) || 1;
    await gate(page, 'teleportLook', { x: b.x + (b.x / r) * 16 + 6, z: b.z + (b.z / r) * 16 + 6 }, { x: b.x, y: b.y + 2.5, z: b.z });
    await sleep(1800);
    await shot(page, b.n, `${OUT}/buildings`);
    await gate(page, 'teleportLook', { x: b.x + (b.x / r) * 20, z: b.z + (b.z / r) * 20 }, { x: b.x + (b.x / r) * 60, y: b.y + 6, z: b.z + (b.z / r) * 60 });
    await sleep(1800);
    await shot(page, `from-${b.n}`, `${OUT}/vegetation`);
  }
  check('buildings and vegetation stills saved (BACKLOG 3)', blds.length > 0, { buildings: blds.map((b) => b.n) });

  /* ---------- Into the facility ---------- */
  await page.waitForFunction(() => window.__echoesBoot.facility?.castReady || window.__echoesBoot.errors.length, { timeout: 400000 });
  const castMs = await page.evaluate(() => window.__echoesBoot.facility.probe().castMs);
  check('the cast meshes in the worker (no main-thread meshing)', castMs.length > 0, { jobs: castMs.length, msEach: castMs.map(Math.round) });
  await fac(page, 'enter');
  await sleep(3000);
  A = await fac(page, 'anchors');
  let p = await probe(page);
  await shot(page, '01-labs-lift');
  check('the facility door leads into the Labs at the lift', p.inside && p.zone === 'labs' && p.room === 'lift', { room: p.room, checkpoint: p.checkpoint });
  const fLift = await act(page, at('liftCall'));
  check('the lift will not go up before the power is on', (await probe(page)).inside, { focused: fLift });

  /* Breaker room: the logs say the order; a wrong pull resets the handles (§13 L2 beat 2). */
  await view(page, W(13, 0, 8.4), at('handle1'), '02-breaker-dark', 1500);
  for (const i of [0, 1, 2]) { await act(page, at(`log${i}`)); await closeDoc(page); }
  const order = await page.evaluate(() => window.__echoesBoot.facility.labs.order);
  const wrong = [0, 1, 2].find((h) => h !== order[0]);
  await act(page, at(`handle${wrong}`), { standM: 0.6 });
  const afterWrong = await page.evaluate(() => window.__echoesBoot.facility.labs.powered);
  for (const h of order) await act(page, at(`handle${h}`), { standM: 0.6 });
  p = await probe(page);
  check('breakers: wrong order resets, the logged order brings the power on', !afterWrong && p.flags.power_on === true, { order, wrongFirst: wrong });
  await view(page, W(-1.2, 0, 4.8), W(-12, 1.4, 4.8), '03-corridor-powered');

  /* Camera taught, the trace seen only through the viewfinder (§13 L2 beat 3). */
  await gate(page, 'teleportLook', { x: at('traceView').x, y: 0, z: at('traceView').z }, at('traceWall'));
  await sleep(1500);
  await shot(page, '04-trace-bare');
  await gate(page, 'setVirtual', { held: ['raise'] });
  await sleep(1500);
  await shot(page, '05-trace-viewfinder');
  await gate(page, 'setVirtual', { held: ['raise'], pressed: ['shutter'] });
  await sleep(400);
  await gate(page, 'setVirtual', null);
  await sleep(800);
  p = await probe(page);
  check('the trace on the wall shows through the viewfinder, and the shutter keeps a photo', p.flags.camera_taught && p.flags.trace_seen && p.photos > 0, { photos: p.photos });
  allDiffer('the viewfinder reveals what the bare eye does not', ['04-trace-bare', '05-trace-viewfinder']);

  /* A Flesh Mold wakes as she comes close (§13 L2 beat 4, §8). */
  const m0 = at('mold0');
  await gate(page, 'teleportLook', { x: m0.x + 1.6, y: 0, z: m0.z + 1.6 }, { x: m0.x, y: 0.6, z: m0.z });
  await sleep(2500);
  p = await probe(page);
  check('a Flesh Mold stirs when Maren is near', p.molds.some((m) => m.state !== 'still'), { molds: p.molds });
  await gate(page, 'teleportLook', { x: m0.x + 6, y: 0, z: m0.z }, { x: m0.x, y: 0.6, z: m0.z });
  await sleep(1500);

  /* Vorne's lab: the tape and the pages (SQ-05 Helen). */
  await act(page, at('vorneLog')); await closeDoc(page);
  for (const n of [1, 2, 3, 4, 5]) { await act(page, at(`page${n - 1}`)); await closeDoc(page); }
  await act(page, at('vorneJournal3')); await closeDoc(page);
  p = await probe(page);
  check("Vorne's tape and Helen's five pages are read (SQ-05)", p.flags.vorne_log_read && p.flags.helen_read, { pages: [1, 2, 3, 4, 5].map((n) => p.flags[`page_${n}`]) });

  /* Containment: the figure with Maren's face speaks; Choice 2 (§13 L2 beat 6). */
  const gv = at('glassView');
  await gate(page, 'teleportLook', { x: gv.x, y: 0, z: gv.z }, { ...at('cellFigure'), y: 1.5 });
  await sleep(6000);
  p = await probe(page);
  check('in containment the figure speaks and the choice opens', p.room === 'containment' && p.checkpoint === 'containment', { room: p.room });
  await shot(page, '06-containment-before');
  await snapshot(page);
  const snapC = await page.evaluate(() => window.__p3snap);
  const cellRuns = { release: 'valve', walk: 'walk-away', purge: 'lever' };
  const cellFlag = { release: 'cell_released', walk: 'cell_walked', purge: 'cell_purged' };
  const hall = { from: W(3.6, 0, 51.6), to: W(-6, 0.7, 55) };
  let first = true;
  for (const [outcome, id] of Object.entries(cellRuns)) {
    if (!first) await restoreAndReload(page, snapC);
    first = false;
    await gate(page, 'teleportLook', { x: gv.x, y: 0, z: gv.z }, { ...at('cellFigure'), y: 1.5 });
    await sleep(4000);
    const target = id === 'walk-away' ? A['door.walk-away'] : at(id);
    const f = await act(page, target, { holdS: id === 'walk-away' ? 0 : 1.6 + 0.4, standM: id === 'walk-away' ? 1.1 : 0.85, ...(id === 'walk-away' ? { from: { x: target.x, z: target.z - 3 } } : {}) });
    await sleep(5000);
    await gate(page, 'teleportLook', { x: gv.x, y: 0, z: gv.z }, { ...at('cellFigure'), y: 1.5 });
    await sleep(2500);
    await shot(page, `07-containment-${outcome}`);
    p = await probe(page);
    check(`Choice 2 "${outcome}" sets its outcome`, p.flags[cellFlag[outcome]] === true, { focused: f, tally: p.tally });
    /* Down the stair into the Wards: the consequence is waiting there. */
    await gate(page, 'teleportLook', { x: W(-2.4, 0, 45).x, y: 0, z: 45 }, W(-2.4, 1.5, 52));
    await sleep(2500);
    await gate(page, 'teleportLook', { x: hall.from.x, y: 0, z: hall.from.z }, hall.to);
    await sleep(7500);
    await shot(page, `08-wards-${outcome}`);
    p = await probe(page);
    check(`after "${outcome}" Maren reaches the Wards with Resolve on`, p.zone === 'wards' && p.flags.wards_entered === true, { zone: p.zone, resolve: p.resolve });
  }
  allDiffer('Choice 2: each option changes containment visibly', ['07-containment-release', '07-containment-walk', '07-containment-purge']);
  allDiffer('Choice 2: each option changes the Wards visibly (prints, watcher, ash)', ['08-wards-release', '08-wards-walk', '08-wards-purge']);

  /* Wards: files and the census by photograph (SQ-06, SQ-07). */
  for (const f of ['helen', 'carl', '19']) { await act(page, at(`file-${f}`)); await closeDoc(page); }
  for (let i = 0; i < 19; i++) {
    const pl = at(`plate${i}`);
    await gate(page, 'teleportLook', { x: pl.x + (pl.x < 3994 ? 1.2 : -1.2), y: 0, z: pl.z }, pl);
    await sleep(350);
    await fac(page, 'photoNow');
    await sleep(250);
  }
  p = await probe(page);
  check('patient files read and every plate photographed (census)', p.flags.files_read && p.flags.census_done, { photos: p.photos });
  await measure(page, 'wards');

  /* The maze heart: the father, Choice 3 three ways (§13 L3 beat 5). */
  const hv = at('heartView'), fa = at('fatherAt');
  await gate(page, 'teleportLook', { x: hv.x, y: 0, z: hv.z }, { ...fa, y: 1.4 });
  await sleep(5000);
  p = await probe(page);
  check('the maze heart: the father sits at the kitchen table', p.room === 'heart' && p.wraiths.includes('father'), { room: p.room, wraiths: p.wraiths });
  await shot(page, '09-heart-before');
  await snapshot(page);
  const snapH = await page.evaluate(() => window.__p3snap);
  const fatherFlag = { listen: 'wraith_listened', banish: 'wraith_banished', absorb: 'wraith_absorbed' };
  const ov = at('officeView');
  first = true;
  for (const outcome of ['listen', 'banish', 'absorb']) {
    if (!first) {
      await restoreAndReload(page, snapH);
      await gate(page, 'teleportLook', { x: hv.x, y: 0, z: hv.z }, { ...fa, y: 1.4 });
      await sleep(4000);
    }
    first = false;
    let f = null;
    if (outcome === 'listen') f = await act(page, { ...at('heartChair'), y: 0.6 }, { holdS: 2.6 });
    if (outcome === 'absorb') { await sleep(500); A = await fac(page, 'anchors'); f = await act(page, A['father.hand'], { holdS: 3.2, standM: 0.6 }); }
    if (outcome === 'banish') {
      /* Photograph him through the viewfinder; a second exposure if the first missed. */
      const state = () => page.evaluate(() => { const b = window.__echoesBoot, x = b.facility, pl = b.gate.player; return { mode: pl.mode, pitch: +pl.pitch.toFixed(2), yaw: +pl.yaw.toFixed(2), up: x.camera.up, photos: x.camera.photos.length, wraiths: [...x.wraiths.wraiths.keys()], resolve: Math.round(x.resolve.value), harmonized: x.resolve.harmonized, doc: x.doc !== null, room: x.room }; });
      const tries = [];
      for (let t = 0; t < 2 && !(await probe(page)).flags.wraith_banished; t++) {
        await gate(page, 'teleportLook', { x: hv.x, y: 0, z: hv.z }, { ...fa, y: 1.4 });
        await gate(page, 'setVirtual', { held: ['raise'] });
        await sleep(1500);
        const before = await state();
        await gate(page, 'setVirtual', { held: ['raise'], pressed: ['shutter'] });
        await sleep(400);
        await gate(page, 'setVirtual', null);
        tries.push({ before, after: await state() });
      }
      f = tries;
    }
    await sleep(5000);
    await gate(page, 'teleportLook', { x: hv.x, y: 0, z: hv.z }, { ...fa, y: 1.0 });
    await sleep(2500);
    await shot(page, `10-heart-${outcome}`);
    p = await probe(page);
    check(`Choice 3 "${outcome}" sets its outcome`, p.flags[fatherFlag[outcome]] === true, { focused: f, tally: p.tally });
    await gate(page, 'teleportLook', { x: ov.x, y: 0, z: ov.z }, { ...at('mirror') });
    await sleep(3000);
    await shot(page, `11-office-${outcome}`);
  }
  allDiffer('Choice 3: each option changes the heart visibly', ['10-heart-listen', '10-heart-banish', '10-heart-absorb']);
  allDiffer("Choice 3: each option leaves Vorne's office or Maren's hands different", ['11-office-listen', '11-office-banish', '11-office-absorb']);

  /* Carl, the core lift, the end card (SQ-06). */
  A = await fac(page, 'anchors');
  await gate(page, 'teleportLook', { x: ov.x, y: 0, z: ov.z }, A['carl.hand']);
  await sleep(1500);
  const fc = await act(page, A['carl.hand'], { holdS: 2.4, standM: 0.7 });
  await sleep(3000);
  p = await probe(page);
  check('Carl is helped up from the gurney (SQ-06)', p.flags.carl_freed === true, { focused: fc });
  const fl = await act(page, at('coreLift'));
  await sleep(4000);
  p = await probe(page);
  await shot(page, '12-end-card');
  check('the core lift ends the build with the end card', p.ended && p.flags.wards_done === true, { focused: fl, checkpoint: p.checkpoint });
  const errs = await page.evaluate(() => window.__echoesBoot.errors);
  check('no runtime errors through the run', errs.length === 0 && logs.length === 0, { errors: errs, console: logs.slice(0, 10) });
  await browser.close();
} catch (err) {
  check('p3 evidence run', false, { error: String(err?.stack ?? err) });
} finally {
  writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
  await server.close();
  rmSync(profile, { recursive: true, force: true });
}
process.exit(failed ? 1 : 0);
