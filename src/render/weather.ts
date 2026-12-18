/* The Ridge's sky, light and rain (§5 rule 4, §6 "Time and weather").
   Level 1 begins at dusk in light rain; over DUSK_TO_NIGHT_S the low sun sets, moonlight takes
   over, the fog closes in and darkens, and at full night the Shadow Walkers come out. Rain is
   drawn as short ink strokes (they write to the G-buffer's line channel) and its amount
   follows the music's dread stem. */

import {
  BufferAttribute, Color, DirectionalLight, HemisphereLight, InstancedBufferAttribute, InstancedBufferGeometry, Mesh,
  Vector3, type Scene, type Camera,
} from 'three';
import { MeshBasicNodeMaterial, type Node } from 'three/webgpu';
import {
  attribute, cross, fract, instancedBufferAttribute, mrt, normalize, uniform, vec3, vec4,
} from 'three/tsl';
import { DUSK_TO_NIGHT_S, RAIN, RIDGE_DUSK as D, RIDGE_NIGHT_EXPOSURE, ZONE_COLOURS, ZONE_FOG } from '../core/tuning';
import { stream } from '../core/rng';
import type { InkPipeline } from './ink/pipeline';

export const WEATHER_VERSION = 1;

const deg = Math.PI / 180;
const smooth = (x: number): number => { const t = Math.min(1, Math.max(0, x)); return t * t * (3 - 2 * t); };

/** Light from a direction given by azimuth (0 north, clockwise, toward +x east) and elevation. */
function dirFrom(azDeg: number, elDeg: number, out = new Vector3()): Vector3 {
  const az = azDeg * deg, el = elDeg * deg;
  return out.set(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el));
}

export class RidgeSky {
  readonly sun = new DirectionalLight(D.sunColour, D.sunIntensity);
  readonly moon = new DirectionalLight(D.moonColour, D.moonIntensity);
  readonly hemi = new HemisphereLight(D.skyDusk, D.groundDusk, D.hemiDusk);
  /** 0 at dusk, 1 at full night. */
  night = 0;
  private readonly dir = new Vector3();
  private readonly cA = new Color();
  private readonly cB = new Color();

  constructor(scene: Scene) {
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(D.shadowMapPx, D.shadowMapPx);
    const c = this.sun.shadow.camera;
    c.left = c.bottom = -D.shadowSpanM / 2;
    c.right = c.top = D.shadowSpanM / 2;
    c.near = 1;
    c.far = 600;
    this.sun.shadow.bias = -0.0006;
    this.sun.shadow.normalBias = 0.04;
    scene.add(this.sun, this.sun.target, this.moon, this.moon.target, this.hemi);
  }

  /** elapsedS since arrival at the gate; the lights follow the player. */
  update(elapsedS: number, ink: InkPipeline, focus: Vector3): void {
    const t = Math.min(1, Math.max(0, elapsedS / DUSK_TO_NIGHT_S));
    this.night = smooth(t) ** D.nightCurve;
    const elev = D.sunElevStartDeg + (D.sunElevEndDeg - D.sunElevStartDeg) * t;
    /* The sun fades as it reaches the horizon and is gone below it. */
    const sunUp = smooth((elev + 1) / (D.sunElevStartDeg + 1));
    this.sun.intensity = D.sunIntensity * sunUp;
    this.sun.visible = sunUp > 0.001;
    dirFrom(D.sunAzimuthDeg, Math.max(elev, 0.5), this.dir);
    this.sun.position.copy(focus).addScaledVector(this.dir, 300);
    this.sun.target.position.copy(focus);
    this.sun.target.updateMatrixWorld();
    dirFrom(D.moonAzimuthDeg, D.moonElevDeg, this.dir);
    this.moon.intensity = D.moonIntensity * this.night;
    this.moon.visible = this.night > 0.001;
    this.moon.position.copy(focus).addScaledVector(this.dir, 300);
    this.moon.target.position.copy(focus);
    this.moon.target.updateMatrixWorld();
    this.hemi.intensity = D.hemiDusk + (D.hemiNight - D.hemiDusk) * this.night;
    this.hemi.color.copy(this.cA.set(D.skyDusk).lerp(this.cB.set(D.skyNight), this.night));
    this.hemi.groundColor.copy(this.cA.set(D.groundDusk).lerp(this.cB.set(D.groundNight), this.night));
    /* Ink fog: nearer and darker at night. */
    const f = ZONE_FOG.ridge;
    ink.setFog(f.nearM + (D.fogNearNightM - f.nearM) * this.night, f.farM + (D.fogFarNightM - f.farM) * this.night, f.max);
    this.cA.set(ZONE_COLOURS.ridge.base).lerp(this.cB.set(D.fogNight), this.night);
    ink.fogColour.value.set(this.cA.r, this.cA.g, this.cA.b);
    /* The lit band's tint: the amber dusk, then the moon's grey-blue. */
    this.cA.set(ZONE_COLOURS.ridge.light[0]).lerp(this.cB.set(D.moonColour), this.night);
    ink.lightColour.value.set(this.cA.r, this.cA.g, this.cA.b);
    ink.exposure.value = 1 + (RIDGE_NIGHT_EXPOSURE - 1) * this.night;
  }

