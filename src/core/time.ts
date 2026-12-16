/* Fixed-step clock: the simulation advances in FIXED_DT_S steps, rendering runs once per frame. */

import { FIXED_DT_S, MAX_FRAME_S } from './tuning';

export interface Tick {
  /** Number of fixed simulation steps to run this frame. */
  steps: number;
  /** Real frame time in seconds, clamped to MAX_FRAME_S. */
  frameDt: number;
  /** Fraction of a step left over, for render interpolation. */
  alpha: number;
}

export class FixedClock {
  private last: number | null = null;
  private accumulator = 0;

  constructor(
    readonly fixedDt = FIXED_DT_S,
    readonly maxFrame = MAX_FRAME_S,
  ) {}

  /** Call once per animation frame with a timestamp in milliseconds. */
  tick(nowMs: number): Tick {
    const frameDt = this.last === null ? 0 : Math.min((nowMs - this.last) / 1000, this.maxFrame);
    this.last = nowMs;
    this.accumulator += Math.max(0, frameDt);
    let steps = 0;
    while (this.accumulator >= this.fixedDt) {
      this.accumulator -= this.fixedDt;
      steps++;
    }
    return { steps, frameDt, alpha: this.accumulator / this.fixedDt };
  }

  reset(): void {
    this.last = null;
    this.accumulator = 0;
  }
}
