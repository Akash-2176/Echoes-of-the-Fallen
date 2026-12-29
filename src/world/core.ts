import * as THREE from 'three';
import plan from '../../art/core/plan.json';
import { Floor, HP, type Haven2, type Lamp, type Row, type TubeRow, type WallRow } from './floor';
import type { Cut, Models, ModelName, Placed } from './models';
import type { Solid } from './solids';
const PI = Math.PI;
const FURNITURE: readonly Row[] = [
  // dock
  ['locker_row', 2.65, -4.9, -HP],
  ['tool_cart', -2.5, -0.7, 0.3],
  ['crate_stack', 2.4, -0.7, PI],
  ['papers_floor', 0.8, -3.6, 0.3],
  ['waste_bin', -2.7, -5.7, 0],
  // cabin
  ['cabin_desk', -7.6, -5.45, 0],
  ['chair_lab', -8.6, -4.5, PI + 0.4],
  ['chair_lab', -6.4, -4.4, PI - 0.3],
  ['shelf_unit', -9.7, -0.86, PI],
  ['cabinet_file', -10.7, -4.8, HP],
  ['cabinet_file', -10.7, -4.25, HP],
  ['coat_stand', -3.7, -0.95, 0],
  ['filing_boxes', -8.2, -0.95, PI],
  ['waste_bin', -10.6, -5.6, 0],
  ['chair_lab', -9.9, -2.9, HP],
  // store
  ['locker_row', 9.65, -2.4, -HP],
  ['locker_row', 9.65, -4.4, -HP],
  ['shelf_unit', 5.2, -5.74, 0],
  ['shelf_unit', 6.5, -5.74, 0],
  ['tool_cart', 4.4, -1.2, 1.2],
  ['cable_drum', 7.6, -1.5, 0.4],
  ['gas_bottle', 3.5, -5.6, 0],
  ['gas_bottle', 3.85, -5.65, 1],
  ['crate_stack', 8.4, -5.5, 0],
  // the hall
  ['transformer', -10.9, -9.4, HP],
  ['transformer', 10.9, -8.6, -HP],
  ['tank_tall', -11, -15.2, HP],
  ['tank_tall', 11.2, -19.4, -HP],
  ['tank_tall', 10.9, -22.0, -HP],
  ['pump_big', -10.6, -26.6, HP],
  ['transformer', 9.6, -31.9, 0],
  ['tank_tall', -5.8, -32.6, 0],
  ['cable_drum', -5.2, -8.6, 0.5],
  ['cable_drum', 7.2, -11.4, 1.9],
  ['tool_cart', -8.3, -13.2, 0.8],
  ['tool_cart', 4.6, -32.2, 2.6],
  ['crate_stack', -12.1, -21.4, HP],
  ['crate_stack', 12.2, -26.2, -HP],
  ['cable_mess', 3.4, -11.6, 0.4],
  ['cable_mess', -7.8, -30.2, 1.8],
  ['core_growth_a', 5.6, -28.2, 0.4],
  ['core_growth_b', -8.4, -22.8, 1.4],
  ['core_growth_a', -3.2, -12.0, 2.6],
  ['papers_floor', -9.2, -11.4, 0],
  ['locker_row', 5.4, -6.55, PI],
  // pumps
  ['pump_big', 16.6, -9.6, PI],
  ['pump_big', 20.8, -9.6, PI],
  ['pump_big', 18.6, -16.8, 0],
  ['tank_tall', 23.9, -8.6, PI],
  ['tool_cart', 22.6, -17.6, 0.3],
  ['cable_drum', 14.6, -17.9, 0],
  ['gas_bottle', 24.6, -18.4, 0],
  ['core_growth_b', 23.6, -16.0, 2],
  // gas
  ['tank_tall', 15, -23.0, PI],
  ['tank_tall', 17.4, -23.0, PI],
  ['tank_tall', 19.8, -23.0, PI],
  ['gas_bottle', 22.6, -26, 0],
  ['gas_bottle', 22.6, -26.4, 0.6],
  ['gas_bottle', 22.6, -26.8, 1.4],
  ['core_growth_a', 20.6, -31, 0.7],
  ['core_growth_b', 15.4, -32.4, 0],
  ['crate_stack', 21.9, -32.9, 0],
  // casting room
  ['mould_rack', -14.0, -19.6, -HP],
  ['mould_rack', -14.0, -16.6, -HP],
  ['mould_rack', -25.4, -10.4, HP],
  ['mould_rack', -25.4, -13.4, HP],
  ['mould_rack', -19, -8.6, PI],
  ['tool_cart', -22.6, -9.0, 1],
  ['crate_stack', -16.2, -8.6, PI],
  ['cable_drum', -25, -17.6, 0],
  // tunnel
  ['gas_bottle', -23.3, -30.2, 0],
  ['tool_cart', -25.5, -27.4, HP],
  ['crate_stack', -16.4, -33.3, 0],
  ['cable_mess', -20.2, -32.3, 0],
  // Vorne's study
  ['desk_steel', -0.3, -40.4, PI],
  ['chair_lab', -0.2, -41.5, 0.15],
  ['bookcase', -4.75, -36.4, HP],
  ['bookcase', -4.75, -37.75, HP],
  ['bookcase', -4.75, -39.1, HP],
  ['cabinet_file', 4.7, -36.0, -HP],
  ['cabinet_file', 4.7, -36.55, -HP],
  ['filing_boxes', 4.4, -38.2, -HP],
  ['coat_stand', 4.4, -34.9, 0],
  ['chair_lab', 0.3, -38.9, PI + 0.3],
  ['waste_bin', 1.4, -41.3, 0],
  ['ashtray', 0.1, -40.3, 0, 0.762],
  ['papers_c', -0.95, -40.25, PI + 0.2, 0.762],
  ['filing_boxes', -4.5, -41.9, HP],
  ['papers_floor', 2.2, -39.6, 0.4],
  ['core_growth_b', 3.9, -41.5, 2.4],
];
const ON_WALL: readonly WallRow[] = [
  ['sign_exit', 0, 2.45, -0.002, PI],
  ['clock_wall', -2.998, 2.3, -4.4, HP],
  ['poster_safety', 2.998, 1.6, -1.4, -HP],
  ['clock_wall', -7.4, 2.35, -0.602, PI],
  ['poster_safety', -10.998, 1.6, -2.4, HP],
  ['helmet_hook', 3.202, 1.65, -4.4, HP],
  ['sign_containment', -4.6, 1.9, -6.202, PI],
  ['poster_safety', 12.998, 1.7, -15.4, -HP],
  ['sign_exit', -12.998, 2.8, -14.0, HP],
  ['helmet_hook', -19.6, 1.65, -8.002, PI],
  ['clock_wall', 13.202, 2.9, -10.6, HP],
  ['sign_containment', 1.6, 1.9, -33.998, 0],
  ['clock_wall', 4.998, 2.2, -40.2, -HP],
  ['vent_grille', -2.4, 2.6, -42.598, 0],
];
const TUBES: readonly TubeRow[] = [
  ['dock', 0, -3, 0, 0.2],
  ['cabin', -7.2, -3.2, HP, 0],
  ['store', 6.6, -3.2, HP, 0.7],
  ['hall', -9, -9.6, 0, 0],
  ['hall', 9, -13.6, 0, 0.3],
  ['hall', -9, -24.4, 0, 0.5],
  ['hall', 8.4, -27.6, 0, 0],
  ['hall', 0, -31.6, HP, 0],
  ['pump', 19, -13.2, HP, 0],
  ['gas', 18, -27.6, HP, 0.3],
  ['cast', -19.4, -14.6, HP, 0.2],
  ['tun_a', -24.5, -27.6, 0, 0.8],
  ['tun_b', -18, -32.3, HP, 0],
  ['study', 0, -38.4, HP, 0],
];
/** The grey people: model, x, z, turn, pose; only plaster when the last is true. */
const FIGURES: readonly (readonly [ModelName, number, number, number, number, boolean?])[] = [
  ['still_a', -3.6, -10.4, 0.6, 0],
  ['still_b', 4.9, -9.2, -0.4, 1],
  ['still_a', 9.4, -16.2, -1.4, 0],
  ['still_c', -8.7, -19.0, 1.3, 1],
  ['still_a', 8.7, -25.2, -2, 0],
  ['still_b', -3.2, -30.6, 2.8, 0],
  ['still_c', 2.7, -30.2, 3.3, 1],
  ['still_a', 19.2, -12.2, -1.6, 0],
  ['still_c', 15.6, -14.4, 1.2, 1],
  ['still_a', 16.9, -26.6, -2.4, 0],
  ['still_b', 21.6, -29.0, -1.2, 1],
  ['still_a', -17.6, -32.2, 1.5, 0],
  ['still_a', -16.4, -11.4, 1.2, 0],
  ['still_b', -21.4, -12.6, 0.8, 1],
  ['still_c', -17.4, -18.4, 0.4, 0],
  ['still_a', -23.0, -18.8, 1.0, 1],
  ['still_b', -18.6, -13.0, 0.2, 0, true],
  ['still_a', -20.0, -15.4, 2.0, 1, true],
  ['still_c', -22.4, -15.6, -0.5, 0, true],
  ['still_a', -16.0, -15.0, 2.6, 1, true],
  ['still_b', -21.0, -18.0, -2.2, 0, true],
  ['still_c', -18.8, -10.4, 3.0, 1, true],
  ['still_a', -23.8, -11.8, 1.4, 0, true],
  ['still_b', -15.6, -18.2, -1.2, 0, true],
];
export const PIT = plan.pit;
export type Pipe = 'red' | 'blue' | 'yellow';
export class Core extends Floor {
  readonly figures = FIGURES;
  readonly valves: Record<Pipe, Placed>;
  readonly bridge: Placed;
  readonly heart: Placed;
  readonly heartLamp: Lamp;
  readonly heartGlow: THREE.MeshBasicMaterial;
  readonly chair: Placed;
  readonly switch_: Placed;
  readonly desk: Placed;
  readonly study: Haven2;
  readonly chart: Placed;
  readonly diary: Placed;
  readonly brick: { placed: Placed; cut: Cut };
  readonly carl: Placed;
  readonly gap: Solid[];
  readonly pitGlow: THREE.MeshBasicMaterial;
  readonly rotors: THREE.Object3D[] = [];
  constructor(models: Models) {
    super(models, {
      shell: 'core_shell',
      plan,
      furniture: FURNITURE.filter((r) => r[0] !== 'cabin_desk'),
      walls: ON_WALL,
      tubes: TUBES,
      tube: { color: new THREE.Color(1, 0.92, 0.78), power: 8, range: 12, bright: 2.4 },
      leaf: { leaf: 'lab_door' },
      flip: ['store'],
      drop: { hall: 4.2, pump: 1.2, gas: 0.8, cast: 0.8 },
      grow: { dock: [-3.1, -9, 3.1, 0.1], lift: [-1.3, -1.5, 1.3, 2.7], tun_b: [-26.1, -33.9, -13.1, -30.7] },
      floors: {
        dock: 'concrete',
        hall: 'concrete',
        cabin: 'tile',
        store: 'concrete',
        pump: 'concrete',
        gas: 'concrete',
        cast: 'concrete',
        tun_a: 'concrete',
        tun_b: 'concrete',
        study: 'wood',
        lift: 'concrete',
      },
      fog: 0.017,
      hemi: [0.05, 0.3],
    });
    for (const t of this.tubes)
      if (t.room === 'hall') {
        t.power = 15;
        t.range = 17;
      }
    const M = models,
      R = this.scene,
      S = this.solids;
    const valve = (x: number, z: number, rot: number, band: Pipe): Placed => {
      const p = this.put('valve_station', x, z, rot);
      for (const b of ['red', 'blue', 'yellow'] as const) p.node(`band_${b}`).visible = b === band;
      return p;
    };
    this.valves = {
      red: valve(24.45, -13.2, -HP, 'red'),
      blue: valve(-19.6, -21.1, 0, 'blue'),
      yellow: valve(18.4, -33.1, 0, 'yellow'),
    };
    /* The rail round the pit, as many short straight pieces, with a gap where the bridge comes down. */ const ring = (
      r: number,
      n: number,
      open: number,
    ): Solid[] => {
      const g: Solid[] = [];
      for (let i = 0; i < n; i++) {
        const a = ((i + 0.5) / n) * 2 * PI,
          x = PIT.x + Math.sin(a) * r,
          z = PIT.z + Math.cos(a) * r,
          s = S.add(x, z, (PI * r) / n + 0.02, 0.05, a, 0, 1.05, 'rail');
        if (Math.abs(x) < open && z > PIT.z) g.push(s);
      }
      return g;
    };
    const inner = ring(PIT.island - 0.12, 20, 0.75),
      outer = ring(PIT.r + 0.28, 48, 0.8);
    this.gap = [...inner, ...outer];
    for (const x of [-1.02, 1.02])
      S.add(x, (PIT.z + PIT.island + PIT.z + PIT.r) / 2, 0.06, (PIT.r - PIT.island) / 2, 0, 0, 1.05, 'rail');
    this.bridge = M.place('core_bridge', R, [0, 0, PIT.z + PIT.r]);
    this.heart = this.put('core_heart', 0, -21.1, 0);
    this.heartGlow = this.glow(this.heart.node('glow_core'));
    const h = this.heart.at('at_light');
    this.heartLamp = this.lamp(
      'hall',
      new THREE.Vector3(h.x, Math.min(h.y, 3.4), h.z + 1.35),
      new THREE.Color(1, 0.5, 0.16),
      17,
      21,
      { on: true, flicker: 0.05 },
    );
    this.pitGlow = this.glow(this.shell.node('glow_pit'));
    this.scene.traverse((o) => {
      if (o.name === 'rotor') this.rotors.push(o);
    });
    this.chair = this.put('conduit_chair', 0, -19.2, 0);
    this.switch_ = this.put('main_switch', 3.7, -12.2, 0);
    this.desk = this.put('cabin_desk', -7.6, -5.45, 0);
    this.carl = M.place('carl', R, [1, 0, 1.6]);
    this.study = this.warm('study', 'study', 'desk_lamp', -1.0, 0.762, -40.65, PI + 0.4, 2.8, { on: true, power: 5, range: 8 });
    this.study.haven.x = -0.3;
    this.study.haven.z = -40.2;
    this.chart = M.place('valve_chart', R, [1.9, 1.6, -42.53], { rot: 0 });
    this.diary = M.place('vorne_diary', R, [0.45, 0.762, -40.5], { rot: PI - 0.1 });
    this.brick = this.lie('ward_wall_false', 13.1, -29.4, HP, 'brick');
  }
}
