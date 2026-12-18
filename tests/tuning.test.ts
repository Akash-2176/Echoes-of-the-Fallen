import { describe, expect, it } from 'vitest';
import * as T from '../src/core/tuning';

describe('tuning (sections 11 and 15)', () => {
  it('kindness tally spans exactly -7 to +7', () => {
    const groups = Object.values(T.TALLY_DELTAS).map((g) => Object.values(g) as number[]);
    const min = groups.reduce((s, g) => s + Math.min(...g), 0);
    const max = groups.reduce((s, g) => s + Math.max(...g), 0);
    expect([min, max]).toEqual([T.TALLY_MIN, T.TALLY_MAX]);
    expect([min, max]).toEqual([-7, 7]);
  });

  it('has the section 11 choice values', () => {
    expect(T.TALLY_DELTAS).toEqual({
      tess: { help: 2, leave: 0, take: -2 },
      cell: { release: 2, walk: 0, purge: -2 },
      father: { listen: 1, banish: 0, absorb: -1 },
      conduit: { volunteer: 2, sabotage: 1, force: -2 },
    });
  });

  it('uses the consent defaults from section 9 (the haunted tab needs no consent, so it starts on)', () => {
    expect(T.CONSENT_DEFAULTS).toEqual({
      headphones: true, immersion: true, haptics: true, controllerLight: false, blink: false, microphone: false, hauntedTab: true,
    });
  });

  it('keeps the flashlight drain consistent with "1 point every 10 s"', () => {
    expect(T.FLASHLIGHT_DRAIN_PER_S * 10).toBeCloseTo(1);
  });
});
