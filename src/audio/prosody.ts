/* Prosody, formant tracks and the viseme timeline (§8 steps 2, 3 and 5).
   One segment list drives both the synthesizer's parameter frames and the 12-shape lip
   timeline, so lip sync is exact by construction.
   Durations follow Klatt's 1979 rules (inherent and minimum durations, phrase-final
   lengthening, non-final and unstressed shortening, post-vocalic context, clusters). Pitch is
   a declining line per sentence with accents on stressed syllables, a final fall, a question
   rise and a continuation rise before commas. */
import { fnv1a32, Pcg32, ValueNoise1D } from '../core/rng';
import * as T from '../core/tuning';
import { type Boundary, type PhoneToken, parseLine } from './g2p';
import { P, PARAM_COUNT, type Score, dbToLin } from './voice-params';
import { NASAL_POLE_BW, NASAL_POLE_HZ, NASAL_ZERO_REST_HZ, PHONES, type Phone, type PhoneDef, VISEMES, isObstruent, isVowel } from './phonemes';

export interface VoiceProfile {
  pitchHz: number;
  tractScale: number;
  breathiness: number;
  rate: number;
  humanize: number;
  fry: number;
  rasp: number;
  range: number;
  tremorHz: number;
  tremorDepth: number;
  /** Fixed detune in cents (the Echo's copies). */
  detuneCents?: number;
  /** Output level multiplier. */
  level?: number;
}

export interface VisemeKey { t: number; v: number; w: number }
export interface WordTiming { word: string; start: number; end: number }

export interface Speech extends Score {
  text: string;
  durationS: number;
  visemes: VisemeKey[];
  words: WordTiming[];
}

type SegKind = 'phone' | 'pause' | 'inhale';

interface Seg {
  kind: SegKind;
  start: number; // ms
  dur: number;
  tok?: PhoneToken;
  def?: PhoneDef;
  /** Stops and affricates: closure, burst and aspiration lengths (ms), summing to dur. */
  closure: number;
  burst: number;
  asp: number;
  sentence: number;
  boundary?: Boundary; // pauses: what ended the phrase before
}

const SENTENCE_ENDS: ReadonlySet<Boundary> = new Set(['period', 'question', 'exclaim', 'ellipsis', 'end']);

/* ---------- Durations (Klatt 1979) ---------- */

function phraseDurations(toks: readonly PhoneToken[], end: Boundary, profiles: readonly VoiceProfile[]): number[] {
  let lastVowel = -1;
  toks.forEach((t, i) => { if (isVowel(t.p)) lastVowel = i; });
  return toks.map((tok, i) => {
    const def = PHONES[tok.p];
    const prev = toks[i - 1];
    const next = toks[i + 1];
    let pr = 1;
    if (isVowel(tok.p)) {
      pr *= i === lastVowel ? T.VOICE_PHRASE_FINAL_LENGTHEN : T.VOICE_NONFINAL_SHORTEN;
      if (tok.stress === 0) pr *= T.VOICE_UNSTRESSED_SHORTEN;
      if (next && isObstruent(next.p) && !next.wordStart) pr *= PHONES[next.p].voiced ? 1.1 : 0.8;
    } else {
      if (i > lastVowel && lastVowel >= 0) pr *= T.VOICE_PHRASE_FINAL_LENGTHEN;
      const clusterPrev = prev && !prev.wordEnd && !isVowel(prev.p);
      const clusterNext = next && !tok.wordEnd && !isVowel(next.p);
      if (clusterPrev || clusterNext) pr *= 0.8;
    }
    if (end === 'ellipsis' && i === toks.length - 1) pr *= 1.2;
    const dur = def.min + (def.inh - def.min) * pr;
    const prof = profiles[tok.voice] ?? profiles[0];
    return dur * (prof?.rate ?? 1);
  });
}

const BURST_MS: Record<string, number> = { labial: 8, alveolar: 12, velar: 18, palatal: 12 };

