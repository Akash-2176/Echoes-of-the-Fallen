/* Trees and rocks on the Ridge: placement, streaming and rendering (§6 "6 grown pine species,
   rock clusters", §12 Trees and Rocks, §10 Ridge budget 1.2 M triangles / 350 draw calls).

   Placement is deterministic per 256 m chunk (§2): a jittered grid of candidate sites, each with
   a fixed number of draws from the chunk's own PCG32 stream, accepted by a density that reads the
   terrain (slope, erosion sediment, altitude, a stand-and-clearing noise) and kept off the road
   corridor, the building pads, the lake bed, the grounds' gravel and the fence line. A chunk's
   result never depends on which chunks were placed before it.

   Streaming: chunks within SCATTER.loadM of the player are placed (and dropped again beyond it).
   Instance lists are rebuilt only after the camera moves SCATTER.rebuildM or turns
   SCATTER.rebuildTurnDeg: each instance is drawn at its bucket's near LOD inside the LOD
   distance, far LOD out to its cull distance, and skipped outside the view wedge plus a margin.

   Rendering: one InstancedMesh per species variant (or rock class variant) and LOD, all sharing
   one material, so the whole of the Ridge's vegetation is at most 54 draw calls.

   The placement and streaming half (ScatterStreamer, placeChunk) is pure and three.js-free, so
   it can run in the generation worker; VegetationScatter builds the three.js objects. */

import {
  BufferAttribute, BufferGeometry, DoubleSide, DynamicDrawUsage, Group, InstancedMesh, type PerspectiveCamera,
} from 'three';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  atan, attribute, floor, fract, max, mix, normalViewGeometry, positionGeometry, sin, smoothstep, step, varying, vec4,
} from 'three/tsl';
import { stream } from '../core/rng';
import { RIDGE_CHUNK_M, RIDGE_LAYOUT as L, ROCKS, SCATTER as SC, SCATTER_RULES as SR, TREES, VEG_INK, WORLD_SEED } from '../core/tuning';
import { CHUNKS_PER_SIDE, HALF, heightAt, normalAt, padFootprints, type RidgeTerrain } from '../gen/terrain';
import { valueNoise2 } from '../gen/sdf';
import { generateTrees, SPECIES, type SpeciesName, type TreeVariant, type VegMesh } from '../gen/trees';
import { generateRocks, ROCK_CLASSES, type RockClass, type RockVariant } from '../gen/rocks';
import { colourUniform } from './renderer';
import { spotBlack } from './ink/gbuffer';

export const VERSION = 1;

/* ---------- Buckets ---------- */

/** One drawable kind: a species variant or a rock class variant. */
export interface BucketInfo {
  kind: 'tree' | 'rock';
  name: SpeciesName | RockClass;
  variant: number;
  boundRadiusM: number;
  heightM: number;
  trunkRadiusM: number;
  /** Rocks: half extents and centre of the mesh box (rock space). */
  half: [number, number, number];
  centre: [number, number, number];
  lodM: number;
  cullM: number;
  nearTris: number;
  farTris: number;
}

/** Buckets in draw order: every tree variant (species-major), then every rock variant. */
export function bucketsOf(trees: readonly TreeVariant[], rocks: readonly RockVariant[]): BucketInfo[] {
  const out: BucketInfo[] = [];
  for (const t of trees) {
    out.push({
      kind: 'tree', name: t.species, variant: t.variant, boundRadiusM: t.boundRadiusM, heightM: t.heightM, trunkRadiusM: t.trunkRadiusM,
      half: [t.crownRadiusM, t.heightM / 2, t.crownRadiusM], centre: [0, t.heightM / 2, 0],
      lodM: SC.lodM, cullM: t.species === 'youngPine' ? SC.cullSmallTreeM : SC.cullM,
      nearTris: t.stats.nearTris, farTris: t.stats.farTris,
    });
  }
  for (const r of rocks) {
    out.push({
      kind: 'rock', name: r.cls, variant: r.variant, boundRadiusM: r.boundRadiusM, heightM: r.half[1] * 2, trunkRadiusM: 0,
      half: r.half, centre: r.centre, lodM: SC.lodRockM[r.cls], cullM: SC.cullRockM[r.cls],
      nearTris: r.stats.nearTris, farTris: r.stats.farTris,
    });
  }
  return out;
}

