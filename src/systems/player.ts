/* The player (§4, §11, §16). Maren in first person on Rapier's kinematic character controller:
   walk WALK_SPEED_MPS, sprint SPRINT_SPEED_MPS for SPRINT_DURATION_S then a forced walk until
   stamina is back after SPRINT_RECOVERY_S (she is 65; a sprint ends in an audible breath and
   raises her heart rate). Mouse or right-stick look, head bob at HEAD_BOB_HZ strides per
   second, footsteps with the surface under her feet for foley, ladders, a 'controls locked'
   mode for cutscenes (the camera is driven from outside, the look stays free within limits),
   and "lost thread" (§4: no death; static, then she wakes at the last checkpoint).

   Yaw follows three.js: yaw 0 looks down -z (north), positive yaw turns left. */

import { MathUtils, Vector3, type Object3D } from 'three';
import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';
import {
  HEAD_BOB_HZ, PHYSICS_RIG, PLAYER_RIG as R, SPRINT_DURATION_S, SPRINT_RECOVERY_S, SPRINT_SPEED_MPS,
  WALK_SPEED_MPS,
} from '../core/tuning';
import type { RidgeTerrain } from '../gen/terrain';
import type { ControlSource } from './input';
import type { CharacterBody, PhysicsWorld, SurfaceKind, Vec3Like } from './physics';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'player:footstep': { surface: SurfaceKind; x: number; y: number; z: number; speed: number; sprinting: boolean; foot: 'left' | 'right'; ladder: boolean };
    'player:land': { surface: SurfaceKind; fallMps: number };
    /** 'winded' when a sprint is released, 'exhausted' when stamina runs out, 'recovered' when it is full again. */
    'player:breath': { kind: 'winded' | 'exhausted' | 'recovered'; heartBpm: number };
    /** At PLAYER_RIG.vitalsHz, for audio (heartbeat line, breath) and haptics. */
    'player:vitals': { stamina: number; heartBpm: number; stress: number; sprinting: boolean; exhausted: boolean };
    'player:ladder': { id: string; on: boolean };
    /** Emitted by whatever catches her (a Walker, an Angel): the image tears, then she wakes. */
    'player:lost-thread': { cause: string };
    'player:respawned': { checkpoint: string; x: number; y: number; z: number };
  }
}

/** Where to look from, for the flashlight and interaction. */
export interface ViewSource {
  eyePosition(out: Vector3): Vector3;
  viewDirection(out: Vector3): Vector3;
}

/** A ladder on a wall face. (x, z) is the foot of the ladder on the face; rotY turns the face's
    outward normal from +z (three.js sense), so the climber stands on the normal side. */
export interface LadderSpec {
  id: string;
  x: number;
  z: number;
  baseY: number;
  topY: number;
  rotY: number;
  widthM: number;
  material?: SurfaceKind;
}

export type PlayerMode = 'walk' | 'ladder' | 'locked' | 'lost';

export interface PlayerOptions {
  physics: PhysicsWorld;
  input: ControlSource;
  events: EventBus;
  /** Spawn: feet position (y defaults to the ground under x, z) and yaw. */
  spawn: { x: number; z: number; y?: number; yaw?: number };
  /** Terrain, for the surface under her feet (road, pads, puddles) and ground height. */
  terrain?: RidgeTerrain;
  /** Camera to drive (position and rotation set every step). */
  camera?: Object3D;
}

interface Checkpoint { id: string; feet: Vector3; yaw: number }

export class PlayerSystem implements System, ViewSource {
  readonly name = 'player';
  readonly phase = 'player' as const;
  readonly body: CharacterBody;
  mode: PlayerMode = 'walk';
  yaw = 0;
  pitch = 0;
  /** Horizontal velocity (m/s), as wished and smoothed. */
  readonly velocity = new Vector3();
  /** Horizontal speed actually moved last step (m/s). */
  speed = 0;
  /** 0..1 */
  stamina = 1;
  sprinting = false;
  exhausted = false;
  heartBpm: number = R.heartRestBpm;
  /** 0..1, set by enemies (stalked) and story beats. */
  stress = 0;
  surface: SurfaceKind = 'grass';
  footsteps = 0;
  /** Rain wetness 0..1 (weather sets it): hollows turn to puddles. */
  wetness = 0;
  /** Head-bob scale (§16 "scaled by Resolve") and reduced motion (bob removed). */
  bobScale = 1;
  reducedMotion = false;
  /** Harmonized drift (§4): the Resolve system turns her view and bends her movement. */
  readonly drift = { yawRadPerS: 0, moveAngleRad: 0 };
  ladderId: string | null = null;