  /** True once it is dark enough for Shadow Walkers (§6). */
  get walkersOut(): boolean { return this.night >= D.walkersAtNight; }
}

/** Rain as ink strokes in a box that travels with the camera. */
export class InkRain {
  readonly mesh: Mesh;
  private readonly geometry: InstancedBufferGeometry;
  private readonly time = uniform(0);
  private readonly cam = uniform(new Vector3());

  constructor(scene: Scene) {
    const rng = stream('ridge-rain');
    const seeds = new Float32Array(RAIN.streaks * 3);
    for (let i = 0; i < seeds.length; i++) seeds[i] = rng.next();
    this.geometry = new InstancedBufferGeometry();
    /* A strip: x across (-0.5..0.5), y along the fall (0..1). */
    this.geometry.setAttribute('position', new BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, -0.5, 1, 0, 0.5, 1, 0]), 3));
    this.geometry.setIndex([0, 1, 2, 1, 3, 2]);
    const seedAttr = new InstancedBufferAttribute(seeds, 3);
    this.geometry.setAttribute('seed', seedAttr);
    this.geometry.instanceCount = 0;

    const m = new MeshBasicNodeMaterial();
    const seed = instancedBufferAttribute(seedAttr, 'vec3') as unknown as Node<'vec3'>;
    const vel = vec3(RAIN.windMps[0], -RAIN.fallMps, RAIN.windMps[2]);
    const box = vec3(RAIN.boxM, RAIN.heightM, RAIN.boxM);
    /* Wrap each streak's travelling position into the box around the camera. */
    const travelled = seed.mul(box).add(vel.mul(this.time)).sub(this.cam);
    const local = fract(travelled.div(box)).mul(box).sub(box.mul(vec3(0.5, 0.35, 0.5)));
    const centre = this.cam.add(local);
    const along = normalize(vel);
    const toCam = normalize(this.cam.sub(centre));
    const side = normalize(cross(along, toCam));
    const corner = attribute('position', 'vec3') as unknown as Node<'vec3'>;
    m.positionNode = centre.add(side.mul(corner.x.mul(RAIN.widthM))).add(along.mul(corner.y.mul(RAIN.lengthM).negate()));
    m.colorNode = vec4(0, 0, 0, 1);
    /* Drawn in the line channel, so it is inked and fades with fog like every other line. */
    m.mrtNode = mrt({ albedo: vec4(0, 0, 0, 1), id: vec4(0, 1, 0, 1) });
    this.mesh = new Mesh(this.geometry, m);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = false;
    this.mesh.receiveShadow = false;
    this.mesh.name = 'rain';
    scene.add(this.mesh);
  }

  /** amount 0..1 (RAIN.lightAmount at dusk, rising with dread). */
  update(timeS: number, camera: Camera, amount: number): void {
    this.time.value = timeS;
    this.cam.value.copy(camera.position);
    this.geometry.instanceCount = Math.round(RAIN.streaks * Math.min(1, Math.max(0, amount)));
    this.mesh.visible = this.geometry.instanceCount > 0;
  }
}

/** Rain amount for a dread level (§6 "Rain intensity follows the music's dread stem"). */
export function rainForDread(dread: number): number {
  return RAIN.lightAmount + (RAIN.dreadAmount - RAIN.lightAmount) * Math.min(1, Math.max(0, dread));
}
