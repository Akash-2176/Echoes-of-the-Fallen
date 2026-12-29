/**
 * All sound of the game: positioned effects, stereo beds, rooms, danger, letter voices.
 * Plain Web Audio. Silence is the base: nothing plays unless the game asks for it.
 *
 * Loops: every loop file holds 0.1 s of its own end before the loop body and 0.1 s of its start
 * after it. Any window of exactly LOOP_LENGTH seconds is therefore seamless, whatever delay the
 * browser's MP3 decoder adds or trims.
 */
import { TIER } from '../render/tier';
export type Bus = 'sfx' | 'ambience' | 'music' | 'letters';
export type Room =
  'outdoor' | 'car' | 'hut' | 'shed' | 'lift' | 'corridor' | 'lab' | 'office' | 'vault' | 'ward' | 'chapel' | 'hall' | 'white';
/** Area 1 comes with load(), the others with loadLate() */
export type Area = 2 | 3 | 4 | 5;
/** which music bed runs under danger: one for each area */
export type Theme = 'gate' | 'labs' | 'wards' | 'core' | 'echo';
export type Vec = readonly [number, number, number];
export interface PlayOpts {
  pos?: Vec;
  gain?: number;
  rate?: number;
  bus?: Bus;
  delay?: number;
}
export interface LoopHandle {
  setGain(v: number, sec?: number): void;
  setRate(v: number, sec?: number): void;
  setPos(p: Vec): void;
  stop(fadeSec?: number): void;
}
export type Voice = 'maren' | 'tess' | 'vorne' | 'radio' | 'system' | 'echo' | 'father' | 'carl' | 'archivist' | 'helen';

interface Def {
  /** mix level */
  g: number;
  /** distance in metres at which a positioned sound still has full level */
  ref?: number;
  /** how fast it falls after that (1 = inverse distance) */
  roll?: number;
  bus?: Bus;
  /** number of files name_1..name_n */
  n?: number;
  /** random pitch, +- this share */
  vary?: number;
  /** length of the loop body in seconds */
  loop?: number;
  /** reverb send */
  wet?: number;
  /** without a position it still belongs to the world outside, so rooms muffle it */
  outside?: boolean;
  /** a mono loop around the player: spread it over both ears */
  wide?: boolean;
  /** alternate a little left and right when it has no position (own feet) */
  feet?: boolean;
  /** never dropped when many sounds play */
  keep?: boolean;
  /** first needed in this later area: load() skips it, loadLate() brings it for this area and all after it */
  area?: Area;
}

