/* Ink pass 4, layer B edge lines (§5): one Sobel filter over depth, normals and object ID
   together. Depth catches silhouettes, normals catch creases, ID catches touching objects.
   Depth is compared relative to the centre distance, so a 1 cm step reads the same up close as
   a 1 m step far away; edges fade with distance so far geometry does not turn to scribble. */

import { abs, float, length, max, smoothstep, vec2 } from 'three/tsl';
import type { Node } from 'three/webgpu';
import { INK } from '../../core/tuning';

export const SOBEL_VERSION = 1;

export interface EdgeSources {
  /** Linear view distance in metres at a uv. */
  depth: (uv: Node<'vec2'>) => Node<'float'>;
  /** View-space normal in -1..1 at a uv. */
  normal: (uv: Node<'vec2'>) => Node<'vec3'>;
  /** Object hash at a uv. */
  id: (uv: Node<'vec2'>) => Node<'float'>;
}

const KX = [-1, 0, 1, -2, 0, 2, -1, 0, 1];
const KY = [-1, -2, -1, 0, 0, 0, 1, 2, 1];

/** Edge strength 0..1 at uv; step is one sample offset in uv units (x, y). */
export function sobelEdges(src: EdgeSources, uv: Node<'vec2'>, step: Node<'vec2'>): Node<'float'> {
  const centreDepth = src.depth(uv);
  let dX: Node<'float'> = float(0), dY: Node<'float'> = float(0);
  let nX: Node<'vec3'> | null = null, nY: Node<'vec3'> | null = null;
  let iX: Node<'float'> = float(0), iY: Node<'float'> = float(0);
  let k = 0;
  for (let j = -1; j <= 1; j++) {
    for (let i = -1; i <= 1; i++, k++) {
      const kx = KX[k] ?? 0, ky = KY[k] ?? 0;
      if (kx === 0 && ky === 0) continue;
      const p = uv.add(vec2(i, j).mul(step));
      const d = src.depth(p);
      const n = src.normal(p);
      const id = src.id(p);
      if (kx !== 0) {
        dX = dX.add(d.mul(kx));
        nX = nX ? nX.add(n.mul(kx)) : n.mul(kx);
        iX = iX.add(id.mul(kx));
      }
      if (ky !== 0) {
        dY = dY.add(d.mul(ky));
        nY = nY ? nY.add(n.mul(ky)) : n.mul(ky);
        iY = iY.add(id.mul(ky));
      }
    }
  }
  const depthEdge = length(vec2(dX, dY)).div(centreDepth.max(0.05)).mul(INK.sobelDepthGain);
  const normalEdge = length(vec2(length(nX ?? float(0)), length(nY ?? float(0)))).mul(INK.sobelNormalGain);
  /* Any ID change is an edge: the hash is uniform in 0..1, so a step is rarely small. */
  const idEdge = max(abs(iX), abs(iY)).mul(INK.sobelIdGain).min(1);
  const e = max(max(depthEdge, normalEdge), idEdge);
  const fade = float(1).sub(smoothstep(INK.edgeFadeFarM * 0.6, INK.edgeFadeFarM, centreDepth));
  return smoothstep(INK.edgeThreshold, INK.edgeThreshold + INK.edgeSoftness, e).mul(fade);
}
