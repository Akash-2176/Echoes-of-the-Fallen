/* Development page for the Ridge audio (§8): live audition controls, and offline renders of every
   evidence scene through the shipped modules for tools/p2-audio.mjs (window.__audioLab). Not part
   of the production build. */
import level1 from '../src/story/level1.ink';
import { StoryBridge, type StoryLine } from '../src/story/bridge';
import { DUSK_TO_NIGHT_S, RIDGE_LAYOUT, VOICE_SAMPLE_RATE } from '../src/core/tuning';
import { AUDIO_LOOKAHEAD_S, RADIO } from '../src/core/tuning';
import { VoiceEngine } from '../src/audio/engine';
import { FOLEY_SHOT_NAMES, Foley, type FoleyShot, Heartbeat, SURFACES, type Surface, heartRate } from '../src/audio/foley';
import { Mix, type Vec3, loopNoise } from '../src/audio/mix';
import { Gust, Music, RIDGE_TOWERS, dreadFrom } from '../src/audio/music';
import { Radio, buildProgramme, buildRadioChain, radioMix } from '../src/audio/radio';
import { ROOM_NAMES, type RoomName } from '../src/audio/reverb-ir';
import { RidgeAudio } from '../src/audio/ridge-audio';
import { speakerLine } from '../src/audio/voices';

const FS = VOICE_SAMPLE_RATE;
const GATE: Vec3 = { x: RIDGE_LAYOUT.gate[0], y: 1.52, z: RIDGE_LAYOUT.gate[1] };
const NORTH: Vec3 = { x: 0, y: 0, z: -1 };

/* ---------- Story lines for the radio (from the ink script) ---------- */

function radioLines(stitch: 'broadcast' | 'presenter', signalComplete = false): StoryLine[] {
  const story = new StoryBridge(level1);
  if (signalComplete) story.set('signal_complete', true);
  return story.run(`gate.${stitch}`).lines.filter((l) => l.via === 'radio');
}

/* ---------- Offline renders ---------- */

type Tick = (t: number, until: number) => void;
interface Rendered { buf: AudioBuffer; renderMs: number; jsMs: number; info: Record<string, unknown> }

async function runOffline(seconds: number, setup: (ctx: OfflineAudioContext) => Promise<{ tick?: Tick; info?: Record<string, unknown> }>, stepS = 0.1): Promise<Rendered> {
  const ctx = new OfflineAudioContext({ numberOfChannels: 2, length: Math.ceil(seconds * FS), sampleRate: FS });
  const { tick, info = {} } = await setup(ctx);
  let jsMs = 0;
  if (tick) {
    tick(0, stepS + AUDIO_LOOKAHEAD_S);
    for (let t = stepS; t < seconds; t += stepS) {
      const at = t;
      void ctx.suspend(at).then(() => {
        const a = performance.now();
        tick(at, at + stepS + AUDIO_LOOKAHEAD_S);
        jsMs += performance.now() - a;
        void ctx.resume();
      });
    }
  }
  const t0 = performance.now();
  const buf = await ctx.startRendering();
  return { buf, renderMs: performance.now() - t0, jsMs, info };
}

/** Steps of the player walking: one every interval from `from`, surfaces cycling. */
function walker(foley: Foley, surfaces: readonly Surface[], intervalS: number, from = 0.5, perSurface = Infinity, gapS = 0) {
  let next = from;
  let n = 0;
  return (until: number): void => {
    while (next < until) {
      const k = Math.floor(n / perSurface) % surfaces.length;
      foley.step(surfaces[k] as Surface, undefined, next);
      n++;
      next += intervalS + (n % perSurface === 0 ? gapS : 0);
    }
  };
}