  private vy = 0;
  private bobPhase = 0;
  private bobAmp = 0;
  private stepIndex = 0;
  private ladderClimbed = 0;
  private vitalsTimer = 0;
  private lostTimer = 0;
  private wasGrounded = false;
  private readonly ladders = new Map<string, LadderSpec>();
  private checkpoint: Checkpoint;
  private readonly lockedBase = { eye: new Vector3(), yaw: 0, pitch: 0, offYaw: 0, offPitch: 0, yawLimit: 0, pitchLimit: 0 };
  private readonly eyeBob = new Vector3();
  private roll = 0;
  private readonly tmp = new Vector3();
  private readonly events: EventBus;
  private readonly physics: PhysicsWorld;
  private readonly input: ControlSource;
  private readonly terrain: RidgeTerrain | null;
  private readonly camera: Object3D | null;

  constructor(opts: PlayerOptions) {
    this.physics = opts.physics;
    this.input = opts.input;
    this.events = opts.events;
    this.terrain = opts.terrain ?? null;
    this.camera = opts.camera ?? null;
    const y = opts.spawn.y ?? this.groundY(opts.spawn.x, opts.spawn.z);
    /* Feet one controller skin above the surface: starting inside the skin makes the controller
       spend its first steps pushing her out, at the cost of speed. */
    const feet = new Vector3(opts.spawn.x, y + PHYSICS_RIG.skinM, opts.spawn.z);
    this.physics.streamAround(feet.x, feet.z);
    this.body = this.physics.createCharacter(feet);
    this.yaw = opts.spawn.yaw ?? 0;
    this.checkpoint = { id: 'spawn', feet: feet.clone().setY(y), yaw: this.yaw };
    this.events.on('player:lost-thread', () => this.loseThread());
    this.applyCamera();
  }

  /* ---------- Public API ---------- */

  get feet(): Vector3 {
    return this.body.feet;
  }

  get grounded(): boolean {
    return this.body.grounded;
  }

  eyePosition(out: Vector3): Vector3 {
    if (this.mode === 'locked') return out.copy(this.lockedBase.eye);
    return this.body.eye(out).add(this.eyeBob);
  }

  viewDirection(out: Vector3): Vector3 {
    const { yaw, pitch } = this.viewAngles();
    const cp = Math.cos(pitch);
    return out.set(-Math.sin(yaw) * cp, Math.sin(pitch), -Math.cos(yaw) * cp);
  }

  /** The yaw and pitch actually shown (cutscene offsets included). */
  viewAngles(): { yaw: number; pitch: number } {
    if (this.mode === 'locked') {
      const b = this.lockedBase;
      return { yaw: b.yaw + b.offYaw, pitch: clampPitch(b.pitch + b.offPitch) };
    }
    return { yaw: this.yaw, pitch: this.pitch };
  }

  /** Places her without collision and stops her (teleport, level start). `feet.y` is the
      surface she stands on; she is put one controller skin above it. */
  teleport(feet: Vec3Like, yaw = this.yaw): void {
    this.physics.streamAround(feet.x, feet.z);
    this.body.setFeet({ x: feet.x, y: feet.y + PHYSICS_RIG.skinM, z: feet.z });
    this.yaw = yaw;
    this.pitch = 0;
    this.velocity.set(0, 0, 0);
    this.vy = 0;
    this.speed = 0;
    this.leaveLadder();
    this.applyCamera();
  }

  /** The checkpoint lost thread returns to (§4: guard hut, breaker room, ...). y defaults to the ground. */
  setCheckpoint(id: string, at: { x: number; z: number; y?: number }, yaw: number): void {
    this.checkpoint = { id, feet: new Vector3(at.x, at.y ?? this.groundY(at.x, at.z), at.z), yaw };
  }

