/* Ink pass 7, tonal hatching (§5): single hatching in the mid band, crosshatching in shadow.
   The pattern is a function of the world-space view direction only, so it is pinned to a sphere
   around the camera (the Obra Dinn method): turning the camera moves the hatching with the
   world instead of swimming across it. Coordinates are longitude and latitude. Each line family
   has a whole number of cycles per turn of longitude, so the pattern closes without a seam
   behind the camera. Line spacing is set in screen pixels at the current field of view and
   output height; antialiasing uses that known spacing, not screen derivatives, which would
   spike at the longitude wrap. */

import { abs, asin, atan, clamp, float, fract, max, mix, select, smoothstep, uniform } from 'three/tsl';
import type { Node } from 'three/webgpu';
import { INK } from '../../core/tuning';

export const HATCHING_VERSION = 3;

const scalar = () => uniform(0);

interface Family {
  /** Cycles per radian of longitude (a whole number per turn). */
  lon: ReturnType<typeof scalar>;
  /** Cycles per radian of latitude. */
  lat: ReturnType<typeof scalar>;
}

function makeFamily(): Family {
  return { lon: scalar(), lat: scalar() };
}

export class Hatching {
  private readonly mid = makeFamily();
  private readonly cross = makeFamily();
  /** Half a pixel in cycles, for antialiasing. */
  private readonly aa = uniform(0.1);
  /** Evidence control only: 1 pins the pattern to the camera instead of the world, which is
      the swimming the sphere mapping exists to prevent (tools/p1-ink.mjs compares the two). */
  readonly screenSpaceControl = uniform(0);
  private spacingScale = 1;

  /** fovYDeg: vertical field of view; heightPx: output height in pixels. */
  resize(fovYDeg: number, heightPx: number): void {
    const pxPerRad = heightPx / ((fovYDeg * Math.PI) / 180);
    const spacingPx = INK.hatchSpacingPx * (heightPx / 1080) * this.spacingScale;
    const density = pxPerRad / spacingPx; // cycles per radian across the lines
    const set = (f: Family, deg: number): void => {
      const a = (deg * Math.PI) / 180;
      const perTurn = Math.max(1, Math.round(density * Math.cos(a) * 2 * Math.PI));
      f.lon.value = perTurn / (2 * Math.PI);
      f.lat.value = density * Math.sin(a);
    };
    set(this.mid, INK.hatchMidAngleDeg);
    set(this.cross, INK.hatchCrossAngleDeg);
    this.aa.value = 0.75 / spacingPx;
  }

  /** §9 feature 12: hatching resolution drops under load (s > 1 widens the spacing). */
  setSpacingScale(s: number, fovYDeg: number, heightPx: number): void {
    this.spacingScale = s;
    this.resize(fovYDeg, heightPx);
  }

  /** Ink coverage 0..1 for a unit world-space view direction and a band (2 lit, 1 mid, 0 shadow). */
  coverage(dirWorld: Node<'vec3'>, dirView: Node<'vec3'>, band: Node<'float'>): Node<'float'> {
    const dir = mix(dirWorld, dirView, this.screenSpaceControl);
    /* Two latitude-longitude frames, both fixed to the world: poles up and down, and poles
       east and west. Near the vertical (looking at the floor or ceiling) the first frame's
       lines converge, so the second takes over there. */
    const inFrame = (up: Node<'float'>, a: Node<'float'>, b: Node<'float'>): Node<'float'> => {
      const lat = asin(clamp(up, -1, 1));
      const lon = atan(a, b);
      const line = (f: Family): Node<'float'> => {
        const c = lon.mul(f.lon).add(lat.mul(f.lat));
        const d = abs(fract(c).sub(0.5)).mul(2); // 0 at the line centre, 1 halfway between lines
        return float(1).sub(smoothstep(float(INK.hatchWidth).sub(this.aa), float(INK.hatchWidth).add(this.aa), d));
      };
      const single = line(this.mid);
      const crossed = max(single, line(this.cross));
      return select(band.equal(0), crossed, select(band.equal(1), single, float(0)));
    };
    const horizon = inFrame(dir.y, dir.x, dir.z.negate());
    const polar = inFrame(dir.x, dir.z, dir.y.negate());
    const w = smoothstep(INK.hatchPolarFrom, INK.hatchPolarTo, abs(dir.y));
    return mix(horizon, polar, w).mul(INK.hatchAlpha);
  }
}
