/* The facility's cast (§7): Flesh Molds (three furniture variants sharing one breathing
   deformer), the Echo Wraith's one base body (its face borrowed from whoever it imitates), the
   cell creature that wears Maren's face, Carl Reedish, Ruth Hale and Thomas Cole.

   Bodies are SDF primitives on Tess's skeleton layout (§12 "20 to 40 SDF primitives per body"),
   meshed once in a standing rest pose and skinned into the rest by dual-quaternion skinning; the
   data side (moldData, figureData) is pure and runs in the cast worker (cast.worker.ts). */

import { tessBodyData, type TessPose } from './characters';
import { armData } from '../systems/hands';
import { Euler, Group, Mesh, Object3D, Quaternion, type BufferGeometry } from 'three';
import { MeshStandardNodeMaterial, type WebGPURenderer } from 'three/webgpu';
import {
  attribute, cos, float, mix, normalLocal, positionLocal, sin, smoothstep, uniform, vec3,
} from 'three/tsl';
import { CAST, MOLD, MOLD_BREATH_HZ, SKIN, TESS, WORLD_SEED, WRAITH } from '../core/tuning';
import type { VisemeKey } from '../audio/prosody';
import { ValueNoise1D, stream } from '../core/rng';
import { at, capsule, ellipsoid, folds, quatFromEuler, roundBox, union, valueNoise2, type Sdf } from './sdf';
import {
  Skeleton, SkinnedBody, bodyMaterial, gridBudget, meshSkinned, packSkinned, tessSkeleton, unpackSkinned,
  type Mesher, type PartDef, type PoseState, type SkinnedData, type SurfaceLook,
} from './characters';
import type { Grid } from './mesher';
import { buildHead, type Character, type Head } from './faces';
import type { GeneratorCache } from './opfs-cache';
import { addContourHull, spotBlack } from '../render/ink/gbuffer';
import { colourUniform } from '../render/renderer';

export const VERSION = 1;

/* ---------- Flesh Molds ---------- */

export type MoldKind = 'chair' | 'bench' | 'gurney';
export const MOLD_KINDS: readonly MoldKind[] = ['chair', 'bench', 'gurney'];

/** Seat (or mattress) height: the breathing reaches only above it (§7 one deformer). */
const SEAT_Y: Record<MoldKind, number> = { chair: 0.4, bench: 0.38, gurney: 0.72 };
const MOLD_GRID: Record<MoldKind, Grid> = {
  chair: { min: [-0.32, -0.02, -0.32], max: [0.32, 1.1, 0.32], n: [MOLD.gridCells, MOLD.gridCells, MOLD.gridCells] },
  bench: { min: [-0.78, -0.02, -0.3], max: [0.78, 0.6, 0.3], n: [MOLD.gridCells, MOLD.gridCells / 2, MOLD.gridCells / 2] },
  gurney: { min: [-0.36, -0.02, -1.06], max: [0.36, 1.0, 1.06], n: [MOLD.gridCells / 2, MOLD.gridCells / 2, MOLD.gridCells] },
};

function moldSkeleton(): Skeleton {
  return new Skeleton([{ name: 'root', parent: null, offset: [0, 0, 0] }]);
}

/** Vinyl with veins showing under it (§7): a vein where the warped noise crosses a thin band. */
function veinAt(x: number, y: number, z: number): boolean {
  const n = valueNoise2(x * MOLD.veinScale + z * 3.1, y * MOLD.veinScale - z * 2.3, WORLD_SEED + 11);
  return Math.abs(n - 0.5) < 0.035;
}