const DEFS: Readonly<Record<string, Def>> = {
  step_snow: { g: 0.9, ref: 1.5, n: 6, vary: 0.05, wet: 0.5, feet: true },
  step_wood: { g: 0.75, ref: 1.5, n: 5, vary: 0.05, wet: 0.8, feet: true },
  step_concrete: { g: 0.85, ref: 1.5, n: 5, vary: 0.05, wet: 0.9, feet: true },
  wind_far: { g: 0.7, loop: 60, bus: 'ambience', wet: 0, outside: true },
  wind_gust: { g: 0.55, ref: 12, n: 3, vary: 0.06, bus: 'ambience', wet: 0.1, outside: true },
  trees_creak: { g: 0.6, ref: 7, n: 3, vary: 0.08, bus: 'ambience', wet: 0.8, outside: true },
  car_engine: { g: 0.6, ref: 4, loop: 9, wet: 0.5, wide: true },
  car_engine_high: { g: 0.6, ref: 4, loop: 9, wet: 0.5, wide: true },
  car_stop: { g: 0.6, ref: 4, vary: 0.01, wide: true },
  car_door: { g: 0.8, ref: 4, vary: 0.02 },
  tyres_snow: { g: 0.6, ref: 3, loop: 8, wet: 0.3, wide: true },
  handbrake: { g: 0.5, ref: 2, vary: 0.02 },
  hut_stove: { g: 0.9, ref: 1.6, loop: 16, bus: 'ambience', wet: 0.6 },
  brazier: { g: 1.2, ref: 3, loop: 16, bus: 'ambience', wet: 0.5 },
  lamp_on: { g: 0.9, ref: 6, vary: 0.05, wet: 1.2, keep: true },
  door_open: { g: 0.7, ref: 2.5, vary: 0.02 },
  paper: { g: 0.45, ref: 1.5, vary: 0.02 },
  pickup: { g: 0.5, ref: 1.5, vary: 0.04 },
  gate_open: { g: 0.95, ref: 5, vary: 0, wet: 1.2, keep: true },
  generator_start: { g: 1, ref: 5, vary: 0, wet: 1, keep: true },
  generator: { g: 0.85, ref: 4, loop: 10, wet: 0.8 },
  fuse_in: { g: 0.8, ref: 2, vary: 0.02 },
  lever: { g: 0.85, ref: 2.5, vary: 0.02 },
  lift_doors: { g: 0.85, ref: 4, vary: 0.01, keep: true },
  lift_run: { g: 0.6, ref: 4, loop: 9, wet: 0.7, wide: true },
  camera_raise: { g: 0.5, ref: 1.2, vary: 0.03, wet: 0.4 },
  camera_lower: { g: 0.5, ref: 1.2, vary: 0.03, wet: 0.4 },
  shutter: { g: 0.95, ref: 2.5, vary: 0.01, wet: 1.5, keep: true },
  film_wind: { g: 0.5, ref: 1.2, vary: 0.02, wet: 0.6 },
  camera_empty: { g: 0.55, ref: 1.2, vary: 0.02, wet: 0.6 },
  vanish: { g: 1, ref: 5, vary: 0.02, wet: 1.4, keep: true },
  appear: { g: 0.9, ref: 5, vary: 0.02, wet: 1.2, keep: true },
  walker_step: { g: 0.95, ref: 4.5, n: 4, vary: 0.05, wet: 0.7, keep: true },
  walker_breath: { g: 1.2, ref: 1.8, loop: 13, wet: 0.5 },
  walker_near: { g: 0.7, ref: 6, vary: 0.02, wet: 0.4, keep: true },
  walker_scream: { g: 0.9, ref: 9, vary: 0.02, wet: 1.2, keep: true },
  walker_freeze: { g: 0.85, ref: 5, vary: 0.02, wet: 1, keep: true },
  caught: { g: 1, ref: 8, vary: 0, wet: 0, keep: true },
  heartbeat: { g: 0.75, loop: 8, wet: 0, keep: true },
  tension: { g: 0.6, loop: 28, bus: 'music', wet: 0, keep: true },
  relief: { g: 0.6, vary: 0, bus: 'music', wet: 0, keep: true },
  storm: { g: 0.85, loop: 24, bus: 'ambience', wet: 0, outside: true },
  owl: { g: 0.75, ref: 14, n: 3, vary: 0.04, bus: 'ambience', wet: 0.9, outside: true },
  raven: { g: 0.7, ref: 14, n: 2, vary: 0.05, bus: 'ambience', wet: 0.9, outside: true },
  wolf: { g: 1.1, ref: 60, n: 2, vary: 0.04, bus: 'ambience', wet: 1, outside: true },
  snow_fall: { g: 0.75, ref: 4, n: 2, vary: 0.1, bus: 'ambience', wet: 0.6, outside: true },
  rustle: { g: 0.6, ref: 1.5, n: 3, vary: 0.1, wet: 0.3 },
  fence: { g: 0.5, ref: 5, n: 2, vary: 0.08, bus: 'ambience', wet: 0.8, outside: true },
  ice: { g: 0.7, ref: 3, n: 2, vary: 0.08, wet: 0.9 },
  fall_thud: { g: 1, ref: 4, vary: 0.03, wet: 0.8, keep: true },
  sparks: { g: 0.7, ref: 2.5, n: 3, vary: 0.08, wet: 0.8 },
  generator_cough: { g: 0.95, ref: 4, vary: 0.02, wet: 0.9, keep: true },
  phone_ring: { g: 0.55, ref: 2.5, vary: 0, wet: 0.7, keep: true },
  phone_pick: { g: 0.7, ref: 1.5, vary: 0.02, wet: 0.5 },
  film_load: { g: 0.6, ref: 1.2, vary: 0.01, wet: 0.4 },
  key: { g: 0.5, ref: 3, n: 14, wet: 0.3, bus: 'letters' },
  key_space: { g: 0.5, ref: 3, n: 3, wet: 0.3, bus: 'letters' },
  key_return: { g: 0.5, ref: 3, wet: 0.3, bus: 'letters' },
  sting_soft: { g: 0.6, vary: 0, bus: 'music', wet: 0, keep: true },
  theme: { g: 0.8, vary: 0, bus: 'music', wet: 0, keep: true },

  // ---- Area 2, the Labs
  step_tile: { g: 0.8, ref: 1.5, n: 5, vary: 0.05, wet: 0.9, feet: true, area: 2 },
  tube_buzz: { g: 0.35, ref: 1.2, roll: 1.4, loop: 4, bus: 'ambience', wet: 0.2, area: 2 },
  tube_start: { g: 0.6, ref: 3.5, n: 3, vary: 0.04, bus: 'ambience', wet: 0.9, area: 2 },
  breaker_on: { g: 1, ref: 4, vary: 0.01, wet: 1.1, keep: true, area: 2 },
  breaker_trip: { g: 1, ref: 5, vary: 0.01, wet: 1.2, keep: true, area: 2 },
  power_up: { g: 0.85, ref: 6, vary: 0, wet: 1, keep: true, area: 2 },
  door_steel: { g: 0.85, ref: 3.5, vary: 0.02, wet: 1, area: 2 },
  door_locked: { g: 0.75, ref: 2.5, vary: 0.02, wet: 0.9, area: 2 },
  door_unlock: { g: 0.85, ref: 3.5, vary: 0.02, wet: 1, keep: true, area: 2 },
  sealed_open: { g: 0.9, ref: 4.5, vary: 0.01, wet: 1, keep: true, area: 2 },
  key_take: { g: 0.55, ref: 1.5, n: 1, vary: 0.02, wet: 0.6, area: 2 },
  key_turn: { g: 0.7, ref: 2, vary: 0.02, wet: 0.8, area: 2 },
  book_page: { g: 0.45, ref: 1.5, n: 2, vary: 0.04, wet: 0.4, area: 2 },
  tape_click: { g: 0.7, ref: 1.8, vary: 0.02, wet: 0.7, area: 2 },
  tape_run: { g: 0.45, ref: 1.4, roll: 1.2, loop: 6, wet: 0.3, area: 2 },
  mold_breath: { g: 0.7, ref: 1.6, loop: 8, wet: 0.5, area: 2 },
  mold_scrape: { g: 0.8, ref: 5, n: 4, vary: 0.05, wet: 1.2, keep: true, area: 2 },
  mold_open: { g: 0.95, ref: 4, vary: 0.04, wet: 0.8, keep: true, area: 2 },
  mold_shriek: { g: 0.85, ref: 7, n: 2, vary: 0.04, wet: 1.1, keep: true, area: 2 },
  mold_crawl: { g: 0.7, ref: 4.5, n: 5, vary: 0.08, wet: 0.9, area: 2 },
  mold_settle: { g: 0.7, ref: 3, vary: 0.05, wet: 0.8, area: 2 },
  mold_burn: { g: 0.9, ref: 5, vary: 0.03, wet: 1, keep: true, area: 2 },
  wheel_turn: { g: 0.8, ref: 3, vary: 0.02, wet: 0.9, area: 2 },
  hatch_open: { g: 0.95, ref: 4, vary: 0.01, wet: 1.1, keep: true, area: 2 },
  purge: { g: 0.85, ref: 5, vary: 0.01, wet: 0.8, keep: true, area: 2 },
  cell_hum: { g: 0.45, ref: 3, loop: 8, bus: 'ambience', wet: 0.3, area: 2 },
  glass_tap: { g: 0.8, ref: 3, n: 2, vary: 0.05, wet: 0.9, keep: true, area: 2 },
  settle: { g: 0.6, ref: 8, n: 5, vary: 0.06, bus: 'ambience', wet: 1.3, area: 2 },
  lift_arrive: { g: 0.85, ref: 4, vary: 0.01, wet: 0.8, wide: true, keep: true, area: 2 },
  chase_low: { g: 0.65, loop: 16, bus: 'music', wet: 0, keep: true, area: 2 },

  // ---- Area 3, the Wards
  wraith_near: { g: 0.7, ref: 3, loop: 10, wet: 0.7, keep: true, area: 3 },
  wraith_call: { g: 0.75, ref: 9, n: 2, vary: 0.03, wet: 1.2, keep: true, area: 3 },
  wraith_burn: { g: 0.9, ref: 5, vary: 0.03, wet: 1, keep: true, area: 3 },
  wraith_take: { g: 0.95, ref: 6, vary: 0.01, wet: 0.7, keep: true, area: 3 },
  candle_light: { g: 0.6, ref: 1.5, vary: 0.02, wet: 0.6, area: 3 },
  cell_knock: { g: 0.9, ref: 4, vary: 0.01, wet: 1.2, keep: true, area: 3 },
  cell_bolt: { g: 0.85, ref: 3, vary: 0.02, wet: 1, area: 3 },
  cell_open: { g: 0.9, ref: 4, vary: 0.02, wet: 1.1, keep: true, area: 3 },
  code_key: { g: 0.6, ref: 1.5, vary: 0.03, wet: 0.6, area: 3 },
  code_wrong: { g: 0.6, ref: 2, vary: 0, wet: 0.7, keep: true, area: 3 },
  code_open: { g: 0.85, ref: 3, vary: 0.01, wet: 0.9, keep: true, area: 3 },
  pump_beep: { g: 0.5, ref: 2, loop: 4, wet: 0.7, area: 3 },
  pump_off: { g: 0.7, ref: 2, vary: 0, wet: 0.8, keep: true, area: 3 },
  bed_creak: { g: 0.65, ref: 2.5, n: 2, vary: 0.05, wet: 1, area: 3 },
  sheet_pull: { g: 0.6, ref: 1.8, vary: 0.02, wet: 0.7, area: 3 },
  file_open: { g: 0.5, ref: 1.5, vary: 0.03, wet: 0.5, area: 3 },
  keys_ring: { g: 0.55, ref: 1.6, vary: 0.03, wet: 0.7, area: 3 },
  door_wood: { g: 0.8, ref: 3, vary: 0.03, wet: 1, area: 3 },
  lamps_die: { g: 0.95, ref: 10, vary: 0, wet: 1.2, keep: true, area: 3 },
  tv_noise: { g: 0.45, ref: 1.8, roll: 1.2, loop: 8, bus: 'ambience', wet: 0.5, area: 3 },
  bed_wards: { g: 0.6, loop: 24, bus: 'music', wet: 0, keep: true, area: 3 },

  // ---- Area 4, the Core
  core_beat: { g: 0.95, ref: 14, vary: 0, wet: 0.8, keep: true, area: 4 },
  core_idle: { g: 0.5, ref: 10, loop: 12, bus: 'ambience', wet: 0.5, area: 4 },
  still_scrape: { g: 0.8, ref: 5, n: 4, vary: 0.05, wet: 1.1, keep: true, area: 4 },
  still_crack: { g: 0.85, ref: 4, vary: 0.05, wet: 1, keep: true, area: 4 },
  still_take: { g: 0.95, ref: 6, vary: 0.01, wet: 0.6, keep: true, area: 4 },
  valve_turn: { g: 0.7, ref: 2.5, loop: 4, wet: 0.8, area: 4 },
  valve_notch: { g: 0.75, ref: 2.5, vary: 0.02, wet: 0.9, area: 4 },
  horn_wrong: { g: 0.85, ref: 12, vary: 0, wet: 1.1, keep: true, area: 4 },
  bridge_down: { g: 0.95, ref: 8, vary: 0, wet: 1.1, keep: true, area: 4 },
  conduit_on: { g: 0.8, ref: 5, vary: 0.02, wet: 1, keep: true, area: 4 },
  switch_break: { g: 1, ref: 6, vary: 0, wet: 1.1, keep: true, area: 4 },
  bed_core: { g: 0.7, loop: 16, bus: 'music', wet: 0, keep: true, area: 4 },

  // ---- Area 5, the Echo
  echo_door: { g: 0.8, ref: 3, vary: 0.01, wet: 0.8, keep: true, area: 5 },
  echo_turn: { g: 0.85, vary: 0, wet: 0, keep: true, area: 5 },
  echo_right: { g: 0.7, vary: 0, wet: 0.4, keep: true, area: 5 },
  echo_wrong: { g: 0.8, vary: 0, wet: 0.4, keep: true, area: 5 },
  clock_tall_tick: { g: 0.65, ref: 2.5, loop: 4, wet: 0.7, area: 5 },
  archivist_step: { g: 0.95, ref: 7, n: 3, vary: 0.04, wet: 0.6, keep: true, area: 5 },
  archivist_roar: { g: 1, ref: 10, vary: 0.01, wet: 0.8, keep: true, area: 5 },
  archivist_paper: { g: 0.6, ref: 4, n: 2, vary: 0.05, wet: 0.5, area: 5 },
  archivist_take: { g: 1, ref: 8, vary: 0, wet: 0.3, keep: true, area: 5 },
  fire_archive: { g: 0.95, ref: 5, loop: 12, bus: 'ambience', wet: 0.4, area: 5 },
  match_strike: { g: 0.6, ref: 1.5, vary: 0.02, wet: 0.5, area: 5 },
  white_wind: { g: 0.5, loop: 24, bus: 'ambience', wet: 0, area: 5 },
  bed_echo: { g: 0.6, loop: 28, bus: 'music', wet: 0, keep: true, area: 5 },
  ending: { g: 0.8, vary: 0, bus: 'music', wet: 0, keep: true, area: 5 },
};
const BEDS: Readonly<Record<Theme, string>> = {
  gate: 'tension',
  labs: 'chase_low',
  wards: 'bed_wards',
  core: 'bed_core',
  echo: 'bed_echo',
};
const DEFAULT: Def = { g: 0.7, ref: 2 };
const LOOP_MARGIN = 0.1;
const MAX_ONE_SHOTS = 32;
const MAX_PER_NAME = 4;
/** a positioned loop quieter than this is switched off until the player comes closer */
const SILENT = 0.0025;

