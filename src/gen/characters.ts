/* Character generator (§12 "20 to 40 SDF primitives per body ... with smooth unions, meshed at
   96 cubed for heroes and 48 cubed for creatures"). P1 builds the §12 worked example, a
   Weeping Angel (§7 "a grey statue with a hand over its eyes, drawn in the game's heaviest
   ink"; 8 k triangles):
     torso   rounded box 0.42 x 0.6 x 0.26 m
     head    ellipsoid, smooth union k = 0.04
     arm     raised to the face: two capsules bent by two-bone IK, then frozen
     robe    a cone with noise subtracted (drapery folds), then the whole body displaced 2 cm
             by cellular noise for weathering
     mesh    48 cubed on the GPU, simplified to 8 k triangles
     surface marble with grime in crevices from occlusion baked at generation time
   The rest of the body (veil, wings, hands, feet) is this generator's own reading of "angel"
   and is recorded in DECISIONS.md. Pose 0 is the P1 pose; §7's four poses vary the arms. */

import { BufferAttribute, BufferGeometry, Mesh } from 'three';
import type { WebGPURenderer } from 'three/webgpu';
import {
  at, capsule, cappedCone, cellular, countPrimitives, ellipsoid, folds, quatFromEuler, roundBox, union,
  type Quat, type Sdf, type Vec3,
} from './sdf';
import { fieldCpu, meshOnGpu, shade, simplify, trianglesCpu, weld, type Grid } from './mesher';
import { GeneratorCache, opfsStore, packMesh, unpackMesh, type PackedMesh } from './opfs-cache';
import { marbleMaterial } from './textures';
import {
  ANGEL_BODY, ANGEL_SMOOTH_HEAD_K, ANGEL_TORSO_M, ANGEL_TRIANGLES, ANGEL_WEATHERING_M, SDF_GRID_CREATURE, WORLD_SEED,
} from '../core/tuning';

export const VERSION = 1;

type V = [number, number, number];
const add = (a: Vec3, b: Vec3): V => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a: Vec3, b: Vec3): V => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a: Vec3, s: number): V => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a: Vec3, b: Vec3): number => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a: Vec3, b: Vec3): V => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a: Vec3): V => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };

/** Two-bone IK: the elbow for a shoulder, a wrist target and a pole direction. The target is
    pulled in if it is out of reach. */
export function twoBoneIk(shoulder: Vec3, target: Vec3, upper: number, fore: number, pole: Vec3): { elbow: V; wrist: V } {
  const toT = sub(target, shoulder);
  const d = Math.min(Math.hypot(...toT), (upper + fore) * 0.999);
  const dir = norm(toT);
  const cosA = (upper * upper + d * d - fore * fore) / (2 * upper * d);
  const sinA = Math.sqrt(Math.max(0, 1 - cosA * cosA));
  const perp = norm(sub(pole, mul(dir, dot(pole, dir))));
  const elbow = add(shoulder, add(mul(dir, upper * cosA), mul(perp, upper * sinA)));
  return { elbow, wrist: add(shoulder, mul(dir, d)) };
}

/** Quaternion for a frame whose +y is `up` and +z is close to `facing`. */
function frame(up: Vec3, facing: Vec3): Quat {
  const y = norm(up);
  const x = norm(cross(y, facing));
  const z = cross(x, y);
  /* Rotation matrix columns x, y, z to quaternion. */
  const m00 = x[0], m11 = y[1], m22 = z[2];
  const tr = m00 + m11 + m22;
  if (tr > 0) {
    const s = Math.sqrt(tr + 1) * 2;
    return [(y[2] - z[1]) / s, (z[0] - x[2]) / s, (x[1] - y[0]) / s, 0.25 * s];
  }
  if (m00 > m11 && m00 > m22) {
    const s = Math.sqrt(1 + m00 - m11 - m22) * 2;
    return [0.25 * s, (y[0] + x[1]) / s, (z[0] + x[2]) / s, (y[2] - z[1]) / s];
  }
  if (m11 > m22) {
    const s = Math.sqrt(1 + m11 - m00 - m22) * 2;
    return [(y[0] + x[1]) / s, 0.25 * s, (z[1] + y[2]) / s, (z[0] - x[2]) / s];
  }
  const s = Math.sqrt(1 + m22 - m00 - m11) * 2;
  return [(z[0] + x[2]) / s, (z[1] + y[2]) / s, 0.25 * s, (x[1] - y[0]) / s];
}

/** A hand: palm as a rounded box, four fingers and a thumb as capsules. `fingers` is the
    direction the fingers point, `palm` the way the palm faces. */
