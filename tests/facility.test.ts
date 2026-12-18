/* Levels 2 and 3 (§13): the Labs and Wards beats driven through the real facility.ink, Choice 2
   and Choice 3 each setting their own outcome and tally; Resolve (§11), the Flesh Mold states
   (§8), the wraith tell (§7) and the haunted tab's off switch (§9). */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { compileInk } from '../tools/lib/vite-ink.mjs';
import { StoryBridge } from '../src/story/bridge';
import { LabsBeats, type LabsAction } from '../src/levels/labs';
import { WardsBeats, type WardsAction } from '../src/levels/wards';
import { resolveRate } from '../src/systems/resolve';
import { moldNext } from '../src/systems/ai/molds';
import { applyTell } from '../src/audio/wraith-voice';
import { speakerLine } from '../src/audio/voices';
import { HauntedTab } from '../src/systems/immersion/haunted-tab';
import {
  LABS_BEATS as LB, MOLD, MOLD_BREATH_RADIUS_M, MOLD_LUNGE_RADIUS_M, MOLD_RESET_S, RESOLVE_DRAIN_CAP_PER_S, RESOLVE_DRAIN_RADIUS_M,
  RESOLVE_RECOVER_LIT_PER_S, RESOLVE_RECOVER_TESS_PER_S, WARDS_BEATS as WB, WRAITH_TELL_CENTS_FLAT,
} from '../src/core/tuning';

const compiled = compileInk(readFileSync('src/story/facility.ink', 'utf8'));

function labs(): { s: StoryBridge; b: LabsBeats; acts: LabsAction[] } {
  const s = new StoryBridge(compiled);
  const acts: LabsAction[] = [];
  return { s, b: new LabsBeats(s, (a) => acts.push(a)), acts };
}
function wards(s: StoryBridge): { b: WardsBeats; acts: WardsAction[] } {
  const acts: WardsAction[] = [];
  return { b: new WardsBeats(s, (a) => acts.push(a)), acts };
}
const types = (a: Array<{ type: string }>): string[] => a.map((x) => x.type);

function toChoice(): ReturnType<typeof labs> {
  const L = labs();
  L.b.arrive();
  L.b.enterRoom('breaker');
  for (const h of L.b.order) L.b.use(`handle${h}` as never);
  L.b.enterRoom('containment');
  L.b.seeFigure();
  return L;
}

