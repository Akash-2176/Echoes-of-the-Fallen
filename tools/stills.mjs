/* Still pictures of the rooms of Areas 3, 4 and 5; nothing is played.  node tools/stills.mjs 3 [out] [port] [only]
   Each view: name, eye x, z, look at x, y, z, and what the area's state should be. */
import { launch, sleep } from './play.mjs';
import { stub } from './stub.mjs';
const [, , area = '3', out = `.scratch/area${area}`, port = `53${area}0`, only = ''] = process.argv;
const T = { met: true, keys: true, tess: true },
  L = { ...T, file3: true, file7: true, file12: true, shown: true, wall: true, code: true, carl: true, father: 'sit' };
const VIEWS = {
  3: [
    ['ride', 0.1, 1.7, 0, 1.4, -3, {}],
    ['entry', 0, -2.4, 0, 1.4, -9.5, T],
    ['entry-back', 0.2, -7.4, 0.6, 1, 0, T],
    ['south', -9.6, -9, 6, 1.3, -9.4, T],
    ['cells', -12.2, -14.4, -14.6, 1.3, -19, T],
    ['dorm', -5.6, -11.4, -6, 1, -23, T],
    ['bed3', -5.4, -18.2, -4.4, 0.8, -20.2, { met: true }],
    ['day', 2, -12.4, 6, 1, -20, T],
    ['nurse', 14.7, -23, 18.6, 1.1, -18.6, { met: true }],
    ['records', 14.8, -11, 18, 1, -16.4, T],
    ['west', -11.6, -22.4, -11.4, 1.3, -33, T],
    ['helen', -14.8, -27.4, -17.6, 0.8, -31.6, T],
    ['brick', 12.6, -30, 11, 1.3, -28, T],
    ['cell', -14.6, -19.8, -17.8, 0.9, -21.6, { met: true, keys: true, opened: [2], asked: [2], real: 0 }],
    ['treat', 10.2, -30.6, 6, 1, -24.6, { ...T, wall: true }],
    ['bath', -10.2, -22.2, -6, 0.8, -30, T],
    ['chapel', 0, -32.6, 0, 1.1, -22, { ...T, file3: true, file7: true, file12: true }],
    ['father', 0.5, -26.4, 0, 1.1, -24.4, { ...T, file3: true, file7: true, file12: true }],
    ['lock', 0.7, -34.6, 0.6, 1.2, -36, T],
    ['study', -1.6, -37, -3, 1, -41.6, { ...L, carl: false }],
    ['carl', 0.2, -40.6, 1.4, 0.8, -43.4, { ...L, carl: false }],
    ['lantern', 0.4, -28.4, -0.6, 1.1, -30, L],
  ],
  4: [
    ['lift', 0.1, 1.7, 0, 1.4, -4, {}],
    ['dock', 0.4, -0.8, -1, 1.2, -6, { told: true }],
    ['cabin', -4.2, -1.6, -8, 1, -5.6, { told: true }],
    ['desk', -7.6, -4.2, -7.6, 1, -5.5, { told: true, red: 4 }],
    ['store', 3.8, -3, 8, 1, -4.4, { told: true }],
    ['hall', 0.6, -7.2, 0, 3, -20, { told: true }],
    ['hall2', -9.6, -12, 4, 1.6, -22, { told: true }],
    ['heart', 5.4, -12.4, 0, 2.4, -20.6, { told: true }],
    ['pump', 14.2, -11, 23, 1.2, -14, { told: true }],
    ['valve', 22.7, -13, 24.4, 1.2, -13.2, { told: true, red: 3 }],
    ['cast', -14.4, -9.6, -21, 1.2, -15, { told: true }],
    ['gas', 14.6, -25, 19, 1.2, -31, { told: true, wall: true }],
    ['brick', 10, -27.8, 13, 1.3, -29.4, { told: true }],
    ['study', -2.6, -35.4, 0, 1, -41, { told: true }],
    ['chart', 1.7, -41.1, 1.7, 1.4, -42.6, { told: true }],
    ['bridge', 0.2, -10.8, 0, 1.4, -19, { told: true, bridge: true, red: 4, blue: 2, yellow: 5, chart: true }],
    ['chair', 1.1, -17.9, 0, 1, -19.4, { told: true, bridge: true, red: 4, blue: 2, yellow: 5, chart: true }],
    ['switch', 3.5, -10.4, 3.7, 1.1, -12.2, { told: true, bridge: true, red: 4, blue: 2, yellow: 5 }],
    ['still', 1.6, -8.6, 4.9, 1.2, -9.4, { told: true }],
  ],
  5: [
    ['hall', 0, -0.9, 0, 1.4, -18, {}],
    ['clock', -0.3, -4.2, 1.3, 1.1, -5.4, {}],
    ['hallb', 0.6, -19.6, 13, 1.3, -19.5, {}],
    ['chair', 0.6, -2.6, -1.2, 0.6, -3.6, { round: 1 }],
    ['photo', 0.3, -12, 1.5, 1.5, -12.4, { round: 2 }],
    ['window', 0.4, -8, -5, 1.2, -9, { round: 3 }],
    ['kitchen', -2.6, -11.6, -6, 1, -9.4, { round: 3 }],
    ['double', 0, -0.9, 0, 1.4, -8, { round: 4 }],
    ['vest', 0, 1.8, 0, 1.3, 0, { round: 5 }],
    ['white', 0, -61.8, 0, 2, -92, { plain: true, untrue: ['cell', 'tess'] }],
    ['door', 0.8, -64.6, 0, 1.1, -60.2, { plain: true, untrue: ['cell', 'tess'] }],
    ['cell', -5.6, -73.6, -9.5, 1.2, -77, { plain: true, untrue: ['conduit', 'tess'] }],
    ['table', 6.8, -74.4, 9.4, 1, -77.6, { plain: true, untrue: ['conduit', 'tess'] }],
    ['conduit', -5.4, -84.4, -8.2, 1, -87, { plain: true, untrue: ['conduit', 'tess'] }],
    ['tess', 5.6, -83.6, 8.2, 1.1, -86.6, { plain: true, untrue: ['conduit', 'tess'] }],
    ['archivist', 0.6, -86.2, 0, 2, -93.5, { plain: true, untrue: ['conduit', 'tess'] }],
    ['vorne', 0.6, -87.4, 1.4, 1, -91, { plain: true, untrue: ['cell', 'tess'], lies: ['cell', 'tess'] }],
  ],
}[area];
if (process.env.VIEW) VIEWS.splice(0, VIEWS.length, ...JSON.parse(process.env.VIEW)); // own views in place of the list
const api = await launch({ out, port: Number(port), width: 1280, height: 720 }),
  { ev, shot } = api;
