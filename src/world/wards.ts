import * as THREE from 'three';
import plan from '../../art/wards/plan.json';
import { Floor, HP, type Haven2, type Lamp, type Row, type TubeRow, type WallRow } from './floor';
import { LAYER, setLayer, type Cut, type Models, type Placed } from './models';
const PI = Math.PI;
const FURNITURE: readonly Row[] = [
  // entry: reception, waiting bench of chairs
  ['ward_counter', 2.5, -3.7, -HP],
  ['chair_lab', 3.45, -3.4, -HP + 0.5],
  ['chair_wood', -3.62, -1.9, HP],
  ['chair_wood', -3.62, -2.6, HP],
  ['chair_wood', -3.6, -3.35, HP - 0.15],
  ['radiator_old', -3.88, -5.4, HP],
  ['wheelchair', -3.2, -6.5, 1.1],
  ['coat_stand', 3.6, -0.5, 0.6],
  ['waste_bin', 3.7, -6.7, 0],
  ['telephone_desk', 2.5, -4.8, -HP + 0.2, 1.1],
  ['papers_floor', -1.5, -5.6, 0.7],
  ['mug', 2.55, -2.6, 1, 1.1],
  // south hall
  ['linen_cart', -8.8, -7.72, PI],
  ['radiator_old', 9.6, -7.33, PI],
  ['walking_frame', 2.9, -9.6, 0.5],
  ['ward_bed', -11.9, -7.95, HP + 0.05],
  ['papers_floor', 6.3, -8.9, 1.4],
  ['ceiling_panel_fallen', -5.6, -8.3, 0.8],
  ['iv_stand', 13.4, -7.75, 1],
  ['chair_wood', 11.2, -9.75, 0.2],
  // west hall
  ['radiator_old', -11.13, -13.4, -HP],
  ['iv_stand', -11.5, -16.6, 0.3],
  ['chair_wood', -13.62, -24.6, HP],
  ['linen_cart', -11.5, -29.7, -HP],
  ['wheelchair', -13.3, -11, 2.2],
  ['broken_glass', -12.3, -22.6, 0.4],
  ['papers_floor', -12.6, -27.6, 2],
  // east hall
  ['radiator_old', 11.13, -15.4, HP],
  ['gurney', 11.65, -23.3, 0.03],
  ['chair_wood', 13.6, -26, -HP],
  ['waste_bin', 13.7, -17, 0],
  ['ceiling_panel_fallen', 12.3, -30.6, 2.1],
  ['gas_bottle', 11.25, -32.3, 0],
  ['papers_floor', 12.7, -12.4, 0.4],
  // north hall
  ['radiator_old', -9.2, -35.88, 0],
  ['chair_wood', 8.4, -33.38, PI],
  ['linen_cart', 5.6, -35.55, 0],
  ['walking_frame', -5.6, -33.5, 2.4],
  ['iv_stand', -2.6, -35.6, 0],
  ['crate_stack', 12.9, -35.4, 0],
  // dormitory
  ['ward_bed', -9.2, -20.05, 0],
  ['ward_bed', -6.9, -20.05, 0.02],
  ['ward_bed', -2.3, -20.05, -0.03],
  ['ward_bed', -9.6, -11.55, PI],
  ['ward_bed', -7.5, -11.55, PI + 0.03],
  ['ward_bed', -2.9, -11.55, PI],
  ['ward_bed', -1.1, -11.6, PI - 0.05],
  ['ward_screen', -8.05, -19.7, HP + 0.1],
  ['ward_screen', -3.45, -19.6, HP - 0.2],
  ['ward_screen', -8.6, -12.2, HP],
  ['slippers', -6.1, -19.4, 0.3],
  ['slippers', -3.6, -12.3, PI],
  ['desk_steel', -0.72, -15.9, -HP],
  ['chair_lab', -1.75, -15.8, HP + 0.4],
  ['iv_stand', -5.6, -20.8, 0],
  ['radiator_old', -0.24, -18.6, -HP],
  ['chair_wood', -8.0, -15.6, 1.2],
  ['papers_floor', -5.3, -14.2, 1],
  ['pill_cups', -0.7, -15.3, 0, 0.762],
  ['cabinet_file', -0.45, -13.3, -HP],
  ['books_pile', -10.55, -14.4, HP],
  // day room
  ['tv_stand', 5.4, -20.75, 0],
  ['armchair_ward', 3.9, -17.7, PI - 0.25],
  ['armchair_ward', 5.5, -17.3, PI],
  ['armchair_ward', 7.2, -17.6, PI + 0.3],
  ['table_games', 2.5, -13.4, 0],
  ['chair_wood', 2.5, -12.5, PI],
  ['chair_wood', 2.55, -14.35, 0.1],
  ['bookcase', 0.28, -16.8, HP],
  ['bookcase', 0.28, -18.1, HP],
  ['radiator_old', 10.67, -14.2, -HP],
  ['armchair_ward', 9.7, -11.4, PI + 0.8],
  ['doll', 6.4, -19.2, PI - 0.3],
  ['books_pile', 0.9, -19.7, 0.4],
  ['chair_wood', 9.9, -20.6, -0.5],
  ['papers_floor', 6.6, -13.2, 0],
  ['walking_frame', 8.6, -18.5, 2.7],
  // bath
  ['bathtub_ward', -5.05, -24.2, -HP],
  ['bathtub_ward', -5.05, -26.7, -HP],
  ['bathtub_ward', -5.05, -29.2, -HP],
  ['bathtub_ward', -9.85, -28.3, HP],
  ['bathtub_ward', -9.85, -30.8, HP],
  ['sink_unit', -8.1, -21.62, PI],
  ['linen_cart', -5.0, -31.9, -HP - 0.3],
  ['wheelchair', -7.7, -31.7, 0.4],
  ['chair_wood', -6.6, -22.0, PI],
  ['ward_screen', -7.6, -26.0, 0.3],
  // chapel
  ['altar', 0, -22.1, PI],
  ['pew', -2.1, -31.1, 0],
  ['pew', 2.1, -31.1, 0],
  ['pew', -2.1, -29.8, 0],
  ['pew', 2.1, -29.8, 0.05],
  ['pew', -2.15, -28.5, 0.02],
  ['pew', 2.1, -28.5, 0],
  ['candle_stand', -2.9, -22.5, PI],
  ['candle_stand', 2.9, -22.5, PI],
  ['books_pile', 3.4, -32.3, 0],
  // treatment
  ['couch_treat', 7.4, -26.2, 0],
  ['ect_unit', 8.7, -25.4, -HP],
  ['desk_steel', 4.6, -29.4, HP],
  ['chair_lab', 5.7, -29.3, -HP + 0.2],
  ['cabinet_file', 4.4, -31.9, HP],
  ['cabinet_file', 4.4, -31.35, HP],
  ['ward_screen', 9.3, -23.2, 0.4],
  ['trolley', 6.2, -22.2, 0.1],
  ['iv_stand', 6.4, -27.2, 0],
  ['sink_unit', 8.6, -32.58, 0],
  ['waste_bin', 5.0, -28.2, 0],
  // cells
  ['ward_bed', -17.0, -14.8, HP],
  ['ward_bed', -17.0, -18.4, HP],
  ['ward_bed', -17.0, -22.0, HP],
  ['slippers', -15.6, -14.5, 1],
  ['papers_floor', -16, -17.0, 0],
  ['walking_frame', -17.6, -19.8, 1],
  // Helen's room
  ['bed_child', -18.3, -31.5, 0],
  ['doll', -18.25, -31.9, 0.2, 0.52],
  ['chair_wood', -15.2, -31.9, 0.3],
  ['books_pile', -16.7, -32.3, 0],
  ['slippers', -17.3, -31.0, 0.2],
  ['bookcase', -14.4, -27.6, -HP],
  // records
  ['shelf_unit', 19.7, -11.6, -HP],
  ['shelf_unit', 19.7, -12.9, -HP],
  ['shelf_unit', 19.7, -14.2, -HP],
  ['shelf_unit', 19.7, -15.5, -HP],
  ['cabinet_file', 15.2, -10.75, PI],
  ['cabinet_file', 15.75, -10.75, PI],
  ['cabinet_file', 16.3, -10.75, PI],
  ['cabinet_file', 16.85, -10.75, PI],
  ['desk_steel', 16.7, -16.4, 0],
  ['chair_lab', 16.8, -15.4, PI + 0.3],
  ['filing_boxes', 18.2, -10.8, PI],
  ['crate_stack', 14.8, -16.5, HP],
  ['papers_floor', 17.4, -13.2, 0.4],
  ['filing_boxes', 18.6, -13.4, 0.6],
  // nurses
  ['desk_steel', 14.95, -21.4, HP],
  ['chair_lab', 16.0, -21.3, -HP - 0.3],
  ['shelf_unit', 18.6, -17.42, PI],
  ['cabinet_file', 19.7, -18.2, -HP],
  ['cabinet_file', 19.7, -18.75, -HP],
  ['coat_stand', 14.7, -23.6, 0],
  ['linen_cart', 19.4, -22.4, -HP],
  ['chair_wood', 17.6, -23.5, 0.1],
  ['mug', 14.7, -20.95, 0, 0.762],
  ['pill_cups', 14.75, -22.05, 0.6, 0.762],
  ['telephone_desk', 14.6, -21.75, HP + 0.2, 0.762],
  ['waste_bin', 15.0, -20.3, 0],
  // Vorne's own room
  ['desk_steel', -3.75, -40.2, HP],
  ['chair_lab', -2.7, -40.1, -HP + 0.3],
  ['bookcase', -4.3, -42.4, HP],
  ['bookcase', -4.3, -43.7, HP],
  ['bookcase', 4.3, -38.0, -HP],
  ['bookcase', 4.3, -39.3, -HP],
  ['gurney', 1.4, -43.4, -HP],
  ['chair_wood', 0.2, -43.2, HP],
  ['coat_stand', -4.0, -36.7, 0.3],
  ['iv_stand', 0.75, -44.5, 0],
  ['cabinet_file', 4.2, -41.4, -HP],
  ['filing_boxes', -3.0, -44.6, 0],
  ['books_pile', -3.6, -39.2, 1],
  ['ashtray', -3.6, -40.75, 0, 0.762],
  ['papers_b', -3.7, -40.0, HP, 0.762],
  ['waste_bin', -3.9, -41.2, 0],
];
const ON_WALL: readonly WallRow[] = [
  ['clock_wall', -3.998, 2.2, -4.2, HP],
  ['picture_frame_wall', -3.998, 1.6, -1.2, HP],
  ['notice_board', 3.998, 1.6, -6.2, -HP],
  ['poster_safety', -1.9, 1.62, -0.002, PI],
  ['calendar_wall', 3.998, 1.6, -2.3, -HP],
  ['picture_frame_wall', -2.6, 1.6, -10.198, 0],
  ['clock_wall', 2.2, 2.3, -10.198, 0],
  ['sign_exit', 0, 2.55, -10.198, 0],
  ['vent_grille', 11.4, 2.5, -10.198, 0],
  ['notice_board', -9.4, 1.6, -10.198, 0],
  ['wall_phone', -13.998, 0.3, -9.2, HP],
  ['picture_frame_wall', -11.002, 1.6, -21.2, -HP],
  ['clock_wall', -13.998, 2.3, -26.1, HP],
  ['sign_exit', -13.998, 2.3, -11.4, HP],
  ['picture_frame_wall', 11.002, 1.6, -21.6, HP],
  ['poster_safety', 13.998, 1.6, -25.2, -HP],
  ['clock_wall', 13.998, 2.3, -30.4, -HP],
  ['vent_grille', 13.998, 2.5, -9, -HP],
  ['picture_frame_wall', -4, 1.6, -35.998, 0],
  ['picture_frame_wall', 4.2, 1.6, -35.998, 0],
  ['notice_board', 9.6, 1.6, -35.998, 0],
  ['clock_wall', 2.4, 2.3, -33.002, PI],
  ['clock_wall', -5.4, 2.6, -21.198, 0],
  ['clipboard_chart', -9.2, 1.35, -21.198, 0],
  ['clipboard_chart', -2.3, 1.35, -21.198, 0],
  ['calendar_wall', -0.102, 1.6, -14.4, -HP],
  ['medicine_cabinet', -0.102, 1.55, -17.2, -HP],
  ['picture_frame_wall', 0.102, 1.7, -14.6, HP],
  ['clock_wall', 8.3, 2.5, -21.198, 0],
  ['notice_board', 10.798, 1.6, -12.2, -HP],
  ['medicine_cabinet', -10.798, 1.55, -26.3, HP],
  ['vent_grille', -7.4, 2.7, -32.798, 0],
  ['clipboard_chart', -4.102, 1.4, -30.6, -HP],
  ['reagent_shelf', 4.102, 1.65, -25.2, HP],
  ['clock_wall', 4.102, 2.4, -29.4, HP],
  ['medicine_cabinet', 6.2, 1.55, -32.798, 0],
  ['poster_safety', 9.9, 1.6, -21.402, PI],
  ['picture_frame_wall', -16.6, 1.5, -26.602, PI],
  ['calendar_wall', -19.198, 1.45, -29.4, HP],
  ['clock_wall', 17, 2.2, -16.998, 0],
  ['ward_board', 17.4, 1.55, -23.998, 0],
  ['calendar_wall', 16.2, 1.6, -17.202, PI],
  ['clock_wall', 19.998, 2.2, -20.9, -HP],
  ['picture_frame_wall', -4.498, 1.8, -40.6, HP],
  ['clock_wall', 4.498, 2.2, -43.2, -HP],
  ['picture_frame_wall', -1.6, 1.6, -44.998, 0],
];
const PLATES: readonly (readonly [string, number, number, number])[] = [
  ['dorm', -4.2, -10.198, 0],
  ['dorm', -11.002, -17.7, -HP],
  ['day', 4.5, -10.198, 0],
  ['day', 11.002, -17.4, HP],
  ['bath', -11.002, -23.5, -HP],
  ['chapel', 1.2, -33.002, PI],
  ['treat', 11.002, -27.0, HP],
  ['records', 13.998, -12.3, -HP],
  ['nurse', 13.998, -17.6, -HP],
  ['private', -1.05, -35.998, 0],
];
const TUBES: readonly TubeRow[] = [
  ['entry', 0, -3.6, 0, 0.25],
  ['south', -8, -8.7, HP, 0],
  ['south', 8, -8.7, HP, 0.5],
  ['west', -12.5, -13.6, 0, 0],
  ['west', -12.5, -22, 0, 0.8],
  ['west', -12.5, -30, 0, 0.2],
  ['east', 12.5, -14.6, 0, 0.1],
  ['east', 12.5, -22.4, 0, 1],
  ['east', 12.5, -30, 0, 0],
  ['north', -8, -34.5, HP, 0.5],
  ['north', 0, -34.5, HP, 0],
  ['north', 8, -34.5, HP, 0.8],
  ['dorm', -6.6, -15.8, HP, 0.3],
  ['day', 5.2, -16.4, HP, 0.6],
  ['bath', -7.4, -27.4, 0, 0.4],
  ['treat', 7.4, -28.4, 0, 0.2],
  ['records', 17.2, -13.8, 0, 0.9],
  ['private', 0, -41.2, 0, 0],
];
/** Candle ends that can be lit: name, room, x, height, z. */
const CANDLES = [
  ['west', 'west', -13.62, 0.455, -24.6],
  ['north', 'north', 8.4, 0.455, -33.38],
  ['east', 'east', 13.6, 0.455, -26],
  ['dorm', 'dorm', -0.72, 0.762, -16.35],
  ['bath', 'bath', -6.6, 0.455, -22.0],
] as const;
/** Places where an Echo can stand. */
export const SPOTS: readonly (readonly [number, number])[] = [
  [-12.5, -12],
  [-12.6, -19.5],
  [-12.4, -27],
  [-12.5, -34.5],
  [-6.6, -34.5],
  [6.6, -34.4],
  [12.5, -34.3],
  [12.9, -28.6],
  [12.8, -20],
  [12.5, -11],
  [7.4, -8.7],
  [-7.2, -9.2],
  [0, -9.2],
  [-5.2, -16.6],
  [5.6, -14.7],
  [-7.5, -28.4],
  [1.2, -34.5],
];
export class Wards extends Floor {
  readonly candles = new Map<string, Haven2>();
  readonly nurse: Haven2;
  readonly study: Haven2;
  readonly dinner: Haven2;
  readonly brick: { placed: Placed; cut: Cut };
  readonly files: Record<'3' | '7' | '12', Placed>;
  readonly book: Placed;
  readonly memo: Placed;
  readonly board: Placed;
  readonly visitors: Placed;
  readonly keys: Placed;
  readonly key: Placed;
  readonly shape: Placed;
  readonly table: Placed;
  readonly mine: Placed;
  readonly his: Placed;
  readonly father: Placed;
  readonly carl: Placed;
  readonly pump: Placed;
  readonly recorder: Placed;
  readonly tv: THREE.MeshBasicMaterial | null;
  readonly tvLamp: Lamp;
  constructor(models: Models) {
    super(models, {
      shell: 'wards_shell',
      plan,
      furniture: FURNITURE.filter((r) => r[0] !== 'tv_stand'),
      walls: ON_WALL.filter((r) => r[0] !== 'ward_board'),
      tubes: TUBES,
      tube: { color: new THREE.Color(0.78, 1, 0.76), power: 5.4, range: 9.5, bright: 2.2 },
      leaf: { leaf: 'ward_door', cell: 'cell_door', code: 'code_door' },
      flip: ['dorm_w', 'bath', 'records', 'nurse'],
      grow: {
        entry: [-4.1, -10.3, 4.1, 0.1],
        west: [-14.1, -36.1, -10.9, -7.1],
        east: [10.9, -36.1, 14.1, -7.1],
        lift: [-1.3, -1.5, 1.3, 2.7],
      },
      floors: { chapel: 'wood', private: 'wood', day: 'wood', lift: 'concrete' },
      fog: 0.026,
      hemi: [0.13, 0.34],
    });
    const M = models,
      R = this.scene,
      desk = 0.762;
    for (const [n, x, z, rot] of PLATES) {
      const p = M.place('ward_plates', R, [x, 1.62, z], { rot });
      for (const k of ['dorm', 'day', 'bath', 'chapel', 'treat', 'records', 'nurse', 'private']) {
        const o = p.node(`plate_${k}`);
        if (k === n) o.position.y = 0;
        else o.removeFromParent();
      }
    }
    for (const n of [1, 2, 3]) {
      const d = this.door(`cell_${n}`).placed;
      for (const k of [1, 2, 3]) if (k !== n) d.node(`plate_${k}`).visible = false;
    }
    this.nurse = this.warm('nurse', 'nurse', 'desk_lamp', 14.72, desk, -20.6, HP + 0.5, 2.8, { on: true, power: 5, range: 8 });
    this.nurse.haven.x = 16;
    this.nurse.haven.z = -21.2;
    this.study = this.warm('study', 'private', 'desk_lamp', -3.9, desk, -39.65, HP + 0.4, 2.6, { on: false, power: 5, range: 8 });
    this.study.haven.x = -2.8;
    for (const [n, room, x, y, z] of CANDLES)
      this.candles.set(n, this.warm(n, room, 'candle', x, y, z, 0.4, 2.1, { on: false, power: 2.6, range: 6, flicker: 0.16 }));
    this.table = this.put('table_two', 0, -25.3, 0);
    this.his = this.put('chair_wood', 0, -24.42, PI);
    this.mine = this.put('chair_wood', 0.05, -26.25, 0);
    const t = this.table.at('at_light');
    this.dinner = this.warm('dinner', 'chapel', 'candle', t.x, t.y, t.z, 0, 2.6, {
      on: false,
      power: 3.4,
      range: 8,
      flicker: 0.14,
    });
    this.father = M.place('thomas', R, [0, 0, -24.42], { rot: PI });
    this.carl = M.place('carl', R, [1.4, 0, -43.4]);
    this.pump = this.put('drip_pump', 2.35, -43.9, -0.4);
    this.recorder = M.place('tape_recorder', R, [-3.75, desk, -39.1 - 0.35], { rot: HP - 0.1 });
    this.brick = this.lie('ward_wall_false', 10.9, -28, HP, 'brick');
    this.shape = this.put('ward_bed_shape', -4.6, -20.05, 0);
    const c = this.shape.at('at_chart');
    const file = (n: 3 | 7 | 12, x: number, y: number, z: number, rot: number): Placed => {
      const p = M.place('patient_file', R, [x, y, z], { rot });
      for (const k of [3, 7, 12]) p.node(`name_${k}`).visible = k === n;
      return p;
    };
    this.files = {
      '3': file(3, c.x, c.y, c.z, 0),
      '7': file(7, -15.2, 0.455, -31.9, 0.5),
      '12': file(12, 4.75, desk, -29.1, HP + 0.2),
    };
    setLayer(this.files['7'].root, LAYER.finder);
    this.book = M.place('nurse_book', R, [15.0, desk, -21.3], { rot: HP + 0.15 });
    this.memo = M.place('papers_a', R, [15.05, desk, -20.92], { rot: HP - 0.2 });
    this.board = M.place('ward_board', R, [17.4, 1.55, -23.998]);
    this.visitors = M.place('papers_c', R, [16.5, desk, -16.3], { rot: 0.2 });
    this.keys = M.place('cell_keys', R, [19.998, 1.5, -20.0], { rot: -HP });
    this.key = M.place('cell_key', R, [0, -5, 0]);
    this.key.root.visible = false;
    const tv = this.put('tv_stand', 5.4, -20.75, 0);
    this.tv = this.own(tv.node('screen'));
    this.tvLamp = this.lamp('day', new THREE.Vector3(5.4, 1.1, -20.1), new THREE.Color(0.6, 0.75, 1), 2.2, 6, { flicker: 0.5 });
  }
}
