/* The Shadow Walkers' navigation mesh (§10 "recast-navigation-js navmesh per zone ... Steering
   for Shadow Walkers"; §11 "Wander (dark navmesh cells only)").

   Built with Recast from the Ridge terrain, sampled on a regular grid over a region (by default
   the 700 x 700 m around the grounds), plus the buildings as solid boxes. The result is a tiled
   Detour mesh, pruned to the polygons connected to the region's seed point, so roofs and
   isolated pockets never receive a Walker.

   Every polygon is classified dark or lit against the static light sources (lamps: position and
   radius). Dark polygons carry FLAG_DARK; queries with the dark filter never leave them, which
   is how Wander keeps to unlit space. The flashlight is dynamic and is handled by the AI, not
   here.

   Random points come from our own PCG32 stream (polygon chosen by area, point uniform in the
   polygon), not from Detour's internal generator, so a run is reproducible from the world seed.
   The built mesh exports to bytes (Detour's own format), for the OPFS generator cache. */

import { Detour, exportNavMesh, importNavMesh, init as initRecast, NavMesh, NavMeshQuery, QueryFilter } from '@recast-navigation/core';
import { generateTiledNavMesh } from '@recast-navigation/generators';
import type { Pcg32 } from '../../core/rng';
import type { Heightfield } from '../../gen/terrain';
import { heightAt } from '../../gen/terrain';
import { WALKER_NAV, WALKER_NAV_BUILD, WALKER_NAV_TILE_M } from '../../core/tuning';

const N = { ...WALKER_NAV, ...WALKER_NAV_BUILD, tileM: WALKER_NAV_TILE_M };

export const VERSION = 1;

export interface XYZ { x: number; y: number; z: number }

/** A static obstacle (a building) as an oriented box: rotation about +y, in radians. */
export interface ObstacleBox {
  center: readonly [number, number, number];
  halfExtents: readonly [number, number, number];
  rotY: number;
}

/** A light that makes its surroundings unsafe for Walkers: a sphere of light. */
export interface LightSource { x: number; y: number; z: number; radius: number }

/** The square of terrain the mesh covers, in metres. */
export interface NavRegion { centerX: number; centerZ: number; sizeM: number }

export const FLAG_WALK = 1;
export const FLAG_DARK = 2;

/** Recast and Detour run in WebAssembly; this loads it once (the compat build inlines the wasm). */
let ready: Promise<void> | null = null;
export function initNavigation(): Promise<void> {
  ready ??= initRecast();
  return ready;
}

/** Terrain as triangles, sampled every stepM over the region. */
export function terrainTriangles(field: Heightfield, region: NavRegion, stepM: number): { positions: Float32Array; indices: Uint32Array } {
  const cells = Math.round(region.sizeM / stepM);
  const side = cells + 1;
  const x0 = region.centerX - region.sizeM / 2, z0 = region.centerZ - region.sizeM / 2;
  const positions = new Float32Array(side * side * 3);
  for (let j = 0; j < side; j++) for (let i = 0; i < side; i++) {
    const x = x0 + i * stepM, z = z0 + j * stepM;
    positions.set([x, heightAt(field, x, z), z], (j * side + i) * 3);
  }
  const indices = new Uint32Array(cells * cells * 6);
  let k = 0;
  for (let j = 0; j < cells; j++) for (let i = 0; i < cells; i++) {
    const a = j * side + i, b = a + 1, c = a + side, d = c + 1;
    /* Counter-clockwise seen from above (+y), which Recast treats as the walkable side. */
    indices[k++] = a; indices[k++] = c; indices[k++] = b;
    indices[k++] = b; indices[k++] = c; indices[k++] = d;
  }
  return { positions, indices };
}

