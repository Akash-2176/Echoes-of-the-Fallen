/* Interiors (§12 "Room templates plus prop scatter rules per room type"): the facility's Labs
   (Level 2) and Wards (Level 3) as one connected floor. Each room is a template (walls with door
   gaps, floor, ceiling, light) plus the props its type scatters; the Wards maze is a seeded
   spanning tree over a ring of cells round the heart (§2 "authored maze, one connected map").

   Pure data built with the building kit (worker-safe); interiorToThree() makes the three.js
   group. Everything comes out in world space: the kit starts at FACILITY.originM. */

import { Group } from 'three';
import {
  FACILITY as F, FACILITY_CLOCK, FACILITY_DOORS, FACILITY_ROOMS, INTERIOR_DRESSING as ID, INTERIOR_KIT as K, LABS_BEATS as LB,
  WARDS_BEATS as WB, WARDS_MAZE as MZ, WARD_PLATES, type RoomDef, type RoomRect,
} from '../core/tuning';
import { stream, type Pcg32 } from '../core/rng';
import { traceMaterial } from '../render/ink/gbuffer';
import { TRACE_LAYER } from '../render/viewfinder';
import {
  Kit, geoToMesh, kitToThree, partToThree, rx, ry, rz, tr, trianglesOf,
  type Anchor, type CollisionBox, type GeoGroup, type KitSurface, type MaterialKey, type Part, type Vec3,
} from './buildings';

export const VERSION = 3;

export type DoorLock = 'power' | 'choice2' | 'pass' | 'choice3' | 'exit';
export type LightKind = RoomDef['light'];

export interface InteriorLamp { room: string; pos: Vec3; colour: string; intensity: number; rangeM: number; needsPower: boolean; kind: LightKind }
export interface InteriorDoor {
  id: string; a: string; b: string; lock: DoorLock | null;
  /** World centre of the opening at the floor. */
  center: Vec3;
  /** The wall the door sits in runs along this axis. */
  along: 'x' | 'z';
  part: string;
  /** Collider of the closed leaf. */
  leaf: CollisionBox;
}
export interface InteriorRoom { name: string; zone: 'labs' | 'wards'; lit: boolean; light: LightKind; rect: RoomRect; box: CollisionBox }
export interface InteriorData {
  groups: GeoGroup[];
  parts: Part[];
  colliders: CollisionBox[];
  doors: InteriorDoor[];
  anchors: Record<string, Anchor>;
  lamps: InteriorLamp[];
  rooms: InteriorRoom[];
  /** Writing only the viewfinder shows (§4, §13 Level 2 beat 3, §2 SQ-06 names). */
  traces: Array<{ name: string; groups: GeoGroup[] }>;
  maze: { links: Array<[number, number]>; heartFrom: number; heartRect: RoomRect };
  /** §6 "Each zone holds at least 6 scenes told by objects alone". */
  scenes: Record<'labs' | 'wards', string[]>;
  stats: { triangles: number; drawCalls: number; colliders: number };
}

const O = F.originM;
const H = F.ceilingM;
const T = F.wallM;
const DW = F.doorWidthM, DH = F.doorHeightM;
const OPEN_RAD = 1.45;
/** Local (facility frame) to world. */
const W = (x: number, y: number, z: number): Vec3 => [O[0] + x, O[1] + y, O[2] + z];

const FLOOR_MAT: Record<RoomDef['floor'], MaterialKey> = { tile: 'tile', linoleum: 'lino', concrete: 'concrete' };
const FLOOR_SURFACE: Record<RoomDef['floor'], KitSurface> = { tile: 'linoleum', linoleum: 'linoleum', concrete: 'concrete' };
const LIGHT: Record<Exclude<LightKind, 'none'>, { colour: string; intensity: number; rangeM: number; needsPower: boolean }> = {
  dead: { colour: '#C23B2E', intensity: 0.6, rangeM: 6, needsPower: false },
  red: { colour: '#C23B2E', intensity: 6, rangeM: 8, needsPower: false },
  tube: { colour: '#D9B25E', intensity: 5, rangeM: 9, needsPower: true },
  candle: { colour: '#F2C57C', intensity: 2.2, rangeM: 6, needsPower: false },
  green: { colour: '#7FA37A', intensity: 4, rangeM: 9, needsPower: false },
  lamp: { colour: '#F2C57C', intensity: 4.5, rangeM: 7, needsPower: false },
};

interface Ctx {
  k: Kit;
  rng: Pcg32;
  parts: Part[];
  lamps: InteriorLamp[];
  traces: Array<{ name: string; groups: GeoGroup[] }>;
}

/* ---------- Walls ---------- */

/** A wall along `axis` on the line `line`, from `from` to `to`, thickness toward `inward`
    (+1: toward larger coordinates), with door gaps centred at `gaps`. */
function wallRun(c: Ctx, axis: 'x' | 'z', line: number, from: number, to: number, inward: 1 | -1, gaps: readonly number[], mat: MaterialKey, gapW = DW): void {
  const { k } = c;
  const t0 = inward > 0 ? line : line - T, t1 = inward > 0 ? line + T : line;
  const cuts = [...gaps].filter((g) => g > from && g < to).sort((a, b) => a - b);
  let a = from;
  const seg = (u0: number, u1: number, y0: number, y1: number, collide: boolean): void => {
    if (u1 - u0 < 1e-3) return;
    const min: Vec3 = axis === 'x' ? [u0, y0, t0] : [t0, y0, u0];
    const max: Vec3 = axis === 'x' ? [u1, y1, t1] : [t1, y1, u1];
    k.box(mat, min, max);
    if (collide) k.colBox(min, max, 'concrete');
  };
  for (const g of cuts) {
    seg(a, g - gapW / 2, 0, H, true);
    seg(g - gapW / 2, g + gapW / 2, DH, H, false);
    a = g + gapW / 2;
  }
  seg(a, to, 0, H, true);
}

/** A free-standing centred wall (the maze). */
function midWall(c: Ctx, axis: 'x' | 'z', line: number, from: number, to: number, gaps: readonly number[]): void {
  wallRun(c, axis, line + T / 2, from, to, -1, gaps, 'plaster');
}

/* ---------- Props ---------- */

function bed(c: Ctx, x: number, z: number, rotY: number): void {
  const { k } = c;
  const B = K.bed;
  k.at(tr(x, 0, z), () => k.at(ry(rotY), () => {
    /* Local: head at z = 0 against the wall, foot toward +z. */
    for (const sx of [-1, 1]) {
      k.cyl('iron', [sx * B.widthM / 2, 0, 0.03], [sx * B.widthM / 2, B.headM, 0.03], B.railM, B.railM, 6, false);
      k.cyl('iron', [sx * B.widthM / 2, 0, B.lengthM], [sx * B.widthM / 2, B.heightM + 0.25, B.lengthM], B.railM, B.railM, 6, false);
      k.beam('iron', [sx * B.widthM / 2, B.heightM - 0.1, 0], [sx * B.widthM / 2, B.heightM - 0.1, B.lengthM], 0.04, 0.04);
    }
    k.beam('iron', [-B.widthM / 2, B.headM, 0.03], [B.widthM / 2, B.headM, 0.03], 0.035, 0.035);
    k.beam('iron', [-B.widthM / 2, B.heightM + 0.25, B.lengthM], [B.widthM / 2, B.heightM + 0.25, B.lengthM], 0.035, 0.035);
    k.box('linen', [-B.widthM / 2 + 0.03, B.heightM - 0.08, 0.05], [B.widthM / 2 - 0.03, B.heightM + 0.06, B.lengthM - 0.03]);
    k.boxC('linen', [0, B.heightM + 0.1, 0.3], [0.55, 0.1, 0.32]);
    k.col([0, B.heightM / 2 + 0.05, B.lengthM / 2], [B.widthM / 2, B.heightM / 2 + 0.05, B.lengthM / 2], 'metal');
  }));
}

function desk(c: Ctx, x: number, z: number, rotY: number, mat: MaterialKey = 'wood'): void {
  const { k } = c;
  const D = K.desk;
  k.at(tr(x, 0, z), () => k.at(ry(rotY), () => {
    k.boxC(mat, [0, D.h - 0.02, 0], [D.w, 0.04, D.d]);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.boxC('metal', [sx * (D.w / 2 - 0.05), (D.h - 0.04) / 2, sz * (D.d / 2 - 0.05)], [0.04, D.h - 0.04, 0.04]);
    k.boxC(mat, [D.w / 2 - 0.25, 0.4, 0], [0.42, 0.6, D.d - 0.06]);
    k.col([0, D.h / 2, 0], [D.w / 2, D.h / 2, D.d / 2], 'wood');
  }));
}

function cabinet(c: Ctx, x: number, z: number, rotY: number, h = 1.3): void {
  const { k } = c;
  k.at(tr(x, 0, z), () => k.at(ry(rotY), () => {
    k.boxC('metal', [0, h / 2, 0], [0.5, h, 0.6]);
    for (let i = 0; i < 4; i++) k.boxC('dark', [0, 0.2 + i * (h - 0.25) / 4, -0.305], [0.2, 0.025, 0.01]);
    k.col([0, h / 2, 0], [0.25, h / 2, 0.3], 'metal');
  }));
}

function shelf(c: Ctx, x: number, z: number, rotY: number): void {
  const { k, rng } = c;
  k.at(tr(x, 0, z), () => k.at(ry(rotY), () => {
    for (const sx of [-0.6, 0.6]) k.boxC('metal', [sx, 1, 0], [0.04, 2, 0.4]);
    for (let i = 0; i < 5; i++) {
      const y = 0.1 + i * 0.45;
      k.boxC('metal', [0, y, 0], [1.24, 0.03, 0.4]);
      let x0 = -0.56;
      while (x0 < 0.5) {
        const w = rng.range(0.06, 0.16);
        if (rng.next() > 0.2) k.boxC(rng.next() > 0.5 ? 'paper' : 'board', [x0 + w / 2, y + 0.16, 0], [w * 0.9, 0.3, 0.3]);
        x0 += w;
      }
    }
    k.col([0, 1, 0], [0.62, 1, 0.2], 'metal');
  }));
}

function chairProp(c: Ctx, x: number, z: number, rotY: number): void {
  const { k } = c;
  k.at(tr(x, 0, z), () => k.at(ry(rotY), () => {
    k.boxC('wood', [0, 0.45, 0], [0.44, 0.04, 0.42]);
    k.boxC('wood', [0, 0.72, 0.2], [0.44, 0.5, 0.03]);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.cyl('metal', [sx * 0.19, 0, sz * 0.18], [sx * 0.19, 0.44, sz * 0.18], 0.015, 0.015, 6, false);
  }));
}

