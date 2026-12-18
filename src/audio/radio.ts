/* The radio (§8 Radio: "band-limited to 300 Hz to 3.4 kHz, with procedural static and fading").
   One receiver chain serves the car radio on the opening drive and, later, the desktop radio in
   its Document Picture-in-Picture window: buildRadioChain() wires it into any destination node.
     stations -> tuning gains -> slow fading -> band-limit -> saturation -> speaker band -> out
     static, crackle and the heterodyne whistle join before the band-limit
   Tuning is an AM dial in kHz with two stations: 'ashmoor' (Vorne's loop on the old relay,
   carried by the Echo) and 'hollow' (Hollow County Radio's presenter). Between them: static.
   Station programmes are the ink lines (#via:radio) rendered by the Klatt voice engine. */
import { fnv1a32 } from '../core/rng';
import { RADIO as R } from '../core/tuning';
import { VoiceEngine } from './engine';
import { patterSamples } from './foley';
import { cachedBuffer, clamp01, dbToGain, glide, loopNoise } from './mix';
import { isSpeaker, speakerLine } from './voices';
import type { VoiceJob } from './worklets/voice-mix';

export const VERSION = 1;

export type StationId = keyof typeof R.stations;
export const STATION_IDS = Object.keys(R.stations) as StationId[];
export type StationTable = Record<StationId, number>;

/* ---------- Tuning math (pure) ---------- */

/** How well a station comes in at a dial position: 1 on frequency, 1/e at stationWidthKHz off. */
export const stationTune = (dialKHz: number, stationKHz: number): number => Math.exp(-(((dialKHz - stationKHz) / R.stationWidthKHz) ** 2));

export interface RadioMixState {
  /** Gain of each station's programme into the chain. */
  voice: Record<StationId, number>;
  /** Static gain (white noise before the band-limit). */
  static: number;
  /** Heterodyne whistle frequency and gain (strongest when half-tuned). */
  whistleHz: number;
  whistleGain: number;
  /** Depth of the slow fading (0..1), deeper on a weak signal. */
  fadeDepth: number;
  /** Crackle gain (the Echo near). */
  crackle: number;
}

/** The receiver's mix for a dial position, per-station signal strengths (0..1) and crackle.
 *  Station clarity and static share the power: on a clean station the static falls to its
 *  floor; between stations it is at its maximum. */
export function radioMix(dialKHz: number, signal: Partial<Record<StationId, number>>, crackle = 0, stations: StationTable = R.stations): RadioMixState {
  const voice = {} as Record<StationId, number>;
  let clarity = 0;
  let nearest: { tune: number; off: number; sig: number } = { tune: 0, off: Infinity, sig: 0 };
  for (const id of STATION_IDS) {
    const tune = stationTune(dialKHz, stations[id]);
    const sig = clamp01(signal[id] ?? 1);
    const v = tune * sig;
    voice[id] = v;
    if (v > clarity) clarity = v;
    if (tune > nearest.tune) nearest = { tune, off: dialKHz - stations[id], sig };
  }
  const c = clamp01(crackle);
  const stat = R.staticFloor + (R.staticMax - R.staticFloor) * Math.sqrt(Math.max(0, 1 - clarity * clarity)) + c * R.crackleStaticBoost;
  const whistleHz = Math.min(R.whistleMaxHz, Math.abs(nearest.off) * R.whistleHzPerKHz);
  const whistleGain = dbToGain(R.whistleDb) * 4 * nearest.tune * (1 - nearest.tune) * nearest.sig;
  /* Fading belongs to the station nearest the dial: deeper on a weak signal and with the Echo near. */
  const fadeDepth = clamp01(R.fadeFloor + (1 - R.fadeFloor) * (1 - nearest.sig) + c * (1 - R.fadeFloor));
  return { voice, static: stat, whistleHz, whistleGain, fadeDepth, crackle: c * dbToGain(R.crackleDb) };
}

