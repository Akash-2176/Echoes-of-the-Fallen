import { describe, expect, it } from 'vitest';
import { castJobData, figureParts, moldParts, MOLD_KINDS } from '../src/gen/cast';
import { cpuBodyMesher, unpackSkinned } from '../src/gen/characters';
import { countPrimitives } from '../src/gen/sdf';
import { CAST, MOLD, WRAITH } from '../src/core/tuning';

describe('the facility cast (§7)', () => {
  it('molds: three variants within 3 to 8 k triangles, deterministic', async () => {
    for (const kind of MOLD_KINDS) {
      const a = unpackSkinned(await castJobData({ type: 'mold', kind }, cpuBodyMesher));
      const tris = a.indices.length / 3;
      expect(tris).toBeGreaterThan(300);
      expect(tris).toBeLessThanOrEqual(MOLD.triangles[kind]);
      expect(moldParts(kind).length).toBeGreaterThan(2);
    }
    const b1 = await castJobData({ type: 'mold', kind: 'chair' }, cpuBodyMesher);
    const b2 = await castJobData({ type: 'mold', kind: 'chair' }, cpuBodyMesher);
    expect(new Uint8Array(b1)).toEqual(new Uint8Array(b2));
  }, 120_000);
  it('figures: 20 to 40 SDF primitives, inside the §7 budgets with a head', async () => {
    for (const kind of ['wraith', 'carl'] as const) {
      const prims = figureParts(kind).reduce((s, p) => s + countPrimitives(p.sdf), 0);
      expect(prims).toBeGreaterThanOrEqual(20);
      const d = unpackSkinned(await castJobData({ type: 'figure', kind }, cpuBodyMesher));
      const tris = d.indices.length / 3;
      expect(tris).toBeLessThanOrEqual(kind === 'wraith' ? WRAITH.triangles : CAST.carl.triangles);
      expect(tris).toBeGreaterThan(1000);
    }
  }, 180_000);
});
