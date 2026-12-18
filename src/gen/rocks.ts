/* Rocks (§12 "Noise-displaced SDF blobs → meshed rocks in 3 size classes", used on the Ridge and
   the lake shore; §6 "rock clusters").

   Each rock is a signed distance field: a smooth union of rounded boxes and ellipsoids, cut by a
   few large boxes so it has flat, fractured faces, then displaced by cellular noise. It is meshed
   with the shared mesher's marching cubes and weld at the finest grid (up to the class's grid)
   whose mesh fits the class's triangle budget, then shaded with normals from the field gradient
   and baked occlusion; deep crevices are marked as spot black for the ink. The far LOD is the
   same field meshed on a coarser grid. (Meshing to budget by grid choice instead of quadric
   simplification keeps all nine rocks well under 100 ms.)

   Pure: typed arrays out, no three.js, so it runs in a worker. Deterministic per class, variant
   and seed. */

import { stream } from '../core/rng';
import { ROCKS, WORLD_SEED } from '../core/tuning';
import { at, cellular, ellipsoid, roundBox, subtract, union, quatFromEuler, type Quat, type Sdf, type Vec3 } from './sdf';
import { fieldCpu, shade, trianglesCpu, weld, type Grid, type IndexedMesh } from './mesher';
import { KIND_ROCK, triangleCount, type VegMesh } from './trees';

export const VERSION = 1;

export type RockClass = keyof typeof ROCKS.classes;
export const ROCK_CLASSES: readonly RockClass[] = ['small', 'medium', 'large'];

export interface RockVariant {
  cls: RockClass;
  variant: number;
  near: VegMesh;
  far: VegMesh;
  /** Half extents of the mesh's axis-aligned box, and its centre (rock space). */
  half: [number, number, number];
  centre: [number, number, number];
  boundRadiusM: number;
  stats: { nearTris: number; farTris: number; ms: number };
}

/** Rotation taking +y to the unit direction d. */
function quatFromUp(dx: number, dy: number, dz: number): Quat {
  const ax = dz, az = -dx; // (0,1,0) x d
  const s = Math.hypot(ax, az);
  if (s < 1e-6) return dy > 0 ? [0, 0, 0, 1] : [1, 0, 0, 0];
  const ang = Math.atan2(s, dy);
  const h = Math.sin(ang / 2) / s;
  return [ax * h, 0, az * h, Math.cos(ang / 2)];
}

/** The field for one rock, and the grid that holds it. */
export function rockSdf(cls: RockClass, variant: number, seed = WORLD_SEED): { sdf: Sdf; grid: (cells: number) => Grid; size: number } {
  const C = ROCKS.classes[cls];
  const rng = stream(`rocks:${cls}:${variant}`, seed);
  const S = rng.range(C.sizeM[0], C.sizeM[1]);
  const blobs: Sdf[] = [];
  for (let b = 0; b < C.blobs; b++) {
    const off: Vec3 = b === 0 ? [0, 0, 0] : [rng.range(-0.18, 0.18) * S, rng.range(-0.08, 0.1) * S, rng.range(-0.18, 0.18) * S];
    const rot = quatFromEuler(rng.range(-0.25, 0.25), rng.range(0, Math.PI), rng.range(-0.25, 0.25));
    const dims: Vec3 = [rng.range(0.6, 0.95) * S, rng.range(0.38, 0.62) * S, rng.range(0.5, 0.85) * S];
    const shape = b % 2 === 0
      ? roundBox(dims, Math.min(dims[0], dims[1], dims[2]) * 0.22)
      : ellipsoid([dims[0] * 0.5, dims[1] * 0.5, dims[2] * 0.5]);
    blobs.push(at(off, shape, rot));
  }
  let sdf: Sdf = union(0.18 * S, ...blobs);
  /* Fractured faces: big boxes whose faces slice the blob at random planes (mostly from above
     and the sides, where a rock breaks and weathers), plus a flat bed. */
  const cut = (dx: number, dy: number, dz: number, offset: number): void => {
    const l = Math.hypot(dx, dy, dz) || 1;
    dx /= l; dy /= l; dz /= l;
    const box = roundBox([2 * S, 2 * S, 2 * S], 0.02 * S);
    sdf = subtract(0.04 * S, sdf, at([dx * (offset + S), dy * (offset + S), dz * (offset + S)], box, quatFromUp(dx, dy, dz)));
  };
  for (let c = 0; c < C.cuts; c++) {
    const a = rng.range(0, Math.PI * 2);
    const up = rng.range(0.15, 0.9);
    cut(Math.cos(a), up, Math.sin(a), rng.range(0.2, 0.34) * S);
  }
  cut(0, -1, 0, 0.24 * S);
  sdf = cellular(C.cellAmp * S, C.cellFreq / S, rng.int(1, 1 << 20), sdf);
  /* The box holds the whole rock: blobs reach 0.48 S plus their offset and the union's bulge
     sideways, 0.41 S up; the bed is cut at -0.24 S. */
  const e = 0.72 * S;
  const grid = (cells: number): Grid => ({ min: [-e, -0.3 * S, -e], max: [e, 0.56 * S, e], n: [cells, Math.max(2, Math.round(cells * 0.6)), cells] });
  return { sdf, grid, size: S };
}

