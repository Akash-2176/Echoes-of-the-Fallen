/* The facility (§2, §13 Levels 2 and 3): the Labs and the Wards on one floor, reached through
   the facility door, with the surface lift back to the Ridge once the breakers are set. This
   file is assembly, like gate.ts: the interior generator, the cast, the camera, Resolve, the
   Flesh Molds and wraiths each live in their own module; this places them, routes the Labs and
   Wards beats to the world, and draws each frame through the ink pipeline while Maren is inside.

   It shares Level 1's world: one physics world, one player, one flashlight, one interaction
   system, one HUD and one audio graph. The Ridge is hidden while she is inside, and its lamp
   lights are reused as the facility's light pool (the light count never changes). */

import { Group, Mesh, Object3D, Vector3 } from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { attribute, float, mix, positionLocal, smoothstep, sin, fract, vec3 } from 'three/tsl';
import type { System, World } from '../core/ecs';
import {
  FACILITY as F, HUM_NOTES, LABS_BEATS as LB, RESOLVE_RIG as RR, RIDGE_SIDE as RS, WARDS_BEATS as WB, ZONE_COLOURS,
} from '../core/tuning';
import { generateFacility, interiorToThree, type InteriorData, type InteriorRoom } from '../gen/interiors';
import { buildFigure, buildMold, type Figure, type MoldMesh } from '../gen/cast';
import { castWorkerSource } from '../gen/cast-client';
import { GeneratorCache, opfsStore } from '../gen/opfs-cache';
import { kitToThree, Kit, type Vec3 } from '../gen/buildings';
import { addContourHull } from '../render/ink/gbuffer';
import { AshFall, Flames, Gas, footprints, shards } from '../render/facility-fx';
import { CameraSystem, subjectsInFrame } from '../systems/camera';
import { ResolveSystem } from '../systems/resolve';
import { MoldSystem } from '../systems/ai/molds';
import { FacilityNav } from '../systems/ai/facility-nav';
import { Follower, WraithSystem } from '../systems/ai/wraiths';
import { HauntedTab } from '../systems/immersion/haunted-tab';
import { placeBatteries } from '../systems/batteries';
import { StoryBridge, type StoryLine } from '../story/bridge';
import facilityInk from '../story/facility.ink';
import { isSpeaker, speakerLine, profileOf, buildHum, type LineRender } from '../audio/voices';
import { wraithHum, wraithLine } from '../audio/wraith-voice';
import { LivePage, buildNotebook, type DocumentSpec } from '../text/documents';
import { LabsBeats, type LabsAction, type LabsUse, type CellOutcome } from './labs';
import { WardsBeats, type FatherOutcome, type WardsAction, type WardsUse } from './wards';
import type { GateLevel } from './gate';

export const VERSION = 1;

declare module '../core/events' {
  interface EventMap {
    'voice:started': { lineId: string; durationS: number };
    'voice:ended': { lineId: string };
  }
}

/** What the evidence run reads (window.__echoesBoot.facility.probe()). */
export interface FacilityProbe {
  inside: boolean;
  zone: 'labs' | 'wards';
  room: string | null;
  feet: { x: number; y: number; z: number };
  flags: Record<string, boolean>;
  tally: number;
  checkpoint: string;
  resolve: number;
  harmonized: boolean;
  molds: Array<{ id: string; state: string }>;
  wraiths: string[];
  photos: number;
  ended: boolean;
  castReady: boolean;
  castMs: number[];
  hauntings: number;
  stats: InteriorData['stats'];
}

const v3 = (p: Vec3): Vector3 => new Vector3(p[0], p[1], p[2]);
const CHECKPOINT_ANCHOR: Record<string, string> = {
  labs_lift: 'liftSpawn', breaker_room: 'breakerSave', vorne_lab: 'vorneLabSave', containment: 'containmentSave',
  wards_stair: 'hallSave', wards_hall: 'hallSave', long_ward: 'wardSave', maze_heart: 'heartSave', vorne_office: 'officeSave', core_lift: 'officeSave',
};

export class FacilityLevel {
  readonly story: StoryBridge;
  readonly labs: LabsBeats;
  readonly wards: WardsBeats;
  readonly camera: CameraSystem;
  readonly resolve: ResolveSystem;
  readonly molds: MoldSystem;
  readonly wraiths: WraithSystem;
  readonly nav: FacilityNav;
  readonly group: Group;
  readonly haunted: HauntedTab;
  inside = false;
  zone: 'labs' | 'wards' = 'labs';
  room: string | null = null;
  ended = false;
  castReady = false;
  ready: Promise<void> = Promise.resolve();
  private entered = false;
  private timeS = 0;
  private readonly partsByName = new Map<string, Object3D>();
  private readonly doorLeaf = new Map<string, number[]>();
  private readonly doorAnim = new Map<string, { from: number; to: number; t: number }>();
  private readonly doorBase = new Map<string, number>();
  private readonly lampState: Array<{ pos: Vector3; colour: number; intensity: number; distance: number }> = [];
  private bulbSwing = 0;
  private voiceChain: Promise<void> = Promise.resolve();
  private doc: { page: LivePage; book: Group; t: number } | null = null;
  private cast: { creature?: Figure; carl?: Figure; father?: Figure; tessWraith?: Figure; ruth?: Figure; molds: MoldMesh[] } = { molds: [] };
  private tessFollow: Follower | null = null;
  private carlFollow: Follower | null = null;
  private readonly fx: { prints: Mesh; ash: AshFall; shards: Mesh; flames: Flames; gas: Gas; cardigan: Group; crack: Group; map: Group };
  private whisperAt: { pos: Vector3; untilS: number } = { pos: new Vector3(), untilS: -1 };
  private innerIn = 0;
  private piano: string[] = [];
  private watcherRoom: string | null = null;
  private carlRise: { t: number; from: Vector3; to: Vector3 } | null = null;
  private castMs: number[] = [];
  /** The Ridge side-quest props (for the evidence hooks). */
  private readonly ridgeProps = new Map<string, Object3D>();

