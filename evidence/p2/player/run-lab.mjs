/* Evidence run for the player rig: drives lab/player.html on the frozen dev server (port 5183)
   through window.__playerLab and writes lab-run-log.json plus stills.
   usage: node evidence/p2/player/run-lab.mjs [port] */
import puppeteer from 'puppeteer-core';
import { writeFileSync } from 'node:fs';
const port = process.argv[2] ?? '5183';
const out = 'evidence/p2/player';
const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, defaultViewport: { width: 1280, height: 720 }, args: ['--no-first-run', '--enable-unsafe-webgpu'] });
const page = await browser.newPage();
const consoleLines = [];
page.on('console', (m) => { const t = m.text(); if (!t.startsWith('[vite]')) consoleLines.push(t.slice(0, 300)); });
page.on('pageerror', (e) => consoleLines.push('pageerror: ' + e.message));
await page.goto(`http://localhost:${port}/lab/player.html`, { waitUntil: 'load' });
await page.waitForFunction('window.__playerLab || window.__ridgeLabError', { timeout: 180000 });
const err = await page.evaluate('window.__ridgeLabError');
if (err) { console.log('ERR', err); await browser.close(); process.exit(1); }
const L = (expr) => page.evaluate(expr);
const log = { url: page.url(), genMs: await L('__playerLab.genMs'), runs: {} };
const adapter = await L(`(async () => { const a = await navigator.gpu.requestAdapter(); return a ? { vendor: a.info.vendor, architecture: a.info.architecture, description: a.info.description } : null; })()`);
log.adapter = adapter;
const run = async (name, setup, sim) => {
  if (setup) await L(`__playerLab.set(${JSON.stringify(setup)})`);
  await L('__playerLab.settle()');
  const r = await L(`__playerLab.simulate(${JSON.stringify(sim)})`);
  log.runs[name] = r;
  console.log(name, JSON.stringify({ avgSpeed: r.avgSpeed?.toFixed(4), simS: r.simS?.toFixed(3), wallS: r.wallS?.toFixed(2), rise: r.rise?.toFixed(2), stamina: r.state.stamina.toFixed(3), heart: r.state.heartBpm.toFixed(1), battery: r.state.battery.toFixed(2), footsteps: r.state.footsteps, surface: r.state.surface, mode: r.state.mode }));
  return r;
};
/* Walk and sprint on the grounds pad (flattened gravel yard inside the fence), facing west,
   synchronous and in real time. */