let bad = 0;
let lacks;
try {
  lacks = await stub(api);
  const want = only ? only.split(',') : null;
  let was = '';
  for (const [name, x, z, tx, ty, tz, st, finder] of VIEWS) {
    if (want && !want.includes(name)) continue;
    const key = JSON.stringify(st);
    if (key !== was) {
      was = key;
      await ev(
        async (n, st, x, z) => {
          const { enterArea } = await import('/src/game/state.ts'),
            s = enterArea(n, null);
          localStorage.setItem(
            'echoes.story.1',
            JSON.stringify({ reached: 5, real: 0, cell: 'release', drawings: 3, father: 'hand', conduit: 'carl', endings: [] }),
          );
          Object.assign(s[{ 3: 'wards', 4: 'core', 5: 'echo' }[n]], st);
          s.x = x;
          s.z = z;
          if (n < 5 && !Object.keys(st).length) s.x = 0.1;
          await window.echoes.play(true, s);
        },
        Number(area),
        st,
        x,
        z,
      );
    }
    await ev(
      (x, z, tx, ty, tz) => {
        const g = window.echoes.game,
          p = g.player;
        g.ui.hush();
        if (g.crowd) g.crowd.enabled = false;
        p.put(x, z, 0);
        const dx = tx - x,
          dz = tz - z;
        p.yaw = Math.atan2(-dx, -dz);
        p.pitch = Math.atan2(ty - 1.6, Math.hypot(dx, dz));
      },
      x,
      z,
      tx,
      ty,
      tz,
    );
    await sleep(name === 'ride' || name === 'lift' ? 3800 : 1300);
    await shot(name);
    if (finder || process.env.FINDER) {
      await ev(() => {
        window.echoes.pic.u.uFinder.value = 1;
      });
      await api.page.keyboard.down('KeyQ');
      await sleep(900);
      await shot(`${name}-camera`);
      await api.page.keyboard.up('KeyQ');
      await sleep(500);
    }
  }
  console.log(await lacks());
  console.log(
    'calls',
    await ev(() => {
      const i = window.echoes.pic.renderer.info.render;
      return [i.calls, i.triangles];
    }),
  );
} catch (e) {
  console.error(e);
  bad = 1;
} finally {
  console.log(api.logs.length ? `PAGE: ${[...new Set(api.logs)].slice(0, 12).join('\n')}` : 'no page errors');
  await api.close();
}
process.exit(bad);
