/* Face generator (§7 "Faces use 12 procedural mouth shapes (visemes) driven by the speech
   synthesizer, plus brow, lid and eye controls"; §12 "Parametric head: 30 controls (jaw, brow,
   nose, cheek, age lines) plus 12 mouth shapes ... Face mesh and blend shapes").

   The head is an SDF of about 30 primitives set by the 30 controls below, meshed on the GPU
   with the same marching cubes as the bodies and cached in OPFS. The mouth is carved as a slit
   between the lips opening into a cavity, so the lips part for real onto a dark interior with
   teeth and a tongue. After meshing:
     - eight blend shapes are computed from the vertex positions (jaw, wide, round, tuck, press,
       upper lip, brow raise, brow furrow) and stored as morph targets;
     - each of the 12 visemes is a weight vector over those blend shapes (VISEME_SHAPES in
       tuning), so the mouth on screen comes from the same phoneme timeline as the voice (§8
       "Lips. The same phoneme timeline drives the 12 mouth shapes, so lip sync is exact by
       construction").
   Eyes are separate spheres in carved sockets, with upper lids that close for blinks. */

import {
  BoxGeometry, BufferAttribute, BufferGeometry, CatmullRomCurve3, Color, Group, Mesh, SphereGeometry, TubeGeometry, Vector3,
} from 'three';
import { MeshStandardNodeMaterial, type Node, type WebGPURenderer } from 'three/webgpu';
import { abs, attribute, clamp, dot, float, length, max, mix, normalize, positionLocal, smoothstep, uniform, vec2, vec3 } from 'three/tsl';
import {
  at, capsule, ellipsoid, evalSdf, folds, quatFromEuler, roundBox, sphere, subtract, union, type Sdf, type Vec3,
} from './sdf';
import { fieldCpu, meshOnGpu, shade, simplify, trianglesCpu, weld, type Grid } from './mesher';
import { GeneratorCache, opfsStore, packMesh, unpackMesh, type PackedMesh } from './opfs-cache';
import { FACE, FACE_HAIR_SPOT, FACE_PRESETS, VISEME_SHAPES, WORLD_SEED } from '../core/tuning';
import { MAREN_FACE_AGE_65 } from '../core/tuning';
import { spotBlack } from '../render/ink/gbuffer';
import { VISEMES } from '../audio/phonemes';
import type { VisemeKey } from '../audio/prosody';

export const VERSION = 1;

/* ---------- The 30 controls ---------- */

export const FACE_CONTROLS = [
  'headWidth', 'headHeight', 'headDepth', 'foreheadSlope', 'browRidge', 'browHeight',
  'eyeSpacing', 'eyeSize', 'eyeDepth', 'noseLength', 'noseWidth', 'noseBridge', 'noseTip',
  'cheekbone', 'cheekFullness', 'gaunt', 'jawWidth', 'jawLength', 'chinSize', 'chinForward',
  'mouthWidth', 'mouthHeight', 'lipUpper', 'lipLower', 'earSize', 'neckWidth', 'age',
  'asymmetry', 'hairVolume', 'hairLength',
] as const;
export type FaceControl = (typeof FACE_CONTROLS)[number];
export type FaceControls = Record<FaceControl, number>;
export type Character = keyof typeof FACE_PRESETS;

export function faceControls(overrides: Partial<FaceControls> = {}): FaceControls {
  const c = Object.fromEntries(FACE_CONTROLS.map((k) => [k, 0])) as FaceControls;
  for (const k of FACE_CONTROLS) {
    const v = overrides[k];
    if (v !== undefined) c[k] = Math.max(-1, Math.min(1, v));
  }
  return c;
}

/** Maren is 65 (§3 D-01): her controls come from MAREN_FACE_AGE_65, not the P1 preset. */
export const characterControls = (who: Character): FaceControls =>
  faceControls((who === 'maren' ? MAREN_FACE_AGE_65.controls : FACE_PRESETS[who]) as Partial<FaceControls>);

/** What a head carries beyond the 30 controls: gathered hair, and the hair's colour and ink. */
export interface HeadExtras {
  /** Hair tied back into a bun on the nape (§7 Maren "grey hair tied back"). */
  bun?: { r: number; y: number; z: number };
  hairColour: string;
  /** 1 dark hair drawn as solid ink, 0 grey hair shaded like skin. */
  hairSpot: number;
}

export function characterExtras(who: Character): HeadExtras {
  if (who === 'maren') return { bun: { ...MAREN_FACE_AGE_65.bun }, hairColour: MAREN_FACE_AGE_65.hairColour, hairSpot: MAREN_FACE_AGE_65.hairSpot };
  return { hairColour: FACE.hairColour, hairSpot: FACE_HAIR_SPOT[who] };
}

/* ---------- Layout: where the features sit for a set of controls ---------- */

export interface HeadLayout {
  craniumR: Vec3;
  eye: { x: number; y: number; z: number; r: number; rightLift: number };
  browY: number;
  mouth: { y: number; z: number; halfW: number };
  jawPivot: Vec3;
}