  checkpointId(): string {
    return this.checkpoint.id;
  }

  /** Cutscene mode: the camera follows setExternalPose(); mouse look stays free within limits. */
  lockControls(limits: { yawDeg?: number; pitchDeg?: number } = {}): void {
    const b = this.lockedBase;
    if (this.mode !== 'locked') {
      this.body.eye(b.eye);
      b.yaw = this.yaw;
      b.pitch = this.pitch;
    }
    b.offYaw = 0;
    b.offPitch = 0;
    b.yawLimit = (limits.yawDeg ?? R.lockedYawLimitDeg) * Math.PI / 180;
    b.pitchLimit = (limits.pitchDeg ?? R.lockedPitchLimitDeg) * Math.PI / 180;
    this.leaveLadder();
    this.mode = 'locked';
    this.sprinting = false;
  }

  /** Where the cutscene puts her eye this step, and the direction it faces. */
  setExternalPose(eye: Vec3Like, yaw: number, pitch = 0): void {
    const b = this.lockedBase;
    b.eye.set(eye.x, eye.y, eye.z);
    b.yaw = yaw;
    b.pitch = pitch;
  }

  /** Back to walking: at `feet` if given (y defaults to the ground), facing where she looked. */
  unlockControls(feet?: { x: number; z: number; y?: number }): void {
    if (this.mode !== 'locked') return;
    const { yaw, pitch } = this.viewAngles();
    this.mode = 'walk';
    const b = this.lockedBase;
    const at = feet ?? { x: b.eye.x, z: b.eye.z };
    this.teleport({ x: at.x, y: at.y ?? this.groundY(at.x, at.z), z: at.z }, yaw);
    this.pitch = pitch;
    this.applyCamera();
  }

  addLadder(spec: LadderSpec): void {
    this.ladders.set(spec.id, spec);
  }

  removeLadder(id: string): void {
    if (this.ladderId === id) this.leaveLadder();
    this.ladders.delete(id);
  }

  /** Starts lost thread directly (same as emitting 'player:lost-thread'). */
  loseThread(): void {
    if (this.mode === 'lost') return;
    this.leaveLadder();
    this.mode = 'lost';
    this.lostTimer = R.lostThreadStaticS;
    this.velocity.set(0, 0, 0);
    this.sprinting = false;
  }

  /** Ground height under (x, z): the first solid surface below 2 km, else the terrain field. */
  groundY(x: number, z: number): number {
    this.physics.streamAround(x, z);
    const hit = this.physics.raycast({ x, y: 2000, z }, { x: 0, y: -1, z: 0 }, 4000);
    return hit ? hit.point.y : 0;
  }

  /* ---------- Simulation ---------- */

  update(_world: World, dt: number): void {
    const c = this.input.controls;
    if (this.mode === 'lost') {
      this.lostTimer -= dt;
      if (this.lostTimer <= 0) this.respawn();
      this.tickVitals(dt, false);
      return;
    }
    if (this.mode === 'locked') {
      const b = this.lockedBase;
      b.offYaw = MathUtils.clamp(b.offYaw + c.lookYaw, -b.yawLimit, b.yawLimit);
      b.offPitch = MathUtils.clamp(b.offPitch + c.lookPitch, -b.pitchLimit, b.pitchLimit);
      this.eyeBob.set(0, 0, 0);
      this.tickVitals(dt, false);
      this.applyCamera();
      return;
    }
    this.yaw += c.lookYaw + this.drift.yawRadPerS * dt;
    this.pitch = clampPitch(this.pitch + c.lookPitch);

    if (this.mode === 'ladder') this.climb(c.moveX, c.moveY, dt);
    else this.walk(c.moveX, c.moveY, c.sprint, dt);
    this.tickVitals(dt, this.sprinting);
    this.applyCamera();
  }

