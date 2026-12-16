/* Ink pass 1, the G-buffer (§5): one scene pass writes lit colour, albedo, view-space normals and
   an object ID to multiple render targets. Pass 3 (layer A, inverted-hull contours) lives here
   too, because a hull is geometry drawn into the same pass with its own G-buffer values.

   Attachments (24 bytes a sample, under WebGPU's 32-byte limit):
     output  rgba16f  lit colour from three's lights and shadows (linear)
     albedo  rgba8    surface colour before lighting
     normal  rgba16f  view-space normal packed to 0..1
     id      rgba8    r: object hash, g: 1 on contour hulls, b: 1 on Echo traces,
                      a: 1 on ordinary surfaces, 0.5 on live documents (shown as written) */

import {
  BackSide, DoubleSide, Mesh, NoColorSpace, UnsignedByteType, type BufferGeometry, type Texture, type Camera, type Object3D, type Scene,
} from 'three';
import { MeshBasicNodeMaterial, MeshStandardNodeMaterial, type Node, type NodeMaterial, type PassNode } from 'three/webgpu';
import {
  diffuseColor, packNormalToRGB, float, fract, mix, modelPosition, modelViewMatrix, mrt, normalLocal, normalView,
  output, pass, positionLocal, smoothstep, uniform, vec3, vec4, dot, sin,
} from 'three/tsl';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
import { colourUniform } from '../renderer';
import { CONTOUR_PX_MAX, CONTOUR_PX_MIN, INK } from '../../core/tuning';

export const GBUFFER_VERSION = 1;

/** Per-object hash from the object's world position: stable, needs no per-material setup. */
const objectHash = fract(sin(dot(modelPosition, vec3(12.9898, 78.233, 37.719))).mul(43758.5453));

export function createGBuffer(scene: Scene, camera: Camera): PassNode {
  const p = pass(scene, camera);
  p.setMRT(mrt({
    output,
    albedo: vec4(diffuseColor.rgb, 1),
    normal: vec4(packNormalToRGB(normalView), 1),
    id: vec4(objectHash, 0, 0, 1),
  }));
  for (const name of ['albedo', 'id'] as const) {
    const t = p.getTexture(name);
    t.type = UnsignedByteType;
    t.colorSpace = NoColorSpace;
  }
  return p;
}

/* ---------- Layer A: inverted-hull contours ---------- */

/** Ink colour for hulls; set by the pipeline from the zone's ink. */
export const hullInk = colourUniform('#000000');
/** The camera projection's [1][1] term (1 / tan(fov / 2)); set by the pipeline every frame. */
export const hullProjYY = uniform(1);

const hullMaterials = new Map<number, MeshBasicNodeMaterial>();

/** A back-face hull pushed out along smooth normals. Its width is CONTOUR_PX_MAX at
    INK.hullNearM, thinning to CONTOUR_PX_MIN at INK.hullFarM, in 1080p pixels. */
function hullMaterial(objectScale: number, weight: number): MeshBasicNodeMaterial {
  const key = Math.round(objectScale * 1000) * 1000 + Math.round(weight * 100);
  const cached = hullMaterials.get(key);
  if (cached) return cached;
  const m = new MeshBasicNodeMaterial({ side: BackSide });
  const viewDepth = modelViewMatrix.mul(vec4(positionLocal, 1)).z.negate().max(0.01);
  const px = mix(float(CONTOUR_PX_MAX), float(CONTOUR_PX_MIN), smoothstep(INK.hullNearM, INK.hullFarM, viewDepth));
  /* World size of one 1080p pixel at this depth: 2 tan(fov/2) * depth / 1080, with
     2 tan(fov/2) = 2 / projection[1][1]. */
  const pxWorld = viewDepth.mul(2).div(hullProjYY).div(1080);
  m.positionNode = positionLocal.add(normalLocal.mul(px.mul(weight).mul(pxWorld).div(objectScale)));
  m.colorNode = vec4(hullInk, 1);
  m.mrtNode = mrt({ albedo: vec4(0, 0, 0, 1), id: vec4(0, 1, 0, 1) });
  hullMaterials.set(key, m);
  return m;
}

const smoothCache = new WeakMap<BufferGeometry, BufferGeometry>();

/** Geometry with welded vertices and averaged normals, so the pushed-out hull never cracks at
    hard edges. */
function smoothGeometry(g: BufferGeometry): BufferGeometry {
  const hit = smoothCache.get(g);
  if (hit) return hit;
  const pos = g.clone();
  for (const name of Object.keys(pos.attributes)) if (name !== 'position') pos.deleteAttribute(name);
  const welded = mergeVertices(pos, 1e-4);
  welded.computeVertexNormals();
  smoothCache.set(g, welded);
  return welded;
}

/** Adds a contour hull to every mesh under root (characters and props, §5 pass 3). A mesh's
    userData.inkWeight widens its hull (the Angels' heaviest ink, §7). */
export function addContourHull(root: Object3D): void {
  const meshes: Mesh[] = [];
  root.traverse((o) => { if ((o as Mesh).isMesh && !o.userData.inkHull && !o.userData.noInkHull) meshes.push(o as Mesh); });
  for (const mesh of meshes) {
    mesh.updateWorldMatrix(true, false);
    const s = mesh.matrixWorld.getMaxScaleOnAxis();
    const weight = typeof mesh.userData.inkWeight === 'number' ? mesh.userData.inkWeight : 1;
    const hull = new Mesh(smoothGeometry(mesh.geometry), hullMaterial(s, weight));
    hull.userData.inkHull = true;
    hull.castShadow = false;
    hull.receiveShadow = false;
    hull.frustumCulled = mesh.frustumCulled;
    /* Blend shapes (faces): the hull shares the mesh's weights, so it follows the mouth. */
    if (mesh.morphTargetInfluences) {
      hull.morphTargetInfluences = mesh.morphTargetInfluences;
      hull.morphTargetDictionary = mesh.morphTargetDictionary;
    }
    mesh.add(hull);
  }
}

/** Spot blacks: solid ink masses, as a printed comic fills dark hair, pupils and open mouths.
    `amount` (0..1, per fragment) is written into the hull channel, so the compose pass draws it
    as line ink. */
export function spotBlack(m: NodeMaterial, amount: Node<'float'>): void {
  m.mrtNode = mrt({ id: vec4(objectHash, amount, 0, 1) });
}

/** Creatures (§5 "every enemy reads as a black silhouette"): flagged with id.a = 0.75, so the
    compose pass fills their shadow and mid bands with solid ink and leaves only the lit side as
    paper and hatching. */
export function silhouetteInk(m: NodeMaterial): void {
  m.mrtNode = mrt({ id: vec4(objectHash, 0, 0, 0.75) });
}

/** A live document surface (§9 feature 9): lit by the bands like everything else, but its
    texture is shown as written instead of being redrawn as ink, so the handwriting stays
    legible. Flagged with id.a = 0.5. */
export function documentMaterial(map: Texture): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ map, roughness: 0.95, metalness: 0 });
  m.mrtNode = mrt({ id: vec4(objectHash, 0, 0, 0.5) });
  return m;
}

/** Echo traces (§5 viewfinder): drawn only in the trace pass, flagged in the id target. */
export function traceMaterial(): MeshBasicNodeMaterial {
  const m = new MeshBasicNodeMaterial({ side: DoubleSide });
  m.colorNode = vec4(1, 1, 1, 1);
  m.mrtNode = mrt({ albedo: vec4(0, 0, 0, 1), id: vec4(0, 0, 1, 1) });
  return m;
}