const SCENES: Record<string, () => Promise<Rendered>> = {
  /* The Ridge at full night: the wind-driven drone and the four broken towers from the gate. */
  'ridge-drone-night': () => runOffline(30, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    const music = new Music(ctx, mix.bus.music);
    music.setListener(GATE, NORTH);
    music.setNight(1, 0);
    return { tick: (_t, u) => music.schedule(u) };
  }),
  /* Dread rising from 0 to 1 over 30 s, with the rain following it (§6). */
  'dread-ramp': () => runOffline(40, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    const gust = new Gust(ctx);
    const music = new Music(ctx, mix.bus.music, { gust });
    const foley = new Foley(ctx, { sfx: mix.bus.sfx, ambience: mix.bus.ambience, body: mix.bus.body }, { gust, dreadSignal: music.dreadSignal });
    music.setListener(GATE, NORTH);
    music.setNight(0.6, 0);
    const steps: { t: number; dread: number }[] = [];
    return {
      info: { steps },
      tick: (t, u) => {
        const d = Math.max(0, Math.min(1, (t - 5) / 30));
        if (Math.abs(d - music.dread) > 1e-6 || t === 0) { music.setDread(d, t); steps.push({ t, dread: d }); }
        music.schedule(u); foley.schedule(u);
      },
    };
  }, 0.5),
  /* Every surface, eight steps each at walking pace, a pause between surfaces. */
  'foley-steps': () => runOffline(SURFACES.length * (8 * 0.5 + 1) + 1, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'guardHut' });
    const foley = new Foley(ctx, { sfx: mix.bus.sfx, ambience: mix.bus.ambience, body: mix.bus.body });
    foley.setRain(0);
    const walk = walker(foley, SURFACES, 0.5, 0.5, 8, 1);
    return { info: { surfaces: SURFACES, stepsPerSurface: 8, intervalS: 0.5, gapS: 1 }, tick: (_t, u) => walk(u) };
  }),
  /* Rain on the ground and the jacket, and wind on the gusts, the rain rising mid-way. */
  'rain-and-wind': () => runOffline(30, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    const gust = new Gust(ctx);
    const foley = new Foley(ctx, { sfx: mix.bus.sfx, ambience: mix.bus.ambience, body: mix.bus.body }, { gust });
    foley.setRain(0.3, 0);
    foley.setRain(0.9, 15);
    foley.setWind(1.2, 0);
    return {};
  }),
  /* Vorne's four-line loop and the fifth line (signal complete), through the radio chain. */
  'radio-broadcast': async () => {
    const programme = buildProgramme(radioLines('broadcast', true));
    return runOffline(programme.durationS, async (ctx) => {
      const radio = await Radio.create(ctx, ctx.destination, { programmes: { ashmoor: programme }, dialKHz: RADIO.stations.ashmoor, signals: { ashmoor: 0.75 }, loop: false });
      radio.crackle(0.15, 0);
      return { info: { lines: programme.lines, dialKHz: radio.dial } };
    });
  },
  /* From static to the presenter naming the date. */
  'radio-tuning-sweep': async () => {
    const presenter = buildProgramme(radioLines('presenter'));
    const ashmoor = buildProgramme(radioLines('broadcast'));
    const first = presenter.lines[0];
    if (!first) throw new Error('no presenter line');
    const dateWord = speakerLine('presenter', first.text).speech.words.find((w) => /friday/i.test(w.word));
    const arrive = first.startS + (dateWord?.start ?? 2);
    const from = 1300;
    return runOffline(first.endS + 1.2, async (ctx) => {
      const radio = await Radio.create(ctx, ctx.destination, { programmes: { hollow: presenter, ashmoor }, dialKHz: from, signals: { hollow: 1, ashmoor: 0.6 }, loop: false });
      radio.sweep(from, RADIO.stations.hollow, arrive - 0.3, 0.3);
      return { info: { fromKHz: from, toKHz: RADIO.stations.hollow, sweepStartS: 0.3, sweepEndS: arrive, line: first } };
    });
  },
  /* The heartbeat as Resolve falls from 100 to 0 over 20 s. */
  heartbeat: () => runOffline(22, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    const hb = new Heartbeat(ctx, mix.bus.body);
    const beats: { t: number; bpm: number; strength: number }[] = [];
    hb.onBeat = (t, s) => beats.push({ t: +t.toFixed(4), bpm: +hb.rate.toFixed(1), strength: +s.toFixed(3) });
    return {
      info: { beats },
      tick: (t, u) => {
        const resolve = Math.max(0, 100 - t * 5);
        hb.setRate(heartRate(resolve, 0)); hb.setResolve(resolve, t); mix.setResolve(resolve, t);
        hb.schedule(u);
      },
    };
  }),
  /* The opening drive: engine from idle to cruise, tyres on gravel, rain on the roof, wipers,
     and the car radio carrying the broadcast. */
  'car-drive': async () => {
    const programme = buildProgramme(radioLines('broadcast'));
    return runOffline(30, async (ctx) => {
      const mix = new Mix(ctx, ctx.destination, { room: 'car' });
      const foley = new Foley(ctx, { sfx: mix.bus.sfx, ambience: mix.bus.ambience, body: mix.bus.body });
      foley.setRainMode('car', 0);
      foley.setRain(0.5, 0);
      foley.startCar(0);
      foley.setCar({ rpm: 800, speedMps: 0, wipers: true }, 0);
      const radio = await Radio.create(ctx, mix.bus.radio, { programmes: { ashmoor: programme }, dialKHz: RADIO.stations.ashmoor, signals: { ashmoor: 0.7 }, loop: false });
      return {
        info: { radioLines: programme.lines },
        tick: (t, u) => {
          const k = Math.max(0, Math.min(1, (t - 3) / 8));
          foley.setCar({ rpm: 800 + 1500 * k, speedMps: 14 * k }, t);
          foley.schedule(u); radio.schedule(u);
        },
      };
    }, 0.25);
  },
  /* Level calibration: one dialogue line on the dialogue bus. */
  'level-dialogue': async () => {
    const { job, speech } = speakerLine('maren', 'Still open. There you are.');
    return runOffline(speech.durationS + 0.3, async (ctx) => {
      const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
      mix.setSendDb('dialogue', -120);
      await VoiceEngine.create(ctx, mix.bus.dialogue, job);
      return {};
    });
  },
  /* Level calibration: the music bus at dusk (drone and towers), and the same while speaking. */
  'level-drone': () => levelDrone(false),
  'level-drone-ducked': () => levelDrone(true),
  'level-dread': () => runOffline(30, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    mix.setSendDb('music', -120);
    const music = new Music(ctx, mix.bus.music);
    music.setListener(GATE, NORTH);
    music.setDread(1, 0);
    return { info: { note: 'dread at 1 from t=0 (rises with its time constant); drone included' }, tick: (_t, u) => music.schedule(u) };
  }),
  /* Radio band check: white noise straight into the receiver plus its own static. */
  'radio-band': () => runOffline(6, async (ctx) => {
    const chain = buildRadioChain(ctx, ctx.destination);
    chain.apply(radioMix(RADIO.stations.ashmoor, { ashmoor: 1, hollow: 1 }), 0, 0.001);
    const src = ctx.createBufferSource();
    const n = Math.round(6 * FS);
    const b = ctx.createBuffer(1, n, FS);
    const d = b.getChannelData(0);
    let s = 0x1234567;
    for (let i = 0; i < n; i++) { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; d[i] = (s / 4294967296 * 2 - 1) * 0.3; }
    src.buffer = b;
    src.connect(chain.direct);
    src.start(0);
    return {};
  }),
  /* The full Ridge mix for the CPU budget (§8: under 15 % of one core): drone, dread, towers,
     rain, wind, steps, breathing, heartbeat, room reverb and two radio stations speaking. */
  'cpu-full-mix': () => runOffline(60, async (ctx) => {
    const audio = await RidgeAudio.create(ctx, ctx.destination, { room: 'ridge' });
    audio.setListener(GATE, NORTH);
    const radio = await audio.createRadio({ programmes: { ashmoor: buildProgramme(radioLines('broadcast')) }, dialKHz: RADIO.stations.ashmoor, signals: { ashmoor: 0.8 } });
    const walk = walker(audio.foley, ['gravel', 'grass'], 0.5, 0.3, 6);
    return {
      info: { scene: 'RidgeAudio (drone, towers, dread, rain, wind, steps, breathing, heartbeat, ridge room) + radio voice (Vorne loop)' },
      tick: (t, u) => {
        const resolve = Math.max(20, 100 - t * 1.5);
        audio.setState({ resolve, night: Math.min(1, t / 60), exertion: t > 20 && t < 30 ? 1 - (t - 20) / 10 : 0, walkerDistanceM: t > 40 ? 60 - (t - 40) * 2 : Infinity }, t);
        if (Math.abs(t - 10) < 1e-6) radio.crackle(0.4, t);
        walk(u);
        audio.update(u);
      },
    };
  }, 0.25),
};

