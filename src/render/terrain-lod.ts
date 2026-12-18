/* Terrain rendering (§12 "1 m grid near the player with coarser rings"). One patch of
   patchQuads x patchQuads quads is instanced over a quadtree of tiles around the player:
   level 0 tiles have 1 m spacing, and each level doubles it. Vertices morph toward the next
   level's grid as they approach the end of their level's range (CDLOD), so neighbouring levels
   meet without cracks. Heights are read in the vertex shader from the 1 m heightfield, the
   same data physics uses. The whole terrain is one draw call. It receives shadows but casts
   none: at dusk a low sun's terrain shadows run past the shadow map and end on a straight
   line, and slopes facing away from the sun already darken by their normal (DECISIONS.md). */

import {
  DataTexture, FloatType, LinearMipmapLinearFilter, InstancedBufferAttribute, InstancedBufferGeometry, LinearFilter, Mesh, NearestFilter,
  RedFormat, RGBAFormat, UnsignedByteType, BufferAttribute, Frustum, Box3, Vector3, Matrix4, type Camera, ClampToEdgeWrapping,
  NoColorSpace,
} from 'three';
import { MeshStandardNodeMaterial, type Node } from 'three/webgpu';
import {
  attribute, cameraViewMatrix, clamp, exp2, float, fract, instancedBufferAttribute, ivec2, mix, normalize, smoothstep, texture,
  textureLoad, uniform, varying, vec2, vec3, vec4, max, length,
} from 'three/tsl';
import { TERRAIN as T, RIDGE_LAYOUT as L } from '../core/tuning';
import { colourUniform } from './renderer';
import type { RidgeTerrain } from '../gen/terrain';

export const TERRAIN_LOD_VERSION = 1;
const MAX_TILES = 512;

interface Tile { x0: number; z0: number; level: number }

export class TerrainLod {
  readonly mesh: Mesh;
  readonly heightTex: DataTexture;
  readonly normalTex: DataTexture;
  readonly surfaceTex: DataTexture;
  private readonly tiles: InstancedBufferAttribute;
  private readonly geometry: InstancedBufferGeometry;
  private readonly camXZ = uniform(new Vector3());
  private readonly lastCam = new Vector3(Infinity, 0, Infinity);
  private readonly minMax = new Map<string, [number, number]>();
  private readonly frustum = new Frustum();
  private readonly box = new Box3();
  private readonly projView = new Matrix4();
  private readonly rootSize: number;
  /** Tiles drawn in the last update, and the triangles they hold. */
  stats = { tiles: 0, triangles: 0 };

  constructor(private readonly field: RidgeTerrain) {
    const n = field.n;
    this.heightTex = new DataTexture(field.heights, n, n, RedFormat, FloatType);
    this.heightTex.magFilter = this.heightTex.minFilter = NearestFilter;
    this.heightTex.generateMipmaps = false;
    this.heightTex.needsUpdate = true;
    /* Normals at 1 m, packed to RGBA8, filtered per pixel. */
    const nrm = new Uint8Array(n * n * 4);
    const h = field.heights;
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
      const hl = h[j * n + Math.max(0, i - 1)]!, hr = h[j * n + Math.min(n - 1, i + 1)]!;
      const hd = h[Math.max(0, j - 1) * n + i]!, hu = h[Math.min(n - 1, j + 1) * n + i]!;
      const dx = (hr - hl) / (2 * field.cellM), dz = (hu - hd) / (2 * field.cellM);
      const len = Math.hypot(dx, 1, dz);
      const k = (j * n + i) * 4;
      nrm[k] = Math.round((-dx / len * 0.5 + 0.5) * 255);
      nrm[k + 1] = Math.round((1 / len * 0.5 + 0.5) * 255);
      nrm[k + 2] = Math.round((-dz / len * 0.5 + 0.5) * 255);
      nrm[k + 3] = 255;
    }
    this.normalTex = dataTex(nrm, n, true);
    this.surfaceTex = dataTex(field.surface, n);

