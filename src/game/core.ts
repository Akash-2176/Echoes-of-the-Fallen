import * as THREE from 'three';
import { clamp, damp, smooth } from '../rng';
import type { LoopHandle, Room, Sound, Theme } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Screen } from '../ui/screen';
import { Core, type Pipe } from '../world/core';
import type { Models } from '../world/models';
import type { Album } from './album';
import { CORE as W } from './deepscript';
import { Mate } from './mate';
import type { Subject, Thing } from './play';
import { enterArea, loadStory, saveStory, type CoreState, type State } from './state';
import { Crowd, type Sight, type Still } from './still';
import { Under, V3 } from './under';

const RIGHT: Record<Pipe, number> = { red: 4, blue: 2, yellow: 5 },
  PIPES: readonly Pipe[] = ['red', 'blue', 'yellow'],
  BEAT = 13,
  DARK = 0.95;
/** Area 4, The Core: a machine that beats, three valves that want both hands, and grey people who come when nobody looks. */
export class Heart extends Under {
  protected readonly filmAt = 'in the control cabin';
  protected readonly theme2: Theme = 'core';
  readonly floor: Core;
  readonly carl: Mate;
  readonly crowd: Crowd;
  private had: Still | null = null;
  private beatT = BEAT;
  private darkT = 0;
  private hurryT = 0;
  private turnK: Record<Pipe, number> = { red: 0, blue: 0, yellow: 0 };
  private spin: Record<Pipe, number> = { red: 0, blue: 0, yellow: 0 };
  private turnLoop: LoopHandle | null = null;
  private bridgeK = 0;
  private leverK = 0;
  private switchK = 0;
  private bandK = 0;
  private lampK: THREE.MeshBasicMaterial[];
  private switchLamp: THREE.MeshBasicMaterial;
  private idle: LoopHandle | null = null;
  private helped = false;
  private spoke = 0;
  private turns = 0;
  onNext: (s: State) => void = () => {};
  constructor(models: Models, view: THREE.PerspectiveCamera, pic: Picture, sound: Sound, input: Input, ui: Screen, album: Album) {
    const L = new Core(models);
    super(
      L,
      view,
      pic,
      sound,
      input,
      ui,
      album,
      { x0: -27, z0: -44, w: 213, h: 189, cell: 0.25, r: 0.29, tall: 1.9 },
      { lift: true, tess: true },
    );
    this.floor = L;
    this.carl = new Mate('Carl', L.carl, this.paths, { idle: 'idle', walk: 'walk', talk: 'talk', pace: 0.88 });
    this.mates.push(this.carl);
    this.crowd = new Crowd(L, this.paths, sound);
    for (const [n, x, z, yaw, pose, plain] of L.figures) this.crowd.add(n, x, z, yaw, pose, !!plain);
    this.lampK = [0, 1, 2].map((k) => L.glow(L.desk.node(`lamp_${k}`)));
    this.switchLamp = L.glow(L.switch_.node('lamp'));
    this.crowd.onCatch = (s) => {
      this.had = s;
      this.caught('You looked away.', 1.05);
    };
    this.crowd.onNear = () => {
      this.mutter('closer', W.closer);
    };
    this.crowd.onBehind = (s) => {
      if (this.helped && !this.ui.busy) {
        const l = W.father[Math.floor(Math.random() * W.father.length)]!;
        this.ui.say({ ...l, pos: [s.x, 1.5, s.z] });
      }
    };
    this.things = this.makeThings();
    this.subjects = this.makeSubjects();
  }
  private get S(): CoreState {
    return this.state.core;
  }
  protected get kit(): CoreState {
    return this.state.core;
  }
  protected people(): Record<string, () => THREE.Vector3> {
    const L = this.floor,
      up = (o: THREE.Object3D, y: number) => () => o.getWorldPosition(V3(0, 0, 0)).add(V3(0, y, 0));
    return { Tess: up(this.tess!.placed.root, 1.5), Carl: up(L.carl.root, 1.7), 'The machine': up(L.heart.root, 3) };
  }
  protected where(): Room {
    const p = this.player.pos,
      r = this.level.room(p.x, p.z);
    return r === 'lift'
      ? 'lift'
      : r === 'hall'
        ? 'hall'
        : r === 'study' || r === 'cabin' || r === 'store'
          ? 'office'
          : r.startsWith('tun') || r === 'dock'
            ? 'corridor'
            : 'vault';
  }
  private at(p: Pipe): THREE.Vector3 {
    return this.floor.valves[p].at('wheel');
  }
  aimOf(): { text: string; at: THREE.Vector3 } {
    const S = this.S,
      L = this.floor;
    if (!S.told) return { text: 'Go into the control cabin', at: V3(-3.4, 1.4, -2.6) };
    if (S.bridge) return { text: 'Cross the bridge', at: V3(0, 1.4, -18.6) };
    const p = PIPES.find((k) => S[k] !== RIGHT[k]);
    if (!S.chart)
      return { text: 'Set the three valves', at: S.red && S.blue ? V3(0, 1.3, -34) : p ? this.at(p) : V3(0, 1.3, -34) };
    if (p) return { text: `Set the ${p} valve`, at: p === 'yellow' && !S.wall ? V3(13, 1.4, -29.4) : this.at(p) };
    return { text: 'Lower the bridge from the cabin', at: L.desk.at('at_lever') };
  }
  // ---------------------------------------------------------------- things to use
  private makeThings(): Thing[] {
    const L = this.floor,
      S = (): CoreState => this.S,
      thing = this.thing.bind(this),
      t: Thing[] = [];
    for (const d of L.doors.values()) t.push(this.doorThing(d));
    for (const p of PIPES)
      t.push(
        thing(
          `valve_${p}`,
          1.9,
          [{ ...this.target(L.valves[p].node('wheel'), 0.02), solid: true }],
          () => (S().bridge ? null : `Hold to turn the ${p} valve`),
          () => {},
          { hold: Infinity, skip: 'valve_station' },
        ),
      );
    t.push(
      this.film('cabin', -9.46, 1.056, -0.8, 0.3, true),
      this.film('store', 6.74, 1.056, -5.64, 0.2),
      this.film('study', 0.95, 0.762, -40.2, 0.9),
      this.film('cast', -22.5, 0.86, -9.0, 0.4),
    );
    t.push(
      thing(
        'lever',
        2,
        [{ ...this.target(L.desk.node('bridge_lever'), 0.03), solid: true }],
        () => (S().bridge || this.leverK > 0 || !S().told ? null : 'Pull the bridge lever'),
        () => this.lever(),
        { skip: 'cabin_desk' },
      ),
    );
    t.push(
      thing(
        'chart',
        2.6,
        [this.target(L.chart.root, 0)],
        () => 'Read the chart',
        () => {
          const f = !S().chart;
          S().chart = true;
          this.say(W.chart);
          this.ui.hint('Chart', 'red 4, blue 2, yellow 5', 10);
          if (f) this.save();
        },
      ),
      this.paper('diary', L.diary, "Read Vorne's diary", [...W.diary, ...W.read2], {
        first: () => this.after(16, () => this.mutter('mine', W.after)),
      }),
    );
    t.push(
      thing(
        'chair',
        2.2,
        this.T(L.chair.root, 0.01),
        () => (S().bridge && !S().choice && this.spoke === 2 ? 'Sit down in the chair' : null),
        () => this.decide('self'),
        { hold: 2, skip: 'conduit_chair' },
      ),
      thing(
        'switch',
        2,
        this.T(L.switch_.node('lever'), 0.03),
        () => (S().bridge && !S().choice && this.spoke === 2 ? 'Tear out the main switch' : null),
        () => this.decide('break'),
        { hold: 2.4, skip: 'main_switch' },
      ),
    );
    const body = new THREE.Box3(V3(-0.36, 0, -0.32), V3(0.36, 1.86, 0.32));
    t.push(
      thing(
        'carl',
        2.4,
        [{ solid: true, obj: L.carl.root, box: body }],
        () =>
          S().bridge && !S().choice && this.spoke === 2 && this.carl.there && !this.ui.busy ? 'Let Carl sit in the chair' : null,
        () => this.decide('carl'),
        { hold: 1.6 },
      ),
    );
    t.push(
      thing(
        'tess',
        2.4,
        [{ solid: true, obj: this.tess!.placed.root, box: new THREE.Box3(V3(-0.32, 0, -0.3), V3(0.32, 1.76, 0.3)) }],
        () => (S().told && !this.ui.busy && this.tess!.there ? 'Ask Tess' : null),
        () => {
          const ok = PIPES.every((p) => S()[p] === RIGHT[p]),
            H = W.help;
          this.say([S().bridge ? H.go : ok ? H.lever : S().chart ? H.valves : S().red || S().blue ? H.read : H.valves]);
        },
      ),
    );
    return t;
  }
  private makeSubjects(): Subject[] {
    const L = this.floor,
      S = (): CoreState => this.S,
      b = L.brick;
    const out: Subject[] = [
      {
        id: 'brick',
        text: 'The pipe goes on behind it.',
        mid: V3(13, 1.3, -29.4),
        skip: 'brick',
        range: 9,
        on: () => !S().wall,
        hit: () => {
          S().wall = true;
          b.placed.enable(false);
          this.walls.push({ from: b.cut, to: 1, rate: 0.8 });
          this.sound.play('vanish', { pos: [13, 1.3, -29.4] });
          this.paths.rebuild(13, -29.4, 3);
          this.save();
        },
      },
    ];
    for (const s of this.crowd.all)
      if (!s.plain)
        out.push({
          id: `still${s.id}`,
          text: 'It will stay there now.',
          mid: V3(0, 0, 0),
          skip: 'still',
          range: 15,
          on: () => !s.held && !s.taking,
          move: (m) => m.set(s.x, 1.4, s.z),
          hit: () => {
            this.crowd.hold(s);
            S().held.push(s.id);
            this.after(1.2, () => this.mutter('pinned', W.pinned));
            this.save();
          },
        });
    return out;
  }
  // ---------------------------------------------------------------- the valves: they turn as long as she holds them, and stay on the number where she lets go
  protected holding(t: Thing, dt: number, first: boolean): void {
    if (!t.id.startsWith('valve_')) {
      if (first) this.sound.play('lever', { pos: t.pos().toArray() });
      if (t.id === 'switch') this.switchK = Math.min(0.5, (this.holdT / (t.hold ?? 1)) * 0.5);
      this.quake = Math.max(this.quake, 0.15);
      return;
    }
    const p = t.id.slice(6) as Pipe;
    if (first) {
      this.turnLoop?.stop(0.1);
      this.turnLoop = this.sound.loop('valve_turn', { pos: t.pos().toArray() });
      this.held.show('l', 0.5);
      this.held.show('r', 0.5);
    }
    this.held.show('l', 0.2);
    this.held.show('r', 0.2);
    const was = this.turnK[p];
    this.turnK[p] = (was + dt * 0.62) % 7;
    this.spin[p] += dt * 2.3;
    if (Math.floor(this.turnK[p] + 0.5) !== Math.floor(was + 0.5)) this.sound.play('valve_notch', { pos: t.pos().toArray() });
    this.turns += dt;
  }
  protected let(t: Thing): void {
    if (t.id.startsWith('valve_')) this.letGo(t.id.slice(6) as Pipe);
  }
  private letGo(p: Pipe): void {
    this.turnLoop?.stop(0.15);
    this.turnLoop = null;
    const v = Math.round(this.turnK[p]) % 7;
    if (this.S[p] !== v) {
      this.S[p] = v;
      this.save();
    }
  }
  private lever(): void {
    const S = this.S,
      L = this.floor,
      at = L.desk.at('at_lever').toArray();
    this.leverK = 0.001;
    this.sound.play('lever', { pos: at });
    this.held.show('l', 1);
    if (!S.red && !S.blue && !S.yellow) {
      this.after(0.6, () => this.say(W.noBridge));
      return;
    }
    if (PIPES.every((p) => S[p] === RIGHT[p])) {
      S.bridge = true;
      this.after(0.8, () => {
        this.sound.play('bridge_down', { pos: [0, 1, -15.5] });
        this.quake = 0.6;
      });
      this.after(5.6, () => {
        for (const g of L.gap) g.on = false;
        this.paths.rebuild(0, -16, 5);
        this.say(W.bridge);
        this.tess!.go(-1.7, -12.3);
        this.carl.go(1.35, -12.6);
        this.save();
      });
      return;
    }
    this.after(0.7, () => {
      this.sound.play('horn_wrong', { pos: [0, 5, -14] });
      this.darkT = 5;
      this.hurryT = 5;
      this.say(W.horn);
    });
  }
  // ---------------------------------------------------------------- the choice
  private decide(c: 'self' | 'carl' | 'break'): void {
    const S = this.S,
      L = this.floor,
      C = this.carl;
    if (S.choice) return;
    S.choice = c;
    this.save();
    this.ui.hush();
    this.crowd.enabled = c === 'break';
    if (c === 'self') {
      this.mode = 'lift';
      this.raise(false);
      this.player.put(0, -19.1, Math.PI);
      this.player.seat = 1;
      this.after(0.6, () => this.say(W.self));
      this.after(3, () => {
        this.bandK = 0.001;
      });
      this.open(8.5);
    } else if (c === 'carl') {
      C.go(0, -18.45);
      this.after(3, () => {
        C.way = [];
        C.pos.set(0, 0, -19.2);
        C.yaw = 0;
        C.pose = 'seated';
        this.say(W.carl);
      });
      this.after(5, () => {
        this.bandK = 0.001;
      });
      this.open(12.5);
    } else {
      this.switchK = 1;
      this.sound.play('switch_break', { pos: [3.7, 1.2, -12.2] });
      this.quake = 1;
      this.darkT = 60;
      this.hurryT = 60;
      L.effects.burst('spark', 40, V3(3.7, 1.5, -12), 2.4, 1);
      this.after(0.8, () => this.say(W.break));
      this.open(7);
    }
  }
  private open(t: number): void {
    this.after(t, () => {
      this.mode = 'lift';
      this.sound.play('conduit_on', { pos: [0, 2.5, -20.5] });
      this.quake = 1;
      this.floor.heartLamp.power = 40;
    });
    this.after(t + 2.4, () => this.ui.fade(1, 1.3));
    this.after(t + 4.4, () => {
      this.floor.heartLamp.power = 17;
      this.finish();
    });
  }
  private finish(): void {
    const c = this.S.choice;
    saveStory({ reached: 5, conduit: c });
    this.ending(
      { self: 'You sat in the chair', carl: 'You let Carl sit in the chair', break: 'You broke the machine' }[c || 'break'],
      ['End of Area 4', this.tally()],
      60,
      () => this.onEnd(),
    );
    this.onNext(this.state);
  }
  // ---------------------------------------------------------------- starting and resuming
  restore(s: State): void {
    this.again(s);
    const S = this.S,
      L = this.floor,
      T = this.tess!,
      C = this.carl;
    this.had = null;
    this.beatT = BEAT;
    this.darkT = this.hurryT = 0;
    this.player.seat = 0;
    this.helped = loadStory().father === 'sit';
    this.spoke = 0;
    this.turnLoop?.stop(0.1);
    this.turnLoop = null;
    for (const p of PIPES) this.turnK[p] = S[p];
    if (S.choice) S.choice = '';
    this.switchK = this.bandK = 0;
    this.leverK = 0;
    L.heartLamp.power = 17;
    this.crowd.reset(S.held);
    this.crowd.enabled = S.told;
    for (const t of L.tubes) {
      t.target = 1;
      t.level = 1;
    }
    L.heartLamp.target = 1;
    L.brick.cut.value = S.wall ? 1 : 0;
    L.brick.placed.enable(!S.wall);
    this.bridgeK = S.bridge ? 1 : 0;
    for (const g of L.gap) g.on = !S.bridge;
    C.pose = null;
    this.carried = true;
    if (S.bridge) {
      T.put(-1.7, -12.3, 0.4);
      C.put(1.35, -12.6, -0.4);
    } else if (S.told) {
      T.put(-5.6, -3.3, 1.4);
      C.put(-9.2, -3.2, 1.4);
    } else {
      T.put(-0.7, 1.5, 2.4);
      C.put(0.8, 2.0, 3.6);
    }
    this.gates(true);
    this.paths.rebuild();
    this.idle = this.sound.loop('core_idle', { pos: [0, 2, -20.5] });
    this.loops.push(this.idle);
    this.haven = L.havenAt(s.x, s.z);
    this.ui.goal(this.aimOf().text);
  }
  begin(s: State | null): void {
    const st = s ?? enterArea(4, null);
    this.restore(st);
    if (this.S.told || st.z < 0) {
      this.ui.fade(0, 1.4);
      return;
    }
    this.mode = 'lift';
    this.gates(false);
    this.lift.k = 0;
    this.torchOn = true;
    this.ui.fade(0, 1.8);
    this.sound.play('lift_arrive', { gain: 1 });
    this.after(0.8, () => {
      this.quake = 0.5;
    });
    this.after(2.6, () => {
      this.gates(true);
      this.sound.play('lift_doors', { pos: [0, 1.2, 0.1] });
      this.paths.rebuild(0, 0, 3);
      this.mode = 'walk';
      this.keep();
      this.say(W.arrive);
      this.after(3, () => {
        this.tess!.go(-5.6, -3.3);
      });
      this.after(4.4, () => {
        this.carl.go(-9.2, -3.2);
      });
    });
  }
  toMenu(): void {
    super.toMenu();
    this.crowd.enabled = false;
    this.turnLoop?.stop(0.1);
    this.turnLoop = null;
    this.player.seat = 0;
  }
  // ---------------------------------------------------------------- every frame
  protected dread(): { x: number; z: number }[] {
    return this.crowd.all;
  }
  protected danger(): number {
    return this.mode === 'walk' ? this.crowd.danger(this.player.pos) * 0.9 : 0;
  }
  protected bodies(): { x: number; z: number }[] {
    return [...super.bodies(), ...this.crowd.all];
  }
  protected locked(id: string): void {
    if (id.startsWith('still') && this.teach('shootStill'))
      this.ui.hint(this.input.usingPad ? 'RT' : 'Left mouse', 'A photo holds it for good', 7);
  }
  protected grasp(dt: number): THREE.Vector3 {
    const s = this.had;
    if (!s) return this.view.position.clone().add(this.player.forward());
    s.actor.update(dt);
    return s.placed.at('head');
  }
  protected live(dt: number): void {
    const P = this.player,
      S = this.S,
      L = this.floor;
    if (this.turnLoop && !this.holdBusy) this.letGo((this.onLever?.id.slice(6) as Pipe | undefined) ?? 'red');
    for (const p of PIPES) if (!this.holdBusy) this.turnK[p] = damp(this.turnK[p], S[p], 9, dt);
    /* The machine beats, and with every beat the light is gone. */ this.darkT -= dt;
    this.hurryT -= dt;
    if ((this.beatT -= dt) < 0) {
      this.beatT = BEAT - 2 + Math.random() * 4;
      this.sound.play('core_beat', { pos: [0, 2, -20.5] });
      this.after(0.55, () => {
        this.darkT = Math.max(this.darkT, DARK);
        this.quake = Math.max(this.quake, 0.18);
      });
      if (S.told && L.room(P.pos.x, P.pos.z) === 'hall') this.after(2, () => this.mutter('beat', W.beat));
    }
    if (this.mode !== 'walk') return;
    const e: Sight = {
      pos: this.view.position,
      dir: P.forward(),
      blind: this.finder.dark > 0.85,
      dark: this.darkT > 0,
      torch: this.torchOn && !this.finder.raised,
    };
    this.crowd.update(dt, e, S.told ? (this.hurryT > 0 ? 6 : 3) : 0, this.hurryT > 0);
    if (this.mode !== 'walk') return;
    if (!S.told && L.room(P.pos.x, P.pos.z) === 'cabin' && this.tess!.pos.z < -2) {
      this.once('toldcore', () => {
        this.say(W.told, () => {
          S.told = true;
          this.crowd.enabled = true;
          this.keep();
        });
      });
    }
    if (!S.told && !this.ui.busy && this.state.taught.includes('once:toldcore')) {
      S.told = true;
      this.crowd.enabled = true;
      this.keep();
    }
    if (S.told && !S.wall && this.close(12, -29.4, 3.6) && this.sees(13, 1.4, -29.4))
      this.once('brick4', () => {
        this.say(W.wall);
        this.hintCam();
      });
    if (S.told && L.room(P.pos.x, P.pos.z) === 'cast') this.mutter('dust', W.dust);
    if (S.bridge && this.spoke === 0 && P.pos.z < -15.4 && P.pos.z > -20 && Math.abs(P.pos.x) < 1.4) {
      this.spoke = 1;
      this.carl.go(1.3, -18.35);
      this.say(W.vorne, () =>
        this.say(W.choose, () => {
          this.spoke = 2;
        }),
      );
    }
  }
  protected parts(dt: number): void {
    for (const s of this.crowd.all) s.placed.root.visible = this.floor.inView(s.x, s.z);
    const L = this.floor,
      S = this.S,
      out = this.darkT > 0 ? 0 : 1;
    if (this.mode !== 'menu') {
      for (const t of L.tubes) t.target = out;
      L.heartLamp.target = out;
      L.mains.level = damp(L.mains.level, out, 9, dt);
    }
    const swell = 0.75 + 0.25 * Math.sin(this.time * 1.7);
    L.heartGlow.color.setRGB(
      2.6 * L.heartLamp.level * swell + 0.12,
      1.1 * L.heartLamp.level * swell + 0.03,
      0.3 * L.heartLamp.level * swell,
    );
    for (const [i, v] of [
      [1, 0.21],
      [2, -0.34],
      [3, 0.5],
    ] as const)
      L.heart.node(`ring_${i}`).rotation.y += dt * v * (0.3 + L.heartLamp.level);
    for (const p of PIPES) {
      const V = L.valves[p];
      V.node('wheel').rotation.z = -this.spin[p];
      V.node('needle').rotation.z = -0.6 * Math.min(6.4, this.turnK[p]);
    }
    PIPES.forEach((p, i) => {
      L.desk.node(`needle_${i}`).rotation.z = -0.6 * this.turnK[p];
      this.lampK[i]!.color.setRGB(
        ...((S[p] === 0 ? [0.08, 0.05, 0.03] : S.bridge ? [0.3, 2.4, 0.6] : [2.4, 1.2, 0.2]) as [number, number, number]),
      );
    });
    if (this.leverK > 0) {
      this.leverK += dt;
      if (this.leverK > 2.4 && !S.bridge) this.leverK = 0;
    }
    L.desk.node('bridge_lever').rotation.x = 0.9 * smooth(0, 0.4, this.leverK) * (S.bridge ? 1 : smooth(2.4, 1.4, this.leverK));
    if (S.bridge && this.bridgeK < 1 && (this.leverK > 0.8 || this.leverK === 0))
      this.bridgeK = Math.min(1, this.bridgeK + dt / 4.75);
    L.bridge.node('span').rotation.x = 1.31 * (1 - smooth(0, 1, this.bridgeK));
    if (this.bandK > 0) this.bandK = Math.min(1, this.bandK + dt * 0.7);
    const b = L.chair.node('band');
    b.userData['y'] ??= b.position.y;
    b.position.y = (b.userData['y'] as number) - 0.25 * smooth(0, 1, this.bandK);
    L.chair.node('strap_lap').visible = this.carl.pose === 'seated' || S.choice === 'self';
    L.pitGlow.color.setRGB(
      1.5 * L.heartLamp.level * swell + 0.06,
      0.6 * L.heartLamp.level * swell + 0.02,
      0.16 * L.heartLamp.level * swell,
    );
    for (const o of L.rotors) o.rotation.x += dt * 7 * L.heartLamp.level;
    L.switch_.node('lever').rotation.x = 1.2 * this.switchK;
    if (!S.choice && !this.holdBusy) this.switchK = damp(this.switchK, 0, 8, dt);
    this.switchLamp.color.setRGB(...((S.choice === 'break' ? [0.05, 0.05, 0.05] : [2.4, 0.3, 0.1]) as [number, number, number]));
    this.idle?.setGain(clamp(L.heartLamp.level, 0.2, 1), 0.3);
  }
}
