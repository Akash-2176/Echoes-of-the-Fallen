/* Room impulse responses generated in code (§8 Space: "noise filtered and decayed to match
   each room's size and surfaces"). A room is a pre-delay, a cluster of first reflections and a
   tail of noise split into three bands, each band with its own exponential decay (surfaces eat
   highs; outdoors the air does). Outdoors the tail is sparse: discrete echoes off slopes and
   trees instead of a dense wash. Pure: Node tests and the browser get identical samples. */
import { Pcg32, fnv1a32 } from '../core/rng';
import { WORLD_SEED } from '../core/tuning';
import { REVERB_ROOMS, REVERB_TAIL_FACTOR } from '../core/tuning';

export const VERSION = 1;

export type RoomName = keyof typeof REVERB_ROOMS;
export const ROOM_NAMES = Object.keys(REVERB_ROOMS) as RoomName[];

export interface RoomSpec {
  t60S: number;
  lowRatio: number;
  highRatio: number;
  lowHz: number;
  highHz: number;
  preDelayMs: number;
  densityPerS: number;
  densityGrowth: number;
  early: { count: number; spanMs: number; gain: number };
  width: number;
  seed: string;
}

export interface ImpulseResponse {
  sampleRate: number;
  /** Left and right. Energy is normalised to 1 per channel. */
  channels: [Float32Array, Float32Array];
}

const LN1000 = Math.log(1000); // 60 dB of amplitude decay

/** One-pole low-pass coefficient for a cut-off frequency. */
const onePole = (hz: number, fs: number): number => 1 - Math.exp(-2 * Math.PI * hz / fs);

export function generateIR(spec: RoomSpec | RoomName, sampleRate: number): ImpulseResponse {
  const room: RoomSpec = typeof spec === 'string' ? REVERB_ROOMS[spec] : spec;
  const fs = sampleRate;
  const longest = room.t60S * Math.max(1, room.lowRatio, room.highRatio);
  const length = Math.ceil((room.preDelayMs / 1000 + longest * REVERB_TAIL_FACTOR) * fs);
  const pre = Math.round(room.preDelayMs / 1000 * fs);
  const kLow = onePole(room.lowHz, fs);
  const kHigh = onePole(room.highHz, fs);
  /* Decay per sample of each band's amplitude. */
  const dMid = Math.exp(-LN1000 / (room.t60S * fs));
  const dLow = Math.exp(-LN1000 / (room.t60S * room.lowRatio * fs));
  const dHigh = Math.exp(-LN1000 / (room.t60S * room.highRatio * fs));
  const onsetS = 0.002 * fs;
  const out: [Float32Array, Float32Array] = [new Float32Array(length), new Float32Array(length)];
  for (let c = 0; c < 2; c++) {
    const rng = new Pcg32(0, WORLD_SEED, 0, fnv1a32(`${room.seed}:${c}`));
    const shared = new Pcg32(0, WORLD_SEED, 0, fnv1a32(`${room.seed}:shared`));
    const ch = out[c] as Float32Array;
    let lpLow = 0, lpHigh = 0;
    let eMid = 1, eLow = 1, eHigh = 1;
    for (let i = pre; i < length; i++) {
      const t = (i - pre) / fs;
      /* Excitation: dense noise, or sparse echoes whose density grows with time. Width blends
         a shared signal into each channel (narrow rooms are less decorrelated). */
      let x: number;
      if (room.densityPerS > 0) {
        const p = room.densityPerS * (1 + room.densityGrowth * t) / fs;
        const own = rng.next() < p ? (rng.next() * 2 - 1) / Math.sqrt(p) : 0;
        const common = shared.next() < p ? (shared.next() * 2 - 1) / Math.sqrt(p) : 0;
        x = room.width * own + (1 - room.width) * common;
      } else {
        const own = rng.next() + rng.next() - 1;
        const common = shared.next() + shared.next() - 1;
        x = room.width * own + (1 - room.width) * common;
      }
      lpLow += kLow * (x - lpLow);
      lpHigh += kHigh * (x - lpHigh);
      const low = lpLow;
      const high = x - lpHigh;
      const mid = x - low - high;
      const onset = Math.min(1, (i - pre) / onsetS);
      ch[i] = onset * (low * eLow + mid * eMid + high * eHigh);
      eMid *= dMid; eLow *= dLow; eHigh *= dHigh;
    }
    /* First reflections: discrete taps inside the room's span, alternating in sign, decaying. */
    const n = room.early.count;
    for (let k = 0; k < n; k++) {
      const at = pre + Math.round(rng.range(0.1, 1) * room.early.spanMs / 1000 * fs);
      if (at >= length) continue;
      const g = room.early.gain * Math.exp(-LN1000 * (at - pre) / fs / room.t60S) * (k % 2 === 0 ? 1 : -1) * rng.range(0.6, 1);
      ch[at] = (ch[at] ?? 0) + g * Math.sqrt(fs / 1000);
    }
    let energy = 0;
    for (let i = 0; i < length; i++) energy += (ch[i] ?? 0) ** 2;
    const norm = energy > 0 ? 1 / Math.sqrt(energy) : 0;
    for (let i = 0; i < length; i++) ch[i] = (ch[i] ?? 0) * norm;
  }
  return { sampleRate: fs, channels: out };
}