    /* The patch: (Q + 1)^2 vertices carrying their grid coordinates. */
    const Q = T.patchQuads;
    const grid = new Float32Array((Q + 1) * (Q + 1) * 2);
    const pos = new Float32Array((Q + 1) * (Q + 1) * 3);
    for (let j = 0; j <= Q; j++) for (let i = 0; i <= Q; i++) {
      const k = j * (Q + 1) + i;
      grid[k * 2] = i; grid[k * 2 + 1] = j;
      pos[k * 3] = i; pos[k * 3 + 2] = j;
    }
    const idx: number[] = [];
    for (let j = 0; j < Q; j++) for (let i = 0; i < Q; i++) {
      const a = j * (Q + 1) + i, b = a + 1, c = a + Q + 1, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
    this.geometry = new InstancedBufferGeometry();
    this.geometry.setAttribute('position', new BufferAttribute(pos, 3));
    this.geometry.setAttribute('grid', new BufferAttribute(grid, 2));
    this.geometry.setIndex(idx);
    this.tiles = new InstancedBufferAttribute(new Float32Array(MAX_TILES * 4), 4);
    this.tiles.setUsage(35048); // DynamicDrawUsage
    this.geometry.setAttribute('tile', this.tiles);
    this.geometry.instanceCount = 0;
    this.rootSize = Q * 2 ** (T.lodLevels - 1) * field.cellM;

    this.mesh = new Mesh(this.geometry, this.material());
    this.mesh.frustumCulled = false;
    this.mesh.receiveShadow = true;
    this.mesh.castShadow = false;
    this.mesh.name = 'terrain';
  }

  private material(): MeshStandardNodeMaterial {
    const f = this.field;
    const m = new MeshStandardNodeMaterial({ roughness: 1, metalness: 0 });
    const tile = instancedBufferAttribute(this.tiles, 'vec4') as unknown as Node<'vec4'>;
    const g = attribute('grid', 'vec2');
    const spacing = tile.z;
    const level = tile.w;
    const range = exp2(level).mul(T.lodRange0M);
    const xz0 = tile.xy.add(g.mul(spacing));
    const dist = length(xz0.sub(this.camXZ.xz));
    const morph = clamp(dist.sub(range.mul(T.morphStart)).div(range.mul(1 - T.morphStart)), 0, 1);
    const odd = fract(g.mul(0.5)).mul(2);
    const xzSnap = xz0.sub(odd.mul(spacing));
    const texel = (p: Node<'vec2'>) => ivec2(clamp(p.sub(f.origin).div(f.cellM).round(), 0, f.n - 1));
    const h0 = textureLoad(this.heightTex, texel(xz0)).r;
    const h1 = textureLoad(this.heightTex, texel(xzSnap)).r;
    const xz = mix(xz0, xzSnap, morph) as Node<'vec2'>;
    const y = mix(h0, h1, morph);
    m.positionNode = vec3(xz.x, y, xz.y);
    const worldXZ = varying(xz, 'vTerrainXZ');
    const uv = worldXZ.sub(f.origin).div(f.cellM).add(0.5).div(f.n);
    const nWorld = normalize(texture(this.normalTex, uv).xyz.mul(2).sub(1));
    m.normalNode = normalize(cameraViewMatrix.mul(vec4(nWorld, 0)).xyz);
    /* Surface colour: grass, sediment as dirt, steep ground as rock, the road, gravel pads and
       the lake bed. The ink bands keep only a little of it (§5), so the colours stay muted. */
    const s = texture(this.surfaceTex, uv);
    const C = T.colours;
    const slope = float(1).sub(nWorld.y);
    let col = mix(colourUniform(C.grass), colourUniform(C.dirt), s.g);
    col = mix(col, colourUniform(C.rock), smoothstep(0.25, 0.45, slope));
    col = mix(col, colourUniform(C.road), max(s.r, s.b.mul(0.8)));
    col = mix(col, colourUniform(C.shore), s.a);
    m.colorNode = vec4(col, 1);
    return m;
  }

