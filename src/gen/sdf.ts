/* Signed distance field library (§12): primitives (sphere, ellipsoid, rounded box, capsule,
   capped cone), smooth union and subtraction, rigid transforms, and noise displacement
   (cellular weathering and drapery folds).

   A field is a plain data tree. The same tree is
     - compiled to a WGSL function for the GPU mesher (gen/sdf-mesher), and
     - evaluated on the CPU by evalSdf(), the reference the GPU result is tested against.
   Both sides share the integer hash, so noise is identical apart from float rounding.

   Also here: the marching-cubes case table. It is not pasted from anywhere: buildCaseTable()
   derives it from the cube's geometry by tracing the iso-line on each face and chaining the
   segments into loops (ambiguous faces always separate the inside corners, which both
   neighbouring cubes agree on, so the surface is watertight). */

export const SDF_VERSION = 1;

export type Vec3 = readonly [number, number, number];
export type Quat = readonly [number, number, number, number];

export type Sdf =
  | { op: 'sphere'; r: number }
  | { op: 'ellipsoid'; r: Vec3 }
  | { op: 'roundBox'; size: Vec3; r: number }
  | { op: 'capsule'; a: Vec3; b: Vec3; r: number; r2?: number }
  | { op: 'cappedCone'; h: number; r1: number; r2: number }
  | { op: 'transform'; pos: Vec3; rot?: Quat; child: Sdf }
  | { op: 'union'; k: number; children: Sdf[] }
  | { op: 'subtract'; k: number; a: Sdf; b: Sdf }
  | { op: 'cellular'; amp: number; freq: number; seed: number; child: Sdf }
  | { op: 'folds'; amp: number; around: number; along: number; seed: number; child: Sdf };

/* ---------- Builders ---------- */

export const sphere = (r: number): Sdf => ({ op: 'sphere', r });
export const ellipsoid = (r: Vec3): Sdf => ({ op: 'ellipsoid', r });
export const roundBox = (size: Vec3, r: number): Sdf => ({ op: 'roundBox', size, r });
/** Capsule between two points; r2 tapers it to a second radius at b. */
export const capsule = (a: Vec3, b: Vec3, r: number, r2?: number): Sdf =>
  (r2 === undefined ? { op: 'capsule', a, b, r } : { op: 'capsule', a, b, r, r2 });
/** Cone along +y from y = 0 (radius r1) to y = h (radius r2). */
export const cappedCone = (h: number, r1: number, r2: number): Sdf => ({ op: 'cappedCone', h, r1, r2 });
export const at = (pos: Vec3, child: Sdf, rot?: Quat): Sdf => (rot ? { op: 'transform', pos, rot, child } : { op: 'transform', pos, child });
export const union = (k: number, ...children: Sdf[]): Sdf => ({ op: 'union', k, children });
export const subtract = (k: number, a: Sdf, b: Sdf): Sdf => ({ op: 'subtract', k, a, b });
export const cellular = (amp: number, freq: number, seed: number, child: Sdf): Sdf => ({ op: 'cellular', amp, freq, seed, child });
export const folds = (amp: number, around: number, along: number, seed: number, child: Sdf): Sdf => ({ op: 'folds', amp, around, along, seed, child });

/** Quaternion from Euler angles (radians, order XYZ applied as in three.js). */
export function quatFromEuler(x: number, y: number, z: number): Quat {
  const c1 = Math.cos(x / 2), c2 = Math.cos(y / 2), c3 = Math.cos(z / 2);
  const s1 = Math.sin(x / 2), s2 = Math.sin(y / 2), s3 = Math.sin(z / 2);
  return [
    s1 * c2 * c3 + c1 * s2 * s3,
    c1 * s2 * c3 - s1 * c2 * s3,
    c1 * c2 * s3 + s1 * s2 * c3,
    c1 * c2 * c3 - s1 * s2 * s3,
  ];
}

/** Number of primitives in a tree (§12 asks for 20 to 40 per body). */
export function countPrimitives(s: Sdf): number {
  switch (s.op) {
    case 'transform': case 'cellular': case 'folds': return countPrimitives(s.child);
    case 'union': return s.children.reduce((n, c) => n + countPrimitives(c), 0);
    case 'subtract': return countPrimitives(s.a) + countPrimitives(s.b);
    default: return 1;
  }
}

/* ---------- Shared integer hash and noise ---------- */

