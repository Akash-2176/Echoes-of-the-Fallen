/* Foley (§8): every sound is noise or oscillators shaped at runtime, nothing recorded.
     Steps    gravel a short high-passed burst, metal grating a resonant comb filter, linoleum
              and wood a low-passed thud, a puddle a band-passed splash, grass a soft rustle.
              Each step draws its parameters from a seeded stream, so no two steps match.
     Beds     rain (ground, Maren's jacket, the car roof) following the dread stem (§6), wind
              on the shared gusts, a fridge-like mains hum for lit rooms, breathing after a
              sprint, and the car for the opening drive (engine, tyres on gravel, wipers).
     Shots    flashlight click, battery pickup, tower repair (ratchet, then the relay coming
              up), keycard beep, the dead radio's static click.
     Body     the heartbeat (§8 Mix: it rises as Resolve falls), with a callback per beat for
              controller rumble (§9 feature 5).
   Positional sounds use HRTF panners (§8 Space). */
import { Pcg32, fnv1a32, stream } from '../core/rng';
import { WORLD_SEED } from '../core/tuning';
import { AUDIO_FILTER_Q as FQ, CAR_AUDIO as C, CAR_SOUND as CS, FOLEY_BREATH as B, FOLEY_SHOTS as S, FOLEY_SOUND as FS, FOLEY_STEPS as F, HEARTBEAT as H, HEARTBEAT_SOUND as HS, HUM, RADIO, RAIN_AUDIO, WIND } from '../core/tuning';
import { type Vec3, cachedBuffer, clamp01, dbToGain, glide, hrtfPanner, loopNoise, lowResolve, noiseBuffer } from './mix';
import type { Gust } from './music';

export const VERSION = 1;

export type Surface = 'gravel' | 'grass' | 'metal' | 'wood' | 'linoleum' | 'concrete' | 'puddle';
export const SURFACES: readonly Surface[] = ['gravel', 'grass', 'metal', 'wood', 'linoleum', 'concrete', 'puddle'];
export type FoleyShot = `step-${Surface}` | 'flashlight-click' | 'battery-pickup' | 'tower-repair' | 'keycard-beep' | 'radio-static-click';
export const FOLEY_SHOT_NAMES: readonly FoleyShot[] = [
  ...SURFACES.map((s) => `step-${s}` as const), 'flashlight-click', 'battery-pickup', 'tower-repair', 'keycard-beep', 'radio-static-click',
];

export interface FoleyParams {
  /** flashlight-click: switching on (true) or off. */
  on?: boolean;
  /** keycard-beep: accepted (true) or denied. */
  accepted?: boolean;
  /** Extra level in dB. */
  db?: number;
}

/* ---------- Step parameters (pure) ---------- */

export interface Grain { t: number; a: number }

export interface StepParams {
  surface: Surface;
  index: number;
  gain: number;
  /** The surface's main filter frequency (high-pass, band-pass or low-pass). */
  hz: number;
  q: number;
  durS: number;
  /** Heel then toe: envelope peaks relative to the step's start. */
  grains: Grain[];
  grainTcS: number;
  noiseOffsetS: number;
  thumpHz: number;
  boardHz: number;
  combS: number;
  feedback: number;
  ringS: number;
  drops: { t: number; hz: number; a: number }[];
}

type Range = readonly [number, number];
const mid = (r: Range): number => (r[0] + r[1]) / 2;
/** Redraws before a too-close step is pushed away from the previous one. */
const REDRAWS = 16;

/** The step sequence of one surface: deterministic (seeded by the world seed and the surface),
 *  and each step's main frequency stays at least F.minStepDelta of its range away from the
 *  previous step's, so consecutive steps never match. */
export class StepSequence {
  readonly surface: Surface;
  private readonly rng: Pcg32;
  private prevHz = Number.NaN;
  private n = 0;
  constructor(surface: Surface, seed = 'foley:step') {
    this.surface = surface;
    this.rng = stream(`${seed}:${surface}`);
  }

  next(): StepParams {
    const r = this.rng;
    const s = this.surface;
    const spec = F[s];
    const hzRange: Range = spec.hz;
    let hz = r.range(hzRange[0], hzRange[1]);
    const minGap = F.minStepDelta * (hzRange[1] - hzRange[0]);
    for (let k = 0; k < REDRAWS && Math.abs(hz - this.prevHz) < minGap; k++) hz = r.range(hzRange[0], hzRange[1]);
    if (Math.abs(hz - this.prevHz) < minGap) hz = this.prevHz + (this.prevHz < mid(hzRange) ? minGap : -minGap);
    this.prevHz = hz;
    const durS = r.range(spec.durMs[0], spec.durMs[1]) / 1000;
    const gain = dbToGain(spec.db + r.range(F.gainDb[0], F.gainDb[1]));
    const grainCount = 'grains' in spec ? r.int(spec.grains[0], spec.grains[1]) : 1;
    const toeT = r.range(F.heelToeMs[0], F.heelToeMs[1]) / 1000;
    const toeA = dbToGain(r.range(F.toeDb[0], F.toeDb[1]));
    const grains: Grain[] = [];
    for (let k = 0; k < grainCount; k++) grains.push({ t: k === 0 ? 0 : r.range(0, durS * FS.grainSpread), a: k === 0 ? 1 : r.range(FS.grainLevel[0], FS.grainLevel[1]) });
    const toeGrains = Math.max(1, Math.round(grainCount / 2));
    for (let k = 0; k < toeGrains; k++) grains.push({ t: toeT + (k === 0 ? 0 : r.range(0, durS * FS.toeSpread)), a: toeA * (k === 0 ? 1 : r.range(FS.grainLevel[0], FS.grainLevel[1])) });
    grains.sort((a, b) => a.t - b.t);
    const q = 'q' in spec ? r.range(spec.q[0], spec.q[1]) : Math.SQRT1_2;
    const thumpHz = 'thumpHz' in spec ? r.range(spec.thumpHz[0], spec.thumpHz[1]) : 0;
    const boardHz = 'boardHz' in spec ? r.range(spec.boardHz[0], spec.boardHz[1]) : 0;
    const combS = 'combMs' in spec ? r.range(spec.combMs[0], spec.combMs[1]) / 1000 : 0;
    const feedback = 'feedback' in spec ? r.range(spec.feedback[0], spec.feedback[1]) : 0;
    const ringS = 'ringMs' in spec ? r.range(spec.ringMs[0], spec.ringMs[1]) / 1000 : 0;
    const drops: StepParams['drops'] = [];
    if ('drops' in spec) {
      const nd = r.int(spec.drops[0], spec.drops[1]);
      for (let k = 0; k < nd; k++) drops.push({ t: r.range(FS.dropSpread[0], durS * FS.dropSpread[1]), hz: r.range(spec.dropHz[0], spec.dropHz[1]), a: r.range(FS.dropLevel[0], FS.dropLevel[1]) });
      drops.sort((a, b) => a.t - b.t);
    }
    const noiseOffsetS = r.next();
    return { surface: s, index: this.n++, gain, hz, q, durS, grains, grainTcS: durS / (grainCount + 1) / 2, noiseOffsetS, thumpHz, boardHz, combS, feedback, ringS, drops };
  }
}

