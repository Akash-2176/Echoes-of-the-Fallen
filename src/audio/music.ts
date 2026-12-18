/* Adaptive music (§8): procedural stems on one Web Audio clock. The Ridge (D minor, no pulse):
     Drone   always: wind-driven, pink noise from the gusts exciting resonators tuned to
             D minor over a sine bed that swells with them; darker at night.
     Towers  distant relay-tower tones, a beating sine pair per tower heard from its direction;
             a repaired tower holds one steady tone (SQ-02).
     Dread   low Resolve, Walkers near, night: a minor-second cluster on D, a sub rumble and a
             high glass pair. Its level is also a signal the rain follows (§6).
     Chorus  Echo nearby (silent on the Ridge; built the first time it is raised).
   Pulse is not a Ridge stem (§8 table: "No pulse"). */
import { RIDGE_LAYOUT } from '../core/tuning';
import { stream } from '../core/rng';
import { noteHz } from './voices';
import { RIDGE_MUSIC as M } from '../core/tuning';
import { type Vec3, clamp01, dbToGain, glide, loopNoise } from './mix';

export const VERSION = 1;

/* ---------- The gusts ---------- */

/** The gust level at time t (seconds since the gust signal started): the same sum of slow
 *  sines the audio graph plays, for anything else that sways with the wind. */
export function gustAt(t: number): number {
  let g = M.gust.mean;
  M.gust.hz.forEach((hz, i) => { g += (M.gust.depth[i] ?? 0) * Math.sin(2 * Math.PI * hz * t); });
  return g;
}

/** One slow gust signal on the audio clock, shared by the drone and the wind bed. */
export class Gust {
  readonly output: GainNode;
  readonly startedAt: number;
  constructor(ctx: BaseAudioContext) {
    this.output = ctx.createGain();
    const at = ctx.currentTime;
    this.startedAt = at;
    const dc = new ConstantSourceNode(ctx, { offset: M.gust.mean });
    dc.connect(this.output);
    dc.start(at);
    M.gust.hz.forEach((hz, i) => {
      const o = new OscillatorNode(ctx, { frequency: hz });
      const g = new GainNode(ctx, { gain: M.gust.depth[i] ?? 0 });
      o.connect(g).connect(this.output);
      o.start(at);
    });
  }
  /** The gust level now, for visuals. */
  level(ctxTime: number): number { return gustAt(ctxTime - this.startedAt); }
}

/* ---------- Towers ---------- */

export interface TowerState { x: number; z: number; repaired: boolean }

export interface TowerVoice {
  /** -1 left .. 1 right */
  pan: number;
  gainDb: number;
  lowpassHz: number;
  /** Frequency of the second sine minus the first: 0 once repaired. */
  beatHz: number;
}

/** Where a tower's tone sits for a listener at `pos` facing `forward` (x east, z south). */
export function towerVoice(index: number, tower: TowerState, pos: Vec3, forward: Vec3): TowerVoice {
  const dx = tower.x - pos.x, dz = tower.z - pos.z;
  const dist = Math.max(1, Math.hypot(dx, dz));
  const fl = Math.hypot(forward.x, forward.z) || 1;
  const fx = forward.x / fl, fz = forward.z / fl;
  /* right = forward x up = (-fz, 0, fx) */
  const pan = (dx * -fz + dz * fx) / dist;
  const front = (dx * fx + dz * fz) / dist;
  const gainDb = Math.max(M.towerMinDb, M.towerDb - 20 * M.towerRolloff * Math.log10(dist / M.towerRefM));
  const air = Math.max(M.towerAirMinHz, M.towerAirHzAtRef * (M.towerRefM / dist));
  const behind = front < 0 ? 1 - (1 - M.towerBehindMuffle) * -front : 1;
  const beat = M.towerBeatHz[index % M.towerBeatHz.length] ?? 1;
  return { pan, gainDb, lowpassHz: air * behind, beatHz: tower.repaired ? 0 : beat };
}

/** Default towers: the four SQ-02 relays, all broken. */
export const RIDGE_TOWERS = (): TowerState[] => RIDGE_LAYOUT.towers.map(([x, z]) => ({ x, z, repaired: false }));

/* ---------- Dread ---------- */

export interface DreadInputs {
  /** 0..100 */
  resolve: number;
  /** Distance to the nearest Shadow Walker in metres (Infinity if none). */
  walkerDistanceM: number;
  /** 0 dusk .. 1 full night */
  night: number;
}

