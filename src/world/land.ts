import { PLACE } from '../config';
import { clamp, lerp, smooth } from '../rng';

/** Road centre line: x for a given z. Straight at the car park, winding below it. */
export function roadX(z: number): number {
  const t = Math.max(0, z - 34);
  return 21 * Math.sin(t / 41) * smooth(0, 60, t) + 6 * Math.sin(t / 19 + 1) * smooth(0, 60, t);
}
/** Direction of the road at z, as the angle a car needs when driving north. */
export const roadHeading = (z: number): number => Math.atan2(roadX(z + 1) - roadX(z - 1), 2);

function hash(x: number, z: number): number {
  const s = Math.sin(x * 127.1 + z * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function noise(x: number, z: number): number {
  const ix = Math.floor(x),
    iz = Math.floor(z),
    fx = x - ix,
    fz = z - iz,
    u = fx * fx * (3 - 2 * fx),
    v = fz * fz * (3 - 2 * fz);
  return lerp(lerp(hash(ix, iz), hash(ix + 1, iz), u), lerp(hash(ix, iz + 1), hash(ix + 1, iz + 1), u), v);
}
export const fbm = (x: number, z: number): number =>
  noise(x, z) * 0.55 + noise(x * 2.1 + 7, z * 2.1 - 3) * 0.3 + noise(x * 4.3 - 5, z * 4.3 + 9) * 0.15;

/** Building footprints: the snow is pressed down below their floors. [x, z, half width, half depth] */
export const PADS: readonly (readonly [number, number, number, number])[] = [
  [PLACE.hut[0], PLACE.hut[1], 2.55, 2.05],
  [PLACE.shed[0], PLACE.shed[1], 2.55, 2.05],
  [PLACE.lift[0], PLACE.lift[1], 4.05, 3.05],
];
/** The station fence: |x| = 34 and z = -84; the front fence with the gate runs along z = 0. */
export const YARD = { x: 34, north: -84, front: 46 } as const;
/** How far a point is outside the station grounds, in metres (0 inside). */
export function outside(x: number, z: number): number {
  const dx = Math.max(0, Math.abs(x) - YARD.x),
    dz = Math.max(0, YARD.north - z, z - 26);
  return Math.hypot(dx, dz);
}
/** Untouched powder far from any path: 0 free to walk, 1 up to the waist. Nobody gets through that on foot. */
export function wade(x: number, z: number): number {
  const d = z < 30 ? Math.max(Math.abs(x) - 37, YARD.north - 3 - z) : Math.max(Math.abs(x - roadX(z)) - 9, z - 66);
  return smooth(0, 6, d);
}
/** The frozen canal: a cut with sheer walls that runs out of the mountain, under the fence at both ends, and on to the valley. Nobody climbs out of it. */
export const canalMid = (x: number): number =>
  PLACE.stream + 0.8 * Math.sin(x / 11) * smooth(4, 14, Math.abs(x - PLACE.bridge[0])) * smooth(34, 26, Math.abs(x));
export const CANAL = { depth: 4.3, half: 2, rim: 2.9 } as const;
function canalDepth(x: number, z: number): number {
  const d = Math.abs(z - canalMid(x));
  return CANAL.depth * smooth(CANAL.rim, CANAL.half, d) * (x < 0 ? smooth(66, 50, -x) : smooth(120, 90, x));
}
/** Sharp-crested noise: mountains rather than dunes. */
const ridged = (x: number, z: number): number => {
  const a = 1 - Math.abs(2 * noise(x, z) - 1),
    b = 1 - Math.abs(2 * noise(x * 2.3 + 11, z * 2.3 - 7) - 1);
  return a * a * 0.72 + b * a * 0.28;
};
/** The country around the station: a mountain to the west, a low saddle to the north, a valley falling away to the east. */
function country(x: number, z: number): number {
  const w = Math.max(0, -YARD.x - x),
    e = Math.max(0, x - YARD.x),
    n = Math.max(0, YARD.north - z);
  let h = 0;
  if (w > 0) {
    const line = 15 + 13 * noise(z / 19, 4.2),
      cliff = smooth(0.32, 0.55, noise(z / 33 + 9, 1.7));
    h +=
      0.2 * w +
      (6 + 7 * noise(z / 13, 8)) * smooth(line, line + 4.5, w) * cliff +
      95 * smooth(16, 190, w) * (0.45 + 0.85 * ridged(x / 74, z / 74)) +
      5 * smooth(8, 40, w) * (fbm(x / 8, z / 8) - 0.4);
  }
  if (n > 0)
    h +=
      0.09 * n +
      58 * smooth(26, 200, n) * (0.25 + 1.05 * ridged(x / 82 + 3, z / 82)) +
      2.5 * smooth(5, 30, n) * (fbm(x / 9, z / 9) - 0.5);
  if (e > 0)
    h +=
      -34 * smooth(4, 120, e) -
      0.06 * e +
      150 * smooth(170, 330, e) * (0.3 + 0.9 * ridged(x / 90, z / 90 + 5)) +
      4 * smooth(6, 30, e) * (fbm(x / 11, z / 11) - 0.5);
  return h;
}
/** The exact ground, before it is cut into triangles. */
export function landHeight(x: number, z: number): number {
  const climb = -17 * smooth(24, 320, z),
    rx = roadX(z),
    rd = Math.abs(x - rx),
    south = smooth(20, 46, z);
  const roll = (fbm(x / 9, z / 9) - 0.5) * 0.7,
    drift = (fbm(x / 2.6 + 40, z / 2.6) - 0.5) * 0.16;
  /* Station: flat, with drifts. */
  let station = roll * 0.55 + drift + country(x, z);
  station -= canalDepth(x, z);
  /* Road: a ploughed strip between snow banks, uphill to the left, falling away to the right. */
  const off = Math.max(0, rd - 3.6),
    side = x < rx ? 1 : -0.35;
  const bank = 0.75 * smooth(3.2, 4.6, rd) * smooth(9, 5, rd);
  const valley =
    bank + side * Math.max(0, off - 3) * 0.34 * (0.75 + 0.6 * fbm(x / 26, z / 26)) + (roll + drift) * smooth(3, 7, rd);
  let h = lerp(station, climb + clamp(valley, -26, 60), south);
  /* The last stretch of road runs into the gate, inside the station. */
  h = lerp(h, climb, (1 - south) * smooth(4.4, 3, rd) * smooth(-2, 1, z));
  for (const [px, pz, hw, hd] of PADS) {
    const e = Math.max(Math.abs(x - px) - hw, Math.abs(z - pz) - hd);
    h = lerp(-0.12, h, smooth(0.15, 2.6, e));
  }
  return h;
}
/** Fences as boxes: [x, z, half width, half depth, lowest, highest]. The gate itself stands between them. */
export const FENCES: readonly (readonly [number, number, number, number, number, number])[] = [
  [4.3, 0, 1.4, 0.12, -5, 12],
  [(10.4 + YARD.front) / 2, 0, (YARD.front - 10.4) / 2, 0.12, -40, 40],
  [-(3 + YARD.front) / 2, 0, (YARD.front - 3) / 2, 0.12, -40, 60],
  [-YARD.x, YARD.north / 2, 0.12, -YARD.north / 2, -8, 30],
  [YARD.x, YARD.north / 2, 0.12, -YARD.north / 2, -8, 30],
  [0, YARD.north, YARD.x, 0.12, -8, 30],
];

function axis(parts: readonly (readonly [number, number, number])[]): Float32Array {
  const out: number[] = [];
  for (const [a, b, step] of parts) {
    const n = Math.round((b - a) / step);
    for (let i = 0; i < n; i++) out.push(a + ((b - a) * i) / n);
  }
  out.push(parts[parts.length - 1]![1]);
  return Float32Array.from(out);
}
/** The ground as a grid: fine where the player walks, coarse far away. Heights are read from the same triangles that are drawn. */
export class Land {
  readonly xs = axis([
    [-440, -200, 15],
    [-200, -52, 3.7],
    [-52, 52, 0.65],
    [52, 200, 3.7],
    [200, 440, 15],
  ]);
  readonly zs = axis([
    [-440, -200, 15],
    [-200, -92, 3.6],
    [-92, 32, 0.65],
    [32, 330, 1.7],
    [330, 420, 15],
  ]);
  readonly h: Float32Array;
  constructor() {
    const { xs, zs } = this;
    this.h = new Float32Array(xs.length * zs.length);
    for (let j = 0; j < zs.length; j++)
      for (let i = 0; i < xs.length; i++) this.h[j * xs.length + i] = landHeight(xs[i]!, zs[j]!);
  }
  private static cell(a: Float32Array, v: number): number {
    let lo = 0,
      hi = a.length - 2;
    while (lo < hi) {
      const m = (lo + hi + 1) >> 1;
      if (a[m]! <= v) lo = m;
      else hi = m - 1;
    }
    return lo;
  }
  height(x: number, z: number): number {
    const { xs, zs, h } = this,
      i = Land.cell(xs, x),
      j = Land.cell(zs, z),
      w = xs.length;
    const u = clamp((x - xs[i]!) / (xs[i + 1]! - xs[i]!), 0, 1),
      v = clamp((z - zs[j]!) / (zs[j + 1]! - zs[j]!), 0, 1);
    const a = h[j * w + i]!,
      b = h[j * w + i + 1]!,
      c = h[(j + 1) * w + i]!,
      d = h[(j + 1) * w + i + 1]!;
    return u + v <= 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
  }
  /** Rise per metre towards +x and +z. */
  slope(x: number, z: number, e = 0.35): [number, number] {
    return [(this.height(x + e, z) - this.height(x - e, z)) / (2 * e), (this.height(x, z + e) - this.height(x, z - e)) / (2 * e)];
  }
}
