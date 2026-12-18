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

import {
  BufferAttribute, BufferGeometry, Color as ThreeColor, DynamicDrawUsage, Euler, Group, Matrix4, Mesh, Object3D, Quaternion,
  Sphere, Vector3,
} from 'three';
import { MeshStandardNodeMaterial, type WebGPURenderer } from 'three/webgpu';
import { attribute as tslAttribute, float as tslFloat, mix as tslMix, smoothstep as tslSmoothstep } from 'three/tsl';
import {
  at, capsule, cappedCone, cellular, countPrimitives, ellipsoid, evalSdf, folds, quatFromEuler, roundBox, subtract, union, valueNoise2,
  type Quat, type Sdf, type Vec3,
} from './sdf';
import { ValueNoise1D, stream } from '../core/rng';
import { addContourHull, spotBlack } from '../render/ink/gbuffer';
import { buildHead, type Head } from './faces';
import { SKIN, TESS, TESS_PACK } from '../core/tuning';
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

/* ======================================================================================
   P2: skeletons, SDF-part skinning, Tess Harlan and her pack.

   §7 "Skeletons are defined in code ... All motion is procedural ... Hands reach for objects
   with two-bone IK". A body is a list of parts, each an SDF in its bone's frame. For a pose,
   the skeleton places every part, the smooth union of the placed parts is meshed (marching
   cubes, GPU in the game, CPU in the tests), and each vertex is weighted to the bones whose
   parts it lies on: a bone's weight falls off with the distance from the vertex to that bone's
   nearest part (SKIN.falloffM), so the weights follow the same smooth unions the surface does.
   The body is deformed on the CPU by dual-quaternion skinning (no candy-wrapper collapse at
   elbows and hips). Every pose has its own mesh, meshed in that pose, so a body at rest is
   exactly its field; skinning carries the breath, the sway, the live reach and the
   transitions between poses.
   ====================================================================================== */

/* ---------- Skeleton ---------- */

export interface BoneDef {
  name: string;
  parent: string | null;
  /** Head of the bone relative to its parent's head, in the parent's frame (ignored for the root). */
  offset: Vec3;
  /** For leaf bones: how far the body reaches beyond the head (used to size the mesh grid). */
  tail?: Vec3;
}

export interface PoseState { root: Vector3; rot: Quaternion[] }

/** Bones with local rotations; forward kinematics gives each bone's frame in body space. */
export class Skeleton {
  readonly defs: readonly BoneDef[];
  readonly parent: Int16Array;
  readonly local: Quaternion[];
  readonly rootPos = new Vector3();
  readonly world: Matrix4[];
  private readonly index = new Map<string, number>();
  private readonly offsets: Vector3[];
  private readonly rest: Vector3[];
  private static readonly ONE = new Vector3(1, 1, 1);

  constructor(defs: readonly BoneDef[]) {
    this.defs = defs;
    this.parent = new Int16Array(defs.length);
    defs.forEach((d, i) => {
      this.index.set(d.name, i);
      const p = d.parent === null ? -1 : this.index.get(d.parent);
      if (p === undefined) throw new Error(`Skeleton: ${d.name}'s parent ${d.parent} must come first`);
      this.parent[i] = p;
    });
    this.local = defs.map(() => new Quaternion());
    this.world = defs.map(() => new Matrix4());
    this.offsets = defs.map((d) => new Vector3(...d.offset));
    this.rest = defs.map((d) => {
      const child = defs.find((c) => c.parent === d.name);
      return (child ? new Vector3(...child.offset) : new Vector3(...(d.tail ?? [0, -1, 0]))).normalize();
    });
  }

  get count(): number { return this.defs.length; }

  idx(name: string): number {
    const i = this.index.get(name);
    if (i === undefined) throw new Error(`Skeleton: no bone ${name}`);
    return i;
  }

  fk(): void {
    for (let i = 0; i < this.defs.length; i++) this.compose(i);
  }

  /** Forward kinematics for one bone and its ancestors only (after a local change). */
  fkUpTo(i: number): void {
    const chain: number[] = [];
    for (let b = i; b >= 0; b = this.parent[b]!) chain.unshift(b);
    for (const b of chain) this.compose(b);
  }

  private compose(i: number): void {
    const m = this.world[i]!;
    m.compose(i === 0 ? this.rootPos : this.offsets[i]!, this.local[i]!, Skeleton.ONE);
    const p = this.parent[i]!;
    if (p >= 0) m.premultiply(this.world[p]!);
  }

  headOf(i: number, out = new Vector3()): Vector3 { return out.setFromMatrixPosition(this.world[i]!); }
  quatOf(i: number, out = new Quaternion()): Quaternion { return out.setFromRotationMatrix(this.world[i]!); }

  /** Body-space point for a point given in bone i's frame. */
  pointIn(i: number, local: Vec3, out = new Vector3()): Vector3 { return out.set(local[0], local[1], local[2]).applyMatrix4(this.world[i]!); }

  /** The bone's rest direction (toward its first child, or its tail for leaves), unit length. */
  restDir(i: number): Vector3 { return this.rest[i]!.clone(); }

  snapshot(): PoseState { return { root: this.rootPos.clone(), rot: this.local.map((q) => q.clone()) }; }

  apply(s: PoseState): void {
    this.rootPos.copy(s.root);
    s.rot.forEach((q, i) => this.local[i]!.copy(q));
  }

  /** Points every bone and leaf tail reaches, in body space (after fk). */
  extentPoints(): Vector3[] {
    const pts: Vector3[] = [];
    this.defs.forEach((d, i) => {
      pts.push(this.headOf(i));
      if (d.tail) pts.push(this.pointIn(i, d.tail));
    });
    return pts;
  }
}

/** Blends two pose states (slerp per bone). */
export function blendPose(a: PoseState, b: PoseState, t: number, out: PoseState): PoseState {
  out.root.lerpVectors(a.root, b.root, t);
  for (let i = 0; i < out.rot.length; i++) out.rot[i]!.slerpQuaternions(a.rot[i]!, b.rot[i]!, t);
  return out;
}

const tmpM = new Matrix4();
const tmpQ = new Quaternion();
const tmpQ2 = new Quaternion();

/** Sets bone i's local rotation so that its rest direction points along `dir` (body space),
    with its rest x axis on `hinge` (made perpendicular to dir). The parent must be up to date. */
export function aimBone(skel: Skeleton, i: number, dir: Vector3, hinge: Vector3): void {
  const rest = skel.restDir(i);
  const d = dir.clone().normalize();
  const x = hinge.clone().addScaledVector(d, -hinge.dot(d)).normalize();
  /* Bone frame: x = hinge and the rest axis maps to d. For a bone resting along -y: y' = -d,
     z' = x × y'. For a bone resting along -z: z' = -d, y' = z' × x. */
  let y: Vector3, z: Vector3;
  if (Math.abs(rest.y) >= Math.abs(rest.z)) {
    y = d.clone().multiplyScalar(Math.sign(rest.y));
    z = new Vector3().crossVectors(x, y);
  } else {
    z = d.clone().multiplyScalar(Math.sign(rest.z));
    y = new Vector3().crossVectors(z, x);
  }
  tmpM.makeBasis(x, y, z);
  const worldQ = tmpQ.setFromRotationMatrix(tmpM);
  const p = skel.parent[i]!;
  if (p >= 0) {
    skel.quatOf(p, tmpQ2).invert();
    skel.local[i]!.copy(tmpQ2.multiply(worldQ));
  } else {
    skel.local[i]!.copy(worldQ);
  }
  skel.fkUpTo(i);
}

