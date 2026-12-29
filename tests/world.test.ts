import { describe, expect, it } from 'vitest';
import { CAR, FIGURES, LAMPS, PLACE } from '../src/config';
import { damp } from '../src/rng';
import { FENCES, Land, canalMid, roadHeading, roadX } from '../src/world/land';
import { Drifts } from '../src/world/drifts';
import { Player } from '../src/game/player';
import type { Input } from '../src/input';
import { Level } from '../src/world/level';
import { Paths } from '../src/world/paths';
import { Solids } from '../src/world/solids';
import { fresh, goalOf, type State } from '../src/game/state';
const land = new Land();
describe('the ground', () => {
  it('is level where buildings stand and lies under their floors', () => {
    for (const [x, z] of [PLACE.hut, PLACE.shed, PLACE.lift])
      for (const dx of [-2, 0, 2])
        for (const dz of [-1.5, 0, 1.5]) {
          const h = land.height(x + dx, z + dz);
          expect(h).toBeLessThan(-0.05);
          expect(h).toBeGreaterThan(-0.3);
        }
  });
  it('has a canal with sheer walls from fence to fence', () => {
    for (let x = -40; x <= 46; x += 2) {
      const m = canalMid(x);
      expect(land.height(x, m)).toBeLessThan(land.height(x, m - 5) - 3.4);
      for (const s of [-1, 1]) {
        let steep = 0;
        for (let d = 1; d < 4; d += 0.1) steep = Math.max(steep, Math.hypot(...land.slope(x, m + s * d)));
        expect(steep, `${x}`).toBeGreaterThan(2.4);
      }
    }
  });
  it('gives the car a smooth road', () => {
    let g = 0;
    for (let z = CAR.stopZ; z < CAR.start[1]; z += 1)
      g = Math.max(g, Math.abs(land.height(roadX(z), z) - land.height(roadX(z + 1), z + 1)));
    expect(g).toBeLessThan(0.32);
  });
  it('knows which way the road goes', () => {
    for (let z = 40; z < 280; z += 20) {
      const h = roadHeading(z);
      expect(roadX(z) - Math.sin(h) * 2).toBeCloseTo(roadX(z - 2 * Math.cos(h)), 0);
    }
  });
});
/** Maren in the bare grounds: land, fences, nothing else. */
function walker(x: number, z: number, yaw: number): { p: Player; go: (sec: number, turn?: number, run?: boolean) => void } {
  const solids = new Solids();
  for (const f of FENCES) solids.add(f[0], f[1], f[2], f[3], 0, f[4], f[5], 'thin');
  const drifts = new Drifts();
  drifts.depth = 0.04;
  const level = {
      land,
      solids,
      drifts,
      weather: { storm: 0, gust: 0, dir: { x: 1, y: 0 } },
      prints: { add: () => undefined },
      roofed: () => false,
      floor: (a: number, b: number) => land.height(a, b),
      y: (a: number, b: number) => land.height(a, b),
      wade: Level.prototype.wade,
      surface: Level.prototype.surface,
      pit: Level.prototype.pit,
    } as unknown as Level,
    p = new Player(level);
  p.put(x, z, yaw);
  return {
    p,
    go: (sec, turn = 0, run = true) => {
      const held = new Set(run ? ['run'] : []),
        I = { moveX: 0, moveY: 1, held } as unknown as Input;
      for (let t = 0; t < sec; t += 1 / 60) {
        p.stamina = 1;
        p.yaw += turn / 60;
        p.move(1 / 60, I, 1, false);
      }
    },
  };
}
describe('the canal', () => {
  it('lets nobody climb out, wherever and however they try', () => {
    for (let x = -33; x <= 33; x += 3)
      for (let k = 0; k < 12; k++) {
        const w = walker(x, canalMid(x), (k / 12) * 6.283);
        w.go(3.5, k % 3 === 1 ? 0.5 : k % 3 === 2 ? -0.5 : 0);
        expect(
          w.p.trapped,
          `from ${x}, way ${k}, got to ${w.p.pos.x.toFixed(1)} ${w.p.pos.y.toFixed(1)} ${w.p.pos.z.toFixed(1)}`,
        ).toBe(true);
        expect(Math.abs(w.p.pos.x)).toBeLessThan(34);
      }
  });
  it('cannot be crossed or walked around from the south', () => {
    for (let x = -32; x <= 32; x += 2) {
      const w = walker(x, -17, 0);
      w.go(6);
      expect(w.p.trapped, `${x}`).toBe(true);
    }
    for (const s of [-1, 1]) {
      const w = walker(s * 30, -12, (-s * Math.PI) / 2);
      w.go(4);
      w.p.yaw = 0;
      w.go(5);
      expect(w.p.pos.z).toBeGreaterThan(-28);
    }
  });
});
describe('the edge of the world', () => {
  it('is deep snow that stops her, and lets her back', () => {
    for (const [x, z, yaw] of [
      [-30, 12, Math.PI / 2],
      [30, 12, -Math.PI / 2],
      [0, 50, Math.PI],
    ] as const) {
      const w = walker(x, z, yaw);
      w.go(20);
      const d = Math.hypot(w.p.pos.x - x, w.p.pos.z - z);
      expect(d).toBeLessThan(26);
      w.p.yaw += Math.PI;
      const a = w.p.pos.clone();
      w.go(3);
      expect(w.p.pos.distanceTo(a)).toBeGreaterThan(4);
    }
  });
});
describe('snow', () => {
  it('is trodden down by feet and filled again by a storm', () => {
    const d = new Drifts();
    d.depth = 0.2;
    for (let i = 0; i < 4; i++) d.tread(5, 5, 0.34, 0.45);
    const path = d.loose(5, 5);
    expect(path).toBeLessThan(d.loose(9, 9) * 0.4);
    for (let t = 0; t < 45; t += 0.05) d.update(0.05, 0.0044);
    expect(d.trodden(5, 5)).toBe(0);
    expect(d.depth).toBeGreaterThan(0.3);
  });
});
describe('solid things', () => {
  it('push a person out of a turned box', () => {
    const s = new Solids();
    s.add(0, 0, 2, 0.5, 0.6, 0, 2);
    const p = { x: 0.2, z: 0.1 };
    s.push(p, 0.3, 0.4, 1.7);
    expect(s.blocked(p.x, p.z, 0.28, 0.4, 1.7)).toBe(false);
  });
  it('block the view, unless switched off', () => {
    const s = new Solids(),
      b = s.add(0, 0, 1, 0.2, 0, 0, 2);
    expect(s.clear(0, 1, 3, 0, 1, -3)).toBe(false);
    expect(s.clear(0, 3, 3, 0, 3, -3)).toBe(true);
    b.on = false;
    expect(s.clear(0, 1, 3, 0, 1, -3)).toBe(true);
  });
});
describe('paths', () => {
  it('cross the gap only where there is a bridge', () => {
    const s = new Solids(),
      deck = s.add(PLACE.bridge[0], PLACE.bridge[1], 1, 3.6, 0, -0.2, 0.1);
    deck.on = false;
    const p = new Paths(land, s);
    expect(p.find(6, -16, 6, -32)).toBeNull();
    expect(p.find(-30, -16, -30, -32)).toBeNull();
    deck.on = true;
    p.rebuild();
    expect(p.find(6, -16, 6, -32)).not.toBeNull();
  });
  it('reach every place the player has to go', () => {
    const p = new Paths(land, new Solids());
    for (const [x, z] of [
      PLACE.brazier,
      [PLACE.shed[0], PLACE.shed[1] + 4],
      ...FIGURES,
      ...LAMPS.filter((l) => l[1] < -26),
      [0, -66],
    ] as [number, number][])
      expect(p.find(6, -30, x, z), `${x},${z}`).not.toBeNull();
  });
});
describe('the game', () => {
  it('always has exactly one next goal, in order', () => {
    const s: State = fresh(0),
      seen = [goalOf(s).place];
    for (const k of ['arrived', 'camera', 'wall', 'bridge', 'box', 'man', 'fuse', 'placed', 'power', 'met', 'chosen'] as const) {
      s[k] = true;
      seen.push(goalOf(s).place);
    }
    expect(new Set(seen).size).toBe(12);
  });
  it('moves the same at 60 and 144 frames a second', () => {
    let a = 0,
      b = 0;
    for (let i = 0; i < 60; i++) a = damp(a, 1, 5, 1 / 60);
    for (let i = 0; i < 144; i++) b = damp(b, 1, 5, 1 / 144);
    expect(a).toBeCloseTo(b, 6);
  });
});
describe('a line of light', () => {
  it('stops at a thin wall, at any distance and angle', () => {
    const s = new Solids();
    s.add(0, 3, 4, 0.05, 0.3, 0, 3);
    for (let k = 0; k < 40; k++) {
      const a = (k - 20) * 0.02,
        d = s.reach({ x: 0, y: 1.6, z: k * 0.05 }, { x: Math.sin(a), y: 0, z: Math.cos(a) }, 14);
      expect(d).toBeLessThan(4);
      expect(d).toBeGreaterThan(0.5);
    }
    expect(s.reach({ x: 0, y: 1.6, z: 0 }, { x: 0, y: 0, z: -1 }, 14)).toBe(14);
  });
});
describe('the way of a monster', () => {
  const flat = { height: () => 0, slope: () => [0, 0] as const },
    net = { x0: -13, z0: -47, w: 105, h: 201, cell: 0.25, r: 0.29, tall: 1.9 };
  it('goes through a door, and says quickly when there is none', () => {
    const s = new Solids();
    s.add(0, -20, 0.1, 30, 0, 0, 3);
    const shut = new Paths(flat, s, net);
    const t = performance.now();
    for (let i = 0; i < 20; i++) expect(shut.find(-6, -10 - i, 6, -20)).toBeNull();
    expect((performance.now() - t) / 20).toBeLessThan(40);
    const d = new Solids();
    d.add(0, -34, 0.1, 13.5, 0, 0, 3);
    d.add(0, -5.5, 0.1, 14, 0, 0, 3);
    const open = new Paths(flat, d, net),
      w = open.find(-6, -10, 6, -30);
    expect(w).not.toBeNull();
    expect(w!.some(([x, z]) => Math.abs(x) < 0.4 && z < -19.4 && z > -20.6)).toBe(true);
  });
});
