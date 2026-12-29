/* Pictures and story checks also work while models are missing: with STUB=1 a missing one is shown as a candle, and its missing parts do nothing. */
import { existsSync, readFileSync } from 'node:fs';
export async function stub(api) {
  const missing = [];
  if (!process.env.STUB) {
    await api.boot();
    return () => 'all models are there';
  }
  {
    await api.page.setRequestInterception(true);
    api.page.on('request', (r) => {
      const f = new URL(r.url()).pathname;
      if (/^.models.*glb$/.test(f)) {
        const there = existsSync(`public${f}`);
        if (!there) missing.push(f.slice(8, -4));
        void r.respond({
          status: 200,
          contentType: 'model/gltf-binary',
          body: readFileSync(there ? `public${f}` : 'public/models/candle.glb'),
        });
      } else void r.continue();
    });
  }
  const { ev } = api;
  await api.boot();
  await ev(async () => {
    const { Placed } = await import('/src/world/models.ts'),
      { Actor } = await import('/src/game/actor.ts'),
      THREE = await import('/node_modules/three/build/three.module.js').catch(() => null);
    void THREE;
    const node = Placed.prototype.node,
      play = Actor.prototype.play;
    Placed.prototype.node = function (n) {
      if (this.nodes.has(n)) return node.call(this, n);
      (window.lacks ??= new Set()).add(`${this.root.name}.${n}`);
      return this.root.children[0] ?? this.root;
    };
    Actor.prototype.play = function (n, o) {
      if (!this.names.includes(n)) {
        (window.lacks ??= new Set()).add(`${this.root.name}:${n}`);
        return { timeScale: 1 };
      }
      return play.call(this, n, o);
    };
  });
  return async () =>
    `stand-ins: ${[...new Set(missing)].join(' ')} | lacks: ${(await ev(() => [...(window.lacks ?? [])])).filter((l) => !missing.includes(l.split(/[.:]/)[0])).join(' ')}`;
}
