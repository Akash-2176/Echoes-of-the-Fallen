import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import * as T from '../src/core/tuning';
import { AUDIO_MIX, FOLEY_STEPS, HEARTBEAT, RADIO, REVERB_ROOMS, RIDGE_MUSIC, VOICE_PRESENTER } from '../src/core/tuning';
import { ROOM_NAMES, decayTimeS, generateIR } from '../src/audio/reverb-ir';
import { SURFACES, StepSequence, heartRate, heartbeatDb, heartbeatTimes, patterSamples, s1s2S } from '../src/audio/foley';
import { BUSES, busDb, dbToGain, gainToDb, lowResolve, noiseSamples, reverbReturnDb } from '../src/audio/mix';
import { dreadFrom, gustAt, towerVoice } from '../src/audio/music';
import { STATION_IDS, buildProgramme, lineAt, radioMix, saturationCurve, stationTune } from '../src/audio/radio';
import { profileOf, speakerLine } from '../src/audio/voices';
import { StoryBridge } from '../src/story/bridge';
import { compileInk } from '../tools/lib/vite-ink.mjs';

const FS = 48000;

describe('generated impulse responses (§8 Space)', () => {
  const irs = Object.fromEntries(ROOM_NAMES.map((r) => [r, generateIR(r, FS)]));

  it('are deterministic', () => {
    for (const r of ROOM_NAMES) {
      const again = generateIR(r, FS);
      expect(Buffer.compare(Buffer.from(again.channels[0].buffer), Buffer.from(irs[r]!.channels[0].buffer))).toBe(0);
      expect(Buffer.compare(Buffer.from(again.channels[1].buffer), Buffer.from(irs[r]!.channels[1].buffer))).toBe(0);
    }
  });

  it('decay at each room\'s mid-band T60 within 20 %', () => {
    for (const r of ROOM_NAMES) {
      const spec = REVERB_ROOMS[r];
      const t = decayTimeS(irs[r]!, { lowHz: spec.lowHz, highHz: spec.highHz });
      expect(Math.abs(t / spec.t60S - 1), `${r}: ${t.toFixed(3)} s vs ${spec.t60S}`).toBeLessThan(0.2);
    }
  });

  it('order the rooms by size: car < guard hut < concrete < ridge, and are energy-normalised', () => {
    const t = (r: (typeof ROOM_NAMES)[number]) => decayTimeS(irs[r]!);
    expect(t('car')).toBeLessThan(t('guardHut'));
    expect(t('guardHut')).toBeLessThan(t('concrete'));
    expect(t('concrete')).toBeLessThan(t('ridge'));
    for (const r of ROOM_NAMES) for (const ch of irs[r]!.channels) {
      let e = 0;
      for (const x of ch) e += x * x;
      expect(e).toBeCloseTo(1, 4);
    }
  });

  it('the stereo channels are decorrelated (wide rooms) and start after the pre-delay', () => {
    for (const r of ROOM_NAMES) {
      const [l, rr] = irs[r]!.channels;
      const pre = Math.round(REVERB_ROOMS[r].preDelayMs / 1000 * FS);
      for (let i = 0; i < pre; i++) expect(l[i]).toBe(0);
      let c = 0;
      for (let i = 0; i < l.length; i++) c += (l[i] ?? 0) * (rr[i] ?? 0);
      expect(Math.abs(c)).toBeLessThan(0.6);
    }
  });

  it('the outdoor ridge tail is sparse; indoor tails are dense', () => {
    /* Kurtosis over a short stretch of tail: discrete echoes are peaky, a dense wash is near-Gaussian. */
    const kurtosis = (ch: Float32Array, a: number, b: number) => {
      let m2 = 0, m4 = 0;
      for (let i = a; i < b; i++) { const x = ch[i] ?? 0; m2 += x * x; m4 += x ** 4; }
      const n = b - a;
      return (m4 / n) / (m2 / n) ** 2;
    };
    const win = (r: (typeof ROOM_NAMES)[number]) => { const pre = Math.round(REVERB_ROOMS[r].preDelayMs / 1000 * FS); return [pre + Math.round(0.1 * REVERB_ROOMS[r].t60S * FS), pre + Math.round(0.2 * REVERB_ROOMS[r].t60S * FS)] as const; };
    expect(kurtosis(irs.ridge!.channels[0], ...win('ridge'))).toBeGreaterThan(8);
    expect(kurtosis(irs.concrete!.channels[0], ...win('concrete'))).toBeLessThan(4);
  });
});

