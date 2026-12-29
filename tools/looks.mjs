/* The same few places at any picture level, to compare them side by side.
   node tools/looks.mjs <areas, like 1,2> <high|medium|low|least> [out] [port] [WxH] [touch] */
import { launch, sleep } from './play.mjs';
const [, , areas = '1', level = 'high', out = `.scratch/${level}`, port = '5410', size = '1280x720', touch = ''] = process.argv,
  [width, height] = size.split('x').map(Number);
const ON = {
    arrived: true,
    camera: true,
    note: true,
    wall: true,
    bridge: true,
    box: true,
    man: true,
    fuse: true,
    placed: true,
    power: true,
  },
  VIEWS = {
    1: [
      ['carpark', 0, 21, 8, 1, 0, { arrived: true }],
      ['yard', 6, -12, -5, 1, -40, { arrived: true, camera: true }],
      ['fire', 9, -28, -8, 1, -45, ON],
      ['lamps', -10, -33, 0, 2, -72, ON],
    ],
    2: [
      ['hall', 0, -3, 0, 1.5, -20, { told: true, power: true, on: 4 }],
      ['prep', -6, -14.7, -9, 1, -18, { told: true, power: true, on: 4 }],
      ['contain', 1, -33, 0, 1.2, -40, { told: true, power: true, on: 4, names: true, tape: true, open: true }],
    ],
    3: [
      ['south', -9.6, -9, 6, 1.3, -9.4, { met: true }],
      ['dorm', -5.6, -11.4, -6, 1, -23, { met: true }],
      ['chapel', 0, -32.6, 0, 1.1, -22, { met: true, file3: true, file7: true, file12: true }],
    ],
    4: [
      ['heart', 5.4, -12.4, 0, 2.4, -20.6, { told: true }],
      ['study', -2.6, -35.4, 0, 1, -41, { told: true }],
    ],
    5: [
      ['hall5', 0, -0.9, 0, 1.4, -18, {}],
      ['white', 0, -61.8, 0, 2, -92, { plain: true, untrue: ['cell', 'tess'] }],
      ['archivist', 0.6, -86.2, 0, 2, -93.5, { plain: true, untrue: ['conduit', 'tess'] }],
    ],
  };
const api = await launch({ out, port: Number(port), width, height }),
  { ev, page, shot } = api;
if (touch)
  await page.setViewport({ width, height, isMobile: true, hasTouch: true, deviceScaleFactor: 3, isLandscape: width > height });
await page.evaluateOnNewDocument(
  (q) => localStorage.setItem('echoes.settings', JSON.stringify({ quality: q, picked: true })),
  level,
);
let bad = 0;
try {
  await api.boot();
  if (areas.startsWith('1')) await shot('menu');
  for (const area of areas.split(',').map(Number)) {
    let was = '';
    for (const [name, x, z, tx, ty, tz, st] of VIEWS[area]) {
      const key = JSON.stringify(st);
      if (key !== was) {
        was = key;
        if (area === 1) await api.from({ ...st, x, z });
        else
          await ev(
            async (n, st, x, z) => {
              const S = await import('/src/game/state.ts'),
                s = n === 2 ? S.enterLabs(null) : S.enterArea(n, null);
              Object.assign(s[{ 2: 'labs', 3: 'wards', 4: 'core', 5: 'echo' }[n]], st);
              s.x = x;
              s.z = z;
              await window.echoes.play(true, s);
            },
            area,
            st,
            x,
            z,
          );
      }
      await ev(() => {
        const g = window.echoes.game;
        g.ui.hush();
        if (g.crowd) g.crowd.enabled = false;
      });
      await api.at(x, z, tx, ty, tz);
      await sleep(1300);
      await shot(name);
    }
  }
} catch (e) {
  console.error(e);
  bad = 1;
} finally {
  if (api.logs.length) console.log('PAGE:', [...new Set(api.logs)].slice(0, 8).join('\n'));
  await api.close();
}
console.log(bad ? 'FAILED' : 'done');
process.exit(bad);
