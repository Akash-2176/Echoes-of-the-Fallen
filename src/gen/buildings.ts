/* Ridge buildings (§6 kit; §12 "Buildings: a shape grammar on the 2.4 m grid: footprint, floors,
   openings, roof, decay" giving "modular shells with collision"; §13 Level 1).

   The grammar, applied in order to every shell:
     footprint  whole bays of GRID_M in x and z, on the terrain pad
     floors     storeys of whole quarter-bays (0.6 m), a raised slab (plinth), optional ceiling
     openings   one code per bay per storey on each facade ('.' wall, W window, B big window,
                H high window, D door (hung, movable), d fixed door (locked, baked into the
                shell), E double door (a run of E is one door), K blind window).
                Doors and windows are real holes: the wall is cut into pieces around them, and
                the same pieces are the collision boxes.
     roof       gable, barrel or flat (with parapet), with overhangs
     decay      broken and missing panes, missing clapboards, sagging roofs and canopies,
                leaning posts and signs, missing tower braces: all from a seeded stream per
                building, so every player sees the same ruin.

   Output is plain data (typed arrays per material, merged per building; collision boxes; anchors;
   openings; door hinges; lights; ladders), so it can be built in a worker. kitToThree() and
   buildingToThree() turn it into three.js groups with one draw call per material.

   Frames: x east, y up, z south; rotY as three.js Object3D.rotation.y. Geometry is local to the
   building (placed by position and rotY); colliders, anchors and openings are in world space. */

import { BufferAttribute, BufferGeometry, DoubleSide, Group, Mesh } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { abs, exp2, float, floor, fract, fwidth, log2, max, min, positionWorld, step } from 'three/tsl';
import {
  BUILDING_SPECS as BS, FENCE_KIT as FK, GRID_M, HUT_LAMP, KIT, KIT_COLOURS, LAMP_POSTS as LPK,
  PLAYER_RIG, RELAY_TOWER as RT, RIDGE_LAYOUT as L,
} from '../core/tuning';
import { stream, type Pcg32 } from '../core/rng';
import { getFont, textStrokes, type FontName } from '../text/hershey-render';
import { heightAt, type Heightfield } from './terrain';

export const VERSION = 1;

/* ---------- Data types ---------- */

export type Vec3 = [number, number, number];
export type MaterialKey = keyof typeof KIT_COLOURS;
/** Footstep surfaces (matches the physics module's surface names). */
export type KitSurface = 'wood' | 'metal' | 'concrete' | 'linoleum' | 'gravel';

export interface GeoGroup {
  material: MaterialKey;
  positions: Float32Array;
  normals: Float32Array;
  indices: Uint32Array;
}

/** An oriented box: rotation about +y only. Same shape as the physics BoxSpec and the navmesh
    ObstacleBox. */
export interface CollisionBox {
  center: Vec3;
  halfExtents: Vec3;
  rotY: number;
  material: KitSurface;
  /** 'door:<id>' on door leaves, which move when the door opens. */
  tag?: string;
}

/** A point of interest, and the direction a person there faces (rotY, 0 = facing -z). */
export interface Anchor { pos: Vec3; rotY: number }

export type OpeningKind = 'door' | 'doubleDoor' | 'window' | 'bigWindow' | 'highWindow';

export interface Opening {
  kind: OpeningKind;
  /** Centre of the hole, in the middle of the wall's thickness. */
  center: Vec3;
  /** Outward wall normal (horizontal). */
  normal: Vec3;
  widthM: number;
  heightM: number;
  wallM: number;
}

/** A movable piece (door leaf, dial, wheel): geometry about its own pivot. */
export interface Part {
  name: string;
  /** Pivot in the owner's local frame. */
  position: Vec3;
  rotY: number;
  groups: GeoGroup[];
  /** The axis the part turns about, in its own frame (doors: +y). */
  axis: Vec3;
}

export interface DoorSpec {
  id: string;
  part: string;
  /** Hinge foot, world. */
  hinge: Vec3;
  /** World rotY of the closed leaf; the leaf runs along its local +x from the hinge. */
  closedRotY: number;
  /** Opening direction: +1 turns the leaf by +angle, -1 by -angle (always into the building). */
  sense: 1 | -1;
  widthM: number;
  heightM: number;
  thickM: number;
  /** As generated (0 closed). */
  openRad: number;
}

export interface LightSpec { name: string; pos: Vec3; colour: string; intensity: number; rangeM: number; on: boolean }

export interface LadderSpec {
  /** Ladder line on the climbing face, world: foot and top of the rails. */
  bottom: Vec3;
  top: Vec3;
  /** Horizontal unit vector from the ladder toward the climber. */
  normal: Vec3;
  halfWidthM: number;
  rungM: number;
  /** Where to stand on top after climbing (the platform). */
  exit: Vec3;
  /** Climbable volume in front of the ladder. */
  volume: CollisionBox;
}

export interface GrammarRecord {
  name: string;
  bays: [number, number];
  storeys: number;
  storeyM: number;
  /** Every facade code that cut a hole or blind, with its x along the facade from the corner. */
  cuts: Array<{ side: Side; storey: number; bay: number; code: string; xM: number; widthM: number }>;
}

export interface BuildingData {
  name: string;
  position: Vec3;
  rotY: number;
  groups: GeoGroup[];
  parts: Part[];
  colliders: CollisionBox[];
  openings: Opening[];
  doors: DoorSpec[];
  anchors: Record<string, Anchor>;
  /** World footprints (centre, half extents, rotY): anchors must lie inside one of them. */
  footprints: Array<{ x: number; z: number; hx: number; hz: number; rotY: number }>;
  lights: LightSpec[];
  ladders: LadderSpec[];
  rooms: Array<{ name: string; box: CollisionBox }>;
  grammar: GrammarRecord[];
  stats: { triangles: number; drawCalls: number; colliders: number };
}

export type Side = 's' | 'e' | 'n' | 'w';

/* ---------- Affine 3x4 matrices (row-major) ---------- */

type M34 = [number, number, number, number, number, number, number, number, number, number, number, number];

const ident = (): M34 => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
export const tr = (x: number, y: number, z: number): M34 => [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z];
export const ry = (t: number): M34 => { const c = Math.cos(t), s = Math.sin(t); return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0]; };
export const rx = (t: number): M34 => { const c = Math.cos(t), s = Math.sin(t); return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0]; };
export const rz = (t: number): M34 => { const c = Math.cos(t), s = Math.sin(t); return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]; };

export function mul(a: M34, b: M34): M34 {
  const [a0, a1, a2, a3, a4, a5, a6, a7, a8, a9, a10, a11] = a;
  const [b0, b1, b2, b3, b4, b5, b6, b7, b8, b9, b10, b11] = b;
  return [
    a0 * b0 + a1 * b4 + a2 * b8, a0 * b1 + a1 * b5 + a2 * b9, a0 * b2 + a1 * b6 + a2 * b10, a0 * b3 + a1 * b7 + a2 * b11 + a3,
    a4 * b0 + a5 * b4 + a6 * b8, a4 * b1 + a5 * b5 + a6 * b9, a4 * b2 + a5 * b6 + a6 * b10, a4 * b3 + a5 * b7 + a6 * b11 + a7,
    a8 * b0 + a9 * b4 + a10 * b8, a8 * b1 + a9 * b5 + a10 * b9, a8 * b2 + a9 * b6 + a10 * b10, a8 * b3 + a9 * b7 + a10 * b11 + a11,
  ];
}
/** Chain of transforms, applied right to left (the last one first). */
export const chain = (...ms: M34[]): M34 => ms.reduce((acc, m) => mul(acc, m), ident());

function applyP(m: M34, p: Vec3): Vec3 {
  return [m[0] * p[0] + m[1] * p[1] + m[2] * p[2] + m[3], m[4] * p[0] + m[5] * p[1] + m[6] * p[2] + m[7], m[8] * p[0] + m[9] * p[1] + m[10] * p[2] + m[11]];
}
function applyD(m: M34, d: Vec3): Vec3 {
  return [m[0] * d[0] + m[1] * d[1] + m[2] * d[2], m[4] * d[0] + m[5] * d[1] + m[6] * d[2], m[8] * d[0] + m[9] * d[1] + m[10] * d[2]];
}
/** The yaw of a frame (its rotated +x axis), as a three.js rotY. */
const yawOf = (m: M34): number => Math.atan2(-m[8], m[0]);

const sub = (a: Vec3, b: Vec3): Vec3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scale = (a: Vec3, s: number): Vec3 => [a[0] * s, a[1] * s, a[2] * s];
const cross = (a: Vec3, b: Vec3): Vec3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = (a: Vec3): number => Math.hypot(a[0], a[1], a[2]);
const norm = (a: Vec3): Vec3 => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const lerp3 = (a: Vec3, b: Vec3, t: number): Vec3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

/** World point of a building-local point. */
export function placePoint(pos: Vec3, rotY: number, p: Vec3): Vec3 {
  const c = Math.cos(rotY), s = Math.sin(rotY);
  return [pos[0] + c * p[0] + s * p[2], pos[1] + p[1], pos[2] - s * p[0] + c * p[2]];
}

/* ---------- 2D ear clipping (extrusion caps) ---------- */

function signedArea(p: ReadonlyArray<readonly [number, number]>): number {
  let a = 0;
  for (let i = 0; i < p.length; i++) {
    const u = p[i]!, v = p[(i + 1) % p.length]!;
    a += u[0] * v[1] - v[0] * u[1];
  }
  return a / 2;
}