/* ---------- Heartbeat (pure parts) ---------- */

/** S1 to S2 ("lub" to "dub") in seconds: shortens with the square root of the beat period. */
export const s1s2S = (bpm: number): number => Math.max(H.s1s2MinS, H.s1s2AtSixtyS * Math.sqrt(60 / bpm));

/** The heart rate for a Resolve (0..100) and exertion (0..1). */
export function heartRate(resolve: number, exertion: number): number {
  return Math.min(H.maxBpm, H.restBpm + H.fearBpm * lowResolve(resolve) + H.exertionBpm * clamp01(exertion));
}

/** Heartbeat level in dB on the body bus: felt at full Resolve, loud at none (§8). */
export const heartbeatDb = (resolve: number): number => H.minDb + (H.maxDb - H.minDb) * lowResolve(resolve);

/** Beat times from `from` up to `until`, each beat one period after the last at the rate in
 *  force when it fell. `rate(t)` gives the bpm at time t. */
export function heartbeatTimes(from: number, until: number, rate: (t: number) => number): { lub: number; dub: number }[] {
  const out: { lub: number; dub: number }[] = [];
  for (let t = from; t < until;) {
    const bpm = rate(t);
    out.push({ lub: t, dub: t + s1s2S(bpm) });
    t += 60 / bpm;
  }
  return out;
}

/* ---------- Generated buffers (pure) ---------- */

/** A stereo patter of drops: each a short damped resonance at a seeded frequency inside the
 *  band, at a seeded time and pan. Loops seamlessly (drops wrap around the end). */
export function patterSamples(fs: number, seconds: number, perS: number, band: Range, tauMs: Range, seed: string): [Float32Array, Float32Array] {
  const n = Math.round(seconds * fs);
  const l = new Float32Array(n), r = new Float32Array(n);
  const rng = new Pcg32(0, WORLD_SEED, 0, fnv1a32(`patter:${seed}`));
  const count = Math.round(perS * seconds);
  for (let k = 0; k < count; k++) {
    const at = Math.floor(rng.next() * n);
    const hz = band[0] * (band[1] / band[0]) ** rng.next();
    const tau = rng.range(tauMs[0], tauMs[1]) / 1000 * fs;
    const a = rng.range(FS.patterLevel[0], FS.patterLevel[1]) ** 2;
    const p = rng.next();
    const gl = Math.cos(p * Math.PI / 2) * a, gr = Math.sin(p * Math.PI / 2) * a;
    const w = 2 * Math.PI * hz / fs;
    const len = Math.ceil(tau * FS.patterRingTaus);
    for (let i = 0; i < len; i++) {
      const v = Math.exp(-i / tau) * Math.sin(w * i);
      const j = (at + i) % n;
      l[j] = (l[j] ?? 0) + v * gl;
      r[j] = (r[j] ?? 0) + v * gr;
    }
  }
  /* Normalise the RMS */
  let e = 0;
  for (let i = 0; i < n; i++) e += (l[i] ?? 0) ** 2 + (r[i] ?? 0) ** 2;
  const g = FS.patterRms / Math.sqrt(e / (2 * n) || 1);
  for (let i = 0; i < n; i++) { l[i] = (l[i] ?? 0) * g; r[i] = (r[i] ?? 0) * g; }
  return [l, r];
}

/* ---------- The foley player ---------- */

export interface FoleyBuses {
  sfx: AudioNode;
  ambience: AudioNode;
  body: AudioNode;
}

export interface FoleyOptions {
  gust?: Gust;
  /** The music's dread level signal: the rain follows it (§6). */
  dreadSignal?: AudioNode;
}

export type RainMode = 'outdoor' | 'car' | 'indoor';

/** Disconnects a shot's nodes when its last source ends. */
function cleanup(last: AudioScheduledSourceNode, nodes: AudioNode[]): void {
  last.onended = () => { for (const n of nodes) n.disconnect(); };
}

export class Foley {
  readonly ctx: BaseAudioContext;
  private readonly buses: FoleyBuses;
  private readonly sequences = new Map<Surface, StepSequence>();
  private readonly rng = stream('foley:shots');
  /* Beds */
  private readonly rainLevel: ConstantSourceNode;
  private readonly rainModes: Record<'ground' | 'jacket' | 'roof' | 'muffle', GainNode>;
  private readonly rainMuffle: BiquadFilterNode;
  private readonly rainHiss: AudioNode;
  /** The car-roof and indoor layers are built the first time the rain moves off Maren. */
  private shelterBuilt = false;
  private readonly windStrength: GainNode;
  private exertion = 0;
  private nextBreath = 0;
  private breathOut = true;
  private car: CarNodes | null = null;
  private nextWipe = 0;