  private constructor(readonly gate: GateLevel, readonly data: InteriorData) {
    const d = gate.d, scene = d.scene, events = d.world.events;
    this.group = interiorToThree(data);
    this.group.visible = false;
    scene.add(this.group);
    for (const p of data.parts) {
      const o = this.group.getObjectByName(p.name);
      if (o) { this.partsByName.set(p.name, o); this.doorBase.set(p.name, o.rotation.y); }
    }
    for (const t of data.traces) { const o = this.group.getObjectByName(`trace:${t.name}`); if (o) this.partsByName.set(`trace:${t.name}`, o); }
    const p = gate.parts;
    p.physics.addBoxes(data.colliders.map((c) => ({ center: c.center, halfExtents: c.halfExtents, rotY: c.rotY, material: c.material as never })));
    this.nav = new FacilityNav(data);
    for (const door of data.doors) if (door.lock) this.closeLeaf(door.id);

    this.story = new StoryBridge(facilityInk, events);
    this.story.fromSave(d.save);
    /* One story state across both scripts: a shared flag set in one is set in the other. */
    events.on('story:variable', (e) => {
      for (const s of [gate.story, this.story]) if (s.has(e.name) && s.get(e.name) !== e.value) s.set(e.name, e.value);
    });
    this.labs = new LabsBeats(this.story, (a) => this.onLabs(a));
    this.wards = new WardsBeats(this.story, (a) => this.onWards(a));

    this.camera = new CameraSystem({ input: d.input, view: gate.player, viewfinder: d.ink.viewfinder, physics: p.physics, events, store: d.store, photos: d.save.photos });
    this.resolve = new ResolveSystem({
      events, feet: () => gate.player.feet,
      inLitRoom: (q) => this.litAt(new Vector3(q.x, q.y, q.z)),
      tess: () => (this.tessFollow?.active ? this.tessFollow.figure.root.position : null),
    });
    this.resolve.value = d.save.resolve;
    this.molds = new MoldSystem(events, () => gate.player.feet, () => gate.player.loseThread());
    this.wraiths = new WraithSystem({
      nav: this.nav, maren: () => gate.player.feet, tess: () => (this.tessFollow?.active ? this.tessFollow.figure.root.position : null),
      clear: (a, b) => p.physics.lineOfSight(a, b, 0.05), catchMaren: () => gate.player.loseThread(),
    });
    d.world.addSystem(this.camera);
    d.world.addSystem(this.resolve);
    d.world.addSystem(this.molds);
    d.world.addSystem(this.wraiths);
    d.world.addSystem({ name: 'facility', phase: 'render', update: (_w: World, dt: number) => this.frame(dt) } satisfies System);
    gate.afterRender = () => this.camera.grab(d.renderer.domElement as HTMLCanvasElement);

    /* What the choices leave behind (§3). */
    const a = data.anchors;
    const A = (n: string): Vector3 => { const x = a[n]; if (!x) throw new Error(`facility: anchor ${n} missing`); return v3(x.pos); };
    const W = (x: number, y: number, z: number): Vector3 => new Vector3(F.originM[0] + x, F.originM[1] + y, F.originM[2] + z);
    const prints = footprints(scene, [W(-2.4, 0, 41.2), W(-2.4, 0, 50.4), W(-4, 0, 54), W(-6, 0, 57.6), W(-6, 0, 70), W(-4, 0, 79.2)]);
    const ash = new AshFall(scene, [W(-6, 0, 53), W(2, 0, 55), W(-6, 0, 62), W(-6, 0, 74), W(-6, 0, 86), W(10, 0, 54), W(21, 0, 66)]);
    const sh = shards(scene, A('fatherAt'));
    const flames = new Flames(scene, Array.from({ length: WB.candles }, (_, i) => A(`candle${i}`)));
    const glassX = LB.cellGlassX;
    const gas = new Gas(scene, W((glassX + 7.2) / 2, 0, 33.6), new Vector3(2, 2.6, 6.5));
    const cardigan = propGroup((k) => { k.boxC('fabric', [0, 0.47, 0], [0.42, 0.08, 0.36]); k.boxC('fabric', [0, 0.7, 0.19], [0.4, 0.36, 0.05]); });
    const chairAt = A('cups');
    cardigan.position.set(chairAt.x, 0, chairAt.z + 0.8);
    const crack = propGroup((k) => { for (let i = 0; i < 9; i++) { const ang = (i / 9) * Math.PI * 2; k.beam('dark', [0, 0, 0.012], [Math.cos(ang) * 0.5, Math.sin(ang) * 0.6, 0.012], 0.006, 0.002, [0, 0, 1]); } });
    crack.position.copy(A('mirror'));
    const map = propGroup((k) => k.boxC('paper', [0, 0.003, 0], [0.42, 0.006, 0.3]));
    for (const g of [cardigan, crack, map]) { g.visible = false; scene.add(g); }
    flames.mesh.visible = false;
    this.fx = { prints, ash, shards: sh, flames, gas, cardigan, crack, map };

    this.haunted = new HauntedTab(false, () => this.hauntReturn());
    this.wire();
  }

  /** Builds the facility in the background during Level 1; the cast is meshed in a worker. */
  static async create(gate: GateLevel, opts: { hauntedTab: boolean }): Promise<FacilityLevel> {
    const f = new FacilityLevel(gate, generateFacility());
    f.haunted.setEnabled(opts.hauntedTab);
    f.ready = f.buildCast().then(() => { f.castReady = true; }, (err: unknown) => {
      gate.d.world.events.emit('level:error', { message: `facility cast: ${err instanceof Error ? err.message : String(err)}` });
    });
    return f;
  }

  private async buildCast(): Promise<void> {
    const { d } = this.gate;
    const cache = new GeneratorCache(await opfsStore());
    const source = castWorkerSource(d.renderer);
    const a = this.data.anchors;
    const placeAt = (o: Object3D, anchor: string): void => { const x = a[anchor]!; o.position.copy(v3(x.pos)); o.rotation.y = x.rotY + Math.PI; };
    /* Molds and the furniture that looks just like them (§13 Level 2 beat 4). */
    for (const [n, m] of LB.molds.entries()) {
      const mesh = await buildMold(m.kind, n * 1.3, source, cache);
      d.scene.add(mesh.mesh);
      this.cast.molds.push(mesh);
      const ag = this.molds.add(`mold${n}`, mesh, v3(a[`mold${n}`]!.pos), m.rotY, m.harmless);
      this.camera.addSubject({ id: ag.id, position: () => ag.mesh.mesh.position.clone().setY(0.6), onPhoto: () => { ag.mesh.reveal.value = 1; } });
    }
    for (const [n, m] of LB.decoys.entries()) {
      const mesh = await buildMold(m.kind, 0, source, cache);
      mesh.mesh.position.copy(v3(a[`decoy${n}`]!.pos));
      mesh.mesh.rotation.y = m.rotY;
      d.scene.add(mesh.mesh);
      this.cast.molds.push(mesh);
    }
    /* The figure at the glass wears Maren's face (§13 Level 2 beat 6). */
    const creature = await buildFigure(d.renderer, 'creature', 'maren', source, cache);
    placeAt(creature.root, 'cellFigure');
    creature.root.rotation.y = -Math.PI / 2;
    creature.setPose('glass', 0);
    d.scene.add(creature.root);
    this.cast.creature = creature;
    this.resolve.addVoice({ id: 'creature', position: () => creature.root.position, active: () => creature.root.visible && this.zone === 'wards' });
    const father = await buildFigure(d.renderer, 'wraith', 'thomas', source, cache);
    placeAt(father.root, 'fatherAt');
    father.root.rotation.y = -Math.PI / 2;
    father.setPose('stir', 0);
    father.root.visible = false;
    d.scene.add(father.root);
    this.cast.father = father;
    this.camera.addSubject({ id: 'father', position: () => father.root.position.clone().setY(1.6), enabled: false });
    const carl = await buildFigure(d.renderer, 'carl', 'carl', source, cache);
    const g = v3(a.carlGurney!.pos);
    carl.root.position.set(g.x + 0.95, g.y, g.z);
    carl.root.rotation.set(-Math.PI / 2, -Math.PI / 2, 0, 'YXZ');
    carl.setPose('lie', 0);
    d.scene.add(carl.root);
    this.cast.carl = carl;
    {
      /* Always built (it costs a worker job, not a frame); shown only if the Angel took her. */
      const tw = await buildFigure(d.renderer, 'wraith', 'tess', source, cache);
      placeAt(tw.root, 'tessWraith');
      tw.setPose('hunch', 0);
      tw.root.visible = false;
      d.scene.add(tw.root);
      this.cast.tessWraith = tw;
      /* Her badge hangs on the wraith that wears her face (SQ-03, robbed). */
      const badge = propGroup((k) => k.boxC('trim', [0, 0, 0], [...RS.badge.sizeM]));
      tw.root.add(badge);
      badge.position.set(0, 1.25, 0.16);
      this.camera.addSubject({ id: 'tessBadge', position: () => badge.getWorldPosition(new Vector3()), enabled: false });
    }
    /* Ruth Hale in her diner on the Ridge (SQ-04), in the only warm light there. */
    const ruth = await buildFigure(d.renderer, 'ruth', 'ruth', source, cache);
    const ra = this.gate.anchors()['diner.ruthAnchor'];
    if (ra) {
      ruth.root.position.set(ra.x, ra.y, ra.z);
      ruth.root.rotation.y = Math.PI / 2 + 0.35;
      d.scene.add(ruth.root);
      this.gate.ridgeObjects.push(ruth.root);
      ruth.root.visible = this.gate.active;
      this.cast.ruth = ruth;
      this.gate.d.world.addSystem({ name: 'ruth', phase: 'render', update: (_w: World, dt: number) => { if (this.gate.active) ruth.update(dt); } } satisfies System);
      const warm = this.gate.parts.lampLights[this.gate.parts.lampLights.length - 1]!;
      warm.position.set(ra.x, ra.y + 2, ra.z);
      warm.color.set(ZONE_COLOURS.ridge.light[0]);
      warm.intensity = 3;
      warm.distance = 6;
      this.gate.interact.register({ id: 'ruth', position: [ra.x, ra.y + 1.4, ra.z], radius: 0.4, verb: 'talk', onUse: () => this.ridgeQuest('ruth') });
    }
    this.castMs = source.stats.workerMs;
    if (this.inside) this.applyState();
  }

