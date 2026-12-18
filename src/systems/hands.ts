/* Maren's first-person hands (§7 "First-person hands are the main character. The player sees
   Maren's hands more than any face, so they carry the acting. They tremble at low Resolve, hold
   the flashlight in the left hand and the camera in the right, touch walls when the corridor
   narrows, and hesitate before each choice object." and "Hands reach for objects with
   two-bone IK").

   Each arm is an SDF body (waxed-jacket sleeve with creases, corduroy cuff, a 65-year-old's
   hand with knuckles and nails) meshed once at about 3 mm cells and deformed by the skinning in
   src/gen/characters.ts. The arm is solved every frame by two-bone IK from the shoulder to a
   wrist target that follows a planned, minimum-jerk path; the fingers curl per grip.

   The rig lives in camera space (x right, y up, -z forward) in true metres, and is drawn
   HANDS.viewScale times smaller about the camera. Perspective makes that look identical on
   screen, but the hands never reach further than a few centimetres from the eye, so they
   never pass into a wall the player stands against. */

import {
  CylinderGeometry, Euler, Group, LatheGeometry, Matrix4, Mesh, Object3D, Quaternion, Vector2, Vector3, type Camera,
} from 'three';
import { MeshStandardNodeMaterial, type WebGPURenderer } from 'three/webgpu';
import { at, capsule, ellipsoid, folds, quatFromEuler, roundBox, union, type Sdf, type Vec3 } from '../gen/sdf';
import {
  Skeleton, SkinnedBody, bodyMaterial, cpuBodyMesher, gpuBodyMesher, gridWithCell, meshSkinned, packSkinned, solveLimb, unpackSkinned,
  type BoneDef, type Mesher, type PartDef, type SkinnedData, type SurfaceLook,
} from '../gen/characters';
import { GeneratorCache, opfsStore } from '../gen/opfs-cache';
import { addContourHull } from '../render/ink/gbuffer';
import { ValueNoise1D, stream } from '../core/rng';
import { WORLD_SEED } from '../core/tuning';
import { HANDS, SKIN } from '../core/tuning';

export const VERSION = 1;

export type Side = 'right' | 'left';
export type Grip = 'hand' | 'strap' | 'touch';
const sgn = (s: Side): 1 | -1 => (s === 'right' ? 1 : -1);

/* ---------- The arm body ---------- */

const FINGERS = ['index', 'middle', 'ring', 'pinky'] as const;

/** One arm's skeleton in camera space, at rest pointing straight forward (-z), palm down. */
export function armSkeleton(side: Side): Skeleton {
  const s = sgn(side), H = HANDS;
  const bones: BoneDef[] = [
    { name: 'upper', parent: null, offset: [0, 0, 0] },
    { name: 'fore', parent: 'upper', offset: [0, 0, -H.upperArmM] },
    { name: 'hand', parent: 'fore', offset: [0, 0, -H.forearmM] },
  ];
  FINGERS.forEach((f, i) => {
    const [a, b, c] = H.fingerM[i]!;
    /* Index toward the thumb side: for the right hand, palm down, the thumb is at -x. */
    const x = -s * (1.5 - i) * H.fingerSpreadM;
    bones.push({ name: `${f}1`, parent: 'hand', offset: [x, -0.002, -H.palmM + (i === 1 ? 0 : i === 3 ? 0.009 : 0.003)] });
    bones.push({ name: `${f}2`, parent: `${f}1`, offset: [0, 0, -a] });
    bones.push({ name: `${f}3`, parent: `${f}2`, offset: [0, 0, -b], tail: [0, 0, -c - H.fingerR[i]!] });
  });
  const [t1, t2, t3] = H.thumbM;
  bones.push({ name: 'thumb1', parent: 'hand', offset: [-s * 0.024, -0.009, -0.018] });
  bones.push({ name: 'thumb2', parent: 'thumb1', offset: [-s * t1 * 0.45, -0.004, -t1 * 0.89] });
  bones.push({ name: 'thumb3', parent: 'thumb2', offset: [-s * t2 * 0.25, -0.002, -t2 * 0.97], tail: [-s * 0.004, 0, -t3 - H.thumbR] });
  const sk = new Skeleton(bones);
  sk.rootPos.set(s * H.shoulderR[0], H.shoulderR[1], H.shoulderR[2]);
  return sk;
}

/** A capsule along -z from the bone head, `len` long. */
const seg = (len: number, r: number, r2 = r): Sdf => capsule([0, 0, 0], [0, 0, -len], r, r2);
/** Sleeve creases: folds work around the local y axis, so the sleeve is built along +y and
    turned onto -z. */
