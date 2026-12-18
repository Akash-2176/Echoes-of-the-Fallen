/* Level 1, "The Gate" (§13): the opening drive with the car radio, arrival at dusk, the guard
   hut and its keycard, Tess and Choice 1, the four relay towers and the desktop radio, the first
   Shadow Walker at nightfall, and the facility door. Everything here is assembly: the
   generators, systems and story each live in their own module; this file places them on the
   Ridge, routes the story's beats to the world, and draws each frame through the ink pipeline. */

import { BoxGeometry, Group, Mesh, PointLight, Vector3, type Object3D, type PerspectiveCamera } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import type { WebGPURenderer } from 'three/webgpu';
import type { World, System } from '../core/ecs';
import type { EventBus } from '../core/events';
import {
  DRIVE, DUSK_TO_NIGHT_S, FACILITY, GATE_BEATS as B, GATE_END_CARD, GATE_LEVEL as G, JOURNAL_PROP as J, RADIO, RIDGE_LAYOUT as L, WALKER_AI,
} from '../core/tuning';
import { CHUNKS_PER_SIDE, heightAt, type RidgeTerrain } from '../gen/terrain';
import { generateRidgeBuildings, ridgeBuildingsToThree, type BuildingData, type Vec3 } from '../gen/buildings';
import { buildRidgeProps, propToThree } from '../gen/props';
import { castWorkerSource } from '../gen/cast-client';
import { buildTess, type Tess } from '../gen/characters';
import { buildWalkerPartsCached, WalkerBodies } from '../gen/walker';
import { GeneratorCache, opfsStore } from '../gen/opfs-cache';
import { addContourHull } from '../render/ink/gbuffer';
import type { InkPipeline } from '../render/ink/pipeline';
import { TerrainLod } from '../render/terrain-lod';
import { generateKit, VegetationScatter, TRUNK_STRIDE, ROCK_STRIDE } from '../render/scatter';
import { InkRain, RidgeSky, rainForDread } from '../render/weather';
import { LakeWater } from '../render/water';
import { PhysicsSystem, PhysicsWorld } from '../systems/physics';
import { PlayerSystem } from '../systems/player';
import { FlashlightSystem } from '../systems/flashlight';
import { BatterySystem, placeBatteries } from '../systems/batteries';
import { InteractSystem } from '../systems/interact';
import { GamepadReader, HapticsSystem } from '../systems/gamepad';
import type { InputSystem } from '../systems/input';
import { buildHands, type HandsRig } from '../systems/hands';
import { Hud } from '../systems/hud';
import type { SaveData, SaveStore } from '../systems/save';
import { initNavigation, litBy, WalkerNavMesh, type LightSource } from '../systems/ai/navmesh';
import { WalkerRenderSystem, WalkerSystem } from '../systems/ai/walkers';
import { RidgeAudio } from '../audio/ridge-audio';
import { buildProgramme, stationTune, type Radio } from '../audio/radio';
import { isSpeaker, speakerLine } from '../audio/voices';
import { StoryBridge, type StoryLine } from '../story/bridge';
import level1 from '../story/level1.ink';
import { DrivePath } from './gate-drive';
import { GateBeats, type BeatAction, type GateUse } from './gate-beats';
import { DesktopRadio, desktopRadioSupported } from '../ui/desktop-radio';

export const VERSION = 1;

export interface GateDeps {
  renderer: WebGPURenderer;
  scene: import('three').Scene;
  camera: PerspectiveCamera;
  ink: InkPipeline;
  terrain: RidgeTerrain;
  world: World;
  input: InputSystem;
  hudCanvas: HTMLCanvasElement;
  live: HTMLElement;
  audio: { ctx: AudioContext; out: AudioNode } | null;
  store: SaveStore | null;
  save: SaveData;
  haptics: boolean;
}

/** What the evidence run reads (window.__echoesBoot.gate). */
export interface GateProbe {
  beat: string;
  elapsedS: number;
  night: number;
  feet: { x: number; y: number; z: number };
  mode: string;
  eyeY: number;
  drive: { s: number; done: boolean; dialKHz: number };
  flags: Record<string, unknown>;
  walkers: number;
  walkerSpawns: number;
  firstCrossing: boolean | null;
  ended: boolean;
  setupMs: Record<string, number>;
}

const v3 = (p: Vec3): Vector3 => new Vector3(p[0], p[1], p[2]);

