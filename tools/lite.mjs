/* Makes the light copies of all models: fewer triangles and smaller numbers, for phones and weak computers, and for things far away.
   node tools/lite.mjs [name ...]      public/models/x.glb -> public/lite/x.glb */
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { MeshoptSimplifier as M } from 'meshoptimizer';
await M.ready;
const only = process.argv.slice(2),
  names = readdirSync('public/models').map((f) => f.slice(0, -4)),
  /* share of the triangles that stays, and how far a surface may move, as a share of the size of the part */
  FACES = /^(walker|tess|wraith|archivist|still_.|thomas|carl|vorne|mold|helen|frozen_man|echo|hands)$/,
  FOREST = /^(pine_.|pine_far|dead_tree|rock_.|stump|bush_snow|fence_panel)$/,
  plan = (n) =>
    n === 'hands' || n === 'fallen_pine'
      ? { keep: 0.5, err: 0.004 }
      : FACES.test(n)
        ? { keep: 0.38, err: 0.012 }
        : FOREST.test(n)
          ? { keep: 0.3, err: 0.09, free: true }
          : { keep: 0.3, err: 0.012 },
  TYPE = { 5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array },
  WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
mkdirSync('public/lite', { recursive: true });
let before = 0,
  after = 0,
  bytes = 0;
