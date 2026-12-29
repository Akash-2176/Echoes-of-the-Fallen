import * as THREE from 'three';
import { PLAYER } from '../config';
import { clamp, damp } from '../rng';
import type { Input } from '../input';
import type { Stage, Surface } from '../world/stage';
/** Maren on foot. Everything here runs once per drawn frame, so the view is as smooth as the screen. */
export class Player {
  readonly pos = new THREE.Vector3();
  readonly eye = new THREE.Vector3();
  yaw = 0;
  pitch = 0;
  speed = 0;
  stamina = 1;
  running = false;
  tired = false;
  vx = 0;
  vz = 0;
  private vy = 0;
  sneaking = false;
  private low = 0;
  /** 0 free, 1 stuck in deep powder */ stuck = 0;
  private stride = 0;
  private foot = 1;
  private bob = 0;
  private bobK = 0;
  private eyeY = 0;
  grounded = true;
  surface: Surface = 'snow';
  shake = 0;
  steps = 0;
  private land = 0;
  /** 1 while she sits */ seat = 0;
  onStep: (s: Surface, run: boolean) => void = () => {};
  reduceMotion = false;
  constructor(private level: Stage) {}
  put(x: number, z: number, yaw: number, pitch = 0): void {
    this.pos.set(x, this.level.floor(x, z), z);
    this.yaw = yaw;
    this.pitch = pitch;
    this.vx = this.vz = this.vy = 0;
    this.eyeY = this.pos.y;
    this.look(0);
  }
  turn(dx: number, dy: number, scale: number): void {
    this.yaw -= dx * scale;
    this.pitch = clamp(this.pitch - dy * scale, -1.45, 1.45);
  }
  move(dt: number, input: Input, slow: number, frozen: boolean): void {
    let mx = frozen ? 0 : input.moveX,
      my = frozen ? 0 : input.moveY;
    const len = Math.hypot(mx, my);
    if (len > 1) {
      mx /= len;
      my /= len;
    }
    this.sneaking = !frozen && input.held.has('sneak');
    this.low += ((this.sneaking ? 1 : 0) - this.low) * Math.min(1, 9 * dt);
    const W = this.level.weather,
      open = !this.level.roofed(this.pos.x, this.pos.z),
      soft = this.surfaceAt() === 'snow' && open;
    if (this.sneaking) slow *= PLAYER.sneak / PLAYER.walk;
    const wants = input.held.has('run') && my > 0.2 && slow > 0.99;
    /* Loose snow holds the feet; a trodden path does not. */ if (soft)
      slow *= 1 - Math.min(0.36, this.level.drifts.loose(this.pos.x, this.pos.z) * 1.15);
    if (this.stamina <= 0.02) this.tired = true;
    if (this.stamina > 0.35) this.tired = false;
    this.running = wants && !this.tired && len > 0.1;
    this.stamina = clamp(this.stamina + dt * (this.running ? -1 / PLAYER.staminaS : 1 / PLAYER.recoverS), 0, 1);
    const top = (this.running ? PLAYER.run : wants ? PLAYER.tired : PLAYER.walk) * slow * (my < 0 ? 0.75 : 1),
      s = Math.sin(this.yaw),
      c = Math.cos(this.yaw);
    let wx = (mx * c - my * s) * top,
      wz = (-mx * s - my * c) * top;
    if (open && len > 0.1 && W.storm > 0.2) {
      const push = W.storm * (0.12 + 0.4 * W.gust);
      wx += W.dir.x * push;
      wz += W.dir.y * push;
    }
    /* Powder up to the waist: every step outwards gets shorter, the way back stays free. */ const w0 = this.level.wade(
        this.pos.x,
        this.pos.z,
      ),
      v0 = Math.hypot(wx, wz);
    this.stuck = 0;
    if (v0 > 0.1) {
      const w1 = this.level.wade(this.pos.x + (wx / v0) * 0.6, this.pos.z + (wz / v0) * 0.6);
      if (w1 > w0 + 1e-4) {
        const k = Math.max(0, 1 - w1 * 1.6);
        wx *= k;
        wz *= k;
        this.stuck = w1;
      }
    }
    this.vx = damp(this.vx, wx, PLAYER.accel, dt);
    this.vz = damp(this.vz, wz, PLAYER.accel, dt);
    const n = Math.max(1, Math.ceil((dt * Math.hypot(this.vx, this.vz)) / 0.12)),
      h = dt / n,
      x0 = this.pos.x,
      z0 = this.pos.z;
    for (let i = 0; i < n; i++) {
      const p = { x: this.pos.x + this.vx * h, z: this.pos.z + this.vz * h };
      this.level.solids.push(p, PLAYER.radius, this.pos.y + PLAYER.step, this.pos.y + PLAYER.height);
      const f0 = this.ground(this.pos.x, this.pos.z),
        f1 = this.ground(p.x, p.z),
        d = Math.hypot(p.x - this.pos.x, p.z - this.pos.z);
      /* Too steep to climb: slide along the slope instead of up it. */
      if (d > 1e-6 && f1 > f0 && f1 - this.pos.y > 0.02) {
        const [sx, sz] = this.level.land.slope(p.x, p.z),
          g = Math.hypot(sx, sz),
          onLand = f1 <= this.level.land.height(p.x, p.z) + 0.01;
        if (onLand && g > PLAYER.maxSlope) {
          const k = ((p.x - this.pos.x) * sx + (p.z - this.pos.z) * sz) / (g * g);
          if (k > 0) {
            p.x -= sx * k * 1.02;
            p.z -= sz * k * 1.02;
          }
        }
      }
      this.pos.x = p.x;
      this.pos.z = p.z;
    }
    const f = this.ground(this.pos.x, this.pos.z);
    if (this.pos.y > f + 0.35 || this.vy > 0) {
      this.vy -= PLAYER.gravity * dt;
      this.pos.y += this.vy * dt;
      this.grounded = false;
      if (this.pos.y <= f) {
        this.pos.y = f;
        this.land = Math.min(1, -this.vy / 9);
        this.vy = 0;
        this.grounded = true;
        this.onStep(this.surface, true);
      }
    } else {
      this.pos.y = f;
      this.vy = 0;
      this.grounded = true;
    }
    const moved = Math.hypot(this.pos.x - x0, this.pos.z - z0);
    this.speed = dt > 0 ? moved / dt : 0;
    this.stride += moved;
    const L = this.running ? PLAYER.strideRun : PLAYER.strideWalk;
    if (this.grounded && this.stride > L) {
      this.stride = 0;
      this.foot = -this.foot;
      this.steps++;
      this.surface = this.surfaceAt();
      this.onStep(this.surface, this.running);
      if (this.surface === 'snow') {
        this.level.drifts.tread(this.pos.x, this.pos.z, 0.34, 0.45);
        const a = Math.atan2(this.vx, this.vz),
          k = 0.11 * this.foot;
        this.level.prints.add(this.pos.x - Math.cos(a) * k, this.pos.z + Math.sin(a) * k, a, 0, 0.2, 0.34);
      }
    }
    this.bob = this.stride / L;
    this.bobK = damp(this.bobK, clamp(this.speed / PLAYER.walk, 0, 1.6), 8, dt);
    this.look(dt);
  }
  private ground(x: number, z: number): number {
    return Math.max(this.level.land.height(x, z), this.level.solids.floor(x, z, this.pos.y + PLAYER.step));
  }
  private surfaceAt(): Surface {
    return this.level.surface(this.pos.x, this.pos.y, this.pos.z);
  }
  private look(dt: number): void {
    this.eyeY = dt > 0 && Math.abs(this.pos.y - this.eyeY) < 0.7 ? damp(this.eyeY, this.pos.y, 16, dt) : this.pos.y;
    this.land = damp(this.land, 0, 7, dt);
    const b = this.reduceMotion ? 0 : this.bobK,
      lift = Math.sin(this.bob * Math.PI) * PLAYER.bobM * b * (this.running ? 1.7 : 1),
      sway = Math.cos(this.bob * Math.PI) * this.foot * PLAYER.bobM * 0.5 * b;
    this.eye.set(
      this.pos.x + Math.cos(this.yaw) * sway,
      this.eyeY + PLAYER.eye + lift - this.land * 0.16 - this.low * PLAYER.sneakEye - this.seat * 0.45,
      this.pos.z - Math.sin(this.yaw) * sway,
    );
  }
  forward(): THREE.Vector3 {
    return new THREE.Vector3(
      -Math.sin(this.yaw) * Math.cos(this.pitch),
      Math.sin(this.pitch),
      -Math.cos(this.yaw) * Math.cos(this.pitch),
    );
  }
  /** How far through the present step, 0 to 1. */
  get phase(): number {
    return this.bob;
  }
  noise(): number {
    return this.speed < 0.3 ? 0 : this.running ? 1 : this.sneaking ? 0.08 : 0.5;
  }
  /** Down on the bed of the canal. */
  get trapped(): boolean {
    return this.level.pit(this.pos.x, this.pos.y, this.pos.z);
  }
}