export class GateLevel {
  readonly story: StoryBridge;
  readonly beats: GateBeats;
  readonly player: PlayerSystem;
  readonly flashlight: FlashlightSystem;
  readonly interact: InteractSystem;
  readonly hud: Hud;
  readonly setupMs: Record<string, number>;
  /** Seconds since arrival (dusk runs from here). */
  elapsedS = 0;
  ended = false;
  private driving = true;
  private driveT = 0;
  private dialKHz: number = RADIO.stations.ashmoor;
  private dialTouched = false;
  private lastRadioLine = '';
  private walkerDistance = Infinity;
  private voiceChain: Promise<void> = Promise.resolve();
  private timeS = 0;
  private pip: DesktopRadio | null = null;
  private radioOn = false;
  private walkerSpawns = 0;
  private crossRetryLeft = 0;
  private crossRetryIn = 0;
  /** Whether §13's first fence crossing found a place in front of Maren (null: not yet sent). */
  private firstCrossing: boolean | null = null;

  /** Called after each frame is drawn (the camera reads its photo then). */
  afterRender: (() => void) | null = null;
  /** Set by the facility: the facility door leads inside instead of ending the build. */
  onDoor: (() => void) | null = null;
  /** False while Maren is inside the facility: the Ridge is hidden and not drawn. */
  active = true;
  /** Everything the Ridge adds to the scene (hidden while inside), and its pooled lamps. */
  readonly ridgeObjects: Object3D[] = [];
  /** Battery pickups and recharging rooms (the facility adds its own). */
  batteries!: BatterySystem;

  private constructor(
    readonly d: GateDeps,
    readonly parts: {
      lod: TerrainLod; scatter: VegetationScatter; sky: RidgeSky; rain: InkRain; lake: LakeWater;
      physics: PhysicsWorld; buildings: Map<string, BuildingData>; car: Group; keycard: Group; pack: Group; portable: Group;
      tess: Tess | null; hands: HandsRig | null; walkers: WalkerSystem | null; audio: RidgeAudio | null;
      carRadio: Radio | null; pipRadio: Radio | null; drive: DrivePath; lamps: LightSource[]; lampLights: PointLight[];
    },
    story: StoryBridge, player: PlayerSystem, flashlight: FlashlightSystem, interact: InteractSystem, hud: Hud,
    setupMs: Record<string, number>,
  ) {
    this.story = story;
    this.player = player;
    this.flashlight = flashlight;
    this.interact = interact;
    this.hud = hud;
    this.setupMs = setupMs;
    this.beats = new GateBeats(story, (a) => this.onBeat(a));
  }

  /* ---------- Assembly ---------- */