  /* ---------- Wiring ---------- */

  private reg(id: string, at: Vector3 | Object3D, verb: string, onUse: () => void, holdS = 0, radius = 0.3, enabled = true): void {
    this.gate.interact.register({ id, ...(at instanceof Vector3 ? { position: at } : { object3D: at }), radius, verb, onUse, ...(holdS ? { holdS } : {}), enabled });
  }

  private wire(): void {
    const a = this.data.anchors;
    const A = (n: string): Vector3 => v3(a[n]!.pos);
    const L = (id: LabsUse) => (): void => this.labs.use(id);
    const Wd = (id: WardsUse) => (): void => this.wards.use(id);
    const events = this.gate.d.world.events;
    this.reg('lift', A('liftCall'), 'call the lift', L('lift'));
    for (const i of [0, 1, 2]) this.reg(`log${i}`, A(`log${i}`), 'read', L(`log${i}` as LabsUse));
    for (const i of [0, 1, 2]) this.reg(`handle${i}`, A(`handle${i}`), 'pull', L(`handle${i}` as LabsUse), 0, 0.12);
    this.reg('vorneLog', A('vorneLog'), 'play the tape', L('vorneLog'));
    for (const n of [1, 2, 3, 4, 5]) this.reg(`page${n}`, A(`page${n - 1}`), 'take the page', () => { this.takeDoc(`page${n}`, `page${n - 1}`); this.labs.use(`page${n}` as LabsUse); });
    this.reg('vornePage3', A('vorneJournal3'), 'take the page', () => { this.takeDoc('vornePage3', 'vorneJournal3'); this.labs.use('vornePage3'); });
    this.reg('valve', A('valve'), 'turn the valve', L('valve'), LB.choiceHoldS, 0.3, false);
    this.reg('lever', A('lever'), 'pull the lever', L('lever'), LB.choiceHoldS, 0.3, false);
    const wa = this.data.doors.find((x) => x.id === 'walk-away')!;
    this.reg('walk-away', v3(wa.center).setY(1.2), 'walk away', L('walk-away'), 0, 0.5, false);
    this.reg('intercom', A('intercom'), 'hang the badge', L('badge-give'), 0, 0.3, false);
    for (const f of ['helen', 'carl', '19']) this.reg(`file-${f}`, A(`file-${f}`), 'read', Wd(`file-${f}` as WardsUse));
    this.reg('shortcut', A('passReader'), 'swipe the pass', () => {
      if (this.story.get<boolean>('badge_found') && !this.story.get<boolean>('badge_returned')) { this.story.set('badge_taken', true); this.story.set('has_pass', true); }
      this.wards.use('shortcut');
    });
    this.reg('heartChair', A('heartChair').setY(0.6), 'sit with him', Wd('heartChair'), WB.sitHoldS, 0.35, false);
    this.reg('coreLift', A('coreLift'), 'call the lift', Wd('core-lift'), 0, 0.3, false);

    /* The Ridge's side quests reached in P3 (§2). */
    const ridge = this.gate.anchors();
    const lake = ridge['lakeHouse.interiorAnchor'];
    if (lake) {
      const piano = buildPiano();
      piano.position.set(lake.x + 1.6, lake.y, lake.z - 1.2);
      this.gate.d.scene.add(piano);
      this.gate.ridgeObjects.push(piano);
      const cassette = propGroup((k) => { k.boxC('dark', [0, RS.cassette.sizeM[1] / 2, 0], [...RS.cassette.sizeM]); k.boxC('trim', [0, RS.cassette.sizeM[1] + 0.001, 0], [0.06, 0.002, 0.03]); });
      cassette.position.set(lake.x - 0.8, lake.y + 0.75, lake.z + 0.4);
      const table = propGroup((k) => { k.boxC('wood', [0, 0.72, 0], [0.8, 0.05, 0.5]); for (const sx of [-0.35, 0.35]) for (const sz of [-0.2, 0.2]) k.boxC('wood', [sx, 0.35, sz], [0.05, 0.7, 0.05]); });
      table.position.set(lake.x - 0.8, lake.y, lake.z + 0.4);
      for (const g of [cassette, table]) { this.gate.d.scene.add(g); this.gate.ridgeObjects.push(g); }
      this.reg('cassette', cassette, 'play the tape', () => this.ridgeQuest('cassette'));
      this.ridgeProps.set('cassette', cassette);
      piano.updateMatrixWorld(true);
      for (const key of piano.children.filter((c) => c.name.startsWith('key:'))) {
        const note = key.name.slice(4);
        this.reg(`piano-${note}`, key, 'play', () => this.pianoKey(note), 0, 0.012);
      }
    }
    /* SQ-03's "motor pool": the maintenance shed, its door rusted shut; the badge lies on a
       crate outside it. */
    const shedDoor = Object.entries(ridge).find(([k]) => k.startsWith('shed') && k.endsWith('.doorAnchor'))?.[1];
    if (shedDoor && !this.story.get<boolean>('tess_taken')) {
      const badge = propGroup((k) => { k.boxC('trim', [0, 0.003, 0], [RS.badge.sizeM[0], RS.badge.sizeM[2], RS.badge.sizeM[1]]); k.boxC('dark', [0, 0.007, -0.01], [0.04, 0.002, 0.02]); });
      badge.position.set(shedDoor.x, shedDoor.y + 0.9, shedDoor.z);
      const crate = propGroup((k) => k.boxC('wood', [0, 0.45, 0], [0.9, 0.9, 0.6]));
      crate.position.set(shedDoor.x, shedDoor.y, shedDoor.z);
      for (const g of [badge, crate]) { this.gate.d.scene.add(g); this.gate.ridgeObjects.push(g); }
      this.ridgeProps.set('badge', badge);
      this.reg('badge', badge, 'take the badge', () => { badge.visible = false; this.gate.interact.setEnabled('badge', false); this.ridgeQuest('badge'); }, 0, 0.1);
    }
    const reader = ridge['facility.readerAnchor'];
    if (reader) this.reg('facility-door', new Vector3(reader.x, reader.y, reader.z), 'go inside', () => this.enter(), 0, 0.3, false);

    events.on('mold:state', (e) => { if (e.state === 'lunge') { const ag = this.molds.agents.find((m) => m.id === e.id); if (ag) this.labs.moldLunged(ag.harmless); } });
    events.on('camera:photo', (e) => { if (this.inside) { this.labs.photo(e.subjects); this.wards.photo(e.subjects); } });
    events.on('player:respawned', () => this.afterRespawn());
    events.on('resolve:harmonized', (e) => { this.innerIn = e.on ? 0 : Infinity; });
    events.on('story:line', (l) => { if (l.who === 'echo' || l.who === 'cell') this.bulbSwing = 1; });
    /* Subjects the camera can photograph. */
    this.resolve.addVoice({ id: 'whisper', position: () => this.whisperAt.pos, active: () => this.whisperVoice });
    const trace = A('traceWall');
    this.camera.addSubject({ id: 'trace', position: () => trace });
    this.camera.addSubject({ id: 'emptyCell', position: () => A('emptyCell'), rangeM: 8 });
    for (let i = 0; i < WB.plates; i++) { const pa = A(`plate${i}`); this.camera.addSubject({ id: `plate${i}`, position: () => pa, rangeM: WB.censusPlateRangeM }); }
  }