export function headLayout(c: FaceControls): HeadLayout {
  const W = 0.072 * (1 + 0.08 * c.headWidth), H = 0.1 * (1 + 0.06 * c.headHeight), D = 0.095 * (1 + 0.06 * c.headDepth);
  const eyeY = 0.006;
  return {
    craniumR: [W, H * 0.95, D],
    eye: { x: 0.031 * (1 + 0.08 * c.eyeSpacing), y: eyeY, z: 0.064 - 0.004 * c.eyeDepth, r: 0.0118 * (1 + 0.08 * c.eyeSize), rightLift: 0.0018 * c.asymmetry },
    browY: eyeY + 0.024 + 0.004 * c.browHeight,
    mouth: { y: -0.062 + 0.004 * c.mouthHeight - 0.004 * c.jawLength, z: 0.086, halfW: 0.024 * (1 + 0.12 * c.mouthWidth) },
    jawPivot: [0, -0.005, -0.02],
  };
}

/* ---------- The head SDF ---------- */

/** The mouth: a slit between the lips opening into a cavity behind them. */
export function mouthSdf(L: HeadLayout): { slit: Sdf; cavity: Sdf } {
  const { y: my, z: mz, halfW: mw } = L.mouth;
  return {
    slit: at([0, my, mz + 0.006], roundBox([mw * 2, FACE.slitM, 0.032], FACE.slitM * 0.35)),
    cavity: at([0, my - 0.002, mz - 0.03], ellipsoid([mw * 0.85, 0.013, 0.022])),
  };
}

export function headSdf(c: FaceControls, extras?: HeadExtras): { skin: Sdf; hair: Sdf; all: Sdf; layout: HeadLayout } {
  const L = headLayout(c);
  const k = FACE.smoothK;
  const [W, Hc, D] = L.craniumR;
  const { x: ex, y: ey, z: ez, r: er, rightLift } = L.eye;
  const { y: my, halfW: mw } = L.mouth;
  const mirror = (f: (s: number) => Sdf): Sdf[] => [f(-1), f(1)];

  const cranium = at([0, 0.02, -0.01], ellipsoid([W, Hc, D]), quatFromEuler(0.12 * c.foreheadSlope, 0, 0));
  const brow = at([0, L.browY - 0.002, 0.068], ellipsoid([0.055, 0.011, 0.02 * (1 + 0.3 * c.browRidge)]));
  const midface = at([0, -0.03, 0.03], ellipsoid([0.058, 0.055, 0.062]));
  const cheekbones = mirror((s) => at([s * 0.042, -0.012, 0.05], ellipsoid([0.022, 0.015, 0.021].map((v) => v * (1 + 0.25 * c.cheekbone)) as unknown as Vec3)));
  const fullR = 0.021 * Math.max(0.4, 1 + 0.3 * c.cheekFullness - 0.3 * c.gaunt);
  const cheeks = mirror((s) => at([s * 0.037, -0.046, 0.045], ellipsoid([fullR, fullR, fullR])));
  const jaw = at([0, -0.062 - 0.008 * c.jawLength, 0.018], ellipsoid([0.055 * (1 + 0.12 * c.jawWidth), 0.044, 0.058]));
  const chin = at([0, -0.1 - 0.008 * c.jawLength, 0.058 + 0.008 * c.chinForward], ellipsoid([0.02 * (1 + 0.2 * c.chinSize), 0.018, 0.019]));
  const muzzle = at([0, my + 0.002, 0.062], ellipsoid([0.034, 0.028, 0.026]));
  const upperLip = union(0.008,
    capsule([-mw, my + 0.004, 0.077], [mw, my + 0.004, 0.077], 0.0062 * (1 + 0.25 * c.lipUpper)),
    at([0, my + 0.005, 0.08], ellipsoid([mw * 0.8, 0.0058 * (1 + 0.25 * c.lipUpper), 0.008])));
  const lowerLip = at([0, my - 0.0062, 0.078], ellipsoid([mw * 0.86, 0.0072 * (1 + 0.25 * c.lipLower), 0.0095]));
  const noseEnd: Vec3 = [0, -0.03 - 0.006 * c.noseLength, 0.106 + 0.006 * c.noseLength];
  const nose = union(0.01,
    capsule([0, ey + 0.006, 0.074], noseEnd, 0.0062 * (1 + 0.2 * c.noseBridge), 0.0085),
    at(noseEnd, sphere(0.0105 * (1 + 0.2 * c.noseTip))),
    ...mirror((s) => at([s * 0.012 * (1 + 0.25 * c.noseWidth), noseEnd[1] - 0.002, noseEnd[2] - 0.013], sphere(0.0085))));
  const ears = mirror((s) => at([s * (W + 0.003), 0.0, -0.01], ellipsoid([0.008, 0.028 * (1 + 0.2 * c.earSize), 0.017]), quatFromEuler(0, s * 0.25, 0)));
  const neck = capsule([0, -0.07, -0.022], [0, -0.112, -0.03], 0.047 * (1 + 0.15 * c.neckWidth));

  let skin: Sdf = union(k, cranium, brow, midface, ...cheekbones, ...cheeks, jaw, chin, muzzle, neck);
  skin = union(0.012, skin, nose, ...ears);
  skin = union(0.008, skin, upperLip, lowerLip);
  /* Carving: eye sockets, the line between the lips, and with age the creases. */
  const sockets = mirror((s) => at([s * ex, ey + (s > 0 ? rightLift : 0), ez + 0.004], sphere(er + 0.0042)));
  skin = subtract(0.008, skin, union(0, ...sockets));
  const mouth = mouthSdf(L);
  skin = subtract(0.003, skin, union(0.004, mouth.slit, mouth.cavity));
  if (c.gaunt > 0.15) skin = subtract(0.02, skin, union(0, ...mirror((s) => at([s * 0.071, 0.03, 0.045], sphere(0.014 * c.gaunt)))));
  /* Hair: a cap over the cranium cut back to a hairline, with a back mass for longer hair,
     grooved into strands. Baldness (hairVolume below 0) cuts the crown away. */
  const thick = 0.006 + 0.006 * c.hairVolume;
  let hair: Sdf = at([0, 0.024, -0.014], ellipsoid([W + thick, Hc + thick, D + thick + 0.002]));
  const cuts: Sdf[] = [at([0, -0.05, 0.062], ellipsoid([0.082, 0.098, 0.074])), at([0, -0.11, 0], ellipsoid([0.12, 0.07, 0.12]))];
  if (c.hairVolume < 0) cuts.push(at([0, 0.13, 0.02], ellipsoid([0.075, 0.05 * -c.hairVolume + 0.005, 0.09])));
  hair = subtract(0.01, hair, union(0, ...cuts));
  if (c.hairLength > 0) {
    const back = at([0, -0.03 - 0.03 * c.hairLength, -0.058], ellipsoid([0.074, 0.07 + 0.04 * c.hairLength, 0.046]));
    hair = union(0.02, hair, back);
  }
  if (extras?.bun) {
    /* Drawn back from the crown into a bun, with a twist of hair gathering into it. */
    const b = extras.bun;
    hair = union(0.014, hair, at([0, b.y, b.z], ellipsoid([b.r * 1.08, b.r * 0.9, b.r * 0.8])), capsule([0, b.y + 0.03, b.z + 0.02], [0, b.y + 0.004, b.z - 0.004], b.r * 0.42));
  }
  hair = folds(0.0022, 48, 3, WORLD_SEED, hair);
  const all = union(0.004, skin, hair);
  return { skin, hair, all, layout: L };
}