/** Two-bone IK on a skeleton: the upper bone and its first child reach `target` with the wrist,
    the elbow bent toward `pole`, the inner elbow facing the forearm. Returns the wrist. */
export function solveLimb(skel: Skeleton, upper: number, target: Vector3, pole: Vector3, lenUpper: number, lenLower: number): Vector3 {
  skel.fkUpTo(upper);
  const s = skel.headOf(upper);
  const ik = twoBoneIk([s.x, s.y, s.z], [target.x, target.y, target.z], lenUpper, lenLower, [pole.x, pole.y, pole.z]);
  const elbow = new Vector3(...ik.elbow), wrist = new Vector3(...ik.wrist);
  const dU = elbow.clone().sub(s).normalize();
  const dL = wrist.clone().sub(elbow).normalize();
  let hinge = new Vector3().crossVectors(dU, dL);
  if (hinge.lengthSq() < 1e-8) hinge = new Vector3().crossVectors(dU, pole).normalize();
  else hinge.normalize();
  /* Inner elbow toward the forearm: the upper bone's front (+z for a bone resting along -y,
     +y for one resting along -z) must lean toward dL. */
  const rest = skel.restDir(upper);
  const frontLocal = Math.abs(rest.y) >= Math.abs(rest.z) ? new Vector3(0, 0, 1) : new Vector3(0, 1, 0);
  aimBone(skel, upper, dU, hinge);
  if (frontLocal.applyQuaternion(skel.quatOf(upper)).dot(dL) < 0) hinge.negate();
  aimBone(skel, upper, dU, hinge);
  const lower = skel.defs.findIndex((d) => d.parent === skel.defs[upper]!.name);
  aimBone(skel, lower, dL, hinge);
  return wrist;
}

/* ---------- Parts and skinned meshing ---------- */

export interface PartDef {
  bone: string;
  /** The part in its bone's frame. */
  sdf: Sdf;
  /** Surface tag (colour and spot black), or a function of the point in the bone's frame. */
  tag: string | ((x: number, y: number, z: number) => string);
  /** 0 body masses, 1 limbs, 2 details: each layer is unioned onto the last with its own k. */
  layer: 0 | 1 | 2;
}

export interface PlacedPart { bone: number; part: PartDef; sdf: Sdf; inv: Matrix4 }

export function placeParts(skel: Skeleton, parts: readonly PartDef[]): PlacedPart[] {
  const pos = new Vector3(), q = new Quaternion(), scl = new Vector3();
  return parts.map((part) => {
    const b = skel.idx(part.bone);
    skel.world[b]!.decompose(pos, q, scl);
    return { bone: b, part, sdf: at([pos.x, pos.y, pos.z], part.sdf, [q.x, q.y, q.z, q.w]), inv: skel.world[b]!.clone().invert() };
  });
}

/** Layered smooth union of the placed parts. */
export function bodyField(placed: readonly PlacedPart[], k: readonly [number, number, number]): Sdf {
  let acc: Sdf | null = null;
  for (const layer of [0, 1, 2] as const) {
    const these = placed.filter((p) => p.part.layer === layer).map((p) => p.sdf);
    if (these.length === 0) continue;
    acc = acc ? union(k[layer], acc, ...these) : union(k[layer], ...these);
  }
  if (!acc) throw new Error('bodyField: no parts');
  return acc;
}

function boundsOf(points: readonly Vector3[], margin: number): { min: [number, number, number]; ext: [number, number, number] } {
  const min = [Infinity, Infinity, Infinity], max = [-Infinity, -Infinity, -Infinity];
  for (const p of points) {
    const a = [p.x, p.y, p.z];
    for (let k = 0; k < 3; k++) { min[k] = Math.min(min[k]!, a[k]! - margin); max[k] = Math.max(max[k]!, a[k]! + margin); }
  }
  return { min: [min[0]!, min[1]!, min[2]!], ext: [max[0]! - min[0]!, max[1]! - min[1]!, max[2]! - min[2]!] };
}

/** Grid with a fixed (cubic) cell size around points. */
export function gridWithCell(points: readonly Vector3[], margin: number, cellM: number): Grid {
  const { min, ext } = boundsOf(points, margin);
  const n = ext.map((e) => Math.max(4, Math.ceil(e / cellM))) as [number, number, number];
  return { min, max: [min[0] + n[0] * cellM, min[1] + n[1] * cellM, min[2] + n[2] * cellM], n };
}

/** Grid around points: `cells` along the longest side, the rest in proportion (cubic cells). */
export function gridAround(points: readonly Vector3[], margin: number, cells: number): Grid {
  const { ext } = boundsOf(points, margin);
  return gridWithCell(points, margin, Math.max(...ext) / cells);
}

/** Grid whose voxel count matches a cube of `cells` (§12 "meshed at 96 cubed for heroes",
    read as a voxel budget), with cubic cells fitted to the posed body's box. */
export function gridBudget(points: readonly Vector3[], margin: number, cells: number): Grid {
  const { ext } = boundsOf(points, margin);
  return gridWithCell(points, margin, Math.cbrt((ext[0] * ext[1] * ext[2]) / (cells * cells * cells)));
}

export type Mesher = (sdf: Sdf, grid: Grid) => Promise<{ values: Float32Array; tris: Uint32Array; gpuMs: number }>;

/** The CPU mesher (tests). */
export const cpuBodyMesher: Mesher = async (sdf, grid) => {
  const values = fieldCpu(sdf, grid);
  return { values, tris: trianglesCpu(values, grid), gpuMs: 0 };
};
/** The GPU mesher (the game). */
export const gpuBodyMesher = (renderer: WebGPURenderer): Mesher => {
  const device = (renderer.backend as unknown as { device: GPUDevice }).device;
  return (sdf, grid) => meshOnGpu(device, sdf, grid);
};

export interface SkinnedData {
  positions: Float32Array;
  normals: Float32Array;
  ao: Float32Array;
  indices: Uint32Array;
  tint: Float32Array;
  spot: Float32Array;
  /** SKIN.maxInfluences bone indices and weights per vertex. */
  joints: Uint16Array;
  weights: Float32Array;
  /** Bind matrices (the pose the mesh was made in), 16 floats per bone. */
  bind: Float32Array;
}

export interface SurfaceLook { colour: string; spot: number }

export interface SkinnedMeshOptions {
  k: readonly [number, number, number];
  grid: (skel: Skeleton) => Grid;
  triangles: number;
  ao: readonly number[];
  look: (tag: string) => SurfaceLook;
  mesher: Mesher;
  importance?: (x: number, y: number, z: number) => number;
  /** Per-vertex override of the tag (e.g. a stain), given the bone-frame point. */
  retag?: (tag: string, bone: string, local: Vector3) => string;
}

