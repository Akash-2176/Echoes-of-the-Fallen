/* The Shadow Walker (§7 "Long limbs, no face, pure silhouette, a little too tall for every
   doorway. Instanced, animated on twos. 5k"; §5 motion rule "Shadow Walkers ... animate on twos
   (12 poses a second), which reads as subtly wrong"; §7 Animation "Shadow Walkers pose from
   noise on twos").

   Body: seven rigid parts, each built from SDF primitives with smooth unions (§12) and meshed
   by marching cubes on the CPU, then simplified to its share of the 5 k budget:
     torso    pelvis, a wasp waist, a narrow ribcage, a shoulder bar and a ridge of spine
     head     a long neck and an elongated egg with no face
     upperArm, forearm (with a long four-fingered hand), thigh, shin, foot
   Every limb hangs along -y from its joint, with a ball at the joint, so the rigid parts
   overlap where they meet: drawn as solid ink, the seams never show.

   Rig: forward kinematics for the torso, head and arms; two-bone IK for the legs, with the
   ankles planted on the ground through a gait cycle. Every joint angle carries value noise
   keyed by the walker's seed. Poses are sampled only at 12 Hz and held in between, root
   position included, so the figure moves like stop-motion.

   Drawing: one InstancedMesh per part (seven draw calls for every Walker on screen), black
   and flagged with silhouetteInk, so the ink pass fills the body as a solid silhouette. A
   per-instance presence value dissolves the body with a screen-space dither when it
   despawns. */

import {
  BufferAttribute, BufferGeometry, Group, InstancedBufferAttribute, InstancedMesh, Matrix4, Vector3, Color,
} from 'three';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import { dot, fract, instancedBufferAttribute, screenCoordinate, sin, step, vec2, vec3 } from 'three/tsl';
import { at, capsule, countPrimitives, ellipsoid, quatFromEuler, roundBox, sphere, union, valueNoise2, type Sdf, type Vec3 } from './sdf';
import { fieldCpu, shade, simplify, trianglesCpu, weld, type Grid } from './mesher';
import { GeneratorCache, packMesh, unpackMesh, type PackedMesh } from './opfs-cache';
import { twoBoneIk } from './characters';
import { silhouetteInk } from '../render/ink/gbuffer';
import { WALKER_BODY as B, WALKER_GAIT as G, WORLD_SEED } from '../core/tuning';

/** The pose rate (§5 on twos) and the distance of one full gait cycle, for the AI. */
export const WALKER_POSE_HZ = B.poseHz;
export const WALKER_CYCLE_M = G.cycleM;

export const VERSION = 1;

export const PART_NAMES = ['torso', 'head', 'upperArm', 'forearm', 'thigh', 'shin', 'foot'] as const;
export type PartName = (typeof PART_NAMES)[number];

/** The twelve rigid pieces of one Walker, in pose order, and the part each one draws. */
export const PIECES: ReadonlyArray<{ name: string; part: PartName }> = [
  { name: 'torso', part: 'torso' }, { name: 'head', part: 'head' },
  { name: 'upperArmL', part: 'upperArm' }, { name: 'upperArmR', part: 'upperArm' },
  { name: 'forearmL', part: 'forearm' }, { name: 'forearmR', part: 'forearm' },
  { name: 'thighL', part: 'thigh' }, { name: 'thighR', part: 'thigh' },
  { name: 'shinL', part: 'shin' }, { name: 'shinR', part: 'shin' },
  { name: 'footL', part: 'foot' }, { name: 'footR', part: 'foot' },
];

/* ---------- Body fields ---------- */

/** Each part's field in its joint frame (the joint at the origin, the limb along -y, the
    figure facing +z). */
