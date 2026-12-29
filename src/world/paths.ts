import type { Solids } from './solids';
interface Ground {
  height(x: number, z: number): number;
  slope(x: number, z: number, e?: number): readonly [number, number];
}
/** The part of the world that is mapped: corner, number of points, distance between them, and how wide and tall the walker of these paths is. */
export interface Net {
  x0: number;
  z0: number;
  w: number;
  h: number;
  cell: number;
  r: number;
  tall?: number;
}
const YARD_NET: Net = { x0: -46, z0: -90, w: 93, h: 88, cell: 1, r: 0.45 };
/** Where monsters can go: a map of points, searched with A*. */
export class Paths {
  private open: Uint8Array;
  /** which points hang together: 0 closed, else the number of its island. Made again after a door has changed the map. */
  private island: Int32Array | null = null;
  /* the notes of a search, kept for the next one; `turn` says from which search a note is */
  private readonly g: Float64Array;
  private readonly f: Float64Array;
  private readonly from: Int32Array;
  private readonly seen: Uint32Array;
  private readonly done: Uint32Array;
  private turn = 0;
  constructor(
    private land: Ground,
    private solids: Solids,
    private net: Net = YARD_NET,
  ) {
    const n = net.w * net.h;
    this.open = new Uint8Array(n);
    this.g = new Float64Array(n);
    this.f = new Float64Array(n);
    this.from = new Int32Array(n);
    this.seen = new Uint32Array(n);
    this.done = new Uint32Array(n);
    this.rebuild();
  }
  /** Maps everything again, or only what lies within `far` metres of a place (a door that has opened). */
  rebuild(px = 0, pz = 0, far = Infinity): void {
    this.island = null;
    const { x0, z0, w: W, h: H, cell, r } = this.net,
      a = Math.max(0, Math.floor((px - far - x0) / cell)),
      b = Math.min(W, Math.ceil((px + far - x0) / cell)),
      c = Math.max(0, Math.floor((pz - far - z0) / cell)),
      d = Math.min(H, Math.ceil((pz + far - z0) / cell));
    for (let j = c; j < d; j++)
      for (let i = a; i < b; i++) {
        const x = x0 + i * cell,
          z = z0 + j * cell,
          g = this.ground(x, z),
          [sx, sz] = this.land.slope(x, z, 0.8);
        const deck = g > this.land.height(x, z) + 0.05;
        this.open[j * W + i] =
          (deck || (Math.hypot(sx, sz) < 0.6 && this.land.height(x, z) > -1.2)) &&
          !this.solids.blocked(x, z, r, g + 0.44, g + (this.net.tall ?? 2.2))
            ? 1
            : 0;
      }
  }
  ground(x: number, z: number): number {
    const h = this.land.height(x, z);
    /* Only over the stream bed can the floor be far above the ground (the bridge); elsewhere that would be a roof. */ return Math.max(
      h,
      this.solids.floor(x, z, h + (h < -0.45 ? 4.9 : 0.44)),
    );
  }
  isOpen(x: number, z: number): boolean {
    const { x0, z0, w: W, h: H, cell } = this.net,
      i = Math.round((x - x0) / cell),
      j = Math.round((z - z0) / cell);
    return i >= 0 && j >= 0 && i < W && j < H && this.open[j * W + i] === 1;
  }
  private nearest(x: number, z: number): number {
    const { x0, z0, w: W, h: H, cell } = this.net;
    let best = -1,
      bd = 1e9;
    const ci = Math.round((x - x0) / cell),
      cj = Math.round((z - z0) / cell);
    for (let r = 0; r < 9 && best < 0; r++)
      for (let j = cj - r; j <= cj + r; j++)
        for (let i = ci - r; i <= ci + r; i++) {
          if (i < 0 || j < 0 || i >= W || j >= H || !this.open[j * W + i]) continue;
          const d = Math.hypot(i * cell + x0 - x, j * cell + z0 - z);
          if (d < bd) {
            bd = d;
            best = j * W + i;
          }
        }
    return best;
  }
  private islands(): Int32Array {
    if (this.island) return this.island;
    const { w: W, h: H } = this.net,
      out = new Int32Array(W * H),
      todo: number[] = [];
    let id = 0;
    for (let s = 0; s < out.length; s++) {
      if (!this.open[s] || out[s]) continue;
      out[s] = ++id;
      todo.push(s);
      while (todo.length) {
        const n = todo.pop()!,
          i = n % W;
        for (const m of [i > 0 ? n - 1 : -1, i < W - 1 ? n + 1 : -1, n - W, n + W])
          if (m >= 0 && m < out.length && this.open[m] && !out[m]) {
            out[m] = id;
            todo.push(m);
          }
      }
    }
    return (this.island = out);
  }
  /** Points to walk through, or null when there is no way. */
  find(ax: number, az: number, bx: number, bz: number): [number, number][] | null {
    const { x0, z0, w: W, h: H, cell } = this.net,
      s = this.nearest(ax, az),
      e = this.nearest(bx, bz);
    if (s < 0 || e < 0) return null;
    const land = this.islands();
    if (land[s] !== land[e]) return null;
    const { g, f, from, seen, done } = this,
      turn = ++this.turn,
      heap: number[] = [s];
    const ei = e % W,
      ej = (e / W) | 0;
    g[s] = 0;
    from[s] = -1;
    seen[s] = turn;
    const pop = (): number => {
      const top = heap[0]!,
        last = heap.pop()!;
      if (!heap.length) return top;
      heap[0] = last;
      let i = 0;
      for (;;) {
        const l = i * 2 + 1,
          r = l + 1;
        let m = i;
        if (l < heap.length && f[heap[l]!]! < f[heap[m]!]!) m = l;
        if (r < heap.length && f[heap[r]!]! < f[heap[m]!]!) m = r;
        if (m === i) return top;
        [heap[i], heap[m]] = [heap[m]!, heap[i]!];
        i = m;
      }
    };
    const push = (n: number): void => {
      let i = heap.push(n) - 1;
      while (i > 0) {
        const p = (i - 1) >> 1;
        if (f[heap[p]!]! <= f[heap[i]!]!) break;
        [heap[i], heap[p]] = [heap[p]!, heap[i]!];
        i = p;
      }
    };
    while (heap.length) {
      const n = pop();
      if (n === e) break;
      if (done[n] === turn) continue;
      done[n] = turn;
      const i = n % W,
        j = (n / W) | 0;
      for (let dj = -1; dj <= 1; dj++)
        for (let di = -1; di <= 1; di++) {
          if (!di && !dj) continue;
          const a = i + di,
            b = j + dj;
          if (a < 0 || b < 0 || a >= W || b >= H) continue;
          const m = b * W + a;
          if (!this.open[m] || done[m] === turn || (di && dj && (!this.open[j * W + a] || !this.open[b * W + i]))) continue;
          const c = g[n]! + (di && dj ? 1.414 : 1);
          if (seen[m] === turn && c >= g[m]!) continue;
          seen[m] = turn;
          g[m] = c;
          from[m] = n;
          f[m] = c + Math.hypot(a - ei, b - ej);
          push(m);
        }
    }
    if (seen[e] !== turn) return null;
    const out: [number, number][] = [];
    for (let n = e; n >= 0; n = from[n]!) out.push([(n % W) * cell + x0, ((n / W) | 0) * cell + z0]);
    out.reverse();
    const slim: [number, number][] = [];
    for (let k = 0; k < out.length; k++) {
      const p = out[k - 1],
        q = out[k]!,
        r = out[k + 1];
      if (!p || !r || r[0] - q[0] !== q[0] - p[0] || r[1] - q[1] !== q[1] - p[1]) slim.push(q);
    }
    return slim;
  }
}