interface RoomDef {
  /** sounds farther away than this are outside the walls */
  radius: number;
  /** what the walls let through */
  cut: number;
  through: number;
  /** reverb level */
  wet: number;
}
const ROOMS: Readonly<Record<Room, RoomDef>> = {
  outdoor: { radius: 1e6, cut: 20000, through: 1, wet: 0.1 },
  car: { radius: 1.8, cut: 650, through: 0.4, wet: 0.3 },
  hut: { radius: 4, cut: 800, through: 0.35, wet: 0.32 },
  shed: { radius: 4.5, cut: 2400, through: 0.65, wet: 0.36 },
  lift: { radius: 2.4, cut: 380, through: 0.22, wet: 0.4 },
  // the Labs: thin inner walls and open doors, so what moves next door is still heard
  corridor: { radius: 28, cut: 1100, through: 0.5, wet: 0.42 },
  lab: { radius: 8, cut: 1300, through: 0.5, wet: 0.36 },
  office: { radius: 4, cut: 1000, through: 0.42, wet: 0.2 },
  vault: { radius: 18, cut: 700, through: 0.35, wet: 0.5 },
  // the Wards: a long hall full of beds, and a small chapel of wood and plaster
  ward: { radius: 24, cut: 1000, through: 0.45, wet: 0.4 },
  chapel: { radius: 9, cut: 900, through: 0.4, wet: 0.44 },
  // the machine hall of the Core
  hall: { radius: 45, cut: 700, through: 0.35, wet: 0.5 },
  // the white plain: nothing answers
  white: { radius: 1e6, cut: 20000, through: 1, wet: 0 },
};
/** Rooms of a later area: their reverb is worked out by loadLate(), or when first entered. */
const LATE_ROOMS: Readonly<Partial<Record<Room, Area>>> = {
  corridor: 2,
  lab: 2,
  office: 2,
  vault: 2,
  ward: 3,
  chapel: 3,
  hall: 4,
  white: 5,
};
const ROOM_NAMES = Object.keys(ROOMS) as Room[];

/** Each speaker types on a keyboard of their own. */
interface Keyboard {
  rate: number;
  gain: number;
  /** highest tone that gets through, Hz */
  top: number;
  /** how unsteady the hand is: 0 not at all .. 1 every stroke different */
  uneven?: number;
  /** more keys that go down with every one */
  chord?: number;
}
const KEYBOARDS: Readonly<Record<Voice, Keyboard>> = {
  maren: { rate: 1, gain: 0.62, top: 9500 },
  tess: { rate: 1.16, gain: 0.55, top: 12000 },
  vorne: { rate: 0.74, gain: 0.8, top: 5200 },
  radio: { rate: 1.06, gain: 0.6, top: 3000 },
  system: { rate: 1.3, gain: 0.45, top: 9000 },
  // Maren's own machine, a little too slow and with its brightness gone
  echo: { rate: 0.91, gain: 0.66, top: 4200 },
  // a soft old portable, worn felt under the keys
  father: { rate: 0.83, gain: 0.52, top: 3300, uneven: 0.15 },
  // big fingers that have not typed for eleven years
  carl: { rate: 0.66, gain: 0.8, top: 4600, uneven: 0.8 },
  // a whole office typing the same word
  archivist: { rate: 0.58, gain: 0.85, top: 5000, uneven: 0.3, chord: 3 },
  // a toy typewriter
  helen: { rate: 1.36, gain: 0.42, top: 10500, uneven: 0.35 },
};

const clamp = (v: number, a: number, b: number): number => (v < a ? a : v > b ? b : v);
const finite = (v: number | undefined, d: number): number => (v !== undefined && Number.isFinite(v) ? v : d);
const okVec = (v: Vec): boolean => Number.isFinite(v[0]) && Number.isFinite(v[1]) && Number.isFinite(v[2]);
const smooth = (a: number, b: number, x: number): number => {
  const t = clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
};
/** repeatable random numbers, so rooms and voices are the same on every start */
const prng = (seed: number) => (): number => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

/**
 * The head model alone gives low sounds (steps, engines) nearly the same level in both ears, which
 * reads as mono on speakers. This turns the far ear down a little more. x: 1 = the sound is on this side.
 */
const earGain = (x: number): number => (x >= 0 ? 1 + 0.12 * x : 1 + 0.5 * x);

interface BusNodes {
  dry: GainNode;
  wet: GainNode;
}

/** The nodes of one sounding voice. */
interface Chain {
  src: AudioBufferSourceNode;
  amp: GainNode;
  air: BiquadFilterNode;
  out: AudioNode;
  panner: PannerNode | null;
  /** extra level difference between the ears, left and right */
  ears: readonly [GainNode, GainNode] | null;
  extra: readonly AudioNode[];
  send: GainNode | null;
  lastSide: number;
  lastCut: number;
  lastSend: number;
  lastAmp: number;
}

