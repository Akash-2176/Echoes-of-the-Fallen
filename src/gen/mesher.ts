/* Field meshing (§12, §10 "signed distance fields meshed by marching cubes in WebGPU compute,
   Will Usher's WebGPU marching cubes is the reference").

   GPU path: one compute pass evaluates the field at every grid corner; a second classifies
   every voxel against the derived case table and appends its triangles with an atomic
   counter. Each triangle is written as three global edge ids plus a sort key (voxel * 16 +
   triangle), so after read-back the triangles are sorted into voxel order: the atomic order
   never reaches the output, and the mesh is deterministic.

   CPU path: the same steps in JavaScript, used by the tests as the reference the GPU output is
   compared with, and as the source of truth for the geometry maths shared by both (welding by
   edge id, vertex placement, normals from the field gradient, ambient occlusion from the field,
   and quadric simplification to a triangle budget). */

import { buildCaseTable, CORNERS, EDGES, evalSdf, MC_MAX_TRIS, SDF_WGSL_PRELUDE, sdfToWgsl, type Sdf, type Vec3 } from './sdf';

export const MESHER_VERSION = 1;

export interface Grid {
  min: Vec3;
  max: Vec3;
  /** Cells along x, y, z (the §12 "48 cubed" grid is [48, 48, 48]). */
  n: readonly [number, number, number];
}

export interface IndexedMesh {
  positions: Float32Array;
  indices: Uint32Array;
}

export interface MeshAttributes extends IndexedMesh {
  normals: Float32Array;
  /** 0 fully occluded .. 1 open, per vertex. */
  ao: Float32Array;
}

const TABLE = buildCaseTable();
const TABLE_STRIDE = 1 + MC_MAX_TRIS * 3;

/** The case table packed for the GPU: per case [triangle count, edge ids...]. */
export function packedCaseTable(): Int32Array {
  const out = new Int32Array(256 * TABLE_STRIDE).fill(-1);
  TABLE.forEach((tris, cfg) => {
    if (tris.length / 3 > MC_MAX_TRIS) throw new Error(`case ${cfg}: ${tris.length / 3} triangles`);
    out[cfg * TABLE_STRIDE] = tris.length / 3;
    tris.forEach((e, i) => { out[cfg * TABLE_STRIDE + 1 + i] = e; });
  });
  return out;
}

const cell = (g: Grid, a: 0 | 1 | 2): number => ((g.max[a] as number) - (g.min[a] as number)) / (g.n[a] as number);

/* ---------- CPU reference ---------- */

export function fieldCpu(sdf: Sdf, g: Grid): Float32Array {
  const [nx, ny, nz] = g.n;
  const sx = nx + 1, sy = ny + 1, sz = nz + 1;
  const v = new Float32Array(sx * sy * sz);
  const cx = cell(g, 0), cy = cell(g, 1), cz = cell(g, 2);
  for (let k = 0; k < sz; k++) for (let j = 0; j < sy; j++) for (let i = 0; i < sx; i++) {
    v[(k * sy + j) * sx + i] = evalSdf(sdf, g.min[0] + i * cx, g.min[1] + j * cy, g.min[2] + k * cz);
  }
  return v;
}

/** Triangles as global edge ids, in voxel order (the order the GPU result is sorted into). */
export function trianglesCpu(values: Float32Array, g: Grid): Uint32Array {
  const [nx, ny, nz] = g.n;
  const sx = nx + 1, sy = ny + 1;
  const out: number[] = [];
  for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    let cfg = 0;
    for (let c = 0; c < 8; c++) {
      const [ox, oy, oz] = CORNERS[c] as Vec3;
      if ((values[((k + oz) * sy + (j + oy)) * sx + (i + ox)] as number) < 0) cfg |= 1 << c;
    }
    for (const e of TABLE[cfg] as number[]) out.push(globalEdge(i, j, k, e, sx, sy));
  }
  return Uint32Array.from(out);
}