/** The dread stem's level (§8 "Dread (low Resolve)", the Ridge adds Walkers near and night). */
export function dreadFrom(i: DreadInputs): number {
  const fromResolve = clamp01((M.dreadLowResolveFrom - i.resolve) / M.dreadLowResolveFrom);
  const fromWalker = Number.isFinite(i.walkerDistanceM) ? clamp01(1 - i.walkerDistanceM / M.dreadWalkerRadiusM) : 0;
  const fromNight = clamp01(i.night) * M.dreadNightShare;
  return clamp01(Math.max(fromResolve, fromWalker, fromNight));
}

/* ---------- The stems ---------- */

export interface MusicOptions {
  gust?: Gust;
  towers?: TowerState[];
}

interface TowerNodes {
  a: OscillatorNode;
  b: OscillatorNode;
  gate: GainNode;
  level: GainNode;
  air: BiquadFilterNode;
  pan: StereoPannerNode;
  /** Next time the broken tower's gate changes, and whether it turns on. */
  nextAt: number;
  on: boolean;
  repaired: boolean;
  rng: ReturnType<typeof stream>;
}

export class Music {
  readonly ctx: BaseAudioContext;
  readonly output: GainNode;
  readonly gust: Gust;
  /** The smoothed dread level (0..1) as a signal: the rain bed follows it (§6). */
  readonly dreadSignal: ConstantSourceNode;
  private readonly dreadLevel: ConstantSourceNode;
  private readonly droneLowpass: BiquadFilterNode;
  private readonly sub: GainNode;
  private readonly stems: { drone: GainNode; towers: GainNode; dread: GainNode; chorus: GainNode };
  private readonly towerNodes: TowerNodes[] = [];
  private towers: TowerState[];
  private listener: { pos: Vec3; forward: Vec3 } = { pos: { x: 0, y: 0, z: 0 }, forward: { x: 0, y: 0, z: -1 } };
  private dreadValue = 0;
  private nightValue = 0;
  private chorusValue = 0;
  private chorusLevel: GainNode | null = null;

