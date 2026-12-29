import * as THREE from 'three';
import { CAR } from '../config';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import { roadHeading, roadX, type Land } from '../world/land';
import { carStartHeading } from '../world/level';
import type { Placed } from '../world/models';
import type { Prints } from '../world/prints';
/** The estate car: steering, grip on snow, banks at the road's edge. Moves once per drawn frame, before the view does. */
export class Car {
  x: number = CAR.start[0];
  z: number = CAR.start[1];
  heading = carStartHeading();
  speed = 0;
  private side = 0;
  steer = 0;
  private roll = 0;
  private pitch = 0;
  private y = 0;
  private trail = 0;
  private spin = 0;
  private bump = 0;
  slip = 0;
  hitBank = 0;
  private wheel: THREE.Object3D;
  private wheelRest: THREE.Quaternion;
  private needle: THREE.Object3D | null;
  private needleRest = new THREE.Quaternion();
  private fronts: THREE.Object3D[];
  private wheels: THREE.Object3D[];
  constructor(
    readonly model: Placed,
    private land: Land,
    private prints: Prints,
  ) {
    this.wheel = model.node('steering_wheel');
    this.wheelRest = this.wheel.quaternion.clone();
    this.needle = model.node('needle_speed');
    this.needleRest.copy(this.needle.quaternion);
    this.fronts = [model.node('wheel_fl'), model.node('wheel_fr')];
    this.wheels = [...this.fronts, model.node('wheel_rl'), model.node('wheel_rr')];
    this.x = roadX(this.z);
    for (const w of this.wheels) w.rotation.order = 'YXZ';
    this.settle(1);
  }
  park(): void {
    this.z = CAR.stopZ + 1.2;
    this.x = roadX(this.z);
    this.heading = roadHeading(this.z) + 0.06;
    this.speed = this.side = this.steer = 0;
    this.settle(1);
    this.pose();
  }
  update(dt: number, gas: number, turn: number, brake: boolean): void {
    const n = Math.max(1, Math.ceil(dt / 0.012)),
      h = dt / n;
    for (let i = 0; i < n; i++) this.step(h, gas, turn, brake);
    this.settle(dt);
    this.pose();
  }
  private step(dt: number, gas: number, turn: number, brake: boolean): void {
    const limit = CAR.steerMax * (1 - 0.72 * smooth(3, CAR.topSpeed, Math.abs(this.speed))),
      want = turn * limit;
    this.steer += clamp(
      want - this.steer,
      -dt * (turn ? CAR.steerSpeed : CAR.steerReturn) * 0.55,
      dt * (turn ? CAR.steerSpeed : CAR.steerReturn) * 0.55,
    );
    let a = 0;
    if (gas > 0) a = this.speed < -0.2 ? CAR.brake : CAR.accel * gas * (1 - Math.max(0, this.speed) / CAR.topSpeed);
    else if (gas < 0) a = this.speed > 0.3 ? CAR.brake * gas : CAR.reverse * gas * (1 + Math.min(0, this.speed) / 4);
    this.speed += a * dt;
    this.speed -= this.speed * CAR.drag * dt;
    if (!gas) this.speed -= Math.sign(this.speed) * Math.min(Math.abs(this.speed), 0.7 * dt);
    if (brake) this.speed -= Math.sign(this.speed) * Math.min(Math.abs(this.speed), 6 * dt);
    const yaw = (-this.speed * Math.tan(this.steer)) / CAR.wheelbase;
    this.heading = wrapAngle(this.heading + yaw * dt);
    /* Snow: the car keeps some of its old direction in a bend and slides outwards. */
    const grip = brake ? CAR.grip * 0.35 : CAR.grip;
    this.side += yaw * this.speed * 0.32 * dt;
    this.side = damp(this.side, 0, grip, dt);
    this.slip = Math.abs(this.side) + (brake ? Math.abs(this.speed) * 0.2 : 0);
    const fx = -Math.sin(this.heading),
      fz = -Math.cos(this.heading);
    this.x += (fx * this.speed - fz * this.side) * dt;
    this.z += (fz * this.speed + fx * this.side) * dt;
    const c = roadX(this.z),
      off = this.x - c,
      over = Math.abs(off) - (CAR.bankAt - 0.9);
    this.hitBank = Math.max(0, this.hitBank - dt * 3);
    if (over > 0) {
      const k = clamp(over / 1.6, 0, 1),
        rh = roadHeading(this.z),
        dir = this.speed >= 0 ? 1 : -1;
      if (k > 0.25 && Math.abs(this.speed) > 4) this.hitBank = Math.min(1, this.hitBank + dt * 8);
      this.speed -= this.speed * k * 1.5 * dt;
      this.x -= Math.sign(off) * k * k * (2 + Math.abs(this.speed) * 0.6) * dt;
      this.heading += wrapAngle(rh - this.heading) * k * Math.min(1, Math.abs(this.speed) / 4) * 2.1 * dt * (dir > 0 ? 1 : 0.3);
    }
    this.x = clamp(this.x, c - CAR.bankWall + 1.1, c + CAR.bankWall - 1.1);
    if (this.z < CAR.stopZ) {
      this.z = CAR.stopZ;
      if (this.speed > 2) this.hitBank = 1;
      this.speed = Math.min(0, this.speed);
    }
    if (this.z > CAR.start[1] + 6) {
      this.z = CAR.start[1] + 6;
      this.speed = Math.max(0, this.speed);
    }
    this.spin += (this.speed * dt) / 0.31;
    this.trail += Math.abs(this.speed) * dt;
    if (this.trail > 0.42) {
      this.trail = 0;
      const rx = -fz,
        rz = fx;
      for (const s of [-0.7, 0.7])
        this.prints.add(this.x + rx * s - fx * 1.3, this.z + rz * s - fz * 1.3, Math.atan2(fx, fz), 2, 0.2, 0.5);
    }
  }
  private settle(dt: number): void {
    const fx = -Math.sin(this.heading),
      fz = -Math.cos(this.heading),
      L = this.land,
      f = L.height(this.x + fx * 1.35, this.z + fz * 1.35),
      b = L.height(this.x - fx * 1.35, this.z - fz * 1.35),
      r = L.height(this.x - fz * 0.72, this.z + fx * 0.72),
      l = L.height(this.x + fz * 0.72, this.z - fx * 0.72);
    this.bump += this.speed * dt;
    const shake = Math.min(1, Math.abs(this.speed) / 9) * 0.012 * (Math.sin(this.bump * 2.1) + Math.sin(this.bump * 5.3) * 0.5);
    const k = dt >= 1 ? 1e6 : 11;
    this.y = damp(this.y, (f + b + r + l) / 4 + shake, k * 1.6, dt);
    this.pitch = damp(this.pitch, Math.atan2(f - b, 2.7), k * 0.7, dt);
    this.roll = damp(this.roll, Math.atan2(r - l, 1.44) - this.side * 0.025 + this.steer * this.speed * 0.006, k * 0.6, dt);
  }
  private pose(): void {
    const r = this.model.root;
    r.position.set(this.x, this.y, this.z);
    r.rotation.order = 'YXZ';
    r.rotation.set(-this.pitch, this.heading + Math.PI, -this.roll);
    this.wheel.quaternion
      .copy(this.wheelRest)
      .multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), this.wheelTurn));
    this.needle?.quaternion
      .copy(this.needleRest)
      .multiply(
        new THREE.Quaternion().setFromAxisAngle(
          new THREE.Vector3(0, 1, 0),
          (-Math.min(Math.abs(this.speed) * 2.237, 120) * 2.25 * Math.PI) / 180,
        ),
      );
    for (const w of this.wheels) w.rotation.x = this.spin;
    for (const w of this.fronts) w.rotation.y = -this.steer * 1;
    r.updateMatrixWorld(true);
  }
  /** Headlamps and dials on or off, where the model has them as parts of their own. */
  lights(on: boolean): void {
    for (const n of ['lamps_on', 'dials_on', 'needle_speed']) if (this.model.has(n)) this.model.node(n).visible = on;
  }
  /** How far the steering wheel is turned, radians. */
  get wheelTurn(): number {
    return -this.steer * 2.6;
  }
}
