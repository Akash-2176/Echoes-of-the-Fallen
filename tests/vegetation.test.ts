/* Trees, rocks and their placement on the Ridge (§6, §12): determinism, triangle budgets per LOD,
   six distinct species, placement off the road, pads and lake, and chunk streaming. */
import { beforeAll, describe, expect, it } from 'vitest';
import { generateRidge, padFootprints, type RidgeTerrain } from '../src/gen/terrain';
import { generateTrees, growTree, meshHash, SPECIES, KIND_NEEDLES, triangleCount, type TreeVariant } from '../src/gen/trees';
import { buildRock, generateRocks, ROCK_CLASSES, type RockVariant } from '../src/gen/rocks';
import {
  bucketsOf, INSTANCE_STRIDE, placeChunk, ROCK_STRIDE, ScatterStreamer, TRUNK_STRIDE, type BucketInfo,
} from '../src/render/scatter';
import { CHUNKS_PER_SIDE } from '../src/gen/terrain';
import { RIDGE_LAYOUT as L, ROCKS, SCATTER, TREES } from '../src/core/tuning';

let terrain: RidgeTerrain;
let trees: TreeVariant[];
let rocks: RockVariant[];
let buckets: BucketInfo[];
let kitMs = 0;

beforeAll(() => {
  terrain = generateRidge();
  const t0 = performance.now();
  trees = generateTrees();
  rocks = generateRocks();
  kitMs = performance.now() - t0;
  buckets = bucketsOf(trees, rocks);
}, 60000);

describe('tree and rock generators', () => {
  it('are deterministic: the same seed gives identical geometry', () => {
    for (const s of SPECIES) {
      const a = growTree(s, 1), b = growTree(s, 1);
      expect(meshHash(a.near)).toBe(meshHash(b.near));
      expect(meshHash(a.far)).toBe(meshHash(b.far));
    }
    for (const c of ROCK_CLASSES) expect(meshHash(buildRock(c, 2).near)).toBe(meshHash(buildRock(c, 2).near));
    /* and a different seed grows a different tree */
    expect(meshHash(growTree('spruce', 0, 7).near)).not.toBe(meshHash(growTree('spruce', 0).near));
  });

  it('grow every species variant and rock in well under 2 s', () => {
    expect(trees.length).toBe(SPECIES.length * TREES.variants);
    expect(rocks.length).toBe(ROCK_CLASSES.length * ROCKS.variants);
    expect(kitMs).toBeLessThan(2000);
  });

  it('keep each LOD inside its triangle budget', () => {
    for (const t of trees) {
      const near = triangleCount(t.near), far = triangleCount(t.far);
      expect(near, `${t.species} ${t.variant} near`).toBeLessThanOrEqual(TREES.nearTrisMax);
      if (TREES.species[t.species].sprays > 0) expect(near, `${t.species} ${t.variant} near`).toBeGreaterThanOrEqual(TREES.nearTrisMinFoliage);
      expect(far, `${t.species} ${t.variant} far`).toBeGreaterThanOrEqual(TREES.farTrisMin);
      expect(far, `${t.species} ${t.variant} far`).toBeLessThanOrEqual(TREES.farTrisMax);
      /* The far LOD is a real reduction: about 8x for foliage trees; bare snags are already cheap near. */
      if (TREES.species[t.species].sprays > 0) expect(far * 8, `${t.species} ${t.variant} near ${near} far ${far}`).toBeLessThan(near + 1200);
      else expect(far, `${t.species} ${t.variant}`).toBeLessThan(near);
    }
    for (const r of rocks) {
      expect(triangleCount(r.near)).toBeLessThanOrEqual(ROCKS.classes[r.cls].nearTris);
      expect(triangleCount(r.far)).toBeLessThanOrEqual(ROCKS.classes[r.cls].farTris);
      expect(triangleCount(r.far)).toBeGreaterThan(0);
    }
  });

  it('grows six distinct species', () => {
    const v0 = SPECIES.map((s) => trees.find((t) => t.species === s && t.variant === 0)!);
    const foliage = (t: TreeVariant): number => {
      let n = 0;
      const idx = t.near.indices, tone = t.near.tone;
      for (let k = 0; k < idx.length; k += 3) if (tone[idx[k]! * 2 + 1] === KIND_NEEDLES) n++;
      return n / (idx.length / 3);
    };
    const desc = v0.map((t) => [t.heightM, t.crownRadiusM / t.heightM, foliage(t)]);
    for (let a = 0; a < desc.length; a++) for (let b = a + 1; b < desc.length; b++) {
      const da = desc[a]!, db = desc[b]!;
      const differs = da.some((v, k) => Math.abs(v - db[k]!) > 0.2 * Math.max(Math.abs(v), Math.abs(db[k]!), 0.05));
      expect(differs, `${SPECIES[a]} vs ${SPECIES[b]}`).toBe(true);
      expect(meshHash(v0[a]!.near)).not.toBe(meshHash(v0[b]!.near));
    }
    /* Silhouette signatures the species are chosen for. */
    const by = Object.fromEntries(v0.map((t) => [t.species, t]));
    expect(by.spruce!.heightM).toBeGreaterThan(by.whitePine!.heightM * 1.1); // tall spire
    expect(by.whitePine!.crownRadiusM).toBeGreaterThan(by.spruce!.crownRadiusM * 1.2); // broad
    expect(foliage(by.snag!)).toBe(0); // dead
    expect(foliage(by.deadBirch!)).toBe(0);
    /* The ridge pine's crown is flagged downwind (+x): its needles sit east of the trunk. */
    let sx = 0, n = 0;
    const rp = by.ridgePine!.near;
    for (let v = 0; v < rp.tone.length / 2; v++) if (rp.tone[v * 2 + 1] === KIND_NEEDLES) { sx += rp.positions[v * 3]!; n++; }
    expect(sx / n).toBeGreaterThan(0.12 * by.ridgePine!.heightM);
  });
});