interface VoiceState {
  name: string;
  def: Def;
  pos: Vec | null;
  bus: Bus;
  /** own level, without distance */
  gain: number;
  chain: Chain | null;
  started: number;
}

interface LoopState extends VoiceState {
  rate: number;
  dead: boolean;
}

export class Sound {
  private readonly base: string;
  private readonly ctx: BaseAudioContext | null;
  /** the highest tone this sound card can make */ private get top(): number {
    return (this.ctx?.sampleRate ?? 44100) * 0.49;
  }
  private readonly buffers = new Map<string, AudioBuffer>();
  private readonly buses = new Map<Bus, BusNodes>();
  private readonly roomSends = new Map<Room, GainNode>();
  private readonly shots = new Set<VoiceState>();
  private readonly loops = new Set<LoopState>();
  private readonly lastVariant = new Map<string, number>();
  private readonly letters = new Map<string, AudioBuffer>();
  private master: GainNode | null = null;
  private ducks: GainNode[] = [];
  private wideIn: GainNode | null = null;
  private room: Room = 'outdoor';
  private roomUntil = 0;
  private listener: Vec = [0, 0, 0];
  private hasListener = false;
  /** unit vector to the player's right */
  private right: Vec = [1, 0, 0];
  private lastRefresh = -1;
  private danger = 0;
  private tension: LoopHandle | null = null;
  private theme: Theme = 'gate';
  private reverbIn: GainNode | null = null;
  private readonly late = new Map<Area, { done: Promise<void>; progress: Set<(f: number) => void> }>();
  private lastLate: Promise<void> = Promise.resolve();
  /** files already reported as missing */
  private readonly warned = new Set<string>();
  private heart: LoopHandle | null = null;
  private masterVolume = 1;
  private wantRunning = false;
  private foot = 1;

  constructor(base = 'audio/') {
    this.base = base.endsWith('/') ? base : base + '/';
    let ctx: BaseAudioContext | null = null;
    try {
      ctx = this.createContext();
    } catch {
      ctx = null;
    }
    this.ctx = ctx;
    if (ctx) this.build(ctx);
  }

  /** Tests replace this to render without a sound card. */
  protected createContext(): BaseAudioContext | null {
    if (typeof AudioContext === 'undefined') return null;
    /* weak devices keep fewer samples of every sound in memory */
    return new AudioContext(
      TIER.rate < 44100 ? { latencyHint: 'balanced', sampleRate: TIER.rate } : { latencyHint: 'interactive' },
    );
  }

  /** Everything the first area needs. */
  async load(onProgress?: (f: number) => void): Promise<void> {
    await this.fetchFiles(1, onProgress);
  }

  /**
   * The sounds and rooms of a later area, with everything the areas before it have. Call it in the background;
   * calling it again joins the running load, or tries only what is still missing. Loads of different areas run one
   * after the other. Loops asked for before it is done start by themselves.
   */
  async loadLate(onProgress?: (f: number) => void, area: Area = 2): Promise<void> {
    let job = this.late.get(area);
    if (!job) {
      const progress = new Set<(f: number) => void>();
      const before = this.lastLate;
      const done = (async () => {
        await before;
        await this.fetchFiles(area, (f) => progress.forEach((p) => p(f)));
        for (const [r, first] of Object.entries(LATE_ROOMS) as [Room, Area][]) if (first <= area) await this.addRoomSlowly(r);
      })().finally(() => this.late.delete(area));
      this.late.set(area, (job = { done, progress }));
      this.lastLate = done.catch(() => undefined);
    }
    if (onProgress) job.progress.add(onProgress);
    await job.done;
  }

  /** A long reverb is a tenth of a second of work: do it in slices between the frames. */
  private async addRoomSlowly(r: Room): Promise<void> {
    if (!this.ctx || !ROOMS[r].wet || this.roomSends.has(r)) return;
    const work = this.roomWork(this.ctx, r);
    let step = work.next();
    while (!step.done) {
      const until = performance.now() + 4;
      while (!step.done && performance.now() < until) step = work.next();
      await new Promise((next) => setTimeout(next, 8));
    }
    this.addRoom(r, step.value);
  }

  /** area 1: the first area alone. A later one: all later files up to it that are not here yet. */
  private async fetchFiles(area: 1 | Area, onProgress?: (f: number) => void): Promise<void> {
    const ctx = this.ctx;
    const files: string[] = [];
    for (const [name, d] of Object.entries(DEFS)) {
      if (area === 1 ? d.area !== undefined : d.area === undefined || d.area > area) continue;
      if (d.n) for (let i = 1; i <= d.n; i++) files.push(`${name}_${i}`);
      else files.push(name);
    }
    if (!ctx || typeof fetch === 'undefined') {
      onProgress?.(1);
      return;
    }
    const missing: string[] = [];
    let done = 0;
    let next = 0;
    const worker = async (): Promise<void> => {
      while (next < files.length) {
        const f = files[next++]!;
        if (!this.buffers.has(f)) {
          try {
            const r = await fetch(`${this.base}${f}.mp3`);
            if (!r.ok) throw new Error(String(r.status));
            this.buffers.set(f, await ctx.decodeAudioData(await r.arrayBuffer()));
          } catch {
            missing.push(f);
          }
        }
        onProgress?.(++done / files.length);
      }
    };
    await Promise.all(Array.from({ length: area > 1 ? 4 : 8 }, worker));
    const news = missing.filter((f) => !this.warned.has(f));
    news.forEach((f) => this.warned.add(f));
    if (news.length) console.warn(`Sound: ${news.length} file(s) not available, they stay silent: ${news.join(', ')}`);
    this.refresh(true);
  }

  async resume(): Promise<void> {
    this.wantRunning = true;
    const c = this.live;
    if (!c) return;
    try {
      if (c.state !== 'running') await c.resume();
      this.ramp(this.master?.gain, this.masterVolume, 0.06);
    } catch {
      /* the browser wants another gesture first */
    }
  }

  async suspend(): Promise<void> {
    this.wantRunning = false;
    const c = this.live;
    if (!c || c.state !== 'running') return;
    this.ramp(this.master?.gain, 0, 0.05);
    await new Promise((r) => setTimeout(r, 90));
    if (this.wantRunning) return;
    try {
      await c.suspend();
    } catch {
      /* already closed */
    }
  }

  setListener(pos: Vec, forward: Vec, up: Vec): void {
    const c = this.ctx;
    if (!c || !okVec(pos) || !okVec(forward) || !okVec(up)) return;
    const jump =
      !this.hasListener || Math.hypot(pos[0] - this.listener[0], pos[1] - this.listener[1], pos[2] - this.listener[2]) > 4;
    this.listener = [pos[0], pos[1], pos[2]];
    this.hasListener = true;
    const rx = forward[1] * up[2] - forward[2] * up[1];
    const ry = forward[2] * up[0] - forward[0] * up[2];
    const rz = forward[0] * up[1] - forward[1] * up[0];
    const rl = Math.hypot(rx, ry, rz);
    if (rl > 1e-6) this.right = [rx / rl, ry / rl, rz / rl];
    const l = c.listener;
    if (l.positionX) {
      const set = (p: AudioParam, v: number): void => {
        if (jump) p.setValueAtTime(v, c.currentTime);
        else p.setTargetAtTime(v, c.currentTime, 0.012);
      };
      set(l.positionX, pos[0]);
      set(l.positionY, pos[1]);
      set(l.positionZ, pos[2]);
      set(l.forwardX, forward[0]);
      set(l.forwardY, forward[1]);
      set(l.forwardZ, forward[2]);
      set(l.upX, up[0]);
      set(l.upY, up[1]);
      set(l.upZ, up[2]);
    } else {
      l.setPosition(pos[0], pos[1], pos[2]);
      l.setOrientation(forward[0], forward[1], forward[2], up[0], up[1], up[2]);
    }
    this.refresh(jump);
  }

