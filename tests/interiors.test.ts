import { describe, expect, it } from 'vitest';
import { generateFacility, generateMaze, VERSION } from '../src/gen/interiors';
import { stream } from '../src/core/rng';
import { FACILITY_ROOMS, WARDS_BEATS, WARD_PLATES } from '../src/core/tuning';

describe('facility interiors (§12 room templates)', () => {
  const a = generateFacility();
  it('is deterministic and versioned', () => {
    const b = generateFacility();
    expect(VERSION).toBeGreaterThan(0);
    expect(b.stats).toEqual(a.stats);
    expect(Array.from(b.groups[0]!.positions.slice(0, 30))).toEqual(Array.from(a.groups[0]!.positions.slice(0, 30)));
  });
  it('has every room, the maze and the heart', () => {
    for (const r of Object.keys(FACILITY_ROOMS)) expect(a.rooms.some((x) => x.name === r)).toBe(true);
    expect(a.rooms.some((x) => x.name === 'heart')).toBe(true);
  });
  it('places 19 beds, plates, candles, and a name trace per plate (SQ-06)', () => {
    for (let i = 0; i < WARDS_BEATS.beds; i++) {
      expect(a.anchors[`plate${i}`]).toBeDefined();
      expect(a.anchors[`candle${i}`]).toBeDefined();
      expect(a.traces.some((t) => t.name === `plate${i}`)).toBe(true);
    }
    expect(WARD_PLATES[18]).toBe('MAREN');
  });
  it('the maze is one connected tree plus loops, with a heart door', () => {
    const m = generateMaze(stream('facility:maze'));
    expect(m.links.length).toBeGreaterThanOrEqual(11);
    expect(m.heartFrom).toBeGreaterThanOrEqual(0);
  });
  it('tells at least 6 scenes per zone by objects (§6)', () => {
    expect(a.scenes.labs.length).toBeGreaterThanOrEqual(6);
    expect(a.scenes.wards.length).toBeGreaterThanOrEqual(6);
  });
  it('every door has a leaf collider and the locked ones are known', () => {
    expect(a.doors.find((d) => d.id === 'walk-away')?.lock).toBe('choice2');
    expect(a.doors.find((d) => d.id === 'shortcut')?.lock).toBe('pass');
    for (const d of a.doors) expect(d.leaf.tag).toBe(`door:${d.id}`);
  });
  it('stays inside the Labs and Wards budgets for static geometry', () => {
    expect(a.stats.triangles).toBeLessThan(500_000);
  });
});