export function partSdf(part: PartName): Sdf {
  const k = B.smoothK;
  switch (part) {
    case 'torso': {
      const sy = B.shoulderY, sw = B.shoulderHalfWidth;
      return union(k,
        at([0, 0, 0], ellipsoid([0.16, 0.11, 0.115])),
        capsule([0, 0.04, -0.005], [0, 0.3, -0.02], 0.08, 0.095),
        at([0, 0.42, -0.005], ellipsoid([0.18, 0.23, 0.125])),
        capsule([-sw, sy, -0.01], [sw, sy, -0.01], 0.065),
        at([-sw, sy, -0.01], sphere(0.075)),
        at([sw, sy, -0.01], sphere(0.075)),
        /* The spine stands out of the back, so the hunch reads in silhouette. */
        at([0, 0.36, -0.125], ellipsoid([0.04, 0.06, 0.04])),
        at([0, 0.52, -0.125], ellipsoid([0.04, 0.06, 0.04])),
      );
    }
    case 'head':
      return union(k * 1.4,
        capsule([0, 0, 0], [0, 0.17, 0.025], 0.055, 0.044),
        at([0, 0.31, 0.035], ellipsoid([0.095, 0.165, 0.112]), quatFromEuler(0.22, 0, 0)),
        at([0, 0.35, -0.02], ellipsoid([0.08, 0.11, 0.115]), quatFromEuler(-0.5, 0, 0)),
      );
    case 'upperArm':
      return union(k, sphere(0.07), capsule([0, 0, 0], [0, -B.upperArmM, 0], 0.062, 0.046));
    case 'forearm': {
      const f = B.forearmM;
      const fingers: Sdf[] = [-1.5, -0.5, 0.5, 1.5].map((i) => {
        const x = i * 0.026;
        const len = B.fingerM * (1 - Math.abs(i) * 0.12);
        return capsule([x, -f - 0.07, 0], [x * 1.9, -f - 0.07 - len, 0.02], 0.017, 0.012);
      });
      return union(k * 0.6,
        sphere(0.052),
        capsule([0, 0, 0], [0, -f, 0], 0.048, 0.034),
        at([0, -f - 0.04, 0.004], roundBox([0.11, 0.115, 0.038], 0.015)),
        capsule([0, -f - 0.02, 0.025], [0, -f - 0.12, 0.08], 0.018, 0.013),
        ...fingers,
      );
    }
    case 'thigh':
      return union(k, sphere(0.09), capsule([0, 0, 0], [0, -B.thighM, 0], 0.088, 0.058));
    case 'shin':
      return capsule([0, 0, 0], [0, -B.shinM, 0], 0.06, 0.034);
    case 'foot':
      return capsule([0, -0.012, -0.05], [0, -B.ankleM + 0.022, B.footM], 0.045, 0.022);
  }
}

/** A grid around a part's bounds, with cubic cells of WALKER_BODY.cellM. */
export function partGrid(part: PartName): Grid {
  const m = 0.03;
  const box: Record<PartName, [Vec3, Vec3]> = {
    torso: [[-B.shoulderHalfWidth - 0.1, -0.14, -0.2], [B.shoulderHalfWidth + 0.1, B.shoulderY + 0.1, 0.16]],
    head: [[-0.12, -0.07, -0.16], [0.12, 0.5, 0.18]],
    upperArm: [[-0.08, -B.upperArmM - 0.06, -0.08], [0.08, 0.08, 0.08]],
    forearm: [[-0.11, -B.forearmM - 0.13 - B.fingerM, -0.06], [0.11, 0.06, 0.12]],
    thigh: [[-0.1, -B.thighM - 0.07, -0.1], [0.1, 0.1, 0.1]],
    shin: [[-0.07, -B.shinM - 0.05, -0.07], [0.07, 0.07, 0.07]],
    foot: [[-0.05, -B.ankleM - 0.02, -0.1], [0.05, 0.05, B.footM + 0.03]],
  };
  const [lo, hi] = box[part];
  const c = B.cellM[part];
  const n = [0, 1, 2].map((a) => Math.ceil((hi[a]! - lo[a]! + 2 * m) / c)) as [number, number, number];
  return { min: [lo[0] - m, lo[1] - m, lo[2] - m], max: [lo[0] - m + n[0] * c, lo[1] - m + n[1] * c, lo[2] - m + n[2] * c], n };
}

export interface WalkerBodyReport {
  primitives: number;
  /** Triangles of one whole Walker (limbs counted twice). */
  triangles: number;
  partTriangles: Record<PartName, number>;
  buildMs: number;
  cached: boolean;
}

export interface WalkerBodyData { parts: Record<PartName, PackedMesh>; report: WalkerBodyReport }

/** Builds the seven parts on the CPU (works in a worker or in Node). */
export function buildWalkerParts(): WalkerBodyData {
  const t0 = performance.now();
  const parts = {} as Record<PartName, PackedMesh>;
  const partTriangles = {} as Record<PartName, number>;
  let primitives = 0, triangles = 0;
  for (const name of PART_NAMES) {
    const sdf = partSdf(name);
    const grid = partGrid(name);
    const values = fieldCpu(sdf, grid);
    const welded = weld(values, grid, trianglesCpu(values, grid));
    const small = simplify(welded, B.partTriangles[name]);
    parts[name] = shade(small, values, grid, B.aoDistances);
    partTriangles[name] = small.indices.length / 3;
    const copies = PIECES.filter((p) => p.part === name).length;
    primitives += countPrimitives(sdf) * copies;
    triangles += partTriangles[name] * copies;
  }
  return { parts, report: { primitives, triangles, partTriangles, buildMs: performance.now() - t0, cached: false } };
}

