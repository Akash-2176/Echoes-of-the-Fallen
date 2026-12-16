/* Ink pass 9, Echo bleed (§5): within 15 m of an Echo presence, lines take on the accent colour
   and spread like wet ink: the line mask is blurred, then thresholded, so ink grows soft-edged
   blots along the lines. The accent is set by the player's choices (§5 colour rule): phosphor
   green for kindness, vermilion for cruelty, violet for an absorbed mind. Strength falls off
   with world distance from the presence. */

import { Vector3 } from 'three';
import { colourUniform, setColour } from '../renderer';
import { distance, float, smoothstep, uniform, vec2, vec4 } from 'three/tsl';
import type { Node } from 'three/webgpu';
import { gaussianBlur } from 'three/addons/tsl/display/GaussianBlurNode.js';
import { ACCENT_KIND, ECHO_BLEED_RADIUS_M, INK } from '../../core/tuning';

export const ECHO_BLEED_VERSION = 1;

export class EchoBleed {
  /** World position of the nearest Echo presence. */
  readonly position = uniform(new Vector3(0, -1e4, 0));
  /** 0 when no presence is active, 1 at full strength. */
  readonly strength = uniform(0);
  readonly accent = colourUniform(ACCENT_KIND);

  setAccent(hex: string): void { setColour(this.accent, hex); }

  /** 0..1 distance weight for a world position: 1 at the presence, 0 at the §5 radius. */
  weight(worldPos: Node<'vec3'>): Node<'float'> {
    const d = distance(worldPos, this.position);
    return float(1).sub(smoothstep(ECHO_BLEED_RADIUS_M * 0.55, ECHO_BLEED_RADIUS_M, d)).mul(this.strength);
  }

  /** The bleed mask (0..1): blurred lines, thresholded, inside the radius. `grain` (0..1, the
      paper's fibre value) moves the threshold so the stain's edge follows the paper, as wet ink
      does. */
  mask(lineMask: Node<'float'>, weight: Node<'float'>, grain: Node<'float'>): Node<'float'> {
    /* Half resolution and sigma 4 texels: about INK.bleedBlurPx at 1080p. */
    const sigma = INK.bleedBlurPx / 2;
    const m = lineMask.mul(weight);
    const blurred = gaussianBlur(vec4(m, m, m, 1), vec2(1, 1), sigma, { resolutionScale: 0.5 }).r;
    const th = float(INK.bleedThreshold).add(grain.sub(0.5).mul(INK.bleedGrain));
    return smoothstep(th, th.add(INK.bleedSoftness), blurred);
  }
}
