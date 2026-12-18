/* What the facility's choices leave behind (§3: every choice visibly changes the world):
   wet footprints from the released creature, ash drifting through the Wards after a purge, the
   ink shards of a banished face, the purge gas, and the candle flames of the long ward. All
   instanced (one draw call each) and seeded. */

import { BoxGeometry, Color, DynamicDrawUsage, InstancedMesh, Matrix4, Object3D, Quaternion, SphereGeometry, Vector3, type Scene } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { stream } from '../core/rng';
import { INTERIOR_KIT as K, WARDS_BEATS as WB, WRAITH } from '../core/tuning';

export const VERSION = 1;

const dummy = new Object3D();

function inst(geo: BoxGeometry | SphereGeometry, colour: string, n: number, emissive = 0): InstancedMesh {
  const m = new MeshStandardNodeMaterial({ color: colour, roughness: 0.9 });
  if (emissive) { m.emissive = new Color(colour); m.emissiveIntensity = emissive; }
  const mesh = new InstancedMesh(geo, m, n);
  mesh.instanceMatrix.setUsage(DynamicDrawUsage);
  mesh.frustumCulled = false;
  mesh.userData.noInkHull = true;
  return mesh;
}

/** Footprints along a path of points (released creature, §3 D-02). */
export function footprints(scene: Scene, path: readonly Vector3[]): InstancedMesh {
  const mesh = inst(new BoxGeometry(0.1, 0.004, 0.24), '#1A1F1A', WB.footprints);
  const total = path.slice(1).reduce((s, p, i) => s + p.distanceTo(path[i]!), 0);
  for (let k = 0; k < WB.footprints; k++) {
    let d = (k / (WB.footprints - 1)) * total, i = 0;
    while (i < path.length - 2 && d > path[i + 1]!.distanceTo(path[i]!)) { d -= path[i + 1]!.distanceTo(path[i]!); i++; }
    const a = path[i]!, b = path[i + 1]!;
    const dir = b.clone().sub(a).normalize();
    const side = new Vector3(dir.z, 0, -dir.x).multiplyScalar(k % 2 ? 0.12 : -0.12);
    dummy.position.copy(a).addScaledVector(dir, Math.min(d, a.distanceTo(b))).add(side).setY(a.y + 0.003);
    dummy.rotation.set(0, Math.atan2(dir.x, dir.z), 0);
    dummy.updateMatrix();
    mesh.setMatrixAt(k, dummy.matrix);
  }
  mesh.visible = false;
  scene.add(mesh);
  return mesh;
}

