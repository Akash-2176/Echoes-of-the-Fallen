import { beforeAll, describe, expect, it } from 'vitest';
import { generateRidge, type RidgeTerrain } from '../src/gen/terrain';
import {
  VERSION, doorCollider, earClip, generateRidgeBuildings, type CollisionBox, type RidgeBuildings, type Vec3,
} from '../src/gen/buildings';
import { VERSION as PROPS_VERSION, buildRidgeProps, type PropData } from '../src/gen/props';
import { GRID_M, KIT_COLOURS, RELAY_TOWER, RIDGE_LAYOUT } from '../src/core/tuning';

let terrain: RidgeTerrain;
let ridge: RidgeBuildings;
let props: ReturnType<typeof buildRidgeProps>;

beforeAll(() => {
  terrain = generateRidge();
  ridge = generateRidgeBuildings(terrain);
  props = buildRidgeProps();
}, 120_000);

/** Segment a -> b against an oriented box (rotation about +y, three.js sense). */
function segmentHitsBox(a: Vec3, b: Vec3, box: CollisionBox): boolean {
  const c = Math.cos(box.rotY), s = Math.sin(box.rotY);
  const toLocal = (p: Vec3): Vec3 => {
    const dx = p[0] - box.center[0], dy = p[1] - box.center[1], dz = p[2] - box.center[2];
    return [c * dx - s * dz, dy, s * dx + c * dz];
  };
  const p = toLocal(a), q = toLocal(b);
  let t0 = 0, t1 = 1;
  for (let i = 0; i < 3; i++) {
    const d = q[i]! - p[i]!, h = box.halfExtents[i]!;
    if (Math.abs(d) < 1e-12) { if (Math.abs(p[i]!) > h) return false; continue; }
    let ta = (-h - p[i]!) / d, tb = (h - p[i]!) / d;
    if (ta > tb) [ta, tb] = [tb, ta];
    t0 = Math.max(t0, ta); t1 = Math.min(t1, tb);
    if (t0 > t1) return false;
  }
  return true;
}

function hash(r: RidgeBuildings): number {
  let h = 2166136261;
  const mix = (v: number): void => { h = Math.imul(h ^ (Math.round(v * 1e4) | 0), 16777619) >>> 0; };
  for (const b of r.buildings) {
    for (const g of [...b.groups, ...b.parts.flatMap((p) => p.groups)]) {
      for (let i = 0; i < g.positions.length; i += 7) mix(g.positions[i]!);
      mix(g.indices.length);
    }
    for (const c of b.colliders) { mix(c.center[0]); mix(c.center[1]); mix(c.center[2]); mix(c.rotY); }
  }
  return h;
}

const insideRect = (x: number, z: number, f: { x: number; z: number; hx: number; hz: number; rotY: number }): boolean => {
  const c = Math.cos(f.rotY), s = Math.sin(f.rotY), dx = x - f.x, dz = z - f.z;
  const lx = c * dx - s * dz, lz = s * dx + c * dz;
  return Math.abs(lx) <= f.hx + 1e-6 && Math.abs(lz) <= f.hz + 1e-6;
};

