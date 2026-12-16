/* A voice job: one or more synthesized layers (the Echo's 19 copies, or one speaker), each with
   a start delay, pan and gain, then an optional effect (Vorne's tape). Pure and streaming, so
   the AudioWorklet and Node render identical samples. */
import { Pcg32 } from '../../core/rng';
import * as T from '../../core/tuning';
import { KlattSynth } from './klatt-synth';
import type { Score } from '../voice-params';

export interface VoiceLayer {
  score: Score;
  delayS: number;
  /** -1 left .. 1 right */
  pan: number;
  gain: number;
}

export type VoiceEffect = 'none' | 'tape';

export interface VoiceJob {
  layers: VoiceLayer[];
  effect: VoiceEffect;
  seed: number;
  /** Extra time after the last layer ends (tape hiss runs on). */
  tailS: number;
}

/** RBJ biquad. */
class Biquad {
  private b0 = 1; private b1 = 0; private b2 = 0; private a1 = 0; private a2 = 0;
  private x1 = 0; private x2 = 0; private y1 = 0; private y2 = 0;
  constructor(type: 'lowpass' | 'highpass', f: number, q: number, fs: number) {
    const w0 = 2 * Math.PI * f / fs;
    const cos = Math.cos(w0);
    const alpha = Math.sin(w0) / (2 * q);
    const a0 = 1 + alpha;
    if (type === 'lowpass') {
      this.b0 = (1 - cos) / 2 / a0; this.b1 = (1 - cos) / a0; this.b2 = this.b0;
    } else {
      this.b0 = (1 + cos) / 2 / a0; this.b1 = -(1 + cos) / a0; this.b2 = this.b0;
    }
    this.a1 = -2 * cos / a0;
    this.a2 = (1 - alpha) / a0;
  }
  step(x: number): number {
    const y = this.b0 * x + this.b1 * this.x1 + this.b2 * this.x2 - this.a1 * this.y1 - this.a2 * this.y2;
    this.x2 = this.x1; this.x1 = x; this.y2 = this.y1; this.y1 = y;
    return y;
  }
}

/** Vorne's tape (§8): wow and flutter, the 300 Hz to 3.4 kHz band, soft saturation and hiss. */
class TapeFx {
  private readonly fs: number;
  private readonly buf: Float32Array;
  private w = 0;
  private n = 0;
  private readonly filters: Biquad[];
  private readonly hissHp: Biquad;
  private readonly rng: Pcg32;
  private readonly hiss: number;
  constructor(fs: number, seed: number) {
    this.fs = fs;
    this.buf = new Float32Array(Math.ceil(fs * 0.05));
    const q = Math.SQRT1_2;
    this.filters = [
      new Biquad('highpass', T.RADIO_BAND_LOW_HZ, q, fs), new Biquad('highpass', T.RADIO_BAND_LOW_HZ, q, fs),
      new Biquad('lowpass', T.RADIO_BAND_HIGH_HZ, q, fs), new Biquad('lowpass', T.RADIO_BAND_HIGH_HZ, q, fs),
    ];
    this.hissHp = new Biquad('highpass', 1500, q, fs);
    this.rng = new Pcg32(0, seed >>> 0, 0, 0x7a9e);
    this.hiss = 10 ** (T.TAPE_HISS_DB / 20);
  }
  step(x: number): number {
    const fs = this.fs;
    this.buf[this.w] = x;
    const t = this.n / fs;
    const wowAmp = T.TAPE_WOW_DEPTH / (2 * Math.PI * T.TAPE_WOW_HZ);
    const flutAmp = T.TAPE_FLUTTER_DEPTH / (2 * Math.PI * T.TAPE_FLUTTER_HZ);
    const delayS = 0.012 + wowAmp * Math.sin(2 * Math.PI * T.TAPE_WOW_HZ * t) + flutAmp * Math.sin(2 * Math.PI * T.TAPE_FLUTTER_HZ * t);
    const d = delayS * fs;
    let r = this.w - d;
    const len = this.buf.length;
    while (r < 0) r += len;
    const i0 = Math.floor(r);
    const frac = r - i0;
    const a = this.buf[i0 % len] ?? 0;
    const b = this.buf[(i0 + 1) % len] ?? 0;
    let y = a + (b - a) * frac;
    this.w = (this.w + 1) % len;
    this.n++;
    for (const f of this.filters) y = f.step(y);
    y = Math.tanh(T.TAPE_DRIVE * y) / Math.tanh(T.TAPE_DRIVE);
    const noise = this.rng.next() * 2 - 1;
    y += this.hissHp.step(noise) * this.hiss;
    return y;
  }
}