/** Saturation transfer curve: tanh with the drive, scaled to unity gain for small signals (quiet
 *  passages pass unchanged; peaks are rounded off). */
export function saturationCurve(drive: number = R.drive, points = 2048): Float32Array {
  const c = new Float32Array(points);
  for (let i = 0; i < points; i++) {
    const x = (i / (points - 1)) * 2 - 1;
    c[i] = Math.tanh(drive * x) / drive;
  }
  return c;
}

/* ---------- The chain ---------- */

export class RadioChain {
  readonly ctx: BaseAudioContext;
  /** Per-station programme inputs (gain follows the tuning). */
  readonly stationInput: Record<StationId, GainNode>;
  /** A voice straight into the receiver, untuned (the Echo speaking through any radio). */
  readonly direct: GainNode;
  readonly output: GainNode;
  private readonly staticGain: GainNode;
  private readonly whistle: OscillatorNode;
  private readonly whistleGain: GainNode;
  private readonly crackleGain: GainNode;
  private readonly fadeDepthVoice: GainNode;
  private readonly fadeDepthStatic: GainNode;
  private readonly power: GainNode;

  constructor(ctx: BaseAudioContext, destination: AudioNode) {
    this.ctx = ctx;
    const at = ctx.currentTime;
    const q = Math.SQRT1_2;
    /* Band-limit, saturation, then the speaker's own band so the harmonics stay inside it. */
    const pre = new BiquadFilterNode(ctx, { type: 'highpass', frequency: R.bandLowHz, Q: q });
    const chain: AudioNode[] = [
      pre,
      new BiquadFilterNode(ctx, { type: 'highpass', frequency: R.bandLowHz, Q: q }),
      new BiquadFilterNode(ctx, { type: 'highpass', frequency: R.bandLowHz, Q: q }),
      new BiquadFilterNode(ctx, { type: 'lowpass', frequency: R.bandHighHz, Q: q }),
      new BiquadFilterNode(ctx, { type: 'lowpass', frequency: R.bandHighHz, Q: q }),
      /* No oversampling: the band-limited input's odd harmonics stay far below Nyquist. */
      new WaveShaperNode(ctx, { curve: saturationCurve(), oversample: 'none' }),
      new BiquadFilterNode(ctx, { type: 'highpass', frequency: R.bandLowHz, Q: q }),
      /* Saturation adds low intermodulation: a second high-pass keeps §8's 300 Hz edge. */
      new BiquadFilterNode(ctx, { type: 'highpass', frequency: R.bandLowHz, Q: q }),
      new BiquadFilterNode(ctx, { type: 'lowpass', frequency: R.bandHighHz, Q: q }),
      new BiquadFilterNode(ctx, { type: 'lowpass', frequency: R.bandHighHz, Q: q }),
    ];
    for (let i = 0; i + 1 < chain.length; i++) (chain[i] as AudioNode).connect(chain[i + 1] as AudioNode);
    this.power = new GainNode(ctx, { gain: 1 });
    this.output = new GainNode(ctx, { gain: dbToGain(R.voiceDb) });
    (chain[chain.length - 1] as AudioNode).connect(this.power).connect(this.output).connect(destination);

    /* Programmes, through the slow fading */
    const voiceSum = new GainNode(ctx, { gain: 1 });
    const voiceFade = new GainNode(ctx, { gain: 1 });
    voiceSum.connect(voiceFade).connect(pre);
    const stationInput = {} as Record<StationId, GainNode>;
    for (const id of STATION_IDS) {
      const g = new GainNode(ctx, { gain: 0 });
      g.connect(voiceSum);
      stationInput[id] = g;
    }
    this.stationInput = stationInput;
    this.direct = new GainNode(ctx, { gain: 1 });
    this.direct.connect(pre);

    /* Static, its fading the mirror of the programme's */
    this.staticGain = new GainNode(ctx, { gain: R.staticMax });
    const staticFade = new GainNode(ctx, { gain: 1 });
    loopNoise(ctx, 'white', 'radio:static').connect(this.staticGain).connect(staticFade).connect(pre);
    const lfo = new GainNode(ctx, { gain: 1 });
    R.fadeHz.forEach((hz, i) => {
      const o = new OscillatorNode(ctx, { frequency: hz, detune: 0 });
      o.connect(new GainNode(ctx, { gain: R.fadeDepth[i] ?? 0 })).connect(lfo);
      o.start(at);
    });
    /* The sines swing both ways; a fade only dips, so the programme's gain is 1 - depth*(s+sum)/2. */
    const fadeBias = new ConstantSourceNode(ctx, { offset: R.fadeDepth.reduce((a, b) => a + b, 0) });
    fadeBias.connect(lfo);
    fadeBias.start(at);
    this.fadeDepthVoice = new GainNode(ctx, { gain: -0.5 });
    this.fadeDepthStatic = new GainNode(ctx, { gain: 0.5 });
    lfo.connect(this.fadeDepthVoice).connect(voiceFade.gain);
    lfo.connect(this.fadeDepthStatic).connect(staticFade.gain);

    /* Crackle and the whistle */
    const crackle = ctx.createBufferSource();
    crackle.buffer = cachedBuffer(ctx, 'radio:crackle', (fs) => patterSamples(fs, 5.3, R.crackleClicksPerS, [R.bandLowHz * 2, R.bandHighHz], [0.05, 0.4], 'crackle'));
    crackle.loop = true;
    crackle.start(at);
    this.crackleGain = new GainNode(ctx, { gain: 0 });
    crackle.connect(this.crackleGain).connect(pre);
    this.whistle = new OscillatorNode(ctx, { frequency: 0 });
    this.whistleGain = new GainNode(ctx, { gain: 0 });
    this.whistle.connect(this.whistleGain).connect(pre);
    this.whistle.start(at);
  }

