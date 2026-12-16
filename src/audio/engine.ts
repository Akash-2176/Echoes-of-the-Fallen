/* Audio engine root (§8). Nothing plays until the consent form is signed (§17 risks): the
   AudioContext is created inside that click. Dialogue is the reference level; the zone stems,
   voice worklets and buses that hang off the master arrive in later phases. */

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