/** Meshes the parts in the skeleton's current pose and weights the vertices to their bones. */
export async function meshSkinned(skel: Skeleton, parts: readonly PartDef[], opts: SkinnedMeshOptions): Promise<{ data: SkinnedData; primitives: number; gpuMs: number; mcTriangles: number; grid: Grid }> {
  skel.fk();
  const placed = placeParts(skel, parts);
  const sdf = bodyField(placed, opts.k);
  const grid = opts.grid(skel);
  const r = await opts.mesher(sdf, grid);
  const welded = weld(r.values, grid, r.tris);
  const small = simplify(welded, opts.triangles, opts.importance);
  const shaded = shade(small, r.values, grid, opts.ao);
  const n = shaded.positions.length / 3;
  const B = skel.count, M = SKIN.maxInfluences;
  const joints = new Uint16Array(n * M), weights = new Float32Array(n * M);
  const tint = new Float32Array(n * 3), spot = new Float32Array(n);
  const boneD = new Float64Array(B);
  const local = new Vector3();
  const looks = new Map<string, { c: ThreeColor; spot: number }>();
  const lookOf = (tag: string): { c: ThreeColor; spot: number } => {
    let l = looks.get(tag);
    if (!l) { const s = opts.look(tag); l = { c: new ThreeColor(s.colour), spot: s.spot }; looks.set(tag, l); }
    return l;
  };
  const order = Array.from({ length: B }, (_, i) => i);
  for (let v = 0; v < n; v++) {
    const x = shaded.positions[v * 3]!, y = shaded.positions[v * 3 + 1]!, z = shaded.positions[v * 3 + 2]!;
    boneD.fill(Infinity);
    let best = Infinity, bestPart: PlacedPart | null = null;
    for (const p of placed) {
      const d = evalSdf(p.sdf, x, y, z);
      if (d < boneD[p.bone]!) boneD[p.bone] = d;
      if (d < best) { best = d; bestPart = p; }
    }
    /* Weights: exponential falloff from the nearest part, the strongest few kept. */
    const top = order.filter((i) => boneD[i]! < Infinity).sort((a, b) => boneD[a]! - boneD[b]! || a - b).slice(0, M);
    let sum = 0;
    const w = top.map((i) => { const e = Math.exp(-(boneD[i]! - best) / SKIN.falloffM); sum += e; return e; });
    top.forEach((i, j) => { joints[v * M + j] = i; weights[v * M + j] = w[j]! / sum; });
    if (bestPart) {
      local.set(x, y, z).applyMatrix4(bestPart.inv);
      const t = bestPart.part.tag;
      let tag = typeof t === 'string' ? t : t(local.x, local.y, local.z);
      if (opts.retag) tag = opts.retag(tag, bestPart.part.bone, local);
      const l = lookOf(tag);
      tint[v * 3] = l.c.r; tint[v * 3 + 1] = l.c.g; tint[v * 3 + 2] = l.c.b;
      spot[v] = l.spot;
    }
  }
  const bind = new Float32Array(B * 16);
  skel.world.forEach((m, i) => bind.set(m.elements, i * 16));
  return {
    data: { positions: shaded.positions, normals: shaded.normals, ao: shaded.ao, indices: shaded.indices, tint, spot, joints, weights, bind },
    primitives: countPrimitives(sdf),
    gpuMs: r.gpuMs,
    mcTriangles: r.tris.length / 3,
    grid,
  };
}

/* Serialisation for the OPFS cache. */
const SKIN_MAGIC = 0x534b4e31; // 'SKN1'
export function packSkinned(d: SkinnedData): ArrayBuffer {
  const parts: ArrayBufferView[] = [d.positions, d.normals, d.ao, d.indices, d.tint, d.spot, d.joints, d.weights, d.bind];
  const pad = (n: number): number => (n + 3) & ~3;
  const headBytes = (2 + parts.length) * 4;
  const out = new Uint8Array(headBytes + parts.reduce((s, p) => s + pad(p.byteLength), 0));
  const head = new Uint32Array(out.buffer, 0, 2 + parts.length);
  head[0] = SKIN_MAGIC; head[1] = parts.length;
  parts.forEach((p, i) => { head[2 + i] = p.byteLength; });
  let o = headBytes;
  for (const p of parts) { out.set(new Uint8Array(p.buffer, p.byteOffset, p.byteLength), o); o += pad(p.byteLength); }
  return out.buffer;
}
export function unpackSkinned(buf: ArrayBuffer): SkinnedData {
  const h = new Uint32Array(buf, 0, 2);
  if (h[0] !== SKIN_MAGIC) throw new Error('unpackSkinned: not a skinned mesh entry');
  const count = h[1]!;
  const sizes = new Uint32Array(buf, 8, count);
  let o = 8 + count * 4;
  const v: ArrayBuffer[] = [];
  for (let i = 0; i < count; i++) { v.push(buf.slice(o, o + sizes[i]!)); o += (sizes[i]! + 3) & ~3; }
  const g = (i: number): ArrayBuffer => v[i] as ArrayBuffer;
  return {
    positions: new Float32Array(g(0)), normals: new Float32Array(g(1)), ao: new Float32Array(g(2)), indices: new Uint32Array(g(3)),
    tint: new Float32Array(g(4)), spot: new Float32Array(g(5)), joints: new Uint16Array(g(6)), weights: new Float32Array(g(7)), bind: new Float32Array(g(8)),
  };
}

/** Ink material for a skinned body: per-vertex tint shaded by baked occlusion, and spot blacks. */
export function bodyMaterial(): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ roughness: 0.85, metalness: 0 });
  const ao = tslAttribute('ao', 'float');
  m.colorNode = tslAttribute('tint', 'vec3').mul(tslMix(tslFloat(0.55), tslFloat(1), tslSmoothstep(0.2, 0.9, ao)));
  spotBlack(m, tslAttribute('spot', 'float'));
  return m;
}

/** A mesh deformed on the CPU by dual-quaternion skinning from a skeleton. Its contour hull
    (added by addContourHull, now or later) is rebound to the same live vertex buffers. */
export class SkinnedBody {
  readonly mesh: Mesh;
  readonly data: SkinnedData;
  private readonly bindInv: Matrix4[];
  private readonly pos: BufferAttribute;
  private readonly nrm: BufferAttribute;
  private readonly dq: Float32Array;
  private readonly hullGeometry: BufferGeometry;

  constructor(data: SkinnedData, material: MeshStandardNodeMaterial, name: string, boundsRadius: number) {
    this.data = data;
    const B = data.bind.length / 16;
    this.bindInv = Array.from({ length: B }, (_, i) => new Matrix4().fromArray(data.bind, i * 16).invert());
    this.dq = new Float32Array(B * 8);
    const g = new BufferGeometry();
    this.pos = new BufferAttribute(data.positions.slice(), 3);
    this.nrm = new BufferAttribute(data.normals.slice(), 3);
    this.pos.setUsage(DynamicDrawUsage);
    this.nrm.setUsage(DynamicDrawUsage);
    g.setAttribute('position', this.pos);
    g.setAttribute('normal', this.nrm);
    g.setAttribute('ao', new BufferAttribute(data.ao, 1));
    g.setAttribute('tint', new BufferAttribute(data.tint, 3));
    g.setAttribute('spot', new BufferAttribute(data.spot, 1));
    g.setIndex(new BufferAttribute(data.indices, 1));
    g.boundingSphere = new Sphere(new Vector3(), boundsRadius);
    this.mesh = new Mesh(g, material);
    this.mesh.name = name;
    this.mesh.castShadow = true;
    this.mesh.receiveShadow = true;
    this.hullGeometry = new BufferGeometry();
    this.hullGeometry.setAttribute('position', this.pos);
    this.hullGeometry.setAttribute('normal', this.nrm);
    this.hullGeometry.setIndex(new BufferAttribute(data.indices, 1));
    this.hullGeometry.boundingSphere = g.boundingSphere;
  }