describe('placement', () => {
  const all = (): Array<{ b: BucketInfo; x: number; y: number; z: number; s: number }> => {
    const out: Array<{ b: BucketInfo; x: number; y: number; z: number; s: number }> = [];
    for (let cz = 0; cz < CHUNKS_PER_SIDE; cz++) for (let cx = 0; cx < CHUNKS_PER_SIDE; cx++) {
      const c = placeChunk(terrain, streamerMask(), buckets, cx, cz);
      for (let k = 0; k < c.count; k++) {
        const o = k * INSTANCE_STRIDE;
        out.push({ b: buckets[c.instances[o]!]!, x: c.instances[o + 1]!, y: c.instances[o + 2]!, z: c.instances[o + 3]!, s: c.instances[o + 5]! });
      }
    }
    return out;
  };
  let mask: ScatterStreamer['mask'] | null = null;
  const streamerMask = (): ScatterStreamer['mask'] => (mask ??= new ScatterStreamer(terrain, buckets).mask);

  it('keeps trees and rocks off the road, pads, lake bed and buildings', () => {
    const inst = all();
    const treesPlaced = inst.filter((i) => i.b.kind === 'tree');
    expect(treesPlaced.length).toBeGreaterThan(10000);
    expect(inst.length - treesPlaced.length).toBeGreaterThan(1000);
    const n = terrain.n;
    const road = terrain.road;
    const foot = padFootprints();
    let insideFence = 0;
    for (const i of inst) {
      const si = Math.round(i.x - terrain.origin), sj = Math.round(i.z - terrain.origin);
      const k = (sj * n + si) * 4;
      expect(terrain.surface[k], 'road').toBe(0);
      expect(terrain.surface[k + 2], 'pad').toBe(0);
      expect(terrain.surface[k + 3], 'lake bed').toBe(0);
      /* Independent check of the road corridor: brute force over the centreline. */
      let d = Infinity;
      for (let r = 0; r < road.length; r += 3) d = Math.min(d, Math.hypot(road[r]! - i.x, road[r + 1]! - i.z));
      const clear = i.b.kind === 'tree' ? SCATTER.roadClearM : SCATTER.roadClearRockM;
      expect(d, `${i.b.name} at ${i.x.toFixed(1)}, ${i.z.toFixed(1)}`).toBeGreaterThan(clear - 1.5);
      for (const p of foot) {
        const c = Math.cos(p.rotY), s = Math.sin(p.rotY);
        const lx = c * (i.x - p.x) - s * (i.z - p.z), lz = s * (i.x - p.x) + c * (i.z - p.z);
        const fd = Math.hypot(Math.max(Math.abs(lx) - p.hx, 0), Math.max(Math.abs(lz) - p.hz, 0));
        expect(fd, `${i.b.name} near ${p.name}`).toBeGreaterThanOrEqual(SCATTER.buildingClearM);
      }
      const F = L.fence;
      if (i.x > F.minX && i.x < F.maxX && i.z > F.minZ && i.z < F.maxZ) {
        insideFence++;
        expect(i.b.kind, 'no rocks inside the grounds').toBe('tree');
      }
      expect(i.y).toBeGreaterThan(L.lake.levelM - 2);
    }
    /* A few trees in the grounds, not a forest. */
    expect(insideFence).toBeGreaterThan(0);
    expect(insideFence).toBeLessThan(treesPlaced.length * 0.01);
  }, 60000);

  it('places a chunk the same whatever was placed before, and streams deterministically', () => {
    const fresh = placeChunk(terrain, streamerMask(), buckets, 3, 2);
    const s1 = new ScatterStreamer(terrain, buckets);
    s1.update(-300, 400, 0, 1, true);
    s1.update(0, -250, Math.PI, 1, true);
    const viaStream = s1.chunk(3, 2);
    expect(Array.from(viaStream.instances)).toEqual(Array.from(fresh.instances));
    expect(Array.from(viaStream.trunks)).toEqual(Array.from(fresh.trunks));
    expect(Array.from(viaStream.rocks)).toEqual(Array.from(fresh.rocks));
    /* Two streamers given the same moves draw the same lists. */
    const s2 = new ScatterStreamer(terrain, buckets);
    s2.update(-300, 400, 0, 1, true);
    s2.update(0, -250, Math.PI, 1, true);
    for (let b = 0; b < buckets.length; b++) {
      expect(s2.near[b]!.count).toBe(s1.near[b]!.count);
      expect(Array.from(s2.far[b]!.matrices.subarray(0, s2.far[b]!.count * 16))).toEqual(Array.from(s1.far[b]!.matrices.subarray(0, s1.far[b]!.count * 16)));
    }
    /* Small moves do not rebuild; a move past the threshold does. Far chunks are dropped. */
    expect(s1.update(1, -250, Math.PI, 1)).toBe(false);
    expect(s1.update(0, -250 + SCATTER.rebuildM + 0.5, Math.PI, 1)).toBe(true);
    for (const c of s1.chunks.values()) {
      const x0 = -896 + c.cx * 256, z0 = -896 + c.cz * 256;
      const d = Math.hypot(Math.max(x0 - 0, 0, 0 - x0 - 256), Math.max(z0 + 250 - SCATTER.rebuildM - 0.5, 0, -250 - z0 - 256));
      expect(d).toBeLessThanOrEqual(SCATTER.loadM + 1);
    }
  });

  it('gives collision for every placed tree and rock', () => {
    const c = placeChunk(terrain, streamerMask(), buckets, 3, 3);
    let t = 0, r = 0;
    for (let k = 0; k < c.count; k++) (buckets[c.instances[k * INSTANCE_STRIDE]!]!.kind === 'tree' ? t++ : r++);
    expect(c.trunks.length / TRUNK_STRIDE).toBe(t);
    expect(c.rocks.length / ROCK_STRIDE).toBe(r);
    for (let k = 0; k < t; k++) {
      expect(c.trunks[k * TRUNK_STRIDE + 3]).toBeGreaterThan(0.05); // radius
      expect(c.trunks[k * TRUNK_STRIDE + 4]).toBeGreaterThan(2); // height
    }
    for (let k = 0; k < r; k++) for (let a = 3; a < 6; a++) expect(c.rocks[k * ROCK_STRIDE + a]).toBeGreaterThan(0.05);
  });

  it('stays inside the vegetation share of the Ridge budget from typical views', () => {
    const s = new ScatterStreamer(terrain, buckets);
    const halfH = Math.atan(Math.tan((70 / 2) * Math.PI / 180) * 16 / 9);
    for (const [x, z, yaw] of [[-10, -235, 2.58], [0, -250, Math.PI], [60, 250, 0], [-500, 100, 0], [372, -580, 0], [-69, -140, 3.25]] as const) {
      s.update(x, z, yaw, halfH, true);
      expect(s.stats.drawCalls).toBeLessThanOrEqual(buckets.length * 2);
      expect(s.stats.triangles, `view ${x}, ${z}`).toBeLessThan(600000);
    }
  });
});
