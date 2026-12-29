import * as THREE from 'three';
import { TIER } from '../render/tier';
import { CAMERA, PLAYER } from '../config';
import { clamp, damp, smooth, wrapAngle } from '../rng';
import type { LoopHandle, Sound } from '../audio/sound';
import type { Input } from '../input';
import type { Picture } from '../render/picture';
import type { Line, Screen } from '../ui/screen';
import type { Haven, Stage } from '../world/stage';
import type { Cut } from '../world/models';
import { Album } from './album';
import { Finder } from './finder';
import { Held } from './held';
import { Player } from './player';
import { fresh, saveState, type State } from './state';
import type { Prey } from './walker';

export type Mode = 'menu' | 'drive' | 'walk' | 'caught' | 'lift' | 'end';
/** What the eye must really meet: a box in the object's own space, grown by a finger's width. */
export interface Target {
  obj: THREE.Object3D;
  box: THREE.Box3;
  /** the box itself is the shape; otherwise the drawn shape counts */ solid?: boolean;
}
/** `info`: tells something, nothing to press. `skip`: solids with this tag do not hide it. `miss`: how far beside it still counts, metres. */
export interface Thing {
  id: string;
  at: Target[];
  pos: () => THREE.Vector3;
  reach: number;
  label: () => string | null;
  hold?: number;
  info?: () => boolean;
  skip?: string;
  miss?: number;
  use: () => void;
}
/** Something a photo can change. `move`: where it is now, when it moves. */
export interface Subject {
  id: string;
  text: string;
  mid: THREE.Vector3;
  skip: string;
  range: number;
  on: () => boolean;
  hit: () => void;
  move?: (mid: THREE.Vector3) => void;
}
interface Timer {
  t: number;
  f: () => void;
}

