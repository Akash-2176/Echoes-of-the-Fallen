/* Does the game work with fingers only? A phone lying on its side: taps, drags and holds, no keys and no mouse.   node tools/touch.mjs [port] [url] */
import puppeteer from 'puppeteer-core';
import { attach, launch, sleep } from './play.mjs';
const [, , port = '5760', url = ''] = process.argv;
void puppeteer;
const o = { out: '.scratch/touch', port: Number(port), width: 844, height: 390 },
  api = url ? await attach(o) : await launch(o),
  { ev, page, shot } = api;
await page.setViewport({ width: 844, height: 390, isMobile: true, hasTouch: true, deviceScaleFactor: 3, isLandscape: true });
let bad = 0,
  used = false;
const ok = (name, good, more = '') => {
    if (!good) bad++;
    console.log(`${good ? 'ok  ' : 'FAIL'} ${name} ${more}`);
  },
  on = (id) => ev((id) => !document.getElementById(id).hidden, id),
  T = page.touchscreen,
  press = async (sel, ms = 90) => {
    const b = await (await page.$(sel)).boundingBox(),
      t = await T.touchStart(b.x + b.width / 2, b.y + b.height / 2);
    await sleep(ms);
    await t.end();
    await sleep(160);
  },
  drag = async (x, y, dx, dy, hold = 600) => {
    const t = await T.touchStart(x, y);
    for (let i = 1; i <= 6; i++) {
      await t.move(x + (dx * i) / 6, y + (dy * i) / 6);
      await sleep(16);
    }
    await sleep(hold);
    return t;
  };
const cap = setTimeout(() => {
  console.log('the time is up');
  process.exit(1);
}, 100000);
try {
  if (url) {
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForFunction(() => window.echoes, { polling: 250, timeout: 60000 });
  } else await api.boot();
  ok(
    'starts in finger mode',
    await ev(() => document.body.classList.contains('touch')),
    await ev(() => `level ${document.body.dataset.level}`),
  );
  await page.tap('#new');
  await page.waitForFunction(() => window.echoes.game.mode === 'drive' && document.body.classList.contains('playing'), {
    polling: 100,
    timeout: 20000,
  });
  await sleep(1500);
  const z0 = await ev(() => window.echoes.game.car.z);
  let t = await drag(150, 260, 0, -70, 2500);
  await shot('drive');
  await t.end();
  const z1 = await ev(() => window.echoes.game.car.z);
  ok('drives with the left thumb', z0 - z1 > 3, `${(z0 - z1).toFixed(1)} m`);
  await api.from({ arrived: true, camera: true, note: true, wall: true, bridge: true, box: true, x: 4, z: -8, film: 6 });
  await sleep(900);
  const at = () =>
    ev(() => {
      const p = window.echoes.game.player;
      return { x: p.pos.x, z: p.pos.z, yaw: p.yaw, pitch: p.pitch, run: p.running, low: p.sneaking };
    });
  let a = await at();
  t = await drag(150, 260, 0, -45, 900);
  let b = await at();
  ok('walks', Math.hypot(a.x - b.x, a.z - b.z) > 0.7 && !b.run, `${Math.hypot(a.x - b.x, a.z - b.z).toFixed(2)} m`);
  /* both thumbs at once */
  const r = await drag(620, 160, 90, 0, 100);
  let c = await at();
  ok(
    'looks with the right thumb while walking',
    Math.abs(c.yaw - b.yaw) > 0.3,
    `${(((b.yaw - c.yaw) * 180) / Math.PI).toFixed(0)} degrees`,
  );
  await r.end();
  await t.move(150, 150);
  await sleep(500);
  c = await at();
  ok('runs when the stick is pushed far', c.run);
  await t.end();
  await sleep(300);
  a = await at();
  await sleep(300);
  b = await at();
  ok('stands when the thumb is lifted', Math.hypot(a.x - b.x, a.z - b.z) < 0.15);
  await press('#t-sneak');
  ok('walks quietly', (await at()).low);
  await press('#t-sneak');
  ok('and normally again', !(await at()).low);
  await press('#t-light');
  ok('flashlight', !(await ev(() => window.echoes.game.torchOn)));
  await press('#t-light');
  await press('#t-raise');
  await sleep(900);
  ok('raises the camera', await ev(() => window.echoes.game.finder.open));
  await shot('camera');
  const film = await ev(() => window.echoes.game.state.film);
  await press('#t-shoot');
  await sleep(500);
  ok('takes a photo', (await ev(() => window.echoes.game.state.film)) === film - 1);
  await press('#t-lower');
  await sleep(900);
  ok('lowers it', !(await ev(() => window.echoes.game.finder.open)) && (await on('t-raise')));
  /* a thing to use: the lever box in the shed, held; and the note in the hut, tapped */
  await api.from({ arrived: true, camera: true, bridge: true, box: true, x: 9, z: -28, film: 5 });
  await sleep(700);
  const thing = await ev(() =>
    window.echoes.game.things.filter((t) => t.label()).map((t) => [t.id, !!t.hold, t.pos().toArray()]),
  );
  console.log('     things here:', thing.map((q) => `${q[0]}${q[1] ? ' (hold)' : ''}`).join(', '));
  for (const [id, hold, p] of thing) {
    if (hold) continue;
    let asks = false;
    for (let k = 0; k < 24 && !asks; k++) {
      const d = 0.8 + 0.3 * (k % 3);
      await api.at(p[0] + Math.sin(k * 0.785) * d, p[2] + Math.cos(k * 0.785) * d, ...p);
      await sleep(110);
      asks = await ev(() => window.echoes.ui.asking);
    }
    if (!asks) continue;
    await sleep(250);
    ok('the hand button shows for a thing', await on('t-use'), id);
    await shot('use');
    const before = await ev(() => JSON.stringify({ ...window.echoes.game.state, seconds: 0 }));
    const y = await T.touchStart(560, 200);
    await sleep(60);
    await y.end();
    await sleep(700);
    ok('a tap uses it', (await ev(() => JSON.stringify({ ...window.echoes.game.state, seconds: 0 }))) !== before, id);
    used = true;
    break;
  }
  ok('something could be used', used);
  await press('#t-album');
  ok('photos open', await ev(() => document.getElementById('album').classList.contains('on')));
  await shot('album');
  await page.tap('#albumback');
  await sleep(300);
  await press('#t-pause');
  ok('pause', await ev(() => document.getElementById('pause').classList.contains('on')));
  await shot('pause');
  await page.tap('#pause-settings');
  await sleep(200);
  await shot('settings');
  await page.tap('#back');
  await sleep(150);
  await page.tap('#resume');
  await sleep(400);
  ok('goes on', await ev(() => document.body.classList.contains('playing')));
  await page.setViewport({ width: 390, height: 844, isMobile: true, hasTouch: true, deviceScaleFactor: 3 });
  await sleep(700);
  await shot('upright');
} catch (e) {
  console.error(e);
  bad++;
} finally {
  clearTimeout(cap);
  if (api.logs.length) console.log('PAGE:', [...new Set(api.logs)].slice(0, 6).join('\n'));
  if (!url) await api.close();
}
console.log(bad ? `${bad} problems` : 'ALL OK with fingers');
process.exit(bad ? 1 : 0);