const sleeve = (from: number, len: number, r: number, r2: number, seed: number): Sdf =>
  at([0, 0, -from], folds(HANDS.sleeveFoldM, HANDS.sleeveFoldsAround, HANDS.sleeveFoldsAlong, seed, capsule([0, 0, 0], [0, len, 0], r, r2)), quatFromEuler(-Math.PI / 2, 0, 0));

export function armParts(side: Side): PartDef[] {
  const s = sgn(side), H = HANDS;
  const seed = WORLD_SEED + (side === 'right' ? 11 : 13);
  const parts: PartDef[] = [
    { bone: 'upper', layer: 0, tag: 'sleeve', sdf: sleeve(-0.03, H.upperArmM + 0.03, 0.062, 0.054, seed) },
    { bone: 'fore', layer: 0, tag: 'sleeve', sdf: sleeve(0, H.forearmM - 0.045, 0.054, 0.046, seed + 1) },
    { bone: 'fore', layer: 0, tag: 'cuff', sdf: at([0, 0, -H.forearmM + 0.032], seg(0.03, 0.047, 0.045)) },
    /* The wrist, wider than deep, leaving the cuff. */
    { bone: 'fore', layer: 1, tag: 'skin', sdf: at([0, 0, -H.forearmM + 0.012], ellipsoid([0.029, 0.019, 0.04])) },
    { bone: 'hand', layer: 1, tag: 'skin', sdf: at([0, 0.001, -H.palmM * 0.52], roundBox([0.079, 0.025, H.palmM * 1.02], 0.0115)) },
    /* The ball of the thumb on the palm side. */
    { bone: 'hand', layer: 1, tag: 'skin', sdf: at([-s * 0.026, -0.007, -0.032], ellipsoid([0.017, 0.012, 0.03])) },
  ];
  FINGERS.forEach((f, i) => {
    const r = H.fingerR[i]!;
    const [a, b, c] = H.fingerM[i]!;
    /* Knuckles stand out on an older hand. */
    parts.push({ bone: `${f}1`, layer: 1, tag: 'skin', sdf: union(0.004, seg(a, r * 1.05, r), at([0, r * 0.35, 0.002], ellipsoid([r * 1.05, r * 0.85, r]))) });
    parts.push({ bone: `${f}2`, layer: 1, tag: 'skin', sdf: union(0.003, seg(b, r * 0.97, r * 0.92), at([0, r * 0.25, 0], ellipsoid([r * 0.98, r * 0.85, r * 0.9]))) });
    parts.push({ bone: `${f}3`, layer: 1, tag: 'skin', sdf: seg(c, r * 0.9, r * 0.82) });
    parts.push({ bone: `${f}3`, layer: 2, tag: 'nail', sdf: at([0, r * 0.66, -c * 0.62], ellipsoid([r * 0.68, r * 0.22, c * 0.42])) });
  });
  const [t1, t2, t3] = H.thumbM;
  parts.push({ bone: 'thumb1', layer: 1, tag: 'skin', sdf: capsule([0, 0, 0], [-s * t1 * 0.45, -0.004, -t1 * 0.89], H.thumbR * 1.25, H.thumbR * 1.05) });
  parts.push({ bone: 'thumb2', layer: 1, tag: 'skin', sdf: capsule([0, 0, 0], [-s * t2 * 0.25, -0.002, -t2 * 0.97], H.thumbR * 1.05, H.thumbR) });
  parts.push({ bone: 'thumb3', layer: 1, tag: 'skin', sdf: seg(t3, H.thumbR * 0.98, H.thumbR * 0.86) });
  parts.push({ bone: 'thumb3', layer: 2, tag: 'nail', sdf: at([0, H.thumbR * 0.7, -t3 * 0.6], ellipsoid([H.thumbR * 0.72, H.thumbR * 0.22, t3 * 0.42])) });
  return parts;
}