  /* ---------- Entering and leaving ---------- */

  /** Through the facility door (first time, or back from the Ridge). */
  enter(): void {
    const g = this.gate, p = g.parts, d = g.d;
    if (this.inside) return;
    this.inside = true;
    g.setActive(false);
    g.interact.setEnabled('door', false);
    g.interact.setEnabled('facility-door', false);
    this.group.visible = true;
    if (!this.lampState.length) for (const l of p.lampLights) this.lampState.push({ pos: l.position.clone(), colour: l.color.getHex(), intensity: l.intensity, distance: l.distance });
    d.camera.far = 120;
    d.camera.updateProjectionMatrix();
    p.sky.hemi.intensity = 0.25;
    p.audio?.music.setNight(1);
    const first = !this.entered;
    this.entered = true;
    const cp = first ? 'labs_lift' : this.story.get<string>('checkpoint');
    this.placeAt(first || !CHECKPOINT_ANCHOR[cp] ? 'liftSpawn' : CHECKPOINT_ANCHOR[cp]!);
    this.zone = 'labs';
    d.ink.setZone('labs');
    if (first) {
      this.story.set('level', 'labs');
      const cells = (zone: string): Array<[number, number, number]> => Object.entries(this.data.anchors).filter(([k]) => k.startsWith('cell:') && this.roomZone(k.slice(5)) === zone).map(([, v]) => v.pos);
      placeBatteries('labs', cells('labs')).forEach((q, i) => g.batteries.addPickup(`labs-cell-${i}`, q));
      placeBatteries('wards', cells('wards')).forEach((q, i) => g.batteries.addPickup(`wards-cell-${i}`, q));
      for (const r of this.data.rooms) if (r.lit && r.light !== 'tube') g.batteries.addRoom({ id: `facility-${r.name}`, center: r.box.center, halfExtents: r.box.halfExtents, powered: true });
      this.labs.arrive();
    }
    this.applyState();
  }

  /** Loading a save made inside: straight to its checkpoint. */
  resume(): void { this.entered = true; this.enter(); if (this.story.get<boolean>('wards_entered')) { this.zone = 'wards'; this.gate.d.ink.setZone('wards'); } }

  /** Up the surface lift to the Ridge (§2), at the facility door. */
  private toRidge(): void {
    const g = this.gate, p = g.parts, d = g.d;
    this.inside = false;
    this.group.visible = false;
    for (const [i, l] of p.lampLights.entries()) { const s = this.lampState[i]; if (s) { l.position.copy(s.pos); l.color.setHex(s.colour); l.intensity = s.intensity; l.distance = s.distance; } }
    d.camera.far = 3000;
    d.camera.updateProjectionMatrix();
    d.ink.setZone('ridge');
    g.setActive(true);
    if (this.tessFollow) { this.tessFollow.active = false; }
    const door = g.anchors()['facility.doorAnchor'];
    if (door) g.teleportLook({ x: door.x, z: door.z }, { x: door.x, y: door.y + 1.6, z: door.z + 6 });
    g.interact.setEnabled('facility-door', true);
    this.resolve.enabled = false;
  }

  private placeAt(anchor: string): void {
    const x = this.data.anchors[anchor];
    if (!x) return;
    const pl = this.gate.player;
    pl.teleport({ x: x.pos[0], y: x.pos[1], z: x.pos[2] }, x.rotY);
    pl.setCheckpoint(this.story.get<string>('checkpoint'), { x: x.pos[0], y: x.pos[1], z: x.pos[2] }, x.rotY);
  }

  /** Re-applies the world state the story records (after a load or a late cast). */
  private applyState(): void {
    const f = (n: string): boolean => this.story.get<boolean>(n);
    if (f('power_on')) this.onLabs({ type: 'power' });
    const c = this.cast;
    if (c.creature) {
      if (f('cell_released')) this.cellOutcome('release', true);
      else if (f('cell_purged')) this.cellOutcome('purge', true);
      else if (f('cell_walked')) this.cellOutcome('walk', true);
    }
    if (c.father) {
      const out: FatherOutcome | null = f('wraith_listened') ? 'listen' : f('wraith_banished') ? 'banish' : f('wraith_absorbed') ? 'absorb' : null;
      if (out) this.fatherOutcome(out, true);
    }
    if (f('wards_entered')) { this.resolve.enabled = true; if (f('tess_helped')) this.onWards({ type: 'tessJoin' }); if (f('tess_taken') && !f('badge_returned')) this.onWards({ type: 'tessWraith' }); }
    if (f('carl_freed')) this.onWards({ type: 'carlUp' });
    /* Loaded into the heart before the cast was meshed: the father arrives with it. */
    if (c.father && this.zone === 'wards' && this.room === 'heart' && !this.wards.fatherDone) this.onWards({ type: 'fatherStart' });
    if (f('has_pass')) this.openDoor('shortcut', true);
    for (const n of [1, 2, 3, 4, 5]) if (f('helen_read') || f(`page_${n}`)) this.takeDoc(`page${n}`, `page${n - 1}`);
    if (f('vorne_page3')) this.takeDoc('vornePage3', 'vorneJournal3');
  }

