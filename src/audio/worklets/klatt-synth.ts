/* Klatt cascade-parallel formant synthesizer (§8). The filter structure follows Klatt (1980)
   and chdh/klatt-syn: a glottal source and aspiration through a cascade of nasal pole, nasal
   zero and five oral formants; frication through a parallel bank of formants 2 to 6 with
   alternating signs plus a bypass; the sum through a first difference, the lip radiation.
   The glottal flow is a Rosenberg pulse with a per-period open quotient. Jitter, shimmer,
   breath noise and vocal fry are applied per glottal period (§8 step 4).
   Pure and deterministic: no DOM, no Web Audio. The AudioWorklet and the Node tests both run
   this code, so a worklet render can be checked against a direct render. */
import { Pcg32 } from '../../core/rng';
import { VOICE_BLOCK_SAMPLES, VOICE_GLOTTAL_RISE, VOICE_PRESENCE, VOICE_PRESENCE_HZ } from '../../core/tuning';
import { P, PARAM_COUNT, type Score } from '../voice-params';

/** Klatt resonator, unity gain at DC (cascade). */
class Resonator {
  a = 1; b = 0; c = 0; y1 = 0; y2 = 0;
  set(f: number, bw: number, fs: number): void {
    if (f <= 0 || f >= fs * 0.5) { this.a = 1; this.b = 0; this.c = 0; return; }
    const r = Math.exp(-Math.PI * bw / fs);
    this.c = -(r * r);
    this.b = 2 * r * Math.cos(2 * Math.PI * f / fs);
    this.a = 1 - this.b - this.c;
  }
  step(x: number): number {
    const y = this.a * x + this.b * this.y1 + this.c * this.y2;
    this.y2 = this.y1;
    this.y1 = y;
    return y;
  }
}

/** Klatt antiresonator (the nasal zero): the inverse of a resonator. */
class AntiResonator {
  a = 1; b = 0; c = 0; x1 = 0; x2 = 0;
  set(f: number, bw: number, fs: number): void {
    if (f <= 0 || f >= fs * 0.5) { this.a = 1; this.b = 0; this.c = 0; return; }
    const r = Math.exp(-Math.PI * bw / fs);
    const c = -(r * r);
    const b = 2 * r * Math.cos(2 * Math.PI * f / fs);
    const a = 1 - b - c;
    this.a = 1 / a;
    this.b = -b / a;
    this.c = -c / a;
  }
  step(x: number): number {
    const y = this.a * x + this.b * this.x1 + this.c * this.x2;
    this.x2 = this.x1;
    this.x1 = x;
    return y;
  }
}

/** Band-pass with 0 dB peak gain (parallel branch), so A2..A6 set peak levels directly. */
class PeakBandPass {
  b0 = 0; a1 = 0; a2 = 0; x1 = 0; x2 = 0; y1 = 0; y2 = 0;
  set(f: number, bw: number, fs: number): void {
    const fc = Math.min(f, fs * 0.45);
    const w0 = 2 * Math.PI * fc / fs;
    const q = Math.max(0.3, fc / Math.max(1, bw));
    const alpha = Math.sin(w0) / (2 * q);
    const a0 = 1 + alpha;
    this.b0 = alpha / a0;
    this.a1 = -2 * Math.cos(w0) / a0;
    this.a2 = (1 - alpha) / a0;
  }
  step(x: number): number {
    const y = this.b0 * (x - this.x2) - this.a1 * this.y1 - this.a2 * this.y2;
    this.x2 = this.x1;
    this.x1 = x;
    this.y2 = this.y1;
    this.y1 = y;
    return y;
  }
}

/** Higher cascade poles as multiples of F5, with their bandwidths (Hz). */
const HIGHER_POLE_RATIOS = [1.17, 1.4, 1.62] as const;
const HIGHER_POLE_BW = [500, 650, 800] as const;

/** Output calibration: a sustained 60 dB vowel at 175 Hz comes out near -20 dBFS RMS. */
export const KLATT_OUTPUT_GAIN = 3.0;
/** Frication and aspiration noise level relative to voicing. */
export const KLATT_NOISE_GAIN = 0.9;

