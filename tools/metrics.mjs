/* What the game costs: load stages, memory, and for a few places the time of one picture with and without each expensive part.
   node tools/metrics.mjs <area 1..5> [port] [quality] [WxH] [touch]      The numbers are the graphics card's own time, in ms. */
import { attach, launch, sleep } from './play.mjs';
const [, , area = '1', port = `57${area}0`, quality = 'high', size = '1600x900', touch = ''] = process.argv,
  [width, height] = size.split('x').map(Number);
const api = await launch({
  out: '.scratch',
  port: Number(port),
  width,
  height,
  args: ['--disable-frame-rate-limit', '--disable-gpu-vsync', '--enable-precise-memory-info'],
});
void attach;
const { ev, page } = api;
/* SLOW=4: the processor four times slower, like a middling phone */
if (process.env.SLOW)
  await (await page.createCDPSession()).send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.SLOW) });
if (touch)
  await page.setViewport({ width, height, isMobile: true, hasTouch: true, deviceScaleFactor: 3, isLandscape: width > height });
/* counts every byte that is handed to the graphics card */
await page.evaluateOnNewDocument((q) => {
  if (q !== 'auto' && !localStorage.getItem('echoes.settings'))
    localStorage.setItem('echoes.settings', JSON.stringify({ quality: q, picked: true }));
  const M = (window.gpuBytes = { tex: 0, buf: 0, target: 0 }),
    P = WebGL2RenderingContext.prototype,
    size = (f) =>
      ({
        0x8058: 4,
        0x8c43: 4,
        0x881a: 8,
        0x8814: 16,
        0x8229: 1,
        0x822d: 2,
        0x81a6: 4,
        0x81a5: 2,
        0x8cac: 4,
        0x88f0: 4,
        0x8c3a: 4,
        0x8d62: 2,
      })[f] ?? 4,
    live = new Map(),
    set = (key, kind, n) => {
      const was = live.get(key);
      if (was) M[was[0]] -= was[1];
      live.set(key, [kind, n]);
      M[kind] += n;
    },
    drop = (key) => {
      const was = live.get(key);
      if (was) M[was[0]] -= was[1];
      live.delete(key);
    },
    wrap = (n, f) => {
      const o = P[n];
      P[n] = function (...a) {
        f(this, a);
        return o.apply(this, a);
      };
    },
    chain = (l) => (l > 1 ? 1.333 : 1);
  wrap('texStorage2D', (g, [t, l, f, w, h]) =>
    set(g.getParameter(t === 0x0de1 ? 0x8069 : 0x8514), 'tex', w * h * size(f) * chain(l) * (t === 0x0de1 ? 1 : 6)),
  );
  wrap('texStorage3D', (g, [t, l, f, w, h, d]) =>
    set(g.getParameter(t === 0x8c1a ? 0x8c1d : 0x806a), 'tex', w * h * d * size(f) * chain(l)),
  );
  wrap('texImage2D', (g, a) => {
    if (a.length > 6 && a[1] === 0 && a[0] === 0x0de1) set(g.getParameter(0x8069), 'tex', a[3] * a[4] * size(a[2]));
  });
  wrap('renderbufferStorageMultisample', (g, [, s, f, w, h]) =>
    set(g.getParameter(0x8ca7), 'target', w * h * size(f) * Math.max(1, s)),
  );
  wrap('renderbufferStorage', (g, [, f, w, h]) => set(g.getParameter(0x8ca7), 'target', w * h * size(f)));
  wrap('bufferData', (g, [t, d]) =>
    set(
      g.getParameter(t === 0x8893 ? 0x8895 : t === 0x8a11 ? 0x8a28 : 0x8894),
      'buf',
      typeof d === 'number' ? d : (d?.byteLength ?? 0),
    ),
  );
  wrap('deleteTexture', (_, [t]) => drop(t));
  wrap('deleteBuffer', (_, [t]) => drop(t));
  wrap('deleteRenderbuffer', (_, [t]) => drop(t));
}, quality);
const PLACES = {
  1: { road: null, carpark: [0, 21, 8, 1, 0], yard: [6, -12, -5, 1, -40], fire: [9, -28, -8, 1, -45] },
  2: { hall: [0, -3, 0, 1.5, -20], prep: [-6, -14.7, -9, 1, -18], contain: [1, -35, 0, 1.2, -40] },
  3: { dorm: [-5, -15, -9, 1, -18], bath: [-7, -27, -10, 1, -24], chapel: [0, -28, 0, 1, -36] },
  4: { hall_n: [0, -31, 0, 1, -5], pump: [19, -13, 24, 1, -16], study: [0, -37, 0, 1, -44] },
  5: { hall: [0, -9, 0, 1, -30], plain: [0, -62.5, 0, 1, -93] },
}[area];
setTimeout(() => {
  console.log('the time is up');
  void api.close().finally(() => process.exit(1));
}, 150000).unref();
const mb = (n) => Math.round(n / 1048576),
  memory = async (when) => {
    const m = await ev(() => ({
      ...window.gpuBytes,
      heap: performance.memory.usedJSHeapSize,
      ...window.echoes.pic.renderer.info.memory,
      programs: window.echoes.pic.renderer.info.programs.length,
    }));
    console.log(
      `memory ${when}: textures ${mb(m.tex)} MB, buffers ${mb(m.buf)} MB, picture ${mb(m.target)} MB, script ${mb(m.heap)} MB; ${m.geometries} shapes, ${m.textures} textures, ${m.programs} programs`,
    );
  };
