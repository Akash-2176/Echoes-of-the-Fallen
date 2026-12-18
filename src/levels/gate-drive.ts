/* The opening drive's path (§13 Level 1 beat 1): the car follows the graded road centreline
   from the valley to the open gate. The speed profile slows for corners (lateral acceleration)
   and brakes to a stop short of the gate. Pure and deterministic: the same seed gives the same
   drive, frame for frame. */

import { DRIVE } from '../core/tuning';

export const VERSION = 1;

export interface DrivePose {
  x: number; y: number; z: number;
  /** Heading: the direction of travel, radians about +y (0 = toward -z, north). */
  yaw: number;
  pitch: number;
  roll: number;
  speed: number;
  /** Distance along the road, metres. */
  s: number;
  done: boolean;
}

export class DrivePath {
  /** Cumulative distance at each road point. */
  private readonly dist: Float32Array;
  private readonly speedAt: Float32Array;
  /** Time at each road point under the speed profile. */
  private readonly timeAt: Float32Array;
  readonly lengthM: number;
  readonly stopM: number;
  readonly durationS: number;

  /** road: x, z, y triples at about 1 m spacing (RidgeTerrain.road). */
  constructor(private readonly road: Float32Array) {
    const n = road.length / 3;
    this.dist = new Float32Array(n);
    for (let k = 1; k < n; k++) {
      this.dist[k] = this.dist[k - 1]! + Math.hypot(road[k * 3]! - road[(k - 1) * 3]!, road[k * 3 + 1]! - road[(k - 1) * 3 + 1]!);
    }
    this.lengthM = this.dist[n - 1]!;
    this.stopM = this.lengthM - DRIVE.stopBeforeGateM;
    /* Corner speeds from curvature: turn angle over a window. */
    const v = new Float32Array(n);
    const w = DRIVE.curvatureWindowM;
    for (let k = 0; k < n; k++) {
      const a = Math.max(0, k - w), b = Math.min(n - 1, k + w);
      const h0 = this.headingBetween(a, k), h1 = this.headingBetween(k, b);
      let turn = Math.abs(h1 - h0);
      if (turn > Math.PI) turn = 2 * Math.PI - turn;
      const span = Math.max(1, this.dist[b]! - this.dist[a]!);
      const curvature = turn / span;
      const corner = curvature > 1e-6 ? Math.sqrt(DRIVE.lateralAccel / curvature) : Infinity;
      v[k] = Math.max(DRIVE.minCornerMps, Math.min(DRIVE.cruiseMps, corner));
    }
    /* Start and stop at rest; acceleration and braking limits forwards and backwards. */
    v[0] = 0;
    const stopK = this.indexAt(this.stopM);
    for (let k = stopK; k < n; k++) v[k] = 0;
    for (let k = 1; k < n; k++) {
      const d = this.dist[k]! - this.dist[k - 1]!;
      v[k] = Math.min(v[k]!, Math.sqrt(v[k - 1]! ** 2 + 2 * DRIVE.accel * d));
    }
    for (let k = n - 2; k >= 0; k--) {
      const d = this.dist[k + 1]! - this.dist[k]!;
      v[k] = Math.min(v[k]!, Math.sqrt(v[k + 1]! ** 2 + 2 * DRIVE.brake * d));
    }
    this.speedAt = v;
    /* Integrate time with the mean speed of each step (the first step leaves rest). */
    this.timeAt = new Float32Array(n);
    for (let k = 1; k <= stopK; k++) {
      const d = this.dist[k]! - this.dist[k - 1]!;
      const vm = Math.max(0.25, (v[k]! + v[k - 1]!) / 2);
      this.timeAt[k] = this.timeAt[k - 1]! + d / vm;
    }
    for (let k = stopK + 1; k < n; k++) this.timeAt[k] = this.timeAt[stopK]!;
    this.durationS = this.timeAt[stopK]!;
  }

  private headingBetween(a: number, b: number): number {
    const r = this.road;
    return Math.atan2(-(r[b * 3]! - r[a * 3]!), -(r[b * 3 + 1]! - r[a * 3 + 1]!));
  }

  private indexAt(s: number): number {
    let lo = 0, hi = this.dist.length - 1;
    while (lo < hi) {
      const mid = (lo + hi + 1) >> 1;
      if (this.dist[mid]! <= s) lo = mid; else hi = mid - 1;
    }
    return lo;
  }

  /** The car's pose t seconds into the drive. */
  poseAt(t: number): DrivePose {
    const n = this.timeAt.length;
    const stopK = this.indexAt(this.stopM);
    let k = 0;
    if (t >= this.durationS) k = stopK;
    else {
      let lo = 0, hi = stopK;
      while (lo < hi) {
        const mid = (lo + hi + 1) >> 1;
        if (this.timeAt[mid]! <= t) lo = mid; else hi = mid - 1;
      }
      k = lo;
    }
    const k1 = Math.min(n - 1, k + 1);
    const span = this.timeAt[k1]! - this.timeAt[k]!;
    const f = span > 1e-6 ? Math.min(1, Math.max(0, (t - this.timeAt[k]!) / span)) : 0;
    const r = this.road;
    const lerp = (i: number): number => r[k * 3 + i]! + (r[k1 * 3 + i]! - r[k * 3 + i]!) * f;
    const look = Math.min(n - 1, k + 4), back = Math.max(0, k - 4);
    const yaw = this.headingBetween(back, look);
    const run = Math.max(1e-3, this.dist[look]! - this.dist[back]!);
    const pitch = Math.atan2(r[look * 3 + 2]! - r[back * 3 + 2]!, run);
    const speed = this.speedAt[k]! + (this.speedAt[k1]! - this.speedAt[k]!) * f;
    /* Lean into the turn: lateral acceleration v^2 * curvature, signed by the turn direction. */
    const a = Math.max(0, k - DRIVE.curvatureWindowM), b = Math.min(n - 1, k + DRIVE.curvatureWindowM);
    let turn = this.headingBetween(k, b) - this.headingBetween(a, k);
    if (turn > Math.PI) turn -= 2 * Math.PI;
    if (turn < -Math.PI) turn += 2 * Math.PI;
    const curvature = turn / Math.max(1, this.dist[b]! - this.dist[a]!);
    const roll = -speed * speed * curvature * DRIVE.bodyRollPerMps2;
    return { x: lerp(0), z: lerp(1), y: lerp(2), yaw, pitch, roll, speed, s: this.dist[k]! + (this.dist[k1]! - this.dist[k]!) * f, done: t >= this.durationS };
  }
}