/** 32-bit integer hash of a lattice point and seed (the same arithmetic as the WGSL). */
export function hash3(x: number, y: number, z: number, seed: number): number {
  let h = (Math.imul(x | 0, 0x8da6b343) ^ Math.imul(y | 0, 0xd8163841) ^ Math.imul(z | 0, 0xcb1ab31f) ^ Math.imul(seed | 0, 0x165667b1)) >>> 0;
  h = Math.imul(h ^ (h >>> 16), 0x7feb352d) >>> 0;
  h = Math.imul(h ^ (h >>> 15), 0x846ca68b) >>> 0;
  return (h ^ (h >>> 16)) >>> 0;
}
const u01 = (h: number): number => (h >>> 8) / 16777216;

/** Worley F1 distance (cellular noise) at p, in cell units. */
export function cellularNoise(px: number, py: number, pz: number, seed: number): number {
  const ix = Math.floor(px), iy = Math.floor(py), iz = Math.floor(pz);
  let best = 8;
  for (let k = -1; k <= 1; k++) for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) {
    const cx = ix + i, cy = iy + j, cz = iz + k;
    const h = hash3(cx, cy, cz, seed);
    const fx = cx + u01(h), fy = cy + u01(hash3(cx, cy, cz, seed + 1)), fz = cz + u01(hash3(cx, cy, cz, seed + 2));
    const d = Math.hypot(fx - px, fy - py, fz - pz);
    if (d < best) best = d;
  }
  return best;
}

/** Smooth 2D value noise in -1..1. */
export function valueNoise2(px: number, py: number, seed: number): number {
  const ix = Math.floor(px), iy = Math.floor(py);
  const fx = px - ix, fy = py - iy;
  const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
  const v = (x: number, y: number): number => u01(hash3(x, y, 0, seed)) * 2 - 1;
  const a = v(ix, iy), b = v(ix + 1, iy), c = v(ix, iy + 1), d = v(ix + 1, iy + 1);
  return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy;
}

/* ---------- CPU evaluation ---------- */

function qrotInv(q: Quat, x: number, y: number, z: number): [number, number, number] {
  /* Rotate by the conjugate: v' = q* v q. */
  const qx = -q[0], qy = -q[1], qz = -q[2], qw = q[3];
  const tx = 2 * (qy * z - qz * y), ty = 2 * (qz * x - qx * z), tz = 2 * (qx * y - qy * x);
  return [x + qw * tx + (qy * tz - qz * ty), y + qw * ty + (qz * tx - qx * tz), z + qw * tz + (qx * ty - qy * tx)];
}

const smin = (a: number, b: number, k: number): number => {
  if (k <= 0) return Math.min(a, b);
  const h = Math.max(k - Math.abs(a - b), 0) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};
const smax = (a: number, b: number, k: number): number => -smin(-a, -b, k);

