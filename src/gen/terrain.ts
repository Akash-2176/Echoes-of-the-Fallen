/* Ridge terrain (§12 "Terrain: fractal noise plus hydraulic erosion, 1 m grid near the player,
   coarser rings"). Pure functions of the world seed, so the main thread, the generation worker
   and the tests build the same mountain (Appendix non-negotiable 4).

   Steps:
     1. Macro shape: the climb from the southern valley to the grounds' saddle and the northern
        crest, four tower summits and the Lake Hollow basin (layout in tuning.ts).
     2. Fractal relief (ridged + smooth fBm, domain-warped) at the 2 m generation grid, damped
        near the road and the grounds so they stay walkable.
     3. Hydraulic erosion: a droplet model that carves gullies and fills hollows.
     4. Upsampled to the 1 m grid with bicubic interpolation plus 1 m detail.
     5. The kit's footprints are cut in: the graded road, building pads, the grounds.
   The 1 m field is what the renderer, physics and placement all read. */

import { RIDGE_CHUNK_M, RIDGE_LAYOUT as L, RIDGE_MAP_M, RIDGE_ROAD_MAX_GRADE, TERRAIN as T, WORLD_SEED } from '../core/tuning';
import { stream } from '../core/rng';
import { valueNoise2 } from './sdf';

export const VERSION = 1;

export interface Heightfield {
  /** Samples per side (cells + 1). */
  n: number;
  cellM: number;
  /** World x and z of sample (0, 0). */
  origin: number;
  heights: Float32Array;
}

export interface RidgeTerrain extends Heightfield {
  /** Per 1 m sample, RGBA8: r road, g sediment, b pad (gravel yard), a lake bed. */
  surface: Uint8Array;
  /** The graded road: centreline points at 1 m spacing, with their heights. */
  road: Float32Array; // x, z, y triples
  /** Heights of the flattened pads, by name. */
  pads: Record<string, number>;
  report: { genMs: number; erodeMs: number; droplets: number; minM: number; maxM: number };
}

export const HALF = RIDGE_MAP_M / 2;
export const CHUNKS_PER_SIDE = RIDGE_MAP_M / RIDGE_CHUNK_M;

/* ---------- Shared helpers ---------- */

const smooth = (e0: number, e1: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
};

/** Bilinear height at world (x, z); clamped at the map edge. */
export function heightAt(f: Heightfield, x: number, z: number): number {
  const gx = Math.min(f.n - 1.0001, Math.max(0, (x - f.origin) / f.cellM));
  const gz = Math.min(f.n - 1.0001, Math.max(0, (z - f.origin) / f.cellM));
  const ix = Math.floor(gx), iz = Math.floor(gz);
  const fx = gx - ix, fz = gz - iz;
  const i = iz * f.n + ix;
  const h = f.heights;
  const a = h[i] ?? 0, b = h[i + 1] ?? 0, c = h[i + f.n] ?? 0, d = h[i + f.n + 1] ?? 0;
  return a + (b - a) * fx + (c - a) * fz + (a - b - c + d) * fx * fz;
}

/** Unit normal at world (x, z) by central differences over `stepM`. */
export function normalAt(f: Heightfield, x: number, z: number, stepM = f.cellM): [number, number, number] {
  const dx = (heightAt(f, x + stepM, z) - heightAt(f, x - stepM, z)) / (2 * stepM);
  const dz = (heightAt(f, x, z + stepM) - heightAt(f, x, z - stepM)) / (2 * stepM);
  const len = Math.hypot(dx, 1, dz);
  return [-dx / len, 1 / len, -dz / len];
}

/** Catmull-Rom road centreline at ~1 m spacing, as x, z pairs. */
export function roadCentreline(stepM = 1): Float32Array {
  const p = L.road;
  const out: number[] = [];
  for (let s = 0; s < p.length - 1; s++) {
    const p0 = p[Math.max(0, s - 1)]!, p1 = p[s]!, p2 = p[s + 1]!, p3 = p[Math.min(p.length - 1, s + 2)]!;
    const segLen = Math.hypot(p2[0] - p1[0], p2[1] - p1[1]);
    const steps = Math.max(2, Math.ceil(segLen / stepM));
    for (let i = 0; i < steps; i++) {
      const t = i / steps, t2 = t * t, t3 = t2 * t;
      const cr = (a: number, b: number, c: number, d: number): number =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push(cr(p0[0], p1[0], p2[0], p3[0]), cr(p0[1], p1[1], p2[1], p3[1]));
    }
  }
  const last = p[p.length - 1]!;
  out.push(last[0], last[1]);
  return new Float32Array(out);
}

