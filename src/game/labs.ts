import * as THREE from 'three';
import { CAMERA } from '../config';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Room, Sound } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Line, Screen } from '../ui/screen';
import type { Door, Labs, Lamp } from '../world/labs';
import { BURN, LAYER, setLayer } from '../world/models';
import { Paths } from '../world/paths';
import { Actor } from './actor';
import type { Album } from './album';
import { LABS } from './labscript';
import { SPOTS, Swarm, type Mold } from './mold';
import { Play, type Subject, type Target, type Thing } from './play';
import { enterLabs, saveStory, type State } from './state';

const V3 = (x: number, y: number, z: number): THREE.Vector3 => new THREE.Vector3(x, y, z);
/** The breakers from left to right, and the order in which Tess switches them on: air, lamps, locks, lift. */
export const NAMES = ['LOCKS', 'AIR', 'LIFT', 'LAMPS'] as const,
  ORDER = [1, 3, 0, 2] as const;
const UP = new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), -0.62),
  FORE = new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), -0.75);
const WAIT = V3(-0.92, 0, -0.75),
  SHAFT = V3(0.95, 0, -42.9),
  INSIDE = V3(0.78, 0, -45.55);
/** Area 2, The Labs: three night logs, four breakers, a key that is not there, and somebody in the cell. */
export class Deep extends Play {
  protected readonly filmAt = 'on the shelf at the night desk';
  readonly swarm: Swarm;
  readonly paths: Paths;
  readonly tess: Actor;
  private echo: Actor;
  private walk: [number, number][] = [];
  private tessYaw = Math.PI;
  private tessV = 0;
  private echoAt = V3(0, 0, 0);
  private echoYaw = 0;
  private held2: Mold | null = null;
  private quake = 0;
  private gates: [number, number] = [0, 0];
  private gatesTo: [number, number] = [0, 0];
  private levers = [0, 0, 0, 0];
  private sealedK = 0;
  private wheelK = 0;
  private purgeK = 0;
  private hatchK = 0;
  private reels = 0;
  private playing = false;
  private hum: LoopHandle | null = null;
  private tapeRun: LoopHandle | null = null;
  private buzz: { l: Lamp; h: LoopHandle }[] = [];
  private still = 20;
  private cellT = 0;
  private lampK: THREE.MeshBasicMaterial[] = [];
  private runLamp: THREE.MeshBasicMaterial;
  private cellLamp: THREE.MeshBasicMaterial;
  private sealLamp: THREE.MeshBasicMaterial;
  private rest: number[];
  private seq = -1;
  private seqT = 0;
  private inCell = false;
  private flashK = 0;
  private pane = 0;
  private down = false;
  constructor(
    readonly level: Labs,
    view: THREE.PerspectiveCamera,
    pic: Picture,
    sound: Sound,
    input: Input,
    ui: Screen,
    album: Album,
  ) {
    super(level, view, pic, sound, input, ui, album);
    const L = level;
    this.paths = new Paths(L.land, L.solids, { x0: -13, z0: -47, w: 105, h: 201, cell: 0.25, r: 0.29, tall: 1.9 });
    this.swarm = new Swarm(L, this.paths, sound);
    this.tess = new Actor(L.tess.root, L.tess.clips);
    this.tess.play('idle');
    this.echo = new Actor(L.echo.root, L.echo.clips);
    this.echo.play('stand');
    for (let k = 0; k < 4; k++) this.lampK.push(L.glow(L.panel.node(`lamp_${k}`)));
    this.runLamp = L.glow(L.recorder.node('lamp'));
    this.cellLamp = L.glow(L.cell.node('lamp'));
    this.sealLamp = L.glow(L.sealed.node('lamp'));
    this.rest = [0, 1, 2, 3].map((k) => L.panel.node(`needle_${k}`).rotation.z);
    this.swarm.onCatch = (m) => {
      this.held2 = m;
      this.caught('It was never a chair.', 1.25);
    };
    this.swarm.onWake = (m) => {
      if (m.gentle) return;
      if (this.teach('mold')) ui.hint('Shift', 'Run, or take its photo', 6);
    };
    this.swarm.onBehind = () =>
      this.once('behind', () => {
        if (!this.ui.busy) this.say('behind');
      });
    this.things = this.makeThings();
    this.subjects = this.makeSubjects();
  }
  private get lab(): State['labs'] {
    return this.state.labs;
  }
  private say(k: Exclude<keyof typeof LABS, 'bye' | 'help' | 'art'>, after?: () => void): void {
    this.lines(
      LABS[k].map((l) => this.placed(l)),
      after,
    );
  }
  /** A voice comes from where the speaker stands. */
  private placed(l: Omit<Line, 'after'>): Omit<Line, 'after'> {
    const L = this.level;
    if (l.name === 'Tess') {
      const p = L.tess.root.position;
      return { ...l, pos: [p.x, 1.5, p.z] };
    }
    if (l.name.startsWith('The speaker')) return { ...l, pos: L.cell.at('at_speaker').toArray() };
    if (l.name.startsWith("Vorne's")) return { ...l, pos: L.recorder.root.position.toArray() };
    return l;
  }
  // ---------------------------------------------------------------- what to do now
  aimOf(): { text: string; at: THREE.Vector3 } {
    const S = this.lab,
      L = this.level,
      at = (o: THREE.Object3D, up = 0): THREE.Vector3 => o.getWorldPosition(V3(0, 0, 0)).add(V3(0, up, 0));
    if (!S.told) return { text: 'Talk to Tess', at: at(L.tess.root, 1.4) };
    if (!S.log1) return { text: 'Find the night desk', at: at(L.logs[0].root, 0.05) };
    if (S.chair === 1)
      return { text: "Find Tess's two other night logs", at: V3(this.swarm.molds[0]!.x, 0.8, this.swarm.molds[0]!.z) };
    if (!S.power) {
      if (!S.log2)
        return {
          text: S.log3 ? 'One log is missing. Look in the preparation lab' : "Find Tess's two other night logs",
          at: at(L.logs[1].root, 0.05),
        };
      if (!S.log3) return { text: 'One log is missing. Look in the sleep laboratory', at: at(L.logs[2].root, 0.05) };
      return { text: 'Switch the breakers on, by the times in the logs', at: V3(5.8, 1.3, -11) };
    }
    if (!S.key) return { text: "Find the key for Containment in Vorne's office", at: at(L.hook.root) };
    if (!S.open) return { text: 'Open the sealed door', at: L.sealed.at('at_key') };
    if (!S.seen && !S.choice) return { text: 'Look into the cell', at: V3(-2.4, 1.4, -37) };
    return { text: S.choice ? 'Take the service lift down' : 'Open the cell, purge it, or just leave', at: V3(0, 1.4, -45) };
  }
  /** The lines of the logs she has read, to have at hand at the breakers. */
  private notes(): string {
    const S = this.lab,
      n: string[] = [];
    if (S.log1) n.push('01:50 air');
    if (S.log2) n.push('02:10 lamps');
    if (S.log3) n.push('02:45 locks', '03:20 lift');
    return n.join(',  ');
  }
  // ---------------------------------------------------------------- things to use
  private makeThings(): Thing[] {
    const L = this.level,
      S = (): State['labs'] => this.lab,
      T = (o: THREE.Object3D, pad = 0.03): Target[] => [this.target(o, pad)],
      thing = this.thing.bind(this),
      P = (o: THREE.Object3D): [number, number, number] => o.getWorldPosition(V3(0, 0, 0)).toArray();
    const full = (): boolean => this.state.rolls >= CAMERA.rolls;
    const door = (d: Door): Thing =>
      thing(
        `door_${d.id}`,
        2.1,
        T(d.leaf, 0.01),
        () => (d.to ? null : 'Open the door'),
        () => this.openDoor(d),
        { skip: `door_${d.id}` },
      );
    const film = (id: 'night' | 'office' | 'store', left: () => boolean, took: () => void): Thing =>
      thing(
        `film_${id}`,
        2.1,
        T(L.film[id].root, 0.03),
        () =>
          !left()
            ? null
            : full()
              ? 'Film. You carry two spare rolls, that is enough'
              : `Take a spare roll of film (you carry ${this.state.rolls})`,
        () => {
          took();
          this.state.rolls++;
          this.sound.play('pickup');
          this.held.show('r', 1);
          L.film[id].root.visible = left();
          this.save();
          this.teachRoll();
        },
        { info: full, skip: 'shelf_unit' },
      );
    const log = (i: 0 | 1 | 2, k: 'log1' | 'log2' | 'log3'): Thing =>
      thing(
        k,
        2.1,
        T(L.logs[i].root, 0.02),
        () => (S()[k] ? 'Read the night log again' : 'Read the night log'),
        () => {
          const first = !S()[k];
          S()[k] = true;
          this.sound.play('book_page', { pos: P(L.logs[i].root) });
          this.ui.hush();
          this.say(k);
          if (first) {
            this.save();
            if (i === 0 && S().chair === 0) this.after(1, () => this.firstChair());
          }
        },
      );
    const lever = (k: number): Thing =>
      thing(
        `lever_${k}`,
        1.9,
        [{ ...this.target(L.panel.node(`handle_${k}`), 0.015), solid: true }],
        () =>
          S().power || this.seq >= 0 || this.on(k)
            ? null
            : S().names
              ? `Switch on: ${NAMES[k]!.toLowerCase()}`
              : 'Switch this breaker on',
        () => this.lever(k),
        { skip: 'breaker_panel' },
      );
    return [
      ...[...L.doors.values()].map(door),
      log(0, 'log1'),
      log(1, 'log2'),
      log(2, 'log3'),
      ...[0, 1, 2, 3].map(lever),
      film(
        'night',
        () => true,
        () => {},
      ),
      film(
        'office',
        () => !S().filmOffice,
        () => {
          S().filmOffice = true;
        },
      ),
      film(
        'store',
        () => !S().filmStore,
        () => {
          S().filmStore = true;
        },
      ),
      thing(
        'tess',
        2.4,
        [{ solid: true, obj: L.tess.root, box: new THREE.Box3(V3(-0.32, 0, -0.3), V3(0.32, 1.76, 0.3)) }],
        () => (S().told && !this.ui.busy && this.walk.length === 0 && this.mode === 'walk' ? 'Ask Tess' : null),
        () => this.ask(),
      ),
      thing(
        'recorder',
        2,
        T(L.recorder.root, 0.02),
        () => (this.playing ? null : S().tape ? 'Play the tape again' : 'Play the tape'),
        () => this.play(),
      ),
      thing(
        'key',
        1.9,
        T(L.key.root, 0.035),
        () => (S().hook && !S().key ? 'Take the key' : null),
        () => {
          S().key = true;
          L.key.root.visible = false;
          this.sound.play('key_take', { pos: P(L.hook.root) });
          this.held.show('l', 1);
          this.say('key');
          this.save();
        },
      ),
      thing(
        'sealed',
        2.2,
        [this.target(L.sealed.root, 0.01)],
        () => (S().open || this.sealedK > 0 ? null : S().power && S().key ? 'Turn the key' : 'Try the door'),
        () => {
          if (!S().power) {
            this.sound.play('door_locked', { pos: L.sealed.at('at_key').toArray() });
            this.say('sealed');
          } else if (!S().key) {
            this.sound.play('door_locked', { pos: L.sealed.at('at_key').toArray() });
            this.say('needKey');
          } else this.unseal();
        },
        { skip: 'sealed' },
      ),
      thing(
        'wheel',
        1.9,
        T(L.cell.node('wheel'), 0.03),
        () => (S().seen && !S().choice && this.mode === 'walk' ? 'Hold to turn the wheel (open the cell)' : null),
        () => this.decide('release'),
        { hold: 2.6, skip: 'cell' },
      ),
      thing(
        'purge',
        1.9,
        T(L.cell.node('purge'), 0.04),
        () => (S().seen && !S().choice ? 'Hold to pull the lever (PURGE)' : null),
        () => this.decide('purge'),
        { hold: 1.8, skip: 'cell' },
      ),
    ];
  }
  private openDoor(d: Door): void {
    const at = d.mid.toArray();
    if ((d.id === 'office' || d.id === 'store') && !this.lab.power) {
      this.sound.play('door_locked', { pos: at });
      if (!this.ui.busy) this.say('locked');
      return;
    }
    d.to = 1;
    if (!this.lab.doors.includes(d.id)) this.lab.doors.push(d.id);
    this.sound.play('door_steel', { pos: at });
    d.shut.on = false;
    this.paths.rebuild(at[0], at[2], 2);
    if (d.id === 'office') this.after(1.6, () => this.once('office', () => this.say('office')));
  }
  private ask(): void {
    const S = this.lab,
      H = LABS.help,
      k = S.open ? H.lift : S.power ? (S.key ? H.door : H.key) : !S.log1 ? H.desk : S.log2 && S.log3 ? H.power : H.logs;
    this.ui.say(this.placed(k));
  }
  private play(): void {
    const L = this.level,
      at = L.recorder.root.position.toArray();
    this.playing = true;
    this.lab.tape = true;
    this.sound.play('tape_click', { pos: at });
    this.after(0.5, () => {
      this.tapeRun?.stop(0.1);
      this.tapeRun = this.sound.loop('tape_run', { pos: at });
      this.say('tape', () => {
        this.playing = false;
        this.tapeRun?.stop(0.2);
        this.tapeRun = null;
        this.sound.play('tape_click', { pos: at });
        if (!this.lab.hook)
          this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look at his key board through the camera', 8);
      });
    });
  }
  // ---------------------------------------------------------------- the breakers
  private on(k: number): boolean {
    return ORDER.indexOf(k as 0) < this.lab.on;
  }
  private lever(k: number): void {
    const S = this.lab,
      L = this.level,
      at = L.panel.at(`handle_${k}`).toArray();
    this.sound.play('breaker_on', { pos: at });
    this.held.show('l', 0.8);
    if (ORDER[S.on] === k) {
      S.on++;
      this.quake = Math.max(this.quake, 0.25);
      if (S.on === 4) this.powerUp();
      return;
    }
    this.levers[k] = 0.98;
    S.on = 0;
    this.after(0.28, () => {
      this.sound.play('breaker_trip', { pos: at });
      this.sound.play('sparks', { pos: at });
      this.quake = 0.9;
      L.effects.burst('spark', 22, V3(at[0] - 0.1, 1.5, at[2]), 2, 0.6);
      this.flashK = 1;
      for (const r of L.reds) r.target = 0;
      this.after(0.9, () => {
        for (const r of L.reds) r.target = 1;
      });
      this.swarm.hear(this.player.pos.x, this.player.pos.z, 24);
    });
    this.after(1.5, () => {
      this.say('wrong');
      if (this.notes()) this.ui.hint('Logs', this.notes(), 9);
    });
  }
  private powerUp(): void {
    const S = this.lab,
      L = this.level;
    this.seq = 0;
    this.seqT = 0.9;
    this.sound.play('power_up', { pos: L.panel.at('handle_1').toArray() });
    this.quake = 0.6;
    this.ui.clearHint();
    this.after(4.6, () => {
      S.power = true;
      this.seq = -1;
      for (const d of ['office', 'store']) this.sound.play('door_unlock', { pos: L.doors.get(d)!.mid.toArray() });
      this.sound.play('door_unlock', { pos: L.sealed.at('at_key').toArray(), delay: 0.3 });
      L.lampOffice.target = 1;
      L.haven('office').on = true;
      this.save();
      this.say('power');
      this.populate(2);
    });
  }
  // ---------------------------------------------------------------- the ones that stand around
  private firstChair(): void {
    const S = this.lab;
    if (S.chair) return;
    S.chair = 1;
    const m = this.swarm.put(0, 0, 'chair_lab');
    m.gentle = true;
    this.sound.play('mold_scrape', { pos: [m.x, 0.2, m.z] });
    this.save();
  }
  /** 1: after the first log. 2: after the power is on, new ones where she must go. */
  private populate(stage: 1 | 2): void {
    const w = this.swarm,
      far = (i: number, spots: number[]): void => {
        const m = w.molds[i]!;
        if (m.active || m.state === 'stun') return;
        const s = spots.find((k) => !w.watched(SPOTS[k]!, this.prey()));
        if (s !== undefined) w.put(i, s);
      };
    if (stage === 1) {
      far(1, [6, 8]);
      far(2, [12, 11]);
      far(3, [17, 18]);
    } else {
      far(3, [16, 17]);
      far(4, [20, 18]);
      if (w.molds[1]!.state === 'off') far(1, [6, 7]);
      if (w.molds[2]!.state === 'off') far(2, [4, 3]);
    }
  }
  // ---------------------------------------------------------------- photographs
  private makeSubjects(): Subject[] {
    const L = this.level,
      S = (): State['labs'] => this.lab,
      out: Subject[] = [
        {
          id: 'names',
          text: 'The names on the breakers.',
          mid: V3(5.75, 1.5, -11),
          skip: 'breaker_panel',
          range: 4.5,
          on: () => !S().names,
          hit: () => {
            S().names = true;
            L.setNames(true, false);
            this.walls.push({ from: L.paint, to: 1, rate: 0.8 });
            this.sound.play('vanish', { pos: [5.8, 1.5, -11], gain: 0.7 });
            this.after(1.4, () => {
              this.say('names');
              if (this.notes()) this.after(3.5, () => this.ui.hint('Logs', this.notes(), 9));
            });
            this.save();
          },
        },
        {
          id: 'hook',
          text: 'The key was there the whole time.',
          mid: L.hook.at('at_key'),
          skip: '\0',
          range: 4,
          on: () => !S().hook,
          hit: () => {
            S().hook = true;
            setLayer(L.key.root, LAYER.both);
            this.sound.play('appear', { pos: L.key.root.position.toArray(), gain: 0.7 });
            this.after(1.2, () => this.say('hook'));
            this.save();
          },
        },
        {
          id: 'echo',
          text: 'Me. Behind the glass.',
          mid: V3(0, 0, 0),
          skip: 'cell',
          range: 9,
          on: () => S().open && !S().choice,
          move: (m) => m.copy(this.echoAt).setY(1.4),
          hit: () => {
            if (!S().figure) {
              S().figure = true;
              setLayer(L.echo.root, LAYER.both);
              this.sound.play('appear', { pos: [this.echoAt.x, 1.4, this.echoAt.z], gain: 0.7 });
              this.save();
            }
            this.sound.play('glass_tap', { pos: L.cell.at('at_speaker').toArray() });
            this.meet();
          },
        },
      ];
    L.drawings.forEach((d, i) =>
      out.push({
        id: `art${i}`,
        text: 'Helen drew this.',
        mid: d.root.position.clone(),
        skip: 'shelf_unit',
        range: 7,
        on: () => !S().art[i],
        hit: () => {
          S().art[i] = true;
          setLayer(d.root, LAYER.both);
          this.sound.play('appear', { pos: d.root.position.toArray(), gain: 0.6 });
          this.after(1.2, () => {
            this.lines(
              LABS.art[i]!.map((l) => this.placed(l)),
              () => this.ui.hint('Drawings', `${S().art.filter(Boolean).length} of 3 found`, 6),
            );
          });
          this.save();
        },
      }),
    );
    this.swarm.molds.forEach((m, i) =>
      out.push({
        id: `mold${i}`,
        text: 'It was never furniture.',
        mid: V3(0, 0, 0),
        skip: 'mold',
        range: 11,
        on: () => m.state !== 'off' && m.state !== 'stun' && m.state !== 'calm' && m.state !== 'held',
        move: (v) => v.set(m.x, 0.62, m.z),
        hit: () => {
          const first = this.lab.chair === 1 && i === 0;
          this.swarm.burn(m);
          if (first) {
            this.lab.chair = 2;
            this.after(2.2, () => this.say('shown'));
            this.populate(1);
            this.save();
          }
        },
      }),
    );
    return out;
  }
  protected locked(id: string): void {
    if (id.startsWith('mold') && this.teach('shootMold'))
      this.ui.hint(this.input.usingPad ? 'RT' : 'Left mouse', 'A photo burns it for a few seconds', 7);
  }
  protected shot(hit: Subject | null): void {
    this.ui.clearHint();
    if (hit) this.after(hit.id.startsWith('mold') ? 0.7 : 0.35, () => this.raise(false));
    if (!hit?.id.startsWith('mold')) this.swarm.hear(this.player.pos.x, this.player.pos.z);
  }
  protected grasp(dt: number): THREE.Vector3 {
    const m = this.held2;
    if (!m) return this.view.position.clone().add(this.player.forward());
    m.actor.update(dt);
    m.pose(dt, 0);
    return V3(m.x + Math.sin(m.yaw) * 0.3, 1.16, m.z + Math.cos(m.yaw) * 0.3);
  }
  protected shake(): number {
    return this.quake * 0.012;
  }
  protected holding(t: Thing, dt: number, first: boolean): void {
    if (first) this.sound.play(t.id === 'wheel' ? 'wheel_turn' : 'lever', { pos: t.pos().toArray() });
    if (t.id === 'wheel') this.wheelK += dt * 2.6;
    else this.purgeK = Math.min(1, this.holdT / (t.hold ?? 1));
    this.quake = Math.max(this.quake, 0.12);
  }
  protected let(t: Thing): void {
    if (t.id === 'purge') this.purgeK = 0;
  }
  protected bodies(): { x: number; z: number }[] {
    return [this.level.tess.root.position, ...this.swarm.molds.filter((m) => m.state !== 'off')];
  }
  // ---------------------------------------------------------------- the sealed door, the cell, the choice
  private unseal(): void {
    const L = this.level,
      at = L.sealed.at('at_key').toArray();
    this.sound.play('key_turn', { pos: at });
    this.sealedK = 0.001;
    this.after(0.7, () => this.sound.play('sealed_open', { pos: [0, 1.2, -30] }));
    this.after(3.4, () => {
      this.lab.open = true;
      L.sealedLeaf.on = false;
      this.paths.rebuild(0, -30, 3);
      this.save();
      this.say('open');
      const w = this.paths.find(L.tess.root.position.x, L.tess.root.position.z, SHAFT.x, SHAFT.z);
      this.walk = w ? [...w.slice(1), [SHAFT.x, SHAFT.z]] : [[SHAFT.x, SHAFT.z]];
    });
  }
  /** She has seen who is in the cell, or has stood there long enough to be spoken to. */
  private meet(): void {
    if (this.lab.seen) return;
    this.lab.seen = true;
    this.save();
    this.say('echo', () =>
      this.after(1.2, () => {
        if (this.lab.choice) return;
        this.say('who');
        this.say2('choose', 4.5);
      }),
    );
  }
  private say2(k: 'choose', t: number): void {
    this.after(t, () => {
      if (!this.lab.choice && !this.ui.busy) this.say(k);
    });
  }
  private decide(c: 'release' | 'purge' | 'walk'): void {
    const S = this.lab,
      L = this.level,
      at = L.cell.at('at_speaker').toArray();
    if (S.choice) return;
    S.choice = c;
    this.ui.hush();
    this.save();
    if (c === 'walk') {
      this.say('walk');
      return;
    }
    if (c === 'release') {
      this.sound.play('hatch_open', { pos: L.cell.at('hatch').toArray() });
      L.hatchLeaf.on = false;
      this.hatchK = 0.001;
      this.after(1.1, () => this.dark(1.5));
      this.after(1.5, () => {
        setLayer(L.echo.root, LAYER.both);
      });
      this.after(2.6, () => {
        this.say('release');
        this.swarm.soothe();
      });
      this.after(3.4, () => this.sound.play('mold_settle', { pos: at }));
      this.after(3.0, () => {
        this.inCell = false;
        L.echo.root.visible = false;
      });
      return;
    }
    this.purgeK = 1;
    this.sound.play('purge', { pos: at });
    this.quake = 0.5;
    const c0 = L.cell.root.position;
    for (let i = 0; i < 16; i++)
      this.after(i * 0.14, () => {
        for (let k = 0; k < 3; k++)
          L.effects.add(
            'soot',
            c0.x + 0.35 + (Math.random() - 0.5) * 1.6,
            0.3 + Math.random() * 1.2,
            c0.z + (Math.random() - 0.5) * 1.8,
            0,
            0.6,
            0,
            0.5,
          );
      });
    this.say('purge');
    /* gone before the light comes back */ this.after(2.0, () => {
      this.inCell = false;
      L.echo.root.visible = false;
    });
    this.after(1.6, () => {
      this.dark(0.5);
      this.swarm.rage(this.prey());
    });
  }
  /** All lamps go out for a moment. */
  private dark(sec: number): void {
    const L = this.level,
      was = L.lamps.map((l) => l.target);
    for (const l of L.lamps) if (l !== L.lampLift) l.target = 0;
    this.sound.play('sparks', { pos: [2.2, 3, -36] });
    this.after(sec, () => {
      L.lamps.forEach((l, i) => {
        if (l !== L.lampLift) l.target = was[i]!;
      });
      this.sound.play('tube_start', { pos: [2.2, 3, -36] });
    });
  }
  // ---------------------------------------------------------------- starting, resuming, leaving
  protected back(): State {
    const k = this.kept ?? this.state;
    return {
      ...structuredClone(this.state),
      x: k.x,
      z: k.z,
      yaw: k.yaw,
      rolls: Math.max(k.rolls, this.state.rolls),
      film: Math.max(1, this.state.film),
    };
  }
  restore(s: State): void {
    this.reset(s);
    const L = this.level,
      S = this.lab;
    this.music(false);
    this.held2 = null;
    this.down = false;
    this.quake = 0;
    this.seq = -1;
    this.playing = false;
    this.tapeRun?.stop(0.1);
    this.tapeRun = null;
    this.walk = [];
    this.cellT = 0;
    this.reels = 0;
    this.sound.setDanger(0);
    L.effects.clear();
    L.mains.level = S.power ? 1 : 0;
    for (const t of L.tubes) t.target = S.power ? 1 : 0;
    for (const r of L.reds) r.target = 1;
    L.lampOffice.target = S.power ? 1 : 0;
    L.lampCell.target = 1;
    L.haven('office').on = S.power;
    if (S.on > 0 && S.on < 4) S.on = 0;
    for (const d of L.doors.values()) {
      d.to = d.open = S.doors.includes(d.id) ? 1 : 0;
      d.shut.on = !d.to;
      d.ajar.on = !!d.to;
    }
    this.sealedK = S.open ? 1 : 0;
    L.sealedLeaf.on = !S.open;
    this.hatchK = S.choice === 'release' ? 1 : 0;
    L.hatchLeaf.on = S.choice !== 'release';
    this.purgeK = S.choice === 'purge' ? 1 : 0;
    this.wheelK = 0;
    for (let k = 0; k < 4; k++) this.levers[k] = this.on(k) ? 1 : 0;
    L.setNames(S.names, true);
    setLayer(L.key.root, S.hook ? LAYER.both : LAYER.finder);
    L.key.root.visible = !S.key;
    L.drawings.forEach((d, i) => setLayer(d.root, S.art[i] ? LAYER.both : LAYER.finder));
    L.film.office.root.visible = !S.filmOffice;
    L.film.store.root.visible = !S.filmStore;
    this.inCell = !S.choice || S.choice === 'walk';
    setLayer(L.echo.root, S.figure ? LAYER.both : LAYER.finder);
    L.echo.root.visible = this.inCell;
    this.gates = [S.told ? 1 : 0, S.open ? 1 : 0];
    this.gatesTo = [...this.gates];
    L.liftGates.forEach((g, i) => {
      g.on = this.gatesTo[i]! < 0.5;
    });
    this.swarm.clear();
    this.paths.rebuild();
    const t = S.open ? SHAFT : S.told ? WAIT : V3(-0.6, 0, 0.95);
    L.tess.root.position.copy(t);
    this.tessYaw = S.told ? 0.5 : Math.PI;
    this.tess.play('idle');
    this.lantern(0);
    this.player.put(s.x, s.z, s.yaw);
    if (S.chair === 1) {
      this.swarm.put(0, 0, 'chair_lab').gentle = true;
    } else if (S.chair === 2) {
      this.swarm.put(0, 3);
      this.populate(1);
      if (S.power) this.populate(2);
    }
    if (S.choice === 'release') this.swarm.soothe();
    this.haven = L.havenAt(s.x, s.z);
    this.sounds(true);
    this.goal();
  }
  begin(s: State | null): void {
    const st = s ?? enterLabs(null);
    this.restore(st);
    if (this.lab.told) {
      this.ui.fade(0, 1.4);
      return;
    }
    /* The lift stops with a jolt, a floor too early. */ this.mode = 'lift';
    this.gates = [0, 0];
    this.gatesTo = [0, 0];
    this.torchOn = true;
    this.ui.fade(0, 1.8);
    this.sound.play('lift_arrive', { gain: 1 });
    this.after(1.1, () => {
      this.quake = 1;
    });
    this.after(3, () => {
      this.mode = 'walk';
      this.keep();
      this.gatesTo[0] = 1;
      this.level.liftGates[0].on = false;
      this.paths.rebuild(0, 0, 3);
      this.sound.play('lift_doors', { pos: [0, 1.2, 0.1] });
      this.say('arrive', () => {
        this.walk = [
          [-0.5, 0.3],
          [WAIT.x, WAIT.z],
        ];
        this.after(1.6, () =>
          this.say('told', () => {
            this.lab.told = true;
            this.keep();
            this.goal();
          }),
        );
      });
    });
  }
  toMenu(): void {
    this.mode = 'menu';
    this.gripped = 0;
    this.timers = [];
    this.swarm.clear();
    this.ui.hush();
    this.ui.card(null);
    this.ui.film(null);
    this.finder.drop();
    this.ui.noPrint();
    this.sounds(false);
    this.sound.setDanger(0);
    this.sound.setRoom('outdoor');
  }
  private goal(): void {
    this.ui.goal(this.aimOf().text);
  }
  private goDown(): void {
    const S = this.lab;
    if (!S.choice) {
      this.decide('walk');
    }
    this.mode = 'lift';
    this.raise(false);
    this.ui.clearHint();
    this.down = true;
    this.level.liftGates[1].on = true;
    const far = this.level.tess.root.position.distanceTo(INSIDE);
    this.walk = [
      [0.45, -44],
      [INSIDE.x, INSIDE.z],
    ];
    const in_ = Math.min(6, 0.6 + far / 1.7);
    this.after(in_, () => {
      this.gatesTo[1] = 0;
      this.sound.play('lift_doors', { pos: [0, 1.2, -44.1] });
    });
    const c = S.choice || 'walk';
    this.after(in_ + 0.6, () => this.ui.say(this.placed(LABS.bye[c])));
    this.after(in_ + 1.6, () => {
      this.swarm.clear();
      const h = this.sound.loop('lift_run', { gain: 0 });
      h.setGain(0.7, 1.5);
      this.after(5.5, () => {
        this.ui.fade(1, 2.5);
        this.after(3, () => {
          h.stop(2);
          this.finish();
        });
      });
    });
  }
  onNext: (s: State) => void = () => {};
  private finish(): void {
    const S = this.state,
      D = S.labs;
    this.mode = 'end';
    this.sounds(false);
    const n = D.art.filter(Boolean).length,
      m = Math.floor(S.seconds / 60),
      s = Math.floor(S.seconds % 60);
    saveStory({ reached: 3, real: S.real, cell: D.choice, drawings: n });
    this.ui.goal('');
    this.ui.film(null);
    this.ui.prompt('', '');
    this.music(true);
    const did =
      D.choice === 'release' ? 'You opened the cell' : D.choice === 'purge' ? 'You purged the cell' : 'You left the cell closed';
    this.ui.card(
      `<h2>${did}</h2><p>End of Area 2</p><p>${m} min ${s} s, ${S.photos} photos, caught ${S.caught === 1 ? 'once' : `${S.caught} times`}${n ? `, ${n} of 3 drawings found` : ''}</p>`,
    );
    this.onNext(S);
  }
  // ---------------------------------------------------------------- every frame
  update(dt: number): void {
    const L = this.level,
      V = this.view;
    this.tick(dt, [L.paint, ...this.swarm.cuts]);
    if (L.paint.value >= 1) L.paint.root.visible = false;
    const [lx, ly] = this.look;
    L.calm = this.ui.settings.calm;
    if (this.mode === 'walk' || this.mode === 'lift') this.live(dt, lx, ly);
    if (this.mode === 'caught' && this.gripped) this.grip(dt);
    this.parts(dt);
    this.follow(dt);
    this.mirror(dt);
    const onFoot = this.mode === 'walk' || this.mode === 'caught' || this.mode === 'lift';
    this.held.update(
      dt,
      V,
      lx,
      ly,
      this.player.steps + this.player.speed * 0.1,
      onFoot && !this.finder.open,
      {
        pitch: this.player.pitch,
        run: this.player.running && this.player.speed > 3 ? 1 : 0,
        stride: this.player.steps + this.player.phase,
      },
      null,
    );
    this.dash.intensity =
      this.mode === 'walk' && this.torchOn
        ? (this.finder.raised && !this.finder.open ? 0.1 : 0.75) * clamp(this.beamLen / 2.2, 0.2, 1)
        : 0;
    this.dash.distance = 5;
    this.dash.position.copy(V.position).addScaledVector(this.player.forward(), Math.min(0.9, this.beamLen * 0.4));
    this.light();
    this.torch.intensity *= 1 - 0.9 * (this.pane = damp(this.pane, this.throughGlass() ? 1 : 0, 9, dt));
    L.update(dt, this.time, V.position, innerHeight, V.fov);
    this.hums(dt);
    /* Her own lamp is behind its petals now: a weak light from above, so that the mouth is not only black. */ if (
      this.mode === 'caught' &&
      this.gripped
    ) {
      this.dash.intensity = 0.8;
      this.dash.position.copy(V.position).add(V3(0, 0.42, 0));
    }
    const u = this.pic.u;
    u.uFinder.value = this.finder.open ? 1 : 0;
    BURN.value = this.finder.open ? 1 : 0;
    this.senses(dt, this.swarm.danger(this.player.pos));
  }
  private live(dt: number, lx: number, ly: number): void {
    const P = this.player,
      S = this.lab;
    this.body(dt, lx, ly);
    if (this.mode === 'walk') this.swarm.update(dt, this.prey(), true);
    if (this.mode !== 'walk') {
      this.sound.setRoom('lift', 0.5);
      return;
    }
    const danger = this.swarm.danger(P.pos);
    this.sound.setDanger(danger);
    const h = this.level.havenAt(P.pos.x, P.pos.z);
    if (h && h !== this.haven) {
      if (this.swarm.hunter) this.sound.play('relief', { gain: 0.6 });
      this.keep();
      if (S.chair === 2 && this.teach('haven2'))
        this.ui.hint('Warm light', 'They cannot follow you here. You start again from here if one catches you.', 9);
    }
    this.haven = h;
    this.triggers(dt);
    this.guide(dt);
    this.goal();
    this.sound.setRoom(this.where(), 0.5);
  }
  private where(): Room {
    const r = this.level.room(this.player.pos.x, this.player.pos.z);
    return r === 'lift' || r === 'shaft'
      ? 'lift'
      : r === 'hall' || r === 'cross'
        ? 'corridor'
        : r === 'contain'
          ? 'vault'
          : r === 'night' || r === 'office' || r === 'power'
            ? 'office'
            : 'lab';
  }
  private triggers(dt: number): void {
    const S = this.lab,
      p = this.player.pos,
      near = (x: number, z: number, r: number): boolean => Math.hypot(p.x - x, p.z - z) < r,
      sees = (x: number, y: number, z: number, a = 0.6): boolean => {
        const d = V3(x, y, z).sub(this.view.position),
          l = d.length();
        return (
          d.divideScalar(l).dot(this.player.forward()) > Math.cos(a) &&
          this.level.solids.clear(this.view.position.x, this.view.position.y, this.view.position.z, x, y, z, 'mold')
        );
      };
    const c = this.swarm.molds[0]!;
    if (S.chair === 1 && c.hidden) {
      const d = Math.hypot(p.x - c.x, p.z - c.z);
      if (d < 8 && sees(c.x, 0.6, c.z)) this.once('chair', () => this.say('chair'));
      if (d < 4.2 && this.state.taught.includes('once:chair') && !this.ui.busy && sees(c.x, 0.6, c.z))
        this.once('breathes', () => {
          this.say('breathes');
          this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look at it through the camera', 9);
        });
    }
    /* It frightened her and ran before she took a photo: she knows now as well. */ if (S.chair === 1 && !c.gentle) {
      S.chair = 2;
      this.after(1.5, () => this.say('shown'));
      this.populate(1);
      this.save();
    }
    if (!S.power && this.seq < 0 && near(4.6, -11, 1.9) && sees(5.8, 1.5, -11, 0.9)) {
      this.once('panel', () => {
        this.say('panel');
        if (!S.names)
          this.after(4, () => {
            if (!S.names) this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look through the camera', 8);
          });
      });
      if (S.names && this.guideT > 4.9) this.ui.hint('Logs', this.notes(), 9);
    }
    if (S.open && !S.seen && !S.choice && near(-2.4, -36, 4.2)) {
      this.once('empty', () => {
        this.say('empty');
        this.ui.hint(this.input.usingPad ? 'LT' : 'Right mouse', 'Look through the camera', 8);
      });
      if (near(-2.4, -36, 2.6)) this.cellT += dt;
      if (this.cellT > 9 || (this.finder.open && sees(this.echoAt.x, 1.4, this.echoAt.z, 0.5) === false && this.cellT > 1.5))
        this.meet();
    }
    if (S.open && this.mode === 'walk' && this.gates[1] > 0.8 && p.z < -45 && Math.abs(p.x) < 1.1 && !this.swarm.hunter)
      this.goDown();
  }
  /** Tess walks where she has to, turns to who she talks to, and holds the lantern up. */
  private follow(dt: number): void {
    const L = this.level,
      r = L.tess.root,
      P = this.player.pos;
    const n = this.walk[0];
    if (n && this.mode !== 'caught') {
      const dx = n[0] - r.position.x,
        dz = n[1] - r.position.z,
        d = Math.hypot(dx, dz),
        far = Math.hypot(P.x - r.position.x, P.z - r.position.z);
      this.tessV = damp(this.tessV, far > 9 ? 2.5 : 1.7, 4, dt);
      if (d < 0.15) this.walk.shift();
      else {
        const k = Math.min(d, this.tessV * dt);
        r.position.x += (dx / d) * k;
        r.position.z += (dz / d) * k;
        this.tessYaw += wrapAngle(Math.atan2(dx, dz) - this.tessYaw) * Math.min(1, dt * 7);
      }
      this.tess.play('follow', { rate: this.tessV / 1.55, fade: 0.25 });
    } else {
      this.tessV = 0;
      const a = Math.atan2(P.x - r.position.x, P.z - r.position.z),
        talk = this.ui.speaking?.name === 'Tess';
      if (Math.hypot(P.x - r.position.x, P.z - r.position.z) < 7)
        this.tessYaw += wrapAngle(a - this.tessYaw) * Math.min(1, dt * 2.2);
      this.tess.play(talk ? 'talk' : 'idle', { fade: 0.3 });
    }
    r.rotation.y = this.tessYaw;
    this.lantern(dt);
  }
  private lantern(dt: number): void {
    const L = this.level;
    this.tess.update(dt);
    L.tess.node('upperarm_r').quaternion.multiply(UP);
    L.tess.node('forearm_r').quaternion.multiply(FORE);
    L.tess.root.updateWorldMatrix(true, true);
    L.carry(L.tess.at('hand_r'), this.time);
  }
  /** The thick glass of the cell throws most of the light of her lamp back. */
  private throughGlass(): boolean {
    const c = this.level.cell.root.position,
      e = this.view.position,
      d = this.player.forward(),
      z = c.z + 1.55;
    if (e.z < z || d.z > -0.05 || e.z - z > 9) return false;
    const k = (z - e.z) / d.z,
      x = e.x + d.x * k - c.x,
      y = e.y + d.y * k;
    return x > -0.9 && x < 1.6 && y > 0.6 && y < 2.3;
  }
  /** The one in the cell does what Maren does, on the other side of the glass. */
  private mirror(dt: number): void {
    const L = this.level,
      r = L.echo.root;
    if (!this.inCell) return;
    const c = L.cell.root.position,
      p = this.player.pos,
      gx = p.x - c.x,
      gz = p.z - c.z,
      glass = 1.55,
      tx = clamp(gx, -0.45, 1.35),
      tz = clamp(glass - 0.42 - Math.max(0, gz - glass - 0.4) * 0.55, -0.95, glass - 0.42);
    const ox = this.echoAt.x,
      oz = this.echoAt.z;
    this.echoAt.set(damp(ox, c.x + tx, 4, dt), 0.02, damp(oz, c.z + tz, 4, dt));
    if (Math.hypot(ox - this.echoAt.x, oz - this.echoAt.z) > 3) this.echoAt.set(c.x + tx, 0.02, c.z + tz);
    const v = dt > 0 ? Math.hypot(this.echoAt.x - ox, this.echoAt.z - oz) / dt : 0,
      d = Math.hypot(p.x - this.echoAt.x, p.z - this.echoAt.z);
    this.echoYaw += wrapAngle(Math.atan2(p.x - this.echoAt.x, p.z - this.echoAt.z) - this.echoYaw) * Math.min(1, dt * 5);
    if (d < 1.9 && gz > glass && v < 0.25) this.echo.play('press', { once: true, fade: 0.4 });
    else if (v > 0.3) this.echo.play('walk', { fade: 0.25, rate: clamp(v / 1.2, 0.5, 1.6) });
    else this.echo.play('stand', { fade: 0.4 });
    this.echo.update(dt);
    r.position.copy(this.echoAt);
    r.rotation.y = this.echoYaw;
  }
  private parts(dt: number): void {
    const L = this.level,
      S = this.lab,
      P = L.panel;
    this.quake = damp(this.quake, 0, 1.3, dt);
    this.flashK = damp(this.flashK, 0, 9, dt);
    for (const [i, g] of [L.liftIn, L.liftOut].entries()) {
      const k = (this.gates[i as 0 | 1] = damp(this.gates[i as 0 | 1], this.gatesTo[i as 0 | 1], 2.4, dt));
      g.node('door_l').position.x = -k * 0.9;
      g.node('door_r').position.x = k * 0.9;
      L.liftGates[i as 0 | 1].on = this.gatesTo[i as 0 | 1] < 0.5;
    }
    if (
      S.open &&
      !this.down &&
      this.mode === 'walk' &&
      this.gatesTo[1] === 0 &&
      Math.hypot(L.tess.root.position.x - SHAFT.x, L.tess.root.position.z - SHAFT.z) < 1
    ) {
      this.gatesTo[1] = 1;
      L.liftGates[1].on = false;
      this.paths.rebuild(0, -44, 3);
      this.sound.play('lift_doors', { pos: [0, 1.2, -44.1] });
    }
    for (let k = 0; k < 4; k++) {
      const to = this.on(k) ? 1 : 0,
        l = this.levers[k]!;
      this.levers[k] = to > l ? Math.min(1, l + dt * 7) : damp(l, to, 7, dt);
      P.node(`handle_${k}`).rotation.x = (1 - this.levers[k]!) * 1.7;
      const lit = this.on(k);
      this.lampK[k]!.color.setScalar(lit ? 2.6 : 0.05);
      const v = (lit ? 0.7 + 0.03 * Math.sin(this.time * (17 + k * 3)) : 0) + this.quake * 0.2 * Math.sin(this.time * 31 + k);
      P.node(`needle_${k}`).rotation.z = this.rest[k]! - v * 1.5;
    }
    if (this.sealedK > 0 && this.sealedK < 1) this.sealedK = Math.min(1, this.sealedK + dt / 3.6);
    L.sealed.node('leaf').position.x = smooth(0.15, 1, this.sealedK) * 1.82;
    this.sealLamp.color.setRGB(
      ...((S.power ? (this.sealedK > 0 ? [0.3, 2.6, 0.6] : [2.8, 1.5, 0.2]) : [0.05, 0.05, 0.05]) as [number, number, number]),
    );
    if (this.hatchK > 0) this.hatchK = Math.min(1, this.hatchK + dt / 1.8);
    L.cell.node('hatch').rotation.y = -smooth(0, 1, this.hatchK) * 1.75;
    L.cell.node('wheel').rotation.z = this.wheelK;
    L.cell.node('purge').rotation.x = this.purgeK * 0.95;
    this.cellLamp.color.setRGB(
      ...((S.choice === 'release' ? [0.05, 0.05, 0.05] : S.choice === 'purge' ? [2.8, 0.2, 0.1] : [0.3, 2.4, 0.8]) as [
        number,
        number,
        number,
      ]),
    );
    if (this.playing) this.reels += dt * 2.4;
    L.recorder.node('reel_l').rotation.z = -this.reels;
    L.recorder.node('reel_r').rotation.z = -this.reels * 1.15;
    this.runLamp.color.setScalar(this.playing ? 2.6 : 0.06);
    /* Power: the tubes come on one after the other, from the breaker room outwards. */
    if (this.seq >= 0 && (this.seqT -= dt) < 0) {
      const order = [...L.tubes].sort((a, b) => a.pos.distanceTo(P.root.position) - b.pos.distanceTo(P.root.position)),
        t = order[this.seq];
      if (t) {
        t.target = 1;
        t.level = 0.9;
        this.after(0.08, () => {
          t.level = 0.1;
        });
        this.sound.play('tube_start', { pos: t.pos.toArray() });
      }
      this.seq++;
      this.seqT = 0.17;
    }
    L.mains.level = damp(L.mains.level, S.power || this.seq > 4 ? 1 : 0, 0.9, dt);
  }
  // ---------------------------------------------------------------- what can be heard
  private sounds(on: boolean): void {
    if (!on) {
      this.hum?.stop(0.4);
      this.tapeRun?.stop(0.2);
      for (const b of this.buzz) b.h.stop(0.3);
      this.hum = this.tapeRun = null;
      this.buzz = [];
      return;
    }
    this.hum ??= this.sound.loop('cell_hum', { pos: [-2.75, 1.4, -38.6] });
  }
  private hums(dt: number): void {
    if (this.mode !== 'walk' && this.mode !== 'lift') return;
    const L = this.level,
      p = this.view.position;
    for (const b of [...this.buzz])
      if (b.l.level < 0.3 || b.l.pos.distanceTo(p) > 7) {
        b.h.stop(0.4);
        this.buzz.splice(this.buzz.indexOf(b), 1);
      }
    for (const l of L.tubes)
      if (l.level > 0.6 && this.buzz.length < 2 && l.pos.distanceTo(p) < 5.5 && !this.buzz.some((b) => b.l === l))
        this.buzz.push({ l, h: this.sound.loop('tube_buzz', { pos: l.pos.toArray(), gain: l.sick ? 1 : 0.6 }) });
    /* The building settles: something far away ticks, or falls. Then it is quiet again. */ if (
      (this.still -= dt) < 0 &&
      !this.swarm.hunter
    ) {
      this.still = 18 + Math.random() * 30;
      const a = Math.random() * 6.283,
        r = 9 + Math.random() * 8;
      this.sound.play('settle', { pos: [p.x + Math.cos(a) * r, 2, p.z + Math.sin(a) * r] });
    }
  }
}