/** Streams a VoiceJob into stereo buffers. */
export class VoiceMixer {
  readonly fs: number;
  private readonly synths: { synth: KlattSynth; start: number; gl: number; gr: number }[];
  private readonly tape: TapeFx | null;
  private n = 0;
  readonly length: number;
  private scratch = new Float32Array(128);
  private monoScratch = new Float32Array(128);

  constructor(job: VoiceJob, sampleRate: number) {
    this.fs = sampleRate;
    this.synths = job.layers.map((l) => {
      const synth = new KlattSynth(l.score, sampleRate);
      const p = Math.max(-1, Math.min(1, l.pan));
      /* Equal-power pan */
      const ang = (p + 1) * Math.PI / 4;
      return { synth, start: Math.round(l.delayS * sampleRate), gl: Math.cos(ang) * l.gain, gr: Math.sin(ang) * l.gain };
    });
    this.tape = job.effect === 'tape' ? new TapeFx(sampleRate, job.seed) : null;
    const end = this.synths.reduce((m, s) => Math.max(m, s.start + s.synth.length), 0);
    this.length = end + Math.round(job.tailS * sampleRate);
  }

  get done(): boolean {
    return this.n >= this.length;
  }

  /** Adds (not overwrites) the next `count` samples into L and R. */
  render(outL: Float32Array, outR: Float32Array, offset: number, count: number): number {
    const todo = Math.min(count, this.length - this.n);
    if (todo <= 0) return 0;
    const mono = this.tape !== null;
    if (this.scratch.length < todo) { this.scratch = new Float32Array(todo); this.monoScratch = new Float32Array(todo); }
    const scratch = this.scratch;
    const monoBuf = mono ? this.monoScratch : null;
    monoBuf?.fill(0, 0, todo);
    for (const s of this.synths) {
      const from = Math.max(0, s.start - this.n);
      if (from >= todo || s.synth.done) continue;
      scratch.fill(0, 0, todo);
      const wrote = s.synth.render(scratch, from, todo - from);
      for (let i = from; i < from + wrote; i++) {
        const x = scratch[i] ?? 0;
        if (monoBuf) monoBuf[i] = (monoBuf[i] ?? 0) + x * (s.gl + s.gr) * Math.SQRT1_2;
        else {
          outL[offset + i] = (outL[offset + i] ?? 0) + x * s.gl;
          outR[offset + i] = (outR[offset + i] ?? 0) + x * s.gr;
        }
      }
    }
    if (monoBuf && this.tape) {
      for (let i = 0; i < todo; i++) {
        const y = this.tape.step(monoBuf[i] ?? 0);
        outL[offset + i] = (outL[offset + i] ?? 0) + y;
        outR[offset + i] = (outR[offset + i] ?? 0) + y;
      }
    }
    this.n += todo;
    return todo;
  }
}

/** Renders a whole job to stereo buffers (Node tests, tools). */
export function renderJob(job: VoiceJob, sampleRate: number): [Float32Array, Float32Array] {
  const mixer = new VoiceMixer(job, sampleRate);
  const l = new Float32Array(mixer.length);
  const r = new Float32Array(mixer.length);
  const block = 128;
  for (let o = 0; o < mixer.length; o += block) mixer.render(l, r, o, Math.min(block, mixer.length - o));
  return [l, r];
}
