/** What has happened in Area 2, The Labs. */
export interface LabsState {
  /** Tess has said what to do; the three night logs */ told: boolean;
  log1: boolean;
  log2: boolean;
  log3: boolean;
  /** the first chair that is no chair: 0 not there yet, 1 it stands in the corridor, 2 she knows */ chair: 0 | 1 | 2;
  /** the names on the breakers are readable; how many are on, in the right order */ names: boolean;
  on: number;
  power: boolean;
  tape: boolean;
  hook: boolean;
  key: boolean;
  open: boolean;
  /** she has seen who is in the cell */ seen: boolean;
  choice: '' | 'release' | 'purge' | 'walk';
  filmOffice: boolean;
  filmStore: boolean;
  /** the photo has made the one in the cell real */ figure: boolean;
  art: [boolean, boolean, boolean];
  /** doors that stand open */ doors: string[];
}
/** What has happened in Area 3, The Wards. */
export interface WardsState {
  /** the false Tess in the hall is gone or passed */ met: boolean;
  keys: boolean;
  book: boolean;
  /** which cell the real one is in; which doors were asked, and which stand open */ real: 0 | 1 | 2;
  asked: number[];
  opened: number[];
  tess: boolean;
  /** the three patient files; the hidden one is real now; the wall that is not there is gone */ file3: boolean;
  file7: boolean;
  file12: boolean;
  shown: boolean;
  wall: boolean;
  code: boolean;
  father: '' | 'sit' | 'hand' | 'photo' | 'past';
  carl: boolean;
  /** she walks back with the lantern */ lead: boolean;
  candles: string[];
  films: string[];
  doors: string[];
  notes: string[];
}
/** What has happened in Area 4, The Core. */
export interface CoreState {
  told: boolean;
  chart: boolean;
  /** the wall in front of the third valve is gone */ wall: boolean;
  /** what the three valves stand on, 0 to 6 */ red: number;
  blue: number;
  yellow: number;
  bridge: boolean;
  choice: '' | 'self' | 'carl' | 'break';
  /** the figures a photo holds for good */ held: number[];
  films: string[];
  doors: string[];
  notes: string[];
}
/** What has happened in Area 5, The Echo. */
export interface EchoState {
  /** how often she has come through; 5 = out of the corridor */ round: number;
  plain: boolean;
  /** the scenes that are not as they were */ untrue: string[];
  /** the lies she has taken from him */ lies: string[];
  end: '' | 'burn' | 'stay' | 'leave' | 'carry';
}
/** Everything the game has to remember. Small on purpose: the whole world can be rebuilt from it. */
export interface State {
  area: 1 | 2 | 3 | 4 | 5;
  labs: LabsState;
  wards: WardsState;
  core: CoreState;
  echo: EchoState;
  arrived: boolean;
  camera: boolean;
  note: boolean;
  wall: boolean;
  bridge: boolean;
  box: boolean;
  man: boolean;
  fuse: boolean;
  placed: boolean;
  power: boolean;
  met: boolean;
  chosen: boolean;
  filmShed: boolean;
  /** Tess has spoken over the intercom; the second one has appeared */ called: boolean;
  two: boolean;
  /** photos left on the roll in the camera, spare rolls in the pocket */ film: number;
  rolls: number;
  real: 0 | 1;
  x: number;
  z: number;
  yaw: number;
  photos: number;
  caught: number;
  seconds: number;
  taught: string[];
}
export const freshLabs = (): LabsState => ({
  told: false,
  log1: false,
  log2: false,
  log3: false,
  chair: 0,
  names: false,
  on: 0,
  power: false,
  tape: false,
  hook: false,
  key: false,
  open: false,
  seen: false,
  choice: '',
  filmOffice: false,
  filmStore: false,
  figure: false,
  art: [false, false, false],
  doors: [],
});
export const freshWards = (): WardsState => ({
  met: false,
  keys: false,
  book: false,
  real: Math.floor(Math.random() * 3) as 0 | 1 | 2,
  asked: [],
  opened: [],
  tess: false,
  file3: false,
  file7: false,
  file12: false,
  shown: false,
  wall: false,
  code: false,
  father: '',
  carl: false,
  lead: false,
  candles: [],
  films: [],
  doors: [],
  notes: [],
});
export const freshCore = (): CoreState => ({
  told: false,
  chart: false,
  wall: false,
  red: 0,
  blue: 0,
  yellow: 0,
  bridge: false,
  choice: '',
  held: [],
  films: [],
  doors: [],
  notes: [],
});
export const freshEcho = (): EchoState => ({ round: 0, plain: false, untrue: [], lies: [], end: '' });
export const fresh = (real: 0 | 1): State => ({
  area: 1,
  labs: freshLabs(),
  wards: freshWards(),
  core: freshCore(),
  echo: freshEcho(),
  arrived: false,
  camera: false,
  note: false,
  wall: false,
  bridge: false,
  box: false,
  man: false,
  fuse: false,
  placed: false,
  power: false,
  met: false,
  chosen: false,
  filmShed: false,
  called: false,
  two: false,
  film: 0,
  rolls: 0,
  real,
  x: 0,
  z: 0,
  yaw: 0,
  photos: 0,
  caught: 0,
  seconds: 0,
  taught: [],
});
export type Place =
  'road' | 'camera' | 'wall' | 'bridge' | 'shed' | 'clearing' | 'fuse' | 'fusebox' | 'lever' | 'lift' | 'tess' | 'inside';