  /** Applies a tuning state at `at`, gliding with the tuning time constant. */
  apply(m: RadioMixState, at = this.ctx.currentTime, tc: number = R.tuneTimeConstantS): void {
    for (const id of STATION_IDS) glide(this.stationInput[id].gain, m.voice[id], at, tc);
    glide(this.staticGain.gain, m.static, at, tc);
    glide(this.whistle.frequency, m.whistleHz, at, tc);
    glide(this.whistleGain.gain, m.whistleGain, at, tc);
    glide(this.crackleGain.gain, m.crackle, at, tc);
    glide(this.fadeDepthVoice.gain, -0.5 * m.fadeDepth, at, tc * 10);
    glide(this.fadeDepthStatic.gain, 0.5 * m.fadeDepth, at, tc * 10);
  }

  /** Schedules a sequence of tuning states as value curves from `at` over `durationS`. */
  applyCurve(states: RadioMixState[], at: number, durationS: number): void {
    const curve = (f: (m: RadioMixState) => number): Float32Array => Float32Array.from(states, f);
    const set = (p: AudioParam, c: Float32Array): void => { p.cancelScheduledValues(at); p.setValueCurveAtTime(c, at, durationS); };
    for (const id of STATION_IDS) set(this.stationInput[id].gain, curve((m) => m.voice[id]));
    set(this.staticGain.gain, curve((m) => m.static));
    set(this.whistle.frequency, curve((m) => m.whistleHz));
    set(this.whistleGain.gain, curve((m) => m.whistleGain));
    set(this.crackleGain.gain, curve((m) => m.crackle));
  }

  /** Switches the set on or off (a soft click of the supply). */
  setPower(on: boolean, at = this.ctx.currentTime): void {
    glide(this.power.gain, on ? 1 : 0, at, R.tuneTimeConstantS);
  }
}

/** Builds the receiver chain into any destination (car radio bus, desktop radio window). */
export const buildRadioChain = (ctx: BaseAudioContext, destination: AudioNode): RadioChain => new RadioChain(ctx, destination);

/* ---------- Programmes ---------- */