function hand(wrist: Vec3, fingers: Vec3, palm: Vec3, side: 1 | -1): Sdf[] {
  const f = norm(fingers);
  const n = norm(sub(palm, mul(f, dot(palm, f))));
  const across = cross(f, n);
  const centre = add(wrist, mul(f, 0.045));
  const parts: Sdf[] = [at(centre, roundBox([0.082, 0.09, 0.026], 0.012), frame(f, n))];
  for (let i = 0; i < 4; i++) {
    const off = (i - 1.5) * 0.019;
    const base = add(add(centre, mul(f, 0.043)), mul(across, off));
    const len = [0.068, 0.078, 0.074, 0.06][i] as number;
    parts.push(capsule(base, add(base, add(mul(f, len), mul(n, -0.008))), 0.0105, 0.009));
  }
  const tb = add(add(wrist, mul(across, -0.04 * side)), mul(n, -0.01));
  parts.push(capsule(tb, add(tb, add(mul(f, 0.05), mul(across, -0.02 * side))), 0.012, 0.01));
  return parts;
}

export interface AngelParams { pose: number; seed: number }

/** The Angel's field. Facing +z, standing on y = 0. */
export function angelSdf(p: AngelParams): Sdf {
  const [tw, th, td] = ANGEL_TORSO_M;
  const torsoY = 1.03 + th / 2;
  const lean = quatFromEuler(0.06, 0, 0);
  const shoulderR: Vec3 = [-0.2, 1.565, 0];
  const shoulderL: Vec3 = [0.2, 1.565, 0];

  /* Right arm (the figure's right is -x): raised, the hand over the eyes. */
  const raised = twoBoneIk(shoulderR, [-0.055, 1.735, 0.175], ANGEL_BODY.upperArm, ANGEL_BODY.forearm, [-1, -0.7, 0.15]);
  /* Left arm: lowered, the hand holding the robe at the hip; pose 1 raises it too. */
  const lowered = p.pose === 1
    ? twoBoneIk(shoulderL, [0.07, 1.72, 0.17], ANGEL_BODY.upperArm, ANGEL_BODY.forearm, [1, -0.7, 0.15])
    : twoBoneIk(shoulderL, [0.26, 1.07, 0.07], ANGEL_BODY.upperArm, ANGEL_BODY.forearm, [0.6, 0, -1]);

  const arm = (s: Vec3, ik: { elbow: V; wrist: V }): Sdf[] => [
    capsule(s, ik.elbow, 0.05, 0.043),
    capsule(ik.elbow, ik.wrist, 0.042, 0.03),
    /* A loose sleeve from elbow to wrist. */
    capsule(ik.elbow, add(ik.elbow, mul(sub(ik.wrist, ik.elbow), 0.75)), 0.05, 0.058),
  ];

  const head = union(ANGEL_SMOOTH_HEAD_K,
    at([0, 1.765, 0.045], ellipsoid([0.082, 0.104, 0.094]), quatFromEuler(0.32, 0, 0)),
    /* Veil over the crown, falling down the back. */
    at([0, 1.79, 0.012], ellipsoid([0.092, 0.1, 0.1])),
    capsule([0, 1.77, -0.045], [0, 1.52, -0.11], 0.075, 0.1),
  );

  const wings: Sdf[] = [1, -1].flatMap((s) => [
    at([s * 0.16, 1.27, -0.2], ellipsoid([0.06, 0.5, 0.15]), quatFromEuler(-0.14, 0, s * 0.13)),
    at([s * 0.2, 1.67, -0.15], ellipsoid([0.06, 0.13, 0.11]), quatFromEuler(-0.4, 0, s * -0.25)),
  ]);

  const robe = folds(ANGEL_BODY.robeFoldAmp, ANGEL_BODY.robeFoldsAround, ANGEL_BODY.robeFoldsAlong, p.seed,
    union(0.05, cappedCone(1.1, 0.3, 0.19), at([0, 0.06, 0], ellipsoid([0.33, 0.08, 0.3]))));

  const body = union(0.05,
    robe,
    at([0, torsoY, 0], roundBox([tw, th, td], 0.07), lean),
    at([0, 1.08, 0.005], roundBox([0.4, 0.05, 0.27], 0.02)),
    at([0, 1.45, 0.07], ellipsoid([0.17, 0.15, 0.08])),
    at(shoulderR, ellipsoid([0.08, 0.065, 0.085])),
    at(shoulderL, ellipsoid([0.08, 0.065, 0.085])),
    capsule([0, 1.6, 0.01], [0, 1.69, 0.03], 0.052),
    at([0.08, 0.04, 0.22], ellipsoid([0.05, 0.04, 0.09])),
    at([-0.08, 0.04, 0.22], ellipsoid([0.05, 0.04, 0.09])),
  );

  const raisedHand = hand(raised.wrist, [0.72, 0.62, -0.1], [0, 0.05, -1], -1);
  const lowHand = p.pose === 1
    ? hand(lowered.wrist, [-0.72, 0.62, -0.1], [0, 0.05, -1], 1)
    : hand(lowered.wrist, [0.05, -1, 0.15], [-1, 0, 0], 1);

  const whole = union(0.035, body, head, ...wings, ...arm(shoulderR, raised), ...arm(shoulderL, lowered),
    union(0.012, ...raisedHand), union(0.012, ...lowHand));
  return cellular(ANGEL_WEATHERING_M, ANGEL_BODY.weatheringFreq, p.seed + 101, whole);
}