/** Finger curl per joint for a hand pose (radians toward the palm), and the thumb's. */
interface HandShape { curl: readonly [number, number, number, number]; spread: number; thumb: Vec3 }
const SHAPES: Record<'bind' | 'relaxed' | 'open' | 'hesitant' | 'clasp' | 'strap' | 'flat' | 'flashlight', HandShape> = {
  bind: { curl: [0.12, 0.12, 0.12, 0.12], spread: 0.04, thumb: [0, 0, 0] },
  relaxed: { curl: [0.32, 0.38, 0.42, 0.48], spread: 0.03, thumb: [-0.15, 0.1, 0.1] },
  open: { curl: [0.06, 0.08, 0.1, 0.12], spread: 0.09, thumb: [0.05, 0.35, 0.1] },
  hesitant: { curl: [0.45, 0.55, 0.62, 0.7], spread: 0.01, thumb: [-0.2, 0.05, 0.25] },
  clasp: { curl: [0.72, 0.8, 0.85, 0.9], spread: 0.0, thumb: [-0.35, -0.2, 0.55] },
  strap: { curl: [1.12, 1.2, 1.25, 1.3], spread: 0.0, thumb: [-0.5, -0.3, 0.7] },
  flat: { curl: [0.02, 0.02, 0.03, 0.04], spread: 0.06, thumb: [0.1, 0.25, 0] },
  flashlight: { curl: [1.0, 1.18, 1.26, 1.32], spread: -0.02, thumb: [-0.45, -0.35, 0.75] },
};
/** How a finger's curl is spread over its three joints. */
const JOINT_SHARE = [0.8, 1.15, 0.75] as const;

function applyShape(sk: Skeleton, side: Side, shape: HandShape, jitter?: (finger: number, joint: number) => number): void {
  const s = sgn(side);
  FINGERS.forEach((f, i) => {
    for (let j = 0; j < 3; j++) {
      const c = shape.curl[i]! * JOINT_SHARE[j]! + (jitter ? jitter(i, j) : 0);
      const spread = j === 0 ? -s * (1.5 - i) * shape.spread : 0;
      sk.local[sk.idx(`${f}${j + 1}`)]!.setFromEuler(eul.set(-c, spread, 0));
    }
  });
  const [tx, ty, tz] = shape.thumb;
  sk.local[sk.idx('thumb1')]!.setFromEuler(eul.set(tx * 0.5, -s * ty, -s * tz));
  sk.local[sk.idx('thumb2')]!.setFromEuler(eul.set(tx, 0, -s * tz * 0.3));
  sk.local[sk.idx('thumb3')]!.setFromEuler(eul.set(tx * 0.8, 0, 0));
}

const eul = new Euler();

const ARM_LOOK: Record<string, SurfaceLook> = {
  sleeve: { colour: HANDS.colours.sleeve, spot: 0 },
  cuff: { colour: HANDS.colours.cuff, spot: 0 },
  skin: { colour: HANDS.colours.skin, spot: 0 },
  nail: { colour: HANDS.colours.nail, spot: 0 },
};

/** Meshes one arm in its bind pose (arm straight ahead, fingers slightly curled). */
export async function armData(side: Side, mesher: Mesher): Promise<{ data: SkinnedData; primitives: number; gpuMs: number }> {
  const sk = armSkeleton(side);
  applyShape(sk, side, SHAPES.bind);
  sk.fk();
  const r = await meshSkinned(sk, armParts(side), {
    k: [HANDS.sleeveK, HANDS.smoothK, HANDS.nailK],
    grid: (s) => gridWithCell(s.extentPoints(), HANDS.gridMarginM + 0.06, HANDS.cellM),
    triangles: HANDS.triangles,
    ao: HANDS.aoDistances,
    look: (tag) => ARM_LOOK[tag] ?? ARM_LOOK.skin!,
    mesher,
    /* Hands carry the acting: the fingers keep twice the detail of the sleeve. */
    importance: (_x, _y, z) => (z < HANDS.shoulderR[2] - HANDS.upperArmM - HANDS.forearmM + 0.03 ? HANDS.handDetail : 1),
  });
  return { data: r.data, primitives: r.primitives, gpuMs: r.gpuMs };
}

/* ---------- The flashlight ---------- */

/** A metal flashlight along +y (tail at 0, lens at lengthM), with its switch. */
export function flashlightMesh(): Group {
  const F = HANDS.flashlight;
  const g = new Group();
  const prof = [
    new Vector2(0, 0), new Vector2(F.bodyR * 0.85, 0), new Vector2(F.bodyR, 0.006), new Vector2(F.bodyR, F.lengthM - F.headM - 0.02),
    new Vector2(F.headR, F.lengthM - F.headM + 0.005), new Vector2(F.headR, F.lengthM - 0.003), new Vector2(F.headR * 0.86, F.lengthM),
    new Vector2(F.headR * 0.8, F.lengthM - 0.004), new Vector2(0, F.lengthM - 0.004),
  ];
  const body = new Mesh(new LatheGeometry(prof, 24), new MeshStandardNodeMaterial({ color: F.colour, roughness: 0.45, metalness: 0.3 }));
  body.name = 'flashlight-body';
  const knurl = new Mesh(new CylinderGeometry(F.bodyR * 1.04, F.bodyR * 1.04, 0.035, 16, 1, true), body.material);
  knurl.position.y = 0.03;
  knurl.userData.noInkHull = true;
  const sw = new Mesh(new CylinderGeometry(0.004, 0.005, 0.006, 10), body.material);
  sw.position.set(0, F.lengthM - F.headM - 0.028, F.bodyR + 0.002);
  sw.rotation.x = Math.PI / 2;
  const lens = new Mesh(new CylinderGeometry(F.headR * 0.8, F.headR * 0.8, 0.001, 24), new MeshStandardNodeMaterial({ color: F.lens, emissive: F.lens, emissiveIntensity: 0.6, roughness: 0.2 }));
  lens.position.y = F.lengthM - 0.0045;
  lens.userData.noInkHull = true;
  g.add(body, knurl, sw, lens);
  return g;
}