export interface ProgrammeLine { id: string; who: string; text: string; startS: number; endS: number }
export interface Programme { job: VoiceJob; lines: ProgrammeLine[]; durationS: number }

/** Renders a station's lines (ink lines with #via:radio) into one voice job: line after line
 *  with a gap, then a longer gap before the loop repeats. Timings serve the subtitles. */
export function buildProgramme(lines: readonly { id: string; who: string; text: string }[], gapS: number = R.programmeGapS, loopGapS: number = R.programmeLoopGapS): Programme {
  const layers: VoiceJob['layers'] = [];
  const out: ProgrammeLine[] = [];
  let t = 0;
  lines.forEach((l, i) => {
    if (!isSpeaker(l.who)) throw new Error(`radio line ${l.id}: no voice for "${l.who}"`);
    const r = speakerLine(l.who, l.text);
    for (const layer of r.job.layers) layers.push({ ...layer, delayS: layer.delayS + t });
    out.push({ id: l.id, who: l.who, text: l.text, startS: t, endS: t + r.speech.durationS });
    t += r.speech.durationS + (i === lines.length - 1 ? loopGapS : gapS);
  });
  const job: VoiceJob = { layers, effect: 'none', seed: fnv1a32(`programme:${lines.map((l) => l.id).join(',')}`), tailS: 0 };
  /* The job runs to the end of the loop gap, so a looped replay starts on time. */
  const lastEnd = out.length ? (out[out.length - 1] as ProgrammeLine).endS : 0;
  job.tailS = t - lastEnd;
  return { job, lines: out, durationS: t };
}

/** A copy of a job whose parameter frames can be transferred to the worklet without losing the
 *  original (programmes loop). */
export function cloneJob(job: VoiceJob): VoiceJob {
  return { ...job, layers: job.layers.map((l) => ({ ...l, score: { ...l.score, frames: l.score.frames.slice() } })) };
}

/** The line on air at `t` seconds into a programme loop, or null in a gap. */
export function lineAt(p: Programme, t: number): ProgrammeLine | null {
  const u = ((t % p.durationS) + p.durationS) % p.durationS;
  return p.lines.find((l) => u >= l.startS && u < l.endS) ?? null;
}

/* ---------- The radio ---------- */

export interface RadioOptions {
  dialKHz?: number;
  signals?: Partial<Record<StationId, number>>;
  /** Each station's programme; a station without one carries only its carrier (silence). */
  programmes?: Partial<Record<StationId, Programme>>;
  /** Replay programmes when they end (live). Offline renders play each once. */
  loop?: boolean;
  /** Station frequencies (§8: "Its carrier frequency shifts after each ending"). */
  stations?: StationTable;
  /** Called when a direct voice (speak) starts and stops: wire to Mix.speaking. */
  onSpeech?: (speaking: boolean) => void;
}

export class Radio {
  readonly ctx: BaseAudioContext;
  readonly chain: RadioChain;
  readonly stations: StationTable;
  private readonly engines: Partial<Record<StationId, VoiceEngine>>;
  private readonly programmes: Partial<Record<StationId, Programme>>;
  private readonly startedAt: Partial<Record<StationId, number>> = {};
  private readonly directVoice: VoiceEngine;
  private readonly loop: boolean;
  private readonly onSpeech: ((speaking: boolean) => void) | undefined;
  private dialKHz: number;
  private signals: Partial<Record<StationId, number>>;
  private crackleAmount = 0;

  private constructor(ctx: BaseAudioContext, chain: RadioChain, engines: Partial<Record<StationId, VoiceEngine>>, direct: VoiceEngine, opts: RadioOptions) {
    this.ctx = ctx;
    this.chain = chain;
    this.engines = engines;
    this.directVoice = direct;
    this.programmes = { ...opts.programmes };
    this.loop = opts.loop ?? true;
    this.onSpeech = opts.onSpeech;
    this.stations = { ...(opts.stations ?? R.stations) };
    this.dialKHz = opts.dialKHz ?? R.dialMinKHz;
    this.signals = { ...opts.signals };
    for (const id of STATION_IDS) if (this.programmes[id]) this.startedAt[id] = ctx.currentTime;
    this.chain.apply(this.mix(), ctx.currentTime, 0.001);
  }