function buildSegments(markup: string, profiles: readonly VoiceProfile[]): { segs: Seg[]; text: string; words: string[] } {
  const u = parseLine(markup);
  const own = profiles[0];
  if (!own) throw new Error('buildSpeech needs at least one voice profile');
  const segs: Seg[] = [];
  let t = 0;
  let sentence = 0;
  const pushPause = (dur: number, boundary?: Boundary): void => {
    segs.push({ kind: 'pause', start: t, dur, closure: 0, burst: 0, asp: 0, sentence, boundary });
    t += dur;
  };
  const pushInhale = (): void => {
    segs.push({ kind: 'inhale', start: t, dur: T.VOICE_INHALE_MS, closure: 0, burst: 0, asp: 0, sentence });
    t += T.VOICE_INHALE_MS;
  };

  pushPause(T.VOICE_LEAD_SILENCE_MS);
  if (own.humanize > 0.5) { pushInhale(); pushPause(60); }

  u.phrases.forEach((phrase, pi) => {
    const durs = phraseDurations(phrase.phones, phrase.end, profiles);
    phrase.phones.forEach((tok, i) => {
      const def = PHONES[tok.p];
      let dur = durs[i] ?? def.inh;
      let closure = 0;
      let burst = 0;
      let asp = 0;
      const next = phrase.phones[i + 1];
      const prev = phrase.phones[i - 1];
      if (def.kind === 'stop') {
        /* English aspirates a voiceless stop before a vowel, or before L R W Y in the same word
           ("tr", "kw"); never after S. A word-final stop before another consonant is barely
           released ("let me"). */
        const sameWord = next !== undefined && !next.wordStart;
        const beforeVowel = next !== undefined && isVowel(next.p);
        const beforeApproximant = next !== undefined && sameWord && (PHONES[next.p].kind === 'liquid' || PHONES[next.p].kind === 'glide');
        const unreleased = tok.wordEnd && next !== undefined && !isVowel(next.p);
        burst = (BURST_MS[def.place] ?? 10) * (unreleased ? 0.5 : 1);
        if (!def.voiced && (beforeVowel || beforeApproximant) && prev?.p !== 'S') {
          const vowel = beforeVowel ? next : phrase.phones[i + 2];
          asp = (vowel?.stress ?? 0) > 0 ? T.VOICE_VOT_MS : T.VOICE_VOT_UNSTRESSED_MS;
        }
        closure = Math.max(def.min * 0.6, dur * (unreleased ? 0.6 : 0.8));
        dur = closure + burst + asp;
      } else if (def.kind === 'affricate') {
        closure = dur * 0.5;
        burst = dur * 0.8; // the fricative part
        dur = closure + burst;
      }
      segs.push({ kind: 'phone', start: t, dur, tok, def, closure, burst, asp, sentence });
      t += dur;
    });
    const isLast = pi === u.phrases.length - 1;
    if (phrase.end === 'ellipsis') pushPause(T.ELLIPSIS_PAUSE_MS, 'ellipsis');
    else if (!isLast && phrase.end === 'comma') pushPause(T.COMMA_PAUSE_MS, 'comma');
    else if (!isLast && SENTENCE_ENDS.has(phrase.end)) {
      pushPause(T.VOICE_SENTENCE_PAUSE_MS * 0.5, phrase.end);
      if (own.humanize > 0.5) pushInhale();
      pushPause(T.VOICE_SENTENCE_PAUSE_MS * 0.25, phrase.end);
    } else if (isLast) {
      /* recorded on the last phone segment */
    }
    const lastSeg = [...segs].reverse().find((s) => s.kind === 'phone');
    if (lastSeg && lastSeg.boundary === undefined) lastSeg.boundary = phrase.end;
    if (SENTENCE_ENDS.has(phrase.end)) sentence++;
  });
  pushPause(T.VOICE_LEAD_SILENCE_MS);
  return { segs, text: u.text, words: u.words };
}

/* ---------- Keyframe tracks ---------- */

class Track {
  private t: number[] = [];
  private v: number[] = [];
  add(t: number, v: number): void {
    /* Keep keys sorted; equal times keep insertion order (a step). */
    let i = this.t.length;
    while (i > 0 && (this.t[i - 1] ?? 0) > t) i--;
    this.t.splice(i, 0, t);
    this.v.splice(i, 0, v);
  }
  sample(time: number): number {
    const n = this.t.length;
    if (n === 0) return 0;
    if (time <= (this.t[0] ?? 0)) return this.v[0] ?? 0;
    if (time >= (this.t[n - 1] ?? 0)) return this.v[n - 1] ?? 0;
    let lo = 0;
    let hi = n - 1;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if ((this.t[mid] ?? 0) <= time) lo = mid; else hi = mid;
    }
    const t0 = this.t[lo] ?? 0;
    const t1 = this.t[hi] ?? 0;
    const v0 = this.v[lo] ?? 0;
    const v1 = this.v[hi] ?? 0;
    if (t1 <= t0) return v1;
    const x = (time - t0) / (t1 - t0);
    return v0 + (v1 - v0) * x;
  }
}