/* ---------- The rig ---------- */

interface Leg { from: Vector3; to: Vector3; t: number; dur: number }
type ReachPhase = 'rest' | 'approach' | 'hesitate' | 'final' | 'contact' | 'return';

const minJerk = (t: number): number => { const x = Math.min(1, Math.max(0, t)); return x * x * x * (10 - 15 * x + 6 * x * x); };
const follow = (rate: number, dt: number): number => (dt > 0 ? 1 - Math.exp(-rate * dt) : 1);

/** Palm contact point and palm centre in the hand bone's frame. */
const PALM_CONTACT: Vec3 = [0, -0.019, -0.058];

class Arm {
  readonly skeleton: Skeleton;
  readonly body: SkinnedBody;
  readonly side: Side;
  wrist = new Vector3();
  handQ = new Quaternion();
  shape: HandShape;
  private shapeTarget: HandShape;
  constructor(side: Side, data: SkinnedData) {
    this.side = side;
    this.skeleton = armSkeleton(side);
    this.body = new SkinnedBody(data, bodyMaterial(), `maren-arm-${side}`, HANDS.upperArmM + HANDS.forearmM + 0.3);
    this.body.mesh.userData.inkWeight = HANDS.contourWeight;
    this.body.mesh.castShadow = false;
    this.shape = { ...SHAPES.relaxed, curl: [...SHAPES.relaxed.curl] as unknown as HandShape['curl'], thumb: [...SHAPES.relaxed.thumb] as unknown as Vec3 };
    this.shapeTarget = SHAPES.relaxed;
  }
  setShape(s: HandShape): void { this.shapeTarget = s; }

  pose(dt: number, wristTarget: Vector3, handQ: Quaternion, jitter: ((f: number, j: number) => number) | undefined): void {
    const k = follow(HANDS.fingerRate, dt);
    const c = this.shape.curl as unknown as number[];
    for (let i = 0; i < 4; i++) c[i] = c[i]! + (this.shapeTarget.curl[i]! - c[i]!) * k;
    this.shape.spread += (this.shapeTarget.spread - this.shape.spread) * k;
    const t = this.shape.thumb as unknown as number[];
    for (let i = 0; i < 3; i++) t[i] = t[i]! + (this.shapeTarget.thumb[i]! - t[i]!) * k;
    const sk = this.skeleton;
    /* Elbow pole: toward where the forearm would lie straight behind the wanted hand, so the
       wrist bends as little as it can; the default pole keeps it stable. */
    const shoulder = sk.rootPos;
    const elbowWanted = new Vector3(0, 0, HANDS.forearmM).applyQuaternion(handQ).add(wristTarget);
    const pole = elbowWanted.sub(shoulder).normalize().addScaledVector(new Vector3(sgn(this.side) * HANDS.pole[0], HANDS.pole[1], HANDS.pole[2]).normalize(), HANDS.poleBlend);
    solveLimb(sk, 0, wristTarget, pole, HANDS.upperArmM, HANDS.forearmM);
    /* Wrist: the wanted hand orientation, limited to what a wrist can bend. */
    const hi = sk.idx('hand');
    const foreQ = sk.quatOf(sk.idx('fore'));
    const local = foreQ.clone().invert().multiply(handQ);
    const angle = 2 * Math.acos(Math.min(1, Math.abs(local.w)));
    if (angle > HANDS.wristMaxRad) local.slerp(new Quaternion(), 1 - HANDS.wristMaxRad / angle);
    sk.local[hi]!.copy(local);
    applyShape(sk, this.side, this.shape, jitter);
    sk.fk();
    this.body.skin(sk);
  }

  /** Palm contact point (camera space). */
  palm(out = new Vector3()): Vector3 { return this.skeleton.pointIn(this.skeleton.idx('hand'), PALM_CONTACT, out); }
}