export const HEAD_GRID: Grid = { min: FACE.gridMin, max: FACE.gridMax, n: FACE.gridCells };

/* ---------- Per-vertex tint: skin, lips, brows, hair ---------- */

function tints(positions: Float32Array, skin: Sdf, hair: Sdf, L: HeadLayout, colours: { skin: Color; lip: Color; hair: Color; mouth: Color }, hairSpot: number): { tint: Float32Array; spot: Float32Array; interior: number } {
  const out = new Float32Array(positions.length);
  const spot = new Float32Array(positions.length / 3);
  const { y: my, z: mz, halfW: mw } = L.mouth;
  const mouth = mouthSdf(L);
  let interior = 0;
  for (let i = 0; i < positions.length; i += 3) {
    const x = positions[i]!, y = positions[i + 1]!, z = positions[i + 2]!;
    let c = colours.skin;
    /* On the walls of the carved slit and cavity, behind the lips' front. */
    const inside = z < mz - 0.004 && Math.min(evalSdf(mouth.cavity, x, y, z), evalSdf(mouth.slit, x, y, z)) < 0.004 && Math.abs(x) < mw * 1.1 && Math.abs(y - my) < 0.02;
    if (inside) { c = colours.mouth; spot[i / 3] = 1; interior++; }
    else if (evalSdf(hair, x, y, z) < evalSdf(skin, x, y, z) - 0.0004) { c = colours.hair; spot[i / 3] = hairSpot; }
    else {
      const brow = Math.abs(y - (L.browY - 0.001)) < 0.0042 * (1 - Math.max(0, (Math.abs(x) - 0.012) / 0.034) ** 2) && Math.abs(x) > 0.011 && Math.abs(x) < 0.047 && z > 0.05;
      const lips = z > 0.07 && Math.abs(y - my) < 0.012 && (x / (mw * 1.05)) ** 2 + ((y - my) / 0.012) ** 2 < 1;
      if (brow) { c = colours.hair; spot[i / 3] = 1; }
      else if (lips) c = colours.lip;
    }
    out[i] = c.r; out[i + 1] = c.g; out[i + 2] = c.b;
  }
  return { tint: out, spot, interior };
}

/* ---------- Blend shapes ---------- */

export const BLEND_SHAPES = ['jaw', 'wide', 'round', 'tuck', 'press', 'upperRaise', 'browRaise', 'browFurrow'] as const;
export type BlendShape = (typeof BLEND_SHAPES)[number];

const ss = (e0: number, e1: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
};
const g = (d: number, s: number): number => Math.exp(-(d * d) / (2 * s * s));

/** Vertex offsets for each blend shape at full weight (relative morph targets). The lower lip
    and jaw are everything below the slit between the lips. */
