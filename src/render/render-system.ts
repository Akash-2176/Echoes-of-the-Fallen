/* Render system (§10 order: last). Draws the scene once per frame and keeps a rolling window of
   frame times so the §10 frame-time budget can be measured in the running game. */

import type { System, World } from '../core/ecs';
import type { RenderContext } from './renderer';

const WINDOW = 600;

export class RenderSystem implements System {
  readonly name = 'render';
  readonly phase = 'render' as const;
  private readonly times = new Float32Array(WINDOW);
  private count = 0;
  private last = 0;

  constructor(private readonly rc: RenderContext) {}

  update(_world: World, _dt: number): void {
    const now = performance.now();
    if (this.last > 0) {
      this.times[this.count % WINDOW] = now - this.last;
      this.count++;
    }
    this.last = now;
    this.rc.renderer.render(this.rc.scene, this.rc.camera);
  }

  /** Frame-time statistics over the last WINDOW frames, in milliseconds. */
  stats(): { frames: number; meanMs: number; p95Ms: number } {
    const n = Math.min(this.count, WINDOW);
    if (n === 0) return { frames: 0, meanMs: 0, p95Ms: 0 };
    const arr = Array.from(this.times.subarray(0, n)).sort((a, b) => a - b);
    const mean = arr.reduce((a, b) => a + b, 0) / n;
    const p95 = arr[Math.min(n - 1, Math.floor(n * 0.95))] ?? 0;
    return { frames: this.count, meanMs: mean, p95Ms: p95 };
  }
}