/** Triangulates a simple polygon given counter-clockwise; returns index triples. */
export function earClip(p: ReadonlyArray<readonly [number, number]>): number[] {
  const idx = p.map((_, i) => i);
  const out: number[] = [];
  const inside = (a: readonly [number, number], b: readonly [number, number], c: readonly [number, number], q: readonly [number, number]): boolean => {
    const d1 = (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
    const d2 = (c[0] - b[0]) * (q[1] - b[1]) - (c[1] - b[1]) * (q[0] - b[0]);
    const d3 = (a[0] - c[0]) * (q[1] - c[1]) - (a[1] - c[1]) * (q[0] - c[0]);
    return d1 >= 0 && d2 >= 0 && d3 >= 0;
  };
  let guard = 0;
  while (idx.length > 3 && guard++ < 10000) {
    let cut = false;
    for (let k = 0; k < idx.length; k++) {
      const i0 = idx[(k + idx.length - 1) % idx.length]!, i1 = idx[k]!, i2 = idx[(k + 1) % idx.length]!;
      const a = p[i0]!, b = p[i1]!, c = p[i2]!;
      const convex = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 1e-12;
      if (!convex) continue;
      let blocked = false;
      for (const j of idx) {
        if (j === i0 || j === i1 || j === i2) continue;
        if (inside(a, b, c, p[j]!)) { blocked = true; break; }
      }
      if (blocked) continue;
      out.push(i0, i1, i2);
      idx.splice(k, 1);
      cut = true;
      break;
    }
    if (!cut) break;
  }
  if (idx.length === 3) out.push(idx[0]!, idx[1]!, idx[2]!);
  return out;
}

/* ---------- The kit builder ---------- */

class Geo {
  p: number[] = [];
  n: number[] = [];
  i: number[] = [];
}

/** Accumulates flat-shaded geometry per material under a transform stack, plus colliders and
    anchors in the same frame. Every primitive is closed (contour hulls weld cleanly). */
export class Kit {
  m: M34 = ident();
  private readonly stack: M34[] = [];
  private readonly geos = new Map<MaterialKey, Geo>();
  readonly colliders: CollisionBox[] = [];
  readonly anchors: Record<string, Anchor> = {};
  /** Material consolidation: keys drawn as another key (fewer draw calls per building). */
  remap: Partial<Record<MaterialKey, MaterialKey>> = {};

  push(t: M34): void { this.stack.push(this.m); this.m = mul(this.m, t); }
  pop(): void { const m = this.stack.pop(); if (m) this.m = m; }
  at(t: M34, fn: () => void): void { this.push(t); fn(); this.pop(); }

  private geo(key: MaterialKey): Geo {
    const mat = this.remap[key] ?? key;
    let g = this.geos.get(mat);
    if (!g) { g = new Geo(); this.geos.set(mat, g); }
    return g;
  }

  /** A planar polygon in the current frame, counter-clockwise seen from its front. */
  face(mat: MaterialKey, pts: Vec3[]): void {
    const w = pts.map((p) => applyP(this.m, p));
    /* Newell normal: robust for slightly non-planar quads. */
    let nx = 0, ny = 0, nz = 0;
    for (let i = 0; i < w.length; i++) {
      const a = w[i]!, b = w[(i + 1) % w.length]!;
      nx += (a[1] - b[1]) * (a[2] + b[2]);
      ny += (a[2] - b[2]) * (a[0] + b[0]);
      nz += (a[0] - b[0]) * (a[1] + b[1]);
    }
    const nl = Math.hypot(nx, ny, nz);
    if (nl < 1e-12) return;
    nx /= nl; ny /= nl; nz /= nl;
    const g = this.geo(mat);
    const base = g.p.length / 3;
    for (const p of w) { g.p.push(p[0], p[1], p[2]); g.n.push(nx, ny, nz); }
    for (let i = 1; i + 1 < w.length; i++) g.i.push(base, base + i, base + i + 1);
  }

  /** A quad with per-vertex normals (smooth cylinders), current frame. */
  private faceSmooth(mat: MaterialKey, pts: Vec3[], nrm: Vec3[]): void {
    const g = this.geo(mat);
    const base = g.p.length / 3;
    for (let i = 0; i < pts.length; i++) {
      const p = applyP(this.m, pts[i]!), n = norm(applyD(this.m, nrm[i]!));
      g.p.push(p[0], p[1], p[2]); g.n.push(n[0], n[1], n[2]);
    }
    for (let i = 1; i + 1 < pts.length; i++) g.i.push(base, base + i, base + i + 1);
  }

  /** Hexahedron from 8 corners indexed x | y << 1 | z << 2 (a right-handed box layout). */
  hexa(mat: MaterialKey, c: Vec3[]): void {
    const q = (a: number, b: number, d: number, e: number): void => this.face(mat, [c[a]!, c[b]!, c[d]!, c[e]!]);
    q(5, 1, 3, 7); // +x
    q(0, 4, 6, 2); // -x
    q(6, 7, 3, 2); // +y
    q(0, 1, 5, 4); // -y
    q(4, 5, 7, 6); // +z
    q(1, 0, 2, 3); // -z
  }

  /** Axis-aligned box (current frame) from min and max corners. */
  box(mat: MaterialKey, min: Vec3, max: Vec3): void {
    const c: Vec3[] = [];
    for (let i = 0; i < 8; i++) c.push([i & 1 ? max[0] : min[0], i & 2 ? max[1] : min[1], i & 4 ? max[2] : min[2]]);
    this.hexa(mat, c);
  }

  /** Box by centre and full size. */
  boxC(mat: MaterialKey, c: Vec3, s: Vec3): void {
    this.box(mat, [c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2], [c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2]);
  }

  /** A beam from a to b with a w x h section; `up` orients the section. */
  beam(mat: MaterialKey, a: Vec3, b: Vec3, w: number, h = w, up: Vec3 = [0, 1, 0]): void {
    const d = sub(b, a);
    if (len(d) < 1e-6) return;
    const Z = norm(d);
    let X = cross(up, Z);
    if (len(X) < 1e-4) X = cross([1, 0, 0], Z);
    if (len(X) < 1e-4) X = cross([0, 0, 1], Z);
    X = norm(X);
    const Y = cross(Z, X);
    const c: Vec3[] = [];
    for (let i = 0; i < 8; i++) {
      const sx = (i & 1 ? 0.5 : -0.5) * w, sy = (i & 2 ? 0.5 : -0.5) * h;
      c.push(add(add(add(a, scale(X, sx)), scale(Y, sy)), i & 4 ? d : [0, 0, 0]));
    }
    this.hexa(mat, c);
  }

  /** A cylinder or frustum from a to b, `sides` facets, smooth sides, flat caps. */
  cyl(mat: MaterialKey, a: Vec3, b: Vec3, r0: number, r1 = r0, sides = 8, smooth = true): void {
    const d = sub(b, a);
    if (len(d) < 1e-6) return;
    const Z = norm(d);
    let X = cross([0, 1, 0], Z);
    if (len(X) < 1e-4) X = cross([1, 0, 0], Z);
    X = norm(X);
    const Y = cross(Z, X);
    const ring = (o: Vec3, r: number): Vec3[] => {
      const out: Vec3[] = [];
      for (let i = 0; i < sides; i++) {
        const t = (i / sides) * Math.PI * 2;
        out.push(add(o, add(scale(X, Math.cos(t) * r), scale(Y, Math.sin(t) * r))));
      }
      return out;
    };
    const ra = ring(a, r0), rb = ring(b, r1);
    const slope = (r0 - r1) / len(d);
    for (let i = 0; i < sides; i++) {
      const j = (i + 1) % sides;
      const pts = [ra[i]!, ra[j]!, rb[j]!, rb[i]!];
      if (smooth) {
        const nr = (k: number): Vec3 => { const t = (k / sides) * Math.PI * 2; return norm(add(add(scale(X, Math.cos(t)), scale(Y, Math.sin(t))), scale(Z, slope))); };
        this.faceSmooth(mat, pts, [nr(i), nr(j), nr(j), nr(i)]);
      } else this.face(mat, pts);
    }
    if (r1 > 1e-5) this.face(mat, rb);
    if (r0 > 1e-5) this.face(mat, [...ra].reverse());
  }

  /** A polygon in the frame's XY plane (any winding), extruded from z0 to z1. */
  extrude(mat: MaterialKey, pts: ReadonlyArray<readonly [number, number]>, z0: number, z1: number): void {
    const p = signedArea(pts) < 0 ? [...pts].reverse() : [...pts];
    const tris = earClip(p);
    for (let t = 0; t < tris.length; t += 3) {
      const a = p[tris[t]!]!, b = p[tris[t + 1]!]!, c = p[tris[t + 2]!]!;
      this.face(mat, [[a[0], a[1], z1], [b[0], b[1], z1], [c[0], c[1], z1]]);
      this.face(mat, [[c[0], c[1], z0], [b[0], b[1], z0], [a[0], a[1], z0]]);
    }
    for (let i = 0; i < p.length; i++) {
      const a = p[i]!, b = p[(i + 1) % p.length]!;
      this.face(mat, [[a[0], a[1], z0], [b[0], b[1], z0], [b[0], b[1], z1], [a[0], a[1], z1]]);
    }
  }

  /** A thick sheet over a parametric surface P(u, v), u, v in 0..1; the thickness is laid
      along the surface normal (oriented to +y when `upward`). Cells where skip(i, j) is true
      are left out (holes). */
  sheet(mat: MaterialKey, nu: number, nv: number, P: (u: number, v: number) => Vec3, thick: number, upward = true, skip?: (i: number, j: number) => boolean): void {
    const grid: Vec3[][] = [], top: Vec3[][] = [];
    for (let j = 0; j <= nv; j++) {
      const row: Vec3[] = [], rowT: Vec3[] = [];
      for (let i = 0; i <= nu; i++) {
        const u = i / nu, v = j / nv, e = 1e-3;
        const p = P(u, v);
        const du = sub(P(Math.min(1, u + e), v), P(Math.max(0, u - e), v));
        const dv = sub(P(u, Math.min(1, v + e)), P(u, Math.max(0, v - e)));
        let n = norm(cross(du, dv));
        if (upward && n[1] < 0) n = scale(n, -1);
        row.push(p); rowT.push(add(p, scale(n, thick)));
      }
      grid.push(row); top.push(rowT);
    }
    const B = (i: number, j: number): Vec3 => grid[j]![i]!;
    const T = (i: number, j: number): Vec3 => top[j]![i]!;
    const on = (i: number, j: number): boolean => i >= 0 && j >= 0 && i < nu && j < nv && !(skip?.(i, j) ?? false);
    /* Orientation: the top surface must face along +normal. */
    const n0 = cross(sub(B(1, 0), B(0, 0)), sub(B(0, 1), B(0, 0)));
    const t0 = sub(T(0, 0), B(0, 0));
    const flip = n0[0] * t0[0] + n0[1] * t0[1] + n0[2] * t0[2] < 0;
    const quad = (a: Vec3, b: Vec3, c: Vec3, d: Vec3): void => { if (flip) this.face(mat, [d, c, b, a]); else this.face(mat, [a, b, c, d]); };
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      if (!on(i, j)) continue;
      quad(T(i, j), T(i + 1, j), T(i + 1, j + 1), T(i, j + 1));
      quad(B(i, j + 1), B(i + 1, j + 1), B(i + 1, j), B(i, j));
      /* Edges where the neighbour is missing. */
      if (!on(i, j - 1)) quad(B(i, j), B(i + 1, j), T(i + 1, j), T(i, j));
      if (!on(i + 1, j)) quad(B(i + 1, j), B(i + 1, j + 1), T(i + 1, j + 1), T(i + 1, j));
      if (!on(i, j + 1)) quad(B(i + 1, j + 1), B(i, j + 1), T(i, j + 1), T(i + 1, j + 1));
      if (!on(i - 1, j)) quad(B(i, j + 1), B(i, j), T(i, j), T(i, j + 1));
    }
  }

  /** A torus about the frame's z axis (ring radius R, tube radius r). */
  torus(mat: MaterialKey, R: number, r: number, seg: number, sides: number, arc = Math.PI * 2): void {
    const pt = (i: number, j: number): [Vec3, Vec3] => {
      const a = (i / seg) * arc, b = (j / sides) * Math.PI * 2;
      const n: Vec3 = [Math.cos(a) * Math.cos(b), Math.sin(a) * Math.cos(b), Math.sin(b)];
      return [[Math.cos(a) * (R + r * Math.cos(b)), Math.sin(a) * (R + r * Math.cos(b)), r * Math.sin(b)], n];
    };
    for (let i = 0; i < seg; i++) for (let j = 0; j < sides; j++) {
      const [p0, n0] = pt(i, j), [p1, n1] = pt(i + 1, j), [p2, n2] = pt(i + 1, j + 1), [p3, n3] = pt(i, j + 1);
      this.faceSmooth(mat, [p0, p1, p2, p3], [n0, n1, n2, n3]);
    }
  }

  /** A low-poly sphere (lamp globes, knobs). */
  sphere(mat: MaterialKey, c: Vec3, r: number, seg = 8, rings = 5): void {
    const pt = (i: number, j: number): [Vec3, Vec3] => {
      const a = (i / seg) * Math.PI * 2, b = (j / rings) * Math.PI - Math.PI / 2;
      const n: Vec3 = [Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)];
      return [add(c, scale(n, r)), n];
    };
    for (let i = 0; i < seg; i++) for (let j = 0; j < rings; j++) {
      const [p0, n0] = pt(i, j), [p1, n1] = pt(i, j + 1), [p2, n2] = pt(i + 1, j + 1), [p3, n3] = pt(i + 1, j);
      this.faceSmooth(mat, [p0, p1, p2, p3], [n0, n1, n2, n3]);
    }
  }

  /** Hershey lettering as raised strokes in the frame's XY plane (y up), baseline at y = 0,
      starting at x = 0, standing out along +z by `depth`. */
  letters(mat: MaterialKey, text: string, font: FontName, capM: number, strokeM: number, depth: number): number {
    const strokes = textStrokes(getFont(font), text, 0, 0, capM);
    let maxX = 0;
    for (const s of strokes) for (let i = 0; i + 1 < s.length; i++) {
      const a = s[i]!, b = s[i + 1]!;
      maxX = Math.max(maxX, a[0], b[0]);
      this.beam(mat, [a[0], -a[1], depth / 2], [b[0], -b[1], depth / 2], strokeM, depth, [0, 0, 1]);
    }
    return maxX;
  }

  /** A collision box: centre and half extents in the current frame, plus a local yaw. */
  col(c: Vec3, he: Vec3, material: KitSurface, rotY = 0, tag?: string): void {
    const box: CollisionBox = { center: applyP(this.m, c), halfExtents: [...he], rotY: rotY + yawOf(this.m), material };
    if (tag) box.tag = tag;
    this.colliders.push(box);
  }
  /** Collision for an axis-aligned min/max box in the current frame. */
  colBox(min: Vec3, max: Vec3, material: KitSurface, tag?: string): void {
    this.col([(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2], [(max[0] - min[0]) / 2, (max[1] - min[1]) / 2, (max[2] - min[2]) / 2], material, 0, tag);
  }

  anchor(name: string, p: Vec3, rotY = 0): void { this.anchors[name] = { pos: applyP(this.m, p), rotY: rotY + yawOf(this.m) }; }
  point(p: Vec3): Vec3 { return applyP(this.m, p); }
  dir(d: Vec3): Vec3 { return applyD(this.m, d); }
  yaw(): number { return yawOf(this.m); }

  /** The accumulated geometry, one group per material. */
  groups(): GeoGroup[] {
    const out: GeoGroup[] = [];
    for (const key of Object.keys(KIT_COLOURS) as MaterialKey[]) {
      const g = this.geos.get(key);
      if (!g || g.i.length === 0) continue;
      out.push({ material: key, positions: new Float32Array(g.p), normals: new Float32Array(g.n), indices: new Uint32Array(g.i) });
    }
    return out;
  }
}

export const trianglesOf = (groups: readonly GeoGroup[]): number => groups.reduce((s, g) => s + g.indices.length / 3, 0);

/* ---------- Shape grammar: openings ---------- */

/** Facade codes: what one bay of one storey holds. */
const CODES: Record<string, { kind: OpeningKind | 'blind'; w: number; y0: number; y1: number } | null> = {
  '.': null,
  W: { kind: 'window', w: KIT.window.widthM, y0: KIT.window.sillM, y1: KIT.window.headM },
  B: { kind: 'bigWindow', w: KIT.bigWindow.widthM, y0: KIT.bigWindow.sillM, y1: KIT.bigWindow.headM },
  H: { kind: 'highWindow', w: KIT.highWindow.widthM, y0: KIT.highWindow.sillM, y1: KIT.highWindow.headM },
  D: { kind: 'door', w: KIT.door.widthM, y0: 0, y1: KIT.door.heightM },
  d: { kind: 'door', w: KIT.door.widthM, y0: 0, y1: KIT.door.heightM }, // a fixed (locked) door, baked into the shell
  E: { kind: 'doubleDoor', w: KIT.doubleDoor.widthM, y0: 0, y1: KIT.doubleDoor.heightM },
  K: { kind: 'blind', w: KIT.blind.widthM, y0: KIT.blind.sillM, y1: KIT.blind.headM },
};

interface Cut { x0: number; x1: number; y0: number; y1: number; kind: OpeningKind | 'blind'; code: string; bay: number; storey: number }

export type WallStyle = 'clapboard' | 'plaster' | 'concrete';

interface WallCtx {
  k: Kit;
  rng: Pcg32;
  style: WallStyle;
  t: number;
  wallMat: MaterialKey;
  liningMat: MaterialKey;
  trimMat: MaterialKey;
  surface: KitSurface;
  panes: number; // share of panes broken
  boards: number; // share of clapboards missing
}

/** Panes: intact (two glint strokes), broken (shards left in the frame) or gone. */
function pane(c: WallCtx, x0: number, x1: number, y0: number, y1: number, z: number): void {
  const k = c.k, r = c.rng.next();
  const w = x1 - x0, h = y1 - y0;
  if (r >= c.panes) {
    const gw = KIT.glintWidthM;
    k.beam('glass', [x0 + w * 0.2, y0 + h * 0.45, z], [x0 + w * 0.45, y0 + h * 0.8, z], gw, 0.004, [0, 0, 1]);
    k.beam('glass', [x0 + w * 0.3, y0 + h * 0.3, z], [x0 + w * 0.6, y0 + h * 0.72, z], gw * 0.6, 0.004, [0, 0, 1]);
    return;
  }
  if (r < c.panes * 0.4) return; // the pane is gone
  const n = 1 + c.rng.int(0, KIT.shardsMax - 1);
  const corners: Array<[number, number, number, number]> = [[x0, y0, 1, 1], [x1, y0, -1, 1], [x1, y1, -1, -1], [x0, y1, 1, -1]];
  for (let s = 0; s < n; s++) {
    const [cx, cy, sx, sy] = corners[c.rng.int(0, 3)]!;
    const a = w * c.rng.range(0.25, 0.7), b = h * c.rng.range(0.2, 0.6);
    k.at(tr(0, 0, z), () => k.extrude('glass', [[cx, cy], [cx + sx * a, cy], [cx, cy + sy * b]], -0.003, 0.003));
  }
}

/** One wall piece: a solid box (plaster, concrete) or a lining with lapped boards (clapboard). */
function wallPiece(c: WallCtx, x0: number, x1: number, y0: number, y1: number): void {
  const { k, t } = c;
  if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4) return;
  if (c.style !== 'clapboard') { k.box(c.wallMat, [x0, y0, -t], [x1, y1, 0]); return; }
  const bd = KIT.boardDepthM, bm = KIT.boardM;
  k.box(c.liningMat, [x0, y0, -t], [x1, y1, -bd]);
  for (let row = Math.floor(y0 / bm); row * bm < y1 - 1e-6; row++) {
    const b0 = Math.max(y0, row * bm), b1 = Math.min(y1, (row + 1) * bm);
    if (b1 - b0 < 0.02) continue;
    const full = b0 === row * bm && b1 === (row + 1) * bm;
    if (full && c.rng.next() < c.boards) continue; // a missing board shows the dark lining
    /* Lapped: the lower edge stands out, the upper edge tucks under the board above. */
    const zo = -bd * 0.45;
    k.hexa(c.wallMat, [
      [x0, b0, -bd], [x1, b0, -bd], [x0, b1, -bd], [x1, b1, -bd],
      [x0, b0, 0], [x1, b0, 0], [x0, b1, zo], [x1, b1, zo],
    ]);
  }
}