describe('foley steps (§8: each step randomizes its parameters, so no two steps match)', () => {
  it('are deterministic per surface', () => {
    for (const s of SURFACES) {
      const a = new StepSequence(s), b = new StepSequence(s);
      for (let i = 0; i < 50; i++) expect(a.next()).toEqual(b.next());
    }
  });

  it('never repeat, and consecutive steps differ in their main filter by the minimum gap', () => {
    for (const s of SURFACES) {
      const seq = new StepSequence(s);
      const seen = new Set<string>();
      let prev = Number.NaN;
      const range = FOLEY_STEPS[s].hz;
      for (let i = 0; i < 5000; i++) {
        const p = seq.next();
        const key = JSON.stringify({ ...p, index: 0 });
        expect(seen.has(key), `${s} step ${i} repeats`).toBe(false);
        seen.add(key);
        if (i > 0) expect(Math.abs(p.hz - prev)).toBeGreaterThanOrEqual(FOLEY_STEPS.minStepDelta * (range[1] - range[0]) - 1e-9);
        expect(p.hz).toBeGreaterThanOrEqual(range[0] - 1e-9);
        expect(p.hz).toBeLessThanOrEqual(range[1] + 1e-9);
        prev = p.hz;
      }
    }
  });

  it('follow the §8 recipes: gravel high-passed and short, metal a comb, wood a thud, puddle a splash', () => {
    const g = new StepSequence('gravel').next();
    expect(g.hz).toBeGreaterThan(1000);
    expect(g.durS).toBeLessThan(0.12);
    const m = new StepSequence('metal').next();
    expect(m.combS).toBeGreaterThan(0);
    expect(m.feedback).toBeGreaterThan(0.7);
    const w = new StepSequence('wood').next();
    expect(w.hz).toBeLessThan(700);
    expect(w.thumpHz).toBeGreaterThan(0);
    const p = new StepSequence('puddle').next();
    expect(p.drops.length).toBeGreaterThan(0);
    expect(p.q).toBeGreaterThan(1);
    for (const s of SURFACES) {
      const q = new StepSequence(s).next();
      expect(q.grains.length).toBeGreaterThanOrEqual(2); // heel and toe
      for (let i = 1; i < q.grains.length; i++) expect(q.grains[i]!.t).toBeGreaterThanOrEqual(q.grains[i - 1]!.t);
    }
  });

  it('patter buffers are deterministic and normalised', () => {
    const [a] = patterSamples(FS, 1, 100, [700, 2100], [0.5, 2], 't');
    const [b] = patterSamples(FS, 1, 100, [700, 2100], [0.5, 2], 't');
    expect(a).toEqual(b);
    let e = 0;
    for (const x of a) e += x * x;
    expect(Math.sqrt(e / a.length)).toBeGreaterThan(0.15);
  });
});

describe('heartbeat (§8 Mix)', () => {
  it('beats one period apart at the rate in force, with the dub after the lub', () => {
    const beats = heartbeatTimes(0, 10, () => 60);
    expect(beats).toHaveLength(10);
    for (let i = 1; i < beats.length; i++) expect(beats[i]!.lub - beats[i - 1]!.lub).toBeCloseTo(1, 9);
    expect(beats[0]!.dub - beats[0]!.lub).toBeCloseTo(HEARTBEAT.s1s2AtSixtyS, 9);
    const fast = heartbeatTimes(0, 10, () => 120);
    expect(fast).toHaveLength(20);
    const ramp = heartbeatTimes(0, 20, (t) => 60 + 4 * t);
    for (let i = 1; i < ramp.length; i++) expect(ramp[i]!.lub - ramp[i - 1]!.lub).toBeCloseTo(60 / (60 + 4 * ramp[i - 1]!.lub), 9);
  });

  it('S1-S2 shortens with rate and never goes below its floor', () => {
    expect(s1s2S(120)).toBeLessThan(s1s2S(60));
    expect(s1s2S(400)).toBe(HEARTBEAT.s1s2MinS);
  });

  it('rate and level rise as Resolve falls', () => {
    expect(heartRate(100, 0)).toBe(HEARTBEAT.restBpm);
    expect(heartRate(0, 0)).toBeGreaterThan(heartRate(50, 0));
    expect(heartRate(0, 1)).toBeLessThanOrEqual(HEARTBEAT.maxBpm);
    expect(heartbeatDb(100)).toBe(HEARTBEAT.minDb);
    expect(heartbeatDb(0)).toBe(HEARTBEAT.maxDb);
    expect(heartbeatDb(30)).toBeGreaterThan(heartbeatDb(70));
  });
});