function globalEdge(i: number, j: number, k: number, e: number, sx: number, sy: number): number {
  const [lo, hi] = EDGES[e] as readonly [number, number];
  const [ox, oy, oz] = CORNERS[lo] as Vec3;
  const axis = (lo ^ hi) === 1 ? 0 : (lo ^ hi) === 2 ? 1 : 2;
  return (((k + oz) * sy + (j + oy)) * sx + (i + ox)) * 3 + axis;
}

/** Welds triangles by edge id and places each vertex where the field crosses zero. */
export function weld(values: Float32Array, g: Grid, tris: Uint32Array): IndexedMesh {
  const [nx, ny] = g.n;
  const sx = nx + 1, sy = ny + 1;
  const cs = [cell(g, 0), cell(g, 1), cell(g, 2)];
  const index = new Map<number, number>();
  const pos: number[] = [];
  const idx = new Uint32Array(tris.length);
  for (let t = 0; t < tris.length; t++) {
    const id = tris[t] as number;
    let vi = index.get(id);
    if (vi === undefined) {
      vi = index.size;
      index.set(id, vi);
      const axis = id % 3;
      const p = (id - axis) / 3;
      const i = p % sx, j = Math.floor(p / sx) % sy, k = Math.floor(p / (sx * sy));
      const step = axis === 0 ? 1 : axis === 1 ? sx : sx * sy;
      const a = values[p] as number, b = values[p + step] as number;
      const tt = a / (a - b);
      const c = [i, j, k];
      c[axis] = (c[axis] as number) + tt;
      pos.push(g.min[0] + (c[0] as number) * (cs[0] as number), g.min[1] + (c[1] as number) * (cs[1] as number), g.min[2] + (c[2] as number) * (cs[2] as number));
    }
    idx[t] = vi;
  }
  /* Drop triangles collapsed by a vertex sitting exactly on a corner. */
  const keep: number[] = [];
  for (let t = 0; t < idx.length; t += 3) {
    const a = idx[t] as number, b = idx[t + 1] as number, c = idx[t + 2] as number;
    if (a !== b && b !== c && a !== c) keep.push(a, b, c);
  }
  return { positions: Float32Array.from(pos), indices: Uint32Array.from(keep) };
}

/* ---------- GPU path ---------- */

const WG = 64;
/* WebGPU flag values from the specification (GPUBufferUsage, GPUShaderStage, GPUMapMode);
   the TypeScript DOM library declares the types but not these constant objects. */
const BUF = { MAP_READ: 0x1, COPY_SRC: 0x4, COPY_DST: 0x8, UNIFORM: 0x40, STORAGE: 0x80 } as const;
const STAGE_COMPUTE = 0x4;
const MAP_READ = 0x1;