export function evalSdf(s: Sdf, x: number, y: number, z: number): number {
  switch (s.op) {
    case 'sphere': return Math.hypot(x, y, z) - s.r;
    case 'ellipsoid': {
      const [rx, ry, rz] = s.r;
      const k0 = Math.hypot(x / rx, y / ry, z / rz);
      const k1 = Math.hypot(x / (rx * rx), y / (ry * ry), z / (rz * rz));
      return k1 > 0 ? (k0 * (k0 - 1)) / k1 : -Math.min(rx, ry, rz);
    }
    case 'roundBox': {
      const qx = Math.abs(x) - s.size[0] / 2 + s.r, qy = Math.abs(y) - s.size[1] / 2 + s.r, qz = Math.abs(z) - s.size[2] / 2 + s.r;
      return Math.hypot(Math.max(qx, 0), Math.max(qy, 0), Math.max(qz, 0)) + Math.min(Math.max(qx, qy, qz), 0) - s.r;
    }
    case 'capsule': {
      const [ax, ay, az] = s.a, [bx, by, bz] = s.b;
      const pax = x - ax, pay = y - ay, paz = z - az, bax = bx - ax, bay = by - ay, baz = bz - az;
      const h = Math.min(Math.max((pax * bax + pay * bay + paz * baz) / (bax * bax + bay * bay + baz * baz), 0), 1);
      const r = s.r + ((s.r2 ?? s.r) - s.r) * h;
      return Math.hypot(pax - bax * h, pay - bay * h, paz - baz * h) - r;
    }
    case 'cappedCone': {
      /* Inigo Quilez's capped cone, with the base at y = 0. */
      const h = s.h / 2, py = y - h;
      const qx = Math.hypot(x, z), qy = py;
      const k1x = s.r2, k1y = h, k2x = s.r2 - s.r1, k2y = 2 * h;
      const cax = qx - Math.min(qx, qy < 0 ? s.r1 : s.r2), cay = Math.abs(qy) - h;
      const t = Math.min(Math.max(((k1x - qx) * k2x + (k1y - qy) * k2y) / (k2x * k2x + k2y * k2y), 0), 1);
      const cbx = qx - k1x + k2x * t, cby = qy - k1y + k2y * t;
      const sgn = cbx < 0 && cay < 0 ? -1 : 1;
      return sgn * Math.sqrt(Math.min(cax * cax + cay * cay, cbx * cbx + cby * cby));
    }
    case 'transform': {
      const lx = x - s.pos[0], ly = y - s.pos[1], lz = z - s.pos[2];
      if (!s.rot) return evalSdf(s.child, lx, ly, lz);
      const [rx, ry, rz] = qrotInv(s.rot, lx, ly, lz);
      return evalSdf(s.child, rx, ry, rz);
    }
    case 'union': {
      let d = Infinity;
      for (const c of s.children) {
        const v = evalSdf(c, x, y, z);
        d = d === Infinity ? v : smin(d, v, s.k);
      }
      return d;
    }
    case 'subtract': return smax(evalSdf(s.a, x, y, z), -evalSdf(s.b, x, y, z), s.k);
    case 'cellular': return evalSdf(s.child, x, y, z) - s.amp * (1 - Math.min(1, cellularNoise(x * s.freq, y * s.freq, z * s.freq, s.seed)));
    case 'folds': {
      const ang = Math.atan2(x, z);
      const n = valueNoise2((ang / (2 * Math.PI) + 0.5) * s.around, y * s.along, s.seed);
      return evalSdf(s.child, x, y, z) + s.amp * n;
    }
  }
}

/* ---------- WGSL generation ---------- */

const f = (v: number): string => {
  const s = Number.isInteger(v) ? `${v}.0` : `${v}`;
  return s.includes('e') ? v.toFixed(9) : s;
};
const v3 = (v: Vec3): string => `vec3f(${f(v[0])}, ${f(v[1])}, ${f(v[2])})`;