/** The parts through the generator cache (OPFS in the browser). */
export async function buildWalkerPartsCached(cache: GeneratorCache): Promise<WalkerBodyData> {
  const t0 = performance.now();
  let report: WalkerBodyReport | null = null;
  const { data, cached } = await cache.getOrBuild('walker-body', VERSION, { body: B, seed: WORLD_SEED }, async () => {
    const built = buildWalkerParts();
    report = built.report;
    const bufs = PART_NAMES.map((n) => packMesh(built.parts[n]));
    const total = bufs.reduce((a, b) => a + 4 + b.byteLength, 0);
    const out = new Uint8Array(total);
    let o = 0;
    for (const b of bufs) {
      new DataView(out.buffer).setUint32(o, b.byteLength, true);
      out.set(new Uint8Array(b), o + 4);
      o += 4 + b.byteLength;
    }
    return out.buffer;
  });
  const parts = {} as Record<PartName, PackedMesh>;
  let o = 0;
  for (const n of PART_NAMES) {
    const len = new DataView(data).getUint32(o, true);
    parts[n] = unpackMesh(data.slice(o + 4, o + 4 + len));
    o += 4 + len;
  }
  if (!report) {
    const partTriangles = {} as Record<PartName, number>;
    let triangles = 0, primitives = 0;
    for (const n of PART_NAMES) {
      partTriangles[n] = parts[n].indices.length / 3;
      const copies = PIECES.filter((p) => p.part === n).length;
      triangles += partTriangles[n] * copies;
      primitives += countPrimitives(partSdf(n)) * copies;
    }
    report = { primitives, triangles, partTriangles, buildMs: 0, cached };
  }
  return { parts, report: { ...(report as WalkerBodyReport), cached, buildMs: performance.now() - t0 } };
}

/* ---------- Pose ---------- */

export type Gait = 'idle' | 'walk' | 'stalk' | 'flee';

export interface PoseInput {
  /** Root on the ground between the feet, and facing (radians about +y; 0 faces +z). */
  x: number; y: number; z: number; yaw: number;
  gait: Gait;
  /** Gait cycle position (cycles, any real number; the fraction is used). */
  phase: number;
  /** Pose time in seconds: already stepped to the 12 Hz grid by the caller. */
  t: number;
  seed: number;
  /** Ground height under a world point; the ankles are planted on it. */
  ground?: (x: number, z: number) => number;
}

/** Number of 12 Hz pose ticks elapsed at time t (the hold-between rule of §5). */
export function poseTick(t: number): number {
  return Math.floor(t * B.poseHz + 1e-6);
}

const tmpV = new Vector3();
const Z = new Vector3(0, 0, 1);

/** A rotation whose -y axis points along `down` and whose +z leans toward `fwd`. */
function alongDown(down: Vector3, fwd: Vector3, out: Matrix4): Matrix4 {
  const y = tmpV.copy(down).normalize().negate();
  const x = new Vector3().crossVectors(y, fwd);
  if (x.lengthSq() < 1e-8) x.set(1, 0, 0);
  x.normalize();
  const z = new Vector3().crossVectors(x, y).normalize();
  return out.makeBasis(x, y.clone(), z);
}

const rotX = (a: number): Matrix4 => new Matrix4().makeRotationX(a);
const rotY = (a: number): Matrix4 => new Matrix4().makeRotationY(a);
const rotZ = (a: number): Matrix4 => new Matrix4().makeRotationZ(a);
const trans = (x: number, y: number, z: number): Matrix4 => new Matrix4().makeTranslation(x, y, z);

/** Noise in -1..1 for one joint channel, keyed by the walker's seed. */
const jitter = (t: number, seed: number, channel: number): number => valueNoise2(t * G.noise.hz, channel * 3.17, seed);

