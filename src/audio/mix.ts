/* The mix (§8 Mix): the buses that hang off the AudioEngine's master. Dialogue is the reference
   level. The music bus sits 12 dB under it and ducks a further 4 dB while anyone speaks. Foley,
   ambience, body sounds (breath, heartbeat) and the radio have their own buses. A room reverb
   (convolution with generated impulse responses, §8 Space) is fed by per-bus sends and grows as
   Resolve falls. Also the shared helpers every Ridge sound uses: seeded noise buffers, HRTF
   panners and dB conversion. */
import { Pcg32, fnv1a32 } from '../core/rng';
import { WORLD_SEED } from '../core/tuning';
import { AUDIO_MIX, AUDIO_NOISE_S, FOLEY_SHOTS } from '../core/tuning';
import { type RoomName, irBuffer } from './reverb-ir';
import type { VoiceEngine } from './engine';
import type { VoiceJob } from './worklets/voice-mix';

export const VERSION = 1;

export type Bus = 'dialogue' | 'music' | 'sfx' | 'ambience' | 'body' | 'radio';
export const BUSES: readonly Bus[] = ['dialogue', 'music', 'sfx', 'ambience', 'body', 'radio'];

export interface Vec3 { x: number; y: number; z: number }

export const dbToGain = (db: number): number => 10 ** (db / 20);
export const gainToDb = (g: number): number => 20 * Math.log10(Math.max(g, 1e-12));
export const clamp01 = (v: number): number => Math.max(0, Math.min(1, v));

/** Bus gain in dB (relative to dialogue). The music bus carries the §8 duck while anyone speaks. */
export function busDb(bus: Bus, speaking = false): number {
  switch (bus) {
    case 'dialogue': return AUDIO_MIX.dialogueDb;
    case 'music': return AUDIO_MIX.musicDb + (speaking ? AUDIO_MIX.duckDb : 0);
    case 'sfx': return AUDIO_MIX.sfxDb;
    case 'ambience': return AUDIO_MIX.ambienceDb;
    case 'body': return AUDIO_MIX.bodyDb;
    case 'radio': return AUDIO_MIX.radioDb;
  }
}

/** How far Resolve has fallen, shaped: 0 at full Resolve, 1 at none (§8 "As Resolve falls"). */
export const lowResolve = (resolve: number): number => clamp01(1 - resolve / 100) ** AUDIO_MIX.lowResolveCurve;

/** Reverb return in dB for a Resolve value: grows as Resolve falls. */
export const reverbReturnDb = (resolve: number): number => AUDIO_MIX.reverbReturnDb + AUDIO_MIX.reverbLowResolveBoostDb * lowResolve(resolve);

/* ---------- Shared sources ---------- */

export type NoiseKind = 'white' | 'pink' | 'brown';

/** A seeded noise signal (pure, for tests and buffers). Pink: Paul Kellet's filter; brown:
 *  leaky integration. Each is scaled to a similar RMS (about 0.3). */
export function noiseSamples(kind: NoiseKind, length: number, seed: string): Float32Array {
  const rng = new Pcg32(0, WORLD_SEED, 0, fnv1a32(`noise:${kind}:${seed}`));
  const out = new Float32Array(length);
  let b0 = 0, b1 = 0, b2 = 0, b3 = 0, b4 = 0, b5 = 0, b6 = 0, br = 0;
  for (let i = 0; i < length; i++) {
    const w = rng.next() * 2 - 1;
    if (kind === 'white') out[i] = w * 0.52;
    else if (kind === 'pink') {
      b0 = 0.99886 * b0 + w * 0.0555179; b1 = 0.99332 * b1 + w * 0.0750759; b2 = 0.969 * b2 + w * 0.153852;
      b3 = 0.8665 * b3 + w * 0.3104856; b4 = 0.55 * b4 + w * 0.5329522; b5 = -0.7616 * b5 - w * 0.016898;
      out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.11;
      b6 = w * 0.115926;
    } else {
      br = (br + 0.02 * w) * 0.998;
      out[i] = br * 3.3;
    }
  }
  return out;
}

const noiseCache = new WeakMap<BaseAudioContext, Map<string, AudioBuffer>>();