/** A wall clock stopped at the shutdown (§6 "every clock reads 3:12"). Faces +z in its frame. */
function clock(c: Ctx, x: number, y: number, z: number, rotY: number): void {
  const { k } = c;
  const [hh, mm] = FACILITY_CLOCK.split(':').map(Number) as [number, number];
  const R = K.clockRadiusM;
  k.at(tr(x, y, z), () => k.at(ry(rotY), () => {
    k.at(rx(Math.PI / 2), () => k.cyl('trim', [0, 0, 0], [0, 0.04, 0], R, R, 14, true));
    k.at(rx(Math.PI / 2), () => k.cyl('dark', [0, 0.041, 0], [0, 0.045, 0], R * 0.08, R * 0.08, 6, false));
    const hand = (turns: number, len: number, w: number): void => {
      const a = turns * Math.PI * 2;
      k.beam('dark', [0, 0, 0.047], [Math.sin(a) * len, Math.cos(a) * len, 0.047], w, 0.006, [0, 0, 1]);
    };
    hand((hh % 12 + mm / 60) / 12, R * 0.55, 0.014);
    hand(mm / 60, R * 0.85, 0.009);
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      k.beam('dark', [Math.sin(a) * R * 0.82, Math.cos(a) * R * 0.82, 0.042], [Math.sin(a) * R * 0.94, Math.cos(a) * R * 0.94, 0.042], 0.008, 0.004, [0, 0, 1]);
    }
  }));
}

function tubeLights(c: Ctx, room: string, r: RoomRect, alongX: boolean, every: number): void {
  const { k } = c;
  const [x0, z0, x1, z1] = r;
  const n = Math.max(1, Math.floor(((alongX ? x1 - x0 : z1 - z0)) / every));
  for (let i = 0; i < n; i++) {
    const u = (i + 0.5) / n;
    const x = alongX ? x0 + (x1 - x0) * u : (x0 + x1) / 2;
    const z = alongX ? (z0 + z1) / 2 : z0 + (z1 - z0) * u;
    k.boxC('tube', [x, H - 0.06, z], alongX ? [1.2, 0.05, 0.12] : [0.12, 0.05, 1.2]);
    lamp(c, room, [x, H - 0.25, z], 'tube');
  }
}

function lamp(c: Ctx, room: string, p: Vec3, kind: Exclude<LightKind, 'none'>): void {
  const L = LIGHT[kind];
  c.lamps.push({ room, pos: c.k.point(p), colour: L.colour, intensity: L.intensity, rangeM: L.rangeM, needsPower: L.needsPower, kind });
}

function pipes(c: Ctx, r: RoomRect, alongX: boolean): void {
  const { k } = c;
  const [x0, z0, x1, z1] = r;
  for (let i = 0; i < 2; i++) {
    const off = 0.25 + i * 0.22;
    if (alongX) k.cyl('rust', [x0 + 0.2, H - 0.25, z0 + off], [x1 - 0.2, H - 0.25, z0 + off], K.pipeRadiusM, K.pipeRadiusM, 8, true);
    else k.cyl('rust', [x0 + off, H - 0.25, z0 + 0.2], [x0 + off, H - 0.25, z1 - 0.2], K.pipeRadiusM, K.pipeRadiusM, 8, true);
  }
}

/** Letters standing on a face whose normal is the frame's +z (reading along +x). */
function letters(c: Ctx, text: string, x: number, y: number, z: number, rotY: number, cap: number, mat: MaterialKey = 'dark', target?: Kit): void {
  const k = target ?? c.k;
  k.at(tr(x, y, z), () => k.at(ry(rotY), () => { k.letters(mat, text, 'simplex', cap, cap * 0.11, 0.006); }));
}

/** Writing on a wall that only the viewfinder shows (§4 camera, §13 Labs beat 3). */
function trace(c: Ctx, name: string, lines: readonly string[], x: number, y: number, z: number, rotY: number, cap: number): void {
  const t = new Kit();
  t.push(c.k.m);
  lines.forEach((line, i) => letters(c, line, x, y - i * cap * 1.6, z, rotY, cap, 'board2', t));
  c.traces.push({ name, groups: t.groups() });
}

/* ---------- Movable parts ---------- */

function part(c: Ctx, name: string, pivot: Vec3, rotY: number, axis: Vec3, build: (k: Kit) => void): void {
  const k = new Kit();
  build(k);
  c.parts.push({ name, position: W(pivot[0], pivot[1], pivot[2]), rotY, groups: k.groups(), axis });
}

/* ---------- The maze ---------- */

interface Maze { links: Array<[number, number]>; heartFrom: number; heartTo: number }
const cellId = (i: number, j: number): number => j * MZ.cells + i;
const isHeart = (i: number, j: number): boolean => i >= 1 && i <= 2 && j >= 1 && j <= 2;

export function generateMaze(rng: Pcg32): Maze {
  const n = MZ.cells;
  const nbrs = (id: number): number[] => {
    const i = id % n, j = Math.floor(id / n), out: number[] = [];
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const a = i + di, b = j + dj;
      if (a >= 0 && b >= 0 && a < n && b < n && !isHeart(a, b)) out.push(cellId(a, b));
    }
    return out;
  };
  const start = cellId(MZ.entry.cell[0], MZ.entry.cell[1]);
  const seen = new Set([start]);
  const links: Array<[number, number]> = [];
  const stack = [start];
  while (stack.length) {
    const cur = stack[stack.length - 1]!;
    const open = nbrs(cur).filter((x) => !seen.has(x));
    if (!open.length) { stack.pop(); continue; }
    const nx = open[rng.int(0, open.length - 1)]!;
    seen.add(nx);
    links.push([Math.min(cur, nx), Math.max(cur, nx)]);
    stack.push(nx);
  }
  const has = (a: number, b: number): boolean => links.some(([p, q]) => p === Math.min(a, b) && q === Math.max(a, b));
  const extra: Array<[number, number]> = [];
  for (let id = 0; id < n * n; id++) {
    if (isHeart(id % n, Math.floor(id / n))) continue;
    for (const nb of nbrs(id)) if (nb > id && !has(id, nb)) extra.push([id, nb]);
  }
  for (let e = 0; e < MZ.extraLinks && extra.length; e++) links.push(extra.splice(rng.int(0, extra.length - 1), 1)[0]!);
  /* The heart opens from the ring cell farthest from the entry (the "heart of the maze"). */
  const dist = new Map([[start, 0]]);
  const q = [start];
  while (q.length) {
    const cur = q.shift()!;
    for (const nb of nbrs(cur)) if (has(cur, nb) && !dist.has(nb)) { dist.set(nb, dist.get(cur)! + 1); q.push(nb); }
  }
  let best = -1, from = -1, to = -1;
  for (let id = 0; id < n * n; id++) {
    const i = id % n, j = Math.floor(id / n);
    if (isHeart(i, j)) continue;
    for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      if (!isHeart(i + di, j + dj)) continue;
      const d = dist.get(id) ?? -1;
      if (d > best || (d === best && rng.next() < 0.5)) { best = d; from = id; to = cellId(i + di, j + dj); }
    }
  }
  return { links, heartFrom: from, heartTo: to };
}

/* ---------- Generation ---------- */