export function moldParts(kind: MoldKind): PartDef[] {
  const legs = (hx: number, hz: number, h: number): PartDef[] => [-1, 1].flatMap((sx) => [-1, 1].map((sz): PartDef => ({
    bone: 'root', layer: 1, tag: 'metal', sdf: capsule([sx * hx, 0.01, sz * hz], [sx * hx, h, sz * hz], 0.016),
  })));
  const soft = (x: number, y: number, z: number): string => (veinAt(x, y, z) ? 'vein' : 'vinyl');
  if (kind === 'chair') return [
    { bone: 'root', layer: 0, tag: soft, sdf: at([0, 0.46, 0], roundBox([0.46, 0.09, 0.44], 0.035)) },
    { bone: 'root', layer: 0, tag: soft, sdf: at([0, 0.78, 0.2], roundBox([0.44, 0.5, 0.08], 0.035), quatFromEuler(-0.12, 0, 0)) },
    ...legs(0.19, 0.18, 0.43),
  ];
  if (kind === 'bench') return [
    { bone: 'root', layer: 0, tag: soft, sdf: at([0, 0.44, 0], roundBox([1.4, 0.09, 0.42], 0.035)) },
    ...legs(0.64, 0.17, 0.41),
  ];
  return [
    { bone: 'root', layer: 0, tag: soft, sdf: at([0, 0.8, 0], roundBox([0.62, 0.13, 1.9], 0.05)) },
    { bone: 'root', layer: 1, tag: 'metal', sdf: at([0, 0.7, 0], roundBox([0.6, 0.04, 1.84], 0.012)) },
    { bone: 'root', layer: 1, tag: 'metal', sdf: at([0, 0.86, -0.82], roundBox([0.5, 0.12, 0.14], 0.04), quatFromEuler(-0.3, 0, 0)) },
    ...legs(0.26, 0.84, 0.7),
  ];
}

const MOLD_LOOK: Record<string, SurfaceLook> = {
  vinyl: { colour: MOLD.vinyl, spot: 0 },
  vein: { colour: MOLD.skin, spot: 0.6 },
  metal: { colour: MOLD.metal, spot: 0 },
};

/** Meshes one mold variant (pure: runs in the cast worker). */
export async function moldData(kind: MoldKind, mesher: Mesher): Promise<SkinnedData> {
  const r = await meshSkinned(moldSkeleton(), moldParts(kind), {
    k: [0.03, 0.012, 0.006], grid: () => MOLD_GRID[kind], triangles: MOLD.triangles[kind], ao: [0.01, 0.03, 0.06],
    look: (t) => MOLD_LOOK[t] ?? MOLD_LOOK.vinyl!, mesher,
  });
  return r.data;
}

/** Shared clock for every breathing mold (seconds). */
export const moldTime = uniform(0);

/** A mold or an ordinary piece of furniture: the same mesh; only a mold breathes (§4 counter
    "watch for the breathing") and can be revealed by a photograph (its skin shows). */
export class MoldMesh {
  readonly mesh: Mesh;
  /** 0 still (furniture), 1 full breath. */
  readonly breath = uniform(0);
  /** 0 disguised, 1 revealed (photographed). */
  readonly reveal = uniform(0);
  /** Rate multiplier: the slow pulse at rest, faster while lunging. */
  readonly rate = uniform(1);

  constructor(data: SkinnedData, readonly kind: MoldKind, phase: number) {
    const m = bodyMaterial();
    const seat = SEAT_Y[kind];
    const mask = smoothstep(seat, seat + 0.12, positionLocal.y);
    const pulse = sin(moldTime.mul(this.rate).mul(Math.PI * 2 * MOLD_BREATH_HZ).add(phase)).mul(0.5).add(0.5);
    m.positionNode = positionLocal.add(normalLocal.mul(mask.mul(pulse).mul(this.breath).mul(MOLD.breathAmpM)));
    const skin = colourUniform(MOLD.skin);
    const tint = attribute('tint', 'vec3');
    const ao = attribute('ao', 'float');
    const flesh = mix(tint, skin, mask.mul(this.reveal));
    m.colorNode = flesh.mul(mix(float(0.55), float(1), smoothstep(0.2, 0.9, ao))).mul(vec3(1).sub(mask.mul(this.reveal).mul(cos(positionLocal.x.mul(40)).mul(0.08))));
    spotBlack(m, attribute('spot', 'float').mul(float(1).sub(this.reveal.mul(0.4))));
    const geo = new SkinnedBody(data, m, `mold-${kind}`, 1.4).mesh.geometry as BufferGeometry;
    this.mesh = new Mesh(geo, m);
    this.mesh.name = `mold-${kind}`;
    this.mesh.castShadow = this.mesh.receiveShadow = true;
    addContourHull(this.mesh);
  }
}

