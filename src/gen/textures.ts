/* Procedural surface materials (§12 "TSL noise stacks"). No image files: every surface is a
   node graph evaluated on the GPU. P1 ships marble for the Weeping Angels: pale grey stone with
   warped veins, and grime in the crevices from the ambient occlusion baked into the mesh at
   generation time (§12). The rest of the §12 stacks (rust, concrete, tile, skin) arrive with
   the zones that use them. */

import { Color } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { abs, attribute, float, mix, mx_fractal_noise_float, positionLocal, sin, smoothstep, uniform, vec3 } from 'three/tsl';
import { MARBLE } from '../core/tuning';
import { silhouetteInk } from '../render/ink/gbuffer';

export const TEXTURES_VERSION = 1;

/** Marble with veins and baked-occlusion grime. The mesh must carry an `ao` attribute. */
export function marbleMaterial(seed = 0): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ roughness: MARBLE.roughness, metalness: 0 });
  const base = uniform(new Color(MARBLE.base));
  const vein = uniform(new Color(MARBLE.vein));
  const grime = uniform(new Color(MARBLE.grime));
  const p = positionLocal.mul(MARBLE.scale).add(vec3(seed * 13.1, seed * 7.7, seed * 3.3));
  const warp = mx_fractal_noise_float(p.mul(0.8), 4, 2.0, 0.5, 1.0);
  const v = abs(sin(p.x.mul(1.7).add(p.y.mul(0.6)).add(warp.mul(MARBLE.warp))));
  const veins = float(1).sub(smoothstep(0, MARBLE.veinWidth, v));
  const mottle = mx_fractal_noise_float(p.mul(3.1), 3, 2.0, 0.5, 1.0).mul(MARBLE.mottle);
  const stone = mix(base, vein, veins.mul(MARBLE.veinStrength)).mul(float(1).add(mottle));
  const ao = attribute('ao', 'float');
  const dirt = smoothstep(MARBLE.grimeFrom, MARBLE.grimeTo, ao);
  m.colorNode = mix(grime, stone, dirt);
  /* The Angels are creatures: they read as black silhouettes (§5, §7 "heaviest ink"). */
  silhouetteInk(m);
  return m;
}