  /** Builds the chain into `destination` and puts each programme on air from the first sample. */
  static async create(ctx: BaseAudioContext, destination: AudioNode, opts: RadioOptions = {}): Promise<Radio> {
    const chain = buildRadioChain(ctx, destination);
    const engines: Partial<Record<StationId, VoiceEngine>> = {};
    for (const id of STATION_IDS) {
      const p = opts.programmes?.[id];
      if (p) engines[id] = await VoiceEngine.create(ctx, chain.stationInput[id], cloneJob(p.job));
    }
    const direct = await VoiceEngine.create(ctx, chain.direct);
    return new Radio(ctx, chain, engines, direct, opts);
  }

  get dial(): number { return this.dialKHz; }

  /** The current tuning state. */
  mix(): RadioMixState { return radioMix(this.dialKHz, this.signals, this.crackleAmount, this.stations); }

  setDial(kHz: number, at = this.ctx.currentTime): void {
    this.dialKHz = Math.max(R.dialMinKHz, Math.min(R.dialMaxKHz, kHz));
    this.chain.apply(this.mix(), at);
  }

  /** Turns the dial from one frequency to another over a time (an eased sweep). */
  sweep(fromKHz: number, toKHz: number, durationS: number, at = this.ctx.currentTime): void {
    const steps = Math.max(2, Math.ceil(durationS * 100));
    const states: RadioMixState[] = [];
    for (let i = 0; i < steps; i++) {
      const u = i / (steps - 1);
      const e = u * u * (3 - 2 * u);
      states.push(radioMix(fromKHz + (toKHz - fromKHz) * e, this.signals, this.crackleAmount, this.stations));
    }
    this.chain.applyCurve(states, at, durationS);
    this.dialKHz = toKHz;
  }

  /** Signal strength 0..1 of one station, or of all. */
  setSignal(strength: number, station?: StationId, at = this.ctx.currentTime): void {
    for (const id of station ? [station] : STATION_IDS) this.signals[id] = clamp01(strength);
    this.chain.apply(this.mix(), at);
  }

  /** Crackle 0..1: the Echo is near (§8, §9: the radio crackles when an Echo is near). */
  crackle(amount: number, at = this.ctx.currentTime): void {
    this.crackleAmount = clamp01(amount);
    this.chain.apply(this.mix(), at);
  }

  setPower(on: boolean, at = this.ctx.currentTime): void { this.chain.setPower(on, at); }

  /** Speaks a voice job straight through the receiver (untuned), ducking music via onSpeech. */
  async speak(job: VoiceJob): Promise<void> {
    this.onSpeech?.(true);
    try {
      await this.directVoice.play(job);
    } finally {
      this.onSpeech?.(false);
    }
  }

  /** The line on air on a station now (subtitles), or null. */
  nowPlaying(station: StationId, at = this.ctx.currentTime): ProgrammeLine | null {
    const p = this.programmes[station];
    const s = this.startedAt[station];
    if (!p || s === undefined) return null;
    if (!this.loop && at - s >= p.durationS) return null;
    return lineAt(p, at - s);
  }

  /** Live: replays each programme as its loop ends (the job's own tail is the loop gap, so a
   *  replay sent when the clock passes the end starts on time within one message hop). */
  schedule(_until: number): void {
    if (!this.loop) return;
    const now = this.ctx.currentTime;
    for (const id of STATION_IDS) {
      const p = this.programmes[id];
      const e = this.engines[id];
      const s = this.startedAt[id];
      if (!p || !e || s === undefined) continue;
      if (now >= s + p.durationS) {
        void e.play(cloneJob(p.job));
        this.startedAt[id] = s + p.durationS;
      }
    }
  }
}
