/* Audio engine root (§8). Nothing plays until the consent form is signed (§17 risks): the
   AudioContext is created inside that click. Dialogue is the reference level; the zone stems,
   voice worklets and buses that hang off the master arrive in later phases. */
import type { VoiceJob } from './worklets/voice-mix';
import type { VoiceEvent, VoiceMessage, VoiceProcessorOptions } from './worklets/klatt';
import workletUrl from './worklets/klatt.ts?worker&url';


export class AudioEngine {
  private ctx: AudioContext | null = null;
  private master: GainNode | null = null;

  /** Creates and resumes the context. Call synchronously from a user gesture. */
  unlock(): Promise<boolean> {
    if (!this.ctx) {
      this.ctx = new AudioContext({ latencyHint: 'interactive' });
      this.master = this.ctx.createGain();
      this.master.gain.value = 1;
      this.master.connect(this.ctx.destination);
    }
    return this.ctx.resume().then(
      () => this.ctx?.state === 'running',
      () => false,
    );
  }

  get context(): AudioContext | null {
    return this.ctx;
  }

  get output(): GainNode | null {
    return this.master;
  }

  get state(): AudioContextState | 'locked' {
    return this.ctx?.state ?? 'locked';
  }
}

/* ---------- Voices: the Klatt worklet (§8) ---------- */


export class VoiceEngine {
  readonly node: AudioWorkletNode;
  private nextId = 1;
  private readonly pending = new Map<number, () => void>();

  private constructor(node: AudioWorkletNode) {
    this.node = node;
    node.port.onmessage = (e: MessageEvent<VoiceEvent>) => {
      if (e.data.type !== 'ended') return;
      this.pending.get(e.data.id)?.();
      this.pending.delete(e.data.id);
    };
  }

  /** Loads the worklet into the context and connects the voice bus to `destination`.
   *  `firstJob` starts on the very first sample (offline renders must not wait for a message). */
  static async create(ctx: BaseAudioContext, destination: AudioNode, firstJob?: VoiceJob): Promise<VoiceEngine> {
    await ctx.audioWorklet.addModule(workletUrl);
    const processorOptions: VoiceProcessorOptions = firstJob ? { job: firstJob } : {};
    const node = new AudioWorkletNode(ctx, 'echoes-voice', { numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2], processorOptions });
    node.connect(destination);
    return new VoiceEngine(node);
  }

  /** Plays a job now; resolves when its last sample has been rendered. */
  play(job: VoiceJob): Promise<void> {
    const id = this.nextId++;
    const done = new Promise<void>((resolve) => this.pending.set(id, resolve));
    const transfer = job.layers.map((l) => l.score.frames.buffer as ArrayBuffer);
    const unique = [...new Set(transfer)];
    this.node.port.postMessage({ type: 'play', id, job } satisfies VoiceMessage, unique);
    return done;
  }
}