describe('mix levels (§8 Mix)', () => {
  it('dialogue is the reference; the drone sits 12 dB under it and ducks a further 4 dB', () => {
    expect(busDb('dialogue')).toBe(0);
    expect(busDb('music')).toBe(T.DRONE_UNDER_DIALOGUE_DB);
    expect(T.DRONE_UNDER_DIALOGUE_DB).toBe(-12);
    expect(busDb('music', true) - busDb('music')).toBe(T.DIALOGUE_DUCK_DB);
    expect(T.DIALOGUE_DUCK_DB).toBe(-4);
    expect(AUDIO_MIX.dialogueReferenceRmsDb).toBe(T.VOICE_TARGET_RMS_DB);
    for (const b of BUSES) expect(busDb(b)).toBeLessThanOrEqual(0);
  });

  it('reverb grows as Resolve falls', () => {
    expect(reverbReturnDb(100)).toBe(AUDIO_MIX.reverbReturnDb);
    expect(reverbReturnDb(0)).toBeCloseTo(AUDIO_MIX.reverbReturnDb + AUDIO_MIX.reverbLowResolveBoostDb, 9);
    expect(lowResolve(50)).toBeGreaterThan(0);
    expect(lowResolve(50)).toBeLessThan(0.5);
  });

  it('dB helpers round-trip and noise is seeded', () => {
    expect(gainToDb(dbToGain(-12))).toBeCloseTo(-12, 9);
    expect(noiseSamples('pink', 1000, 'a')).toEqual(noiseSamples('pink', 1000, 'a'));
    expect(noiseSamples('pink', 1000, 'a')).not.toEqual(noiseSamples('pink', 1000, 'b'));
  });
});

describe('music (§8 adaptive music, Ridge)', () => {
  it('dread follows low Resolve, Walkers near and night', () => {
    expect(dreadFrom({ resolve: 100, walkerDistanceM: Infinity, night: 0 })).toBe(0);
    expect(dreadFrom({ resolve: 100, walkerDistanceM: Infinity, night: 1 })).toBeCloseTo(RIDGE_MUSIC.dreadNightShare, 9);
    expect(dreadFrom({ resolve: 0, walkerDistanceM: Infinity, night: 0 })).toBe(1);
    expect(dreadFrom({ resolve: 100, walkerDistanceM: 0, night: 0 })).toBe(1);
    expect(dreadFrom({ resolve: 100, walkerDistanceM: 15, night: 0 })).toBeCloseTo(0.5, 9);
  });

  it('a tower pans from its direction, fades with distance and stops beating once repaired', () => {
    const pos = { x: 0, y: 0, z: 0 };
    const north = { x: 0, y: 0, z: -1 };
    const east = towerVoice(0, { x: 300, z: 0, repaired: false }, pos, north);
    expect(east.pan).toBeCloseTo(1, 6);
    const west = towerVoice(0, { x: -300, z: 0, repaired: false }, pos, north);
    expect(west.pan).toBeCloseTo(-1, 6);
    const ahead = towerVoice(0, { x: 0, z: -300, repaired: false }, pos, north);
    const behind = towerVoice(0, { x: 0, z: 300, repaired: false }, pos, north);
    expect(ahead.pan).toBeCloseTo(0, 6);
    expect(behind.lowpassHz).toBeLessThan(ahead.lowpassHz);
    expect(ahead.gainDb).toBeCloseTo(RIDGE_MUSIC.towerDb, 6);
    const far = towerVoice(0, { x: 0, z: -600, repaired: false }, pos, north);
    expect(far.gainDb).toBeCloseTo(RIDGE_MUSIC.towerDb - 6.02, 1);
    expect(ahead.beatHz).toBeGreaterThan(0);
    expect(towerVoice(0, { x: 0, z: -300, repaired: true }, pos, north).beatHz).toBe(0);
  });

  it('the gust signal stays positive', () => {
    for (let t = 0; t < 600; t += 0.37) expect(gustAt(t)).toBeGreaterThan(0);
  });
});

