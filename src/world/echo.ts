import * as THREE from 'three';
import { TIER } from '../render/tier';
import plan from '../../art/echo/plan.json';
import { Floor, HP, WARM, type Haven2, type Lamp, type Row, type WallRow } from './floor';
import { dissolvable, LAYER, MATERIAL, setLayer, type Cut, type Models, type ModelName, type Placed } from './models';
import type { Surface } from './stage';
const PI = Math.PI;
const FURNITURE: readonly Row[] = [
  // the corridor, exactly as he remembers it
  ['trolley', -1.15, -15.6, HP],
  ['wheelchair', 7.4, -18.55, PI],
  ['cabinet_file', 11.4, -20.66, 0],
  ['cabinet_file', 12.0, -20.66, 0],
  ['stool_lab', 4.9, -20.6, 0],
  ['waste_bin', 1.2, -14.2, 0],
  ['coat_stand', -1.15, -1.0, 0],
  ['doll', 1.25, -17.5, -HP - 0.4],
  // the kitchen
  ['home_table', -5, -9.6, 0],
  ['chair_wood', -6.15, -9.6, HP],
  ['chair_wood', -5, -10.75, 0.1],
  ['chair_wood', -5.1, -8.45, PI - 0.15],
  ['home_dresser', -8.3, -8.2, HP],
  ['home_stove', -6.9, -13.2, 0],
  ['coat_stand', -2.1, -13.1, 0],
  // what she has walked past
  ['car', -17, -70, 0.7],
  ['sign_ashmoor', 9, -66, -0.5],
  ['lamp_post', -6, -69, 0.4],
  ['lamp_post', 15.5, -80, -2.2],
  ['generator', 19, -73, -1.1],
  ['dead_tree', -21, -83, 1.1],
  ['dead_tree', 23, -91, 0.2],
  ['fence_panel', 14, -64, 0.3],
  ['fence_panel', -12, -62.5, -0.4],
  ['gurney', -14, -89, 0.8],
  ['hospital_bed', 13.6, -87, -0.5],
  ['hospital_bed', 16.4, -88.4, -0.7],
  ['ward_bed', -15.2, -78.6, 0.9],
  ['ward_bed', -17.6, -80.6, 1.0],
  ['ward_bed', -19.7, -88, 1.2],
  ['pew', 13.4, -94.6, -0.9],
  ['pew', 15, -96.8, -1],
  ['wheelchair', 4.2, -71, 2.1],
  ['cabinet_file', -4.6, -73.4, 0.6],
  ['tape_recorder', 6, -91.6, -0.4, 0.02],
  ['crate_stack', -9.6, -93.6, 0.7],
  ['stool_lab', -3, -80.4, 0],
  ['doll', 2.3, -78.2, 0.4],
  // the desk without end
  ['archive_desk', 0, -92, 0],
  ['archive_desk', -4.6, -92.5, 0.22],
  ['archive_desk', 4.75, -92.6, -0.24],
  ['desk_lamp', -0.42, -92.38, 0.3, 0.8],
];
const ON_WALL: readonly WallRow[] = [
  ['notice_board', 1.498, 1.5, -8.2, -HP],
  ['wall_phone', 1.498, 1.45, -2.4, -HP],
  ['calendar_wall', -1.498, 1.6, -5.2, HP],
  ['sign_exit', 0, 2.35, -20.998, 0],
  ['drawing_a', 3.1, 1.35, -20.998, 0],
  ['drawing_b', 6.3, 1.45, -20.998, 0],
  ['drawing_c', 9.4, 1.3, -20.998, 0],
  ['clock_wall', 9.6, 2.3, -18.002, PI],
  ['home_window', -5, 1.5, -5.602, PI],
];
/** One wrong thing of the corridor: what the eye sees, what the camera sees, and where a photo has to point. */
export interface Wrong {
  eye: Placed | null;
  cut: Cut | null;
  camera: Placed | null;
  mid: THREE.Vector3;
}
/** One scene in the snow: `extra` stands there in truth, or only as he tells it. */
export interface Scene {
  id: 'cell' | 'father' | 'conduit' | 'tess';
  x: number;
  z: number;
  truth: Placed;
  lie: Placed | null;
  cut: Cut;
  mid: THREE.Vector3;
}
export const WHITE = { x0: -34, z0: -118, x1: 34, z1: -58, h: 90 },
  KEEPER = new THREE.Vector3(0, 0, -93.15);
const PALE = new THREE.Color(0.44, 0.475, 0.52),
  NIGHT = new THREE.Color(0x05070a);