type Vec6 = [number, number, number, number, number, number]; // F1 F2 F3 B1 B2 B3

const LOCUS_K: Record<string, number> = { labial: 0.65, labiodental: 0.6, dental: 0.5, alveolar: 0.5, palatal: 0.6, velar: 0.7, glottal: 1 };

function targetOf(def: PhoneDef, end: boolean): Vec6 {
  const f = end && def.fEnd ? def.fEnd : def.f;
  return [f[0], f[1], f[2], def.b[0], def.b[1], def.b[2]];
}

/** The formants an obstruent shows next to a vowel: its locus pulled toward the vowel. */
function locusBlend(obs: PhoneDef, vowel: Vec6): Vec6 {
  let l2 = obs.f[1];
  let l3 = obs.f[2];
  if (obs.place === 'velar') {
    /* The velar pinch: F2 and F3 meet near the vowel's F2 before front vowels. */
    if (vowel[1] >= 1600) { l2 = vowel[1] * 1.08; l3 = Math.max(vowel[2] * 0.94, l2 + 300); } else { l2 = 1350; l3 = 2200; }
  }
  if (obs.place === 'glottal') return [...vowel] as Vec6;
  const k = LOCUS_K[obs.place] ?? 0.5;
  const f1 = 250 + 0.3 * (vowel[0] - 250);
  return [f1, l2 + k * (vowel[1] - l2), l3 + k * (vowel[2] - l3), obs.b[0], obs.b[1], obs.b[2]];
}

const lerp6 = (a: Vec6, b: Vec6, x: number): Vec6 => a.map((v, i) => v + ((b[i] ?? 0) - v) * x) as Vec6;

/* ---------- The builder ---------- */

export interface BuildOptions {
  /** Seed text for jitter, drift and noise; defaults to the line itself. */
  seed?: string;
}