export function generateFacility(): InteriorData {
  const k = new Kit();
  k.push(tr(O[0], O[1], O[2]));
  const c: Ctx = { k, rng: stream(F.seed), parts: [], lamps: [], traces: [] };
  const rooms: InteriorRoom[] = [];
  const mz = generateMaze(stream(`${F.seed}:maze`));
  const C = MZ.cellM, [mx, mz0] = MZ.originM;
  const cellRect = (id: number): RoomRect => {
    const i = id % MZ.cells, j = Math.floor(id / MZ.cells);
    return [mx + i * C, mz0 + j * C, mx + (i + 1) * C, mz0 + (j + 1) * C];
  };
  const heartRect: RoomRect = [mx + C, mz0 + C, mx + 3 * C, mz0 + 3 * C];
  const mazeRect: RoomRect = [mx, mz0, mx + MZ.cells * C, mz0 + MZ.cells * C];
  const entry = cellRect(cellId(MZ.entry.cell[0], MZ.entry.cell[1]));
  const passC = cellRect(cellId(MZ.pass.cell[0], MZ.pass.cell[1]));
  const doors = [
    ...FACILITY_DOORS,
    { id: 'maze-entry', a: 'longWard', b: 'maze', at: [mazeRect[0], (entry[1] + entry[3]) / 2] as const },
    { id: 'pass-maze', a: 'pass', b: 'maze', at: [(passC[0] + passC[2]) / 2, mazeRect[1]] as const },
  ];

  /* Rooms: floor, ceiling, four walls with their door gaps. */
  for (const [name, def] of Object.entries(FACILITY_ROOMS)) {
    const [x0, z0, x1, z1] = def.rect;
    k.box(FLOOR_MAT[def.floor], [x0, -0.2, z0], [x1, 0, z1]);
    k.colBox([x0, -0.5, z0], [x1, 0, z1], FLOOR_SURFACE[def.floor]);
    k.box('plaster', [x0, H, z0], [x1, H + 0.2, z1]);
    const wallMat: MaterialKey = def.zone === 'labs' ? 'concrete' : 'plaster';
    const on = (axis: 'x' | 'z', line: number): number[] => doors
      .filter((d) => (d.a === name || d.b === name) && (axis === 'x' ? Math.abs(d.at[1] - line) < 1e-6 : Math.abs(d.at[0] - line) < 1e-6))
      .map((d) => (axis === 'x' ? d.at[0] : d.at[1]));
    wallRun(c, 'x', z0, x0, x1, 1, on('x', z0), wallMat);
    wallRun(c, 'x', z1, x0, x1, -1, on('x', z1), wallMat);
    wallRun(c, 'z', x0, z0, z1, 1, on('z', x0), wallMat);
    wallRun(c, 'z', x1, z0, z1, -1, on('z', x1), wallMat);
    const box: CollisionBox = { center: W((x0 + x1) / 2, H / 2, (z0 + z1) / 2), halfExtents: [(x1 - x0) / 2, H / 2, (z1 - z0) / 2], rotY: 0, material: FLOOR_SURFACE[def.floor] };
    rooms.push({ name, zone: def.zone, lit: def.lit, light: def.light, rect: def.rect, box });
  }

  /* The maze: floor, ceiling, outer walls, and a wall wherever two cells are not linked. */
  k.box('lino', [mazeRect[0], -0.2, mazeRect[1]], [mazeRect[2], 0, mazeRect[3]]);
  k.colBox([mazeRect[0], -0.5, mazeRect[1]], [mazeRect[2], 0, mazeRect[3]], 'linoleum');
  k.box('plaster', [mazeRect[0], H, mazeRect[1]], [mazeRect[2], H + 0.2, mazeRect[3]]);
  const mazeDoors = (axis: 'x' | 'z', line: number): number[] => doors
    .filter((d) => (d.a === 'maze' || d.b === 'maze') && (axis === 'x' ? Math.abs(d.at[1] - line) < 1e-6 : Math.abs(d.at[0] - line) < 1e-6))
    .map((d) => (axis === 'x' ? d.at[0] : d.at[1]));
  wallRun(c, 'x', mazeRect[1], mazeRect[0], mazeRect[2], 1, mazeDoors('x', mazeRect[1]), 'plaster');
  wallRun(c, 'x', mazeRect[3], mazeRect[0], mazeRect[2], -1, mazeDoors('x', mazeRect[3]), 'plaster');
  wallRun(c, 'z', mazeRect[0], mazeRect[1], mazeRect[3], 1, mazeDoors('z', mazeRect[0]), 'plaster');
  wallRun(c, 'z', mazeRect[2], mazeRect[1], mazeRect[3], -1, mazeDoors('z', mazeRect[2]), 'plaster');
  const linked = (a: number, b: number): boolean => mz.links.some(([p, q]) => p === Math.min(a, b) && q === Math.max(a, b));
  let curtainN = 0;
  for (let j = 0; j < MZ.cells; j++) for (let i = 0; i < MZ.cells; i++) {
    const id = cellId(i, j);
    for (const [di, dj] of [[1, 0], [0, 1]] as const) {
      const a = i + di, b = j + dj;
      if (a >= MZ.cells || b >= MZ.cells) continue;
      const nb = cellId(a, b);
      const heartPair = isHeart(i, j) && isHeart(a, b);
      if (heartPair) continue;
      const isHeartDoor = (id === mz.heartFrom && nb === mz.heartTo) || (nb === mz.heartFrom && id === mz.heartTo);
      const open = !isHeart(i, j) && !isHeart(a, b) && linked(id, nb);
      const r = cellRect(id);
      if (di === 1) {
        const line = r[2];
        if (!open) midWall(c, 'z', line, r[1], r[3], isHeartDoor ? [(r[1] + r[3]) / 2] : []);
        else if (++curtainN % MZ.curtainEvery === 0) curtain(c, 'z', line, r[1], r[3]);
      } else {
        const line = r[3];
        if (!open) midWall(c, 'x', line, r[0], r[2], isHeartDoor ? [(r[0] + r[2]) / 2] : []);
        else if (++curtainN % MZ.curtainEvery === 0) curtain(c, 'x', line, r[0], r[2]);
      }
    }
  }
  rooms.push({ name: 'maze', zone: 'wards', lit: false, light: 'none', rect: mazeRect, box: { center: W((mazeRect[0] + mazeRect[2]) / 2, H / 2, (mazeRect[1] + mazeRect[3]) / 2), halfExtents: [(mazeRect[2] - mazeRect[0]) / 2, H / 2, (mazeRect[3] - mazeRect[1]) / 2], rotY: 0, material: 'linoleum' } });
  rooms.push({ name: 'heart', zone: 'wards', lit: true, light: 'lamp', rect: heartRect, box: { center: W((heartRect[0] + heartRect[2]) / 2, H / 2, (heartRect[1] + heartRect[3]) / 2), halfExtents: [(heartRect[2] - heartRect[0]) / 2, H / 2, (heartRect[3] - heartRect[1]) / 2], rotY: 0, material: 'linoleum' } });

  /* Door leaves: one per door, closed when locked. */
  const outDoors: InteriorDoor[] = [];
  for (const d of doors) {
    const lock = ('lock' in d && d.lock) ? d.lock : null;
    const along: 'x' | 'z' = rooms.some((r) => r.name === d.a && (Math.abs(r.rect[1] - d.at[1]) < 1e-6 || Math.abs(r.rect[3] - d.at[1]) < 1e-6)) || (d.a === 'maze' || d.b === 'maze' ? Math.abs(d.at[1] - mazeRect[1]) < 1e-6 || Math.abs(d.at[1] - mazeRect[3]) < 1e-6 : false) ? 'x' : 'z';
    const hingeL: Vec3 = along === 'x' ? [d.at[0] - DW / 2, 0, d.at[1]] : [d.at[0], 0, d.at[1] - DW / 2];
    const rot = along === 'x' ? 0 : -Math.PI / 2;
    const name = `door:${d.id}`;
    part(c, name, hingeL, rot + (lock ? 0 : OPEN_RAD), [0, 1, 0], (pk) => {
      pk.box(lock ? 'metal' : 'wood', [0.02, 0, -0.025], [DW - 0.02, DH - 0.02, 0.025]);
      pk.boxC('chrome', [DW - 0.14, 1.05, 0.04], [0.1, 0.03, 0.04]);
      if (lock) pk.boxC('dark', [DW - 0.14, 1.25, 0.03], [0.07, 0.11, 0.02]);
    });
    const center = W(d.at[0], 0, d.at[1]);
    const leaf: CollisionBox = { center: W(d.at[0], DH / 2, d.at[1]), halfExtents: along === 'x' ? [DW / 2, DH / 2, 0.05] : [0.05, DH / 2, DW / 2], rotY: 0, material: 'wood', tag: name };
    outDoors.push({ id: d.id, a: d.a, b: d.b, lock, center, along, part: name, leaf });
  }

  furnishLabs(c);
  furnishWards(c, heartRect);
  documents(c);
  liftFront(c);
  dress(c, doors);

  /* Lights by room template. */
  for (const [name, def] of Object.entries(FACILITY_ROOMS)) {
    const [x0, z0, x1, z1] = def.rect;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    if (def.light === 'tube') tubeLights(c, name, def.rect, x1 - x0 > z1 - z0, 4.8);
    else if (def.light === 'green' || def.light === 'dead') { k.boxC(def.light === 'dead' ? 'bulbRed' : 'tube', [cx, H - 0.05, cz], [0.5, 0.04, 0.5]); lamp(c, name, [cx, H - 0.3, cz], def.light); }
    else if (def.light === 'lamp') lamp(c, name, [cx, 1.6, cz], 'lamp');
  }
  lamp(c, 'heart', [(heartRect[0] + heartRect[2]) / 2, 2.2, (heartRect[1] + heartRect[3]) / 2], 'lamp');

  const groups = k.groups();
  const anchors = { ...k.anchors };
  return {
    groups, parts: c.parts, colliders: k.colliders, doors: outDoors, anchors, lamps: c.lamps, rooms, traces: c.traces,
    maze: { links: mz.links, heartFrom: mz.heartFrom, heartRect },
    scenes: {
      labs: ['labA: a lab coat with 19 name tags pinned over each other', 'labA: a chalkboard of 247 tally marks', 'labB: a centrifuge with one tube missing', 'cold: a flooded floor and one shoe', 'emptyCell: a cot made up for no one', 'vorneLab: a chair turned to face the glass', 'every clock reads 3:12'],
      wards: ['wardHall: a wheelchair facing the wall, scratch marks at seated height', 'vorneOffice: two coffee cups, one with lipstick and one with dust', 'longWard: 19 beds, 19 plates, 19 candles', 'vorneOffice: restraint straps cut through', 'heart: a kitchen in the middle of the maze', 'files: three patient files left open', 'every clock reads 3:12'],
    },
    stats: {
      triangles: trianglesOf(groups) + c.parts.reduce((s, p) => s + trianglesOf(p.groups), 0) + c.traces.reduce((s, t) => s + trianglesOf(t.groups), 0),
      drawCalls: groups.length + c.parts.reduce((s, p) => s + p.groups.length, 0) + c.traces.reduce((s, t) => s + t.groups.length, 0),
      colliders: k.colliders.length,
    },
  };
}

function curtain(c: Ctx, axis: 'x' | 'z', line: number, from: number, to: number): void {
  const { k, rng } = c;
  const y = H - 0.3;
  const a: Vec3 = axis === 'x' ? [from + 0.2, y, line] : [line, y, from + 0.2];
  const b: Vec3 = axis === 'x' ? [to - 0.2, y, line] : [line, y, to - 0.2];
  k.cyl('chrome', a, b, 0.015, 0.015, 6, false);
  /* Drawn to one side: folds of cloth hanging from the rail. */
  const span = to - from, side = rng.next() < 0.5 ? 0 : 1;
  const u0 = from + (side ? span * 0.62 : 0.2), u1 = from + (side ? span - 0.2 : span * 0.38);
  const folds = 7;
  for (let i = 0; i < folds; i++) {
    const u = u0 + ((u1 - u0) * (i + 0.5)) / folds, off = (i % 2 ? 1 : -1) * 0.05;
    const p: Vec3 = axis === 'x' ? [u, y - 0.95, line + off] : [line + off, y - 0.95, u];
    k.boxC('linen', p, axis === 'x' ? [(u1 - u0) / folds + 0.02, 1.85, 0.03] : [0.03, 1.85, (u1 - u0) / folds + 0.02]);
  }
}

/* ---------- Level 2 furniture ---------- */

