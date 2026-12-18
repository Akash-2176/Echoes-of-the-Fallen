/* Physics (§10 "Rapier (WASM) character controller"). One Rapier world holds:
     - the Ridge terrain as heightfield colliders, streamed as the 3 x 3 block of 256 m chunks
       around the player (§2 chunks, §12 terrain),
     - static colliders that the building and tree generators hand over as plain lists
       (boxes with a yaw, vertical capsules and cylinders), each with a surface material for
       footstep foley,
     - the player's capsule, moved by Rapier's kinematic character controller.
   It also answers ray queries for interaction, flashlight line of sight and Walker vision.

   Rapier's heightfield is column-major with columns along x (measured in tests/player.test.ts:
   the terrain's row-major-in-z samples must be transposed). Rapier's scene queries only see a
   collider after a world step, so the world is stepped whenever colliders were added or
   removed, before the next query. Nothing here is dynamic: stepping only refreshes the
   broad phase. */

import RAPIER from '@dimforge/rapier3d-compat';
import { Vector3 } from 'three';
import type { System, World } from '../core/ecs';
import { FIXED_DT_S, EYE_HEIGHT_M, PHYSICS_RIG as P, RIDGE_CHUNK_M } from '../core/tuning';
import { CHUNKS_PER_SIDE, HALF, chunkHeights, chunkOf, type Heightfield } from '../gen/terrain';

export const VERSION = 1;

export type SurfaceKind = 'gravel' | 'grass' | 'metal' | 'wood' | 'puddle' | 'linoleum' | 'concrete';

export interface Vec3Like { x: number; y: number; z: number }
export type Triple = readonly [number, number, number];

/** A static box: centre, half extents along its own axes, and a yaw (radians, three.js sense). */
export interface BoxSpec { center: Triple; halfExtents: Triple; rotY?: number; material?: SurfaceKind; tag?: string }
/** A vertical capsule or cylinder: centre, half height of the straight part, radius. */
export interface RoundSpec { center: Triple; halfHeight: number; radius: number; material?: SurfaceKind; tag?: string }

export interface RayHit {
  distance: number;
  point: Vector3;
  normal: Vector3;
  /** Collider handle (stable while the collider exists). */
  handle: number;
  terrain: boolean;
  material: SurfaceKind | null;
  tag: string | null;
}

/* Collision groups (Rapier packs membership << 16 | filter). The player's capsule is in its own
   group so world queries never hit her by accident. */
const GROUP_WORLD = 0x0001;
const GROUP_PLAYER = 0x0002;
const groups = (member: number, filter: number): number => ((member << 16) | filter) >>> 0;
const STATIC_GROUPS = groups(GROUP_WORLD, 0xffff);
const PLAYER_GROUPS = groups(GROUP_PLAYER, 0xffff & ~GROUP_PLAYER);
const QUERY_GROUPS = groups(0xffff, 0xffff & ~GROUP_PLAYER);

let initPromise: Promise<void> | null = null;
/** Loads Rapier's WASM once (the compat build inlines it). */
export function initRapier(): Promise<void> {
  initPromise ??= RAPIER.init();
  return initPromise;
}

interface ColliderInfo { terrain: boolean; material: SurfaceKind | null; tag: string | null }

