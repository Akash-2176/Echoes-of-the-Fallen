import * as THREE from 'three';
import { clamp } from '../rng';
const X0 = -46,
  Z0 = -90,
  CELL = 0.4,
  W = 230,
  H = 340;
/** The loose snow on the ground: how deep it is, and where feet have trodden it down. Fresh snow fills the tracks again. */
export class Drifts {
  /** loose snow on open ground, metres */
  depth = 0.1;
  /** everything that has fallen since the start, metres: tells how old a footprint is */
  fallen = 0;
  readonly tex: THREE.DataTexture;
  readonly area = new THREE.Vector4(X0, Z0, W * CELL, H * CELL);
  private readonly trod = new Float32Array(W * H);
  private readonly px = new Uint8Array(W * H);
  private since = 0;
  private dirty = true;
  constructor() {
    this.tex = new THREE.DataTexture(this.px, W, H, THREE.RedFormat);
    this.tex.minFilter = this.tex.magFilter = THREE.LinearFilter;
    this.tex.unpackAlignment = 1;
    this.tex.needsUpdate = true;
  }
  clear(): void {
    this.trod.fill(0);
    this.dirty = true;
    this.depth = 0.1;
  }
  private at(x: number, z: number): number {
    const i = Math.floor((x - X0) / CELL),
      j = Math.floor((z - Z0) / CELL);
    return i < 0 || j < 0 || i >= W || j >= H ? -1 : j * W + i;
  }
  /** Something heavy stood here. */
  tread(x: number, z: number, r: number, amount: number): void {
    const n = Math.ceil(r / CELL);
    for (let j = -n; j <= n; j++)
      for (let i = -n; i <= n; i++) {
        const d = Math.hypot(i, j) * CELL;
        if (d > r + CELL * 0.5) continue;
        const k = this.at(x + i * CELL, z + j * CELL);
        if (k >= 0) this.trod[k] = Math.min(1, this.trod[k]! + amount * clamp(1.25 - d / (r + CELL * 0.5), 0, 1));
      }
    this.dirty = true;
  }
  trodden(x: number, z: number): number {
    const k = this.at(x, z);
    return k < 0 ? 0 : this.trod[k]!;
  }
  /** Loose snow a foot sinks into here, metres. */
  loose(x: number, z: number): number {
    return this.depth * (1 - 0.85 * this.trodden(x, z));
  }
  /** `fall`: metres of snow per second. */
  update(dt: number, fall: number): void {
    this.fallen += fall * dt;
    this.depth = clamp(this.depth + fall * dt - (this.depth - 0.07) * 0.0022 * dt, 0.04, 0.42);
    this.since += dt;
    if (this.since < 0.3) return;
    const fill = (fall * this.since) / 0.11;
    this.since = 0;
    if (fill > 0.0002) {
      for (let k = 0; k < this.trod.length; k++) if (this.trod[k]! > 0) this.trod[k] = Math.max(0, this.trod[k]! - fill);
      this.dirty = true;
    }
    if (this.dirty) {
      for (let k = 0; k < this.px.length; k++) this.px[k] = this.trod[k]! * 255;
      this.tex.needsUpdate = true;
      this.dirty = false;
    }
  }
}
