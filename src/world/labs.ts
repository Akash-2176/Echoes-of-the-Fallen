import * as THREE from 'three';
import { TIER } from '../render/tier';
import { Bundle } from './bundle';
import plan from '../../art/labs/plan.json';
import { damp, smooth } from '../rng';
import { Effects } from './effects';
import { dissolvable, LAYER, Models, Placed, reflecting, setLayer, type Cut, type ModelName } from './models';
import { Solids, type Solid } from './solids';
import type { Emitter, Haven, Stage, Surface } from './stage';
import { AIR, ROOMS } from './surface';

export interface RoomPlan {
  id: string;
  x0: number;
  z0: number;
  x1: number;
  z1: number;
  h: number;
  look: string;
}
/** A lamp down here: it lights its own room only. */
export interface Lamp extends Emitter {
  room: string;
  box: THREE.Vector4;
  glow: THREE.MeshBasicMaterial | null;
  bright: number;
  /** 0 steady, 1 a tube that is dying */ sick: number;
}
/** A door: a leaf on a hinge that is opened by hand, and stays open. */
export interface Door {
  id: string;
  placed: Placed;
  leaf: THREE.Object3D;
  shut: Solid;
  ajar: Solid;
  open: number;
  to: number;
  turn: number;
  mid: THREE.Vector3;
}
const WARM = new THREE.Color(1, 0.56, 0.24),
  RED = new THREE.Color(1, 0.075, 0.03),
  WHITE = new THREE.Color(0.8, 0.95, 1),
  HP = Math.PI / 2;