export function blendShapeDeltas(positions: Float32Array, L: HeadLayout, isHair?: Uint8Array): Float32Array[] {
  const n = positions.length / 3;
  const out = BLEND_SHAPES.map(() => new Float32Array(n * 3));
  const { y: my, z: mz, halfW: mw } = L.mouth;
  const [px, py, pz] = L.jawPivot;
  const ca = Math.cos(FACE.jawOpenRad), sa = Math.sin(FACE.jawOpenRad);
  const set = (s: number, v: number, dx: number, dy: number, dz: number): void => { const a = out[s]!; a[v * 3] = dx; a[v * 3 + 1] = dy; a[v * 3 + 2] = dz; };
  for (let v = 0; v < n; v++) {
    if (isHair && isHair[v]) continue;
    const x = positions[v * 3]!, y = positions[v * 3 + 1]!, z = positions[v * 3 + 2]!;
    const lowerSide = ss(my + 0.0005, my - 0.0015, y);
    /* Jaw: the chin, lower lip and jaw rotate about a pivot near the ear. The neck and the back
       of the head stay put. */
    const corner = 1 - ss(0.35 * mw, 1.05 * mw, Math.abs(x)) * g(y - my, 0.014) * ss(mz - 0.03, mz - 0.01, z);
    const J = lowerSide * ss(-0.135, -0.1, y) * ss(-0.045, 0.02, z) * corner;
    if (J > 0) {
      const ry = y - py, rz = z - pz;
      set(0, v, 0, J * (ry * ca - rz * sa + py - y), J * (ry * sa + rz * ca + pz - z));
    }
    /* Lip-area falloff for the mouth shapes. */
    const A = g(x, mw * 1.1) * g(y - my, 0.016) * ss(mz - 0.04, mz - 0.015, z);
    if (A > 1e-4) {
      const sx = Math.sign(x), ax = Math.abs(x);
      set(1, v, sx * FACE.wideM * ss(0, mw, ax) * A, 0, -0.3 * FACE.wideM * Math.min(1, ax / mw) * A);
      set(2, v, -FACE.roundPull * x * A, (my - y) * 0.25 * A, FACE.roundPushM * A);
      const tuck = A * lowerSide * g(y - (my - 0.007), 0.008);
      set(3, v, 0, FACE.tuckM * tuck, -FACE.tuckM * tuck);
      const press = A * g(y - my, 0.008);
      set(4, v, 0, (my - y) * FACE.pressClose * press, -FACE.pressM * press);
      const up = A * (1 - lowerSide) * g(y - (my + 0.006), 0.008);
      set(5, v, 0, FACE.upperRaiseM * up, 0.001 * up);
    }
    const front = ss(0.03, 0.06, z);
    const bR = g(Math.abs(x) - 0.03, 0.018) * g(y - L.browY, 0.012) * front;
    if (bR > 1e-4) set(6, v, 0, FACE.browRaiseM * bR, 0.0006 * bR);
    const bF = g(Math.abs(x) - 0.016, 0.012) * g(y - L.browY, 0.01) * front;
    if (bF > 1e-4) set(7, v, -Math.sign(x) * 0.002 * bF, -FACE.browFurrowM * bF, 0.001 * bF);
  }
  return out;
}

/* ---------- Mouth shapes over time ---------- */

export type MouthShape = { -readonly [K in keyof (typeof VISEME_SHAPES)['rest']]: number };
const SHAPE_KEYS = Object.keys(VISEME_SHAPES.rest) as (keyof MouthShape)[];

export const visemeShape = (index: number): MouthShape => ({ ...VISEME_SHAPES[VISEMES[index] as keyof typeof VISEME_SHAPES] });

/** The mouth shape at a weight: the viseme at `w`, the rest of the way at rest. */
function weighted(v: number, w: number): MouthShape {
  const a = visemeShape(v), r = visemeShape(0);
  const out = {} as MouthShape;
  for (const k of SHAPE_KEYS) out[k] = r[k] + (a[k] - r[k]) * w;
  return out;
}

/** The mouth at time t (s) along a lip timeline. Each key's shape is reached FACE.attackS after
    the move starts, and the move starts FACE.leadS before the phoneme (coarticulation); a key
    interrupted early blends from wherever the mouth was. */
export function mouthAt(keys: readonly VisemeKey[], t: number, durationS = Infinity): MouthShape {
  let pose = weighted(0, 1);
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i]!;
    const start = k.t - FACE.leadS;
    if (t < start) break;
    const s = ss(0, 1, (t - start) / FACE.attackS);
    const target = weighted(k.v, k.w);
    for (const key of SHAPE_KEYS) pose[key] = pose[key] + (target[key] - pose[key]) * s;
  }
  if (t > durationS) {
    const s = ss(0, 1, (t - durationS) / FACE.attackS);
    const r = weighted(0, 1);
    for (const key of SHAPE_KEYS) pose[key] = pose[key] + (r[key] - pose[key]) * s;
  }
  return pose;
}

/** Vertical gap between the lips at the mouth's centre for a shape (m), on the CPU. Used by the
    tests and the lip-sync evidence. */
export function lipGap(positions: Float32Array, deltas: Float32Array[], L: HeadLayout, shape: MouthShape): number {
  const w = [shape.jaw, shape.wide, shape.round, shape.tuck, shape.press, shape.upperRaise, 0, 0];
  let upMin = Infinity, loMax = -Infinity;
  const { y: my, z: mz } = L.mouth;
  for (let v = 0; v < positions.length / 3; v++) {
    const x = positions[v * 3]!, y = positions[v * 3 + 1]!, z = positions[v * 3 + 2]!;
    if (Math.abs(x) > 0.004 || z < mz - 0.004 || Math.abs(y - my) > 0.012) continue;
    let yy = y;
    for (let s = 0; s < w.length; s++) yy += w[s]! * deltas[s]![v * 3 + 1]!;
    if (y < my) loMax = Math.max(loMax, yy); else upMin = Math.min(upMin, yy);
  }
  return Math.max(0, upMin - loMax);
}