let bad = 0;
try {
  await api.boot();
  await ev(() => document.fonts.ready);
  console.log('level:', await ev(() => document.body.dataset.level));
  const st = await ev(() =>
    Object.fromEntries(performance.getEntriesByType('mark').map((m) => [m.name, Math.round(m.startTime)])),
  );
  console.log('load, ms since the page opened:', JSON.stringify(st));
  await memory('at the menu');
  if (process.env.LOAD) throw 'load only';
  if (area !== '1') {
    const t = Date.now();
    await ev(async (n) => {
      const S = await import('/src/game/state.ts');
      const s = n === 2 ? S.enterLabs(null) : S.enterArea(n, null);
      if (n === 2) Object.assign(s.labs, { told: true, power: true, on: 4 });
      if (n === 4) Object.assign(s.core, { told: true, wall: true });
      if (n === 3) Object.assign(s.wards, { met: true });
      await window.echoes.play(true, s);
    }, Number(area));
    console.log(`area ${area} ready after ${((Date.now() - t) / 1000).toFixed(1)} s`);
    await memory(`in area ${area}`);
  }
  for (const [name, p] of Object.entries(PLACES)) {
    if (area === '1') {
      if (p)
        await api.from({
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
          x: p[0],
          z: p[1],
        });
      else await api.begin();
    }
    if (name === 'plain')
      await ev(async () => {
        const s = (await import('/src/game/state.ts')).enterArea(5, null);
        Object.assign(s.echo, { plain: true, untrue: ['cell', 'tess'] });
        s.x = 0;
        s.z = -62;
        await window.echoes.play(true, s);
      });
    if (p) await api.at(...p);
    await sleep(900);
    const r = await ev(async () => {
      const e = window.echoes,
        P = e.pic,
        R = P.renderer,
        gl = R.getContext(),
        px = new Uint8Array(4),
        go = window.requestAnimationFrame;
      let next = null;
      window.requestAnimationFrame = (f) => ((next = f), 0); /* the game stands still meanwhile */
      await new Promise((r) => setTimeout(r, 60));
      const one = () => {
          P.draw(1);
          gl.bindFramebuffer(gl.FRAMEBUFFER, null);
          gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
        },
        time = () => {
          for (let i = 0; i < 6; i++) one();
          const t = [];
          for (let i = 0; i < 24; i++) {
            const a = performance.now();
            one();
            t.push(performance.now() - a);
          }
          t.sort((a, b) => a - b);
          return +t[8].toFixed(2);
        },
        out = {};
      out.full = time();
      const i = R.info.render;
      out.calls = i.calls;
      out.ktris = Math.round(i.triangles / 1000);
      out.px = `${R.domElement.width}x${R.domElement.height}`;
      const L = P.lights;
      if (L.length) {
        P.lights = [];
        out.noShadows = time();
        P.lights = L;
      }
      if (P.tier.glow && P.spare < 2) {
        P.spare = 2;
        out.noGlow = time();
        P.spare = 0;
      }
      if (P.raw.samples) {
        const n = P.raw.samples;
        P.raw.samples = 0;
        P.raw.dispose();
        out.hardEdges = time();
        P.raw.samples = n;
        P.raw.dispose();
      }
      P.scale = 0.5;
      P.resize();
      out.quarterPixels = time();
      P.scale = 1;
      P.resize();
      /* the script's own part, without waiting for the graphics card */
      const js = [];
      for (let k = 0; k < 40; k++) {
        const a = performance.now();
        P.draw(1);
        js.push(performance.now() - a);
      }
      js.sort((a, b) => a - b);
      out.script = +js[20].toFixed(2);
      const g = e.game;
      const a = performance.now();
      for (let k = 0; k < 60; k++) g.update(1 / 60);
      out.logic = +((performance.now() - a) / 60).toFixed(2);
      window.requestAnimationFrame = go;
      if (next) go(next);
      return out;
    });
    console.log(name.padEnd(9), JSON.stringify(r));
    if (process.env.SHOT) await api.shot(`m-${area}-${name}-${quality}`);
  }
} catch (e) {
  if (e !== 'load only') {
    console.error(e);
    bad = 1;
  }
} finally {
  if (api.logs.length) console.log('PAGE:', [...new Set(api.logs)].slice(0, 6).join('\n'));
  await api.close();
}
process.exit(bad);