const treeBucket = (s: SpeciesName, v: number): number => SPECIES.indexOf(s) * TREES.variants + v;
const rockBucket = (c: RockClass, v: number): number => SPECIES.length * TREES.variants + ROCK_CLASSES.indexOf(c) * ROCKS.variants + v;

/* ---------- Placement mask ---------- */

const smooth = (e0: number, e1: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
};

/** What placement reads besides the terrain: distance to the road centreline on a 2 m grid. */
export interface ScatterMask { roadCellM: number; roadN: number; roadDist: Float32Array }

export function buildMask(t: RidgeTerrain): ScatterMask {
  const cell = 2;
  const n = Math.ceil((HALF * 2) / cell) + 1;
  const dist = new Float32Array(n * n).fill(1e9);
  const reach = Math.max(SC.roadClearM, SR.youngRoadM) + cell;
  const rc = Math.ceil(reach / cell);
  for (let k = 0; k < t.road.length; k += 3) {
    const x = t.road[k]!, z = t.road[k + 1]!;
    const ci = Math.round((x + HALF) / cell), cj = Math.round((z + HALF) / cell);
    for (let j = Math.max(0, cj - rc); j <= Math.min(n - 1, cj + rc); j++) {
      for (let i = Math.max(0, ci - rc); i <= Math.min(n - 1, ci + rc); i++) {
        const d = Math.hypot(-HALF + i * cell - x, -HALF + j * cell - z);
        const idx = j * n + i;
        if (d < dist[idx]!) dist[idx] = d;
      }
    }
  }
  return { roadCellM: cell, roadN: n, roadDist: dist };
}

function roadDistance(m: ScatterMask, x: number, z: number): number {
  const i = Math.min(m.roadN - 1, Math.max(0, Math.round((x + HALF) / m.roadCellM)));
  const j = Math.min(m.roadN - 1, Math.max(0, Math.round((z + HALF) / m.roadCellM)));
  return m.roadDist[j * m.roadN + i]!;
}

const FOOTPRINTS = padFootprints();

function footprintDistance(x: number, z: number): number {
  let best = Infinity;
  for (const p of FOOTPRINTS) {
    const c = Math.cos(p.rotY), s = Math.sin(p.rotY);
    const wx = x - p.x, wz = z - p.z;
    const lx = c * wx - s * wz, lz = s * wx + c * wz;
    best = Math.min(best, Math.hypot(Math.max(Math.abs(lx) - p.hx, 0), Math.max(Math.abs(lz) - p.hz, 0)));
  }
  return best;
}

const F = L.fence;
const insideFence = (x: number, z: number): boolean => x > F.minX && x < F.maxX && z > F.minZ && z < F.maxZ;
const fenceLineDistance = (x: number, z: number): number => {
  if (insideFence(x, z)) return Math.min(x - F.minX, F.maxX - x, z - F.minZ, F.maxZ - z);
  return Math.hypot(Math.max(F.minX - x, 0, x - F.maxX), Math.max(F.minZ - z, 0, z - F.maxZ));
};

/** Whether the 1 m sample nearest (x, z) is road, pad gravel or lake bed (or under water). */
function blocked(t: RidgeTerrain, x: number, z: number): boolean {
  const i = Math.round((x - t.origin) / t.cellM), j = Math.round((z - t.origin) / t.cellM);
  if (i < 0 || j < 0 || i >= t.n || j >= t.n) return true;
  const k = (j * t.n + i) * 4;
  if (t.surface[k]! > 0 || t.surface[k + 2]! > 0 || t.surface[k + 3]! > 0) return true;
  return t.heights[j * t.n + i]! < L.lake.levelM + 0.5;
}

/** Clear of road, pads and lake at the site and around it. */
function siteClear(t: RidgeTerrain, x: number, z: number, r: number): boolean {
  return !blocked(t, x, z) && !blocked(t, x + r, z) && !blocked(t, x - r, z) && !blocked(t, x, z + r) && !blocked(t, x, z - r);
}