/** Distance from (x, z) to an axis-aligned rectangle (0 inside). */
function rectDistance(x: number, z: number, minX: number, maxX: number, minZ: number, maxZ: number): number {
  const dx = Math.max(minX - x, 0, x - maxX);
  const dz = Math.max(minZ - z, 0, z - maxZ);
  return Math.hypot(dx, dz);
}

/** Building footprints that get flattened pads: centre, half extents and rotation. */
export function padFootprints(): Array<{ name: string; x: number; z: number; hx: number; hz: number; rotY: number }> {
  return [
    { name: 'diner', x: L.diner.x, z: L.diner.z, hx: 19, hz: 15, rotY: L.diner.rotY },
    { name: 'gasStation', x: L.gasStation.x, z: L.gasStation.z, hx: 24, hz: 18, rotY: L.gasStation.rotY },
    { name: 'lakeHouse', x: L.lakeHouse.x, z: L.lakeHouse.z, hx: 12, hz: 10, rotY: L.lakeHouse.rotY },
    ...L.towers.map(([x, z], i) => ({ name: `tower${i + 1}`, x, z, hx: 9, hz: 9, rotY: 0 })),
  ];
}

/* ---------- 1, 2: macro shape and relief ---------- */

function macro(x: number, z: number): { base: number; damp: number } {
  /* South to north: valley floor, the climb, the saddle, the crest. */
  const tSouth = smooth(HALF, L.gate[1], z); // 0 at the south edge, 1 at the gate
  const tNorth = smooth(L.gate[1] - 120, -HALF, z); // 0 below the grounds, 1 at the north edge
  let base = L.southElevM + (L.groundsElevM - L.southElevM) * tSouth + (L.crestElevM - L.groundsElevM) * tNorth;
  /* Valley sides rise east and west of the road corridor. */
  base += 55 * smooth(250, HALF, Math.abs(x)) * (1 - 0.5 * tNorth);
  /* Tower summits. */
  for (const [tx, tz] of L.towers) {
    const d2 = ((x - tx) ** 2 + (z - tz) ** 2) / (L.towerHillRadiusM ** 2);
    base += L.towerHillM * Math.exp(-d2 * 1.6);
  }
  /* Lake Hollow: a basin whose floor sits below the water. */
  const dl = Math.hypot(x - L.lake.x, z - L.lake.z) / L.lake.radiusM;
  const basin = 1 - smooth(0.7, 2.6, dl);
  const shore = L.lake.levelM - 9 * (1 - smooth(0, 1, dl)) + 16 * smooth(1, 2.6, dl);
  base = base * (1 - basin) + shore * basin;
  /* Relief is damped near the grounds and the lake so the kit sits on walkable ground. */
  const grounds = rectDistance(x, z, L.groundsPad.minX, L.groundsPad.maxX, L.groundsPad.minZ, L.groundsPad.maxZ);
  const damp = Math.min(smooth(0, 140, grounds), 1 - 0.75 * basin);
  return { base, damp };
}

function fbm(x: number, z: number, seed: number): number {
  let amp = 1, freq = 1 / T.baseScaleM, sum = 0, norm = 0;
  let ridgeSum = 0;
  for (let o = 0; o < T.octaves; o++) {
    const n = valueNoise2(x * freq, z * freq, seed + o * 101);
    sum += n * amp;
    const r = 1 - Math.abs(n);
    ridgeSum += (r * r * 2 - 1) * amp;
    norm += amp;
    amp *= T.gain;
    freq *= T.lacunarity;
  }
  return ((1 - T.ridgedMix) * sum + T.ridgedMix * ridgeSum) / norm;
}