  /** Selects tiles for this camera. Cheap; re-selects only after the camera moves 1 m. */
  update(camera: Camera): void {
    const p = camera.position;
    this.camXZ.value.set(p.x, 0, p.z);
    this.projView.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.projView);
    const out: Tile[] = [];
    this.select(this.field.origin, this.field.origin, T.lodLevels - 1, p, out);
    const arr = this.tiles.array as Float32Array;
    const count = Math.min(MAX_TILES, out.length);
    for (let k = 0; k < count; k++) {
      const t = out[k]!;
      arr[k * 4] = t.x0; arr[k * 4 + 1] = t.z0; arr[k * 4 + 2] = 2 ** t.level * this.field.cellM; arr[k * 4 + 3] = t.level;
    }
    this.tiles.needsUpdate = true;
    this.tiles.clearUpdateRanges();
    this.tiles.addUpdateRange(0, count * 4);
    this.geometry.instanceCount = count;
    this.stats = { tiles: count, triangles: count * T.patchQuads * T.patchQuads * 2 };
    this.lastCam.copy(p);
  }

  private select(x0: number, z0: number, level: number, cam: Vector3, out: Tile[]): void {
    const size = T.patchQuads * 2 ** level * this.field.cellM;
    const end = this.field.origin + (this.field.n - 1) * this.field.cellM;
    if (x0 >= end || z0 >= end) return;
    const [lo, hi] = this.heightRange(x0, z0, size, level);
    this.box.min.set(x0, lo, z0);
    this.box.max.set(x0 + size, hi, z0 + size);
    if (!this.frustum.intersectsBox(this.box)) return;
    const dx = Math.max(x0 - cam.x, 0, cam.x - (x0 + size));
    const dz = Math.max(z0 - cam.z, 0, cam.z - (z0 + size));
    const d = Math.hypot(dx, dz);
    if (level === 0 || d > T.lodRange0M * 2 ** (level - 1)) {
      out.push({ x0, z0, level });
      return;
    }
    const h = size / 2;
    this.select(x0, z0, level - 1, cam, out);
    this.select(x0 + h, z0, level - 1, cam, out);
    this.select(x0, z0 + h, level - 1, cam, out);
    this.select(x0 + h, z0 + h, level - 1, cam, out);
  }

  /** Height bounds of a tile, sampled on a coarse stride and cached. */
  private heightRange(x0: number, z0: number, size: number, level: number): [number, number] {
    const key = `${x0},${z0},${level}`;
    const hit = this.minMax.get(key);
    if (hit) return hit;
    const f = this.field;
    let lo = Infinity, hi = -Infinity;
    const step = Math.max(1, size / 16);
    for (let z = z0; z <= z0 + size; z += step) for (let x = x0; x <= x0 + size; x += step) {
      const i = Math.min(f.n - 1, Math.max(0, Math.round((x - f.origin) / f.cellM)));
      const j = Math.min(f.n - 1, Math.max(0, Math.round((z - f.origin) / f.cellM)));
      const v = f.heights[j * f.n + i]!;
      if (v < lo) lo = v;
      if (v > hi) hi = v;
    }
    const r: [number, number] = [lo - 4, hi + 4];
    this.minMax.set(key, r);
    return r;
  }

  get rootSizeM(): number { return this.rootSize; }
  /** Lake water level, for the water plane. */
  get lakeLevel(): number { return L.lake.levelM; }
}

function dataTex(data: Uint8Array, n: number, mipmaps = false): DataTexture {
  const t = new DataTexture(data, n, n, RGBAFormat, UnsignedByteType);
  t.magFilter = LinearFilter;
  /* Far terrain reads averaged normals, so 1 m detail does not shimmer into Sobel noise. */
  t.minFilter = mipmaps ? LinearMipmapLinearFilter : LinearFilter;
  t.wrapS = t.wrapT = ClampToEdgeWrapping;
  t.colorSpace = NoColorSpace;
  t.generateMipmaps = mipmaps;
  t.needsUpdate = true;
  return t;
}