function furnishLabs(c: Ctx): void {
  const { k, rng } = c;
  /* The lift lobby: the dead lift, its call panel, the intercom. */
  const [lw0, lh0] = K.liftDoorM;
  /* The doors stand proud of the wall face (z = T), so they read; liftFront adds the rest. */
  for (const s of [-1, 1] as const) {
    part(c, `lift:${s < 0 ? 'L' : 'R'}`, [4.8 + s * lw0 / 4, 0, T + 0.025], 0, [1, 0, 0], (pk) => {
      pk.boxC('chrome', [0, lh0 / 2, 0], [lw0 / 2 - 0.01, lh0, 0.04]);
      pk.boxC('metal', [0, lh0 * 0.62, 0.021], [lw0 / 2 - 0.16, 0.012, 0.002]);
    });
  }
  k.col([4.8, lh0 / 2, T + 0.03], [lw0 / 2, lh0 / 2, 0.05], 'metal');
  k.anchor('liftCall', [6.2, 1.25, 0.3], Math.PI);
  k.anchor('liftSpawn', [LB.spawn[0], 0, LB.spawn[2]], LB.spawnYaw);
  k.boxC('dark', [8.2, 1.5, 0.17], [0.3, 0.4, 0.06]);
  for (let i = 0; i < 6; i++) k.boxC('metal', [8.2, 1.38 + i * 0.04, 0.205], [0.22, 0.012, 0.01]);
  k.anchor('intercom', [8.2, 1.5, 0.3], Math.PI);
  k.anchor('tessRest', [1.4, 0, 8.2], Math.PI * 0.75);
  k.boxC('wood', [1.2, 0.22, 7.4], [0.5, 0.44, 1.6]);
  k.col([1.2, 0.22, 7.4], [0.25, 0.22, 0.8], 'wood');
  clock(c, 3.2, 2.5, 0.16, 0);
  k.anchor('cell:lift', [8.6, 0, 8.8]);

  /* The breaker room: one red bulb on a cord, the panel of three handles (§13 Level 2 beat 2). */
  const P = K.breakerPanel;
  const px = 16.8 - T;
  k.boxC('metal', [px - P.d / 2, 1.4, 6], [P.d, P.h, P.w]);
  ['A', 'B', 'C'].forEach((ch, i) => {
    const z = 6 + (i - 1) * 0.5;
    letters(c, ch, px - P.d - 0.005, 2.12, z + 0.05, -Math.PI / 2, 0.09, 'trim');
    part(c, `handle:${i}`, [px - P.d, 1.4, z], -Math.PI / 2, [1, 0, 0], (pk) => {
      pk.boxC('dark', [0, 0, 0.02], [0.12, 0.12, 0.04]);
      pk.beam('chrome', [0, 0, 0.02], [0, 0.26, 0.14], 0.03, 0.03);
      pk.sphere('bulbRed', [0, 0.27, 0.15], 0.035, 8, 5);
    });
    k.anchor(`handle${i}`, [px - P.d - 0.15, 1.55, z], -Math.PI / 2);
  });
  part(c, 'bulb', [13.2, H, 6], 0, [1, 0, 0], (pk) => {
    pk.cyl('dark', [0, 0, 0], [0, -0.65, 0], 0.006, 0.006, 4, false);
    pk.sphere('bulbRed', [0, -0.72, 0], 0.07, 8, 6);
  });
  desk(c, 11.4, 8.6, 0, 'metal');
  k.anchor('log2', [11.2, K.desk.h, 8.5], 0);
  clock(c, 12.6, 2.5, 2.4 + T + 0.01, 0);
  k.anchor('cell:breaker', [15.6, 0, 8.6]);
  k.anchor('breakerSave', [12, 0, 5.4], Math.PI);

  /* Corridor A: pipe runs, and the writing only the camera shows. */
  pipes(c, FACILITY_ROOMS.corridorA!.rect, true);
  trace(c, 'look-with-the-other-eyes', LB.trace.lines, LB.trace.at[0], LB.trace.at[1], LB.trace.at[2], 0, LB.trace.capM);
  k.anchor('traceWall', [LB.trace.at[0] + 2.4, LB.trace.at[1] - 0.2, LB.trace.at[2]], 0);
  k.anchor('traceView', [-10.2, 0, 5.4], 0);

  /* Lab A: benches, the coat with 19 tags, the tally chalkboard. */
  for (const z of [-2.4, 0.6]) {
    k.boxC('tile', [-14.4, 0.45, z], [5.4, 0.9, 0.8]);
    k.col([-14.4, 0.45, z], [2.7, 0.45, 0.4], 'concrete');
    for (let i = 0; i < 5; i++) k.cyl('glass', [-16.6 + i * 1.1, 0.9, z], [-16.6 + i * 1.1, 0.9 + rng.range(0.12, 0.3), z], 0.04, 0.035, 8, true);
  }
  k.beam('metal', [-18.95, 1.85, -3.6], [-18.95, 1.85, -2.6], 0.03);
  k.boxC('linen', [-18.9, 1.25, -3.1], [0.12, 1.2, 0.55]);
  for (let i = 0; i < 19; i++) k.at(tr(-18.83 + i * 0.002, 1.5 - (i % 5) * 0.012, -3.2 + ((i * 7) % 5) * 0.012), () => k.at(rz((i - 9) * 0.03), () => k.boxC('paper', [0, 0, 0], [0.004, 0.05, 0.09])));
  k.boxC('board2', [-14.4, 1.6, -4.8 + T + 0.02], [3.2, 1.2, 0.03]);
  for (let i = 0; i < 247; i++) {
    const g = Math.floor(i / 5), inG = i % 5, col = g % 10, row = Math.floor(g / 10);
    const x = -15.85 + col * 0.29 + inG * 0.045, y = 2.1 - row * 0.2;
    if (inG < 4) k.beam('paper', [x, y - 0.07, -4.8 + T + 0.04], [x + 0.005, y + 0.07, -4.8 + T + 0.04], 0.008, 0.004, [0, 0, 1]);
    else k.beam('paper', [x - 0.2, y - 0.05, -4.8 + T + 0.042], [x + 0.02, y + 0.05, -4.8 + T + 0.042], 0.008, 0.004, [0, 0, 1]);
  }
  k.anchor('page0', [-12.6, 0.9, -2.4], 0);
  k.anchor('cell:labA', [-10.4, 0, -4]);

  /* Records: shelves, filing cabinets, the desk with the first log, page 3 of Vorne's journal. */
  for (let i = 0; i < 3; i++) shelf(c, -8.6 + i * 1.5, -4.2, 0);
  for (let i = 0; i < 4; i++) cabinet(c, -0.6, -3.6 + i * 0.6, -Math.PI / 2);
  desk(c, -5.4, 0.6, Math.PI);
  chairProp(c, -5.4, 1.4, Math.PI);
  k.anchor('log0', [-5.6, K.desk.h, 0.6], Math.PI);
  k.anchor('page1', [-4.9, K.desk.h, 0.4], Math.PI);
  k.anchor('vorneJournal3', [-0.6, 1.31, -1.8], -Math.PI / 2);
  clock(c, -4.8, 2.5, -4.8 + T + 0.01, 0);
  k.anchor('cell:records', [-1.2, 0, 2.6]);

  /* Lab B: centrifuges (one tube missing), the second log. */
  for (let i = 0; i < 3; i++) {
    const x = -17.6 + i * 1.6, z = 13.4;
    k.cyl('metal', [x, 0, z], [x, K.centrifuge.h, z], K.centrifuge.r, K.centrifuge.r, 14, true);
    k.at(rx(0), () => k.cyl('trim', [x, K.centrifuge.h, z], [x, K.centrifuge.h + 0.02, z], K.centrifuge.r * 0.9, K.centrifuge.r * 0.9, 14, true));
    for (let t = 0; t < 6; t++) {
      if (i === 1 && t === 4) continue; // the missing tube
      const a = (t / 6) * Math.PI * 2;
      k.cyl('glass', [x + Math.cos(a) * 0.2, K.centrifuge.h, z + Math.sin(a) * 0.2], [x + Math.cos(a) * 0.2, K.centrifuge.h + 0.12, z + Math.sin(a) * 0.2], 0.018, 0.018, 6, false);
    }
    k.col([x, K.centrifuge.h / 2, z], [K.centrifuge.r, K.centrifuge.h / 2, K.centrifuge.r], 'metal');
  }
  k.boxC('tile', [-12, 0.45, 9.6], [0.8, 0.9, 4.8]);
  k.col([-12, 0.45, 9.6], [0.4, 0.45, 2.4], 'concrete');
  k.anchor('log1', [-12, 0.9, 8.4], Math.PI / 2);
  k.anchor('page2', [-12, 0.9, 10.8], Math.PI / 2);
  k.anchor('cell:labB', [-18.4, 0, 7]);

  /* The cold store: flooded, drums, one shoe. */
  k.box('water', [-9.6 + T, 0.002, 6 + T], [-T, K.waterDepthM, 14.4 - T]);
  for (let i = 0; i < 4; i++) {
    const x = -8.6 + (i % 2) * 0.7, z = 12.8 + Math.floor(i / 2) * 0.7;
    k.cyl('rust', [x, 0, z], [x, 0.88, z], 0.29, 0.29, 12, true);
    k.col([x, 0.44, z], [0.29, 0.44, 0.29], 'metal');
  }
  k.at(tr(-4.4, 0.05, 9.2), () => k.at(ry(0.7), () => { k.boxC('dark', [0, 0.04, 0], [0.1, 0.07, 0.26]); k.boxC('dark', [0, 0.09, -0.08], [0.09, 0.08, 0.1]); }));
  k.anchor('page3', [-2.4, 0.05, 12.6], 0);
  k.anchor('cell:cold', [-1.2, 0, 7.2]);

  /* Corridor B (the corridor of Flesh Molds): pipes, no light. */
  pipes(c, FACILITY_ROOMS.corridorB!.rect, false);
  for (const [i, m] of LB.molds.entries()) k.anchor(`mold${i}`, [m.at[0], 0, m.at[1]], m.rotY);
  for (const [i, m] of LB.decoys.entries()) k.anchor(`decoy${i}`, [m.at[0], 0, m.at[1]], m.rotY);

  /** A pane of cell glass in the plane x = x0, `len` long in z: pairs of diagonal glints, so
      what is behind it stays visible through the ink (§5: glass is drawn, not shaded). */
  function glassGlints(kk: Kit, x0: number, zc: number, len: number): void {
    const n = Math.max(1, Math.round(len / K.glassGlintEveryM));
    for (let i = 0; i < n; i++) {
      const z = zc - len / 2 + (i + 0.5) * (len / n);
      kk.beam('glass', [x0, 1.9, z - 0.35], [x0, 2.4, z + 0.05], K.glassGlintWidthM, 0.004, [1, 0, 0]);
      kk.beam('glass', [x0, 1.6, z - 0.2], [x0, 1.9, z + 0.05], K.glassGlintWidthM * 0.6, 0.004, [1, 0, 0]);
    }
  }

  /* The empty cell (SQ-07): behind glass, a cot made up for no one. */
  glassGlints(k, -25.2, 13.2, 7.2 - 2 * T);
  k.col([-25.2, 1.4, 13.2], [0.03, 1.4, 3.6 - T], 'metal');
  k.box('linen', [-28.4, 0.35, 11.6], [-27.6, 0.5, 13.6]);
  k.boxC('iron', [-28, 0.17, 12.6], [0.8, 0.34, 2]);
  k.anchor('emptyCell', [-26.8, 1.1, 13.2], Math.PI / 2);
  k.anchor('emptyCellView', [-23.4, 0, 13.2], Math.PI / 2);

  /* The annex: shelves, the last notebook page. */
  shelf(c, -27.6, 26, Math.PI);
  cabinet(c, -28.3, 21, Math.PI / 2);
  /* A packing crate pulled out from the shelf; the page lies on its lid. */
  k.boxC('wood', [-27.4, 0.32, 25.0], [0.55, 0.64, 0.45]);
  k.boxC('board', [-27.4, 0.645, 25.0], [0.57, 0.01, 0.47]);
  k.col([-27.4, 0.32, 25.0], [0.28, 0.32, 0.23], 'wood');
  k.anchor('page4', [-27.4, 0.65, 25.0], Math.PI);
  k.anchor('cell:annex', [-23, 0, 20]);

  /* Vorne's lab: his desk and log, his chair turned to face the glass. */
  desk(c, -18, 34.8, 0);
  k.anchor('vorneLog', [-18.2, K.desk.h, 34.7], 0);
  chairProp(c, -16.8, 34.8, -Math.PI / 2);
  k.at(tr(-18.5, K.desk.h, 34.6), () => { k.cyl('dark', [0, 0, 0], [0, 0.4, 0], 0.012, 0.012, 6, false); k.cyl('metal', [0, 0.4, 0], [0.15, 0.32, 0], 0.07, 0.03, 8, true); });
  for (let i = 0; i < 3; i++) shelf(c, -20.8, 30.4 + i * 1.5, Math.PI / 2);
  k.anchor('vorneLabSave', [-15, 0, 32], Math.PI / 2);
  k.anchor('cell:vorneLab', [-10.4, 0, 37.6]);

  /* Containment (§13 Level 2 beat 6): the glass, the valve, the lever, the walk-away door. */
  const gx = LB.cellGlassX;
  k.boxC('metal', [gx, H - 0.15, 33.6], [0.2, 0.3, 14.4 - 2 * T]);
  for (let z = 26.4 + 2.4; z < 40.8; z += 2.4) k.boxC('metal', [gx, 1.4, z], [0.12, 2.8, 0.1]);
  part(c, 'cellGlass', [gx, 0, 33.6], 0, [0, 1, 0], (pk) => glassGlints(pk, 0, 0, 14.4 - 2 * T));
  k.col([gx, 1.4, 33.6], [0.1, 1.4, 7.2 - T], 'metal');
  k.boxC('bulbRed', [gx + 2.4, H - 0.05, 33.6], [0.4, 0.04, 0.4]);
  k.boxC('metal', [6.6, 2.4, 33.6], [0.1, 0.6, 1.2]); // the cell's vent grille
  part(c, 'vent', [7.2 - T - 0.06, 2.4, 33.6], -Math.PI / 2, [1, 0, 0], (pk) => {
    for (let i = 0; i < 6; i++) pk.boxC('iron', [0, -0.25 + i * 0.1, 0], [1.1, 0.03, 0.04]);
  });
  for (const z of [28.2, 39]) {
    k.boxC('metal', [-8.7, 0.5, z], [K.console.d, K.console.h, K.console.w]);
    k.col([-8.7, 0.5, z], [K.console.d / 2, K.console.h / 2, K.console.w / 2], 'metal');
  }
  part(c, 'valve', [LB.valve[0] + 0.3, LB.valve[1] + 0.12, LB.valve[2]], -Math.PI / 2, [0, 0, 1], (pk) => {
    pk.torus('rust', 0.22, 0.022, 16, 6);
    for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI * 2; pk.beam('rust', [0, 0, 0], [Math.cos(a) * 0.21, Math.sin(a) * 0.21, 0], 0.025); }
  });
  part(c, 'lever', [LB.lever[0] + 0.3, LB.lever[1], LB.lever[2]], -Math.PI / 2, [1, 0, 0], (pk) => {
    pk.boxC('dark', [0, 0, 0], [0.1, 0.18, 0.1]);
    pk.beam('bulbRed', [0, 0, 0], [0, 0.45, 0.12], 0.035);
    pk.sphere('dark', [0, 0.47, 0.13], 0.05, 8, 5);
  });
  letters(c, 'RELEASE', -8.98, 1.35, LB.valve[2] - 0.4, Math.PI / 2, 0.06, 'trim');
  letters(c, 'PURGE', -8.98, 1.35, LB.lever[2] - 0.25, Math.PI / 2, 0.06, 'bulbRed');
  k.anchor('valve', [LB.valve[0] + 0.3, LB.valve[1] + 0.12, LB.valve[2]], -Math.PI / 2);
  k.anchor('lever', [LB.lever[0] + 0.3, LB.lever[1] + 0.3, LB.lever[2]], -Math.PI / 2);
  k.anchor('cellFigure', [LB.cellFigure[0], 0, LB.cellFigure[2]], -Math.PI / 2);
  k.anchor('glassView', [0.4, 0, 33.6], -Math.PI / 2);
  k.anchor('containmentSave', [-6, 0, 33.6], -Math.PI / 2);
  k.anchor('cell:containment', [-8.8, 0, 32]);
}

