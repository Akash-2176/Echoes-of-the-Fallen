/* Paths through the facility for wraiths (§4): a graph of room centres, door openings and maze
   cells from the interior generator. Locked doors are closed edges. Rooms are rectangles, so a
   room's centre sees every door in it. */

import { Vector3 } from 'three';
import { WARDS_MAZE as MZ } from '../../core/tuning';
import type { InteriorData } from '../../gen/interiors';

export const VERSION = 1;

export class FacilityNav {
  readonly nodes: Vector3[] = [];
  private readonly edges: Array<Array<{ to: number; door: string | null }>> = [];
  private readonly closed = new Set<string>();

  constructor(d: InteriorData) {
    const add = (p: Vector3): number => { this.nodes.push(p); this.edges.push([]); return this.nodes.length - 1; };
    const link = (a: number, b: number, door: string | null): void => { this.edges[a]!.push({ to: b, door }); this.edges[b]!.push({ to: a, door }); };
    const centre = new Map<string, number>();
    for (const r of d.rooms) if (r.name !== 'maze') centre.set(r.name, add(new Vector3(r.box.center[0], 0, r.box.center[2])));
    const n = MZ.cells, C = MZ.cellM, [mx, mz] = MZ.originM;
    const ox = d.rooms[0]!.box.center[0] - (d.rooms[0]!.rect[0] + d.rooms[0]!.rect[2]) / 2;
    const oz = d.rooms[0]!.box.center[2] - (d.rooms[0]!.rect[1] + d.rooms[0]!.rect[3]) / 2;
    const cell: number[] = [];
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) cell.push(add(new Vector3(ox + mx + (i + 0.5) * C, 0, oz + mz + (j + 0.5) * C)));
    for (const [a, b] of d.maze.links) link(cell[a]!, cell[b]!, null);
    const hf = d.maze.heartFrom;
    const heart = centre.get('heart');
    if (heart !== undefined && hf >= 0) link(cell[hf]!, heart, null);
    for (const door of d.doors) {
      const p = new Vector3(door.center[0], 0, door.center[2]);
      const at = add(p);
      for (const side of [door.a, door.b]) {
        if (side === 'maze') {
          let best = -1, bd = Infinity;
          for (const c of cell) { const dd = this.nodes[c]!.distanceTo(p); if (dd < bd) { bd = dd; best = c; } }
          if (best >= 0) link(at, best, door.id);
        } else {
          const c = centre.get(side);
          if (c !== undefined) link(at, c, door.id);
        }
      }
    }
  }

  setDoorOpen(id: string, open: boolean): void { if (open) this.closed.delete(id); else this.closed.add(id); }

  nearest(p: Vector3, clear?: (a: Vector3, b: Vector3) => boolean): number {
    let best = -1, bd = Infinity;
    const order = this.nodes.map((q, i) => ({ i, d: q.distanceToSquared(p) })).sort((a, b) => a.d - b.d);
    for (const { i, d } of order.slice(0, 8)) {
      if (!clear || clear(p, this.nodes[i]!)) return i;
      if (d < bd) { bd = d; best = i; }
    }
    return best;
  }

  /** Waypoints from `from` to `to` (Dijkstra over open edges); empty when there is no way. */
  path(from: Vector3, to: Vector3, clear?: (a: Vector3, b: Vector3) => boolean): Vector3[] {
    const s = this.nearest(from, clear), t = this.nearest(to, clear);
    if (s < 0 || t < 0) return [];
    const dist = new Float64Array(this.nodes.length).fill(Infinity), prev = new Int32Array(this.nodes.length).fill(-1);
    const done = new Uint8Array(this.nodes.length);
    dist[s] = 0;
    for (;;) {
      let u = -1, ud = Infinity;
      for (let i = 0; i < dist.length; i++) if (!done[i] && dist[i]! < ud) { ud = dist[i]!; u = i; }
      if (u < 0 || u === t) break;
      done[u] = 1;
      for (const e of this.edges[u]!) {
        if (e.door && this.closed.has(e.door)) continue;
        const nd = ud + this.nodes[u]!.distanceTo(this.nodes[e.to]!);
        if (nd < dist[e.to]!) { dist[e.to] = nd; prev[e.to] = u; }
      }
    }
    if (!Number.isFinite(dist[t]!)) return [];
    const out: Vector3[] = [];
    for (let v = t; v >= 0; v = prev[v]!) out.unshift(this.nodes[v]!.clone());
    out.push(to.clone());
    return out;
  }
}
