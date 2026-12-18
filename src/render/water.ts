/* Lake Hollow's water (§6). A flat disc at the lake's level: the terrain shades the bed and the
   shore line is the intersection, which the Sobel pass inks. Rain draws rings on it in the line
   channel, so they are inked, fogged and boiled like every other line. */

import { CircleGeometry, Mesh, type Scene } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import {
  abs, diffuseColor, dot, float, floor, fract, length, mrt, positionView, positionWorld, sin, smoothstep, step, uniform, vec2, vec4,
} from 'three/tsl';
import { LAKE_WATER as W, RIDGE_LAYOUT as L } from '../core/tuning';

export const WATER_VERSION = 1;

export class LakeWater {
  readonly mesh: Mesh;
  private readonly time = uniform(0);
  /** 0..1, follows the rain amount. */
  private readonly rain = uniform(0);

  constructor(scene: Scene) {
    const g = new CircleGeometry(L.lake.radiusM * W.discRadiusFactor, W.segments);
    g.rotateX(-Math.PI / 2);
    const m = new MeshStandardNodeMaterial({ color: W.colour, roughness: W.roughness, metalness: 0 });
    /* Ripples: one site per cell, at a hashed point, with a hashed phase. Each pixel tests its
       own cell only; a ring never grows past the cell's inset. */
    const xz = positionWorld.xz.div(W.rippleCellM);
    const cell = floor(xz);
    const hash = (k: number) => fract(sin(dot(cell, vec2(127.1 + k, 311.7 - k))).mul(43758.5453));
    const site = cell.add(vec2(hash(0), hash(1)).mul(0.5).add(0.25));
    const age = fract(this.time.div(W.ripplePeriodS).add(hash(2)));
    const r = age.mul(W.rippleMaxRadiusM / W.rippleCellM);
    const d = length(xz.sub(site));
    const ring = float(1).sub(smoothstep(0, W.rippleWidthM / W.rippleCellM, abs(d.sub(r))));
    const near = float(1).sub(smoothstep(W.rippleFadeFarM * 0.5, W.rippleFadeFarM, positionView.z.negate()));
    /* Only some sites are active at a time, more in heavier rain. */
    const active = smoothstep(float(1).sub(this.rain), float(1).sub(this.rain).add(0.05), hash(3));
    const mark = step(0.35, ring.mul(float(1).sub(age)).mul(near).mul(active));
    m.mrtNode = mrt({ id: vec4(0.37, mark, 0, 1), albedo: vec4(diffuseColor.rgb.mul(float(1).sub(mark)), 1) });
    this.mesh = new Mesh(g, m);
    this.mesh.position.set(L.lake.x, L.lake.levelM, L.lake.z);
    this.mesh.receiveShadow = true;
    this.mesh.castShadow = false;
    this.mesh.name = 'lake';
    scene.add(this.mesh);
  }

  update(timeS: number, rainAmount: number): void {
    this.time.value = timeS;
    this.rain.value = rainAmount;
  }
}
