import * as THREE from 'three';
import { TIER } from '../render/tier';
import { damp, smooth } from '../rng';
import { Bundle } from './bundle';
import { Effects } from './effects';
import { lazy, dissolvable, LAYER, Models, Placed, reflecting, type Cut, type ModelName } from './models';
import { Seen, type Pile } from './seen';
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
interface DoorPlan {
  id: string;
  x: number;
  z: number;
  axis: string;
  w: number;
  h: number;
  kind: string;
}
interface WindowPlan {
  id: string;
  x: number;
  z: number;
  axis: string;
  w: number;
  y0: number;
  y1: number;
}
export interface Plan {
  wall: number;
  rooms: RoomPlan[];
  doors: DoorPlan[];
  windows: WindowPlan[];
}
/** A lamp inside: it lights its own room only. */
export interface Lamp extends Emitter {
  room: string;
  box: THREE.Vector4;
  glow: THREE.MeshBasicMaterial | null;
  bright: number;
  /** 0 steady, 1 a tube that is dying */ sick: number;
}
/** A door on a hinge. */
export interface Door {
  id: string;
  kind: string;
  placed: Placed;
  leaf: THREE.Object3D;
  shut: Solid;
  ajar: Solid;
  open: number;
  to: number;
  turn: number;
  slow: number;
  mid: THREE.Vector3;
}
/** model, x, z, turn, height */
export type Row = readonly [ModelName, number, number, number, number?];
/** model, x, height, z, turn */
export type WallRow = readonly [ModelName, number, number, number, number];
/** room, x, z, turn, how sick */
export type TubeRow = readonly [string, number, number, number, number];
export const WARM = new THREE.Color(1, 0.56, 0.24),
  HP = Math.PI / 2;