function shaderSource(sdf: Sdf): string {
  return /* wgsl */ `
${SDF_WGSL_PRELUDE}
${sdfToWgsl(sdf, 'field')}
struct Params { minp: vec4f, cellsz: vec4f, dims: vec4u, capacity: u32, pad0: u32, pad1: u32, pad2: u32 };
@group(0) @binding(0) var<uniform> P: Params;
@group(0) @binding(1) var<storage, read_write> values: array<f32>;
@group(0) @binding(2) var<storage, read> table: array<i32>;
@group(0) @binding(3) var<storage, read_write> counter: atomic<u32>;
@group(0) @binding(4) var<storage, read_write> tris: array<u32>;

@compute @workgroup_size(${WG})
fn evalField(@builtin(global_invocation_id) gid: vec3u) {
  let sx = P.dims.x + 1u; let sy = P.dims.y + 1u; let sz = P.dims.z + 1u;
  let id = gid.x;
  if (id >= sx * sy * sz) { return; }
  let i = id % sx; let j = (id / sx) % sy; let k = id / (sx * sy);
  let p = P.minp.xyz + vec3f(f32(i), f32(j), f32(k)) * P.cellsz.xyz;
  values[id] = field(p);
}

const CORNER = array<vec3u, 8>(vec3u(0u,0u,0u), vec3u(1u,0u,0u), vec3u(0u,1u,0u), vec3u(1u,1u,0u), vec3u(0u,0u,1u), vec3u(1u,0u,1u), vec3u(0u,1u,1u), vec3u(1u,1u,1u));
const EDGE_LO = array<u32, 12>(${EDGES.map(([lo]) => `${lo}u`).join(', ')});
const EDGE_AXIS = array<u32, 12>(${EDGES.map(([lo, hi]) => `${(lo ^ hi) === 1 ? 0 : (lo ^ hi) === 2 ? 1 : 2}u`).join(', ')});

@compute @workgroup_size(${WG})
fn emitTriangles(@builtin(global_invocation_id) gid: vec3u) {
  let nx = P.dims.x; let ny = P.dims.y; let nz = P.dims.z;
  let v = gid.x;
  if (v >= nx * ny * nz) { return; }
  let i = v % nx; let j = (v / nx) % ny; let k = v / (nx * ny);
  let sx = nx + 1u; let sy = ny + 1u;
  var cfg = 0u;
  for (var c = 0u; c < 8u; c++) {
    let o = CORNER[c];
    if (values[((k + o.z) * sy + (j + o.y)) * sx + (i + o.x)] < 0.0) { cfg |= (1u << c); }
  }
  let base = cfg * ${TABLE_STRIDE}u;
  let count = u32(table[base]);
  for (var t = 0u; t < count; t++) {
    let slot = atomicAdd(&counter, 1u);
    if (slot >= P.capacity) { continue; }
    for (var m = 0u; m < 3u; m++) {
      let e = u32(table[base + 1u + t * 3u + m]);
      let o = CORNER[EDGE_LO[e]];
      tris[slot * 4u + m] = (((k + o.z) * sy + (j + o.y)) * sx + (i + o.x)) * 3u + EDGE_AXIS[e];
    }
    tris[slot * 4u + 3u] = v * 16u + t;
  }
}
`;
}

export interface GpuMeshResult {
  values: Float32Array;
  /** Edge-id triangles sorted into voxel order. */
  tris: Uint32Array;
  gpuMs: number;
}