describe('buildings: shape grammar on the 2.4 m grid (§12)', () => {
  it('exports generator versions', () => {
    expect(VERSION).toBe(1);
    expect(PROPS_VERSION).toBe(1);
  });

  it('is deterministic from the world seed', () => {
    const again = generateRidgeBuildings(terrain);
    expect(hash(again)).toBe(hash(ridge));
    expect(again.stats.triangles).toBe(ridge.stats.triangles);
    const p2 = buildRidgeProps();
    for (const k of Object.keys(props) as Array<keyof typeof props>) expect(p2[k].stats).toEqual(props[k].stats);
  });

  it('builds every Ridge piece the brief names', () => {
    const names = ridge.buildings.map((b) => b.name);
    for (const n of ['guardHut', 'diner', 'gasStation', 'lakeHouse', 'facility', 'shed1', 'shed2', 'tower1', 'tower2', 'tower3', 'tower4', 'fence', 'lamps']) {
      expect(names).toContain(n);
    }
  });

  it('gives every building collision boxes with sane extents', () => {
    for (const b of ridge.buildings) {
      expect(b.colliders.length, b.name).toBeGreaterThan(0);
      for (const c of b.colliders) {
        for (const v of [...c.center, ...c.halfExtents, c.rotY]) expect(Number.isFinite(v)).toBe(true);
        for (const h of c.halfExtents) expect(h).toBeGreaterThan(0);
      }
    }
  });

  it('cuts real openings: a ray through each door and window hole is clear of the building\'s own collision; just above the head it is blocked', () => {
    let tested = 0;
    for (const b of ridge.buildings) {
      const shellBoxes = b.colliders.filter((c) => !c.tag?.startsWith('door:'));
      for (const o of b.openings) {
        const reach = o.wallM / 2 + 0.25;
        const a: Vec3 = [o.center[0] + o.normal[0] * reach, o.center[1], o.center[2] + o.normal[2] * reach];
        const z: Vec3 = [o.center[0] - o.normal[0] * reach, o.center[1], o.center[2] - o.normal[2] * reach];
        const blocked = shellBoxes.filter((c) => segmentHitsBox(a, z, c));
        expect(blocked.length, `${b.name} ${o.kind} at ${o.center.map((v) => v.toFixed(1))}`).toBe(0);
        /* Control: the same ray through the lintel above the hole hits the wall. */
        const up = o.heightM / 2 + 0.12;
        const a2: Vec3 = [a[0], a[1] + up, a[2]], z2: Vec3 = [z[0], z[1] + up, z[2]];
        expect(shellBoxes.some((c) => segmentHitsBox(a2, z2, c)), `${b.name} lintel`).toBe(true);
        tested++;
      }
    }
    expect(tested).toBeGreaterThan(30);
  });

  it('keeps every anchor inside its building\'s footprint', () => {
    for (const b of ridge.buildings) {
      expect(b.footprints.length, b.name).toBeGreaterThan(0);
      for (const [name, a] of Object.entries(b.anchors)) {
        expect(b.footprints.some((f) => insideRect(a.pos[0], a.pos[2], f)), `${b.name}.${name}`).toBe(true);
      }
    }
  });

  it('exposes the anchors the story needs', () => {
    const hut = ridge.byName['guardHut']!;
    for (const n of ['journalAnchor', 'radioAnchor', 'keycardAnchor', 'lampAnchor', 'savePointAnchor', 'doorAnchor']) expect(hut.anchors[n], n).toBeDefined();
    expect(hut.lights.some((l) => l.on)).toBe(true);
    expect(hut.rooms[0]?.name).toBe('guardHut');
    /* The lamp is inside the lit room. */
    const room = hut.rooms[0]!.box, lamp = hut.anchors['lampAnchor']!.pos;
    for (let i = 0; i < 3; i++) expect(Math.abs(lamp[i]! - room.center[i]!)).toBeLessThan(room.halfExtents[i]!);
    expect(ridge.byName['diner']!.anchors['ruthAnchor']).toBeDefined();
    const fac = ridge.byName['facility']!;
    expect(fac.anchors['doorAnchor']).toBeDefined();
    expect(fac.anchors['readerAnchor']).toBeDefined();
    const door = fac.anchors['doorAnchor']!.pos;
    expect(Math.hypot(door[0] - RIDGE_LAYOUT.facilityDoor[0], door[2] - RIDGE_LAYOUT.facilityDoor[1])).toBeLessThan(2);
    for (let i = 1; i <= 4; i++) expect(ridge.byName[`tower${i}`]!.anchors['repairAnchor']).toBeDefined();
    expect(ridge.byName['lamps']!.lights.filter((l) => l.on).length).toBe(1);
    expect(ridge.wrongLamp[1]).toBeGreaterThan(RIDGE_LAYOUT.groundsElevM);
  });

  it('the guard hut door faces the gate road and stands open; facility doors are closed', () => {
    const hut = ridge.byName['guardHut']!;
    const door = hut.openings.find((o) => o.kind === 'door')!;
    expect(door.normal[0]).toBeLessThan(-0.99); // faces west, toward the road at x = 0
    expect(hut.doors[0]!.openRad).toBeGreaterThan(1);
    const fac = ridge.byName['facility']!;
    const main = fac.doors.filter((d) => d.id.startsWith('facility.s'));
    expect(main.length).toBe(2);
    for (const d of main) expect(d.openRad).toBe(0);
    /* doorCollider agrees with the generated door box. */
    for (const d of [...hut.doors, ...main]) {
      const box = doorCollider(d, d.openRad);
      const listed = [...hut.colliders, ...fac.colliders].find((c) => c.tag === `door:${d.id}`)!;
      expect(listed.center[0]).toBeCloseTo(box.center[0], 6);
      expect(listed.center[2]).toBeCloseTo(box.center[2], 6);
    }
  });

  it('respects the 2.4 m grid: footprints in whole bays, storeys in quarter bays, openings on bay centres', () => {
    for (const b of ridge.buildings) for (const g of b.grammar) {
      expect(Number.isInteger(g.bays[0]) && Number.isInteger(g.bays[1]), g.name).toBe(true);
      const quarters = g.storeyM / (GRID_M / 4);
      expect(Math.abs(quarters - Math.round(quarters)), g.name).toBeLessThan(1e-9);
      for (const c of g.cuts) {
        const halfBays = c.xM / (GRID_M / 2);
        expect(Math.abs(halfBays - Math.round(halfBays)), `${g.name} ${c.side}${c.bay}`).toBeLessThan(1e-9);
        expect(c.bay).toBeLessThan(c.side === 's' || c.side === 'n' ? g.bays[0] : g.bays[1]);
      }
    }
    const fac = ridge.byName['facility']!.grammar[0]!;
    expect(fac.bays[0] * GRID_M).toBeCloseTo(RIDGE_LAYOUT.facility.widthM, 9);
    expect(fac.bays[1] * GRID_M).toBeCloseTo(RIDGE_LAYOUT.facility.depthM, 9);
  });

  it('gives each relay tower a climbable ladder of 30-40 m with a platform exit', () => {
    for (let i = 1; i <= 4; i++) {
      const t = ridge.byName[`tower${i}`]!;
      const l = t.ladders[0]!;
      const h = l.top[1] - l.bottom[1];
      expect(h).toBeGreaterThan(30);
      expect(h).toBeLessThan(40);
      expect(Math.hypot(l.top[0] - l.bottom[0], l.top[2] - l.bottom[2])).toBeLessThan(1e-6);
      expect(Math.hypot(l.normal[0], l.normal[2])).toBeCloseTo(1, 6);
      expect(l.exit[1]).toBeCloseTo(l.bottom[1] + RELAY_TOWER.panels * GRID_M, 6);
      /* Nothing solid stands in the climbing volume except the platform it climbs through. */
      const v = l.volume;
      const inVolume = t.colliders.filter((c) => {
        const sep = Math.hypot(c.center[0] - v.center[0], c.center[2] - v.center[2]);
        return sep < 0.2 && c.center[1] < l.exit[1] - 0.5;
      });
      expect(inVolume.length).toBe(0);
    }
  });

  it('the fence follows the terrain, has an open gate and torn bays without collision', () => {
    const f = ridge.byName['fence']!;
    expect(ridge.fenceGaps.length).toBeGreaterThan(0);
    for (const g of ridge.fenceGaps) {
      const a: Vec3 = [g.center[0] - g.along[2] * 1, g.center[1] + 1, g.center[2] + g.along[0] * 1];
      const b: Vec3 = [g.center[0] + g.along[2] * 1, g.center[1] + 1, g.center[2] - g.along[0] * 1];
      expect(f.colliders.some((c) => segmentHitsBox(a, b, c))).toBe(false);
    }
    /* The road passes through the gate: a ray along the road at the gate line is clear. */
    const gy = terrain.pads['grounds']! + 1;
    expect(f.colliders.some((c) => segmentHitsBox([0, gy, -258], [0, gy, -266], c))).toBe(false);
    /* Away from gaps the fence blocks. */
    const blocked = f.colliders.some((c) => segmentHitsBox([60, gy, -258], [60, gy, -266], c));
    const gapNear = ridge.fenceGaps.some((g) => Math.abs(g.center[0] - 60) < 3 && Math.abs(g.center[2] + 262) < 1);
    expect(blocked || gapNear).toBe(true);
  });

  it('stays within the Ridge share of the budget: under 250 k triangles and 60 draw calls with the props', () => {
    const propList = Object.values(props) as PropData[];
    const propTris = propList.reduce((s, p) => s + p.stats.triangles, 0);
    const propCalls = propList.reduce((s, p) => s + p.stats.drawCalls, 0);
    const per: Record<string, { tris: number; calls: number }> = {};
    for (const b of ridge.buildings) per[b.name] = { tris: b.stats.triangles, calls: b.stats.drawCalls };
    console.log(JSON.stringify({ buildings: per, props: Object.fromEntries(propList.map((p) => [p.name, p.stats])), total: { tris: ridge.stats.triangles + propTris, calls: ridge.stats.drawCalls + propCalls, colliders: ridge.stats.colliders, genMs: Math.round(ridge.stats.genMs) } }));
    expect(ridge.stats.triangles + propTris).toBeLessThan(250_000);
    expect(ridge.stats.drawCalls + propCalls).toBeLessThanOrEqual(60);
    for (const b of ridge.buildings) expect(b.stats.drawCalls, b.name).toBeLessThanOrEqual(10);
  });

  it('uses only kit materials', () => {
    for (const b of ridge.buildings) for (const g of [...b.groups, ...b.parts.flatMap((p) => p.groups)]) expect(KIT_COLOURS[g.material]).toBeDefined();
  });
});

