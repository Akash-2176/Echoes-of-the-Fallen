/* Ink passes 5 and 6 (§5): hand wobble and line boil on twos.
   Edge sampling coordinates are offset by low-frequency noise of about 1 px, so no line is
   perfectly straight. The noise seed steps 12 times a second (on twos at 24 fps animation),
   while the camera and world still render every frame. Boil grows near the Echo and switches
   off with reduced motion: then the seed is frozen, and lines stay wobbly but still. */

import { mx_noise_float, uniform, vec2, vec3 } from 'three/tsl';
import type { Node } from 'three/webgpu';
import { INK, LINE_BOIL_HZ, WOBBLE_PX } from '../../core/tuning';

export const WOBBLE_BOIL_VERSION = 1;

export class WobbleBoil {
  /** Integer boil step, advanced LINE_BOIL_HZ times a second. */
  readonly seed = uniform(0);
  /** Wobble in 1080p pixels (WOBBLE_PX times any gain). */
  readonly amplitudePx = uniform(WOBBLE_PX);
  private reducedMotion = false;
  private rate = LINE_BOIL_HZ;

  /** Called once per rendered frame with the time in seconds. */
  update(timeS: number, echoProximity: number, resolve01: number): void {
    if (!this.reducedMotion) this.seed.value = Math.floor(timeS * this.rate);
    const echoGain = 1 + (INK.echoBoilGain - 1) * echoProximity;
    const resolveGain = 1 + (INK.lowResolveWobbleGain - 1) * (1 - resolve01);
    this.amplitudePx.value = WOBBLE_PX * echoGain * resolveGain;
  }

  setReducedMotion(on: boolean): void { this.reducedMotion = on; }
  /** §9 feature 12 (Compute Pressure): the boil rate can be lowered under load. */
  setRate(hz: number): void { this.rate = Math.max(1, Math.min(LINE_BOIL_HZ, hz)); }

  /** Offset in uv for a screen position given in pixels; pxToUv converts pixels to uv. */
  offset(pixel: Node<'vec2'>, pxToUv: Node<'vec2'>, outputScale: Node<'float'>): Node<'vec2'> {
    const p = pixel.div(outputScale).mul(INK.wobbleCyclesPerPx);
    const s = this.seed.toFloat().mul(7.31);
    const nx = mx_noise_float(vec3(p, s));
    const ny = mx_noise_float(vec3(p.add(vec2(17.3, -9.1)), s.add(3.7)));
    return vec2(nx, ny).mul(this.amplitudePx).mul(outputScale).mul(pxToUv);
  }
}