  /** Deforms the mesh to the skeleton's current pose (after skel.fk()). */
  skin(skel: Skeleton): void {
    const B = this.bindInv.length, dq = this.dq;
    const q = new Quaternion(), t = new Vector3(), s = new Vector3();
    for (let b = 0; b < B; b++) {
      tmpM.multiplyMatrices(skel.world[b]!, this.bindInv[b]!);
      tmpM.decompose(t, q, s);
      const o = b * 8;
      dq[o] = q.x; dq[o + 1] = q.y; dq[o + 2] = q.z; dq[o + 3] = q.w;
      /* dual part = 0.5 * (t, 0) * q */
      dq[o + 4] = 0.5 * (t.x * q.w + t.y * q.z - t.z * q.y);
      dq[o + 5] = 0.5 * (-t.x * q.z + t.y * q.w + t.z * q.x);
      dq[o + 6] = 0.5 * (t.x * q.y - t.y * q.x + t.z * q.w);
      dq[o + 7] = -0.5 * (t.x * q.x + t.y * q.y + t.z * q.z);
    }
    const { joints, weights, positions, normals } = this.data;
    const outP = this.pos.array as Float32Array, outN = this.nrm.array as Float32Array;
    const M = SKIN.maxInfluences;
    const n = positions.length / 3;
    for (let v = 0; v < n; v++) {
      let bx = 0, by = 0, bz = 0, bw = 0, ex = 0, ey = 0, ez = 0, ew = 0;
      const j0 = joints[v * M]! * 8;
      for (let k = 0; k < M; k++) {
        const w = weights[v * M + k]!;
        if (w <= 0) continue;
        const o = joints[v * M + k]! * 8;
        const sw = dq[o]! * dq[j0]! + dq[o + 1]! * dq[j0 + 1]! + dq[o + 2]! * dq[j0 + 2]! + dq[o + 3]! * dq[j0 + 3]! < 0 ? -w : w;
        bx += sw * dq[o]!; by += sw * dq[o + 1]!; bz += sw * dq[o + 2]!; bw += sw * dq[o + 3]!;
        ex += sw * dq[o + 4]!; ey += sw * dq[o + 5]!; ez += sw * dq[o + 6]!; ew += sw * dq[o + 7]!;
      }
      const len = Math.hypot(bx, by, bz, bw) || 1;
      bx /= len; by /= len; bz /= len; bw /= len; ex /= len; ey /= len; ez /= len; ew /= len;
      /* Translation from the dual part: 2 (bw e - ew b + b × e). */
      const tx = 2 * (bw * ex - ew * bx + by * ez - bz * ey);
      const ty = 2 * (bw * ey - ew * by + bz * ex - bx * ez);
      const tz = 2 * (bw * ez - ew * bz + bx * ey - by * ex);
      for (let pass = 0; pass < 2; pass++) {
        const src = pass === 0 ? positions : normals, dst = pass === 0 ? outP : outN;
        const px = src[v * 3]!, py = src[v * 3 + 1]!, pz = src[v * 3 + 2]!;
        /* Rotation by the real part: p + 2 b × (b × p + bw p). */
        const cx = by * pz - bz * py + bw * px, cy = bz * px - bx * pz + bw * py, cz = bx * py - by * px + bw * pz;
        let rx = px + 2 * (by * cz - bz * cy), ry = py + 2 * (bz * cx - bx * cz), rz = pz + 2 * (bx * cy - by * cx);
        if (pass === 0) { rx += tx; ry += ty; rz += tz; }
        dst[v * 3] = rx; dst[v * 3 + 1] = ry; dst[v * 3 + 2] = rz;
      }
    }
    this.pos.needsUpdate = true;
    this.nrm.needsUpdate = true;
    this.syncHulls();
  }

  /** Points any contour hull under the mesh at the live (skinned) vertex buffers. */
  syncHulls(): void {
    for (const c of this.mesh.children) {
      const h = c as Mesh;
      if (h.userData.inkHull && h.geometry !== this.hullGeometry) h.geometry = this.hullGeometry;
    }
  }

  /** Current (skinned) position of vertex v, in the body's space. */
  vertex(v: number, out = new Vector3()): Vector3 {
    const a = this.pos.array as Float32Array;
    return out.set(a[v * 3]!, a[v * 3 + 1]!, a[v * 3 + 2]!);
  }
}

/* ---------- Tess Harlan ---------- */

export const TESS_POSES = ['slumped-reaching', 'standing-helped', 'left-behind'] as const;
export type TessPose = (typeof TESS_POSES)[number];

/** Tess's skeleton, standing at rest, facing +z, feet on y = 0. Her left is +x. */
export function tessSkeleton(): Skeleton {
  const T = TESS;
  return new Skeleton([
    { name: 'pelvis', parent: null, offset: [0, 0, 0] },
    { name: 'spine', parent: 'pelvis', offset: [0, T.spineY, 0] },
    { name: 'chest', parent: 'spine', offset: [0, T.chestY, 0] },
    { name: 'neck', parent: 'chest', offset: [0, T.neckY, -0.01] },
    { name: 'head', parent: 'neck', offset: [0, T.headBoneY, 0.01], tail: [0, 0.2, 0.06] },
    ...(['R', 'L'] as const).flatMap((s): BoneDef[] => {
      const x = s === 'L' ? 1 : -1;
      return [
        { name: `upperArm${s}`, parent: 'chest', offset: [x * T.shoulderX, T.shoulderY, -0.01] },
        { name: `forearm${s}`, parent: `upperArm${s}`, offset: [0, -T.upperArmM, 0] },
        { name: `hand${s}`, parent: `forearm${s}`, offset: [0, -T.forearmM, 0], tail: [0, -0.19, 0] },
        { name: `thigh${s}`, parent: 'pelvis', offset: [x * T.hipX, T.hipY, 0] },
        { name: `shin${s}`, parent: `thigh${s}`, offset: [0, -T.thighM, 0] },
        { name: `foot${s}`, parent: `shin${s}`, offset: [0, -T.shinM, 0], tail: [0, -0.07, 0.21] },
      ];
    }),
  ]);
}

/** A hand in its bone's frame (resting along -y, palm toward +z). `side` 1 is her left hand.
    `curl` bends the fingers toward the palm. */