function reliefGrid(n: number, cell: number, origin: number, seed: number): Float32Array {
  const h = new Float32Array(n * n);
  for (let j = 0; j < n; j++) {
    const z = origin + j * cell;
    for (let i = 0; i < n; i++) {
      const x = origin + i * cell;
      const wx = x + T.warpM * valueNoise2(x / 400, z / 400, seed + 7);
      const wz = z + T.warpM * valueNoise2(x / 400 + 31.7, z / 400 - 11.3, seed + 8);
      const m = macro(x, z);
      h[j * n + i] = m.base + T.baseAmpM * fbm(wx, wz, seed) * m.damp;
    }
  }
  return h;
}

/* ---------- 3: hydraulic erosion (droplets) ---------- */

export function erode(h: Float32Array, n: number, droplets: number, seed: number): void {
  const E = T.erosion;
  const rng = stream(`terrain-erosion-${seed}`);
  /* Brush: weights of cells within the radius. */
  const r = E.radius;
  const brushDx: number[] = [], brushDz: number[] = [], brushW: number[] = [];
  let wsum = 0;
  for (let dz = -r; dz <= r; dz++) for (let dx = -r; dx <= r; dx++) {
    const d = Math.hypot(dx, dz);
    if (d > r) continue;
    const w = 1 - d / r;
    brushDx.push(dx); brushDz.push(dz); brushW.push(w); wsum += w;
  }
  for (let k = 0; k < brushW.length; k++) brushW[k]! /= wsum;

  const gradient = (px: number, pz: number): [number, number, number] => {
    const ix = Math.floor(px), iz = Math.floor(pz);
    const u = px - ix, v = pz - iz;
    const i = iz * n + ix;
    const a = h[i]!, b = h[i + 1]!, c = h[i + n]!, d = h[i + n + 1]!;
    const gx = (b - a) * (1 - v) + (d - c) * v;
    const gz = (c - a) * (1 - u) + (d - b) * u;
    const height = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v;
    return [gx, gz, height];
  };

  for (let k = 0; k < droplets; k++) {
    let px = rng.range(1, n - 2), pz = rng.range(1, n - 2);
    let dirX = 0, dirZ = 0, speed = 1, water = 1, sediment = 0;
    for (let step = 0; step < E.maxSteps; step++) {
      const ix = Math.floor(px), iz = Math.floor(pz);
      const u = px - ix, v = pz - iz;
      const [gx, gz, hOld] = gradient(px, pz);
      dirX = dirX * E.inertia - gx * (1 - E.inertia);
      dirZ = dirZ * E.inertia - gz * (1 - E.inertia);
      const len = Math.hypot(dirX, dirZ);
      if (len < 1e-9) break;
      dirX /= len; dirZ /= len;
      px += dirX; pz += dirZ;
      if (px < 1 || pz < 1 || px >= n - 2 || pz >= n - 2) break;
      const hNew = gradient(px, pz)[2];
      const dh = hNew - hOld;
      const cap = Math.max(-dh * speed * water * E.capacity, E.minCapacity);
      const i = iz * n + ix;
      if (sediment > cap || dh > 0) {
        /* Deposit on the four corners of the old cell. */
        const amt = dh > 0 ? Math.min(dh, sediment) : (sediment - cap) * E.deposition;
        sediment -= amt;
        h[i] = h[i]! + amt * (1 - u) * (1 - v);
        h[i + 1] = h[i + 1]! + amt * u * (1 - v);
        h[i + n] = h[i + n]! + amt * (1 - u) * v;
        h[i + n + 1] = h[i + n + 1]! + amt * u * v;
      } else {
        const amt = Math.min((cap - sediment) * E.erosion, -dh);
        for (let b = 0; b < brushW.length; b++) {
          const cx = ix + brushDx[b]!, cz = iz + brushDz[b]!;
          if (cx < 0 || cz < 0 || cx >= n || cz >= n) continue;
          const j = cz * n + cx;
          const take = Math.min(h[j]! - (hOld - 2), amt * brushW[b]!);
          if (take <= 0) continue;
          h[j] = h[j]! - take;
          sediment += take;
        }
      }
      speed = Math.sqrt(Math.max(0, speed * speed + dh * E.gravity * -1));
      water *= 1 - E.evaporation;
    }
  }
}

/* ---------- 4: bicubic upsample ---------- */