  static async create(d: GateDeps): Promise<GateLevel> {
    const ms: Record<string, number> = {};
    const time = async <T>(name: string, f: () => T | Promise<T>): Promise<T> => {
      const t0 = performance.now();
      const r = await f();
      ms[name] = performance.now() - t0;
      return r;
    };
    const { scene, terrain, world, input } = d;
    const events = world.events;
    const cache = new GeneratorCache(await opfsStore());
    const before = new Set(scene.children);

    const lod = await time('terrainLod', () => new TerrainLod(terrain));
    scene.add(lod.mesh);
    const sky = new RidgeSky(scene);
    const rain = new InkRain(scene);
    const lake = new LakeWater(scene);
    d.ink.setZone('ridge');

    /* Buildings, props and the lamps. */
    const ridge = await time('buildings', () => generateRidgeBuildings(terrain));
    scene.add(ridgeBuildingsToThree(ridge));
    const lamps: LightSource[] = [];
    const lampLights: PointLight[] = [];
    for (const b of ridge.buildings) for (const l of b.lights) {
      if (!l.on) continue;
      const pl = new PointLight(l.colour, l.intensity, l.rangeM, 2);
      pl.position.set(l.pos[0], l.pos[1], l.pos[2]);
      scene.add(pl);
      lampLights.push(pl);
      lamps.push({ x: l.pos[0], y: l.pos[1], z: l.pos[2], radius: l.rangeM });
    }
    /* The facility reuses these lights inside (a fixed light count never recompiles a shader):
       top the pool up now, dark and out of the way, before the first frame is drawn. */
    while (lampLights.length < FACILITY.lightPool) {
      const pl = new PointLight('#ffffff', 0, FACILITY.lightPoolRangeM, 2);
      pl.position.set(0, -1000, 0);
      scene.add(pl);
      lampLights.push(pl);
    }
    const props = buildRidgeProps();
    const car = propToThree(props.car);
    const keycard = propToThree(props.keycard);
    const pack = propToThree(props.pack);
    const deadRadio = propToThree(props.deadRadio);
    const portable = propToThree(props.portableRadio);
    for (const g of [car, keycard, pack, deadRadio, portable]) { addContourHull(g); scene.add(g); }
    const hut = ridge.byName['guardHut']!;
    const place = (g: Group, b: BuildingData, anchor: string): void => {
      const a = b.anchors[anchor];
      if (!a) throw new Error(`Level 1: ${b.name} has no ${anchor}`);
      g.position.copy(v3(a.pos));
      g.rotation.y = a.rotY;
    };
    place(deadRadio, hut, 'radioAnchor');
    place(keycard, hut, 'keycardAnchor');
    keycard.visible = false;
    place(portable, hut, 'savePointAnchor');
    const journal = new Group();
    const book = new Mesh(new BoxGeometry(J.sizeM[0], J.sizeM[1], J.sizeM[2]), new MeshStandardNodeMaterial({ color: J.colour, roughness: J.roughness }));
    book.position.y = J.sizeM[1] / 2;
    journal.add(book);
    addContourHull(journal);
    scene.add(journal);
    place(journal, hut, 'journalAnchor');
    portable.visible = false;

    /* Trees and rocks. */
    const kit = await time('vegetation', () => generateKit());
    const scatter = await time('scatter', () => new VegetationScatter(terrain, kit));
    scene.add(scatter.group);

    /* Physics: terrain, buildings, and the trunks and rocks of every chunk near the grounds. */
    const physics = await time('physics', () => PhysicsWorld.create());
    physics.setTerrain(terrain);
    physics.addBoxes(ridge.colliders.map((c) => ({
      center: c.center, halfExtents: c.halfExtents, rotY: c.rotY, material: c.material as never, ...(c.tag ? { tag: c.tag } : {}),
    })));

    /* The drive, and Maren in the car. */
    const drive = new DrivePath(terrain.road);
    const start = drive.poseAt(0);
    const player = new PlayerSystem({ physics, input, events, spawn: { x: start.x, z: start.z, yaw: start.yaw }, terrain, camera: d.camera });
    player.lockControls({ yawDeg: DRIVE.lookYawMaxDeg, pitchDeg: DRIVE.lookPitchMaxDeg });
    for (const b of ridge.buildings) for (const lad of b.ladders) {
      player.addLadder({
        id: `${b.name}-ladder`, x: lad.bottom[0], z: lad.bottom[2], baseY: lad.bottom[1], topY: lad.top[1],
        rotY: Math.atan2(lad.normal[0], lad.normal[2]), widthM: lad.halfWidthM * 2, material: 'metal' as never,
      });
    }
    const flashlight = new FlashlightSystem({ input, view: player, events, physics, parent: scene, on: false });
    const interact = new InteractSystem({ input, view: player, events, physics });
    const batteries = new BatterySystem({ flashlight, events, feet: () => player.feet, interact, parent: scene });
    for (const b of ridge.buildings) for (const r of b.rooms) {
      if (!b.lights.some((l) => l.on)) continue;
      batteries.addRoom({ id: `${b.name}-${r.name}`, center: r.box.center, halfExtents: r.box.halfExtents, rotY: r.box.rotY, powered: true });
    }
    const batteryAnchors = ridge.buildings.flatMap((b) => Object.values(b.anchors).map((a) => a.pos));
    placeBatteries('ridge', batteryAnchors).forEach((p, i) => batteries.addPickup(`ridge-cell-${i}`, p));
    const pad = new GamepadReader();
    input.attachGamepad(pad);
    const hud = new Hud(d.hudCanvas, d.live, events);

    const audio: RidgeAudio | null = null, carRadio: Radio | null = null, pipRadio: Radio | null = null;

    /* Systems, in §10 order. */
    world.addSystem(new PhysicsSystem(physics, () => player.feet));
    world.addSystem(player);
    world.addSystem(interact);
    world.addSystem(flashlight);
    world.addSystem(batteries);
    if (d.haptics) world.addSystem(new HapticsSystem(pad, events));
    world.addSystem({ name: 'hud-device', phase: 'render', update: () => { hud.device = d.input.controls.device; } } satisfies System);
    world.addSystem(hud);

    const story = new StoryBridge(level1, events);
    story.fromSave(d.save);
    const level = new GateLevel(d, {
      lod, scatter, sky, rain, lake, physics, buildings: new Map(Object.entries(ridge.byName)), car, keycard, pack, portable,
      tess: null, hands: null, walkers: null, audio, carRadio, pipRadio, drive, lamps, lampLights,
    }, story, player, flashlight, interact, hud, ms);
    level.batteries = batteries;
    level.wire(events);
    world.addSystem(level.system());
    level.collectRidge(before);
    /* §10 "the opening drive streams the Ridge in as the car climbs": what the drive does not
       need is built behind it. */
    level.ready = level.buildLate(ridge.colliders, cache, time).then(() => { level.collectRidge(before); level.lateDone = true; }, (err: unknown) => {
      events.emit('level:error', { message: err instanceof Error ? err.message : String(err) });
    });
    return level;
  }