describe('radio (§8 Radio)', () => {
  const sig = { ashmoor: 1, hollow: 1 };

  it('a station comes in on frequency and falls away off it', () => {
    expect(stationTune(RADIO.stations.ashmoor, RADIO.stations.ashmoor)).toBe(1);
    expect(stationTune(RADIO.stations.ashmoor + RADIO.stationWidthKHz, RADIO.stations.ashmoor)).toBeCloseTo(Math.exp(-1), 9);
    const on = radioMix(RADIO.stations.hollow, sig);
    expect(on.voice.hollow).toBe(1);
    expect(on.voice.ashmoor).toBeLessThan(1e-6);
    expect(on.static).toBeCloseTo(RADIO.staticFloor, 9);
    expect(on.whistleGain).toBe(0);
  });

  it('between stations there is only static', () => {
    const mid = radioMix((RADIO.stations.hollow + RADIO.stations.ashmoor) / 2, sig);
    for (const id of STATION_IDS) expect(mid.voice[id]).toBeLessThan(1e-6);
    expect(mid.static).toBeCloseTo(RADIO.staticMax, 6);
  });

  it('station and static share the power as the dial turns, and the whistle peaks half-tuned', () => {
    let lastVoice = 2;
    for (let d = 0; d <= 25; d += 0.5) {
      const m = radioMix(RADIO.stations.hollow + d, sig);
      const v = m.voice.hollow;
      const s = (m.static - RADIO.staticFloor) / (RADIO.staticMax - RADIO.staticFloor);
      expect(v * v + s * s).toBeCloseTo(1, 6);
      expect(v).toBeLessThanOrEqual(lastVoice);
      lastVoice = v;
    }
    const half = RADIO.stationWidthKHz * Math.sqrt(Math.log(2));
    const m = radioMix(RADIO.stations.hollow + half, sig);
    expect(m.whistleGain).toBeCloseTo(dbToGain(RADIO.whistleDb), 6);
    expect(m.whistleHz).toBeCloseTo(half * RADIO.whistleHzPerKHz, 6);
  });

  it('a weak signal brings static and deeper fading; crackle adds static', () => {
    const strong = radioMix(RADIO.stations.ashmoor, { ashmoor: 1 });
    const weak = radioMix(RADIO.stations.ashmoor, { ashmoor: 0.3 });
    expect(weak.voice.ashmoor).toBeCloseTo(0.3, 9);
    expect(weak.static).toBeGreaterThan(strong.static);
    expect(weak.fadeDepth).toBeGreaterThan(strong.fadeDepth);
    const near = radioMix(RADIO.stations.ashmoor, { ashmoor: 1 }, 1);
    expect(near.static).toBeCloseTo(strong.static + RADIO.crackleStaticBoost, 9);
    expect(near.crackle).toBeGreaterThan(0);
    expect(strong.crackle).toBe(0);
  });

  it('the saturation curve is odd, monotonic, unity-gain for small signals and compresses peaks', () => {
    const c = saturationCurve();
    const n = c.length;
    expect(c[0]).toBeCloseTo(-c[n - 1]!, 9);
    const slope = (c[n / 2]! - c[n / 2 - 1]!) / (2 / (n - 1));
    expect(slope).toBeCloseTo(1, 2);
    expect(c[n - 1]!).toBeLessThan(0.5);
    for (let i = 1; i < c.length; i++) expect(c[i]!).toBeGreaterThan(c[i - 1]!);
  });

  it('programmes are the ink radio lines in order, with gaps, and lineAt finds them', () => {
    const story = new StoryBridge(compileInk(readFileSync('src/story/level1.ink', 'utf8'), 'level1.ink'));
    story.set('signal_complete', true);
    const lines = story.run('gate.broadcast').lines.filter((l) => l.via === 'radio');
    expect(lines.map((l) => l.id)).toEqual(['bc-1', 'bc-2', 'bc-3', 'bc-4', 'bc-5']);
    const p = buildProgramme(lines);
    expect(p.lines.map((l) => l.id)).toEqual(['bc-1', 'bc-2', 'bc-3', 'bc-4', 'bc-5']);
    for (let i = 1; i < p.lines.length; i++) expect(p.lines[i]!.startS - p.lines[i - 1]!.endS).toBeCloseTo(RADIO.programmeGapS, 9);
    expect(p.durationS - p.lines.at(-1)!.endS).toBeCloseTo(RADIO.programmeLoopGapS, 9);
    expect(p.job.layers).toHaveLength(5);
    const l3 = p.lines[2]!;
    expect(lineAt(p, (l3.startS + l3.endS) / 2)?.id).toBe('bc-3');
    expect(lineAt(p, p.durationS + (l3.startS + l3.endS) / 2)?.id).toBe('bc-3');
    expect(lineAt(p, l3.endS + RADIO.programmeGapS / 2)).toBeNull();
  });

  it('the presenter has a voice of his own and speaks the date', () => {
    expect(profileOf('presenter')).toEqual({ ...VOICE_PRESENTER });
    const story = new StoryBridge(compileInk(readFileSync('src/story/level1.ink', 'utf8'), 'level1.ink'));
    const pr = story.run('gate.presenter').lines.filter((l) => l.via === 'radio');
    expect(pr.map((l) => l.who)).toEqual(['presenter', 'presenter']);
    const r = speakerLine('presenter', pr[0]!.text);
    expect(r.speech.words.map((w) => w.word.toLowerCase()).join(' ')).toMatch(/october/);
    expect(r.speech.durationS).toBeGreaterThan(2);
  });
});
