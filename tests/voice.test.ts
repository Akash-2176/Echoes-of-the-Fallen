import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import * as T from '../src/core/tuning';
import { assignStress, lettersToSound, numberToWords, parseLine, unknownWords } from '../src/audio/g2p';
import { renderScore } from '../src/audio/worklets/klatt-synth';
import { LEXICON } from '../src/audio/lexicon';
import { P1_LINES, echoChorus, hum, noteHz, p1Line, speakerLine } from '../src/audio/voices';
import { renderJob } from '../src/audio/worklets/voice-mix';
import { P, PARAM_COUNT, dbToLin } from '../src/audio/voice-params';
import { ALL_PHONES, PHONES, VISEMES, isPhone } from '../src/audio/phonemes';
import { buildSpeech } from '../src/audio/prosody';

const sha = (f: Float32Array): string => createHash('sha256').update(Buffer.from(f.buffer, f.byteOffset, f.byteLength)).digest('hex');
const maren = { ...T.VOICES.maren };

/* The Archivist's twelve choice lines (§14) must be speakable from the lexicon alone. */
const ARCHIVIST_LINES = [
  'You carried her through the rain. We keep the warmth of it.',
  'You left her in the rain. We kept the sound she made.',
  'You drank her water on the way in. We tasted it too.',
  'You opened the glass. Something of you walked out with it.',
  'You turned from the glass. It is still watching.',
  'You cut the chord. We felt the silence where it was.',
  'He hummed while he cooked. We still hum it, and it is yours.',
  'You broke his face. It was never his. It was yours.',
  'You took him in. Look closely. He is behind your eyes.',
  'You held the current yourself. Carl remembers his own name.',
  'You wounded us to spare him. We are bleeding light.',
  'You forced him. Four voices, one mouth, and none of them his.',
];

describe('text to phonemes (§8 step 1)', () => {
  it('lexicon is well formed and holds the game names', () => {
    expect(LEXICON.size).toBeGreaterThanOrEqual(250);
    for (const [word, e] of LEXICON) for (const p of e.phones) expect(isPhone(p), `${word}: ${p}`).toBe(true);
    for (const name of ['ASHMOOR', 'VORNE', 'REEDISH', 'HARLAN', 'ARCHIVIST', 'MAREN', 'TESS', 'THOMAS', 'RUTH', 'ECHO']) expect(LEXICON.has(name), name).toBe(true);
  });

  it('every P1 and Archivist line is spoken from the lexicon, with no guessed words', () => {
    for (const l of [...P1_LINES.filter((x) => x.speaker !== 'hum').map((x) => x.text), ...ARCHIVIST_LINES]) {
      expect(unknownWords(l), l).toEqual([]);
    }
  });

  it('letter-to-sound rules give standard pronunciations for common words', () => {
    const cases: Record<string, string> = {
      CAT: 'K AE T', SHIP: 'SH IH P', THINK: 'TH IH NG K', NIGHT: 'N AY T', STREET: 'S T R IY T',
      MAKE: 'M EY K', BOOK: 'B UH K', PHONE: 'F OW N', QUICK: 'K W IH K', WHEN: 'W EH N',
    };
    for (const [w, expected] of Object.entries(cases)) expect(lettersToSound(w).map((x) => x.p).join(' '), w).toBe(expected);
  });

  it('numbers and years are read as words', () => {
    expect(numberToWords(1987, true)).toBe('nineteen eighty seven');
    expect(numberToWords(247)).toBe('two hundred forty seven');
    expect(numberToWords(19)).toBe('nineteen');
  });

  it('voice switches can fall inside a word (Carl, §14)', () => {
    const u = parseLine('re{1}al');
    const voices = u.phrases[0]!.phones.map((t) => t.voice);
    expect(voices[0]).toBe(0);
    expect(voices[voices.length - 1]).toBe(1);
  });

  it('punctuation becomes phrase boundaries', () => {
    const u = parseLine('Maren... come back, now? Yes.');
    expect(u.phrases.map((p) => p.end)).toEqual(['ellipsis', 'comma', 'question', 'period']);
  });
});

