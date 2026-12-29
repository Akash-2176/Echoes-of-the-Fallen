import * as THREE from 'three';
import { CAMERA, CAR, FIGURES, LAMPS, PLACE, PLAYER } from '../config';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Room, Sound } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Line, Screen } from '../ui/screen';
import { roadX } from '../world/land';
import { Ambience } from './ambience';
import type { Level } from '../world/level';
import { BURN, dissolvable, LAYER, MATERIAL, setLayer, type Cut, type Placed } from '../world/models';
import { Paths } from '../world/paths';
import { Actor } from './actor';
import { Car } from './car';
import { Play, type Subject, type Target, type Thing } from './play';
import { SCRIPT, TESS } from './script';
import { clearState, enterLabs, fresh, goalOf, saveState, saveStory, type Place, type State } from './state';
import { Walker } from './walker';

interface TessBody {
  placed: Placed;
  actor: Actor;
  cut: Cut;
  pos: THREE.Vector3;
  yaw: number;
}

const WAVE_UP = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), -2.4);
/** Area 1, The Gate: the drive up, the guard hut, the gap, the generator, and the two at the lift. */
export class Gate extends Play {
  readonly car: Car;
  readonly walker: Walker;
  readonly paths: Paths;
  protected readonly filmAt = 'on the shelf in the guard hut';
  /** She rides down: the next area takes over. */ onDown: (s: State) => void = () => {};
  private lookYaw = 0;
  private lookPitch = 0;
  private engine: LoopHandle | null = null;
  private engineHigh: LoopHandle | null = null;
  private tyres: LoopHandle | null = null;
  private genLoop: LoopHandle | null = null;
  private tess: [TessBody, TessBody];
  private double: Placed;
  private doubleActor: Actor;
  private doors = 0;
  private doorsTo = 0;
  private doorHome: [THREE.Vector3, THREE.Vector3];
  private frontDoor = 0;
  private frontOpen = false;
  private gustSaid = 0;
  private gateOpen = 0;
  private lever = 0;
  private leverRest: number;
  private figureYaw: number[];
  private idleT = 0;
  private liftT = 0;
  readonly ambience: Ambience;
  private run = 0;
  private quake = 0;
  private sparkT = 0;
  private ringT = -1;
  private ringing = false;
  private fell = 0;
  private breathT = 3;
  private wave = 0;
  private genHome = new THREE.Vector3();
  private needles: { o: THREE.Object3D; rest: number }[] = [];
  private lampSeq = -1;
  private lampT = 0;
  private bumped = false;
  private menuT = 0;
  private wasWaiting = false;
  constructor(
    private level: Level,
    view: THREE.PerspectiveCamera,
    pic: Picture,
    sound: Sound,
    input: Input,
    ui: Screen,
  ) {
    super(level, view, pic, sound, input, ui);
    const L = level;
    this.car = new Car(L.car, L.land, L.prints);
    this.paths = new Paths(L.land, L.solids);
    this.walker = new Walker(this.skin(L.models.place('walker', L.scene, [0, -50, 0])), L, this.paths, sound);
    this.walker.onCatch = () => this.caught();
    this.walker.onChase = () => {
      if (this.teach('chase')) ui.hint('Shift', 'Run to the warm light');
    };
    const spots = [L.lift.at('at_tess_a'), L.lift.at('at_tess_b')];
    const body = (i: 0 | 1): TessBody => {
      const pos = spots[i]!.clone();
      pos.y = L.floor(pos.x, pos.z);
      const placed = L.models.place('tess', L.scene, [pos.x, pos.y, pos.z], { rot: i ? -0.18 : 0.18 }),
        actor = new Actor(placed.root, placed.clips);
      actor.play('idle');
      return { placed, actor, cut: dissolvable(placed.root), pos, yaw: placed.root.rotation.y };
    };
    this.tess = [body(0), body(1)];
    this.tess[1].actor.update(0.9);
    this.double = this.skin(L.models.place('walker', L.scene, [0, 0, 0], { layer: LAYER.finder }));
    this.doubleActor = new Actor(this.double.root, this.double.clips);
    this.doubleActor.play('idle');
    this.doorHome = [L.lift.node('door_l').position.clone(), L.lift.node('door_r').position.clone()];
    this.leverRest = L.generator.node('lever').rotation.x;
    this.figureYaw = L.figures.map((f) => f.root.rotation.y);
    this.genHome.copy(L.generator.root.position);
    for (let i = 0; i < 5; i++) {
      const o = L.generator.node(`needle_${i}`);
      this.needles.push({ o, rest: o.rotation.z });
    }
    this.ambience = new Ambience(sound, L, L.trees, L.bushes);
    L.weather.onStorm = (on) => {
      if (on && this.mode === 'walk')
        this.after(5, () =>
          this.once('storm', () => {
            if (!this.ui.busy) this.say('storm');
          }),
        );
    };
    this.things = this.makeThings();
    this.subjects = this.makeSubjects();
  }
  // ---------------------------------------------------------------- helpers
  private skin(p: Placed): Placed {
    p.root.traverse((o) => {
      if (o instanceof THREE.Mesh && o.visible) o.material = MATERIAL['k_wetskin']!;
    });
    return p;
  }
  private say(k: keyof typeof SCRIPT, after?: () => void): void {
    this.lines(SCRIPT[k], after);
  }
  private get realTess(): TessBody {
    return this.tess[this.state.real];
  }
  private get falseTess(): TessBody {
    return this.tess[this.state.real ? 0 : 1];
  }
  place(p: Place): THREE.Vector3 {
    const L = this.level;
    switch (p) {
      case 'road':
        return new THREE.Vector3(roadX(20), 1, 20);
      case 'camera':
        return L.cameraProp.root.position.clone();
      case 'wall':
        return L.wall.root.position.clone().add(new THREE.Vector3(0, 1.2, 0));
      case 'bridge':
        return new THREE.Vector3(PLACE.bridge[0], 0.8, PLACE.bridge[1]);
      case 'shed':
      case 'fusebox':
        return L.fusebox.root.position.clone();
      case 'clearing':
        return new THREE.Vector3(18.6, 1.4, -48);
      case 'fuse':
        return L.fuse.root.position.clone();
      case 'lever':
        return L.generator.at('lever');
      case 'lift':
      case 'tess':
        return new THREE.Vector3(PLACE.lift[0], 1.8, PLACE.lift[1] + 4);
      case 'inside':
        return L.lift.at('at_inside').add(new THREE.Vector3(0, 1.2, 0));
    }
  }
  aimOf(): { text: string; at: THREE.Vector3 } {
    const g = goalOf(this.state);
    return { text: g.text, at: this.place(g.place) };
  }
  // ---------------------------------------------------------------- things to use
  private makeThings(): Thing[] {
    const L = this.level,
      S = (): State => this.state,
      V3 = (x: number, y: number, z: number): THREE.Vector3 => new THREE.Vector3(x, y, z);
    const thing = this.thing.bind(this);
    const T = (o: THREE.Object3D, pad = 0.03): Target[] => [this.target(o, pad)],
      tess = (i: 0 | 1): Thing =>
        thing(
          `tess${i}`,
          2.6,
          [{ solid: true, obj: this.tess[i].placed.root, box: new THREE.Box3(V3(-0.3, 0, -0.28), V3(0.3, 1.75, 0.28)) }],
          () => (S().met && !S().chosen && this.tess[i].placed.root.visible ? 'Take her with you' : null),
          () => this.choose(i),
        );
    const full = (): boolean => S().rolls >= CAMERA.rolls,
      door = L.hut.node('door_front'),
      phone = L.shed.node('at_phone');
    return [
      thing(
        'door',
        2.3,
        T(door),
        () => (this.frontOpen ? null : 'Open the door'),
        () => {
          this.frontOpen = true;
          this.sound.play('door_open', { pos: L.doorMid.toArray() });
        },
        { skip: 'door' },
      ),
      thing(
        'gate',
        2.6,
        [this.target(L.gate.node('leaf_l'), 0.02), this.target(L.gate.node('leaf_r'), 0.02)],
        () => (S().power ? null : 'Push the gate'),
        () => {
          this.sound.play('gate_open', { pos: [0, 1, 0], gain: 0.25, rate: 1.5 });
          this.sound.play('fence', { pos: [0, 1, 0] });
          this.once('gate', () => this.say('gate'));
        },
      ),
      thing(
        'note',
        2.1,
        T(L.note.root, 0.025),
        () => (S().note ? 'Read it again' : 'Read the note'),
        () => {
          this.sound.play('paper');
          S().note = true;
          this.ui.hush();
          this.say('note');
        },
      ),
      thing(
        'camera',
        2.1,
        T(L.cameraProp.root, 0.025),
        () => (S().camera ? null : 'Take the camera'),
        () => this.takeCamera(),
      ),
      thing(
        'film',
        2.1,
        T(L.filmHut.root, 0.03),
        () =>
          !S().camera
            ? null
            : full()
              ? 'Film. You carry two spare rolls, that is enough'
              : `Take a spare roll of film (you carry ${S().rolls})`,
        () => {
          S().rolls++;
          this.sound.play('pickup');
          this.held.show('r', 1);
          this.save();
          this.teachRoll();
        },
        { info: full },
      ),
      thing(
        'filmShed',
        2.1,
        T(L.filmShed.root, 0.03),
        () =>
          S().filmShed || !S().camera
            ? null
            : full()
              ? 'Film. You carry two spare rolls, that is enough'
              : `Take a spare roll of film (you carry ${S().rolls})`,
        () => {
          S().filmShed = true;
          S().rolls++;
          this.sound.play('pickup');
          L.filmShed.root.visible = false;
          this.teachRoll();
        },
        { info: full },
      ),
      thing(
        'box',
        2.4,
        T(L.fusebox.root, 0.015),
        () => (!S().box ? 'Open the fuse box' : S().fuse && !S().placed ? 'Put the fuse in' : null),
        () => {
          const p = L.fusebox.root.position.toArray();
          if (!S().box) {
            S().box = true;
            this.sound.play('lever', { pos: p });
            this.say('box');
          } else {
            S().placed = true;
            L.fuseIn.root.visible = true;
            this.sound.play('fuse_in', { pos: p });
            this.sound.play('sparks', { pos: p, gain: 0.35 });
            L.effects.burst('spark', 6, L.fusebox.at('at_fuse'), 0.9);
          }
        },
      ),
      thing(
        'fuse',
        2.4,
        T(L.fuse.root, 0.06),
        () => (S().man && !S().fuse ? 'Take the fuse' : null),
        () => {
          S().fuse = true;
          L.fuse.root.visible = false;
          this.sound.play('pickup');
          this.say('fuse');
        },
        { skip: 'snow_figure', miss: 0.05 },
      ),
      thing(
        'lever',
        2.2,
        T(L.generator.node('lever'), 0.045),
        () => (S().placed && !S().power ? 'Hold to start the generator' : null),
        () => this.startPower(),
        { hold: 2.6, skip: 'generator' },
      ),
      thing(
        'phone',
        2.2,
        [{ solid: true, obj: phone, box: new THREE.Box3(V3(-0.02, -0.19, -0.14), V3(0.14, 0.23, 0.14)) }],
        () => (this.ringing ? 'Answer the intercom' : null),
        () => this.answer(),
      ),
      tess(0),
      tess(1),
    ];
  }
  private takeCamera(): void {
    const S = this.state;
    S.camera = true;
    S.film = CAMERA.shots;
    this.level.cameraProp.root.visible = false;
    this.held.hasCamera = true;
    this.held.show('r', 2.2);
    this.sound.play('pickup');
    this.say('camera', () => {
      if (!this.state.wall) this.say('wall');
    });
    this.after(1.2, () =>
      this.ui.hint(
        this.input.usingPad ? 'LT' : 'Right mouse',
        this.ui.settings.toggle ? 'Raise the camera' : 'Hold to raise the camera',
        14,
      ),
    );
    this.save();
  }
  /** Cough, sparks, darkness, a black cloud, and then it runs. */
  private startPower(): void {
    const S = this.state,
      L = this.level,
      p = L.generator.root.position,
      g: [number, number, number] = [p.x, 1, p.z],
      fb = L.fusebox.at('at_fuse'),
      spark = (at: THREE.Vector3, n: number, v: number): void => {
        L.effects.burst('spark', n, at, v, 0.6);
        this.sound.play('sparks', { pos: at.toArray() });
      };
    S.power = true;
    this.sound.play('generator_start', { pos: g });
    this.quake = 1;
    L.soot = 1;
    L.running = 0.1;
    spark(fb, 34, 2.6);
    this.after(0.35, () => spark(new THREE.Vector3(p.x + 0.5, p.y + 0.9, p.z + 0.2), 22, 2));
    this.after(0.8, () => {
      this.quake = 0.8;
      this.ambience.shed(p.x, p.z + 3, 14);
    });
    this.after(1.5, () => spark(fb, 14, 1.8));
    [0.15, 0.32, 0.55, 0.75, 1.15, 1.32, 1.8].forEach((t, i) =>
      this.after(t, () => {
        L.shedLamp.target = i % 2 ? 0 : 0.5 + i * 0.07;
        if (i % 2 === 0) this.sound.play('lamp_on', { pos: L.shedLamp.pos.toArray(), gain: 0.25, rate: 1.3 });
      }),
    );
    this.after(2.4, () => {
      this.genLoop?.stop();
      this.genLoop = this.sound.loop('generator', { pos: g, gain: 0.8 });
      L.shedLamp.target = 1;
      L.havens.find((h) => h.name === 'shed')!.on = true;
      this.quake = 0.6;
      this.sound.play('lamp_on', { pos: L.shedLamp.pos.toArray() });
      this.walker.hear(p.x + 3, p.z + 5, [-27, -52]);
    });
    this.after(3.4, () => this.sound.play('gate_open', { pos: [0, 1, 0] }));
    this.after(4.2, () => {
      this.lampSeq = 0;
      this.lampT = 0;
    });
    this.after(5.4, () => {
      this.ringing = true;
      this.ringT = 0;
    });
  }
  /** Tess speaks through the intercom, and stands under the lamp of the lift, where the north window shows her. */
  private answer(): void {
    if (this.state.called) return;
    this.state.called = true;
    this.ringing = false;
    this.sound.play('phone_pick', { pos: this.level.shed.at('at_phone').toArray() });
    this.dress();
    this.wave = 60;
    this.say('power', () => {
      if (!this.state.met) this.ui.hint(this.input.usingPad ? 'Y' : 'H', 'Follow the lamps to her', 7);
    });
  }
  private ring(dt: number): void {
    const S = this.state,
      L = this.level,
      at = L.shed.at('at_phone');
    if (S.power && !S.called && !this.ringing && this.lampSeq < 0 && this.ringT < -0.5 && this.timers.length === 0) {
      this.ringing = true;
      this.ringT = 0;
    }
    if (this.ringing) {
      if ((this.ringT -= dt) <= 0) {
        this.ringT = 2.3;
        this.sound.play('phone_ring', { pos: at.toArray() });
      }
      if (this.player.pos.distanceTo(at) > 9) {
        /* She did not wait: Tess tries the loudspeaker on the lamps instead. */ this.ringing = false;
        S.called = true;
        this.dress();
        this.wave = 60;
        this.say('hail');
      }
    } else this.ringT -= dt;
    L.callLamp.color.setScalar(this.ringing && this.ringT > 1.3 ? 3.4 : 0.06);
    /* Half way there the light at the lift goes out. When it is back, there are two. */
    if (S.called && !S.two && Math.hypot(this.player.pos.x - PLACE.lift[0], this.player.pos.z - PLACE.lift[1]) < 23) {
      S.two = true;
      for (const e of L.liftLamps) e.target = 0;
      this.sound.play('sparks', { pos: L.liftLamps[0]!.pos.toArray(), gain: 1.4 });
      this.after(0.55, () => this.dress());
      this.after(1.25, () => {
        for (const e of L.liftLamps) e.target = 1;
        this.sound.play('lamp_on', { pos: L.liftLamps[0]!.pos.toArray() });
      });
      this.after(2.3, () => {
        if (!S.met) this.say('two');
      });
    }
  }
  // ---------------------------------------------------------------- photographs
  private makeSubjects(): Subject[] {
    const L = this.level,
      V = (x: number, y: number, z: number): THREE.Vector3 => new THREE.Vector3(x, y, z),
      w = L.wall.root.position,
      m = L.man.root.position;
    return [
      {
        id: 'wall',
        text: 'The wall was a lie. It is gone.',
        mid: V(w.x, w.y + 1.2, w.z),
        skip: 'wall',
        range: 12,
        on: () => !this.state.wall,
        hit: () => {
          this.state.wall = true;
          this.sound.play('vanish', { pos: w.toArray() });
          L.wall.enable(false);
          this.walls.push({ from: L.wallCut, to: 1, rate: 0.65 });
          this.after(3.2, () => {
            this.sound.play('walker_scream', { pos: [-60, 6, -70], gain: 0.5, rate: 0.7 });
            this.say('wallGone');
          });
          this.after(5, () => this.save());
        },
      },
      {
        id: 'bridge',
        text: 'The bridge is real again.',
        mid: V(PLACE.bridge[0], 0.4, PLACE.bridge[1]),
        skip: 'bridge',
        range: 24,
        on: () => !this.state.bridge,
        hit: () => {
          this.state.bridge = true;
          L.setBridge(true);
          this.paths.rebuild();
          this.sound.play('appear', { pos: [PLACE.bridge[0], 0.5, PLACE.bridge[1]] });
          this.say('bridge');
          this.walker.hear(this.player.pos.x, this.player.pos.z, [-31, -13]);
          this.after(4.5, () => {
            this.say('prints');
            this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look for it through the camera', 8);
          });
        },
      },
      {
        id: 'man',
        text: 'Somebody was under the snow.',
        mid: V(m.x, m.y + 1.2, m.z),
        skip: 'snow_figure',
        range: 12,
        on: () => !this.state.man,
        hit: () => {
          this.state.man = true;
          L.setMan(true, false);
          this.sound.play('appear', { pos: m.toArray() });
          this.walls.push({ from: L.figureCut, to: 1, rate: 0.6 });
          this.after(2, () => this.say('man'));
        },
      },
      {
        id: 'walker',
        text: 'It stands still, for a few seconds.',
        mid: V(0, 0, 0),
        skip: '',
        range: CAMERA.range,
        move: (m) => m.set(this.walker.x, this.walker.y + 1.6, this.walker.z),
        on: () => this.walker.state !== 'away' && this.walker.state !== 'frozen',
        hit: () => this.walker.freeze(CAMERA.freezeS),
      },
      {
        id: 'false',
        text: 'That was never Tess.',
        mid: V(0, 0, 0),
        skip: '',
        range: 14,
        move: (m) => m.copy(this.falseTess.pos).setY(this.falseTess.pos.y + 1.2),
        on: () => this.state.met && !this.state.chosen && this.falseTess.placed.root.visible && this.falseTess.cut.value === 0,
        hit: () => this.unmask(),
      },
    ];
  }
  protected shot(hit: Subject | null): void {
    this.ambience.startle(this.player.pos.x, this.player.pos.z);
    if (hit) {
      if (hit.id !== 'walker') this.after(0.3, () => this.raise(false));
      if (hit.id === 'walker' || hit.id === 'wall' || hit.id === 'bridge' || hit.id === 'false') return;
    }
    if (this.state.bridge && !this.state.met) this.walker.hear(this.player.pos.x, this.player.pos.z);
  }
  protected locked(id: string): void {
    if (id === 'walker' && this.teach('shootWalker'))
      this.ui.hint(this.input.usingPad ? 'RT' : 'Left mouse', 'A photo freezes it for a few seconds', 7);
  }
  protected grasp(dt: number): THREE.Vector3 {
    const w = this.walker;
    w.actor.update(dt);
    return new THREE.Vector3(w.x, w.y + 2.05, w.z);
  }
  protected shake(): number {
    return this.quake * 0.012 + this.run * smooth(5, 1.5, this.player.pos.distanceTo(this.genHome)) * 0.0011;
  }
  protected holding(t: Thing, dt: number, first: boolean): void {
    if (first) {
      this.sound.play('lever', { pos: t.pos().toArray() });
      this.sound.play('generator_cough', { pos: this.genHome.toArray() });
      this.sparkT = 0.3;
    }
    this.crank(dt);
  }
  protected let(): void {
    this.level.shedLamp.target = 0;
  }
  protected bodies(): { x: number; z: number }[] {
    const who: { x: number; z: number }[] = this.tess.filter((t) => t.placed.root.visible).map((t) => t.placed.root.position);
    if (this.walker.seen && this.walker.state !== 'away') who.push(this.walker);
    return who;
  }
  // ---------------------------------------------------------------- the two at the lift
  private meet(): void {
    const S = this.state;
    S.met = true;
    this.walker.vanish();
    this.walker.enabled = false;
    this.sound.play('sting_soft');
    this.save();
    TESS.meet.forEach((t, i) => this.ui.say(this.tessLine((i % 2) as 0 | 1, t)));
    this.after(16, () => {
      if (!this.state.chosen)
        this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Only the camera shows which one is real', 9);
    });
  }
  private tessLine(i: 0 | 1, text: string): Line {
    const b = this.tess[i];
    return {
      who: 'tess',
      name: i ? 'Tess, on the right' : 'Tess, on the left',
      text,
      pos: [b.pos.x, b.pos.y + 1.5, b.pos.z],
      wrong: i !== this.state.real,
    };
  }
  private unmask(): void {
    const f = this.falseTess;
    f.cut.value = 0.001;
    this.walls.push({ from: f.cut, to: 1, rate: 0.9 });
    this.sound.play('vanish', { pos: f.pos.toArray() });
    this.double.root.visible = false;
    const w = this.walker;
    w.enabled = true;
    w.vanish();
    w.hear(f.pos.x, f.pos.z, [f.pos.x, f.pos.z]);
    w.yaw = f.yaw;
    w.update(0, this.prey());
    w.freeze(6.5);
    w.enabled = false;
    if (!this.state.chosen) {
      this.ui.hush();
      this.accept();
    }
  }
  private choose(i: 0 | 1): void {
    if (i !== this.state.real) {
      this.ui.hush();
      const t = this.tess[i];
      this.sound.play('walker_scream', { pos: t.pos.toArray() });
      t.placed.root.visible = this.double.root.visible = false;
      this.walker.grab(this.prey(), t.pos.x, t.pos.z);
      this.caught('You trusted the wrong one.');
      return;
    }
    this.ui.hush();
    this.accept();
    this.unmask();
  }
  private accept(): void {
    this.state.chosen = true;
    const i = this.state.real;
    this.ui.say(this.tessLine(i, TESS.chosen));
    this.doorsTo = 1;
    this.sound.play('lift_doors', { pos: this.level.lift.at('door_l').toArray() });
    this.realTess.actor.play('follow', { rate: 1.7 });
  }
  // ---------------------------------------------------------------- losing, resuming, starting
  /** Rebuilds the whole world from a saved state. */
  restore(s: State): void {
    const L = this.level;
    this.reset(s);
    this.fell = 0;
    this.quake = 0;
    this.ringing = false;
    this.ringT = 0;
    this.wave = s.called && !s.two ? 60 : 0;
    this.ambience.start();
    L.effects.clear();
    L.running = s.power ? 1 : 0;
    L.soot = 0;
    this.run = s.power ? 1 : 0;
    for (const e of L.liftLamps) e.target = s.power ? 1 : 0;
    L.weather.calm();
    L.weather.plan(s.bridge ? 45 + Math.random() * 40 : 130);
    this.stopCar();
    this.car.park();
    this.car.lights(false);
    L.cameraProp.root.visible = !s.camera;
    L.filmShed.root.visible = !s.filmShed;
    L.setWall(s.wall, true);
    L.setBridge(s.bridge);
    L.setMan(s.man, true);
    L.fuse.root.visible = !s.fuse;
    L.fuseIn.root.visible = s.placed;
    this.frontOpen = s.camera || this.frontOpen;
    this.frontDoor = this.frontOpen ? 1 : 0;
    L.shedLamp.target = s.power ? 1 : 0;
    L.havens.find((h) => h.name === 'shed')!.on = s.power;
    L.lampsTo(s.power ? LAMPS.length : 0);
    this.lampSeq = -1;
    this.genLoop?.stop(0.2);
    this.genLoop = s.power ? this.sound.loop('generator', { pos: [PLACE.shed[0], 1, PLACE.shed[1]], gain: 0.8 }) : null;
    this.walker.vanish();
    this.walker.enabled = !s.met;
    this.paths.rebuild();
    this.doors = this.doorsTo = s.chosen ? 1 : 0;
    for (const t of this.tess) {
      t.cut.value = 0;
      t.placed.root.visible = false;
      t.placed.root.position.copy(t.pos);
      t.placed.root.rotation.y = t.yaw;
      t.actor.play('idle');
      setLayer(t.placed.root, LAYER.both);
    }
    this.dress();
    if (s.chosen) {
      this.falseTess.placed.root.visible = this.double.root.visible = false;
    }
    this.player.put(s.x, s.z, s.yaw);
    this.haven = L.havenAt(s.x, s.z);
    this.liftT = 0;
    this.sound.setDanger(0);
    this.goal();
  }
  /** Which of the two is false is decided per game; the finder shows what stands there. */
  private dress(): void {
    const f = this.falseTess,
      S = this.state;
    this.tess[0].placed.root.visible = S.called || S.two;
    this.tess[1].placed.root.visible = S.two;
    setLayer(f.placed.root, LAYER.eye);
    this.double.root.visible = f.placed.root.visible;
    this.double.root.position.copy(f.pos);
    this.double.root.rotation.y = f.yaw;
  }
  begin(s: State | null): void {
    this.music(false);
    this.sound.play('sting_soft');
    if (s) {
      this.restore(s);
      return;
    }
    clearState();
    this.walker.forget();
    const n = fresh(Math.random() < 0.5 ? 0 : 1);
    this.frontOpen = false;
    this.frontDoor = 0;
    this.restore(n);
    this.level.prints.clear();
    this.level.drifts.clear();
    this.level.weather.time = 0;
    this.level.weather.cover = 0.42;
    this.level.weather.plan(1e9);
    this.state = n;
    this.kept = null;
    this.mode = 'drive';
    this.car.lights(true);
    this.held.driving(true);
    const c = this.car;
    c.x = roadX(CAR.start[1]);
    c.z = CAR.start[1];
    c.heading = Math.atan2(roadX(c.z + 1) - roadX(c.z - 1), 2);
    c.speed = 5;
    c.update(0.016, 0, 0, false);
    this.lookYaw = this.lookPitch = 0;
    const p: [number, number, number] = [c.x, 1, c.z];
    this.engine = this.sound.loop('car_engine', { pos: p, gain: 0 });
    this.engineHigh = this.sound.loop('car_engine_high', { pos: p, gain: 0 });
    this.tyres = this.sound.loop('tyres_snow', { pos: p, gain: 0 });
    this.after(2.5, () => this.say('drive'));
    this.after(1, () => this.ui.hint('W+A+S+D', 'Drive', 8));
    this.goal();
  }
  private stopCar(): void {
    this.engine?.stop(0.6);
    this.engineHigh?.stop(0.6);
    this.tyres?.stop(0.3);
    this.engine = this.engineHigh = this.tyres = null;
  }
  private leaveCar(): void {
    const S = this.state,
      c = this.car;
    S.arrived = true;
    c.lights(false);
    this.stopCar();
    this.sound.play('handbrake');
    this.sound.play('car_stop', { delay: 0.3 });
    this.sound.play('car_door', { delay: 0.7 });
    this.ui.fade(1, 0.35);
    this.ui.prompt('', '');
    this.mode = 'caught';
    this.after(0.9, () => {
      const e = c.model.at('at_exit');
      this.solidCar();
      this.level.parked(c.x - Math.sin(c.heading) * 1.4, c.z - Math.cos(c.heading) * 1.4);
      this.level.weather.plan(110);
      this.mode = 'walk';
      this.held.driving(false);
      this.player.put(e.x, e.z, wrapAngle(c.heading - 0.35));
      this.keep();
      this.ui.fade(0, 0.7);
      this.goal();
      this.after(1, () => this.say('arrive'));
      this.after(4, () => this.ui.hint('F', 'Flashlight', 5));
    });
  }
  private carSolid = false;
  private solidCar(): void {
    if (this.carSolid) return;
    this.carSolid = true;
    const c = this.car;
    this.level.solids.add(c.x, c.z, 0.92, 2.35, c.heading, -2, 1.5 + this.level.land.height(c.x, c.z), 'thin');
  }
  private goal(): void {
    this.ui.goal(goalOf(this.state).text);
  }
  toMenu(): void {
    this.mode = 'menu';
    this.music(true);
    this.gripped = 0;
    this.timers = [];
    this.stopCar();
    this.genLoop?.stop();
    this.genLoop = null;
    this.walker.vanish();
    this.ui.hush();
    this.ui.card(null);
    this.ui.fade(0, 0.5);
    this.finder.drop();
    this.menuT = 0;
    this.ambience.stop();
    this.level.running = 0;
    this.ui.noPrint();
    this.level.weather.calm();
    this.sound.setRoom('outdoor');
    this.sound.setDanger(0);
    this.level.setBridge(false);
  }
  /** Goes quiet: another area takes over. */
  leave(): void {
    this.music(false);
    this.mode = 'menu';
    this.timers = [];
    this.stopCar();
    this.genLoop?.stop();
    this.genLoop = null;
    this.walker.vanish();
    this.ambience.stop();
    this.finder.drop();
    this.sound.setDanger(0);
  }
  // ---------------------------------------------------------------- every frame
  update(dt: number): void {
    this.tick(dt, [this.level.wallCut, this.level.figureCut, this.tess[0].cut, this.tess[1].cut]);
    const L = this.level,
      [lx, ly] = this.look;
    if (L.wallCut.value >= 1) L.wall.root.visible = false;
    if (this.mode === 'menu') this.menu(dt);
    else if (this.mode === 'drive') this.drive(dt, lx, ly);
    else if (this.mode === 'walk' || this.mode === 'lift') this.walk(dt, lx, ly);
    if (this.mode === 'caught' && this.gripped) this.grip(dt);
    this.moveParts(dt);
    const V = this.view,
      onFoot = this.mode === 'walk' || this.mode === 'caught' || this.mode === 'lift';
    if (this.mode === 'drive') {
      const w = this.car.model.node('steering_wheel'),
        axis = new THREE.Vector3(0, 1, 0).applyQuaternion(w.getWorldQuaternion(new THREE.Quaternion())),
        seat = new THREE.PerspectiveCamera();
      seat.position.copy(this.car.model.at('at_eye'));
      seat.quaternion
        .copy(this.car.model.root.getWorldQuaternion(new THREE.Quaternion()))
        .multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI));
      this.held.update(
        dt,
        seat,
        0,
        0,
        0,
        true,
        { pitch: 0, run: 0, stride: 0 },
        { pivot: w.getWorldPosition(new THREE.Vector3()), axis, turn: this.car.wheelTurn },
      );
    } else
      this.held.update(
        dt,
        V,
        lx,
        ly,
        this.player.steps + this.player.speed * 0.1,
        onFoot && this.state.arrived && !this.finder.open,
        {
          pitch: this.player.pitch,
          run: this.player.running && this.player.speed > 3 ? 1 : 0,
          stride: this.player.steps + this.player.phase,
        },
        null,
      );
    this.dash.intensity =
      this.mode === 'drive'
        ? 0.26
        : this.mode === 'walk' && this.torchOn
          ? this.finder.raised && !this.finder.open
            ? 0.12
            : 1.1
          : 0;
    this.dash.distance = this.mode === 'drive' ? 2.2 : 6;
    if (this.mode !== 'drive') this.dash.position.copy(V.position).addScaledVector(this.player.forward(), 0.9);
    if (this.mode === 'drive') {
      const w = this.car.model.root;
      this.dash.position.copy(w.localToWorld(new THREE.Vector3(0.1, 0.98, 0.02)));
    }
    this.ambience.update(dt, {
      x: this.mode === 'drive' ? this.car.x : this.player.pos.x,
      y: V.position.y - 1.6,
      z: this.mode === 'drive' ? this.car.z : this.player.pos.z,
      speed: this.player.speed,
      running: this.player.running,
      outside: this.mode !== 'drive' && this.room() === 'outdoor',
      danger: this.mode === 'walk' ? this.walker.danger(this.prey()) : 0,
      near: this.mode === 'walk' ? this.walker.dist(this.player.pos) : 1e9,
    });
    this.light();
    L.update(dt, this.time, V.position, innerHeight, V.fov, this.mode === 'drive');
    this.pic.u.uFinder.value = BURN.value = this.finder.open ? 1 : 0;
    this.senses(dt, this.walker.danger(this.prey()));
  }
  private menu(dt: number): void {
    this.menuT += dt;
    const a = Math.sin(this.menuT * 0.07) * 0.05;
    this.view.position.set(roadX(24) - 1.2, 1.75 + this.level.land.height(0, 24) + 0.0, 24);
    this.view.rotation.set(0.05, -0.2 + a, 0);
    this.view.fov = 50;
    this.view.updateProjectionMatrix();
    this.held.root.visible = false;
  }
  private drive(dt: number, lx: number, ly: number): void {
    const c = this.car,
      I = this.input;
    c.update(dt, I.moveY, I.moveX, I.held.has('brake') || I.held.has('shoot'));
    const still = Math.abs(lx) + Math.abs(ly) < 1e-4;
    this.lookYaw = clamp(this.lookYaw - lx, -2.2, 2.2);
    this.lookPitch = clamp(this.lookPitch - ly, -0.9, 0.6);
    if (still && Math.abs(c.speed) > 3) {
      this.idleT += dt;
      if (this.idleT > 1.6) {
        this.lookYaw = damp(this.lookYaw, 0, 2, dt);
        this.lookPitch = damp(this.lookPitch, 0, 2, dt);
      }
    } else this.idleT = 0;
    /* The view is taken from the car after the car has moved, in the same frame: it cannot shake against it. */
    const V = this.view;
    V.position.copy(c.model.at('at_eye'));
    V.quaternion
      .copy(c.model.root.getWorldQuaternion(new THREE.Quaternion()))
      .multiply(
        new THREE.Quaternion().setFromEuler(
          new THREE.Euler(this.lookPitch - 0.03, Math.PI + this.lookYaw - c.steer * 0.12, 0, 'YXZ'),
        ),
      );
    if (V.fov !== PLAYER.fov) {
      V.fov = PLAYER.fov;
      V.updateProjectionMatrix();
    }
    const v = Math.abs(c.speed),
      r = clamp(v / 14, 0, 1),
      p: [number, number, number] = [
        V.position.x - Math.sin(c.heading) * 1.4,
        V.position.y - 0.5,
        V.position.z - Math.cos(c.heading) * 1.4,
      ],
      gas = Math.abs(I.moveY);
    const rev = (v % 6.2) / 6.2;
    for (const h of [this.engine, this.engineHigh, this.tyres]) h?.setPos(p);
    this.engine?.setGain(0.5 * (1 - r * 0.6), 0.1);
    this.engine?.setRate(0.82 + rev * 0.35 + gas * 0.05, 0.12);
    this.engineHigh?.setGain(0.42 * r * (0.55 + gas * 0.45), 0.1);
    this.engineHigh?.setRate(0.75 + rev * 0.3, 0.12);
    this.tyres?.setGain(0.5 * r + Math.min(0.4, c.slip * 0.4), 0.1);
    if (c.hitBank > 0.9 && !this.bumped) {
      this.bumped = true;
      this.sound.play('step_snow', { gain: 1.4, rate: 0.6 });
    }
    if (c.hitBank < 0.1) this.bumped = false;
    this.sound.setRoom('car', 0.3);
    const can = c.z < CAR.exitZ && v < 1.2;
    this.ui.prompt(this.key(), can ? 'Get out' : '');
    if (can && I.take('use')) this.leaveCar();
    if (c.z < 60 && this.teach('brake')) this.ui.hint('S', 'Brake', 5);
    this.state.seconds += dt;
    if (c.z < 30 && v < 0.5) this.ui.clearHint();
    this.player.pos.set(c.x, 0, c.z);
  }
  private walk(dt: number, lx: number, ly: number): void {
    const P = this.player,
      S = this.state,
      L = this.level,
      V = this.view;
    this.body(dt, lx, ly);
    this.canal(dt);
    this.walker.restless = S.bridge && !S.met;
    this.walker.update(dt, this.prey());
    if (this.mode !== 'walk' && this.mode !== 'lift') return;
    const danger = this.walker.danger(this.prey());
    this.sound.setDanger(danger);
    if (danger > 0.6 && (this.breathCool -= dt) < 0) {
      this.breathCool = 5;
      this.sound.play('walker_near', { gain: 0.5 });
    }
    if (this.walker.state === 'wait' && !this.wasWaiting) this.once('fire', () => this.say('fire'));
    this.wasWaiting = this.walker.state === 'wait';
    const h = P.trapped ? null : L.havenAt(P.pos.x, P.pos.z);
    if (h && h !== this.haven) {
      this.sound.play('relief', { gain: 0.6 });
      this.keep();
      if (h.name === 'fire') this.once('hearth', () => this.say('hearth'));
      if (S.bridge && this.teach('haven'))
        this.ui.hint('Warm light', 'It cannot follow you here. You start again from here if it catches you.', 9);
    }
    this.haven = h;
    this.triggers(dt);
    this.guide(dt);
    this.ui.goal(goalOf(S).text);
    this.sound.setRoom(this.room(), 0.5);
    if (P.stuck > 0.55 && P.speed < 0.6) this.once('deep', () => this.say('deep'));
    if ((this.breathT -= dt) < 0) {
      this.breathT = P.running || P.stamina < 0.5 ? 1.1 : 3.6;
      if (this.room() === 'outdoor' && !this.finder.raised) {
        const f = P.forward();
        for (let i = 0; i < 3; i++)
          L.effects.add(
            'breath',
            V.position.x + f.x * 0.42,
            V.position.y - 0.13 + f.y * 0.4,
            V.position.z + f.z * 0.42,
            f.x * 0.55,
            0.05,
            f.z * 0.55,
            0.05,
          );
      }
    }
  }
  /** Fallen into the canal: there is no way out, and it comes. */
  private canal(dt: number): void {
    const P = this.player;
    if (!P.trapped) {
      this.fell = 0;
      return;
    }
    const was = this.fell;
    this.fell += dt;
    const p = P.pos.toArray();
    if (was === 0) {
      this.sound.play('fall_thud', { gain: 1 });
      this.sound.play('ice', { pos: p });
      this.level.effects.burst('powder', 18, P.pos, 1.6, 1);
      this.raise(false);
      this.walker.enabled = true;
    }
    if (was < 0.9 && this.fell >= 0.9) {
      this.ui.hush();
      this.say('stream');
      this.ui.clearHint();
    }
    if (this.fell > 1.6) this.walker.trap(this.prey());
  }
  private room(): Room {
    const p = this.player.pos,
      inside = (a: readonly [number, number], w: number, d: number): boolean =>
        Math.abs(p.x - a[0]) < w && Math.abs(p.z - a[1]) < d;
    return inside(PLACE.hut, 2.5, 2)
      ? 'hut'
      : inside(PLACE.shed, 2.5, 2)
        ? 'shed'
        : inside(PLACE.lift, 3.5, 3)
          ? 'lift'
          : 'outdoor';
  }
  /** While she holds the lever the engine turns over: it jerks, the lamp glows and dies, the fuse box spits. */
  private crank(dt: number): void {
    const L = this.level;
    this.quake = Math.max(this.quake, 0.35 + 0.25 * Math.sin(this.time * 19));
    if ((this.sparkT -= dt) > 0) return;
    this.sparkT = 0.28 + Math.random() * 0.4;
    L.shedLamp.target = L.shedLamp.target > 0.05 ? 0 : 0.22 + Math.random() * 0.25;
    L.soot = Math.max(L.soot, 0.35);
    L.running = Math.max(L.running, 0.06);
    if (Math.random() < 0.6) L.effects.burst('spark', 5, L.fusebox.at('at_fuse'), 1.3, 0.3);
  }
  private triggers(dt: number): void {
    const S = this.state,
      p = this.player.pos,
      near = (x: number, z: number, r: number): boolean => Math.hypot(p.x - x, p.z - z) < r;
    if (S.wall && !S.bridge && !this.player.trapped && near(PLACE.bridge[0], -19.5, 6))
      this.once('gap', () => {
        this.say('gap');
        this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look through the camera', 7);
      });
    if (S.box && !S.man && near(18, -47, 9)) this.once('figures', () => this.say('figures'));
    if (S.power && !S.met && S.two && this.lampSeq < 0 && near(PLACE.lift[0], PLACE.lift[1] + 4, 9.5)) this.meet();
    if (S.met && !S.chosen && !this.ui.busy && (this.gustSaid -= dt) < 0) {
      if (this.gustSaid > -900) {
        const i = (Math.floor(this.time) % 2) as 0 | 1;
        if (near(PLACE.lift[0], PLACE.lift[1] + 4, 12)) this.ui.say(this.tessLine(i, TESS.idle[i]));
      }
      this.gustSaid = 14;
    }
    if (S.chosen && this.mode === 'walk') {
      const i = this.level.lift.at('at_inside');
      if (near(i.x, i.z, 1.25)) this.goDown();
    }
    /* The shapes under the snow turn to face her, but only while she is not looking. */
    this.level.figures.forEach((f, i) => {
      const [x, z] = FIGURES[i]!,
        a = Math.atan2(p.x - x, p.z - z),
        out = Math.abs(wrapAngle(Math.atan2(-(x - p.x), -(z - p.z)) - this.player.yaw)) > 1.1;
      if (S.box && out && near(x, z, 22)) this.figureYaw[i] = a;
      f.root.rotation.y = this.figureYaw[i]!;
    });
  }
  private moveParts(dt: number): void {
    const L = this.level;
    this.frontDoor = damp(this.frontDoor, this.frontOpen ? 1 : 0, 3.2, dt);
    L.hut.node('door_front').rotation.y = this.frontDoor * -1.62;
    L.hutDoor.on = !this.frontOpen;
    L.liftDoor.on = this.doorsTo < 0.5;
    this.gateOpen = damp(this.gateOpen, this.state.power ? 1 : 0, 0.8, dt);
    L.gate.node('leaf_l').rotation.y = this.gateOpen * 1.45;
    L.gate.node('leaf_r').rotation.y = this.gateOpen * -1.45;
    L.gate.solids.forEach((s) => {
      if (Math.abs(s.x) < 2.9) s.on = !this.state.power;
    });
    this.doors = damp(this.doors, this.doorsTo, 2.6, dt);
    L.lift.node('door_l').position.x = this.doorHome[0].x - this.doors * 1.08;
    L.lift.node('door_r').position.x = this.doorHome[1].x + this.doors * 1.08;
    this.engineParts(dt);
    if (this.mode === 'walk') this.ring(dt);
    this.lever = damp(this.lever, this.state.power || this.holdBusy ? 1 : 0, 6, dt);
    L.generator.node('lever').rotation.x = this.leverRest + this.lever * 0.7;
    const cover = L.fusebox.node('cover');
    cover.rotation.y = damp(cover.rotation.y, this.state.box ? -2 : 0, 4, dt);
    if (this.lampSeq >= 0) {
      this.lampT -= dt;
      if (this.lampT <= 0) {
        const l = L.lampBulbs[this.lampSeq]!;
        l.e.target = 1;
        l.h.on = true;
        this.sound.play('lamp_on', { pos: l.e.pos.toArray() });
        this.lampSeq++;
        this.lampT = 0.85;
        if (this.lampSeq >= L.lampBulbs.length) {
          this.lampSeq = -1;
          this.level.setWall(this.state.wall, false);
          for (const e of this.level.liftLamps) e.target = 1;
        }
      }
    }
    if (this.state.power)
      for (const [i, t] of this.tess.entries()) {
        if (!t.placed.root.visible) continue;
        if (this.state.chosen && i === this.state.real && this.mode !== 'lift') {
          const to = L.lift.at('at_inside').add(new THREE.Vector3(i ? 0.55 : -0.55, 0, -0.3)),
            r = t.placed.root,
            dx = to.x - r.position.x,
            dz = to.z - r.position.z,
            mid = new THREE.Vector3(L.lift.at('at_inside').x, 0, L.lift.root.position.z + 3.6),
            g = r.position.z > mid.z - 0.2 && Math.abs(r.position.x - mid.x) > 0.5 ? mid : to,
            gx = g.x - r.position.x,
            gz = g.z - r.position.z,
            gd = Math.hypot(gx, gz);
          if (Math.hypot(dx, dz) > 0.12) {
            const k = Math.min(gd, dt * 2.6);
            r.position.x += (gx / (gd || 1)) * k;
            r.position.z += (gz / (gd || 1)) * k;
            r.position.y = L.floor(r.position.x, r.position.z);
            r.rotation.y += wrapAngle(Math.atan2(gx, gz) - r.rotation.y) * Math.min(1, dt * 7);
          } else {
            t.actor.play('idle');
            r.rotation.y += wrapAngle(-r.rotation.y) * Math.min(1, dt * 4);
          }
        } else if (!this.state.chosen) {
          const talking = this.ui.speaking?.name === (i ? 'Tess, on the right' : 'Tess, on the left');
          t.actor.play(talking ? 'talk' : 'idle', { fade: 0.3 });
          const a = Math.atan2(this.player.pos.x - t.pos.x, this.player.pos.z - t.pos.z);
          t.placed.root.rotation.y += wrapAngle(clamp(a, -0.7, 0.7) - t.placed.root.rotation.y) * Math.min(1, dt * 1.5);
        }
        t.actor.update(dt);
        if (i === 0 && this.wave > 0 && !this.state.two) {
          /* She waves with her good arm. */ this.wave -= dt;
          const up = t.placed.node('upperarm_r'),
            fore = t.placed.node('forearm_r');
          up.quaternion.multiply(WAVE_UP);
          fore.quaternion.multiply(
            new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), 0.35 + 0.45 * Math.sin(this.time * 7.5)),
          );
        }
      }
    if (this.double.root.visible && this.finder.open) {
      this.doubleActor.update(dt);
      this.double.root.rotation.y = this.falseTess.placed.root.rotation.y;
    }
    if (this.mode === 'lift') {
      this.liftT += dt;
    }
  }
  /** Everything about the generator that moves: fan, needles, the lamp on its panel, and the shaking of the whole block. */
  private engineParts(dt: number): void {
    const L = this.level,
      G = L.generator,
      on = this.state.power,
      crank = this.holdBusy && !on ? 0.25 : 0;
    this.run = damp(this.run, on ? 1 : crank, on ? 0.9 : 3, dt);
    if (on) L.running = this.run;
    else if (!crank) L.running = damp(L.running, 0, 2, dt);
    this.quake = damp(this.quake, 0, 1.1, dt);
    G.node('fan').rotation.x += dt * 30 * this.run;
    const v = this.run,
      t = this.time,
      amp = 0.0022 * v + 0.012 * Math.min(1, this.quake) * (on || crank ? 1 : 0);
    G.root.position.set(
      this.genHome.x + Math.sin(t * 71) * amp,
      this.genHome.y + Math.abs(Math.sin(t * 83)) * amp,
      this.genHome.z + Math.sin(t * 67 + 1) * amp,
    );
    L.runLamp.color.setScalar(0.06 + (v > 0.6 ? 2.6 : 0));
    this.needles.forEach((n, i) => {
      const to =
        [0.72, 0.55, 0.62, 0.48, 0.8][i]! * v +
        (v > 0.05 ? Math.sin(t * (23 + i * 5)) * 0.02 + this.quake * 0.12 * Math.sin(t * 31 + i) : 0);
      n.o.rotation.z = n.rest - to * 4.3;
    });
  }
  private goDown(): void {
    this.mode = 'lift';
    this.raise(false);
    this.doorsTo = 0;
    const i = this.level.lift.at('at_inside');
    this.sound.play('lift_doors', { pos: i.toArray() });
    this.ui.clearHint();
    this.after(1.6, () => {
      this.walker.vanish();
      this.sound.setDanger(0);
      const h = this.sound.loop('lift_run', { gain: 0 });
      h.setGain(0.7, 1.5);
      this.ui.say(this.tessLine(this.state.real, TESS.inside));
      this.after(7, () => {
        this.ui.fade(1, 2.5);
        this.music(true);
        this.after(3, () => {
          h.stop(2);
          this.finish();
        });
      });
    });
  }
  private finish(): void {
    const S = this.state;
    this.mode = 'end';
    this.ambience.stop();
    clearState();
    this.stopCar();
    this.genLoop?.stop(1);
    this.genLoop = null;
    const m = Math.floor(S.seconds / 60),
      s = Math.floor(S.seconds % 60);
    this.ui.goal('');
    this.ui.film(null);
    this.ui.prompt('', '');
    saveStory({ reached: 2, real: S.real });
    const next = enterLabs(S);
    saveState(next);
    this.ui.card(
      `<h2>The gate is behind you</h2><p>End of Area 1</p><p>${m} min ${s} s, ${S.photos} photos, caught ${S.caught === 1 ? 'once' : `${S.caught} times`}</p>`,
    );
    this.onDown(next);
  }
  protected light(): void {
    const t = this.torch;
    if (this.mode === 'drive') {
      const m = this.car.model,
        l = m.at('at_light_l').lerp(m.at('at_light_r'), 0.5),
        f = new THREE.Vector3(-Math.sin(this.car.heading), -0.075, -Math.cos(this.car.heading));
      t.position.copy(l).addScaledVector(f, 0.8);
      t.target.position.copy(l).addScaledVector(f, 10);
      t.angle = 0.62;
      t.penumbra = 0.7;
      t.distance = 85;
      t.decay = 1.05;
      t.intensity = 95;
      t.target.updateMatrixWorld();
    } else super.light();
  }
}
