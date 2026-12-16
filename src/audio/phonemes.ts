/* Phoneme inventory for the formant voice (§8 step 3).
   Monophthong formant targets are the adult-male means of Hillenbrand, Getty, Clark and
   Wheeler (1995), "Acoustic characteristics of American English vowels"; diphthongs,
   consonants, bandwidths and durations follow Klatt (1979, 1980): "Synthesis by rule of
   segmental durations in English sentences" and "Software for a cascade/parallel formant
   synthesizer". Frequencies here are adult-male values; tracks.ts scales them by
   VOICE_BASE_FORMANT_SCALE and each profile's tractScale. Amplitudes are in Klatt's dB scale,
   where a stressed vowel's voicing is 60 dB.
   Visemes: the 12 mouth shapes of §7, numbered as VISEMES below. */

export type Phone =
  | 'AA' | 'AE' | 'AH' | 'AO' | 'AW' | 'AX' | 'AY' | 'EH' | 'ER' | 'EY' | 'IH' | 'IY' | 'OW' | 'OY' | 'UH' | 'UW'
  | 'B' | 'CH' | 'D' | 'DH' | 'F' | 'G' | 'HH' | 'JH' | 'K' | 'L' | 'M' | 'N' | 'NG' | 'P' | 'R' | 'S' | 'SH'
  | 'T' | 'TH' | 'V' | 'W' | 'Y' | 'Z' | 'ZH';

export type Kind = 'vowel' | 'glide' | 'liquid' | 'nasal' | 'fricative' | 'stop' | 'affricate' | 'aspirate';
export type Place = 'labial' | 'labiodental' | 'dental' | 'alveolar' | 'palatal' | 'velar' | 'glottal' | 'none';

/** Parallel-branch amplitudes in Klatt dB: A2, A3, A4, A5, A6 and the bypass AB. */
export type ParallelDb = readonly [number, number, number, number, number, number];

export interface PhoneDef {
  kind: Kind;
  voiced: boolean;
  place: Place;
  /** F1..F3 targets (Hz). For diphthongs, the start. */
  f: readonly [number, number, number];
  /** B1..B3 bandwidths (Hz). */
  b: readonly [number, number, number];
  /** Diphthong end target, if the formants glide inside the segment. */
  fEnd?: readonly [number, number, number];
  /** Inherent and minimum duration (ms), Klatt 1979 table. */
  inh: number;
  min: number;
  /** Voicing amplitude, Klatt dB. 0 means no voicing. */
  av: number;
  /** Frication spectrum (fricatives, affricate release, stop bursts). */
  par?: ParallelDb;
  /** Frication source level, Klatt dB. */
  af?: number;
  /** Nasal zero frequency during the murmur (the nasal pole stays at NASAL_POLE_HZ). */
  fnz?: number;
  viseme: number;
}

/** The 12 mouth shapes of §7, in index order. */
export const VISEMES = [
  'rest', 'MBP', 'FV', 'TH', 'LTDN', 'KG', 'SZ', 'R', 'OO', 'AA', 'OH', 'EE',
] as const;
export type VisemeName = (typeof VISEMES)[number];
const V = (n: VisemeName): number => VISEMES.indexOf(n);

export const NASAL_POLE_HZ = 270;
export const NASAL_POLE_BW = 100;
/** Pole and zero at the same frequency cancel: an un-nasalized tract. */
export const NASAL_ZERO_REST_HZ = 270;