/** Evaluates the field and runs marching cubes on the GPU. */
export async function meshOnGpu(device: GPUDevice, sdf: Sdf, g: Grid): Promise<GpuMeshResult> {
  const t0 = performance.now();
  const [nx, ny, nz] = g.n;
  const corners = (nx + 1) * (ny + 1) * (nz + 1);
  const voxels = nx * ny * nz;
  let capacity = Math.max(4096, Math.ceil(voxels * 0.6));
  const module = device.createShaderModule({ code: shaderSource(sdf), label: 'sdf-mesher' });
  const info = await module.getCompilationInfo();
  const errors = info.messages.filter((m) => m.type === 'error');
  if (errors.length) throw new Error(`sdf-mesher WGSL: ${errors.map((e) => `${e.lineNum}:${e.linePos} ${e.message}`).join('; ')}`);
  const layout = device.createBindGroupLayout({
    entries: [
      { binding: 0, visibility: STAGE_COMPUTE, buffer: { type: 'uniform' } },
      { binding: 1, visibility: STAGE_COMPUTE, buffer: { type: 'storage' } },
      { binding: 2, visibility: STAGE_COMPUTE, buffer: { type: 'read-only-storage' } },
      { binding: 3, visibility: STAGE_COMPUTE, buffer: { type: 'storage' } },
      { binding: 4, visibility: STAGE_COMPUTE, buffer: { type: 'storage' } },
    ],
  });
  const pl = device.createPipelineLayout({ bindGroupLayouts: [layout] });
  const evalPipe = await device.createComputePipelineAsync({ layout: pl, compute: { module, entryPoint: 'evalField' } });
  const emitPipe = await device.createComputePipelineAsync({ layout: pl, compute: { module, entryPoint: 'emitTriangles' } });

  const table = packedCaseTable();
  const tableBuf = device.createBuffer({ size: table.byteLength, usage: BUF.STORAGE | BUF.COPY_DST });
  device.queue.writeBuffer(tableBuf, 0, table);
  const valuesBuf = device.createBuffer({ size: corners * 4, usage: BUF.STORAGE | BUF.COPY_SRC });

  for (;;) {
    const params = new ArrayBuffer(64);
    const pf = new Float32Array(params), pu = new Uint32Array(params);
    pf.set([g.min[0], g.min[1], g.min[2], 0, cell(g, 0), cell(g, 1), cell(g, 2), 0], 0);
    pu.set([nx, ny, nz, 0, capacity, 0, 0, 0], 8);
    const paramBuf = device.createBuffer({ size: 64, usage: BUF.UNIFORM | BUF.COPY_DST });
    device.queue.writeBuffer(paramBuf, 0, params);
    const counterBuf = device.createBuffer({ size: 4, usage: BUF.STORAGE | BUF.COPY_SRC | BUF.COPY_DST });
    device.queue.writeBuffer(counterBuf, 0, new Uint32Array([0]));
    const trisBuf = device.createBuffer({ size: capacity * 16, usage: BUF.STORAGE | BUF.COPY_SRC });
    const bind = device.createBindGroup({
      layout,
      entries: [
        { binding: 0, resource: { buffer: paramBuf } },
        { binding: 1, resource: { buffer: valuesBuf } },
        { binding: 2, resource: { buffer: tableBuf } },
        { binding: 3, resource: { buffer: counterBuf } },
        { binding: 4, resource: { buffer: trisBuf } },
      ],
    });
    const enc = device.createCommandEncoder({ label: 'sdf-mesher' });
    const pass = enc.beginComputePass();
    pass.setBindGroup(0, bind);
    pass.setPipeline(evalPipe);
    pass.dispatchWorkgroups(Math.ceil(corners / WG));
    pass.setPipeline(emitPipe);
    pass.dispatchWorkgroups(Math.ceil(voxels / WG));
    pass.end();
    const countRead = device.createBuffer({ size: 4, usage: BUF.COPY_DST | BUF.MAP_READ });
    enc.copyBufferToBuffer(counterBuf, 0, countRead, 0, 4);
    device.queue.submit([enc.finish()]);
    await countRead.mapAsync(MAP_READ);
    const count = new Uint32Array(countRead.getMappedRange())[0] as number;
    countRead.unmap();
    if (count > capacity) {
      capacity = count;
      for (const b of [paramBuf, counterBuf, trisBuf, countRead]) b.destroy();
      continue;
    }
    const valuesRead = device.createBuffer({ size: corners * 4, usage: BUF.COPY_DST | BUF.MAP_READ });
    const trisRead = device.createBuffer({ size: Math.max(16, count * 16), usage: BUF.COPY_DST | BUF.MAP_READ });
    const enc2 = device.createCommandEncoder();
    enc2.copyBufferToBuffer(valuesBuf, 0, valuesRead, 0, corners * 4);
    if (count > 0) enc2.copyBufferToBuffer(trisBuf, 0, trisRead, 0, count * 16);
    device.queue.submit([enc2.finish()]);
    await Promise.all([valuesRead.mapAsync(MAP_READ), trisRead.mapAsync(MAP_READ)]);
    const values = new Float32Array(valuesRead.getMappedRange().slice(0));
    const raw = new Uint32Array(trisRead.getMappedRange().slice(0, count * 16));
    valuesRead.unmap(); trisRead.unmap();
    for (const b of [paramBuf, counterBuf, trisBuf, countRead, valuesRead, trisRead, valuesBuf, tableBuf]) b.destroy();
    /* Sort by key so the atomic append order never reaches the output. */
    const order = Array.from({ length: count }, (_, i) => i).sort((a, b) => (raw[a * 4 + 3] as number) - (raw[b * 4 + 3] as number));
    const tris = new Uint32Array(count * 3);
    order.forEach((src, dst) => { tris[dst * 3] = raw[src * 4] as number; tris[dst * 3 + 1] = raw[src * 4 + 1] as number; tris[dst * 3 + 2] = raw[src * 4 + 2] as number; });
    return { values, tris, gpuMs: performance.now() - t0 };
  }
}

