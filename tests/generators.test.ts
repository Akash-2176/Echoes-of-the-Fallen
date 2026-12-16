import { describe, expect, it } from 'vitest';
import { buildCaseTable, cellularNoise, evalSdf, hash3, roundBox, sphere, union, at, cappedCone, capsule, ellipsoid } from '../src/gen/sdf';
import { fieldCpu, isWatertight, shade, simplify, trianglesCpu, weld, type Grid, type IndexedMesh } from '../src/gen/mesher';
import { GeneratorCache, entryName, memoryStore, packMesh, unpackMesh } from '../src/gen/opfs-cache';

function signedVolume(m: IndexedMesh): number {
  let v = 0;
  for (let t = 0; t < m.indices.length; t += 3) {
    const [a, b, c] = [m.indices[t]!, m.indices[t + 1]!, m.indices[t + 2]!];
    const p = (i: number): [number, number, number] => [m.positions[i * 3]!, m.positions[i * 3 + 1]!, m.positions[i * 3 + 2]!];
    const [ax, ay, az] = p(a), [bx, by, bz] = p(b), [cx, cy, cz] = p(c);
    v += (ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)) / 6;
  }
  return v;
}

const unitGrid = (n: number, half = 1.2): Grid => ({ min: [-half, -half, -half], max: [half, half, half], n: [n, n, n] });

describe('SDF primitives', () => {
  it('measures distance correctly on simple shapes', () => {
    expect(evalSdf(sphere(1), 2, 0, 0)).toBeCloseTo(1);
    expect(evalSdf(roundBox([2, 2, 2], 0), 0, 3, 0)).toBeCloseTo(2);
    expect(evalSdf(capsule([0, 0, 0], [0, 1, 0], 0.5), 1, 0.5, 0)).toBeCloseTo(0.5);
    expect(evalSdf(cappedCone(1, 0.5, 0.5), 0, 0.5, 1)).toBeCloseTo(0.5);
    expect(evalSdf(ellipsoid([1, 1, 1]), 0, 0, 2)).toBeCloseTo(1);
    expect(evalSdf(at([1, 0, 0], sphere(1)), 1, 0, 0)).toBeCloseTo(-1);
  });

  it('hashes and noise are deterministic', () => {
    expect(hash3(1, 2, 3, 4)).toBe(hash3(1, 2, 3, 4));
    expect(hash3(1, 2, 3, 4)).not.toBe(hash3(1, 2, 3, 5));
    const c = cellularNoise(0.3, 1.7, -2.2, 9);
    expect(c).toBe(cellularNoise(0.3, 1.7, -2.2, 9));
    expect(c).toBeGreaterThanOrEqual(0);
    expect(c).toBeLessThan(1.8);
  });
});

describe('marching cubes (derived case table)', () => {
  const table = buildCaseTable();

  it('covers all 256 cases, empty and full produce nothing, complements match', () => {
    expect(table).toHaveLength(256);
    expect(table[0]).toEqual([]);
    expect(table[255]).toEqual([]);
    for (let c = 1; c < 255; c++) expect(table[c]!.length).toBeGreaterThan(0);
    /* A single inside corner gives one triangle. */
    expect(table[1]!.length).toBe(3);
  });

  it('meshes a sphere watertight, wound outward, with the right volume', () => {
    const g = unitGrid(32);
    const values = fieldCpu(sphere(1), g);
    const mesh = weld(values, g, trianglesCpu(values, g));
    expect(isWatertight(mesh)).toBe(true);
    const vol = signedVolume(mesh);
    expect(vol).toBeGreaterThan(0); // positive: counter-clockwise seen from outside
    expect(vol).toBeCloseTo((4 / 3) * Math.PI, 1);
  });

  it('stays watertight on a shape with saddles and thin parts', () => {
    const shape = union(0.05, sphere(0.6), at([0.55, 0, 0], sphere(0.45)), capsule([-1, -0.8, 0], [1, 0.8, 0], 0.08));
    const g = unitGrid(40);
    const values = fieldCpu(shape, g);
    const mesh = weld(values, g, trianglesCpu(values, g));
    expect(isWatertight(mesh)).toBe(true);
  });

  it('is deterministic', () => {
    const g = unitGrid(20);
    const a = trianglesCpu(fieldCpu(sphere(0.9), g), g);
    const b = trianglesCpu(fieldCpu(sphere(0.9), g), g);
    expect(Buffer.from(a.buffer).equals(Buffer.from(b.buffer))).toBe(true);
  });
});

describe('simplification and shading', () => {
  it('simplifies to the budget, keeps the mesh closed and the volume close', () => {
    const g = unitGrid(40);
    const values = fieldCpu(sphere(1), g);
    const mesh = weld(values, g, trianglesCpu(values, g));
    const before = mesh.indices.length / 3;
    const small = simplify(mesh, 2000);
    expect(before).toBeGreaterThan(8000);
    expect(small.indices.length / 3).toBeLessThanOrEqual(2000);
    expect(isWatertight(small)).toBe(true);
    expect(signedVolume(small) / signedVolume(mesh)).toBeGreaterThan(0.97);
  });

  it('gives outward normals and less occlusion on open surfaces than in creases', () => {
    const shape = union(0.02, roundBox([1.2, 0.2, 1.2], 0.02), at([0, 0.5, 0], roundBox([0.2, 0.8, 1.2], 0.02)));
    const g = unitGrid(40);
    const values = fieldCpu(shape, g);
    const mesh = shade(weld(values, g, trianglesCpu(values, g)), values, g, [0.05, 0.1, 0.2, 0.3]);
    /* The vertex nearest the inside corner where the wall meets the slab is darker than the
       vertex nearest the open slab edge. */
    let crease = -1, open = -1, dc = Infinity, dopen = Infinity;
    for (let v = 0; v < mesh.ao.length; v++) {
      const x = mesh.positions[v * 3]!, y = mesh.positions[v * 3 + 1]!, z = mesh.positions[v * 3 + 2]!;
      const d1 = Math.hypot(x - 0.1, y - 0.1, z);
      const d2 = Math.hypot(x - 0.55, y - 0.1, z);
      if (d1 < dc) { dc = d1; crease = v; }
      if (d2 < dopen) { dopen = d2; open = v; }
    }
    expect(mesh.ao[crease]!).toBeLessThan(mesh.ao[open]! - 0.1);
    /* Top of the slab, away from the wall: normal points up. */
    let top = -1, dt = Infinity;
    for (let v = 0; v < mesh.ao.length; v++) {
      const d = Math.hypot(mesh.positions[v * 3]! - 0.45, mesh.positions[v * 3 + 1]! - 0.1, mesh.positions[v * 3 + 2]! - 0.3);
      if (d < dt) { dt = d; top = v; }
    }
    expect(mesh.normals[top * 3 + 1]!).toBeGreaterThan(0.9);
  });
});