  constructor(ctx: BaseAudioContext, destination: AudioNode, opts: MusicOptions = {}) {
    this.ctx = ctx;
    const at = ctx.currentTime;
    this.output = ctx.createGain();
    this.output.connect(destination);
    this.gust = opts.gust ?? new Gust(ctx);
    const mk = (): GainNode => { const g = ctx.createGain(); g.connect(this.output); return g; };
    this.stems = { drone: mk(), towers: mk(), dread: mk(), chorus: mk() };

    /* Drone: wind through tuned resonators, and the bed. */
    this.stems.drone.gain.value = dbToGain(M.droneTrimDb);
    this.droneLowpass = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: M.dayLowpassHz, Q: 0.5 });
    this.droneLowpass.connect(this.stems.drone);
    const wind = loopNoise(ctx, 'pink', 'music:drone');
    const drive = new GainNode(ctx, { gain: 0 });
    const driveScale = new GainNode(ctx, { gain: M.windExcitation });
    this.gust.output.connect(driveScale).connect(drive.gain);
    wind.connect(drive);
    const resonators = new GainNode(ctx, { gain: 1 - M.bedMix });
    resonators.connect(this.droneLowpass);
    M.resonatorNotes.forEach((n, i) => {
      const f = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: noteHz(n), Q: M.resonatorQ });
      /* A band-pass at high Q passes little energy: the Q makes up its level. */
      const g = new GainNode(ctx, { gain: dbToGain(M.resonatorDb[i] ?? 0) * Math.sqrt(M.resonatorQ) });
      drive.connect(f).connect(g).connect(resonators);
    });
    const bed = new GainNode(ctx, { gain: 0 });
    const bedScale = new GainNode(ctx, { gain: M.bedMix });
    this.gust.output.connect(bedScale).connect(bed.gain);
    bed.connect(this.droneLowpass);
    /* The bed's notes are harmonics of its root (D1, D2 = 2 x D1, A2 = 3 x D1): the root is
       one sine that grows at night; the rest share one oscillator with a periodic wave. */
    this.sub = new GainNode(ctx, { gain: 1 });
    const root = noteHz(M.bedNotes[0]);
    const rootOsc = new OscillatorNode(ctx, { type: 'sine', frequency: root });
    rootOsc.connect(new GainNode(ctx, { gain: dbToGain(M.bedDb[0]) })).connect(this.sub).connect(bed);
    const partials = M.bedNotes.slice(1).map((n, i) => ({ k: Math.round(noteHz(n) / root), g: dbToGain(M.bedDb[i + 1] ?? 0) }));
    const kMax = Math.max(...partials.map((p) => p.k));
    const real = new Float32Array(kMax + 1), imag = new Float32Array(kMax + 1);
    for (const p of partials) imag[p.k] = p.g;
    const upper = new OscillatorNode(ctx, { frequency: root });
    upper.setPeriodicWave(ctx.createPeriodicWave(real, imag, { disableNormalization: true }));
    upper.connect(bed);
    rootOsc.start(at); upper.start(at);

    /* Towers */
    this.towers = (opts.towers ?? RIDGE_TOWERS()).map((t) => ({ ...t }));
    this.towers.forEach((t, i) => {
      const f = noteHz(M.towerNotes[i % M.towerNotes.length] ?? 'A4');
      const beat = M.towerBeatHz[i % M.towerBeatHz.length] ?? 1;
      const a = new OscillatorNode(ctx, { frequency: f });
      const b = new OscillatorNode(ctx, { frequency: t.repaired ? f : f + beat });
      const pair = new GainNode(ctx, { gain: 0.5 });
      const gate = new GainNode(ctx, { gain: t.repaired ? dbToGain(M.towerRepairedDb) : 0 });
      const level = new GainNode(ctx, { gain: 0 });
      const air = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: M.towerAirHzAtRef, Q: 0.5 });
      const pan = new StereoPannerNode(ctx, { pan: 0 });
      a.connect(pair); b.connect(pair);
      pair.connect(gate).connect(level).connect(air).connect(pan).connect(this.stems.towers);
      a.start(at); b.start(at);
      const rng = stream(`music:tower${i}`);
      this.towerNodes.push({ a, b, gate, level, air, pan, nextAt: at + rng.range(0, M.towerOffS[1]), on: false, repaired: t.repaired, rng });
    });
    this.placeTowers(at);

    /* Dread */
    this.stems.dread.gain.value = dbToGain(M.dreadTrimDb);
    this.dreadLevel = new ConstantSourceNode(ctx, { offset: 0 });
    this.dreadLevel.start(at);
    this.dreadSignal = this.dreadLevel;
    const dreadAmp = new GainNode(ctx, { gain: 0 });
    this.dreadLevel.connect(dreadAmp.gain);
    const swell = new GainNode(ctx, { gain: 1 });
    const swellLfo = new OscillatorNode(ctx, { frequency: M.dreadSwellHz });
    const swellDepth = new GainNode(ctx, { gain: M.dreadSwellDepth });
    swellLfo.connect(swellDepth).connect(swell.gain);
    swellLfo.start(at);
    dreadAmp.connect(swell).connect(this.stems.dread);
    const clusterLp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: M.dreadClusterLowpassHz, Q: 0.7 });
    clusterLp.connect(dreadAmp);
    M.dreadClusterNotes.forEach((n, i) => {
      const o = new OscillatorNode(ctx, { type: 'triangle', frequency: noteHz(n) });
      o.connect(new GainNode(ctx, { gain: dbToGain(M.dreadClusterDb[i] ?? 0) })).connect(clusterLp);
      o.start(at);
    });
    const rumble = loopNoise(ctx, 'brown', 'music:dread');
    rumble.connect(new BiquadFilterNode(ctx, { type: 'lowpass', frequency: M.dreadRumbleLowpassHz, Q: 0.7 }))
      .connect(new GainNode(ctx, { gain: dbToGain(M.dreadRumbleDb) })).connect(dreadAmp);
    for (const n of M.dreadGlassNotes) {
      const o = new OscillatorNode(ctx, { frequency: noteHz(n) });
      o.connect(new GainNode(ctx, { gain: dbToGain(M.dreadGlassDb) })).connect(dreadAmp);
      o.start(at);
    }

    /* Chorus: silent until raised. */
    this.stems.chorus.gain.value = dbToGain(M.chorusTrimDb);
  }

  get dread(): number { return this.dreadValue; }
  get night(): number { return this.nightValue; }
  get chorus(): number { return this.chorusValue; }

  /** Dread 0..1 (use dreadFrom for the Ridge inputs). Rises and falls slowly. */
  setDread(v: number, at = this.ctx.currentTime): void {
    this.dreadValue = clamp01(v);
    glide(this.dreadLevel.offset, this.dreadValue, at, M.dreadTimeConstantS);
  }

  /** Night 0 (dusk) .. 1: the drone darkens and its lowest note grows. */
  setNight(v: number, at = this.ctx.currentTime): void {
    this.nightValue = clamp01(v);
    const hz = M.dayLowpassHz * (M.nightLowpassHz / M.dayLowpassHz) ** this.nightValue;
    glide(this.droneLowpass.frequency, hz, at, M.timeConstantS);
    glide(this.sub.gain, dbToGain(M.nightSubDb * this.nightValue), at, M.timeConstantS);
  }

  /** Chorus 0..1 (the Echo near). Built on first use. */
  setChorus(v: number, at = this.ctx.currentTime): void {
    this.chorusValue = clamp01(v);
    if (!this.chorusLevel && this.chorusValue > 0) this.chorusLevel = this.buildChorus(at);
    if (this.chorusLevel) glide(this.chorusLevel.gain, this.chorusValue, at, M.timeConstantS);
  }

  /** Replaces the towers' positions and repair state. */
  setTowers(towers: TowerState[], at = this.ctx.currentTime): void {
    towers.forEach((t, i) => {
      const cur = this.towers[i];
      if (!cur) return;
      cur.x = t.x; cur.z = t.z;
      if (cur.repaired !== t.repaired) this.setTowerRepaired(i, t.repaired, at);
    });
    this.placeTowers(at);
  }

  /** A repaired tower's tone steadies: the pair stops beating and stops fading out. */
  setTowerRepaired(index: number, repaired: boolean, at = this.ctx.currentTime): void {
    const t = this.towers[index];
    const n = this.towerNodes[index];
    if (!t || !n) return;
    t.repaired = repaired;
    n.repaired = repaired;
    const f = n.a.frequency.value;
    const beat = M.towerBeatHz[index % M.towerBeatHz.length] ?? 1;
    glide(n.b.frequency, repaired ? f : f + beat, at, M.towerFadeS);
    glide(n.gate.gain, repaired ? dbToGain(M.towerRepairedDb) : 0, at, M.towerFadeS / 2);
    n.on = false;
    n.nextAt = at + M.towerFadeS;
  }

  /** The listener's position and view direction: the tower tones pan and filter from it. */
  setListener(pos: Vec3, forward: Vec3, at = this.ctx.currentTime): void {
    this.listener = { pos: { ...pos }, forward: { ...forward } };
    this.placeTowers(at);
  }

  /** Schedules clock events (broken towers drifting in and out) up to `until`. */
  schedule(until: number): void {
    for (const n of this.towerNodes) {
      if (n.repaired) continue;
      while (n.nextAt < until) {
        const t = n.nextAt;
        n.on = !n.on;
        n.gate.gain.setTargetAtTime(n.on ? 1 : 0, t, M.towerFadeS / 3);
        n.nextAt = t + (n.on ? n.rng.range(M.towerOnS[0], M.towerOnS[1]) : n.rng.range(M.towerOffS[0], M.towerOffS[1]));
      }
    }
  }

  private placeTowers(at: number): void {
    this.towers.forEach((t, i) => {
      const n = this.towerNodes[i];
      if (!n) return;
      const v = towerVoice(i, t, this.listener.pos, this.listener.forward);
      glide(n.level.gain, dbToGain(v.gainDb), at);
      glide(n.air.frequency, v.lowpassHz, at);
      glide(n.pan.pan, Math.max(-1, Math.min(1, v.pan)), at);
    });
  }

  private buildChorus(at: number): GainNode {
    const ctx = this.ctx;
    const level = new GainNode(ctx, { gain: 0 });
    const voices = new GainNode(ctx, { gain: 1 / Math.sqrt(M.chorusNotes.length * M.chorusVoicesPerNote) });
    const rng = stream('music:chorus');
    for (const n of M.chorusNotes) {
      for (let k = 0; k < M.chorusVoicesPerNote; k++) {
        const o = new OscillatorNode(ctx, { type: 'sawtooth', frequency: noteHz(n), detune: rng.range(-M.chorusDetuneCents, M.chorusDetuneCents) });
        o.connect(voices);
        o.start(at);
      }
    }
    for (const hz of M.chorusFormantsHz) {
      voices.connect(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: hz, Q: M.chorusFormantQ })).connect(level);
    }
    level.connect(this.stems.chorus);
    return level;
  }
}
