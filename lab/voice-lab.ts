/* Development page used by tools/p1-voice.mjs: renders each P1 line through the shipped
   AudioWorklet in an OfflineAudioContext (§18 "voice golden renders") and hands the samples,
   lip timeline and word timings back to the tool. Not part of the production build. */
import { VOICE_SAMPLE_RATE } from '../src/core/tuning';
import { P1_LINES, p1Line } from '../src/audio/voices';
import { VoiceEngine } from '../src/audio/engine';

function toBase64(f: Float32Array): string {
  const bytes = new Uint8Array(f.buffer, f.byteOffset, f.byteLength);
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

async function renderLine(id: string) {
  const { job, speech } = p1Line(id);
  const visemes = speech.visemes;
  const words = speech.words;
  /* Length: the mixer's own count, from the scores before they are transferred. */
  const frames = Math.max(...job.layers.map((l) => Math.round(l.delayS * VOICE_SAMPLE_RATE) + Math.ceil((l.score.frameCount - 1) * VOICE_SAMPLE_RATE * l.score.frameMs / 1000))) + Math.round(job.tailS * VOICE_SAMPLE_RATE);
  const ctx = new OfflineAudioContext({ numberOfChannels: 2, length: frames, sampleRate: VOICE_SAMPLE_RATE });
  await VoiceEngine.create(ctx, ctx.destination, job);
  const t0 = performance.now();
  const buf = await ctx.startRendering();
  const ms = performance.now() - t0;
  return { id, text: speech.text, sampleRate: buf.sampleRate, length: buf.length, renderMs: ms, left: toBase64(buf.getChannelData(0)), right: toBase64(buf.getChannelData(1)), visemes, words, durationS: speech.durationS };
}

(window as unknown as Record<string, unknown>).__voiceLab = { lines: P1_LINES, renderLine };
document.title = 'voice lab ready';