export interface ReachOptions {
  /** Pause short of the object first (§7: before each choice object). */
  hesitate?: boolean;
  hand?: Side;
  grip?: Grip;
}

/** Maren's hands, flashlight in the left (§7). Call update(dt, camera) every frame after the
    camera has moved; add `root` to the scene. */
export class HandsRig {
  readonly root = new Group();
  readonly right: Arm;
  readonly left: Arm;
  readonly flashlight: Group;
  /** The flashlight's lens, for the beam (lensWorld gives its position at full scale). */
  readonly lens = new Object3D();
  private readonly flashlightMount = new Object3D();
  private tremble = 0;
  private timeS = 0;
  private readonly noise: ValueNoise1D[];
  private phase: ReachPhase = 'rest';
  private leg: Leg | null = null;
  private hesitateLeft = 0;
  private settledFor = 0;
  private reachTarget: Vector3 | null = null;
  private reachGrip: Grip = 'hand';
  private reachSide: Side = 'right';
  private resolveReach: ((contact: boolean) => void) | null = null;
  private planned = new Vector3();
  /** Closed-loop correction so the palm, not just the planned wrist, lands on the target. */
  private palmFix = new Vector3();
  private wall: { point: Vector3; normal: Vector3 } | null = null;
  private readonly camWorld = new Matrix4();
  private readonly camInv = new Matrix4();
  private readonly camQ = new Quaternion();