/* ---------- Building the head ---------- */

export interface HeadReport {
  character: Character;
  controls: number;
  primitives: number;
  triangles: number;
  vertices: number;
  /** Vertices on the mouth's interior walls (drawn as solid ink). */
  interiorVertices: number;
  cached: boolean;
  gpuMs: number;
  totalMs: number;
}

export interface HeadData extends PackedMesh {
  tint: Float32Array;
  /** Spot-black amount per vertex: dark hair, brows and the mouth's interior. */
  spot: Float32Array;
  hair: Uint8Array;
}

/** Meshes and tints a head. `mesh` meshes the SDF (GPU in the game, CPU in tests). */
export async function headData(
  who: Character,
  mesh: (sdf: Sdf, grid: Grid) => Promise<{ values: Float32Array; tris: Uint32Array; gpuMs: number }>,
  grid: Grid = HEAD_GRID,
  triangles: number = FACE.triangles,
): Promise<{ data: HeadData; layout: HeadLayout; gpuMs: number; primitives: number; interior: number }> {
  const c = characterControls(who);
  const extras = characterExtras(who);
  const { skin, hair, all, layout } = headSdf(c, extras);
  const r = await mesh(all, grid);
  const welded = weld(r.values, grid, r.tris);
  /* The lips are locked (the mouth opens between them); the eyes' error counts
     FACE.detailImportance times. */
  const { y: my, z: mz, halfW: mw } = layout.mouth;
  const small = simplify(welded, triangles, (x, y, z) => {
    const lips = Math.abs(x) < mw * 1.3 && Math.abs(y - my) < 0.016 && z > mz - FACE.lipLockDepthM;
    const eyes = Math.abs(Math.abs(x) - layout.eye.x) < layout.eye.r * 1.8 && Math.abs(y - layout.eye.y) < layout.eye.r * 1.8 && z > 0.04;
    return lips ? Infinity : eyes ? FACE.detailImportance : 1;
  });
  const shaded = shade(small, r.values, grid, FACE.aoDistances);
  const colours = { skin: new Color(FACE.skinColour), lip: new Color(FACE.lipColour), hair: new Color(extras.hairColour), mouth: new Color(FACE.mouthColour) };
  const { tint, spot, interior } = tints(shaded.positions, skin, hair, layout, colours, extras.hairSpot);
  const hairMask = new Uint8Array(shaded.positions.length / 3);
  for (let v = 0; v < hairMask.length; v++) {
    const x = shaded.positions[v * 3]!, y = shaded.positions[v * 3 + 1]!, z = shaded.positions[v * 3 + 2]!;
    hairMask[v] = evalSdf(hair, x, y, z) < evalSdf(skin, x, y, z) - 0.0004 ? 1 : 0;
  }
  return { data: { ...shaded, tint, spot, hair: hairMask }, layout, gpuMs: r.gpuMs, primitives: countLeaves(all), interior };
}

function countLeaves(s: Sdf): number {
  switch (s.op) {
    case 'union': return s.children.reduce((n, ch) => n + countLeaves(ch), 0);
    case 'subtract': return countLeaves(s.a) + countLeaves(s.b);
    case 'transform': case 'cellular': case 'folds': return countLeaves(s.child);
    default: return 1;
  }
}

export const cpuMesher = async (sdf: Sdf, grid: Grid): Promise<{ values: Float32Array; tris: Uint32Array; gpuMs: number }> => {
  const values = fieldCpu(sdf, grid);
  return { values, tris: trianglesCpu(values, grid), gpuMs: 0 };
};

function packHead(d: HeadData): ArrayBuffer {
  const base = packMesh(d);
  const extra = new Float32Array(d.tint.length + d.hair.length + d.spot.length);
  extra.set(d.tint);
  for (let i = 0; i < d.hair.length; i++) extra[d.tint.length + i] = d.hair[i]!;
  extra.set(d.spot, d.tint.length + d.hair.length);
  const out = new Uint8Array(4 + base.byteLength + extra.byteLength);
  new DataView(out.buffer).setUint32(0, base.byteLength, true);
  out.set(new Uint8Array(base), 4);
  out.set(new Uint8Array(extra.buffer), 4 + base.byteLength);
  return out.buffer;
}

function unpackHead(buf: ArrayBuffer): HeadData {
  const baseLen = new DataView(buf).getUint32(0, true);
  const m = unpackMesh(buf.slice(4, 4 + baseLen));
  const extra = new Float32Array(buf.slice(4 + baseLen));
  const nV = m.positions.length / 3;
  return {
    ...m,
    tint: extra.slice(0, nV * 3),
    hair: Uint8Array.from(extra.subarray(nV * 3, nV * 4)),
    spot: extra.slice(nV * 4, nV * 5),
  };
}

/** Age lines (§12 control 'age'): drawn as thin ink strokes on the skin, not carved. At the
    face mesh's 2.8 mm cells a carved crease turns into a jagged trench; a pen line is what a
    drawn face would have anyway. Nasolabial folds from age 0.2, forehead lines from 0.45. */