/* ---------- Field sampling (normals, occlusion) ---------- */

/** Trilinear sample of the corner grid at a world position (clamped to the grid). */
export function sampleField(values: Float32Array, g: Grid, x: number, y: number, z: number): number {
  const [nx, ny, nz] = g.n;
  const sx = nx + 1, sy = ny + 1;
  const fx = Math.min(Math.max((x - g.min[0]) / cell(g, 0), 0), nx - 1e-6);
  const fy = Math.min(Math.max((y - g.min[1]) / cell(g, 1), 0), ny - 1e-6);
  const fz = Math.min(Math.max((z - g.min[2]) / cell(g, 2), 0), nz - 1e-6);
  const i = Math.floor(fx), j = Math.floor(fy), k = Math.floor(fz);
  const tx = fx - i, ty = fy - j, tz = fz - k;
  const at = (a: number, b: number, c: number): number => values[((k + c) * sy + (j + b)) * sx + (i + a)] as number;
  const x00 = at(0, 0, 0) + (at(1, 0, 0) - at(0, 0, 0)) * tx, x10 = at(0, 1, 0) + (at(1, 1, 0) - at(0, 1, 0)) * tx;
  const x01 = at(0, 0, 1) + (at(1, 0, 1) - at(0, 0, 1)) * tx, x11 = at(0, 1, 1) + (at(1, 1, 1) - at(0, 1, 1)) * tx;
  const y0 = x00 + (x10 - x00) * ty, y1 = x01 + (x11 - x01) * ty;
  return y0 + (y1 - y0) * tz;
}

/** Normals from the field gradient and ambient occlusion from the field along each normal
    (§12 "grime in crevices from ambient occlusion baked at generation time"). */
export function shade(m: IndexedMesh, values: Float32Array, g: Grid, aoDistances: readonly number[]): MeshAttributes {
  const n = m.positions.length / 3;
  const normals = new Float32Array(n * 3);
  const ao = new Float32Array(n);
  const h = Math.min(cell(g, 0), cell(g, 1), cell(g, 2));
  for (let v = 0; v < n; v++) {
    const x = m.positions[v * 3] as number, y = m.positions[v * 3 + 1] as number, z = m.positions[v * 3 + 2] as number;
    let gx = sampleField(values, g, x + h, y, z) - sampleField(values, g, x - h, y, z);
    let gy = sampleField(values, g, x, y + h, z) - sampleField(values, g, x, y - h, z);
    let gz = sampleField(values, g, x, y, z + h) - sampleField(values, g, x, y, z - h);
    const len = Math.hypot(gx, gy, gz) || 1;
    gx /= len; gy /= len; gz /= len;
    normals.set([gx, gy, gz], v * 3);
    /* Classic SDF occlusion: how far the field falls short of the step distance, weighted
       less with each step out. */
    let occ = 0, w = 1, wsum = 0;
    for (const d of aoDistances) {
      const s = sampleField(values, g, x + gx * d, y + gy * d, z + gz * d);
      occ += w * Math.max(0, d - s) / d;
      wsum += w;
      w *= 0.6;
    }
    ao[v] = 1 - Math.min(1, occ / wsum);
  }
  return { ...m, normals, ao };
}

/* ---------- Quadric simplification ---------- */

/** Garland-Heckbert edge collapse to at most targetTris triangles. Deterministic: ties break
    on vertex index. Collapses that would flip a neighbouring face are refused. `importance`
    scales a vertex's error, so detail that matters survives longer; Infinity locks a vertex
    (a face's lips), so no collapse ever moves it. */
