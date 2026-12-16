/* A light entity-component-system (§10 architecture).
   Systems run in one fixed order every frame, whatever order they are registered in. */

import { EventBus } from './events';

export const SYSTEM_ORDER = [
  'input', 'player', 'light', 'capture', 'ai', 'resolve',
  'story', 'audio', 'immersion', 'save', 'render',
] as const; // §10: Input, Player, Light, Capture, AI, Resolve, Story, Audio, Immersion, Save, Render

export type SystemPhase = (typeof SYSTEM_ORDER)[number];

export type Entity = number;

export interface ComponentKey<T> {
  readonly id: string;
  /** Phantom field: carries the component type, never set at runtime. */
  readonly __type?: T;
}

export function defineComponent<T>(id: string): ComponentKey<T> {
  return { id };
}

export interface System {
  readonly name: string;
  readonly phase: SystemPhase;
  /** dt is the fixed step for simulation phases and the frame time for 'render'. */
  update(world: World, dt: number): void;
}

export class World {
  readonly events = new EventBus();
  private nextEntity: Entity = 1;
  private readonly alive = new Set<Entity>();
  private readonly stores = new Map<string, Map<Entity, unknown>>();
  private systems: System[] = [];

  createEntity(): Entity {
    const e = this.nextEntity++;
    this.alive.add(e);
    return e;
  }

  destroyEntity(e: Entity): void {
    this.alive.delete(e);
    for (const store of this.stores.values()) store.delete(e);
  }

  isAlive(e: Entity): boolean {
    return this.alive.has(e);
  }

  add<T>(e: Entity, key: ComponentKey<T>, value: T): void {
    if (!this.alive.has(e)) throw new Error(`add(): entity ${e} is not alive`);
    let store = this.stores.get(key.id);
    if (!store) {
      store = new Map();
      this.stores.set(key.id, store);
    }
    store.set(e, value);
  }

  get<T>(e: Entity, key: ComponentKey<T>): T | undefined {
    return this.stores.get(key.id)?.get(e) as T | undefined;
  }

  remove<T>(e: Entity, key: ComponentKey<T>): void {
    this.stores.get(key.id)?.delete(e);
  }

  /** Entities that have every listed component, in creation order. */
  query(...keys: ComponentKey<unknown>[]): Entity[] {
    const [first, ...rest] = keys;
    if (!first) return [...this.alive];
    const base = this.stores.get(first.id);
    if (!base) return [];
    const out: Entity[] = [];
    for (const e of base.keys()) {
      if (rest.every((k) => this.stores.get(k.id)?.has(e))) out.push(e);
    }
    return out.sort((a, b) => a - b);
  }

  addSystem(system: System): void {
    if (this.systems.some((s) => s.name === system.name)) {
      throw new Error(`addSystem(): duplicate system "${system.name}"`);
    }
    this.systems.push(system);
    /* Stable sort by phase keeps registration order within one phase. */
    this.systems = this.systems
      .map((s, i) => ({ s, i }))
      .sort((a, b) => SYSTEM_ORDER.indexOf(a.s.phase) - SYSTEM_ORDER.indexOf(b.s.phase) || a.i - b.i)
      .map(({ s }) => s);
  }

  systemNames(): string[] {
    return this.systems.map((s) => s.name);
  }

  /** Runs simulation phases `steps` times at the fixed step, then 'render' once. */
  frame(steps: number, fixedDt: number, frameDt: number): void {
    for (let i = 0; i < steps; i++) {
      for (const s of this.systems) if (s.phase !== 'render') s.update(this, fixedDt);
    }
    for (const s of this.systems) if (s.phase === 'render') s.update(this, frameDt);
  }
}