  /** Resolves when Tess, the hands and the Walkers are in the world. */
  ready: Promise<void> = Promise.resolve();
  private pendingTess = false;
  private pendingWalker = false;

  private async buildLate(
    colliders: ReadonlyArray<{ center: Vec3; halfExtents: Vec3; rotY: number }>,
    cache: GeneratorCache,
    time: <T>(name: string, f: () => T | Promise<T>) => Promise<T>,
  ): Promise<void> {
    const { d, parts: p, player, flashlight } = this;
    const { scene, terrain, world } = d;
    /* Audio: the car radio comes on DRIVE.radioOnAtS into the drive. */
    if (d.audio) {
      const programmes = programmeLines();
      const audio = await time('audio', () => RidgeAudio.create(d.audio!.ctx, d.audio!.out, {
        towers: L.towers.map(([x, z]) => ({ x, z, repaired: false })),
      }));
      audio.foley.setRainMode(this.driving ? 'car' : 'outdoor');
      const carRadio = await audio.createRadio({
        dialKHz: this.dialKHz,
        programmes: { ashmoor: buildProgramme(programmes.ashmoor), hollow: buildProgramme(programmes.hollow) },
        loop: true,
      });
      carRadio.setPower(this.driving && this.driveT >= DRIVE.radioOnAtS);
      p.audio = audio;
      p.carRadio = carRadio;
    }
    /* Trunks and rocks: Maren is in the car until the gate. */
    await time('colliders', () => {
    for (let cz = 0; cz < CHUNKS_PER_SIDE; cz++) for (let cx = 0; cx < CHUNKS_PER_SIDE; cx++) {
      const { trunks, rocks } = p.scatter.streamer.colliders(cx, cz);
      const caps = [];
      for (let i = 0; i < trunks.length; i += TRUNK_STRIDE) {
        const [x, y, z, r, h] = [trunks[i]!, trunks[i + 1]!, trunks[i + 2]!, trunks[i + 3]!, trunks[i + 4]!];
        caps.push({ center: [x, y + h / 2, z] as [number, number, number], halfHeight: h / 2, radius: r, material: 'wood' as never });
      }
      p.physics.addCylinders(caps);
      const boxes = [];
      for (let i = 0; i < rocks.length; i += ROCK_STRIDE) {
        boxes.push({
          center: [rocks[i]!, rocks[i + 1]!, rocks[i + 2]!] as [number, number, number],
          halfExtents: [rocks[i + 3]!, rocks[i + 4]!, rocks[i + 5]!] as [number, number, number],
          rotY: rocks[i + 6]!, material: 'concrete' as never,
        });
      }
      p.physics.addBoxes(boxes);
    }

    });
    /* Shadow Walkers first: they are the only late piece with a deadline (nightfall). */
    await time('navInit', () => initNavigation());
    const nav = await time('navmesh', () => WalkerNavMesh.build(terrain, {
      boxes: colliders.map((c) => ({ center: c.center, halfExtents: c.halfExtents, rotY: c.rotY })),
    }));
    nav.classify(p.lamps);
    const body = await time('walkerBody', () => buildWalkerPartsCached(cache));
    const bodies = new WalkerBodies(body, WALKER_AI.capacity);
    scene.add(bodies.group);
    const dirTo = new Vector3();
    const walkers = new WalkerSystem({
      nav,
      player: () => {
        player.viewDirection(dirTo);
        const f = Math.hypot(dirTo.x, dirTo.z) || 1;
        return { position: player.feet, forward: { x: dirTo.x / f, y: 0, z: dirTo.z / f } };
      },
      isLitAt: (q) => litBy(p.lamps, q),
      flashlight: () => ({ on: flashlight.on, inCone: (q) => flashlight.inCone(new Vector3(q.x, q.y, q.z), false), hasLineOfSight: (q) => flashlight.inCone(new Vector3(q.x, q.y, q.z), true) }),
      raycast: (a, b) => {
        const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
        const len = Math.hypot(dx, dy, dz);
        if (len < 1e-3) return false;
        return p.physics.raycast(a, { x: dx / len, y: dy / len, z: dz / len }, len) !== null;
      },
      nightAmount: () => p.sky.night,
      groundHeight: (x, z) => player.groundY(x, z),
    });
    walkers.autoSpawn = false;
    world.addSystem(walkers);
    world.addSystem(new WalkerRenderSystem(bodies, (x: number, z: number) => player.groundY(x, z)));
    p.walkers = walkers;
    if (this.pendingWalker) this.onBeat({ type: 'firstWalker' });

    /* People: Tess, then Maren's hands. */
    /* Meshed on the CPU in the cast worker, so the drive never waits on them (BACKLOG 2). */
    const castSrc = castWorkerSource(d.renderer);
    const tess = await time('tess', () => buildTess(d.renderer, { cache, packed: (pose) => castSrc({ type: 'tess', pose }) }));
    tess.root.position.set(B.tessAt[0], heightAt(terrain, B.tessAt[0], B.tessAt[1]), B.tessAt[1]);
    tess.root.rotation.y = Math.atan2(L.gate[0] - B.tessAt[0], L.gate[1] - B.tessAt[1]) + Math.PI;
    tess.root.visible = false;
    tess.packAnchor.add(p.pack);
    p.pack.position.set(0, 0, 0);
    scene.add(tess.root);
    p.tess = tess;
    if (this.pendingTess) this.onBeat({ type: 'placeTess' });
    const hands = await time('hands', () => buildHands(d.renderer, { cache, packed: (side) => castSrc({ type: 'arm', side }) }));
    scene.add(hands.root);
    p.hands = hands;
  }

