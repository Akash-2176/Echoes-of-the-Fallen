/** Everything solid: boxes turned about the up axis. Small, exact and the same at any frame rate. */
export interface Solid {
  x: number;
  z: number;
  hx: number;
  hz: number;
  c: number;
  s: number;
  y0: number;
  y1: number;
  on: boolean;
  tag: string;
}
const CELL = 4;
export class Solids {
  readonly all: Solid[] = [];
  private grid = new Map<number, Solid[]>();
  private static key(i: number, j: number): number {
    return (i + 2048) * 4096 + (j + 2048);
  }
  add(x: number, z: number, hx: number, hz: number, rot: number, y0: number, y1: number, tag = ''): Solid {
    const b: Solid = { x, z, hx, hz, c: Math.cos(rot), s: Math.sin(rot), y0, y1, on: true, tag };
    this.all.push(b);
    const ex = Math.abs(b.c) * hx + Math.abs(b.s) * hz + 1,
      ez = Math.abs(b.s) * hx + Math.abs(b.c) * hz + 1;
    for (let i = Math.floor((x - ex) / CELL); i <= Math.floor((x + ex) / CELL); i++)
      for (let j = Math.floor((z - ez) / CELL); j <= Math.floor((z + ez) / CELL); j++) {
        const k = Solids.key(i, j),
          l = this.grid.get(k);
        if (l) l.push(b);
        else this.grid.set(k, [b]);
      }
    return b;
  }
  /** Takes a box away for good. */
  drop(b: Solid): void {
    const i = this.all.indexOf(b);
    if (i >= 0) this.all.splice(i, 1);
    for (const l of this.grid.values()) {
      const k = l.indexOf(b);
      if (k >= 0) l.splice(k, 1);
    }
  }
  near(x: number, z: number): readonly Solid[] {
    return this.grid.get(Solids.key(Math.floor(x / CELL), Math.floor(z / CELL))) ?? [];
  }
  /** Pushes a standing cylinder out of every box it touches. */
  push(p: { x: number; z: number }, r: number, y0: number, y1: number): boolean {
    let hit = false;
    for (let pass = 0; pass < 3; pass++) {
      let moved = false;
      for (const b of this.near(p.x, p.z)) {
        if (!b.on || b.y1 <= y0 || b.y0 >= y1) continue;
        const dx = p.x - b.x,
          dz = p.z - b.z,
          lx = dx * b.c - dz * b.s,
          lz = dx * b.s + dz * b.c;
        const qx = Math.min(b.hx, Math.max(-b.hx, lx)),
          qz = Math.min(b.hz, Math.max(-b.hz, lz));
        let nx = lx - qx,
          nz = lz - qz;
        const d = Math.hypot(nx, nz);
        if (d >= r) continue;
        let k: number;
        if (d > 1e-6) {
          nx /= d;
          nz /= d;
          k = r - d;
        } else {
          const px = b.hx - Math.abs(lx),
            pz = b.hz - Math.abs(lz);
          if (px < pz) {
            nx = Math.sign(lx) || 1;
            nz = 0;
            k = px + r;
          } else {
            nx = 0;
            nz = Math.sign(lz) || 1;
            k = pz + r;
          }
        }
        p.x += (nx * b.c + nz * b.s) * k;
        p.z += (-nx * b.s + nz * b.c) * k;
        moved = hit = true;
      }
      if (!moved) break;
    }
    return hit;
  }
  /** Highest box top under a point that can be stepped onto, or -Infinity. */
  floor(x: number, z: number, upTo: number): number {
    let best = -Infinity;
    for (const b of this.near(x, z)) {
      if (!b.on || b.y1 > upTo || b.y1 <= best) continue;
      const dx = x - b.x,
        dz = z - b.z;
      if (Math.abs(dx * b.c - dz * b.s) <= b.hx && Math.abs(dx * b.s + dz * b.c) <= b.hz) best = b.y1;
    }
    return best;
  }
  blocked(x: number, z: number, r: number, y0: number, y1: number): boolean {
    const p = { x, z };
    return this.push(p, r, y0, y1);
  }
  /** How far a straight line goes before it meets a box: from a point, in a direction of length 1. */
  reach(p: { x: number; y: number; z: number }, f: { x: number; y: number; z: number }, max: number): number {
    let best = max;
    for (const b of this.all) {
      if (!b.on || b.tag === 'thin') continue;
      const ox = p.x - b.x,
        oz = p.z - b.z;
      if (Math.hypot(ox, oz) - Math.hypot(b.hx, b.hz) > best) continue;
      let t0 = 0,
        t1 = best;
      const cut = (o: number, d: number, lo: number, hi: number): void => {
        if (Math.abs(d) < 1e-9) {
          if (o < lo || o > hi) t0 = 1e9;
          return;
        }
        const u = (lo - o) / d,
          v = (hi - o) / d;
        t0 = Math.max(t0, Math.min(u, v));
        t1 = Math.min(t1, Math.max(u, v));
      };
      cut(ox * b.c - oz * b.s, f.x * b.c - f.z * b.s, -b.hx, b.hx);
      cut(p.y, f.y, b.y0, b.y1);
      cut(ox * b.s + oz * b.c, f.x * b.s + f.z * b.c, -b.hz, b.hz);
      if (t0 <= t1 && t0 > 0.02) best = t0;
    }
    return best;
  }
  /** Can one point see the other? Boxes tagged `skip` do not count. */
  clear(ax: number, ay: number, az: number, bx: number, by: number, bz: number, skip = '\0'): boolean {
    for (const b of this.all) {
      if (!b.on || b.tag === skip || b.tag === 'thin') continue;
      const ox = ax - b.x,
        oz = az - b.z,
        dx = bx - ax,
        dz = bz - az;
      const p = [ox * b.c - oz * b.s, ay, ox * b.s + oz * b.c],
        d = [dx * b.c - dz * b.s, by - ay, dx * b.s + dz * b.c];
      const lo = [-b.hx, b.y0, -b.hz],
        hi = [b.hx, b.y1, b.hz];
      let t0 = 0,
        t1 = 1;
      for (let i = 0; i < 3 && t0 <= t1; i++) {
        if (Math.abs(d[i]!) < 1e-9) {
          if (p[i]! < lo[i]! || p[i]! > hi[i]!) t0 = 2;
          continue;
        }
        let u = (lo[i]! - p[i]!) / d[i]!,
          v = (hi[i]! - p[i]!) / d[i]!;
        if (u > v) [u, v] = [v, u];
        t0 = Math.max(t0, u);
        t1 = Math.min(t1, v);
      }
      if (t0 <= t1) return false;
    }
    return true;
  }
}
