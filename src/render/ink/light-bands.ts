/* Ink pass 2, two-tone light (§5): lighting quantized into three bands (lit, mid, shadow) plus
   one rim highlight, with no gradients. The light ratio is lit colour over albedo, so the bands
   follow light and shadow, not surface colour; surface value then shades the paper a little. */

import { float, luminance, max, mix, pow, select, smoothstep, vec3, dot } from 'three/tsl';
import type { Node } from 'three/webgpu';
import { INK } from '../../core/tuning';

export const LIGHT_BANDS_VERSION = 1;

/** Display tone (0 black, 1 paper) to linear multiplier. */
export const toneToLinear = (t: number): number => Math.pow(t, 2.2);

export interface Bands {
  /** 2 lit, 1 mid, 0 shadow. */
  band: Node<'float'>;
  /** Linear multiplier for the paper. */
  tone: Node<'float'>;
  /** 0..1 how much of the lit band's light colour to show. */
  litAmount: Node<'float'>;
}

/**
 * @param lit     linear lit colour from the G-buffer
 * @param albedo  albedo from the G-buffer
 * @param normal  view-space normal (unpacked)
 * @param viewDir view-space direction from the surface to the eye
 * @param shadowBias pulls the light ratio down (low Resolve)
 */
export function lightBands(
  lit: Node<'vec3'>, albedo: Node<'vec3'>, normal: Node<'vec3'>, viewDir: Node<'vec3'>, shadowBias: Node<'float'>,
): Bands {
  const albedoLum = max(luminance(albedo), 0.02);
  const ratio = luminance(lit).div(albedoLum).sub(shadowBias);
  const band = select(ratio.greaterThanEqual(INK.bandLitAbove), float(2),
    select(ratio.greaterThanEqual(INK.bandMidAbove), float(1), float(0)));
  const toneDisplay = select(band.equal(2), float(INK.toneLit),
    select(band.equal(1), float(INK.toneMid), float(INK.toneShadow)));
  /* Rim: a hard step on grazing angles, only where some light already falls. */
  const facing = float(1).sub(max(dot(normal, viewDir), 0));
  const rim = smoothstep(INK.rimStart, INK.rimStart + 0.02, facing).mul(select(band.greaterThan(0), float(1), float(0)));
  const toneRim = toneDisplay.add(rim.mul(INK.rimTone)).min(1);
  /* Surface value: desaturated albedo darkens the paper slightly, so a dark coat reads darker. */
  const value = mix(float(1), pow(albedoLum, float(1 / 2.2)).mul(1.4).min(1), INK.albedoInfluence);
  const tone = pow(toneRim, float(2.2)).mul(value);
  const litAmount = select(band.equal(2), float(INK.lightTint), float(0));
  return { band, tone, litAmount };
}

/** The light's tint for the lit band: its hue at the lit band's brightness. */
export function lightTint(lightColour: Node<'vec3'>, amount: Node<'float'>): Node<'vec3'> {
  const l = max(luminance(lightColour), 1e-3);
  return mix(vec3(1), lightColour.div(l), amount);
}
