/* Level 1 beat order (§13): drive, arrival, the hut and keycard, Tess and Choice 1 (by hand,
   by pack, or by walking away after one warning), the towers and the desktop radio offer,
   the first Walker at nightfall, and the facility door. */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { compileInk } from '../tools/lib/vite-ink.mjs';
import { StoryBridge } from '../src/story/bridge';
import { GateBeats, type BeatAction } from '../src/levels/gate-beats';
import { DUSK_TO_NIGHT_S, GATE_BEATS as B, RIDGE_LAYOUT as L, TALLY_DELTAS } from '../src/core/tuning';

const compiled = compileInk(readFileSync('src/story/level1.ink', 'utf8'));
const hut = { x: L.guardHut.x, z: L.guardHut.z };
const tessSpot = { x: B.tessAt[0], z: B.tessAt[1] - 3 };

function setup(): { s: StoryBridge; g: GateBeats; acts: BeatAction[] } {
  const s = new StoryBridge(compiled);
  const acts: BeatAction[] = [];
  const g = new GateBeats(s, (a) => acts.push(a));
  return { s, g, acts };
}
const types = (a: BeatAction[]): string[] => a.map((x) => x.type);

function toTess(g: GateBeats): void {
  g.arrive();
  g.tick(0.1, hut, 0);
  g.use('dead-radio');
  g.use('keycard');
  g.tick(0.1, { x: hut.x, z: hut.z + 8 }, 0);
  g.tick(0.1, tessSpot, 0);
}

describe('Level 1 beats', () => {
  it('arrival speaks, saves and lets Maren out of the car', () => {
    const { g, acts } = setup();
    g.arrive();
    expect(types(acts)).toEqual(['lines', 'save', 'leaveCar']);
    expect(g.beat).toBe('arrived');
  });

  it('the hut is a save point; the keycard is under the dead radio', () => {
    const { s, g, acts } = setup();
    g.arrive();
    g.tick(0.1, hut, 0);
    expect(acts).toContainEqual({ type: 'save', checkpoint: 'guard_hut' });
    g.use('keycard'); // still under the radio
    expect(s.get('has_keycard')).toBe(false);
    g.use('dead-radio');
    expect(acts.at(-1)).toEqual({ type: 'revealKeycard' });
    g.use('keycard');
    expect(s.get('has_keycard')).toBe(true);
  });

  it('the door stays locked until the keycard and Choice 1', () => {
    const { g, acts } = setup();
    g.arrive();
    g.use('door');
    expect(acts.at(-1)?.type).toBe('doorLocked');
  });

  for (const [use, outcome] of [['tess-hand', 'help'], ['tess-pack', 'take']] as const) {
    it(`Choice 1 by ${use} is ${outcome}`, () => {
      const { s, g, acts } = setup();
      toTess(g);
      expect(types(acts)).toContain('placeTess');
      expect(g.beat).toBe('tess');
      g.use(use);
      expect(acts).toContainEqual({ type: 'tessOutcome', outcome });
      expect(s.get('tally')).toBe(TALLY_DELTAS.tess[outcome]);
      expect(g.beat).toBe('ridge');
    });
  }

  it('walking away warns once, then is Leave', () => {
    const { s, g, acts } = setup();
    toTess(g);
    g.tick(0.1, { x: B.tessAt[0], z: B.tessAt[1] - (B.tessWarnBeyondM + 1) }, 0);
    const warns = acts.filter((a) => a.type === 'lines' && a.lines[0]?.id === 'tw-1');
    expect(warns).toHaveLength(1);
    expect(s.get('tess_left')).toBe(false);
    g.tick(0.1, { x: B.tessAt[0], z: B.tessAt[1] - (B.tessLeaveBeyondM + 1) }, 0);
    expect(s.get('tess_left')).toBe(true);
    expect(acts).toContainEqual({ type: 'tessOutcome', outcome: 'leave' });
  });

  it('four towers complete the signal and offer the desktop radio once', () => {
    const { s, g, acts } = setup();
    toTess(g);
    g.use('tess-hand');
    for (const n of [1, 2, 3, 4] as const) g.use(`tower-${n}`);
    g.use('tower-4');
    expect(s.get('signal_complete')).toBe(true);
    expect(acts.filter((a) => a.type === 'offerPip')).toHaveLength(1);
    expect(acts.filter((a) => a.type === 'towerRepaired')).toHaveLength(4);
  });

  it('the first Walker comes once, at nightfall, not before', () => {
    const { g, acts } = setup();
    g.arrive();
    for (let t = 0; t < DUSK_TO_NIGHT_S * 0.8; t += 1) g.tick(1, { x: 0, z: -240 }, t / DUSK_TO_NIGHT_S);
    expect(types(acts)).not.toContain('firstWalker');
    for (let t = 0; t < DUSK_TO_NIGHT_S; t += 1) g.tick(1, { x: 0, z: -240 }, 1);
    expect(acts.filter((a) => a.type === 'firstWalker')).toHaveLength(1);
  });

  it('the door, after Choice 1, speaks the §13 line and ends Level 1', () => {
    const { g, acts } = setup();
    toTess(g);
    g.use('tess-pack');
    g.use('door');
    const last = acts.slice(-3);
    expect(last[0]?.type === 'lines' && last[0].lines[0]?.text).toBe('The facility is dark... and something is wrong with the air.');
    expect(last.map((a) => a.type)).toEqual(['lines', 'save', 'end']);
    expect(g.beat).toBe('done');
  });
});