/** Reverberation time from Schroeder's backward-integrated energy decay: a line fitted between
 *  -5 and -25 dB (T20), extended to 60 dB. Optionally band-limited first (one-pole pair). */
export function decayTimeS(ir: ImpulseResponse, band?: { lowHz: number; highHz: number }): number {
  const fs = ir.sampleRate;
  const n = ir.channels[0].length;
  const e = new Float64Array(n);
  for (const ch of ir.channels) {
    let lpA = 0, lpB = 0;
    const ka = band ? onePole(band.highHz, fs) : 0;
    const kb = band ? onePole(band.lowHz, fs) : 0;
    for (let i = 0; i < n; i++) {
      let x = ch[i] ?? 0;
      if (band) {
        lpA += ka * (x - lpA);
        lpB += kb * (lpA - lpB);
        x = lpA - lpB;
      }
      e[i] = (e[i] ?? 0) + x * x;
    }
  }
  /* Backward integration */
  let acc = 0;
  for (let i = n - 1; i >= 0; i--) { acc += e[i] ?? 0; e[i] = acc; }
  const total = e[0] ?? 0;
  if (total <= 0) return 0;
  let sx = 0, sy = 0, sxx = 0, sxy = 0, m = 0;
  for (let i = 0; i < n; i++) {
    const db = 10 * Math.log10((e[i] ?? 0) / total);
    if (db > -5) continue;
    if (db < -25) break;
    const t = i / fs;
    sx += t; sy += db; sxx += t * t; sxy += t * db; m++;
  }
  if (m < 2) return 0;
  const slope = (m * sxy - sx * sy) / (m * sxx - sx * sx);
  return -60 / slope;
}

const cache = new WeakMap<BaseAudioContext, Map<RoomName, AudioBuffer>>();

/** The room's impulse response as an AudioBuffer for a ConvolverNode (set `normalize = false`:
 *  the buffer is already energy-normalised). Cached per context. */
export function irBuffer(ctx: BaseAudioContext, room: RoomName): AudioBuffer {
  let rooms = cache.get(ctx);
  if (!rooms) { rooms = new Map(); cache.set(ctx, rooms); }
  const hit = rooms.get(room);
  if (hit) return hit;
  const ir = generateIR(room, ctx.sampleRate);
  const buf = ctx.createBuffer(2, ir.channels[0].length, ctx.sampleRate);
  buf.copyToChannel(ir.channels[0] as Float32Array<ArrayBuffer>, 0);
  buf.copyToChannel(ir.channels[1] as Float32Array<ArrayBuffer>, 1);
  rooms.set(room, buf);
  return buf;
}