/* ---------- Figures: Carl, Ruth, Thomas, the wraith, the cell creature ---------- */

export type FigureKind = 'carl' | 'ruth' | 'thomas' | 'wraith' | 'creature';
export type FigurePose = 'stand' | 'reach' | 'glass' | 'sit' | 'stir' | 'hunch' | 'slump' | 'lie';

const T = TESS;
type Rot = Partial<Record<string, readonly [number, number, number]>>;
const POSES: Record<FigurePose, { rootY: number; rot: Rot }> = {
  stand: { rootY: T.pelvisY, rot: { upperArmR: [0, 0, -0.08], upperArmL: [0, 0, 0.08] } },
  reach: { rootY: T.pelvisY, rot: { upperArmR: [-1.3, 0, -0.12], forearmR: [-0.25, 0, 0], handR: [0.2, 0, 0], upperArmL: [0, 0, 0.08], head: [0.1, 0, 0] } },
  glass: { rootY: T.pelvisY, rot: { upperArmR: [-2.25, 0, -0.1], forearmR: [-0.35, 0, 0], handR: [1.2, 0, 0], upperArmL: [0, 0, 0.06], neck: [0.15, 0, 0], head: [-0.05, 0.1, 0] } },
  sit: { rootY: T.pelvisY * 0.5, rot: { thighR: [-1.5, 0, 0], thighL: [-1.5, 0, 0], shinR: [1.5, 0, 0], shinL: [1.5, 0, 0], upperArmR: [-0.4, 0, -0.1], upperArmL: [-0.4, 0, 0.1], forearmR: [-0.9, 0, 0], forearmL: [-0.9, 0, 0] } },
  stir: { rootY: T.pelvisY, rot: { upperArmR: [-0.75, 0, 0.25], forearmR: [-1.1, 0, 0], upperArmL: [-0.3, 0, 0.1], forearmL: [-0.8, 0, 0], neck: [0.25, 0, 0], head: [0.15, -0.1, 0] } },
  hunch: { rootY: T.pelvisY, rot: { spine: [0.2, 0, 0], chest: [0.2, 0, 0], neck: [0.35, 0, 0], head: [-0.25, 0.15, 0.1], upperArmR: [0.1, 0, -0.05], upperArmL: [0.1, 0, 0.05] } },
  slump: { rootY: T.pelvisY, rot: { spine: [0.15, 0, 0.05], chest: [0.25, 0, 0], neck: [0.3, 0, 0], head: [0.35, 0, 0.1], upperArmR: [0.05, 0, -0.05], upperArmL: [0.05, 0, 0.05] } },
  lie: { rootY: T.pelvisY, rot: { upperArmR: [0, 0, -0.12], upperArmL: [0, 0, 0.12], head: [-0.1, 0.4, 0] } },
};

function hand(side: 1 | -1, long = 1): Sdf {
  const parts: Sdf[] = [at([0, -0.048, 0], roundBox([0.078, 0.094, 0.028], 0.012))];
  for (let i = 0; i < 4; i++) {
    const x = side * (i - 1.5) * 0.019, len = ([0.07, 0.078, 0.074, 0.06][i] as number) * long;
    parts.push(capsule([x, -0.092, 0.002], [x * 1.08, -0.092 - len, 0.01], 0.0098, 0.0085));
  }
  parts.push(capsule([-side * 0.036, -0.02, 0.012], [-side * 0.052, -0.07, 0.034], 0.0115, 0.0095));
  return union(0.011, ...parts);
}

