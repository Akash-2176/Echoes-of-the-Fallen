/* Typed event bus (§10 architecture): systems talk through events, never by calling each other.
   Handlers run synchronously in subscription order. A handler that throws is reported and
   does not stop the others. */

import type { ConsentSettings } from '../boot/consent-form';
import type { ImmersionReport } from '../systems/immersion/immersion-mode';
import type { StoryLine } from '../story/bridge';

export interface EventMap {
  'boot:first-frame': { ms: number };
  /** A level failed to build a part after it started (shown in the boot errors). */
  'level:error': { message: string };
  'consent:signed': { settings: ConsentSettings };
  'immersion:changed': ImmersionReport;
  'input:escape': Record<string, never>;
  'input:pointer-lock': { locked: boolean };
  'save:written': { slot: string };
  'story:line': StoryLine;
  'story:choices': { labels: string[] };
  'story:variable': { name: string; value: boolean | number | string };
}

export type EventName = keyof EventMap;
type Handler<K extends EventName> = (payload: EventMap[K]) => void;

export class EventBus {
  private readonly handlers = new Map<EventName, Set<Handler<EventName>>>();

  on<K extends EventName>(name: K, handler: Handler<K>): () => void {
    let set = this.handlers.get(name);
    if (!set) {
      set = new Set();
      this.handlers.set(name, set);
    }
    set.add(handler as Handler<EventName>);
    return () => this.off(name, handler);
  }

  off<K extends EventName>(name: K, handler: Handler<K>): void {
    this.handlers.get(name)?.delete(handler as Handler<EventName>);
  }

  emit<K extends EventName>(name: K, payload: EventMap[K]): void {
    const set = this.handlers.get(name);
    if (!set) return;
    for (const handler of [...set]) {
      try {
        (handler as Handler<K>)(payload);
      } catch (err) {
        console.error(`[events] handler for "${name}" threw`, err);
      }
    }
  }

  listenerCount(name: EventName): number {
    return this.handlers.get(name)?.size ?? 0;
  }
}