export class KlattSynth {
  readonly fs: number;
  private readonly score: Score;
  private readonly rng: Pcg32;
  private readonly samplesPerFrame: number;
  private n = 0; // samples rendered
  private readonly cur = new Float32Array(PARAM_COUNT);
  private readonly cascade = [new Resonator(), new Resonator(), new Resonator(), new Resonator(), new Resonator()];
  /* Higher poles above F5 (Fant's higher-pole correction). Klatt ran at 10 kHz, where five
     formants fill the band; at 48 kHz, without these the spectrum collapses above F5. */
  private readonly higher = [new Resonator(), new Resonator(), new Resonator()];
  private readonly nasalPole = new Resonator();
  private readonly nasalZero = new AntiResonator();
  private readonly parallel = [new PeakBandPass(), new PeakBandPass(), new PeakBandPass(), new PeakBandPass(), new PeakBandPass()];
  /* Glottal state */
  private periodPos = 0;
  private periodLen = 0;
  private pulseAmp = 1;
  private pulseOq = 0.5;
  private alternate = false;
  private tilt = 0;
  private noiseLp = 0;
  private prevOut = 0;
  private lipEnv = 0;
  private lastLipFrame = -1;
  private presenceLp = 0;
  private readonly presenceK: number;
  /** The parallel branch runs only while there is frication or it is still ringing. */
  private parallelOn = false;

  constructor(score: Score, sampleRate: number) {
    this.score = score;
    this.fs = sampleRate;
    this.rng = new Pcg32(0, score.seed >>> 0, 0, 0x5eed);
    this.samplesPerFrame = sampleRate * score.frameMs / 1000;
    this.presenceK = Math.exp(-2 * Math.PI * VOICE_PRESENCE_HZ / sampleRate);
  }

  /** Total length of the score in samples. */
  get length(): number {
    return Math.ceil((this.score.frameCount - 1) * this.samplesPerFrame);
  }

  get done(): boolean {
    return this.n >= this.length;
  }

  private loadParams(): void {
    const pos = this.n / this.samplesPerFrame;
    const k = Math.min(this.score.frameCount - 1, Math.floor(pos));
    const k1 = Math.min(this.score.frameCount - 1, k + 1);
    const x = pos - k;
    const f = this.score.frames;
    const o0 = k * PARAM_COUNT;
    const o1 = k1 * PARAM_COUNT;
    for (let i = 0; i < PARAM_COUNT; i++) {
      const a = f[o0 + i] ?? 0;
      const b = f[o1 + i] ?? 0;
      this.cur[i] = a + (b - a) * x;
    }
    /* Lip noise fires once, on the frame that carries it. */
    const lip = f[o0 + P.LIP] ?? 0;
    if (lip > 0 && k !== this.lastLipFrame) { this.lipEnv = lip; this.lastLipFrame = k; }
    const c = this.cur;
    const fs = this.fs;
    for (let i = 0; i < 5; i++) this.cascade[i]?.set(c[P.F1 + i] ?? 0, c[P.B1 + i] ?? 100, fs);
    const f5 = c[P.F5] ?? 4700;
    for (let i = 0; i < 3; i++) this.higher[i]?.set(f5 * (HIGHER_POLE_RATIOS[i] ?? 1.2), HIGHER_POLE_BW[i] ?? 500, fs);
    this.nasalPole.set(c[P.FNP] ?? 270, c[P.BNP] ?? 100, fs);
    this.nasalZero.set(c[P.FNZ] ?? 270, c[P.BNZ] ?? 100, fs);
    for (let i = 0; i < 5; i++) this.parallel[i]?.set(c[P.F2 + i] ?? 1000, c[P.B2 + i] ?? 100, fs);
    const fricNow = (f[o0 + P.AF] ?? 0) > 0 || (f[o1 + P.AF] ?? 0) > 0;
    let ringing = 0;
    for (const r of this.parallel) ringing += Math.abs(r.y1) + Math.abs(r.y2);
    this.parallelOn = fricNow || ringing > 1e-9;
  }

  private gaussian(): number {
    return (this.rng.next() + this.rng.next() + this.rng.next() - 1.5) * 1.15;
  }