function ageLines(L: HeadLayout, age: number): Node<'float'> {
  const p = positionLocal;
  const front = smoothstep(0.06, 0.07, p.z);
  const segment = (a: [number, number], b: [number, number]): Node<'float'> => {
    const pa = vec2(abs(p.x), p.y).sub(vec2(a[0], a[1]));
    const ba = vec2(b[0] - a[0], b[1] - a[1]);
    const h = clamp(dot(pa, ba).div(dot(ba, ba)), 0, 1);
    return length(pa.sub(ba.mul(h)));
  };
  const stroke = (d: Node<'float'>, w: number): Node<'float'> => float(1).sub(smoothstep(w * 0.5, w, d));
  const { y: my, halfW: mw } = L.mouth;
  const w = FACE.ageLineWidthM;
  let lines: Node<'float'> = float(0);
  if (age > 0.2) lines = stroke(segment([0.017, -0.036], [mw + 0.005, my - 0.011]), w * (0.5 + age)).mul(age);
  if (age > 0.45) for (const y of [0.052, 0.064]) lines = max(lines, stroke(segment([0.004, y], [0.026, y + 0.002]), w * age).mul(age * 0.8));
  /* From 0.6: crow's feet fanning from the outer eye corners, a line under each eye, and the
     marionette lines from the mouth's corners. */
  const { x: ex, y: ey, r: er } = L.eye;
  let side: Node<'float'> = float(0);
  if (age > 0.6) {
    const k = (age - 0.6) / 0.4;
    for (const [dy, len] of [[0.004, 0.011], [-0.002, 0.012], [-0.008, 0.009]] as const) {
      side = max(side, stroke(segment([ex + er * 1.25, ey + dy * 0.3], [ex + er * 1.25 + len, ey + dy]), w * 0.8).mul(k));
    }
    lines = max(lines, stroke(segment([ex - er * 0.7, ey - er * 1.45], [ex + er * 0.6, ey - er * 1.55]), w * 0.7).mul(k * 0.8));
    lines = max(lines, stroke(segment([mw + 0.002, my - 0.004], [mw + 0.004, my - 0.022]), w * 0.8).mul(k * 0.7));
  }
  /* The crow's feet sit round the side of the head, behind the front mask. */
  const sideMask = smoothstep(0.035, 0.05, p.z).mul(smoothstep(ex, ex + er, abs(p.x)));
  return max(lines.mul(front), side.mul(sideMask));
}

function skinMaterial(L: HeadLayout, age: number): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ roughness: 0.8, metalness: 0 });
  const ao = attribute('ao', 'float');
  m.colorNode = attribute('tint', 'vec3').mul(mix(float(0.55), float(1), smoothstep(0.2, 0.9, ao)));
  spotBlack(m, max(attribute('spot', 'float'), ageLines(L, age)));
  return m;
}

function flatMaterial(hex: string, roughness = 0.7): MeshStandardNodeMaterial {
  return new MeshStandardNodeMaterial({ color: new Color(hex), roughness, metalness: 0 });
}

function eyeMaterial(): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ roughness: 0.3, metalness: 0 });
  const iris = uniform(new Color('#4a3a2c'));
  const front = normalize(positionLocal).z;
  const irisMask = smoothstep(0.84, 0.86, front);
  const pupil = smoothstep(0.95, 0.955, front);
  m.colorNode = mix(mix(uniform(new Color(FACE.eyeColour)), iris, irisMask), vec3(0.03, 0.025, 0.02), pupil);
  /* The iris is drawn as a solid ink disc, the white stays paper. */
  spotBlack(m, irisMask);
  return m;
}

/** A head ready for the scene: the skin with its blend shapes, eyes and lids, and the mouth
    interior. setMouth / setBrow / setLids / setGaze pose it; speak() drives it from a lip
    timeline. */
export class Head {
  readonly group = new Group();
  readonly skin: Mesh;
  readonly layout: HeadLayout;
  private readonly jaw = new Group();
  private readonly tongue: Mesh;
  private readonly eyes: Mesh[] = [];
  private readonly lids: Mesh[] = [];
  private readonly tongueRest: Vec3;
  readonly report: HeadReport;
  /** The positions and blend shapes, kept for lipGap measurements. */
  readonly basis: { positions: Float32Array; deltas: Float32Array[] };
  /** Maren's reading glasses on their cord (null for everyone else). */
  glasses: ReadingGlasses | null = null;

  attachGlasses(g: ReadingGlasses): void {
    this.glasses = g;
    this.group.add(g.group);
  }