/* ---------- Level 3 furniture ---------- */

function furnishWards(c: Ctx, heart: RoomRect): void {
  const { k } = c;
  /* The stair down: a handrail. */
  k.beam('iron', [-3.45, 0.95, 41.2], [-3.45, 0.95, 50], 0.04);
  /* The hall: a wheelchair facing the wall, scratch marks at seated height, the whisper vents. */
  k.at(tr(-8.9, 0, 52.4), () => k.at(ry(-Math.PI / 2), () => {
    k.boxC('dark', [0, 0.48, 0], [0.44, 0.05, 0.44]);
    k.boxC('dark', [0, 0.78, 0.22], [0.44, 0.55, 0.04]);
    for (const s of [-1, 1]) { k.at(tr(s * 0.26, 0.32, 0.05), () => k.at(rz(Math.PI / 2), () => k.torus('iron', 0.3, 0.015, 16, 5))); }
  }));
  for (let i = 0; i < 9; i++) {
    const y = 0.62 + (i % 3) * 0.04, z = 51.6 + i * 0.09;
    k.beam('dark', [-9.6 + T + 0.004, y, z], [-9.6 + T + 0.004, y + 0.22, z + 0.05], 0.008, 0.004, [1, 0, 0]);
  }
  for (const x of [-4, 2]) { k.boxC('wood', [x, 0.22, 56.8], [1.6, 0.44, 0.45]); k.col([x, 0.22, 56.8], [0.8, 0.22, 0.23], 'wood'); }
  clock(c, 0, 2.5, 50.4 + T + 0.01, 0);
  for (let i = 0; i < WB.whisperSources; i++) k.anchor(`whisper${i}`, [-8 + i * 4.8, 2.6, 50.4 + T + 0.05]);
  k.anchor('hallSave', [-1, 0, 52], Math.PI);
  k.anchor('tessWraith', [5.4, 0, 55.6], Math.PI / 2);
  k.anchor('cell:wardHall', [6.4, 0, 51.2]);

  /* The files office: three patient files, Helen Marsh's ink portrait. */
  const files = ['helen', 'carl', '19'];
  files.forEach((f, i) => {
    desk(c, 8.8 + (i % 2) * 3.2, 52 + Math.floor(i / 2) * 3.2, 0);
    const p: Vec3 = [8.8 + (i % 2) * 3.2, K.desk.h + 0.01, 52 + Math.floor(i / 2) * 3.2];
    k.boxC('paper', [p[0], p[1], p[2]], [0.42, 0.012, 0.3]);
    k.anchor(`file-${f}`, p, 0);
  });
  k.boxC('wood', [14.4 - T - 0.03, 1.6, 54], [0.04, 0.62, 0.5]);
  k.anchor('portrait', [14.4 - T - 0.2, 1.6, 54], -Math.PI / 2);
  k.boxC('dark', [10.5, 1.2, 57.6 - T - 0.02], [0.09, 0.14, 0.02]);
  k.anchor('passReader', [10.5, 1.2, 57.6 - T - 0.15], Math.PI);
  clock(c, 10.8, 2.5, 50.4 + T + 0.01, 0);

  /* The long ward: 19 beds, 19 plates, 19 candles (§13 Level 3 beat 4, SQ-06). */
  const [wx0, wz0, wx1] = FACILITY_ROOMS.longWard!.rect;
  const beds: Array<{ x: number; z: number; side: 1 | -1 }> = [];
  for (let i = 0; i < 10; i++) beds.push({ x: wx0 + T + 0.05, z: wz0 + 1.8 + i * 3.6, side: 1 });
  const entryZ = MZ.originM[1] + (MZ.entry.cell[1] + 0.5) * MZ.cellM;
  for (let z = wz0 + 3.6; beds.length < WB.beds; z += 3.6) if (Math.abs(z - entryZ) > 1.5) beds.push({ x: wx1 - T - 0.05, z, side: -1 });
  beds.sort((a, b) => a.z - b.z || a.x - b.x);
  beds.forEach((b, i) => {
    /* Head at the wall, foot toward the aisle. Local +z is the foot: rotY turns it to ±x. */
    bed(c, b.x, b.z, b.side > 0 ? Math.PI / 2 : -Math.PI / 2);
    const footX = b.x + b.side * K.bed.lengthM;
    const plate: Vec3 = [footX + b.side * 0.03, K.bed.heightM + 0.12, b.z];
    k.at(tr(plate[0], plate[1], plate[2]), () => k.at(ry(b.side > 0 ? Math.PI / 2 : -Math.PI / 2), () => {
      k.boxC('trim', [0, 0, 0], [K.plate.widthM, K.plate.heightM, 0.01]);
      k.letters('dark', String(i + 1), 'simplex', 0.05, 0.007, 0.004);
    }));
    trace(c, `plate${i}`, [WARD_PLATES[i]!], plate[0] + b.side * 0.012, plate[1] + 0.02, plate[2] + b.side * 0.13, b.side > 0 ? Math.PI / 2 : -Math.PI / 2, 0.028);
    k.anchor(`plate${i}`, plate, b.side > 0 ? Math.PI / 2 : -Math.PI / 2);
    const cx = footX + b.side * 0.35, cz = b.z + 0.62;
    k.boxC('wood', [cx, 0.3, cz], [0.3, 0.6, 0.3]);
    k.cyl('wax', [cx, 0.6, cz], [cx, 0.6 + K.candle.heightM, cz], K.candle.radiusM, K.candle.radiusM, 8, true);
    k.anchor(`candle${i}`, [cx, 0.6 + K.candle.heightM + K.candle.flameM * 0.6, cz]);
    k.anchor(`bed${i}`, [b.x + b.side * 1, 0, b.z]);
    if (i % 5 === 2) k.cyl('chrome', [footX - b.side * 0.4, 0, b.z - 0.5], [footX - b.side * 0.4, K.ivStand.heightM, b.z - 0.5], K.ivStand.radiusM, K.ivStand.radiusM, 6, false);
  });
  for (let i = 0; i < 4; i++) lamp(c, 'longWard', [(wx0 + wx1) / 2, 1.2, wz0 + 4.8 + i * 9.6], 'candle');
  k.anchor('wardSave', [-6, 0, 59.4], Math.PI);
  k.anchor('cell:longWard', [-6, 0, 95]);

  /* The heart of the maze: a kitchen (§13 Level 3 beat 5). */
  const hx = (heart[0] + heart[2]) / 2, hz = (heart[1] + heart[3]) / 2;
  k.boxC('wood', [hx, 0.74, hz], [1.6, 0.06, 0.9]);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) k.boxC('wood', [hx + sx * 0.72, 0.36, hz + sz * 0.38], [0.06, 0.72, 0.06]);
  k.col([hx, 0.38, hz], [0.8, 0.38, 0.45], 'wood');
  chairProp(c, hx - 0.4, hz + 0.75, 0);
  k.anchor('heartChair', [hx - 0.4, 0, hz + 0.75], Math.PI);
  k.boxC('metal', [heart[2] - T - 0.35, 0.45, hz - 1.6], [0.7, 0.9, 0.9]);
  k.cyl('dark', [heart[2] - T - 0.35, 0.9, hz - 1.6], [heart[2] - T - 0.35, 1.08, hz - 1.6], 0.16, 0.15, 10, true);
  k.col([heart[2] - T - 0.35, 0.45, hz - 1.6], [0.35, 0.45, 0.45], 'metal');
  k.boxC('paper', [hx + 0.4, 0.78, hz - 0.1], [0.3, 0.01, 0.3]); // flour on the board
  k.anchor('fatherAt', [heart[2] - T - 1.2, 0, hz - 1.6], -Math.PI / 2);
  k.anchor('heartView', [hx - 1.6, 0, hz + 1.8], -Math.PI * 0.75);
  k.anchor('heartSave', [hx - 2.6, 0, hz + 2.6], Math.PI);

  /* Vorne's office: the coffee cups, the gurney with its cut straps, the mirror. */
  const [ox0, oz0, ox1, oz1] = FACILITY_ROOMS.vorneOffice!.rect;
  desk(c, ox0 + 3, oz0 + 1.4, 0);
  chairProp(c, ox0 + 3, oz0 + 2.2, Math.PI);
  const cup = (x: number, z: number, rim: MaterialKey): void => {
    k.cyl('trim', [x, K.desk.h, z], [x, K.desk.h + 0.09, z], 0.04, 0.045, 10, true);
    k.at(tr(x, K.desk.h + 0.088, z), () => k.at(rx(Math.PI / 2), () => k.torus(rim, 0.043, 0.006, 12, 4)));
  };
  cup(ox0 + 2.6, oz0 + 1.3, 'lipstick');
  cup(ox0 + 3.2, oz0 + 1.5, 'concrete');
  k.anchor('cups', [ox0 + 2.9, K.desk.h, oz0 + 1.4], 0);
  const gzx = ox0 + 5.4, gzz = oz1 - 2.2;
  k.boxC('linen', [gzx, 0.78, gzz], [1.95, 0.1, 0.7]);
  k.boxC('metal', [gzx, 0.4, gzz], [1.8, 0.05, 0.6]);
  for (const sx of [-0.85, 0.85]) for (const sz of [-0.28, 0.28]) k.cyl('metal', [gzx + sx, 0, gzz + sz], [gzx + sx, 0.73, gzz + sz], 0.02, 0.02, 6, false);
  for (const sx of [-0.4, 0.3]) { k.boxC('dark', [gzx + sx, 0.84, gzz + 0.36], [0.06, 0.02, 0.08]); k.boxC('dark', [gzx + sx + 0.02, 0.6, gzz + 0.38], [0.06, 0.3, 0.01]); }
  k.col([gzx, 0.42, gzz], [0.98, 0.42, 0.36], 'metal');
  k.anchor('carlGurney', [gzx, 0.86, gzz], Math.PI / 2);
  k.anchor('carlStand', [gzx - 0.6, 0, gzz - 1.1], 0);
  k.boxC('glass', [ox1 - 2.4, 1.6, oz0 + T + 0.02], [1.0, 1.3, 0.02]);
  k.boxC('wood', [ox1 - 2.4, 1.6, oz0 + T + 0.005], [1.1, 1.4, 0.01]);
  k.anchor('mirror', [ox1 - 2.4, 1.6, oz0 + T + 0.05], 0);
  k.anchor('officeFloor', [ox0 + 3.4, 0, oz0 + 4.2], 0);
  k.anchor('officeView', [ox0 + 1.2, 0, oz1 - 1.2], Math.PI * 0.8);
  k.anchor('coreLift', [ox1 - T - 0.2, 1.2, 66], -Math.PI / 2);
  k.anchor('officeSave', [ox0 + 2, 0, oz0 + 4.8], Math.PI / 2);
  clock(c, ox0 + 6.6, 2.5, oz0 + T + 0.01, 0);
  k.anchor('cell:office', [ox1 - 1, 0, oz1 - 0.8]);
}