  constructor(right: SkinnedData, left: SkinnedData) {
    this.root.name = 'maren-hands';
    this.root.scale.setScalar(HANDS.viewScale);
    this.root.updateMatrixWorld(true);
    this.right = new Arm('right', right);
    this.left = new Arm('left', left);
    this.root.add(this.right.body.mesh, this.left.body.mesh);
    this.flashlight = flashlightMesh();
    this.flashlightMount.add(this.flashlight);
    this.flashlight.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), new Vector3(...HANDS.gripAxis).normalize());
    this.flashlight.position.set(...HANDS.gripCentre).addScaledVector(new Vector3(...HANDS.gripAxis).normalize(), -HANDS.flashlight.lengthM * HANDS.gripAlong);
    this.lens.position.set(0, HANDS.flashlight.lengthM, 0);
    this.flashlight.add(this.lens);
    this.root.add(this.flashlightMount);
    this.root.updateMatrixWorld(true);
    addContourHull(this.root);
    this.right.body.syncHulls();
    this.left.body.syncHulls();
    const rng = stream('maren-hands');
    this.noise = Array.from({ length: 8 }, () => new ValueNoise1D(rng, 128));
    this.right.wrist.set(...HANDS.restRight);
    this.left.wrist.copy(this.leftRestWrist());
    this.planned.copy(this.right.wrist);
    this.right.setShape(SHAPES.relaxed);
    this.left.setShape(SHAPES.flashlight);
    this.left.shape = { ...SHAPES.flashlight, curl: [...SHAPES.flashlight.curl] as unknown as HandShape['curl'], thumb: [...SHAPES.flashlight.thumb] as unknown as Vec3 };
    this.update(0, null);
  }

  /** 0 steady .. 1 shaking (low Resolve, §7). */
  setTremble(amount: number): void { this.tremble = Math.min(1, Math.max(0, amount)); }

  /** The free hand rests flat on a wall (§7 "touch walls when the corridor narrows"); null
      takes it away. Ignored while reaching. World space. */
  setWallContact(point: Vector3 | null, normal?: Vector3): void {
    this.wall = point ? { point: point.clone(), normal: (normal ?? new Vector3(0, 0, 1)).clone().normalize() } : null;
  }

  /** True if a world point is within the free hand's reach. Needs a camera update first. */
  inReach(world: Vector3, side: Side = 'right'): boolean {
    const p = world.clone().applyMatrix4(this.camInv);
    const s = new Vector3(sgn(side) * HANDS.shoulderR[0], HANDS.shoulderR[1], HANDS.shoulderR[2]);
    return p.distanceTo(s) < (HANDS.upperArmM + HANDS.forearmM + Math.abs(PALM_CONTACT[2])) * HANDS.reachLimit;
  }

  get reaching(): boolean { return this.phase !== 'rest'; }
  get inContact(): boolean { return this.phase === 'contact'; }

  /** Reaches the free hand toward a world point; resolves true at contact, false if released
      or replaced first. The hand then holds on, following the point, until release(). */
  reachTo(target: Vector3, opts: ReachOptions = {}): Promise<boolean> {
    this.resolveReach?.(false);
    this.reachTarget = target.clone();
    this.reachGrip = opts.grip ?? 'hand';
    this.reachSide = opts.hand ?? 'right';
    this.palmFix.set(0, 0, 0);
    const arm = this.arm(this.reachSide);
    const goal = this.wristFor(this.localOf(target), this.reachGrip);
    const from = arm.wrist.clone();
    if (opts.hesitate) {
      const mid = from.clone().lerp(goal, HANDS.hesitateFraction);
      this.leg = { from, to: mid, t: 0, dur: this.legTime(from, mid) };
      this.phase = 'approach';
    } else {
      this.leg = { from, to: goal, t: 0, dur: this.legTime(from, goal) };
      this.phase = 'final';
    }
    this.settledFor = 0;
    arm.setShape(SHAPES.open);
    return new Promise<boolean>((resolve) => { this.resolveReach = resolve; });
  }

  /** Lets go and brings the hand back to rest. */
  release(): void {
    this.resolveReach?.(false);
    this.resolveReach = null;
    this.reachTarget = null;
    const arm = this.arm(this.reachSide);
    const rest = this.reachSide === 'right' ? new Vector3(...HANDS.restRight) : this.leftRestWrist();
    this.leg = { from: arm.wrist.clone(), to: rest, t: 0, dur: HANDS.releaseS };
    this.phase = 'return';
    arm.setShape(this.reachSide === 'right' ? SHAPES.relaxed : SHAPES.flashlight);
  }

  /** The lens position at full scale in world space (where the beam starts, as seen). */
  lensWorld(out = new Vector3()): Vector3 {
    const p = new Vector3();
    this.lens.getWorldPosition(p);
    /* Undo the view scale about the camera. */
    const cam = new Vector3().setFromMatrixPosition(this.camWorld);
    return out.copy(p).sub(cam).divideScalar(HANDS.viewScale).add(cam);
  }

  /** The beam direction in world space. */
  beamWorld(out = new Vector3()): Vector3 {
    const q = new Quaternion();
    this.flashlight.getWorldQuaternion(q);
    return out.set(0, 1, 0).applyQuaternion(q).normalize();
  }

  /** Per frame: follow the camera, advance the reach, solve both arms and skin them. */
  update(dt: number, camera: Camera | null): void {
    this.timeS += dt;
    if (camera) {
      camera.updateMatrixWorld();
      this.camWorld.copy(camera.matrixWorld);
      this.camInv.copy(this.camWorld).invert();
      const pos = new Vector3(), scl = new Vector3();
      this.camWorld.decompose(pos, this.camQ, scl);
      this.root.position.copy(pos);
      this.root.quaternion.copy(this.camQ);
      this.root.updateMatrixWorld(true);
    }
    this.advanceReach(dt);
    const jit = this.tremble > 0 ? (f: number, j: number): number => (this.noise[4 + (f % 4)]!.sample(this.timeS * HANDS.trembleHz + j * 7) - 0.5) * 2 * HANDS.trembleFingerRad * this.tremble : undefined;

    /* Free (right) hand. */
    const r = this.right;
    let rightQ: Quaternion;
    const shake = this.shake();
    if (this.reachSide === 'right' && this.phase !== 'rest') {
      rightQ = this.handQuat(this.reachTarget ? this.localOf(this.reachTarget) : this.planned, this.phase === 'return' ? null : this.reachGrip, 'right');
    } else if (this.wall) {
      const lp = this.localOf(this.wall.point);
      const ln = this.wall.normal.clone().transformDirection(this.camInv);
      const want = this.wristFor(lp, 'touch', ln);
      const s = new Vector3(HANDS.shoulderR[0], HANDS.shoulderR[1], HANDS.shoulderR[2]);
      if (want.distanceTo(s) < HANDS.wallReachM) { this.planned.copy(want); r.setShape(SHAPES.flat); }
      else { this.planned.set(...HANDS.restRight); r.setShape(SHAPES.relaxed); }
      rightQ = this.handQuat(lp, 'touch', 'right', ln);
    } else {
      this.planned.set(...HANDS.restRight);
      r.setShape(SHAPES.relaxed);
      rightQ = this.handQuat(null, null, 'right');
    }
    r.wrist.lerp(this.planned, follow(HANDS.followRate, dt));
    const bob = Math.sin(this.timeS * 2 * Math.PI * HANDS.idleHz) * HANDS.idleBobM;
    r.handQ.slerp(rightQ, follow(HANDS.followRate, dt));
    r.pose(dt, r.wrist.clone().add(shake).setY(r.wrist.y + bob + shake.y), r.handQ, jit);
    if (this.reachSide === 'right' && this.reachTarget && this.leg && (this.phase === 'contact' || (this.phase === 'final' && this.leg.t >= this.leg.dur * HANDS.closeAt))) {
      this.palmFix.addScaledVector(this.localOf(this.reachTarget).sub(r.palm()), follow(HANDS.followRate, dt));
    }

    /* Left hand: the flashlight. */
    const l = this.left;
    const flashQ = this.flashlightQuat();
    const lq = flashQ.clone().multiply(this.gripQuat().invert());
    l.handQ.slerp(lq, follow(HANDS.followRate, dt));
    l.wrist.lerp(this.leftRestWrist(lq), follow(HANDS.followRate, dt));
    const lshake = this.shake(3);
    l.pose(dt, l.wrist.clone().add(lshake).setY(l.wrist.y + bob * 0.8 + lshake.y), l.handQ, jit);
    const hi = l.skeleton.idx('hand');
    l.skeleton.world[hi]!.decompose(this.flashlightMount.position, this.flashlightMount.quaternion, new Vector3());
    this.root.updateMatrixWorld(true);
  }

  /* ---------- internals ---------- */

  private arm(side: Side): Arm { return side === 'right' ? this.right : this.left; }
  private localOf(world: Vector3): Vector3 { return world.clone().applyMatrix4(this.camInv); }

  private legTime(a: Vector3, b: Vector3): number { return Math.max(HANDS.reachMinS, a.distanceTo(b) / HANDS.reachSpeedMps); }

  private shake(offset = 0): Vector3 {
    if (this.tremble <= 0) return new Vector3();
    const t = this.timeS * HANDS.trembleHz;
    const a = HANDS.trembleM * this.tremble;
    return new Vector3((this.noise[offset]!.sample(t) - 0.5) * 2 * a, (this.noise[offset + 1]!.sample(t + 31) - 0.5) * 2 * a, (this.noise[offset + 2]!.sample(t + 67) - 0.5) * 2 * a);
  }

  /** Hand orientation (camera space) for a grip at a local point. */
  private handQuat(target: Vector3 | null, grip: Grip | null, side: Side, wallNormal?: Vector3): Quaternion {
    const s = sgn(side);
    const sh = new Vector3(s * HANDS.shoulderR[0], HANDS.shoulderR[1], HANDS.shoulderR[2]);
    const toward = target ? target.clone().sub(sh).normalize() : new Vector3(0, -0.35, -1).normalize();
    let fingers: Vector3, palm: Vector3;
    switch (grip) {
      case 'hand': /* a handclasp: palm turned in, fingers on toward the other hand */
        fingers = toward.clone().add(new Vector3(0, -0.15, 0)).normalize();
        palm = new Vector3(-s, -0.35, 0);
        break;
      case 'strap': /* over the top of a strap or handle */
        fingers = toward.clone().add(new Vector3(0, -0.6, 0)).normalize();
        palm = new Vector3(0, -1, 0.3);
        break;
      case 'touch':
        palm = wallNormal ? wallNormal.clone().negate() : new Vector3(0, 0, -1);
        fingers = new Vector3(0, 1, 0).addScaledVector(palm, -palm.y).normalize();
        if (fingers.lengthSq() < 1e-6) fingers.set(0, 0, -1);
        break;
      default: /* at rest: palm in, fingers down and forward */
        fingers = new Vector3(-s * 0.15, -0.5, -1).normalize();
        palm = new Vector3(-s, -0.2, 0);
    }
    return basisQuat(fingers, palm);
  }

  /** Wrist position that puts the palm contact point on `p` for a grip. */
  private wristFor(p: Vector3, grip: Grip, wallNormal?: Vector3): Vector3 {
    const q = this.handQuat(p, grip, this.reachSide, wallNormal);
    const contact = new Vector3(...PALM_CONTACT).applyQuaternion(q);
    return p.clone().sub(contact);
  }

  /** Flashlight orientation: the beam ahead and a little down, toward the middle of the view. */
  private flashlightQuat(): Quaternion {
    const aim = new Vector3(HANDS.flashlightAimIn, -Math.sin(HANDS.flashlightAimDown), -1).normalize();
    /* Base: thumb up, fingers forward; then turn the grip axis onto the aim. */
    const base = basisQuat(new Vector3(0, 0, -1), new Vector3(1, 0, 0));
    const gripAxis = new Vector3(...HANDS.gripAxis).normalize().applyQuaternion(base);
    return new Quaternion().setFromUnitVectors(gripAxis, aim).multiply(base).multiply(this.gripQuat());
  }

  /** The flashlight's frame in the hand's frame. */
  private gripQuat(): Quaternion { return this.flashlight.quaternion.clone(); }

  private leftRestWrist(handQ?: Quaternion): Vector3 {
    const q = handQ ?? this.flashlightQuat().multiply(this.gripQuat().invert());
    return new Vector3(...HANDS.restLeft).sub(new Vector3(...HANDS.gripCentre).applyQuaternion(q));
  }

  private advanceReach(dt: number): void {
    if (this.phase === 'rest' || !this.leg) return;
    const arm = this.arm(this.reachSide);
    const leg = this.leg;
    /* The goal moves with the target (and the camera). */
    if (this.reachTarget && (this.phase === 'final' || this.phase === 'contact')) leg.to.copy(this.wristFor(this.localOf(this.reachTarget), this.reachGrip)).add(this.palmFix);
    if (this.phase === 'hesitate') {
      this.hesitateLeft -= dt;
      /* Drawn back a little, fingers in, then on. */
      const back = leg.to.clone().sub(leg.from).normalize().multiplyScalar(-HANDS.hesitateDrawBackM * Math.sin(Math.PI * Math.min(1, 1 - this.hesitateLeft / HANDS.hesitateS)));
      this.planned.copy(leg.to).add(back);
      if (this.hesitateLeft <= 0 && this.reachTarget) {
        const goal = this.wristFor(this.localOf(this.reachTarget), this.reachGrip);
        this.leg = { from: arm.wrist.clone(), to: goal, t: 0, dur: this.legTime(arm.wrist, goal) };
        this.phase = 'final';
        this.settledFor = 0;
        arm.setShape(SHAPES.open);
      }
      return;
    }
    leg.t = Math.min(leg.dur, leg.t + dt);
    this.planned.lerpVectors(leg.from, leg.to, minJerk(leg.t / leg.dur));
    if (leg.t < leg.dur) {
      if (this.phase === 'final' && leg.t > leg.dur * HANDS.closeAt) arm.setShape(this.reachGrip === 'hand' ? SHAPES.clasp : this.reachGrip === 'strap' ? SHAPES.strap : SHAPES.flat);
      return;
    }
    if (this.phase === 'approach') {
      this.phase = 'hesitate';
      this.hesitateLeft = HANDS.hesitateS;
      arm.setShape(SHAPES.hesitant);
    } else if (this.phase === 'final' || this.phase === 'contact') {
      this.planned.copy(leg.to);
      /* Contact when the palm touches the target, or, for a target just past the arm's length,
         once the hand has held its closest point for settleS. */
      const settled = leg.t >= leg.dur && (this.settledFor += dt) >= HANDS.settleS;
      if (this.phase === 'final' && this.reachTarget && (settled || arm.palm().distanceTo(this.localOf(this.reachTarget)) < HANDS.contactToleranceM)) {
        this.phase = 'contact';
        this.resolveReach?.(true);
        this.resolveReach = null;
      }
    } else if (this.phase === 'return') {
      this.phase = 'rest';
      this.leg = null;
    }
  }
}