/** A standing body: torso, limbs, hands and feet, dressed by `dress` (tags per bone). */
function body(dress: { torso: string; legs: string; arms: string; feet: string; skin: string }, girth = 1, limb = 1): PartDef[] {
  const g = girth, l = limb;
  const parts: PartDef[] = [
    { bone: 'pelvis', layer: 0, tag: dress.legs, sdf: at([0, -0.02, -0.01], ellipsoid([0.165 * g, 0.115, 0.12 * g])) },
    { bone: 'spine', layer: 0, tag: dress.torso, sdf: at([0, 0.06, 0.005], ellipsoid([0.15 * g, 0.1, 0.11 * g])) },
    { bone: 'chest', layer: 0, tag: dress.torso, sdf: at([0, 0.14, 0], roundBox([0.33 * g, 0.27, 0.2 * g], 0.085)) },
    ...[1, -1].map((x): PartDef => ({ bone: 'chest', layer: 0, tag: dress.torso, sdf: at([x * 0.155 * g, 0.24, -0.008], ellipsoid([0.07, 0.058, 0.078])) })),
    { bone: 'neck', layer: 1, tag: dress.skin, sdf: capsule([0, -0.02, 0], [0, 0.1, 0.012], 0.047 * g) },
  ];
  for (const s of ['R', 'L'] as const) {
    const x: 1 | -1 = s === 'L' ? 1 : -1;
    parts.push({ bone: `upperArm${s}`, layer: 1, tag: dress.arms, sdf: capsule([0, 0.01, 0], [0, -T.upperArmM + 0.01, 0], 0.056 * l, 0.048 * l) });
    parts.push({ bone: `forearm${s}`, layer: 1, tag: dress.arms, sdf: capsule([0, 0, 0], [0, -T.forearmM + 0.03, 0], 0.048 * l, 0.04 * l) });
    parts.push({ bone: `hand${s}`, layer: 2, tag: dress.skin, sdf: hand(x, l > 1 ? 1.6 : 1) });
    parts.push({ bone: `thigh${s}`, layer: 0, tag: dress.legs, sdf: capsule([0, 0, 0], [0, -T.thighM, 0.005], 0.082 * g, 0.06 * l) });
    parts.push({ bone: `shin${s}`, layer: 1, tag: (_x, y) => (y < -T.shinM + 0.12 ? dress.feet : dress.legs), sdf: capsule([0, 0, 0], [0, -T.shinM + 0.02, 0], 0.056 * l, 0.046 * l) });
    parts.push({ bone: `foot${s}`, layer: 1, tag: dress.feet, sdf: at([0, -0.045, 0.06], roundBox([0.1, 0.08, 0.26], 0.034)) });
  }
  return parts;
}

export function figureParts(kind: FigureKind): PartDef[] {
  switch (kind) {
    case 'carl': return [
      ...body({ torso: 'coverall', legs: 'coverall', arms: 'coverall', feet: 'boot', skin: 'skin' }, 1.08),
      /* The IV line taped to his arm (§7). */
      { bone: 'forearmL', layer: 2, tag: 'tape', sdf: at([0, -0.14, 0.03], roundBox([0.07, 0.05, 0.02], 0.006)) },
      { bone: 'forearmL', layer: 2, tag: 'tape', sdf: capsule([0, -0.14, 0.045], [0.02, 0.1, 0.07], 0.004) },
      { bone: 'chest', layer: 2, tag: 'tape', sdf: at([0.09, 0.2, 0.1], roundBox([0.08, 0.04, 0.01], 0.004)) },
    ];
    case 'ruth': return [
      ...body({ torso: 'cardigan', legs: 'nightdress', arms: 'cardigan', feet: 'skin', skin: 'skin' }, 0.95),
      /* A nightdress to the shins under the cardigan. */
      { bone: 'pelvis', layer: 0, tag: 'nightdress', sdf: capsule([0, 0, 0], [0, -0.62, 0.02], 0.2, 0.24) },
      { bone: 'chest', layer: 2, tag: 'cardigan', sdf: capsule([0, 0.02, 0.105], [0, 0.26, 0.095], 0.008) },
    ];
    case 'thomas': return [
      ...body({ torso: 'cardigan', legs: 'shirt', arms: 'cardigan', feet: 'boot', skin: 'skin' }, 1.05),
      { bone: 'chest', layer: 2, tag: 'shirt', sdf: at([0, 0.25, 0.08], roundBox([0.1, 0.08, 0.04], 0.02)) },
    ];
    case 'wraith': return [
      ...body({ torso: 'cloth', legs: 'cloth', arms: 'cloth', feet: 'cloth', skin: 'skin' }, 0.82, 1.15),
      /* A ragged shroud from the chest to the ankles. */
      { bone: 'pelvis', layer: 0, tag: 'cloth', sdf: folds(0.012, 9, 6, WORLD_SEED + 23, capsule([0, 0.25, 0], [0, -0.82, 0.02], 0.17, 0.25)) },
    ];
    case 'creature': return [
      ...body({ torso: 'gown', legs: 'skin', arms: 'skin', feet: 'skin', skin: 'skin' }, 0.92),
      { bone: 'pelvis', layer: 0, tag: 'gown', sdf: capsule([0, 0.05, 0], [0, -0.45, 0.02], 0.19, 0.22) },
    ];
  }
}