function tessHand(side: 1 | -1, curl: number): Sdf {
  const parts: Sdf[] = [at([0, -0.048, 0], roundBox([0.078, 0.094, 0.028], 0.012))];
  for (let i = 0; i < 4; i++) {
    const x = side * (i - 1.5) * 0.019;
    const len = [0.07, 0.078, 0.074, 0.06][i] as number;
    parts.push(capsule([x, -0.092, 0.002], [x * 1.08, -0.092 - len * Math.cos(curl), 0.002 + len * Math.sin(curl)], 0.0098, 0.0085));
  }
  parts.push(capsule([-side * 0.036, -0.02, 0.012], [-side * 0.052, -0.07, 0.034], 0.0115, 0.0095));
  return union(0.011, ...parts);
}

export function tessParts(): PartDef[] {
  const T = TESS;
  const parts: PartDef[] = [
    { bone: 'pelvis', layer: 0, tag: 'trousers', sdf: at([0, -0.02, -0.01], ellipsoid([0.165, 0.115, 0.12])) },
    { bone: 'spine', layer: 0, tag: 'jacket', sdf: at([0, 0.06, 0.005], ellipsoid([0.15, 0.1, 0.11])) },
    /* The jacket's hem stands off the hips. */
    { bone: 'spine', layer: 0, tag: 'jacketDark', sdf: at([0, -0.045, 0], ellipsoid([0.178, 0.045, 0.135])) },
    { bone: 'chest', layer: 0, tag: 'jacket', sdf: at([0, 0.14, 0], roundBox([0.33, 0.27, 0.2], 0.085)) },
    ...[1, -1].map((x): PartDef => ({ bone: 'chest', layer: 0, tag: 'jacket', sdf: at([x * 0.155, 0.24, -0.008], ellipsoid([0.07, 0.058, 0.078])) })),
    /* Collar: two flaps standing round the neck. */
    ...[1, -1].map((x): PartDef => ({ bone: 'chest', layer: 1, tag: 'jacketDark', sdf: capsule([x * 0.072, 0.292, -0.03], [x * 0.03, 0.268, 0.072], 0.017, 0.012) })),
    { bone: 'chest', layer: 2, tag: 'jacketDark', sdf: capsule([0, 0.01, 0.106], [0, 0.262, 0.094], 0.0065) },
    /* Lanyard and badge (§7). */
    ...[1, -1].map((x): PartDef => ({ bone: 'chest', layer: 2, tag: 'lanyard', sdf: capsule([x * 0.05, 0.282, 0.05], [x * 0.006, 0.112, 0.112], 0.0042) })),
    { bone: 'chest', layer: 2, tag: 'badge', sdf: at([0, 0.07, 0.116], roundBox([0.056, 0.078, 0.007], 0.003), quatFromEuler(-0.12, 0, 0.06)) },
    { bone: 'neck', layer: 1, tag: 'skin', sdf: capsule([0, -0.02, 0], [0, 0.1, 0.012], 0.047) },
  ];
  for (const s of ['R', 'L'] as const) {
    const x: 1 | -1 = s === 'L' ? 1 : -1;
    parts.push({ bone: `upperArm${s}`, layer: 1, tag: 'jacket', sdf: capsule([0, 0.01, 0], [0, -T.upperArmM + 0.01, 0], 0.058, 0.05) });
    if (s === 'R') {
      parts.push({ bone: 'forearmR', layer: 1, tag: 'jacket', sdf: capsule([0, 0, 0], [0, -T.forearmM + 0.035, 0], 0.05, 0.044) });
      parts.push({ bone: 'forearmR', layer: 2, tag: 'jacketDark', sdf: capsule([0, -T.forearmM + 0.05, 0], [0, -T.forearmM + 0.018, 0], 0.047) });
    } else {
      /* Left forearm (§7 "bandaged left forearm"): the sleeve rolled to the elbow, bare skin,
         and a bandage whose wraps stand proud. */
      parts.push({ bone: 'forearmL', layer: 1, tag: 'jacketDark', sdf: capsule([0, 0.005, 0], [0, -0.05, 0], 0.06, 0.056) });
      parts.push({ bone: 'forearmL', layer: 1, tag: 'skin', sdf: capsule([0, 0, 0], [0, -T.forearmM + 0.01, 0], 0.041, 0.031) });
      parts.push({ bone: 'forearmL', layer: 2, tag: 'bandage', sdf: folds(T.bandageWrapM, 3, T.bandageWrapsPerM, WORLD_SEED + 7, capsule([0, -0.07, 0], [0, -0.2, 0], 0.044, 0.038)) });
    }
    parts.push({ bone: `hand${s}`, layer: 2, tag: 'skin', sdf: tessHand(x, s === 'R' ? 0.25 : 0.55) });
    parts.push({ bone: `thigh${s}`, layer: 0, tag: 'trousers', sdf: capsule([0, 0, 0], [0, -T.thighM, 0.005], 0.082, 0.06) });
    /* Shin and boot shaft are one capsule: the boot starts 14 cm above the ankle. */
    parts.push({ bone: `shin${s}`, layer: 1, tag: (_x, y) => (y < -T.shinM + 0.14 ? 'boot' : 'trousers'), sdf: capsule([0, 0, 0], [0, -T.shinM + 0.02, 0], 0.058, 0.05) });
    parts.push({ bone: `foot${s}`, layer: 1, tag: 'boot', sdf: at([0, -0.045, 0.06], roundBox([0.1, 0.085, 0.275], 0.036)) });
  }
  return parts;
}

interface TessArm { wrist: Vec3; pole: Vec3; hand: Vec3 }
interface TessPoseDef {
  root: Vec3;
  rot: Partial<Record<string, Vec3>>;
  /** Wrist targets in body space, the elbow pole, and the wrist's own rotation (XYZ). */
  armR: TessArm;
  armL: TessArm;
  pack: 'ground' | 'back';
}

/** The three poses of §13 beat 4 and its outcomes. Body space: Tess faces +z, the gate post is
    behind her at -z. Angles in radians (XYZ), positions in metres. */