  /** A page Maren has taken: no longer offered, and no longer lying where it was. */
  private takeDoc(id: string, anchor: string): void {
    this.gate.interact.setEnabled(id, false);
    const o = this.partsByName.get(`doc:${anchor}`);
    if (o) o.visible = false;
  }

  /* ---------- Beats to world ---------- */

  private onLabs(a: LabsAction): void {
    const g = this.gate;
    switch (a.type) {
      case 'lines': for (const l of a.lines) this.speak(l); break;
      case 'save': void this.saveAt(a.checkpoint); break;
      case 'doc': this.openDoc(a.spec); break;
      case 'teach': void g.hud.showCard({ kind: 'teach', lines: a.lines, holdS: RR.teachCardS }); break;
      case 'handles': a.down.forEach((dn, i) => { const h = this.partsByName.get(`handle:${i}`); if (h) h.rotation.x = dn ? Math.PI * 0.7 : 0; }); g.parts.audio?.foley.play('keycard-beep'); break;
      case 'power':
        this.openDoor('corridors', true);
        for (const r of this.data.rooms) if (r.zone === 'labs' && r.light === 'tube') g.batteries.addRoom({ id: `facility-${r.name}`, center: r.box.center, halfExtents: r.box.halfExtents, powered: true });
        break;
      case 'tessRest': {
        const t = g.parts.tess;
        if (!t) break;
        const r = this.data.anchors.tessRest!;
        if (t.root.parent !== g.d.scene) g.d.scene.add(t.root);
        t.root.position.copy(v3(r.pos));
        t.root.rotation.y = r.rotY;
        t.root.visible = true;
        t.setPose('left-behind', 0);
        this.reg('tess-badge', t.handAnchor, 'give the badge', () => this.labs.use('badge-give'), 0, 0.25, false);
        break;
      }
      case 'cellSpeaks':
        for (const id of ['valve', 'lever', 'walk-away']) g.interact.setEnabled(id, true);
        break;
      case 'cellOutcome':
        this.cellOutcome(a.outcome, false);
        /* Already past the door when she chose: the stair counts from now. */
        if (this.room === 'stair') this.labs.enterRoom('stair');
        break;
      case 'enterWards': this.enterWards(); break;
      case 'toRidge': this.toRidge(); break;
      case 'badgeGiven':
        g.interact.setEnabled('tess-badge', false);
        g.interact.setEnabled('intercom', false);
        break;
    }
  }

  private onWards(a: WardsAction): void {
    const g = this.gate;
    switch (a.type) {
      case 'lines': for (const l of a.lines) this.speak(l); break;
      case 'save': void this.saveAt(a.checkpoint); break;
      case 'doc': this.openDoc(a.spec); break;
      case 'teach': void g.hud.showCard({ kind: 'teach', lines: a.lines, holdS: RR.teachCardS }); break;
      case 'resolveOn': this.resolve.enabled = true; break;
      case 'tessJoin': {
        const t = g.parts.tess;
        if (!t) break;
        if (t.root.parent !== g.d.scene) g.d.scene.add(t.root);
        t.root.visible = true;
        t.setPose('standing-helped', 0.6);
        if (!this.tessFollow) this.tessFollow = new Follower(t, WB.tessFollowM);
        this.tessFollow.active = true;
        this.tessFollow.place(g.player.feet.clone().add(new Vector3(0.9, 0, -0.9)));
        break;
      }
      case 'tessWraith': {
        const tw = this.cast.tessWraith;
        if (!tw || this.wraiths.wraiths.has('tess')) break;
        tw.root.visible = true;
        this.camera.setSubjectEnabled('tessBadge', true);
        this.wraiths.add({ id: 'tess', figure: tw, mode: 'hunt', speedMps: WB.tessWraithSpeedMps, catchM: WB.tessWraithCatchM, active: true, sayEveryS: WB.tessWraithSayEveryS, say: () => { this.wardsSay('wards.tess_wraith'); } });
        this.resolve.addVoice({ id: 'tessWraith', position: () => tw.root.position, active: () => tw.root.visible });
        break;
      }
      case 'whisper': {
        const p = v3(this.data.anchors[`whisper${a.source}`]!.pos);
        this.whisperAt = { pos: p, untilS: this.timeS + 4 };
        break;
      }
      case 'openShortcut': this.openDoor('shortcut', true); break;
      case 'fatherStart': {
        const fa = this.cast.father;
        if (!fa || this.wraiths.wraiths.has('father')) break;
        fa.root.visible = true;
        this.camera.setSubjectEnabled('father', true);
        g.interact.setEnabled('heartChair', true);
        this.reg('fatherHand', fa.handAnchor, 'take his hand', () => this.wards.use('fatherHand'), WB.fatherHoldS, 0.25);
        this.wraiths.add({ id: 'father', figure: fa, mode: 'stand', speedMps: 0, catchM: 0, active: true });
        this.resolve.addVoice({ id: 'father', position: () => fa.root.position, active: () => fa.root.visible && !this.wards.fatherDone });
        if (this.story.get<boolean>('hum_found')) this.say(wraithHum(), 'thomas');
        break;
      }
      case 'fatherOutcome': this.fatherOutcome(a.outcome, false); break;
      case 'carlUp': {
        const c = this.cast.carl;
        if (!c) break;
        g.interact.unregister('carl');
        const from = c.root.position.clone(), to = v3(this.data.anchors.carlStand!.pos);
        this.carlRise = { t: 0, from, to };
        this.openDoor('core-lift', true);
        g.interact.setEnabled('coreLift', true);
        break;
      }
      case 'badgeWraith': {
        this.wraiths.remove('tess');
        this.resolve.removeVoice('tessWraith');
        break;
      }
      case 'end':
        this.ended = true;
        void g.hud.showCard({ kind: 'end-of-build', lines: [...WB.endCardLines], holdS: Infinity });
        g.player.lockControls();
        break;
    }
  }

  private enterWards(): void {
    this.zone = 'wards';
    this.story.set('level', 'wards');
    this.gate.d.ink.setZone('wards');
    this.wards.arrive();
  }

  /** Choice 2's consequences (§3 D-02, §13): seen at once, and later in the Wards. */
  private cellOutcome(o: CellOutcome, instant: boolean): void {
    const g = this.gate, c = this.cast.creature;
    for (const id of ['valve', 'lever', 'walk-away']) g.interact.setEnabled(id, false);
    this.openDoor('walk-away', true);
    const glass = this.partsByName.get('cellGlass'), vent = this.partsByName.get('vent');
    if (o === 'release') {
      if (glass) glass.position.y = F.ceilingM - 0.1;
      if (vent) vent.rotation.x = -1.3;
      this.fx.prints.visible = true;
      if (c) { c.setPose('reach', instant ? 0 : 0.8); if (instant) c.root.visible = false; else setTimeout(() => { c.root.visible = false; }, 3500); }
    } else if (o === 'purge') {
      if (!instant) this.fx.gas.start();
      this.fx.ash.visible = true;
      if (c) { c.setPose('slump', instant ? 0 : 2.5); if (instant) c.root.visible = false; else setTimeout(() => { c.root.visible = false; }, 4500); }
    } else {
      if (c) c.setPose('glass', 0);
      this.watcherRoom = null;
    }
  }