/* CPU breakdown: each part of the full mix alone for 20 s (render wall time / audio time). */
const PART_S = 20;
const busesTo = (d: AudioNode) => ({ sfx: d, ambience: d, body: d });
const CPU_PARTS: Record<string, (ctx: OfflineAudioContext) => Promise<{ tick?: Tick }>> = {
  empty: async (ctx) => { const c = new ConstantSourceNode(ctx, { offset: 0 }); c.connect(ctx.destination); c.start(); return {}; },
  'mix-ridge-room': async (ctx) => { loopNoise(ctx, 'pink', 'cpu').connect(new Mix(ctx, ctx.destination, { room: 'ridge' }).bus.sfx); return {}; },
  'mix-car-room': async (ctx) => { loopNoise(ctx, 'pink', 'cpu').connect(new Mix(ctx, ctx.destination, { room: 'car' }).bus.sfx); return {}; },
  music: async (ctx) => { const m = new Music(ctx, ctx.destination); m.setListener(GATE, NORTH); m.setDread(0.6, 0); return { tick: (_t, u) => m.schedule(u) }; },
  'rain-wind': async (ctx) => { const g = new Gust(ctx); new Foley(ctx, busesTo(ctx.destination), { gust: g }); return {}; },
  'steps-breath-heartbeat': async (ctx) => {
    const f = new Foley(ctx, busesTo(ctx.destination)); f.setRain(0); f.setExertion(0.8);
    const hb = new Heartbeat(ctx, ctx.destination); hb.setRate(110);
    const walk = walker(f, ['gravel', 'grass'], 0.5, 0.3);
    return { tick: (_t, u) => { walk(u); f.schedule(u); hb.schedule(u); } };
  },
  'radio-2-stations': async (ctx) => {
    await Radio.create(ctx, ctx.destination, { programmes: { ashmoor: buildProgramme(radioLines('broadcast')), hollow: buildProgramme(radioLines('presenter')) }, dialKHz: RADIO.stations.ashmoor, loop: false });
    return {};
  },
};
for (const [k, f] of Object.entries(CPU_PARTS)) SCENES[`cpu-part:${k}`] = () => runOffline(PART_S, f, 0.25);