/** Boxes as closed triangle meshes (12 triangles each). */
export function boxTriangles(boxes: readonly ObstacleBox[]): { positions: Float32Array; indices: Uint32Array } {
  const positions = new Float32Array(boxes.length * 8 * 3);
  const indices = new Uint32Array(boxes.length * 36);
  const faces = [0, 2, 1, 1, 2, 3, 4, 5, 6, 5, 7, 6, 0, 1, 4, 1, 5, 4, 2, 6, 3, 3, 6, 7, 0, 4, 2, 2, 4, 6, 1, 3, 5, 3, 7, 5];
  boxes.forEach((b, n) => {
    const c = Math.cos(b.rotY), s = Math.sin(b.rotY);
    for (let v = 0; v < 8; v++) {
      const lx = (v & 1 ? 1 : -1) * b.halfExtents[0];
      const ly = (v & 4 ? 1 : -1) * b.halfExtents[1];
      const lz = (v & 2 ? 1 : -1) * b.halfExtents[2];
      /* Rotation about +y (three.js convention): x' = x cos + z sin, z' = -x sin + z cos. */
      positions.set([b.center[0] + lx * c + lz * s, b.center[1] + ly, b.center[2] - lx * s + lz * c], (n * 8 + v) * 3);
    }
    faces.forEach((f, i) => { indices[n * 36 + i] = n * 8 + f; });
  });
  return { positions, indices };
}

/** True when p lies inside any light's sphere. */
export function litBy(lights: readonly LightSource[], p: XYZ): boolean {
  for (const l of lights) if ((p.x - l.x) ** 2 + (p.y - l.y) ** 2 + (p.z - l.z) ** 2 < l.radius * l.radius) return true;
  return false;
}

interface Poly {
  ref: number;
  /** x, y, z per vertex. */
  verts: Float64Array;
  area: number;
  cx: number; cy: number; cz: number;
}

export interface NavBuildReport {
  buildMs: number;
  extractMs: number;
  inputTriangles: number;
  tiles: number;
  polygons: number;
  /** Polygons reachable from the seed (the rest are pruned). */
  connected: number;
  areaM2: number;
}

export interface NavBuildOptions {
  region?: NavRegion;
  boxes?: readonly ObstacleBox[];
  /** Terrain sampling step in metres. */
  stepM?: number;
  /** A point on the main walkable ground; everything not connected to it is pruned. */
  seed?: readonly [number, number];
  /** Overrides of the WALKER_NAV build values (measurements and tests). */
  tuning?: Partial<Record<'cellM' | 'cellHeightM' | 'tileM' | 'maxEdgeM' | 'detailSampleCells' | 'detailMaxErrorCells' | 'maxSlopeDeg', number>>;
}

export class WalkerNavMesh {
  readonly query: NavMeshQuery;
  private readonly polys: Poly[] = [];
  private readonly byRef = new Map<number, Poly>();
  private readonly darkFilter = new QueryFilter();
  private readonly anyFilter = new QueryFilter();
  private dark: Poly[] = [];
  private darkCum = new Float64Array(0);
  private litCount = 0;
  private readonly halfExtents = { x: N.queryHalfExtentM, y: N.queryHalfHeightM, z: N.queryHalfExtentM };

  private constructor(readonly navMesh: NavMesh, readonly report: NavBuildReport, seed: readonly [number, number] | null) {
    this.query = new NavMeshQuery(navMesh, { maxNodes: N.maxSearchNodes });
    this.darkFilter.includeFlags = FLAG_DARK;
    this.darkFilter.excludeFlags = 0;
    this.anyFilter.includeFlags = FLAG_WALK;
    this.anyFilter.excludeFlags = 0;
    const t0 = performance.now();
    if (seed) this.prune(seed);
    this.extract();
    this.report.extractMs = performance.now() - t0;
    this.report.connected = this.polys.length;
    this.report.areaM2 = this.polys.reduce((a, p) => a + p.area, 0);
    this.classify([]);
  }