  /** Choice 3's consequences: in the heart at once, and in Vorne's office and on her hands. */
  private fatherOutcome(o: FatherOutcome, instant: boolean): void {
    const g = this.gate, fa = this.cast.father;
    g.interact.setEnabled('heartChair', false);
    g.interact.unregister('fatherHand');
    this.camera.setSubjectEnabled('father', false);
    this.openDoor('office', true);
    if (fa) {
      if (o === 'listen') {
        fa.root.visible = true;
        fa.setPose('sit', instant ? 0 : 1.2);
        const chair = v3(this.data.anchors.heartChair!.pos);
        fa.root.position.set(chair.x + 0.8, chair.y, chair.z - 1.5);
        fa.root.rotation.y = 0;
        if (!instant) this.say(wraithHum(), 'thomas');
      } else {
        this.wraiths.remove('father');
        fa.root.visible = false;
      }
    }
    if (o === 'listen') { this.fx.cardigan.visible = true; }
    if (o === 'banish') { this.fx.shards.visible = true; this.fx.crack.visible = true; }
    if (o === 'absorb') flourHands(g);
  }

  private ridgeQuest(id: 'cassette' | 'ruth' | 'badge'): void {
    const s = this.gate.story;
    const lines = id === 'cassette' ? s.run('gate.lake_cassette').lines : id === 'ruth' ? s.run('gate.ruth').lines : s.run('gate.badge').lines;
    for (const l of lines) this.speak(l);
    if (id === 'cassette') {
      /* The tape: his hum, missing its last note. */
      const speech = buildHum(profileOf('thomas'), { notes: HUM_NOTES.slice(0, -1) });
      this.say({ speech, job: { layers: [{ score: speech, delayS: 0, pan: 0, gain: 1 }], effect: 'tape', seed: speech.seed, tailS: 0.4 } }, 'thomas');
    }
    if (id === 'ruth') {
      const counter = this.gate.anchors()['diner.counterAnchor'];
      if (counter) { this.fx.map.position.set(counter.x, counter.y + 1.0, counter.z); this.fx.map.visible = true; this.gate.ridgeObjects.push(this.fx.map); }
      this.gate.interact.setEnabled('ruth', false);
    }
    if (id === 'badge') {
      this.gate.interact.setEnabled('intercom', this.story.get<boolean>('tess_left'));
      this.gate.interact.setEnabled('tess-badge', this.story.get<boolean>('tess_helped'));
    }
  }

  private pianoKey(note: string): void {
    const a = this.gate.parts.audio;
    if (a) {
      const ctx = a.mix.bus.sfx.context as AudioContext, t = ctx.currentTime;
      const o = ctx.createOscillator(), gn = ctx.createGain();
      o.type = 'triangle';
      o.frequency.value = RS.noteHz[note] ?? 440;
      gn.gain.setValueAtTime(0.0001, t);
      gn.gain.exponentialRampToValueAtTime(0.5, t + 0.01);
      gn.gain.exponentialRampToValueAtTime(0.0001, t + 1.4);
      o.connect(gn).connect(a.mix.bus.sfx);
      o.start(t);
      o.stop(t + 1.5);
    }
    if (!this.gate.story.get<boolean>('cassette_found') || this.gate.story.get<boolean>('hum_found')) return;
    this.piano.push(note);
    if (this.piano.length > HUM_NOTES.length) this.piano.shift();
    if (this.piano.join(' ') === HUM_NOTES.join(' ')) for (const l of this.gate.story.run('gate.lake_piano').lines) this.speak(l);
  }

  private hauntReturn(): void {
    /* Come back and something in the room has moved (§9 feature 2): the nearest decoy chair,
       or the nearest mold, turns to face her. */
    if (!this.inside) return;
    const feet = this.gate.player.feet;
    let best: MoldMesh | null = null, bd = Infinity;
    for (const m of this.cast.molds) { const dd = m.mesh.position.distanceTo(feet); if (dd < bd) { bd = dd; best = m; } }
    if (best) best.mesh.rotation.y = Math.atan2(feet.x - best.mesh.position.x, feet.z - best.mesh.position.z);
  }

  private afterRespawn(): void {
    const tw = this.cast.tessWraith;
    if (tw && this.wraiths.wraiths.has('tess')) tw.root.position.copy(v3(this.data.anchors.tessWraith!.pos));
  }

  /* ---------- Doors, rooms, light ---------- */

  private closeLeaf(id: string): void {
    const d = this.data.doors.find((x) => x.id === id);
    if (!d || this.doorLeaf.has(id)) return;
    this.doorLeaf.set(id, this.gate.parts.physics.addBoxes([{ center: d.leaf.center, halfExtents: d.leaf.halfExtents, rotY: d.leaf.rotY, material: 'wood' }]));
    this.nav.setDoorOpen(id, false);
  }

  openDoor(id: string, open: boolean): void {
    const d = this.data.doors.find((x) => x.id === id);
    if (!d) return;
    const part = this.partsByName.get(d.part);
    const base = this.doorBase.get(d.part) ?? 0;
    if (open) {
      const h = this.doorLeaf.get(id);
      if (h) { this.gate.parts.physics.removeStatics(h); this.doorLeaf.delete(id); }
      this.nav.setDoorOpen(id, true);
      if (part) this.doorAnim.set(d.part, { from: part.rotation.y, to: base + 1.45, t: 0 });
    } else {
      this.closeLeaf(id);
      if (part) this.doorAnim.set(d.part, { from: part.rotation.y, to: base, t: 0 });
    }
  }

  private roomZone(name: string): 'labs' | 'wards' | null {
    return this.data.rooms.find((r) => r.name === name)?.zone ?? null;
  }

  roomAt(p: Vector3): InteriorRoom | null {
    const lx = p.x - F.originM[0], lz = p.z - F.originM[2];
    let hit: InteriorRoom | null = null;
    for (const r of this.data.rooms) {
      const [x0, z0, x1, z1] = r.rect;
      if (lx >= x0 && lx <= x1 && lz >= z0 && lz <= z1) { if (r.name === 'heart') return r; hit = r; }
    }
    return hit;
  }

  private litAt(p: Vector3): boolean {
    const r = this.roomAt(p);
    if (!r) return false;
    if (r.light === 'tube') return this.story.get<boolean>('power_on');
    return r.lit;
  }

  /** The light pool: the nearest switched-on lamps to the camera get the pooled lights. */
  private lights(): void {
    const pool = this.gate.parts.lampLights;
    const cam = this.gate.d.camera.position;
    const power = this.story.get<boolean>('power_on');
    const bulb = this.partsByName.get('bulb');
    const list = this.data.lamps
      .filter((l) => (!l.needsPower || power) && !(l.kind === 'dead' && power))
      .map((l) => ({ l, d: Math.hypot(l.pos[0] - cam.x, l.pos[2] - cam.z) }))
      .sort((a, b) => a.d - b.d);
    const reserved = this.gate.active ? 1 : 0;
    for (let i = 0; i < pool.length - reserved; i++) {
      const L = pool[i]!, e = list[i];
      if (!e) { L.intensity = 0; L.position.set(0, -1000, 0); continue; }
      L.position.set(e.l.pos[0], e.l.pos[1], e.l.pos[2]);
      if (e.l.kind === 'red' && bulb) L.position.set(bulb.position.x + Math.sin(bulb.rotation.x) * 0.72, bulb.position.y - Math.cos(bulb.rotation.x) * 0.72, bulb.position.z);
      L.color.set(e.l.colour);
      L.distance = e.l.rangeM;
      L.intensity = e.l.kind === 'candle' ? e.l.intensity * this.fx.flames.level() : e.l.intensity;
    }
  }