/** Splits [0, length] x [0, height] around the cuts into rectangles: piers, sills and lintels. */
function decompose(cuts: readonly Cut[], length: number, height: number): Array<[number, number, number, number]> {
  const xs = new Set<number>([0, length]);
  for (const ct of cuts) { xs.add(ct.x0); xs.add(ct.x1); }
  const sorted = [...xs].sort((a, b) => a - b);
  const out: Array<[number, number, number, number]> = [];
  for (let i = 0; i + 1 < sorted.length; i++) {
    const a = sorted[i]!, b = sorted[i + 1]!;
    if (b - a < 1e-6) continue;
    const mid = (a + b) / 2;
    const hits = cuts.filter((ct) => ct.x0 <= mid && mid <= ct.x1).sort((p, q) => p.y0 - q.y0);
    let y = 0;
    for (const h of hits) { if (h.y0 > y) out.push([a, b, y, h.y0]); y = Math.max(y, h.y1); }
    if (y < height) out.push([a, b, y, height]);
  }
  return out;
}

export interface DoorCut { id: string; x0: number; x1: number; y0: number; y1: number; kind: 'door' | 'doubleDoor'; fixed: boolean }

/** A wall in the current frame: x from 0 to `length` along the facade, y up, outer face at z = 0,
    body to z = -t (inside). Cuts real holes; returns the door holes for the caller to hang. */
function wallRun(c: WallCtx, length: number, height: number, cuts: readonly Cut[], openings: Opening[], idPrefix: string): DoorCut[] {
  const k = c.k, t = c.t, tm = KIT.trimM;
  for (const [x0, x1, y0, y1] of decompose(cuts, length, height)) wallPiece(c, x0, x1, y0, y1);
  /* Collision: blinds are solid, so only real holes split the collision boxes. */
  const real = cuts.filter((ct) => ct.kind !== 'blind');
  for (const [x0, x1, y0, y1] of decompose(real, length, height)) {
    if (x1 - x0 > 1e-4 && y1 - y0 > 1e-4) k.colBox([x0, y0, -t], [x1, y1, 0], c.surface);
  }
  const doors: DoorCut[] = [];
  for (const ct of cuts) {
    const { x0, x1, y0, y1 } = ct;
    const w = x1 - x0;
    if (ct.kind === 'blind') {
      const rec = KIT.blind.recessM;
      k.box('dark', [x0, y0, -rec - 0.04], [x1, y1, -rec]);
      for (let m = 1; m < 3; m++) k.box('metal', [x0 + (w * m) / 3 - 0.03, y0, -rec], [x0 + (w * m) / 3 + 0.03, y1, -rec + 0.05]);
      k.box('metal', [x0, (y0 + y1) / 2 - 0.03, -rec], [x1, (y0 + y1) / 2 + 0.03, -rec + 0.05]);
      if (c.rng.next() < c.panes) k.beam('glass', [x0 + w * 0.1, y0 + 0.2, -rec + 0.01], [x0 + w * 0.3, y1 - 0.3, -rec + 0.01], KIT.glintWidthM, 0.004, [0, 0, 1]);
      continue;
    }
    /* Trim around the hole, on the outer face. */
    k.box(c.trimMat, [x0 - tm, y0, -0.01], [x0, y1 + tm, tm * 0.5]);
    k.box(c.trimMat, [x1, y0, -0.01], [x1 + tm, y1 + tm, tm * 0.5]);
    k.box(c.trimMat, [x0 - tm, y1, -0.01], [x1 + tm, y1 + tm, tm * 0.5]);
    const centre = k.point([(x0 + x1) / 2, (y0 + y1) / 2, -t / 2]);
    openings.push({ kind: ct.kind, center: centre, normal: norm(k.dir([0, 0, 1])), widthM: w, heightM: y1 - y0, wallM: t });
    if (ct.kind === 'door' || ct.kind === 'doubleDoor') {
      k.box(c.trimMat, [x0, y0 - 0.02, -t], [x1, y0 + 0.02, 0.02]); // threshold
      doors.push({ id: `${idPrefix}.${ct.storey}${ct.bay}`, x0, x1, y0, y1, kind: ct.kind, fixed: ct.code === 'd' });
      continue;
    }
    /* Windows: a projecting sill, the sash frame, a cross mullion and four panes. */
    k.box(c.trimMat, [x0 - tm * 1.5, y0 - tm, -t * 0.5], [x1 + tm * 1.5, y0, tm * 1.2]);
    const zf = -t * 0.45, fd = tm * 0.6;
    k.box(c.trimMat, [x0, y0, zf - fd / 2], [x0 + fd, y1, zf + fd / 2]);
    k.box(c.trimMat, [x1 - fd, y0, zf - fd / 2], [x1, y1, zf + fd / 2]);
    k.box(c.trimMat, [x0, y0, zf - fd / 2], [x1, y0 + fd, zf + fd / 2]);
    k.box(c.trimMat, [x0, y1 - fd, zf - fd / 2], [x1, y1, zf + fd / 2]);
    const xm = (x0 + x1) / 2, ym = (y0 + y1) / 2;
    k.box(c.trimMat, [xm - fd / 3, y0, zf - fd / 3], [xm + fd / 3, y1, zf + fd / 3]);
    k.box(c.trimMat, [x0, ym - fd / 3, zf - fd / 3], [x1, ym + fd / 3, zf + fd / 3]);
    for (const [px0, px1] of [[x0 + fd, xm - fd / 3], [xm + fd / 3, x1 - fd]] as const) {
      for (const [py0, py1] of [[y0 + fd, ym - fd / 3], [ym + fd / 3, y1 - fd]] as const) pane(c, px0, px1, py0, py1, zf);
    }
  }
  return doors;
}

/* ---------- Doors ---------- */

/** A door leaf about its hinge: runs along +x from the hinge, y up, centred on z = 0. */
function drawLeaf(k: Kit, widthM: number, heightM: number, thickM: number, mat: MaterialKey, glazed: boolean): void {
  const g = 0.004; // clearance to the frame
  const w = widthM - 2 * g, h = heightM - g;
  if (glazed) {
    const f = 0.09;
    k.box(mat, [g, g, -thickM / 2], [g + f, h, thickM / 2]);
    k.box(mat, [w - f, g, -thickM / 2], [w, h, thickM / 2]);
    k.box(mat, [g, g, -thickM / 2], [w, g + 0.9, thickM / 2]);
    k.box(mat, [g, h - f, -thickM / 2], [w, h, thickM / 2]);
    k.box(mat, [g + f, 0.9, -0.006], [w - f, h - f, 0.006]); // the glazed panel, recessed
  } else {
    k.box(mat, [g, g, -thickM / 2], [w, h, thickM / 2]);
    /* Two raised panels each side. */
    for (const s of [1, -1]) for (const [y0, y1] of [[0.15, 0.95], [1.1, h - 0.15]] as const) {
      k.box(mat, [g + 0.12, y0, s > 0 ? thickM / 2 : -thickM / 2 - 0.012], [w - 0.12, y1, s > 0 ? thickM / 2 + 0.012 : -thickM / 2]);
    }
  }
  k.boxC(mat, [w - 0.08, 1.0, 0], [0.05, 0.05, thickM + 0.1]); // handle (same material: one draw call per leaf)
}

function doorLeafGroups(widthM: number, heightM: number, thickM: number, mat: MaterialKey, glazed: boolean): GeoGroup[] {
  const k = new Kit();
  drawLeaf(k, widthM, heightM, thickM, mat, glazed);
  return k.groups();
}

/** The collision box of a door leaf at an opening angle (radians, 0 closed). */
export function doorCollider(d: DoorSpec, angleRad: number): CollisionBox {
  const rot = d.closedRotY + d.sense * angleRad;
  const c = Math.cos(rot), s = Math.sin(rot);
  const hx = d.widthM / 2;
  return {
    center: [d.hinge[0] + c * hx, d.hinge[1] + d.heightM / 2, d.hinge[2] - s * hx],
    halfExtents: [hx, d.heightM / 2, d.thickM / 2], rotY: rot, material: 'wood', tag: `door:${d.id}`,
  };
}

interface Hung { part: Part; spec: Omit<DoorSpec, 'hinge' | 'closedRotY'> & { hingeLocal: Vec3; closedRotLocal: number } }

/** Hangs leaves in a door hole (current frame = the wall's frame). A double door gets two leaves
    meeting in the middle. Leaves swing inward by openRad. */
function hangDoor(k: Kit, d: DoorCut, t: number, openRad: number, mat: MaterialKey, glazed: boolean, hung: Hung[]): void {
  const leaves: Array<{ hx: number; w: number; mirror: boolean; id: string }> = d.kind === 'doubleDoor'
    ? [{ hx: d.x0, w: (d.x1 - d.x0) / 2, mirror: false, id: `${d.id}L` }, { hx: d.x1, w: (d.x1 - d.x0) / 2, mirror: true, id: `${d.id}R` }]
    : [{ hx: d.x0, w: d.x1 - d.x0, mirror: false, id: d.id }];
  const thick = d.kind === 'doubleDoor' ? KIT.doubleDoor.thickM : KIT.door.thickM;
  for (const lf of leaves) {
    const closed = k.yaw() + (lf.mirror ? Math.PI : 0);
    const sense: 1 | -1 = lf.mirror ? -1 : 1;
    const hingeLocal = k.point([lf.hx, d.y0, -t / 2]);
    const part: Part = {
      name: `door:${lf.id}`, position: hingeLocal, rotY: closed + sense * openRad,
      groups: doorLeafGroups(lf.w, d.y1 - d.y0, thick, mat, glazed), axis: [0, 1, 0],
    };
    hung.push({ part, spec: { id: lf.id, part: part.name, sense, widthM: lf.w, heightM: d.y1 - d.y0, thickM: thick, openRad, hingeLocal, closedRotLocal: closed } });
  }
}

/* ---------- Shape grammar: shells ---------- */

export interface ShellSpec {
  name: string;
  bays: readonly [number, number];
  storeys: number;
  storeyM: number;
  plinthM: number;
  style: WallStyle;
  wallM: number;
  wallMat: MaterialKey;
  liningMat: MaterialKey;
  trimMat: MaterialKey;
  surface: KitSurface;
  floorSurface: KitSurface;
  /** One string per storey (ground first), one code per bay, read from each side's start corner
      (s: from the west corner, e: from the south, n: from the east, w: from the north). */
  facades: Record<Side, readonly string[]>;
  roof: { kind: 'gable' | 'barrel' | 'flat'; axis: 'x' | 'z'; pitchRad: number; riseM: number; overhangM: number; parapetM: number; mat: MaterialKey };
  decay: { panes: number; boards: number; sagM: number };
  doorOpenRad: number;
  doorMat: MaterialKey;
  glazedDoors: boolean;
  ceiling: boolean;
}

interface ShellOut { hung: Hung[]; top: number; W: number; D: number; grammar: GrammarRecord; openings: Opening[] }

/** Wall frames of the four sides: start corner, yaw and length (outer face on the footprint). */
function sideFrames(W: number, D: number): Array<{ side: Side; m: M34; length: number }> {
  return [
    { side: 's', m: tr(-W / 2, 0, D / 2), length: W },
    { side: 'e', m: mul(tr(W / 2, 0, D / 2), ry(Math.PI / 2)), length: D },
    { side: 'n', m: mul(tr(W / 2, 0, -D / 2), ry(Math.PI)), length: W },
    { side: 'w', m: mul(tr(-W / 2, 0, -D / 2), ry(-Math.PI / 2)), length: D },
  ];
}

/** Footprint, floors, openings and roof of one shell, in the kit's current frame (centred on the
    footprint, y = 0 on the pad). */
function shell(k: Kit, s: ShellSpec, rng: Pcg32): ShellOut {
  const W = s.bays[0] * GRID_M, D = s.bays[1] * GRID_M;
  const t = s.wallM, H = s.storeys * s.storeyM, top = s.plinthM + H;
  const grammar: GrammarRecord = { name: s.name, bays: [s.bays[0], s.bays[1]], storeys: s.storeys, storeyM: s.storeyM, cuts: [] };
  const openings: Opening[] = [];
  /* Floors: the slab, reaching below the pad. */
  k.box('concrete', [-W / 2, -KIT.foundationM, -D / 2], [W / 2, s.plinthM, D / 2]);
  k.colBox([-W / 2, -KIT.foundationM, -D / 2], [W / 2, s.plinthM, D / 2], s.floorSurface);
  const ctx: WallCtx = { k, rng, style: s.style, t, wallMat: s.wallMat, liningMat: s.liningMat, trimMat: s.trimMat, surface: s.surface, panes: s.decay.panes, boards: s.decay.boards };
  const hung: Hung[] = [];
  for (const f of sideFrames(W, D)) {
    const bays = Math.round(f.length / GRID_M);
    const cuts: Cut[] = [];
    s.facades[f.side].forEach((row, storey) => {
      if (row.length !== bays) throw new Error(`${s.name}: facade ${f.side} storey ${storey} has ${row.length} codes for ${bays} bays`);
      for (let b = 0; b < bays; b++) {
        const code = row[b]!;
        const spec = CODES[code];
        if (spec === undefined) throw new Error(`${s.name}: unknown facade code '${code}'`);
        if (!spec) continue;
        /* A run of E is one double door centred on the run. */
        if (code === 'E' && b > 0 && row[b - 1] === 'E') continue;
        let run = 1;
        while (code === 'E' && row[b + run] === 'E') run++;
        const xc = (b + run / 2) * GRID_M;
        const y0 = s.storeyM * storey + spec.y0, y1 = s.storeyM * storey + spec.y1;
        cuts.push({ x0: xc - spec.w / 2, x1: xc + spec.w / 2, y0, y1, kind: spec.kind, code, bay: b, storey });
        grammar.cuts.push({ side: f.side, storey, bay: b, code, xM: xc, widthM: spec.w });
      }
    });
    k.at(mul(f.m, tr(0, s.plinthM, 0)), () => {
      const doors = wallRun(ctx, f.length - t, H, cuts, openings, `${s.name}.${f.side}`);
      for (const d of doors) {
        if (!d.fixed) { hangDoor(k, d, t, s.doorOpenRad, s.doorMat, s.glazedDoors, hung); continue; }
        const w = d.x1 - d.x0, h = d.y1 - d.y0;
        k.at(tr(d.x0, d.y0, -t / 2), () => {
          drawLeaf(k, w, h, KIT.door.thickM, s.doorMat, false);
          k.col([w / 2, h / 2, 0], [w / 2, h / 2, KIT.door.thickM / 2], s.surface, 0, `door:fixed:${d.id}`);
        });
      }
      /* Steps up to raised doors. */
      for (const d of doors) {
        const steps = Math.ceil(s.plinthM / KIT.stepRiseM - 1e-6);
        for (let i = 0; i < steps; i++) {
          const yTop = s.plinthM - (i + 1) * (s.plinthM / steps) - s.plinthM;
          const zz = (i + 1) * KIT.stepRunM;
          k.box('concrete', [d.x0 - 0.2, -s.plinthM - KIT.foundationM / 2, zz - KIT.stepRunM], [d.x1 + 0.2, yTop + s.plinthM / steps, zz]);
          k.colBox([d.x0 - 0.2, -s.plinthM - KIT.foundationM / 2, zz - KIT.stepRunM], [d.x1 + 0.2, yTop + s.plinthM / steps, zz], 'concrete');
        }
      }
    });
  }
  if (s.ceiling) k.box(s.liningMat, [-W / 2 + t, top - 0.06, -D / 2 + t], [W / 2 - t, top, D / 2 - t]);
  roof(k, s, rng, W, D, top);
  return { hung, top, W, D, grammar, openings };
}