export const PHONES: Readonly<Record<Phone, PhoneDef>> = {
  /* Vowels */
  IY: { kind: 'vowel', voiced: true, place: 'none', f: [342, 2322, 3000], b: [45, 200, 400], inh: 155, min: 55, av: 60, viseme: V('EE') },
  IH: { kind: 'vowel', voiced: true, place: 'none', f: [427, 2034, 2684], b: [50, 100, 140], inh: 135, min: 40, av: 60, viseme: V('EE') },
  EY: { kind: 'vowel', voiced: true, place: 'none', f: [476, 2089, 2691], b: [70, 100, 200], fEnd: [360, 2300, 2900], inh: 190, min: 100, av: 60, viseme: V('EE') },
  EH: { kind: 'vowel', voiced: true, place: 'none', f: [580, 1799, 2605], b: [60, 90, 200], inh: 150, min: 70, av: 60, viseme: V('EE') },
  AE: { kind: 'vowel', voiced: true, place: 'none', f: [588, 1952, 2601], b: [70, 150, 320], inh: 230, min: 80, av: 60, viseme: V('AA') },
  AA: { kind: 'vowel', voiced: true, place: 'none', f: [768, 1333, 2522], b: [130, 70, 160], inh: 240, min: 100, av: 60, viseme: V('AA') },
  AO: { kind: 'vowel', voiced: true, place: 'none', f: [652, 997, 2538], b: [90, 100, 80], inh: 240, min: 100, av: 60, viseme: V('OH') },
  OW: { kind: 'vowel', voiced: true, place: 'none', f: [497, 910, 2459], b: [80, 70, 70], fEnd: [420, 850, 2400], inh: 220, min: 80, av: 60, viseme: V('OH') },
  UH: { kind: 'vowel', voiced: true, place: 'none', f: [469, 1122, 2434], b: [80, 100, 80], inh: 160, min: 60, av: 60, viseme: V('OO') },
  UW: { kind: 'vowel', voiced: true, place: 'none', f: [378, 1100, 2343], b: [65, 110, 140], fEnd: [350, 997, 2343], inh: 210, min: 70, av: 60, viseme: V('OO') },
  ER: { kind: 'vowel', voiced: true, place: 'none', f: [474, 1379, 1710], b: [100, 60, 110], inh: 180, min: 80, av: 60, viseme: V('R') },
  AH: { kind: 'vowel', voiced: true, place: 'none', f: [623, 1200, 2550], b: [80, 50, 140], inh: 140, min: 60, av: 60, viseme: V('AA') },
  AX: { kind: 'vowel', voiced: true, place: 'none', f: [550, 1260, 2470], b: [80, 50, 140], inh: 120, min: 60, av: 58, viseme: V('AA') },
  AY: { kind: 'vowel', voiced: true, place: 'none', f: [660, 1200, 2550], b: [100, 70, 200], fEnd: [400, 1880, 2500], inh: 250, min: 150, av: 60, viseme: V('AA') },
  AW: { kind: 'vowel', voiced: true, place: 'none', f: [640, 1230, 2550], b: [80, 70, 140], fEnd: [420, 940, 2350], inh: 260, min: 100, av: 60, viseme: V('AA') },
  OY: { kind: 'vowel', voiced: true, place: 'none', f: [550, 960, 2400], b: [80, 50, 130], fEnd: [360, 1820, 2450], inh: 280, min: 150, av: 60, viseme: V('OH') },

  /* Glides and liquids. Glides are held long enough (60 to 100 ms) that their formant targets
     are heard, not only the transitions: a short Y reads as an H. */
  W: { kind: 'glide', voiced: true, place: 'labial', f: [290, 610, 2150], b: [50, 80, 60], inh: 100, min: 60, av: 58, viseme: V('OO') },
  Y: { kind: 'glide', voiced: true, place: 'palatal', f: [260, 2250, 3020], b: [40, 150, 300], inh: 100, min: 60, av: 58, viseme: V('EE') },
  R: { kind: 'liquid', voiced: true, place: 'alveolar', f: [310, 1060, 1380], b: [70, 100, 120], inh: 80, min: 30, av: 56, viseme: V('R') },
  L: { kind: 'liquid', voiced: true, place: 'alveolar', f: [310, 1050, 2880], b: [50, 100, 280], inh: 80, min: 40, av: 56, viseme: V('LTDN') },

  /* Nasals. The murmur is a strong low resonance (F1 near 270 Hz), weak upper formants (wide
     bandwidths) and a nasal zero whose frequency marks the place: about 1 kHz for M, 1.6 kHz
     for N, 3 kHz for NG (Fujimura 1962; Kurowski and Blumstein 1987). The F2/F3 values here
     are the loci the neighbouring vowels glide to, which carry the place to the ear. */
  M: { kind: 'nasal', voiced: true, place: 'labial', f: [270, 1100, 2150], b: [100, 400, 500], fnz: 1000, inh: 70, min: 60, av: 53, viseme: V('MBP') },
  N: { kind: 'nasal', voiced: true, place: 'alveolar', f: [270, 1600, 2600], b: [100, 400, 500], fnz: 1600, inh: 60, min: 50, av: 53, viseme: V('LTDN') },
  NG: { kind: 'nasal', voiced: true, place: 'velar', f: [270, 1990, 2850], b: [100, 400, 500], fnz: 3000, inh: 95, min: 60, av: 53, viseme: V('KG') },

  /* Fricatives. par = A2..A6, AB (Klatt 1980 table). af is calibrated so each fricative's RMS
     relative to a stressed vowel sits at the strong end of measured English, for clarity: S about
     -6 dB, SH -4, Z -10, ZH -8, F and TH about -26, V -20, DH -18 (Jongman, Wayland and Wong 2000). The check is
     tests/voice.test.ts. */
  F: { kind: 'fricative', voiced: false, place: 'labiodental', f: [340, 1100, 2080], b: [200, 120, 150], par: [0, 0, 0, 0, 0, 57], af: 20, inh: 100, min: 80, av: 0, viseme: V('FV') },
  V: { kind: 'fricative', voiced: true, place: 'labiodental', f: [220, 1100, 2080], b: [60, 90, 120], par: [0, 0, 0, 0, 0, 57], af: 27, inh: 60, min: 40, av: 47, viseme: V('FV') },
  TH: { kind: 'fricative', voiced: false, place: 'dental', f: [320, 1290, 2540], b: [200, 90, 200], par: [0, 0, 0, 0, 28, 48], af: 29, inh: 90, min: 60, av: 0, viseme: V('TH') },
  DH: { kind: 'fricative', voiced: true, place: 'dental', f: [270, 1290, 2540], b: [60, 80, 170], par: [0, 0, 0, 0, 28, 48], af: 38, inh: 50, min: 30, av: 47, viseme: V('TH') },
  S: { kind: 'fricative', voiced: false, place: 'alveolar', f: [320, 1390, 2530], b: [200, 80, 200], par: [0, 0, 0, 0, 52, 0], af: 54, inh: 105, min: 60, av: 0, viseme: V('SZ') },
  Z: { kind: 'fricative', voiced: true, place: 'alveolar', f: [240, 1390, 2530], b: [70, 60, 180], par: [0, 0, 0, 0, 52, 0], af: 51, inh: 75, min: 40, av: 47, viseme: V('SZ') },
  SH: { kind: 'fricative', voiced: false, place: 'palatal', f: [300, 1840, 2750], b: [200, 100, 300], par: [0, 57, 48, 48, 46, 0], af: 60, inh: 105, min: 80, av: 0, viseme: V('SZ') },
  ZH: { kind: 'fricative', voiced: true, place: 'palatal', f: [280, 1820, 2740], b: [70, 100, 300], par: [0, 57, 48, 48, 46, 0], af: 53, inh: 70, min: 40, av: 47, viseme: V('SZ') },
  HH: { kind: 'aspirate', voiced: false, place: 'glottal', f: [450, 1450, 2450], b: [300, 160, 300], inh: 80, min: 20, av: 0, viseme: V('KG') },

  /* Stops: f = locus targets; par = burst spectrum. af is calibrated (with VOICE_BURST_DB) so a
     burst's RMS relative to a stressed vowel is about -22 dB for P, -25 B, -10 T, -15 D,
     -12 K and -17 G: labial bursts are weakest, alveolar and velar strongest. */
  P: { kind: 'stop', voiced: false, place: 'labial', f: [400, 1100, 2150], b: [300, 150, 220], par: [0, 0, 0, 0, 0, 63], af: 36, inh: 85, min: 50, av: 0, viseme: V('MBP') },
  B: { kind: 'stop', voiced: true, place: 'labial', f: [200, 1100, 2150], b: [60, 110, 130], par: [0, 0, 0, 0, 0, 63], af: 33, inh: 85, min: 60, av: 0, viseme: V('MBP') },
  T: { kind: 'stop', voiced: false, place: 'alveolar', f: [400, 1600, 2600], b: [300, 120, 250], par: [0, 30, 45, 57, 63, 0], af: 58, inh: 75, min: 50, av: 0, viseme: V('LTDN') },
  D: { kind: 'stop', voiced: true, place: 'alveolar', f: [200, 1600, 2600], b: [60, 100, 170], par: [0, 47, 60, 62, 60, 0], af: 57, inh: 75, min: 50, av: 0, viseme: V('LTDN') },
  K: { kind: 'stop', voiced: false, place: 'velar', f: [300, 1990, 2850], b: [250, 160, 330], par: [0, 53, 43, 45, 45, 0], af: 72, inh: 80, min: 60, av: 0, viseme: V('KG') },
  G: { kind: 'stop', voiced: true, place: 'velar', f: [200, 1990, 2850], b: [60, 150, 280], par: [0, 53, 43, 45, 45, 0], af: 67, inh: 80, min: 60, av: 0, viseme: V('KG') },

  /* Affricates: a stop closure released into the fricative */
  CH: { kind: 'affricate', voiced: false, place: 'palatal', f: [350, 1800, 2820], b: [200, 90, 300], par: [0, 44, 60, 53, 53, 0], af: 66, inh: 70, min: 50, av: 0, viseme: V('SZ') },
  JH: { kind: 'affricate', voiced: true, place: 'palatal', f: [260, 1800, 2820], b: [60, 80, 270], par: [0, 44, 60, 53, 53, 0], af: 58, inh: 70, min: 50, av: 0, viseme: V('SZ') },
};

export const isVowel = (p: Phone): boolean => PHONES[p].kind === 'vowel';
export const isSonorant = (p: Phone): boolean => {
  const k = PHONES[p].kind;
  return k === 'vowel' || k === 'glide' || k === 'liquid' || k === 'nasal';
};
export const isObstruent = (p: Phone): boolean => !isSonorant(p);
export const ALL_PHONES = Object.keys(PHONES) as Phone[];
export const isPhone = (s: string): s is Phone => s in PHONES;