function levelDrone(ducked: boolean): Promise<Rendered> {
  return runOffline(30, async (ctx) => {
    const mix = new Mix(ctx, ctx.destination, { room: 'ridge' });
    mix.setSendDb('music', -120);
    const music = new Music(ctx, mix.bus.music);
    music.setListener(GATE, NORTH);
    if (ducked) mix.speaking(true, 0);
    return { tick: (_t, u) => music.schedule(u) };
  });
}

function toBase64(f: Float32Array): string {
  const bytes = new Uint8Array(f.buffer, f.byteOffset, f.byteLength);
  let s = '';
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}

async function render(name: string, withAudio = true) {
  const scene = SCENES[name];
  if (!scene) throw new Error(`no scene ${name}`);
  const r = await scene();
  const L = r.buf.getChannelData(0), R = r.buf.getChannelData(1);
  return {
    name, sampleRate: r.buf.sampleRate, length: r.buf.length, audioS: r.buf.length / r.buf.sampleRate,
    renderMs: r.renderMs, jsMs: r.jsMs, info: r.info,
    left: withAudio ? toBase64(L) : '', right: withAudio ? toBase64(R) : '',
  };
}

/* ---------- Live ---------- */

let live: { ctx: AudioContext; audio: RidgeAudio; radio: Radio | null; timer: number } | null = null;

