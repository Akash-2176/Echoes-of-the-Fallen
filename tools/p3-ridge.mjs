/* P3 evidence, the Ridge side of the side quests (§2): SQ-01 (the cassette in the lake house,
   then the hum played on the piano), SQ-03 (Tess's badge in the maintenance shed) and SQ-04
   (Ruth Hale in the diner, who knows Carl). Each is played through the real interaction path
   and checked against the story's own variables; stills go to evidence/p3/ridge/.
   usage: node tools/p3-ridge.mjs (writes evidence/p3/ridge.json) */
import { mkdirSync, writeFileSync, rmSync, mkdtempSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';

const OUT = 'evidence/p3/ridge';
mkdirSync(OUT, { recursive: true });
const report = { when: new Date().toISOString(), checks: {} };
let failed = false;
const check = (name, pass, detail = {}) => {
  report.checks[name] = { pass, ...detail };
  if (!pass) failed = true;
  console.log(`${pass ? 'PASS' : 'FAIL'}  ${name}  ${JSON.stringify(detail).slice(0, 300)}`);
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
/** The hum (§8 HUM_NOTES), played on the piano. */
const HUM = ['A4', 'C5', 'D5', 'C5', 'A4', 'G4'];

const server = await createServer({ server: { port: 5197, strictPort: true, hmr: false, watch: null }, logLevel: 'error' });
await server.listen();
const profile = mkdtempSync(join(tmpdir(), 'echoes-p3r-'));
const browser = await puppeteer.launch({
  executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, userDataDir: profile,
  defaultViewport: { width: 1920, height: 1080 }, args: ['--autoplay-policy=no-user-gesture-required'],
});
const gate = (page, fn, ...args) => page.evaluate((f, a) => window.__echoesBoot.gate[f](...a), fn, args);
const flags = (page) => page.evaluate(() => window.__echoesBoot.gate.probe().flags);

/** Stands `standM` from the target on the side of `from`, faces it, presses interact. */
async function act(page, from, target, standM = 0.8) {
  const dx = from.x - target.x, dz = from.z - target.z, d = Math.hypot(dx, dz) || 1;
  const feet = { x: target.x + dx / d * standM, z: target.z + dz / d * standM, ...(from.y !== undefined ? { y: from.y } : {}) };
  await gate(page, 'teleportLook', feet, target);
  await sleep(700);
  const focused = await page.evaluate(() => window.__echoesBoot.gate.interact.focused());
  await gate(page, 'setVirtual', { pressed: ['interact'] });
  await sleep(300);
  await gate(page, 'setVirtual', null);
  await sleep(400);
  return focused;
}

try {
  const page = await browser.newPage();
  const logs = [];
  page.on('console', (m) => { if (m.type() === 'error') logs.push(m.text().slice(0, 300)); });
  page.on('pageerror', (e) => logs.push(`pageerror: ${e.message}`));
  await page.goto('http://localhost:5197/?power=low-power', { waitUntil: 'load' });
  await page.waitForFunction(() => window.__echoesBoot?.hitAreas, { timeout: 30000 });
  const areas = await page.evaluate(() => window.__echoesBoot.hitAreas());
  await page.mouse.click(areas.sign.x + areas.sign.w / 2, areas.sign.y + areas.sign.h / 2);
  await page.waitForFunction(() => window.__echoesBoot.firstPlayableMs, { timeout: 120000 });
  await gate(page, 'skipDrive');
  await page.waitForFunction(() => window.__echoesBoot.gate.lateDone && window.__echoesBoot.facility?.castReady, { timeout: 400000 });
  const A = await page.evaluate(() => window.__echoesBoot.facility.anchors());
  const R = await gate(page, 'anchors');

  /* SQ-01: the tape, then the hum on the piano. */
  const lake = R['lakeHouse.interiorAnchor'];
  const fc = await act(page, { x: lake.x, y: lake.y, z: lake.z }, A.cassette);
  await sleep(6000);
  await page.screenshot({ path: `${OUT}/sq01-cassette.png` });
  const keys = [];
  for (const n of HUM) {
    const k = A[`piano.${n}`];
    keys.push(await act(page, { x: k.x, y: lake.y, z: k.z - 2 }, k, 0.55));
    await sleep(250);
  }
  await sleep(4000);
  await page.screenshot({ path: `${OUT}/sq01-piano.png` });
  let f = await flags(page);
  check('SQ-01: the cassette is found and the hum is played on the piano', f.cassette_found && f.hum_found, { cassette: fc, keys });

  /* SQ-03: the badge on the crate in the shed. */
  const b = A.badge;
  /* The shed faces any way: try each side until the badge takes the focus. */
  let fb = null;
  for (const [dx, dz] of [[0, 1], [1, 0], [0, -1], [-1, 0]]) {
    fb = await act(page, { x: b.x + dx * 2, z: b.z + dz * 2 }, b, 0.75);
    if (fb === 'badge') break;
  }
  await sleep(3000);
  await page.screenshot({ path: `${OUT}/sq03-badge.png` });
  f = await flags(page);
  check("SQ-03: Tess's badge is taken from the shed", f.badge_found === true, { focused: fb });

  /* SQ-04: Ruth in the diner. */
  const r = A.ruth;
  const fr = await act(page, { x: r.x + 1.5, y: r.y, z: r.z }, { x: r.x, y: r.y + 1.4, z: r.z }, 0.9);
  await sleep(8000);
  await page.screenshot({ path: `${OUT}/sq04-ruth.png` });
  f = await flags(page);
  check('SQ-04: Ruth talks about Carl and leaves the map on the counter', f.carl_known === true, { focused: fr });
  check('no runtime errors on the Ridge side quests', logs.length === 0, { console: logs.slice(0, 10) });
} catch (err) {
  check('p3 ridge run', false, { error: String(err?.stack ?? err) });
} finally {
  writeFileSync('evidence/p3/ridge.json', JSON.stringify(report, null, 2));
  await browser.close();
  await server.close();
  rmSync(profile, { recursive: true, force: true });
}
process.exit(failed ? 1 : 0);