/** The one thing to do now, in words and as a place. */
export function goalOf(s: State): { text: string; place: Place } {
  if (!s.arrived) return { text: 'Drive up to Ashmoor', place: 'road' };
  if (!s.camera) return { text: 'Look in the guard hut', place: 'camera' };
  if (!s.wall) return { text: 'Find a way through the hut', place: 'wall' };
  if (!s.bridge) return { text: 'Cross the gap', place: 'bridge' };
  if (!s.box) return { text: 'Find the generator', place: 'shed' };
  if (!s.man) return { text: 'Find a fuse for the generator', place: 'clearing' };
  if (!s.fuse) return { text: 'Take the fuse', place: 'fuse' };
  if (!s.placed) return { text: 'Put the fuse in the fuse box', place: 'fusebox' };
  if (!s.power) return { text: 'Start the generator', place: 'lever' };
  if (!s.met) return { text: 'Follow the lamps to the lift', place: 'lift' };
  if (!s.chosen) return { text: 'Take the real Tess with you', place: 'tess' };
  return { text: 'Get into the lift', place: 'inside' };
}
const KEY = 'echoes.save.1';
export const saveState = (s: State): void => {
  try {
    localStorage.setItem(KEY, JSON.stringify(s));
  } catch {
    /* storage is full or off: the game goes on without saving */
  }
};
export function loadState(): State | null {
  try {
    const s = JSON.parse(localStorage.getItem(KEY) ?? 'null') as State | null;
    return s && typeof s.film === 'number' && s.arrived
      ? {
          ...fresh(0),
          ...s,
          labs: { ...freshLabs(), ...s.labs },
          wards: { ...freshWards(), ...s.wards },
          core: { ...freshCore(), ...s.core },
          echo: { ...freshEcho(), ...s.echo },
        }
      : null;
  } catch {
    return null;
  }
}
export const clearState = (): void => localStorage.removeItem(KEY);
/** What stays when an area is finished: how far she got, and what she decided. Later areas and the endings read it. */
export interface Story {
  reached: number;
  real: 0 | 1;
  cell: LabsState['choice'];
  drawings: number;
  father: WardsState['father'];
  conduit: CoreState['choice'];
  /** endings she has seen */ endings: string[];
}
const STORY = 'echoes.story.1';
export function loadStory(): Story {
  const none: Story = { reached: 1, real: 0, cell: '', drawings: 0, father: '', conduit: '', endings: [] };
  try {
    return { ...none, ...(JSON.parse(localStorage.getItem(STORY) ?? '{}') as Partial<Story>) };
  } catch {
    return none;
  }
}
export function saveStory(p: Partial<Story>): void {
  const was = loadStory();
  try {
    localStorage.setItem(STORY, JSON.stringify({ ...was, ...p, reached: Math.max(was.reached, p.reached ?? 1) }));
  } catch {
    /* storage is full or off */
  }
}
/** Maren as she leaves the lift in Area 2. `from`: how she ended Area 1; without it she starts with a full camera. */
export function enterLabs(from: State | null): State {
  const s: State = {
    ...fresh(from?.real ?? loadStory().real),
    arrived: true,
    camera: true,
    note: true,
    wall: true,
    bridge: true,
    box: true,
    man: true,
    fuse: true,
    placed: true,
    power: true,
    met: true,
    chosen: true,
    called: true,
    two: true,
    area: 2,
    film: 6,
    rolls: 1,
    x: 0.1,
    z: 1.7,
    yaw: 0,
  };
  if (from) {
    s.film = from.film;
    s.rolls = from.rolls;
    s.photos = from.photos;
    s.caught = from.caught;
    s.seconds = from.seconds;
    s.taught = [...from.taught];
  } else s.taught = ['roll', 'haven', 'shoot', 'chase'];
  return s;
}
/** Maren at the start of Areas 3, 4 and 5. `from`: how she ended the area before; without it she starts with a full camera. */
export function enterArea(area: 3 | 4 | 5, from: State | null): State {
  const s = enterLabs(from?.area === 1 ? null : from);
  s.area = area;
  s.x = 0.1;
  s.z = 1.7;
  s.yaw = 0;
  s.wards = freshWards();
  s.core = freshCore();
  s.echo = freshEcho();
  s.taught = [...new Set([...s.taught, 'mold', 'haven2', 'shootMold'])];
  if (s.film + s.rolls * 6 < 4) s.rolls = Math.max(1, s.rolls);
  return s;
}