  constructor(data: HeadData, layout: HeadLayout, report: HeadReport, age = 0) {
    this.layout = layout;
    this.report = report;
    const g = new BufferGeometry();
    g.setAttribute('position', new BufferAttribute(data.positions, 3));
    g.setAttribute('normal', new BufferAttribute(data.normals, 3));
    g.setAttribute('ao', new BufferAttribute(data.ao, 1));
    g.setAttribute('tint', new BufferAttribute(data.tint, 3));
    g.setAttribute('spot', new BufferAttribute(data.spot, 1));
    g.setIndex(new BufferAttribute(data.indices, 1));
    const deltas = blendShapeDeltas(data.positions, layout, data.hair);
    g.morphAttributes.position = deltas.map((d) => new BufferAttribute(d, 3));
    g.morphTargetsRelative = true;
    g.computeBoundingSphere();
    g.boundingSphere!.radius += 0.03;
    this.basis = { positions: data.positions, deltas };
    this.skin = new Mesh(g, skinMaterial(layout, age));
    this.skin.name = `head-${report.character}`;
    this.skin.userData.inkWeight = FACE.contourWeight;
    this.skin.castShadow = true;
    this.skin.receiveShadow = true;
    this.group.add(this.skin);

    /* Inside the carved mouth: upper teeth fixed to the skull, lower teeth and tongue on the
       jaw. None of them carries a contour hull: they are only seen between the lips. */
    const { y: my, z: mz, halfW: mw } = layout.mouth;
    const upperTeeth = new Mesh(new BoxGeometry(mw * 1.45, 0.0065, 0.012), flatMaterial(FACE.teethColour, 0.4));
    upperTeeth.position.set(0, my + 0.0036, mz - 0.013);
    this.jaw.position.fromArray(layout.jawPivot);
    const lowerTeeth = new Mesh(new BoxGeometry(mw * 1.35, 0.006, 0.011), flatMaterial(FACE.teethColour, 0.4));
    lowerTeeth.position.set(0, my - 0.0042 - layout.jawPivot[1], mz - 0.015 - layout.jawPivot[2]);
    this.tongue = new Mesh(new SphereGeometry(1, 16, 10), flatMaterial(FACE.lipColour, 0.6));
    this.tongue.scale.set(mw * 0.75, 0.006, 0.017);
    this.tongueRest = [0, my - 0.008 - layout.jawPivot[1], mz - 0.03 - layout.jawPivot[2]];
    this.tongue.position.fromArray(this.tongueRest);
    this.jaw.add(lowerTeeth, this.tongue);
    for (const m of [upperTeeth, lowerTeeth, this.tongue]) m.userData.noInkHull = true;
    this.group.add(upperTeeth, this.jaw);

    const { x: ex, y: ey, z: ez, r: er, rightLift } = layout.eye;
    const eyeMat = eyeMaterial();
    const lidMat = flatMaterial(FACE.skinColour, 0.8);
    for (const s of [-1, 1]) {
      const eye = new Mesh(new SphereGeometry(er, 24, 16), eyeMat);
      eye.position.set(s * ex, ey + (s > 0 ? rightLift : 0), ez);
      eye.userData.noInkHull = true;
      const lid = new Mesh(new SphereGeometry(er * 1.09, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), lidMat);
      lid.position.copy(eye.position);
      lid.userData.noInkHull = true;
      this.eyes.push(eye);
      this.lids.push(lid);
      this.group.add(eye, lid);
    }
    this.setMouth(visemeShape(0));
    this.setLids(0);
  }

  /** Poses the mouth: skin blend shapes, the jaw, and the tongue. */
  setMouth(s: MouthShape): void {
    const inf = this.skin.morphTargetInfluences!;
    inf[0] = s.jaw; inf[1] = s.wide; inf[2] = s.round; inf[3] = s.tuck; inf[4] = s.press; inf[5] = s.upperRaise;
    this.jaw.rotation.x = s.jaw * FACE.jawOpenRad;
    this.tongue.position.set(this.tongueRest[0], this.tongueRest[1] + 0.008 * s.tongueUp + 0.003 * s.tongueOut, this.tongueRest[2] + 0.018 * s.tongueOut + 0.006 * s.tongueUp);
  }

  setBrow(raise: number, furrow: number): void {
    const inf = this.skin.morphTargetInfluences!;
    inf[6] = raise; inf[7] = furrow;
  }

  /** 0 open, 1 closed. */
  setLids(closed: number): void {
    const a = FACE.lidOpenRad + (FACE.lidClosedRad - FACE.lidOpenRad) * closed;
    for (const l of this.lids) l.rotation.x = a;
  }

  /** Gaze in radians: yaw to the head's left is positive. */
  setGaze(yaw: number, pitch: number): void {
    for (const e of this.eyes) e.rotation.set(-pitch, yaw, 0);
  }

  /** Lip sync: the mouth at time t along a line's lip timeline. */
  speak(keys: readonly VisemeKey[], t: number, durationS?: number): MouthShape {
    const s = mouthAt(keys, t, durationS);
    this.setMouth(s);
    return s;
  }

  /** The lip gap (m) the current blend-shape weights give, measured on the CPU mesh. */
  gapFor(s: MouthShape): number {
    return lipGap(this.basis.positions, this.basis.deltas, this.layout, s);
  }
}