/** Ash drifting in a box round the camera, and ash lying on the floors (purged, §3 D-02). */
export class AshFall {
  readonly mesh: InstancedMesh;
  readonly patches: InstancedMesh;
  private readonly pos: Float32Array;
  private readonly box = 9;
  constructor(scene: Scene, floorPoints: readonly Vector3[]) {
    const rng = stream('fx:ash');
    this.mesh = inst(new BoxGeometry(0.012, 0.012, 0.002), '#6A6862', WB.ashFlakes);
    this.pos = new Float32Array(WB.ashFlakes * 3);
    for (let i = 0; i < this.pos.length; i++) this.pos[i] = rng.range(-this.box / 2, this.box / 2);
    this.patches = inst(new BoxGeometry(1, 0.003, 1), '#7A7770', floorPoints.length);
    floorPoints.forEach((p, i) => {
      dummy.position.copy(p).setY(p.y + 0.002);
      dummy.rotation.set(0, rng.range(0, Math.PI), 0);
      dummy.scale.set(rng.range(0.6, 1.6), 1, rng.range(0.5, 1.2));
      dummy.updateMatrix();
      this.patches.setMatrixAt(i, dummy.matrix);
    });
    dummy.scale.set(1, 1, 1);
    this.mesh.visible = this.patches.visible = false;
    scene.add(this.mesh, this.patches);
  }
  set visible(v: boolean) { this.mesh.visible = this.patches.visible = v; }
  update(dt: number, timeS: number, cam: Vector3, floorY: number): void {
    if (!this.mesh.visible) return;
    const h = this.box / 2;
    for (let i = 0; i < WB.ashFlakes; i++) {
      const o = i * 3;
      this.pos[o + 1]! -= dt * 0.18;
      this.pos[o]! += Math.sin(timeS * 0.7 + i) * dt * 0.05;
      if (this.pos[o + 1]! < -h) this.pos[o + 1]! += this.box;
      const x = cam.x + this.pos[o]!, y = Math.max(floorY + 0.02, floorY + 1.6 + this.pos[o + 1]! * 0.34), z = cam.z + this.pos[o + 2]!;
      dummy.position.set(x, y, z);
      dummy.rotation.set(timeS + i, i, 0);
      dummy.updateMatrix();
      this.mesh.setMatrixAt(i, dummy.matrix);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

/** The ink shards of a banished face, lying where he stood (§13 Level 3, Banish). */
export function shards(scene: Scene, at: Vector3): InstancedMesh {
  const rng = stream('fx:shards');
  const mesh = inst(new BoxGeometry(0.07, 0.008, 0.035), '#050505', WRAITH.shatterPieces);
  for (let i = 0; i < WRAITH.shatterPieces; i++) {
    const r = Math.sqrt(rng.next()) * 1.4, a = rng.range(0, Math.PI * 2);
    dummy.position.set(at.x + Math.cos(a) * r, at.y + 0.004, at.z + Math.sin(a) * r);
    dummy.rotation.set(rng.range(-0.2, 0.2), rng.range(0, Math.PI), rng.range(-0.2, 0.2));
    dummy.scale.setScalar(rng.range(0.6, 2.2));
    dummy.updateMatrix();
    mesh.setMatrixAt(i, dummy.matrix);
  }
  dummy.scale.setScalar(1);
  mesh.visible = false;
  scene.add(mesh);
  return mesh;
}

/** The candle flames of the long ward: one instanced mesh; each flame shrinks and flickers as
    Maren passes (they gutter), then recovers. */
export class Flames {
  readonly mesh: InstancedMesh;
  readonly gutter: Float32Array;
  constructor(scene: Scene, readonly at: readonly Vector3[]) {
    this.mesh = inst(new SphereGeometry(K.candle.flameM / 2, 6, 4), '#F2C57C', at.length, 3);
    this.gutter = new Float32Array(at.length);
    scene.add(this.mesh);
  }
  /** `bright` 1 keeps every flame full (Listen: the candles burn steady). */
  update(dt: number, timeS: number, maren: Vector3, bright: boolean): void {
    for (let i = 0; i < this.at.length; i++) {
      const p = this.at[i]!;
      if (!bright && Math.hypot(maren.x - p.x, maren.z - p.z) < WB.candleGutterM) this.gutter[i] = WB.candleGutterS;
      else this.gutter[i] = Math.max(0, this.gutter[i]! - dt);
      const g = this.gutter[i]! / WB.candleGutterS;
      const flick = 1 + Math.sin(timeS * 13 + i * 1.7) * 0.08 * (1 + g * 3);
      const s = (1 - g * 0.75) * flick;
      dummy.position.copy(p);
      dummy.rotation.set(0, 0, Math.sin(timeS * 9 + i) * g * 0.4);
      dummy.scale.set(s * 0.7, s * 1.4, s * 0.7);
      dummy.updateMatrix();
      this.mesh.setMatrixAt(i, dummy.matrix);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
  /** 0..1: how lit the ward is now (for its pooled lights). */
  level(): number { let s = 0; for (const g of this.gutter) s += 1 - (g / WB.candleGutterS) * 0.75; return s / Math.max(1, this.gutter.length); }
}

/** The purge gas filling the cell: white puffs that grow and settle. */
export class Gas {
  readonly mesh: InstancedMesh;
  private t = -1;
  private readonly seeds: Vector3[] = [];
  constructor(scene: Scene, private readonly centre: Vector3, private readonly half: Vector3) {
    const rng = stream('fx:gas');
    this.mesh = inst(new SphereGeometry(0.5, 8, 6), '#E8E4D8', 48);
    for (let i = 0; i < 48; i++) this.seeds.push(new Vector3(rng.range(-1, 1), rng.next(), rng.range(-1, 1)));
    this.mesh.visible = false;
    scene.add(this.mesh);
  }
  start(): void { this.t = 0; this.mesh.visible = true; }
  update(dt: number): void {
    if (this.t < 0) return;
    this.t += dt;
    const grow = Math.min(1, this.t / 4);
    this.seeds.forEach((s, i) => {
      dummy.position.set(this.centre.x + s.x * this.half.x, this.centre.y + s.y * this.half.y * grow, this.centre.z + s.z * this.half.z);
      dummy.scale.setScalar(0.2 + grow * (0.8 + (i % 5) * 0.15));
      dummy.rotation.set(0, 0, 0);
      dummy.updateMatrix();
      this.mesh.setMatrixAt(i, dummy.matrix);
    });
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}

export { Matrix4, Quaternion };