async function startLive(): Promise<RidgeAudio> {
  if (live) return live.audio;
  const ctx = new AudioContext({ latencyHint: 'interactive' });
  await ctx.resume();
  const audio = await RidgeAudio.create(ctx, ctx.destination, { room: 'ridge' });
  audio.setListener(GATE, NORTH);
  const timer = window.setInterval(() => {
    audio.update();
    const onair = document.getElementById('onair');
    if (onair && live?.radio) onair.textContent = live.radio.nowPlaying('ashmoor')?.text ?? live.radio.nowPlaying('hollow')?.text ?? '';
  }, 50);
  live = { ctx, audio, radio: null, timer };
  return audio;
}

/** Live render load: the full Ridge mix in a real AudioContext for `seconds`, read from
 *  AudioContext.renderCapacity where Chrome provides it. */
async function liveCapacity(seconds: number): Promise<Record<string, unknown>> {
  const audio = await startLive();
  const ctx = live?.ctx as AudioContext;
  const radio = await audio.createRadio({ programmes: { ashmoor: buildProgramme(radioLines('broadcast')), hollow: buildProgramme(radioLines('presenter')) }, dialKHz: RADIO.stations.ashmoor, signals: { ashmoor: 0.8 } });
  if (live) live.radio = radio;
  audio.setState({ resolve: 40, night: 1, exertion: 0.6, walkerDistanceM: 20 });
  const walk = walker(audio.foley, ['gravel', 'grass'], 0.5, ctx.currentTime + 0.2);
  const stepTimer = window.setInterval(() => walk(ctx.currentTime + AUDIO_LOOKAHEAD_S), 50);
  type Cap = { start(o: { updateInterval: number }): void; stop(): void; addEventListener(t: 'update', f: (e: Event & { averageLoad: number; peakLoad: number; underrunRatio: number }) => void): void };
  const cap = (ctx as unknown as { renderCapacity?: Cap }).renderCapacity;
  const samples: { averageLoad: number; peakLoad: number; underrunRatio: number }[] = [];
  if (cap) {
    cap.addEventListener('update', (e) => samples.push({ averageLoad: e.averageLoad, peakLoad: e.peakLoad, underrunRatio: e.underrunRatio }));
    cap.start({ updateInterval: 1 });
  }
  await new Promise((r) => setTimeout(r, seconds * 1000));
  cap?.stop();
  window.clearInterval(stepTimer);
  return { available: !!cap, sampleRate: ctx.sampleRate, baseLatency: ctx.baseLatency, state: ctx.state, samples };
}

/* ---------- Controls ---------- */

const $ = <T extends HTMLElement>(id: string): T => document.getElementById(id) as T;
const num = (id: string): number => Number($<HTMLInputElement>(id).value);