/** The roof over a W x D footprint whose walls end at `top`. */
function roof(k: Kit, s: ShellSpec, rng: Pcg32, W0: number, D0: number, top: number): void {
  const r = s.roof, t = s.wallM, oh = r.overhangM, rt = KIT.roofM;
  if (r.kind === 'flat') {
    k.box(r.mat, [-W0 / 2 - oh, top, -D0 / 2 - oh], [W0 / 2 + oh, top + rt * 2, D0 / 2 + oh]);
    if (r.parapetM > 0) {
      const p = r.parapetM, y0 = top, y1 = top + p, pw = t;
      k.box(s.wallMat, [-W0 / 2, y0, D0 / 2 - pw], [W0 / 2, y1, D0 / 2]);
      k.box(s.wallMat, [-W0 / 2, y0, -D0 / 2], [W0 / 2, y1, -D0 / 2 + pw]);
      k.box(s.wallMat, [-W0 / 2, y0, -D0 / 2 + pw], [-W0 / 2 + pw, y1, D0 / 2 - pw]);
      k.box(s.wallMat, [W0 / 2 - pw, y0, -D0 / 2 + pw], [W0 / 2, y1, D0 / 2 - pw]);
      k.box('metal', [-W0 / 2 - 0.03, y1, -D0 / 2 - 0.03], [W0 / 2 + 0.03, y1 + 0.06, D0 / 2 + 0.03]); // coping
    }
    k.colBox([-W0 / 2, top, -D0 / 2], [W0 / 2, top + rt * 2, D0 / 2], 'concrete');
    return;
  }
  /* Gable and barrel are built with the ridge along the frame's x; axis 'z' turns the frame. */
  const along = r.axis === 'x';
  const W = along ? W0 : D0, D = along ? D0 : W0;
  k.at(along ? ident() : ry(Math.PI / 2), () => {
    const sag = s.decay.sagM;
    const xs = (u: number): number => -W / 2 - oh + u * (W + 2 * oh);
    const sagAt = (u: number, v: number): number => sag * Math.sin(Math.PI * u) * v;
    let profile: (zz: number) => number; // roof underside height above `top` at z (|z| <= D/2)
    if (r.kind === 'gable') {
      const tan = Math.tan(r.pitchRad);
      profile = (zz) => (D / 2 - Math.abs(zz)) * tan;
      const eave = -oh * tan;
      for (const sideSign of [1, -1]) {
        k.sheet(r.mat, 6, 2, (u, v) => {
          const zz = sideSign * (D / 2 + oh) * (1 - v);
          return [xs(u), top + eave + v * (D / 2 + oh) * tan - sagAt(u, v), zz];
        }, rt);
        /* Fascia board along the eave. */
        k.beam('trim', [xs(0), top + eave - 0.08, sideSign * (D / 2 + oh)], [xs(1), top + eave - 0.08, sideSign * (D / 2 + oh)], 0.04, 0.18);
      }
      /* Ridge cap. */
      const nR = 6;
      for (let i = 0; i < nR; i++) {
        const u0 = i / nR, u1 = (i + 1) / nR;
        k.beam(r.mat, [xs(u0), top + (D / 2) * tan - sagAt(u0, 1) + rt * 1.2, 0], [xs(u1), top + (D / 2) * tan - sagAt(u1, 1) + rt * 1.2, 0], 0.22, 0.1);
      }
    } else {
      const rise = r.riseM, half = D / 2 + oh;
      profile = (zz) => rise * (1 - (zz / half) ** 2);
      k.sheet(r.mat, 4, 12, (u, v) => {
        const zz = half * (1 - 2 * v);
        return [xs(u), top + rise * (1 - (zz / half) ** 2) - sag * Math.sin(Math.PI * u) * (1 - Math.abs(1 - 2 * v)), zz];
      }, rt);
      for (const sideSign of [1, -1]) k.beam('chrome', [xs(0), top - 0.05, sideSign * half], [xs(1), top - 0.05, sideSign * half], 0.05, 0.12);
    }
    /* Gable infill on the two end walls (the wall's thickness, inside the footprint). */
    const pts: Array<[number, number]> = [];
    const n = r.kind === 'gable' ? 2 : 12;
    for (let i = 0; i <= n; i++) {
      const zz = -D / 2 + (D * i) / n;
      pts.push([-zz, top + profile(zz)]);
    }
    for (const [xw, z0, z1] of [[W / 2, -t, 0], [-W / 2, 0, t]] as const) {
      k.at(mul(tr(xw, 0, 0), ry(Math.PI / 2)), () => k.extrude(s.wallMat, pts, z0, z1));
    }
    /* A ceiling-height collision lid so nothing falls into the roof space. */
    k.colBox([-W / 2, top, -D / 2], [W / 2, top + rt, D / 2], 'wood');
    void rng;
  });
}

/** Finishes a kit as building data: world colliders, anchors, door specs. */
function finish(name: string, k: Kit, position: Vec3, rotY: number, hung: Hung[], extra: Partial<BuildingData>): BuildingData {
  const place = (p: Vec3): Vec3 => placePoint(position, rotY, p);
  const colliders = k.colliders.map((b) => ({ ...b, center: place(b.center), rotY: b.rotY + rotY }));
  const anchors: Record<string, Anchor> = {};
  for (const [key, a] of Object.entries(k.anchors)) anchors[key] = { pos: place(a.pos), rotY: a.rotY + rotY };
  const doors: DoorSpec[] = hung.map((h) => {
    const { hingeLocal, closedRotLocal, ...rest } = h.spec;
    return { ...rest, hinge: place(hingeLocal), closedRotY: closedRotLocal + rotY };
  });
  for (const d of doors) colliders.push(doorCollider(d, d.openRad));
  const groups = k.groups();
  const parts = [...(extra.parts ?? []), ...hung.map((h) => h.part)];
  const b: BuildingData = {
    name, position, rotY, groups, parts, colliders,
    openings: (extra.openings ?? []).map((o) => ({ ...o, center: place(o.center), normal: placeDir(rotY, o.normal) })),
    doors, anchors: { ...anchors, ...(extra.anchors ?? {}) },
    footprints: extra.footprints ?? [],
    lights: extra.lights ?? [], ladders: extra.ladders ?? [], rooms: extra.rooms ?? [], grammar: extra.grammar ?? [],
    stats: { triangles: 0, drawCalls: 0, colliders: colliders.length },
  };
  b.stats.triangles = trianglesOf(groups) + parts.reduce((s, p) => s + trianglesOf(p.groups), 0);
  b.stats.drawCalls = groups.length + parts.reduce((s, p) => s + p.groups.length, 0);
  return b;
}

const placeDir = (rotY: number, d: Vec3): Vec3 => { const c = Math.cos(rotY), s = Math.sin(rotY); return [c * d[0] + s * d[2], d[1], -s * d[0] + c * d[2]]; };

/** A local box (building frame) as a world collision box, for rooms and volumes. */
function worldBox(position: Vec3, rotY: number, min: Vec3, max: Vec3, material: KitSurface, tag?: string): CollisionBox {
  const c: Vec3 = [(min[0] + max[0]) / 2, (min[1] + max[1]) / 2, (min[2] + max[2]) / 2];
  const box: CollisionBox = { center: placePoint(position, rotY, c), halfExtents: [(max[0] - min[0]) / 2, (max[1] - min[1]) / 2, (max[2] - min[2]) / 2], rotY, material };
  if (tag) box.tag = tag;
  return box;
}

/* ---------- Draw-call palettes ----------
   The ink pipeline redraws surfaces from shape and light, with albedo mostly ignored (§5), so a
   building needs few materials. Each building draws its minor kit keys as one of its main ones:
   one draw call per remaining key (§10 budget). */
const PALETTE: Record<string, Partial<Record<MaterialKey, MaterialKey>>> = {
  guardHut: { concrete: 'board', glass: 'trim', metal: 'wood', dark: 'wood', interior: 'wood' },
  diner: { trim: 'chrome', glass: 'chrome', seat: 'interior', wood: 'interior', dark: 'interior', concrete: 'plaster', rust: 'metal' },
  gasStation: { concrete: 'plaster', trim: 'plaster', roof: 'plaster', rust: 'metal', dark: 'metal', wood: 'metal', interior: 'metal', glass: 'metal' },
  lakeHouse: { concrete: 'board', glass: 'trim', dark: 'wood', brick: 'roof' },
  facility: { roof: 'concrete', trim: 'metal', glass: 'metal', lamp: 'metal' },
  shed: { roof: 'concrete', trim: 'metal', glass: 'metal', dark: 'metal' },
  tower: { concrete: 'metal', rust: 'metal', dark: 'metal' },
  fence: { metal: 'rust' },
  lamps: { concrete: 'metal', rust: 'metal', dark: 'metal' },
};
const kitFor = (palette: string): Kit => { const k = new Kit(); k.remap = PALETTE[palette] ?? {}; return k; };

/* ---------- Shared pieces ---------- */

/** Steps down from a platform edge at z = 0 (current frame) of height h to the ground, going +z,
    spanning x0..x1. Each riser is at most KIT.stepRiseM. */
function stair(k: Kit, x0: number, x1: number, h: number, mat: MaterialKey, surface: KitSurface): void {
  const n = Math.ceil(h / KIT.stepRiseM - 1e-6);
  const rise = h / n;
  for (let i = 0; i < n - 1; i++) {
    const min: Vec3 = [x0, -KIT.foundationM, i * KIT.stepRunM], max: Vec3 = [x1, h - (i + 1) * rise, (i + 1) * KIT.stepRunM];
    k.box(mat, min, max);
    k.colBox(min, max, surface);
  }
}

/** Ground under a building: its named pad when there is one, else the terrain. */
export interface RidgeGround extends Heightfield { pads: Record<string, number> }
const padY = (f: RidgeGround, name: string, x: number, z: number): number => f.pads[name] ?? heightAt(f, x, z);

const facingTo = (from: Vec3, to: readonly [number, number]): number => Math.atan2(-(to[0] - from[0]), -(to[1] - from[2]));

/* ---------- The guard hut (§13 beat 3) ---------- */

function guardHut(f: RidgeGround): BuildingData {
  const S = BS.guardHut, G = L.guardHut;
  const pos: Vec3 = [G.x, padY(f, 'grounds', G.x, G.z), G.z];
  const rng = stream('buildings:guardHut');
  const k = kitFor('guardHut');
  const spec: ShellSpec = {
    name: 'guardHut', bays: S.bays, storeys: 1, storeyM: S.storeyM, plinthM: S.plinthM, style: 'clapboard', wallM: KIT.wallM,
    wallMat: 'board', liningMat: 'wood', trimMat: 'trim', surface: 'wood', floorSurface: 'linoleum',
    /* The door faces the gate road (west); windows watch the gate (south) and the road. */
    facades: { s: ['WW'], e: ['W.'], n: ['..'], w: ['DW'] },
    roof: { kind: 'gable', axis: 'z', pitchRad: S.roofPitchRad, riseM: 0, overhangM: S.overhangM, parapetM: 0, mat: 'roof' },
    decay: S.decay, doorOpenRad: S.doorOpenRad, doorMat: 'wood', glazedDoors: true, ceiling: true,
  };
  const out = shell(k, spec, rng);
  const p = S.plinthM, t = KIT.wallM, inner = out.W / 2 - t;
  /* The desk under the south window: it holds the journal and the dead radio (keycard under it). */
  const deskTop = p + 0.76, deskX = -0.6, deskZ = inner - 0.38;
  k.box('wood', [deskX - 0.8, deskTop - 0.04, deskZ - 0.38], [deskX + 0.8, deskTop, deskZ + 0.38]);
  k.box('wood', [deskX - 0.78, p, deskZ - 0.36], [deskX - 0.36, deskTop - 0.04, deskZ + 0.36]); // drawer pedestal
  for (const sx of [0.74]) for (const sz of [-0.32, 0.32]) k.box('wood', [deskX + sx - 0.03, p, deskZ + sz - 0.03], [deskX + sx + 0.03, deskTop - 0.04, deskZ + sz + 0.03]);
  for (let d = 0; d < 3; d++) k.box('metal', [deskX - 0.6, p + 0.12 + d * 0.2, deskZ - 0.385], [deskX - 0.54, p + 0.16 + d * 0.2, deskZ - 0.37]);
  k.colBox([deskX - 0.8, p, deskZ - 0.38], [deskX + 0.8, deskTop, deskZ + 0.38], 'wood');
  /* The chair, pushed back. */
  const chX = deskX + 0.1, chZ = deskZ - 0.85;
  k.box('wood', [chX - 0.22, p + 0.44, chZ - 0.22], [chX + 0.22, p + 0.48, chZ + 0.22]);
  for (const sx of [-0.19, 0.19]) for (const sz of [-0.19, 0.19]) k.box('metal', [chX + sx - 0.02, p, chZ + sz - 0.02], [chX + sx + 0.02, p + 0.44, chZ + sz + 0.02]);
  k.box('wood', [chX - 0.22, p + 0.48, chZ - 0.24], [chX + 0.22, p + 0.92, chZ - 0.2]);
  k.colBox([chX - 0.22, p, chZ - 0.24], [chX + 0.22, p + 0.92, chZ + 0.22], 'wood');
  /* A filing cabinet in the north-east corner and a shelf of box files on the north wall. */
  k.box('metal', [inner - 0.5, p, -inner], [inner, p + 1.32, -inner + 0.62]);
  for (let d = 0; d < 4; d++) k.box('dark', [inner - 0.45, p + 0.1 + d * 0.31, -inner + 0.62], [inner - 0.05, p + 0.14 + d * 0.31, -inner + 0.635]);
  k.colBox([inner - 0.5, p, -inner], [inner, p + 1.32, -inner + 0.62], 'metal');
  k.box('wood', [-0.9, p + 1.6, -inner], [0.9, p + 1.63, -inner + 0.3]);
  for (let i = 0; i < 7; i++) {
    const lean = rng.range(-0.08, 0.08);
    k.at(mul(tr(-0.8 + i * 0.22, p + 1.63, -inner + 0.15), rz(lean)), () => k.box('dark', [-0.04, 0, -0.13], [0.04, 0.32, 0.13]));
  }
  /* The lamp: a pendant shade over the desk. The lit room recharges the flashlight (§4). */
  const top = out.top, lampY = top - 0.55;
  k.beam('dark', [deskX, top - 0.06, deskZ - 0.2], [deskX, lampY + 0.16, deskZ - 0.2], 0.012);
  k.cyl('metal', [deskX, lampY + 0.16, deskZ - 0.2], [deskX, lampY, deskZ - 0.2], 0.04, 0.17, 10);
  k.sphere('lamp', [deskX, lampY + 0.02, deskZ - 0.2], 0.045);
  k.anchor('lampAnchor', [deskX, lampY, deskZ - 0.2]);
  k.anchor('journalAnchor', [deskX - 0.35, deskTop, deskZ - 0.05], Math.PI);
  k.anchor('radioAnchor', [deskX + 0.4, deskTop, deskZ + 0.1], Math.PI);
  k.anchor('keycardAnchor', [deskX + 0.4, deskTop + 0.001, deskZ + 0.1], Math.PI);
  k.anchor('savePointAnchor', [chX, p, chZ], Math.PI);
  k.anchor('doorAnchor', [-out.W / 2 - 0.8, 0, -GRID_M / 2], -Math.PI / 2);
  k.anchor('interiorAnchor', [0, p, 0], Math.PI);
  const lamp = k.anchors['lampAnchor']!.pos;
  return finish('guardHut', k, pos, G.rotY, out.hung, {
    openings: out.openings, grammar: [out.grammar],
    footprints: [{ x: pos[0], z: pos[2], hx: out.W / 2 + GRID_M / 2, hz: out.D / 2 + GRID_M / 2, rotY: G.rotY }],
    lights: [{ name: 'guardHutLamp', pos: placePoint(pos, G.rotY, lamp), colour: HUT_LAMP.colour, intensity: HUT_LAMP.intensity, rangeM: HUT_LAMP.rangeM, on: true }],
    rooms: [{ name: 'guardHut', box: worldBox(pos, G.rotY, [-inner, p, -inner], [inner, top, inner], 'linoleum', 'room:guardHut') }],
  });
}