  play(name: string, o: PlayOpts = {}): void {
    const c = this.ctx;
    if (!c || this.asleep) return;
    const def = DEFS[name] ?? DEFS[name.replace(/_\d+$/, '')] ?? DEFAULT;
    const buffer = this.pick(name, def);
    if (!buffer) return;
    const pos = o.pos && okVec(o.pos) ? o.pos : null;
    const v: VoiceState = {
      name,
      def,
      pos,
      bus: o.bus ?? def.bus ?? 'sfx',
      gain: def.g * Math.max(0, finite(o.gain, 1)),
      chain: null,
      started: c.currentTime,
    };
    if (!this.makeRoom(v)) return;
    const vary = def.vary ?? 0.02;
    const rate = clamp(finite(o.rate, 1) * (1 + (Math.random() * 2 - 1) * vary), 0.1, 4);
    let pan = 0;
    if (def.feet && !pos) {
      pan = 0.16 * this.foot;
      this.foot = -this.foot;
    }
    const when = c.currentTime + Math.max(0, finite(o.delay, 0));
    this.start(v, buffer, rate, when, 0, false, pan);
    this.shots.add(v);
  }

  loop(name: string, o: PlayOpts = {}): LoopHandle {
    const c = this.ctx;
    const def = DEFS[name] ?? DEFAULT;
    const l: LoopState = {
      name,
      def,
      pos: o.pos && okVec(o.pos) ? o.pos : null,
      bus: o.bus ?? def.bus ?? 'sfx',
      gain: def.g * Math.max(0, finite(o.gain, 1)),
      rate: clamp(finite(o.rate, 1), 0.1, 4),
      chain: null,
      started: (c?.currentTime ?? 0) + Math.max(0, finite(o.delay, 0)),
      dead: !c,
    };
    if (c) {
      this.loops.add(l);
      this.wake(l, 0.05);
    }
    return {
      setGain: (v, sec = 0.1) => {
        if (l.dead || !Number.isFinite(v)) return;
        l.gain = def.g * Math.max(0, v);
        this.wake(l, sec);
        this.shape(l, sec);
      },
      setRate: (v, sec = 0.1) => {
        if (l.dead || !Number.isFinite(v)) return;
        l.rate = clamp(v, 0.1, 4);
        this.ramp(l.chain?.src.playbackRate, l.rate, sec);
      },
      setPos: (p) => {
        if (l.dead || !okVec(p)) return;
        const had = l.pos;
        l.pos = [p[0], p[1], p[2]];
        if (!had && l.chain) {
          // it was all around the player until now: give it a place
          this.kill(l, 0.1);
          this.wake(l, 0.1);
        } else if (l.chain?.panner) this.place(l.chain.panner, l.pos, false);
      },
      stop: (fade = 0.2) => {
        if (l.dead) return;
        l.dead = true;
        this.loops.delete(l);
        this.kill(l, Math.max(0.01, finite(fade, 0.2)));
      },
    };
  }

  /**
   * One key of a mechanical keyboard. Every letter has its own key (the same letter always sounds alike), each speaker a
   * keyboard of their own, and `force` (0 soft and slow .. 1 fast and hard) changes level, brightness and pitch.
   * A wrong one is a key that rings: metal, and out of tune.
   */
  letter(voice: Voice, ch: string, o: { pos?: Vec; wrong?: boolean; force?: number; end?: boolean } = {}): void {
    const c = this.ctx;
    const kb = KEYBOARDS[voice];
    if (!c || !kb || this.asleep) return;
    const force = clamp(finite(o.force, 0.5), 0, 1);
    const code = ch.toLowerCase().codePointAt(0) ?? 0;
    const space = /\s/.test(ch);
    const name = o.end ? 'key_return' : space ? `key_space_${1 + (code % 3)}` : `key_${1 + ((code * 5) % 14)}`;
    const b = this.buffers.get(name);
    if (!b) return;
    const pos = o.pos && okVec(o.pos) ? o.pos : null;
    const g = kb.gain * (0.42 + 0.58 * force) * (space ? 0.8 : 1) * (0.86 + 0.28 * Math.random());
    const def: Def = { g, ref: 3, roll: 0.7, wet: 0.3, bus: 'letters', keep: true };
    const now = c.currentTime;
    const v: VoiceState = { name: 'letter', def, pos, bus: 'letters', gain: g, chain: null, started: now };
    if (!this.makeRoom(v)) return;
    const shaky = kb.uneven ?? 0;
    const rate = kb.rate * (0.95 + 0.09 * force) * (1 + (Math.random() - 0.5) * (0.035 + 0.22 * shaky));
    v.gain *= 1 - 0.55 * shaky * Math.random();
    this.start(v, b, rate, now + 0.045 * shaky * Math.random(), 0, false, 0);
    // soft strokes are duller, hard ones click
    const dull = (u: VoiceState): void => {
      const air = u.chain?.air;
      if (air) air.frequency.value = Math.min(air.frequency.value, kb.top * (0.45 + 0.75 * force));
    };
    dull(v);
    this.shots.add(v);
    for (let i = 1; i <= (kb.chord ?? 0); i++) {
      const more = this.buffers.get(space || o.end ? name : `key_${1 + ((code * 5 + i * 4) % 14)}`);
      if (!more) continue;
      const u: VoiceState = { name: 'letter', def, pos, bus: 'letters', gain: g * (0.75 - 0.15 * i), chain: null, started: now };
      if (!this.makeRoom(u)) break;
      this.start(u, more, rate * (1 + 0.09 * i * (i % 2 ? -1 : 1)), now + 0.006 + 0.011 * i * (0.6 + Math.random()), 0, false, 0);
      dull(u);
      this.shots.add(u);
    }
    if (o.wrong) {
      let w = this.letters.get('wrong');
      if (!w) this.letters.set('wrong', (w = this.renderWrong(c)));
      const u: VoiceState = { name: 'letter', def, pos, bus: 'letters', gain: g * 0.55, chain: null, started: now };
      if (this.makeRoom(u)) {
        this.start(u, w, 1, now + 0.004, 0, false, 0);
        this.shots.add(u);
      }
    }
  }

  setRoom(r: Room, sec = 0.4): void {
    const c = this.ctx;
    if (!c || !ROOMS[r]) return;
    this.addRoom(r);
    this.room = r;
    this.roomUntil = c.currentTime + sec;
    for (const n of ROOM_NAMES) this.ramp(this.roomSends.get(n)?.gain, n === r ? ROOMS[n].wet : 0, sec);
    for (const v of this.shots) this.shape(v, sec);
    for (const l of this.loops) this.shape(l, sec);
  }

  setDanger(v: number): void {
    const c = this.ctx;
    if (!c || !Number.isFinite(v)) return;
    v = clamp(v, 0, 1);
    if (Math.abs(v - this.danger) < 0.004 && !(v === 0 && this.danger !== 0)) return;
    this.danger = v;
    const beat = smooth(0.3, 1, v);
    if (v > 0) {
      this.tension ??= this.loop(BEDS[this.theme], { gain: 0 });
      this.heart ??= this.loop('heartbeat', { gain: 0 });
      this.tension.setGain(Math.pow(v, 1.4), 0.7);
      this.heart.setGain(beat, 0.5);
      this.heart.setRate(1 + 0.55 * v, 0.8);
    } else {
      this.tension?.stop(2.5);
      this.heart?.stop(1.5);
      this.tension = this.heart = null;
    }
    for (const d of this.ducks) this.ramp(d.gain, 1 - 0.7 * v, 0.6);
  }