  private walk(moveX: number, moveY: number, sprintHeld: boolean, dt: number): void {
    const mag = Math.min(1, Math.hypot(moveX, moveY));
    /* Stamina (§11): SPRINT_DURATION_S of sprint, SPRINT_RECOVERY_S to recover fully. */
    const wantSprint = sprintHeld && moveY > 0.3 && !this.exhausted && this.body.grounded;
    if (wantSprint) {
      this.sprinting = true;
      this.stamina -= dt / SPRINT_DURATION_S;
      if (this.stamina <= 1e-9) {
        this.stamina = 0;
        this.sprinting = false;
        this.exhausted = true;
        this.events.emit('player:breath', { kind: 'exhausted', heartBpm: this.heartBpm });
      }
    } else {
      if (this.sprinting) this.events.emit('player:breath', { kind: 'winded', heartBpm: this.heartBpm });
      this.sprinting = false;
      this.stamina = Math.min(1, this.stamina + dt / SPRINT_RECOVERY_S);
      if (this.exhausted && this.stamina >= 1 - 1e-9) {
        this.stamina = 1;
        this.exhausted = false;
        this.events.emit('player:breath', { kind: 'recovered', heartBpm: this.heartBpm });
      }
    }

    /* Wished horizontal velocity, eased in. */
    const target = mag * (this.sprinting ? SPRINT_SPEED_MPS : WALK_SPEED_MPS);
    const wish = this.tmp.set(0, 0, 0);
    if (mag > 0) {
      const a = this.yaw + this.drift.moveAngleRad;
      const fx = -Math.sin(a), fz = -Math.cos(a);
      const rx = Math.cos(a), rz = -Math.sin(a);
      wish.set(rx * moveX + fx * moveY, 0, rz * moveX + fz * moveY).normalize().multiplyScalar(target);
    }
    const k = 1 - Math.exp(-dt / R.speedTauS);
    this.velocity.lerp(wish, k);
    if (this.velocity.lengthSq() < 1e-8) this.velocity.set(0, 0, 0);

    /* Gravity only while airborne: on the ground the controller's snap keeps her down, and a
       downward push into the heightfield makes Rapier's controller stall for a step at
       triangle edges (measured: 1.4 % of steps on the flat grounds pad). */
    if (this.body.grounded) this.vy = 0;
    else this.vy = Math.max(-PHYSICS_RIG.terminalFallMps, this.vy - PHYSICS_RIG.gravityMps2 * dt);
    const fallBefore = this.vy;
    const moved = this.body.move({ x: this.velocity.x * dt, y: this.vy * dt, z: this.velocity.z * dt });
    const grounded = this.body.grounded;
    if (grounded) this.vy = 0;
    else if (moved.y > this.vy * dt + 1e-6 && this.vy > 0) this.vy = 0; // hit a ceiling
    this.speed = Math.hypot(moved.x, moved.z) / dt;
    if (grounded && !this.wasGrounded && -fallBefore > R.landFootstepMps) {
      const surface = this.readSurface();
      this.events.emit('player:land', { surface, fallMps: -fallBefore });
      this.footstep(surface, false);
    }
    this.wasGrounded = grounded;

    /* Head bob and footsteps: HEAD_BOB_HZ strides per second at walking speed, one step per
       half stride. */
    const stride = (WALK_SPEED_MPS / HEAD_BOB_HZ) * (this.sprinting ? R.sprintStrideScale : 1);
    const ampTarget = grounded ? Math.min(1, this.speed / WALK_SPEED_MPS) : 0;
    this.bobAmp += (ampTarget - this.bobAmp) * (1 - Math.exp(-dt / R.bobFadeTauS));
    if (grounded) this.bobPhase += (this.speed * dt) / stride;
    const idx = Math.floor(this.bobPhase * 2);
    if (idx > this.stepIndex) {
      this.stepIndex = idx;
      this.footstep(this.readSurface(), false);
    }
    this.updateBob();
    this.tryMountLadder(moveY);
  }

  private updateBob(): void {
    const s = this.reducedMotion ? 0 : this.bobScale * this.bobAmp;
    const p = this.bobPhase * Math.PI * 2;
    const lateral = R.bobLateralM * s * Math.sin(p);
    this.eyeBob.set(Math.cos(this.yaw) * lateral, -R.bobVerticalM * s * Math.cos(2 * p), -Math.sin(this.yaw) * lateral);
    this.roll = (R.bobRollDeg * Math.PI / 180) * s * Math.sin(p);
  }

