import * as THREE from 'three';
import { CAMERA } from '../config';
import { clamp, damp } from '../rng';
import type { LoopHandle, Room, Sound, Theme } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Line, Screen } from '../ui/screen';
import type { Door, Floor, Lamp } from '../world/floor';
import { WARM } from '../world/floor';
import { BURN, type Cut, type Placed } from '../world/models';
import { Paths, type Net } from '../world/paths';
import type { Haven } from '../world/stage';
import type { Album } from './album';
import type { L } from './deepscript';
import { Mate } from './mate';
import { Play, type Subject, type Target, type Thing } from './play';
import type { State } from './state';

export const V3 = (x: number, y: number, z: number): THREE.Vector3 => new THREE.Vector3(x, y, z);
/* Her upper arm hangs a little forward, the elbow bends the way an elbow bends, and the lantern hangs straight down from the fist. */
const UP = new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), -0.3),
  FORE = new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), -0.95);
interface Kept {
  films: string[];
  doors: string[];
  notes: string[];
}
/** What Areas 3, 4 and 5 have in common: rooms with doors, films, papers, warm lights, a lift, Tess with her lantern, and the sounds of an empty building. */
export abstract class Under extends Play {
  readonly paths: Paths;
  readonly tess: Mate | null;
  protected mates: Mate[] = [];
  protected quake = 0;
  protected lift = { k: 0, to: 0, down: false };
  protected liftDoors: Placed | null;
  protected lantern: { placed: Placed; lamp: Lamp; haven: Haven } | null = null;
  /** the lantern is in her hand, not on the floor */ protected carried = true;
  private hum: { l: Lamp; h: LoopHandle }[] = [];
  private still = 20;
  protected films = new Map<string, Placed>();
  protected abstract readonly theme2: Theme;
  protected loops: LoopHandle[] = [];
  constructor(
    readonly level: Floor,
    view: THREE.PerspectiveCamera,
    pic: Picture,
    sound: Sound,
    input: Input,
    ui: Screen,
    album: Album,
    net: Net,
    o: { lift: boolean; tess: boolean },
  ) {
    super(level, view, pic, sound, input, ui, album);
    const M = level.models,
      R = level.scene;
    this.liftDoors = o.lift ? M.place('lab_lift_doors', R, [0, 0, 0.1]) : null;
    if (o.lift) this.liftSolid = level.solids.add(0, 0.1, 0.95, 0.05, 0, 0, 2.2, 'liftdoor');
    this.paths = new Paths(level.land, level.solids, net);
    this.tess = o.tess
      ? new Mate('Tess', M.place('tess', R, [0.6, 0, 1.2]), this.paths, {
          idle: 'idle',
          walk: 'follow',
          talk: 'talk',
          pace: 1.55,
        })
      : null;
    if (this.tess) this.mates.push(this.tess);
    if (o.tess) {
      const placed = M.place('lantern', R, [0, 0, 0], { shadow: false }),
        lamp = level.lamp('lift', V3(0, 1, 1), WARM, 6, 8.5, {
          on: true,
          flicker: 0.14,
          glow: level.own(placed.root),
          bright: 1,
        }),
        haven: Haven = { name: 'tess', x: 0, z: 1, r: 2.7, on: true };
      level.havens.push(haven);
      this.lantern = { placed, lamp, haven };
    }
  }
  private liftSolid: { on: boolean } | null = null;
  /** The things this area has to remember about films, doors and papers. */
  protected abstract get kit(): Kept;
  protected abstract people(): Record<string, () => THREE.Vector3>;
  protected abstract where(): Room;
  // ---------------------------------------------------------------- words
  /** A voice comes from where the speaker stands. */
  protected voiced(l: L): Omit<Line, 'after'> {
    const p = this.people()[l.name]?.();
    return p ? { ...l, pos: [p.x, p.y, p.z] } : l;
  }
  protected say(l: readonly L[], after?: () => void): void {
    this.lines(
      l.map((x) => this.voiced(x)),
      after,
    );
  }
  /** Says it only when nobody else is speaking; otherwise not at all. */
  protected mutter(k: string, l: readonly L[]): void {
    if (!this.ui.busy) this.once(k, () => this.say(l));
  }
  protected hintCam(text = 'Look through the camera'): void {
    this.ui.hint(this.input.name('raise'), text, 8);
  }
  // ---------------------------------------------------------------- things that every area has
  protected T(o: THREE.Object3D, pad = 0.03): Target[] {
    return [this.target(o, pad)];
  }
  protected doorThing(d: Door, o: { shut?: () => string | null; use?: () => void } = {}): Thing {
    return this.thing(
      `door_${d.id}`,
      2.1,
      this.T(d.leaf, 0.01),
      () => (d.to ? null : (o.shut?.() ?? 'Open the door')),
      () => (o.use ?? (() => this.openDoor(d)))(),
      { skip: `door_${d.id}` },
    );
  }
  protected openDoor(d: Door, sound = d.placed.root.name === 'ward_door' ? 'door_wood' : 'door_steel'): void {
    d.to = 1;
    if (!this.kit.doors.includes(d.id)) this.kit.doors.push(d.id);
    this.sound.play(sound, { pos: d.mid.toArray() });
    d.shut.on = false;
    this.paths.rebuild(d.mid.x, d.mid.z, 2);
  }
  /** A roll of film. `always`: the shelf never gets empty. */
  protected film(id: string, x: number, y: number, z: number, rot: number, always = false): Thing {
    const p = this.level.models.place('film_box', this.level.scene, [x, y, z], { rot });
    this.films.set(id, p);
    const full = (): boolean => this.state.rolls >= CAMERA.rolls;
    return this.thing(
      `film_${id}`,
      2.1,
      this.T(p.root),
      () =>
        !always && this.kit.films.includes(id)
          ? null
          : full()
            ? 'Film. You carry two spare rolls, that is enough'
            : `Take a spare roll of film (you carry ${this.state.rolls})`,
      () => {
        if (!always) {
          this.kit.films.push(id);
          p.root.visible = false;
        }
        this.state.rolls++;
        this.sound.play('pickup');
        this.held.show('r', 1);
        this.save();
        this.teachRoll();
      },
      { info: full, skip: 'shelf_unit' },
    );
  }
  /** Something to read. */
  protected paper(
    id: string,
    p: Placed,
    label: string,
    lines: readonly L[],
    o: { sound?: string; first?: () => void; on?: () => boolean; skip?: string } = {},
  ): Thing {
    return this.thing(
      id,
      2.1,
      this.T(p.root, 0.02),
      () => (o.on && !o.on() ? null : label),
      () => {
        const first = !this.kit.notes.includes(id);
        if (first) this.kit.notes.push(id);
        this.sound.play(o.sound ?? 'book_page', { pos: p.root.position.toArray() });
        this.ui.hush();
        this.say(lines);
        if (first) {
          o.first?.();
          this.save();
        }
      },
      o.skip ? { skip: o.skip } : {},
    );
  }
  private keyT: { p: Placed; at: THREE.Vector3; out: THREE.Vector3; t: number; then: () => void } | null = null;
  /** The key goes into the lock, turns, and only then something opens. `out`: the direction from the lock to her. */
  protected turnKey(p: Placed, at: THREE.Vector3, out: THREE.Vector3, then: () => void): void {
    if (this.keyT) return;
    p.root.visible = true;
    p.root.position.copy(at).addScaledVector(out, 0.2);
    p.root.rotation.set(0, Math.atan2(-out.x, -out.z), 0, 'YXZ');
    this.keyT = { p, at: at.clone(), out: out.clone(), t: 0, then };
    this.held.show('r', 1.8);
    this.after(0.45, () => this.sound.play('key_turn', { pos: at.toArray() }));
  }
  private keys(dt: number): void {
    const k = this.keyT;
    if (!k) return;
    k.t += dt;
    const into = clamp(k.t / 0.4, 0, 1),
      turn = clamp((k.t - 0.55) / 0.45, 0, 1);
    k.p.root.position.copy(k.at).addScaledVector(k.out, 0.2 - 0.155 * into * into);
    k.p.root.rotation.z = (turn * Math.PI) / 2;
    if (k.t > 1.2) {
      this.keyT = null;
      k.p.root.visible = false;
      k.then();
    }
  }
  protected get turning(): boolean {
    return this.keyT !== null;
  }
  // ---------------------------------------------------------------- the light in her hand
  private carry(dt: number): void {
    const N = this.lantern,
      t = this.tess;
    if (!N || !t) return;
    void dt;
    if (this.carried) {
      const P = t.placed;
      P.node('upperarm_r').quaternion.multiply(UP);
      P.node('forearm_r').quaternion.multiply(FORE);
      P.root.updateWorldMatrix(true, true);
      const h = P.at('hand_r'),
        sway = Math.sin(this.time * 1.9) * 0.05,
        L = N.placed.root;
      L.position.set(h.x, h.y - 0.38, h.z);
      L.rotation.set(sway, t.yaw, sway * 0.6);
    }
    const p = N.placed.root.position,
      r = this.level.room(p.x, p.z);
    N.lamp.pos.set(p.x, p.y + 0.2, p.z);
    N.haven.x = p.x;
    N.haven.z = p.z;
    if (r !== N.lamp.room) {
      N.lamp.room = r;
      N.lamp.box.copy(this.level.box(r));
    }
  }
  // ---------------------------------------------------------------- starting and leaving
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
  /** The part of a restart that all three areas share. */
  protected again(s: State): void {
    this.reset(s);
    const L = this.level,
      K = this.kit;
    this.music(false);
    this.sound.setTheme(this.theme2);
    this.sound.setDanger(0);
    this.quake = 0;
    this.lift.down = false;
    L.effects.clear();
    for (const d of L.doors.values()) {
      d.to = d.open = K.doors.includes(d.id) ? 1 : 0;
      d.shut.on = !d.to;
      d.ajar.on = !!d.to;
    }
    for (const [id, p] of this.films) p.root.visible = !K.films.includes(id);
    this.haven = null;
    this.torchOn = true;
    if (this.keyT) {
      this.keyT.p.root.visible = false;
      this.keyT = null;
    }
    this.quiet();
    this.player.put(s.x, s.z, s.yaw);
    this.view.position.copy(this.player.eye);
  }
  protected gates(open: boolean): void {
    this.lift.to = open ? 1 : 0;
    if (this.liftSolid) this.liftSolid.on = !open;
  }
  protected quiet(): void {
    for (const l of this.loops) l.stop(0.3);
    this.loops = [];
    for (const b of this.hum) b.h.stop(0.3);
    this.hum = [];
  }
  toMenu(): void {
    this.mode = 'menu';
    this.gripped = 0;
    this.timers = [];
    this.ui.hush();
    this.ui.card(null);
    this.ui.film(null);
    this.finder.drop();
    this.ui.noPrint();
    this.quiet();
    this.sound.setDanger(0);
    this.sound.setRoom('outdoor');
  }
  /** The card at the end of an area. Without a time it stays until the next area is ready, however long the files take. */
  protected ending(title: string, lines: readonly string[], sec = 0, then?: () => void): void {
    this.mode = 'end';
    this.quiet();
    this.ui.goal('');
    this.ui.film(null);
    this.ui.prompt('', '');
    this.music(true);
    this.ui.card(
      `<h2>${title}</h2>${lines
        .filter(Boolean)
        .map((l) => `<p>${l}</p>`)
        .join('')}`,
    );
    if (then) this.after(sec, then);
  }
  protected tally(): string {
    const S = this.state,
      m = Math.floor(S.seconds / 60),
      s = Math.floor(S.seconds % 60);
    return `${m} min ${s} s, ${S.photos} photos, caught ${S.caught === 1 ? 'once' : `${S.caught} times`}`;
  }
  // ---------------------------------------------------------------- every frame
  protected shake(): number {
    return this.quake * 0.012;
  }
  protected bodies(): { x: number; z: number }[] {
    return this.mates.filter((m) => m.placed.root.visible).map((m) => m.pos);
  }
  /** monsters, for people who walk */ protected abstract dread(): { x: number; z: number }[];
  /** 0 calm, 1 about to be caught */ protected abstract danger(): number;
  /** Everything only this area does. */
  protected abstract live(dt: number): void;
  /** Moving parts, also while she is caught or waits. */
  protected abstract parts(dt: number): void;
  /** other things that can dissolve, besides false walls */ protected cutting(): Cut[] {
    return [];
  }
  protected mateSpeed(_m: Mate): number {
    return 1.6;
  }
  /** light on her face when something has her */ protected near = 0.8;
  update(dt: number): void {
    const V = this.view,
      P = this.player,
      L = this.level;
    this.tick(dt, [...L.cuts, ...this.cutting()]);
    for (const c of L.cuts) c.root.visible = c.value < 1;
    const [lx, ly] = this.look;
    L.calm = this.ui.settings.calm;
    this.quake = damp(this.quake, 0, 1.3, dt);
    if (this.mode === 'walk' || this.mode === 'lift') {
      this.body(dt, lx, ly);
      this.live(dt);
      if (this.mode === 'walk') {
        const d = this.danger();
        this.sound.setDanger(d);
        const h = L.havenAt(P.pos.x, P.pos.z);
        if (h && h !== this.haven) {
          if (d > 0.4) this.sound.play('relief', { gain: 0.6 });
          this.keep();
        }
        this.haven = h;
        this.guide(dt);
        this.ui.goal(this.aimOf().text);
        this.sound.setRoom(this.where(), 0.5);
      }
    }
    if (this.mode === 'caught' && this.gripped) this.grip(dt);
    const others = [...this.dread(), P.pos];
    for (const m of this.mates)
      if (m.placed.root.visible && this.mode !== 'menu') {
        m.talking = this.ui.speaking?.name === m.name;
        m.update(dt, this.mateSpeed(m), P.pos, [
          ...others,
          ...this.mates
            .filter((o) => o !== m && this.mates.indexOf(o) < this.mates.indexOf(m) && o.placed.root.visible)
            .map((o) => o.pos),
        ]);
      }
    this.carry(dt);
    this.keys(dt);
    this.parts(dt);
    if (this.liftDoors) {
      const k = (this.lift.k = damp(this.lift.k, this.lift.to, 2.4, dt));
      this.liftDoors.node('door_l').position.x = -k * 0.9;
      this.liftDoors.node('door_r').position.x = k * 0.9;
    }
    const onFoot = this.mode === 'walk' || this.mode === 'caught' || this.mode === 'lift';
    this.held.update(
      dt,
      V,
      lx,
      ly,
      P.steps + P.speed * 0.1,
      onFoot && !this.finder.open,
      { pitch: P.pitch, run: P.running && P.speed > 3 ? 1 : 0, stride: P.steps + P.phase },
      null,
    );
    this.dash.intensity =
      this.mode === 'walk' && this.torchOn
        ? (this.finder.raised && !this.finder.open ? 0.1 : 0.75) * clamp(this.beamLen / 2.2, 0.2, 1)
        : 0;
    this.dash.distance = 5;
    this.dash.position.copy(V.position).addScaledVector(P.forward(), Math.min(0.9, this.beamLen * 0.4));
    this.light();
    L.update(dt, this.time, V.position, innerHeight, V.fov);
    this.hums(dt);
    if (this.mode === 'caught' && this.gripped) {
      this.torch.intensity *= 0.12;
      this.dash.intensity = this.near;
      this.dash.position.copy(V.position).add(V3(0, 0.42, 0));
    }
    const u = this.pic.u;
    u.uFinder.value = this.finder.open ? 1 : 0;
    BURN.value = this.finder.open ? 1 : 0;
    this.senses(dt, this.danger());
  }
  protected shot(hit: Subject | null): void {
    this.ui.clearHint();
    if (hit) this.after(0.35, () => this.raise(false));
  }
  /** Can she see this point, within an angle of the middle of her view? */
  protected sees(x: number, y: number, z: number, a = 0.6): boolean {
    const e = this.view.position,
      d = V3(x, y, z).sub(e),
      l = d.length() || 1;
    return d.divideScalar(l).dot(this.player.forward()) > Math.cos(a) && this.level.solids.clear(e.x, e.y, e.z, x, y, z, 'mold');
  }
  protected close(x: number, z: number, r: number): boolean {
    const p = this.player.pos;
    return Math.hypot(p.x - x, p.z - z) < r;
  }
  // ---------------------------------------------------------------- what can be heard
  private hums(dt: number): void {
    if (this.mode !== 'walk' && this.mode !== 'lift') return;
    const p = this.view.position;
    for (const b of [...this.hum])
      if (b.l.level < 0.3 || b.l.pos.distanceTo(p) > 7) {
        b.h.stop(0.4);
        this.hum.splice(this.hum.indexOf(b), 1);
      }
    for (const l of this.level.tubes)
      if (l.level > 0.6 && this.hum.length < 2 && l.pos.distanceTo(p) < 5.5 && !this.hum.some((b) => b.l === l))
        this.hum.push({ l, h: this.sound.loop('tube_buzz', { pos: l.pos.toArray(), gain: l.sick ? 1 : 0.6 }) });
    /* The building settles: something far away ticks, or falls. Then it is quiet again. */ if (
      (this.still -= dt) < 0 &&
      this.danger() < 0.3
    ) {
      this.still = 18 + Math.random() * 30;
      const a = Math.random() * 6.283,
        r = 9 + Math.random() * 8;
      this.sound.play('settle', { pos: [p.x + Math.cos(a) * r, 2, p.z + Math.sin(a) * r] });
    }
  }
}