  /** Builds the mesh from the terrain (and buildings). Call initNavigation() first. */
  static build(field: Heightfield, opts: NavBuildOptions = {}): WalkerNavMesh {
    const region = opts.region ?? { centerX: N.region.centerX, centerZ: N.region.centerZ, sizeM: N.region.sizeM };
    const t0 = performance.now();
    const ground = terrainTriangles(field, region, opts.stepM ?? N.terrainStepM);
    const boxes = boxTriangles(opts.boxes ?? []);
    const nv = ground.positions.length / 3;
    const positions = new Float32Array(ground.positions.length + boxes.positions.length);
    positions.set(ground.positions);
    positions.set(boxes.positions, ground.positions.length);
    const indices = new Uint32Array(ground.indices.length + boxes.indices.length);
    indices.set(ground.indices);
    for (let i = 0; i < boxes.indices.length; i++) indices[ground.indices.length + i] = (boxes.indices[i] as number) + nv;
    const T = { ...N, ...opts.tuning };
    const cs = T.cellM, ch = T.cellHeightM;
    const result = generateTiledNavMesh(positions, indices, {
      cs, ch,
      tileSize: Math.round(T.tileM / cs),
      walkableSlopeAngle: T.maxSlopeDeg,
      walkableHeight: Math.ceil(N.clearanceM / ch),
      walkableClimb: Math.floor(N.climbM / ch),
      walkableRadius: Math.ceil(N.radiusM / cs),
      maxEdgeLen: Math.round(T.maxEdgeM / cs),
      maxSimplificationError: N.maxSimplificationError,
      minRegionArea: N.minRegionCells,
      mergeRegionArea: N.mergeRegionCells,
      maxVertsPerPoly: 6, // Detour's DT_VERTS_PER_POLYGON, its maximum
      detailSampleDist: T.detailSampleCells,
      detailSampleMaxError: T.detailMaxErrorCells,
    });
    if (!result.success) throw new Error(`WalkerNavMesh.build: ${result.error}`);
    const buildMs = performance.now() - t0;
    let tiles = 0, polygons = 0;
    for (let t = 0; t < result.navMesh.getMaxTiles(); t++) {
      const h = result.navMesh.getTile(t).header();
      if (h) { tiles++; polygons += h.polyCount(); }
    }
    const seed = opts.seed ?? N.seed;
    return new WalkerNavMesh(result.navMesh, {
      buildMs, extractMs: 0, inputTriangles: indices.length / 3, tiles, polygons, connected: 0, areaM2: 0,
    }, seed);
  }

  /** Rebuilds the mesh from bytes written by toBytes() (already pruned). */
  static fromBytes(bytes: Uint8Array): WalkerNavMesh {
    const t0 = performance.now();
    const { navMesh } = importNavMesh(bytes);
    let tiles = 0, polygons = 0;
    for (let t = 0; t < navMesh.getMaxTiles(); t++) {
      const h = navMesh.getTile(t).header();
      if (h) { tiles++; polygons += h.polyCount(); }
    }
    return new WalkerNavMesh(navMesh, { buildMs: performance.now() - t0, extractMs: 0, inputTriangles: 0, tiles, polygons, connected: 0, areaM2: 0 }, null);
  }

  /** Detour's serialised mesh, for the generator cache. */
  toBytes(): Uint8Array {
    return exportNavMesh(this.navMesh);
  }

  get polygonCount(): number { return this.polys.length; }
  get darkCount(): number { return this.dark.length; }
  get litPolygonCount(): number { return this.litCount; }

