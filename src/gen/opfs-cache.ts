/* Generator cache (§12 "everything is cached in the Origin Private File System, so a second
   launch loads in under 3 s"; "changing a generator bumps its version, which invalidates only
   its own cache entries").

   An entry's key is generator name + version + a hash of its parameters. Entries live under
   /gen/<generator>/ in OPFS; when a generator's version changes, its older entries are deleted
   the next time it writes. The store is behind an interface so tests can run without OPFS. */

export const OPFS_CACHE_VERSION = 1;

export interface CacheStore {
  get(dir: string, name: string): Promise<ArrayBuffer | null>;
  put(dir: string, name: string, data: ArrayBuffer): Promise<void>;
  list(dir: string): Promise<string[]>;
  remove(dir: string, name: string): Promise<void>;
}

/** FNV-1a over a canonical JSON form of the parameters, as 8 hex digits. */
export function paramsHash(params: unknown): string {
  const canon = (v: unknown): string => {
    if (Array.isArray(v)) return `[${v.map(canon).join(',')}]`;
    if (v && typeof v === 'object') {
      return `{${Object.keys(v as object).sort().map((k) => `${JSON.stringify(k)}:${canon((v as Record<string, unknown>)[k])}`).join(',')}}`;
    }
    return JSON.stringify(v);
  };
  const s = canon(params);
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  return h.toString(16).padStart(8, '0');
}

export function entryName(version: number, params: unknown): string {
  return `v${version}-${paramsHash(params)}.bin`;
}

export class GeneratorCache {
  constructor(private readonly store: CacheStore | null) {}

  /** Returns the cached bytes, or builds, stores and returns them. */
  async getOrBuild(generator: string, version: number, params: unknown, build: () => Promise<ArrayBuffer>): Promise<{ data: ArrayBuffer; cached: boolean }> {
    const name = entryName(version, params);
    if (this.store) {
      try {
        const hit = await this.store.get(generator, name);
        if (hit) return { data: hit, cached: true };
      } catch { /* a damaged entry is rebuilt below */ }
    }
    const data = await build();
    if (this.store) {
      try {
        await this.store.put(generator, name, data);
        for (const other of await this.store.list(generator)) {
          if (!other.startsWith(`v${version}-`)) await this.store.remove(generator, other);
        }
      } catch { /* a full or unavailable disk costs speed, never correctness */ }
    }
    return { data, cached: false };
  }
}

/** The OPFS-backed store, or null when OPFS is unavailable. */
export async function opfsStore(): Promise<CacheStore | null> {
  if (typeof navigator === 'undefined' || !navigator.storage?.getDirectory) return null;
  let root: FileSystemDirectoryHandle;
  try {
    root = await (await navigator.storage.getDirectory()).getDirectoryHandle('gen', { create: true });
  } catch {
    return null;
  }
  const dir = (name: string): Promise<FileSystemDirectoryHandle> => root.getDirectoryHandle(name, { create: true });
  return {
    async get(d, name) {
      try {
        const fh = await (await dir(d)).getFileHandle(name);
        return await (await fh.getFile()).arrayBuffer();
      } catch {
        return null;
      }
    },
    async put(d, name, data) {
      const fh = await (await dir(d)).getFileHandle(name, { create: true });
      const w = await fh.createWritable();
      await w.write(data);
      await w.close();
    },
    async list(d) {
      const out: string[] = [];
      const h = await dir(d) as FileSystemDirectoryHandle & { keys(): AsyncIterable<string> };
      for await (const k of h.keys()) out.push(k);
      return out;
    },
    async remove(d, name) {
      await (await dir(d)).removeEntry(name);
    },
  };
}

/** In-memory store (tests, and the fallback when OPFS is refused). */
export function memoryStore(): CacheStore & { files: Map<string, ArrayBuffer> } {
  const files = new Map<string, ArrayBuffer>();
  return {
    files,
    async get(d, n) { return files.get(`${d}/${n}`) ?? null; },
    async put(d, n, data) { files.set(`${d}/${n}`, data.slice(0)); },
    async list(d) { return [...files.keys()].filter((k) => k.startsWith(`${d}/`)).map((k) => k.slice(d.length + 1)); },
    async remove(d, n) { files.delete(`${d}/${n}`); },
  };
}

/* ---------- Mesh serialisation ---------- */

export interface PackedMesh {
  positions: Float32Array;
  normals: Float32Array;
  ao: Float32Array;
  indices: Uint32Array;
}

const MAGIC = 0x4d534845; // 'EHSM'

export function packMesh(m: PackedMesh): ArrayBuffer {
  const nv = m.positions.length / 3, ni = m.indices.length;
  const bytes = 12 + nv * 7 * 4 + ni * 4;
  const buf = new ArrayBuffer(bytes);
  const head = new Uint32Array(buf, 0, 3);
  head.set([MAGIC, nv, ni]);
  let o = 12;
  new Float32Array(buf, o, nv * 3).set(m.positions); o += nv * 12;
  new Float32Array(buf, o, nv * 3).set(m.normals); o += nv * 12;
  new Float32Array(buf, o, nv).set(m.ao); o += nv * 4;
  new Uint32Array(buf, o, ni).set(m.indices);
  return buf;
}

export function unpackMesh(buf: ArrayBuffer): PackedMesh {
  const head = new Uint32Array(buf, 0, 3);
  if (head[0] !== MAGIC) throw new Error('unpackMesh: not a mesh entry');
  const nv = head[1] as number, ni = head[2] as number;
  let o = 12;
  const positions = new Float32Array(buf.slice(o, o + nv * 12)); o += nv * 12;
  const normals = new Float32Array(buf.slice(o, o + nv * 12)); o += nv * 12;
  const ao = new Float32Array(buf.slice(o, o + nv * 4)); o += nv * 4;
  const indices = new Uint32Array(buf.slice(o, o + ni * 4));
  return { positions, normals, ao, indices };
}