export const TESS_POSE_DEFS: Record<TessPose, TessPoseDef> = {
  /* Slumped against the post, the hurt left leg out straight, the right knee up, the right hand
     held out to whoever has the light. */
  'slumped-reaching': {
    root: [0, 0.13, 0],
    rot: {
      pelvis: [-0.42, 0.08, 0.04], spine: [0.08, 0, 0], chest: [0.16, -0.12, 0.03], neck: [0.12, 0.05, 0], head: [-0.32, 0.12, 0.05],
      thighL: [-1.18, 0.12, 0.12], shinL: [0.1, 0, 0], footL: [-0.15, 0, 0],
      thighR: [-1.62, -0.22, -0.2], shinR: [1.95, 0, 0], footR: [-0.25, 0, 0],
    },
    armR: { wrist: [-0.12, 0.64, 0.4], pole: [-0.6, -1, -0.3], hand: [-0.6, 0.2, -1.2] },
    armL: { wrist: [0.02, 0.3, 0.24], pole: [1, -0.4, -0.4], hand: [0.2, 0.9, 0.4] },
    pack: 'ground',
  },
  /* Up on her good leg, the right arm over Maren's shoulders (Maren stands at her right, -x),
     the bandaged arm held to her chest, the hurt foot off the ground. */
  'standing-helped': {
    root: [0, TESS.pelvisY - 0.02, 0],
    rot: {
      pelvis: [0.04, 0.05, -0.07], spine: [0.1, 0, 0.05], chest: [0.08, 0.1, 0.1], neck: [0.15, 0, -0.05], head: [0.28, 0.12, 0],
      thighL: [-0.38, 0, 0.06], shinL: [0.75, 0, 0], footL: [0.3, 0, 0],
      thighR: [0.04, 0, -0.02], shinR: [0.06, 0, 0], footR: [-0.05, 0, 0],
    },
    armR: { wrist: [-0.52, 1.36, 0.08], pole: [0, -1, -0.6], hand: [0, 0, -1.4] },
    armL: { wrist: [0, 1.12, 0.19], pole: [1, -0.5, -0.4], hand: [0.3, 1.2, 0.2] },
    pack: 'back',
  },
  /* Left behind: curled up at the post, knees drawn in, arms round them, head down. */
  'left-behind': {
    root: [0, 0.13, 0],
    rot: {
      pelvis: [-0.18, 0, 0], spine: [0.32, 0, 0], chest: [0.36, 0, 0.02], neck: [0.32, 0, 0], head: [0.42, 0.1, 0.12],
      thighL: [-1.72, 0.1, 0.1], shinL: [1.6, 0, 0], footL: [-0.1, 0, 0],
      thighR: [-2.02, -0.12, -0.14], shinR: [2.3, 0, 0], footR: [-0.3, 0, 0],
    },
    armR: { wrist: [0.06, 0.44, 0.4], pole: [-1, -0.2, 0.2], hand: [0, 1.4, 0.4] },
    armL: { wrist: [-0.07, 0.42, 0.38], pole: [1, -0.2, 0.2], hand: [0, -1.4, -0.4] },
    pack: 'ground',
  },
};

/** Poses the skeleton (no breath): rotations, then both arms by IK, then the wrists. */
export function poseTess(skel: Skeleton, name: TessPose): void {
  const def = TESS_POSE_DEFS[name];
  skel.rootPos.set(...def.root);
  for (let i = 0; i < skel.count; i++) {
    const r = def.rot[skel.defs[i]!.name];
    if (r) skel.local[i]!.setFromEuler(new Euler(r[0], r[1], r[2]));
    else skel.local[i]!.identity();
  }
  skel.fk();
  for (const [s, arm] of [['R', def.armR], ['L', def.armL]] as const) {
    solveLimb(skel, skel.idx(`upperArm${s}`), new Vector3(...arm.wrist), new Vector3(...arm.pole), TESS.upperArmM, TESS.forearmM);
    skel.local[skel.idx(`hand${s}`)]!.setFromEuler(new Euler(...arm.hand));
  }
  skel.fk();
}

const TESS_LOOK: Record<string, SurfaceLook> = {
  jacket: { colour: TESS.colours.jacket, spot: 0 },
  jacketDark: { colour: TESS.colours.jacketDark, spot: 0 },
  trousers: { colour: TESS.colours.trousers, spot: 0 },
  skin: { colour: TESS.colours.skin, spot: 0 },
  bandage: { colour: TESS.colours.bandage, spot: 0 },
  blood: { colour: TESS.colours.blood, spot: 1 },
  boot: { colour: TESS.colours.boot, spot: 1 },
  badge: { colour: TESS.colours.badge, spot: 0 },
  lanyard: { colour: TESS.colours.lanyard, spot: TESS.lanyardSpot },
};

/** True where the bandage is soaked through (§13 "bleeding"): a ragged blot on the forearm's
    outer face, drawn as spot black. `local` is in the left forearm's frame. */
export function tessBloodAt(local: Vector3): boolean {
  const [cx, cy, cz] = TESS.bloodCentre;
  const dz = local.z - cz;
  const d = Math.hypot(local.x - cx, (local.y - cy) * 0.8, dz > 0 ? dz * 0.3 : dz * 1.4);
  const ragged = 1 + TESS.bloodRaggedness * valueNoise2(Math.atan2(local.x, local.z) * 2.2, local.y * 60, WORLD_SEED + 3);
  return d < TESS.bloodRadiusM * ragged;
}

/** Meshes Tess's body in one pose. */
export async function tessBodyData(pose: TessPose, mesher: Mesher): Promise<{ data: SkinnedData; primitives: number; gpuMs: number; mcTriangles: number; grid: Grid }> {
  const skel = tessSkeleton();
  poseTess(skel, pose);
  return meshSkinned(skel, tessParts(), {
    k: [TESS.smoothK, TESS.limbK, TESS.detailK],
    grid: (s) => gridBudget(s.extentPoints(), TESS.gridMarginM, TESS.gridCells),
    triangles: TESS.bodyTriangles,
    ao: TESS.aoDistances,
    look: (tag) => TESS_LOOK[tag] ?? TESS_LOOK.jacket!,
    mesher,
    retag: (tag, bone, local) => (tag === 'bandage' && bone === 'forearmL' && tessBloodAt(local) ? 'blood' : tag),
  });
}

export interface TessReport {
  primitives: number;
  bodyTriangles: Record<TessPose, number>;
  headTriangles: number;
  /** The body on screen plus the head. */
  triangles: number;
  cached: boolean;
  gpuMs: number;
  totalMs: number;
}

const smooth01 = (x: number): number => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/** Tess in the scene: three posed bodies (one shown at a time), her head for lip sync, anchors
    for Maren's hands and the pack, and a procedural idle. Animated on ones (§5: humans move
    smoothly). */
export class Tess {
  readonly root = new Group();
  readonly head: Head | null;
  /** Her right palm: where Maren takes her hand. */
  readonly handAnchor = new Object3D();
  /** Where her pack stands (seated) or rides (standing). */
  readonly packAnchor = new Object3D();
  readonly skeleton = tessSkeleton();
  readonly bodies: Record<TessPose, SkinnedBody>;
  readonly report: TessReport;
  private readonly poses: Record<TessPose, PoseState>;
  private from: PoseState;
  private current: TessPose = 'slumped-reaching';
  private shown: TessPose = 'slumped-reaching';
  private blendT = 1;
  private blendS = 0;
  private timeS = 0;
  private gaitPhase = 0;
  private gaitSpeed = 0;
  private reach: Vector3 | null = null;
  private reachW = 0;
  private look: Vector3 | null = null;
  private lookW = 0;
  private readonly blended: PoseState;
  private readonly sway: ValueNoise1D;
  private packOnBack = 0;