/** WGSL helpers the generated field function needs. */
export const SDF_WGSL_PRELUDE = /* wgsl */ `
fn sdf_hash3(x: i32, y: i32, z: i32, seed: i32) -> u32 {
  var h: u32 = (u32(x) * 0x8da6b343u) ^ (u32(y) * 0xd8163841u) ^ (u32(z) * 0xcb1ab31fu) ^ (u32(seed) * 0x165667b1u);
  h = (h ^ (h >> 16u)) * 0x7feb352du;
  h = (h ^ (h >> 15u)) * 0x846ca68bu;
  return h ^ (h >> 16u);
}
fn sdf_u01(h: u32) -> f32 { return f32(h >> 8u) / 16777216.0; }
fn sdf_cellular(p: vec3f, seed: i32) -> f32 {
  let i = vec3i(floor(p));
  var best = 8.0;
  for (var k = -1; k <= 1; k++) { for (var j = -1; j <= 1; j++) { for (var m = -1; m <= 1; m++) {
    let c = i + vec3i(m, j, k);
    let fp = vec3f(c) + vec3f(sdf_u01(sdf_hash3(c.x, c.y, c.z, seed)), sdf_u01(sdf_hash3(c.x, c.y, c.z, seed + 1)), sdf_u01(sdf_hash3(c.x, c.y, c.z, seed + 2)));
    best = min(best, length(fp - p));
  } } }
  return best;
}
fn sdf_value2(p: vec2f, seed: i32) -> f32 {
  let i = vec2i(floor(p));
  let fr = p - floor(p);
  let s = fr * fr * (3.0 - 2.0 * fr);
  let a = sdf_u01(sdf_hash3(i.x, i.y, 0, seed)) * 2.0 - 1.0;
  let b = sdf_u01(sdf_hash3(i.x + 1, i.y, 0, seed)) * 2.0 - 1.0;
  let c = sdf_u01(sdf_hash3(i.x, i.y + 1, 0, seed)) * 2.0 - 1.0;
  let d = sdf_u01(sdf_hash3(i.x + 1, i.y + 1, 0, seed)) * 2.0 - 1.0;
  return mix(mix(a, b, s.x), mix(c, d, s.x), s.y);
}
fn sdf_qrot_inv(q: vec4f, v: vec3f) -> vec3f {
  let u = -q.xyz;
  let t = 2.0 * cross(u, v);
  return v + q.w * t + cross(u, t);
}
fn sdf_smin(a: f32, b: f32, k: f32) -> f32 {
  let h = max(k - abs(a - b), 0.0) / k;
  return min(a, b) - h * h * k * 0.25;
}
fn sdf_ellipsoid(p: vec3f, r: vec3f) -> f32 {
  let k0 = length(p / r);
  let k1 = length(p / (r * r));
  if (k1 <= 0.0) { return -min(r.x, min(r.y, r.z)); }
  return k0 * (k0 - 1.0) / k1;
}
fn sdf_round_box(p: vec3f, b: vec3f, r: f32) -> f32 {
  let q = abs(p) - b * 0.5 + r;
  return length(max(q, vec3f(0.0))) + min(max(q.x, max(q.y, q.z)), 0.0) - r;
}
fn sdf_capsule(p: vec3f, a: vec3f, b: vec3f, r1: f32, r2: f32) -> f32 {
  let pa = p - a; let ba = b - a;
  let h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
  return length(pa - ba * h) - mix(r1, r2, h);
}
fn sdf_capped_cone(p0: vec3f, hh: f32, r1: f32, r2: f32) -> f32 {
  let h = hh * 0.5;
  let q = vec2f(length(p0.xz), p0.y - h);
  let k1 = vec2f(r2, h);
  let k2 = vec2f(r2 - r1, 2.0 * h);
  let ca = vec2f(q.x - min(q.x, select(r2, r1, q.y < 0.0)), abs(q.y) - h);
  let cb = q - k1 + k2 * clamp(dot(k1 - q, k2) / dot(k2, k2), 0.0, 1.0);
  let s = select(1.0, -1.0, cb.x < 0.0 && ca.y < 0.0);
  return s * sqrt(min(dot(ca, ca), dot(cb, cb)));
}
`;

/** Compiles a field to `fn ${name}(p: vec3f) -> f32`. */
export function sdfToWgsl(s: Sdf, name = 'field'): string {
  const lines: string[] = [];
  let n = 0;
  const tmp = (): string => `t${n++}`;
  const emit = (node: Sdf, p: string): string => {
    const out = tmp();
    switch (node.op) {
      case 'sphere': lines.push(`let ${out} = length(${p}) - ${f(node.r)};`); break;
      case 'ellipsoid': lines.push(`let ${out} = sdf_ellipsoid(${p}, ${v3(node.r)});`); break;
      case 'roundBox': lines.push(`let ${out} = sdf_round_box(${p}, ${v3(node.size)}, ${f(node.r)});`); break;
      case 'capsule': lines.push(`let ${out} = sdf_capsule(${p}, ${v3(node.a)}, ${v3(node.b)}, ${f(node.r)}, ${f(node.r2 ?? node.r)});`); break;
      case 'cappedCone': lines.push(`let ${out} = sdf_capped_cone(${p}, ${f(node.h)}, ${f(node.r1)}, ${f(node.r2)});`); break;
      case 'transform': {
        const lp = tmp();
        lines.push(node.rot
          ? `let ${lp} = sdf_qrot_inv(vec4f(${node.rot.map(f).join(', ')}), ${p} - ${v3(node.pos)});`
          : `let ${lp} = ${p} - ${v3(node.pos)};`);
        const c = emit(node.child, lp);
        lines.push(`let ${out} = ${c};`);
        break;
      }
      case 'union': {
        const parts = node.children.map((c) => emit(c, p));
        let acc = parts[0] ?? '1e9';
        for (let i = 1; i < parts.length; i++) {
          const t = tmp();
          lines.push(node.k > 0 ? `let ${t} = sdf_smin(${acc}, ${parts[i]}, ${f(node.k)});` : `let ${t} = min(${acc}, ${parts[i]});`);
          acc = t;
        }
        lines.push(`let ${out} = ${acc};`);
        break;
      }
      case 'subtract': {
        const a = emit(node.a, p), b = emit(node.b, p);
        lines.push(node.k > 0 ? `let ${out} = -sdf_smin(-${a}, ${b}, ${f(node.k)});` : `let ${out} = max(${a}, -${b});`);
        break;
      }
      case 'cellular': {
        const c = emit(node.child, p);
        lines.push(`let ${out} = ${c} - ${f(node.amp)} * (1.0 - min(1.0, sdf_cellular(${p} * ${f(node.freq)}, ${node.seed})));`);
        break;
      }
      case 'folds': {
        const c = emit(node.child, p);
        lines.push(`let ${out} = ${c} + ${f(node.amp)} * sdf_value2(vec2f((atan2(${p}.x, ${p}.z) / 6.283185307 + 0.5) * ${f(node.around)}, ${p}.y * ${f(node.along)}), ${node.seed});`);
        break;
      }
    }
    return out;
  };
  const r = emit(s, 'p');
  return `fn ${name}(p: vec3f) -> f32 {\n  ${lines.join('\n  ')}\n  return ${r};\n}\n`;
}