/* ---------- three.js ---------- */

/** The facility as a group: the merged rooms (inked by edges), the parts, the traces. */
export function interiorToThree(d: InteriorData): Group {
  const root = kitToThree(d.groups, 'facility-interior');
  for (const p of d.parts) {
    const g = partToThree(p);
    g.userData.axis = p.axis;
    root.add(g);
  }
  root.traverse((o) => { o.userData.noInkHull = true; });
  const mat = traceMaterial();
  for (const t of d.traces) {
    const g = new Group();
    g.name = `trace:${t.name}`;
    for (const geo of t.groups) {
      const m = geoToMesh(geo);
      m.material = mat;
      m.castShadow = false;
      m.layers.set(TRACE_LAYER);
      g.add(m);
    }
    root.add(g);
  }
  return root;
}

export type { Anchor };

/* ---------- Documents, the lift, and set dressing ---------- */

/** The lift's centre line along the lobby's z0 wall (furnishLabs places the doors there). */
const LIFT_CX = 4.8;

const local = (a: Anchor): Vec3 => [a.pos[0] - O[0], a.pos[1] - O[1], a.pos[2] - O[2]];

/** Handwriting: rows of short ink strokes on a sheet lying in its frame's xz plane. */
function scrawl(k: Kit, w: number, d: number, y: number, rng: Pcg32, rows = 9): void {
  const step = d / (rows + 1);
  for (let r = 1; r <= rows; r++) {
    let x = -w / 2 + 0.012;
    const end = w / 2 - 0.012 - (r === rows ? w * 0.4 : rng.range(0, w * 0.15));
    while (x < end) {
      const len = Math.min(end - x, rng.range(0.008, 0.03));
      k.beam('dark', [x, y, -d / 2 + r * step], [x + len, y, -d / 2 + r * step + rng.range(-0.0015, 0.0015)], 0.0018, 0.0006);
      x += len + rng.range(0.004, 0.009);
    }
  }
}

/** A loose notebook page (taken when read): its own part, so it can go when Maren takes it. */
function pageProp(c: Ctx, name: string, at: Vec3, rotY: number): void {
  part(c, `doc:${name}`, at, rotY + c.rng.range(-0.5, 0.5), [0, 1, 0], (pk) => {
    pk.boxC('paper', [0, 0.0015, 0], [0.15, 0.003, 0.21]);
    pk.beam('trim', [-0.075, 0.0032, -0.105], [-0.075, 0.0032, 0.105], 0.004, 0.0004); // the torn edge
    scrawl(pk, 0.15, 0.21, 0.0034, c.rng, 10);
  });
}

/** Every document in the facility has a thing to see where it lies (§4: nothing invisible). */
function documents(c: Ctx): void {
  const { k, rng } = c;
  const A = k.anchors;
  /* The breaker logs: a clipboard of shift sheets. */
  for (const i of [0, 1, 2]) {
    const a = A[`log${i}`];
    if (!a) continue;
    const [x, y, z] = local(a);
    k.at(tr(x, y, z), () => k.at(ry(a.rotY + rng.range(-0.2, 0.2)), () => {
      k.boxC('board', [0, 0.004, 0], [0.24, 0.008, 0.33]);
      k.boxC('paper', [0, 0.011, 0.01], [0.21, 0.004, 0.29]);
      k.boxC('chrome', [0, 0.016, -0.15], [0.09, 0.012, 0.03]);
      scrawl(k, 0.21, 0.27, 0.0132, rng, 12);
    }));
  }
  /* Helen's pages and page 3 of Vorne's journal. */
  for (const n of [0, 1, 2, 3, 4]) { const a = A[`page${n}`]; if (a) pageProp(c, `page${n}`, local(a), a.rotY); }
  const j = A.vorneJournal3;
  if (j) pageProp(c, 'vorneJournal3', local(j), j.rotY);
  /* Vorne's tape recorder: two reels, the tape across them. */
  const v = A.vorneLog;
  if (v) {
    const [x, y, z] = local(v);
    k.at(tr(x, y, z), () => k.at(ry(v.rotY), () => {
      k.boxC('dark', [0, 0.05, 0], [0.34, 0.1, 0.24]);
      k.boxC('metal', [0, 0.101, 0], [0.32, 0.003, 0.22]);
      for (const sx of [-0.08, 0.08]) {
        k.cyl('trim', [sx, 0.103, -0.02], [sx, 0.112, -0.02], 0.065, 0.065, 16, true);
        k.cyl('dark', [sx, 0.112, -0.02], [sx, 0.118, -0.02], 0.035, 0.035, 12, true);
      }
      k.beam('dark', [-0.08, 0.115, 0.04], [0.08, 0.115, 0.04], 0.004, 0.004);
      for (let b = 0; b < 4; b++) k.boxC(b === 1 ? 'trim' : 'chrome', [-0.09 + b * 0.06, 0.103, 0.09], [0.04, 0.008, 0.025]);
    }));
  }
  /* The patient files: manila folders, open, with a photograph clipped inside. */
  for (const f of ['helen', 'carl', '19']) {
    const a = A[`file-${f}`];
    if (!a) continue;
    const [x, y, z] = local(a);
    k.at(tr(x, y + 0.006, z), () => k.at(ry(a.rotY + rng.range(-0.15, 0.15)), () => {
      k.boxC('wood', [0, 0.002, 0], [0.46, 0.004, 0.33]);
      k.boxC('paper', [0.1, 0.006, 0], [0.2, 0.004, 0.28]);
      k.boxC('interior', [-0.12, 0.006, -0.05], [0.12, 0.004, 0.09]);
      scrawl(k, 0.2, 0.26, 0.0082, rng, 11);
    }));
  }
  /* The pass reader by the shortcut: a lit slot. */
  const p = A.passReader;
  if (p) {
    const [x, y, z] = local(p);
    k.boxC('metal', [x, y, z - 0.12], [0.14, 0.22, 0.03]);
    k.boxC('dark', [x, y + 0.02, z - 0.1], [0.02, 0.12, 0.01]);
    k.boxC('tube', [x, y + 0.09, z - 0.1], [0.03, 0.015, 0.008]);
  }
}

/** The surface lift (§2): a lift you can read as one at a glance. Frame, floor dial, sill,
    call buttons, and the sign taped over them. */