type Row = readonly [ModelName, number, number, number, number?];
/** Everything that stands around and cannot be used: model, x, z, turn, height. */
const FURNITURE: readonly Row[] = [
  // night desk
  ['desk_steel', -2.45, -3.6, -HP],
  ['chair_lab', -3.5, -3.5, HP + 0.3],
  ['terminal', -2.4, -4.12, -HP - 0.15, 0.76],
  ['cabinet_file', -7.35, -2.1, HP],
  ['cabinet_file', -7.35, -2.62, HP],
  ['shelf_unit', -5.1, -1.86, Math.PI],
  ['bookcase', -7.5, -5.2, HP],
  // corridor
  ['trolley', 1.16, -7.4, HP],
  ['stool_lab', -1.18, -12.1, 0.4],
  ['hospital_bed', 0.98, -24.4, 0.04],
  ['gas_bottle', -1.32, -20.6, 0],
  // breaker room
  ['shelf_unit', 3.0, -9.28, Math.PI],
  ['gas_bottle', 5.95, -9.3, 0],
  ['gas_bottle', 5.62, -9.25, 1.1],
  ['stool_lab', 2.3, -12.5, 0.2],
  // preparation lab
  ['lab_bench', -4.6, -12.7, 0],
  ['lab_bench', -7.0, -12.7, 0],
  ['lab_bench', -4.6, -16.7, 0],
  ['lab_bench', -7.0, -16.7, 0],
  ['lab_bench', -10.1, -16.7, 0],
  ['fume_hood', -12.2, -11.3, HP],
  ['fume_hood', -12.2, -13.4, HP],
  ['shelf_unit', -10.4, -9.46, Math.PI],
  ['shelf_unit', -9.1, -9.46, Math.PI],
  ['cabinet_file', -2.1, -9.6, Math.PI],
  ['microscope', -4.9, -12.45, 0.25, 0.9],
  ['glassware', -6.7, -12.5, 0, 0.9],
  ['centrifuge', -7.6, -12.5, 0.1, 0.9],
  ['microscope', -7.2, -16.45, -0.3, 0.9],
  ['glassware', -4.3, -16.5, 0.1, 0.9],
  ['terminal', -10.75, -16.6, 0.1, 0.9],
  ['stool_lab', -4.4, -11.75, 0],
  ['stool_lab', -7.3, -11.8, 1],
  ['stool_lab', -5.0, -15.7, 0.5],
  ['stool_lab', -9.0, -15.6, 2],
  ['chair_lab', -11.7, -19.2, 2.2],
  ['trolley', -8.6, -19.4, 0.05],
  ['gas_bottle', -12.4, -15.2, 0],
  ['gas_bottle', -12.4, -15.55, 0.7],
  // sleep laboratory
  ['hospital_bed', 11.0, -16.9, HP],
  ['hospital_bed', 11.0, -19.4, HP],
  ['hospital_bed', 11.0, -21.9, HP],
  ['hospital_bed', 11.0, -24.4, HP],
  ['eeg', 8.2, -18.0, -HP],
  ['eeg', 8.2, -22.8, -HP],
  ['desk_steel', 3.2, -24.2, HP],
  ['chair_lab', 4.2, -24.0, -HP - 0.4],
  ['terminal', 3.1, -24.75, HP + 0.1, 0.76],
  ['cabinet_file', 2.05, -26.4, HP],
  ['cabinet_file', 2.05, -25.9, HP],
  ['trolley', 9.1, -15.5, 0.1],
  ['stool_lab', 9.2, -20.6, 0],
  ['bookcase', 5.3, -15.2, Math.PI],
  ['chair_lab', 7.1, -26.3, 0.3],
  // cross corridor
  ['gas_bottle', -12.4, -27.3, 0],
  ['gas_bottle', -12.05, -27.25, 0.6],
  ['trolley', -4.6, -27.42, 0.03],
  ['shelf_unit', 12.42, -28.6, -HP],
  ['chair_lab', 4.4, -29.65, 0.1],
  ['cabinet_file', -10.9, -27.4, Math.PI],
  // director's office
  ['desk_steel', -9.9, -33.3, Math.PI],
  ['chair_lab', -9.8, -34.35, 0.15],
  ['bookcase', -12.52, -32.0, HP],
  ['bookcase', -12.52, -33.35, HP],
  ['bookcase', -12.52, -34.7, HP],
  ['cabinet_file', -6.9, -35.6, -HP],
  ['chair_lab', -9.4, -31.6, Math.PI - 0.2],
  // cold store
  ['shelf_unit', 7.2, -35.76, 0],
  ['shelf_unit', 8.5, -35.76, 0],
  ['shelf_unit', 9.8, -35.76, 0],
  ['shelf_unit', 12.45, -33.0, -HP],
  ['shelf_unit', 12.45, -34.3, -HP],
  ['gas_bottle', 12.4, -31.0, 0],
  ['gas_bottle', 12.4, -31.35, 0.4],
  ['gas_bottle', 12.05, -31.1, 1],
  ['trolley', 9.6, -32.2, 0.7],
  // containment
  ['desk_steel', 4.45, -33.6, -HP],
  ['terminal', 4.5, -33.2, -HP - 0.1, 0.76],
  ['chair_lab', 3.4, -33.5, HP - 0.5],
  ['eeg', 4.55, -37.4, -HP],
  ['cabinet_file', 4.6, -31.0, -HP],
  ['shelf_unit', -4.72, -32.4, HP],
  ['gas_bottle', -4.75, -34.4, 0],
  ['gas_bottle', -4.75, -34.75, 1],
  ['trolley', -4.4, -41.6, 1.4],
  // small things that say who worked here
  ['mug', -2.2, -3.72, -1.2, 0.762],
  ['waste_bin', -3.05, -2.1, 0.4],
  ['coat_stand', -7.25, -6.5, 0.8],
  ['filing_boxes', -5.9, -6.62, 0.04],
  ['papers_floor', -5.0, -4.5, 0.5],
  ['wheelchair', 1.0, -21.6, 0.35],
  ['ceiling_panel_fallen', 0.45, -19.6, 0.4],
  ['broken_glass', -1.05, -13.2, 0.3],
  ['papers_floor', -0.5, -22.6, 2.2],
  ['cable_mess', 3.3, -12.2, 0.2],
  ['papers_a', -9.15, -16.5, 0.12, 0.902],
  ['slide_box', -6.6, -16.4, -0.2, 0.902],
  ['papers_c', -7.85, -16.5, 0.1, 0.902],
  ['slide_box', -4.35, -12.4, 0.3, 0.902],
  ['ashtray', -5.5, -12.4, 0, 0.902],
  ['broken_glass', -2.3, -16.2, 1.3],
  ['ceiling_panel_fallen', -3.4, -17.7, 1.9],
  ['waste_bin', -2.1, -10.0, 1],
  ['iv_stand', 11.75, -18.1, 0.5],
  ['iv_stand', 11.7, -23.1, 1.8],
  ['wheelchair', 5.7, -25.5, 2.5],
  ['sink_unit', 1.96, -18.1, HP],
  ['cable_mess', 7.0, -21.9, 0.9],
  ['papers_floor', 4.9, -24.9, 1.2],
  ['waste_bin', 2.2, -23.0, 2],
  ['ceiling_panel_fallen', 9.4, -22.0, 0.3],
  ['papers_a', 3.15, -23.7, HP + 0.1, 0.762],
  ['ceiling_panel_fallen', -9.6, -28.5, 1.2],
  ['crate_stack', -7.0, -27.36, Math.PI],
  ['papers_floor', 3.0, -28.4, 0.2],
  ['broken_glass', -11.2, -29.2, 0.8],
  ['papers_b', -9.45, -33.25, Math.PI + 0.15, 0.762],
  ['papers_c', -8.5, -32.1, 2.7, 0.004],
  ['ashtray', -9.95, -33.05, 0, 0.762],
  ['coat_stand', -6.95, -30.65, 2],
  ['filing_boxes', -11.2, -30.55, Math.PI + 0.05],
  ['waste_bin', -8.75, -34.0, 1.4],
  ['papers_floor', -10.5, -31.9, 2.4],
  ['crate_stack', 10.4, -30.62, Math.PI],
  ['filing_boxes', 11.2, -35.72, 0.03],
  ['crate_stack', 3.3, -43.6, 0],
  ['telephone_desk', 4.45, -34.05, -HP - 0.2, 0.762],
  ['cable_mess', 3.4, -36.2, 1.3],
  ['papers_floor', 2.6, -34.4, 0.7],
];
/** Things that hang on walls: model, x, height, z, turn. */
const ON_WALL: readonly (readonly [ModelName, number, number, number, number])[] = [
  ['wall_map', -3.6, 1.55, -6.98, 0],
  ['wall_phone', -1.72, 0.3, -5.25, -HP],
  ['calendar_wall', -3.4, 1.55, -1.602, Math.PI],
  ['notice_board', -7.698, 1.55, -3.75, HP],
  ['clock_wall', -5.7, 2.15, -6.998, 0],
  ['radio_small', -7.4, 1.43, -2.62, HP],
  ['poster_safety', 1.498, 1.62, -12.7, -HP],
  ['clock_wall', -1.498, 2.28, -11.8, HP],
  ['sign_exit', 1.498, 2.25, -8.9, -HP],
  ['vent_grille', -1.498, 2.35, -20.2, HP],
  ['poster_safety', -6.2, 1.65, -9.202, Math.PI],
  ['reagent_shelf', -5.4, 1.65, -19.998, 0],
  ['reagent_shelf', -3.9, 1.65, -19.998, 0],
  ['clock_wall', -10.4, 2.3, -19.998, 0],
  ['poster_eeg', 4.0, 1.65, -26.798, 0],
  ['clipboard_chart', 12.198, 1.35, -20.62, -HP],
  ['notice_board', 8.6, 1.6, -26.798, 0],
  ['calendar_wall', 1.702, 1.55, -24.9, HP],
  ['vent_grille', 12.198, 2.35, -25.8, -HP],
  ['sign_containment', -2.15, 1.68, -29.998, 0],
  ['sign_exit', -4.4, 2.28, -29.998, 0],
  ['poster_safety', 4.6, 1.62, -29.998, 0],
  ['calendar_wall', -6.502, 1.55, -34.3, -HP],
  ['vent_grille', -9.6, 2.3, -35.998, 0],
  ['clock_wall', 6.502, 2.2, -33.2, HP],
  ['sign_containment', 4.998, 1.9, -35.3, -HP],
  ['vent_grille', 4.998, 2.7, -36.4, -HP],
];
/** The plates next to the doors: name, x, z, turn. */
const PLATES: readonly (readonly [string, number, number, number])[] = [
  ['night', -1.498, -5.32, HP],
  ['prep', -1.498, -18.12, HP],
  ['prep', -1.498, -9.72, HP],
  ['power', 1.498, -10.24, -HP],
  ['sleep', 1.498, -15.44, -HP],
  ['office', -7.24, -29.998, 0],
  ['store', 7.24, -29.998, 0],
];
/** Three drawings that only the camera sees, until it has photographed them: x, height, z, turn. */
const DRAWINGS = [
  ['drawing_a', 12.196, 1.62, -19.4, -HP],
  ['drawing_b', -12.696, 1.35, -17.1, HP],
  ['drawing_c', 4.996, 1.35, -39.4, -HP],
] as const;
/** Tubes under the ceiling, and red emergency lamps on the walls: x, z, turn, how sick. */
const TUBES: readonly (readonly [string, number, number, number, number])[] = [
  ['hall', 0, -3.2, 0, 0],
  ['hall', 0, -8.6, 0, 0.35],
  ['hall', 0, -14.2, 0, 0],
  ['hall', 0, -19.8, 0, 0],
  ['hall', 0, -26, 0, 0],
  ['night', -4.8, -4.4, HP, 0],
  ['power', 3.8, -11, HP, 0],
  ['prep', -4.9, -14.6, HP, 0],
  ['prep', -9.4, -14.6, HP, 0.8],
  ['prep', -6.6, -18.6, HP, 0],
  ['sleep', 5.2, -19, 0, 0],
  ['sleep', 9.8, -18.2, HP, 0],
  ['sleep', 6.4, -24.4, 0, 0.7],
  ['cross', -5.4, -28.5, HP, 0],
  ['cross', 5.2, -28.5, HP, 0],
  ['cross', -10.8, -28.5, HP, 1],
  ['store', 9.3, -33.6, HP, 0.4],
  ['contain', 2.2, -33.5, 0, 0],
  ['contain', 2.2, -40.2, 0, 0],
  ['shaft', 0, -45.5, HP, 0],
];
const REDS: readonly (readonly [string, number, number, number, number])[] = [
  ['hall', 1.5, 2.25, -1.6, -HP],
  ['hall', -1.5, 2.25, -8.4, HP],
  ['hall', 1.5, 2.25, -14.6, -HP],
  ['hall', -1.5, 2.25, -21.8, HP],
  ['power', 3.9, 2.2, -12.99, 0],
  ['prep', -8.4, 2.4, -9.21, Math.PI],
  ['prep', -12.69, 2.4, -18.4, HP],
  ['sleep', 6.8, 2.2, -26.79, 0],
  ['sleep', 4.4, 2.2, -15.01, Math.PI],
  ['cross', -8, 2.35, -29.99, 0],
  ['cross', 8, 2.35, -29.99, 0],
  ['cross', 0, 2.62, -29.99, 0],
  ['contain', 4.99, 2.6, -42.4, -HP],
  ['contain', -4.99, 2.6, -31.4, HP],
];

