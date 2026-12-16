/* The frame layout shared by the track builder (main thread) and the synthesizer (worklet).
   One frame per VOICE_FRAME_MS; amplitudes are linear, frequencies and bandwidths in Hz.
   The synthesizer interpolates linearly between frames. */

export const P = {
  F0: 0,
  AV: 1, // voicing
  AH: 2, // aspiration (cascade)
  AF: 3, // frication (parallel)
  AB: 4, // parallel bypass
  A2: 5, A3: 6, A4: 7, A5: 8, A6: 9, // parallel formant amplitudes
  F1: 10, F2: 11, F3: 12, F4: 13, F5: 14, F6: 15,
  B1: 16, B2: 17, B3: 18, B4: 19, B5: 20, B6: 21,
  FNP: 22, BNP: 23, FNZ: 24, BNZ: 25, // nasal pole and zero
  OQ: 26, // glottal open quotient
  TILT: 27, // source low-pass coefficient
  CREAK: 28, // vocal fry 0..1
  JITTER: 29, // period jitter (fraction)
  SHIMMER: 30, // amplitude shimmer (dB)
  BREATH: 31, // breath noise under voicing (fraction of voicing)
  LIP: 32, // lip-noise impulse amplitude (non-zero on the frame it fires)
  GAIN: 33, // overall gain
} as const;

export const PARAM_COUNT = 34;

/** Klatt dB to the synthesizer's linear amplitude: 60 dB, a stressed vowel, is 1.0. */
export const dbToLin = (db: number): number => (db <= 0 ? 0 : 10 ** ((db - 60) / 20));

/** A rendered parameter score for one line. */
export interface Score {
  frames: Float32Array; // frameCount * PARAM_COUNT
  frameCount: number;
  frameMs: number;
  /** Seed for the synthesizer's noise and jitter. */
  seed: number;
}