/* ---------- Placement per chunk ---------- */

/** Floats per placed instance: bucket, x, y, z, rotY, scale, tiltX, tiltZ. */
export const INSTANCE_STRIDE = 8;
/** Floats per trunk collider: x, y (ground), z, radius, height. */
export const TRUNK_STRIDE = 5;
/** Floats per rock collider (box): centre x, y, z, half extents x, y, z, rotY. */
export const ROCK_STRIDE = 7;

export interface ChunkScatter {
  cx: number;
  cz: number;
  /** INSTANCE_STRIDE floats per instance. */
  instances: Float32Array;
  count: number;
  /** Collision for the lead's physics: tree trunks as vertical cylinders, rocks as boxes. */
  trunks: Float32Array;
  rocks: Float32Array;
}

function pickWeighted(r: number, weights: readonly number[]): number {
  let sum = 0;
  for (const w of weights) sum += w;
  let acc = 0;
  for (let k = 0; k < weights.length; k++) {
    acc += weights[k]! / sum;
    if (r < acc) return k;
  }
  return weights.length - 1;
}

/** Places one chunk's trees and rocks. Pure and deterministic in (terrain, chunk, seed). */
export function placeChunk(t: RidgeTerrain, mask: ScatterMask, buckets: readonly BucketInfo[], cx: number, cz: number, seed = WORLD_SEED): ChunkScatter {
  const inst: number[] = [];
  const trunks: number[] = [];
  const rocks: number[] = [];
  const x0 = -HALF + cx * RIDGE_CHUNK_M, z0 = -HALF + cz * RIDGE_CHUNK_M;
  const lake = L.lake;

  /* Trees. Every cell makes the same eight draws whether or not a tree is placed. */
  const tRng = stream(`scatter:trees:${cx},${cz}`, seed);
  const tCells = Math.round(RIDGE_CHUNK_M / SC.treeCellM), tCell = RIDGE_CHUNK_M / tCells;
  const W = SR.species;
  for (let j = 0; j < tCells; j++) for (let i = 0; i < tCells; i++) {
    const jx = tRng.next(), jz = tRng.next(), accept = tRng.next(), pick = tRng.next();
    const vr = tRng.next(), rot = tRng.next(), sc = tRng.next(), extra = tRng.next();
    const x = x0 + (i + jx) * tCell, z = z0 + (j + jz) * tCell;
    if (Math.abs(x) > HALF - 2 || Math.abs(z) > HALF - 2) continue;
    if (!siteClear(t, x, z, SR.groundProbeM)) continue;
    const road = roadDistance(mask, x, z);
    if (road < SC.roadClearM) continue;
    if (footprintDistance(x, z) < SC.buildingClearM) continue;
    if (fenceLineDistance(x, z) < SC.fenceClearM) continue;
    const y = heightAt(t, x, z);
    const slope = 1 - normalAt(t, x, z, 2)[1];
    const sed = t.surface[(Math.round(z - t.origin) * t.n + Math.round(x - t.origin)) * 4 + 1]! / 255;
    const stand = Math.min(1, Math.max(0, 0.5 + 0.5 * SC.standContrast * valueNoise2(x / SC.standScaleM, z / SC.standScaleM, seed + 501)));
    const crest = smooth(SC.altitudeThinM[0], SC.altitudeThinM[1], y);
    let density = SC.treeDensity * stand * (1 - smooth(SC.slopeFull, SC.slopeNone, slope)) * (1 - crest * (1 - SC.altitudeThinTo));
    if (insideFence(x, z)) density *= SC.groundsTreeDensity;
    /* Young pines also fill clearing edges and the road's verge, where the stand is thin. */
    const edge = Math.max(1 - stand, 1 - smooth(SC.roadClearM, SR.youngRoadM, road)) * (stand > 0.05 ? 1 : 0);
    const youngW = W.youngPine * (1 + SR.youngEdgeGain * edge);
    if (accept >= density && !(extra < SC.treeDensity * youngW * 0.25 * edge)) continue;
    const shore = 1 - smooth(0, SC.lakeShoreM * 2, Math.hypot(x - lake.x, z - lake.z) - lake.radiusM);
    const weights = [
      W.spruce * (1 - 0.6 * crest),
      W.whitePine * (1 - smooth(SR.whitePineFadeM[0], SR.whitePineFadeM[1], y)),
      SR.ridgePineGain * smooth(SR.ridgePineRiseM[0], SR.ridgePineRiseM[1], y) + SR.ridgePineSlopeGain * smooth(SC.slopeFull, SC.slopeNone, slope) * crest,
      youngW,
      W.snag * (1 + SR.snagCrestGain * crest),
      W.deadBirch + SR.birchSedimentGain * sed + SR.birchShoreGain * shore,
    ];
    const species = SPECIES[pickWeighted(pick, weights)]!;
    const b = treeBucket(species, Math.min(TREES.variants - 1, Math.floor(vr * TREES.variants)));
    const info = buckets[b]!;
    /* Sit on the lowest ground under the trunk, so no root floats on a slope. */
    const r = info.trunkRadiusM * TREES.rootFlare;
    const yb = Math.min(y, heightAt(t, x + r, z), heightAt(t, x - r, z), heightAt(t, x, z + r), heightAt(t, x, z - r));
    const rotY = species === 'ridgePine' ? (rot - 0.5) * 2 * SR.ridgePineYawJitter : rot * Math.PI * 2;
    const scale = SC.scaleJitter[0] + sc * (SC.scaleJitter[1] - SC.scaleJitter[0]);
    inst.push(b, x, yb, z, rotY, scale, 0, 0);
    trunks.push(x, yb, z, info.trunkRadiusM * scale, info.heightM * scale);
  }

  /* Rocks: on steep ground and the lake shore, a large one sometimes gathering a cluster. */
  const rRng = stream(`scatter:rocks:${cx},${cz}`, seed);
  const rCells = Math.round(RIDGE_CHUNK_M / SC.rockCellM), rCell = RIDGE_CHUNK_M / rCells;
  const rw = ROCK_CLASSES.map((c) => SR.rockClassWeights[c]);
  const placeRock = (x: number, z: number, cls: RockClass, vr: number, rot: number, sc: number): void => {
    if (Math.abs(x) > HALF - 4 || Math.abs(z) > HALF - 4) return;
    const b = rockBucket(cls, Math.min(ROCKS.variants - 1, Math.floor(vr * ROCKS.variants)));
    const info = buckets[b]!;
    const reach = Math.max(info.half[0], info.half[2]);
    if (!siteClear(t, x, z, reach)) return;
    if (roadDistance(mask, x, z) < SC.roadClearRockM + reach) return;
    if (footprintDistance(x, z) < SC.buildingClearM) return;
    if (insideFence(x, z) || fenceLineDistance(x, z) < SC.fenceClearM + reach) return;
    const scale = SC.scaleJitter[0] + sc * (SC.scaleJitter[1] - SC.scaleJitter[0]);
    const [nx, , nz] = normalAt(t, x, z, Math.max(1, reach));
    const ground = Math.min(heightAt(t, x, z), heightAt(t, x + reach, z), heightAt(t, x - reach, z), heightAt(t, x, z + reach), heightAt(t, x, z - reach));
    const bottom = info.centre[1] - info.half[1];
    const y = ground - bottom * scale - SC.rockSink * info.half[1] * 2 * scale;
    const rotY = rot * Math.PI * 2;
    /* Lean with the slope: tilt about x by the slope toward +z, about z by the slope toward +x. */
    const tiltX = Math.asin(Math.max(-1, Math.min(1, nz))) * SR.rockTiltGain;
    const tiltZ = -Math.asin(Math.max(-1, Math.min(1, nx))) * SR.rockTiltGain;
    inst.push(b, x, y, z, rotY, scale, tiltX, tiltZ);
    const c = Math.cos(rotY), s = Math.sin(rotY);
    const ox = info.centre[0] * scale, oz = info.centre[2] * scale;
    const k = SR.rockColliderShrink * scale;
    rocks.push(x + c * ox + s * oz, y + info.centre[1] * scale, z - s * ox + c * oz, info.half[0] * k, info.half[1] * k, info.half[2] * k, rotY);
  };
  for (let j = 0; j < rCells; j++) for (let i = 0; i < rCells; i++) {
    const jx = rRng.next(), jz = rRng.next(), accept = rRng.next(), pick = rRng.next();
    const vr = rRng.next(), rot = rRng.next(), sc = rRng.next(), cl = rRng.next();
    const x = x0 + (i + jx) * rCell, z = z0 + (j + jz) * rCell;
    if (Math.abs(x) > HALF - 4 || Math.abs(z) > HALF - 4) continue;
    const slope = 1 - normalAt(t, x, z, 2)[1];
    const shoreD = Math.abs(Math.hypot(x - lake.x, z - lake.z) - lake.radiusM);
    const shore = 1 - smooth(SC.lakeShoreM * 0.5, SC.lakeShoreM, shoreD);
    const density = SC.rockDensity * (1 + SC.rockSlopeGain * smooth(0.1, 0.5, slope) * 2 + SC.rockShoreGain * shore);
    if (accept >= density) continue;
    const cls = ROCK_CLASSES[pickWeighted(pick, rw)]!;
    const before = inst.length;
    placeRock(x, z, cls, vr, rot, sc);
    if (inst.length === before || cls !== 'large' || cl >= SC.clusterChance) continue;
    const n = SC.clusterRocks[0] + Math.floor(rRng.next() * (SC.clusterRocks[1] - SC.clusterRocks[0] + 1));
    for (let k = 0; k < n; k++) {
      const a = rRng.next() * Math.PI * 2, d = SC.clusterRadiusM * (0.45 + 0.55 * rRng.next());
      const c2 = rRng.next() < 0.5 ? 'small' : 'medium';
      placeRock(x + Math.cos(a) * d, z + Math.sin(a) * d, c2, rRng.next(), rRng.next(), rRng.next());
    }
  }
  return {
    cx, cz, instances: new Float32Array(inst), count: inst.length / INSTANCE_STRIDE,
    trunks: new Float32Array(trunks), rocks: new Float32Array(rocks),
  };
}