  /** Records what the Ridge put in the scene (called again as late pieces arrive). */
  private collectRidge(before: Set<Object3D>): void {
    for (const o of this.d.scene.children) {
      if (before.has(o) || this.ridgeObjects.includes(o) || (o as PointLight).isLight) continue;
      if (o === this.parts.hands?.root) continue;
      this.ridgeObjects.push(o);
    }
  }

  /** Shows or hides the Ridge (the facility lift and door move Maren between them). */
  setActive(on: boolean): void {
    this.active = on;
    for (const o of this.ridgeObjects) o.visible = on;
    if (on && this.parts.tess && !this.parts.tess.root.parent) this.d.scene.add(this.parts.tess.root);
    if (this.parts.walkers) {
      this.parts.walkers.autoSpawn = on && this.beats.beat !== 'drive';
      if (!on) this.parts.walkers.clear(this.d.world);
    }
    this.parts.audio?.foley.setRainMode(on ? 'outdoor' : 'indoor');
  }



  /* ---------- Interactables and events ---------- */

  private wire(events: EventBus): void {
    const b = this.parts.buildings;
    const at = (name: string, anchor: string): Vector3 => {
      const a = b.get(name)?.anchors[anchor];
      if (!a) throw new Error(`Level 1: ${name}.${anchor} missing`);
      return v3(a.pos);
    };
    const use = (id: GateUse) => (): void => this.beats.use(id);
    const reg = this.interact.register.bind(this.interact);
    reg({ id: 'journal', position: at('guardHut', 'journalAnchor'), radius: 0.3, verb: 'read', onUse: use('journal') });
    reg({ id: 'dead-radio', position: at('guardHut', 'radioAnchor'), radius: 0.3, verb: 'lift', onUse: use('dead-radio') });
    reg({ id: 'keycard', object3D: this.parts.keycard, radius: 0.15, verb: 'take', onUse: use('keycard'), enabled: false });
    for (const n of [1, 2, 3, 4] as const) {
      reg({ id: `tower-${n}`, position: at(`tower${n}`, 'repairAnchor'), radius: 0.4, verb: 'repair', holdS: G.towerRepairHoldS, onUse: () => {
        this.beats.use(`tower-${n}`);
        this.interact.setEnabled(`tower-${n}`, false);
      } });
    }
    reg({ id: 'door', position: at('facility', 'readerAnchor'), radius: 0.3, verb: 'swipe', onUse: use('door') });
    events.on('walker:near', (e) => { this.walkerDistance = e.distance; });
    events.on('walker:state', (e) => { if (e.prev === null) this.walkerSpawns++; });
    events.on('walker:caught', () => this.player.loseThread());
    events.on('player:respawned', () => this.parts.walkers?.clear(this.d.world));
    events.on('player:footstep', (e) => this.parts.audio?.foley.step(e.surface as never, { x: e.x, y: e.y, z: e.z }));
    events.on('flashlight:toggle', () => this.parts.audio?.foley.play('flashlight-click'));
    events.on('battery:pickup', () => this.parts.audio?.foley.play('battery-pickup'));
  }