/** A looping stereo noise buffer (decorrelated channels), cached per context. */
export function noiseBuffer(ctx: BaseAudioContext, kind: NoiseKind): AudioBuffer {
  let m = noiseCache.get(ctx);
  if (!m) { m = new Map(); noiseCache.set(ctx, m); }
  const hit = m.get(kind);
  if (hit) return hit;
  const n = Math.round(AUDIO_NOISE_S * ctx.sampleRate);
  const buf = ctx.createBuffer(2, n, ctx.sampleRate);
  buf.copyToChannel(noiseSamples(kind, n, 'L') as Float32Array<ArrayBuffer>, 0);
  buf.copyToChannel(noiseSamples(kind, n, 'R') as Float32Array<ArrayBuffer>, 1);
  m.set(kind, buf);
  return buf;
}

/** A buffer built once per context under a key. */
export function cachedBuffer(ctx: BaseAudioContext, key: string, build: (fs: number) => Float32Array[]): AudioBuffer {
  let m = noiseCache.get(ctx);
  if (!m) { m = new Map(); noiseCache.set(ctx, m); }
  const hit = m.get(key);
  if (hit) return hit;
  const chans = build(ctx.sampleRate);
  const len = chans[0]?.length ?? 1;
  const buf = ctx.createBuffer(chans.length, len, ctx.sampleRate);
  chans.forEach((c, i) => buf.copyToChannel(c as Float32Array<ArrayBuffer>, i));
  m.set(key, buf);
  return buf;
}

/** A looping noise source started now at a seeded offset (so layers sharing a buffer differ). */
export function loopNoise(ctx: BaseAudioContext, kind: NoiseKind, seed: string, rate = 1): AudioBufferSourceNode {
  const src = ctx.createBufferSource();
  src.buffer = noiseBuffer(ctx, kind);
  src.loop = true;
  src.playbackRate.value = rate;
  const offset = (fnv1a32(seed) / 4294967296) * AUDIO_NOISE_S;
  src.start(ctx.currentTime, offset);
  return src;
}

/** An HRTF panner (§8 Space) at a position. */
export function hrtfPanner(ctx: BaseAudioContext, p: Vec3, refDistance: number = FOLEY_SHOTS.refDistanceM): PannerNode {
  return new PannerNode(ctx, {
    panningModel: FOLEY_SHOTS.panningModel,
    distanceModel: 'inverse',
    refDistance,
    maxDistance: FOLEY_SHOTS.maxDistanceM,
    rolloffFactor: FOLEY_SHOTS.rolloff,
    positionX: p.x, positionY: p.y, positionZ: p.z,
  });
}

/** Places the context's listener (the player's head) for every HRTF panner. Forward is the
 *  view direction; up is +y. */
export function placeListener(ctx: BaseAudioContext, p: Vec3, forward: Vec3, at = ctx.currentTime): void {
  const l = ctx.listener;
  const len = Math.hypot(forward.x, forward.y, forward.z) || 1;
  if (l.positionX) {
    l.positionX.setValueAtTime(p.x, at); l.positionY.setValueAtTime(p.y, at); l.positionZ.setValueAtTime(p.z, at);
    l.forwardX.setValueAtTime(forward.x / len, at); l.forwardY.setValueAtTime(forward.y / len, at); l.forwardZ.setValueAtTime(forward.z / len, at);
    l.upX.setValueAtTime(0, at); l.upY.setValueAtTime(1, at); l.upZ.setValueAtTime(0, at);
  } else {
    l.setPosition(p.x, p.y, p.z);
    l.setOrientation(forward.x / len, forward.y / len, forward.z / len, 0, 1, 0);
  }
}

/** Glides an AudioParam toward a value (first-order, time constant tc). */
export function glide(param: AudioParam, value: number, at: number, tc: number = AUDIO_MIX.paramSmoothS): void {
  param.cancelScheduledValues(at);
  param.setTargetAtTime(value, at, tc);
}

/* ---------- The mix ---------- */

export interface MixOptions {
  room?: RoomName;
  resolve?: number;
}

export class Mix {
  readonly ctx: BaseAudioContext;
  /** Bus inputs: connect sources here. */
  readonly bus: Record<Bus, GainNode>;
  /** After the buses and the room, before the limiter. */
  readonly master: GainNode;
  private readonly duck: GainNode;
  private readonly sends: Record<Bus, GainNode>;
  private readonly reverbIn: GainNode;
  private readonly rooms: { input: GainNode; conv: ConvolverNode; ret: GainNode; room: RoomName | null }[];
  private readonly reverbReturn: GainNode;
  private active = 0;
  private speakers = 0;
  private currentRoom: RoomName;

