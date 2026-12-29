import * as THREE from 'three';
import { clamp, damp, smooth } from '../rng';
import type { LoopHandle, Room, Sound, Theme } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Screen } from '../ui/screen';
import { LAYER, setLayer, type Cut, type Models } from '../world/models';
import { SPOTS, Wards } from '../world/wards';
import type { Album } from './album';
import { maren, WARDS as W } from './deepscript';
import { Mate } from './mate';
import type { Subject, Thing } from './play';
import { enterArea, saveStory, type State, type WardsState } from './state';
import { Under, V3 } from './under';
import { Haunt, type Eye, type Wraith } from './wraith';

const LAMP = V3(0.95, 0, -1.35),
  CODE = '7312',
  CROWD = 5,
  CARL = V3(1.4, 0, -43.4);
/** Area 3, The Wards: a voice behind three doors, three files, a man who has been dead for eleven years, and the way back in the light of one lantern. */
export class Ward extends Under {
  protected readonly filmAt = "at the nurses' station";
  protected readonly theme2: Theme = 'wards';
  readonly haunt: Haunt;
  readonly floor: Wards;
  readonly carl: Mate;
  private had: Wraith | null = null;
  private typed = '';
  private lampK: THREE.MeshBasicMaterial;
  private pumpK: THREE.MeshBasicMaterial;
  private wrongT = 0;
  private keyK: number[] = new Array<number>(10).fill(0);
  private sheetK = 0;
  private boltK = [0, 0, 0];
  private dim = 1;
  private called = 0;
  private tvT = 0;
  private tvOn: LoopHandle | null = null;
  private crowdT = 5;
  private backT = 0;
  private sheet: THREE.Object3D;
  onNext: (s: State) => void = () => {};
  constructor(models: Models, view: THREE.PerspectiveCamera, pic: Picture, sound: Sound, input: Input, ui: Screen, album: Album) {
    const L = new Wards(models);
    super(
      L,
      view,
      pic,
      sound,
      input,
      ui,
      album,
      { x0: -20, z0: -46, w: 165, h: 197, cell: 0.25, r: 0.29, tall: 1.9 },
      { lift: true, tess: true },
    );
    this.floor = L;
    this.haunt = new Haunt(L, sound, 1 + CROWD, SPOTS, ['tess', 'helen']);
    this.carl = new Mate('Carl', L.carl, this.paths, { idle: 'idle', walk: 'walk', talk: 'talk', pace: 0.88 });
    this.mates.push(this.carl);
    this.lampK = L.glow(L.door('private').placed.node('lamp'));
    this.pumpK = L.glow(L.pump.node('lamp'));
    this.sheet = L.shape.node('sheet');
    const H = this.haunt;
    H.onCatch = (w) => {
      this.had = w;
      this.caught(this.S.opened.length && w === H.all[1] && !this.S.tess ? W.bad : 'You looked for too long.', 1.35);
    };
    H.onAway = () => {
      this.mutter('moves', W.moves);
      if (this.teach('look')) this.after(3, () => ui.hint('Look away', 'It stands still when nobody looks at it', 9));
    };
    H.onCall = (w) => {
      sound.play('wraith_call', { pos: [w.x, 1.5, w.z], gain: 0.7 });
      if (!this.ui.busy) {
        const c = W.calls[Math.floor(Math.random() * W.calls.length)]!;
        this.ui.say({ ...c, name: w.face === 'helen' ? 'Somebody' : c.name, pos: [w.x, 1.5, w.z] });
      }
    };
    this.things = this.makeThings();
    this.subjects = this.makeSubjects();
  }
  private get S(): WardsState {
    return this.state.wards;
  }
  protected get kit(): WardsState {
    return this.state.wards;
  }
  protected people(): Record<string, () => THREE.Vector3> {
    const L = this.floor,
      up = (o: THREE.Object3D, y: number) => () => o.getWorldPosition(V3(0, 0, 0)).add(V3(0, y, 0));
    return {
      Tess: up(this.tess!.placed.root, 1.5),
      Carl: up(L.carl.root, 1.4),
      'Your father': up(L.father.root, 1.2),
      "Vorne's tape": up(L.recorder.root, 0.1),
      'Tess, cell 1': () => V3(-14.4, 1.5, -13.7),
      'Tess, cell 2': () => V3(-14.4, 1.5, -17.3),
      'Tess, cell 3': () => V3(-14.4, 1.5, -20.9),
    };
  }
  protected where(): Room {
    const p = this.player.pos,
      r = this.level.room(p.x, p.z);
    return r === 'lift'
      ? 'lift'
      : r === 'chapel'
        ? 'chapel'
        : ['south', 'west', 'east', 'north', 'entry', 'dorm', 'day'].includes(r)
          ? 'ward'
          : r === 'bath' || r === 'treat'
            ? 'lab'
            : 'office';
  }
  // ---------------------------------------------------------------- what to do now
  aimOf(): { text: string; at: THREE.Vector3 } {
    const S = this.S,
      L = this.floor,
      all = S.file3 && S.file7 && S.file12;
    if (!S.met) return { text: 'Find Tess', at: V3(-1.4, 1.4, -9.2) };
    if (!S.tess) {
      if (!this.state.taught.includes('once:cells')) return { text: 'Find Tess', at: V3(-13.6, 1.4, -17.3) };
      if (!S.keys) return { text: 'Find the keys to the cells', at: V3(15, 1.4, -18.4) };
      return { text: 'Find out which cell Tess is in', at: V3(-13.6, 1.4, -17.3) };
    }
    if (!S.code) {
      if (!S.book) return { text: "Open Vorne's room", at: V3(15, 1.2, -21.3) };
      if (!all) {
        const n = [S.file3, S.file7, S.file12].filter(Boolean).length,
          at = !S.file3 ? V3(-5.4, 1.4, -10.3) : !S.file12 ? V3(11, 1.4, -28) : V3(-14.1, 1.4, -29.6);
        return { text: `Find the files of the three who did not wake up (${n} of 3)`, at };
      }
      return { text: "Open Vorne's room", at: V3(0, 1.4, -36) };
    }
    if (!S.carl) return { text: 'Look after the man in the bed', at: L.pump.at('switch') };
    const t = this.tess!.pos;
    return { text: S.lead ? 'Bring them to the lift. Stay in the light' : 'Wait for Tess', at: V3(t.x, 1.3, t.z) };
  }
  // ---------------------------------------------------------------- things to use
  private makeThings(): Thing[] {
    const L = this.floor,
      S = (): WardsState => this.S,
      thing = this.thing.bind(this);
    const t: Thing[] = [];
    for (const d of L.doors.values()) if (d.kind === 'leaf') t.push(this.doorThing(d));
    for (const n of [1, 2, 3]) {
      const i = n - 1,
        d = L.door(`cell_${n}`);
      t.push(
        thing(
          `cell_${n}`,
          2.1,
          this.T(d.leaf, 0.01),
          () =>
            d.to || this.turning || S().tess
              ? null
              : !this.state.taught.includes('once:cells') || !S().asked.includes(i)
                ? 'Knock'
                : S().keys
                  ? 'Open this cell'
                  : 'Try the door',
          () => this.cell(i),
          { skip: `door_cell_${n}` },
        ),
      );
    }
    t.push(
      this.film('nurse', 18.84, 1.056, -17.36, 0.3, true),
      this.film('day', 0.95, 0.12, -19.35, 0.5),
      this.film('study', -3.55, 0.762, -40.55, 1.1),
      this.film('records', 16.2, 0.762, -16.35, 0.4),
    );
    t.push(
      this.paper('book', L.book, "Read the nurse's book", W.book, {
        first: () => {
          S().book = true;
        },
      }),
      this.paper('memo', L.memo, 'Read the note', W.memo),
      this.paper('visitors', L.visitors, "Read the visitors' list", [
        {
          who: 'system',
          name: "Visitors' list",
          text: 'October 1987. Reedish, wife, once. Marsh, aunt, once. Cole, daughter, every evening.',
        },
        maren('I had forgotten that they wrote it down.'),
      ]),
      thing(
        'board',
        3,
        [this.target(L.board.root, 0)],
        () => (this.kit.notes.includes('board') ? null : 'Look at the board'),
        () => {
          this.kit.notes.push('board');
          this.say(W.board);
          this.save();
        },
      ),
    );
    t.push(
      thing(
        'keys',
        2.1,
        this.T(L.keys.root, 0.03),
        () => (S().keys ? null : 'Take the keys'),
        () => {
          S().keys = true;
          L.keys.root.visible = false;
          this.sound.play('keys_ring', { pos: L.keys.root.position.toArray() });
          this.held.show('l', 1);
          this.say(W.keys);
          this.save();
          this.haunt.enabled = true;
        },
      ),
    );
    const file = (
      n: '3' | '7' | '12',
      k: 'file3' | 'file7' | 'file12',
      on: () => boolean,
      lines: typeof W.file3 | typeof W.file7 | typeof W.file12,
      first?: () => void,
    ): Thing =>
      thing(
        k,
        2.1,
        this.T(L.files[n].root, 0.02),
        () => (on() ? (S()[k] ? 'Read the file again' : 'Read the patient file') : null),
        () => {
          const f = !S()[k];
          S()[k] = true;
          this.sound.play('file_open', { pos: L.files[n].root.position.toArray() });
          this.ui.hush();
          this.say(lines, f ? first : undefined);
          if (f) {
            this.save();
            this.dinnerTime();
          }
        },
        { skip: n === '3' ? 'ward_bed_shape' : 'chair_wood' },
      );
    t.push(
      file(
        '3',
        'file3',
        () => true,
        W.file3,
        () => this.uncover(),
      ),
      file('7', 'file7', () => S().shown, W.file7),
      file('12', 'file12', () => true, W.file12),
    );
    for (const [id, c] of L.candles)
      t.push(
        thing(
          `candle_${id}`,
          2,
          this.T(c.placed.root, 0.04),
          () => (S().candles.includes(id) ? null : 'Light the candle'),
          () => {
            S().candles.push(id);
            c.lamp.target = 1;
            c.haven.on = true;
            this.sound.play('candle_light', { pos: c.lamp.pos.toArray() });
            this.held.show('l', 1.2);
            this.keep();
          },
          { hold: 0.9, skip: 'chair_wood' },
        ),
      );
    const lock = L.door('private').placed;
    for (let k = 0; k < 10; k++)
      t.push(
        thing(
          `key_${k}`,
          1.7,
          [{ ...this.target(lock.node(`key_${k}`), 0.004), solid: true }],
          () => (S().code || !this.lit ? null : `Press ${k}   ${(this.typed + '____').slice(0, 4).split('').join(' ')}`),
          () => this.press(k),
          { skip: 'code_door' },
        ),
      );
    t.push(
      thing(
        'private',
        2.1,
        this.T(L.door('private').leaf, 0.01),
        () => (S().code ? null : 'Try the door'),
        () => {
          this.sound.play('door_locked', { pos: [0, 1.1, -36] });
          this.say(W.code);
        },
        { skip: 'door_private' },
      ),
    );
    t.push(
      thing(
        'sit',
        2,
        this.T(L.mine.root, 0.01),
        () => (this.talkable ? 'Sit down with him' : null),
        () => this.choose('sit'),
        { hold: 1, skip: 'chair_wood' },
      ),
      thing(
        'hand',
        2,
        [{ obj: L.father.node('hand_r'), box: new THREE.Box3(V3(-0.13, -0.13, -0.13), V3(0.13, 0.16, 0.13)), solid: true }],
        () => (this.talkable ? 'Take his hand' : null),
        () => this.choose('hand'),
        { hold: 1, skip: 'table_two' },
      ),
    );
    t.push(
      thing(
        'tape',
        2,
        this.T(L.recorder.root, 0.02),
        () => (this.kit.notes.includes('tape') ? null : 'Play the tape'),
        () => {
          this.kit.notes.push('tape');
          this.sound.play('tape_click', { pos: L.recorder.root.position.toArray() });
          this.say(W.tape);
          this.save();
        },
      ),
      thing(
        'pump',
        2,
        this.T(L.pump.root, 0.02),
        () => (S().carl ? null : 'Hold to switch off the pump'),
        () => this.wake(),
        { hold: 1.6, skip: 'drip_pump' },
      ),
    );
    t.push(
      thing(
        'tess',
        2.4,
        [{ solid: true, obj: this.tess!.placed.root, box: new THREE.Box3(V3(-0.32, 0, -0.3), V3(0.32, 1.76, 0.3)) }],
        () => (S().tess && !S().carl && !this.ui.busy && this.tess!.there ? 'Ask Tess' : null),
        () => {
          const all = S().file3 && S().file7 && S().file12;
          this.say([all ? W.help.door : W.help.wait]);
        },
      ),
    );
    return t;
  }
  private makeSubjects(): Subject[] {
    const L = this.floor,
      S = (): WardsState => this.S,
      brick = L.brick;
    const out: Subject[] = [
      {
        id: 'brick',
        text: 'There was a door all the time.',
        mid: V3(11, 1.3, -28),
        skip: 'brick',
        range: 9,
        on: () => !S().wall,
        hit: () => {
          S().wall = true;
          brick.placed.enable(false);
          this.walls.push({ from: brick.cut, to: 1, rate: 0.8 });
          this.sound.play('vanish', { pos: [11, 1.3, -28] });
          this.paths.rebuild(11, -28, 3);
          this.save();
        },
      },
      {
        id: 'file7',
        text: 'A file that nobody should find.',
        mid: L.files['7'].root.position.clone(),
        skip: 'chair_wood',
        range: 6,
        on: () => !S().shown,
        hit: () => {
          S().shown = true;
          setLayer(L.files['7'].root, LAYER.both);
          this.sound.play('appear', { pos: L.files['7'].root.position.toArray(), gain: 0.7 });
          this.after(1.2, () => this.say(W.hidden));
          this.save();
        },
      },
      {
        id: 'father',
        text: 'An empty chair.',
        mid: V3(0, 1.15, -24.42),
        skip: 'table_two',
        range: 7,
        on: () => this.talkable,
        hit: () => this.choose('photo'),
      },
    ];
    this.haunt.all.forEach((w, i) =>
      out.push({
        id: `echo${i}`,
        text: 'Nobody.',
        mid: V3(0, 0, 0),
        skip: 'mold',
        range: 16,
        on: () => w.state === 'stand' || w.state === 'edge',
        move: (m) => m.set(w.x, 1.45, w.z),
        hit: () => {
          this.haunt.burn(w);
          if (i === 0 && !S().met)
            this.after(1.4, () => {
              this.say(W.nobody);
              this.meet();
            });
        },
      }),
    );
    return out;
  }
  /** Near enough to the lock to press buttons. */
  private get lit(): boolean {
    return this.close(0.95, -36, 1.8);
  }
  private meet(): void {
    if (this.S.met) return;
    this.S.met = true;
    this.save();
    this.haunt.enabled = true;
  }
  // ---------------------------------------------------------------- the three cells
  private cell(i: number): void {
    const S = this.S,
      n = i + 1,
      d = this.floor.door(`cell_${n}`),
      at = d.mid.toArray();
    this.once('cells', () => {});
    if (!S.asked.includes(i)) {
      S.asked.push(i);
      this.sound.play('cell_knock', { pos: at });
      this.after(1.7, () => {
        const bad = [0, 1, 2].filter((k) => k !== S.real);
        this.say([W.ask, i === S.real ? W.right(n) : W.wrong(n, bad.indexOf(i))]);
      });
      this.save();
      return;
    }
    if (!S.keys) {
      this.sound.play('door_locked', { pos: at });
      this.say(W.locked);
      return;
    }
    this.turnKey(this.floor.key, d.placed.at('at_lock'), V3(1, 0, 0), () => {
      this.boltK[i] = 0.001;
      this.sound.play('cell_bolt', { pos: at });
      this.after(0.7, () => {
        d.to = 1;
        d.shut.on = false;
        if (!S.opened.includes(i)) S.opened.push(i);
        this.sound.play('cell_open', { pos: at });
        this.paths.rebuild(-14.1, d.mid.z, 2);
        if (i === S.real) this.freed(d.mid.z);
        else {
          const w = this.haunt.all[1]!;
          w.stand(-17.6, d.mid.z + 0.9, 'tess', this.player.pos);
          w.unseen = -20;
          this.sound.play('wraith_call', { pos: [w.x, 1.5, w.z] });
          this.save();
        }
      });
    });
  }
  private freed(z: number): void {
    const S = this.S,
      T = this.tess!;
    T.placed.root.visible = true;
    T.put(-15.6, z, Math.PI / 2);
    S.tess = true;
    for (const w of this.haunt.all) w.off();
    this.save();
    this.after(1, () => {
      T.go(-13.2, z);
      this.say(W.out);
    });
  }
  /** The sheet falls flat. Nobody was under it. */
  private uncover(): void {
    this.sheetK = 0.001;
    this.sound.play('sheet_pull', { pos: [-4.6, 0.8, -20] });
    this.after(1.1, () => this.say(W.sheet));
  }
  // ---------------------------------------------------------------- the lock with the ten buttons
  private press(k: number): void {
    this.keyK[k] = 1;
    this.typed += k;
    const at = this.floor.door('private').placed.at('at_lock').toArray();
    this.sound.play('code_key', { pos: at });
    if (this.typed.length < 4) return;
    const ok = this.typed === CODE;
    this.after(0.35, () => {
      this.typed = '';
    });
    if (ok) {
      this.S.code = true;
      const d = this.floor.door('private');
      this.after(0.6, () => {
        this.openDoor(d, 'code_open');
        this.floor.study.lamp.target = 1;
        this.floor.study.haven.on = true;
        this.save();
      });
      this.after(5, () => this.mutter('carl', W.carlSleeps));
    } else {
      this.wrongT = 1.4;
      this.sound.play('code_wrong', { pos: at });
      this.after(0.8, () => {
        if (!this.ui.busy) this.say(W.codeBad);
        const w = this.haunt.all[0]!;
        if (w.state === 'off') w.stand(this.player.pos.x > 0 ? -6.6 : 6.6, -34.5, 'tess', this.player.pos);
      });
    }
  }
  // ---------------------------------------------------------------- the man at the table
  private get talkable(): boolean {
    return !this.S.father && this.called === 2 && !this.ui.busy;
  }
  /** When she knows all three names, somebody lights a candle in the chapel. */
  private dinnerTime(): void {
    const S = this.S;
    if (!(S.file3 && S.file7 && S.file12) || S.father || this.floor.father.root.visible) return;
    this.floor.father.root.visible = true;
    this.floor.dinner.lamp.target = 1;
    this.floor.dinner.haven.on = true;
  }
  private choose(c: 'sit' | 'hand' | 'photo'): void {
    const S = this.S,
      L = this.floor,
      A = this.dad;
    if (S.father) return;
    S.father = c;
    this.ui.hush();
    this.save();
    const gone = (t: number): void =>
      this.after(t, () => {
        L.dinner.lamp.target = 0;
        this.after(0.45, () => {
          L.father.root.visible = false;
        });
        this.after(0.8, () => {
          L.dinner.lamp.target = 1;
        });
        this.sound.play('vanish', { pos: [0, 1.2, -24.4], gain: 0.5 });
      });
    if (c === 'sit') {
      this.sound.play('bed_creak', { pos: [0, 0.5, -26], gain: 0.5 });
      A.play('talk', { fade: 0.4 });
      this.say(W.sit, () => {
        A.play('sit', { fade: 0.4 });
      });
    } else if (c === 'hand') {
      A.play('hand', { once: true, fade: 0.3 });
      this.held.show('r', 2.4);
      this.after(1.5, () => {
        this.say([W.hand[0]!]);
      });
      gone(4.2);
      this.after(6.4, () => this.say([W.hand[1]!]));
    } else {
      A.play('look_up', { once: true, fade: 0.2 });
      this.after(0.7, () => this.say(W.photo));
      gone(4.4);
    }
  }
  private get dad(): Mate['actor'] {
    return (this.dadActor ??= new Mate('Your father', this.floor.father, this.paths, {
      idle: 'sit',
      walk: 'sit',
      talk: 'talk',
      pace: 1,
    }).actor);
  }
  private dadActor: Mate['actor'] | null = null;
  // ---------------------------------------------------------------- Carl, and the way back
  private wake(): void {
    const S = this.S,
      L = this.floor,
      T = this.tess!,
      C = this.carl;
    S.carl = true;
    this.sound.play('pump_off', { pos: L.pump.root.position.toArray() });
    for (const l of this.loops) l.stop(0.2);
    this.loops = [];
    this.haunt.clear();
    this.haunt.enabled = false;
    this.save();
    this.after(1.6, () => {
      C.pose = 'wake';
      C.actor.play('wake', { once: true, fade: 0.3 });
      this.sound.play('bed_creak', { pos: [1.4, 0.8, -43] });
    });
    this.after(4.8, () => this.say(W.wake));
    this.after(8, () => {
      if (!this.sees(T.pos.x, 1.2, T.pos.z, 1.2)) T.put(-7, -34.5, 1.5);
      T.go(0, -38.6);
      this.carried = true;
    });
    this.after(12.5, () => {
      const on = L.tubes.map((t) => t.target);
      for (const l of L.lamps) if (l !== this.lantern!.lamp) l.target = 0;
      this.sound.play('sparks', { pos: [0, 2.6, -41] });
      this.after(0.5, () => {
        C.pose = null;
        C.put(0.35, -42.0, Math.PI);
      });
      this.after(1, () => {
        L.tubes.forEach((t, i) => {
          t.target = on[i]!;
        });
        L.study.lamp.target = 1;
      });
      this.after(1.6, () => this.say(W.fetch, () => this.startWalk()));
    });
  }
  private startWalk(): void {
    this.S.lead = true;
    this.trail = [];
    this.carl.go(this.tess!.pos.x, this.tess!.pos.z);
    this.keep();
    this.tess!.go(-0.55, 1.75);
    this.after(5, () => {
      this.sound.play('lamps_die');
      this.floor.tubes
        .map((t) => ({ t, d: t.pos.distanceTo(this.tess!.pos) }))
        .sort((a, b) => b.d - a.d)
        .forEach(({ t }, i) =>
          this.after(i * 0.12, () => {
            t.target = 0;
          }),
        );
      this.after(2, () => {
        this.say(W.lamps);
        this.crowdOn = true;
      });
    });
  }
  private crowdOn = false;
  private trail: [number, number][] = [];
  protected mateSpeed(m: Mate): number {
    const S = this.S,
      P = this.player.pos;
    if (!S.lead) return m === this.tess ? 2.1 : 1;
    if (m === this.carl) return 1.75;
    const far = Math.hypot(P.x - m.pos.x, P.z - m.pos.z),
      c = Math.hypot(this.carl.pos.x - m.pos.x, this.carl.pos.z - m.pos.z);
    return far > 3.6 && P.z < m.pos.z + 40 ? 0 : c > 3.4 ? 0 : 1.45;
  }
  /** All of them stand at the edge of the light. They come nearer when she looks, because the light gets smaller. */
  private walkBack(dt: number, e: Eye): void {
    const T = this.tess!,
      C = this.carl,
      N = this.lantern!;
    this.crowdT -= dt;
    this.backT -= dt;
    /* Carl walks where Tess has walked, a step behind her. */ const last = this.trail[this.trail.length - 1];
    if (!last || Math.hypot(T.pos.x - last[0], T.pos.z - last[1]) > 0.3) this.trail.push([T.pos.x, T.pos.z]);
    while (this.trail[0] && Math.hypot(T.pos.x - this.trail[0][0], T.pos.z - this.trail[0][1]) > 1.3)
      C.way.push(this.trail.shift()!);
    if (T.pos.z > -0.4 && C.there) C.go(0.6, 1.95);
    const all = this.haunt.all.slice(1);
    let gaze = 0;
    if (this.crowdOn && T.pos.z < -1.2)
      all.forEach((w, i) => {
        if (w.state === 'burnt' || w.state === 'held') {
          w.t -= dt;
          w.place(dt);
          if (w.state === 'burnt' && w.t < 20) w.off();
          return;
        }
        w.ang += dt * (0.1 + 0.05 * i) * (i % 2 ? 1 : -1);
        const a = w.ang + (i * 6.283) / CROWD,
          R = N.haven.r + 0.65,
          x = N.haven.x + Math.sin(a) * R,
          z = N.haven.z + Math.cos(a) * R,
          ok = this.paths.isOpen(x, z) && this.level.solids.clear(N.haven.x, 1.3, N.haven.z, x, 1.3, z, 'mold');
        if (!ok) {
          if (w.here && Math.hypot(w.x - x, w.z - z) > 1.6) w.off();
          return;
        }
        if (w.state === 'off') {
          if (this.haunt.gaze({ x, z } as Wraith, e) > 0.1) return;
          w.stand(x, z, 'helen', N.haven, 'edge');
          w.reveal();
          for (const c of w.cuts) c.value = 1;
          w.actor.play('call', { fade: 0.3 });
        }
        const k = 1 - Math.exp(-2.2 * dt);
        w.x += (x - w.x) * k;
        w.z += (z - w.z) * k;
        w.yaw = Math.atan2(e.pos.x - w.x, e.pos.z - w.z);
        w.place(dt);
        gaze = Math.max(gaze, this.haunt.gaze(w, e));
      });
    else for (const w of all) if (w.state === 'edge') w.off();
    this.dim = clamp(this.dim + (gaze > 0.45 ? -0.3 : 0.4) * dt, 0.5, 1);
    if (this.dim < 0.72 && this.backT < 0) {
      this.backT = 14;
      this.say(W.shrink);
    }
    if (this.crowdOn && this.crowdT < 0 && !this.ui.busy) {
      this.crowdT = 3.5 + Math.random() * 3;
      const w = all.filter((k) => k.state === 'edge')[Math.floor(Math.random() * CROWD)];
      if (w) this.ui.say({ ...W.crowd[Math.floor(Math.random() * W.crowd.length)]!, pos: [w.x, 1.5, w.z] });
    }
    const p = this.player.pos,
      out = Math.hypot(p.x - N.haven.x, p.z - N.haven.z);
    if (this.crowdOn && out > N.haven.r + 0.25) {
      if (this.backT < 0) {
        this.backT = 6;
        this.say(W.back);
      }
      for (const w of all)
        if (w.state === 'edge') {
          const dx = p.x - w.x,
            dz = p.z - w.z,
            d = Math.hypot(dx, dz) || 1;
          w.x += (dx / d) * dt * 3.4;
          w.z += (dz / d) * dt * 3.4;
          if (d < 1.05) {
            this.haunt.take(w, e);
            return;
          }
        }
    }
    if (this.mode === 'walk' && T.pos.z > 0.6 && C.pos.z > 0.4 && p.z > 0.5 && Math.abs(p.x) < 1.15) this.goDown();
  }
  private goDown(): void {
    this.mode = 'lift';
    this.raise(false);
    this.ui.clearHint();
    this.gates(false);
    this.sound.play('lift_doors', { pos: [0, 1.2, 0.1] });
    for (const w of this.haunt.all) w.off();
    if (!this.S.father) this.S.father = 'past';
    this.after(1.2, () => this.say(W.down));
    this.after(2, () => {
      const h = this.sound.loop('lift_run', { gain: 0 });
      h.setGain(0.7, 1.5);
      this.after(6.5, () => {
        this.ui.fade(1, 2.2);
        this.after(2.6, () => {
          h.stop(1.5);
          this.finish();
        });
      });
    });
  }
  private finish(): void {
    const f = this.S.father;
    saveStory({ reached: 4, father: f });
    this.ending(
      { sit: 'You sat down with him', hand: 'You took his hand', photo: 'You let him go', past: 'You walked past him' }[
        f || 'past'
      ],
      ['End of Area 3', this.tally()],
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
      C = this.carl,
      on = !S.lead;
    this.haunt.clear();
    this.haunt.enabled = S.met && !S.carl;
    this.haunt.ease = S.father === 'hand' ? 0.6 : 1;
    this.had = null;
    this.typed = '';
    this.dim = 1;
    this.crowdOn = false;
    this.called = S.father ? 2 : 0;
    this.tvT = 0;
    this.tvOn = null;
    this.sheetK = S.file3 ? 1 : 0;
    this.dadActor?.play('sit', { fade: 0 });
    for (const t of L.tubes) {
      t.target = on ? 1 : 0;
      t.level = t.target;
    }
    L.nurse.lamp.target = 1;
    L.nurse.haven.on = true;
    L.study.lamp.target = S.code ? 1 : 0;
    L.study.haven.on = S.code;
    for (const [id, c] of L.candles) {
      c.haven.on = S.candles.includes(id);
      c.lamp.target = c.haven.on ? 1 : 0;
    }
    for (const i of [0, 1, 2]) {
      const d = L.door(`cell_${i + 1}`),
        o = S.opened.includes(i);
      d.to = d.open = o ? 1 : 0;
      d.shut.on = !o;
      this.boltK[i] = o ? 1 : 0;
    }
    const pd = L.door('private');
    pd.to = pd.open = S.code ? 1 : 0;
    pd.shut.on = !S.code;
    L.keys.root.visible = !S.keys;
    setLayer(L.files['7'].root, S.shown ? LAYER.both : LAYER.finder);
    L.brick.cut.value = S.wall ? 1 : 0;
    L.brick.placed.enable(!S.wall);
    L.father.root.visible = false;
    L.dinner.lamp.target = 0;
    L.dinner.haven.on = false;
    if (S.father === 'sit') {
      L.father.root.visible = !S.lead;
      L.dinner.lamp.target = S.lead ? 0 : 1;
    } else if (S.father === '') this.dinnerTime();
    T.placed.root.visible = true;
    this.carried = S.tess;
    const lan = this.lantern!.placed.root;
    if (!S.tess) {
      T.placed.root.visible = false;
      lan.position.set(LAMP.x, 0, LAMP.z);
      lan.rotation.set(0, 0.4, 0);
    } else T.put(LAMP.x, LAMP.z + 0.45, 2.6);
    if (S.carl) {
      C.pose = null;
      C.put(s.x + 0.9, s.z, 0);
      T.put(s.x - 0.7, s.z, 0);
      const p = { x: s.x, z: s.z };
      for (const m of [T, C]) {
        const q = { x: m.pos.x, z: m.pos.z };
        this.level.solids.push(q, 0.35, 0.4, 1.7);
        if (!this.paths.isOpen(q.x, q.z)) {
          q.x = p.x;
          q.z = p.z;
        }
        m.pos.set(q.x, 0, q.z);
      }
      S.lead = false;
      this.after(1.5, () => this.startWalk());
    } else {
      C.pose = 'lie';
      C.put(CARL.x, CARL.z, 0);
    }
    this.gates(true);
    this.paths.rebuild();
    this.lantern!.lamp.target = 1;
    if (!S.carl) this.loops.push(this.sound.loop('pump_beep', { pos: L.pump.root.position.toArray() }));
    this.haven = L.havenAt(s.x, s.z);
    this.ui.goal(this.aimOf().text);
  }
  begin(s: State | null): void {
    const st = s ?? enterArea(3, null);
    this.restore(st);
    if (this.S.met || st.z < 0) {
      this.ui.fade(0, 1.4);
      return;
    }
    /* The lamp in the lift goes out. When it is back, she is alone. */ const T = this.tess!,
      lan = this.lantern!;
    this.mode = 'lift';
    this.gates(false);
    this.lift.k = 0;
    this.torchOn = false;
    T.placed.root.visible = true;
    this.carried = true;
    T.put(-0.65, 0.9, 1.1);
    this.ui.fade(0, 1.8);
    const h = this.sound.loop('lift_run', { gain: 0.5 });
    this.after(1.2, () => this.say(W.ride));
    this.after(7, () => {
      h.stop(0.4);
      this.sound.play('lift_arrive', { gain: 0.9 });
      this.quake = 0.6;
      lan.lamp.target = 0;
      this.ui.hush();
    });
    this.after(7.9, () => {
      T.placed.root.visible = false;
      this.carried = false;
      lan.placed.root.position.set(LAMP.x, 0, LAMP.z);
      lan.placed.root.rotation.set(0, 0.4, 0);
    });
    this.after(9, () => {
      this.torchOn = true;
      this.held.show('l', 1);
      this.sound.play('lever', { gain: 0.25, rate: 1.9 });
    });
    this.after(10, () => {
      this.say(W.gone);
      this.gates(true);
      this.sound.play('lift_doors', { pos: [0, 1.2, 0.1] });
      lan.lamp.target = 1;
      this.paths.rebuild(0, 0, 3);
      this.mode = 'walk';
      this.keep();
      this.haunt.all[0]!.stand(-1.5, -9.3, 'tess', { x: 0, z: 1 });
      this.haunt.all[0]!.unseen = -60;
    });
  }
  protected cutting(): Cut[] {
    return this.haunt.cuts;
  }
  toMenu(): void {
    super.toMenu();
    this.haunt.clear();
  }
  // ---------------------------------------------------------------- every frame
  protected dread(): { x: number; z: number }[] {
    return this.haunt.all.filter((w) => w.state === 'stand');
  }
  protected danger(): number {
    return this.S.lead ? clamp((1 - this.dim) * 1.6, 0, 1) : this.haunt.danger(this.player.pos);
  }
  protected bodies(): { x: number; z: number }[] {
    return [...super.bodies(), ...this.haunt.all.filter((w) => w.here)];
  }
  protected locked(id: string): void {
    if (id.startsWith('echo') && this.teach('shootEcho'))
      this.ui.hint(this.input.usingPad ? 'RT' : 'Left mouse', 'A photo burns the face off it', 7);
  }
  protected grasp(dt: number): THREE.Vector3 {
    const w = this.had;
    if (!w) return this.view.position.clone().add(this.player.forward());
    w.place(dt);
    const h = w.body.at('head');
    return h;
  }
  protected live(dt: number): void {
    const P = this.player.pos,
      S = this.S,
      L = this.floor,
      e: Eye = { pos: this.view.position, dir: this.player.forward(), blind: this.finder.dark > 0.9 };
    if (this.mode !== 'walk') return;
    if (S.lead) {
      this.walkBack(dt, e);
      return;
    }
    this.haunt.update(dt, e, S.met ? 1 : 1);
    if (this.mode !== 'walk') return;
    /* She goes back for her lantern, and takes it from the floor. */ if (
      S.tess &&
      !this.carried &&
      this.tess!.there &&
      !this.ui.busy
    ) {
      const T = this.tess!;
      if (Math.hypot(T.pos.x - LAMP.x, T.pos.z - LAMP.z) < 0.9) {
        this.carried = true;
        this.sound.play('pickup', { pos: [LAMP.x, 0.4, LAMP.z] });
      } else T.go(LAMP.x, LAMP.z + 0.45);
    }
    const first = this.haunt.all[0]!;
    if (!S.met) {
      if (this.close(LAMP.x, LAMP.z, 2)) this.mutter('lantern', W.lantern);
      if (first.state === 'stand' && first.looked > 0.8 && Math.hypot(first.x - P.x, first.z - P.z) < 6)
        this.mutter('face', W.stories);
      if (Math.abs(P.x) > 5 || P.z < -8.4) this.meet();
    }
    if (P.x < -10.8 && P.z < -11.5 && P.z > -23 && !S.tess) this.mutter('cells', W.cells);
    if (L.room(P.x, P.z) === 'helen') this.mutter('helen', W.helen);
    if (!S.wall && this.close(11.5, -28, 3) && this.sees(11, 1.4, -28))
      this.once('brick', () => {
        this.say(W.brick);
        this.hintCam();
      });
    if (!S.shown && L.room(P.x, P.z) === 'helen' && this.close(-15.2, -31.9, 2.4))
      this.once('chair7', () => this.hintCam('An empty chair. Look through the camera'));
    /* The television wakes up when somebody sits down, or passes. */ if (
      L.room(P.x, P.z) === 'day' &&
      P.z < -13 &&
      this.tvT === 0
    ) {
      this.tvT = 14;
      this.tvOn = this.sound.loop('tv_noise', { pos: [5.4, 1.1, -20.6] });
      this.loops.push(this.tvOn);
    }
    if (this.tvT > 0 && (this.tvT -= dt) <= 0) {
      this.tvT = -1;
      this.tvOn?.stop(0.1);
      this.sound.play('tape_click', { pos: [5.4, 1.1, -20.6] });
    }
    if (this.floor.father.root.visible && !S.father) {
      const near = this.close(0, -33, 7) || L.room(P.x, P.z) === 'chapel';
      if (this.called === 0 && near && !this.ui.busy) {
        this.called = 1;
        this.say(W.dinner, () => this.say(W.no));
      }
      if (this.called === 1 && this.close(0, -25.3, 2) && !this.ui.busy) {
        this.dad.play('look_up', { once: true, fade: 0.3 });
        this.called = 1.5;
        this.after(1.2, () => {
          this.dad.play('talk', { fade: 0.4 });
          this.say(W.father, () => {
            this.dad.play('sit', { fade: 0.4 });
            this.called = 2;
            this.keep();
          });
        });
      }
    }
    if (S.father === 'sit' && L.father.root.visible && L.room(P.x, P.z) !== 'chapel' && !this.sees(0, 1.2, -24.4, 1.2)) {
      L.father.root.visible = false;
      L.dinner.lamp.target = 0;
    }
  }
  protected parts(dt: number): void {
    const L = this.floor,
      S = this.S,
      lock = L.door('private').placed;
    this.wrongT -= dt;
    this.lampK.color.setRGB(
      ...((S.code ? [0.3, 2.6, 0.6] : this.wrongT > 0 && Math.sin(this.time * 30) > 0 ? [2.8, 0.2, 0.1] : [0.5, 0.2, 0.04]) as [
        number,
        number,
        number,
      ]),
    );
    this.pumpK.color.setScalar(S.carl ? 0.05 : Math.sin(this.time * 3.14) > 0.7 ? 2.4 : 0.15);
    for (let k = 0; k < 10; k++) {
      this.keyK[k] = damp(this.keyK[k]!, 0, 7, dt);
      const o = lock.node(`key_${k}`);
      o.userData['z'] ??= o.position.z;
      o.position.z = (o.userData['z'] as number) - 0.006 * smooth(0, 0.6, this.keyK[k]!);
    }
    for (const i of [0, 1, 2]) {
      if (this.boltK[i]! > 0) this.boltK[i] = Math.min(1, this.boltK[i]! + dt * 2);
      const b = L.door(`cell_${i + 1}`).placed.node('bolt');
      b.userData['x'] ??= b.position.x;
      b.position.x = (b.userData['x'] as number) - 0.09 * smooth(0, 1, this.boltK[i]!);
    }
    if (this.sheetK > 0) this.sheetK = Math.min(1, this.sheetK + dt * 1.6);
    this.sheet.scale.y = 1 - 0.72 * smooth(0, 1, this.sheetK);
    if (this.floor.father.root.visible) this.dad.update(dt);
    L.tvLamp.target = this.tvT > 0 ? 1 : 0;
    L.tvLamp.level = L.tvLamp.target;
    if (L.tv) L.tv.color.setScalar(this.tvT > 0 ? 0.8 + 0.5 * Math.sin(this.time * 23) * Math.sin(this.time * 7) : 0.04);
    const N = this.lantern!;
    N.haven.r = 2.75 * this.dim;
    N.lamp.power = 6 * this.dim * this.dim;
  }
}
