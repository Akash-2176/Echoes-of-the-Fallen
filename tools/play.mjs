/* Opens the real game in Chrome and hands a script a few verbs:  node tools/play.mjs script.mjs [out] [port]
   The script exports default async ({ page, shot, sleep, ev, walk, look, use, photo }) => {} */
import { mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import puppeteer from 'puppeteer-core';
import { createServer } from 'vite';
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export async function launch({ port = 5310, ...o } = {}) {
  const server = await createServer({
    server: { port, strictPort: true, hmr: false, watch: null },
    logLevel: 'error',
    cacheDir: `node_modules/.vite-${port}`,
  });
  await server.listen();
  return attach({ server, port, ...o });
}
export async function attach({ server, port, out = '.scratch', width = 1600, height = 900, args = [] }) {
  mkdirSync(out, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true,
    defaultViewport: { width, height },
    args: [
      '--autoplay-policy=no-user-gesture-required',
      '--mute-audio',
      '--use-angle=d3d11',
      '--force_high_performance_gpu',
      ...args,
    ],
  });
  const page = await browser.newPage(),
    logs = [];
  page.on('console', (m) => {
    if (m.type() === 'error' || m.type() === 'warn') logs.push(`${m.type()}: ${m.text().slice(0, 600)}`);
  });
  page.on('pageerror', (e) => logs.push(`pageerror: ${e.stack?.slice(0, 700)}`));
  const ev = (f, ...a) => page.evaluate(f, ...a);
  const api = {
    page,
    logs,
    sleep,
    ev,
    shot: (n) => page.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 88 }),
    async boot() {
      const t = Date.now();
      await page.goto(`http://localhost:${port}/`, { waitUntil: 'load' });
      await page.waitForFunction(
        () => window.echoes || document.getElementById('loadtext').textContent.startsWith('The game could'),
        { timeout: 40000 },
      );
      if (!(await ev(() => !!window.echoes)))
        throw new Error(`${await ev(() => document.getElementById('loadtext').textContent)}\n${logs.join('\n')}`);
      return Date.now() - t;
    },
    /** Starts from a given state: { arrived:true, camera:true, ..., x, z, yaw } */
    from: (s) =>
      ev((p) => {
        const e = window.echoes;
        localStorage.setItem(
          'echoes.save.1',
          JSON.stringify({ taught: [], film: 6, real: 0, photos: 0, caught: 0, seconds: 0, x: 0, z: 20, yaw: 0, ...p }),
        );
        return e.play(true);
      }, s),
    begin: () => ev(() => window.echoes.play(false)),
    at: (x, z, tx, ty, tz) =>
      ev(
        (x, z, tx, ty, tz) => {
          const p = window.echoes.game.player;
          p.put(x, z, 0);
          const dx = tx - x,
            dz = tz - z,
            dy = ty - p.eye.y;
          p.yaw = Math.atan2(-dx, -dz);
          p.pitch = Math.atan2(dy, Math.hypot(dx, dz));
        },
        x,
        z,
        tx,
        ty,
        tz,
      ),
    /** Walks there with the forward key, along the same map the Walker uses. Returns the distance left. */
    walk: (x, z, o = {}) =>
      ev(
        async (x, z, o) => {
          const { game: g, input: I, level: L } = window.echoes,
            p = g.player;
          const map =
            g.swarm && !o.straight
              ? new (await import('/src/world/paths.ts')).Paths(L.land, L.solids, {
                  x0: -13,
                  z0: -47,
                  w: 105,
                  h: 201,
                  cell: 0.25,
                  r: 0.35,
                  tall: 1.9,
                })
              : g.paths;
          let way = o.straight ? [[x, z]] : (map.find(p.pos.x, p.pos.z, x, z) ?? [[x, z]]);
          way = [...way.slice(o.straight ? 0 : 1), [x, z]];
          const end = performance.now() + (o.ms ?? 30000);
          return new Promise((done) => {
            const tick = () => {
              while (
                way.length &&
                Math.hypot(way[0][0] - p.pos.x, way[0][1] - p.pos.z) < (way.length > 1 ? (g.swarm ? 0.3 : 0.45) : (o.near ?? 0.5))
              )
                way.shift();
              const d = Math.hypot(x - p.pos.x, z - p.pos.z);
              if (!way.length || performance.now() > end || g.mode !== 'walk') {
                I.held.delete('forward');
                I.held.delete('run');
                done({ d: +d.toFixed(2), mode: g.mode, x: +p.pos.x.toFixed(1), z: +p.pos.z.toFixed(1) });
                return;
              }
              p.yaw = Math.atan2(-(way[0][0] - p.pos.x), -(way[0][1] - p.pos.z));
              I.held.add('forward');
              if (o.run) I.held.add('run');
              requestAnimationFrame(tick);
            };
            tick();
          });
        },
        x,
        z,
        o,
      ),
    look: (x, y, z) =>
      ev(
        (x, y, z) => {
          const p = window.echoes.game.player,
            dx = x - p.eye.x,
            dy = y - p.eye.y,
            dz = z - p.eye.z;
          p.yaw = Math.atan2(-dx, -dz);
          p.pitch = Math.atan2(dy, Math.hypot(dx, dz));
        },
        x,
        y,
        z,
      ),
    /** Looks at a goal and uses it; returns the prompt that was shown. */
    async use(thing, hold = 0) {
      for (let k = 0; k < 2; k++) {
        await ev((t) => {
          const g = window.echoes.game,
            p = g.player,
            q = g.things.find((k) => k.id === t).pos(),
            dx = q.x - p.eye.x,
            dy = q.y - p.eye.y,
            dz = q.z - p.eye.z;
          p.yaw = Math.atan2(-dx, -dz);
          p.pitch = Math.atan2(dy, Math.hypot(dx, dz));
        }, thing);
        await sleep(k ? 180 : 350);
      }
      const prompt = await ev(() =>
        document.getElementById('prompt').classList.contains('on') ? document.getElementById('prompt').textContent : '',
      );
      if (hold) {
        await page.keyboard.down('KeyE');
        await sleep(hold);
        await page.keyboard.up('KeyE');
      } else await page.keyboard.press('KeyE');
      await sleep(200);
      return prompt;
    },
    /** Walks to a place from where a thing can be seen and reached. */
    async to(id, o = {}) {
      let w;
      for (let n = 0; n < 6; n++) {
        w = await api.near(id, n, o);
        if (w.d > 0.8) return w;
        const at = await ev(
          (id) =>
            window.echoes.game.things
              .find((k) => k.id === id)
              ?.pos()
              .toArray(),
          id,
        );
        if (!at) return w;
        await api.look(...at);
        await sleep(180);
        if (await ev(() => document.getElementById('prompt').classList.contains('on'))) return w;
      }
      return w;
    },
    async near(id, n, o) {
      const at = await ev(
        (id, r, n) => {
          const { game: g, level: L } = window.echoes,
            q = g.things.find((k) => k.id === id)?.pos() ?? (g.subjects ?? []).find((k) => k.id === id).mid,
            p = g.player.pos;
          const t = g.things.find((k) => k.id === id),
            seen = (x, z) => {
              const d = Math.hypot(x - q.x, 1.62 - q.y, z - q.z),
                k = Math.max(0, d - 0.35) / d;
              return (
                d < (t?.reach ?? 9) - 0.12 &&
                L.solids.clear(x, 1.62, z, x + (q.x - x) * k, 1.62 + (q.y - 1.62) * k, z + (q.z - z) * k, t?.skip ?? '\0')
              );
            },
            spots = [];
          for (const rr of r ? [r] : [0.9, 1.1, 1.3, 1.5])
            for (let a = 0; a < 6.28; a += 0.26) {
              const x = q.x + Math.sin(a) * rr,
                z = q.z + Math.cos(a) * rr;
              if (g.paths.isOpen(x, z) && seen(x, z)) spots.push([Math.hypot(x - p.x, z - p.z) + rr * 2, x, z]);
            }
          spots.sort((a, b) => a[0] - b[0]);
          let best = null;
          for (let i = 0; i < 8 && !best; i++) {
            const s = spots[Math.floor((((i + n * 1.4) % 8) * spots.length) / 8)];
            if (s && g.paths.find(p.x, p.z, s[1], s[2])) best = [s[1], s[2]];
          }
          return best;
        },
        id,
        o.r ?? 0,
        n,
      );
      if (!at) return { d: 99, no: `no way to ${id}` };
      return api.walk(at[0], at[1], { near: 0.35, ms: 20000, ...o });
    },
    async photo(name) {
      await page.keyboard.down('KeyQ');
      await page.waitForFunction(() => window.echoes.game.finder.open, { timeout: 5000 });
      await sleep(250);
      if (name) await api.shot(name);
      const lock = await ev(() => window.echoes.game.lockId);
      await page.keyboard.press('Space');
      await sleep(260);
      await page.keyboard.up('KeyQ');
      await page.waitForFunction(() => !window.echoes.game.finder.open, { timeout: 5000 });
      return lock;
    },
    state: () =>
      ev(() => ({
        ...window.echoes.game.state,
        mode: window.echoes.game.mode,
        goal: document.getElementById('goal').textContent,
        walker: window.echoes.game.walker?.state,
      })),
    async close() {
      await browser.close();
      await server.close();
    },
  };
  return api;
}
if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  const [, , script, out, port] = process.argv,
    api = await launch({ ...(out ? { out } : {}), ...(port ? { port: Number(port) } : {}) });
  let bad = 0;
  try {
    api.bootMs = await api.boot();
    await (await import(pathToFileURL(resolve(script)).href)).default(api);
  } catch (e) {
    console.error(e);
    bad = 1;
  } finally {
    if (api.logs.length) console.log('PAGE:', [...new Set(api.logs)].slice(0, 12).join('\n'));
    await api.close();
  }
  process.exit(bad);
}