function liftFront(c: Ctx): void {
  const { k } = c;
  const [lw, lh] = K.liftDoorM;
  const cx = LIFT_CX, z = 0.2;
  /* Architrave and header. */
  for (const s of [-1, 1]) k.boxC('chrome', [cx + s * (lw / 2 + 0.11), lh / 2, z], [0.2, lh, 0.12]);
  k.boxC('chrome', [cx, lh + 0.11, z], [lw + 0.42, 0.22, 0.12]);
  /* The seam between the doors, and their kick plates. */
  k.boxC('dark', [cx, lh / 2, T + 0.048], [0.012, lh, 0.004]);
  for (const s of [-1, 1]) k.boxC('metal', [cx + s * lw / 4, 0.18, T + 0.048], [lw / 2 - 0.06, 0.3, 0.004]);
  /* The sill on the floor. */
  k.boxC('chrome', [cx, 0.004, 0.32], [lw + 0.2, 0.008, 0.22]);
  for (let i = 0; i < 9; i++) k.boxC('dark', [cx - lw / 2 + 0.1 + i * (lw - 0.2) / 8, 0.009, 0.32], [0.01, 0.002, 0.2]);
  /* The floor dial: a half disc over the header, its needle stopped at B2. */
  k.at(tr(cx, lh + 0.24, z + 0.07), () => {
    k.extrude('trim', Array.from({ length: 13 }, (_, i) => { const a = Math.PI * (i / 12); return [Math.cos(a) * 0.26, Math.sin(a) * 0.26] as const; }), 0, 0.02);
    for (let i = 0; i <= 4; i++) {
      const a = Math.PI * (1 - i / 4);
      k.beam('dark', [Math.cos(a) * 0.19, Math.sin(a) * 0.19, 0.022], [Math.cos(a) * 0.245, Math.sin(a) * 0.245, 0.022], 0.012, 0.004, [0, 0, 1]);
    }
    const a = Math.PI * 0.9;
    k.beam('dark', [0, 0, 0.024], [Math.cos(a) * 0.22, Math.sin(a) * 0.22, 0.024], 0.014, 0.004, [0, 0, 1]);
  });
  letters(c, 'B2', cx - 0.42, lh + 0.3, z + 0.08, 0, 0.06);
  letters(c, 'G', cx + 0.3, lh + 0.3, z + 0.08, 0, 0.06);
  letters(c, 'SURFACE LIFT', 5.85, 1.95, T + 0.005, 0, 0.06);
  /* The call panel: up and down, and a hand-written sign. */
  k.boxC('chrome', [6.2, 1.25, 0.18], [0.16, 0.34, 0.03]);
  k.cyl('trim', [6.2, 1.33, 0.195], [6.2, 1.33, 0.215], 0.035, 0.035, 12, true);
  k.cyl('dark', [6.2, 1.17, 0.195], [6.2, 1.17, 0.215], 0.035, 0.035, 12, true);
  k.boxC('paper', [6.2, 1.55, 0.172], [0.3, 0.16, 0.003]);
  letters(c, 'OUT OF ORDER', 6.08, 1.56, 0.175, 0, 0.022);
}

type Kind = keyof typeof ID.footprints;


/** One dressing prop in its local frame: back against the wall at z = -depth/2, front +z. */
function dressProp(c: Ctx, kind: Kind, w: number, d: number): void {
  const { k, rng } = c;
  const back = -d / 2;
  switch (kind) {
    case 'trolley': {
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
        k.cyl('metal', [sx * (w / 2 - 0.04), 0.06, sz * (d / 2 - 0.04)], [sx * (w / 2 - 0.04), 0.9, sz * (d / 2 - 0.04)], 0.012, 0.012, 6, false);
        k.cyl('dark', [sx * (w / 2 - 0.04) - 0.02, 0.035, sz * (d / 2 - 0.04)], [sx * (w / 2 - 0.04) + 0.02, 0.035, sz * (d / 2 - 0.04)], 0.035, 0.035, 8, true);
      }
      for (const y of [0.3, 0.88]) k.boxC('chrome', [0, y, 0], [w - 0.04, 0.02, d - 0.04]);
      for (let i = 0; i < 3; i++) { const x = -w / 3 + i * w / 3; k.cyl('glass', [x, 0.89, rng.range(-0.1, 0.1)], [x, 0.89 + rng.range(0.08, 0.16), rng.range(-0.1, 0.1)], 0.03, 0.028, 8, true); }
      k.boxC('metal', [0.15, 0.32, 0], [0.3, 0.02, 0.22]);
      k.col([0, 0.46, 0], [w / 2, 0.46, d / 2], 'metal');
      break;
    }
    case 'bin':
      k.cyl('metal', [0, 0, 0], [0, 0.45, 0], 0.16, 0.18, 12, false);
      for (let i = 0; i < 3; i++) k.sphere('paper', [rng.range(-0.06, 0.06), 0.42 + i * 0.03, rng.range(-0.06, 0.06)], 0.045, 6, 4);
      k.col([0, 0.23, 0], [0.18, 0.23, 0.18], 'metal');
      break;
    case 'boxes': {
      let y = 0;
      const n = 1 + Math.floor(rng.range(0, 3));
      for (let i = 0; i < n; i++) {
        const bw = w * rng.range(0.7, 0.95), bh = rng.range(0.25, 0.4), bd = d * rng.range(0.75, 0.95);
        k.at(tr(rng.range(-0.05, 0.05), y, rng.range(-0.04, 0.04)), () => k.at(ry(rng.range(-0.2, 0.2)), () => {
          k.boxC('wood', [0, bh / 2, 0], [bw, bh, bd]);
          k.boxC('paper', [0, bh + 0.001, 0], [bw + 0.002, 0.002, 0.06]);
        }));
        y += bh;
      }
      k.col([0, y / 2, 0], [w / 2, y / 2, d / 2], 'wood');
      break;
    }
    case 'extinguisher':
      k.boxC('dark', [0, 0.75, back + 0.01], [0.12, 0.05, 0.02]);
      k.cyl('rust', [0, 0.25, back + 0.09], [0, 0.78, back + 0.09], 0.075, 0.075, 12, true);
      k.cyl('dark', [0, 0.78, back + 0.09], [0, 0.86, back + 0.09], 0.025, 0.02, 8, true);
      k.beam('dark', [0, 0.84, back + 0.09], [0.08, 0.6, back + 0.14], 0.012, 0.012);
      k.boxC('paper', [0, 0.5, back + 0.166], [0.07, 0.1, 0.002]);
      break;
    case 'notice': {
      k.boxC('wood', [0, 1.5, back + 0.015], [w, 0.7, 0.03]);
      k.boxC('board', [0, 1.5, back + 0.031], [w - 0.06, 0.64, 0.002]);
      const n = 3 + Math.floor(rng.range(0, 4));
      for (let i = 0; i < n; i++) {
        const px = rng.range(-w / 2 + 0.12, w / 2 - 0.12), py = rng.range(1.3, 1.7);
        k.at(tr(px, py, back + 0.034), () => k.at(rz(rng.range(-0.2, 0.2)), () => k.at(rx(Math.PI / 2), () => {
          k.boxC('paper', [0, 0, 0], [0.15, 0.002, 0.2]);
          scrawl(k, 0.15, 0.2, -0.0012, rng, 7);
        })));
        k.sphere('bulbRed', [px, py + 0.09, back + 0.037], 0.006, 4, 3);
      }
      break;
    }
    case 'poster':
      k.at(tr(0, 1.55, back + 0.004), () => k.at(rx(Math.PI / 2), () => {
        k.boxC('paper', [0, 0, 0], [w, 0.003, 0.8]);
        k.boxC('dark', [0, -0.002, -0.28], [w - 0.1, 0.001, 0.06]);
        scrawl(k, w - 0.1, 0.5, -0.0022, rng, 8);
      }));
      break;
    case 'stool':
      k.cyl('seat', [0, 0.6, 0], [0, 0.65, 0], 0.17, 0.17, 12, true);
      for (let i = 0; i < 3; i++) { const a = (i / 3) * Math.PI * 2; k.beam('metal', [Math.cos(a) * 0.17, 0, Math.sin(a) * 0.17], [Math.cos(a) * 0.08, 0.6, Math.sin(a) * 0.08], 0.018, 0.018); }
      k.col([0, 0.32, 0], [0.18, 0.32, 0.18], 'metal');
      break;
    case 'iv':
      for (let i = 0; i < 5; i++) { const a = (i / 5) * Math.PI * 2; k.beam('metal', [0, 0.06, 0], [Math.cos(a) * 0.24, 0.04, Math.sin(a) * 0.24], 0.016, 0.016); }
      k.cyl('chrome', [0, 0.06, 0], [0, K.ivStand.heightM, 0], K.ivStand.radiusM, K.ivStand.radiusM, 6, false);
      k.beam('chrome', [-0.14, K.ivStand.heightM, 0], [0.14, K.ivStand.heightM, 0], 0.01, 0.01);
      k.boxC('glass', [0.12, K.ivStand.heightM - 0.13, 0], [0.09, 0.2, 0.03]);
      k.beam('trim', [0.12, K.ivStand.heightM - 0.23, 0], [0.04, 0.9, 0.12], 0.004, 0.004);
      k.col([0, 0.9, 0], [0.06, 0.9, 0.06], 'metal');
      break;
    case 'sink':
      k.boxC('tile', [0, 0.84, 0], [w, 0.12, d]);
      k.boxC('dark', [0, 0.9, 0.02], [w - 0.14, 0.02, d - 0.16]);
      k.cyl('chrome', [0, 0.84, back + 0.06], [0, 1.08, back + 0.06], 0.015, 0.015, 6, false);
      k.beam('chrome', [0, 1.08, back + 0.06], [0, 1.05, back + 0.2], 0.014, 0.014);
      k.cyl('metal', [0, 0, back + 0.1], [0, 0.78, back + 0.1], 0.03, 0.03, 6, false);
      k.boxC('chrome', [0, 1.5, back + 0.01], [0.45, 0.55, 0.01]);
      k.col([0, 0.45, 0], [w / 2, 0.45, d / 2], 'concrete');
      break;
    case 'coat':
      k.cyl('wood', [0, 0, 0], [0, 1.75, 0], 0.02, 0.02, 6, false);
      for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI * 2; k.beam('wood', [0, 0.02, 0], [Math.cos(a) * 0.22, 0.02, Math.sin(a) * 0.22], 0.025, 0.02); k.beam('wood', [0, 1.65, 0], [Math.cos(a) * 0.14, 1.72, Math.sin(a) * 0.14], 0.012, 0.012); }
      k.boxC(rng.next() > 0.5 ? 'linen' : 'fabric', [0.1, 1.25, 0.05], [0.32, 0.8, 0.12]);
      k.col([0, 0.88, 0], [0.12, 0.88, 0.12], 'wood');
      break;
    case 'chairs':
      k.beam('metal', [-w / 2 + 0.1, 0.42, 0], [w / 2 - 0.1, 0.42, 0], 0.05, 0.03);
      for (let i = 0; i < 3; i++) chairProp(c, -w / 3 + i * w / 3, 0, Math.PI);
      k.col([0, 0.45, 0], [w / 2, 0.45, d / 2], 'wood');
      break;
    case 'crate':
      k.boxC('wood', [0, 0.32, 0], [w, 0.64, d]);
      for (const y of [0.12, 0.32, 0.52]) k.boxC('board', [0, y, d / 2 + 0.003], [w - 0.02, 0.05, 0.006]);
      letters(c, 'B-2', -0.12, 0.38, d / 2 + 0.008, 0, 0.06);
      k.col([0, 0.32, 0], [w / 2, 0.32, d / 2], 'wood');
      break;
    case 'screen':
      for (let i = 0; i < 3; i++) {
        const x0 = -w / 2 + i * w / 3;
        k.at(tr(x0 + w / 6, 0, (i - 1) * 0.08), () => k.at(ry((i - 1) * 0.35), () => {
          for (const sx of [-1, 1]) k.cyl('metal', [sx * (w / 6 - 0.02), 0, 0], [sx * (w / 6 - 0.02), 1.7, 0], 0.012, 0.012, 6, false);
          k.boxC('linen', [0, 1.0, 0], [w / 3 - 0.06, 1.2, 0.01]);
        }));
      }
      k.col([0, 0.85, 0], [w / 2, 0.85, d / 2], 'metal');
      break;
    case 'bedside':
      k.boxC('metal', [0, 0.36, 0], [w, 0.72, d]);
      k.boxC('dark', [0, 0.6, d / 2 + 0.003], [0.16, 0.02, 0.006]);
      k.cyl('glass', [0.08, 0.72, 0], [0.08, 0.82, 0], 0.03, 0.028, 8, true);
      k.col([0, 0.36, 0], [w / 2, 0.36, d / 2], 'metal');
      break;
    case 'plant':
      k.cyl('rust', [0, 0, 0], [0, 0.38, 0], 0.15, 0.19, 12, true);
      k.cyl('dark', [0, 0.36, 0], [0, 0.37, 0], 0.17, 0.17, 12, true);
      for (let i = 0; i < 6; i++) { const a = rng.range(0, Math.PI * 2), h = rng.range(0.4, 0.9); k.beam('dark', [0, 0.37, 0], [Math.cos(a) * 0.2, 0.37 + h, Math.sin(a) * 0.2], 0.008, 0.008); }
      k.col([0, 0.2, 0], [0.19, 0.2, 0.19], 'concrete');
      break;
    case 'cabinet': cabinet(c, 0, 0, Math.PI, 1.3); break;
    case 'shelf': shelf(c, 0, 0, 0); break;
    case 'locker':
      k.boxC('metal', [0, 0.9, 0], [w, 1.8, d]);
      k.boxC('dark', [0, 0.9, d / 2 + 0.002], [0.004, 1.7, 0.004]);
      for (let i = 0; i < 5; i++) k.boxC('dark', [0, 1.55 - i * 0.03, d / 2 + 0.003], [w - 0.14, 0.012, 0.004]);
      k.col([0, 0.9, 0], [w / 2, 0.9, d / 2], 'metal');
      break;
    case 'drum':
      k.cyl('rust', [0, 0, 0], [0, 0.88, 0], 0.29, 0.29, 12, true);
      for (const y of [0.3, 0.6]) k.cyl('dark', [0, y, 0], [0, y + 0.02, 0], 0.295, 0.295, 12, false);
      k.col([0, 0.44, 0], [0.29, 0.44, 0.29], 'metal');
      break;
    case 'wheelchair':
      k.boxC('seat', [0, 0.5, 0], [0.46, 0.05, 0.44]);
      k.boxC('seat', [0, 0.78, -0.2], [0.46, 0.5, 0.04]);
      for (const sx of [-1, 1]) {
        k.at(tr(sx * 0.27, 0.3, -0.05), () => k.at(rz(Math.PI / 2), () => k.cyl('metal', [0, -0.012, 0], [0, 0.012, 0], 0.3, 0.3, 16, false)));
        k.cyl('dark', [sx * 0.2, 0.06, 0.25], [sx * 0.2 + 0.001, 0.06, 0.25], 0.06, 0.06, 8, true);
      }
      k.col([0, 0.45, 0], [0.33, 0.45, 0.35], 'metal');
      break;
    case 'table':
      desk(c, 0, 0, 0, 'wood');
      k.boxC('board', [-0.3, K.desk.h + 0.02, 0], [0.24, 0.04, 0.32]);
      k.boxC('paper', [0.2, K.desk.h + 0.002, 0.05], [0.21, 0.003, 0.29]);
      k.cyl('trim', [0.45, K.desk.h, -0.15], [0.45, K.desk.h + 0.09, -0.15], 0.04, 0.04, 10, true);
      break;
    case 'bench':
      k.boxC('tile', [0, 0.45, 0], [w, 0.9, d]);
      for (let i = 0; i < 4; i++) { const x = -w / 2 + 0.25 + i * (w - 0.5) / 3; k.cyl('glass', [x, 0.9, rng.range(-0.15, 0.15)], [x, 0.9 + rng.range(0.1, 0.25), rng.range(-0.15, 0.15)], 0.035, 0.03, 8, true); }
      k.boxC('metal', [w / 2 - 0.3, 0.95, 0], [0.3, 0.1, 0.3]); // a microscope's box
      k.col([0, 0.45, 0], [w / 2, 0.45, d / 2], 'concrete');
      break;
  }
}