const FIGURE_LOOK: Record<FigureKind, Record<string, SurfaceLook>> = {
  carl: { coverall: { colour: CAST.carl.colours.coverall, spot: 0 }, skin: { colour: CAST.carl.colours.skin, spot: 0 }, tape: { colour: CAST.carl.colours.tape, spot: 0 }, boot: { colour: CAST.carl.colours.boot, spot: 1 } },
  ruth: { cardigan: { colour: CAST.ruth.colours.cardigan, spot: 0 }, nightdress: { colour: CAST.ruth.colours.nightdress, spot: 0 }, skin: { colour: CAST.ruth.colours.skin, spot: 0 } },
  thomas: { cardigan: { colour: CAST.thomas.colours.cardigan, spot: 0 }, shirt: { colour: CAST.thomas.colours.shirt, spot: 0 }, skin: { colour: CAST.thomas.colours.skin, spot: 0 }, flour: { colour: CAST.thomas.colours.flour, spot: 0 }, boot: { colour: '#2A2622', spot: 1 } },
  wraith: { cloth: { colour: WRAITH.cloth, spot: WRAITH.threadSpot }, skin: { colour: '#8C8680', spot: 0.3 } },
  creature: { gown: { colour: '#CFC8B6', spot: 0 }, skin: { colour: '#B9A08E', spot: 0 } },
};

const FIGURE_TRIANGLES: Record<FigureKind, number> = {
  carl: CAST.carl.triangles - 6000, ruth: CAST.ruth.triangles - 6000, thomas: CAST.thomas.triangles - 6000, wraith: WRAITH.triangles, creature: WRAITH.triangles,
};

/** Meshes a figure in its standing rest pose (pure: runs in the cast worker). */
export async function figureData(kind: FigureKind, mesher: Mesher): Promise<SkinnedData> {
  const skel = tessSkeleton();
  poseSkeleton(skel, 'stand');
  const look = FIGURE_LOOK[kind];
  const r = await meshSkinned(skel, figureParts(kind), {
    k: CAST.smoothK, grid: (s) => gridBudget(s.extentPoints(), T.gridMarginM, CAST.gridCells), triangles: FIGURE_TRIANGLES[kind], ao: T.aoDistances,
    look: (tag) => look[tag] ?? Object.values(look)[0]!, mesher,
    /* Thomas Cole: flour on his sleeves (§7 "flour on his sleeves"). */
    retag: (tag, bone, local) => (kind === 'thomas' && bone.startsWith('forearm') && valueNoise2(local.x * 40, local.y * 40, WORLD_SEED + 31) > 0.62 ? 'flour' : tag),
  });
  return r.data;
}

function poseSkeleton(skel: Skeleton, pose: FigurePose): void {
  const def = POSES[pose];
  skel.rootPos.set(0, def.rootY, 0);
  for (let i = 0; i < skel.count; i++) {
    const r = def.rot[skel.defs[i]!.name];
    if (r) skel.local[i]!.setFromEuler(new Euler(r[0], r[1], r[2]));
    else skel.local[i]!.identity();
  }
  skel.fk();
}

const FIGURE_SCALE: Record<FigureKind, number> = {
  carl: CAST.carl.scale, ruth: CAST.ruth.scale, thomas: CAST.thomas.scale, wraith: WRAITH.heightM / 1.66, creature: 1,
};

/** A figure in the scene: one skinned body, a borrowed or own head, a procedural idle and gait.
    Creatures (wraith, cell creature) are skinned on twos (§5 "creatures move on twos"). */
