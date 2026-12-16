import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import {
  BLEND_SHAPES, FACE_CONTROLS, HEAD_GRID, blendShapeDeltas, characterControls, cpuMesher, headData, headSdf, lipGap, mouthAt, visemeShape,
  type HeadData, type HeadLayout,
} from '../src/gen/faces';
import { VISEMES } from '../src/audio/phonemes';
import { FACE, FACE_PRESETS } from '../src/core/tuning';
import { paramsHash } from '../src/gen/opfs-cache';

/* One CPU build at the game's hero grid, shared by the tests below. */
let built: { data: HeadData; layout: HeadLayout; primitives: number; interior: number } | null = null;
const maren = async (): Promise<{ data: HeadData; layout: HeadLayout; primitives: number; interior: number }> => {
  built ??= await headData('maren', cpuMesher, HEAD_GRID, FACE.triangles);
  return built;
};

describe('faces: parametric head (§7, §12)', () => {
  it('has exactly 30 controls, and every preset names real controls', () => {
    expect(FACE_CONTROLS.length).toBe(30);
    for (const preset of Object.values(FACE_PRESETS)) for (const k of Object.keys(preset)) expect(FACE_CONTROLS).toContain(k);
  });

  it('gives each character a different head', () => {
    const hashes = (Object.keys(FACE_PRESETS) as (keyof typeof FACE_PRESETS)[]).map((w) => paramsHash(headSdf(characterControls(w)).all));
    expect(new Set(hashes).size).toBe(hashes.length);
  });

  it('meshes Maren within budget, with a mouth that opens onto a carved interior', async () => {
    const { data, primitives, interior } = await maren();
    expect(primitives).toBeGreaterThanOrEqual(20);
    expect(data.indices.length / 3).toBeLessThanOrEqual(FACE.triangles);
    expect(interior).toBeGreaterThan(40);
    /* Hair and skin are both present. */
    const hair = data.hair.reduce((n, v) => n + v, 0);
    expect(hair).toBeGreaterThan(data.hair.length * 0.1);
    expect(hair).toBeLessThan(data.hair.length * 0.7);
  }, 120000);

  it('is deterministic', async () => {
    const a = await maren();
    const b = await headData('maren', cpuMesher, HEAD_GRID, FACE.triangles);
    expect(paramsHash(Array.from(b.data.positions))).toBe(paramsHash(Array.from(a.data.positions)));
  }, 120000);

  it('opens, closes and shapes the mouth per viseme', async () => {
    const { data, layout } = await maren();
    const deltas = blendShapeDeltas(data.positions, layout, data.hair);
    expect(deltas.length).toBe(BLEND_SHAPES.length);
    const gap = (name: (typeof VISEMES)[number]): number => lipGap(data.positions, deltas, layout, visemeShape(VISEMES.indexOf(name)));
    expect(gap('MBP')).toBeLessThan(0.0015); // lips together
    expect(gap('AA')).toBeGreaterThan(0.012); // open wide
    expect(gap('AA')).toBeGreaterThan(gap('OH'));
    expect(gap('OH')).toBeGreaterThan(gap('EE'));
    expect(gap('EE')).toBeGreaterThan(gap('MBP'));
    /* Round pulls the corners in; wide pushes them out. */
    const cornerX = (s: number): number => {
      let x = 0;
      for (let v = 0; v < data.positions.length / 3; v++) {
        const y = data.positions[v * 3 + 1]!;
        if (Math.abs(y - layout.mouth.y) > 0.004 || data.positions[v * 3 + 2]! < layout.mouth.z - 0.012 || Math.abs(data.positions[v * 3]!) > layout.mouth.halfW * 1.3) continue;
        x = Math.max(x, data.positions[v * 3]! + deltas[s]![v * 3]!);
      }
      return x;
    };
    expect(cornerX(BLEND_SHAPES.indexOf('wide'))).toBeGreaterThan(cornerX(BLEND_SHAPES.indexOf('round')) + 0.005);
  }, 120000);
});

describe('faces: lip timeline (§8 "the same phoneme timeline drives the 12 mouth shapes")', () => {
  const lips = JSON.parse(readFileSync('evidence/p1/voice/maren-let-me-out.lips.json', 'utf8')) as { durationS: number; visemes: { t: number; v: number; w: number }[] };

  it('reaches each shape just after its phoneme starts', () => {
    for (const k of lips.visemes.slice(1, 6)) {
      const next = lips.visemes[lips.visemes.indexOf(k) + 1];
      if (next && next.t - k.t < FACE.attackS + FACE.leadS) continue;
      const s = mouthAt(lips.visemes, k.t - FACE.leadS + FACE.attackS);
      const want = visemeShape(k.v);
      const rest = visemeShape(0);
      expect(s.jaw).toBeCloseTo(rest.jaw + (want.jaw - rest.jaw) * k.w, 3);
    }
  });

  it('closes the lips for every M, B and P in the line and rests after it', async () => {
    const { data, layout } = await maren();
    const deltas = blendShapeDeltas(data.positions, layout, data.hair);
    const mbp = VISEMES.indexOf('MBP');
    const closes = lips.visemes.filter((k) => k.v === mbp);
    expect(closes.length).toBeGreaterThanOrEqual(3); // reMeMBer, Me
    for (const k of closes) {
      /* Mid-closure: the next sound's anticipation has not started yet. */
      const at = (k.t + lips.visemes[lips.visemes.indexOf(k) + 1]!.t) / 2;
      expect(lipGap(data.positions, deltas, layout, mouthAt(lips.visemes, at, lips.durationS))).toBeLessThan(0.002);
    }
    const after = mouthAt(lips.visemes, lips.durationS + 0.5, lips.durationS);
    expect(after.jaw).toBeCloseTo(visemeShape(0).jaw, 5);
  }, 120000);
});
