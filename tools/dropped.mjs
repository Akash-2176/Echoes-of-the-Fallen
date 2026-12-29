/* Does the game start on a bad connection? Every third file is cut off the first time, then an area is asked for without any connection.  node tools/dropped.mjs [port] */
import { launch, sleep } from './play.mjs';
const api = await launch({ out: '.scratch/dropped', port: Number(process.argv[2] ?? 5770), width: 844, height: 390 }),
  { page, ev } = api,
  seen = new Set();
let n = 0,
  cut = 0,
  off = false,
  bad = 0;
const ok = (t, v, more = '') => {
  console.log(v ? 'ok  ' : 'FAIL', t, more);
  if (!v) bad++;
};
await page.setRequestInterception(true);
page.on('request', (r) => {
  const u = r.url(),
    file = /\.(glb|webp|mp3)$/.test(u);
  if (file && off) return void r.abort('connectionreset');
  if (file && !seen.has(u) && n++ % 3 === 0) {
    seen.add(u);
    cut++;
    return void r.abort('connectionreset');
  }
  void r.continue();
});
const cap = setTimeout(() => {
  console.log('the time is up');
  process.exit(1);
}, 100000);
try {
  const ms = await api.boot();
  ok('starts although files were cut off', true, `${cut} of ${n} files, ${ms} ms`);
  ok('no file is missing', !api.logs.some((l) => l.includes('not available')));
  off = true;
  await ev(() =>
    localStorage.setItem('echoes.save.1', JSON.stringify({ area: 2, arrived: true, camera: true, taught: [], film: 6 })),
  );
  await ev(() => document.getElementById('continue').removeAttribute('disabled'));
  await ev(() => document.getElementById('continue').click());
  await page.waitForFunction(() => document.getElementById('card').textContent.includes('connection was lost'), {
    timeout: 60000,
  });
  ok('says so when an area cannot be brought', true);
  await sleep(300);
  await api.shot('lost');
  await page.mouse.click(400, 200);
  await sleep(600);
  ok(
    'goes back to the menu',
    await ev(
      () => document.getElementById('menu').classList.contains('on') && !document.getElementById('card').classList.contains('on'),
    ),
  );
  off = false;
  await ev(() => document.getElementById('continue').click());
  await page.waitForFunction(
    () => window.echoes.game.constructor !== window.echoes.gate.constructor && document.body.classList.contains('playing'),
    { timeout: 40000 },
  );
  ok('the next try brings the area', true);
} catch (e) {
  console.error(e);
  await api.shot('stuck');
  console.log(
    await ev(() => [
      [...document.querySelectorAll('.on')].map((e) => e.id).join(),
      document.body.className,
      document.getElementById('loadtext').textContent,
      window.echoes.game.mode,
      window.echoes.game === window.echoes.gate,
    ]),
  );
  console.log(
    api.logs
      .filter((l) => !l.includes('Failed to load'))
      .slice(-5)
      .join('\n'),
  );
  bad++;
}
clearTimeout(cap);
console.log(bad ? `${bad} problems` : 'ALL OK on a bad connection');
process.exit(bad ? 1 : 0);