/* ---------- The diner (Ruth Hale's, SQ-04) ---------- */

function diner(f: RidgeGround): BuildingData {
  const S = BS.diner, P = L.diner;
  const pos: Vec3 = [P.x, padY(f, 'diner', P.x, P.z), P.z];
  const rng = stream('buildings:diner');
  const k = kitFor('diner');
  const spec: ShellSpec = {
    name: 'diner', bays: S.bays, storeys: 1, storeyM: S.storeyM, plinthM: S.plinthM, style: 'plaster', wallM: KIT.wallM,
    wallMat: 'plaster', liningMat: 'interior', trimMat: 'chrome', surface: 'metal', floorSurface: 'linoleum',
    /* The long front (east) faces the road. */
    facades: { s: ['B.B'], e: ['BBDBBB'], n: ['.d.'], w: ['H.HH.H'] },
    roof: { kind: 'barrel', axis: 'z', pitchRad: 0, riseM: S.barrelRiseM, overhangM: S.overhangM, parapetM: 0, mat: 'metal' },
    decay: S.decay, doorOpenRad: S.doorOpenRad, doorMat: 'trim', glazedDoors: true, ceiling: true,
  };
  const out = shell(k, spec, rng);
  const W = out.W, D = out.D, p = S.plinthM, t = KIT.wallM, top = out.top;
  /* Chrome bands round the car-body walls, below the sills and above the heads. */
  for (const y of [p + 0.42, p + 2.62]) {
    k.box('chrome', [-W / 2 - 0.03, y, D / 2], [W / 2 + 0.03, y + 0.08, D / 2 + 0.03]);
    k.box('chrome', [-W / 2 - 0.03, y, -D / 2 - 0.03], [W / 2 + 0.03, y + 0.08, -D / 2]);
    k.box('chrome', [W / 2, y, -D / 2], [W / 2 + 0.03, y + 0.08, D / 2]);
    k.box('chrome', [-W / 2 - 0.03, y, -D / 2], [-W / 2, y + 0.08, D / 2]);
  }
  /* The porch along the front door (e side, bay 2 centre at z = 1.2), with a canopy and a bench. */
  const dz = D / 2 - 2.5 * GRID_M, pd = S.porchDepthM;
  const z0 = dz - 1.5 * GRID_M, z1 = dz + 1.5 * GRID_M;
  k.box('wood', [W / 2, -KIT.foundationM, z0], [W / 2 + pd, p, z1]);
  k.colBox([W / 2, -KIT.foundationM, z0], [W / 2 + pd, p, z1], 'wood');
  k.at(mul(tr(W / 2 + pd, 0, dz), ry(Math.PI / 2)), () => stair(k, -1.2, 1.2, p, 'concrete', 'concrete'));
  const cy = p + 2.9;
  k.box('metal', [W / 2, cy, z0], [W / 2 + pd + 0.2, cy + 0.14, z1]);
  k.box('chrome', [W / 2 + pd + 0.2, cy - 0.04, z0], [W / 2 + pd + 0.24, cy + 0.18, z1]);
  for (const zz of [z0 + 0.15, z1 - 0.15]) {
    k.cyl('chrome', [W / 2 + pd + 0.05, p, zz], [W / 2 + pd + 0.05, cy, zz], 0.05, 0.05, 8);
    k.col([W / 2 + pd + 0.05, (p + cy) / 2, zz], [0.05, (cy - p) / 2, 0.05], 'metal');
  }
  const bz = z1 - 0.9;
  k.box('wood', [W / 2 + 0.05, p + 0.42, bz - 0.6], [W / 2 + 0.5, p + 0.47, bz + 0.6]);
  k.box('wood', [W / 2 + 0.03, p + 0.47, bz - 0.6], [W / 2 + 0.08, p + 0.95, bz + 0.6]);
  for (const zz of [bz - 0.55, bz + 0.55]) k.box('metal', [W / 2 + 0.1, p, zz - 0.03], [W / 2 + 0.45, p + 0.42, zz + 0.03]);
  k.colBox([W / 2, p, bz - 0.6], [W / 2 + 0.5, p + 0.95, bz + 0.6], 'wood');
  /* Inside: the counter along the back wall with six stools, and booths under the front windows. */
  const cx0 = -W / 2 + t + 1.0, cx1 = cx0 + 0.6;
  k.box('trim', [cx0, p, -D / 2 + t + 1.2], [cx1, p + 1.0, D / 2 - t - 1.6]);
  k.box('chrome', [cx0 - 0.05, p + 1.0, -D / 2 + t + 1.2], [cx1 + 0.05, p + 1.05, D / 2 - t - 1.6]);
  k.colBox([cx0, p, -D / 2 + t + 1.2], [cx1, p + 1.05, D / 2 - t - 1.6], 'wood');
  for (let i = 0; i < 6; i++) {
    const zz = -D / 2 + t + 1.8 + i * 1.6;
    k.cyl('chrome', [cx1 + 0.45, p, zz], [cx1 + 0.45, p + 0.7, zz], 0.04, 0.04, 6);
    k.cyl('seat', [cx1 + 0.45, p + 0.7, zz], [cx1 + 0.45, p + 0.78, zz], 0.2, 0.2, 10);
  }
  for (const b of [0, 1, 3, 4, 5]) {
    const zz = D / 2 - (b + 0.5) * GRID_M, x1 = W / 2 - t;
    k.box('trim', [x1 - 0.75, p + 0.72, zz - 0.45], [x1, p + 0.76, zz + 0.45]);
    k.box('chrome', [x1 - 0.42, p, zz - 0.05], [x1 - 0.34, p + 0.72, zz + 0.05]);
    for (const s of [-1, 1]) {
      k.box('seat', [x1 - 0.8, p + 0.4, zz + s * 0.55 - 0.25], [x1, p + 0.48, zz + s * 0.55 + 0.25]);
      k.box('seat', [x1 - 0.8, p + 0.48, zz + s * 0.85 - 0.06], [x1, p + 1.05, zz + s * 0.85 + 0.06]);
    }
    k.colBox([x1 - 0.8, p, zz - 0.95], [x1, p + 1.05, zz + 0.95], 'wood');
  }
  /* The sign by the road: a leaning frame with a torn panel and "DINER" in chrome tube. */
  const sx = W / 2 + 3 * GRID_M, sz = D / 2 + GRID_M, sh = S.signHeightM, sw = S.signWidthM;
  k.at(chain(tr(sx, 0, sz), ry(Math.PI / 2), rz(S.signLeanRad)), () => {
    k.cyl('rust', [0, -0.5, 0], [0, sh, 0], 0.11, 0.09, 8);
    const fy0 = sh - 1.9, fy1 = sh;
    k.beam('rust', [-sw / 2, fy0, 0], [sw / 2, fy0, 0], 0.08);
    k.beam('rust', [-sw / 2, fy1, 0], [sw / 2, fy1, 0], 0.08);
    k.beam('rust', [-sw / 2, fy0, 0], [-sw / 2, fy1, 0], 0.08);
    k.beam('rust', [sw / 2, fy0, 0], [sw / 2, fy1, 0], 0.08);
    /* What is left of the panel: its left part, torn on a diagonal. */
    k.extrude('trim', [[-sw / 2, fy0], [-sw / 2 + sw * rng.range(0.35, 0.5), fy0], [-sw / 2 + sw * rng.range(0.15, 0.3), fy1], [-sw / 2, fy1]], -0.06, -0.02);
    const capM = 0.75, font: FontName = 'triplex';
    const tw = textStrokes(getFont(font), 'DINER', 0, 0, capM).reduce((m, s) => Math.max(m, ...s.map((q) => q[0])), 0);
    k.at(tr(-tw / 2, fy0 + 0.55, 0.02), () => k.letters('chrome', 'DINER', font, capM, 0.045, 0.05));
  });
  k.col([sx, (sh - 0.5) / 2, sz], [0.12, (sh + 0.5) / 2, 0.12], 'metal');
  k.anchor('doorAnchor', [W / 2 + 1.2, p, dz], Math.PI / 2);
  k.anchor('ruthAnchor', [W / 2 + 0.3, p, bz], -Math.PI / 2);
  k.anchor('counterAnchor', [cx0 - 0.5, p, 0], -Math.PI / 2);
  k.anchor('signAnchor', [sx, 0, sz], -Math.PI / 2);
  return finish('diner', k, pos, P.rotY, out.hung, {
    openings: out.openings, grammar: [out.grammar],
    footprints: [{ x: pos[0], z: pos[2], hx: 19, hz: 15, rotY: P.rotY }],
    rooms: [{ name: 'diner', box: worldBox(pos, P.rotY, [-W / 2 + t, p, -D / 2 + t], [W / 2 - t, top, D / 2 - t], 'linoleum', 'room:diner') }],
  });
}

/* ---------- The gas station (SQ-05's map) ---------- */

function pump(k: Kit, rng: Pcg32): void {
  k.box('rust', [-0.21, 0.2, -0.28], [0.21, 1.6, 0.28]);
  k.box('trim', [-0.23, 0.9, -0.22], [0.23, 1.4, 0.22]); // the dial face, both sides
  k.box('dark', [-0.235, 1.05, -0.12], [0.235, 1.25, 0.12]);
  k.cyl('metal', [0, 1.6, 0], [0, 1.68, 0], 0.08, 0.08, 8);
  if (rng.next() > 0.5) k.sphere('glass', [0, 1.82, 0], 0.15, 10, 6);
  else k.extrude('glass', [[-0.15, 1.68], [0.02, 1.68], [-0.06, 1.85]], -0.02, 0.02); // the globe broke
  /* Hose to the nozzle in its holster. */
  k.beam('dark', [0.22, 1.2, 0.18], [0.3, 0.6, 0.18], 0.03);
  k.beam('dark', [0.3, 0.6, 0.18], [0.24, 1.0, 0.24], 0.03);
  k.box('metal', [0.21, 0.98, 0.2], [0.28, 1.12, 0.3]);
  k.colBox([-0.23, 0, -0.28], [0.23, 1.6, 0.28], 'metal');
}