/* ---------- Streaming ---------- */

/** One bucket's drawn instances at one LOD: 16 floats (a column-major matrix) per instance. */
export interface InstanceList { matrices: Float32Array; count: number }

export interface ScatterStats {
  chunks: number;
  instances: number;
  triangles: number;
  drawCalls: number;
  rebuilds: number;
  lastRebuildMs: number;
}

/** Column-major T * Rz(tz) * Rx(tx) * Ry(ry) * S. */
function writeMatrix(out: Float32Array, o: number, x: number, y: number, z: number, ry: number, s: number, tx: number, tz: number): void {
  const cy = Math.cos(ry), sy = Math.sin(ry), cx = Math.cos(tx), sx = Math.sin(tx), cz = Math.cos(tz), sz = Math.sin(tz);
  /* Rx * Ry */
  const a00 = cy, a01 = 0, a02 = sy;
  const a10 = sx * sy, a11 = cx, a12 = -sx * cy;
  const a20 = -cx * sy, a21 = sx, a22 = cx * cy;
  /* Rz * (Rx * Ry) */
  const m00 = cz * a00 - sz * a10, m01 = cz * a01 - sz * a11, m02 = cz * a02 - sz * a12;
  const m10 = sz * a00 + cz * a10, m11 = sz * a01 + cz * a11, m12 = sz * a02 + cz * a12;
  out[o] = m00 * s; out[o + 1] = m10 * s; out[o + 2] = a20 * s; out[o + 3] = 0;
  out[o + 4] = m01 * s; out[o + 5] = m11 * s; out[o + 6] = a21 * s; out[o + 7] = 0;
  out[o + 8] = m02 * s; out[o + 9] = m12 * s; out[o + 10] = a22 * s; out[o + 11] = 0;
  out[o + 12] = x; out[o + 13] = y; out[o + 14] = z; out[o + 15] = 1;
}

