/* WAV writing and reading: 16-bit PCM, mono or interleaved stereo. */
import { readFileSync, writeFileSync } from 'node:fs';

export function encodeWav(channels, sampleRate) {
  const n = channels[0].length;
  const ch = channels.length;
  const buf = Buffer.alloc(44 + n * ch * 2);
  buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * ch * 2, 4); buf.write('WAVE', 8);
  buf.write('fmt ', 12); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(ch, 22);
  buf.writeUInt32LE(sampleRate, 24); buf.writeUInt32LE(sampleRate * ch * 2, 28); buf.writeUInt16LE(ch * 2, 32); buf.writeUInt16LE(16, 34);
  buf.write('data', 36); buf.writeUInt32LE(n * ch * 2, 40);
  let o = 44;
  for (let i = 0; i < n; i++) {
    for (let c = 0; c < ch; c++) {
      const v = Math.max(-1, Math.min(1, channels[c][i]));
      buf.writeInt16LE(Math.round(v * 32767), o); o += 2;
    }
  }
  return buf;
}

export function writeWav(path, channels, sampleRate) {
  writeFileSync(path, encodeWav(channels, sampleRate));
}

/** Linear-interpolating resample and downmix, for the speech-recognition proxy (16 kHz mono). */
export function toMono16k(channels, sampleRate) {
  const mono = new Float32Array(channels[0].length);
  for (const c of channels) for (let i = 0; i < mono.length; i++) mono[i] += c[i] / channels.length;
  const ratio = sampleRate / 16000;
  /* Simple anti-alias: box average over the ratio before decimating. */
  const out = new Float32Array(Math.floor(mono.length / ratio));
  for (let i = 0; i < out.length; i++) {
    const a = Math.floor(i * ratio);
    const b = Math.min(mono.length, Math.floor((i + 1) * ratio));
    let s = 0;
    for (let k = a; k < b; k++) s += mono[k];
    out[i] = s / Math.max(1, b - a);
  }
  return out;
}

export function readWavHeader(path) {
  const b = readFileSync(path);
  return { channels: b.readUInt16LE(22), sampleRate: b.readUInt32LE(24), bits: b.readUInt16LE(34), bytes: b.length };
}

/** Reads a 16-bit PCM WAV (as written by writeWav) into one mono Float32Array. */
export function readWavMono(path) {
  const b = readFileSync(path);
  const channels = b.readUInt16LE(22), sampleRate = b.readUInt32LE(24), bits = b.readUInt16LE(34);
  if (bits !== 16) throw new Error(`readWavMono: ${bits}-bit WAV not supported`);
  let o = 12;
  while (o < b.length - 8 && b.toString('ascii', o, o + 4) !== 'data') o += 8 + b.readUInt32LE(o + 4);
  const len = b.readUInt32LE(o + 4), start = o + 8;
  const n = Math.floor(len / (2 * channels));
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    let s = 0;
    for (let c = 0; c < channels; c++) s += b.readInt16LE(start + (i * channels + c) * 2);
    out[i] = s / channels / 32768;
  }
  return { samples: out, sampleRate };
}