for (const name of names) {
  if (only.length && !only.includes(name)) continue;
  const file = readFileSync(`public/models/${name}.glb`),
    jl = file.readUInt32LE(12),
    J = JSON.parse(file.subarray(20, 20 + jl).toString()),
    bin = file.subarray(28 + jl),
    P = plan(name);
  /** an accessor as plain numbers, one after the other */
  const read = (i) => {
    const a = J.accessors[i],
      v = J.bufferViews[a.bufferView],
      T = TYPE[a.componentType],
      w = WIDE[a.type],
      step = v.byteStride ?? w * T.BYTES_PER_ELEMENT,
      out = new T(a.count * w);
    for (let k = 0; k < a.count; k++) {
      const at = bin.byteOffset + (v.byteOffset ?? 0) + (a.byteOffset ?? 0) + k * step;
      out.set(new T(bin.buffer.slice(at, at + w * T.BYTES_PER_ELEMENT)), k * w);
    }
    return out;
  };
  const views = [],
    accessors = [],
    parts = [];
  let length = 0;
  const write = (arr, type, count, target, extra = {}) => {
    const b = Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength),
      pad = (4 - (b.length % 4)) % 4;
    views.push({ buffer: 0, byteOffset: length, byteLength: b.length, ...(target ? { target } : {}) });
    parts.push(b, Buffer.alloc(pad));
    length += b.length + pad;
    const componentType = Number(Object.keys(TYPE).find((k) => arr instanceof TYPE[k]));
    accessors.push({ bufferView: views.length - 1, componentType, count, type, ...extra });
    return accessors.length - 1;
  };
  const kept = new Map(),
    keep = (i) => {
      if (!kept.has(i)) {
        const a = J.accessors[i],
          { min, max, normalized } = a;
        kept.set(
          i,
          write(read(i), a.type, a.count, undefined, { ...(min ? { min, max } : {}), ...(normalized ? { normalized } : {}) }),
        );
      }
      return kept.get(i);
    };
  let packed = false;
  for (const m of J.meshes ?? [])
    for (const p of m.primitives) {
      const A = p.attributes,
        pos = read(A.POSITION),
        n = pos.length / 3,
        idx = p.indices === undefined ? Uint32Array.from({ length: n }, (_, i) => i) : Uint32Array.from(read(p.indices));
      before += idx.length / 3;
      if (m.name.startsWith('col_')) {
        after += idx.length / 3;
        p.attributes = Object.fromEntries(Object.entries(A).map(([k, i]) => [k, keep(i)]));
        if (p.indices !== undefined) p.indices = keep(p.indices);
        continue;
      }
      const nor = read(A.NORMAL),
        col = A.COLOR_0 === undefined ? null : read(A.COLOR_0),
        cw = col ? col.length / n : 0,
        ck = col instanceof Uint16Array ? 1 / 65535 : col instanceof Uint8Array ? 1 / 255 : 1,
        uv0 = A.TEXCOORD_0 === undefined ? null : read(A.TEXCOORD_0),
        look = new Float32Array(n * 7);
      for (let i = 0; i < n; i++) {
        look.set([nor[i * 3], nor[i * 3 + 1], nor[i * 3 + 2]], i * 7);
        if (col) look.set([col[i * cw] * ck, col[i * cw + 1] * ck, col[i * cw + 2] * ck], i * 7 + 3);
        /* which surface it is made of */ if (uv0) look[i * 7 + 6] = Math.floor(uv0[i * 2] + 0.02);
      }
      const want = Math.min(idx.length, Math.max(12, Math.floor((idx.length * P.keep) / 3)) * 3),
        weight = P.free ? [0.1, 0.1, 0.1, 0.3, 0.3, 0.3, 1] : [0.3, 0.3, 0.3, 1.5, 1.5, 1.5, 4];
      let [out] = M.simplifyWithAttributes(idx, pos, 3, look, 7, weight, null, want, P.err, ['Prune']);
      /* hard edges hold a shape together: where that keeps too much, edges may go as well. Not where they are borders of a pattern, like floor tiles. */
      if ((P.free || FACES.test(name)) && out.length > want * 1.25) {
        const [o2] = M.simplifyWithAttributes(out, pos, 3, look, 7, weight, null, want, P.err, ['Prune', 'Permissive']);
        if (o2.length) out = o2;
      }
      if (P.free && out.length > want * 1.2) {
        const [o3] = M.simplifySloppy(idx, pos, 3, null, want, 0.12);
        if (o3.length > 30) out = o3;
      }
      if (!out.length) out = idx;
      after += out.length / 3;
      const [map, unique] = M.compactMesh(out),
        pick = (src, w, make) => {
          const o = make(unique);
          for (let i = 0; i < n; i++) if (map[i] < unique) for (let c = 0; c < w; c++) o.set([src(i, c)], map[i] * o.w + c);
          return o;
        },
        room = (T, w) => (u) => Object.assign(new T(u * w), { w }),
        at = {},
        np = pick((i, c) => pos[i * 3 + c], 3, room(Float32Array, 3)),
        lo = [1e9, 1e9, 1e9],
        hi = [-1e9, -1e9, -1e9];
      for (let i = 0; i < np.length; i++) {
        lo[i % 3] = Math.min(lo[i % 3], np[i]);
        hi[i % 3] = Math.max(hi[i % 3], np[i]);
      }
      at.POSITION = write(np, 'VEC3', unique, 34962, { min: lo, max: hi });
      at.NORMAL = write(
        pick((i, c) => Math.round(Math.max(-1, Math.min(1, nor[i * 3 + c])) * 127), 3, room(Int8Array, 4)),
        'VEC4', // three numbers and an empty one: the graphics card wants steps of four bytes
        unique,
        34962,
        { normalized: true },
      );
      packed = true;
      if (A.TEXCOORD_0 !== undefined) {
        const uv = read(A.TEXCOORD_0);
        at.TEXCOORD_0 = write(
          pick((i, c) => uv[i * 2 + c], 2, room(Float32Array, 2)),
          'VEC2',
          unique,
          34962,
        );
      }
      if (col)
        at.COLOR_0 = write(
          pick(
            (i, c) => (c < cw ? Math.round(Math.max(0, Math.min(1, col[i * cw + c] * ck)) * 65535) : 65535),
            4,
            room(Uint16Array, 4),
          ),
          'VEC4',
          unique,
          34962,
          { normalized: true },
        );
      for (const k of ['JOINTS_0', 'WEIGHTS_0'])
        if (A[k] !== undefined) {
          const s = read(A[k]);
          at[k] = write(
            pick((i, c) => s[i * 4 + c], 4, room(s.constructor, 4)),
            'VEC4',
            unique,
            34962,
            J.accessors[A[k]].normalized ? { normalized: true } : {},
          );
        }
      for (const k of Object.keys(A)) if (!(k in at)) throw new Error(`${name}: ${k} is not known here`);
      p.attributes = at;
      p.indices = write(unique > 65535 ? out : Uint16Array.from(out), 'SCALAR', out.length, 34963);
    }
  for (const s of J.skins ?? []) if (s.inverseBindMatrices !== undefined) s.inverseBindMatrices = keep(s.inverseBindMatrices);
  for (const a of J.animations ?? [])
    for (const s of a.samplers) {
      s.input = keep(s.input);
      s.output = keep(s.output);
    }
  J.accessors = accessors;
  J.bufferViews = views;
  J.buffers = [{ byteLength: length }];
  if (packed) {
    J.extensionsUsed = [...new Set([...(J.extensionsUsed ?? []), 'KHR_mesh_quantization'])];
    J.extensionsRequired = [...new Set([...(J.extensionsRequired ?? []), 'KHR_mesh_quantization'])];
  }
  let text = Buffer.from(JSON.stringify(J));
  text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, 32)]);
  const head = Buffer.alloc(20),
    mid = Buffer.alloc(8);
  head.write('glTF');
  head.writeUInt32LE(2, 4);
  head.writeUInt32LE(28 + text.length + length, 8);
  head.writeUInt32LE(text.length, 12);
  head.write('JSON', 16);
  mid.writeUInt32LE(length, 0);
  mid.write('BIN\0', 4);
  const all = Buffer.concat([head, text, mid, ...parts]);
  writeFileSync(`public/lite/${name}.glb`, all);
  bytes += all.length;
}
console.log(`${Math.round(before)} -> ${Math.round(after)} triangles, ${(bytes / 1048576).toFixed(1)} MB`);