/** Chunk placement and per-bucket instance lists around a moving camera. Three.js-free. */
export class ScatterStreamer {
  readonly chunks = new Map<number, ChunkScatter>();
  readonly near: InstanceList[];
  readonly far: InstanceList[];
  readonly mask: ScatterMask;
  stats: ScatterStats = { chunks: 0, instances: 0, triangles: 0, drawCalls: 0, rebuilds: 0, lastRebuildMs: 0 };
  private last = { x: Infinity, z: Infinity, yaw: 0 };

  constructor(readonly terrain: RidgeTerrain, readonly buckets: readonly BucketInfo[], readonly seed = WORLD_SEED) {
    this.mask = buildMask(terrain);
    this.near = buckets.map(() => ({ matrices: new Float32Array(16 * 64), count: 0 }));
    this.far = buckets.map(() => ({ matrices: new Float32Array(16 * 64), count: 0 }));
  }

  /** The chunk at chunk coordinates (cx, cz), placed on first use. */
  chunk(cx: number, cz: number): ChunkScatter {
    const key = cz * CHUNKS_PER_SIDE + cx;
    let c = this.chunks.get(key);
    if (!c) {
      c = placeChunk(this.terrain, this.mask, this.buckets, cx, cz, this.seed);
      this.chunks.set(key, c);
    }
    return c;
  }

