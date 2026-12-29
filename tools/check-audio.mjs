/**
 * Checks public/audio the way the game uses it: decoded by a real browser (headless Chrome).
 *   node tools/check-audio.mjs
 * Every name exists and decodes, is not silent or clipped, has the wanted channels, loops without a
 * seam at the length written in src/audio/sound.ts, the total size fits, wind_far is not hiss.
 */
import { readFileSync, readdirSync, statSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import puppeteer from 'puppeteer-core';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const dir = join(root, 'public/audio');
const LIMIT = 13e6;
/** the files of the Labs, and those of Areas 3, 4 and 5 together */
const LABS_LIMIT = 1.8e6;
const DEEP_LIMIT = 6e6;
const variants = {
  step_snow: 6,
  step_wood: 5,
  step_concrete: 5,
  wind_gust: 3,
  trees_creak: 3,
  walker_step: 4,
  key: 14,
  key_space: 3,
  owl: 3,
  raven: 2,
  wolf: 2,
  snow_fall: 2,
  rustle: 3,
  sparks: 3,
  ice: 2,
  fence: 2,
  // the Labs
  step_tile: 5,
  tube_start: 3,
  key_take: 1,
  book_page: 2,
  mold_scrape: 4,
  mold_shriek: 2,
  mold_crawl: 5,
  glass_tap: 2,
  settle: 5,
  // Areas 3, 4 and 5
  wraith_call: 2,
  bed_creak: 2,
  still_scrape: 4,
  archivist_step: 3,
  archivist_paper: 2,
};
const single = `wind_far car_engine car_engine_high car_stop car_door tyres_snow handbrake hut_stove brazier lamp_on
door_open paper pickup gate_open generator_start generator fuse_in lever lift_doors lift_run camera_raise camera_lower shutter
film_wind camera_empty vanish appear walker_breath walker_near walker_scream walker_freeze caught heartbeat tension relief
sting_soft theme key_return storm generator_cough phone_ring phone_pick film_load fall_thud
tube_buzz breaker_on breaker_trip power_up door_steel door_locked door_unlock sealed_open key_turn tape_click tape_run mold_breath mold_open
mold_settle mold_burn wheel_turn hatch_open purge cell_hum lift_arrive chase_low
wraith_near wraith_burn wraith_take candle_light cell_knock cell_bolt cell_open code_key code_wrong code_open pump_beep pump_off sheet_pull
file_open keys_ring door_wood lamps_die tv_noise bed_wards
core_beat core_idle still_crack still_take valve_turn valve_notch horn_wrong bridge_down conduit_on switch_break bed_core
echo_door echo_turn echo_right echo_wrong clock_tall_tick archivist_roar archivist_take fire_archive match_strike white_wind bed_echo ending`.split(
  /\s+/,
);
const stereo =
  /^(owl_\d|raven_\d|wolf_\d|storm|wind_far|wind_gust_\d|walker_near|caught|tension|relief|sting_soft|theme|chase_low|bed_wards|bed_core|bed_echo|ending|white_wind|echo_turn|echo_right|echo_wrong)$/;
const mustLoop =
  'wind_far storm car_engine car_engine_high tyres_snow hut_stove brazier generator lift_run walker_breath heartbeat tension tube_buzz tape_run mold_breath cell_hum chase_low\
 wraith_near pump_beep tv_noise bed_wards core_idle valve_turn clock_tall_tick fire_archive white_wind bed_echo bed_core'.split(
    ' ',
  );
const names = [
  ...single,
  ...Object.entries(variants).flatMap(([n, k]) => Array.from({ length: k }, (_, i) => `${n}_${i + 1}`)),
].sort();

const code = readFileSync(join(root, 'src/audio/sound.ts'), 'utf8');
const loops = Object.fromEntries([...code.matchAll(/^  (\w+): \{[^}]*\bloop: ([\d.]+)/gm)].map((m) => [m[1], Number(m[2])]));
const engineNames = [...code.matchAll(/^  (\w+): \{\s*g: /gm)].map((m) => m[1]);

/** name -> area for everything that loadLate() brings */
const areaOf = Object.fromEntries([...code.matchAll(/^  (\w+): \{[^}]*\barea: (\d)/gm)].map((m) => [m[1], Number(m[2])]));
const area = (n) => areaOf[n] ?? areaOf[n.replace(/_\d+$/, '')] ?? 1;
/** loops that must be a hum, never a hiss */
const noHiss = [
  'wind_far',
  'tube_buzz',
  'tape_run',
  'mold_breath',
  'cell_hum',
  'chase_low',
  'tv_noise',
  'core_idle',
  'white_wind',
  'bed_wards',
  'bed_core',
  'bed_echo',
];
/** loops that must fall silent for this share of the time */
const lulls = { wind_far: 0.1, mold_breath: 0.25, wraith_near: 0.25, white_wind: 0.02 };

const errors = [];
for (const n of mustLoop) if (!loops[n]) errors.push(`${n}: no loop length in sound.ts`);
for (const n of [...single, ...Object.keys(variants)]) if (!engineNames.includes(n)) errors.push(`${n}: unknown to sound.ts`);

const browser = await puppeteer.launch({
  executablePath: process.env.CHROME ?? 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  headless: true,
});
const page = await browser.newPage();
const measure = (b64, loop) => {
  const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const SR = 48000;
  return new OfflineAudioContext(2, 1, SR).decodeAudioData(bin.buffer).then((b) => {
    const ch = Array.from({ length: b.numberOfChannels }, (_, i) => b.getChannelData(i));
    const n = b.length;
    let peak = 0,
      sum = 0,
      clipped = 0,
      run = 0,
      dc = 0,
      side = 0,
      mid = 0;
    for (const x of ch) {
      run = 0;
      for (let i = 0; i < n; i++) {
        const a = Math.abs(x[i]);
        if (a > peak) peak = a;
        sum += x[i] * x[i];
        dc += x[i];
        run = a >= 0.999 ? run + 1 : 0;
        if (run >= 3) clipped++;
      }
    }
    if (ch[1])
      for (let i = 0; i < n; i++) {
        mid += (ch[0][i] + ch[1][i]) ** 2;
        side += (ch[0][i] - ch[1][i]) ** 2;
      }
    const out = {
      sec: b.duration,
      ch: ch.length,
      peak,
      rms: Math.sqrt(sum / n / ch.length),
      clipped,
      dc: Math.abs(dc / n / ch.length),
      width: side / (mid || 1),
    };
    if (loop) {
      // the engine plays 0.1 .. 0.1+loop: look at the step over the seam against the steps around it
      const s = Math.round(0.1 * SR),
        e = Math.round((0.1 + loop) * SR);
      let step = 0,
        around = 0,
        diff = 0,
        power = 0;
      for (const x of ch) {
        step = Math.max(step, Math.abs(x[s] - x[e - 1]));
        for (let i = -2400; i < 2400; i++)
          around = Math.max(around, i < 0 ? Math.abs(x[e + i] - x[e + i - 1]) : Math.abs(x[s + i + 1] - x[s + i]));
        for (let i = -1200; i < 1200; i++) {
          diff += (x[s + i] - x[e + i]) ** 2;
          power += x[s + i] ** 2;
        }
      }
      out.loop = { fits: n >= e + 1200, step, around, match: power > 1e-9 ? Math.sqrt(diff / power) : 0 };
    }
    return out;
  });
};
const spectrum = (b64) => {
  const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  return new OfflineAudioContext(2, 1, 48000).decodeAudioData(bin.buffer).then((b) => {
    const x = b.getChannelData(0),
      N = 4096,
      bins = new Float64Array(N / 2),
      level = [];
    for (let at = 0; at + N < x.length; at += N * 4) {
      const re = new Float64Array(N),
        im = new Float64Array(N);
      let p = 0;
      for (let i = 0; i < N; i++) {
        re[i] = x[at + i] * (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / N));
        p += x[at + i] ** 2;
      }
      level.push(10 * Math.log10(p / N + 1e-12));
      for (let i = 1, j = 0; i < N; i++) {
        let k = N >> 1;
        for (; j & k; k >>= 1) j ^= k;
        j ^= k;
        if (i < j) {
          [re[i], re[j]] = [re[j], re[i]];
        }
      }
      for (let len = 2; len <= N; len <<= 1)
        for (let i = 0; i < N; i += len)
          for (let k = 0; k < len / 2; k++) {
            const a = (-2 * Math.PI * k) / len,
              c = Math.cos(a),
              s = Math.sin(a),
              u = i + k,
              v = u + len / 2;
            const tr = re[v] * c - im[v] * s,
              ti = re[v] * s + im[v] * c;
            re[v] = re[u] - tr;
            im[v] = im[u] - ti;
            re[u] += tr;
            im[u] += ti;
          }
      for (let i = 0; i < N / 2; i++) bins[i] += re[i] ** 2 + im[i] ** 2;
    }
    const total = bins.reduce((a, v) => a + v, 0),
      hz = 48000 / N;
    const share = (a, z) => bins.reduce((s, v, i) => s + (i * hz >= a && i * hz < z ? v : 0), 0) / total;
    const max = Math.max(...level);
    // flatness 60 Hz..8 kHz: 1 = white noise, near 0 = tones and moans
    const part = [...bins].slice(Math.round(60 / hz), Math.round(8000 / hz));
    const flat =
      Math.exp(part.reduce((s, v) => s + Math.log(v + 1e-20), 0) / part.length) / (part.reduce((s, v) => s + v, 0) / part.length);
    return {
      low: share(0, 250),
      mid: share(250, 1000),
      high: share(1000, 4000),
      top: share(4000, 24000),
      flat,
      lull: level.filter((l) => l < max - 35).length / level.length,
    };
  });
};

const db = (v) => (20 * Math.log10(v + 1e-9)).toFixed(1).padStart(6);
let bytes = 0;
const areaBytes = {};
for (const n of names) {
  const f = join(dir, n + '.mp3');
  if (!existsSync(f)) {
    errors.push(`${n}: missing`);
    continue;
  }
  bytes += statSync(f).size;
  areaBytes[area(n)] = (areaBytes[area(n)] ?? 0) + statSync(f).size;
  const b64 = readFileSync(f).toString('base64');
  let m;
  try {
    m = await page.evaluate(measure, b64, loops[n] ?? 0);
  } catch (e) {
    errors.push(`${n}: does not decode (${e.message})`);
    continue;
  }
  const want = stereo.test(n) ? 2 : 1;
  const bad = (t) => errors.push(`${n}: ${t}`);
  if (m.peak < 0.03) bad(`almost silent, peak ${db(m.peak)} dB`);
  if (loops[n] === undefined && area(n) > 1 && m.peak > 0.7499) bad(`peak ${db(m.peak)} dB is above -2.5 dB`);
  if (m.clipped) bad(`clipped in ${m.clipped} places`);
  if (m.dc > 0.003) bad(`DC offset ${m.dc}`);
  if (m.ch !== want) bad(`${m.ch} channel(s), wanted ${want}`);
  if (want === 2 && m.width < 0.02) bad('stereo file but both sides are the same');
  let seam = '';
  if (loops[n]) {
    const l = m.loop;
    if (!l.fits) bad(`shorter than its loop length ${loops[n]} s`);
    if (l.step > Math.max(0.004, l.around * 1.1)) bad(`seam step ${l.step.toFixed(4)}, around it ${l.around.toFixed(4)}`);
    if (l.match > 0.35 && m.rms > 0.001 && l.around > 0.004) bad(`not periodic at ${loops[n]} s (${l.match.toFixed(2)})`);
    seam = `loop ${loops[n]} s, seam step ${l.step.toFixed(4)} (normal ${l.around.toFixed(4)}), mismatch ${(l.match * 100).toFixed(0)}%`;
  }
  console.log(
    `${n.padEnd(18)} ${m.sec.toFixed(2).padStart(6)} s  ch ${m.ch}  peak ${db(m.peak)}  rms ${db(m.rms)}  ${want === 2 ? 'side/mid ' + m.width.toFixed(2) + '  ' : ''}${seam}`,
  );
}
for (const f of existsSync(dir) ? readdirSync(dir) : [])
  if (f.endsWith('.mp3') && !names.includes(f.slice(0, -4))) errors.push(`${f}: not on the list`);
console.log('');
for (const n of new Set([...noHiss, ...Object.keys(lulls)])) {
  if (!existsSync(join(dir, n + '.mp3'))) continue;
  const s = await page.evaluate(spectrum, readFileSync(join(dir, n + '.mp3')).toString('base64'));
  const p = (v) => (v * 100).toFixed(1) + '%';
  console.log(
    `${n.padEnd(12)} <250 Hz ${p(s.low)}  250-1000 ${p(s.mid)}  1-4 kHz ${p(s.high)}  >4 kHz ${p(s.top)}  flatness ${s.flat.toExponential(1)} (1 = hiss)  silent for ${p(s.lull)} of the time`,
  );
  // the tube's edge lies above 1 kHz, but it is tones
  const lull = lulls[n];
  if (lull && s.lull < lull) errors.push(`${n}: silent for only ${p(s.lull)}, wanted ${p(lull)}`);
  if (!noHiss.includes(n)) continue;
  if (s.high + s.top > (n === 'tube_buzz' ? 0.15 : 0.08)) errors.push(`${n}: too much above 1 kHz, hiss-like`);
  if (s.flat > 0.05) errors.push(`${n}: spectrum too flat, hiss-like`);
}
await browser.close();
const mb = (b) => (b / 1e6).toFixed(2) + ' MB',
  deep = (areaBytes[3] ?? 0) + (areaBytes[4] ?? 0) + (areaBytes[5] ?? 0);
console.log(
  `\n${names.length} files, ${mb(bytes)}; ${Object.entries(areaBytes)
    .map(([a, b]) => `area ${a} ${mb(b)}`)
    .join(', ')}`,
);
if (bytes > LIMIT) errors.push(`total ${bytes} bytes is over ${LIMIT}`);
if ((areaBytes[2] ?? 0) > LABS_LIMIT) errors.push(`the Labs, ${areaBytes[2]} bytes, are over ${LABS_LIMIT}`);
if (deep > DEEP_LIMIT) errors.push(`areas 3 to 5, ${deep} bytes, are over ${DEEP_LIMIT}`);
if (errors.length) {
  console.error('\nFAILED\n' + errors.join('\n'));
  process.exit(1);
}
console.log('all sound checks passed');