  constructor(datas: Record<TessPose, SkinnedData>, head: Head | null, report: Omit<TessReport, 'triangles'>) {
    this.head = head;
    this.root.name = 'tess';
    let radius = 0;
    for (const d of Object.values(datas)) for (let i = 0; i < d.positions.length; i += 3) radius = Math.max(radius, Math.hypot(d.positions[i]!, d.positions[i + 1]!, d.positions[i + 2]!));
    const mat = bodyMaterial();
    this.bodies = Object.fromEntries(TESS_POSES.map((p) => {
      const b = new SkinnedBody(datas[p], mat, `tess-${p}`, radius + TESS.boundsMarginM);
      b.mesh.userData.inkWeight = TESS.contourWeight;
      b.mesh.visible = false;
      this.root.add(b.mesh);
      return [p, b];
    })) as Record<TessPose, SkinnedBody>;
    this.poses = Object.fromEntries(TESS_POSES.map((p) => {
      const s = tessSkeleton();
      poseTess(s, p);
      return [p, s.snapshot()];
    })) as Record<TessPose, PoseState>;
    this.from = this.poses[this.current];
    this.blended = this.skeleton.snapshot();
    this.sway = new ValueNoise1D(stream('tess-sway'), 64);
    if (head) {
      head.group.name = 'tess-head';
      this.root.add(head.group);
    }
    this.handAnchor.name = 'tess-hand';
    this.packAnchor.name = 'tess-pack';
    this.root.add(this.handAnchor, this.packAnchor);
    this.report = { ...report, triangles: report.bodyTriangles[this.current] + report.headTriangles };
    this.bodies[this.current].mesh.visible = true;
    this.update(0);
  }

  get pose(): TessPose { return this.current; }
  /** True while a transition is running. */
  get moving(): boolean { return this.blendT < 1; }

  /** Moves to a pose over `transitionS` seconds (0: at once), eased in and out. */
  setPose(name: TessPose, transitionS = 0): void {
    if (name === this.current && this.blendT >= 1) return;
    this.from = { root: this.blended.root.clone(), rot: this.blended.rot.map((q) => q.clone()) };
    this.current = name;
    this.blendS = Math.max(0, transitionS);
    this.blendT = this.blendS > 0 ? 0 : 1;
    this.report.triangles = this.report.bodyTriangles[name] + this.report.headTriangles;
  }

  /** Her right hand follows a point (world space), e.g. Maren's hand; null lets go. Only while
      slumped-reaching. */
  setReachTarget(world: Vector3 | null): void { this.reach = world ? world.clone() : null; }
  /** Her head turns toward a point (world space); null looks ahead. */
  setLookTarget(world: Vector3 | null): void { this.look = world ? world.clone() : null; }
  /** Walking speed while standing-helped (the limp, §7); 0 stands. */
  setGait(speedMps: number): void { this.gaitSpeed = Math.max(0, speedMps); }

  update(dt: number): void {
    this.timeS += dt;
    const skel = this.skeleton;
    if (this.blendT < 1) this.blendT = Math.min(1, this.blendT + dt / Math.max(1e-6, this.blendS));
    blendPose(this.from, this.poses[this.current], smooth01(this.blendT), this.blended);
    skel.apply(this.blended);
    this.applyIdle(dt);
    skel.fk();
    this.applyLiveTargets(dt);
    /* The pose's own mesh once the transition is done; until then the one we came from. */
    const want: TessPose = this.blendT >= 1 ? this.current : this.shown;
    if (want !== this.shown) {
      this.bodies[this.shown].mesh.visible = false;
      this.bodies[want].mesh.visible = true;
      this.shown = want;
    }
    this.bodies[this.shown].skin(skel);
    this.placeAnchors(dt);
  }

  private rot(name: string, x: number, y: number, z: number): void {
    this.skeleton.local[this.skeleton.idx(name)]!.multiply(tmpQ2.setFromEuler(new Euler(x, y, z)));
  }

  /** Breath, sway and the limp, added on top of the pose. */
  private applyIdle(dt: number): void {
    const T = TESS, t = this.timeS;
    const breath = Math.sin(2 * Math.PI * T.breathHz * t);
    this.rot('chest', -T.breathChestRad * breath, 0, 0);
    this.rot('neck', T.breathChestRad * 0.6 * breath, 0, 0);
    this.rot('upperArmL', 0, 0, T.breathShoulderRad * breath);
    const s = (this.sway.sample(t * T.swayHz * 8) - 0.5) * 2;
    this.rot('spine', 0, s * T.swayRad, s * T.swayRad * 0.6);
    this.rot('head', s * T.swayRad * 0.8, -s * T.swayRad, 0);
    if (this.current === 'standing-helped' && this.blendT >= 1 && this.gaitSpeed > 0) {
      this.gaitPhase += (this.gaitSpeed / T.limpStrideM) * Math.PI * dt;
      const ph = this.gaitPhase;
      /* The good leg takes the long step; the hurt one swings short and lands soft. */
      this.rot('thighR', -T.limpGoodSwingRad * Math.sin(ph), 0, 0);
      this.rot('shinR', T.limpGoodSwingRad * 1.3 * Math.max(0, Math.sin(ph + 0.8)), 0, 0);
      this.rot('thighL', T.limpBadSwingRad * Math.sin(ph), 0, 0);
      this.rot('pelvis', 0, 0, T.limpRollRad * Math.sin(ph));
      this.skeleton.rootPos.y -= T.limpDip * Math.max(0, -Math.sin(ph));
    }
  }

  private applyLiveTargets(dt: number): void {
    const skel = this.skeleton;
    this.root.updateWorldMatrix(true, false);
    const inv = new Matrix4().copy(this.root.matrixWorld).invert();
    const follow = dt > 0 ? 1 - Math.exp(-TESS.reachRate * dt) : 1;
    this.reachW += ((this.reach && this.current === 'slumped-reaching' && this.blendT >= 1 ? 1 : 0) - this.reachW) * follow;
    if (this.reach && this.reachW > 0.001) {
      const def = TESS_POSE_DEFS[this.current];
      const want = this.reach.clone().applyMatrix4(inv);
      /* The palm, not the wrist, goes to the target. */
      const palm = new Vector3(0, -TESS.palmM, 0).applyQuaternion(skel.quatOf(skel.idx('handR')));
      want.sub(palm);
      solveLimb(skel, skel.idx('upperArmR'), new Vector3(...def.armR.wrist).lerp(want, this.reachW), new Vector3(...def.armR.pole), TESS.upperArmM, TESS.forearmM);
      skel.local[skel.idx('handR')]!.setFromEuler(new Euler(...def.armR.hand));
      skel.fk();
    }
    const lookFollow = dt > 0 ? 1 - Math.exp(-TESS.headTrackRate * dt) : 1;
    this.lookW += ((this.look ? 1 : 0) - this.lookW) * lookFollow;
    if (this.look && this.lookW > 0.001) {
      const hi = skel.idx('head');
      const to = this.look.clone().applyMatrix4(inv).sub(skel.headOf(hi)).normalize();
      const headQ = skel.quatOf(hi);
      const fwd = new Vector3(0, 0, 1).applyQuaternion(headQ);
      const turn = new Quaternion().setFromUnitVectors(fwd, to);
      const angle = 2 * Math.acos(Math.min(1, Math.abs(turn.w)));
      const limit = angle > TESS.headTrackRad ? TESS.headTrackRad / angle : 1;
      const partial = new Quaternion().slerp(turn, limit * this.lookW);
      skel.local[hi]!.copy(skel.quatOf(skel.parent[hi]!).invert().multiply(partial.multiply(headQ)));
      skel.fk();
    }
  }