/** Quaternion whose frame has fingers along -z and the palm facing -y: given the wanted finger
    direction and palm normal. */
function basisQuat(fingers: Vector3, palm: Vector3): Quaternion {
  const z = fingers.clone().normalize().negate();
  const y = palm.clone().negate().addScaledVector(z, -palm.clone().negate().dot(z)).normalize();
  const x = new Vector3().crossVectors(y, z);
  return new Quaternion().setFromRotationMatrix(new Matrix4().makeBasis(x, y, z));
}

/** Builds Maren's arms (GPU meshing, cached in OPFS) and the rig. */
export async function buildHands(renderer: WebGPURenderer | null, opts: { cache?: GeneratorCache; mesher?: Mesher; packed?: (side: Side) => Promise<ArrayBuffer> } = {}): Promise<HandsRig> {
  const cache = opts.cache ?? new GeneratorCache(await opfsStore());
  const mesher = opts.mesher ?? (renderer ? gpuBodyMesher(renderer) : cpuBodyMesher);
  const arms = {} as Record<Side, SkinnedData>;
  for (const side of ['right', 'left'] as const) {
    const { data } = await cache.getOrBuild(`hands-${side}`, VERSION, { side, hands: HANDS, skin: SKIN, shapes: SHAPES.bind }, async () => (opts.packed ? opts.packed(side) : packSkinned((await armData(side, mesher)).data)));
    arms[side] = unpackSkinned(data);
  }
  return new HandsRig(arms.right, arms.left);
}