  constructor(ctx: BaseAudioContext, buses: FoleyBuses, opts: FoleyOptions = {}) {
    this.ctx = ctx;
    this.buses = buses;
    const at = ctx.currentTime;
    this.nextBreath = at;
    this.nextWipe = at;

    /* Rain: one level signal (base intensity plus the dread stem) drives every layer. */
    this.rainLevel = new ConstantSourceNode(ctx, { offset: RAIN_AUDIO.duskIntensity });
    this.rainLevel.start(at);
    if (opts.dreadSignal) opts.dreadSignal.connect(new GainNode(ctx, { gain: RAIN_AUDIO.dreadIntensity })).connect(this.rainLevel.offset);
    this.rainMuffle = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: RAIN_AUDIO.muffleLowpassHz, Q: FQ.gentle });
    this.rainModes = {
      ground: new GainNode(ctx, { gain: 1 }),
      jacket: new GainNode(ctx, { gain: 1 }),
      roof: new GainNode(ctx, { gain: 0 }),
      muffle: new GainNode(ctx, { gain: 0 }),
    };
    this.rainModes.ground.connect(buses.ambience);
    this.rainModes.jacket.connect(buses.body);
    this.rainModes.roof.connect(buses.ambience);
    this.rainMuffle.connect(this.rainModes.muffle).connect(buses.ambience);
    this.rainHiss = loopNoise(ctx, 'pink', 'rain:hiss')
      .connect(new BiquadFilterNode(ctx, { type: 'highpass', frequency: RAIN_AUDIO.hissHighpassHz, Q: FQ.gentle }))
      .connect(new BiquadFilterNode(ctx, { type: 'lowpass', frequency: RAIN_AUDIO.hissLowpassHz, Q: FQ.gentle }));
    this.rainLayer(this.rainHiss, RAIN_AUDIO.hissDb, this.rainModes.ground);
    const drops = this.loopBuffer('rain:drops', (fs) => patterSamples(fs, RAIN_AUDIO.bufferS, RAIN_AUDIO.dropsPerS, [RAIN_AUDIO.dropBandHz * 0.5, RAIN_AUDIO.dropBandHz * 2], RAIN_AUDIO.dropTauMs, 'drops'));
    this.rainLayer(drops, RAIN_AUDIO.dropsDb, this.rainModes.ground);
    const jacket = this.loopBuffer('rain:jacket', (fs) => patterSamples(fs, RAIN_AUDIO.bufferS * RAIN_AUDIO.jacketLoopRatio, RAIN_AUDIO.jacketPerS, RAIN_AUDIO.jacketBandHz, RAIN_AUDIO.jacketTauMs, 'jacket'));
    this.rainLayer(jacket, RAIN_AUDIO.jacketDb, this.rainModes.jacket);

    /* Wind on the gusts */
    this.windStrength = new GainNode(ctx, { gain: 1 });
    const gustOut = opts.gust?.output;
    if (gustOut) {
      const wind = loopNoise(ctx, 'pink', 'wind:body');
      const lp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: WIND.lowpassHz, Q: WIND.lowpassQ });
      gustOut.connect(new GainNode(ctx, { gain: WIND.gustLowpassHz })).connect(lp.frequency);
      const amp = new GainNode(ctx, { gain: 0 });
      gustOut.connect(this.windStrength).connect(amp.gain);
      wind.connect(lp).connect(amp).connect(new GainNode(ctx, { gain: dbToGain(WIND.db) })).connect(buses.ambience);
      const whistle = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: WIND.whistleHz, Q: WIND.whistleQ });
      gustOut.connect(new GainNode(ctx, { gain: WIND.whistleHz * WIND.whistleSweep })).connect(whistle.frequency);
      loopNoise(ctx, 'white', 'wind:whistle').connect(whistle).connect(new GainNode(ctx, { gain: dbToGain(WIND.whistleDb) * Math.sqrt(WIND.whistleQ) })).connect(amp);
    }
  }

  /* ----- one-shots ----- */

  /** Plays a one-shot at `position` (HRTF) or, without one, at the listener (Maren's own
   *  sounds). Returns its length in seconds. */
  play(name: FoleyShot, position?: Vec3, params: FoleyParams = {}, at = this.ctx.currentTime): number {
    if (name.startsWith('step-')) return this.step(name.slice('step-'.length) as Surface, position, at, params.db);
    const out = this.output(this.buses.sfx, position, params.db ?? 0);
    let length = 0;
    switch (name) {
      case 'flashlight-click': length = this.click(out.input, at, params.on ?? true); break;
      case 'battery-pickup': length = this.battery(out.input, at); break;
      case 'tower-repair': length = this.towerRepair(out.input, at); break;
      case 'keycard-beep': length = this.keycard(out.input, at, params.accepted ?? true); break;
      case 'radio-static-click': length = this.staticClick(out.input, at); break;
    }
    this.release(out.nodes, at + length);
    return length;
  }

  /** One footstep on a surface (its parameters come from the surface's seeded sequence). */
  step(surface: Surface, position?: Vec3, at = this.ctx.currentTime, db = 0): number {
    let seq = this.sequences.get(surface);
    if (!seq) { seq = new StepSequence(surface); this.sequences.set(surface, seq); }
    const out = this.output(this.buses.sfx, position, db);
    const length = this.renderStep(seq.next(), out.input, at);
    this.release(out.nodes, at + length);
    return length;
  }

  /** Renders given step parameters into `out` (the sequence is bypassed: evidence and tests). */
  renderStep(p: StepParams, out: AudioNode, at: number): number {
    const ctx = this.ctx;
    const nodes: AudioNode[] = [];
    const add = <T extends AudioNode>(n: T): T => { nodes.push(n); return n; };
    const total = p.durS + p.ringS + FS.releaseS;
    const src = add(ctx.createBufferSource());
    src.buffer = noiseBuffer(ctx, 'white');
    const env = add(new GainNode(ctx, { gain: 0 }));
    const peak = (g: Grain, attackTc: number, decayTc: number): void => {
      const t = at + g.t;
      if (attackTc > 0) env.gain.setTargetAtTime(g.a * p.gain, t, attackTc);
      else env.gain.setValueAtTime(g.a * p.gain, t);
      env.gain.setTargetAtTime(0, t + attackTc * 3, decayTc);
    };
    const thump = (g: Grain): void => {
      const o = add(new OscillatorNode(ctx, { frequency: p.thumpHz }));
      const og = add(new GainNode(ctx, { gain: 0 }));
      o.frequency.setValueAtTime(p.thumpHz, at + g.t);
      o.frequency.exponentialRampToValueAtTime(p.thumpHz * F.thumpDrop, at + g.t + p.durS);
      og.gain.setValueAtTime(g.a * p.gain, at + g.t);
      og.gain.setTargetAtTime(0, at + g.t, p.durS * FS.thumpDecay);
      o.connect(og).connect(out);
      o.start(at + g.t); o.stop(at + g.t + p.durS * FS.thumpLength);
    };
    env.gain.setValueAtTime(0, at);
    switch (p.surface) {
      case 'gravel': {
        src.connect(add(new BiquadFilterNode(ctx, { type: 'highpass', frequency: p.hz, Q: FQ.butterworth })))
          .connect(add(new BiquadFilterNode(ctx, { type: 'highpass', frequency: p.hz * FS.gravelSecondHighpass, Q: FQ.gentle }))).connect(env).connect(out);
        for (const g of p.grains) peak(g, 0, p.grainTcS);
        break;
      }
      case 'grass': {
        src.connect(add(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: p.hz, Q: p.q }))).connect(env).connect(out);
        for (const g of p.grains) peak(g, p.grainTcS * FS.grassAttack, p.grainTcS * FS.grassDecay);
        break;
      }
      case 'metal': {
        /* An impulse rings a comb: delay with feedback, the grating's bars. */
        const sum = add(new GainNode(ctx, { gain: 1 }));
        const delay = add(new DelayNode(ctx, { delayTime: p.combS, maxDelayTime: FS.combMaxDelayS }));
        const fb = add(new GainNode(ctx, { gain: p.feedback }));
        src.connect(env).connect(add(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: p.hz, Q: FS.metalBandQ }))).connect(sum);
        sum.connect(delay).connect(fb).connect(sum);
        sum.connect(out);
        fb.gain.setValueAtTime(p.feedback, at);
        fb.gain.setValueAtTime(0, at + p.durS + p.ringS);
        for (const g of p.grains) peak(g, 0, p.durS * FS.metalImpulseDecay);
        break;
      }
      case 'wood':
      case 'linoleum':
      case 'concrete': {
        src.connect(add(new BiquadFilterNode(ctx, { type: 'lowpass', frequency: p.hz, Q: FS.thudLowpassQ }))).connect(env).connect(out);
        if (p.surface === 'wood') src.connect(add(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: p.boardHz, Q: F.wood.boardQ }))).connect(env);
        for (const g of p.grains) peak(g, 0, p.durS * FS.thudDecay);
        for (const g of p.grains) thump(g);
        break;
      }
      case 'puddle': {
        src.connect(add(new BiquadFilterNode(ctx, { type: 'bandpass', frequency: p.hz, Q: p.q }))).connect(env).connect(out);
        for (const g of p.grains) peak(g, FS.splashAttackS, p.grainTcS * FS.splashDecay);
        for (const d of p.drops) {
          const o = add(new OscillatorNode(ctx, { frequency: d.hz }));
          const og = add(new GainNode(ctx, { gain: 0 }));
          o.frequency.setValueAtTime(d.hz, at + d.t);
          o.frequency.exponentialRampToValueAtTime(d.hz * FS.dropChirp, at + d.t + FS.dropChirpS);
          og.gain.setValueAtTime(d.a * p.gain, at + d.t);
          og.gain.setTargetAtTime(0, at + d.t, FS.dropDecayS);
          o.connect(og).connect(out);
          o.start(at + d.t); o.stop(at + d.t + FS.dropChirpS + FS.releaseS);
        }
        break;
      }
    }
    src.start(at, p.noiseOffsetS * (src.buffer.duration - total), total);
    cleanup(src, nodes);
    return total;
  }

  /** A shot's input: a level trim, then an HRTF panner when it has a position. */
  private output(bus: AudioNode, position: Vec3 | undefined, db: number): { input: GainNode; nodes: AudioNode[] } {
    const g = new GainNode(this.ctx, { gain: dbToGain(db) });
    if (!position) { g.connect(bus); return { input: g, nodes: [g] }; }
    const pan = hrtfPanner(this.ctx, position);
    g.connect(pan).connect(bus);
    return { input: g, nodes: [g, pan] };
  }

  /** Disconnects nodes shared by a shot's parts once the whole shot is over. */
  private release(nodes: AudioNode[], at: number): void {
    const timer = new ConstantSourceNode(this.ctx, { offset: 0 });
    timer.start(at);
    timer.stop(at + FS.releaseS);
    cleanup(timer, nodes);
  }

  private noiseBurst(out: AudioNode, at: number, durS: number, filters: BiquadFilterOptions[], env: (g: AudioParam) => void): AudioBufferSourceNode {
    const ctx = this.ctx;
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer(ctx, 'white');
    const nodes: AudioNode[] = [];
    let chain: AudioNode = src;
    for (const f of filters) { const n = new BiquadFilterNode(ctx, f); nodes.push(n); chain = chain.connect(n); }
    const g = new GainNode(ctx, { gain: 0 });
    nodes.push(g);
    env(g.gain);
    chain.connect(g).connect(out);
    src.start(at, this.rng.range(0, src.buffer.duration - durS - FS.releaseS), durS);
    cleanup(src, nodes);
    return src;
  }

  private tone(out: AudioNode, at: number, type: OscillatorType, hz: number, durS: number, peak: number, tc: number, lowpassHz?: number): OscillatorNode {
    const ctx = this.ctx;
    const o = new OscillatorNode(ctx, { type, frequency: hz });
    const g = new GainNode(ctx, { gain: 0 });
    g.gain.setValueAtTime(0, at);
    g.gain.setTargetAtTime(peak, at, FS.toneAttackS);
    g.gain.setTargetAtTime(0, at + durS, tc);
    const nodes: AudioNode[] = [g];
    if (lowpassHz) { const lp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: lowpassHz, Q: FQ.butterworth }); nodes.push(lp); o.connect(lp).connect(g); } else o.connect(g);
    g.connect(out);
    o.start(at); o.stop(at + durS + tc * FS.toneTailTaus);
    cleanup(o, nodes);
    return o;
  }

  /** A short decaying burst through one band-pass (a click, a rattle, a lock). */
  private tick(out: AudioNode, at: number, hz: number, q: number, level: number, tc: number): void {
    this.noiseBurst(out, at, tc * FS.toneTailTaus + FS.releaseS, [{ type: 'bandpass', frequency: hz, Q: q }], (g) => { g.setValueAtTime(level, at); g.setTargetAtTime(0, at, tc); });
  }

  private click(out: AudioNode, at: number, on: boolean): number {
    const c = FS.click;
    const lvl = dbToGain(S.clickDb) * c.drive;
    const shift = on ? 1 : c.offShift;
    S.clickHz.forEach((hz, k) => this.tick(out, at + k * c.gapS, hz * shift, c.q, lvl * (k === 0 ? 1 : c.secondLevel), c.releaseS));
    return c.lengthS;
  }

  private staticClick(out: AudioNode, at: number): number {
    const c = FS.staticClick;
    const lvl = dbToGain(S.staticClickDb);
    const band: BiquadFilterOptions[] = [{ type: 'highpass', frequency: RADIO.bandLowHz, Q: FQ.butterworth }, { type: 'lowpass', frequency: RADIO.bandHighHz, Q: FQ.butterworth }];
    this.noiseBurst(out, at, c.burstS, band, (g) => {
      g.setValueAtTime(lvl * c.attack, at);
      g.setTargetAtTime(lvl * c.hold, at + FS.splashAttackS, c.holdTc);
      g.setTargetAtTime(0, at + c.holdS, c.releaseTc);
    });
    for (let k = 0; k < c.crackles; k++) {
      const t = at + this.rng.range(c.spreadS[0], c.spreadS[1]);
      const a = lvl * this.rng.range(c.crackleLevel[0], c.crackleLevel[1]);
      this.noiseBurst(out, t, c.crackleS, band, (g) => { g.setValueAtTime(a, t); g.setTargetAtTime(0, t, c.crackleTc); });
    }
    return c.lengthS;
  }

  private battery(out: AudioNode, at: number): number {
    const c = FS.battery;
    const lvl = dbToGain(S.batteryDb);
    /* rattle, then the clink of the cell, then the slide into the torch and a click home */
    let t = at;
    for (let k = 0; k < c.rattles; k++) {
      this.tick(out, t, this.rng.range(c.rattleHz[0], c.rattleHz[1]), c.rattleQ, lvl * c.rattleLevel, c.rattleTc);
      t += this.rng.range(c.rattleGapS[0], c.rattleGapS[1]);
    }
    for (const hz of S.batteryClinkHz) this.tone(out, at + c.clinkAtS, 'sine', hz * (1 + this.rng.range(-c.clinkDetune, c.clinkDetune)), FS.toneAttackS, lvl * c.clinkLevel, c.clinkTc);
    const ts = at + c.slideAtS;
    this.noiseBurst(out, ts, c.slideS + FS.releaseS, [{ type: 'bandpass', frequency: c.slideHz, Q: c.slideQ }], (g) => {
      g.setValueAtTime(0, ts); g.linearRampToValueAtTime(lvl * c.slideLevel, ts + c.slidePeakS); g.linearRampToValueAtTime(0, ts + c.slideS);
    });
    this.click(out, at + c.clickAtS, true);
    return c.lengthS;
  }

  private towerRepair(out: AudioNode, at: number): number {
    const ctx = this.ctx;
    const lvl = dbToGain(S.repairDb);
    const rc = FS.ratchet;
    /* The ratchet: clicks through a comb that rises in pitch as the bolt tightens. */
    const period = 1 / S.ratchetPerS;
    for (let k = 0; k < S.ratchetClicks; k++) {
      const t = at + k * period * (1 + this.rng.range(-rc.jitter, rc.jitter));
      const combMs = S.ratchetCombMs[0] + (S.ratchetCombMs[1] - S.ratchetCombMs[0]) * k / (S.ratchetClicks - 1);
      const sum = new GainNode(ctx, { gain: 1 });
      const delay = new DelayNode(ctx, { delayTime: combMs / 1000, maxDelayTime: rc.maxDelayS });
      const fb = new GainNode(ctx, { gain: rc.feedback });
      sum.connect(delay).connect(fb).connect(sum);
      sum.connect(out);
      fb.gain.setValueAtTime(0, t + rc.ringS);
      const src = this.noiseBurst(sum, t, rc.ringS + FS.releaseS, [{ type: 'highpass', frequency: rc.highpassHz, Q: FQ.butterworth }], (g) => { g.setValueAtTime(lvl, t); g.setTargetAtTime(0, t, rc.clickTc); });
      const own = src.onended;
      src.onended = (e) => { own?.call(src, e); sum.disconnect(); delay.disconnect(); fb.disconnect(); };
    }
    /* The relay closing, then coming up: a buzz climbing to the mains octave and settling. */
    const r = FS.relay;
    const tr = at + S.ratchetClicks * period + r.gapS;
    this.tone(out, tr, 'sine', r.clackHz, FS.toneAttackS, lvl * r.clackLevel, r.clackTc);
    this.tick(out, tr, r.clickHz, r.clickQ, lvl * r.clickLevel, r.clickTc);
    const o = new OscillatorNode(ctx, { type: 'sawtooth', frequency: S.relayHz[0] });
    const lp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: r.lowpassHz[0], Q: r.lowpassQ });
    const g = new GainNode(ctx, { gain: 0 });
    const t0 = tr + r.onsetS;
    const tUp = t0 + S.relayRiseS;
    o.frequency.setValueAtTime(S.relayHz[0], t0);
    o.frequency.exponentialRampToValueAtTime(S.relayHz[1], tUp);
    lp.frequency.setValueAtTime(r.lowpassHz[0], t0);
    lp.frequency.exponentialRampToValueAtTime(r.lowpassHz[1], tUp);
    g.gain.setValueAtTime(0, t0);
    g.gain.linearRampToValueAtTime(lvl * r.peak, tUp);
    g.gain.setTargetAtTime(lvl * r.settle, tUp, r.settleTc);
    g.gain.setTargetAtTime(0, tUp + S.relayHoldS, r.releaseTc);
    const end = tUp + S.relayHoldS + r.tailS;
    o.connect(lp).connect(g).connect(out);
    o.start(t0); o.stop(end);
    cleanup(o, [lp, g]);
    return end - at;
  }

  private keycard(out: AudioNode, at: number, accepted: boolean): number {
    const c = FS.keycard;
    const lvl = dbToGain(S.beepDb);
    if (!accepted) { this.tone(out, at, 'square', S.beepDeniedHz, S.beepDeniedS, lvl, c.deniedReleaseTc, c.lowpassHz); return S.beepDeniedS + c.tailS; }
    S.beepHz.forEach((hz, k) => this.tone(out, at + k * S.beepS * c.gap, 'square', hz, S.beepS, lvl, c.releaseTc, c.lowpassHz));
    /* the lock lets go */
    const tl = at + S.beepHz.length * S.beepS * c.gap + c.lockAtS;
    this.tick(out, tl, c.lockHz, c.lockQ, lvl * c.lockLevel, c.lockTc);
    this.tone(out, tl, 'sine', c.lockThumpHz, FS.toneAttackS, lvl * c.lockThumpLevel, c.lockThumpTc);
    return tl + c.tailS - at;
  }

  /* ----- beds ----- */

  /** Base rain intensity (0..1; the dread stem adds to it, §6). */
  setRain(intensity: number, at = this.ctx.currentTime): void {
    glide(this.rainLevel.offset, Math.max(0, intensity), at, RAIN_AUDIO.intensityGlideS);
  }

  /** Where the rain is heard: on Maren and the ground, on the car roof, or muffled indoors. */
  setRainMode(mode: RainMode, at = this.ctx.currentTime): void {
    if (mode !== 'outdoor' && !this.shelterBuilt) {
      this.shelterBuilt = true;
      const roof = this.loopBuffer('rain:roof', (fs) => patterSamples(fs, RAIN_AUDIO.bufferS * RAIN_AUDIO.roofLoopRatio, RAIN_AUDIO.roofPerS, RAIN_AUDIO.roofBandHz, RAIN_AUDIO.roofTauMs, 'roof'));
      this.rainLayer(roof, RAIN_AUDIO.roofDb, this.rainModes.roof);
      this.rainLayer(roof, RAIN_AUDIO.roofDb, this.rainMuffle);
      this.rainLayer(this.rainHiss, RAIN_AUDIO.hissDb, this.rainMuffle);
    }
    const on = (k: keyof Foley['rainModes'], v: boolean): void => glide(this.rainModes[k].gain, v ? 1 : 0, at, RAIN_AUDIO.modeGlideS);
    on('ground', mode === 'outdoor'); on('jacket', mode === 'outdoor');
    on('roof', mode === 'car'); on('muffle', mode === 'indoor');
  }

  /** One rain layer: its gain follows the rain level signal (base intensity plus dread). */
  private rainLayer(src: AudioNode, db: number, dest: AudioNode): void {
    const g = new GainNode(this.ctx, { gain: 0 });
    this.rainLevel.connect(new GainNode(this.ctx, { gain: dbToGain(db) })).connect(g.gain);
    src.connect(g).connect(dest);
  }

  /** Wind strength (0..1, multiplies the gusts). */
  setWind(strength: number, at = this.ctx.currentTime): void {
    glide(this.windStrength.gain, Math.max(0, strength), at, WIND.strengthGlideS);
  }

  /** Exertion 0..1 (1 straight after a sprint): breathing rate and level follow it. */
  setExertion(e: number): void { this.exertion = clamp01(e); }

  /** The mains hum of a lit room or a fridge at `position`. Returns a stop function. */
  hum(position: Vec3, at = this.ctx.currentTime): (at?: number) => void {
    const ctx = this.ctx;
    const real = new Float32Array(HUM.harmonics.length + 1);
    const imag = new Float32Array(HUM.harmonics.length + 1);
    HUM.harmonics.forEach((h, i) => { imag[i + 1] = h; });
    const o = new OscillatorNode(ctx, { frequency: HUM.mainsHz });
    o.setPeriodicWave(ctx.createPeriodicWave(real, imag));
    const g = new GainNode(ctx, { gain: dbToGain(HUM.db) });
    const lfo = new OscillatorNode(ctx, { frequency: HUM.wobbleHz });
    const depth = new GainNode(ctx, { gain: dbToGain(HUM.db) * HUM.wobbleDepth });
    lfo.connect(depth).connect(g.gain);
    const pan = hrtfPanner(ctx, position, HUM.refDistanceM);
    o.connect(g).connect(pan).connect(this.buses.sfx);
    o.start(at); lfo.start(at);
    cleanup(o, [g, pan, lfo, depth]);
    return (when = ctx.currentTime) => {
      g.gain.setTargetAtTime(0, when, HUM.stopS);
      o.stop(when + HUM.stopS * FS.toneTailTaus);
      lfo.stop(when + HUM.stopS * FS.toneTailTaus);
    };
  }

  /** The car for the opening drive. */
  startCar(at = this.ctx.currentTime): void {
    if (this.car) return;
    this.car = buildCar(this.ctx, this.buses.sfx, at);
    this.nextWipe = at;
  }

  /** Engine rpm, road speed (m/s) and whether the wipers run. */
  setCar(s: { rpm?: number; speedMps?: number; wipers?: boolean }, at = this.ctx.currentTime): void {
    const c = this.car;
    if (!c) return;
    if (s.rpm !== undefined) {
      const f = s.rpm / 60 * C.firingsPerRev;
      glide(c.engineA.frequency, f, at, CS.glideS);
      glide(c.engineB.frequency, f / 2, at, CS.glideS);
      const load = clamp01((s.rpm - C.idleRpm) / (C.cruiseRpm - C.idleRpm));
      glide(c.engineLp.frequency, C.engineLowpassHz[0] + (C.engineLowpassHz[1] - C.engineLowpassHz[0]) * load, at, CS.glideS);
      glide(c.intake.frequency, f * CS.intakeOrder, at, CS.glideS);
    }
    if (s.speedMps !== undefined) {
      const v = Math.min(CS.speedRatioMax, Math.max(0, s.speedMps) / C.tyreRefMps);
      glide(c.tyres.gain, dbToGain(C.tyreDb) * v, at, CS.glideS);
      glide(c.tyreSrc.playbackRate, CS.tyreRate[0] + CS.tyreRate[1] * v, at, CS.glideS);
      glide(c.roar.gain, dbToGain(C.roadRoarDb) * v, at, CS.glideS);
    }
    if (s.wipers !== undefined) c.wipers = s.wipers;
  }

  stopCar(at = this.ctx.currentTime): void {
    const c = this.car;
    if (!c) return;
    c.out.gain.setTargetAtTime(0, at, CS.stopTc);
    for (const s of c.sources) s.stop(at + CS.stopS);
    this.car = null;
  }

  /** Schedules clock events (breaths, wiper sweeps) up to `until`. */
  schedule(until: number): void {
    const now = this.ctx.currentTime;
    if (this.nextBreath < now) this.nextBreath = now;
    while (this.nextBreath < until) {
      const e = this.exertion;
      const period = 60 / (B.restPerMin + (B.maxPerMin - B.restPerMin) * e);
      const inhale = period * B.inhaleShare;
      const t = this.nextBreath;
      this.breathOut = !this.breathOut;
      const dur = this.breathOut ? period - inhale : inhale;
      if (e >= B.audibleFrom) this.breath(t, dur, this.breathOut, e);
      this.nextBreath = t + dur;
    }
    const c = this.car;
    if (c) {
      if (this.nextWipe < now) this.nextWipe = now;
      while (this.nextWipe < until) {
        if (c.wipers) this.wipe(c, this.nextWipe);
        this.nextWipe += C.wiperPeriodS;
      }
    }
  }

  private breath(at: number, dur: number, out: boolean, e: number): void {
    const b = FS.breath;
    const lvl = dbToGain(B.maxDb) * e ** b.curve * (out ? 1 : b.inhaleLevel);
    this.noiseBurst(this.buses.body, at, dur + FS.releaseS, [{ type: 'bandpass', frequency: out ? B.exhaleHz : B.inhaleHz, Q: B.q }, { type: 'lowpass', frequency: b.lowpassHz, Q: FQ.butterworth }], (g) => {
      g.setValueAtTime(0, at);
      g.linearRampToValueAtTime(lvl, at + dur * (out ? b.exhalePeak : b.inhalePeak));
      g.linearRampToValueAtTime(0, at + dur);
    });
  }

  private wipe(c: CarNodes, at: number): void {
    const w = FS.wiper;
    const lvl = dbToGain(C.wiperDb);
    const sw = C.wiperSweepS;
    /* across and back: the rubber swishes, dips mid-sweep, and turns over at each end */
    this.noiseBurst(c.out, at, sw * 2 + FS.releaseS, [{ type: 'bandpass', frequency: w.bandHz, Q: w.q }], (g) => {
      g.setValueAtTime(0, at);
      g.linearRampToValueAtTime(lvl, at + sw * w.attack); g.linearRampToValueAtTime(lvl * w.dip, at + sw);
      g.linearRampToValueAtTime(lvl, at + sw * (1 + w.attack)); g.linearRampToValueAtTime(0, at + sw * 2);
    });
    for (const t of [at + sw, at + sw * 2]) this.tone(c.out, t, 'sine', w.turnHz, FS.toneAttackS, lvl * w.turnLevel, w.turnTc);
    this.tone(c.out, at, 'sawtooth', C.wiperMotorHz, sw * 2, lvl * w.motorLevel, w.motorTc, w.motorLowpassHz);
  }

  private loopBuffer(key: string, build: (fs: number) => Float32Array[]): AudioBufferSourceNode {
    const src = this.ctx.createBufferSource();
    src.buffer = cachedBuffer(this.ctx, key, build);
    src.loop = true;
    src.start(this.ctx.currentTime);
    return src;
  }
}