/* ---------- Marching-cubes case table, derived ---------- */

/** Corner i of the unit cube: x = bit 0, y = bit 1, z = bit 2. */
export const CORNERS: ReadonlyArray<Vec3> = Array.from({ length: 8 }, (_, i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1] as const);
/** Edge e joins corners EDGES[e][0] < EDGES[e][1]; edges 0..3 run along x, 4..7 along y, 8..11 along z. */
export const EDGES: ReadonlyArray<readonly [number, number]> = (() => {
  const e: Array<[number, number]> = [];
  for (const axis of [0, 1, 2]) {
    for (let c = 0; c < 8; c++) if (((c >> axis) & 1) === 0) e.push([c, c | (1 << axis)]);
  }
  return e;
})();
/** Each face's corners in counter-clockwise order seen from outside the cube. */
const FACES: ReadonlyArray<readonly [number, number, number, number]> = [
  [0, 4, 6, 2], // x = 0, outward -x
  [1, 3, 7, 5], // x = 1, outward +x
  [0, 1, 5, 4], // y = 0, outward -y
  [2, 6, 7, 3], // y = 1, outward +y
  [0, 2, 3, 1], // z = 0, outward -z
  [4, 5, 7, 6], // z = 1, outward +z
];

function edgeOf(a: number, b: number): number {
  const lo = Math.min(a, b), hi = Math.max(a, b);
  const i = EDGES.findIndex(([p, q]) => p === lo && q === hi);
  if (i < 0) throw new Error(`no edge ${a}-${b}`);
  return i;
}

export const MC_MAX_TRIS = 12;

/** For each of 256 cases (bit c set = corner c inside, field < 0): triangles as edge triples,
    wound counter-clockwise seen from outside the surface. */
export function buildCaseTable(): number[][] {
  const table: number[][] = [];
  for (let cfg = 0; cfg < 256; cfg++) {
    const inside = (c: number): boolean => ((cfg >> c) & 1) === 1;
    /* tail edge -> head edge, one segment per inside arc on each face */
    const next = new Map<number, number>();
    for (const face of FACES) {
      const ring: Array<{ edge: number; dir: 'out' | 'in' }> = [];
      for (let k = 0; k < 4; k++) {
        const a = face[k] as number, b = face[(k + 1) % 4] as number;
        if (inside(a) !== inside(b)) ring.push({ edge: edgeOf(a, b), dir: inside(a) ? 'out' : 'in' });
      }
      /* Pair each inside-to-outside crossing with the crossing just before it (outside to
         inside): that cuts off one inside arc, so diagonal inside corners stay separate. */
      for (let k = 0; k < ring.length; k++) {
        const cur = ring[k];
        if (!cur || cur.dir !== 'out') continue;
        const prev = ring[(k - 1 + ring.length) % ring.length];
        if (!prev || prev.dir !== 'in') throw new Error(`case ${cfg}: unpaired crossing`);
        next.set(cur.edge, prev.edge);
      }
    }
    const tris: number[] = [];
    const seen = new Set<number>();
    for (const start of next.keys()) {
      if (seen.has(start)) continue;
      const loop: number[] = [];
      let e: number | undefined = start;
      while (e !== undefined && !seen.has(e)) { seen.add(e); loop.push(e); e = next.get(e); }
      if (e !== start) throw new Error(`case ${cfg}: open loop`);
      for (let i = 1; i + 1 < loop.length; i++) tris.push(loop[0] as number, loop[i + 1] as number, loop[i] as number);
    }
    table.push(tris);
  }
  return table;
}