/** The twelve piece matrices (world space) for a pose, written into `out` (12 x 16 floats). */
export function walkerPose(p: PoseInput, out: Float32Array = new Float32Array(PIECES.length * 16)): Float32Array {
  const g = G[p.gait];
  const n = (c: number): number => jitter(p.t, p.seed, c);
  const root = new Matrix4().makeRotationY(p.yaw).setPosition(p.x, p.y, p.z);
  const ph = p.phase - Math.floor(p.phase);
  const moving = p.gait !== 'idle';
  const bob = moving ? -Math.abs(Math.sin(2 * Math.PI * ph)) * G.bobM : 0;
  const pelvisY = B.pelvisY - g.crouchM + bob + n(1) * G.noise.crouchM;

  /* Torso: hunched forward from the pelvis, swaying with noise. */
  const hunch = g.hunch + n(2) * G.noise.torso;
  const torso = new Matrix4().multiplyMatrices(trans(0, pelvisY, 0), rotX(hunch))
    .multiply(rotZ(n(3) * G.noise.torso + (moving ? Math.sin(2 * Math.PI * ph) * G.swayRad : 0)))
    .multiply(rotY(n(4) * G.noise.torso));
  const pieces: Matrix4[] = [torso];

  /* Head: on the neck, held level against the hunch, tilting with noise (no face to read). */
  const headPitch = -hunch * G.headCounter + g.headPitch + n(5) * G.noise.head * 0.6;
  const head = new Matrix4().multiplyMatrices(torso, trans(0, B.neckY, 0))
    .multiply(rotY(g.headYaw * Math.sign(n(6) || 1) + n(7) * G.noise.head)).multiply(rotX(headPitch)).multiply(rotZ(n(8) * G.noise.head));
  pieces.push(head);

  /* Arms: forward kinematics from the shoulders, swinging against the legs. */
  const upper: Matrix4[] = [], fore: Matrix4[] = [];
  for (const side of [1, -1] as const) {
    const swingPhase = ph + (side === 1 ? 0.5 : 0);
    const swing = moving ? Math.sin(2 * Math.PI * swingPhase) * g.armSwing : 0;
    const fwd = g.armForward + swing + n(10 + side) * G.noise.arm;
    const abduct = G.armAbductRad + n(12 + side) * G.noise.arm * 0.5;
    const u = new Matrix4().multiplyMatrices(torso, trans(side * B.shoulderHalfWidth, B.shoulderY, 0))
      .multiply(rotX(-fwd)).multiply(rotZ(side * abduct)).multiply(rotY(side * g.armInward));
    const bend = g.elbow + Math.max(0, n(14 + side)) * G.noise.arm;
    const f = new Matrix4().multiplyMatrices(u, trans(0, -B.upperArmM, 0)).multiply(rotX(-bend)).multiply(rotZ(n(16 + side) * G.noise.arm * 0.5));
    upper.push(u); fore.push(f);
  }
  pieces.push(upper[0] as Matrix4, upper[1] as Matrix4, fore[0] as Matrix4, fore[1] as Matrix4);

  /* Legs: ankles follow the gait cycle and stand on the ground; two-bone IK places the knees. */
  const thighs: Matrix4[] = [], shins: Matrix4[] = [], feet: Matrix4[] = [];
  const reach = (B.thighM + B.shinM) * 0.999;
  for (const side of [1, -1] as const) {
    const lp = (ph + (side === 1 ? 0 : 0.5)) % 1;
    let az: number, lift: number, toe: number;
    const half = G.cycleM * G.stance / 2 * g.stride;
    if (!moving) { az = side * G.idleStaggerM; lift = 0; toe = 0; }
    else if (lp < G.stance) { az = half * (1 - 2 * lp / G.stance); lift = 0; toe = 0; }
    else {
      const s = (lp - G.stance) / (1 - G.stance);
      az = half * (-1 + 2 * s);
      lift = Math.sin(Math.PI * s) * G.liftM * g.stride;
      toe = Math.sin(Math.PI * s) * G.toeDownRad;
    }
    const ax = side * B.hipHalfWidth * G.stanceWidth;
    /* Ground under the ankle, in root-local height. */
    const world = new Vector3(ax, 0, az).applyMatrix4(root);
    const gy = p.ground ? p.ground(world.x, world.z) - p.y : 0;
    const ankle = new Vector3(ax, gy + B.ankleM + lift, az);
    const hip = new Vector3(side * B.hipHalfWidth, pelvisY - B.hipDropM, 0);
    /* Clamp the ankle within reach so a steep slope bends the leg rather than tearing it. */
    const d = tmpV.subVectors(ankle, hip);
    if (d.length() > reach) ankle.copy(hip).addScaledVector(d.normalize(), reach);
    const ik = twoBoneIk([hip.x, hip.y, hip.z], [ankle.x, ankle.y, ankle.z], B.thighM, B.shinM, [side * G.kneeOutward, 0, 1]);
    const knee = new Vector3(...ik.elbow);
    const ank = new Vector3(...ik.wrist);
    const th = alongDown(new Vector3().subVectors(knee, hip), Z, new Matrix4()).setPosition(hip);
    const sh = alongDown(new Vector3().subVectors(ank, knee), Z, new Matrix4()).setPosition(knee);
    const ft = new Matrix4().makeRotationX(toe).setPosition(ank);
    thighs.push(root.clone().multiply(th)); shins.push(root.clone().multiply(sh)); feet.push(root.clone().multiply(ft));
  }
  for (let i = 0; i < pieces.length; i++) pieces[i] = root.clone().multiply(pieces[i] as Matrix4);
  pieces.push(thighs[0] as Matrix4, thighs[1] as Matrix4, shins[0] as Matrix4, shins[1] as Matrix4, feet[0] as Matrix4, feet[1] as Matrix4);
  pieces.forEach((m, i) => m.toArray(out, i * 16));
  return out;
}