  private onBeat(a: BeatAction): void {
    const p = this.parts;
    switch (a.type) {
      case 'lines': for (const l of a.lines) this.speak(l); break;
      case 'save': void this.saveAt(a.checkpoint); break;
      case 'leaveCar': {
        const pose = p.drive.poseAt(p.drive.durationS);
        const side = new Vector3(-Math.cos(pose.yaw), 0, Math.sin(pose.yaw)).multiplyScalar(G.carDoorSideM);
        this.player.unlockControls({ x: pose.x + side.x, z: pose.z + side.z });
        p.carRadio?.setPower(false);
        p.audio?.foley.setRainMode('outdoor');
        this.driving = false;
        break;
      }
      case 'openJournal': break;
      case 'revealKeycard':
        /* The radio is lifted aside: it is done, and the card under it takes the focus. */
        this.interact.setEnabled('dead-radio', false);
        p.keycard.visible = true;
        this.interact.setEnabled('keycard', true);
        break;
      case 'placeTess': {
        /* Tess is still being built (a very fast first visit): she appears when ready. */
        this.pendingTess = !p.tess;
        if (!p.tess) break;
        p.tess.root.visible = true;
        p.tess.setPose('slumped-reaching');
        this.interact.register({ id: 'tess-hand', object3D: p.tess.handAnchor, radius: 0.25, verb: 'take her hand', onUse: () => this.beats.use('tess-hand') });
        this.interact.register({ id: 'tess-pack', object3D: p.tess.packAnchor, radius: 0.3, verb: 'take the pack', onUse: () => this.beats.use('tess-pack') });
        break;
      }
      case 'tessOutcome': {
        this.interact.unregister('tess-hand');
        this.interact.unregister('tess-pack');
        if (a.outcome === 'take') { p.pack.visible = false; this.flashlight.addCharge(G.tessCharge); }
        p.tess?.setPose(a.outcome === 'help' ? 'standing-helped' : 'left-behind', 0.8);
        break;
      }
      case 'firstWalker': {
        this.pendingWalker = !p.walkers;
        if (!p.walkers) break;
        const dir = this.player.viewDirection(new Vector3());
        const crossing = p.walkers.pickFenceCrossing(this.player.feet, { x: dir.x, y: 0, z: dir.z });
        this.firstCrossing = crossing !== null;
        if (crossing) p.walkers.crossFence(this.d.world, crossing.from, crossing.to);
        /* Nowhere in front of her yet (she faces the cliff, or the fence is too near): look again
           each second for a while; ordinary night spawning has started meanwhile. */
        else this.crossRetryLeft = G.crossRetryS;
        p.walkers.autoSpawn = true;
        break;
      }
      case 'towerRepaired':
        p.audio?.music.setTowerRepaired(a.tower - 1, true);
        p.audio?.foley.play('tower-repair');
        break;
      case 'offerPip': {
        p.portable.visible = true;
        if (!desktopRadioSupported() || !p.audio) { this.beats.use('pip-radio'); break; }
        this.hud.showOffer({
          text: 'Take the guard\'s portable radio with you? It opens a small radio window that stays on top of your desktop and keeps playing Ashmoor\'s broadcast. It has an Off button; closing it turns it off.',
          acceptLabel: 'Take the radio',
          declineLabel: 'Leave it',
          onAccept: () => { this.hud.hideOffer(); void this.openPip(); },
          onDecline: () => { this.hud.hideOffer(); this.beats.use('pip-radio'); },
        });
        break;
      }
      case 'doorLocked': p.audio?.foley.play('keycard-beep'); break;
      case 'end':
        if (this.onDoor) { this.onDoor(); break; }
        this.ended = true;
        this.pip?.close();
        void this.hud.showCard({ kind: 'end-of-build', lines: [...GATE_END_CARD], holdS: Infinity });
        this.player.lockControls();
        break;
    }
  }

  private async openPip(): Promise<void> {
    const a = this.parts.audio;
    if (!a) return;
    const radio = await a.createRadio({ dialKHz: RADIO.stations.ashmoor, programmes: { ashmoor: buildProgramme(programmeLines().ashmoor) }, loop: true });
    this.pip = new DesktopRadio(radio, 'ashmoor');
    this.pip.onClose = () => { this.pip = null; };
    await this.pip.show();
    this.beats.use('pip-radio');
  }

