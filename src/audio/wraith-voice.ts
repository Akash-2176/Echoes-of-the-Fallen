/* Echo Wraith voices (§4, §11): a wraith speaks in a borrowed voice, and one note in every phrase
   sits WRAITH_TELL_CENTS_FLAT flat. That is the tell: listen closely. A phrase ends at , . ? ! or
   an ellipsis; the flattened word in each is picked from the line's own seed. */

import { Pcg32, fnv1a32 } from '../core/rng';
import { HUM_BPM, HUM_NOTES, VOICE_LEAD_SILENCE_MS, WORLD_SEED, WRAITH_TELL_CENTS_FLAT } from '../core/tuning';
import { P } from './voice-params';
import { hum, profileOf, speakerLine, buildHum, type LineRender, type Speaker } from './voices';
import type { Speech } from './prosody';

export const VERSION = 1;

/** Flattens one word per phrase of a rendered line; returns the flattened word indices. */
export function applyTell(speech: Speech, cents = WRAITH_TELL_CENTS_FLAT): number[] {
  const rng = new Pcg32(0, WORLD_SEED, 0, fnv1a32(`tell:${speech.text}`));
  const ratio = 2 ** (-cents / 1200);
  const phrases: number[][] = [[]];
  speech.words.forEach((w, i) => {
    phrases[phrases.length - 1]!.push(i);
    if (/[,.?!…]$/.test(w.word) || /\.\.\.$/.test(w.word)) phrases.push([]);
  });
  const picked: number[] = [];
  const stride = speech.frames.length / speech.frameCount;
  for (const ph of phrases) {
    if (!ph.length) continue;
    const i = ph[rng.int(0, ph.length - 1)]!;
    const w = speech.words[i]!;
    const f0 = Math.floor((w.start * 1000) / speech.frameMs), f1 = Math.ceil((w.end * 1000) / speech.frameMs);
    for (let f = Math.max(0, f0); f < Math.min(speech.frameCount, f1); f++) speech.frames[f * stride + P.F0]! *= ratio;
    picked.push(i);
  }
  return picked;
}

/** A line in a borrowed voice, with the tell. */
export function wraithLine(voice: Exclude<Speaker, 'echo' | 'vorneTape' | 'presenter'>, text: string): LineRender {
  const r = speakerLine(voice, text);
  for (const layer of r.job.layers) applyTell(layer.score as Speech);
  return r;
}

/** The father wraith's hum: the same six notes, one of them flat (the hum has one phrase). */
export function wraithHum(): LineRender {
  const speech = buildHum(profileOf('thomas'));
  const beat = 60 / HUM_BPM, lead = VOICE_LEAD_SILENCE_MS / 1000;
  const rng = new Pcg32(0, WORLD_SEED, 0, fnv1a32('tell:hum'));
  const n = rng.int(0, HUM_NOTES.length - 2); // never the last, unresolved note
  const t0 = lead + n * beat, t1 = t0 + beat;
  const stride = speech.frames.length / speech.frameCount, ratio = 2 ** (-WRAITH_TELL_CENTS_FLAT / 1200);
  for (let f = Math.floor((t0 * 1000) / speech.frameMs); f < Math.min(speech.frameCount, Math.ceil((t1 * 1000) / speech.frameMs)); f++) speech.frames[f * stride + P.F0]! *= ratio;
  return { speech, job: { layers: [{ score: speech, delayS: 0, pan: 0, gain: 1 }], effect: 'none', seed: speech.seed, tailS: 0 } };
}

export { hum };
