/* Input system (§10 order: first). Collects keyboard state and raw mouse movement between
   steps; later systems read the snapshot. Remapping (§16) builds on the key codes kept here. */

import type { System, World } from '../core/ecs';
import type { EventBus } from '../core/events';

export class InputSystem implements System {
  readonly name = 'input';
  readonly phase = 'input' as const;
  readonly down = new Set<string>();
  /** Mouse movement since the previous simulation step, in raw counts. */
  lookX = 0;
  lookY = 0;
  private pendingX = 0;
  private pendingY = 0;
  private readonly detach: Array<() => void> = [];

  constructor(private readonly target: HTMLElement, events: EventBus) {
    const on = <K extends keyof DocumentEventMap>(type: K, fn: (e: DocumentEventMap[K]) => void): void => {
      document.addEventListener(type, fn);
      this.detach.push(() => document.removeEventListener(type, fn));
    };
    on('keydown', (e) => {
      this.down.add(e.code);
      if (e.code === 'Escape' && !e.repeat) events.emit('input:escape', {});
    });
    on('keyup', (e) => this.down.delete(e.code));
    on('mousemove', (e) => {
      if (document.pointerLockElement === this.target) {
        this.pendingX += e.movementX;
        this.pendingY += e.movementY;
      }
    });
    on('pointerlockchange', () => {
      events.emit('input:pointer-lock', { locked: document.pointerLockElement === this.target });
    });
    const blur = (): void => this.down.clear();
    window.addEventListener('blur', blur);
    this.detach.push(() => window.removeEventListener('blur', blur));
  }

  update(_world: World, _dt: number): void {
    this.lookX = this.pendingX;
    this.lookY = this.pendingY;
    this.pendingX = 0;
    this.pendingY = 0;
  }

  dispose(): void {
    for (const d of this.detach) d();
  }
}
