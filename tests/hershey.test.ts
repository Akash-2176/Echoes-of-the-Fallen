import { describe, expect, it } from 'vitest';
import { HERSHEY_SCRIPT, HERSHEY_SIMPLEX, HERSHEY_TRIPLEX } from '../src/text/hershey-data';
import { getFont, measureText, parseGlyph, textStrokes, wrapText } from '../src/text/hershey-render';

describe('Hershey data', () => {
  it('embeds 96 well-formed glyphs per font', () => {
    for (const set of [HERSHEY_SIMPLEX, HERSHEY_SCRIPT, HERSHEY_TRIPLEX]) {
      expect(set).toHaveLength(96);
      for (const line of set) {
        const count = parseInt(line.slice(5, 8), 10);
        expect(line.length - 8).toBe(count * 2);
      }
    }
  });

  it('parses space as an empty glyph and A with real strokes', () => {
    const space = parseGlyph(HERSHEY_SIMPLEX[0] as string);
    expect(space.strokes).toHaveLength(0);
    expect(space.right - space.left).toBeGreaterThan(0);
    const a = getFont('simplex').glyphs['A'.charCodeAt(0) - 32];
    expect(a?.strokes.length).toBe(3); // two diagonals and the crossbar
  });

  it('lays out text: width grows with length, wrapping respects the limit', () => {
    const f = getFont('simplex');
    expect(measureText(f, 'ASHMOOR', 20)).toBeGreaterThan(measureText(f, 'ASH', 20));
    const lines = wrapText(f, 'Reads only loudness and pitch. No audio is stored or sent.', 12, 150);
    expect(lines.length).toBeGreaterThan(1);
    for (const l of lines) expect(measureText(f, l, 12)).toBeLessThanOrEqual(150);
    const strokes = textStrokes(f, 'I', 10, 100, 21);
    const ys = strokes.flat().map((p) => p[1]);
    expect(Math.max(...ys)).toBeCloseTo(100); // the I stands on the baseline
    expect(Math.min(...ys)).toBeCloseTo(79); // and is one cap height tall
  });
});