export interface Spec {
  shell: ModelName;
  plan: Plan;
  furniture: readonly Row[];
  walls: readonly WallRow[];
  tubes: readonly TubeRow[];
  tube: { color: THREE.Color; power: number; range: number; bright: number };
  /** which model hangs in which kind of door frame */ leaf: Readonly<Record<string, ModelName>>;
  /** doors that open to the other side */ flip?: readonly string[];
  /** lamps of these rooms also reach this far: x0, z0, x1, z1 */ grow?: Readonly<
    Record<string, readonly [number, number, number, number]>
  >;
  floors: Readonly<Record<string, Surface>>;
  fog: number;
  hemi: readonly [number, number];
  /** how far a lamp hangs below the ceiling */ drop?: Readonly<Record<string, number>>;
}
export interface Haven2 {
  placed: Placed;
  lamp: Lamp;
  haven: Haven;
}
/** Any roofed floor of the station, built from its ground plan. Areas 3, 4 and 5 are made of it. */
export class Floor implements Stage {
  readonly scene = new THREE.Scene();
  readonly solids = new Solids();
  readonly effects = new Effects();
  readonly havens: Haven[] = [];
  readonly lamps: Lamp[] = [];
  readonly tubes: Lamp[] = [];
  readonly rooms = new Map<string, RoomPlan>();
  readonly doors = new Map<string, Door>();
  readonly cuts: Cut[] = [];
  readonly land: Stage['land'] = { height: () => 0, slope: () => [0, 0] };
  readonly prints: Stage['prints'] = { add: () => {} };
  readonly drifts: Stage['drifts'] = { loose: () => 0, tread: () => {} };
  readonly weather = { storm: 0, gust: 0, dir: { x: 1, y: 0 } };
  /** 0 dark, 1 all tubes that work are on */ readonly mains = { level: 1 };
  readonly hemi = new THREE.HemisphereLight(0x6f7f92, 0x2a2622, 0.2);
  private pool: THREE.PointLight[] = [];
  readonly strong = new THREE.SpotLight(0xffffff, 0, 12, 1.2, 0.8, 1.6);
  private keyOf: Lamp | null = null;
  private keyK = 0;
  protected env: THREE.Texture | null = null;
  private seen = new Map<Lamp, boolean>();
  private seenT = 0;
  /** less flashing for people who asked for it */ calm = false;
  /** the building itself */ shell!: Placed;
  constructor(
    readonly models: Models,
    readonly spec: Spec,
  ) {
    this.scene.fog = new THREE.FogExp2(0x05070a, spec.fog);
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
    this.view = new Seen(spec.plan);
    for (const r of spec.plan.rooms) this.rooms.set(r.id, r);
    this.build();
    this.hang();
    for (const [n, x, z, rot, y] of spec.furniture) this.fixed.push(this.put(n, x, z, rot, y));
    for (const [n, x, y, z, rot] of spec.walls) this.fixed.push(models.place(n, this.scene, [x, y, z], { rot }));
    for (const [room, x, z, rot, sick] of spec.tubes) {
      const p = models.place('tube_lamp', this.scene, [x, this.rooms.get(room)!.h - (spec.drop?.[room] ?? 0), z], {
          rot,
          shadow: false,
        }),
        t = spec.tube;
      this.tubes.push(
        this.lamp(room, p.at('at_light'), t.color, t.power, t.range, {
          on: true,
          glow: this.own(p.root),
          bright: t.bright,
          sick,
        }),
      );
    }
  }
  // ---------------------------------------------------------------- what a Stage must offer
  roofed(_x?: number, _z?: number): boolean {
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
    return this.spec.floors[this.room(x, z)] ?? 'tile';
  }
  havenAt(x: number, z: number, margin = 0): Haven | null {
    for (const h of this.havens)
      if (h.on && (h.x - x) ** 2 + (h.z - z) ** 2 < (h.r + margin) ** 2 && this.solids.clear(h.x, 1.5, h.z, x, 1.5, z, 'mold'))
        return h;
    return null;
  }
  room(x: number, z: number): string {
    let near = this.spec.plan.rooms[0]!.id,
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
  /** Furniture. What stands on something (a height is given) is not solid for the feet. */
  put(n: ModelName, x: number, z: number, rot = 0, y?: number): Placed {
    return this.models.place(n, this.scene, [x, y ?? 0, z], { rot, ...(y ? {} : { solids: this.solids }) });
  }
  /** Walls as boxes, from the same plan the building was made from. Doors leave a hole up to their height, windows one that can be seen through. */
  private build(): void {
    const S = this.solids,
      plan = this.spec.plan,
      T = plan.wall / 2;
    this.shell = this.models.place(this.spec.shell, this.scene, [0, 0, 0], { solids: S, tag: 'shell' });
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
  }
  /** Hangs a leaf in every frame that has one. */
  private hang(): void {
    const S = this.solids;
    for (const d of this.spec.plan.doors) {
      const model = this.spec.leaf[d.kind];
      if (!model) continue;
      const z = d.axis === 'z',
        p = this.models.place(model, this.scene, [d.x, 0, d.z], { rot: z ? HP : 0 }),
        leaf = p.node('leaf'),
        h = leaf.getWorldPosition(new THREE.Vector3()),
        turn = this.spec.flip?.includes(d.id) ? -1.62 : 1.62,
        w = d.w / 2 - 0.02,
        side = turn > 0 ? -1 : 1;
      const shut = z
          ? S.add(d.x, d.z, 0.035, w, 0, 0, 2.1, `door_${d.id}`)
          : S.add(d.x, d.z, w, 0.035, 0, 0, 2.1, `door_${d.id}`),
        ajar = z
          ? S.add(h.x + side * w, h.z, w, 0.03, 0, 0, 2.05, 'thin')
          : S.add(h.x, h.z + side * w, 0.03, w, 0, 0, 2.05, 'thin');
      ajar.on = false;
      this.doors.set(d.id, {
        id: d.id,
        kind: d.kind,
        placed: p,
        leaf,
        shut,
        ajar,
        open: 0,
        to: 0,
        turn,
        slow: d.kind === 'leaf' ? 3 : 1.5,
        mid: new THREE.Vector3(d.x, 1.05, d.z),
      });
    }
  }
  door(id: string): Door {
    const d = this.doors.get(id);
    if (!d) throw new Error(`no door ${id}`);
    return d;
  }
  /** A false wall: only the eye sees it, and a photo takes it away. */
  lie(n: ModelName, x: number, z: number, rot: number, tag: string): { placed: Placed; cut: Cut } {
    const placed = this.models.place(n, this.scene, [x, 0, z], { rot, layer: LAYER.eye, solids: this.solids, tag }),
      cut = dissolvable(placed.root);
    this.cuts.push(cut);
    return { placed, cut };
  }
  // ---------------------------------------------------------------- lamps
  own(root: THREE.Object3D): THREE.MeshBasicMaterial | null {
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
  box(room: string): THREE.Vector4 {
    const g = this.spec.grow?.[room];
    if (g) return new THREE.Vector4(...g);
    const r = this.rooms.get(room)!;
    return new THREE.Vector4(r.x0 - 0.1, r.z0 - 0.1, r.x1 + 0.1, r.z1 + 0.1);
  }
  lamp(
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
  /** A desk lamp, a candle, a lantern on the floor: a warm light with a safe place around it. */
  warm(
    name: string,
    room: string,
    model: ModelName,
    x: number,
    y: number,
    z: number,
    rot: number,
    r: number,
    o: { on: boolean; power?: number; range?: number; flicker?: number; bright?: number },
  ): Haven2 {
    const placed = this.models.place(model, this.scene, [x, y, z], { rot, shadow: false }),
      at = placed.has('at_light') ? placed.at('at_light') : new THREE.Vector3(x, y + 0.2, z),
      lamp = this.lamp(room, at, WARM, o.power ?? 4, o.range ?? 7, {
        on: o.on,
        flicker: o.flicker ?? 0.03,
        glow: this.own(placed.root),
        bright: o.bright ?? 1.1,
      }),
      haven: Haven = { name, x, z, r, on: o.on };
    this.havens.push(haven);
    return { placed, lamp, haven };
  }
  // ---------------------------------------------------------------- what shiny things reflect
  protected sky(): string {
    return `vec3 c=mix(vec3(.030,.034,.032),vec3(.050,.058,.054),smoothstep(-.2,.7,n.y)); float a=atan(n.x,n.z); c*=.75+.25*sin(a*4.); vec2 p=n.xz/max(n.y,.05); float t=step(.35,n.y)*(1.-smoothstep(.05,.07,abs(p.x)))*(1.-smoothstep(.16,.2,abs(fract(p.y*.8)-.5))); c+=vec3(.40,.52,.44)*t;`;
  }
  reflect(renderer: THREE.WebGLRenderer): void {
    const s = new THREE.Scene(),
      m = new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: 'varying vec3 d; void main(){d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `varying vec3 d; void main(){ vec3 n=normalize(d); ${this.sky()} gl_FragColor=vec4(c,1.);}`,
      });
    s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m));
    const p = new THREE.PMREMGenerator(renderer);
    this.env = p.fromScene(s, 0.02, 0.1, 50).texture;
    p.dispose();
  }
  // ---------------------------------------------------------------- only what can be seen is drawn
  private readonly fixed: Placed[] = [];
  private bundle: Bundle | null = null;
  readonly view: Seen;
  private piles: Pile[] = [];
  private sorted = false;
  private parts: { rooms: string[]; o: THREE.Object3D }[] = [];
  /** These walk or are carried about; they are hidden one by one. */ private static readonly LIVE = new Set<string>([
    'tess',
    'carl',
    'lantern',
    'cell_key',
    'wraith',
    'still_a',
    'still_b',
    'still_c',
    'archivist',
    'echo',
    'thomas',
    'helen',
    'vorne',
    'hands',
    'camera35',
    'flashlight',
  ]);
  private roomsAt(x: number, z: number): string[] {
    const l = [...this.rooms.values()]
      .filter((r) => x > r.x0 - 0.35 && x < r.x1 + 0.35 && z > r.z0 - 0.35 && z < r.z1 + 0.35)
      .map((r) => r.id);
    return l.length ? l : [this.room(x, z)];
  }
  /** Can anything that stands here be seen by her? */ inView(x: number, z: number): boolean {
    return this.view.rooms.has(this.room(x, z));
  }
  private sort(): void {
    if (this.sorted) return;
    this.sorted = true;
    this.bundle = new Bundle(
      this.scene,
      [
        ...this.fixed.map((p) => {
          const r = this.roomsAt(p.root.position.x, p.root.position.z);
          return { p, rooms: () => r };
        }),
        {
          p: this.shell,
          rooms: (part: string) =>
            part.startsWith('room_') && this.rooms.has(part.slice(5))
              ? [part.slice(5)]
              : part === 'room_pit'
                ? ['hall']
                : [...this.rooms.keys()],
        },
      ],
      new Set(['rotor', 'glow_pit', 'screen', 'pane']),
    );
    const by = new Map<string, Pile>();
    for (const o of [...this.scene.children]) {
      if (!o.name || Floor.LIVE.has(o.name) || o instanceof THREE.Light || o.userData['live']) continue;
      if (o === this.shell.root) {
        for (const [n, m] of this.shell.nodes)
          if (n.startsWith('room_')) {
            const id = n.slice(5);
            if (this.rooms.has(id)) this.parts.push({ rooms: [id], o: m });
          }
        continue;
      }
      if (!this.models.has(o.name)) continue;
      const rooms = this.roomsAt(o.position.x, o.position.z),
        k = rooms.join();
      let p = by.get(k);
      if (!p) {
        p = { rooms, group: new THREE.Group() };
        lazy(p.group);
        by.set(k, p);
        this.piles.push(p);
        this.scene.add(p.group);
      }
      p.group.add(o);
    }
  }
  private cull(here: string, eye: THREE.Vector3): void {
    this.view.look(here, eye.x, eye.z, this.doors);
    const V = this.view.rooms,
      on = (l: string[]): boolean => l.some((r) => V.has(r));
    this.bundle?.show(V);
    for (const p of this.piles) p.group.visible = on(p.rooms);
    for (const p of this.parts) p.o.visible = on(p.rooms);
  }
  enter(): void {
    this.sort();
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
      [lo, hi] = this.spec.hemi;
    this.cull(here, eye);
    this.hemi.intensity = lo + (hi - lo) * this.mains.level;
    for (const d of this.doors.values()) {
      d.open = damp(d.open, d.to, d.slow, dt);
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
            (l.pos.distanceToSquared(eye) < 300 && this.solids.clear(l.pos.x, l.pos.y, l.pos.z, eye.x, eye.y, eye.z, 'mold')),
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
      bs = 0.03;
    for (const [d, l] of near) {
      if (d > 16) break;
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
      if (k.pos.y > 1.9) K.target.position.set(k.pos.x + 0.02, 0, k.pos.z);
      else K.target.position.set(eye.x, Math.min(eye.y - 0.7, k.pos.y), eye.z);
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
  private flick(l: Lamp, t: number): number {
    let f = 1 - l.flicker * (0.5 + 0.25 * Math.sin(t * 11.3 + l.pos.x) + 0.25 * Math.sin(t * 23.7 + l.pos.z * 3));
    if (l.sick > 0) {
      const n = Math.sin(t * 2.1 + l.pos.x * 3) + Math.sin(t * 3.7 + l.pos.z) + Math.sin(t * 0.9 + l.pos.x);
      if (n > 1.9 - l.sick * 1.3) f *= this.calm ? 0.6 : 0.25 + 0.6 * Math.abs(Math.sin(t * 17));
    }
    return f;
  }
}