  /** Which music bed runs under danger. During a chase the two cross over. */
  setTheme(t: Theme): void {
    if (t === this.theme || !BEDS[t]) return;
    this.theme = t;
    if (!this.tension) return;
    this.tension.stop(1.5);
    this.tension = this.loop(BEDS[t], { gain: 0 });
    this.tension.setGain(Math.pow(this.danger, 1.4), 1.2);
  }

  /** v: 0..1 slider position; the taper is squared so the slider feels even. */
  setVolume(b: Bus | 'master', v: number): void {
    if (!Number.isFinite(v)) return;
    const g = Math.pow(clamp(v, 0, 1), 2);
    if (b === 'master') {
      this.masterVolume = g;
      this.ramp(this.master?.gain, g, 0.05);
      return;
    }
    const n = this.buses.get(b);
    this.ramp(n?.dry.gain, g, 0.05);
    this.ramp(n?.wet.gain, g, 0.05);
  }

  // ------------------------------------------------------------------ graph

  private build(c: BaseAudioContext): void {
    const master = (this.master = c.createGain());
    // Everything is mixed to true stereo here; a device with more speakers gets it on front left and right.
    master.channelCount = 2;
    master.channelCountMode = 'explicit';
    master.channelInterpretation = 'speakers';

    // Safety only: it does nothing below -3 dBFS, so quiet stays quiet.
    const lim = c.createDynamicsCompressor();
    lim.threshold.value = -3;
    lim.knee.value = 0;
    lim.ratio.value = 20;
    lim.attack.value = 0.002;
    lim.release.value = 0.18;
    // Web Audio compressors add make-up gain: (full range gain) ^ -0.6. Take it out again.
    const makeup = c.createGain();
    makeup.gain.value = Math.pow(10, (-2.85 * 0.6) / 20);
    const clip = c.createWaveShaper();
    const curve = new Float32Array(4097);
    for (let i = 0; i < curve.length; i++) {
      const x = (i / 2048 - 1) as number;
      const a = Math.abs(x);
      curve[i] = Math.sign(x) * (a < 0.75 ? a : 0.75 + 0.23 * Math.tanh((a - 0.75) / 0.23));
    }
    clip.curve = curve;
    master.connect(lim).connect(makeup).connect(clip).connect(c.destination);

    const reverbIn = (this.reverbIn = c.createGain());
    for (const name of ['sfx', 'ambience', 'music', 'letters'] as const) {
      const dry = c.createGain();
      const wet = c.createGain();
      if (name === 'ambience') {
        const dryDuck = c.createGain();
        const wetDuck = c.createGain();
        this.ducks = [dryDuck, wetDuck];
        dry.connect(dryDuck).connect(master);
        wet.connect(wetDuck).connect(reverbIn);
      } else {
        dry.connect(master);
        wet.connect(reverbIn);
      }
      this.buses.set(name, { dry, wet });
    }
    for (const r of ROOM_NAMES) if (!LATE_ROOMS[r]) this.addRoom(r);

    // Spreads a mono engine around the player: the same sound with different short reflections per ear.
    const wideIn = (this.wideIn = c.createGain());
    const wide = c.createConvolver();
    wide.normalize = false;
    const ir = c.createBuffer(2, Math.ceil(c.sampleRate * 0.045), c.sampleRate);
    const taps: readonly (readonly (readonly [number, number])[])[] = [
      [
        [0, 0.72],
        [7.1, 0.4],
        [13.9, -0.32],
        [23.3, 0.26],
        [37.1, -0.16],
      ],
      [
        [0, 0.72],
        [9.7, -0.4],
        [17.3, 0.32],
        [28.9, -0.26],
        [41.3, 0.16],
      ],
    ];
    taps.forEach((side, ch) => {
      const d = ir.getChannelData(ch);
      for (const [ms, g] of side) d[Math.round((ms / 1000) * c.sampleRate)] = g;
    });
    wide.buffer = ir;
    wideIn.connect(wide).connect(this.buses.get('sfx')!.dry);

    // The browser fetches its head model on first use: ask now, not at the first footstep.
    c.createPanner().panningModel = TIER.hrtf ? 'HRTF' : 'equalpower';
  }

  /** Puts the reverb of a room into the graph, once. */
  private addRoom(r: Room, response?: AudioBuffer): void {
    const c = this.ctx;
    if (!c || !this.reverbIn || !this.master || !ROOMS[r].wet || this.roomSends.has(r)) return;
    const send = c.createGain();
    send.gain.value = r === this.room ? ROOMS[r].wet : 0;
    const conv = c.createConvolver();
    conv.normalize = false;
    conv.buffer = response ?? this.roomResponse(c, r);
    this.reverbIn.connect(send).connect(conv).connect(this.master);
    this.roomSends.set(r, send);
  }

  /** Builds the sound of a room as an impulse response, two different ears. */
  private roomResponse(c: BaseAudioContext, r: Room): AudioBuffer {
    const work = this.roomWork(c, r);
    for (;;) {
      const step = work.next();
      if (step.done) return step.value;
    }
  }