export const ANGEL_GRID: Grid = {
  min: [-0.5, -0.02, -0.42],
  max: [0.5, ANGEL_BODY.height + 0.06, 0.42],
  n: [SDF_GRID_CREATURE, SDF_GRID_CREATURE, SDF_GRID_CREATURE],
};

export interface AngelReport {
  primitives: number;
  grid: readonly [number, number, number];
  mcTriangles: number;
  triangles: number;
  vertices: number;
  cached: boolean;
  gpuMs: number;
  totalMs: number;
  /** Fraction of GPU marching-cubes triangles identical to the CPU reference (when checked). */
  gpuCpuMatch?: number;
}

function toMesh(packed: PackedMesh): Mesh {
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(packed.positions, 3));
  g.setAttribute('normal', new BufferAttribute(packed.normals, 3));
  g.setAttribute('ao', new BufferAttribute(packed.ao, 1));
  g.setIndex(new BufferAttribute(packed.indices, 1));
  g.computeBoundingSphere();
  g.computeBoundingBox();
  const mesh = new Mesh(g, marbleMaterial());
  mesh.userData.inkWeight = ANGEL_BODY.contourWeight;
  mesh.name = 'weeping-angel';
  return mesh;
}

/** Builds (or loads from the OPFS cache) the Angel mesh. With `verify`, the GPU marching-cubes
    result is compared against the CPU reference. */
export async function buildAngel(
  renderer: WebGPURenderer,
  opts: { pose?: number; verify?: boolean; cache?: GeneratorCache } = {},
): Promise<{ mesh: Mesh; report: AngelReport }> {
  const t0 = performance.now();
  const params: AngelParams = { pose: opts.pose ?? 0, seed: WORLD_SEED };
  const sdf = angelSdf(params);
  const device = (renderer.backend as unknown as { device: GPUDevice }).device;
  const cache = opts.cache ?? new GeneratorCache(await opfsStore());
  let mcTriangles = 0, gpuMs = 0;
  let gpuCpuMatch: number | undefined;
  const { data, cached } = await cache.getOrBuild('characters-angel', VERSION, { ...params, grid: ANGEL_GRID, budget: ANGEL_TRIANGLES }, async () => {
    const gpu = await meshOnGpu(device, sdf, ANGEL_GRID);
    gpuMs = gpu.gpuMs;
    mcTriangles = gpu.tris.length / 3;
    if (opts.verify) gpuCpuMatch = compareWithCpu(sdf, gpu.tris);
    const welded = weld(gpu.values, ANGEL_GRID, gpu.tris);
    const small = simplify(welded, ANGEL_TRIANGLES);
    const shaded = shade(small, gpu.values, ANGEL_GRID, ANGEL_BODY.aoDistances);
    return packMesh(shaded);
  });
  const packed = unpackMesh(data);
  const mesh = toMesh(packed);
  return {
    mesh,
    report: {
      primitives: countPrimitives(sdf),
      grid: ANGEL_GRID.n,
      mcTriangles,
      triangles: packed.indices.length / 3,
      vertices: packed.positions.length / 3,
      cached,
      gpuMs,
      totalMs: performance.now() - t0,
      ...(gpuCpuMatch === undefined ? {} : { gpuCpuMatch }),
    },
  };
}

/** Fraction of GPU triangles that equal the CPU reference triangle in the same position. */
function compareWithCpu(sdf: Sdf, gpuTris: Uint32Array): number {
  const cpu = trianglesCpu(fieldCpu(sdf, ANGEL_GRID), ANGEL_GRID);
  const key = (t: Uint32Array, i: number): string => `${t[i * 3]},${t[i * 3 + 1]},${t[i * 3 + 2]}`;
  const set = new Set<string>();
  for (let i = 0; i < cpu.length / 3; i++) set.add(key(cpu, i));
  let same = 0;
  for (let i = 0; i < gpuTris.length / 3; i++) if (set.has(key(gpuTris, i))) same++;
  return same / Math.max(cpu.length / 3, gpuTris.length / 3, 1);
}