function wire(): void {
  $('start').onclick = () => void startLive();
  const state = (): void => {
    live?.audio.setState({ resolve: num('resolve'), night: num('night') / 100, exertion: num('exertion') / 100, walkerDistanceM: num('walker') >= 60 ? Infinity : num('walker') });
    live?.audio.foley.setWind(num('wind') / 100);
  };
  for (const id of ['resolve', 'night', 'walker', 'exertion', 'wind']) $(id).oninput = state;
  const towers = $('towers');
  RIDGE_TOWERS().forEach((_t, i) => {
    const l = document.createElement('label');
    l.innerHTML = `<input type="checkbox"> tower ${i + 1} repaired`;
    (l.firstChild as HTMLInputElement).onchange = (e) => live?.audio.music.setTowerRepaired(i, (e.target as HTMLInputElement).checked);
    towers.append(l);
  });
  const room = $<HTMLSelectElement>('room');
  for (const r of ROOM_NAMES) room.append(new Option(r, r));
  room.onchange = () => live?.audio.mix.setRoom(room.value as RoomName);
  $<HTMLSelectElement>('rainmode').onchange = (e) => live?.audio.foley.setRainMode((e.target as HTMLSelectElement).value as 'outdoor' | 'car' | 'indoor');
  const foley = $('foley');
  const shoot = (name: FoleyShot): void => {
    if (!live) return;
    const params = name === 'flashlight-click' ? { on: true } : name === 'keycard-beep' ? { accepted: true } : {};
    live.audio.foley.play(name, name.startsWith('step-') ? undefined : { x: GATE.x + 1.5, y: GATE.y, z: GATE.z - 1 }, params);
    if (name === 'tower-repair') live.audio.music.setTowerRepaired(0, true);
  };
  for (const n of FOLEY_SHOT_NAMES) { const b = document.createElement('button'); b.textContent = n; b.onclick = () => shoot(n); foley.append(b); }
  const hum = document.createElement('button');
  hum.textContent = 'hum (lit room)';
  let stopHum: ((at?: number) => void) | null = null;
  hum.onclick = () => { if (!live) return; if (stopHum) { stopHum(); stopHum = null; } else stopHum = live.audio.foley.hum({ x: GATE.x - 2, y: 2, z: GATE.z }); };
  foley.append(hum);
  $('car').onclick = () => { live?.audio.foley.startCar(); live?.audio.foley.setRainMode('car'); live?.audio.mix.setRoom('car'); };
  const car = (): void => live?.audio.foley.setCar({ rpm: num('rpm'), speedMps: num('speed'), wipers: $<HTMLInputElement>('wipers').checked });
  for (const id of ['rpm', 'speed', 'wipers']) $(id).oninput = car;
  $('radio').onclick = async () => {
    const audio = await startLive();
    if (!live || live.radio) return;
    live.radio = await audio.createRadio({ programmes: { ashmoor: buildProgramme(radioLines('broadcast')), hollow: buildProgramme(radioLines('presenter')) }, dialKHz: num('dial') });
  };
  const dial = (): void => { $('dialv').textContent = String(num('dial')); live?.radio?.setDial(num('dial')); };
  $('dial').oninput = dial;
  $('signal').oninput = () => live?.radio?.setSignal(num('signal') / 100);
  $('crackle').oninput = () => live?.radio?.crackle(num('crackle') / 100);
  $('sweep').onclick = () => live?.radio?.sweep(live.radio.dial, RADIO.stations.hollow, 4);
  dial();
  const keys: Record<string, FoleyShot> = { '1': 'step-gravel', '2': 'step-grass', '3': 'step-metal', '4': 'step-wood', '5': 'step-linoleum', '6': 'step-puddle', f: 'flashlight-click', b: 'battery-pickup', t: 'tower-repair', k: 'keycard-beep', r: 'radio-static-click' };
  window.addEventListener('keydown', (e) => {
    const k = e.key.toLowerCase();
    const shot = keys[k];
    if (shot) shoot(shot);
    if (k === 's') live?.radio?.sweep(live.radio.dial, RADIO.stations.hollow, 4);
  });
}

wire();
(window as unknown as Record<string, unknown>).__audioLab = {
  scenes: Object.keys(SCENES), render, liveCapacity, duskToNightS: DUSK_TO_NIGHT_S,
  dreadFrom,
};
document.title = 'audio lab ready';
