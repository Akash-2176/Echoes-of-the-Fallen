/* How fast Areas 3, 4 and 5 run: turns once round in each place. Frame times in ms: middle, slowest 1 %, worst.   node tools/smooth-deep.mjs 4 [port] */
import { launch, sleep } from './play.mjs';
import { stub } from './stub.mjs';
const [, , area = '4', port = `55${area}0`] = process.argv,
  api = await launch({
    out: '.scratch/smooth',
    port: Number(port),
    width: 1600,
    height: 900,
    args: ['--disable-frame-rate-limit', '--disable-gpu-vsync'],
  }),
  { ev } = api;
let bad = 0;
const T = { met: true, keys: true, tess: true, code: true },
  P = {
    3: [
      [
        T,
        {
          entry: [0, -4],
          south: [-6, -8.7],
          dorm: [-5, -15],
          day: [5, -15],
          west: [-12.5, -22],
          bath: [-7, -27],
          chapel: [0, -28],
          study: [0, -39],
        },
      ],
    ],
    4: [
      [
        { told: true, wall: true },
        {
          dock: [0, -3],
          cabin: [-6, -2.6],
          hall: [0, -8],
          hall_e: [9.4, -14],
          hall_n: [0, -31],
          pump: [19, -13],
          cast: [-19, -14],
          study: [0, -37],
        },
      ],
    ],
    5: [
      [{}, { hall: [0, -9], hall_b: [6, -19.5] }],
      [
        { plain: true, untrue: ['cell', 'tess'] },
        { start: [0, -62.5], middle: [0, -78], desk: [0, -89] },
      ],
    ],
  }[area];
setTimeout(() => {
  console.log('the time is up');
  void api.close().finally(() => process.exit(1));
}, 110000).unref();
try {
  await stub(api);
  for (const [st, places] of P) {
    await ev(
      async (n, st) => {
        const { enterArea } = await import('/src/game/state.ts'),
          s = enterArea(n, null);
        Object.assign(s[{ 3: 'wards', 4: 'core', 5: 'echo' }[n]], st);
        s.x = 0;
        s.z = -3;
        if (st.plain) s.z = -62;
        await window.echoes.play(true, s);
      },
      Number(area),
      st,
    );
    await sleep(1500);
    for (const [name, [x, z]] of Object.entries(places)) {
      const r = await ev(
        async (x, z) => {
          const e = window.echoes,
            G = e.game,
            p = G.player,
            t = [];
          if (G.crowd) G.crowd.onCatch = () => {};
          if (G.haunt) {
            G.haunt.enabled = false;
            G.haunt.clear();
          }
          p.put(x, z, 0);
          await new Promise((r) => setTimeout(r, 300));
          e.stats.ms = e.stats.frames = 0;
          let last = performance.now(),
            calls = 0,
            tris = 0;
          const t0 = last;
          await new Promise((done) => {
            const f = (now) => {
              t.push(now - last);
              last = now;
              const i = e.pic.renderer.info.render;
              calls = Math.max(calls, i.calls);
              tris = Math.max(tris, i.triangles);
              p.yaw = ((now - t0) / 1800) * 6.283;
              if (now - t0 > 1800) done();
              else requestAnimationFrame(f);
            };
            requestAnimationFrame(f);
          });
          t.shift();
          t.sort((a, b) => a - b);
          return {
            mid: t[t.length >> 1],
            slow: t[Math.floor(t.length * 0.99)],
            worst: t.at(-1),
            cpu: e.stats.ms / e.stats.frames,
            calls,
            tris,
          };
        },
        x,
        z,
      );
      if (r.mid > 16.8) bad++;
      console.log(
        name.padEnd(8),
        `middle ${r.mid.toFixed(1)}  slowest 1 % ${r.slow.toFixed(1)}  worst ${r.worst.toFixed(1)}  own work ${r.cpu.toFixed(1)}  draws ${r.calls}  triangles ${(r.tris / 1e6).toFixed(2)} M`,
      );
    }
  }
} catch (e) {
  console.error(e);
  bad++;
} finally {
  await api.close();
}
console.log(bad ? `${bad} places are too slow` : 'ALL OK');
process.exit(bad ? 1 : 0);
