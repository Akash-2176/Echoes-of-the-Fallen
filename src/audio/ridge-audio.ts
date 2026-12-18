/* The Ridge soundscape (§8, Level 1): the mix, the stems, foley, the heartbeat, dialogue and the
   radio wired together on one audio clock. The game owns one of these per Level 1 session;
   its audio system calls update() every frame and setState() with the player's state. */
import { AUDIO_LOOKAHEAD_S, RAIN_AUDIO } from '../core/tuning';
import { VoiceEngine } from './engine';
import { Foley, Heartbeat, heartRate } from './foley';
import { Mix, type Vec3, placeListener } from './mix';
import { Gust, Music, type TowerState, dreadFrom } from './music';
import { Radio, type RadioOptions } from './radio';
import type { RoomName } from './reverb-ir';
import type { VoiceJob } from './worklets/voice-mix';

export const VERSION = 1;

export interface RidgeAudioState {
  /** 0..100 */
  resolve?: number;
  /** Nearest Shadow Walker, metres (Infinity when none). */
  walkerDistanceM?: number;
  /** 0 dusk .. 1 full night (§6: over DUSK_TO_NIGHT_S). */
  night?: number;
  /** 0..1, 1 straight after a sprint. */
  exertion?: number;
}

export interface RidgeAudioOptions {
  room?: RoomName;
  towers?: TowerState[];
}

export class RidgeAudio {
  readonly ctx: BaseAudioContext;
  readonly mix: Mix;
  readonly gust: Gust;
  readonly music: Music;
  readonly foley: Foley;
  readonly heartbeat: Heartbeat;
  /** Dialogue voices (people in the world), on the dialogue bus. */
  readonly voice: VoiceEngine;
  private radios: Radio[] = [];
  private state: Required<RidgeAudioState> = { resolve: 100, walkerDistanceM: Infinity, night: 0, exertion: 0 };

  private constructor(ctx: BaseAudioContext, mix: Mix, voice: VoiceEngine, opts: RidgeAudioOptions) {
    this.ctx = ctx;
    this.mix = mix;
    this.voice = voice;
    this.gust = new Gust(ctx);
    this.music = new Music(ctx, mix.bus.music, { gust: this.gust, ...(opts.towers ? { towers: opts.towers } : {}) });
    this.foley = new Foley(ctx, { sfx: mix.bus.sfx, ambience: mix.bus.ambience, body: mix.bus.body }, { gust: this.gust, dreadSignal: this.music.dreadSignal });
    this.foley.setRain(RAIN_AUDIO.duskIntensity);
    this.heartbeat = new Heartbeat(ctx, mix.bus.body);
    this.setState({});
  }

  /** Builds the Ridge soundscape into `destination` (the AudioEngine's master). */
  static async create(ctx: BaseAudioContext, destination: AudioNode, opts: RidgeAudioOptions = {}): Promise<RidgeAudio> {
    const mix = new Mix(ctx, destination, { room: opts.room ?? 'ridge' });
    const voice = await VoiceEngine.create(ctx, mix.bus.dialogue);
    return new RidgeAudio(ctx, mix, voice, opts);
  }

  /** The player's state: drives the dread stem (and through it the rain), the night drone, the
   *  heartbeat's rate and level, the reverb's growth and the breathing. Missing fields keep
   *  their last value. */
  setState(s: RidgeAudioState, at = this.ctx.currentTime): void {
    this.state = { ...this.state, ...s };
    const st = this.state;
    this.music.setDread(dreadFrom({ resolve: st.resolve, walkerDistanceM: st.walkerDistanceM, night: st.night }), at);
    this.music.setNight(st.night, at);
    this.heartbeat.setRate(heartRate(st.resolve, st.exertion));
    this.heartbeat.setResolve(st.resolve, at);
    this.mix.setResolve(st.resolve, at);
    this.foley.setExertion(st.exertion);
  }

  /** The player's head: HRTF listener and the towers' directions. */
  setListener(pos: Vec3, forward: Vec3, at = this.ctx.currentTime): void {
    placeListener(this.ctx, pos, forward, at);
    this.music.setListener(pos, forward, at);
  }

  /** A person in the world speaks: the music ducks for the line (§8). */
  say(job: VoiceJob): Promise<void> {
    return this.mix.say(this.voice, job);
  }

  /** A radio on the radio bus (the car radio; the desktop radio passes its own destination to
   *  Radio.create). Its direct voice ducks the music. */
  async createRadio(opts: RadioOptions = {}): Promise<Radio> {
    const radio = await Radio.create(this.ctx, this.mix.bus.radio, { onSpeech: (on) => this.mix.speaking(on), ...opts });
    this.radios.push(radio);
    return radio;
  }

  /** Call every frame: schedules clock events (tower drift, breaths, wipers, heartbeats, radio
   *  loops) a little ahead of the audio clock. */
  update(until = this.ctx.currentTime + AUDIO_LOOKAHEAD_S): void {
    this.music.schedule(until);
    this.foley.schedule(until);
    this.heartbeat.schedule(until);
    for (const r of this.radios) r.schedule(until);
  }
}