describe('facility story', () => {
  it('every line carries id, who and via, and ids are unique', () => {
    const lines = readFileSync('src/story/facility.ink', 'utf8').split('\n').filter((l) => /#id:/.test(l) && !l.trim().startsWith('//'));
    const ids = lines.map((l) => /#id:(\S+)/.exec(l)?.[1]);
    expect(lines.length).toBeGreaterThan(40);
    expect(new Set(ids).size).toBe(ids.length);
    for (const l of lines) { expect(l).toMatch(/#who:\w+/); expect(l).toMatch(/#via:(radio|person|page|tape|intercom)/); }
  });
});

describe('Labs beats (§13 Level 2)', () => {
  it('the breakers come on only in the logged order; a wrong pull resets them', () => {
    const { s, b, acts } = labs();
    b.arrive();
    expect(acts[0]?.type).toBe('lines');
    const wrong = [0, 1, 2].find((h) => h !== b.order[0])!;
    b.use(`handle${wrong}` as never);
    expect(b.powered).toBe(false);
    expect(s.get('power_on')).toBe(false);
    for (const h of b.order) b.use(`handle${h}` as never);
    expect(b.powered).toBe(true);
    expect(s.get('power_on')).toBe(true);
    expect(types(acts)).toContain('power');
  });

  it('the lift goes up only with the power on', () => {
    const { b, acts } = labs();
    b.use('lift');
    expect(types(acts)).not.toContain('toRidge');
    for (const h of b.order) b.use(`handle${h}` as never);
    b.use('lift');
    expect(types(acts)).toContain('toRidge');
  });

  it('the figure speaks once, then Choice 2 opens; each option sets its outcome', () => {
    const flags = { release: 'cell_released', walk: 'cell_walked', purge: 'cell_purged' } as const;
    const tallies = new Set<number>();
    for (const [o, use] of [['release', 'valve'], ['walk', 'walk-away'], ['purge', 'lever']] as const) {
      const { s, b, acts } = toChoice();
      expect(types(acts)).toContain('cellSpeaks');
      b.use(use);
      expect(s.get(flags[o])).toBe(true);
      for (const other of Object.values(flags)) if (other !== flags[o]) expect(s.get(other)).toBe(false);
      expect(acts.find((a) => a.type === 'cellOutcome')).toEqual({ type: 'cellOutcome', outcome: o });
      expect(b.choiceMade).toBe(true);
      b.enterRoom('stair');
      expect(types(acts)).toContain('enterWards');
      tallies.add(s.get<number>('tally'));
    }
    expect(tallies.size).toBeGreaterThan(1);
  });

  it('the choice cannot be taken twice', () => {
    const { s, b } = toChoice();
    b.use('valve');
    b.use('lever');
    expect(s.get('cell_released')).toBe(true);
    expect(s.get('cell_purged')).toBe(false);
  });

  it("Helen's five pages set helen_read", () => {
    const { s, b } = labs();
    for (const n of [1, 2, 3, 4, 5]) b.use(`page${n}` as never);
    expect(s.get('helen_read')).toBe(true);
  });
});

describe('Wards beats (§13 Level 3)', () => {
  function inWards(): { s: StoryBridge; b: WardsBeats; acts: WardsAction[] } {
    const L = toChoice();
    L.b.use('valve');
    const W = wards(L.s);
    W.b.arrive();
    return { s: L.s, ...W };
  }

  it('arriving turns Resolve on and teaches it', () => {
    const { s, acts } = inWards();
    expect(types(acts)).toContain('resolveOn');
    expect(types(acts)).toContain('teach');
    expect(s.get('wards_entered')).toBe(true);
  });

  it('the census completes when every plate is photographed', () => {
    const { s, b } = inWards();
    for (let i = 0; i < WB.plates; i++) b.photo([`plate${i}`]);
    expect(s.get('census_done')).toBe(true);
  });

  it('Choice 3: listen, banish (photograph) and absorb each set their outcome and open the office', () => {
    const flag = { listen: 'wraith_listened', banish: 'wraith_banished', absorb: 'wraith_absorbed' } as const;
    for (const o of ['listen', 'banish', 'absorb'] as const) {
      const { s, b, acts } = inWards();
      b.enterRoom('heart');
      expect(types(acts)).toContain('fatherStart');
      if (o === 'listen') b.use('heartChair');
      if (o === 'absorb') b.use('fatherHand');
      if (o === 'banish') b.photo(['father']);
      expect(s.get(flag[o])).toBe(true);
      expect(acts.find((a) => a.type === 'fatherOutcome')).toEqual({ type: 'fatherOutcome', outcome: o });
      expect(b.fatherDone).toBe(true);
    }
  });

  it('Carl gets up only after the father, and the core lift ends the build', () => {
    const { s, b, acts } = inWards();
    b.use('carl');
    expect(s.get('carl_freed')).toBe(false);
    b.enterRoom('heart');
    b.use('heartChair');
    b.enterRoom('vorneOffice');
    b.use('carl');
    expect(s.get('carl_freed')).toBe(true);
    b.use('core-lift');
    expect(types(acts)).toContain('end');
    expect(s.get('wards_done')).toBe(true);
  });

  it('whispers come from the hall sources at the tuned interval', () => {
    const { b, acts } = inWards();
    b.enterRoom('wardHall');
    for (let t = 0; t < WB.whisperEveryS[1] * 3; t += 0.5) b.tick(0.5, true);
    const w = acts.filter((a) => a.type === 'whisper');
    expect(w.length).toBeGreaterThanOrEqual(2);
    for (const a of w) if (a.type === 'whisper') expect(a.source).toBeLessThan(WB.whisperSources);
  });
});

describe('Resolve (§11)', () => {
  it('drains near Echo voices, capped, and recovers in light or near Tess', () => {
    expect(resolveRate({ voiceDistances: [], inLitRoom: true, tessDistance: null })).toBeCloseTo(RESOLVE_RECOVER_LIT_PER_S);
    expect(resolveRate({ voiceDistances: [], inLitRoom: false, tessDistance: 1 })).toBeCloseTo(RESOLVE_RECOVER_TESS_PER_S);
    expect(resolveRate({ voiceDistances: [0.1], inLitRoom: true, tessDistance: null })).toBeLessThan(0);
    expect(resolveRate({ voiceDistances: [0.1, 0.1, 0.1, 0.1, 0.1, 0.1], inLitRoom: false, tessDistance: null })).toBeGreaterThanOrEqual(-RESOLVE_DRAIN_CAP_PER_S - 1e-9);
    expect(resolveRate({ voiceDistances: [RESOLVE_DRAIN_RADIUS_M + 1], inLitRoom: false, tessDistance: null })).toBe(0);
  });
});

describe('Flesh Molds (§8)', () => {
  it('disguised -> breathing -> lunge -> recover -> disguised, with a reset delay', () => {
    expect(moldNext('disguised', MOLD_BREATH_RADIUS_M - 0.1, 0, MOLD_RESET_S)).toBe('breathing');
    expect(moldNext('disguised', MOLD_BREATH_RADIUS_M - 0.1, 0, 0)).toBe('disguised');
    expect(moldNext('breathing', MOLD_LUNGE_RADIUS_M - 0.1, 0, 0)).toBe('lunge');
    expect(moldNext('breathing', MOLD_BREATH_RADIUS_M + 0.1, 0, 0)).toBe('disguised');
    expect(moldNext('lunge', 0, MOLD.lungeS, 0)).toBe('recover');
    expect(moldNext('recover', 0, MOLD.recoverS, 0)).toBe('disguised');
  });
});

describe('the wraith tell (§7)', () => {
  it('flattens one word per phrase by the tuned cents, never the last', () => {
    const r = speakerLine('tess', 'Maren, come back, I am right here with you.');
    const flattened = applyTell(r.speech);
    expect(flattened.length).toBeGreaterThan(0);
    expect(flattened).not.toContain(r.speech.words.length - 1);
    expect(WRAITH_TELL_CENTS_FLAT).toBeGreaterThan(0);
  });
});

describe('the haunted tab (§9 feature 2)', () => {
  function fakeDocument(): { doc: Record<string, unknown>; fire: (state: 'hidden' | 'visible') => void } {
    const listeners: Array<() => void> = [];
    const head = { appendChild: (): void => undefined };
    const doc: Record<string, unknown> = {
      title: 'Echoes of the Fallen', visibilityState: 'visible', head,
      addEventListener: (_: string, f: () => void) => listeners.push(f), removeEventListener: (): void => undefined,
      querySelector: (): null => null, createElement: () => ({ rel: '', href: '', getContext: (): null => null, remove: (): void => undefined }),
    };
    return { doc, fire: (state) => { doc.visibilityState = state; for (const f of listeners) f(); } };
  }

  it('changes the title only while hidden, restores it, and does nothing when switched off', () => {
    const { doc, fire } = fakeDocument();
    (globalThis as { document?: unknown }).document = doc;
    const returns: number[] = [];
    const tab = new HauntedTab(true, (s) => returns.push(s));
    fire('hidden');
    expect(doc.title).not.toBe('Echoes of the Fallen');
    expect(tab.hauntings).toBe(1);
    fire('visible');
    expect(doc.title).toBe('Echoes of the Fallen');
    tab.setEnabled(false);
    fire('hidden');
    expect(doc.title).toBe('Echoes of the Fallen');
    expect(tab.hauntings).toBe(1);
    tab.dispose();
    delete (globalThis as { document?: unknown }).document;
  });
});

void LB;

describe("Carl's voice markup (§14)", () => {
  it('reaches the voice through Ink, and never the subtitle', async () => {
    const { formatSubtitle } = await import('../src/systems/hud');
    const s = new StoryBridge(compiled);
    const line = s.run('wards.office').lines.find((l) => l.id === 'co-1')!;
    expect(line.text).toContain('re{1}al');
    expect(formatSubtitle(line).text).toBe('Are you... real? We are all real, down here.');
  });
});