function gasStation(f: RidgeGround): BuildingData {
  const S = BS.gasStation, P = L.gasStation;
  const pos: Vec3 = [P.x, padY(f, 'gasStation', P.x, P.z), P.z];
  const rng = stream('buildings:gasStation');
  const k = kitFor('gasStation');
  /* The canopy, toward the road (west), on four columns; its north-west column has buckled and
     that corner sags. */
  const cw = S.canopyBays[0] * GRID_M, cd = S.canopyBays[1] * GRID_M, ccx = -6, ch = S.canopyHeightM, fas = S.canopyFasciaM;
  const sagAt = (u: number, v: number): number => S.canopySagM * (1 - u) * (1 - v);
  k.sheet('trim', 4, 4, (u, v) => [ccx - cw / 2 + u * cw, ch - sagAt(u, v), -cd / 2 + v * cd], fas);
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const x = ccx + sx * (cw / 2 - 0.6), z = sz * (cd / 2 - 0.8);
    const u = (x - (ccx - cw / 2)) / cw, v = (z + cd / 2) / cd;
    const yTop = ch - sagAt(u, v);
    const lean = sx < 0 && sz < 0 ? 0.18 : 0;
    k.beam('metal', [x, 0, z], [x + lean, yTop, z + lean * 0.5], 0.3, 0.3);
    k.col([x + lean / 2, yTop / 2, z + lean / 4], [0.15 + Math.abs(lean) / 2, yTop / 2, 0.15 + Math.abs(lean) / 4], 'metal');
  }
  /* Pump island and the two pumps. */
  k.box('concrete', [ccx - 0.6, -0.2, -3], [ccx + 0.6, 0.2, 3]);
  k.colBox([ccx - 0.6, -0.2, -3], [ccx + 0.6, 0.2, 3], 'concrete');
  for (const [i, zz] of [[1, -1.5], [2, 1.5]] as const) {
    k.at(tr(ccx, 0, zz), () => pump(k, rng));
    k.anchor(`pump${i}Anchor`, [ccx - 0.9, 0, zz], -Math.PI / 2);
  }
  /* The kiosk behind, its door facing the pumps. */
  const kx = 7.2;
  const spec: ShellSpec = {
    name: 'gasKiosk', bays: S.kioskBays, storeys: 1, storeyM: S.kioskStoreyM, plinthM: KIT.stepRiseM, style: 'plaster', wallM: KIT.wallM,
    wallMat: 'plaster', liningMat: 'interior', trimMat: 'trim', surface: 'concrete', floorSurface: 'linoleum',
    facades: { s: ['.W'], e: ['..'], n: ['..'], w: ['WD'] },
    roof: { kind: 'flat', axis: 'x', pitchRad: 0, riseM: 0, overhangM: 0.6, parapetM: 0, mat: 'roof' },
    decay: S.decay, doorOpenRad: S.kioskDoorOpenRad, doorMat: 'trim', glazedDoors: true, ceiling: true,
  };
  let out: ShellOut | null = null;
  const kp = KIT.stepRiseM;
  k.at(tr(kx, 0, 0), () => {
    out = shell(k, spec, rng);
    k.box('wood', [0.9, kp, -1.6], [1.5, kp + 1.0, 0.8]);
    k.colBox([0.9, kp, -1.6], [1.5, kp + 1.0, 0.8], 'wood');
    k.box('metal', [-1.4, kp, -2.2], [0.4, kp + 1.8, -1.8]);
    for (let s = 0; s < 4; s++) k.box('metal', [-1.4, kp + 0.3 + s * 0.45, -1.8], [0.4, kp + 0.33 + s * 0.45, -1.5]);
    k.colBox([-1.4, kp, -2.2], [0.4, kp + 1.8, -1.5], 'metal');
    k.anchor('counterAnchor', [1.2, kp + 1.0, -0.4], -Math.PI / 2);
    k.anchor('kioskDoorAnchor', [-GRID_M - 0.8, 0, GRID_M / 2], -Math.PI / 2);
  });
  const o = out as unknown as ShellOut;
  /* The price sign by the road: a pole and an empty frame. */
  k.at(tr(-14, 0, 8), () => {
    k.cyl('rust', [0, -0.5, 0], [0, 6, 0], 0.1, 0.08, 8);
    k.beam('rust', [-0.8, 4.8, 0], [0.8, 4.8, 0], 0.07);
    k.beam('rust', [-0.8, 6.0, 0], [0.8, 6.0, 0], 0.07);
    k.beam('rust', [-0.8, 4.8, 0], [-0.8, 6.0, 0], 0.07);
    k.beam('rust', [0.8, 4.8, 0], [0.8, 6.0, 0], 0.07);
    k.box('trim', [-0.78, 5.45, -0.03], [0.78, 5.95, 0.03]);
    k.col([0, 2.75, 0], [0.1, 3.25, 0.1], 'metal');
  });
  const iw = o.W / 2 - KIT.wallM;
  return finish('gasStation', k, pos, P.rotY, o.hung, {
    openings: o.openings, grammar: [o.grammar],
    footprints: [{ x: pos[0], z: pos[2], hx: 24, hz: 18, rotY: P.rotY }],
    rooms: [{ name: 'gasKiosk', box: worldBox(pos, P.rotY, [kx - iw, kp, -iw], [kx + iw, o.top, iw], 'linoleum', 'room:gasKiosk') }],
  });
}

/* ---------- Thomas Cole's lake house (shell; interior in P3, SQ-01) ---------- */

function lakeHouse(f: RidgeGround): BuildingData {
  const S = BS.lakeHouse, P = L.lakeHouse;
  const pos: Vec3 = [P.x, padY(f, 'lakeHouse', P.x, P.z), P.z];
  const rng = stream('buildings:lakeHouse');
  const k = kitFor('lakeHouse');
  const spec: ShellSpec = {
    name: 'lakeHouse', bays: S.bays, storeys: 1, storeyM: S.storeyM, plinthM: S.plinthM, style: 'clapboard', wallM: KIT.wallM,
    wallMat: 'board', liningMat: 'wood', trimMat: 'trim', surface: 'wood', floorSurface: 'wood',
    /* The porch side (n, local -z) looks over the lake. */
    facades: { s: ['W..W'], e: ['W.W'], n: ['WD.W'], w: ['.W.'] },
    roof: { kind: 'gable', axis: 'x', pitchRad: S.roofPitchRad, riseM: 0, overhangM: S.overhangM, parapetM: 0, mat: 'roof' },
    decay: S.decay, doorOpenRad: S.doorOpenRad, doorMat: 'wood', glazedDoors: false, ceiling: false,
  };
  const out = shell(k, spec, rng);
  const W = out.W, D = out.D, p = S.plinthM, top = out.top, pd = S.porchDepthM;
  /* Porch: deck, posts, railing (balusters missing here and there), a shed roof. */
  const zEdge = -D / 2 - pd;
  k.box('wood', [-W / 2, -KIT.foundationM, zEdge], [W / 2, p, -D / 2]);
  k.colBox([-W / 2, -KIT.foundationM, zEdge], [W / 2, p, -D / 2], 'wood');
  const doorX = W / 2 - 1.5 * GRID_M;
  k.at(mul(tr(doorX, 0, zEdge), ry(Math.PI)), () => stair(k, -0.8, 0.8, p, 'wood', 'wood'));
  const postY = p + 2.5, posts = [-W / 2 + 0.08, -W / 2 / 2, doorX - 0.9, doorX + 0.9, W / 2 - 0.08];
  for (const x of posts) {
    k.beam('wood', [x, p, zEdge + 0.08], [x, postY, zEdge + 0.08], 0.12);
    k.col([x, (p + postY) / 2, zEdge + 0.08], [0.06, (postY - p) / 2, 0.06], 'wood');
  }
  const rails: Array<[number, number]> = [[-W / 2 + 0.08, doorX - 0.9], [doorX + 0.9, W / 2 - 0.08]];
  for (const [xa, xb] of rails) {
    const broken = rng.next() < S.decay.railsMissing;
    if (broken) k.beam('wood', [xa, p + 0.95, zEdge + 0.08], [(xa + xb) / 2, p + 0.35, zEdge + 0.15], 0.06, 0.08); // fallen rail
    else k.beam('wood', [xa, p + 0.95, zEdge + 0.08], [xb, p + 0.95, zEdge + 0.08], 0.08, 0.06);
    k.beam('wood', [xa, p + 0.1, zEdge + 0.08], [xb, p + 0.1, zEdge + 0.08], 0.06, 0.06);
    for (let x = xa + 0.15; x < xb - 0.07; x += 0.15) {
      if (rng.next() < S.decay.railsMissing) continue;
      k.box('wood', [x - 0.02, p + 0.13, zEdge + 0.06], [x + 0.02, broken ? p + 0.7 : p + 0.92, zEdge + 0.1]);
    }
    k.colBox([xa, p, zEdge], [xb, p + 1.0, zEdge + 0.16], 'wood');
  }
  k.sheet('roof', 4, 1, (u, v) => [-W / 2 - 0.3 + u * (W + 0.6), top - 0.35 - v * (top - 0.35 - postY), -D / 2 - v * (pd + 0.35)], KIT.roofM * 0.8);
  /* Brick chimney at the east gable. */
  const ridge = top + (D / 2) * Math.tan(S.roofPitchRad);
  k.box('brick', [W / 2, -KIT.foundationM, -0.5], [W / 2 + 0.7, ridge + S.chimneyM, 0.5]);
  k.box('brick', [W / 2 - 0.05, ridge + S.chimneyM, -0.55], [W / 2 + 0.75, ridge + S.chimneyM + 0.12, 0.55]);
  k.colBox([W / 2, 0, -0.5], [W / 2 + 0.7, ridge + S.chimneyM, 0.5], 'concrete');
  k.anchor('doorAnchor', [doorX, p, -D / 2 - 0.8], Math.PI);
  k.anchor('porchAnchor', [-W / 4, p, -D / 2 - 1.2], 0);
  k.anchor('interiorAnchor', [0, p, 0], 0);
  const t = KIT.wallM;
  return finish('lakeHouse', k, pos, P.rotY, out.hung, {
    openings: out.openings, grammar: [out.grammar],
    footprints: [{ x: pos[0], z: pos[2], hx: 12, hz: 10, rotY: P.rotY }],
    rooms: [{ name: 'lakeHouse', box: worldBox(pos, P.rotY, [-W / 2 + t, p, -D / 2 + t], [W / 2 - t, top, D / 2 - t], 'wood', 'room:lakeHouse') }],
  });
}

/* ---------- The facility's south front (§13 beat 6) and the outbuildings ---------- */

function facility(f: RidgeGround): BuildingData {
  const S = BS.facility, P = L.facility;
  const pos: Vec3 = [P.x, padY(f, 'grounds', P.x, P.z), P.z];
  const rng = stream('buildings:facility');
  const k = kitFor('facility');
  const nx = S.bays[0], nz = S.bays[1];
  const half = (nx - 2) / 2;
  const ribbon = (n: number): string => 'K'.repeat(n);
  const spec: ShellSpec = {
    name: 'facility', bays: S.bays, storeys: S.storeys, storeyM: S.storeyM, plinthM: S.plinthM, style: 'concrete', wallM: KIT.concreteWallM,
    wallMat: 'concrete', liningMat: 'concrete', trimMat: 'metal', surface: 'concrete', floorSurface: 'concrete',
    facades: {
      s: [ribbon(half) + 'EE' + ribbon(half), ribbon(nx), ribbon(nx)],
      n: [ribbon(10) + 'd' + ribbon(nx - 22) + 'd' + ribbon(10), ribbon(nx), ribbon(nx)],
      e: [ribbon(nz), ribbon(nz), ribbon(nz)],
      w: [ribbon(nz), ribbon(nz), ribbon(nz)],
    },
    roof: { kind: 'flat', axis: 'x', pitchRad: 0, riseM: 0, overhangM: 0, parapetM: S.parapetM, mat: 'roof' },
    decay: S.decay, doorOpenRad: 0, doorMat: 'metal', glazedDoors: true, ceiling: false,
  };
  const out = shell(k, spec, rng);
  const W = out.W, D = out.D, p = S.plinthM, top = out.top;
  const pw = S.porticoBays[0] * GRID_M / 2, pdp = S.porticoBays[1] * GRID_M;
  /* 1980s concrete: fins every second bay and spandrel bands at each floor. */
  const [finW, finD] = S.finM;
  for (let b = 0; b <= nx; b += 2) {
    const x = -W / 2 + b * GRID_M;
    if (Math.abs(x) < pw + finW) continue;
    k.box('concrete', [x - finW / 2, -KIT.foundationM, D / 2], [x + finW / 2, top + S.parapetM, D / 2 + finD]);
    k.colBox([x - finW / 2, 0, D / 2], [x + finW / 2, top, D / 2 + finD], 'concrete');
  }
  for (let s = 1; s < S.storeys; s++) {
    const y = p + s * S.storeyM;
    k.box('concrete', [-W / 2 - 0.15, y - 0.25, D / 2], [W / 2 + 0.15, y + 0.25, D / 2 + 0.15]);
    k.box('concrete', [-W / 2 - 0.15, y - 0.25, -D / 2 - 0.15], [W / 2 + 0.15, y + 0.25, -D / 2]);
    k.box('concrete', [W / 2, y - 0.25, -D / 2], [W / 2 + 0.15, y + 0.25, D / 2]);
    k.box('concrete', [-W / 2 - 0.15, y - 0.25, -D / 2], [-W / 2, y + 0.25, D / 2]);
  }
  /* Roof plant: a stair house, air handlers with fans, vent stacks. */
  k.box('concrete', [-26.4, top, -12], [-19.2, top + 3, -8.4]);
  k.colBox([-26.4, top, -12], [-19.2, top + 3, -8.4], 'concrete');
  for (let i = 0; i < 3; i++) {
    const x = 6 + i * 9.6;
    k.box('metal', [x, top, -6], [x + 4.8, top + 2, -2.4]);
    for (const fx of [1.2, 3.6]) k.cyl('dark', [x + fx, top + 2, -4.2], [x + fx, top + 2.15, -4.2], 0.9, 0.9, 12);
  }
  for (const [x, z] of [[-36, 6], [-30, 6], [30, 10]] as const) k.cyl('metal', [x, top, z], [x, top + 2.6, z], 0.25, 0.25, 8);
  /* The portico over the main door: landing, steps, two columns, the canopy with ASHMOOR. */
  const cTop = p + S.storeyM;
  k.box('concrete', [-pw, -KIT.foundationM, D / 2], [pw, p, D / 2 + pdp - 1.2]);
  k.colBox([-pw, -KIT.foundationM, D / 2], [pw, p, D / 2 + pdp - 1.2], 'concrete');
  k.at(tr(0, 0, D / 2 + pdp - 1.2), () => stair(k, -pw, pw, p, 'concrete', 'concrete'));
  k.box('concrete', [-pw, cTop, D / 2], [pw, cTop + 0.6, D / 2 + pdp]);
  for (const sx of [-1, 1]) {
    k.cyl('concrete', [sx * (pw - 0.6), p, D / 2 + pdp - 0.6], [sx * (pw - 0.6), cTop, D / 2 + pdp - 0.6], 0.3, 0.3, 12);
    k.col([sx * (pw - 0.6), (p + cTop) / 2, D / 2 + pdp - 0.6], [0.3, (cTop - p) / 2, 0.3], 'concrete');
  }
  const capM = 0.38, sign = 'ASHMOOR';
  const tw = textStrokes(getFont('simplex'), sign, 0, 0, capM).reduce((m, s) => Math.max(m, ...s.map((q) => q[0])), 0);
  k.at(tr(-tw / 2, cTop + 0.11, D / 2 + pdp), () => k.letters('metal', sign, 'simplex', capM, 0.045, 0.04));
  /* The keycard reader beside the main door. */
  const rx0 = KIT.doubleDoor.widthM / 2 + 0.55;
  k.box('dark', [rx0 - 0.07, p + 1.1, D / 2], [rx0 + 0.07, p + 1.3, D / 2 + 0.05]);
  k.box('lamp', [rx0 - 0.02, p + 1.26, D / 2 + 0.05], [rx0 + 0.02, p + 1.28, D / 2 + 0.056]);
  k.box('metal', [rx0 - 0.05, p + 1.14, D / 2 + 0.05], [rx0 + 0.05, p + 1.15, D / 2 + 0.056]);
  k.anchor('readerAnchor', [rx0, p + 1.2, D / 2 + 0.06], 0);
  k.anchor('doorAnchor', [0, p, D / 2 + 1.2], 0);
  return finish('facility', k, pos, 0, out.hung, {
    openings: out.openings, grammar: [out.grammar],
    footprints: [{ x: pos[0], z: pos[2] + pdp / 2 + 0.3, hx: W / 2 + 0.6, hz: D / 2 + pdp / 2 + 0.9, rotY: 0 }],
  });
}

