/* Generation worker (§10 "generation runs in workers behind" the consent form). Builds the
   Ridge terrain, cached in OPFS under its generator version, and transfers the result. */
import { GeneratorCache, opfsStore } from './opfs-cache';
import { generateRidge, packTerrain, VERSION as TERRAIN_VERSION } from './terrain';
import { WORLD_SEED } from '../core/tuning';

export interface WorldRequest { type: 'terrain'; seed: number }
export interface WorldReply { type: 'terrain'; data: ArrayBuffer; cached: boolean; ms: number }

const cacheP = opfsStore().then((s) => new GeneratorCache(s));

self.onmessage = async (e: MessageEvent<WorldRequest>) => {
  const t0 = performance.now();
  if (e.data.type === 'terrain') {
    const cache = await cacheP;
    const seed = e.data.seed ?? WORLD_SEED;
    const { data, cached } = await cache.getOrBuild('terrain', TERRAIN_VERSION, { seed }, async () => packTerrain(generateRidge(seed)));
    const reply: WorldReply = { type: 'terrain', data, cached, ms: performance.now() - t0 };
    (self as unknown as Worker).postMessage(reply, [data]);
  }
};