  private prune(seed: readonly [number, number]): void {
    const start = this.query.findNearestPoly({ x: seed[0], y: N.seedSearchY, z: seed[1] }, { halfExtents: { x: N.queryHalfExtentM, y: N.seedSearchY, z: N.queryHalfExtentM } });
    if (!start.success || !start.nearestRef) throw new Error('WalkerNavMesh: no polygon at the seed point');
    /* Breadth-first over Detour's links from the seed; every polygon not reached is disabled. */
    const visited = new Set<number>([start.nearestRef]);
    const open = [start.nearestRef];
    while (open.length) {
      const ref = open.pop() as number;
      const { poly, tile } = this.navMesh.getTileAndPolyByRefUnsafe(ref);
      for (let i = poly.firstLink(); i !== Detour.DT_NULL_LINK; i = tile.links(i).next()) {
        const nei = tile.links(i).ref();
        if (nei && !visited.has(nei)) { visited.add(nei); open.push(nei); }
      }
    }
    this.forEachPolyRef((ref) => { if (!visited.has(ref)) this.navMesh.setPolyFlags(ref, 0); });
  }

  private forEachPolyRef(fn: (ref: number, tileIndex: number, polyIndex: number) => void): void {
    for (let t = 0; t < this.navMesh.getMaxTiles(); t++) {
      const tile = this.navMesh.getTile(t);
      const h = tile.header();
      if (!h) continue;
      const base = this.navMesh.getPolyRefBase(tile);
      for (let i = 0; i < h.polyCount(); i++) fn(base + i, t, i);
    }
  }

  /** Copies every enabled polygon's vertices out of the wasm heap once. */
  private extract(): void {
    for (let t = 0; t < this.navMesh.getMaxTiles(); t++) {
      const tile = this.navMesh.getTile(t);
      const h = tile.header();
      if (!h) continue;
      const base = this.navMesh.getPolyRefBase(tile);
      for (let i = 0; i < h.polyCount(); i++) {
        const poly = tile.polys(i);
        if (poly.flags() === 0 || poly.getType() !== 0) continue;
        const n = poly.vertCount();
        const verts = new Float64Array(n * 3);
        for (let v = 0; v < n; v++) {
          const vi = poly.verts(v);
          verts[v * 3] = tile.verts(vi * 3);
          verts[v * 3 + 1] = tile.verts(vi * 3 + 1);
          verts[v * 3 + 2] = tile.verts(vi * 3 + 2);
        }
        let area = 0, cx = 0, cy = 0, cz = 0;
        for (let v = 0; v < n; v++) {
          cx += verts[v * 3] as number; cy += verts[v * 3 + 1] as number; cz += verts[v * 3 + 2] as number;
        }
        for (let v = 1; v + 1 < n; v++) area += triArea(verts, 0, v, v + 1);
        const p: Poly = { ref: base + i, verts, area, cx: cx / n, cy: cy / n, cz: cz / n };
        this.polys.push(p);
        this.byRef.set(p.ref, p);
      }
    }
  }

  /** Marks every polygon dark or lit against the lights. A polygon is lit when any part of it
      is inside a light's sphere, so a point anywhere in a dark polygon is outside every light. */
  classify(lights: readonly LightSource[]): { dark: number; lit: number } {
    const dark: Poly[] = [];
    this.litCount = 0;
    for (const p of this.polys) {
      let lit = false;
      for (const l of lights) {
        const dxz = distanceToPolyXZ(p.verts, l.x, l.z);
        const dy = Math.max(0, Math.abs(l.y - p.cy) - polyHeightSpan(p.verts) / 2);
        if (dxz * dxz + dy * dy < l.radius * l.radius) { lit = true; break; }
      }
      this.navMesh.setPolyFlags(p.ref, lit ? FLAG_WALK : FLAG_WALK | FLAG_DARK);
      if (lit) this.litCount++; else dark.push(p);
    }
    this.dark = dark;
    this.darkCum = new Float64Array(dark.length);
    let acc = 0;
    dark.forEach((p, i) => { acc += p.area; this.darkCum[i] = acc; });
    return { dark: dark.length, lit: this.litCount };
  }

  isDarkRef(ref: number): boolean {
    return (this.navMesh.getPolyFlags(ref).flags & FLAG_DARK) !== 0;
  }