  /* ---------- Voices and documents ---------- */

  private speak(l: StoryLine): void {
    if (l.who === 'tess' && this.story.get<boolean>('tess_taken') && l.id.startsWith('tw-')) { this.say(wraithLine('tess', l.text), 'tess', l.id); return; }
    if (l.who === 'thomas') { this.say(wraithLine('thomas', l.text), 'thomas', l.id); return; }
    const who = l.who === 'cell' ? 'maren' : l.who === 'vorne' && (l.via === 'tape' || l.via === 'radio') ? 'vorneTape' : l.who;
    if (!isSpeaker(who)) return;
    this.say(speakerLine(who, l.text), l.who, l.id);
  }

  private say(r: LineRender, who: string, lineId = `${who}-${Math.round(this.timeS * 1000)}`): void {
    const a = this.gate.parts.audio;
    const events = this.gate.d.world.events;
    const fig = who === 'carl' ? this.cast.carl : who === 'thomas' ? this.cast.father : who === 'cell' ? this.cast.creature : who === 'ruth' ? this.cast.ruth : null;
    this.voiceChain = this.voiceChain.then(async () => {
      events.emit('voice:started', { lineId, durationS: r.speech.durationS });
      fig?.speak(r.speech.visemes, r.speech.durationS);
      if (a) await a.say(r.job);
      events.emit('voice:ended', { lineId });
    });
  }

  private wardsSay(path: string): void { for (const l of this.story.run(path).lines) this.speak(l); }

  private openDoc(spec: DocumentSpec): void {
    this.closeDoc();
    const d = this.gate.d;
    const page = new LivePage(spec);
    const book = buildNotebook(page);
    if (!d.camera.parent) d.scene.add(d.camera);
    d.camera.add(book);
    book.position.set(0, -0.11, -0.42);
    book.rotation.set(Math.PI / 2 - 0.35, 0, 0);
    this.doc = { page, book, t: 0 };
    this.gate.player.lockControls();
  }

  private closeDoc(): void {
    if (!this.doc) return;
    this.doc.book.removeFromParent();
    this.doc.page.dispose();
    this.doc = null;
    this.gate.player.unlockControls();
  }

  private async saveAt(checkpoint: string): Promise<void> {
    const g = this.gate;
    const feet = g.player.feet;
    if (this.story.get<string>('checkpoint') !== checkpoint) this.story.set('checkpoint', checkpoint);
    g.player.setCheckpoint(checkpoint, { x: feet.x, z: feet.z, y: feet.y }, g.player.yaw);
    const save = { ...this.story.toSave(g.d.save), photos: [...this.camera.photos], resolve: Math.round(this.resolve.value), battery: Math.round(g.flashlight.battery) };
    Object.assign(g.d.save, save);
    await g.d.store?.writeSave('auto', save).catch(() => undefined);
  }

  /* ---------- Per frame ---------- */

  private frame(dt: number): void {
    if (!this.inside) return;
    const g = this.gate, p = g.parts, d = g.d, cam = d.camera;
    this.timeS += dt;
    const feet = g.player.feet;
    const r = this.roomAt(feet);
    const name = r?.name ?? null;
    if (name !== this.room) {
      this.room = name;
      if (name) {
        if (this.zone === 'labs') this.labs.enterRoom(name); else this.wards.enterRoom(name);
        if (this.zone === 'wards' && this.story.get<boolean>('cell_walked')) this.moveWatcher(name);
      }
    }
    if (this.zone === 'labs' && name === 'containment' && this.cast.creature?.root.visible) {
      const head = this.cast.creature.root.position.clone().setY(1.6);
      if (subjectsInFrame(g.player.eyePosition(new Vector3()), g.player.viewDirection(new Vector3()), [{ id: 'c', position: () => head, rangeM: 14 }], () => true).length) this.labs.seeFigure();
    }
    if (this.camera.up && this.zone === 'labs' && name === 'corridorA') {
      const t = v3(this.data.anchors.traceWall!.pos);
      if (subjectsInFrame(g.player.eyePosition(new Vector3()), g.player.viewDirection(new Vector3()), [{ id: 'trace', position: () => t }], (a, b) => p.physics.lineOfSight(a, b, 0.1)).length) this.labs.traceSeen();
    }
    this.wards.tick(dt, this.zone === 'wards');
    /* Doors swing; the red bulb swings when the Echo speaks (§6). */
    for (const [n, an] of this.doorAnim) {
      const part = this.partsByName.get(n);
      an.t = Math.min(1, an.t + dt / 0.9);
      if (part) part.rotation.y = an.from + (an.to - an.from) * (an.t * an.t * (3 - 2 * an.t));
      if (an.t >= 1) this.doorAnim.delete(n);
    }
    this.bulbSwing = Math.max(0.08, this.bulbSwing - dt * 0.12);
    const bulb = this.partsByName.get('bulb');
    if (bulb) bulb.rotation.x = Math.sin(this.timeS * Math.PI * 2 * LB.bulbSwingHz) * LB.echoSpeakSwingRad * this.bulbSwing;
    this.lights();
    const listened = this.story.get<boolean>('wraith_listened');
    this.fx.flames.mesh.visible = this.zone === 'wards';
    this.fx.flames.update(dt, this.timeS, feet, listened);
    this.fx.ash.update(dt, this.timeS, cam.position, F.originM[1]);
    this.fx.gas.update(dt);
    this.cast.creature?.update(dt);
    if (this.carlRise && this.cast.carl) {
      const c = this.cast.carl, cr = this.carlRise;
      cr.t = Math.min(1, cr.t + dt / 1.6);
      c.root.position.lerpVectors(cr.from, cr.to, cr.t);
      c.root.rotation.set(-Math.PI / 2 * (1 - cr.t), -Math.PI / 2 * (1 - cr.t), 0, 'YXZ');
      if (cr.t >= 0.5) c.setPose('slump', 0.6);
      if (cr.t >= 1) { this.carlRise = null; this.carlFollow = new Follower(c, WB.carlFollowM); }
    } else if (!this.carlFollow) this.cast.carl?.update(dt);
    if (this.cast.carl && !this.carlRise && !this.carlFollow && !this.gate.interact.focused() && this.room === 'vorneOffice' && this.wards.fatherDone && !this.story.get<boolean>('carl_freed') && !this.carlReg) {
      this.carlReg = true;
      this.reg('carl', this.cast.carl.handAnchor, 'help him up', () => this.wards.use('carl'), WB.carlHelpHoldS, 0.35);
    }
    this.tessFollow?.update(dt, feet);
    this.carlFollow?.update(dt, feet);
    /* Resolve: on the ink (§5 pass 5 blur and boil), the hands, the controls (§4). */
    const resolve = this.resolve.enabled ? this.resolve.value : 100;
    p.hands?.setTremble(resolve < RR.trembleBelow ? 1 - resolve / RR.trembleBelow : 0);
    if (this.resolve.harmonized) {
      g.player.yaw += Math.sin(this.timeS * Math.PI * 2 * RR.harmonizedDriftHz) * (RR.harmonizedDriftDeg * Math.PI / 180) * dt;
      if ((this.innerIn -= dt) <= 0) { this.innerIn = RR.innerVoiceEveryS; this.wardsSay('wards.harmonized'); }
    }
    if (this.whisperAt.untilS > this.timeS && !this.resolve.harmonized) this.whisperVoice = true; else this.whisperVoice = false;
    if (this.doc) {
      this.doc.t += dt;
      this.doc.page.setWriteProgress(this.doc.t);
      const c = d.input.controls;
      if (this.doc.t > 0.6 && (c.pressed.has('interact') || c.pressed.has('back'))) this.closeDoc();
    }
    p.hands?.update(dt, cam);
    if (p.audio) {
      const fwd = g.player.viewDirection(new Vector3());
      p.audio.setListener({ x: cam.position.x, y: cam.position.y, z: cam.position.z }, { x: fwd.x, y: fwd.y, z: fwd.z });
      p.audio.setState({ night: 1, resolve, walkerDistanceM: Infinity, exertion: g.player.exhausted ? 1 : g.player.sprinting ? 0.6 : 0 });
      p.audio.update();
    }
    d.ink.render({ timeS: this.timeS, dt, resolve: resolve / 100 });
    this.camera.grab(d.renderer.domElement as HTMLCanvasElement);
  }

