import * as THREE from 'three';
import { CAMERA, PLAYER } from '../config';
import { clamp, damp, smooth } from '../rng';
import { LAYER } from '../world/models';
/** Raising the camera: it comes up to the eye, a dark moment, and then only what the finder shows. */
export class Finder {
  t = 0;
  open = false;
  cool = 0;
  private blink = 0;
  private want = false;
  dark = 0;
  constructor(private view: THREE.PerspectiveCamera) {
    this.see(false);
  }
  private see(finder: boolean): void {
    this.open = finder;
    const l = this.view.layers;
    if (finder) {
      l.enable(LAYER.finder);
      l.disable(LAYER.eye);
    } else {
      l.enable(LAYER.eye);
      l.disable(LAYER.finder);
    }
  }
  get raised(): boolean {
    return this.want;
  }
  set(up: boolean): boolean {
    if (this.want === up) return false;
    this.want = up;
    return true;
  }
  shutter(): void {
    this.cool = CAMERA.cooldownS;
    this.blink = 1;
  }
  drop(): void {
    this.want = false;
    this.t = 0;
    this.see(false);
    this.dark = 0;
  }
  update(dt: number): void {
    this.t = clamp(this.t + (dt / CAMERA.raiseS) * (this.want ? 1 : -1.15), 0, 1.25);
    this.cool = Math.max(0, this.cool - dt);
    this.blink = Math.max(0, this.blink - dt * 7);
    if (this.want && this.t >= 1.1 && !this.open) this.see(true);
    if (!this.want && this.open && this.t < 1.12) this.see(false);
    const cover = smooth(0.86, 1.06, this.t) * smooth(1.25, 1.12, this.t);
    this.dark = Math.max(cover, smooth(0, 0.35, this.blink) * (this.blink > 0 ? 1 : 0));
    const f = this.open ? PLAYER.finderFov : PLAYER.fov - 5 * smooth(0.3, 1, this.t);
    const n = this.open ? f : damp(this.view.fov, f, 14, dt);
    if (Math.abs(n - this.view.fov) > 0.001) {
      this.view.fov = this.open ? f : this.view.fov < 50 ? f : n;
      this.view.updateProjectionMatrix();
    }
  }
}