  /** The nearest enabled polygon and the closest point on it, or null when none is near. */
  closestPoint(p: XYZ, darkOnly = false): { ref: number; point: XYZ; dark: boolean } | null {
    const r = this.query.findClosestPoint(p, { filter: darkOnly ? this.darkFilter : this.anyFilter, halfExtents: this.halfExtents });
    if (!r.success || !r.polyRef) return null;
    return { ref: r.polyRef, point: { x: r.point.x, y: r.point.y, z: r.point.z }, dark: this.isDarkRef(r.polyRef) };
  }

  /** Ground height of the mesh under (x, z) near height y, or null off the mesh. */
  heightAt(x: number, y: number, z: number): number | null {
    const c = this.closestPoint({ x, y, z });
    return c ? c.point.y : null;
  }

  /** A straight path (corner points) between two points; darkOnly keeps it on dark polygons. */
  path(from: XYZ, to: XYZ, darkOnly: boolean): XYZ[] {
    const r = this.query.computePath(from, to, {
      filter: darkOnly ? this.darkFilter : this.anyFilter, halfExtents: this.halfExtents,
      maxPathPolys: N.maxPathPolys, maxStraightPathPoints: N.maxPathPoints,
    });
    if (!r.success) return [];
    return r.path.map((q) => ({ x: q.x, y: q.y, z: q.z }));
  }

  /** A uniformly distributed random point on the dark polygons (by area), optionally within
      [minM, maxM] of a centre (horizontal distance). Null when no candidate is found. */
  randomDarkPoint(rng: Pcg32, opts: { near?: XYZ; minM?: number; maxM?: number; accept?: (p: XYZ) => boolean } = {}): XYZ | null {
    const total = this.darkCum[this.darkCum.length - 1] ?? 0;
    if (total <= 0) return null;
    const candidates = opts.near ? this.darkNear(opts.near, opts.maxM ?? Infinity) : null;
    const pool = candidates ?? this.dark;
    if (pool.length === 0) return null;
    const cum = candidates ? cumulative(candidates) : this.darkCum;
    const sum = cum[cum.length - 1] as number;
    for (let attempt = 0; attempt < N.randomAttempts; attempt++) {
      const p = pool[upperBound(cum, rng.next() * sum)] as Poly;
      const pt = pointInPoly(p.verts, rng);
      if (opts.near) {
        const d = Math.hypot(pt.x - opts.near.x, pt.z - opts.near.z);
        if (d < (opts.minM ?? 0) || d > (opts.maxM ?? Infinity)) continue;
      }
      const h = this.query.getPolyHeight(p.ref, pt);
      if (h.success) pt.y = h.height;
      if (opts.accept && !opts.accept(pt)) continue;
      return pt;
    }
    return null;
  }

  private darkNear(c: XYZ, maxM: number): Poly[] {
    const out: Poly[] = [];
    const reach = maxM + N.tileM;
    for (const p of this.dark) if (Math.abs(p.cx - c.x) < reach && Math.abs(p.cz - c.z) < reach && Math.hypot(p.cx - c.x, p.cz - c.z) < reach) out.push(p);
    return out;
  }

  /** The dark/lit state of the polygon holding a point (for tests and the debug overlay). */
  darkAt(p: XYZ): boolean | null {
    const c = this.closestPoint(p);
    return c ? c.dark : null;
  }