  private footstep(surface: SurfaceKind, ladder: boolean): void {
    this.surface = surface;
    this.footsteps++;
    const f = this.body.feet;
    this.events.emit('player:footstep', {
      surface, x: f.x, y: f.y, z: f.z, speed: this.speed, sprinting: this.sprinting,
      foot: this.footsteps % 2 === 0 ? 'right' : 'left', ladder,
    });
  }

  /** The surface under her feet: a tagged collider's material, else the terrain's own. */
  readSurface(): SurfaceKind {
    const f = this.body.feet;
    const hit = this.physics.raycast({ x: f.x, y: f.y + PHYSICS_RIG.groundProbeM / 2, z: f.z }, { x: 0, y: -1, z: 0 }, PHYSICS_RIG.groundProbeM);
    if (hit && !hit.terrain && hit.material) return hit.material;
    return this.terrainSurface(f.x, f.z);
  }

  /** Terrain surface from the generator's mask: road and pads are gravel, the lake bed and
      wet hollows are puddles, the rest is grass. */
  terrainSurface(x: number, z: number): SurfaceKind {
    const t = this.terrain;
    if (!t) return 'grass';
    const i = Math.round((x - t.origin) / t.cellM), j = Math.round((z - t.origin) / t.cellM);
    if (i < 0 || j < 0 || i >= t.n || j >= t.n) return 'grass';
    const k = (j * t.n + i) * 4;
    const road = t.surface[k]!, sediment = t.surface[k + 1]!, pad = t.surface[k + 2]!, lake = t.surface[k + 3]!;
    if (lake > 0) return 'puddle';
    if (road > R.roadSurfaceAbove || pad > R.roadSurfaceAbove) return 'gravel';
    if (this.wetness > R.puddleWetnessAbove && sediment > R.puddleSedimentAbove) return 'puddle';
    return 'grass';
  }

  /* ---------- Ladders ---------- */

  /** Ladder frame: outward normal n, tangent t, and her offset in it. */
  private ladderFrame(l: LadderSpec): { front: number; lateral: number; nx: number; nz: number; tx: number; tz: number } {
    const nx = Math.sin(l.rotY), nz = Math.cos(l.rotY);
    const tx = Math.cos(l.rotY), tz = -Math.sin(l.rotY);
    const f = this.body.feet;
    const dx = f.x - l.x, dz = f.z - l.z;
    return { front: dx * nx + dz * nz, lateral: dx * tx + dz * tz, nx, nz, tx, tz };
  }