/** Area 2: Level 1 of the station. Flat, roofed, and dark. */
export class Labs implements Stage {
  readonly scene = new THREE.Scene();
  readonly solids = new Solids();
  readonly effects = new Effects();
  readonly havens: Haven[] = [];
  readonly lamps: Lamp[] = [];
  readonly rooms = new Map<string, RoomPlan>();
  readonly doors = new Map<string, Door>();
  readonly land = { height: (): number => 0, slope: (): [number, number] => [0, 0] };
  readonly prints = { add: (): void => {} };
  readonly drifts = { loose: (): number => 0, tread: (): void => {} };
  readonly weather = { storm: 0, gust: 0, dir: { x: 1, y: 0 } };
  drawings!: Placed[];
  logs!: [Placed, Placed, Placed];
  panel!: Placed;
  paint!: Cut;
  recorder!: Placed;
  hook!: Placed;
  key!: Placed;
  sealed!: Placed;
  cell!: Placed;
  echo!: Placed;
  tess!: Placed;
  lantern!: Placed;
  lampLift!: Lamp;
  lampNight!: Lamp;
  lampOffice!: Lamp;
  lampCell!: Lamp;
  readonly tubes: Lamp[] = [];
  readonly reds: Lamp[] = [];
  film!: { night: Placed; office: Placed; store: Placed };
  sealedLeaf!: Solid;
  hatchLeaf!: Solid;
  liftIn!: Placed;
  liftOut!: Placed;
  liftGates!: [Solid, Solid];
  /** 0 emergency lamps only, 1 all tubes on; the whole place dims with it */ readonly mains = { level: 0 };
  /** what never moves; drawn together */ private still: Placed[] = [];
  private bundled = false;
  private pool: THREE.PointLight[] = [];
  private hemi = new THREE.HemisphereLight(0x6f7f92, 0x2a2622, 0.2);
  readonly strong = new THREE.SpotLight(0xffffff, 0, 12, 1.2, 0.8, 1.6);
  private keyOf: Lamp | null = null;
  private keyK = 0;
  private env: THREE.Texture | null = null;
  private seen = new Map<Lamp, boolean>();
  private seenT = 0;
  constructor(readonly models: Models) {
    this.scene.fog = new THREE.FogExp2(0x05070a, 0.022);
    this.scene.background = new THREE.Color(0x000000);
    this.scene.add(this.hemi, this.effects.mesh);
    const K = this.strong;
    K.castShadow = K.visible = TIER.key > 0;
    K.shadow.mapSize.setScalar(TIER.key || 1);
    K.shadow.camera.near = 0.12;
    K.shadow.bias = -0.003;
    K.shadow.normalBias = 0.02;
    this.scene.add(K, K.target);
    for (let i = 0; i < TIER.lamps; i++) {
      const l = new THREE.PointLight(0xffffff, 0, 9, 1.6);
      this.pool.push(l);
      this.scene.add(l);
    }
    for (const r of plan.rooms) this.rooms.set(r.id, r);
    this.walls();
    this.furnish();
    this.light();
  }
  // ---------------------------------------------------------------- what a Stage must offer
  roofed(): boolean {
    return true;
  }
  wade(): number {
    return 0;
  }
  pit(): boolean {
    return false;
  }
  floor(x: number, z: number): number {
    return Math.max(0, this.solids.floor(x, z, 0.3));
  }
  surface(x: number, _y: number, z: number): Surface {
    const r = this.room(x, z);
    return r === 'contain' || r === 'power' || r === 'store' || r === 'lift' || r === 'shaft' ? 'concrete' : 'tile';
  }
  havenAt(x: number, z: number, margin = 0): Haven | null {
    for (const h of this.havens)
      if (h.on && (h.x - x) ** 2 + (h.z - z) ** 2 < (h.r + margin) ** 2 && this.solids.clear(h.x, 1.5, h.z, x, 1.5, z, 'mold'))
        return h;
    return null;
  }
  /** Which room a point is in. */
  room(x: number, z: number): string {
    let near = 'hall',
      bd = 1e9;
    for (const r of this.rooms.values()) {
      const d = Math.max(r.x0 - x, x - r.x1, r.z0 - z, z - r.z1);
      if (d < bd) {
        bd = d;
        near = r.id;
      }
    }
    return near;
  }
  // ---------------------------------------------------------------- building
  /** Walls as boxes, from the same plan the building was made from. Doors leave a hole up to their height, windows one that can be seen through. */
  private walls(): void {
    const M = this.models,
      S = this.solids,
      T = plan.wall / 2;
    this.still.push(M.place('labs_shell', this.scene, [0, 0, 0]));
    const all = [...this.rooms.values()],
      inside = (x: number, z: number): boolean => all.some((r) => x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1);
    const put = (axis: string, at: number, a: number, b: number, y0: number, y1: number): void => {
      if (b - a < 0.02 || y1 - y0 < 0.02) return;
      if (axis === 'x') S.add((a + b) / 2, at, (b - a) / 2, T, 0, y0, y1, 'wall');
      else S.add(at, (a + b) / 2, T, (b - a) / 2, 0, y0, y1, 'wall');
    };
    for (const r of all)
      for (const [axis, at, a, b] of [
        ['x', r.z0 - T, r.x0 - T, r.x1 + T],
        ['x', r.z1 + T, r.x0 - T, r.x1 + T],
        ['z', r.x0 - T, r.z0 - T, r.z1 + T],
        ['z', r.x1 + T, r.z0 - T, r.z1 + T],
      ] as const) {
        const cuts = new Set<number>([a, b]);
        const holes = [...plan.doors.map((d) => ({ ...d, y0: 0, y1: d.h })), ...plan.windows]
          .filter((h) => h.axis === axis && Math.abs((axis === 'x' ? h.z : h.x) - at) < 0.15)
          .map((h) => ({ a: (axis === 'x' ? h.x : h.z) - h.w / 2, b: (axis === 'x' ? h.x : h.z) + h.w / 2, y0: h.y0, y1: h.y1 }));
        for (const h of holes) {
          cuts.add(h.a);
          cuts.add(h.b);
        }
        for (const q of all) for (const v of axis === 'x' ? [q.x0, q.x1] : [q.z0, q.z1]) cuts.add(v);
        const c = [...cuts].filter((v) => v >= a && v <= b).sort((p, q) => p - q);
        let from = a,
          last: string | null = null,
          lastHole: (typeof holes)[number] | undefined;
        const close = (to: number): void => {
          if (last === 'wall') put(axis, at, from, to, 0, r.h);
          else if (last === 'hole' && lastHole) {
            put(axis, at, from, to, 0, lastHole.y0);
            put(axis, at, from, to, lastHole.y1, r.h);
          }
        };
        for (let i = 0; i + 1 < c.length; i++) {
          const m = (c[i]! + c[i + 1]!) / 2,
            h = holes.find((k) => m > k.a && m < k.b),
            kind = axis === 'x' ? (inside(m, at) ? 'none' : h ? 'hole' : 'wall') : inside(at, m) ? 'none' : h ? 'hole' : 'wall';
          if (kind !== last || h !== lastHole) {
            close(c[i]!);
            from = c[i]!;
            last = kind;
            lastHole = h;
          }
        }
        close(b);
      }
    for (const d of plan.doors) {
      if (d.kind !== 'leaf') continue;
      const rot = d.axis === 'z' ? HP : 0,
        p = M.place('lab_door', this.scene, [d.x, 0, d.z], { rot }),
        leaf = p.node('leaf'),
        h = leaf.getWorldPosition(new THREE.Vector3()),
        turn = d.id === 'power' || d.id === 'sleep_a' ? -1.62 : 1.62,
        away = d.axis === 'x' ? [0, -1] : [turn > 0 ? -1 : 1, 0];
      const shut =
          d.axis === 'z'
            ? S.add(d.x, d.z, 0.035, 0.52, 0, 0, 2.1, `door_${d.id}`)
            : S.add(d.x, d.z, 0.52, 0.035, 0, 0, 2.1, `door_${d.id}`),
        ajar = S.add(h.x + away[0]! * 0.5, h.z + away[1]! * 0.5, away[0] ? 0.5 : 0.03, away[0] ? 0.03 : 0.5, 0, 0, 2.05, 'thin');
      ajar.on = false;
      this.doors.set(d.id, {
        id: d.id,
        placed: p,
        leaf,
        shut,
        ajar,
        open: 0,
        to: 0,
        turn,
        mid: new THREE.Vector3(d.x, 1.05, d.z),
      });
    }
    const s = plan.doors.find((d) => d.id === 'sealed')!;
    this.sealed = M.place('sealed_door', this.scene, [s.x, 0, s.z], { solids: S, tag: 'sealed' });
    this.sealedLeaf = this.sealed.solids[0]!;
    this.liftIn = M.place('lab_lift_doors', this.scene, [0, 0, 0.1]);
    this.liftOut = M.place('lab_lift_doors', this.scene, [0, 0, -44.1]);
    this.liftGates = [S.add(0, 0.1, 0.95, 0.05, 0, 0, 2.2, 'liftdoor'), S.add(0, -44.1, 0.95, 0.05, 0, 0, 2.2, 'liftdoor')];
  }
  private furnish(): void {
    const M = this.models,
      R = this.scene,
      S = this.solids;
    for (const [n, x, z, rot, y] of FURNITURE) {
      if (n === 'terminal') S.add(x, z, 0.2, 0.2, rot, y!, y! + 0.38, n);
      this.still.push(M.place(n, R, [x, y ?? 0, z], { rot, ...(y ? {} : { solids: S }) }));
    }
    for (const [n, x, y, z, rot] of ON_WALL) this.still.push(M.place(n, R, [x, y, z], { rot }));
    for (const [n, x, z, rot] of PLATES) {
      const p = M.place('door_plates', R, [x, 1.62, z], { rot });
      for (const k of ['prep', 'sleep', 'night', 'power', 'office', 'store']) {
        const o = p.node(`plate_${k}`);
        if (k === n) o.position.y = 0;
        else o.removeFromParent();
      }
      this.still.push(p);
    }
    this.drawings = DRAWINGS.map(([n, x, y, z, rot]) => M.place(n, R, [x, y, z], { rot, layer: LAYER.finder }));
    this.logs = [
      M.place('logbook', R, [-2.5, 0.762, -3.45], { rot: -HP + 0.2 }),
      M.place('logbook', R, [-9.75, 0.902, -16.5], { rot: 0.25 }),
      M.place('logbook', R, [0, 0, 0], { rot: 0 }),
    ];
    const e = M.place('eeg', R, [6.1, 0, -20.4], { rot: HP, solids: S }),
      at = e.at('at_log');
    this.logs[2].root.position.copy(at);
    this.logs[2].root.rotation.y = HP - 0.15;
    this.panel = M.place('breaker_panel', R, [6.0, 0, -11], { rot: -HP, solids: S });
    this.paint = this.paintCut();
    this.recorder = M.place('tape_recorder', R, [-10.25, 0.762, -33.2], { rot: Math.PI - 0.1 });
    this.hook = M.place('key_board', R, [-6.52, 1.5, -32.6], { rot: -HP });
    const k = this.hook.at('at_key');
    this.key = M.place('key_vorne', R, k.toArray(), { rot: -HP });
    this.cell = M.place('cell', R, [-2.75, 0, -38.6], { solids: S, tag: 'cell' });
    const hz = this.cell.at('hatch');
    this.hatchLeaf = this.cell.solids.reduce((a, b) =>
      Math.abs(b.x - (hz.x + 0.47)) + Math.abs(b.z - hz.z) < Math.abs(a.x - (hz.x + 0.47)) + Math.abs(a.z - hz.z) ? b : a,
    );
    this.echo = M.place('echo', R, this.cell.at('at_figure').toArray(), { layer: LAYER.finder });
    this.film = {
      night: M.place('film_box', R, [-4.86, 1.056, -1.8], { rot: 0.4 }),
      office: M.place('film_box', R, [-9.25, 0.762, -33.1], { rot: 0.7 }),
      store: M.place('film_box', R, [8.35, 1.056, -35.66], { rot: 0.2 }),
    };
    this.tess = M.place('tess', R, [-0.6, 0, 1.1], { rot: Math.PI });
    this.lantern = M.place('lantern', R, [0, 1, 0], { shadow: false });
  }
  /** The green paint over the names of the breakers: only the eye sees it, and one photo takes all of it away. */
  private paintCut(): Cut {
    const box = new THREE.Group();
    box.name = 'paint';
    this.panel.root.add(box);
    for (let k = 0; k < 4; k++) box.attach(this.panel.node(`over_${k}`));
    setLayer(box, LAYER.eye);
    return dissolvable(box);
  }
  setNames(clear: boolean, now: boolean): void {
    for (let k = 0; k < 4; k++) setLayer(this.panel.node(`label_${k}`), clear ? LAYER.both : LAYER.finder);
    if (now) this.paint.value = clear ? 1 : 0;
    this.paint.root.visible = !clear || !now;
  }
  private own(root: THREE.Object3D): THREE.MeshBasicMaterial | null {
    let made: THREE.MeshBasicMaterial | null = null;
    root.traverse((o) => {
      if (o instanceof THREE.Mesh && o.material instanceof THREE.MeshBasicMaterial) {
        made ??= o.material.clone();
        o.material = made;
      }
    });
    return made;
  }
  /** The glowing part of a node, made separate so that it can be switched. */
  glow(root: THREE.Object3D): THREE.MeshBasicMaterial {
    const m = this.own(root);
    if (!m) throw new Error(`${root.name}: nothing glows here`);
    return m;
  }
  private box(room: string): THREE.Vector4 {
    const r = this.rooms.get(room)!;
    return new THREE.Vector4(r.x0 - 0.1, room === 'hall' ? -30 : r.z0 - 0.1, r.x1 + 0.1, r.z1 + 0.1);
  }
  private lamp(
    room: string,
    pos: THREE.Vector3,
    color: THREE.Color,
    power: number,
    range: number,
    o: { on?: boolean; flicker?: number; glow?: THREE.MeshBasicMaterial | null; bright?: number; sick?: number } = {},
  ): Lamp {
    const l: Lamp = {
      room,
      box: this.box(room),
      pos,
      color,
      power,
      range,
      level: 0,
      target: o.on ? 1 : 0,
      flicker: o.flicker ?? 0,
      glow: o.glow ?? null,
      bright: o.bright ?? 3,
      sick: o.sick ?? 0,
    };
    this.lamps.push(l);
    return l;
  }
  private light(): void {
    const M = this.models,
      R = this.scene;
    for (const [room, x, z, rot, sick] of TUBES) {
      const p = M.place('tube_lamp', R, [x, this.rooms.get(room)!.h, z], { rot, shadow: false });
      this.tubes.push(this.lamp(room, p.at('at_light'), WHITE, 7.5, 9.5, { glow: this.own(p.root), bright: 2.6, sick }));
    }
    for (const [room, x, y, z, rot] of REDS) {
      const p = M.place('red_lamp', R, [x, y, z], { rot, shadow: false });
      this.reds.push(
        this.lamp(room, p.at('at_light'), RED, 3.4, 8, { on: true, flicker: 0.08, glow: this.own(p.root), bright: 1.5 }),
      );
    }
    const nd = M.place('desk_lamp', R, [-2.3, 0.762, -2.98], { rot: -HP - 0.5, shadow: false }),
      od = M.place('desk_lamp', R, [-10.55, 0.762, -33.4], { rot: Math.PI + 0.5, shadow: false });
    this.lampNight = this.lamp('night', nd.at('at_light'), WARM, 5, 8, {
      on: true,
      flicker: 0.03,
      glow: this.own(nd.root),
      bright: 1.1,
    });
    this.lampOffice = this.lamp('office', od.at('at_light'), WARM, 5, 8, { flicker: 0.03, glow: this.own(od.root), bright: 1.1 });
    this.lampLift = this.lamp('lift', new THREE.Vector3(0, 1, 1), WARM, 6, 8.5, {
      on: true,
      flicker: 0.14,
      glow: this.own(this.lantern.root),
      bright: 1,
    });
    this.lampCell = this.lamp('contain', this.cell.at('at_light'), new THREE.Color(0.55, 1, 0.72), 1.6, 4.5, {
      on: true,
      flicker: 0.05,
    });
    this.havens.push(
      { name: 'tess', x: 0, z: 1, r: 2.7, on: true },
      { name: 'night', x: -3.4, z: -3.5, r: 2.7, on: true },
      { name: 'office', x: -9.9, z: -33.4, r: 2.9, on: false },
    );
  }
  haven(n: 'tess' | 'night' | 'office'): Haven {
    return this.havens.find((h) => h.name === n)!;
  }
  /** The lantern hangs from her hand: its light, and the safe place around it, go where she goes. */
  carry(hand: THREE.Vector3, time: number): void {
    const L = this.lantern.root,
      sway = Math.sin(time * 1.9) * 0.05;
    L.position.set(hand.x, hand.y - 0.38, hand.z);
    L.rotation.set(sway, 0, sway * 0.6);
    this.lampLift.pos.set(hand.x, hand.y - 0.2, hand.z);
    const h = this.haven('tess');
    h.x = hand.x;
    h.z = hand.z;
    const r = this.room(hand.x, hand.z);
    if (r !== this.lampLift.room) {
      this.lampLift.room = r;
      this.lampLift.box.copy(this.box(r));
    }
  }
  // ---------------------------------------------------------------- what shiny things reflect: a dim corridor with a few lamps
  reflect(renderer: THREE.WebGLRenderer): void {
    const s = new THREE.Scene(),
      m = new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: 'varying vec3 d; void main(){d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `varying vec3 d; void main(){ vec3 n=normalize(d); vec3 c=mix(vec3(.030,.032,.034),vec3(.050,.055,.058),smoothstep(-.2,.7,n.y)); float a=atan(n.x,n.z); c*=.75+.25*sin(a*4.); vec2 p=n.xz/max(n.y,.05); float t=step(.35,n.y)*(1.-smoothstep(.05,.07,abs(p.x)))*(1.-smoothstep(.16,.2,abs(fract(p.y*.8)-.5))); c+=vec3(.55,.66,.72)*t; c+=vec3(.35,.03,.015)*smoothstep(.985,.995,dot(n,normalize(vec3(.8,.35,-.5)))); gl_FragColor=vec4(c,1.);}`,
      });
    s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m));
    const p = new THREE.PMREMGenerator(renderer);
    this.env = p.fromScene(s, 0.02, 0.1, 50).texture;
    p.dispose();
  }
  enter(): void {
    if (!this.bundled) {
      this.bundled = true;
      new Bundle(
        this.scene,
        this.still.map((p) => ({ p, rooms: () => ['all'] })),
        new Set(),
      ).show(new Set(['all']));
    }
    if (this.env) reflecting(this.scene, this.env);
    ROOMS.on = true;
    AIR.uSnow.value = 0;
    AIR.uBare.value = 1;
    AIR.uHeats.value = 0;
  }
  // ---------------------------------------------------------------- every frame
  update(dt: number, time: number, eye: THREE.Vector3, screenH: number, fov: number): void {
    this.effects.update(dt, 0, 0, screenH, fov, this.keyK);
    const here = this.room(eye.x, eye.z),
      power = this.mains.level;
    this.hemi.intensity = 0.17 + 0.33 * power;
    for (const d of this.doors.values()) {
      d.open = damp(d.open, d.to, 3, dt);
      d.leaf.rotation.y = d.open * d.turn;
      d.shut.on = d.to < 0.5;
      d.ajar.on = d.open > 0.9;
    }
    /* A lamp in another room only counts when its light can reach her: through a door or a window. */
    if ((this.seenT -= dt) < 0) {
      this.seenT = 0.15;
      for (const l of this.lamps)
        this.seen.set(
          l,
          l.room === here ||
            (l.pos.distanceToSquared(eye) < 260 && this.solids.clear(l.pos.x, l.pos.y, l.pos.z, eye.x, eye.y, eye.z, 'mold')),
        );
    }
    const near: [number, Lamp][] = [];
    for (const l of this.lamps) {
      l.level = damp(l.level, l.target, l.target > l.level ? 14 : 10, dt);
      if (l.glow) l.glow.color.setScalar(0.05 + l.bright * l.level * this.flick(l, time));
      if (l.level > 0.004) near.push([l.pos.distanceTo(eye) + (this.seen.get(l) ? 0 : 7), l]);
    }
    near.sort((a, b) => a[0] - b[0]);
    let best: Lamp | null = null,
      bs = 0.04;
    for (const [d, l] of near) {
      if (d > 14) break;
      if (!this.seen.get(l)) continue;
      const v = ((l.power * l.level) / (2 + d * d)) * (l === this.keyOf ? 1.25 : 1);
      if (v > bs) {
        bs = v;
        best = l;
      }
    }
    if (best !== this.keyOf) {
      this.keyK = Math.max(0, this.keyK - dt * 5);
      if (this.keyK === 0) this.keyOf = best;
    } else this.keyK = Math.min(1, this.keyK + dt * 4);
    const k = this.keyOf,
      K = this.strong;
    if (k) {
      K.position.copy(k.pos);
      K.color.copy(k.color);
      K.distance = k.range * 1.2;
      K.intensity = k.power * k.level * this.flick(k, time) * this.keyK * 1.15;
      if (k.pos.y > 1.9 && k.color !== RED) K.target.position.set(k.pos.x + 0.02, 0, k.pos.z);
      else {
        K.target.position.set(eye.x, Math.min(eye.y - 0.7, k.pos.y), eye.z);
      }
    } else K.intensity = 0;
    K.target.updateMatrixWorld();
    const R = ROOMS.uRoom.value;
    this.pool.forEach((l, i) => {
      const n = near[i];
      if (!n) {
        l.intensity = 0;
        return;
      }
      const e = n[1],
        cut = near[TIER.lamps] ? smooth(near[TIER.lamps][0], near[TIER.lamps][0] - 3, n[0]) : 1;
      l.position.copy(e.pos);
      l.color.copy(e.color);
      l.distance = e.range;
      l.intensity = e.power * e.level * this.flick(e, time) * cut * (e === k && TIER.key ? 1 - 0.7 * this.keyK : 1);
      R[i]!.copy(e.box);
    });
  }
  /** less flashing for people who asked for it */ calm = false;
  private flick(l: Lamp, t: number): number {
    let f = 1 - l.flicker * (0.5 + 0.25 * Math.sin(t * 11.3 + l.pos.x) + 0.25 * Math.sin(t * 23.7 + l.pos.z * 3));
    if (l.sick > 0) {
      const n = Math.sin(t * 2.1 + l.pos.x * 3) + Math.sin(t * 3.7 + l.pos.z) + Math.sin(t * 0.9 + l.pos.x);
      if (n > 1.9 - l.sick * 1.3) f *= this.calm ? 0.6 : 0.25 + 0.6 * Math.abs(Math.sin(t * 17));
    }
    return f;
  }
}