  /** Places chunks within SCATTER.loadM of (x, z) and drops those beyond it. */
  stream(x: number, z: number): void {
    for (let cz = 0; cz < CHUNKS_PER_SIDE; cz++) for (let cx = 0; cx < CHUNKS_PER_SIDE; cx++) {
      const x0 = -HALF + cx * RIDGE_CHUNK_M, z0 = -HALF + cz * RIDGE_CHUNK_M;
      const d = Math.hypot(Math.max(x0 - x, 0, x - x0 - RIDGE_CHUNK_M), Math.max(z0 - z, 0, z - z0 - RIDGE_CHUNK_M));
      if (d <= SC.loadM) this.chunk(cx, cz);
      else this.chunks.delete(cz * CHUNKS_PER_SIDE + cx);
    }
  }

  /** Rebuilds the instance lists when the camera has moved or turned enough (or when forced).
      yaw: radians, camera looking along (-sin yaw, -cos yaw) as three's rotation.y; halfFov: the
      horizontal half angle in radians. Returns whether the lists changed. */
  update(x: number, z: number, yaw: number, halfFov: number, force = false): boolean {
    const moved = Math.hypot(x - this.last.x, z - this.last.z);
    let turn = Math.abs(yaw - this.last.yaw) % (Math.PI * 2);
    if (turn > Math.PI) turn = Math.PI * 2 - turn;
    if (!force && moved < SC.rebuildM && turn < SC.rebuildTurnDeg * Math.PI / 180) return false;
    const t0 = performance.now();
    this.last = { x, z, yaw };
    this.stream(x, z);
    for (const l of this.near) l.count = 0;
    for (const l of this.far) l.count = 0;
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw);
    const wedge = Math.min(Math.PI, halfFov + SC.viewMarginDeg * Math.PI / 180);
    let tris = 0, count = 0;
    for (const c of this.chunks.values()) {
      const a = c.instances;
      for (let k = 0; k < c.count; k++) {
        const o = k * INSTANCE_STRIDE;
        const b = a[o]!;
        const info = this.buckets[b]!;
        const dx = a[o + 1]! - x, dz = a[o + 3]! - z;
        const d = Math.hypot(dx, dz);
        if (d > info.cullM) continue;
        const r = info.boundRadiusM * a[o + 5]!;
        if (d > SC.alwaysDrawM + r) {
          const cos = (dx * fx + dz * fz) / d;
          const ang = Math.acos(Math.max(-1, Math.min(1, cos)));
          if (ang > wedge + Math.asin(Math.min(1, r / d))) continue;
        }
        const nearLod = d < info.lodM;
        const list = nearLod ? this.near[b]! : this.far[b]!;
        if ((list.count + 1) * 16 > list.matrices.length) {
          const grown = new Float32Array(list.matrices.length * 2);
          grown.set(list.matrices);
          list.matrices = grown;
        }
        writeMatrix(list.matrices, list.count * 16, a[o + 1]!, a[o + 2]!, a[o + 3]!, a[o + 4]!, a[o + 5]!, a[o + 6]!, a[o + 7]!);
        list.count++;
        count++;
        tris += nearLod ? info.nearTris : info.farTris;
      }
    }
    let calls = 0;
    for (let b = 0; b < this.buckets.length; b++) calls += (this.near[b]!.count > 0 ? 1 : 0) + (this.far[b]!.count > 0 ? 1 : 0);
    this.stats = { chunks: this.chunks.size, instances: count, triangles: tris, drawCalls: calls, rebuilds: this.stats.rebuilds + 1, lastRebuildMs: performance.now() - t0 };
    return true;
  }

  /** Collision data of one chunk (placing it if needed): trunks and rock boxes. */
  colliders(cx: number, cz: number): { trunks: Float32Array; rocks: Float32Array } {
    const c = this.chunk(cx, cz);
    return { trunks: c.trunks, rocks: c.rocks };
  }
}