  /** Triangles of every enabled polygon with a dark (1) or lit (0) value per triangle, for the
      debug overlay. Positions are lifted by liftM. */
  debugGeometry(liftM: number): { positions: Float32Array; dark: Uint8Array } {
    let tris = 0;
    for (const p of this.polys) tris += p.verts.length / 3 - 2;
    const positions = new Float32Array(tris * 9);
    const dark = new Uint8Array(tris);
    let k = 0;
    for (const p of this.polys) {
      const d = this.isDarkRef(p.ref) ? 1 : 0;
      const n = p.verts.length / 3;
      for (let v = 1; v + 1 < n; v++) {
        const put = (slot: number, idx: number): void => {
          positions[k * 9 + slot * 3] = p.verts[idx * 3] as number;
          positions[k * 9 + slot * 3 + 1] = (p.verts[idx * 3 + 1] as number) + liftM;
          positions[k * 9 + slot * 3 + 2] = p.verts[idx * 3 + 2] as number;
        };
        put(0, 0); put(1, v + 1); put(2, v);
        dark[k++] = d;
      }
    }
    return { positions, dark };
  }

  /** The enabled polygons' refs (tests). */
  polygonRefs(): number[] { return this.polys.map((p) => p.ref); }
  polygonVerts(ref: number): Float64Array | null { return this.byRef.get(ref)?.verts ?? null; }

  destroy(): void {
    this.query.destroy();
    this.navMesh.destroy();
  }
}

/* ---------- Polygon helpers ---------- */

function triArea(v: Float64Array, a: number, b: number, c: number): number {
  const ax = v[a * 3] as number, az = v[a * 3 + 2] as number;
  const bx = v[b * 3] as number, bz = v[b * 3 + 2] as number;
  const cx = v[c * 3] as number, cz = v[c * 3 + 2] as number;
  return Math.abs((bx - ax) * (cz - az) - (cx - ax) * (bz - az)) / 2;
}

function polyHeightSpan(v: Float64Array): number {
  let lo = Infinity, hi = -Infinity;
  for (let i = 1; i < v.length; i += 3) { lo = Math.min(lo, v[i] as number); hi = Math.max(hi, v[i] as number); }
  return hi - lo;
}

/** Horizontal distance from (x, z) to a convex polygon: 0 inside. */
export function distanceToPolyXZ(v: Float64Array, x: number, z: number): number {
  const n = v.length / 3;
  let inside = true, best = Infinity;
  let sign = 0;
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const ax = v[i * 3] as number, az = v[i * 3 + 2] as number;
    const bx = v[j * 3] as number, bz = v[j * 3 + 2] as number;
    const ex = bx - ax, ez = bz - az;
    const cr = ex * (z - az) - ez * (x - ax);
    if (cr !== 0) {
      const s = Math.sign(cr);
      if (sign === 0) sign = s; else if (s !== sign) inside = false;
    }
    const t = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
    best = Math.min(best, Math.hypot(ax + ex * t - x, az + ez * t - z));
  }
  return inside ? 0 : best;
}

/** A uniform random point in a convex polygon: a fan triangle by area, then barycentric. */
function pointInPoly(v: Float64Array, rng: Pcg32): XYZ {
  const n = v.length / 3;
  let total = 0;
  for (let i = 1; i + 1 < n; i++) total += triArea(v, 0, i, i + 1);
  let pick = rng.next() * total;
  let tri = 1;
  for (; tri + 2 < n; tri++) {
    const a = triArea(v, 0, tri, tri + 1);
    if (pick < a) break;
    pick -= a;
  }
  let r1 = rng.next(), r2 = rng.next();
  if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; }
  const p = (k: number, c: number): number => v[k * 3 + c] as number;
  const at = (c: number): number => p(0, c) + (p(tri, c) - p(0, c)) * r1 + (p(tri + 1, c) - p(0, c)) * r2;
  return { x: at(0), y: at(1), z: at(2) };
}

function cumulative(polys: Poly[]): Float64Array {
  const out = new Float64Array(polys.length);
  let acc = 0;
  polys.forEach((p, i) => { acc += p.area; out[i] = acc; });
  return out;
}

/** First index whose cumulative value exceeds x. */
function upperBound(cum: Float64Array, x: number): number {
  let lo = 0, hi = cum.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if ((cum[mid] as number) > x) hi = mid; else lo = mid + 1;
  }
  return lo;
}
