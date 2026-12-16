/* The Klatt voice AudioWorklet (§8): runs the Klatt synthesizer and the voice mixer on the audio
   thread. The main thread sends whole jobs (parameter scores, not audio); the worklet streams
   them out and reports when each ends. */
import { type VoiceJob, VoiceMixer } from './voice-mix';

/* AudioWorkletGlobalScope types (not in TypeScript's DOM library). */
declare const sampleRate: number;
declare class AudioWorkletProcessor {
  readonly port: MessagePort;
  constructor(options?: AudioWorkletNodeOptions);
}
declare function registerProcessor(name: string, ctor: new (options?: AudioWorkletNodeOptions) => AudioWorkletProcessor): void;

/** A job given at construction starts on the first rendered sample (offline renders). */
export interface VoiceProcessorOptions { job?: VoiceJob }

export interface VoiceMessage { type: 'play'; id: number; job: VoiceJob }
export interface VoiceEvent { type: 'ended'; id: number }

class EchoesVoiceProcessor extends AudioWorkletProcessor {
  private playing: { id: number; mixer: VoiceMixer }[] = [];

  constructor(options?: AudioWorkletNodeOptions) {
    super(options);
    const initial = (options?.processorOptions as VoiceProcessorOptions | undefined)?.job;
    if (initial) this.playing.push({ id: 0, mixer: new VoiceMixer(initial, sampleRate) });
    this.port.onmessage = (e: MessageEvent<VoiceMessage>) => {
      if (e.data.type === 'play') this.playing.push({ id: e.data.id, mixer: new VoiceMixer(e.data.job, sampleRate) });
    };
  }

  process(_inputs: Float32Array[][], outputs: Float32Array[][]): boolean {
    const out = outputs[0];
    const l = out?.[0];
    const r = out?.[1] ?? l;
    if (!l || !r) return true;
    for (const p of this.playing) p.mixer.render(l, r, 0, l.length);
    const ended = this.playing.filter((p) => p.mixer.done);
    if (ended.length) {
      this.playing = this.playing.filter((p) => !p.mixer.done);
      for (const p of ended) this.port.postMessage({ type: 'ended', id: p.id } satisfies VoiceEvent);
    }
    return true;
  }
}

registerProcessor('echoes-voice', EchoesVoiceProcessor);
