import * as THREE from 'three';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Room, Sound, Theme } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Screen } from '../ui/screen';
import { Echo, KEEPER, type Scene } from '../world/echo';
import { LAYER, setLayer, type Models } from '../world/models';
import { Actor } from './actor';
import type { Album } from './album';
import { ECHO as W, ending, keeper } from './deepscript';
import type { Subject, Thing } from './play';
import { enterArea, loadStory, saveStory, type EchoState, type State, type Story } from './state';
import { Under, V3 } from './under';

const PI = Math.PI,
  HP = PI / 2,
  PATH = 31.5,
  ROUNDS = 5;
type End = Exclude<EchoState['end'], ''>;
/** Area 5, The Echo: a corridor that begins where it ends, and an old man who kept everything. */
export class Last extends Under {
  protected readonly filmAt = 'on the trolley, and on the desk';
  protected readonly theme2: Theme = 'echo';
  readonly floor: Echo;
  private story: Story = loadStory();
  private found = false;
  private misses = 0;
  private closing = false;
  private dimK = 1;
  private dbl: Actor;
  private dblS = 0;
  private dad: Actor;
  private crew: Actor[] = [];
  private wind: LoopHandle | null = null;
  private tick2: LoopHandle | null = null;
  private fire: LoopHandle | null = null;
  private kits = { films: [] as string[], doors: [] as string[], notes: [] as string[] };
  /** the Archivist */ private arch: Actor;
  private A = {
    x: KEEPER.x,
    z: KEEPER.z,
    yaw: 0,
    v: 0,
    mode: 'sit' as 'sit' | 'rise' | 'hunt' | 'shy' | 'gone',
    t: 0,
    rage: 0,
    size: 1,
    step: 0,
  };
  private saidAll = false;
  private endT = -1;
  private open_ = 0;
  constructor(models: Models, view: THREE.PerspectiveCamera, pic: Picture, sound: Sound, input: Input, ui: Screen, album: Album) {
    const L = new Echo(models);
    super(
      L,
      view,
      pic,
      sound,
      input,
      ui,
      album,
      { x0: -9, z0: -22, w: 108, h: 104, cell: 0.25, r: 0.29, tall: 1.9 },
      { lift: false, tess: false },
    );
    this.floor = L;
    const act = (p: { root: THREE.Object3D; clips: readonly THREE.AnimationClip[] }, clip: string): Actor => {
      const a = new Actor(p.root, p.clips);
      a.play(clip);
      a.update(Math.random() * 3);
      return a;
    };
    this.dbl = act(L.double, 'walk');
    this.dad = act(L.father, 'sit');
    this.arch = act(L.archivist, 'sit');
    const idle: Record<Scene['id'], string> = { cell: 'stand', father: 'sit', conduit: 'seated', tess: 'idle' };
    for (const s of L.scenes) {
      this.crew.push(act(s.truth, idle[s.id]));
      if (s.lie) this.crew.push(act(s.lie, 'p0'));
    }
    this.crew.push(act(L.vorne, 'sit'), act(L.helen, 'idle'));
    for (const w of L.crowd) this.crew.push(act(w, w.root.name === 'wraith' ? 'drift' : 'p1'));
    this.things = this.makeThings();
    this.subjects = this.makeSubjects();
  }
  private get S(): EchoState {
    return this.state.echo;
  }
  protected get kit(): { films: string[]; doors: string[]; notes: string[] } {
    return this.kits;
  }
  protected people(): Record<string, () => THREE.Vector3> {
    const L = this.floor,
      up = (o: THREE.Object3D, y: number) => () => o.getWorldPosition(V3(0, 0, 0)).add(V3(0, y, 0));
    return { 'The Archivist': up(L.archivist.root, 2.4), Vorne: up(L.vorne.root, 1.2), Helen: up(L.helen.root, 1.2) };
  }
  protected where(): Room {
    return this.S.plain ? 'white' : this.level.room(this.player.pos.x, this.player.pos.z) === 'home' ? 'office' : 'corridor';
  }
  private get done(): boolean {
    return this.S.lies.length >= 2;
  }
  aimOf(): { text: string; at: THREE.Vector3 } {
    const S = this.S;
    if (!S.plain)
      return S.round >= ROUNDS
        ? { text: 'Open the door', at: V3(0, 1.3, 0.1) }
        : { text: 'Find a way out', at: V3(14.1, 1.3, -19.5) };
    if (this.done) return { text: this.saidAll ? 'Decide' : 'Go to the desk', at: V3(0, 1.2, -91) };
    if (!this.state.taught.includes('once:accuse')) return { text: 'Walk to the desk', at: V3(0, 1.6, -90) };
    const next =
      this.floor.scenes.find((s) => !this.state.taught.includes(`once:tell_${s.id}`)) ??
      this.floor.scenes.find((s) => S.untrue.includes(s.id) && !S.lies.includes(s.id));
    return {
      text: `Show him what is not true (${S.lies.length} of 2)`,
      at: next && !this.state.taught.includes(`once:tell_${next.id}`) ? next.mid : V3(0, 1.4, -82),
    };
  }
  // ---------------------------------------------------------------- things to use
  private makeThings(): Thing[] {
    const L = this.floor,
      S = (): EchoState => this.S,
      thing = this.thing.bind(this),
      t: Thing[] = [];
    const din = L.door('in'),
      out = L.door('out'),
      home = L.door('home');
    t.push(
      this.doorThing(din, {
        use: () => {
          if (S().round >= ROUNDS) this.white();
          else this.openDoor(din, 'echo_door');
        },
      }),
      this.doorThing(out, { shut: () => (this.closing ? null : 'Open the door'), use: () => this.openDoor(out, 'echo_door') }),
      this.doorThing(home, {
        shut: () => (S().round === 3 ? 'Open the door' : 'Try the door'),
        use: () => {
          if (S().round === 3) this.openDoor(home, 'door_wood');
          else {
            this.sound.play('door_locked', { pos: home.mid.toArray() });
          }
        },
      }),
    );
    t.push(this.film('hall', -1.15, 0.86, -15.6, 0.4, true), this.film('desk', -0.42, 0.81, -91.62, 0.2, true));
    for (const f of t.slice(-2)) f.skip = f.id === 'film_hall' ? 'trolley' : 'archive_desk';
    const free = (): boolean => S().plain && this.saidAll && !S().end;
    t.push(
      thing(
        'gate',
        2.2,
        this.T(L.gate.node('leaf'), 0.01),
        () => (!S().plain || S().end ? null : free() ? 'Walk out of the door' : 'Try the door'),
        () => {
          if (free()) this.finish('leave');
          else this.mutter('gate', W.gate);
        },
        { skip: 'gate' },
      ),
      thing(
        'burn',
        2.6,
        this.T(L.matches.root, 0.05),
        () => (free() ? 'Light a match, and burn the archive' : null),
        () => this.finish('burn'),
        { hold: 2, skip: 'archive_desk' },
      ),
      thing(
        'stay',
        2.6,
        this.T(L.free.root, 0.02),
        () => (free() ? 'Sit down in his chair' : null),
        () => this.finish('stay'),
        { hold: 2, skip: 'archive_desk' },
      ),
    );
    t.push(
      thing(
        'carry',
        2.3,
        [{ solid: true, obj: L.helen.root, box: new THREE.Box3(V3(-0.28, 0, -0.25), V3(0.28, 1.34, 0.25)) }],
        () => (free() && this.canCarry ? 'Take her hand' : null),
        () => this.finish('carry'),
        { hold: 2 },
      ),
    );
    return t;
  }
  private get canCarry(): boolean {
    return this.story.cell === 'release' || this.story.father === 'hand';
  }
  private makeSubjects(): Subject[] {
    const L = this.floor,
      S = (): EchoState => this.S,
      out: Subject[] = [];
    const skip = ['clock_tall', 'chair_wood', 'wall', 'home_table', 'cell'];
    L.wrong.forEach((w, i) =>
      out.push({
        id: `wrong${i}`,
        text: W.found[i]!,
        mid: w.mid,
        skip: skip[i]!,
        range: i === 4 ? 14 : 7,
        on: () => !S().plain && S().round === i && !this.found,
        ...(i === 4 ? { move: (m: THREE.Vector3) => m.copy(L.double.root.position).setY(1.4) } : {}),
        hit: () => this.right(i),
      }),
    );
    /* What is as it always was. A photo of it sends her back to the beginning. */ const same: [
      string,
      THREE.Vector3,
      string,
      (() => boolean)?,
    ][] = [
      ['notice', V3(1.45, 1.5, -8.2), 'wall'],
      ['calendar', V3(-1.45, 1.6, -5.2), 'wall'],
      ['phone', V3(1.4, 1.45, -2.4), 'wall'],
      ['doll', V3(1.25, 0.25, -17.5), 'doll'],
      ['chairs', V3(7.4, 0.7, -18.55), 'wheelchair'],
      ['art_a', V3(3.1, 1.35, -20.95), 'wall'],
      ['art_b', V3(6.3, 1.45, -20.95), 'wall'],
      ['art_c', V3(9.4, 1.3, -20.95), 'wall'],
      ['clock', L.wrong[0]!.mid, 'clock_tall', () => S().round !== 0],
      ['chair', L.wrong[1]!.mid, 'chair_wood', () => S().round !== 1],
      ['family', L.wrong[2]!.mid, 'wall', () => S().round !== 2],
    ];
    for (const [id, mid, sk, on] of same)
      out.push({
        id: `same_${id}`,
        text: 'This was always here.',
        mid,
        skip: sk,
        range: 3.6,
        on: () => !S().plain && S().round < ROUNDS && !this.found && (on?.() ?? true),
        hit: () => this.wrongShot(),
      });
    for (const s of L.scenes)
      out.push({
        id: `scene_${s.id}`,
        text: 'As it really was.',
        mid: s.mid,
        skip: { cell: 'cell', father: 'table_two', conduit: 'conduit_chair', tess: 'ward_bed' }[s.id],
        range: 9,
        on: () =>
          S().plain &&
          !this.done &&
          !S().lies.includes(s.id) &&
          this.state.taught.includes(`once:tell_${s.id}`) &&
          (S().untrue.includes(s.id) || !this.state.taught.includes(`once:true_${s.id}`)),
        hit: () => this.judge(s),
      });
    out.push({
      id: 'keeper',
      text: 'He does not like to be looked at.',
      mid: V3(0, 0, 0),
      skip: 'archive_desk',
      range: 16,
      on: () => S().plain && (this.A.mode === 'hunt' || this.A.mode === 'rise'),
      move: (m) => m.set(this.A.x, 2.3 * this.A.size, this.A.z),
      hit: () => {
        this.A.mode = 'shy';
        this.A.t = 9;
        this.A.rage = 0;
        this.arch.play('stand', { fade: 0.3 });
        this.sound.play('archivist_paper', { pos: [this.A.x, 2, this.A.z] });
      },
    });
    return out;
  }
  // ---------------------------------------------------------------- the corridor
  private right(i: number): void {
    const w = this.floor.wrong[i]!;
    this.found = true;
    this.sound.play('echo_right', { pos: w.mid.toArray() });
    this.sound.play('vanish', { pos: w.mid.toArray(), gain: 0.6 });
    this.walls.push({ from: w.cut!, to: 1, rate: 0.8 });
    if (w.camera) setLayer(w.camera.root, LAYER.both);
    if (i === 0) {
      this.tick2?.stop(0.1);
      this.tick2 = null;
    }
    if (i === 3)
      this.after(1.6, () => {
        this.floor.kitchen.target = 0;
      });
  }
  private wrongShot(): void {
    this.raise(false);
    this.after(0.5, () => {
      this.sound.play('echo_wrong');
      this.quake = 0.7;
      this.dimK = 0;
    });
    this.after(1.1, () => {
      this.shutAll();
      this.player.put(0, 1.7, PI);
      this.setRound();
    });
    this.after(1.9, () => {
      this.dimK = 1;
      this.say(W.wrong);
    });
  }
  private shutAll(): void {
    for (const d of this.floor.doors.values()) {
      d.to = 0;
      d.open = 0;
      d.shut.on = true;
      d.ajar.on = false;
    }
    this.kits.doors = [];
    this.closing = false;
  }
  /** Puts the wrong thing of this round into the corridor. */
  private setRound(): void {
    const L = this.floor,
      r = this.S.round;
    this.found = false;
    for (let i = 0; i < 5; i++) L.setWrong(i, !this.S.plain && i === r);
    this.dblS = 0;
    this.tick2?.stop(0.1);
    this.tick2 = null;
    if (r === 0 && !this.S.plain) {
      this.tick2 = this.sound.loop('clock_tall_tick', { pos: [1.2, 1.3, -5.4] });
      this.loops.push(this.tick2);
    }
    this.dimK = 1;
    this.dad.play('sit', { fade: 0 });
  }
  /** She has gone through the last door, and it is the first one. */
  private through(): void {
    const P = this.player,
      x = -(P.pos.z + 19.5),
      z = P.pos.x - 14.2 + 0.2,
      S = this.S;
    P.pos.x = x;
    P.pos.z = z;
    P.yaw -= HP;
    const vx = P.vx;
    P.vx = -P.vz;
    P.vz = vx;
    this.shutAll();
    this.sound.play('echo_turn', { gain: 0.8 });
    this.quake = 0.5;
    this.dimK = 0;
    this.after(0.35, () => {
      this.dimK = 1;
    });
    if (this.found) {
      S.round++;
      this.misses = 0;
      this.setRound();
      this.keep();
      this.after(1.2, () => {
        if (S.round === 1) this.once('again', () => this.say([...W.again, ...W.rounds[1]!]));
        else this.say(W.rounds[S.round] ?? []);
      });
    } else {
      this.misses++;
      this.setRound();
      this.after(1.2, () => {
        if (this.misses === 1 && S.round === 0) this.say(W.again);
        else this.say(W.missed);
        if (this.misses >= 2) this.after(3, () => this.hintCam('Compare what you see with what the camera sees'));
      });
    }
  }
  /** Behind the door is no corridor any more. */
  private white(): void {
    const din = this.floor.door('in');
    this.sound.play('echo_door', { pos: din.mid.toArray() });
    din.to = 1;
    din.shut.on = false;
    this.mode = 'lift';
    this.raise(false);
    this.after(0.5, () => this.pale(1, 1.4));
    this.after(2.2, () => {
      const S = this.S;
      S.plain = true;
      const ids = ['cell', 'father', 'conduit', 'tess'],
        a = Math.floor(Math.random() * 4),
        b = (a + 1 + Math.floor(Math.random() * 3)) % 4;
      S.untrue = [ids[a]!, ids[b]!];
      this.setPlace();
      this.player.put(0, -62.2, 0);
      this.player.yaw = PI;
      this.keep();
      this.mode = 'walk';
      this.pale(0, 2.2);
      this.after(2, () => this.say(W.plain));
    });
  }
  private pale(to: number, sec: number): void {
    const f = document.getElementById('fade')!;
    if (to) f.style.background = '#b4bac2';
    this.ui.fade(to, sec);
    if (!to)
      this.after(sec + 0.1, () => {
        f.style.background = '';
      });
  }
  // ---------------------------------------------------------------- the white plain
  private there(id: Scene['id']): boolean {
    const s = this.story;
    return id === 'cell'
      ? (s.cell || 'walk') === 'walk'
      : id === 'father'
        ? s.father !== 'photo'
        : id === 'conduit'
          ? s.conduit === 'carl'
          : true;
  }
  /** What he says about a scene: what was, or what he would like it to have been. */
  private told(s: Scene): string {
    const T = W.tell,
      st = this.story,
      lie = this.S.untrue.includes(s.id),
      was = this.there(s.id);
    switch (s.id) {
      case 'cell':
        return lie ? (was ? T.cell.release : T.cell.walk) : T.cell[st.cell || 'walk'];
      case 'father':
        return lie ? (was ? T.nobody : T.dead) : T.father[st.father || 'past'];
      case 'conduit':
        return lie ? (was ? T.never : T.always) : T.conduit[st.conduit || 'break'];
      default:
        return lie ? T.tess.no : T.tess.yes;
    }
  }
  private setPlace(): void {
    const L = this.floor,
      S = this.S,
      on = S.plain;
    L.setOutside(on);
    for (const s of L.scenes) L.setScene(s, this.there(s.id), S.untrue.includes(s.id) && !S.lies.includes(s.id), on);
    L.archCut.value = this.done ? 1 : 0;
    L.archivist.root.visible = on && !this.done;
    L.vorne.root.visible = on && this.done;
    L.free.root.visible = this.done;
    L.free.enable(this.done);
    L.helen.root.visible = on && this.done && this.canCarry;
    L.candle.haven.on = on;
    L.candle.lamp.target = on ? 1 : 0;
    for (const w of L.crowd) w.root.visible = false;
    if (on) {
      this.torchOn = false;
      for (const t of L.tubes) {
        t.target = 0;
      }
      this.wind ??= this.sound.loop('white_wind', { gain: 0 });
      this.wind.setGain(1, 3);
      this.loops.push(this.wind);
    }
  }
  private judge(s: Scene): void {
    const S = this.S,
      L = this.floor,
      A = this.A,
      at = s.mid.toArray();
    if (S.untrue.includes(s.id)) {
      S.lies.push(s.id);
      this.sound.play('vanish', { pos: at });
      this.walls.push({ from: s.cut, to: s.lie || !this.there(s.id) ? 1 : 0, rate: 0.8 });
      if (s.lie) setLayer(s.truth.root, LAYER.both);
      else if (this.there(s.id)) {
        setLayer(s.truth.root, LAYER.both);
        this.sound.play('appear', { pos: at, gain: 0.7 });
      }
      this.save();
      const n = S.lies.length;
      A.rage = 0;
      this.arch.play('roar', { once: true, fade: 0.2 });
      this.after(0.3, () => {
        this.sound.play('archivist_roar', { pos: [A.x, 2.4, A.z] });
        this.quake = 0.6;
        for (let i = 0; i < 24; i++)
          L.effects.add(
            'powder',
            A.x + (Math.random() - 0.5) * 1.6,
            1 + Math.random() * 2,
            A.z + (Math.random() - 0.5) * 1.6,
            0,
            0.5,
            0,
            0.6,
          );
      });
      this.after(0.9, () => this.say(n === 1 ? W.took[0]! : [...W.took[1]!, ...W.shown]));
      if (n === 1) {
        A.mode = 'rise';
        A.t = -1;
        this.after(1.7, () => {
          if (A.mode === 'rise') this.arch.play('rise', { once: true, fade: 0.3 });
          A.t = 2.4;
        });
      } else {
        A.mode = 'gone';
        this.after(5, () => this.fall());
      }
    } else {
      this.once(`true_${s.id}`, () => {});
      this.after(0.8, () => this.say(W.falseShot));
      if (A.mode === 'sit' || A.mode === 'shy') {
        A.mode = 'rise';
        A.t = 2.4;
        this.arch.play('rise', { once: true, fade: 0.3 });
      }
      A.rage = 9;
    }
  }
  /** What is left when nothing is filed any more: an old man on a kitchen chair. */
  private fall(): void {
    const L = this.floor;
    this.walls.push({ from: L.archCut, to: 1, rate: 0.45 });
    this.sound.play('archivist_paper', { pos: [this.A.x, 2, this.A.z] });
    for (let i = 0; i < 40; i++)
      L.effects.add(
        'powder',
        this.A.x + (Math.random() - 0.5) * 2,
        Math.random() * 3,
        this.A.z + (Math.random() - 0.5) * 2,
        0,
        0.4,
        0,
        0.8,
      );
    this.after(2.4, () => {
      L.archivist.root.visible = false;
      L.vorne.root.visible = true;
      L.free.root.visible = true;
      L.free.enable(true);
      L.helen.root.visible = this.canCarry;
      this.keep();
    });
  }
  // ---------------------------------------------------------------- the five endings
  private finish(kind: End): void {
    const S = this.S,
      L = this.floor,
      st = this.story,
      P = this.player;
    if (S.end) return;
    S.end = kind;
    this.raise(false);
    this.ui.hush();
    this.ui.clearHint();
    this.endT = 0;
    let wait = 7;
    const real = kind === 'burn' && st.drawings >= 3 && st.conduit !== 'carl' ? ('morning' as const) : kind;
    if (kind === 'burn') {
      this.sound.play('match_strike', { pos: [0.7, 1, -91.5] });
      this.held.show('l', 1.6);
      this.held.show('r', 1.6);
      this.after(1.8, () => {
        this.fire = this.sound.loop('fire_archive', { pos: [0, 1, -93], gain: 0 });
        this.fire.setGain(1, 3);
        this.loops.push(this.fire);
      });
      wait = 11;
    } else this.mode = 'lift';
    if (kind === 'leave') {
      this.sound.play('door_wood', { pos: [0, 1, -60.2] });
      this.after(3.2, () => this.pale(1, 2));
      wait = 5.4;
    }
    if (kind === 'stay') {
      this.sound.play('bed_creak', { pos: [0, 0.5, -93.4], gain: 0.5 });
      P.put(0, -93.35, 0);
      P.seat = 1;
      L.vorne.root.visible = false;
      wait = 7.5;
    }
    if (kind === 'carry') {
      L.helen.root.visible = true;
      this.held.show('r', 5);
      this.after(1.5, () => {
        for (const w of L.crowd) w.root.visible = true;
        this.sound.play('appear', { pos: [0, 1.4, -87], gain: 0.8 });
      });
      wait = 6.5;
    }
    this.after(wait - 1.6, () => {
      if (kind !== 'leave') this.ui.fade(1, 1.5);
    });
    const seen = [...new Set([...st.endings, real])];
    saveStory({ endings: seen });
    this.after(wait, () => {
      document.getElementById('fade')!.style.background = '';
      this.ui.fade(1, 0);
      const e = ending(real, { conduit: st.conduit, father: st.father, cell: st.cell, drawings: st.drawings });
      this.ending(e.title, [...e.lines, this.tally(), `You have seen ${seen.length} of 5 endings`], 30, () => this.onEnd());
      this.music(false);
      this.sound.play('ending');
    });
  }
  // ---------------------------------------------------------------- starting and resuming
  restore(s: State): void {
    this.kits = { films: [], doors: [], notes: [] };
    this.wind = null;
    this.fire = null;
    this.tick2 = null;
    this.again(s);
    const S = this.S,
      L = this.floor;
    this.story = loadStory();
    this.misses = 0;
    this.closing = false;
    this.endT = -1;
    this.open_ = 0;
    S.end = '';
    this.player.seat = 0;
    L.burning = 0;
    this.saidAll = false;
    if (S.plain && S.untrue.length < 2) S.untrue = ['cell', 'tess'];
    for (const t of L.tubes) {
      t.target = S.plain ? 0 : 1;
      t.level = t.target;
    }
    this.shutAll();
    this.setRound();
    this.setPlace();
    const A = this.A;
    Object.assign(A, { x: KEEPER.x, z: KEEPER.z, yaw: 0, v: 0, mode: this.done ? 'gone' : 'sit', t: 0, rage: 0, step: 0 });
    A.size = S.lies.length ? 0.8 : 1;
    L.archivist.root.scale.setScalar(A.size);
    this.arch.play('sit', { fade: 0 });
    if (!S.plain) this.player.put(0, 1.7, S.round === 0 ? 0 : PI);
    if (S.lies.length === 1) {
      A.mode = 'shy';
      A.t = 12;
      this.arch.play('sit', { fade: 0 });
    }
    this.paths.rebuild();
    this.haven = L.havenAt(s.x, s.z);
    this.ui.goal(this.aimOf().text);
  }
  begin(s: State | null): void {
    const st = s ?? enterArea(5, null);
    this.restore(st);
    document.getElementById('fade')!.style.background = '';
    this.ui.fade(0, 2);
    if (!this.S.plain) {
      this.keep();
      if (this.S.round === 0) this.after(2, () => this.say([...W.first, ...W.rounds[0]!]));
    }
  }
  toMenu(): void {
    super.toMenu();
    this.floor.setOutside(false);
    this.floor.leave();
    this.wind = this.fire = this.tick2 = null;
    this.player.seat = 0;
    document.getElementById('fade')!.style.background = '';
  }
  // ---------------------------------------------------------------- every frame
  protected dread(): { x: number; z: number }[] {
    return [];
  }
  protected danger(): number {
    const P = this.player.pos,
      A = this.A;
    if (this.S.plain)
      return A.mode === 'hunt' && !this.haven ? clamp(1.1 - (Math.hypot(P.x - A.x, P.z - A.z) - 2) / 14, 0, 1) : 0;
    return this.S.round === 4 && !this.found
      ? clamp(1.2 - Math.hypot(P.x - this.floor.double.root.position.x, P.z - this.floor.double.root.position.z) / 5, 0, 0.8)
      : 0;
  }
  protected bodies(): { x: number; z: number }[] {
    return this.S.plain
      ? this.A.mode === 'gone'
        ? []
        : [this.A]
      : this.S.round === 4 && !this.found
        ? [this.floor.double.root.position]
        : [];
  }
  protected grasp(dt: number): THREE.Vector3 {
    const L = this.floor;
    if (this.S.plain) {
      this.arch.update(dt);
      return L.archivist.at('head');
    }
    this.dbl.update(dt);
    return L.double.at('head');
  }
  protected live(dt: number): void {
    const P = this.player,
      S = this.S,
      L = this.floor;
    if (this.endT >= 0) {
      this.close_(dt);
      return;
    }
    if (S.plain) {
      this.plain(dt);
      return;
    }
    /* Both doors shut behind her, and then the place is another one. */ const out = L.door('out');
    if (P.pos.x > 14.75 && out.to && !this.closing) {
      this.closing = true;
      out.to = 0;
      this.sound.play('echo_door', { pos: out.mid.toArray() });
    }
    if (this.closing && out.open < 0.02 && P.pos.x > 14.3) this.through();
    if (S.round === 4 && !this.found) this.ahead(dt);
    if (
      S.round === 3 &&
      !this.found &&
      this.level.room(P.pos.x, P.pos.z) === 'home' &&
      this.close(L.father.root.position.x, L.father.root.position.z, 2.6)
    )
      this.once('dadlooks', () => {
        this.dad.play('look_up', { once: true, fade: 0.3 });
      });
    this.dad.update(dt);
  }
  /** Her double walks in front of her, always the same few metres. It turns round when she comes too near. */
  private ahead(dt: number): void {
    const P = this.player.pos,
      D = this.floor.double.root,
      me = P.x > 1.5 ? 19.5 + P.x : clamp(-P.z, 0, 19.5),
      was = this.dblS;
    this.dblS = Math.min(PATH, Math.max(was, me + 5.2, 6));
    const go = clamp(this.dblS - was, 0, dt * 3.4);
    this.dblS = was < 6 ? Math.max(6, was) : was + go;
    const s = this.dblS,
      corner = smooth(18.6, 20.2, s);
    D.position.set(s < 19.5 ? 0 : s - 19.5, 0, s < 19.5 ? -s : -19.5);
    const near = Math.hypot(P.x - D.position.x, P.z - D.position.z);
    D.rotation.y = PI - corner * HP;
    this.dbl.play(go > dt * 0.3 ? 'walk' : 'stand', { fade: 0.25 });
    if (go > dt * 0.3) this.dbl.rate(clamp(go / dt / 1.4, 0.6, 2));
    this.dbl.update(dt);
    if (near < 1.5 && me > 3) {
      D.rotation.y = Math.atan2(P.x - D.position.x, P.z - D.position.z);
      this.caught('It had your face.', 1.1);
    }
  }
  private plain(dt: number): void {
    const P = this.player.pos,
      L = this.floor,
      A = this.A;
    if (this.done) {
      if (L.vorne.root.visible && !this.saidAll && this.close(1, -90.5, 5) && !this.ui.busy) {
        this.once('manbusy', () => {});
        if (!this.manTalk) {
          this.manTalk = true;
          this.say(W.man, () => {
            this.saidAll = true;
            if (this.canCarry) this.after(1, () => this.say(W.helen));
          });
        }
      }
      return;
    }
    this.manTalk = false;
    if (P.z < -72 && !this.ui.busy)
      this.once('accuse', () => {
        this.arch.play('point', { once: true, fade: 0.4 });
        this.after(1.4, () => {
          if (A.mode === 'sit') this.arch.play('sit', { fade: 0.4 });
        });
        this.say([...W.sees, ...W.accuse], () => this.hintCam('The camera knows what is true'));
      });
    if (this.state.taught.includes('once:accuse') && !this.ui.busy)
      for (const s of L.scenes)
        if (
          this.close(s.mid.x, s.mid.z, 4.6) &&
          s.mid.clone().sub(this.view.position).normalize().dot(this.player.forward()) > 0.7
        )
          this.once(`tell_${s.id}`, () => this.say([keeper(this.told(s))]));
    /* He walks. He is slow, and he does not stop, unless he is looked at through the camera or she stands in warm light. */
    A.t -= dt;
    A.rage -= dt;
    const dx = P.x - A.x,
      dz = P.z - A.z,
      d = Math.hypot(dx, dz) || 1,
      safe = this.haven !== null;
    if (A.mode === 'rise' && A.t > 0 && A.t < 0.1) A.mode = 'hunt';
    if (A.mode === 'shy' && A.t < 0) {
      A.mode = 'rise';
      A.t = 2.4;
      this.arch.play(this.arch.current === 'sit' ? 'rise' : 'stand', { once: this.arch.current === 'sit', fade: 0.3 });
    }
    if (A.mode === 'hunt') {
      const v = safe && d < 4 ? 0 : A.rage > 0 ? 3.1 : 1.35;
      A.v = damp(A.v, v, 2, dt);
      if (A.v > 0.15) this.arch.play('walk', { rate: A.v / 1.25 / A.size, fade: 0.4 });
      else this.arch.play('stand', { fade: 0.4 });
      const to = { x: A.x + (dx / d) * A.v * dt, z: A.z + (dz / d) * A.v * dt };
      L.solids.push(to, 0.55, 0.3, 2.6);
      A.x = to.x;
      A.z = to.z;
      A.step += A.v * dt;
      if (A.step > 1) {
        A.step = 0;
        this.sound.play('archivist_step', { pos: [A.x, 0.2, A.z] });
        if (d < 9) this.quake = Math.max(this.quake, 0.25 * (1 - d / 9));
      }
      if (!safe && d < 1.75 * A.size + 0.25) {
        this.arch.play('take', { once: true, fade: 0.12 });
        this.sound.play('archivist_take', { pos: [A.x, 2, A.z] });
        this.near = 0.5;
        this.caught(W.rise, 1.15);
        return;
      }
      if (safe && d < 4 && A.t < -8) {
        A.mode = 'shy';
        A.t = 10;
      }
    }
    if (A.mode !== 'hunt' || !safe) {
      if (A.mode === 'hunt') A.t = 0;
    }
    if (A.mode !== 'sit' && A.mode !== 'shy') A.yaw += wrapAngle(Math.atan2(dx, dz) - A.yaw) * Math.min(1, dt * 2.4);
  }
  private manTalk = false;
  /** The last seconds, still inside the picture. */
  private close_(dt: number): void {
    const t = (this.endT += dt),
      L = this.floor,
      P = this.player,
      k = this.S.end;
    if (k === 'burn') {
      L.burning = smooth(1.8, 9, t);
      if (t > 1.8)
        for (let i = 0; i < 2; i++) {
          const x = (Math.random() - 0.5) * 9,
            z = -92.4 + (Math.random() - 0.5) * 1.2;
          L.effects.add('spark', x, 1, z, (Math.random() - 0.5) * 0.6, 1.4 + Math.random() * 1.8, 0, 0.3);
          if (Math.random() < 0.5) L.effects.add('soot', x, 1.3, z, 0, 0.8, 0, 0.5);
        }
    }
    if (k === 'leave') {
      this.open_ = smooth(0, 1.8, t);
      if (t > 1.6) {
        P.yaw += wrapAngle(0 - P.yaw) * Math.min(1, dt * 3);
        P.pos.x = damp(P.pos.x, 0, 2, dt);
        P.pos.z = Math.min(-59, P.pos.z + dt * 1.2);
      }
    }
    if (k === 'stay') {
      P.yaw = Math.sin(t * 0.3) * 0.12;
      P.pitch = damp(P.pitch, -0.12, 1, dt);
    }
    if (k === 'carry' && t > 1) {
      const w = Math.atan2(-(0 - P.pos.x), -(-88 - P.pos.z));
      P.yaw += wrapAngle(w - P.yaw) * Math.min(1, dt * 1.4);
      P.pitch = damp(P.pitch, 0, 2, dt);
    }
  }
  protected parts(dt: number): void {
    const L = this.floor,
      S = this.S,
      A = this.A;
    if (this.mode === 'menu') return;
    if (!S.plain) {
      const lit = this.dimK * [1, 1, 0.9, 0.62, 0.42, 1][S.round]!;
      for (const t of L.tubes) t.target = lit;
      L.mains.level = damp(L.mains.level, lit, 12, dt);
      if (S.round >= ROUNDS) for (const t of L.tubes) if (t.room !== 'vest_a') t.target = 0;
      L.clock.node('pendulum').rotation.z = 0;
      L.clockWrong.node('pendulum').rotation.z = Math.sin(this.time * PI) * 0.09;
      return;
    }
    if (this.mode !== 'caught') this.arch.update(dt);
    for (const a of this.crew) if (a.root.visible) a.update(dt);
    if (L.vorne.root.visible) {
      const v = this.crew.find((c) => c.root === L.vorne.root)!;
      v.play(this.ui.speaking?.who === 'vorne' ? 'talk' : 'sit', { fade: 0.4 });
    }
    A.size = damp(A.size, S.lies.length ? 0.8 : 1, 0.8, dt);
    const r = L.archivist.root;
    r.position.set(A.x, A.mode === 'sit' ? -0.14 * A.size : damp(r.position.y, 0, 3, dt), A.z);
    r.rotation.y = A.yaw;
    r.scale.setScalar(A.size);
    L.gate.node('leaf').rotation.y = 1.5 * this.open_;
    const g = 0.7 + 0.12 * Math.sin(this.time * 0.8) + this.open_ * 1.6;
    L.gateLight.color.setRGB(g * 1.1, g * 0.95, g * 0.75);
  }
}
