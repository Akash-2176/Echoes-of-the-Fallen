import * as THREE from 'three';
import { lazy, MATERIAL, type Placed } from './models';
interface Item {
  geo: THREE.BufferGeometry;
  at: THREE.Matrix4;
  rooms: readonly string[];
}
/** Everything that never moves, drawn together: one bundle for each surface of the whole floor. Each thing in it can still be hidden with its room. */
export class Bundle {
  private packs: { mesh: THREE.BatchedMesh; ids: number[]; rooms: (readonly string[])[] }[] = [];
  private was = '';
  constructor(
    scene: THREE.Scene,
    things: readonly { p: Placed; rooms: (part: string) => readonly string[] }[],
    moving: ReadonlySet<string>,
  ) {
    const packs = new Map<string, { m: THREE.Material; cast: boolean; items: Item[] }>();
    for (const { p, rooms } of things) {
      const out: THREE.Mesh[] = [];
      p.root.updateWorldMatrix(true, true);
      const walk = (o: THREE.Object3D, part: string): void => {
        if (!o.visible || moving.has(o.name) || o.name.startsWith('col_')) return;
        const id = part || (o.name.startsWith('room_') ? o.name : '');
        /* the outer name counts, its pieces are called room_x_1 */ if (
          o instanceof THREE.Mesh &&
          !(o instanceof THREE.SkinnedMesh) &&
          o.layers.mask === 1 &&
          !Array.isArray(o.material) &&
          MATERIAL[(o.material as THREE.Material).name] === o.material &&
          !(o.material as THREE.Material).transparent
        ) {
          const g = o.geometry as THREE.BufferGeometry,
            form = Object.entries(g.attributes)
              .map(([n, a]) => `${n}${a.itemSize}${(a.array as object).constructor.name}${a.normalized ? 'n' : ''}`)
              .sort()
              .join(),
            k = `${(o.material as THREE.Material).name}|${o.castShadow ? 1 : 0}|${form}|${g.index ? 1 : 0}`;
          let q = packs.get(k);
          if (!q) packs.set(k, (q = { m: o.material as THREE.Material, cast: o.castShadow, items: [] }));
          q.items.push({ geo: g, at: o.matrixWorld.clone(), rooms: rooms(id) });
          out.push(o);
        }
        for (const c of o.children) walk(c, id);
      };
      walk(p.root, '');
      for (const m of out) m.layers.disableAll();
      /* nothing of it is left to draw or to move: the renderer need not look at it again */
      let left = false;
      p.root.traverse((o) => {
        if (moving.has(o.name) || (o instanceof THREE.Light && o.visible)) left = true;
        else if (o instanceof THREE.Mesh && o.layers.mask !== 0 && !o.name.startsWith('col_')) left = true;
      });
      if (!left && out.length) {
        p.root.visible = false;
        lazy(p.root);
      }
    }
    for (const { m, cast, items } of packs.values()) {
      const geos = new Set(items.map((i) => i.geo));
      let v = 0,
        n = 0;
      for (const g of geos) {
        v += g.attributes['position']!.count;
        n += g.index?.count ?? 0;
      }
      const mesh = new THREE.BatchedMesh(items.length, v, n || undefined, m);
      mesh.name = `bundle_${m.name}`;
      mesh.castShadow = mesh.receiveShadow = cast;
      mesh.sortObjects = false;
      mesh.frustumCulled = false;
      const id = new Map<THREE.BufferGeometry, number>();
      for (const g of geos) id.set(g, mesh.addGeometry(g));
      const ids = items.map((i) => {
        const k = mesh.addInstance(id.get(i.geo)!);
        mesh.setMatrixAt(k, i.at);
        return k;
      });
      scene.add(mesh);
      this.packs.push({ mesh, ids, rooms: items.map((i) => i.rooms) });
    }
  }
  show(rooms: ReadonlySet<string>): void {
    const k = [...rooms].sort().join();
    if (k === this.was) return;
    this.was = k;
    for (const { mesh, ids, rooms: R } of this.packs) {
      let any = false;
      ids.forEach((id, i) => {
        const on = R[i]!.some((r) => rooms.has(r));
        any ||= on;
        mesh.setVisibleAt(id, on);
      });
      mesh.visible = any;
    }
  }
}
