import * as THREE from 'three';
import { damp, smooth } from '../rng';
import type { Models, Placed } from '../world/models';
import { Actor } from './actor';
/** What Maren sees of herself. Her arms hang at her sides, out of view, and each comes up only when it has something to do. */
export class Held {
  readonly root = new THREE.Group();
  private hands: Placed;
  private actor: Actor;
  private cam: Placed;
  private torch: Placed;
  private armL: THREE.Object3D | null;
  private armR: THREE.Object3D | null;
  private up = { l: 0, r: 0 };
  private hold = { l: 0, r: 0 };
  private rest = [new THREE.Vector3(), new THREE.Vector3()];
  private swayX = 0;
  private swayY = 0;
  private reach = 0;
  hasCamera = false;
  private raised = false;
  private drive = false;
  constructor(models: Models, scene: THREE.Scene) {
    this.hands = models.place('hands', this.root, [0, 0, 0], { rot: Math.PI });
    this.actor = new Actor(this.hands.root, this.hands.clips);
    this.cam = models.place('camera35', this.hands.node('grip_r'), [0, 0, 0]);
    this.torch = models.place('flashlight', this.hands.node('grip_l'), [0, 0, 0]);
    this.armL = this.hands.has('arm_l') ? this.hands.node('arm_l') : null;
    this.armR = this.hands.has('arm_r') ? this.hands.node('arm_r') : null;
    if (this.armL && this.armR) {
      this.rest[0]!.copy(this.armL.position);
      this.rest[1]!.copy(this.armR.position);
    }
    this.root.traverse((o) => {
      o.castShadow = false;
      o.frustumCulled = false;
    });
    scene.add(this.root);
    this.actor.play('rest');
  }
  driving(on: boolean): void {
    this.drive = on;
    this.actor.play(on ? 'drive' : 'rest', { fade: 0 });
  }
  /** Brings one arm into view for a moment. */
  show(side: 'l' | 'r', sec: number): void {
    this.hold[side] = Math.max(this.hold[side], sec);
  }
  hide(): void {
    this.hold.l = this.hold.r = this.up.l = this.up.r = 0;
  }
  use(): void {
    if (this.drive || this.raised) return;
    this.reach = 0.7;
    this.show('l', 0.75);
    this.actor.play('reach_out', { once: true, restart: true, fade: 0.1 });
  }
  raise(up: boolean): void {
    if (up === this.raised) return;
    this.raised = up;
    this.actor.play(up ? 'raise_camera' : 'rest', { once: up, restart: true, fade: up ? 0.06 : 0.3 });
  }
  get torchTip(): THREE.Vector3 {
    return this.torch.at('at_light');
  }
  update(
    dt: number,
    view: THREE.PerspectiveCamera,
    lookX: number,
    lookY: number,
    bob: number,
    show: boolean,
    body: { pitch: number; run: number; stride: number },
    wheel: { pivot: THREE.Vector3; axis: THREE.Vector3; turn: number } | null,
  ): void {
    this.actor.update(dt);
    if (this.reach > 0 && (this.reach -= dt) <= 0 && !this.raised && !this.drive) this.actor.play('rest', { fade: 0.25 });
    this.hold.l = Math.max(0, this.hold.l - dt);
    this.hold.r = Math.max(0, this.hold.r - dt);
    const down = smooth(-0.62, -0.95, body.pitch),
      busy = this.raised || this.drive ? 1 : 0;
    const wantL = Math.max(busy, this.hold.l > 0 ? 1 : 0, down * 0.8, body.run),
      wantR = Math.max(busy, this.hold.r > 0 ? 1 : 0, down * 0.8, body.run);
    const ease = (a: number, b: number): number => (this.drive ? 1 : damp(a, b, b > a ? (this.raised ? 22 : 9) : 6, dt));
    this.up.l = ease(this.up.l, wantL);
    this.up.r = ease(this.up.r, wantR);
    /* Lowered: the arm drops below the picture and back towards the body. */
    const low = (k: number): THREE.Vector3 => new THREE.Vector3(0, -0.46 * (1 - k), -0.2 * (1 - k));
    if (this.armL && this.armR) {
      this.armL.position.copy(this.rest[0]!).add(low(this.up.l));
      this.armR.position.copy(this.rest[1]!).add(low(this.up.r));
    } else
      this.hands.root.position.set(0, -0.46 * (1 - Math.max(this.up.l, this.up.r)), 0.2 * (1 - Math.max(this.up.l, this.up.r)));
    if (!this.raised && !this.drive && this.reach <= 0 && this.actor.names.includes('run'))
      this.actor.play(body.run ? 'run' : 'rest', { fade: 0.2 });
    this.root.visible = show && Math.max(this.up.l, this.up.r) > 0.02;
    this.cam.root.visible = this.hasCamera && !this.drive;
    this.torch.root.visible = !this.drive;
    this.swayX = damp(this.swayX, Math.max(-0.05, Math.min(0.05, lookX * 1.1)), 9, dt);
    this.swayY = damp(this.swayY, Math.max(-0.04, Math.min(0.04, lookY * 1.1)), 9, dt);
    this.root.position.copy(view.position);
    this.root.quaternion.copy(view.quaternion);
    if (wheel) {
      const q = new THREE.Quaternion().setFromAxisAngle(wheel.axis, wheel.turn * 0.42);
      this.root.position.sub(wheel.pivot).applyQuaternion(q).add(wheel.pivot);
      this.root.quaternion.premultiply(q);
    } else {
      const off = new THREE.Vector3(
        this.swayX * 0.35 + Math.cos(bob * Math.PI) * 0.004,
        -this.swayY * 0.3 - Math.abs(Math.sin(bob * Math.PI)) * 0.006,
        0,
      ).applyQuaternion(view.quaternion);
      this.root.position.add(off);
      this.root.quaternion.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(this.swayY * 0.5, this.swayX * 0.6, 0)));
    }
    void smooth;
  }
}