function shed(f: RidgeGround, i: number): BuildingData {
  const S = BS.sheds[i]!;
  const name = `shed${i + 1}`;
  const pos: Vec3 = [S.x, padY(f, 'grounds', S.x, S.z), S.z];
  const rng = stream(`buildings:${name}`);
  const k = kitFor('shed');
  const two = S.bays[0] === 2;
  const spec: ShellSpec = {
    name, bays: S.bays, storeys: 1, storeyM: BS.shedStoreyM, plinthM: KIT.stepRiseM, style: 'concrete', wallM: KIT.concreteWallM,
    wallMat: 'concrete', liningMat: 'concrete', trimMat: 'metal', surface: 'concrete', floorSurface: 'concrete',
    facades: two ? { s: ['d.'], e: ['..'], n: ['.H'], w: ['H.'] } : { s: ['.d.'], e: ['H.'], n: ['...'], w: ['.H'] },
    roof: { kind: 'flat', axis: 'x', pitchRad: 0, riseM: 0, overhangM: 0.3, parapetM: 0, mat: 'roof' },
    decay: BS.facility.decay, doorOpenRad: 0, doorMat: 'metal', glazedDoors: false, ceiling: false,
  };
  const out = shell(k, spec, rng);
  k.anchor('doorAnchor', [two ? -GRID_M / 2 : 0, 0, out.D / 2 + 0.8], 0);
  return finish(name, k, pos, S.rotY, out.hung, {
    openings: out.openings, grammar: [out.grammar],
    footprints: [{ x: pos[0], z: pos[2], hx: out.W / 2 + GRID_M / 2, hz: out.D / 2 + GRID_M / 2, rotY: S.rotY }],
  });
}

/* ---------- Relay towers (SQ-02; §6 set piece "climbing a relay tower at dusk") ---------- */