const road = { x: 60, z: -330, yaw: Math.PI / 2 };
/* Each speed is measured after a warm-up second, so the 0.12 s ease-in from standing is excluded. */
await run('walk-sync', road, { forward: 1, seconds: 4, measureFromS: 1 });
await run('walk-realtime', road, { forward: 1, seconds: 4, measureFromS: 1, realtime: true });
await run('sprint-sync', road, { forward: 1, sprint: true, seconds: 2.95, measureFromS: 0.95 });
await run('forced-walk-after-sprint', null, { forward: 1, sprint: true, seconds: 3, measureFromS: 1 });
await run('recovery-standing', null, { seconds: 5.05 });
await run('sprint-realtime', road, { forward: 1, sprint: true, seconds: 2.95, measureFromS: 0.95, realtime: true });
/* Ladder: from 1.5 m in front of the face, push forward. */
const ladder = await L('__playerLab.ladder');
await run('ladder-climb', { x: ladder.x, z: ladder.z + 1.5, yaw: 0, pitch: 0 }, { forward: 1, seconds: 6 });
log.ladder = { ...ladder, endFeetY: log.runs['ladder-climb'].state.position.y };
/* Battery pickup by hand. */
await L(`__playerLab.set({ x: -9, z: -231.15, yaw: 0, pitch: -0.95, battery: 30 })`);
await L('__playerLab.settle()');
log.pickupFocus = (await L('__playerLab.state()')).focus;
await run('pickup', null, { seconds: 0.1, press: ['interact'] });
/* Flashlight drain in real time (10 s) and the guard-hut room recharge. */
await run('drain-realtime-10s', { battery: 50, flashlight: true, x: -16, z: -170 }, { seconds: 10, realtime: true });
await run('room-recharge-5s', { battery: 20, flashlight: false, x: 9.6, z: -269.2 }, { seconds: 5 });
/* Stills at night: flashlight on the road and the ladder block, final ink and stage-1 raw. */
const shot = async (file, v) => {
  await L(`__playerLab.set(${JSON.stringify(v)})`);
  await L('__playerLab.settle()');
  await page.screenshot({ path: `${out}/${file}` });
};
await shot('battery-cell-night.png', { x: -4, z: -244.7, yaw: 0, pitch: -0.75, battery: 80, flashlight: true, night: 1, stage: 9 });
const nightView = { x: -10, z: -224, yaw: 0.55, pitch: -0.12, battery: 80, flashlight: true, night: 1 };
await shot('flashlight-night.png', { ...nightView, stage: 9 });
await shot('flashlight-night-stage1-raw.png', { ...nightView, stage: 1 });
await shot('flashlight-off-night.png', { ...nightView, flashlight: false, stage: 9 });
await shot('flashlight-night-ladder.png', { x: ladder.x - 1.2, z: ladder.z + 4.5, yaw: 0.25, pitch: 0, flashlight: true, stage: 9 });
/* Shadow cost: GPU-complete frame time with the beam's shadows off and on. */
await L(`__playerLab.set(${JSON.stringify({ ...nightView, stage: 9, shadows: false })})`);
await L('__playerLab.settle()');
await L('__playerLab.gpuFrameMs(30)');
const off = await L('__playerLab.gpuFrameMs(120)');
await L('__playerLab.set({ shadows: true })');
await L('__playerLab.settle()');
await L('__playerLab.gpuFrameMs(30)');
const on = await L('__playerLab.gpuFrameMs(120)');
await page.screenshot({ path: `${out}/flashlight-night-shadows-on.png` });
await L(`__playerLab.set(${JSON.stringify({ x: ladder.x - 1.2, z: ladder.z + 4.5, yaw: 0.25, pitch: 0, shadows: true })})`);
await L('__playerLab.settle()');
await page.screenshot({ path: `${out}/flashlight-night-ladder-shadows-on.png` });
const close = { x: ladder.x - 0.9, z: ladder.z + 1.9, yaw: -0.42, pitch: 0.15 };
await L(`__playerLab.set(${JSON.stringify({ ...close, shadows: false })})`);
await L('__playerLab.settle()');
await page.screenshot({ path: `${out}/ladder-close-shadows-off.png` });
await L(`__playerLab.set(${JSON.stringify({ ...close, shadows: true })})`);
await L('__playerLab.settle()');
await page.screenshot({ path: `${out}/ladder-close-shadows-on.png` });
await L('__playerLab.set({ shadows: false })');
log.shadowCost = { gpuFrameMsShadowsOff: off, gpuFrameMsShadowsOn: on, deltaMs: on - off };
await L('__playerLab.settle()');
log.frameStats = await L('__playerLab.frameStats()');
log.render = (await L('__playerLab.stats()')).render;
log.gamepad = await L(`({ api: typeof navigator.getGamepads === 'function', pads: [...navigator.getGamepads()].filter(Boolean).map((p) => ({ id: p.id, mapping: p.mapping, actuator: !!p.vibrationActuator, effects: p.vibrationActuator?.effects ?? null })), capabilities: __playerLab.state().gamepad, hapticsSent: __playerLab.state().hapticsSent })`);
log.console = consoleLines;
console.log('shadow cost', JSON.stringify(log.shadowCost), 'frames', JSON.stringify(log.frameStats), 'render', JSON.stringify(log.render));
writeFileSync(`${out}/lab-run-log.json`, JSON.stringify(log, null, 2));
await browser.close();