/** Builds (or loads from the OPFS cache) a character's head. */
export async function buildHead(
  renderer: WebGPURenderer,
  who: Character,
  opts: { cache?: GeneratorCache } = {},
): Promise<Head> {
  const t0 = performance.now();
  const device = (renderer.backend as unknown as { device: GPUDevice }).device;
  const cache = opts.cache ?? new GeneratorCache(await opfsStore());
  let gpuMs = 0;
  let layout = headLayout(characterControls(who));
  let primitives = 0;
  let interior = 0;
  const { data, cached } = await cache.getOrBuild(`faces-${who}`, VERSION, { who, controls: characterControls(who), extras: characterExtras(who), grid: HEAD_GRID, budget: FACE.triangles, face: FACE, visemes: VISEME_SHAPES }, async () => {
    const r = await headData(who, (sdf, grid) => meshOnGpu(device, sdf, grid));
    gpuMs = r.gpuMs;
    layout = r.layout;
    primitives = r.primitives;
    interior = r.interior;
    return packHead(r.data);
  });
  const head = unpackHead(data);
  if (!primitives) primitives = countLeaves(headSdf(characterControls(who), characterExtras(who)).all);
  const built = new Head(head, layout, {
    character: who,
    controls: FACE_CONTROLS.length,
    primitives,
    triangles: head.indices.length / 3,
    vertices: head.positions.length / 3,
    interiorVertices: interior || head.spot.reduce((n, v, i) => n + (v === 1 && head.hair[i] === 0 ? 1 : 0), 0),
    cached,
    gpuMs,
    totalMs: performance.now() - t0,
  }, characterControls(who).age);
  if (who === 'maren') built.attachGlasses(new ReadingGlasses(built.layout));
  return built;
}

/* ---------- Maren's reading glasses on a cord (§3 D-01, §7) ---------- */

/** Half-moon readers on a cord, in head space. setWorn(1) puts them on the nose (reading, the
    mirror); setWorn(0) lets them hang on the cord at the chest. */
export class ReadingGlasses {
  readonly group = new Group();
  readonly frame = new Group();
  private readonly cord: Mesh;
  private readonly frameMat: MeshStandardNodeMaterial;
  private worn = -1;

  constructor(private readonly layout: HeadLayout) {
    const G = MAREN_FACE_AGE_65.glasses;
    this.group.name = 'reading-glasses';
    this.frameMat = flatMaterial(G.colour, 0.5);
    const cx = G.bridgeM / 2 + G.rimW;
    for (const s of [-1, 1]) {
      /* Half-moon rim: flat along the top, round below. */
      const pts: Vector3[] = [];
      for (let i = 0; i <= 10; i++) {
        const a = Math.PI * (i / 10);
        pts.push(new Vector3(s * cx + Math.cos(a) * G.rimW, -Math.sin(a) * G.rimH, 0));
      }
      pts.push(new Vector3(s * cx - G.rimW * 0.6, G.rimH * 0.18, 0), new Vector3(s * cx + G.rimW * 0.6, G.rimH * 0.18, 0));
      const rim = new Mesh(new TubeGeometry(new CatmullRomCurve3(pts, true, 'catmullrom', 0.3), 40, G.rimR, 6, true), this.frameMat);
      const temple = new Mesh(new TubeGeometry(new CatmullRomCurve3([
        new Vector3(s * (cx + G.rimW), G.rimH * 0.1, 0),
        new Vector3(s * (layout.craniumR[0] + 0.003), 0.002, -G.templeM * 0.55),
        new Vector3(s * (layout.craniumR[0] + 0.004), -0.004, -G.templeM * 0.92),
        new Vector3(s * (layout.craniumR[0] + 0.001), -0.016, -G.templeM),
      ]), 16, G.rimR * 0.9, 5, false), this.frameMat);
      this.frame.add(rim, temple);
    }
    const bridge = new Mesh(new TubeGeometry(new CatmullRomCurve3([new Vector3(-G.bridgeM / 2, 0.001, 0), new Vector3(0, 0.005, 0.003), new Vector3(G.bridgeM / 2, 0.001, 0)]), 8, G.rimR, 5, false), this.frameMat);
    this.frame.add(bridge);
    this.cord = new Mesh(new BufferGeometry(), flatMaterial(G.cordColour, 0.8));
    this.cord.userData.noInkHull = true;
    this.group.add(this.frame, this.cord);
    this.setWorn(1);
  }

  /** 1 on the nose, 0 hanging at the chest; values between move them. */
  setWorn(t: number): void {
    const w = Math.min(1, Math.max(0, t));
    if (Math.abs(w - this.worn) < 1e-4) return;
    this.worn = w;
    const G = MAREN_FACE_AGE_65.glasses;
    const on = new Vector3(0, G.y, G.z), hang = new Vector3(0, G.hangY, G.hangZ);
    this.frame.position.lerpVectors(hang, on, w);
    this.frame.rotation.set((1 - w) * G.hangTiltRad, 0, 0);
    this.frame.scale.set(1, 1, 1);
    this.frame.updateMatrix();
    /* The cord runs from the temple tips round the back of the neck. */
    const tip = (s: number): Vector3 => new Vector3(s * (this.layout.craniumR[0] + 0.001), -0.016, -G.templeM).applyMatrix4(this.frame.matrix);
    const nape = (s: number, k: number): Vector3 => new Vector3(s * 0.058 * k, -0.075 - 0.04 * k, -0.06 - 0.016 * (1 - k));
    const pts = [tip(-1), nape(-1, 1), nape(-1, 0.55), new Vector3(0, -0.122, -0.078), nape(1, 0.55), nape(1, 1), tip(1)];
    this.cord.geometry.dispose();
    this.cord.geometry = new TubeGeometry(new CatmullRomCurve3(pts), 48, G.cordR, 4, false);
  }
}