/* ---------- Drawing ---------- */

function geometryOf(m: PackedMesh): BufferGeometry {
  const g = new BufferGeometry();
  g.setAttribute('position', new BufferAttribute(m.positions, 3));
  g.setAttribute('normal', new BufferAttribute(m.normals, 3));
  g.setIndex(new BufferAttribute(m.indices, 1));
  g.computeBoundingSphere();
  return g;
}

/** All Walkers' bodies: one InstancedMesh per part. Slots are filled with setPose(); a slot
    that is not set in a frame is hidden by commit(). */
export class WalkerBodies {
  readonly group = new Group();
  readonly meshes: Record<PartName, InstancedMesh>;
  private readonly presence: Record<PartName, InstancedBufferAttribute>;
  private readonly used = new Set<number>();
  private readonly hidden = new Matrix4().makeScale(0, 0, 0);

  constructor(data: WalkerBodyData, readonly capacity: number) {
    this.group.name = 'shadow-walkers';
    const meshes = {} as Record<PartName, InstancedMesh>;
    const presence = {} as Record<PartName, InstancedBufferAttribute>;
    for (const name of PART_NAMES) {
      const copies = PIECES.filter((p) => p.part === name).length;
      const count = capacity * copies;
      const attr = new InstancedBufferAttribute(new Float32Array(count), 1);
      const mesh = new InstancedMesh(geometryOf(data.parts[name]), walkerMaterial(attr), count);
      mesh.name = `walker-${name}`;
      mesh.frustumCulled = false;
      mesh.castShadow = false;
      mesh.receiveShadow = false;
      mesh.userData.noInkHull = true;
      for (let i = 0; i < count; i++) mesh.setMatrixAt(i, this.hidden);
      meshes[name] = mesh;
      presence[name] = attr;
      this.group.add(mesh);
    }
    this.meshes = meshes;
    this.presence = presence;
  }

  /** Writes one Walker's twelve piece matrices (from walkerPose) into a slot, with its
      presence (1 solid, 0 gone). */
  setPose(slot: number, matrices: Float32Array, presence: number): void {
    if (slot < 0 || slot >= this.capacity) throw new RangeError(`WalkerBodies: slot ${slot}`);
    const m = new Matrix4();
    const seen: Partial<Record<PartName, number>> = {};
    PIECES.forEach((piece, i) => {
      const k = seen[piece.part] ?? 0;
      seen[piece.part] = k + 1;
      const copies = piece.part === 'torso' || piece.part === 'head' ? 1 : 2;
      const index = slot * copies + k;
      m.fromArray(matrices, i * 16);
      this.meshes[piece.part].setMatrixAt(index, m);
      this.presence[piece.part].setX(index, presence);
    });
    this.used.add(slot);
  }

  /** Hides every slot not set since the last commit and uploads the changes. */
  commit(): void {
    for (const name of PART_NAMES) {
      const copies = name === 'torso' || name === 'head' ? 1 : 2;
      for (let s = 0; s < this.capacity; s++) {
        if (this.used.has(s)) continue;
        for (let k = 0; k < copies; k++) this.meshes[name].setMatrixAt(s * copies + k, this.hidden);
      }
      this.meshes[name].instanceMatrix.needsUpdate = true;
      this.presence[name].needsUpdate = true;
    }
    this.used.clear();
  }

  get drawCalls(): number { return PART_NAMES.length; }
}

/** Black, matte, drawn as a silhouette by the ink pass, and dissolved by a screen dither as its
    presence falls. */
export function walkerMaterial(presence: InstancedBufferAttribute): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ color: new Color(B.ink), roughness: 1, metalness: 0 });
  const dither = fract(sin(dot(screenCoordinate.xy, vec2(12.9898, 78.233))).mul(43758.5453));
  m.opacityNode = step(dither, instancedBufferAttribute(presence) as unknown as Node<'float'>);
  m.alphaTest = 0.5;
  m.colorNode = vec3(new Color(B.ink).r, new Color(B.ink).g, new Color(B.ink).b);
  silhouetteInk(m);
  return m;
}