  /** The same in small steps, for a load in the middle of the game. */
  private *roomWork(c: BaseAudioContext, r: Room): Generator<void, AudioBuffer> {
    const sr = c.sampleRate;
    const P = {
      outdoor: {
        t: 0.5,
        early: [
          [62, 0.5],
          [97, 0.35],
          [143, 0.25],
        ],
        from: 900,
        to: 500,
        tail: 0.25,
        modes: [],
        q: 0,
      },
      car: {
        t: 0.09,
        early: [
          [2.1, 0.7],
          [3.9, -0.5],
          [6.2, 0.4],
        ],
        from: 2600,
        to: 900,
        tail: 0.5,
        modes: [62, 118],
        q: 0.1,
      },
      hut: {
        t: 0.34,
        early: [
          [5.3, 0.8],
          [9.1, 0.6],
          [13.7, -0.5],
          [19.4, 0.35],
        ],
        from: 5200,
        to: 1500,
        tail: 1,
        modes: [71, 109, 143],
        q: 0.2,
      },
      shed: {
        t: 0.95,
        early: [
          [6.7, 0.9],
          [11.9, -0.8],
          [17.1, 0.6],
          [26.3, 0.5],
        ],
        from: 8000,
        to: 3200,
        tail: 1,
        modes: [187, 263, 411, 647, 929, 1373],
        q: 0.7,
      },
      lift: {
        t: 0.7,
        early: [
          [3.1, 1],
          [5.2, -0.9],
          [7.9, 0.8],
          [11.3, -0.6],
        ],
        from: 7000,
        to: 2400,
        tail: 1,
        modes: [96, 154, 233, 388, 575, 842],
        q: 0.6,
      },
      // the end walls answer after 120 and 240 ms: that is what makes it long
      corridor: {
        t: 1.5,
        early: [
          [7.4, 0.8],
          [13.8, -0.6],
          [22.6, 0.6],
          [41, 0.5],
          [68, 0.4],
          [121, 0.6],
          [243, 0.3],
        ],
        from: 7000,
        to: 1900,
        tail: 0.8,
        modes: [113, 171, 229],
        q: 0.35,
      },
      lab: {
        t: 0.72,
        early: [
          [4.6, 0.9],
          [8.3, -0.7],
          [13.1, 0.6],
          [19.7, 0.45],
          [31, 0.3],
        ],
        from: 8500,
        to: 3000,
        tail: 0.95,
        modes: [148, 231, 367],
        q: 0.3,
      },
      office: {
        t: 0.27,
        early: [
          [3.4, 0.7],
          [6.1, 0.5],
          [9.7, -0.4],
        ],
        from: 4200,
        to: 1300,
        tail: 0.9,
        modes: [92, 131],
        q: 0.15,
      },
      vault: {
        t: 3,
        early: [
          [19, 0.7],
          [31, -0.6],
          [47, 0.5],
          [83, 0.4],
          [127, 0.35],
        ],
        from: 4800,
        to: 1000,
        tail: 0.9,
        modes: [41, 58, 73],
        q: 0.3,
      },
      ward: {
        t: 1.7,
        early: [
          [8.6, 0.7],
          [15.2, -0.55],
          [27.4, 0.5],
          [52, 0.4],
          [96, 0.45],
          [188, 0.22],
        ],
        from: 4600,
        to: 1300,
        tail: 0.85,
        modes: [87, 129, 176],
        q: 0.25,
      },
      chapel: {
        t: 1.25,
        early: [
          [7.9, 0.7],
          [12.4, 0.6],
          [19.6, -0.5],
          [28.3, 0.4],
          [44, 0.3],
        ],
        from: 3800,
        to: 1100,
        tail: 1,
        modes: [98, 147, 196, 294],
        q: 0.35,
      },
      hall: {
        t: 3.6,
        early: [
          [26, 0.6],
          [43, -0.55],
          [71, 0.5],
          [118, 0.45],
          [167, 0.35],
          [254, 0.25],
        ],
        from: 5200,
        to: 900,
        tail: 0.9,
        modes: [34, 47, 61],
        q: 0.3,
      },
      white: { t: 0.05, early: [[1, 1]], from: 1000, to: 500, tail: 0, modes: [], q: 0 },
    }[r] as { t: number; early: [number, number][]; from: number; to: number; tail: number; modes: number[]; q: number };
    const n = Math.ceil(sr * P.t * 1.35);
    const buf = c.createBuffer(2, n, sr);
    for (let ch = 0; ch < 2; ch++) {
      const rnd = prng(ROOM_NAMES.indexOf(r) * 97 + ch * 13 + 5);
      const d = buf.getChannelData(ch);
      let lp = 0;
      let lp2 = 0;
      const pre = Math.round(sr * ((P.early[0]![0] * 0.8) / 1000));
      for (let i = pre; i < n; i++) {
        if ((i & 4095) === 0) yield;
        const t = (i - pre) / sr;
        // the tail gets darker as it dies, like in a real room
        const fc = P.to + (P.from - P.to) * Math.exp((-4 * t) / P.t);
        const k = 1 - Math.exp((-2 * Math.PI * fc) / sr);
        lp += k * (rnd() * 2 - 1 - lp);
        lp2 += k * (lp - lp2);
        d[i] = lp2 * P.tail * 0.5 * Math.min(1, t / 0.006) * Math.exp((-6.9 * t) / P.t);
      }
      for (const [ms, g] of P.early) {
        const at = Math.round((ms / 1000) * (ch ? 1.13 : 0.94) * sr);
        // a soft reflection, not a click
        for (let k = -6; k <= 6; k++) if (at + k >= 0 && at + k < n) d[at + k]! += (g * (1 + Math.cos((Math.PI * k) / 7))) / 14;
      }
      for (const f of P.modes) {
        const w = 2 * Math.PI * f * (ch ? 1.007 : 0.995);
        const ph = rnd() * 6.28;
        for (let i = 0; i < n; i++) {
          if ((i & 4095) === 0) yield;
          const t = i / sr;
          d[i]! +=
            (P.q * 0.012 * Math.sin(w * t + ph) * Math.exp((-6.9 * t) / (P.t * 0.9)) * Math.min(1, t / 0.004)) /
            Math.sqrt(P.modes.length);
        }
      }
      let e = 0;
      let mean = 0;
      for (let i = 0; i < n; i++) mean += d[i]!;
      mean /= n;
      for (let i = 0; i < n; i++) {
        d[i] = (d[i]! - mean) * Math.min(1, (n - i) / (0.01 * sr));
        e += d[i]! * d[i]!;
      }
      const k = 1 / Math.sqrt(e || 1);
      for (let i = 0; i < n; i++) d[i]! *= k;
    }
    return buf;
  }

  // ------------------------------------------------------------------ voices

  private pick(name: string, def: Def): AudioBuffer | null {
    const exact = this.buffers.get(name);
    if (exact || !def.n) return exact ?? null;
    const have: number[] = [];
    for (let i = 1; i <= def.n; i++) if (this.buffers.has(`${name}_${i}`)) have.push(i);
    if (!have.length) return null;
    const last = this.lastVariant.get(name);
    const choice = have.length > 1 ? have.filter((i) => i !== last) : have;
    const i = choice[Math.floor(Math.random() * choice.length)]!;
    this.lastVariant.set(name, i);
    return this.buffers.get(`${name}_${i}`) ?? null;
  }

  private distance(p: Vec): number {
    return Math.hypot(p[0] - this.listener[0], p[1] - this.listener[1], p[2] - this.listener[2]);
  }

  /** Before the first user gesture the clock stands still: sounds would pile up and all start at once. */
  private get asleep(): boolean {
    const live = this.live;
    return !this.ctx || (live !== null && live.state !== 'running' && !this.wantRunning);
  }

  /** the context when it drives a real device (not a test render) */
  private get live(): AudioContext | null {
    return typeof AudioContext !== 'undefined' && this.ctx instanceof AudioContext ? this.ctx : null;
  }

  /** the same rule the PannerNode uses */
  private attenuation(v: VoiceState): number {
    if (!v.pos) return 1;
    const ref = v.def.ref ?? 2;
    return ref / (ref + (v.def.roll ?? 1) * Math.max(0, this.distance(v.pos) - ref));
  }

  /** -1 fully left .. 1 fully right of the player, 0 when it is right at the head */
  private side(p: Vec): number {
    const d = this.distance(p);
    if (d < 1e-3) return 0;
    const l = this.listener;
    const x = ((p[0] - l[0]) * this.right[0] + (p[1] - l[1]) * this.right[1] + (p[2] - l[2]) * this.right[2]) / d;
    return clamp(x, -1, 1) * smooth(0.2, 1.2, d);
  }

  /** Filter, level and reverb of a voice for where it and the player are now. */
  private target(v: VoiceState): { cut: number; amp: number; send: number } {
    const room = ROOMS[this.room];
    const d = v.pos ? this.distance(v.pos) : 0;
    // air takes the high notes first
    let cut = 20000 / (1 + Math.pow(d / 22, 1.3));
    let amp = v.gain;
    const out = v.pos ? smooth(room.radius, room.radius + 1.5, d) : v.def.outside && this.room !== 'outdoor' ? 1 : 0;
    if (out > 0) {
      cut = Math.min(cut, 20000 * Math.pow(room.cut / 20000, out));
      amp *= Math.pow(room.through, out);
    }
    // far sounds keep more room than direct sound; what is outside does not fill the room
    const send = (v.def.wet ?? 1) * Math.pow(this.attenuation(v), 0.7) * (1 - 0.85 * out);
    return { cut, amp, send };
  }

  private shape(v: VoiceState, sec: number): void {
    const ch = v.chain;
    if (!ch) return;
    const t = this.target(v);
    if (Math.abs(t.amp - ch.lastAmp) > 1e-5) this.ramp(ch.amp.gain, (ch.lastAmp = t.amp), sec);
    if (Math.abs(t.cut / ch.lastCut - 1) > 0.02) this.ramp(ch.air.frequency, Math.min((ch.lastCut = t.cut), this.top), sec);
    if (ch.ears && v.pos) {
      const x = this.side(v.pos);
      if (Math.abs(x - ch.lastSide) > 0.01) {
        ch.lastSide = x;
        this.ramp(ch.ears[0].gain, earGain(-x), 0.06);
        this.ramp(ch.ears[1].gain, earGain(x), 0.06);
      }
    }
    if (ch.send && Math.abs(t.send - ch.lastSend) > 0.004) this.ramp(ch.send.gain, (ch.lastSend = t.send), sec);
  }