function cubic(p0: number, p1: number, p2: number, p3: number, t: number): number {
  return p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)));
}

function upsample(src: Float32Array, sn: number, factor: number): Float32Array {
  const dn = (sn - 1) * factor + 1;
  const out = new Float32Array(dn * dn);
  const at = (i: number, j: number): number => src[Math.min(sn - 1, Math.max(0, j)) * sn + Math.min(sn - 1, Math.max(0, i))]!;
  const row = new Float32Array(4);
  for (let j = 0; j < dn; j++) {
    const gz = j / factor, jz = Math.floor(gz), tz = gz - jz;
    for (let i = 0; i < dn; i++) {
      const gx = i / factor, ix = Math.floor(gx), tx = gx - ix;
      for (let k = 0; k < 4; k++) row[k] = cubic(at(ix - 1, jz - 1 + k), at(ix, jz - 1 + k), at(ix + 1, jz - 1 + k), at(ix + 2, jz - 1 + k), tx);
      out[j * dn + i] = cubic(row[0]!, row[1]!, row[2]!, row[3]!, tz);
    }
  }
  return out;
}

/* ---------- 5: the kit's footprints ---------- */

function gradeRoad(f: Heightfield, surface: Uint8Array): Float32Array {
  const line = roadCentreline(1);
  const count = line.length / 2;
  /* Profile: terrain height along the line, smoothed so the grade stays drivable. */
  const raw = new Float32Array(count);
  for (let k = 0; k < count; k++) raw[k] = heightAt(f, line[k * 2]!, line[k * 2 + 1]!);
  const win = 90;
  const prof = new Float32Array(count);
  for (let k = 0; k < count; k++) {
    let s = 0, c = 0;
    for (let d = -win; d <= win; d++) {
      const q = Math.min(count - 1, Math.max(0, k + d));
      s += raw[q]!; c++;
    }
    prof[k] = s / c;
  }
  /* Half of the profile is a steady ramp from the valley to the saddle; then the grade is
     capped by clamping each step against its neighbours, both ways, with the gate end pinned
     to the grounds' level. */
  const ramp0 = prof[0]!;
  for (let k = 0; k < count; k++) prof[k] = 0.5 * prof[k]! + 0.5 * (ramp0 + (L.groundsElevM - ramp0) * (k / (count - 1)));
  prof[count - 1] = L.groundsElevM;
  const step = (k: number): number => Math.hypot(line[k * 2]! - line[(k - 1) * 2]!, line[k * 2 + 1]! - line[(k - 1) * 2 + 1]!);
  for (let pass = 0; pass < 4; pass++) {
    for (let k = count - 2; k >= 0; k--) {
      const g = RIDGE_ROAD_MAX_GRADE * step(k + 1);
      prof[k] = Math.min(prof[k + 1]! + g, Math.max(prof[k + 1]! - g, prof[k]!));
    }
    for (let k = 1; k < count - 1; k++) {
      const g = RIDGE_ROAD_MAX_GRADE * step(k);
      prof[k] = Math.min(prof[k - 1]! + g, Math.max(prof[k - 1]! - g, prof[k]!));
    }
  }
  /* The ramp ends at the grounds' saddle level, and the grounds are levelled to it, so the road
     meets the gate on the level. */
  /* Nearest-centreline field around the road. */
  const n = f.n;
  const reach = L.roadWidthM / 2 + L.roadShoulderM;
  const bestD = new Float32Array(n * n).fill(Infinity);
  const bestH = new Float32Array(n * n);
  for (let k = 0; k < count; k++) {
    const x = line[k * 2]!, z = line[k * 2 + 1]!;
    const ci = Math.round((x - f.origin) / f.cellM), cj = Math.round((z - f.origin) / f.cellM);
    const rr = Math.ceil(reach / f.cellM);
    for (let dj = -rr; dj <= rr; dj++) for (let di = -rr; di <= rr; di++) {
      const i = ci + di, j = cj + dj;
      if (i < 0 || j < 0 || i >= n || j >= n) continue;
      const d = Math.hypot(f.origin + i * f.cellM - x, f.origin + j * f.cellM - z);
      const idx = j * n + i;
      if (d < bestD[idx]!) { bestD[idx] = d; bestH[idx] = prof[k]!; }
    }
  }
  const half = L.roadWidthM / 2;
  for (let idx = 0; idx < n * n; idx++) {
    const d = bestD[idx]!;
    if (d === Infinity) continue;
    const w = 1 - smooth(half, reach, d);
    const cut = d < half ? L.roadCutDepthM * (1 - smooth(half - 1, half, d)) : 0;
    f.heights[idx] = f.heights[idx]! * (1 - w) + (bestH[idx]! - cut) * w;
    surface[idx * 4] = Math.round(255 * (1 - smooth(half - 0.6, half + 0.8, d)));
  }
  const out = new Float32Array(count * 3);
  for (let k = 0; k < count; k++) {
    out[k * 3] = line[k * 2]!;
    out[k * 3 + 1] = line[k * 2 + 1]!;
    out[k * 3 + 2] = prof[k]!;
  }
  return out;
}