export class Figure {
  readonly root = new Group();
  readonly body: SkinnedBody;
  readonly skeleton = tessSkeleton();
  readonly handAnchor = new Object3D();
  head: Head | null = null;
  private readonly poses: Record<FigurePose, PoseState>;
  private from: PoseState;
  private target: FigurePose = 'stand';
  private blendT = 1;
  private blendS = 0;
  private gaitPhase = 0;
  private gaitSpeed = 0;
  private timeS = 0;
  private frame = 0;
  private readonly sway: ValueNoise1D;
  private mouth: { keys: VisemeKey[]; t: number; dur: number } | null = null;

  constructor(readonly kind: FigureKind, data: SkinnedData) {
    this.root.name = `figure-${kind}`;
    const inner = new Group();
    inner.scale.setScalar(FIGURE_SCALE[kind]);
    this.root.add(inner);
    this.body = new SkinnedBody(data, bodyMaterial(), `figure-${kind}-body`, 1.3);
    inner.add(this.body.mesh, this.handAnchor);
    this.poses = Object.fromEntries((Object.keys(POSES) as FigurePose[]).map((p) => {
      const s = tessSkeleton();
      poseSkeleton(s, p);
      return [p, s.snapshot()];
    })) as Record<FigurePose, PoseState>;
    this.from = this.poses.stand;
    this.sway = new ValueNoise1D(stream(`figure-sway:${kind}`), 64);
    addContourHull(this.root);
    this.body.syncHulls();
    this.update(0, true);
  }

  attachHead(h: Head): void {
    this.head = h;
    (this.root.children[0] as Group).add(h.group);
    addContourHull(h.group);
  }

  get pose(): FigurePose { return this.target; }

  setPose(p: FigurePose, transitionS = 0.6): void {
    if (p === this.target && this.blendT >= 1) return;
    this.from = this.skeleton.snapshot();
    this.target = p;
    this.blendS = transitionS;
    this.blendT = transitionS > 0 ? 0 : 1;
  }

  setGait(speedMps: number): void { this.gaitSpeed = Math.max(0, speedMps); }

  /** Moves the mouth through a viseme timeline (a spoken line). */
  speak(keys: VisemeKey[], durationS: number): void { this.mouth = { keys, t: 0, dur: durationS }; }

  update(dt: number, force = false): void {
    this.timeS += dt;
    this.frame++;
    if (this.blendT < 1) this.blendT = Math.min(1, this.blendT + dt / Math.max(1e-3, this.blendS));
    const onTwos = this.kind === 'wraith' || this.kind === 'creature';
    if (!force && onTwos && this.frame % 2) return;
    const skel = this.skeleton, to = this.poses[this.target];
    const e = this.blendT * this.blendT * (3 - 2 * this.blendT);
    skel.rootPos.lerpVectors(this.from.root, to.root, e);
    for (let i = 0; i < skel.count; i++) skel.local[i]!.slerpQuaternions(this.from.rot[i]!, to.rot[i]!, e);
    /* Breath and weight shift (§7 idles), then the gait (§7 "a gait generator"). */
    const breath = Math.sin(this.timeS * 1.6) * 0.02;
    const shift = (this.sway.sample(this.timeS * 0.3) - 0.5) * 0.06;
    rotate(skel, 'chest', breath, 0, 0);
    rotate(skel, 'pelvis', 0, 0, shift);
    if (this.gaitSpeed > 0.05) {
      this.gaitPhase += dt * this.gaitSpeed * 2.2;
      const s = Math.sin(this.gaitPhase), amp = Math.min(0.55, this.gaitSpeed * 0.3);
      rotate(skel, 'thighL', -s * amp, 0, 0);
      rotate(skel, 'thighR', s * amp, 0, 0);
      rotate(skel, 'shinL', Math.max(0, s) * amp * 1.3, 0, 0);
      rotate(skel, 'shinR', Math.max(0, -s) * amp * 1.3, 0, 0);
      rotate(skel, 'upperArmL', s * amp * 0.5, 0, 0);
      rotate(skel, 'upperArmR', -s * amp * 0.5, 0, 0);
      skel.rootPos.y += Math.abs(Math.cos(this.gaitPhase)) * 0.02;
    }
    skel.fk();
    this.body.skin(skel);
    const hr = skel.idx('handR');
    skel.pointIn(hr, [0, -T.palmM, T.palmFrontM], this.handAnchor.position);
    skel.quatOf(hr, this.handAnchor.quaternion);
    if (this.head) {
      const hi = skel.idx('head');
      skel.pointIn(hi, T.headOffset, this.head.group.position);
      skel.quatOf(hi, this.head.group.quaternion);
      if (this.mouth) {
        this.mouth.t += dt * (onTwos ? 2 : 1);
        this.head.speak(this.mouth.keys, this.mouth.t, this.mouth.dur);
        if (this.mouth.t > this.mouth.dur) this.mouth = null;
      }
    }
  }
}