export class Echo extends Floor {
  readonly wrong: Wrong[] = [];
  readonly double: Placed;
  readonly father: Placed;
  readonly kitchen: Lamp;
  readonly scenes: Scene[] = [];
  readonly archivist: Placed;
  readonly archCut: Cut;
  readonly vorne: Placed;
  readonly free: Placed;
  readonly helen: Placed;
  readonly crowd: Placed[] = [];
  readonly gate: Placed;
  readonly gateLight: THREE.MeshBasicMaterial;
  readonly matches: Placed;
  readonly candle: Haven2;
  readonly clock: Placed;
  readonly clockWrong: Placed;
  private sun = new THREE.DirectionalLight(0xf3f0ea, 0);
  /** 1 when she stands in the white */ outside = 0;
  /** 0 to 1: the archive burns */ burning = 0;
  constructor(models: Models) {
    super(models, {
      shell: 'echo_shell',
      plan: plan as never,
      furniture: FURNITURE,
      walls: ON_WALL,
      tubes: [
        ['vest_a', 0, 1.7, 0, 0],
        ['hall_a', 0, -4, 0, 0],
        ['hall_a', 0, -9.5, 0, 0],
        ['hall_a', 0, -15, 0, 0],
        ['hall_b', 4, -19.5, HP, 0],
        ['hall_b', 9.6, -19.5, HP, 0],
        ['vest_b', 15.7, -19.5, HP, 0],
      ],
      tube: { color: new THREE.Color(0.9, 1, 0.9), power: 7, range: 9, bright: 2.4 },
      leaf: { leaf: 'lab_door' },
      floors: { vest_a: 'concrete', vest_b: 'concrete', home: 'wood', white: 'snow' },
      fog: 0.03,
      hemi: [0.05, 0.34],
    });
    const M = models,
      R = this.scene;
    this.rooms.set('white', { id: 'white', look: '', ...WHITE });
    this.sun.position.set(-34, 40, -112);
    this.sun.target.position.set(0, 0, -85);
    R.add(this.sun, this.sun.target);
    {
      const S = this.sun,
        c = S.shadow.camera;
      S.castShadow = TIER.moon > 0;
      S.userData['own'] = true;
      S.shadow.mapSize.setScalar(TIER.moon || 1);
      c.left = c.bottom = -34;
      c.right = c.top = 34;
      c.near = 10;
      c.far = 150;
      S.shadow.bias = -0.001;
      S.shadow.normalBias = 0.05;
      S.shadow.autoUpdate = false;
    }
    for (const [x, z, hx, hz] of [
      [0, -118, 34, 0.5],
      [0, -57.6, 34, 0.5],
      [-34, -88, 0.5, 30],
      [34, -88, 0.5, 30],
    ] as const)
      this.solids.add(x, z, hx, hz, 0, 0, 3, 'edge');
    this.snow();
    /* Cabinets, as far as anyone can see. */ const spots: { x: number; y: number; z: number; rot: number; scale: number }[] = [];
    for (let i = 0; i < 84; i++) {
      const a = i * 2.399,
        r = 24 + Math.sqrt(i) * 6.4,
        x = Math.sin(a) * r,
        z = -88 + Math.cos(a) * r * 0.9;
      if (z > -62) continue;
      if (Math.abs(x) < 34 && z > -97) continue;
      spots.push({ x, y: -0.05 - (i % 5) * 0.12, z, rot: a * 3.1, scale: 0.85 + (i % 7) * 0.09 });
    }
    M.scatter('cabinet_tower', R, spots.splice(0), { chunk: 60, solids: this.solids, shadow: false });
    for (const [x, z, r] of [
      [-6.5, -98, 0.3],
      [6.8, -98.6, -0.2],
      [-11, -96.5, 0.7],
      [11.2, -97.4, -0.6],
      [-2.6, -100, 0.1],
      [2.9, -100.4, 3],
      [-16.8, -96, 0.9],
      [17.6, -98.6, -0.8],
      [0.3, -104, 0],
    ] as const)
      spots.push({ x, y: 0, z, rot: r, scale: 1 });
    M.scatter('cabinet_tower', R, spots, { chunk: 60, solids: this.solids });
    // ---- the five wrong things
    const pair = (n: ModelName, x: number, y: number, z: number, rot: number): [Placed, Placed] => [
        M.place(n, R, [x, y, z], { rot, layer: LAYER.eye, solids: this.solids }),
        M.place(n, R, [x, y, z], { rot, layer: LAYER.finder }),
      ],
      add = (eye: Placed, camera: Placed | null, mid: THREE.Vector3): void => {
        const cut = dissolvable(eye.root);
        this.cuts.push(cut);
        this.wrong.push({ eye, cut, camera, mid });
      };
    const [c1, c2] = pair('clock_tall', 1.27, 0, -5.4, -HP);
    this.clockWrong = c1;
    this.clock = c2;
    add(c1, c2, new THREE.Vector3(1.05, 1.65, -5.4));
    c2.node('hand_h').rotation.z = (-PI * 2 * (3 + 20 / 60)) / 12;
    c2.node('hand_m').rotation.z = (-PI * 2 * 20) / 60;
    c1.node('hand_h').rotation.z = (-PI * 2 * (10 + 52 / 60)) / 12;
    c1.node('hand_m').rotation.z = (-PI * 2 * 52) / 60;
    const [r1, r2] = pair('chair_wood', -1.15, 0, -3.5, HP);
    add(r1, r2, new THREE.Vector3(-1.15, 0.6, -3.5));
    r1.root.traverse((o) => {
      if (o instanceof THREE.Mesh && !o.name.startsWith('col_'))
        (o.material as THREE.MeshStandardMaterial).color?.setRGB(2.1, 0.13, 0.1);
    });
    const [p1, p2] = pair('photo_family', 1.498, 1.55, -12.4, -HP);
    add(p1, p2, new THREE.Vector3(1.46, 1.55, -12.4));
    p1.node('girl').visible = false;
    p2.node('girl_turned').visible = false;
    this.father = M.place('thomas', R, [-6.15, 0, -9.6], { rot: HP, layer: LAYER.eye });
    add(this.father, null, new THREE.Vector3(-6, 1.05, -9.6));
    this.kitchen = this.lamp('home', new THREE.Vector3(-5, 2.1, -9.6), WARM, 7, 9, { on: false });
    this.double = M.place('echo', R, [0, 0, -6], { rot: PI, layer: LAYER.eye });
    add(this.double, null, new THREE.Vector3(0, 1.4, -6));
    // ---- the white plain
    this.gate = M.place('door_alone', R, [0, 0, -60.2], { rot: PI, solids: this.solids });
    this.gateLight = this.glow(this.gate.node('light'));
    this.solids.add(0, -60.2, 0.52, 0.04, 0, 0, 2.1, 'gate');
    this.candle = this.warm('door', 'white', 'candle', 1.15, 0, -61.1, 0.4, 2.1, { on: true, power: 3, range: 6, flicker: 0.12 });
    const cell = this.put('cell', -9.5, -77, 0.6);
    const at = cell.at('at_figure');
    this.put('table_two', 9.4, -77.4, -0.4);
    this.put('chair_wood', 9.4 - 0.36, -77.4 - 0.86, -0.4);
    this.put('chair_wood', 9.4 + 0.36, -77.4 + 0.86, PI - 0.4);
    this.put('conduit_chair', -8.2, -87, 0.7);
    this.put('ward_bed', 9.2, -87.2, -0.9);
    const scene = (
      id: Scene['id'],
      x: number,
      z: number,
      n: ModelName,
      pos: THREE.Vector3,
      rot: number,
      h: number,
      other?: ModelName,
    ): void => {
      const truth = M.place(n, R, [pos.x, pos.y, pos.z], { rot }),
        lie = other ? M.place(other, R, [pos.x, pos.y, pos.z], { rot }) : null,
        cut = dissolvable((lie ?? truth).root);
      this.cuts.push(cut);
      this.scenes.push({ id, x, z, truth, lie, cut, mid: new THREE.Vector3(pos.x, h, pos.z) });
    };
    scene('cell', -9.5, -77, 'echo', at, 0.6, 1.45);
    scene('father', 9.4, -77.4, 'thomas', new THREE.Vector3(9.04, 0, -78.26), -0.4, 1.1);
    scene('conduit', -8.2, -87, 'carl', new THREE.Vector3(-8.2, 0, -87), 0.7, 1.2);
    scene('tess', 9.2, -87.2, 'tess', new THREE.Vector3(7.9, 0, -86.1), -0.7, 1.4, 'still_a');
    this.archivist = M.place('archivist', R, [KEEPER.x, 0, KEEPER.z]);
    this.archCut = dissolvable(this.archivist.root);
    this.cuts.push(this.archCut);
    this.free = this.put('chair_wood', 0, -93.5, 0);
    this.put('chair_wood', 2.75, -90.3, -0.35);
    this.vorne = M.place('vorne', R, [2.75, 0, -90.3], { rot: -0.35 });
    this.matches = M.place('matches', R, [0.45, 0.8, -91.65], { rot: 0.5 });
    this.helen = M.place('helen', R, [-2.6, 0, -88.8], { rot: 0.35 });
    for (let i = 0; i < 9; i++) {
      const a = (i - 4) * 0.27,
        n: ModelName = (['tess', 'still_a', 'wraith'] as const)[i % 3]!;
      if (n === 'tess') continue;
      const w = M.place(n, R, [Math.sin(a) * 12, 0, -82 - Math.cos(a) * 6 + (i % 2)], { rot: -a * 0.5 });
      w.root.visible = false;
      this.crowd.push(w);
    }
  }
  /** Snow to the end of the world, a little uneven. */
  private snow(): void {
    const g = new THREE.PlaneGeometry(420, 420, 140, 140);
    g.rotateX(-HP);
    const p = g.attributes['position'] as THREE.BufferAttribute,
      uv = g.attributes['uv'] as THREE.BufferAttribute,
      col = new Float32Array(p.count * 3);
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        z = p.getZ(i) - 182,
        far = Math.max(0, Math.hypot(x, z) - 38);
      p.setY(i, -0.02 + Math.min(1, far / 40) * (Math.sin(x * 0.07) * 0.9 + Math.cos(z * 0.09 + x * 0.03) * 0.8));
      uv.setXY(i, 1, 1);
      col.set([0.8, 0.83, 0.87], i * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.computeVertexNormals();
    const m = new THREE.Mesh(g, MATERIAL['k_matte']);
    m.position.set(0, 0, -270);
    m.receiveShadow = true;
    this.white = m;
    this.scene.add(m);
  }
  private white!: THREE.Mesh;
  surface(x: number, y: number, z: number): Surface {
    return z < -40 ? 'snow' : super.surface(x, y, z);
  }
  /** A wrong thing is on: the eye sees the lie, the camera sees how it was. `now` 0 untouched, 1 taken away. */
  setWrong(i: number, on: boolean): void {
    const w = this.wrong[i]!;
    if (w.eye) {
      w.eye.root.visible = on;
      w.cut!.value = on ? 0 : 1;
    }
    if (w.camera) setLayer(w.camera.root, on ? LAYER.finder : LAYER.both);
    if (i === 3) this.kitchen.target = on ? 1 : 0;
  }
  /** How a scene stands in the snow. `there`: he, or she, really was there. */
  setScene(s: Scene, there: boolean, lie: boolean, on: boolean): void {
    s.cut.value = on && (s.lie ? lie : there || lie) ? 0 : 1;
    if (s.lie) {
      s.lie.root.visible = on && lie;
      setLayer(s.lie.root, LAYER.eye);
      s.truth.root.visible = on;
      setLayer(s.truth.root, lie ? LAYER.finder : LAYER.both);
    } else {
      s.truth.root.visible = on && (there || lie);
      setLayer(s.truth.root, !lie ? LAYER.both : there ? LAYER.finder : LAYER.eye);
    }
  }
  /** Changes the air between the dark house and the white. */
  setOutside(on: boolean): void {
    this.outside = on ? 1 : 0;
    const f = this.scene.fog as THREE.FogExp2;
    f.color.copy(on ? PALE : NIGHT);
    f.density = on ? 0.021 : this.spec.fog;
    (this.scene.background as THREE.Color).copy(on ? PALE : new THREE.Color(0));
    this.sun.intensity = on ? 1.3 : 0;
    this.sun.shadow.autoUpdate = on;
    this.white.visible = on;
  }
  update(dt: number, time: number, eye: THREE.Vector3, screenH: number, fov: number): void {
    super.update(dt, time, eye, screenH, fov);
    if (!this.outside) return;
    const b = this.burning,
      f = this.scene.fog as THREE.FogExp2;
    this.hemi.intensity = 1.05 - 0.7 * b;
    this.hemi.color.setRGB(0.85, 0.9, 1);
    this.hemi.groundColor.setRGB(0.6, 0.62, 0.66);
    this.sun.intensity = 1.3 * (1 - 0.8 * b);
    f.color.copy(PALE).lerp(new THREE.Color(0.32, 0.12, 0.05), b);
    (this.scene.background as THREE.Color).copy(f.color);
  }
  leave(): void {
    this.hemi.color.set(0x6f7f92);
    this.hemi.groundColor.set(0x2a2622);
  }
}