function flattenPads(f: Heightfield, surface: Uint8Array): Record<string, number> {
  const pads: Record<string, number> = {};
  const n = f.n;
  const blend = T.padBlendM;
  /* The grounds: a saddle levelled to one height. */
  const G = L.groundsPad;
  pads['grounds'] = L.groundsElevM;
  const flatten = (minX: number, maxX: number, minZ: number, maxZ: number, rot: number, cx: number, cz: number, height: number): void => {
    const r = Math.hypot(maxX - minX, maxZ - minZ) / 2 + blend;
    const i0 = Math.max(0, Math.floor((cx - r - f.origin) / f.cellM)), i1 = Math.min(n - 1, Math.ceil((cx + r - f.origin) / f.cellM));
    const j0 = Math.max(0, Math.floor((cz - r - f.origin) / f.cellM)), j1 = Math.min(n - 1, Math.ceil((cz + r - f.origin) / f.cellM));
    const c = Math.cos(rot), s = Math.sin(rot);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
      const wx = f.origin + i * f.cellM - cx, wz = f.origin + j * f.cellM - cz;
      /* Into the footprint's frame (rotation about y). */
      const lx = c * wx - s * wz, lz = s * wx + c * wz;
      const d = rectDistance(lx, lz, minX - cx, maxX - cx, minZ - cz, maxZ - cz);
      const w = 1 - smooth(0, blend, d);
      if (w <= 0) continue;
      const idx = j * n + i;
      f.heights[idx] = f.heights[idx]! * (1 - w) + height * w;
      surface[idx * 4 + 2] = Math.max(surface[idx * 4 + 2]!, Math.round(255 * (1 - smooth(0, 2, d))));
    }
  };
  flatten(G.minX, G.maxX, G.minZ, G.maxZ, 0, (G.minX + G.maxX) / 2, (G.minZ + G.maxZ) / 2, L.groundsElevM);
  for (const p of padFootprints()) {
    const h = heightAt(f, p.x, p.z);
    pads[p.name] = h;
    flatten(p.x - p.hx, p.x + p.hx, p.z - p.hz, p.z + p.hz, p.rotY, p.x, p.z, h);
  }
  return pads;
}

/* ---------- The whole Ridge ---------- */