/* ---------- The car ---------- */

interface CarNodes {
  out: GainNode;
  engineA: OscillatorNode;
  engineB: OscillatorNode;
  engineLp: BiquadFilterNode;
  intake: BiquadFilterNode;
  tyres: GainNode;
  tyreSrc: AudioBufferSourceNode;
  roar: GainNode;
  sources: AudioScheduledSourceNode[];
  wipers: boolean;
}

function buildCar(ctx: BaseAudioContext, dest: AudioNode, at: number): CarNodes {
  const out = new GainNode(ctx, { gain: 1 });
  out.connect(dest);
  /* The engine: a saw at the firing frequency over a square at half of it, low-passed by load. */
  const f = C.idleRpm / 60 * C.firingsPerRev;
  const engineA = new OscillatorNode(ctx, { type: 'sawtooth', frequency: f });
  const engineB = new OscillatorNode(ctx, { type: 'square', frequency: f / 2 });
  const engineLp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: C.engineLowpassHz[0], Q: CS.engineQ });
  engineA.connect(engineLp); engineB.connect(new GainNode(ctx, { gain: CS.subLevel })).connect(engineLp);
  engineLp.connect(new GainNode(ctx, { gain: dbToGain(C.engineDb) })).connect(out);
  const intake = new BiquadFilterNode(ctx, { type: 'bandpass', frequency: f * CS.intakeOrder, Q: CS.intakeQ });
  const intakeSrc = loopNoise(ctx, 'pink', 'car:intake');
  intakeSrc.connect(intake).connect(new GainNode(ctx, { gain: dbToGain(C.intakeDb) * CS.intakeGain })).connect(out);
  /* Tyres on gravel: a crunch patter whose rate follows the road speed, and road roar. */
  const tyreSrc = ctx.createBufferSource();
  tyreSrc.buffer = cachedBuffer(ctx, 'car:gravel', (fs) => patterSamples(fs, CS.tyreBufferS, CS.tyreGrainsPerS, CS.tyreBandHz, CS.tyreTauMs, 'tyres'));
  tyreSrc.loop = true;
  const tyres = new GainNode(ctx, { gain: 0 });
  tyreSrc.connect(new BiquadFilterNode(ctx, { type: 'lowpass', frequency: CS.tyreLowpassHz, Q: FQ.gentle })).connect(tyres).connect(out);
  const roarSrc = loopNoise(ctx, 'brown', 'car:roar');
  const roar = new GainNode(ctx, { gain: 0 });
  roarSrc.connect(new BiquadFilterNode(ctx, { type: 'lowpass', frequency: CS.roarLowpassHz, Q: FQ.butterworth })).connect(roar).connect(out);
  for (const s of [engineA, engineB, tyreSrc]) s.start(at);
  return { out, engineA, engineB, engineLp, intake, tyres, tyreSrc, roar, sources: [engineA, engineB, tyreSrc, intakeSrc, roarSrc], wipers: false };
}