export function simplify(m: IndexedMesh, targetTris: number, importance?: (x: number, y: number, z: number) => number): IndexedMesh {
  const nv = m.positions.length / 3;
  const pos = Float64Array.from(m.positions);
  const tris = Int32Array.from(m.indices);
  const nt = tris.length / 3;
  const alive = new Uint8Array(nt).fill(1);
  const Q = new Float64Array(nv * 10);
  const vFaces: number[][] = Array.from({ length: nv }, () => []);
  for (let t = 0; t < nt; t++) for (let c = 0; c < 3; c++) (vFaces[tris[t * 3 + c] as number] as number[]).push(t);

  const plane = (t: number): [number, number, number, number] | null => {
    const a = tris[t * 3] as number, b = tris[t * 3 + 1] as number, c = tris[t * 3 + 2] as number;
    const ax = pos[a * 3] as number, ay = pos[a * 3 + 1] as number, az = pos[a * 3 + 2] as number;
    const ux = (pos[b * 3] as number) - ax, uy = (pos[b * 3 + 1] as number) - ay, uz = (pos[b * 3 + 2] as number) - az;
    const vx = (pos[c * 3] as number) - ax, vy = (pos[c * 3 + 1] as number) - ay, vz = (pos[c * 3 + 2] as number) - az;
    let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    const len = Math.hypot(nx, ny, nz);
    if (len < 1e-14) return null;
    nx /= len; ny /= len; nz /= len;
    return [nx, ny, nz, -(nx * ax + ny * ay + nz * az)];
  };
  const weightOf = new Float64Array(nv).fill(1);
  const locked = new Uint8Array(nv);
  if (importance) for (let v = 0; v < nv; v++) {
    const w = importance(pos[v * 3] as number, pos[v * 3 + 1] as number, pos[v * 3 + 2] as number);
    if (w === Infinity) locked[v] = 1;
    else weightOf[v] = w;
  }
  const addQ = (v: number, p: [number, number, number, number], w: number): void => {
    const [a, b, c, d] = p;
    const o = v * 10;
    const q = [a * a, a * b, a * c, a * d, b * b, b * c, b * d, c * c, c * d, d * d];
    for (let i = 0; i < 10; i++) Q[o + i] = (Q[o + i] as number) + (q[i] as number) * w;
  };
  for (let t = 0; t < nt; t++) {
    const p = plane(t);
    if (!p) continue;
    for (let c = 0; c < 3; c++) addQ(tris[t * 3 + c] as number, p, weightOf[tris[t * 3 + c] as number] as number);
  }
  /* Boundary edges (used by one face) get a perpendicular plane so open borders hold shape. */
  const edgeUse = new Map<string, number>();
  const ek = (a: number, b: number): string => (a < b ? `${a},${b}` : `${b},${a}`);
  for (let t = 0; t < nt; t++) for (let c = 0; c < 3; c++) {
    const k = ek(tris[t * 3 + c] as number, tris[t * 3 + ((c + 1) % 3)] as number);
    edgeUse.set(k, (edgeUse.get(k) ?? 0) + 1);
  }

  const cost = (a: number, b: number): { c: number; x: number; y: number; z: number } => {
    const q = new Float64Array(10);
    for (let i = 0; i < 10; i++) q[i] = (Q[a * 10 + i] as number) + (Q[b * 10 + i] as number);
    const err = (x: number, y: number, z: number): number =>
      (q[0] as number) * x * x + 2 * (q[1] as number) * x * y + 2 * (q[2] as number) * x * z + 2 * (q[3] as number) * x
      + (q[4] as number) * y * y + 2 * (q[5] as number) * y * z + 2 * (q[6] as number) * y
      + (q[7] as number) * z * z + 2 * (q[8] as number) * z + (q[9] as number);
    const ax = pos[a * 3] as number, ay = pos[a * 3 + 1] as number, az = pos[a * 3 + 2] as number;
    const bx = pos[b * 3] as number, by = pos[b * 3 + 1] as number, bz = pos[b * 3 + 2] as number;
    const cands: Array<[number, number, number]> = [[ax, ay, az], [bx, by, bz], [(ax + bx) / 2, (ay + by) / 2, (az + bz) / 2]];
    /* Optimal point: solve the 3x3 system when it is well conditioned. */
    const m00 = q[0] as number, m01 = q[1] as number, m02 = q[2] as number, m11 = q[4] as number, m12 = q[5] as number, m22 = q[7] as number;
    const det = m00 * (m11 * m22 - m12 * m12) - m01 * (m01 * m22 - m12 * m02) + m02 * (m01 * m12 - m11 * m02);
    if (Math.abs(det) > 1e-12) {
      const r0 = -(q[3] as number), r1 = -(q[6] as number), r2 = -(q[8] as number);
      const x = (r0 * (m11 * m22 - m12 * m12) - m01 * (r1 * m22 - m12 * r2) + m02 * (r1 * m12 - m11 * r2)) / det;
      const y = (m00 * (r1 * m22 - m12 * r2) - r0 * (m01 * m22 - m12 * m02) + m02 * (m01 * r2 - r1 * m02)) / det;
      const z = (m00 * (m11 * r2 - r1 * m12) - m01 * (m01 * r2 - r1 * m02) + r0 * (m01 * m12 - m11 * m02)) / det;
      const span = Math.hypot(bx - ax, by - ay, bz - az);
      const mx = (ax + bx) / 2, my = (ay + by) / 2, mz = (az + bz) / 2;
      if (Math.hypot(x - mx, y - my, z - mz) < span * 2) cands.push([x, y, z]);
    }
    let best = { c: Infinity, x: ax, y: ay, z: az };
    for (const [x, y, z] of cands) {
      const e = err(x, y, z);
      if (e < best.c - 1e-18) best = { c: e, x, y, z };
    }
    return best;
  };

  /* Binary min-heap of candidate edges, invalidated lazily by per-vertex stamps. */
  const stamp = new Uint32Array(nv);
  interface Cand { c: number; a: number; b: number; sa: number; sb: number }
  const heap: Cand[] = [];
  const less = (p: Cand, q: Cand): boolean => p.c < q.c || (p.c === q.c && (p.a < q.a || (p.a === q.a && p.b < q.b)));
  const push = (x: Cand): void => {
    heap.push(x);
    let i = heap.length - 1;
    while (i > 0) {
      const pi = (i - 1) >> 1;
      if (!less(heap[i] as Cand, heap[pi] as Cand)) break;
      [heap[i], heap[pi]] = [heap[pi] as Cand, heap[i] as Cand];
      i = pi;
    }
  };
  const pop = (): Cand | undefined => {
    const top = heap[0];
    const last = heap.pop();
    if (heap.length > 0 && last) {
      heap[0] = last;
      let i = 0;
      for (;;) {
        const l = i * 2 + 1, r = l + 1;
        let s = i;
        if (l < heap.length && less(heap[l] as Cand, heap[s] as Cand)) s = l;
        if (r < heap.length && less(heap[r] as Cand, heap[s] as Cand)) s = r;
        if (s === i) break;
        [heap[i], heap[s]] = [heap[s] as Cand, heap[i] as Cand];
        i = s;
      }
    }
    return top;
  };
  const addEdge = (a: number, b: number): void => {
    const lo = Math.min(a, b), hi = Math.max(a, b);
    if (edgeUse.get(ek(lo, hi)) === 1) return; // keep open borders
    if (locked[lo] || locked[hi]) return;
    push({ c: cost(lo, hi).c, a: lo, b: hi, sa: stamp[lo] as number, sb: stamp[hi] as number });
  };
  for (const k of edgeUse.keys()) {
    const [a, b] = k.split(',').map(Number) as [number, number];
    addEdge(a, b);
  }

  let liveTris = nt;
  const neighbours = (v: number): Set<number> => {
    const s = new Set<number>();
    for (const t of vFaces[v] as number[]) if (alive[t]) for (let c = 0; c < 3; c++) s.add(tris[t * 3 + c] as number);
    s.delete(v);
    return s;
  };
  while (liveTris > targetTris) {
    const e = pop();
    if (!e) break;
    const { a, b } = e;
    if (e.sa !== stamp[a] || e.sb !== stamp[b]) continue;
    const na = neighbours(a), nb = neighbours(b);
    if (!na.has(b)) continue;
    /* Link condition: the edge's endpoints may share exactly two neighbours (manifold). */
    let shared = 0;
    for (const v of na) if (nb.has(v)) shared++;
    if (shared !== 2) continue;
    const target = cost(a, b);
    /* Refuse collapses that flip any surviving face around a or b. */
    let flips = false;
    for (const v of [a, b]) {
      for (const t of vFaces[v] as number[]) {
        if (!alive[t]) continue;
        const ids = [tris[t * 3] as number, tris[t * 3 + 1] as number, tris[t * 3 + 2] as number];
        if (ids.includes(a) && ids.includes(b)) continue;
        const before = plane(t);
        const save: number[] = [];
        for (const id of ids) if (id === a || id === b) { save.push(id, pos[id * 3] as number, pos[id * 3 + 1] as number, pos[id * 3 + 2] as number); pos.set([target.x, target.y, target.z], id * 3); }
        const after = plane(t);
        for (let i = 0; i < save.length; i += 4) pos.set([save[i + 1] as number, save[i + 2] as number, save[i + 3] as number], (save[i] as number) * 3);
        if (!before || !after || before[0] * after[0] + before[1] * after[1] + before[2] * after[2] < 0.2) { flips = true; break; }
      }
      if (flips) break;
    }
    if (flips) continue;
    /* Collapse b into a. */
    pos.set([target.x, target.y, target.z], a * 3);
    for (let i = 0; i < 10; i++) Q[a * 10 + i] = (Q[a * 10 + i] as number) + (Q[b * 10 + i] as number);
    for (const t of vFaces[b] as number[]) {
      if (!alive[t]) continue;
      let hasA = false;
      for (let c = 0; c < 3; c++) if (tris[t * 3 + c] === a) hasA = true;
      if (hasA) { alive[t] = 0; liveTris--; continue; }
      for (let c = 0; c < 3; c++) if (tris[t * 3 + c] === b) tris[t * 3 + c] = a;
      (vFaces[a] as number[]).push(t);
    }
    vFaces[b] = [];
    stamp[a] = (stamp[a] as number) + 1;
    stamp[b] = (stamp[b] as number) + 1;
    for (const v of neighbours(a)) {
      const k = ek(a, v);
      if (!edgeUse.has(k)) edgeUse.set(k, 2);
      stamp[v] = (stamp[v] as number) + 1;
    }
    for (const v of neighbours(a)) {
      addEdge(a, v);
      for (const w of neighbours(v)) if (w !== a) addEdge(v, w);
    }
  }

  /* Compact. */
  const remap = new Int32Array(nv).fill(-1);
  const outPos: number[] = [];
  const outIdx: number[] = [];
  for (let t = 0; t < nt; t++) {
    if (!alive[t]) continue;
    for (let c = 0; c < 3; c++) {
      const v = tris[t * 3 + c] as number;
      if (remap[v] === -1) { remap[v] = outPos.length / 3; outPos.push(pos[v * 3] as number, pos[v * 3 + 1] as number, pos[v * 3 + 2] as number); }
      outIdx.push(remap[v] as number);
    }
  }
  return { positions: Float32Array.from(outPos), indices: Uint32Array.from(outIdx) };
}

/** Edge-manifold check: every edge used by exactly two faces, in opposite directions. */
export function isWatertight(m: IndexedMesh): boolean {
  const use = new Map<string, number>();
  for (let t = 0; t < m.indices.length; t += 3) for (let c = 0; c < 3; c++) {
    const a = m.indices[t + c] as number, b = m.indices[t + ((c + 1) % 3)] as number;
    const k = `${a},${b}`;
    use.set(k, (use.get(k) ?? 0) + 1);
  }
  for (const [k, n] of use) {
    if (n !== 1) return false;
    const [a, b] = k.split(',');
    if (use.get(`${b},${a}`) !== 1) return false;
  }
  return true;
}