export function buildSpeech(markup: string, profiles: readonly VoiceProfile[], opts: BuildOptions = {}): Speech {
  const { segs, text, words } = buildSegments(markup, profiles);
  const seedText = opts.seed ?? markup;
  const seed = fnv1a32(`voice:${seedText}`);
  const rng = new Pcg32(0, seed, 0, fnv1a32('voice-tracks'));
  const drift = new ValueNoise1D(rng);
  const own = profiles[0];
  if (!own) throw new Error('no profile');
  const prof = (s: Seg | undefined): VoiceProfile => (s?.tok ? profiles[s.tok.voice] ?? own : own);
  const phoneSegs = segs.filter((s) => s.kind === 'phone');
  const totalMs = segs.reduce((a, s) => a + s.dur, 0);

  /* Formant keyframes: each segment has an in-edge and an out-edge; transitions between. */
  const fTracks = Array.from({ length: 6 }, () => new Track());
  const addKey = (t: number, v: Vec6): void => v.forEach((x, i) => fTracks[i]?.add(t, x));
  const segIndex = new Map<Seg, number>();
  segs.forEach((s, i) => segIndex.set(s, i));
  const neighbourPhone = (i: number, dir: 1 | -1): Seg | undefined => {
    const s = segs[i + dir];
    return s && s.kind === 'phone' ? s : undefined;
  };
  const vowelLike = (s: Seg | undefined): boolean => !!s?.def && !isObstruent(s.tok!.p);
  /* HH takes the formants of the vowel it precedes. */
  const effectiveDef = (s: Seg, i: number): PhoneDef => {
    if (s.tok?.p === 'HH') {
      const n = neighbourPhone(i, 1);
      if (n?.def && !isObstruent(n.tok!.p)) return { ...s.def!, f: n.def.f, b: [300, 160, 300] };
    }
    return s.def!;
  };

  segs.forEach((s, i) => {
    if (s.kind !== 'phone' || !s.def) return;
    const def = effectiveDef(s, i);
    const prev = neighbourPhone(i, -1);
    const next = neighbourPhone(i, 1);
    const obstruent = isObstruent(s.tok!.p) && s.tok!.p !== 'HH';
    let vIn = targetOf(def, false);
    let vOut = targetOf(def, true);
    let tIn = s.start;
    let tOut = s.start + s.dur;
    const glide = (a: Seg, b: Seg): number => {
      const ka = a.def!.kind;
      const kb = b.def!.kind;
      if (ka === 'nasal' || kb === 'nasal') return T.VOICE_NASAL_EDGE_MS;
      if (ka === 'vowel' && kb === 'vowel') return T.FORMANT_GLIDE_MS_MAX;
      if (ka === 'glide' || kb === 'glide' || ka === 'liquid' || kb === 'liquid') return (T.FORMANT_GLIDE_MS_MIN + T.FORMANT_GLIDE_MS_MAX) * 0.5 + 10;
      return T.FORMANT_GLIDE_MS_MIN + 10;
    };
    if (obstruent) {
      /* An obstruent shows its locus blended toward the neighbouring sonorant. */
      if (prev && vowelLike(prev)) vIn = locusBlend(def, targetOf(effectiveDef(prev, i - 1), true));
      if (next && vowelLike(next)) vOut = locusBlend(def, targetOf(effectiveDef(next, i + 1), false));
      else if (prev && vowelLike(prev)) vOut = vIn;
      if (!(prev && vowelLike(prev)) && next && vowelLike(next)) vIn = vOut;
    } else {
      /* A sonorant reaches its target after the glide from an obstruent, or half a glide from a sonorant. */
      if (prev) tIn = s.start + (vowelLike(prev) ? glide(prev, s) * 0.5 : glide(prev, s));
      if (next) tOut = s.start + s.dur - (vowelLike(next) ? glide(s, next) * 0.5 : T.FORMANT_GLIDE_MS_MIN);
      const minHold = s.dur * 0.2;
      if (tOut - tIn < minHold) {
        const mid = s.start + s.dur * 0.5;
        tIn = Math.min(tIn, mid - minHold / 2);
        tOut = Math.max(tOut, mid + minHold / 2);
        tIn = Math.max(tIn, s.start);
        tOut = Math.min(tOut, s.start + s.dur);
      }
    }
    if (def.fEnd && !obstruent) {
      addKey(tIn, vIn);
      addKey(s.start + s.dur * 0.35, vIn);
      addKey(tOut, vOut);
    } else {
      addKey(tIn, vIn);
      addKey(tOut, obstruent ? vOut : vIn);
    }
  });
  /* Inhale: an open, neutral tract. */
  const neutral: Vec6 = [500, 1500, 2500, 300, 300, 400];
  segs.forEach((s) => { if (s.kind === 'inhale') { addKey(s.start, neutral); addKey(s.start + s.dur, neutral); } });

  /* Nasal zero: moves away from the pole during nasal murmur, with a 20 ms coupling ramp. */
  const fnz = new Track();
  fnz.add(0, NASAL_ZERO_REST_HZ);
  for (const s of phoneSegs) {
    if (s.def?.kind !== 'nasal') continue;
    const edge = T.VOICE_NASAL_EDGE_MS;
    fnz.add(s.start - edge, NASAL_ZERO_REST_HZ);
    fnz.add(s.start, s.def.fnz ?? 1000);
    fnz.add(s.start + s.dur, s.def.fnz ?? 1000);
    fnz.add(s.start + s.dur + edge, NASAL_ZERO_REST_HZ);
  }

  /* ---------- Pitch ---------- */
  interface Accent { t: number; h: number; w: number }
  const accents: Accent[] = [];
  const sentences = new Map<number, { start: number; end: number; boundary: Boundary }>();
  for (const s of phoneSegs) {
    const cur = sentences.get(s.sentence);
    const end = s.start + s.dur;
    if (!cur) sentences.set(s.sentence, { start: s.start, end, boundary: s.boundary ?? 'end' });
    else { cur.end = end; if (s.boundary) cur.boundary = s.boundary; }
  }
  const stressedBySentence = new Map<number, Seg[]>();
  for (const s of phoneSegs) {
    if (!s.tok || !isVowel(s.tok.p) || s.tok.stress === 0) continue;
    const arr = stressedBySentence.get(s.sentence) ?? [];
    arr.push(s);
    stressedBySentence.set(s.sentence, arr);
  }
  for (const [sn, list] of stressedBySentence) {
    const info = sentences.get(sn);
    list.forEach((s, k) => {
      const p = prof(s);
      const size = p.range * (k === 0 ? 1.2 : 1) * (s.tok!.stress === 2 ? 0.5 : 1);
      const isFinal = k === list.length - 1;
      const statement = info && info.boundary !== 'question' && info.boundary !== 'comma';
      const centre = s.start + s.dur * (isFinal && statement ? 0.25 : 0.45);
      accents.push({ t: centre, h: size, w: Math.max(50, s.dur * 0.55) });
      if (isFinal && statement) accents.push({ t: s.start + s.dur * 0.9, h: -size * 0.6, w: s.dur * 0.6 });
    });
  }
  const pitchAt = (t: number, s: Seg | undefined): number => {
    const p = prof(s);
    let base = p.pitchHz;
    const sn = s?.sentence ?? 0;
    const info = sentences.get(sn);
    let f = 1;
    if (info) {
      const x = Math.min(1, Math.max(0, (t - info.start) / Math.max(1, info.end - info.start)));
      f += T.VOICE_DECLINATION * (0.5 - x);
      const tail = info.end - t;
      if (info.boundary === 'question' && tail < 300) f += T.VOICE_QUESTION_RISE * (1 - tail / 300) ** 1.5;
      if (info.boundary === 'comma' && tail < 150) f += T.VOICE_CONTINUATION_RISE * (1 - tail / 150);
    }
    for (const a of accents) {
      const d = (t - a.t) / a.w;
      if (Math.abs(d) < 3) f += a.h * Math.exp(-d * d);
    }
    const hum = p.humanize;
    f += T.VOICE_DRIFT * hum * (drift.sample(t / 380) * 2 - 1);
    const ts = t / 1000;
    f += T.VOICE_FLUTTER * (Math.sin(2 * Math.PI * 12.7 * ts) + Math.sin(2 * Math.PI * 7.1 * ts) + Math.sin(2 * Math.PI * 4.7 * ts)) / 3;
    if (p.tremorHz > 0) f += p.tremorDepth * Math.sin(2 * Math.PI * p.tremorHz * ts);
    if (p.detuneCents) base *= 2 ** (p.detuneCents / 1200);
    return base * f;
  };

  /* Fry: the end of each sentence-final phone run, scaled by the profile's fry. */
  const fryAt = (t: number, s: Seg | undefined): number => {
    if (!s) return 0;
    const info = sentences.get(s.sentence);
    if (!info || info.boundary === 'question' || info.boundary === 'comma') return 0;
    const span = T.VOICE_FRY_MS * prof(s).fry;
    const tail = info.end - t;
    if (span <= 0 || tail > span || tail < 0) return 0;
    return prof(s).fry * (1 - tail / span);
  };

  /* Lip noise before some words that follow silence, seeded. */
  const lipTimes = new Set<number>();
  phoneSegs.forEach((s, k) => {
    if (!s.tok?.wordStart) return;
    const before = segs[(segIndex.get(s) ?? 0) - 1];
    const afterSilence = !before || before.kind !== 'phone';
    const labial = s.def?.place === 'labial' || s.def?.place === 'labiodental';
    const chance = T.VOICE_LIP_NOISE_CHANCE * prof(s).humanize * (labial ? 1.5 : 1);
    if ((afterSilence || labial) && rng.next() < chance && k >= 0) lipTimes.add(Math.round((s.start - 30) / T.VOICE_FRAME_MS));
  });

  /* ---------- Frames ---------- */
  const frameMs = T.VOICE_FRAME_MS;
  const frameCount = Math.ceil(totalMs / frameMs) + 1;
  const frames = new Float32Array(frameCount * PARAM_COUNT);
  let si = 0;
  for (let n = 0; n < frameCount; n++) {
    const t = n * frameMs;
    while (si < segs.length - 1 && t >= (segs[si]?.start ?? 0) + (segs[si]?.dur ?? 0)) si++;
    const s = segs[si];
    const p = prof(s);
    const scale = T.VOICE_BASE_FORMANT_SCALE * p.tractScale;
    const bwScale = 0.5 + 0.5 * p.tractScale;
    const o = n * PARAM_COUNT;
    const fv: Vec6 = [0, 1, 2, 3, 4, 5].map((i) => fTracks[i]?.sample(t) ?? 0) as Vec6;
    frames[o + P.F1] = fv[0] * scale;
    frames[o + P.F2] = fv[1] * scale;
    frames[o + P.F3] = fv[2] * scale;
    frames[o + P.B1] = Math.max(T.VOICE_BW_FLOOR[0], fv[3] * bwScale);
    frames[o + P.B2] = Math.max(T.VOICE_BW_FLOOR[1], fv[4] * bwScale);
    frames[o + P.B3] = Math.max(T.VOICE_BW_FLOOR[2], fv[5] * bwScale);
    frames[o + P.F4] = 3300 * scale;
    frames[o + P.F5] = 4300 * scale;
    frames[o + P.B4] = 250;
    frames[o + P.B5] = 300;
    frames[o + P.F6] = 5200 * scale;
    frames[o + P.B6] = 1000;
    frames[o + P.FNP] = NASAL_POLE_HZ;
    frames[o + P.BNP] = NASAL_POLE_BW;
    frames[o + P.FNZ] = fnz.sample(t);
    frames[o + P.BNZ] = NASAL_POLE_BW;
    frames[o + P.F0] = pitchAt(t, s);
    frames[o + P.OQ] = T.VOICE_OQ_MODAL + T.VOICE_OQ_BREATHY * p.breathiness;
    frames[o + P.TILT] = T.VOICE_TILT_BASE + T.VOICE_TILT_BREATHY * p.breathiness;
    frames[o + P.JITTER] = T.VOICE_JITTER * p.humanize * (1 + 3 * p.rasp);
    frames[o + P.SHIMMER] = T.VOICE_SHIMMER_DB * p.humanize * (1 + 2 * p.rasp);
    frames[o + P.BREATH] = T.VOICE_BREATH_MIX * (p.breathiness + 0.4 * p.rasp);
    frames[o + P.GAIN] = (p.level ?? 1) * Math.sqrt(175 / p.pitchHz);
    if (lipTimes.has(n)) frames[o + P.LIP] = T.VOICE_LIP_NOISE_LEVEL * p.humanize;
    if (!s) continue;

    if (s.kind === 'inhale') {
      const x = (t - s.start) / s.dur;
      frames[o + P.AH] = dbToLin(T.VOICE_INHALE_DB) * Math.sin(Math.PI * Math.min(1, Math.max(0, x))) * p.humanize;
      continue;
    }
    if (s.kind !== 'phone' || !s.def || !s.tok) continue;
    const def = s.def;
    const local = t - s.start;
    const stressDb = isVowel(s.tok.p) && s.tok.stress === 0 ? T.VOICE_UNSTRESSED_DB : 0;
    const creak = fryAt(t, s);
    frames[o + P.CREAK] = creak;
    if (creak > 0) frames[o + P.F0] = (frames[o + P.F0] ?? 0) * (1 - creak * (1 - T.VOICE_FRY_PITCH));
    const setPar = (par: readonly number[], af: number): void => {
      frames[o + P.AF] = dbToLin(af);
      frames[o + P.A2] = dbToLin(par[0] ?? 0);
      frames[o + P.A3] = dbToLin(par[1] ?? 0);
      frames[o + P.A4] = dbToLin(par[2] ?? 0);
      frames[o + P.A5] = dbToLin(par[3] ?? 0);
      frames[o + P.A6] = dbToLin(par[4] ?? 0);
      frames[o + P.AB] = dbToLin(par[5] ?? 0);
    };
    const sib = s.tok.p === 'S' || s.tok.p === 'Z';
    if (sib) { frames[o + P.F6] = 6400 * scale; frames[o + P.B6] = 2200; }
    if (s.tok.p === 'SH' || s.tok.p === 'ZH' || s.tok.p === 'CH' || s.tok.p === 'JH') { frames[o + P.F6] = 4700 * scale; frames[o + P.B6] = 1400; }
    if (s.tok.p === 'T') { frames[o + P.F6] = 5800 * scale; frames[o + P.B6] = 1800; }

    switch (def.kind) {
      case 'vowel': case 'glide': case 'liquid': case 'nasal':
        frames[o + P.AV] = dbToLin(def.av + stressDb);
        if (def.kind === 'nasal') frames[o + P.BNZ] = 150;
        break;
      case 'fricative':
        frames[o + P.AV] = dbToLin(def.av);
        setPar(def.par ?? [0, 0, 0, 0, 0, 0], def.af ?? 0);
        break;
      case 'aspirate':
        frames[o + P.AH] = dbToLin(T.VOICE_ASPIRATION_DB);
        break;
      case 'stop': {
        const nextSeg = segs[si + 1];
        const wordFinalBeforePause = s.tok.wordEnd && nextSeg?.kind !== 'phone';
        const unreleased = s.tok.wordEnd && nextSeg?.kind === 'phone' && nextSeg.tok !== undefined && !isVowel(nextSeg.tok.p);
        if (local < s.closure) {
          if (def.voiced) frames[o + P.AV] = dbToLin(T.VOICE_VOICEBAR_DB) * Math.max(0, 1 - local / s.closure);
          if (def.voiced) { frames[o + P.F1] = 200 * scale; frames[o + P.B1] = 60; }
        } else if (local < s.closure + s.burst) {
          setPar(def.par ?? [0, 0, 0, 0, 0, 0], (def.af ?? 0) + T.VOICE_BURST_DB - (wordFinalBeforePause ? 6 : 0) - (unreleased ? 14 : 0));
          if (def.voiced) frames[o + P.AV] = dbToLin(T.VOICE_VOICEBAR_DB + 6);
        } else {
          const x = (local - s.closure - s.burst) / Math.max(1, s.asp);
          frames[o + P.AH] = dbToLin(T.VOICE_ASPIRATION_DB) * (1 - 0.3 * x);
        }
        break;
      }
      case 'affricate':
        if (local < s.closure) {
          if (def.voiced) frames[o + P.AV] = dbToLin(T.VOICE_VOICEBAR_DB) * Math.max(0, 1 - local / s.closure);
        } else {
          setPar(def.par ?? [0, 0, 0, 0, 0, 0], def.af ?? 0);
          if (def.voiced) frames[o + P.AV] = dbToLin(def.av || 47);
        }
        break;
    }
    /* Ellipsis: the last syllable trails away. */
    if (s.boundary === 'ellipsis') frames[o + P.GAIN] = (frames[o + P.GAIN] ?? 0) * (1 - 0.5 * Math.min(1, local / s.dur));
  }

  /* ---------- Visemes and word timings ---------- */
  const visemes: VisemeKey[] = [];
  const rest = VISEMES.indexOf('rest');
  for (const s of segs) {
    const tS = s.start / 1000;
    if (s.kind !== 'phone' || !s.def || !s.tok) {
      if (s.dur >= 100 || s.kind === 'inhale') visemes.push({ t: tS, v: s.kind === 'inhale' ? VISEMES.indexOf('AA') : rest, w: s.kind === 'inhale' ? 0.35 : 1 });
      continue;
    }
    const w = isVowel(s.tok.p) && s.tok.stress === 0 ? 0.7 : 1;
    const last = visemes[visemes.length - 1];
    if (last && last.v === s.def.viseme && last.w === w) continue;
    visemes.push({ t: tS, v: s.def.viseme, w });
  }
  const wordTimes: WordTiming[] = words.map((w) => ({ word: w, start: Infinity, end: 0 }));
  for (const s of phoneSegs) {
    const wt = s.tok ? wordTimes[s.tok.word] : undefined;
    if (!wt) continue;
    wt.start = Math.min(wt.start, s.start / 1000);
    wt.end = Math.max(wt.end, (s.start + s.dur) / 1000);
  }
  return { text, frames, frameCount, frameMs, seed, durationS: totalMs / 1000, visemes, words: wordTimes };
}

/** All phones a line will speak, for tests and the lexicon audit. */
export function phonesOf(markup: string): Phone[] {
  return parseLine(markup).phrases.flatMap((p) => p.phones.map((t) => t.p));
}