/** What is the same in every area: Maren's body, hands, camera, light, voice, what she can use, being caught, and saving. */
export abstract class Play {
  mode: Mode = 'menu';
  state: State = fresh(0);
  readonly player: Player;
  readonly finder: Finder;
  readonly held: Held;
  time = 0;
  readonly torch = new THREE.SpotLight(0xdfeaff, 0, 46, 0.42, 0.55, 1.35);
  protected dash = new THREE.PointLight(0xb9d2ff, 0, 2.2, 1.6);
  protected flash = new THREE.PointLight(0xe8f2ff, 0, 40, 1.3);
  protected torchOn = true;
  protected things: Thing[] = [];
  protected subjects: Subject[] = [];
  protected timers: Timer[] = [];
  protected holdT = 0;
  protected holdBusy = false;
  protected lockId: string | null = null;
  protected haven: Haven | null = null;
  protected fear = 0;
  protected walls: { from: Cut; to: number; rate: number }[] = [];
  protected guideT = 0;
  protected lost = 0;
  protected loading = 0;
  protected breathCool = 0;
  protected gripped = 0;
  protected kept: State | null = null;
  onEnd: () => void = () => {};
  onPause: () => void = () => {};
  constructor(
    protected stage: Stage,
    protected view: THREE.PerspectiveCamera,
    protected pic: Picture,
    protected sound: Sound,
    protected input: Input,
    protected ui: Screen,
    readonly album: Album = new Album(),
  ) {
    const L = stage;
    view.rotation.order = 'YXZ';
    this.player = new Player(L);
    this.finder = new Finder(view);
    this.held = new Held(L.models, L.scene);
    this.torch.castShadow = TIER.torch > 0;
    this.torch.userData['quick'] = true;
    this.torch.shadow.mapSize.setScalar(TIER.torch || 1);
    this.torch.shadow.camera.near = 0.35;
    this.torch.shadow.bias = -0.002;
    L.scene.add(this.torch, this.torch.target, this.flash, this.dash);
    this.player.onStep = (s, run) => {
      sound.play(`step_${s}`, { gain: run ? 0.75 : 0.42 });
    };
  }
  // ---------------------------------------------------------------- what each area decides for itself
  abstract update(dt: number): void;
  abstract begin(s: State | null): void;
  abstract restore(s: State): void;
  abstract toMenu(): void;
  /** the one thing to do now, and where */
  abstract aimOf(): { text: string; at: THREE.Vector3 };
  /** where more film is, said in the hints */
  protected abstract readonly filmAt: string;
  /** a photo was taken; `hit` is what it changed */
  protected abstract shot(hit: Subject | null): void;
  /** the head of what has her, moved on by `dt` */
  protected abstract grasp(dt: number): THREE.Vector3;
  /** shaking of the view from machines, 0 is none */
  protected shake(): number {
    return 0;
  }
  protected holding(_t: Thing, _dt: number, _first: boolean): void {
    /* most things only need time */
  }
  protected let(_t: Thing): void {
    /* let go too early */
  }
  /** moving things that stop the flashlight */
  protected bodies(): { x: number; z: number }[] {
    return [];
  }
  protected locked(_id: string): void {
    /* the finder has found something */
  }
  /** Where she wakes, and what she still has, after being caught. */
  protected back(): State {
    return structuredClone(this.kept ?? this.state);
  }
  // ---------------------------------------------------------------- helpers
  protected after(t: number, f: () => void): void {
    this.timers.push({ t, f });
  }
  protected lines(l: readonly Omit<Line, 'after'>[], after?: () => void): void {
    this.ui.interrupt();
    l.forEach((x, i) => this.ui.say({ ...x, ...(i === l.length - 1 && after ? { after } : {}) } as Line));
  }
  protected teach(k: string): boolean {
    if (this.state.taught.includes(k)) return false;
    this.state.taught.push(k);
    return true;
  }
  protected once(k: string, f: () => void): void {
    if (this.teach(`once:${k}`)) f();
  }
  protected save(): void {
    if (this.player.trapped) return;
    this.state.x = this.player.pos.x;
    this.state.z = this.player.pos.z;
    this.state.yaw = this.player.yaw;
    saveState(this.state);
  }
  /** The box around everything visible in an object, in the object's own space. */
  protected target(obj: THREE.Object3D, pad: number, box?: THREE.Box3): Target {
    if (box) return { obj, box, solid: true };
    const b = new THREE.Box3(),
      inv = new THREE.Matrix4(),
      g = new THREE.Box3();
    obj.updateWorldMatrix(true, true);
    inv.copy(obj.matrixWorld).invert();
    obj.traverse((o) => {
      if (!(o instanceof THREE.Mesh) || o.name.startsWith('col_')) return;
      const geo = o.geometry as THREE.BufferGeometry;
      geo.computeBoundingBox();
      g.copy(geo.boundingBox!).applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld));
      b.union(g);
    });
    return { obj, box: b.expandByScalar(pad) };
  }
  protected thing(
    id: string,
    reach: number,
    at: Target[],
    label: () => string | null,
    use: () => void,
    o: { hold?: number; info?: () => boolean; skip?: string; miss?: number } = {},
  ): Thing {
    return {
      id,
      reach,
      at,
      label,
      use,
      ...o,
      pos: () => {
        const t = at[0]!;
        return t.box.getCenter(new THREE.Vector3()).applyMatrix4((t.obj.updateWorldMatrix(true, false), t.obj.matrixWorld));
      },
    };
  }
  protected teachRoll(): void {
    if (this.state.film === 0) this.ui.hint(this.input.name('load'), 'Put in the new roll', 9);
    else if (this.teach('roll')) this.ui.hint(this.input.name('load'), 'Puts in a new roll when the camera is empty', 8);
  }
  /** A new roll goes in: two seconds in which there is no camera. */
  protected loadFilm(): void {
    const S = this.state;
    if (!S.camera || this.loading > 0) return;
    if (S.film > 0) {
      this.ui.hint('Film', `Still ${S.film} ${S.film === 1 ? 'photo' : 'photos'} on this roll. Use them first`, 4);
      return;
    }
    if (S.rolls <= 0) {
      this.ui.hint('Film', `No spare roll. There are more ${this.filmAt}`, 6);
      return;
    }
    this.raise(false);
    this.loading = CAMERA.loadS;
    this.held.show('r', CAMERA.loadS + 0.3);
    this.held.show('l', CAMERA.loadS);
    this.sound.play('film_load');
    this.ui.clearHint();
  }
  // ---------------------------------------------------------------- photographs
  protected framed(): Subject | null {
    const p = new THREE.Vector3(),
      e = this.view.position;
    let best: Subject | null = null,
      bd = CAMERA.frame;
    for (const s of this.subjects) {
      if (!s.on()) continue;
      s.move?.(s.mid);
      if (s.mid.distanceTo(e) > s.range) continue;
      p.copy(s.mid).project(this.view);
      if (p.z > 1) continue;
      const d = Math.max(Math.abs(p.x) * 1.15, Math.abs(p.y));
      if (d > bd || !this.stage.solids.clear(e.x, e.y, e.z, s.mid.x, s.mid.y, s.mid.z, s.skip)) continue;
      bd = d;
      best = s;
    }
    return best;
  }
  protected shoot(): void {
    const S = this.state;
    if (!this.finder.open || this.finder.cool > 0) return;
    if (S.film <= 0) {
      this.sound.play('camera_empty');
      this.finder.cool = 0.5;
      if (S.rolls > 0) this.ui.hint(this.input.name('load'), 'The roll is empty. Put in a new one', 8);
      else {
        this.once('empty', () =>
          this.lines([{ who: 'maren', name: 'Maren', text: `No film left, and no spare roll. There are more ${this.filmAt}.` }]),
        );
        this.ui.hint('Film', `No spare roll. There are more ${this.filmAt}`, 7);
      }
      return;
    }
    const hit = this.framed();
    S.film--;
    S.photos++;
    this.after(0.4, () => saveState(this.state));
    this.finder.shutter();
    const beam = this.torch.intensity;
    this.torch.intensity = beam * 0.3;
    this.flash.intensity = 3;
    this.flash.position.copy(this.view.position).add(new THREE.Vector3(0, 0.2, 0));
    const print = this.album.add(this.pic.snap(), hit ? hit.text : 'Nothing changed.', S.seconds);
    this.torch.intensity = beam;
    this.sound.play('shutter');
    this.flash.intensity = 55;
    this.after(0.8, () => this.ui.print(print));
    this.after(0.35, () => this.sound.play('film_wind', { gain: 0.6 }));
    this.ui.clearHint();
    if (S.photos === 1) this.after(6, () => this.ui.hint('Film', `A roll has 6 photos. Spare rolls are ${this.filmAt}`, 10));
    if (S.photos === 2) this.after(5, () => this.ui.hint(this.input.name('album'), 'Look at the photos you have taken', 7));
    if (S.film === 1) this.after(1.2, () => this.ui.hint('Film', 'Last photo on this roll', 5));
    if (S.film === 0)
      this.after(1.6, () => {
        if (S.film === 0)
          this.ui.hint(
            S.rolls ? this.input.name('load') : 'Film',
            S.rolls ? 'The roll is empty. Put in a new one' : `Empty, and no spare roll. There are more ${this.filmAt}`,
            9,
          );
      });
    if (hit) hit.hit();
    this.shot(hit);
  }
  protected raise(up: boolean): void {
    if (up && (!this.state.camera || this.loading > 0)) return;
    if (up) this.ui.noPrint();
    if (this.finder.set(up)) {
      this.held.raise(up);
      this.sound.play(up ? 'camera_raise' : 'camera_lower', { gain: 0.6 });
    }
  }
  // ---------------------------------------------------------------- being caught
  protected prey(): Required<Prey> {
    const P = this.player,
      p = P.pos;
    return { x: p.x, y: p.y, z: p.z, noise: P.noise(), torch: this.torchOn && !this.finder.open, yaw: P.yaw, vx: P.vx, vz: P.vz };
  }
  protected caught(why = 'It reached you.', sec = 1.45): void {
    if (this.mode !== 'walk') return;
    this.mode = 'caught';
    this.sound.play('caught');
    this.ui.hush();
    this.ui.prompt('', '');
    this.ui.clearHint();
    this.raise(false);
    const n = this.state.caught + 1;
    this.held.hide();
    this.gripped = 1;
    /* Black only when its face has arrived. */ this.after(sec, () => this.ui.fade(1, 0.16));
    this.after(sec + 0.85, () => {
      const c = document.createElement('p');
      c.textContent = why;
      const d = document.createElement('p');
      d.textContent = 'You wake at the last warm light.';
      this.ui.card(c.outerHTML + d.outerHTML);
    });
    this.after(sec + 3.3, () => {
      const back: State = { ...this.back(), caught: n, taught: [...this.state.taught], seconds: this.state.seconds };
      this.ui.card(null);
      this.restore(back);
      this.ui.fade(0, 1.4);
    });
  }
  /** Her view is pulled round to the thing that has her. */
  protected grip(dt: number): void {
    const V = this.view,
      h = this.grasp(dt).sub(V.position),
      k = 1 - Math.exp(-13 * dt),
      calm = this.ui.settings.calm ? 0 : 0.012;
    V.rotation.order = 'YXZ';
    V.rotation.y += wrapAngle(Math.atan2(-h.x, -h.z) - V.rotation.y) * k;
    V.rotation.x += (Math.atan2(h.y, Math.hypot(h.x, h.z)) - V.rotation.x) * k;
    V.rotation.z = Math.sin(this.time * 41) * calm;
    V.fov = damp(V.fov, 56, 6, dt);
    V.updateProjectionMatrix();
  }
  protected keep(): void {
    this.save();
    this.kept = structuredClone(this.state);
  }
  /** The part of a restart that is the same everywhere. */
  protected reset(s: State): void {
    this.state = structuredClone(s);
    this.kept = structuredClone(s);
    this.timers = [];
    this.walls = [];
    this.gripped = 0;
    this.ui.hush();
    this.finder.drop();
    this.held.raise(false);
    this.mode = 'walk';
    this.ui.clearHint();
    this.ui.noPrint();
    this.view.fov = PLAYER.fov;
    this.view.updateProjectionMatrix();
    this.loading = 0;
    this.held.driving(false);
    this.held.hide();
    this.held.hasCamera = s.camera;
  }
  retry(): void {
    if (this.mode === 'walk' && this.kept) this.restore({ ...this.back(), taught: this.state.taught });
  }
  protected theme: LoopHandle | null = null;
  protected music(on: boolean): void {
    if (on) this.theme ??= this.sound.loop('theme', { bus: 'music' });
    else {
      this.theme?.stop(2.5);
      this.theme = null;
    }
  }
  // ---------------------------------------------------------------- every frame
  /** Clocks, text, and everything that is dissolving. */
  protected tick(dt: number, cuts: readonly Cut[]): void {
    this.time += dt;
    for (const t of [...this.timers])
      if ((t.t -= dt) <= 0) {
        this.timers.splice(this.timers.indexOf(t), 1);
        t.f();
      }
    for (const c of cuts) {
      const cast = c.value < 0.35;
      if (c.root.userData['cast'] !== cast) {
        c.root.userData['cast'] = cast;
        c.root.traverse((o) => {
          if (o instanceof THREE.Mesh) o.castShadow = cast;
        });
      }
    }
    for (const w of [...this.walls]) {
      w.from.value = Math.min(w.to, w.from.value + dt * w.rate);
      if (w.from.value >= w.to) this.walls.splice(this.walls.indexOf(w), 1);
    }
    this.flash.intensity = damp(this.flash.intensity, 0, 16, dt);
    if (this.mode !== 'menu') this.ui.update(dt);
    if (this.input.take('skip')) this.ui.skip();
  }
  protected get look(): [number, number] {
    const I = this.input,
      k = this.ui.settings.sens * (this.finder.open ? 0.55 : 1);
    return [I.lookX * k, I.lookY * k * (this.ui.settings.invert ? -1 : 1)];
  }
  /** Her ears, and the last step of the picture. `danger`: 0 calm, 1 about to be caught. */
  protected senses(dt: number, danger: number): void {
    const V = this.view,
      u = this.pic.u;
    this.flash.position.copy(V.position).add(new THREE.Vector3(0, 0.2, 0));
    u.uDark.value = this.finder.dark;
    this.fear = damp(this.fear, this.mode === 'walk' ? smooth(0.35, 1, danger) : 0, 3, dt);
    u.uFear.value = this.fear;
    u.uGrain.value = this.ui.settings.grain ? 1 : 0;
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(V.quaternion),
      up = new THREE.Vector3(0, 1, 0).applyQuaternion(V.quaternion);
    this.sound.setListener(V.position.toArray(), f.toArray(), up.toArray());
  }
  protected key(): string {
    return this.input.name('use');
  }
  /** Walking, looking, the camera at her eye, and her hands: everything she does with her own body. */
  protected body(dt: number, lx: number, ly: number): void {
    const I = this.input,
      P = this.player,
      S = this.state,
      V = this.view;
    S.seconds += dt;
    P.reduceMotion = this.ui.settings.calm;
    const busy = this.mode === 'lift' || this.holdBusy;
    if (S.camera && this.mode === 'walk') {
      if (this.ui.settings.toggle && I.way !== 'touch') {
        if (I.take('raise')) this.raise(!this.finder.raised);
      } else this.raise(I.held.has('raise'));
    }
    if (this.loading > 0 && (this.loading -= dt) <= 0) {
      this.loading = 0;
      S.rolls--;
      S.film = CAMERA.shots;
      this.save();
      this.ui.hint('Film', 'New roll in. 6 photos', 4);
    }
    if (I.take('load')) this.loadFilm();
    this.finder.update(dt);
    if (I.take('shoot') && this.finder.raised) this.shootWish = 0.7;
    this.shootWish -= dt;
    if (this.shootWish > 0 && this.finder.open && this.finder.cool <= 0) {
      this.shootWish = 0;
      this.shoot();
    }
    P.turn(lx, ly, 1);
    P.move(dt, I, this.finder.raised ? PLAYER.finderWalk / PLAYER.walk : 1, busy);
    const calm = this.ui.settings.calm ? 0.15 : 1,
      rattle = this.shake() * calm,
      sh = this.fear * (this.ui.settings.calm ? 0 : 0.0035) + rattle;
    V.position.copy(P.eye);
    V.rotation.set(
      P.pitch + Math.sin(this.time * 31) * sh,
      P.yaw + Math.sin(this.time * 27 + 2) * sh,
      Math.sin(this.time * 47) * rattle * 0.6,
    );
    V.position.y += Math.sin(this.time * 61) * rattle * 0.35;
    V.updateMatrixWorld();
    if (I.take('light')) {
      this.torchOn = !this.torchOn;
      this.held.show('l', 1.1);
      this.sound.play('lever', { gain: 0.25, rate: 1.9 });
    }
    if (this.finder.open) {
      const f = this.framed();
      if (f?.id !== this.lockId) {
        this.lockId = f?.id ?? null;
        if (f) this.sound.play('pickup', { gain: 0.16, rate: 2 });
      }
      this.ui.finder(true, S.film);
      const u = this.pic.u;
      u.uLock.value = damp(u.uLock.value, f ? 1 : 0, 16, dt);
      if (f && S.film && this.teach('shoot')) this.ui.hint(I.name('shoot'), 'Take the photo to make it so', 12);
      if (f) this.locked(f.id);
    } else {
      this.lockId = null;
      this.ui.finder(false, 0);
    }
    this.ui.film(S.camera && !this.finder.open ? { left: S.film, rolls: S.rolls, loading: this.loading / CAMERA.loadS } : null);
    if (this.mode === 'walk') this.interact(dt);
    else this.ui.prompt('', '');
  }
  protected shootWish = 0;
  protected ray = new THREE.Ray();
  protected inv = new THREE.Matrix4();
  protected hitAt = new THREE.Vector3();
  protected caster = new THREE.Raycaster();
  protected hits: THREE.Intersection[] = [];
  protected onLever: Thing | null = null;
  /** Where the line of sight meets the drawn shape. A thin or small thing also counts when it is missed by less than two fingers. */
  protected touch(g: Target, reach: number, miss: number): number {
    const V = this.view,
      C = this.caster;
    C.layers.enableAll();
    C.far = reach;
    for (let i = 0; i < 9; i++) {
      C.ray.origin.copy(V.position);
      C.ray.direction.set(0, 0, -1);
      if (i) {
        const a = (i * Math.PI) / 4,
          r = miss / Math.max(0.5, this.hitAt.distanceTo(V.position));
        C.ray.direction.set(Math.cos(a) * r, Math.sin(a) * r, -1).normalize();
      }
      C.ray.direction.applyQuaternion(V.quaternion);
      this.hits.length = 0;
      C.intersectObject(g.obj, true, this.hits);
      const h = this.hits.find((k) => !k.object.name.startsWith('col_'));
      if (h) {
        this.hitAt.copy(h.point);
        return h.distance;
      }
    }
    return -1;
  }
  /** How far along the line of sight a thing is met, or -1. The line must really touch it, and nothing solid may be in between. */
  protected aim(t: Thing): number {
    const V = this.view,
      e = V.position;
    let best = -1;
    for (const g of t.at) {
      this.ray.origin.copy(e);
      this.ray.direction.set(0, 0, -1).applyQuaternion(V.quaternion);
      g.obj.updateWorldMatrix(true, false);
      this.ray.applyMatrix4(this.inv.copy(g.obj.matrixWorld).invert());
      if (g.box.containsPoint(this.ray.origin)) this.hitAt.copy(e);
      else {
        if (!this.ray.intersectBox(g.box, this.hitAt)) continue;
        this.hitAt.applyMatrix4(g.obj.matrixWorld);
      }
      let d = this.hitAt.distanceTo(e);
      if (d > t.reach || (best >= 0 && d > best)) continue;
      if (!g.solid && (d = this.touch(g, t.reach, t.miss ?? 0.028)) < 0) continue;
      const h = this.hitAt;
      const k = Math.max(0, d - 0.35) / (d || 1);
      if (
        d > 0.5 &&
        !this.stage.solids.clear(
          e.x,
          e.y,
          e.z,
          e.x + (h.x - e.x) * k,
          e.y + (h.y - e.y) * k,
          e.z + (h.z - e.z) * k,
          t.skip ?? '\0',
        )
      )
        continue;
      best = d;
    }
    return best;
  }
  protected interact(dt: number): void {
    let best: Thing | null = null,
      near = 1e9;
    if (!this.finder.raised && this.loading <= 0)
      for (const t of this.things) {
        if (!t.label()) continue;
        const d = this.aim(t);
        if (d >= 0 && d < near) {
          near = d;
          best = t;
        }
      }
    /* A hand that is already on the lever stays there, however much the engine shakes her. */
    const grip = this.onLever;
    if (!best && grip && this.holdBusy && this.input.held.has('use')) {
      const c = grip.pos().sub(this.view.position),
        d = c.length();
      if (d < grip.reach + 0.3 && c.divideScalar(d).dot(this.player.forward()) > 0.955) best = grip;
    }
    this.onLever = best?.hold ? best : null;
    this.ui.dot(!this.finder.open, !!best);
    if (!best) {
      this.ui.prompt('', '');
      this.holdT = 0;
      this.holdBusy = false;
      return;
    }
    const label = best.label()!;
    if (best.info?.()) {
      this.ui.prompt('Film', label.replace('Film. ', ''));
      return;
    }
    if (best.hold) {
      if (this.input.held.has('use')) {
        const first = this.holdT === 0;
        this.holdT += dt;
        this.holdBusy = true;
        this.holding(best, dt, first);
        this.ui.prompt(
          this.key(),
          Number.isFinite(best.hold) ? `${label} ${Math.min(99, Math.round((this.holdT / best.hold) * 100))}%` : label,
        );
        if (this.holdT >= best.hold) {
          this.holdT = 0;
          this.holdBusy = false;
          best.use();
        }
        return;
      }
      if (this.holdT > 0) this.let(best);
      this.holdT = 0;
      this.holdBusy = false;
    }
    this.ui.prompt(this.key(), label);
    if (!best.hold && this.input.take('use')) {
      this.held.use();
      best.use();
    }
  }
  protected guide(dt: number): void {
    const t = this.aimOf().at;
    if (this.input.take('guide')) {
      this.guideT = 5;
      this.ui.remind();
      this.lost = 0;
    }
    this.lost += dt;
    if (this.lost > 75) {
      this.lost = 0;
      if (this.guideT <= 0) this.ui.hint(this.input.name('guide'), 'Show the way', 5);
    }
    this.guideT -= dt;
    if (this.guideT <= 0 || this.finder.open) {
      this.ui.marker(0, 0, false);
      return;
    }
    const m = Math.round(t.distanceTo(this.view.position)),
      v = t.clone().project(this.view);
    let x = v.x,
      y = v.y;
    if (v.z > 1) {
      x = -x;
      y = -1;
      const k = Math.max(Math.abs(x), 0.01);
      x = (x / k) * 0.9;
    }
    this.ui.marker(
      (clamp(x, -0.92, 0.92) * 0.5 + 0.5) * innerWidth,
      (0.5 - clamp(y, -0.85, 0.85) * 0.5) * innerHeight,
      true,
      `${m} m`,
    );
  }
  protected beamLen = 10;
  /** How far the flashlight reaches before it meets something. */
  protected beam(p: THREE.Vector3, f: THREE.Vector3): number {
    const L = this.stage,
      who = this.bodies(),
      far = Math.max(0.4, L.solids.reach(p, f, 14));
    for (let d = 0.4; d < far; d += d < 4 ? 0.3 : 0.8) {
      const x = p.x + f.x * d,
        z = p.z + f.z * d;
      if (p.y + f.y * d < L.land.height(x, z)) return d;
      for (const o of who) if (Math.hypot(x - o.x, z - o.z) < 0.4) return d;
    }
    return far;
  }
  /** The flashlight in her hand. */
  protected light(): void {
    const t = this.torch,
      V = this.view;
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(V.quaternion),
      r = new THREE.Vector3(1, 0, 0).applyQuaternion(
        V.quaternion,
      ); /* The beam starts ahead of her hands, so it does not light them, and it is weaker on near things, as the eye would adjust. */
    const reach = this.beam(V.position, f);
    this.beamLen = damp(this.beamLen, reach, 7, 0.016);
    t.position
      .copy(V.position)
      .addScaledVector(r, -0.1)
      .add(new THREE.Vector3(0, -0.1, 0))
      .addScaledVector(f, Math.min(0.85, reach * 0.38));
    t.target.position.copy(V.position).addScaledVector(f, 12);
    t.angle = 0.5;
    t.penumbra = 0.75;
    t.distance = 42;
    t.decay = 1.3;
    t.intensity =
      this.mode === 'menu' || !this.torchOn || this.mode === 'end'
        ? 0
        : (this.finder.open ? 1.5 : 1.75) * Math.pow(clamp(this.beamLen - Math.min(0.85, this.beamLen * 0.38), 0.35, 12), 1.38);
    t.target.updateMatrixWorld();
  }
}