function relayTower(f: RidgeGround, i: number): BuildingData {
  const [x, z] = L.towers[i]!;
  const name = `tower${i + 1}`;
  const pos: Vec3 = [x, padY(f, name, x, z), z];
  /* The entry face (local +z) looks toward the gate. */
  const rotY = Math.atan2(L.gate[0] - x, L.gate[1] - z);
  const rng = stream(`buildings:${name}`);
  const k = kitFor('tower');
  const n = RT.panels, ph = GRID_M, H = n * ph;
  const hw = (y: number): number => RT.baseHalfM + (RT.topHalfM - RT.baseHalfM) * Math.min(1, y / H);
  const corner = (cx: number, cz: number, y: number): Vec3 => [cx * hw(y), y, cz * hw(y)];
  /* Faces as corner pairs, counter-clockwise from the entry face (+z). */
  const faces: Array<[[number, number], [number, number], string]> = [
    [[-1, 1], [1, 1], 'entry'], [[1, 1], [1, -1], 'e'], [[1, -1], [-1, -1], 'back'], [[-1, -1], [-1, 1], 'w'],
  ];
  for (let p = 0; p < n; p++) {
    const y0 = p * ph, y1 = (p + 1) * ph;
    for (const [cx, cz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) k.beam('metal', corner(cx, cz, y0), corner(cx, cz, y1), RT.legM, RT.legM);
    for (const [a, b, face] of faces) {
      k.beam('metal', corner(a[0], a[1], y1), corner(b[0], b[1], y1), RT.braceM, RT.braceM);
      if (p === 0 && face === 'entry') continue; // the way in under the first girt
      if (rng.next() >= RT.missingBrace) k.beam('metal', corner(a[0], a[1], y0), corner(b[0], b[1], y1), RT.braceM, RT.braceM * 0.6);
      if (rng.next() >= RT.missingBrace) k.beam('metal', corner(b[0], b[1], y0), corner(a[0], a[1], y1), RT.braceM, RT.braceM * 0.6);
    }
  }
  /* Footings, and collision for the legs and the braced faces of the first panel. */
  for (const [cx, cz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    k.box('concrete', [cx * RT.baseHalfM - 0.35, -KIT.foundationM, cz * RT.baseHalfM - 0.35], [cx * RT.baseHalfM + 0.35, 0.3, cz * RT.baseHalfM + 0.35]);
    k.colBox([cx * RT.baseHalfM - 0.35, -KIT.foundationM, cz * RT.baseHalfM - 0.35], [cx * RT.baseHalfM + 0.35, 0.3, cz * RT.baseHalfM + 0.35], 'concrete');
    for (let p = 0; p < n; p++) {
      const y0 = p * ph, y1 = (p + 1) * ph, a = corner(cx, cz, y0), b = corner(cx, cz, y1);
      const spread = Math.abs(a[0] - b[0]) / 2 + RT.legM / 2;
      k.col([(a[0] + b[0]) / 2, (y0 + y1) / 2, (a[2] + b[2]) / 2], [spread, ph / 2, spread], 'metal');
    }
  }
  const hm = hw(ph / 2);
  k.col([hm, ph / 2, 0], [0.05, ph / 2, hm], 'metal');
  k.col([-hm, ph / 2, 0], [0.05, ph / 2, hm], 'metal');
  k.col([0, ph / 2, -hm], [hm, ph / 2, 0.05], 'metal');
  /* The ladder up the axis, near the entry face, through a hatch in the platform. */
  const lz = RT.ladderOffsetM, lw = RT.ladderHalfWidthM, rung = PLAYER_RIG.ladderRungM, lTop = H + RT.ladderTopM;
  for (const sx of [-1, 1]) k.beam('metal', [sx * lw, 0, lz], [sx * lw, lTop, lz], 0.05, 0.07);
  for (let y = rung; y < lTop - 0.05; y += rung) k.cyl('metal', [-lw, y, lz], [lw, y, lz], 0.014, 0.014, 5, false);
  /* The platform: grating round the hatch, toe boards, railing. */
  const ph2 = RT.platformHalfM, hz0 = lz - 0.05, hz1 = lz + RT.hatchM, hx = RT.hatchM / 2, gy0 = H - 0.1;
  const grates: Array<[Vec3, Vec3]> = [
    [[-ph2, gy0, -ph2], [-hx, H, ph2]], [[hx, gy0, -ph2], [ph2, H, ph2]],
    [[-hx, gy0, -ph2], [hx, H, hz0]], [[-hx, gy0, hz1], [hx, H, ph2]],
  ];
  for (const [a, b] of grates) { k.box('metal', a, b); k.colBox(a, b, 'metal'); }
  for (const [a, b] of [[[-ph2, ph2], [ph2, ph2]], [[ph2, ph2], [ph2, -ph2]], [[ph2, -ph2], [-ph2, -ph2]], [[-ph2, -ph2], [-ph2, ph2]]] as const) {
    const A: Vec3 = [a[0], H, a[1]], B: Vec3 = [b[0], H, b[1]];
    k.beam('metal', add(A, [0, RT.railM, 0]), add(B, [0, RT.railM, 0]), 0.05);
    k.beam('metal', add(A, [0, RT.railM / 2, 0]), add(B, [0, RT.railM / 2, 0]), 0.04);
    k.beam('metal', add(A, [0, 0.08, 0]), add(B, [0, 0.08, 0]), 0.015, 0.15);
    k.beam('metal', A, add(A, [0, RT.railM, 0]), 0.05);
    const c = lerp3(A, B, 0.5);
    k.beam('metal', c, add(c, [0, RT.railM, 0]), 0.04);
    const dx = Math.abs(B[0] - A[0]) / 2, dz = Math.abs(B[2] - A[2]) / 2;
    k.col([c[0], H + RT.railM / 2, c[2]], [Math.max(dx, 0.03), RT.railM / 2, Math.max(dz, 0.03)], 'metal');
  }
  /* Mast, dish, a small yagi and the dead beacon. */
  const mz = -0.6, mTop = H + RT.mastM;
  k.cyl('metal', [0, H, mz], [0, mTop, mz], 0.08, 0.06, 8);
  k.at(mul(tr(0, H + RT.mastM * 0.5, mz - 0.1), rx(-Math.PI / 2 + 0.15)), () => {
    k.cyl('metal', [0, 0, 0], [0, 0.25, 0], 0.08, RT.dishRadiusM, 14, false);
    k.beam('metal', [0, 0.25, 0], [0, 0.7, 0], 0.025);
  });
  const yb = H + RT.mastM * 0.8;
  k.beam('metal', [-0.9, yb, mz], [0.9, yb, mz], 0.03);
  for (let e = 0; e < 5; e++) k.beam('metal', [-0.8 + e * 0.4, yb, mz - 0.3 + e * 0.02], [-0.8 + e * 0.4, yb, mz + 0.3 - e * 0.02], 0.015);
  k.cyl('dark', [0, mTop, mz], [0, mTop + 0.22, mz], 0.08, 0.06, 8);
  k.anchor('beaconAnchor', [0, mTop + 0.11, mz]);
  /* The junction box at the base (the repair point) on its post, with conduit to the nearest leg. */
  const [jx, jz] = RT.junctionOffset, [jw, jh, jd] = RT.junctionSize, jy = RT.junctionMountM;
  k.box('concrete', [jx - 0.3, -KIT.foundationM, jz - 0.3], [jx + 0.3, 0.1, jz + 0.3]);
  k.beam('metal', [jx, 0.1, jz - jd / 2 - 0.04], [jx, jy + jh, jz - jd / 2 - 0.04], 0.08);
  k.box('rust', [jx - jw / 2, jy, jz - jd / 2], [jx + jw / 2, jy + jh, jz + jd / 2]);
  k.box('rust', [jx - jw / 2 + 0.03, jy + 0.03, jz + jd / 2], [jx + jw / 2 - 0.03, jy + jh - 0.03, jz + jd / 2 + 0.02]); // door
  k.box('metal', [jx + jw / 2 - 0.1, jy + jh / 2 - 0.05, jz + jd / 2 + 0.02], [jx + jw / 2 - 0.06, jy + jh / 2 + 0.05, jz + jd / 2 + 0.05]);
  k.box('rust', [jx - jw / 2 - 0.03, jy + jh, jz - jd / 2 - 0.03], [jx + jw / 2 + 0.03, jy + jh + 0.04, jz + jd / 2 + 0.06]);
  k.beam('dark', [jx, jy + jh, jz], [jx, jy + jh + 0.4, jz], 0.05);
  k.beam('dark', [jx, jy + jh + 0.4, jz], [RT.baseHalfM, 1.6, RT.baseHalfM], 0.05);
  k.colBox([jx - jw / 2, 0, jz - jd / 2 - 0.08], [jx + jw / 2, jy + jh + 0.04, jz + jd / 2 + 0.05], 'metal');
  k.anchor('junctionAnchor', [jx, jy + jh / 2, jz + jd / 2 + 0.02], 0);
  k.anchor('repairAnchor', [jx, 0, jz + jd / 2 + 0.55], 0);
  k.anchor('ladderFootAnchor', [0, 0, lz + 0.45], 0);
  const place = (q: Vec3): Vec3 => placePoint(pos, rotY, q);
  const platform = place([-ph2 + 0.5, H, -ph2 + 0.5]);
  const ladder: LadderSpec = {
    bottom: place([0, 0, lz]), top: place([0, lTop, lz]), normal: placeDir(rotY, [0, 0, 1]),
    halfWidthM: lw, rungM: rung, exit: place([0, H, lz - 0.6]),
    volume: worldBox(pos, rotY, [-lw - 0.12, 0, lz], [lw + 0.12, lTop, lz + 0.5], 'metal', `ladder:${name}`),
  };
  return finish(name, k, pos, rotY, [], {
    ladders: [ladder],
    anchors: { platformAnchor: { pos: platform, rotY: facingTo(platform, [L.facility.x, L.facility.z]) } },
    footprints: [{ x, z, hx: 9, hz: 9, rotY: 0 }],
  });
}

/* ---------- The perimeter fence and the open gate (§6 "rusted fence runs"; §13 beat 2) ---------- */

export interface FenceGap { center: Vec3; along: Vec3 }

function fence(f: RidgeGround): { data: BuildingData; gaps: FenceGap[] } {
  const F = L.fence;
  const rng = stream('buildings:fence');
  const k = kitFor('fence');
  const gh = FK.heightM;
  const gate = F.gateWidthM / 2;
  /* Runs, each with its outward direction (away from the grounds). */
  const runs: Array<{ a: [number, number]; b: [number, number]; out: [number, number] }> = [
    { a: [F.gateX - gate, F.maxZ], b: [F.minX, F.maxZ], out: [0, 1] },
    { a: [F.minX, F.maxZ], b: [F.minX, F.minZ], out: [-1, 0] },
    { a: [F.minX, F.minZ], b: [F.maxX, F.minZ], out: [0, -1] },
    { a: [F.maxX, F.minZ], b: [F.maxX, F.maxZ], out: [1, 0] },
    { a: [F.maxX, F.maxZ], b: [F.gateX + gate, F.maxZ], out: [0, 1] },
  ];
  const gaps: FenceGap[] = [];
  for (const run of runs) {
    const dx = run.b[0] - run.a[0], dz = run.b[1] - run.a[1];
    const total = Math.hypot(dx, dz), ux = dx / total, uz = dz / total;
    const nBays = Math.ceil(total / F.postSpacingM - 1e-6);
    const posts: Vec3[] = [], tops: Vec3[] = [];
    for (let i = 0; i <= nBays; i++) {
      const s = Math.min(total, i * F.postSpacingM);
      const px = run.a[0] + ux * s, pz = run.a[1] + uz * s;
      const y = heightAt(f, px, pz);
      const lean = rng.next() < FK.leanChance ? rng.range(-FK.leanMaxRad, FK.leanMaxRad) : 0;
      /* Posts lean across the run (pushed in or out). */
      const top: Vec3 = [px + run.out[0] * Math.sin(lean) * gh, y + Math.cos(lean) * gh, pz + run.out[1] * Math.sin(lean) * gh];
      posts.push([px, y, pz]); tops.push(top);
      k.cyl('rust', [px, y - 0.3, pz], top, FK.postRadiusM, FK.postRadiusM, 6, false);
      /* Barbed-wire arm leaning outward. */
      k.beam('rust', top, add(top, [run.out[0] * FK.armM * 0.7, FK.armM * 0.7, run.out[1] * FK.armM * 0.7]), 0.025);
    }
    let colStart = -1;
    const flush = (end: number): void => {
      if (colStart < 0 || end <= colStart) { colStart = -1; return; }
      const A = posts[colStart]!, B = posts[end]!;
      let lo = Infinity, hi = -Infinity;
      for (let j = colStart; j <= end; j++) { lo = Math.min(lo, posts[j]![1]); hi = Math.max(hi, tops[j]![1]); }
      lo -= 0.3; hi += FK.armM;
      const lenAB = Math.hypot(B[0] - A[0], B[2] - A[2]);
      const yaw = Math.atan2(-(B[2] - A[2]), B[0] - A[0]);
      k.col([(A[0] + B[0]) / 2, (lo + hi) / 2, (A[2] + B[2]) / 2], [lenAB / 2, (hi - lo) / 2, FK.colliderThickM / 2], 'metal', yaw);
      colStart = -1;
    };
    for (let i = 0; i < nBays; i++) {
      const A = posts[i]!, B = posts[i + 1]!, TA = tops[i]!, TB = tops[i + 1]!;
      const r = rng.next();
      const broken = r < FK.brokenChance, sag = !broken && r < FK.brokenChance + FK.sagChance;
      /* Barbed strands between the arms. */
      for (let s = 1; s <= FK.strands; s++) {
        const o = (FK.armM * 0.7 * s) / FK.strands;
        k.beam('metal', add(TA, [run.out[0] * o, o, run.out[1] * o]), add(TB, [run.out[0] * o, o, run.out[1] * o]), 0.01);
      }
      const foot = 0.06;
      if (broken) {
        /* Torn open: a strip of mesh left on the first post, the rest peeled out onto the ground. */
        const cut = 0.3;
        const C = lerp3(A, B, cut), TC = lerp3(TA, TB, cut);
        k.face('chainlink', [add(A, [0, foot, 0]), add(C, [0, foot * 4, 0]), TC, TA]);
        const M = lerp3(A, B, 0.85);
        const lay: Vec3 = [M[0] + run.out[0] * 1.5, heightAt(f, M[0] + run.out[0] * 1.5, M[2] + run.out[1] * 1.5) + 0.05, M[2] + run.out[1] * 1.5];
        k.face('chainlink', [add(C, [0, foot * 4, 0]), add(B, [0, foot, 0]), lay]);
        k.cyl('metal', TA, lerp3(TA, TB, 0.45), FK.railRadiusM, FK.railRadiusM, 6, false);
        const mid = lerp3(A, B, 0.6);
        gaps.push({ center: [mid[0], mid[1], mid[2]], along: [ux, 0, uz] });
        flush(i);
        continue;
      }
      if (colStart < 0) colStart = i;
      if (i - colStart + 1 >= FK.colliderRunBays) flush(i + 1);
      if (sag) {
        const sagM = FK.sagM * rng.range(0.5, 1);
        const TM = add(lerp3(TA, TB, 0.5), [run.out[0] * 0.15, -sagM, run.out[1] * 0.15]);
        const BM = add(lerp3(A, B, 0.5), [run.out[0] * 0.35, foot * 3, run.out[1] * 0.35]);
        k.face('chainlink', [add(A, [0, foot, 0]), BM, TM, TA]);
        k.face('chainlink', [BM, add(B, [0, foot, 0]), TB, TM]);
        k.cyl('metal', TA, TM, FK.railRadiusM, FK.railRadiusM, 6, false);
        k.cyl('metal', TM, TB, FK.railRadiusM, FK.railRadiusM, 6, false);
      } else {
        k.face('chainlink', [add(A, [0, foot, 0]), add(B, [0, foot, 0]), TB, TA]);
        k.cyl('metal', TA, TB, FK.railRadiusM, FK.railRadiusM, 6, false);
      }
    }
    flush(nBays);
  }
  /* The gate: two posts and two leaves swung wide open, outward. */
  const gy = heightAt(f, F.gateX, F.maxZ);
  for (const sx of [-1, 1]) {
    const hx = F.gateX + sx * gate;
    const hy = heightAt(f, hx, F.maxZ);
    k.cyl('rust', [hx, hy - 0.3, F.maxZ], [hx, hy + gh + 0.3, F.maxZ], 0.06, 0.06, 8);
    k.sphere('rust', [hx, hy + gh + 0.32, F.maxZ], 0.07, 6, 4);
    k.col([hx, hy + gh / 2, F.maxZ], [0.06, gh / 2 + 0.3, 0.06], 'metal');
    const rot = sx < 0 ? -FK.gateOpenRad : Math.PI + FK.gateOpenRad;
    const lw = gate - 0.1, lh0 = 0.12, lh1 = gh;
    k.at(mul(tr(hx, gy, F.maxZ), ry(rot)), () => {
      k.cyl('rust', [0.05, lh0, 0], [0.05, lh1, 0], 0.03, 0.03, 6, false);
      k.cyl('rust', [lw, lh0, 0], [lw, lh1, 0], 0.03, 0.03, 6, false);
      k.cyl('rust', [0.05, lh0, 0], [lw, lh0, 0], 0.03, 0.03, 6, false);
      k.cyl('rust', [0.05, lh1, 0], [lw, lh1, 0], 0.03, 0.03, 6, false);
      k.cyl('rust', [0.05, lh0, 0], [lw, lh1, 0], 0.022, 0.022, 6, false);
      k.face('chainlink', [[0.05, lh0, 0], [lw, lh0, 0], [lw, lh1, 0], [0.05, lh1, 0]]);
      k.col([lw / 2, (lh0 + lh1) / 2, 0], [lw / 2, (lh1 - lh0) / 2, 0.05], 'metal');
    });
  }
  const anchors: Record<string, Anchor> = {};
  gaps.forEach((g, i) => { anchors[`fenceGap${i}`] = { pos: g.center, rotY: Math.atan2(g.along[2], -g.along[0]) }; });
  anchors['gateAnchor'] = { pos: [F.gateX, gy, F.maxZ], rotY: 0 };
  const cx = (F.minX + F.maxX) / 2, cz = (F.minZ + F.maxZ) / 2;
  const data = finish('fence', k, [0, 0, 0], 0, [], {
    anchors, footprints: [{ x: cx, z: cz, hx: (F.maxX - F.minX) / 2 + 3, hz: (F.maxZ - F.minZ) / 2 + 3, rotY: 0 }],
  });
  return { data, gaps };
}

/* ---------- Lamp posts in the grounds, one of them lit the wrong colour (§6 set piece) ---------- */

function lampPosts(f: RidgeGround): { data: BuildingData; wrong: Vec3 } {
  const k = kitFor('lamps');
  const lights: LightSpec[] = [];
  let wrong: Vec3 = [0, 0, 0];
  for (let p = 0; p < LPK.pairs; p++) for (const side of [-1, 1] as const) {
    const x = L.gate[0] + side * LPK.roadOffsetM, z = LPK.firstZ - p * LPK.spacingM;
    const y = padY(f, 'grounds', x, z);
    const isWrong = side === LPK.wrong.side && p === LPK.wrong.pair;
    const H = LPK.heightM;
    k.box('concrete', [x - 0.25, y - 0.3, z - 0.25], [x + 0.25, y + 0.25, z + 0.25]);
    k.cyl('metal', [x, y + 0.25, z], [x, y + H, z], 0.09, 0.06, 8);
    const ax = x - side * LPK.armM;
    k.beam('metal', [x, y + H - 0.2, z], [ax, y + H, z], 0.06);
    k.box('rust', [ax - 0.3, y + H - 0.12, z - 0.14], [ax + 0.2, y + H + 0.05, z + 0.14]);
    const lens: Vec3 = [ax - 0.05, y + H - 0.15, z];
    k.box(isWrong ? 'lampWrong' : 'dark', [ax - 0.25, y + H - 0.17, z - 0.1], [ax + 0.15, y + H - 0.12, z + 0.1]);
    k.col([x, y + H / 2, z], [0.25, H / 2, 0.25], 'metal');
    lights.push({ name: `lamp${p}${side < 0 ? 'W' : 'E'}`, pos: lens, colour: isWrong ? KIT_COLOURS.lampWrong : KIT_COLOURS.lamp, intensity: LPK.wrongIntensity, rangeM: LPK.wrongRangeM, on: isWrong });
    if (isWrong) wrong = lens;
  }
  const z0 = LPK.firstZ, z1 = LPK.firstZ - (LPK.pairs - 1) * LPK.spacingM;
  const data = finish('lamps', k, [0, 0, 0], 0, [], {
    lights, anchors: { wrongLamp: { pos: wrong, rotY: 0 } },
    footprints: [{ x: L.gate[0], z: (z0 + z1) / 2, hx: LPK.roadOffsetM + LPK.armM + 1, hz: (z0 - z1) / 2 + 1, rotY: 0 }],
  });
  return { data, wrong };
}

/* ---------- The whole Ridge kit ---------- */

export interface RidgeBuildings {
  /** guardHut, diner, gasStation, lakeHouse, facility, shed1, shed2, tower1..tower4, fence, lamps. */
  buildings: BuildingData[];
  byName: Record<string, BuildingData>;
  /** The wrong-coloured lamp's lens (seen from the towers). */
  wrongLamp: Vec3;
  /** Torn fence bays (no collision): where a Walker crosses the fence line. */
  fenceGaps: FenceGap[];
  /** Every collision box of every building, world space. */
  colliders: CollisionBox[];
  stats: { triangles: number; drawCalls: number; colliders: number; genMs: number };
}

/** Generates every Ridge building from the terrain (pads give the floor heights). Pure: runs in a
    worker and gives the same result everywhere. */
export function generateRidgeBuildings(f: RidgeGround): RidgeBuildings {
  const t0 = performance.now();
  const fz = fence(f), lp = lampPosts(f);
  const buildings: BuildingData[] = [
    guardHut(f), diner(f), gasStation(f), lakeHouse(f), facility(f), shed(f, 0), shed(f, 1),
    ...L.towers.map((_, i) => relayTower(f, i)), fz.data, lp.data,
  ];
  const byName: Record<string, BuildingData> = {};
  for (const b of buildings) byName[b.name] = b;
  const colliders = buildings.flatMap((b) => b.colliders);
  return {
    buildings, byName, wrongLamp: lp.wrong, fenceGaps: fz.gaps, colliders,
    stats: {
      triangles: buildings.reduce((s, b) => s + b.stats.triangles, 0),
      drawCalls: buildings.reduce((s, b) => s + b.stats.drawCalls, 0),
      colliders: colliders.length, genMs: performance.now() - t0,
    },
  };
}

/* ---------- three.js ---------- */

const materials = new Map<MaterialKey, MeshStandardNodeMaterial>();

/** The shared material for a kit key (one per key across every building and prop). */
export function kitMaterial(key: MaterialKey): MeshStandardNodeMaterial {
  const hit = materials.get(key);
  if (hit) return hit;
  const m = new MeshStandardNodeMaterial({ color: KIT_COLOURS[key], roughness: key === 'chrome' || key === 'glass' ? 0.35 : 0.9, metalness: key === 'chrome' ? 0.6 : key === 'metal' || key === 'rust' ? 0.25 : 0 });
  if (key === 'lamp' || key === 'lampWrong' || key === 'flame' || key === 'bulbRed' || key === 'tube') { m.emissive.set(KIT_COLOURS[key]); m.emissiveIntensity = 2.5; }
  if (key === 'water') { m.roughness = 0.08; m.metalness = 0.1; }
  if (key === 'chainlink') {
    /* Chain-link diamonds drawn by the fragment stage and cut out (alpha test), in world space
       along the run. When a diamond gets smaller than a few pixels the pattern steps to a coarser
       one (powers of two), and wires never get thinner than FENCE_KIT.wireMinPx, so the mesh
       never shimmers. */
    const along = positionWorld.x.add(positionWorld.z), up = positionWorld.y;
    const a = along.add(up).div(FK.wireCellM), b = along.sub(up).div(FK.wireCellM);
    const fw = max(fwidth(a), fwidth(b)).max(1e-5);
    const lod = exp2(max(floor(log2(fw.mul(1 / FK.wireFrac / 4))).add(1), 0));
    const da = abs(fract(a.div(lod)).sub(0.5)), db = abs(fract(b.div(lod)).sub(0.5));
    const half = max(float(FK.wireFrac / 2), fw.div(lod).mul(FK.wireMinPx / 2));
    m.opacityNode = step(float(0.5).sub(half), max(da, db));
    m.alphaTest = 0.5;
    m.side = DoubleSide;
  }
  materials.set(key, m);
  return m;
}

/** Sets the wrong lamp's colour (the tally may move it, §1 pillar 2). */
export function setWrongLampColour(hex: string): void {
  const m = kitMaterial('lampWrong');
  m.color.set(hex);
  m.emissive.set(hex);
}

export function geoToMesh(g: GeoGroup): Mesh {
  const geo = new BufferGeometry();
  geo.setAttribute('position', new BufferAttribute(g.positions, 3));
  geo.setAttribute('normal', new BufferAttribute(g.normals, 3));
  geo.setIndex(new BufferAttribute(g.indices, 1));
  geo.computeBoundingSphere();
  geo.computeBoundingBox();
  const mesh = new Mesh(geo, kitMaterial(g.material));
  mesh.name = g.material;
  mesh.castShadow = g.material !== 'chainlink' && g.material !== 'glass';
  mesh.receiveShadow = true;
  return mesh;
}

/** One mesh per material group, under a group. */
export function kitToThree(groups: readonly GeoGroup[], name: string): Group {
  const root = new Group();
  root.name = name;
  for (const g of groups) root.add(geoToMesh(g));
  return root;
}

/** A movable part as a group at its pivot (doors, dials, wheels). */
export function partToThree(p: Part): Group {
  const g = kitToThree(p.groups, p.name);
  g.position.set(p.position[0], p.position[1], p.position[2]);
  g.rotation.y = p.rotY;
  g.userData.axis = p.axis;
  return g;
}

/** A building as a placed group: the merged shell plus its parts (named 'door:<id>'). */
export function buildingToThree(b: BuildingData): Group {
  const root = kitToThree(b.groups, b.name);
  root.position.set(b.position[0], b.position[1], b.position[2]);
  root.rotation.y = b.rotY;
  for (const p of b.parts) root.add(partToThree(p));
  root.userData.noInkHull = true; // big static geometry is inked by Sobel edges (§5)
  root.traverse((o) => { o.userData.noInkHull = true; });
  return root;
}

export function ridgeBuildingsToThree(r: RidgeBuildings): Group {
  const root = new Group();
  root.name = 'ridgeBuildings';
  for (const b of r.buildings) root.add(buildingToThree(b));
  return root;
}

/** Turns a door part (found by name under a building group) to an angle; returns the door's new
    collision box for the physics world. */
export function setDoorAngle(building: Group, d: DoorSpec, angleRad: number): CollisionBox {
  const part = building.getObjectByName(d.part);
  if (part) part.rotation.y = d.closedRotY - (building.rotation.y) + d.sense * angleRad;
  return doorCollider(d, angleRad);
}
