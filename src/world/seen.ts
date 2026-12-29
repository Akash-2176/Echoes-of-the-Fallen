import type * as THREE from 'three';
import type { Door, Plan, RoomPlan } from './floor';
interface Gap {
  to: string;
  ax: number;
  az: number;
  bx: number;
  bz: number;
  door: string | null;
  solid: boolean;
}
/** Which rooms can be seen from where she stands: looks through every door, window and open side, and through the next one behind it, as far as the gap allows. What is not in the list is not drawn. */
export class Seen {
  private gaps = new Map<string, Gap[]>();
  readonly rooms = new Set<string>();
  constructor(plan: Plan) {
    const R = plan.rooms,
      at = (x: number, z: number): RoomPlan | undefined =>
        R.find((r) => x > r.x0 - 0.02 && x < r.x1 + 0.02 && z > r.z0 - 0.02 && z < r.z1 + 0.02),
      add = (a: string, b: string, g: Omit<Gap, 'to'>): void => {
        for (const [p, q] of [
          [a, b],
          [b, a],
        ] as const) {
          const l = this.gaps.get(p) ?? [];
          l.push({ ...g, to: q });
          this.gaps.set(p, l);
        }
      };
    for (const [o, door] of [...plan.doors.map((d) => [d, true] as const), ...plan.windows.map((w) => [w, false] as const)]) {
      const x = o.axis === 'x',
        a = x ? at(o.x, o.z - 0.25) : at(o.x - 0.25, o.z),
        b = x ? at(o.x, o.z + 0.25) : at(o.x + 0.25, o.z),
        h = o.w / 2 + 0.06;
      if (!a || !b || a === b) continue;
      const kind = 'kind' in o ? o.kind : '';
      add(
        a.id,
        b.id,
        x
          ? { ax: o.x - h, az: o.z, bx: o.x + h, bz: o.z, door: door ? o.id : null, solid: kind === 'code' || kind === 'cell' }
          : { ax: o.x, az: o.z - h, bx: o.x, bz: o.z + h, door: door ? o.id : null, solid: kind === 'code' || kind === 'cell' },
      );
    }
    /* Rooms that touch have no wall between them. */ for (let i = 0; i < R.length; i++)
      for (let j = i + 1; j < R.length; j++) {
        const p = R[i]!,
          q = R[j]!,
          x0 = Math.max(p.x0, q.x0),
          x1 = Math.min(p.x1, q.x1),
          z0 = Math.max(p.z0, q.z0),
          z1 = Math.min(p.z1, q.z1),
          g = { door: null, solid: false };
        if (Math.abs(z1 - z0) < 0.05 && x1 - x0 > 0.3) add(p.id, q.id, { ax: x0, az: z0, bx: x1, bz: z0, ...g });
        else if (Math.abs(x1 - x0) < 0.05 && z1 - z0 > 0.3) add(p.id, q.id, { ax: x0, az: z0, bx: x0, bz: z1, ...g });
      }
  }
  look(here: string, x: number, z: number, doors: ReadonlyMap<string, Door>): void {
    this.rooms.clear();
    this.go(here, x, z, doors, null, 0);
  }
  /** `cone`: two directions with less than half a turn between them, first the left one. */
  private go(
    room: string,
    x: number,
    z: number,
    doors: ReadonlyMap<string, Door>,
    cone: readonly [number, number, number, number] | null,
    deep: number,
  ): void {
    this.rooms.add(room);
    if (deep > 9) return;
    for (const g of this.gaps.get(room) ?? []) {
      /* A shut door hides nothing here: the far half of its frame belongs to the next room. */
      let ax = g.ax - x,
        az = g.az - z,
        bx = g.bx - x,
        bz = g.bz - z;
      const w = Math.hypot(bx - ax, bz - az),
        off = Math.abs(ax * bz - az * bx) / w,
        along = -(ax * (bx - ax) + az * (bz - az)) / (w * w);
      if (off < 0.45 && along > -0.4 / w && along < 1 + 0.4 / w) {
        if (deep < 3 || !this.rooms.has(g.to)) this.go(g.to, x, z, doors, null, deep + 1);
        continue;
      }
      if (off < 1e-3) continue;
      if (ax * bz - az * bx < 0) {
        [ax, az, bx, bz] = [bx, bz, ax, az];
      }
      if (!cone) {
        this.go(g.to, x, z, doors, [ax, az, bx, bz], deep + 1);
        continue;
      }
      const [lx, lz, rx, rz] = cone;
      let t0 = 0,
        t1 = 1;
      const la = lx * az - lz * ax,
        lb = lx * bz - lz * bx,
        ra = ax * rz - az * rx,
        rb = bx * rz - bz * rx;
      for (const [p, q] of [
        [la, lb],
        [ra, rb],
      ] as const) {
        if (p < 0 && q < 0) {
          t1 = -1;
          break;
        }
        if (p < 0) t0 = Math.max(t0, p / (p - q));
        else if (q < 0) t1 = Math.min(t1, p / (p - q));
      }
      if (t1 - t0 < 1e-3) continue;
      const ux = ax + (bx - ax) * t0,
        uz = az + (bz - az) * t0,
        vx = ax + (bx - ax) * t1,
        vz = az + (bz - az) * t1;
      if (ux * (lx + rx) + uz * (lz + rz) < 0 && vx * (lx + rx) + vz * (lz + rz) < 0) continue;
      this.go(g.to, x, z, doors, [ux, uz, vx, vz], deep + 1);
    }
  }
}
/** Things that stand still, sorted by the rooms they are in. */
export interface Pile {
  rooms: string[];
  group: THREE.Group;
}
