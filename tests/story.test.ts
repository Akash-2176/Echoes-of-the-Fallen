/* Level 1 story (§13, §14): every line has an id, a speaker and a world source; Choice 1 moves
   the tally by exactly the §11 weights; the broadcast gains its fifth line only after SQ-02;
   and story state round-trips through a save. */
import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { compileInk } from '../tools/lib/vite-ink.mjs';
import { StoryBridge } from '../src/story/bridge';
import { newGameSave } from '../src/systems/save';
import { TALLY_DELTAS } from '../src/core/tuning';

const compiled = compileInk(readFileSync('src/story/level1.ink', 'utf8'), 'level1.ink');
const fresh = (): StoryBridge => new StoryBridge(compiled);

describe('Level 1 Ink', () => {
  it('compiles without warnings and starts silent', () => {
    expect(compiled.warnings).toEqual([]);
    const s = fresh();
    expect(s.get('level')).toBe('gate');
    expect(s.openChoices()).toEqual([]);
  });

  it('loops Vorne\'s four-line warning on the radio', () => {
    const step = fresh().run('gate.broadcast');
    expect(step.lines.map((l) => l.id)).toEqual(['bc-1', 'bc-2', 'bc-3', 'bc-4']);
    expect(step.lines.every((l) => l.who === 'vorne' && l.via === 'radio')).toBe(true);
    expect(step.lines[2]?.text).toBe('They remember us.');
  });

  it('names the date on another station (D-01)', () => {
    const step = fresh().run('gate.presenter');
    expect(step.lines[0]?.text).toContain('October, twenty twenty-six');
    expect(step.lines[0]?.via).toBe('radio');
  });

  for (const option of ['help', 'take', 'leave'] as const) {
    it(`Choice 1 "${option}" sets its flag and moves the tally by ${TALLY_DELTAS.tess[option]}`, () => {
      const s = fresh();
      const meet = s.run('gate.tess_meet');
      expect(meet.lines.length).toBeGreaterThan(0);
      expect(meet.choices.sort()).toEqual(['help', 'leave', 'take']);
      const after = s.choose(option);
      expect(after.lines.length).toBeGreaterThan(0);
      expect(after.lines.every((l) => l.who === 'tess')).toBe(true);
      expect(s.get('tally')).toBe(TALLY_DELTAS.tess[option]);
      const flags = s.flags();
      expect([flags['tess_helped'], flags['tess_taken'], flags['tess_left']]).toEqual([option === 'help', option === 'take', option === 'leave']);
      expect(s.get('checkpoint')).toBe('tess');
      expect(s.openChoices()).toEqual([]);
    });
  }

  it('an open choice survives other stitches running (the radio loop, the hut)', () => {
    const s = fresh();
    s.run('gate.tess_meet');
    expect(s.run('gate.broadcast').choices.sort()).toEqual(['help', 'leave', 'take']);
    s.run('gate.hut');
    expect(s.openChoices().sort()).toEqual(['help', 'leave', 'take']);
    s.choose('leave');
    expect(s.get('tess_left')).toBe(true);
  });

  it('Tess thanks in one word when helped (§14)', () => {
    const s = fresh();
    s.run('gate.tess_meet');
    const first = s.choose('help').lines[0]?.text ?? '';
    expect(first.replace(/[.!]/g, '').split(/\s+/)).toHaveLength(1);
  });

  it('SQ-02: four towers complete the signal and add the fifth broadcast line', () => {
    const s = fresh();
    for (const n of [3, 1, 4]) expect(s.run('gate.tower', [n]).lines).toEqual([]);
    expect(s.get('signal_complete')).toBe(false);
    expect(s.run('gate.broadcast').lines).toHaveLength(4);
    /* Repairing the same tower twice does not count twice. */
    expect(s.run('gate.tower', [1]).lines).toEqual([]);
    expect(s.get('signal_complete')).toBe(false);
    const last = s.run('gate.tower', [2]);
    expect(last.lines.map((l) => l.id)).toEqual(['sg-1']);
    expect(s.get('signal_complete')).toBe(true);
    const bc = s.run('gate.broadcast').lines;
    expect(bc.map((l) => l.id)).toEqual(['bc-1', 'bc-2', 'bc-3', 'bc-4', 'bc-5']);
    expect(bc[4]?.text).toContain('Maren Cole');
  });

  it('every line in the script carries id, who and via, and ids are unique', () => {
    const src = readFileSync('src/story/level1.ink', 'utf8');
    const lines = src.split('\n').filter((l) => /#id:/.test(l) && !l.trim().startsWith('//'));
    const ids = lines.map((l) => /#id:(\S+)/.exec(l)?.[1]);
    expect(new Set(ids).size).toBe(ids.length);
    for (const l of lines) {
      expect(l).toMatch(/#who:\w+/);
      expect(l).toMatch(/#via:(radio|person|page|tape|intercom)/);
    }
  });

  it('the facility door line is the §13 line, and sets the checkpoint', () => {
    const s = fresh();
    const step = s.run('gate.door');
    expect(step.lines[0]?.text).toBe('The facility is dark... and something is wrong with the air.');
    expect(s.get('checkpoint')).toBe('facility_door');
  });

  it('story state round-trips through a save', () => {
    const a = fresh();
    a.run('gate.keycard');
    a.run('gate.tess_meet');
    a.choose('take');
    a.run('gate.tower', [2]);
    const save = a.toSave(newGameSave(new Date('2026-10-23T18:40:00Z')));
    expect(save.tally).toBe(TALLY_DELTAS.tess.take);
    expect(save.flags['tess_taken']).toBe(true);
    expect(save.flags['tower_2']).toBe(true);
    expect(save.checkpoint).toBe('tess');
    const b = fresh();
    b.fromSave(save);
    expect(b.flags()).toEqual(a.flags());
    expect(b.get('tally')).toBe(a.get('tally'));
    expect(b.get('checkpoint')).toBe('tess');
  });
});