export function generateRidge(seed = WORLD_SEED, opts: { droplets?: number } = {}): RidgeTerrain {
  const t0 = performance.now();
  const gn = RIDGE_MAP_M / T.genCellM + 1;
  const coarse = reliefGrid(gn, T.genCellM, -HALF, seed);
  const t1 = performance.now();
  const droplets = opts.droplets ?? T.erosion.droplets;
  const before = coarse.slice();
  erode(coarse, gn, droplets, seed);
  const t2 = performance.now();
  const factor = T.genCellM / T.renderCellM;
  const heights = upsample(coarse, gn, factor);
  const n = (gn - 1) * factor + 1;
  const f: Heightfield = { n, cellM: T.renderCellM, origin: -HALF, heights };
  const surface = new Uint8Array(n * n * 4);
  /* Sediment: where erosion raised the ground (on the coarse grid, before it was eroded). */
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const ci = Math.min(gn - 1, Math.round(i / factor)), cj = Math.min(gn - 1, Math.round(j / factor));
    const dep = coarse[cj * gn + ci]! - before[cj * gn + ci]!;
    surface[(j * n + i) * 4 + 1] = Math.round(255 * smooth(0, 1.5, dep));
    const x = -HALF + i * T.renderCellM, z = -HALF + j * T.renderCellM;
    heights[j * n + i] = heights[j * n + i]! + T.detailAmpM * (valueNoise2(x / T.detailScaleM, z / T.detailScaleM, seed + 99) + 0.5 * valueNoise2(x / (T.detailScaleM * 0.37), z / (T.detailScaleM * 0.37), seed + 98));
  }
  /* Road first, so pads beside it take the road's height; then the road again over the pads'
     blend, so a pad never puts a step in the road. */
  gradeRoad(f, surface);
  const pads = flattenPads(f, surface);
  const road = gradeRoad(f, surface);
  /* The lake bed. */
  let minM = Infinity, maxM = -Infinity;
  for (let idx = 0; idx < n * n; idx++) {
    const h = heights[idx]!;
    if (h < L.lake.levelM) surface[idx * 4 + 3] = Math.round(255 * smooth(0, 3, L.lake.levelM - h));
    if (h < minM) minM = h;
    if (h > maxM) maxM = h;
  }
  return {
    ...f, surface, road, pads,
    report: { genMs: t1 - t0, erodeMs: t2 - t1, droplets, minM, maxM },
  };
}

/** Heights of one 256 m chunk (RIDGE_CHUNK_M / cellM + 1 samples per side), row-major in z. */
export function chunkHeights(f: Heightfield, cx: number, cz: number): Float32Array {
  const per = RIDGE_CHUNK_M / f.cellM;
  const side = per + 1;
  const out = new Float32Array(side * side);
  for (let j = 0; j < side; j++) {
    const src = (cz * per + j) * f.n + cx * per;
    out.set(f.heights.subarray(src, src + side), j * side);
  }
  return out;
}

/** Chunk coordinates (0..CHUNKS_PER_SIDE-1) holding world (x, z). */
export function chunkOf(x: number, z: number): [number, number] {
  const c = (v: number): number => Math.min(CHUNKS_PER_SIDE - 1, Math.max(0, Math.floor((v + HALF) / RIDGE_CHUNK_M)));
  return [c(x), c(z)];
}

/* ---------- Serialisation (worker transfer and the OPFS cache) ---------- */

const TERRAIN_MAGIC = 0x52444752; // 'RGDR'

export function packTerrain(t: RidgeTerrain): ArrayBuffer {
  const meta = new TextEncoder().encode(JSON.stringify({ pads: t.pads, report: t.report, cellM: t.cellM, origin: t.origin }));
  const nn = t.n * t.n;
  const head = 16;
  const metaPad = Math.ceil(meta.length / 4) * 4;
  const bytes = head + metaPad + nn * 4 + nn * 4 + t.road.length * 4;
  const buf = new ArrayBuffer(bytes);
  new Uint32Array(buf, 0, 4).set([TERRAIN_MAGIC, t.n, meta.length, t.road.length]);
  let o = head;
  new Uint8Array(buf, o, meta.length).set(meta); o += metaPad;
  new Float32Array(buf, o, nn).set(t.heights); o += nn * 4;
  new Uint8Array(buf, o, nn * 4).set(t.surface); o += nn * 4;
  new Float32Array(buf, o, t.road.length).set(t.road);
  return buf;
}

export function unpackTerrain(buf: ArrayBuffer): RidgeTerrain {
  const [magic, n, metaLen, roadLen] = new Uint32Array(buf, 0, 4) as unknown as [number, number, number, number];
  if (magic !== TERRAIN_MAGIC) throw new Error('unpackTerrain: not a terrain entry');
  const nn = n * n;
  let o = 16;
  const meta = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, o, metaLen))) as Pick<RidgeTerrain, 'pads' | 'report' | 'cellM' | 'origin'>;
  o += Math.ceil(metaLen / 4) * 4;
  const heights = new Float32Array(buf, o, nn); o += nn * 4;
  const surface = new Uint8Array(buf, o, nn * 4); o += nn * 4;
  const road = new Float32Array(buf, o, roadLen);
  return { n, cellM: meta.cellM, origin: meta.origin, heights, surface, road, pads: meta.pads, report: meta.report };
}