  private carlReg = false;
  private whisperVoice = false;

  /** Walked away: the figure stands at the far end of the next room, watching (§3 D-02). */
  private moveWatcher(room: string): void {
    const c = this.cast.creature;
    if (!c || room === this.watcherRoom) return;
    this.watcherRoom = room;
    const spot: Record<string, Vec3> = {
      stair: [-2.4, 0, 56.4], wardHall: [-8.8, 0, 51.2], longWard: [-6, 0, 94], files: [5.6, 0, 56.6], maze: [15.6, 0, 80.4], heart: [15.6, 0, 63.6], vorneOffice: [25.4, 0, 71],
    };
    const s = spot[room];
    if (!s) return;
    c.root.visible = true;
    c.root.position.set(F.originM[0] + s[0], F.originM[1] + s[1], F.originM[2] + s[2]);
    c.setPose('stand', 0);
  }

  /* ---------- Evidence hooks (tools/p3-evidence.mjs) ---------- */

  probe(): FacilityProbe {
    const f = this.gate.player.feet;
    return {
      inside: this.inside, zone: this.zone, room: this.room, feet: { x: f.x, y: f.y, z: f.z },
      flags: this.story.flags(), tally: this.story.get<number>('tally'), checkpoint: this.story.get<string>('checkpoint'),
      resolve: this.resolve.value, harmonized: this.resolve.harmonized,
      molds: this.molds.agents.map((m) => ({ id: m.id, state: m.state })), wraiths: [...this.wraiths.wraiths.keys()],
      photos: this.camera.photos.length, ended: this.ended, castReady: this.castReady, castMs: this.castMs, hauntings: this.haunted.hauntings,
      stats: this.data.stats,
    };
  }

  /** Facility anchors in world space (and the cast's hands), for the evidence run. */
  anchors(): Record<string, { x: number; y: number; z: number; rotY?: number }> {
    const out: Record<string, { x: number; y: number; z: number; rotY?: number }> = {};
    for (const [k, a] of Object.entries(this.data.anchors)) out[k] = { x: a.pos[0], y: a.pos[1], z: a.pos[2], rotY: a.rotY };
    for (const d of this.data.doors) out[`door.${d.id}`] = { x: d.center[0], y: 1.2, z: d.center[2] };
    const w = new Vector3();
    if (this.cast.father) out['father.hand'] = this.cast.father.handAnchor.getWorldPosition(w).clone();
    if (this.cast.carl) out['carl.hand'] = this.cast.carl.handAnchor.getWorldPosition(w).clone();
    if (this.cast.tessWraith) out['tessWraith'] = this.cast.tessWraith.root.position.clone();
    if (this.cast.ruth) out['ruth'] = this.cast.ruth.root.position.clone();
    for (const [k, o] of this.ridgeProps) out[k] = o.getWorldPosition(w).clone();
    const piano = this.gate.d.scene.getObjectByName('piano');
    if (piano) for (const k of piano.children) if (k.name.startsWith('key:')) out[`piano.${k.name.slice(4)}`] = k.getWorldPosition(w).clone();
    return out;
  }

  /** Snaps the viewfinder and takes a photo now (the evidence run's shutter, through the real camera path). */
  photoNow(): string[] { this.gate.d.ink.viewfinder.snap(true); return this.camera.expose(); }
}

/* ---------- Small props ---------- */

function propGroup(build: (k: Kit) => void): Group {
  const k = new Kit();
  build(k);
  const g = kitToThree(k.groups(), 'prop');
  addContourHull(g);
  return g;
}

/** Thomas Cole's piano in the lake house (SQ-01): 13 keys from G4, each its own small group. */
function buildPiano(): Group {
  const P = RS.piano;
  const g = propGroup((k) => {
    k.boxC('wood', [0, P.heightM / 2, 0], [P.widthM, P.heightM, P.depthM]);
    k.boxC('dark', [0, 0.74, -P.depthM / 2 - 0.1], [P.widthM - 0.1, 0.04, 0.22]);
  });
  g.name = 'piano';
  const names = ['G4', 'G#4', 'A4', 'A#4', 'B4', 'C5', 'C#5', 'D5', 'D#5', 'E5', 'F5', 'F#5', 'G5'];
  let white = 0;
  names.forEach((n) => {
    const black = n.includes('#');
    const key = propGroup((k) => k.boxC(black ? 'dark' : 'trim', [0, 0, 0], black ? [P.keyM * 0.6, 0.02, 0.1] : [P.keyM * 0.95, 0.018, 0.16]));
    key.name = `key:${n}`;
    const x = -P.keyM * 4 + (black ? white - 0.5 : white) * P.keyM;
    key.position.set(x, 0.77 + (black ? 0.015 : 0), -P.depthM / 2 - (black ? 0.06 : 0.12));
    if (!black) white++;
    g.add(key);
  });
  return g;
}

/** Absorb: flour on Maren's own sleeves from then on (§7 Thomas "flour on his sleeves"). */
function flourHands(g: GateLevel): void {
  const hands = g.parts.hands;
  if (!hands) return;
  hands.root.traverse((o) => {
    const m = (o as Mesh).material as MeshStandardNodeMaterial | undefined;
    if (!m || !(o as Mesh).isMesh || m.userData.floured) return;
    m.userData.floured = true;
    const base = m.colorNode ?? attribute('tint', 'vec3');
    const dots = smoothstep(0.82, 0.9, fract(sin(positionLocal.x.mul(91).add(positionLocal.y.mul(57)).add(positionLocal.z.mul(33))).mul(43758.5)));
    m.colorNode = mix(base as never, vec3(0.93, 0.91, 0.86), dots.mul(float(0.85)));
    m.needsUpdate = true;
  });
}