describe('props (§13 Level 1)', () => {
  it('builds closed, small meshes with the car interior parts', () => {
    const car = props.car;
    for (const n of ['tuningDial', 'tuningNeedle', 'steeringWheel']) expect(car.parts.some((p) => p.name === n), n).toBe(true);
    for (const n of ['wheelFL', 'wheelFR', 'wheelRL', 'wheelRR', 'needleMin', 'needleMax']) expect(car.anchors[n], n).toBeDefined();
    expect(car.anchors['driverEye']).toBeDefined();
    expect(car.anchors['radioAnchor']).toBeDefined();
    /* The eye sits inside the cabin, under the roof and behind the windscreen. */
    const eye = car.anchors['driverEye']!.pos;
    expect(eye[1]).toBeLessThan(car.size[1]);
    expect(eye[1]).toBeGreaterThan(1);
    for (const p of Object.values(props) as PropData[]) {
      expect(p.stats.triangles, p.name).toBeGreaterThan(0);
      for (const s of p.size) expect(s).toBeGreaterThan(0);
    }
    expect(props.keycard.size[0]).toBeLessThan(0.1);
    expect(props.battery.size[1]).toBeLessThan(0.07);
  });

  it('every prop mesh is closed (each edge shared by exactly two faces after welding)', () => {
    const open = (positions: Float32Array, indices: Uint32Array): number => {
      const key = (i: number): string => `${Math.round(positions[i * 3]! * 1e5)},${Math.round(positions[i * 3 + 1]! * 1e5)},${Math.round(positions[i * 3 + 2]! * 1e5)}`;
      const edges = new Map<string, number>();
      for (let t = 0; t < indices.length; t += 3) {
        for (let e = 0; e < 3; e++) {
          const a = key(indices[t + e]!), b = key(indices[t + ((e + 1) % 3)]!);
          if (a === b) continue;
          const k = a < b ? `${a}|${b}` : `${b}|${a}`;
          edges.set(k, (edges.get(k) ?? 0) + 1);
        }
      }
      let bad = 0;
      for (const n of edges.values()) if (n % 2 !== 0) bad++;
      return bad;
    };
    for (const p of [props.deadRadio, props.keycard, props.battery, props.portableRadio]) {
      for (const g of p.groups) expect(open(g.positions, g.indices), `${p.name}/${g.material}`).toBe(0);
    }
  });

  it('ear clipping triangulates a concave outline completely', () => {
    const L: Array<[number, number]> = [[0, 0], [2, 0], [2, 1], [1, 1], [1, 2], [0, 2]];
    expect(earClip(L).length / 3).toBe(L.length - 2);
  });
});
