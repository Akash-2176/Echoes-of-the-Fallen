/* The voices (§8): profiles, and voice jobs for every speaker: one voice, Carl's four voices in one sentence,
   the Echo's chorus of Maren's voice (§8), Vorne on tape, and the hum. */
import { fnv1a32, Pcg32 } from '../core/rng';
import * as T from '../core/tuning';
import * as RT from '../core/tuning';
import type { VoiceJob } from './worklets/voice-mix';
import { type Speech, type VoiceProfile, buildSpeech } from './prosody';
import { P, PARAM_COUNT, dbToLin } from './voice-params';
import { NASAL_POLE_BW, NASAL_POLE_HZ, PHONES, VISEMES } from './phonemes';

export type Speaker = 'maren' | 'tess' | 'helen' | 'ruth' | 'carl' | 'vorne' | 'thomas' | 'echo' | 'vorneTape' | 'presenter';

export const profileOf = (v: Exclude<Speaker, 'echo' | 'vorneTape'>): VoiceProfile =>
  v === 'presenter' ? { ...RT.VOICE_PRESENTER } : { ...T.VOICES[v] };

/** Speakers of story lines (the ink `#who:` tag) that the voice engine can render. */
export const isSpeaker = (who: string): who is Speaker =>
  ['maren', 'tess', 'helen', 'ruth', 'carl', 'vorne', 'thomas', 'echo', 'vorneTape', 'presenter'].includes(who);

export interface LineRender {
  job: VoiceJob;
  /** The lead layer's speech: subtitles, word timings and the viseme timeline. */
  speech: Speech;
}

/** One speaker. Carl's lines may switch voice with {1} {2} {3} markup (§14). */
export function speakerLine(speaker: Speaker, markup: string): LineRender {
  if (speaker === 'echo') return echoChorus(markup);
  const tape = speaker === 'vorneTape';
  const base = profileOf(tape ? 'vorne' : speaker);
  const profiles: VoiceProfile[] = speaker === 'carl' ? [base, ...T.VOICES.carlOthers.map((p) => ({ ...p }))] : [base];
  const speech = buildSpeech(markup, profiles);
  return {
    speech,
    job: {
      layers: [{ score: speech, delayS: 0, pan: 0, gain: 1 }],
      effect: tape ? 'tape' : 'none',
      seed: fnv1a32(`job:${speaker}:${markup}`),
      tailS: tape ? 0.4 : 0,
    },
  };
}

/** The Echo (§8): Maren's voice nineteen times, each copy with its own vocal-tract length,
 *  detuned by up to 25 cents and offset 20 to 80 ms, spread across the stereo field.
 *  The first copy is on time and centred; it carries the lip timeline. */
export function echoChorus(markup: string): LineRender {
  const rng = new Pcg32(0, T.WORLD_SEED, 0, fnv1a32(`echo:${markup}`));
  const maren = profileOf('maren');
  const e = T.VOICES.echo;
  const layers: VoiceJob['layers'] = [];
  let lead: Speech | null = null;
  const n = T.ECHO_VOICE_COPIES;
  for (let i = 0; i < n; i++) {
    const first = i === 0;
    const profile: VoiceProfile = {
      ...maren,
      breathiness: e.breathiness,
      humanize: e.humanize,
      tractScale: first ? 1 : rng.range(e.tractScaleMin, e.tractScaleMax),
      detuneCents: first ? 0 : rng.range(-T.ECHO_DETUNE_MAX_CENTS, T.ECHO_DETUNE_MAX_CENTS),
    };
    const speech = buildSpeech(markup, [profile], { seed: `${markup}#echo${i}` });
    if (first) lead = speech;
    layers.push({
      score: speech,
      delayS: first ? 0 : rng.range(T.ECHO_OFFSET_MS_MIN, T.ECHO_OFFSET_MS_MAX) / 1000,
      pan: first ? 0 : rng.range(-0.9, 0.9),
      gain: (first ? 1 : 0.8) / Math.sqrt(n),
    });
  }
  if (!lead) throw new Error('echo chorus without copies');
  return { speech: lead, job: { layers, effect: 'none', seed: fnv1a32(`echo-job:${markup}`), tailS: 0 } };
}

/** Thomas Cole hums the six notes. */
export function hum(): LineRender {
  const speech = buildHum(profileOf('thomas'));
  return { speech, job: { layers: [{ score: speech, delayS: 0, pan: 0, gain: 1 }], effect: 'none', seed: speech.seed, tailS: 0 } };
}

/** The P1 voice evidence set (the gate line first). Lines not given in the document are
 *  recorded in DECISIONS.md. */
export const P1_LINES: { id: string; speaker: Speaker | 'hum'; text: string }[] = [
  { id: 'maren-let-me-out', speaker: 'maren', text: 'I remember you. Let me out.' },
  { id: 'echo-let-me-out', speaker: 'echo', text: 'I remember you. Let me out.' },
  { id: 'thomas-hum', speaker: 'hum', text: '(hums A4 C5 D5 C5 A4 G4)' },
  { id: 'tess-light-low', speaker: 'tess', text: 'Thanks. Now keep your light low. They follow it.' },
  { id: 'carl-are-you-real', speaker: 'carl', text: 'Are you... re{1}al? {2}We are all re{3}al, down {0}here.' },
  { id: 'vorne-tape-cathedral', speaker: 'vorneTape', text: "The Echo isn't a prison. It's a cathedral." },
];

export function p1Line(id: string): LineRender {
  const spec = P1_LINES.find((l) => l.id === id);
  if (!spec) throw new Error(`no P1 line ${id}`);
  return spec.speaker === 'hum' ? hum() : speakerLine(spec.speaker, spec.text);
}