/* ---------- Rendering ---------- */

/** The one material every tree and rock shares: colour by surface kind, crown normals kept on
    both sides of the needle cards, and spot black from the baked ink amount plus birch marks. */
export function vegetationMaterial(): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ roughness: 1, metalness: 0, side: DoubleSide });
  const inkAmount = attribute('ink', 'float') as unknown as Node<'float'>;
  const kind = attribute('kind', 'float') as unknown as Node<'float'>;
  let col = mix(colourUniform(TREES.barkColour), colourUniform(TREES.needleColour), step(0.5, kind));
  col = mix(col, colourUniform(TREES.birchColour), step(1.5, kind));
  col = mix(col, colourUniform(TREES.rockColour), step(2.5, kind));
  m.colorNode = vec4(col, 1);
  /* Needle cards carry the crown's normals: a back face must not flip them. */
  m.normalNode = normalViewGeometry;
  /* Birch bark: black dashes in rows around the trunk (tree space). */
  const p = varying(positionGeometry, 'vBirchP') as unknown as Node<'vec3'>;
  const around = atan(p.z, p.x).div(Math.PI * 2).add(0.5);
  const row = floor(p.y.mul(TREES.birchMarkRows));
  const colN = floor(around.mul(TREES.birchMarkCols).add(row.mul(0.37)));
  const h = fract(sin(row.mul(12.9898).add(colN.mul(78.233))).mul(43758.5453));
  const birch = step(1.5, kind).mul(step(kind, 2.5));
  const marks = step(TREES.birchMarkCut, h).mul(birch);
  spotBlack(m, smoothstep(VEG_INK.spotCut[0], VEG_INK.spotCut[1], max(inkAmount, marks)) as unknown as Node<'float'>);
  return m;
}

/** A three.js geometry from a generated mesh. */
export function vegGeometry(v: VegMesh): BufferGeometry {
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(v.positions, 3));
  g.setAttribute('normal', new BufferAttribute(v.normals, 3));
  const n = v.tone.length / 2;
  const ink = new Float32Array(n), kind = new Float32Array(n);
  for (let k = 0; k < n; k++) { ink[k] = v.tone[k * 2]!; kind[k] = v.tone[k * 2 + 1]!; }
  g.setAttribute('ink', new BufferAttribute(ink, 1));
  g.setAttribute('kind', new BufferAttribute(kind, 1));
  g.setIndex(new BufferAttribute(v.indices, 1));
  g.computeBoundingSphere();
  return g;
}

export interface VegetationKit { trees: TreeVariant[]; rocks: RockVariant[]; genMs: { trees: number; rocks: number } }

/** Grows every tree and rock variant (pure; the same call works in a worker). */
export function generateKit(seed = WORLD_SEED): VegetationKit {
  const t0 = performance.now();
  const trees = generateTrees(seed);
  const t1 = performance.now();
  const rocks = generateRocks(seed);
  return { trees, rocks, genMs: { trees: t1 - t0, rocks: performance.now() - t1 } };
}

/** The Ridge's trees and rocks as instanced meshes, streamed around the camera. */
export class VegetationScatter {
  readonly group = new Group();
  readonly streamer: ScatterStreamer;
  readonly material = vegetationMaterial();
  private readonly geoms: Array<{ near: BufferGeometry; far: BufferGeometry }>;
  private readonly meshes: Array<{ near: InstancedMesh; far: InstancedMesh }> = [];