  private speak(l: StoryLine): void {
    const a = this.parts.audio;
    if (!a) return;
    const who = l.who === 'vorne' && l.via === 'radio' ? 'vorneTape' : l.who;
    if (!isSpeaker(who)) return;
    const render = speakerLine(who, l.text);
    const events = this.d.world.events;
    this.voiceChain = this.voiceChain.then(async () => {
      events.emit('voice:started', { lineId: l.id, durationS: render.speech.durationS });
      await a.say(render.job);
      events.emit('voice:ended', { lineId: l.id });
    });
  }

  private async saveAt(checkpoint: string): Promise<void> {
    const feet = this.player.feet;
    this.player.setCheckpoint(checkpoint, { x: feet.x, z: feet.z, y: feet.y }, this.player.yaw);
    const save = this.story.toSave(this.d.save);
    /* Back on the Ridge from inside, the facility stays the level a reload returns to. */
    if (this.d.save.level === 'labs' || this.d.save.level === 'wards') save.level = this.d.save.level;
    Object.assign(this.d.save, save);
    await this.d.store?.writeSave('auto', save).catch(() => undefined);
  }

  /* ---------- Per frame ---------- */

  private system(): System {
    return { name: 'gate', phase: 'render', update: (_w: World, dt: number) => this.frame(dt) };
  }

  private frame(dt: number): void {
    if (!this.active) return;
    const p = this.parts;
    const cam = this.d.camera;
    this.timeS += dt;
    if (this.driving) this.driveFrame(dt);
    else this.elapsedS += dt;
    const feet = this.player.feet;
    if (!this.driving && !this.ended) this.beats.tick(dt, { x: feet.x, z: feet.z }, p.sky.night);
    if (this.crossRetryLeft > 0 && p.walkers && (this.crossRetryIn -= dt) <= 0) {
      this.crossRetryLeft -= G.crossRetryEveryS;
      this.crossRetryIn = G.crossRetryEveryS;
      const dir = this.player.viewDirection(new Vector3());
      const crossing = p.walkers.pickFenceCrossing(feet, { x: dir.x, y: 0, z: dir.z });
      if (crossing) {
        p.walkers.crossFence(this.d.world, crossing.from, crossing.to);
        this.firstCrossing = true;
        this.crossRetryLeft = 0;
      }
    }
    p.lod.update(cam);
    p.scatter.update(cam);
    p.sky.update(this.elapsedS, this.d.ink, cam.position);
    /* Rain follows the dread stem (§6); without audio it follows the night. */
    const dread = p.audio ? p.audio.music.dreadSignal.offset.value : Math.min(1, this.elapsedS / DUSK_TO_NIGHT_S);
    const rainAmount = rainForDread(dread);
    p.rain.update(this.timeS, cam, rainAmount);
    p.lake.update(this.timeS, rainAmount);
    p.tess?.update(dt);
    p.hands?.update(dt, cam);
    if (p.audio) {
      const fwd = this.player.viewDirection(new Vector3());
      p.audio.setListener({ x: cam.position.x, y: cam.position.y, z: cam.position.z }, { x: fwd.x, y: fwd.y, z: fwd.z });
      p.audio.setState({ night: p.sky.night, walkerDistanceM: this.walkerDistance, exertion: this.player.exhausted ? 1 : this.player.sprinting ? 0.6 : 0 });
      p.audio.update();
    }
    this.d.ink.render({ timeS: this.timeS, dt, resolve: 1 });
    this.afterRender?.();
  }

  private driveFrame(dt: number): void {
    const p = this.parts;
    this.driveT += dt;
    const pose = p.drive.poseAt(this.driveT);
    p.car.position.set(pose.x, pose.y, pose.z);
    p.car.rotation.set(pose.pitch, pose.yaw, pose.roll, 'YXZ');
    const c = Math.cos(pose.yaw), s = Math.sin(pose.yaw);
    const [sx, sy, sz] = DRIVE.seat;
    this.player.setExternalPose({ x: pose.x + c * sx + s * sz, y: pose.y + sy, z: pose.z - s * sx + c * sz }, pose.yaw, pose.pitch);
    /* The car radio: on at radioOnAtS, tuned with the strafe axis; it slips to the other
       station at dialDriftAtS if the player never touches it (DECISIONS.md 67). */
    const r = p.carRadio;
    if (r && this.driveT >= DRIVE.radioOnAtS) {
      if (!this.radioOn) { r.setPower(true); this.radioOn = true; }
      const turn = this.d.input.controls.moveX;
      if (Math.abs(turn) > 0.1) {
        this.dialTouched = true;
        this.dialKHz = Math.min(RADIO.dialMaxKHz, Math.max(RADIO.dialMinKHz, this.dialKHz + turn * G.dialKHzPerS * dt));
        r.setDial(this.dialKHz);
      } else if (!this.dialTouched && this.driveT >= DRIVE.dialDriftAtS && this.dialKHz !== RADIO.stations.hollow) {
        r.sweep(this.dialKHz, RADIO.stations.hollow, G.dialSweepS);
        this.dialKHz = RADIO.stations.hollow;
      }
      for (const id of ['ashmoor', 'hollow'] as const) {
        if (stationTune(this.dialKHz, RADIO.stations[id]) < 0.5) continue;
        const line = r.nowPlaying(id);
        if (line && line.id !== this.lastRadioLine) {
          this.lastRadioLine = line.id;
          this.d.world.events.emit('story:line', { id: line.id, who: line.who, via: 'radio', text: line.text });
        }
      }
    }
    if (pose.done) this.beats.arrive();
  }