/* ---------- The hum ---------- */
/* Thomas Cole's hum (§8): six notes in D minor pentatonic at 72 BPM, A4 C5 D5 C5 A4 G4,
   stopping on G and never resolving. Hummed with the lips closed (the M murmur), sung in the
   singer's own register (HUM_TRANSPOSE_OCTAVES), with a soft re-attack per note, a short
   portamento, and the voice's tremor, jitter and breath. */

const NOTE_INDEX: Record<string, number> = { C: -9, 'C#': -8, D: -7, 'D#': -6, E: -5, F: -4, 'F#': -3, G: -2, 'G#': -1, A: 0, 'A#': 1, B: 2 };

/** Note name (e.g. "A4", "C#5") to Hz, A4 = 440. */
export function noteHz(name: string): number {
  const m = /^([A-G]#?)(-?\d)$/.exec(name);
  if (!m || m[1] === undefined || m[2] === undefined) throw new Error(`bad note ${name}`);
  const semis = (NOTE_INDEX[m[1]] ?? 0) + (Number(m[2]) - 4) * 12;
  return 440 * 2 ** (semis / 12);
}

export interface HumOptions {
  notes?: readonly string[];
  bpm?: number;
  octaves?: number;
  lastNoteBeats?: number;
}

export function buildHum(profile: VoiceProfile, opts: HumOptions = {}): Speech {
  const notes = opts.notes ?? T.HUM_NOTES;
  const beat = 60 / (opts.bpm ?? T.HUM_BPM);
  const shift = 2 ** (opts.octaves ?? T.HUM_TRANSPOSE_OCTAVES);
  const lastBeats = opts.lastNoteBeats ?? T.HUM_LAST_NOTE_BEATS;
  const lead = T.VOICE_LEAD_SILENCE_MS / 1000;
  const durs = notes.map((_, i) => (i === notes.length - 1 ? beat * lastBeats : beat));
  const starts: number[] = [];
  let acc = lead;
  for (const d of durs) { starts.push(acc); acc += d; }
  const total = acc + lead;
  const frameMs = T.VOICE_FRAME_MS;
  const frameCount = Math.ceil(total * 1000 / frameMs) + 1;
  const frames = new Float32Array(frameCount * PARAM_COUNT);
  const m = PHONES.M;
  const scale = T.VOICE_BASE_FORMANT_SCALE * profile.tractScale;
  const glide = 0.06; // portamento, seconds
  for (let n = 0; n < frameCount; n++) {
    const t = n * frameMs / 1000;
    const o = n * PARAM_COUNT;
    let k = starts.findIndex((s, i) => t >= s && t < s + (durs[i] ?? 0));
    const sounding = k >= 0;
    if (!sounding) k = t < lead ? 0 : notes.length - 1;
    const hz = noteHz(notes[k] ?? 'A4') * shift;
    const prevHz = k > 0 ? noteHz(notes[k - 1] ?? 'A4') * shift : hz;
    const since = t - (starts[k] ?? 0);
    const f0 = since < glide ? prevHz + (hz - prevHz) * (since / glide) : hz;
    const tremor = profile.tremorHz > 0 ? 1 + profile.tremorDepth * Math.sin(2 * Math.PI * profile.tremorHz * t) : 1;
    frames[o + P.F0] = f0 * tremor;
    /* Each note swells in and eases at its end; the last one fades away unresolved. */
    const d = durs[k] ?? beat;
    const attack = Math.min(1, since / 0.08);
    const isLast = k === notes.length - 1;
    const release = isLast ? Math.max(0, 1 - since / d) ** 1.5 : Math.min(1, (d - since) / 0.05) * 0.4 + 0.6;
    const env = sounding ? attack * release : 0;
    frames[o + P.AV] = dbToLin(m.av) * env;
    frames[o + P.F1] = m.f[0] * scale; frames[o + P.F2] = m.f[1] * scale; frames[o + P.F3] = m.f[2] * scale;
    frames[o + P.B1] = Math.max(T.VOICE_BW_FLOOR[0], m.b[0]); frames[o + P.B2] = m.b[1]; frames[o + P.B3] = m.b[2];
    frames[o + P.F4] = 3300 * scale; frames[o + P.F5] = 4300 * scale; frames[o + P.F6] = 5200 * scale;
    frames[o + P.B4] = 250; frames[o + P.B5] = 300; frames[o + P.B6] = 1000;
    frames[o + P.FNP] = NASAL_POLE_HZ; frames[o + P.BNP] = NASAL_POLE_BW;
    frames[o + P.FNZ] = m.fnz ?? 1000; frames[o + P.BNZ] = 150;
    frames[o + P.OQ] = T.VOICE_OQ_MODAL + T.VOICE_OQ_BREATHY * profile.breathiness;
    frames[o + P.TILT] = T.VOICE_TILT_BASE + T.VOICE_TILT_BREATHY * profile.breathiness;
    frames[o + P.JITTER] = T.VOICE_JITTER * profile.humanize * 0.5;
    frames[o + P.SHIMMER] = T.VOICE_SHIMMER_DB * profile.humanize * 0.5;
    frames[o + P.BREATH] = T.VOICE_BREATH_MIX * profile.breathiness;
    frames[o + P.GAIN] = (profile.level ?? 1) * Math.sqrt(175 / profile.pitchHz);
  }
  const visemes = [
    { t: 0, v: VISEMES.indexOf('rest'), w: 1 },
    { t: lead, v: VISEMES.indexOf('MBP'), w: 1 },
    { t: acc, v: VISEMES.indexOf('rest'), w: 1 },
  ];
  return {
    text: `(hums ${notes.join(' ')})`,
    frames, frameCount, frameMs,
    seed: fnv1a32(`hum:${notes.join(',')}`),
    durationS: total,
    visemes,
    words: [],
  };
}