const tmpQ = new Quaternion();
function rotate(skel: Skeleton, bone: string, x: number, y: number, z: number): void {
  const q = skel.local[skel.idx(bone)]!;
  q.multiply(tmpQ.setFromEuler(new Euler(x, y, z)));
}

/* ---------- Building on the main thread from worker data ---------- */

/** A source of packed mesh data: the cast worker, or meshing in place (tests). */
export type CastSource = (job: CastJob) => Promise<ArrayBuffer>;
export type CastJob = { type: 'mold'; kind: MoldKind } | { type: 'figure'; kind: FigureKind } | { type: 'tess'; pose: TessPose } | { type: 'arm'; side: 'right' | 'left' };

/** The data side of a job (also what the worker runs). */
export async function castJobData(job: CastJob, mesher: Mesher): Promise<ArrayBuffer> {
  /* Tess and Maren's arms go through the worker too (BACKLOG 2): same data, off the main thread. */
  if (job.type === 'tess') return packSkinned((await tessBodyData(job.pose, mesher)).data);
  if (job.type === 'arm') return packSkinned((await armData(job.side, mesher)).data);
  const data = job.type === 'mold' ? await moldData(job.kind, mesher) : await figureData(job.kind, mesher);
  return packSkinned(data);
}

export async function castData(job: CastJob, source: CastSource, cache?: GeneratorCache): Promise<SkinnedData> {
  if (job.type === 'tess' || job.type === 'arm') throw new Error('castData: Tess and the arms are cached by their own builders');
  const key = job.type === 'mold' ? `cast-mold-${job.kind}` : `cast-figure-${job.kind}`;
  const params = { job, cast: CAST, mold: MOLD, wraith: WRAITH, tess: T, skin: SKIN, poses: POSES };
  if (!cache) return unpackSkinned(await source(job));
  const { data } = await cache.getOrBuild(key, VERSION, params, () => source(job));
  return unpackSkinned(data);
}

/** Builds a figure; `face` is the head it wears (a wraith borrows one, §7). */
export async function buildFigure(renderer: WebGPURenderer, kind: FigureKind, face: Character | null, source: CastSource, cache?: GeneratorCache): Promise<Figure> {
  const f = new Figure(kind, await castData({ type: 'figure', kind }, source, cache));
  if (face) {
    const head = await buildHead(renderer, face, cache ? { cache } : {});
    f.attachHead(head);
    if (kind === 'wraith' && face === 'thomas') washHalf(head);
  }
  f.update(0, true);
  return f;
}

/** Thomas Cole's face as the wraith wears it: half crisp ink, half soft wash (§7). */
function washHalf(head: Head): void {
  const m = head.skin.material as MeshStandardNodeMaterial;
  const wash = colourUniform(CAST.thomas.colours.flour);
  const side = smoothstep(-0.01, 0.02, positionLocal.x.mul(WRAITH.washSide));
  const base = m.colorNode ?? vec3(0.75, 0.65, 0.58);
  m.colorNode = mix(base as never, wash, side.mul(0.7));
  m.needsUpdate = true;
}

export async function buildMold(kind: MoldKind, phase: number, source: CastSource, cache?: GeneratorCache): Promise<MoldMesh> {
  return new MoldMesh(await castData({ type: 'mold', kind }, source, cache), kind, phase);
}
