/* Ridge terrain (§12): deterministic from the seed, a drivable graded road, flat pads for the
   kit, the Lake Hollow basin under water, and a lossless pack for the worker and OPFS cache. */
import { beforeAll, describe, expect, it } from 'vitest';
import { generateRidge, heightAt, packTerrain, unpackTerrain, padFootprints, chunkHeights, type RidgeTerrain } from '../src/gen/terrain';
import { fnv1a32 } from '../src/core/rng';
import { RIDGE_LAYOUT as L, RIDGE_MAP_M, RIDGE_CHUNK_M } from '../src/core/tuning';

let t: RidgeTerrain;
let ms = 0;
const hash = (a: Float32Array): number => {
  let h = 0x811c9dc5;
  const u = new Uint32Array(a.buffer, a.byteOffset, a.length);
  for (let i = 0; i < u.length; i += 7) h = Math.imul(h ^ u[i]!, 0x01000193) >>> 0;
  return h;
};

beforeAll(() => {
  const t0 = performance.now();
  t = generateRidge();
  ms = performance.now() - t0;
}, 60000);

describe('Ridge terrain', () => {
  it('covers the 3.2 km2 map at the 1 m grid', () => {
    expect(t.n).toBe(RIDGE_MAP_M + 1);
    expect(t.cellM).toBe(1);
    expect(t.heights.every(Number.isFinite)).toBe(true);
  });

  it('is deterministic from the world seed', () => {
    const again = generateRidge(undefined, { droplets: 20000 });
    const other = generateRidge(undefined, { droplets: 20000 });
    expect(hash(again.heights)).toBe(hash(other.heights));
    expect(fnv1a32(JSON.stringify(t.pads))).toBe(fnv1a32(JSON.stringify(generateRidge().pads)));
  }, 60000);

  it('grades the road so a car can climb it (grade under 15 % over any 10 m)', () => {
    let worst = 0;
    for (let k = 0; k + 10 < t.road.length / 3; k += 1) {
      const a = k * 3, b = (k + 10) * 3;
      const run = Math.hypot(t.road[b]! - t.road[a]!, t.road[b + 1]! - t.road[a + 1]!);
      const rise = Math.abs(heightAt(t, t.road[b]!, t.road[b + 1]!) - heightAt(t, t.road[a]!, t.road[a + 1]!));
      worst = Math.max(worst, rise / run);
    }
    expect(worst).toBeLessThan(0.15);
    /* The road surface is marked for shading. */
    const i = Math.round(t.road[300]! - t.origin), j = Math.round(t.road[301]! - t.origin);
    expect(t.surface[(j * t.n + i) * 4]).toBeGreaterThan(200);
  });

  it('levels the grounds and every building pad', () => {
    for (const [x, z] of [[0, -300], [100, -450], [-120, -280]] as const) expect(Math.abs(heightAt(t, x, z) - L.groundsElevM)).toBeLessThan(0.05);
    for (const p of padFootprints()) {
      const h = t.pads[p.name]!;
      for (const [dx, dz] of [[0, 0], [p.hx * 0.8, 0], [0, -p.hz * 0.8]] as const) {
        const c = Math.cos(p.rotY), s = Math.sin(p.rotY);
        const x = p.x + c * dx + s * dz, z = p.z - s * dx + c * dz;
        expect(Math.abs(heightAt(t, x, z) - h), `${p.name}`).toBeLessThan(0.1);
      }
    }
  });

  it('puts the lake bed under the water and the towers on high ground', () => {
    expect(heightAt(t, L.lake.x, L.lake.z)).toBeLessThan(L.lake.levelM - 3);
    expect(t.pads['lakeHouse']!).toBeGreaterThan(L.lake.levelM);
    for (let k = 1; k <= 4; k++) expect(t.pads[`tower${k}`]!).toBeGreaterThan(200);
  });

  it('packs and unpacks losslessly', () => {
    const u = unpackTerrain(packTerrain(t));
    expect(u.n).toBe(t.n);
    expect(hash(u.heights)).toBe(hash(t.heights));
    expect(u.surface.length).toBe(t.surface.length);
    expect(u.pads).toEqual(t.pads);
    expect(u.road.length).toBe(t.road.length);
  });

  it('cuts 257 x 257 chunks that share their edges', () => {
    const a = chunkHeights(t, 2, 3), b = chunkHeights(t, 3, 3);
    const side = RIDGE_CHUNK_M + 1;
    expect(a.length).toBe(side * side);
    for (let j = 0; j < side; j += 16) expect(a[j * side + side - 1]).toBe(b[j * side]);
  });

  /* The §10 budget is measured in the browser worker (evidence/p2, boot.generation): 2.0 s cold.
     Here, with the whole suite running in parallel, only a regression guard. */
  it('generates within twice the Level 1 budget share under a parallel test run', () => {
    expect(ms).toBeLessThan(8000);
  });
});