/* ---------- The heartbeat ---------- */

export class Heartbeat {
  readonly ctx: BaseAudioContext;
  readonly output: GainNode;
  /** Called for each beat as it is scheduled (time on the audio clock, strength 0..1): drives
   *  controller rumble (§9 feature 5). */
  onBeat: ((time: number, strength: number) => void) | null = null;
  private bpm: number = H.restBpm;
  private next: number;
  private strength = 0;

  constructor(ctx: BaseAudioContext, destination: AudioNode) {
    this.ctx = ctx;
    this.output = new GainNode(ctx, { gain: dbToGain(H.minDb) });
    this.output.connect(destination);
    this.next = ctx.currentTime;
  }

  get rate(): number { return this.bpm; }

  setRate(bpm: number): void { this.bpm = Math.max(HS.minBpm, Math.min(H.maxBpm, bpm)); }

  /** §8: louder as Resolve falls. */
  setResolve(resolve: number, at = this.ctx.currentTime): void {
    this.strength = lowResolve(resolve);
    glide(this.output.gain, dbToGain(heartbeatDb(resolve)), at, HS.levelGlideS);
  }

  schedule(until: number): void {
    const now = this.ctx.currentTime;
    if (this.next < now) this.next = now;
    for (const b of heartbeatTimes(this.next, until, () => this.bpm)) {
      this.thud(b.lub, H.lubHz, H.lubS, 1);
      this.thud(b.dub, H.dubHz, H.dubS, dbToGain(H.dubDb));
      this.onBeat?.(b.lub, this.strength);
      this.next = b.lub + 60 / this.bpm;
    }
  }