  constructor(ctx: BaseAudioContext, destination: AudioNode, opts: MixOptions = {}) {
    this.ctx = ctx;
    this.master = ctx.createGain();
    const limiter = new DynamicsCompressorNode(ctx, { threshold: AUDIO_MIX.limiterThresholdDb, knee: 0, ratio: 20, attack: 0.002, release: AUDIO_MIX.limiterReleaseS });
    this.master.connect(limiter).connect(destination);
    this.duck = ctx.createGain();
    this.duck.connect(this.master);
    this.reverbIn = ctx.createGain();
    this.reverbReturn = ctx.createGain();
    this.reverbReturn.connect(this.master);
    this.rooms = [0, 1].map(() => {
      const input = ctx.createGain();
      const conv = new ConvolverNode(ctx, { disableNormalization: true });
      const ret = ctx.createGain();
      this.reverbIn.connect(input).connect(conv).connect(ret).connect(this.reverbReturn);
      input.gain.value = 0; ret.gain.value = 0;
      return { input, conv, ret, room: null };
    });
    const bus = {} as Record<Bus, GainNode>;
    const sends = {} as Record<Bus, GainNode>;
    for (const b of BUSES) {
      const g = ctx.createGain();
      g.gain.value = dbToGain(busDb(b));
      g.connect(b === 'music' ? this.duck : this.master);
      const s = ctx.createGain();
      s.gain.value = dbToGain(AUDIO_MIX.sendDb[b]);
      g.connect(s).connect(this.reverbIn);
      bus[b] = g; sends[b] = s;
    }
    this.bus = bus;
    this.sends = sends;
    this.currentRoom = opts.room ?? 'ridge';
    this.setRoom(this.currentRoom, ctx.currentTime, true);
    this.setResolve(opts.resolve ?? 100, ctx.currentTime);
  }

  get room(): RoomName { return this.currentRoom; }
  get speakingCount(): number { return this.speakers; }

  /** Someone started (true) or stopped (false) speaking: the music ducks while any voice is on. */
  speaking(on: boolean, at = this.ctx.currentTime): void {
    const was = this.speakers > 0;
    this.speakers = Math.max(0, this.speakers + (on ? 1 : -1));
    const now = this.speakers > 0;
    if (was === now) return;
    const target = dbToGain(now ? AUDIO_MIX.duckDb : 0);
    glide(this.duck.gain, target, at, now ? AUDIO_MIX.duckAttackS : AUDIO_MIX.duckReleaseS);
  }

  /** Plays a dialogue job on a voice engine connected to the dialogue bus, ducking the music
   *  for its length. */
  async say(voice: VoiceEngine, job: VoiceJob): Promise<void> {
    this.speaking(true);
    try {
      await voice.play(job);
    } finally {
      this.speaking(false);
    }
  }

  /** Changes the room the player is in: the reverb crossfades to its impulse response. */
  setRoom(room: RoomName, at = this.ctx.currentTime, immediate = false): void {
    const cur = this.rooms[this.active];
    if (cur && cur.room === room && !immediate) return;
    const next = immediate ? this.active : 1 - this.active;
    const slot = this.rooms[next];
    const old = this.rooms[1 - next];
    if (!slot || !old) return;
    if (slot.room !== room) { slot.conv.buffer = irBuffer(this.ctx, room); slot.room = room; }
    const tc = immediate ? 0.001 : AUDIO_MIX.roomCrossfadeS / 3;
    glide(slot.input.gain, 1, at, tc); glide(slot.ret.gain, 1, at, tc);
    if (!immediate) { glide(old.input.gain, 0, at, tc); glide(old.ret.gain, 0, at, tc); }
    this.active = next;
    this.currentRoom = room;
  }

  /** §8: as Resolve (0..100) falls, the reverb grows. */
  setResolve(resolve: number, at = this.ctx.currentTime): void {
    glide(this.reverbReturn.gain, dbToGain(reverbReturnDb(resolve)), at, AUDIO_MIX.paramSmoothS * 4);
  }

  /** Overall output (for the pause menu or a fade at the end of a level). */
  setMasterDb(db: number, at = this.ctx.currentTime, tc: number = AUDIO_MIX.paramSmoothS): void {
    glide(this.master.gain, dbToGain(db), at, tc);
  }

  /** Changes a bus's send into the room (for example, the radio inside the car). */
  setSendDb(bus: Bus, db: number, at = this.ctx.currentTime): void {
    glide(this.sends[bus].gain, dbToGain(db), at);
  }
}