  constructor(terrain: RidgeTerrain, readonly kit: VegetationKit, opts: { castShadow?: boolean; seed?: number } = {}) {
    const buckets = bucketsOf(kit.trees, kit.rocks);
    this.streamer = new ScatterStreamer(terrain, buckets, opts.seed ?? WORLD_SEED);
    const meshes = [...kit.trees.map((t) => ({ near: t.near, far: t.far })), ...kit.rocks.map((r) => ({ near: r.near, far: r.far }))];
    this.geoms = meshes.map((m) => ({ near: vegGeometry(m.near), far: vegGeometry(m.far) }));
    this.group.name = 'vegetation';
    for (let b = 0; b < buckets.length; b++) {
      const make = (lod: 'near' | 'far'): InstancedMesh => {
        const im = new InstancedMesh(this.geoms[b]![lod], this.material, 64);
        im.instanceMatrix.setUsage(DynamicDrawUsage);
        im.count = 0;
        im.visible = false;
        im.frustumCulled = false; // the streamer culls; three's instance bounds would go stale
        im.castShadow = !!opts.castShadow && lod === 'near';
        im.receiveShadow = true;
        im.userData.noInkHull = true; // big static scenery relies on Sobel edges (§5)
        im.name = `${buckets[b]!.name}-${buckets[b]!.variant}-${lod}`;
        this.group.add(im);
        return im;
      };
      this.meshes.push({ near: make('near'), far: make('far') });
    }
  }

  /** Streams chunks and rebuilds instance lists when the camera has moved or turned enough. */
  update(camera: PerspectiveCamera, force = false): void {
    camera.updateMatrixWorld();
    const e = camera.matrixWorld.elements;
    /* Camera forward is -z of its world matrix; yaw so that forward = (-sin yaw, -cos yaw). */
    const yaw = Math.atan2(e[8]!, e[10]!);
    const halfV = (camera.fov * Math.PI) / 360;
    const halfH = Math.atan(Math.tan(halfV) * camera.aspect);
    if (!this.streamer.update(camera.position.x, camera.position.z, yaw, halfH, force)) return;
    for (let b = 0; b < this.meshes.length; b++) {
      this.upload(b, 'near', this.streamer.near[b]!);
      this.upload(b, 'far', this.streamer.far[b]!);
    }
  }

  private upload(b: number, lod: 'near' | 'far', list: InstanceList): void {
    const slot = this.meshes[b]!;
    let im = slot[lod];
    if (list.count > im.instanceMatrix.count) {
      /* Grow: a new instanced mesh with room to spare. */
      const grown = new InstancedMesh(im.geometry, this.material, Math.ceil(list.count * 1.5));
      grown.instanceMatrix.setUsage(DynamicDrawUsage);
      grown.frustumCulled = false;
      grown.castShadow = im.castShadow;
      grown.receiveShadow = true;
      grown.userData.noInkHull = true;
      grown.name = im.name;
      this.group.remove(im);
      im.dispose();
      this.group.add(grown);
      slot[lod] = grown;
      im = grown;
    }
    const arr = im.instanceMatrix.array as Float32Array;
    arr.set(list.matrices.subarray(0, list.count * 16));
    im.count = list.count;
    im.visible = list.count > 0;
    im.instanceMatrix.clearUpdateRanges();
    im.instanceMatrix.addUpdateRange(0, list.count * 16);
    im.instanceMatrix.needsUpdate = true;
  }

  /** Instances, triangles and draw calls currently drawn by the vegetation. */
  get stats(): ScatterStats { return this.streamer.stats; }

  /** Collision data of one 256 m chunk: trunks (TRUNK_STRIDE floats each) and rock boxes (ROCK_STRIDE). */
  colliders(cx: number, cz: number): { trunks: Float32Array; rocks: Float32Array } { return this.streamer.colliders(cx, cz); }

  dispose(): void {
    for (const s of this.meshes) { s.near.dispose(); s.far.dispose(); }
    for (const g of this.geoms) { g.near.dispose(); g.far.dispose(); }
    this.material.dispose();
  }
}