  private thud(at: number, hz: readonly [number, number], dur: number, level: number): void {
    const ctx = this.ctx;
    const o = new OscillatorNode(ctx, { frequency: hz[0] });
    o.frequency.setValueAtTime(hz[0], at);
    o.frequency.exponentialRampToValueAtTime(hz[1], at + dur);
    const g = new GainNode(ctx, { gain: 0 });
    g.gain.setValueAtTime(0, at);
    g.gain.linearRampToValueAtTime(level, at + HS.attackS);
    g.gain.setTargetAtTime(0, at + HS.decayFrom, dur * HS.decay);
    o.connect(g).connect(this.output);
    o.start(at); o.stop(at + dur * HS.length);
    /* the knock: low-passed noise, so small speakers still carry the beat */
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer(ctx, 'white');
    const lp = new BiquadFilterNode(ctx, { type: 'lowpass', frequency: H.knockLowpassHz, Q: HS.knockQ });
    const ng = new GainNode(ctx, { gain: 0 });
    ng.gain.setValueAtTime(level * HS.knockLevel, at);
    ng.gain.setTargetAtTime(0, at, dur * HS.knockDecay);
    src.connect(lp).connect(ng).connect(this.output);
    /* each knock reads the noise from its own place: the beat's time, folded into the buffer */
    src.start(at, at % (src.buffer.duration - dur * HS.knockLength), dur * HS.knockLength);
    cleanup(o, [g]);
    cleanup(src, [lp, ng]);
  }
}
