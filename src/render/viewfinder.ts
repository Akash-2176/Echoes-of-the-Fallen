/* The viewfinder look (§5): raising the camera flips the drawing to its negative, white lines on
   black paper, and Echo traces, invisible to the eye, glow in this view.

   Traces are ordinary meshes on TRACE_LAYER. The main camera never sees that layer; a trace
   camera that copies the main camera every frame renders only traces, and a trace counts where
   its depth is in front of (or on) the world's depth, so walls still hide what is behind them.
   The trace mask is blurred into a glow with a white core and the accent colour around it. */

import { PerspectiveCamera, type Scene } from 'three';
import { colourUniform } from './renderer';
import { float, luminance, max, mix, mrt, output, pass, step, pow, smoothstep, uniform, vec2, vec3, vec4 } from 'three/tsl';
import type { Node, PassNode } from 'three/webgpu';
import { gaussianBlur } from 'three/addons/tsl/display/GaussianBlurNode.js';
import { ACCENT_KIND, CAMERA_RAISE_S, INK } from '../core/tuning';

export const VIEWFINDER_VERSION = 1;
export const TRACE_LAYER = 1;

export class Viewfinder {
  /** 0 eye, 1 viewfinder; eased over CAMERA_RAISE_S by setRaised(). */
  readonly amount = uniform(0);
  readonly glowColour = colourUniform(ACCENT_KIND);
  readonly traceCamera: PerspectiveCamera;
  readonly tracePass: PassNode;
  private target = 0;

  constructor(scene: Scene, private readonly camera: PerspectiveCamera) {
    this.traceCamera = new PerspectiveCamera();
    this.traceCamera.layers.set(TRACE_LAYER);
    this.tracePass = pass(scene, this.traceCamera);
    /* Same named outputs as the G-buffer, so trace materials' own MRT values have targets. */
    this.tracePass.setMRT(mrt({ output, albedo: vec4(0, 0, 0, 1), id: vec4(0, 0, 0, 1) }));
  }

  setRaised(up: boolean): void { this.target = up ? 1 : 0; }
  /** Jump straight to a state (evidence stills, reduced motion). */
  snap(up: boolean): void { this.target = up ? 1 : 0; this.amount.value = this.target; }

  /** Per frame: ease the flip and copy the main camera into the trace camera. */
  update(dt: number): void {
    const a = this.amount.value;
    const step = dt / CAMERA_RAISE_S;
    this.amount.value = a < this.target ? Math.min(this.target, a + step) : Math.max(this.target, a - step);
    const c = this.camera, t = this.traceCamera;
    t.position.copy(c.position);
    t.quaternion.copy(c.quaternion);
    t.fov = c.fov; t.aspect = c.aspect; t.near = c.near; t.far = c.far;
    t.updateProjectionMatrix();
    t.updateMatrixWorld();
  }

  /** Trace glow 0..1 given the world's view distance (metres) at the same pixel and a function
      from a depth-buffer value to view distance for the shared camera. */
  traceGlow(worldViewDist: Node<'float'>, depthToDist: (d: Node<'float'>) => Node<'float'>): Node<'float'> {
    const d = this.tracePass.getTextureNode('depth').r;
    const traceDist = depthToDist(d);
    /* Any trace fragment (depth below the clear value) in front of, or on, the world. */
    const present = float(1).sub(step(0.9999999, d)).mul(float(1).sub(smoothstep(0, 0.05, traceDist.sub(worldViewDist))));
    const glow = gaussianBlur(vec4(present, present, present, 1), vec2(1, 1), INK.traceGlowPx / 2, { resolutionScale: 0.5 }).r;
    return max(present, glow.mul(INK.traceGain)).min(1);
  }

  /** The negative: the drawing's value inverted in display space (white lines on black
      paper, no hue), then the trace glow on top. */
  apply(colourLinear: Node<'vec3'>, glow: Node<'float'>): Node<'vec3'> {
    const value = pow(luminance(colourLinear.max(0)), float(1 / 2.2));
    const negative = vec3(pow(float(1).sub(value).max(0), float(2.2)));
    const lit = mix(negative, this.glowColour, glow.mul(0.85));
    const core = smoothstep(0.75, 1, glow);
    const withTrace = mix(lit, vec3(1), core.mul(0.9));
    return mix(colourLinear, withTrace, this.amount);
  }
}