  probe(): GateProbe {
    const f = this.player.feet;
    return {
      beat: this.beats.beat, elapsedS: this.elapsedS, night: this.parts.sky.night,
      feet: { x: f.x, y: f.y, z: f.z }, mode: this.player.mode, eyeY: this.player.eyePosition(new Vector3()).y,
      drive: { s: this.parts.drive.poseAt(this.driveT).s, done: !this.driving, dialKHz: this.dialKHz },
      flags: this.story.flags(), walkers: this.parts.walkers?.stats().walkers ?? 0, walkerSpawns: this.walkerSpawns, firstCrossing: this.firstCrossing, ended: this.ended, setupMs: this.setupMs,
    };
  }

  /** A save from inside the facility: Level 1 is over and Maren is not in the car. */
  resumeInside(): void {
    this.driveT = this.parts.drive.durationS;
    this.driving = false;
    this.beats.finish();
    this.parts.carRadio?.setPower(false);
    this.player.unlockControls();
  }

  /** Skips the drive (evidence runs and a returning player with a save past arrival). */
  skipDrive(): void {
    this.driveT = this.parts.drive.durationS;
  }

  /* ---------- Hooks for the automated evidence run (tools/p2-evidence.mjs) ----------
     They move Maren and the clock; every action still goes through the real input, interaction
     and story path. */

  /** Places Maren's feet and turns her eyes toward a world point. */
  teleportLook(feet: { x: number; y?: number; z: number }, at: { x: number; y: number; z: number }): void {
    const y = feet.y ?? this.player.groundY(feet.x, feet.z);
    const dx = at.x - feet.x, dz = at.z - feet.z;
    this.player.teleport({ x: feet.x, y, z: feet.z }, Math.atan2(-dx, -dz));
    const eye = this.player.eyePosition(new Vector3());
    this.player.pitch = Math.atan2(at.y - eye.y, Math.hypot(dx, dz));
  }

  /** Every building anchor, and Tess's hand and pack, in world space. */
  anchors(): Record<string, { x: number; y: number; z: number }> {
    const out: Record<string, { x: number; y: number; z: number }> = {};
    for (const [name, b] of this.parts.buildings) for (const [k, a] of Object.entries(b.anchors)) out[`${name}.${k}`] = { x: a.pos[0], y: a.pos[1], z: a.pos[2] };
    const t = this.parts.tess;
    if (t) {
      const w = new Vector3();
      t.root.updateMatrixWorld(true);
      out['tess.hand'] = t.handAnchor.getWorldPosition(w).clone();
      out['tess.pack'] = t.packAnchor.getWorldPosition(w).clone();
    }
    return out;
  }

  /** A virtual input device: presses and holds go through the real input system. */
  setVirtual(v: { held?: string[]; pressed?: string[] } | null): void {
    this.d.input.setVirtual(v ? { held: new Set(v.held ?? []), pressed: new Set(v.pressed ?? []) } : null);
  }

  /** Moves the dusk clock (the night arrives over DUSK_TO_NIGHT_S of play). */
  setElapsed(s: number): void {
    this.elapsedS = s;
    this.beats.duskS = s; // one dusk clock for the sky and the beats
  }

  /** True once Tess, the hands and the Walkers are built. */
  lateDone = false;
}

/** The two stations' programmes, read from the story without announcing anything. */
function programmeLines(): { ashmoor: StoryLine[]; hollow: StoryLine[] } {
  const quiet = new StoryBridge(level1);
  const ashmoor = quiet.run('gate.broadcast').lines.filter((l) => l.via === 'radio');
  const hollow = quiet.run('gate.presenter').lines.filter((l) => l.via === 'radio');
  return { ashmoor, hollow };
}