  private tryMountLadder(moveY: number): void {
    if (moveY <= 0) return;
    const fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw);
    const r = this.body.radius;
    for (const l of this.ladders.values()) {
      const fr = this.ladderFrame(l);
      if (Math.abs(fr.lateral) > l.widthM / 2) continue;
      const facing = -(fx * fr.nx + fz * fr.nz); // 1 when looking straight at the face
      const y = this.body.feet.y;
      /* From the bottom or partway up: in front of the face, facing it, pushing forward. */
      if (fr.front >= 0 && fr.front <= r + R.ladderReachM && y >= l.baseY - PHYSICS_RIG.autostepHeightM && y < l.topY && facing > R.ladderFacingDot) {
        this.enterLadder(l);
        return;
      }
      /* From the top: on the wall top near the edge, walking out over it. */
      if (fr.front < 0 && fr.front >= -R.ladderMountTopM && Math.abs(y - l.topY) < PHYSICS_RIG.autostepHeightM && -facing > R.ladderFacingDot) {
        const off = r + PHYSICS_RIG.skinM * 2;
        this.body.setFeet({ x: l.x + fr.nx * off + fr.tx * fr.lateral, y: l.topY + PHYSICS_RIG.skinM, z: l.z + fr.nz * off + fr.tz * fr.lateral });
        this.enterLadder(l);
        return;
      }
    }
  }

  private enterLadder(l: LadderSpec): void {
    this.mode = 'ladder';
    this.ladderId = l.id;
    this.velocity.set(0, 0, 0);
    this.vy = 0;
    this.sprinting = false;
    this.ladderClimbed = 0;
    this.events.emit('player:ladder', { id: l.id, on: true });
  }

  private leaveLadder(): void {
    if (this.mode !== 'ladder' || !this.ladderId) return;
    const id = this.ladderId;
    this.ladderId = null;
    this.mode = 'walk';
    this.events.emit('player:ladder', { id, on: false });
  }

  private climb(moveX: number, moveY: number, dt: number): void {
    const l = this.ladderId ? this.ladders.get(this.ladderId) : undefined;
    if (!l) { this.leaveLadder(); return; }
    const fr = this.ladderFrame(l);
    const fx = -Math.sin(this.yaw), fz = -Math.cos(this.yaw);
    const towards = -(fx * fr.nx + fz * fr.nz) >= 0 ? 1 : -1; // forward climbs when facing the face
    const rate = moveY * towards * R.ladderClimbMps;
    const side = moveX * R.ladderClimbMps * 0.5;
    /* Lean into the face while climbing up, so she rolls over the top onto the wall. */
    const lean = rate > 0 ? R.ladderClimbMps : 0;
    const moved = this.body.move({
      x: (-fr.nx * lean + fr.tx * side) * dt,
      y: rate * dt,
      z: (-fr.nz * lean + fr.tz * side) * dt,
    });
    this.speed = Math.abs(moved.y) / dt;
    this.ladderClimbed += Math.abs(moved.y);
    if (this.ladderClimbed >= R.ladderRungM) {
      this.ladderClimbed -= R.ladderRungM;
      this.footstep(l.material ?? 'metal', true);
    }
    this.eyeBob.set(0, 0, 0);
    this.roll = 0;
    const after = this.ladderFrame(l);
    const y = this.body.feet.y;
    const overTop = after.front < 0 && y >= l.topY - PHYSICS_RIG.skinM;
    const atBottom = rate < 0 && this.body.grounded && y <= l.baseY + PHYSICS_RIG.autostepHeightM;
    const off = Math.abs(after.lateral) > l.widthM / 2 + this.body.radius || after.front > this.body.radius + R.ladderReachM + 0.2;
    if (overTop || atBottom || off) this.leaveLadder();
  }

  /* ---------- Vitals, lost thread, camera ---------- */

  private tickVitals(dt: number, exerting: boolean): void {
    const target = Math.max(
      R.heartRestBpm + (R.heartSprintBpm - R.heartRestBpm) * (exerting || this.exhausted ? 1 : 0),
      R.heartRestBpm + (R.heartStressBpm - R.heartRestBpm) * MathUtils.clamp(this.stress, 0, 1),
    );
    const tau = target > this.heartBpm ? R.heartRiseTauS : R.heartFallTauS;
    this.heartBpm += (target - this.heartBpm) * (1 - Math.exp(-dt / tau));
    this.vitalsTimer += dt;
    if (this.vitalsTimer >= 1 / R.vitalsHz) {
      this.vitalsTimer -= 1 / R.vitalsHz;
      this.events.emit('player:vitals', { stamina: this.stamina, heartBpm: this.heartBpm, stress: this.stress, sprinting: this.sprinting, exhausted: this.exhausted });
    }
  }

  private respawn(): void {
    const cp = this.checkpoint;
    this.mode = 'walk';
    this.teleport(cp.feet, cp.yaw);
    this.stamina = 1;
    this.exhausted = false;
    this.events.emit('player:respawned', { checkpoint: cp.id, x: cp.feet.x, y: cp.feet.y, z: cp.feet.z });
  }

  private applyCamera(): void {
    const cam = this.camera;
    if (!cam) return;
    this.eyePosition(cam.position);
    const { yaw, pitch } = this.viewAngles();
    cam.rotation.order = 'YXZ';
    cam.rotation.set(pitch, yaw, this.mode === 'walk' ? this.roll : 0);
    cam.updateMatrixWorld();
  }
}

function clampPitch(p: number): number {
  const lim = R.pitchLimitDeg * Math.PI / 180;
  return Math.max(-lim, Math.min(lim, p));
}