  private start(
    v: VoiceState,
    buffer: AudioBuffer,
    rate: number,
    when: number,
    fadeIn: number,
    looped: boolean,
    pan: number,
  ): void {
    const c = this.ctx!;
    const bus = this.buses.get(v.bus)!;
    const t = this.target(v);
    const src = c.createBufferSource();
    src.buffer = buffer;
    src.playbackRate.value = rate;
    const amp = c.createGain();
    const air = c.createBiquadFilter();
    air.type = 'lowpass';
    air.Q.value = -3; // dB: no bump at the edge
    air.frequency.value = Math.min(t.cut, c.sampleRate * 0.49);
    if (fadeIn > 0) {
      amp.gain.setValueAtTime(0, c.currentTime);
      amp.gain.setTargetAtTime(t.amp, when, fadeIn / 3);
    } else amp.gain.value = t.amp;
    src.connect(amp).connect(air);
    let out: AudioNode = air;
    let panner: PannerNode | null = null;
    let ears: [GainNode, GainNode] | null = null;
    let extra: AudioNode[] = [];
    let side = 0;
    if (v.pos) {
      panner = c.createPanner();
      panner.panningModel = TIER.hrtf ? 'HRTF' : 'equalpower';
      panner.distanceModel = 'inverse';
      panner.refDistance = v.def.ref ?? 2;
      panner.rolloffFactor = v.def.roll ?? 1;
      panner.maxDistance = 1e5;
      this.place(panner, v.pos, true);
      const split = c.createChannelSplitter(2);
      const merge = c.createChannelMerger(2);
      const x = (side = this.side(v.pos));
      ears = [c.createGain(), c.createGain()];
      ears[0].gain.value = earGain(-x);
      ears[1].gain.value = earGain(x);
      air.connect(panner).connect(split);
      split.connect(ears[0], 0).connect(merge, 0, 0);
      split.connect(ears[1], 1).connect(merge, 0, 1);
      merge.connect(bus.dry);
      extra = [split, ears[0], ears[1], merge];
      out = panner;
    } else if (v.def.wide && v.bus === 'sfx') {
      air.connect(this.wideIn!);
    } else if (pan && 'createStereoPanner' in c) {
      const p = c.createStereoPanner();
      p.pan.value = pan;
      air.connect(p).connect(bus.dry);
      out = p;
    } else air.connect(bus.dry);
    let send: GainNode | null = null;
    if ((v.def.wet ?? 1) > 0) {
      send = c.createGain();
      send.gain.value = t.send;
      air.connect(send).connect(bus.wet);
    }
    const chain: Chain = {
      src,
      amp,
      air,
      out,
      panner,
      ears,
      extra,
      send,
      lastSide: side,
      lastCut: t.cut,
      lastSend: t.send,
      lastAmp: t.amp,
    };
    v.chain = chain;
    if (looped) {
      src.loop = true;
      const len = v.def.loop;
      if (len && buffer.duration >= len + LOOP_MARGIN) {
        src.loopStart = LOOP_MARGIN;
        src.loopEnd = LOOP_MARGIN + len;
        // several lamps or fires must not run in step
        src.start(when, LOOP_MARGIN + (v.pos ? Math.random() * len * 0.98 : 0));
      } else src.start(when);
    } else src.start(when);
    src.onended = () => {
      this.shots.delete(v);
      this.release(chain);
      if (v.chain === chain) v.chain = null;
    };
  }

  private release(ch: Chain): void {
    ch.src.disconnect();
    ch.amp.disconnect();
    ch.air.disconnect();
    if (ch.out !== ch.air) ch.out.disconnect();
    ch.send?.disconnect();
    for (const n of ch.extra) n.disconnect();
  }

  /** fade a voice out and free it */
  private kill(v: VoiceState, sec: number): void {
    const c = this.ctx;
    const ch = v.chain;
    if (!c || !ch) return;
    v.chain = null;
    this.ramp(ch.amp.gain, 0, sec);
    try {
      ch.src.stop(c.currentTime + sec * 2.4 + 0.03);
    } catch {
      /* already over */
    }
  }

  /** true if there is room for this new sound; the quietest one gives way */
  private makeRoom(v: VoiceState): boolean {
    const loud = (s: VoiceState): number => (s.def.keep ? 100 : 1) * s.gain * this.attenuation(s);
    const same = [...this.shots].filter((s) => s.name === v.name);
    if (same.length >= (v.name === 'letter' ? 12 : MAX_PER_NAME)) {
      const old = same.reduce((a, b) => (a.started <= b.started ? a : b));
      this.shots.delete(old);
      this.kill(old, 0.04);
    }
    if (this.shots.size >= MAX_ONE_SHOTS) {
      const quiet = [...this.shots].reduce((a, b) => (loud(a) <= loud(b) ? a : b));
      if (loud(quiet) > loud(v)) return false;
      this.shots.delete(quiet);
      this.kill(quiet, 0.04);
    }
    return true;
  }

  /** start a loop that should be heard, stop one that cannot be */
  private wake(l: LoopState, sec: number): void {
    const c = this.ctx;
    if (!c || l.dead) return;
    const level = l.gain * this.attenuation(l);
    if (l.chain) {
      if (level < SILENT * 0.6 && (l.pos || l.gain === 0)) this.kill(l, Math.max(0.15, sec));
      return;
    }
    if (level < SILENT) return;
    const b = this.buffers.get(l.name);
    if (b) this.start(l, b, l.rate, Math.max(c.currentTime, l.started), Math.max(0.03, sec), true, 0);
  }

  private refresh(now: boolean): void {
    const c = this.ctx;
    if (!c) return;
    if (!now && c.currentTime - this.lastRefresh < 0.03) return;
    this.lastRefresh = c.currentTime;
    const sec = Math.max(0.12, this.roomUntil - c.currentTime);
    for (const l of [...this.loops]) {
      this.wake(l, 0.25);
      this.shape(l, sec);
    }
    for (const v of this.shots) if (v.pos) this.shape(v, sec);
  }

  private place(p: PannerNode, v: Vec, now: boolean): void {
    const c = this.ctx!;
    if (p.positionX) {
      const set = (a: AudioParam, x: number): void => {
        if (now) a.value = x;
        else a.setTargetAtTime(x, c.currentTime, 0.02);
      };
      set(p.positionX, v[0]);
      set(p.positionY, v[1]);
      set(p.positionZ, v[2]);
    } else p.setPosition(v[0], v[1], v[2]);
  }

  /** every level change goes through here: always from the present value, never a step */
  private ramp(p: AudioParam | undefined, v: number, sec: number): void {
    const c = this.ctx;
    if (!c || !p) return;
    p.setTargetAtTime(v, c.currentTime, Math.max(0.004, sec / 3));
  }

  // ------------------------------------------------------------------ letters

  /** The key that is not right: a thin struck wire with a second one rubbing against it. */
  private renderWrong(c: BaseAudioContext): AudioBuffer {
    const sr = c.sampleRate;
    const n = Math.ceil(0.34 * sr);
    const b = c.createBuffer(1, n, sr);
    const d = b.getChannelData(0);
    for (let i = 0; i < n; i++) {
      const t = i / sr;
      const e = Math.min(1, t / 0.0015) * Math.exp(-t / 0.075) * smooth(0, 0.05, 0.34 - t);
      d[i] =
        (Math.sin(2 * Math.PI * 1183 * t) * 0.4 +
          Math.sin(2 * Math.PI * 1249 * t) * 0.4 +
          Math.sin(2 * Math.PI * 3170 * t) * 0.2 * Math.exp(-t / 0.02)) *
        e;
    }
    return b;
  }
}