describe('prosody and tracks (§8 steps 2 to 5)', () => {
  const frameAt = (sp: ReturnType<typeof buildSpeech>, i: number, k: number): number => sp.frames[i * PARAM_COUNT + k] ?? 0;

  it('a comma pauses 180 ms and an ellipsis 400 ms', () => {
    const silentRun = (text: string): number => {
      const sp = buildSpeech(text, [{ ...maren, humanize: 0 }]);
      /* Longest run of silent frames between the two words */
      const w = sp.words;
      const from = Math.round(w[0]!.end * 1000 / sp.frameMs);
      const to = Math.round(w[1]!.start * 1000 / sp.frameMs);
      return (to - from) * sp.frameMs;
    };
    expect(Math.abs(silentRun('Wait, now') - T.COMMA_PAUSE_MS)).toBeLessThanOrEqual(T.VOICE_FRAME_MS * 2);
    expect(Math.abs(silentRun('Wait... now') - T.ELLIPSIS_PAUSE_MS)).toBeLessThanOrEqual(T.VOICE_FRAME_MS * 2);
  });

  it('pitch falls across a statement and rises at the end of a question', () => {
    const voicedF0 = (text: string): number[] => {
      const sp = buildSpeech(text, [{ ...maren, humanize: 0, fry: 0 }]);
      const f: number[] = [];
      for (let i = 0; i < sp.frameCount; i++) if (frameAt(sp, i, P.AV) > 0.3) f.push(frameAt(sp, i, P.F0));
      return f;
    };
    const st = voicedF0('You opened the glass');
    const q = voicedF0('You opened the glass?');
    expect(st[st.length - 1]!).toBeLessThan(st[0]!);
    expect(q[q.length - 1]!).toBeGreaterThan(st[st.length - 1]! * 1.25);
  });

  it('the lip timeline uses the 12 shapes and closes the lips for M', () => {
    expect(VISEMES.length).toBe(T.VISEME_COUNT);
    const { speech } = speakerLine('maren', 'I remember you. Let me out.');
    const mbp = VISEMES.indexOf('MBP');
    const closures = speech.visemes.filter((v) => v.v === mbp);
    expect(closures.length).toBe(3); // reMeMBer: m, then the m-b run as one closure; and Me
    for (const k of speech.visemes) expect(k.v).toBeGreaterThanOrEqual(0), expect(k.v).toBeLessThan(T.VISEME_COUNT);
    /* Keys are in time order and inside the line */
    for (let i = 1; i < speech.visemes.length; i++) expect(speech.visemes[i]!.t).toBeGreaterThanOrEqual(speech.visemes[i - 1]!.t);
    expect(speech.visemes[speech.visemes.length - 1]!.t).toBeLessThan(speech.durationS);
  });

  it('every phone has a viseme and sane targets', () => {
    for (const p of ALL_PHONES) {
      const d = PHONES[p];
      expect(d.viseme).toBeGreaterThanOrEqual(0);
      expect(d.min).toBeLessThanOrEqual(d.inh);
      expect(d.f[0]).toBeLessThan(d.f[1]);
      expect(d.f[1]).toBeLessThan(d.f[2]);
    }
  });
});

describe('Klatt synthesizer (§8)', () => {
  it('is deterministic and matches the Node golden renders', () => {
    const golden = JSON.parse(readFileSync('tests/golden/voice.json', 'utf8')) as Record<string, { node: string }>;
    for (const l of P1_LINES) {
      const [a1, b1] = renderJob(p1Line(l.id).job, T.VOICE_SAMPLE_RATE);
      const [a2] = renderJob(p1Line(l.id).job, T.VOICE_SAMPLE_RATE);
      expect(sha(a1)).toBe(sha(a2));
      expect(sha(a1) + sha(b1), l.id).toBe(golden[l.id]?.node);
    }
  }, 60_000);

  it('renders finite samples without clipping', () => {
    const [l] = renderJob(p1Line('maren-let-me-out').job, T.VOICE_SAMPLE_RATE);
    let peak = 0;
    for (const x of l) { expect(Number.isFinite(x)).toBe(true); peak = Math.max(peak, Math.abs(x)); }
    expect(peak).toBeGreaterThan(0.05);
    expect(peak).toBeLessThan(1);
  });

  it('fricative levels against a stressed vowel match the calibration in phonemes.ts', () => {
    const level = (fill: (f: Float32Array, o: number) => void): number => {
      const n = 160;
      const frames = new Float32Array(n * PARAM_COUNT);
      for (let i = 0; i < n; i++) {
        const o = i * PARAM_COUNT;
        frames[o + P.F0] = 175; frames[o + P.GAIN] = 1;
        [770, 1340, 2860].forEach((f, k) => { frames[o + P.F1 + k] = f; frames[o + P.B1 + k] = [130, 90, 160][k]!; });
        frames[o + P.F4] = 3630; frames[o + P.F5] = 4730; frames[o + P.F6] = 5720;
        frames[o + P.B4] = 250; frames[o + P.B5] = 300; frames[o + P.B6] = 1000;
        frames[o + P.FNP] = 270; frames[o + P.FNZ] = 270; frames[o + P.BNP] = 100; frames[o + P.BNZ] = 100;
        frames[o + P.OQ] = 0.45; frames[o + P.TILT] = 0.1;
        fill(frames, o);
      }
      const pcm = renderScore({ frames, frameCount: n, frameMs: 2.5, seed: 7 }, 48000);
      let s = 0;
      for (let i = 4800; i < pcm.length - 480; i++) s += (pcm[i] ?? 0) ** 2;
      return 10 * Math.log10(s / (pcm.length - 5280));
    };
    const vowel = level((f, o) => { f[o + P.AV] = dbToLin(60); });
    const fric = (ph: 'S' | 'SH' | 'F'): number => level((f, o) => {
      const d = PHONES[ph];
      f[o + P.AF] = dbToLin(d.af ?? 0);
      [P.A2, P.A3, P.A4, P.A5, P.A6, P.AB].forEach((k, j) => { f[o + k] = dbToLin(d.par?.[j] ?? 0); });
      if (ph === 'S') { f[o + P.F6] = 7040; f[o + P.B6] = 2200; }
      if (ph === 'SH') { f[o + P.F6] = 5170; f[o + P.B6] = 1400; }
    }) - vowel;
    /* Strong fricatives near the top of the measured range, F far weaker (phonemes.ts). */
    expect(fric('SH')).toBeGreaterThan(-12);
    expect(fric('S')).toBeLessThan(-2);
    expect(fric('S')).toBeGreaterThan(-14);
    expect(fric('F')).toBeLessThan(-18);
  });
});

