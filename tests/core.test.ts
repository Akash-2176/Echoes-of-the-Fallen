import { describe, expect, it } from 'vitest';
import { SYSTEM_ORDER, World, defineComponent, type System } from '../src/core/ecs';
import { EventBus } from '../src/core/events';
import { FixedClock } from '../src/core/time';

describe('EventBus', () => {
  it('delivers typed payloads in order and unsubscribes', () => {
    const bus = new EventBus();
    const seen: string[] = [];
    const off = bus.on('save:written', (p) => seen.push(`a:${p.slot}`));
    bus.on('save:written', (p) => seen.push(`b:${p.slot}`));
    bus.emit('save:written', { slot: 'auto' });
    off();
    bus.emit('save:written', { slot: 'two' });
    expect(seen).toEqual(['a:auto', 'b:auto', 'b:two']);
    expect(bus.listenerCount('save:written')).toBe(1);
  });

  it('keeps delivering when one handler throws', () => {
    const bus = new EventBus();
    let reached = false;
    const original = console.error;
    console.error = () => {};
    bus.on('input:escape', () => { throw new Error('boom'); });
    bus.on('input:escape', () => { reached = true; });
    bus.emit('input:escape', {});
    console.error = original;
    expect(reached).toBe(true);
  });
});

describe('World (ECS)', () => {
  it('runs systems in the section 10 order regardless of registration order', () => {
    const world = new World();
    const log: string[] = [];
    const mk = (phase: System['phase']): System => ({ name: phase, phase, update: () => { log.push(phase); } });
    for (const p of [...SYSTEM_ORDER].reverse()) world.addSystem(mk(p));
    expect(world.systemNames()).toEqual([...SYSTEM_ORDER]);
    world.frame(2, 1 / 60, 1 / 30);
    const sim = SYSTEM_ORDER.filter((p) => p !== 'render');
    expect(log).toEqual([...sim, ...sim, 'render']);
  });

  it('rejects duplicate system names', () => {
    const world = new World();
    const s: System = { name: 'x', phase: 'ai', update: () => {} };
    world.addSystem(s);
    expect(() => world.addSystem(s)).toThrow(/duplicate/);
  });

  it('queries entities by component and cleans up on destroy', () => {
    const world = new World();
    const Pos = defineComponent<{ x: number }>('pos');
    const Lit = defineComponent<boolean>('lit');
    const a = world.createEntity();
    const b = world.createEntity();
    world.add(a, Pos, { x: 1 });
    world.add(b, Pos, { x: 2 });
    world.add(b, Lit, true);
    expect(world.query(Pos)).toEqual([a, b]);
    expect(world.query(Pos, Lit)).toEqual([b]);
    expect(world.get(b, Pos)).toEqual({ x: 2 });
    world.destroyEntity(b);
    expect(world.query(Pos)).toEqual([a]);
    expect(() => world.add(b, Lit, false)).toThrow(/not alive/);
  });
});

describe('FixedClock', () => {
  it('turns frame time into whole fixed steps and carries the remainder', () => {
    const c = new FixedClock(1 / 60, 0.25);
    expect(c.tick(1000).steps).toBe(0);
    expect(c.tick(1000 + 1000 / 60 + 0.01).steps).toBe(1);
    const t = c.tick(1000 + 1000 / 60 + 0.01 + 50);
    expect(t.steps).toBe(3);
    expect(t.alpha).toBeGreaterThanOrEqual(0);
    expect(t.alpha).toBeLessThan(1);
  });

  it('clamps a long stall to the maximum frame', () => {
    const c = new FixedClock(1 / 60, 0.25);
    c.tick(0);
    const t = c.tick(10_000);
    expect(t.frameDt).toBe(0.25);
    expect(t.steps).toBe(15);
  });
});