  private startPeriod(): void {
    const c = this.cur;
    const f0 = Math.max(30, c[P.F0] ?? 100);
    const creak = c[P.CREAK] ?? 0;
    const jitter = (c[P.JITTER] ?? 0) + creak * 0.12;
    let len = this.fs / f0;
    len *= 1 + jitter * this.gaussian();
    this.periodLen = Math.max(8, len);
    this.periodPos = 0;
    const shimmerDb = (c[P.SHIMMER] ?? 0) + creak * 3;
    this.pulseAmp = 10 ** ((shimmerDb * this.gaussian()) / 20);
    /* Fry: alternate pulses lose amplitude (diplophonia) and the glottis opens briefly. */
    this.alternate = !this.alternate;
    if (creak > 0 && this.alternate) this.pulseAmp *= 1 - 0.6 * creak;
    const oq = c[P.OQ] ?? 0.5;
    this.pulseOq = oq + (0.3 - oq) * creak;
  }

  /** Renders the next `count` samples into out[offset..]. Returns samples written. */
  render(out: Float32Array, offset = 0, count = out.length - offset): number {
    const total = this.length;
    const block = VOICE_BLOCK_SAMPLES;
    const c = this.cur;
    let written = 0;
    for (let i = 0; i < count; i++) {
      if (this.n >= total) break;
      if (this.n % block === 0) this.loadParams();
      if (this.periodPos >= this.periodLen) this.startPeriod();

      /* Rosenberg glottal flow: a slow opening, then a quick closure that excites the tract. */
      const x = this.periodPos / this.periodLen;
      const oq = this.pulseOq;
      const rise = oq * VOICE_GLOTTAL_RISE;
      let flow = 0;
      if (x < rise) flow = 0.5 * (1 - Math.cos(Math.PI * x / rise));
      else if (x < oq) flow = Math.cos(0.5 * Math.PI * (x - rise) / (oq - rise));
      const open = x < oq;
      this.periodPos++;

      const av = c[P.AV] ?? 0;
      const voice = flow * av * this.pulseAmp;
      this.tilt = voice + (c[P.TILT] ?? 0) * (this.tilt - voice);

      /* Noise, low-passed so that after the radiation difference it is roughly flat. Uniform
         with unit variance: after the low-pass it is indistinguishable from Gaussian noise. */
      const white = (this.rng.next() * 2 - 1) * 1.7320508;
      this.noiseLp = white + 0.75 * this.noiseLp;
      const noise = this.noiseLp * 0.25 * KLATT_NOISE_GAIN;
      const breath = noise * av * (c[P.BREATH] ?? 0) * (open ? 1 : 0.3);
      const asp = noise * (c[P.AH] ?? 0);

      /* Cascade branch */
      let y = this.tilt + asp + breath;
      y = this.nasalPole.step(y);
      y = this.nasalZero.step(y);
      for (let r = 2; r >= 0; r--) y = this.higher[r]!.step(y);
      for (let r = 4; r >= 0; r--) y = this.cascade[r]!.step(y);

      /* Parallel branch: frication, modulated by voicing for voiced fricatives */
      const fricSrc = noise * (c[P.AF] ?? 0) * (av > 0.05 ? (open ? 1 : 0.5) : 1);
      let par = 0;
      if (this.parallelOn) {
        const p = this.parallel;
        par = (c[P.A2] ?? 0) * p[0]!.step(fricSrc)
          - (c[P.A3] ?? 0) * p[1]!.step(fricSrc)
          + (c[P.A4] ?? 0) * p[2]!.step(fricSrc)
          - (c[P.A5] ?? 0) * p[3]!.step(fricSrc)
          + (c[P.A6] ?? 0) * p[4]!.step(fricSrc)
          + (c[P.AB] ?? 0) * fricSrc;
      }

      /* Lip noise: a few milliseconds of bright noise. */
      let lip = 0;
      if (this.lipEnv > 1e-4) { lip = white * this.lipEnv; this.lipEnv *= 0.985; }

      const sum = y + par + lip;
      const radiated = sum - this.prevOut;
      this.prevOut = sum;
      /* High shelf: add back the part above the corner frequency. */
      this.presenceLp = radiated + this.presenceK * (this.presenceLp - radiated);
      const shaped = radiated + VOICE_PRESENCE * (radiated - this.presenceLp);
      out[offset + i] = shaped * (c[P.GAIN] ?? 1) * KLATT_OUTPUT_GAIN;
      this.n++;
      written++;
    }
    return written;
  }
}

/** Renders a whole score to a new buffer. */
export function renderScore(score: Score, sampleRate: number): Float32Array {
  const synth = new KlattSynth(score, sampleRate);
  const out = new Float32Array(synth.length);
  synth.render(out);
  return out;
}