export class PhysicsWorld {
  readonly world: RAPIER.World;
  private terrain: Heightfield | null = null;
  private readonly chunks = new Map<string, RAPIER.Collider>();
  private readonly info = new Map<number, ColliderInfo>();
  private centreChunk = '';
  private dirty = true;
  private readonly ray = new RAPIER.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: -1, z: 0 });
  /** Measured cost of the last chunk load, for evidence. */
  lastChunkLoadMs = 0;

  /** Call after `await initRapier()`. */
  constructor() {
    this.world = new RAPIER.World({ x: 0, y: -P.gravityMps2, z: 0 });
    this.world.timestep = FIXED_DT_S;
  }

  static async create(): Promise<PhysicsWorld> {
    await initRapier();
    return new PhysicsWorld();
  }

  /* ---------- Terrain streaming ---------- */

  setTerrain(field: Heightfield): void {
    for (const c of this.chunks.values()) this.removeCollider(c);
    this.chunks.clear();
    this.terrain = field;
    this.centreChunk = '';
  }

  /** Keeps the heightfield chunks within PHYSICS_RIG.streamRadiusChunks of (x, z) loaded. */
  streamAround(x: number, z: number): void {
    const field = this.terrain;
    if (!field) return;
    const [cx, cz] = chunkOf(x, z);
    const key = `${cx},${cz}`;
    if (key === this.centreChunk) return;
    this.centreChunk = key;
    const want = new Set<string>();
    const r = P.streamRadiusChunks;
    for (let dz = -r; dz <= r; dz++) for (let dx = -r; dx <= r; dx++) {
      const ix = cx + dx, iz = cz + dz;
      if (ix < 0 || iz < 0 || ix >= CHUNKS_PER_SIDE || iz >= CHUNKS_PER_SIDE) continue;
      want.add(`${ix},${iz}`);
    }
    for (const [k, c] of this.chunks) {
      if (!want.has(k)) { this.removeCollider(c); this.chunks.delete(k); }
    }
    for (const k of want) {
      if (this.chunks.has(k)) continue;
      const [ix, iz] = k.split(',').map(Number) as [number, number];
      this.chunks.set(k, this.loadChunk(field, ix, iz));
    }
  }

  /** Keys ("cx,cz") of the loaded heightfield chunks. */
  loadedChunks(): string[] {
    return [...this.chunks.keys()].sort();
  }

  private loadChunk(field: Heightfield, cx: number, cz: number): RAPIER.Collider {
    const t0 = performance.now();
    const rowMajor = chunkHeights(field, cx, cz);
    const per = RIDGE_CHUNK_M / field.cellM;
    const side = per + 1;
    /* Transpose to Rapier's column-major order (column = x index). */
    const colMajor = new Float32Array(side * side);
    for (let j = 0; j < side; j++) {
      const row = j * side;
      for (let i = 0; i < side; i++) colMajor[i * side + j] = rowMajor[row + i]!;
    }
    const desc = RAPIER.ColliderDesc.heightfield(per, per, colMajor, { x: RIDGE_CHUNK_M, y: 1, z: RIDGE_CHUNK_M }, RAPIER.HeightFieldFlags.FIX_INTERNAL_EDGES)
      .setTranslation(-HALF + (cx + 0.5) * RIDGE_CHUNK_M, 0, -HALF + (cz + 0.5) * RIDGE_CHUNK_M)
      .setCollisionGroups(STATIC_GROUPS);
    const c = this.world.createCollider(desc);
    this.info.set(c.handle, { terrain: true, material: null, tag: 'terrain' });
    this.dirty = true;
    this.lastChunkLoadMs = performance.now() - t0;
    return c;
  }

  /* ---------- Static colliders from the generators ---------- */

  addBoxes(list: readonly BoxSpec[]): number[] {
    return list.map((b) => this.addStatic(
      RAPIER.ColliderDesc.cuboid(b.halfExtents[0], b.halfExtents[1], b.halfExtents[2]), b.center, b.rotY ?? 0, b.material, b.tag,
    ));
  }

  addCapsules(list: readonly RoundSpec[]): number[] {
    return list.map((c) => this.addStatic(RAPIER.ColliderDesc.capsule(c.halfHeight, c.radius), c.center, 0, c.material, c.tag));
  }

  addCylinders(list: readonly RoundSpec[]): number[] {
    return list.map((c) => this.addStatic(RAPIER.ColliderDesc.cylinder(c.halfHeight, c.radius), c.center, 0, c.material, c.tag));
  }

  /** Removes static colliders by the handles add*() returned. */
  removeStatics(handles: readonly number[]): void {
    for (const h of handles) {
      const c = this.world.getCollider(h);
      if (c) this.removeCollider(c);
    }
  }

  private addStatic(desc: RAPIER.ColliderDesc, at: Triple, rotY: number, material: SurfaceKind | undefined, tag: string | undefined): number {
    desc.setTranslation(at[0], at[1], at[2])
      .setRotation({ x: 0, y: Math.sin(rotY / 2), z: 0, w: Math.cos(rotY / 2) })
      .setCollisionGroups(STATIC_GROUPS);
    const c = this.world.createCollider(desc);
    this.info.set(c.handle, { terrain: false, material: material ?? null, tag: tag ?? null });
    this.dirty = true;
    return c.handle;
  }

  private removeCollider(c: RAPIER.Collider): void {
    this.info.delete(c.handle);
    this.world.removeCollider(c, false);
    this.dirty = true;
  }

  colliderCount(): number {
    return this.world.colliders.len();
  }

  /** Refreshes Rapier's query structures if colliders changed since the last query. */
  sync(): void {
    if (!this.dirty) return;
    this.world.step();
    this.dirty = false;
  }

  /* ---------- Queries ---------- */

  /** First solid hit along a ray (dir need not be normalised; maxDist is in metres). The
      player's own capsule is never hit. */
  raycast(origin: Vec3Like, dir: Vec3Like, maxDist: number): RayHit | null {
    this.sync();
    const len = Math.hypot(dir.x, dir.y, dir.z);
    if (len === 0) return null;
    this.ray.origin = { x: origin.x, y: origin.y, z: origin.z };
    this.ray.dir = { x: dir.x / len, y: dir.y / len, z: dir.z / len };
    const hit = this.world.castRayAndGetNormal(this.ray, maxDist, true, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, QUERY_GROUPS);
    if (!hit) return null;
    const d = hit.timeOfImpact;
    const inf = this.info.get(hit.collider.handle);
    return {
      distance: d,
      point: new Vector3(origin.x + this.ray.dir.x * d, origin.y + this.ray.dir.y * d, origin.z + this.ray.dir.z * d),
      normal: new Vector3(hit.normal.x, hit.normal.y, hit.normal.z),
      handle: hit.collider.handle,
      terrain: inf?.terrain ?? false,
      material: inf?.material ?? null,
      tag: inf?.tag ?? null,
    };
  }

  /** True when nothing solid lies between a and b, ignoring hits within `clearanceM` of b
      (the target's own surface). */
  lineOfSight(a: Vec3Like, b: Vec3Like, clearanceM = 0): boolean {
    const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
    const dist = Math.hypot(dx, dy, dz);
    if (dist <= clearanceM) return true;
    const hit = this.raycast(a, { x: dx, y: dy, z: dz }, dist - clearanceM);
    return hit === null;
  }

  colliderInfo(handle: number): ColliderInfo | undefined {
    return this.info.get(handle);
  }

  /* ---------- The character ---------- */

  createCharacter(feet: Vec3Like): CharacterBody {
    return new CharacterBody(this, feet);
  }

  /** @internal used by CharacterBody */
  rawCreatePlayerCollider(centre: Vec3Like, halfHeight: number, radius: number): RAPIER.Collider {
    const desc = RAPIER.ColliderDesc.capsule(halfHeight, radius)
      .setTranslation(centre.x, centre.y, centre.z)
      .setCollisionGroups(PLAYER_GROUPS);
    const c = this.world.createCollider(desc);
    this.info.set(c.handle, { terrain: false, material: null, tag: 'player' });
    this.dirty = true;
    return c;
  }

  dispose(): void {
    this.world.free();
  }
}