function toVeg(m: IndexedMesh, values: Float32Array, g: Grid, size: number): VegMesh {
  const s = shade(m, values, g, ROCKS.aoDistances.map((d) => d * size));
  const nv = s.positions.length / 3;
  const tone = new Float32Array(nv * 2);
  const cut = ROCKS.crevicesInk;
  for (let v = 0; v < nv; v++) {
    const t = Math.min(1, Math.max(0, (cut - s.ao[v]!) / (cut * 0.5)));
    tone[v * 2] = t * t * (3 - 2 * t);
    tone[v * 2 + 1] = KIND_ROCK;
  }
  return { positions: s.positions, normals: s.normals, tone, indices: s.indices };
}

/** Marching cubes on the finest grid (at most maxCells across) whose mesh fits the budget. */
function meshToBudget(sdf: Sdf, grid: (cells: number) => Grid, maxCells: number, budget: number, size: number): VegMesh {
  const at = (cells: number): { m: IndexedMesh; values: Float32Array; g: Grid } => {
    const g = grid(cells);
    const values = fieldCpu(sdf, g);
    return { m: weld(values, g, trianglesCpu(values, g)), values, g };
  };
  let lo = 3, hi = maxCells;
  let best = at(lo);
  while (lo < hi) {
    const mid = Math.ceil((lo + hi) / 2);
    const r = at(mid);
    if (r.m.indices.length / 3 <= budget) { lo = mid; best = r; } else hi = mid - 1;
  }
  return toVeg(best.m, best.values, best.g, size);
}

export function buildRock(cls: RockClass, variant: number, seed = WORLD_SEED): RockVariant {
  const t0 = performance.now();
  const C = ROCKS.classes[cls];
  const { sdf, grid, size } = rockSdf(cls, variant, seed);
  const near = meshToBudget(sdf, grid, C.grid, C.nearTris, size);
  const far = meshToBudget(sdf, grid, C.grid, C.farTris, size);
  const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (let k = 0; k < near.positions.length; k++) {
    const a = k % 3;
    lo[a] = Math.min(lo[a]!, near.positions[k]!);
    hi[a] = Math.max(hi[a]!, near.positions[k]!);
  }
  const half: [number, number, number] = [(hi[0]! - lo[0]!) / 2, (hi[1]! - lo[1]!) / 2, (hi[2]! - lo[2]!) / 2];
  const centre: [number, number, number] = [(hi[0]! + lo[0]!) / 2, (hi[1]! + lo[1]!) / 2, (hi[2]! + lo[2]!) / 2];
  let bound = 0;
  for (let k = 0; k < near.positions.length; k += 3) bound = Math.max(bound, Math.hypot(near.positions[k]!, near.positions[k + 1]!, near.positions[k + 2]!));
  return {
    cls, variant, near, far, half, centre, boundRadiusM: bound,
    stats: { nearTris: triangleCount(near), farTris: triangleCount(far), ms: performance.now() - t0 },
  };
}

/** Every rock variant, in bucket order: class-major, then variant. */
export function generateRocks(seed = WORLD_SEED): RockVariant[] {
  const out: RockVariant[] = [];
  for (const c of ROCK_CLASSES) for (let v = 0; v < ROCKS.variants; v++) out.push(buildRock(c, v, seed));
  return out;
}
