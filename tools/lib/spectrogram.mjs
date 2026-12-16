/* Spectrogram PNG of a signal (0 to maxHz, log magnitude), drawn as dark ink on paper so the
   formant tracks can be read in reports. Hann window, radix-2 FFT, deflate-encoded PNG. */
import { deflateSync } from 'node:zlib';

function fft(re, im) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = -2 * Math.PI / len;
    for (let i = 0; i < n; i += len) {
      for (let k = 0; k < len / 2; k++) {
        const wr = Math.cos(ang * k), wi = Math.sin(ang * k);
        const ar = re[i + k + len / 2], ai = im[i + k + len / 2];
        const xr = ar * wr - ai * wi, xi = ar * wi + ai * wr;
        re[i + k + len / 2] = re[i + k] - xr; im[i + k + len / 2] = im[i + k] - xi;
        re[i + k] += xr; im[i + k] += xi;
      }
    }
  }
}

const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(buf) { let c = 0xffffffff; for (const b of buf) c = CRC[(c ^ b) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
function chunk(type, data) {
  const len = Buffer.alloc(4); len.writeUInt32BE(data.length);
  const td = Buffer.concat([Buffer.from(type), data]);
  const crc = Buffer.alloc(4); crc.writeUInt32BE(crc32(td));
  return Buffer.concat([len, td, crc]);
}
export function encodePng(width, height, rgb) {
  const raw = Buffer.alloc((width * 3 + 1) * height);
  for (let y = 0; y < height; y++) {
    raw[y * (width * 3 + 1)] = 0;
    rgb.copy(raw, y * (width * 3 + 1) + 1, y * width * 3, (y + 1) * width * 3);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0); ihdr.writeUInt32BE(height, 4); ihdr[8] = 8; ihdr[9] = 2;
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', ihdr), chunk('IDAT', deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]);
}

export function spectrogramPng(signal, sampleRate, { maxHz = 8000, height = 320, hopMs = 4, win = 1024, rangeDb = 70 } = {}) {
  const hop = Math.round(sampleRate * hopMs / 1000);
  const cols = Math.max(1, Math.floor((signal.length - win) / hop));
  const bins = Math.floor(maxHz / (sampleRate / win));
  const mags = new Float32Array(cols * height);
  const re = new Float64Array(win), im = new Float64Array(win);
  let peak = -Infinity;
  for (let c = 0; c < cols; c++) {
    for (let i = 0; i < win; i++) { const w = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / (win - 1)); re[i] = (signal[c * hop + i] ?? 0) * w; im[i] = 0; }
    fft(re, im);
    for (let y = 0; y < height; y++) {
      const bin = Math.min(bins, Math.round((1 - y / (height - 1)) * bins));
      const m = 10 * Math.log10(re[bin] * re[bin] + im[bin] * im[bin] + 1e-12);
      mags[c * height + y] = m;
      if (m > peak) peak = m;
    }
  }
  const rgb = Buffer.alloc(cols * height * 3);
  for (let y = 0; y < height; y++) for (let c = 0; c < cols; c++) {
    const v = Math.max(0, Math.min(1, (mags[c * height + y] - (peak - rangeDb)) / rangeDb));
    const ink = Math.pow(v, 1.3);
    const o = (y * cols + c) * 3;
    rgb[o] = Math.round(236 - ink * 219); rgb[o + 1] = Math.round(229 - ink * 209); rgb[o + 2] = Math.round(211 - ink * 188);
  }
  /* kHz rules */
  for (let k = 1000; k < maxHz; k += 1000) {
    const y = Math.round((1 - k / maxHz) * (height - 1));
    for (let c = 0; c < cols; c += 3) { const o = (y * cols + c) * 3; rgb[o] = 180; rgb[o + 1] = 60; rgb[o + 2] = 40; }
  }
  return encodePng(cols, height, rgb);
}