  private placeAnchors(dt: number): void {
    const skel = this.skeleton;
    const hr = skel.idx('handR');
    skel.pointIn(hr, [0, -TESS.palmM, TESS.palmFrontM], this.handAnchor.position);
    skel.quatOf(hr, this.handAnchor.quaternion);
    const wantBack = TESS_POSE_DEFS[this.current].pack === 'back' && this.blendT >= 1 ? 1 : 0;
    this.packOnBack = dt > 0 ? this.packOnBack + (wantBack - this.packOnBack) * Math.min(1, dt * TESS.packShiftRate) : wantBack;
    const ci = skel.idx('chest');
    const ground = new Vector3(...TESS.packGround);
    const back = skel.pointIn(ci, TESS.packBack);
    this.packAnchor.position.lerpVectors(ground, back, this.packOnBack);
    this.packAnchor.quaternion.slerpQuaternions(new Quaternion().setFromEuler(new Euler(0, TESS.packGroundYaw, 0)), skel.quatOf(ci), this.packOnBack);
    if (this.head) {
      const hi = skel.idx('head');
      skel.pointIn(hi, TESS.headOffset, this.head.group.position);
      skel.quatOf(hi, this.head.group.quaternion);
    }
  }
}

/** Builds Tess: three posed bodies meshed on the GPU (cached in OPFS) and her face. Her contour
    hulls are added here, so the caller should not add them again. */
export async function buildTess(renderer: WebGPURenderer, opts: { cache?: GeneratorCache; mesher?: Mesher; withHead?: boolean; packed?: (pose: TessPose) => Promise<ArrayBuffer> } = {}): Promise<Tess> {
  const t0 = performance.now();
  const cache = opts.cache ?? new GeneratorCache(await opfsStore());
  const mesher = opts.mesher ?? gpuBodyMesher(renderer);
  let gpuMs = 0, cachedAll = true;
  const datas = {} as Record<TessPose, SkinnedData>;
  for (const pose of TESS_POSES) {
    const { data, cached } = await cache.getOrBuild(`characters-tess-${pose}`, VERSION, { pose, tess: TESS, skin: SKIN, def: TESS_POSE_DEFS[pose] }, async () => {
      if (opts.packed) return opts.packed(pose);
      const r = await tessBodyData(pose, mesher);
      gpuMs += r.gpuMs;
      return packSkinned(r.data);
    });
    cachedAll &&= cached;
    datas[pose] = unpackSkinned(data);
  }
  const head = opts.withHead === false ? null : await buildHead(renderer, 'tess', { cache });
  const tess = new Tess(datas, head, {
    primitives: tessPrimitives(),
    bodyTriangles: Object.fromEntries(TESS_POSES.map((p) => [p, datas[p].indices.length / 3])) as Record<TessPose, number>,
    headTriangles: head ? head.report.triangles : 0,
    cached: cachedAll,
    gpuMs,
    totalMs: performance.now() - t0,
  });
  addContourHull(tess.root);
  for (const b of Object.values(tess.bodies)) b.syncHulls();
  tess.update(0);
  return tess;
}

/** SDF primitives in Tess's body (§12 "20 to 40 SDF primitives per body"). */
export function tessPrimitives(): number {
  const skel = tessSkeleton();
  skel.fk();
  return countPrimitives(bodyField(placeParts(skel, tessParts()), [0, 0, 0]));
}

/* ---------- Tess's pack ---------- */

/** A full hiking pack standing on its base, back panel toward -z (§13 "with a full pack"):
    main bag, lid, front pocket, a bedroll under the lid, shoulder straps, and the water bottle
    in the side pocket (§14 "That's all the water I've got"). */
export function tessPackSdf(): { sdf: Sdf; tagAt: (x: number, y: number, z: number) => string } {
  const bag = union(0.03,
    at([0, 0.29, 0], roundBox([0.32, 0.54, 0.22], 0.07)),
    at([0, 0.58, 0.005], ellipsoid([0.17, 0.06, 0.125])),
    at([0, 0.2, 0.12], roundBox([0.22, 0.24, 0.07], 0.03)));
  const roll = capsule([-0.2, 0.66, -0.005], [0.2, 0.66, -0.005], 0.055);
  const straps = union(0.004,
    capsule([-0.08, 0.5, -0.12], [-0.1, 0.12, -0.13], 0.012),
    capsule([0.08, 0.5, -0.12], [0.1, 0.12, -0.13], 0.012),
    capsule([-0.2, 0.66, 0.05], [0.2, 0.66, 0.05], 0.008));
  const bottle = union(0.01, capsule([0.2, 0.08, 0.02], [0.2, 0.3, 0.02], 0.036), capsule([0.2, 0.3, 0.02], [0.2, 0.34, 0.02], 0.016));
  const zip = at([0, 0.2, 0.155], roundBox([0.18, 0.005, 0.02], 0.002));
  const sdf = union(0.006, subtract(0.01, bag, zip), roll, straps, bottle);
  const tagAt = (x: number, y: number, z: number): string => {
    const d: [string, number][] = [['body', evalSdf(bag, x, y, z)], ['roll', evalSdf(roll, x, y, z)], ['strap', evalSdf(straps, x, y, z)], ['bottle', evalSdf(bottle, x, y, z)]];
    d.sort((a, b) => a[1] - b[1]);
    return d[0]![0];
  };
  return { sdf, tagAt };
}

export async function tessPackData(mesher: Mesher): Promise<{ data: SkinnedData; primitives: number }> {
  const skel = new Skeleton([{ name: 'pack', parent: null, offset: [0, 0, 0], tail: [0, 0.75, 0] }]);
  const { sdf, tagAt } = tessPackSdf();
  const r = await meshSkinned(skel, [{ bone: 'pack', layer: 0, tag: tagAt, sdf }], {
    k: [0, 0, 0],
    grid: (s) => gridAround(s.extentPoints(), TESS_PACK.gridMarginM, TESS_PACK.gridCells),
    triangles: TESS_PACK.triangles,
    ao: TESS.aoDistances,
    look: (tag) => ({ colour: (TESS_PACK.colours as Record<string, string>)[tag] ?? TESS_PACK.colours.body, spot: tag === 'strap' ? 1 : 0 }),
    mesher,
  });
  return { data: r.data, primitives: r.primitives };
}

/** Tess's pack as a mesh with its contour hull (origin on its base, straps toward -z). */
export async function buildTessPack(renderer: WebGPURenderer, opts: { cache?: GeneratorCache; mesher?: Mesher } = {}): Promise<Mesh> {
  const cache = opts.cache ?? new GeneratorCache(await opfsStore());
  const mesher = opts.mesher ?? gpuBodyMesher(renderer);
  const { data } = await cache.getOrBuild('characters-tess-pack', VERSION, { pack: TESS_PACK }, async () => packSkinned((await tessPackData(mesher)).data));
  const d = unpackSkinned(data);
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(d.positions, 3));
  g.setAttribute('normal', new BufferAttribute(d.normals, 3));
  g.setAttribute('ao', new BufferAttribute(d.ao, 1));
  g.setAttribute('tint', new BufferAttribute(d.tint, 3));
  g.setAttribute('spot', new BufferAttribute(d.spot, 1));
  g.setIndex(new BufferAttribute(d.indices, 1));
  g.computeBoundingSphere();
  const mesh = new Mesh(g, bodyMaterial());
  mesh.name = 'tess-pack';
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  addContourHull(mesh);
  return mesh;
}