/** Maren's capsule moved by Rapier's KinematicCharacterController: slopes up to
    maxSlopeClimbDeg, autostep over kerbs and risers, snap to ground. Positions are her feet. */
export class CharacterBody {
  readonly radius = P.capsuleRadiusM;
  readonly halfHeight = (P.bodyHeightM - 2 * P.capsuleRadiusM) / 2;
  readonly collider: RAPIER.Collider;
  readonly controller: RAPIER.KinematicCharacterController;
  grounded = false;
  private readonly feetPos = new Vector3();
  private readonly moved = new Vector3();

  constructor(private readonly physics: PhysicsWorld, feet: Vec3Like) {
    this.feetPos.set(feet.x, feet.y, feet.z);
    this.collider = physics.rawCreatePlayerCollider(this.centre(), this.halfHeight, this.radius);
    const k = physics.world.createCharacterController(P.skinM);
    k.setUp({ x: 0, y: 1, z: 0 });
    k.setMaxSlopeClimbAngle(P.maxSlopeClimbDeg * Math.PI / 180);
    k.setMinSlopeSlideAngle(P.minSlopeSlideDeg * Math.PI / 180);
    k.enableAutostep(P.autostepHeightM, P.autostepMinWidthM, false);
    k.enableSnapToGround(P.snapToGroundM);
    k.setSlideEnabled(true);
    k.setApplyImpulsesToDynamicBodies(false);
    this.controller = k;
  }

  private centre(): Vec3Like {
    return { x: this.feetPos.x, y: this.feetPos.y + this.halfHeight + this.radius, z: this.feetPos.z };
  }

  get feet(): Vector3 {
    return this.feetPos;
  }

  /** Eye position: EYE_HEIGHT_M above the feet. */
  eye(out: Vector3): Vector3 {
    return out.set(this.feetPos.x, this.feetPos.y + EYE_HEIGHT_M, this.feetPos.z);
  }

  /** Moves by the wished displacement, sliding along whatever is in the way. Returns the
      displacement actually applied. */
  move(desired: Vec3Like): Vector3 {
    this.physics.sync();
    this.controller.computeColliderMovement(this.collider, { x: desired.x, y: desired.y, z: desired.z }, RAPIER.QueryFilterFlags.EXCLUDE_SENSORS, QUERY_GROUPS);
    const m = this.controller.computedMovement();
    this.grounded = this.controller.computedGrounded();
    this.moved.set(m.x, m.y, m.z);
    this.feetPos.add(this.moved);
    this.collider.setTranslation(this.centre());
    return this.moved;
  }

  /** Places the feet without collision (teleport, respawn, cutscene hand-off). */
  setFeet(p: Vec3Like): void {
    this.feetPos.set(p.x, p.y, p.z);
    this.collider.setTranslation(this.centre());
    this.grounded = false;
  }
}

/** Streams terrain chunks around a moving focus and keeps Rapier's queries current. Runs in
    the 'input' phase so the world is ready before the player and AI move. */
export class PhysicsSystem implements System {
  readonly name = 'physics';
  readonly phase = 'input' as const;

  constructor(readonly physics: PhysicsWorld, private readonly focus: () => Vec3Like) {}

  update(_world: World, _dt: number): void {
    const f = this.focus();
    this.physics.streamAround(f.x, f.z);
    this.physics.sync();
  }
}