describe('voices (§8 table)', () => {
  it('the Echo is Maren x 19, detuned up to 25 cents and offset 20 to 80 ms', () => {
    const { job } = echoChorus('I remember you. Let me out.');
    expect(job.layers.length).toBe(T.ECHO_VOICE_COPIES);
    for (const l of job.layers.slice(1)) {
      expect(l.delayS * 1000).toBeGreaterThanOrEqual(T.ECHO_OFFSET_MS_MIN);
      expect(l.delayS * 1000).toBeLessThanOrEqual(T.ECHO_OFFSET_MS_MAX);
    }
    /* Pitch of each copy within 25 cents of Maren's, plus each copy's own slow drift
       (VOICE_DRIFT x the Echo's humanize, on both the copy and the lead). */
    const driftCents = 2 * 1200 * Math.log2(1 + T.VOICE_DRIFT * T.VOICES.echo.humanize);
    for (const l of job.layers) {
      const f0 = l.score.frames[P.F0] ?? 0;
      const lead = job.layers[0]!.score.frames[P.F0] ?? 0;
      expect(Math.abs(1200 * Math.log2(f0 / lead))).toBeLessThanOrEqual(T.ECHO_DETUNE_MAX_CENTS + driftCents);
    }
  });

  it('the hum is A4 C5 D5 C5 A4 G4 at 72 BPM, in the singer\'s register', () => {
    expect(noteHz('A4')).toBeCloseTo(440, 6);
    expect(noteHz('C5')).toBeCloseTo(523.2511, 3);
    expect(noteHz('G4')).toBeCloseTo(391.9954, 3);
    const { speech } = hum();
    const beat = 60 / T.HUM_BPM;
    const lead = T.VOICE_LEAD_SILENCE_MS / 1000;
    const pitchAt = (t: number): number => speech.frames[Math.round(t * 1000 / speech.frameMs) * PARAM_COUNT + P.F0] ?? 0;
    const shift = 2 ** T.HUM_TRANSPOSE_OCTAVES;
    T.HUM_NOTES.forEach((n, i) => {
      /* Average over whole tremor cycles in the middle of the note. */
      const cycle = 1 / T.VOICES.thomas.tremorHz;
      const from = lead + beat * i + 0.1;
      let sum = 0;
      let count = 0;
      for (let t = from; t < from + 2 * cycle; t += 0.005) { sum += Math.log2(pitchAt(t)); count++; }
      const cents = 1200 * (sum / count - Math.log2(noteHz(n) * shift));
      expect(Math.abs(cents), n).toBeLessThan(5);
    });
  });

  it('Vorne on tape uses the tape effect; Carl has four voices', () => {
    expect(speakerLine('vorneTape', 'The Echo.').job.effect).toBe('tape');
    const carl = p1Line('carl-are-you-real');
    const f0s = new Set<number>();
    const sp = carl.speech;
    for (let i = 0; i < sp.frameCount; i += 20) if ((sp.frames[i * PARAM_COUNT + P.AV] ?? 0) > 0.3) f0s.add(Math.round((sp.frames[i * PARAM_COUNT + P.F0] ?? 0) / 40));
    expect(f0s.size).toBeGreaterThanOrEqual(3);
  });
});