/** Floor clutter: papers, a fallen ceiling tile, cable (no colliders; under the feet). */
function clutter(c: Ctx, rect: RoomRect, n: number): void {
  const { k, rng } = c;
  const [x0, z0, x1, z1] = rect;
  for (let i = 0; i < n; i++) {
    const x = rng.range(x0 + 0.4, x1 - 0.4), z = rng.range(z0 + 0.4, z1 - 0.4), r = rng.range(0, Math.PI * 2);
    const roll = rng.next();
    k.at(tr(x, 0.003, z), () => k.at(ry(r), () => {
      if (roll < 0.55) for (let s = 0; s < 3; s++) k.at(tr(rng.range(-0.25, 0.25), s * 0.002, rng.range(-0.25, 0.25)), () => k.at(ry(rng.range(-1, 1)), () => k.boxC('paper', [0, 0, 0], [0.21, 0.002, 0.29])));
      else if (roll < 0.8) k.at(rx(0.12), () => k.boxC('plaster', [0, 0.04, 0], [0.6, 0.02, 0.6]));
      else { for (let s = 0; s < 8; s++) { const a0 = (s / 8) * Math.PI * 2, a1 = ((s + 1) / 8) * Math.PI * 2; k.beam('dark', [Math.cos(a0) * 0.2, 0.01, Math.sin(a0) * 0.2], [Math.cos(a1) * 0.2, 0.01, Math.sin(a1) * 0.2], 0.014, 0.014); } }
    }));
  }
}

/** Along every wall of each dressed room: props from its list, never in a doorway, never over
    anything Maren must reach, never through furniture already there. */
function dress(c: Ctx, doors: ReadonlyArray<{ a: string; b: string; at: readonly [number, number] }>): void {
  const { k, rng } = c;
  const anchors = Object.values(k.anchors).map(local);
  const blockers = (): Array<[number, number, number, number]> => k.colliders
    .filter((b) => b.center[1] + b.halfExtents[1] > 0.05 && b.center[1] - b.halfExtents[1] < 2.2)
    .map((b) => {
      const cx = b.center[0] - O[0], cz = b.center[2] - O[2];
      const q = Math.abs(Math.sin(b.rotY)), cq = Math.abs(Math.cos(b.rotY));
      const hx = b.halfExtents[0] * cq + b.halfExtents[2] * q, hz = b.halfExtents[0] * q + b.halfExtents[2] * cq;
      return [cx - hx, cz - hz, cx + hx, cz + hz];
    });
  for (const [room, kinds] of Object.entries(ID.rooms)) {
    const def = FACILITY_ROOMS[room];
    if (!def) continue;
    const [x0, z0, x1, z1] = def.rect;
    const roomDoors = doors.filter((d) => d.a === room || d.b === room).map((d) => d.at);
    if (room === 'lift') roomDoors.push([LIFT_CX, 0]); // the lift's doors are a doorway too
    const walls: Array<{ along: 'x' | 'z'; line: number; from: number; to: number; rotY: number; inward: 1 | -1 }> = [
      { along: 'x', line: z0, from: x0, to: x1, rotY: 0, inward: 1 },
      { along: 'x', line: z1, from: x0, to: x1, rotY: Math.PI, inward: -1 },
      { along: 'z', line: x0, from: z0, to: z1, rotY: Math.PI / 2, inward: 1 },
      { along: 'z', line: x1, from: z0, to: z1, rotY: -Math.PI / 2, inward: -1 },
    ];
    for (const wl of walls) {
      let s = wl.from + T + ID.wallMarginM;
      while (s < wl.to - T - ID.wallMarginM) {
        const kind = kinds[Math.floor(rng.range(0, kinds.length))] as Kind;
        const [fw, fd] = ID.footprints[kind];
        const mid = s + fw / 2;
        if (mid + fw / 2 > wl.to - T - ID.wallMarginM) break;
        const off = wl.line + wl.inward * (T + 0.04 + fd / 2);
        const [px, pz] = wl.along === 'x' ? [mid, off] : [off, mid];
        const [hx, hz] = wl.along === 'x' ? [fw / 2, fd / 2] : [fd / 2, fw / 2];
        const wallOnly = (ID.wallOnly as readonly string[]).includes(kind);
        const m = ID.colliderMarginM;
        const clear =
          rng.next() > ID.skip &&
          roomDoors.every((d) => Math.hypot(d[0] - px, d[1] - pz) > ID.doorClearM + fw / 2) &&
          anchors.every((a) => Math.hypot(a[0] - px, a[2] - pz) > ID.anchorClearM + Math.max(hx, hz)) &&
          (wallOnly || blockers().every((b) => px + hx + m < b[0] || px - hx - m > b[2] || pz + hz + m < b[1] || pz - hz - m > b[3]));
        if (clear) {
          k.at(tr(px, 0, pz), () => k.at(ry(wl.rotY), () => dressProp(c, kind, fw, fd)));
          s += fw + rng.range(ID.gapM[0], ID.gapM[1]);
        } else s += 0.3;
      }
    }
    clutter(c, def.rect, Math.round(((x1 - x0) * (z1 - z0)) / 10 * ID.clutterPer10M2));
  }
}