describe('Weeping Angel (section 12 recipe)', async () => {
  const { angelSdf, ANGEL_GRID, twoBoneIk } = await import('../src/gen/characters');
  const { countPrimitives } = await import('../src/gen/sdf');
  const { ANGEL_TRIANGLES } = await import('../src/core/tuning');

  it('two-bone IK keeps bone lengths and reaches the target', () => {
    const { elbow, wrist } = twoBoneIk([0, 0, 0], [0.3, 0.3, 0.1], 0.29, 0.27, [0, -1, 0]);
    expect(Math.hypot(...elbow)).toBeCloseTo(0.29, 6);
    expect(Math.hypot(wrist[0] - elbow[0], wrist[1] - elbow[1], wrist[2] - elbow[2])).toBeCloseTo(0.27, 6);
    expect(Math.hypot(wrist[0] - 0.3, wrist[1] - 0.3, wrist[2] - 0.1)).toBeLessThan(1e-9);
    expect(elbow[1]).toBeLessThan(0.15); // bent toward the pole
  });

  it('uses 20 to 40 primitives, meshes closed at 48 cubed and simplifies to 8 k', () => {
    const sdf = angelSdf({ pose: 0, seed: 1987 });
    const n = countPrimitives(sdf);
    expect(n).toBeGreaterThanOrEqual(20);
    expect(n).toBeLessThanOrEqual(40);
    const values = fieldCpu(sdf, ANGEL_GRID);
    const mesh = weld(values, ANGEL_GRID, trianglesCpu(values, ANGEL_GRID));
    expect(mesh.indices.length / 3).toBeGreaterThan(ANGEL_TRIANGLES);
    const small = simplify(mesh, ANGEL_TRIANGLES);
    expect(small.indices.length / 3).toBeLessThanOrEqual(ANGEL_TRIANGLES);
    expect(small.indices.length / 3).toBeGreaterThan(ANGEL_TRIANGLES * 0.98);
    /* Standing on the floor, about 1.86 m tall. */
    let minY = Infinity, maxY = -Infinity;
    for (let i = 1; i < small.positions.length; i += 3) { minY = Math.min(minY, small.positions[i]!); maxY = Math.max(maxY, small.positions[i]!); }
    expect(minY).toBeLessThan(0.03);
    expect(maxY).toBeGreaterThan(1.8);
    expect(maxY).toBeLessThan(1.95);
  }, 60000);
});

describe('generator cache (§12 OPFS cache)', () => {
  it('builds once, then serves the cached bytes', async () => {
    const cache = new GeneratorCache(memoryStore());
    let builds = 0;
    const build = async (): Promise<ArrayBuffer> => { builds++; return new Uint8Array([1, 2, 3]).buffer; };
    const a = await cache.getOrBuild('trees', 1, { species: 'pine', seed: 1987 }, build);
    const b = await cache.getOrBuild('trees', 1, { seed: 1987, species: 'pine' }, build); // same params, other key order
    expect(a.cached).toBe(false);
    expect(b.cached).toBe(true);
    expect(builds).toBe(1);
    expect([...new Uint8Array(b.data)]).toEqual([1, 2, 3]);
  });

  it('a version bump invalidates only that generator', async () => {
    const store = memoryStore();
    const cache = new GeneratorCache(store);
    const bytes = async (): Promise<ArrayBuffer> => new Uint8Array([9]).buffer;
    await cache.getOrBuild('trees', 1, { s: 1 }, bytes);
    await cache.getOrBuild('rocks', 1, { s: 1 }, bytes);
    const bumped = await cache.getOrBuild('trees', 2, { s: 1 }, bytes);
    expect(bumped.cached).toBe(false);
    expect(await store.list('trees')).toEqual([entryName(2, { s: 1 })]);
    expect(await store.list('rocks')).toEqual([entryName(1, { s: 1 })]);
  });

  it('round-trips a mesh through pack and unpack', () => {
    const m = {
      positions: new Float32Array([0, 1, 2, 3, 4, 5, 6, 7, 8]),
      normals: new Float32Array([0, 0, 1, 0, 0, 1, 0, 0, 1]),
      ao: new Float32Array([0.25, 0.5, 1]),
      indices: new Uint32Array([0, 1, 2]),
    };
    const back = unpackMesh(packMesh(m));
    expect([...back.positions]).toEqual([...m.positions]);
    expect([...back.normals]).toEqual([...m.normals]);
    expect([...back.ao]).toEqual([...m.ao]);
    expect([...back.indices]).toEqual([...m.indices]);
    expect(() => unpackMesh(new ArrayBuffer(16))).toThrow();
  });
});
