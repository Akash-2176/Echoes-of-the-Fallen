/* PCG32 (O'Neill, pcg-random.org, "pcg32_random_r" / XSH RR 64/32).
   Section 10: one seeded PCG32 stream per system, all derived from one world seed.
   The 64-bit state is held as two unsigned 32-bit halves so no BigInt is needed on the hot path. */

import { WORLD_SEED } from './tuning';

const MULT_HI = 0x5851f42d;
const MULT_LO = 0x4c957f2d;

/** (a * b + c) mod 2^64, with every operand split into 32-bit halves. */
function mulAdd64(
  ah: number, al: number,
  bh: number, bl: number,
  ch: number, cl: number,
): [number, number] {
  const a0 = al & 0xffff, a1 = al >>> 16;
  const b0 = bl & 0xffff, b1 = bl >>> 16;
  const p00 = a0 * b0;
  const p01 = a0 * b1;
  const p10 = a1 * b0;
  const p11 = a1 * b1;
  const mid = (p00 >>> 16) + (p01 & 0xffff) + (p10 & 0xffff);
  let lo = (((mid & 0xffff) << 16) | (p00 & 0xffff)) >>> 0;
  const carryHi = p11 + (p01 >>> 16) + (p10 >>> 16) + (mid >>> 16);
  let hi = (carryHi + (Math.imul(al, bh) >>> 0) + (Math.imul(ah, bl) >>> 0)) >>> 0;
  const sum = lo + cl;
  lo = sum >>> 0;
  hi = (hi + ch + (sum > 0xffffffff ? 1 : 0)) >>> 0;
  return [hi, lo];
}

export class Pcg32 {
  private sHi = 0;
  private sLo = 0;
  private iHi = 0;
  private iLo = 1;

  /** Equivalent to pcg32_srandom_r(initstate, initseq) with 64-bit arguments given as halves. */
  constructor(initStateHi: number, initStateLo: number, initSeqHi = 0, initSeqLo = 0) {
    /* inc = (initseq << 1) | 1 */
    this.iHi = ((initSeqHi << 1) | (initSeqLo >>> 31)) >>> 0;
    this.iLo = ((initSeqLo << 1) | 1) >>> 0;
    this.sHi = 0;
    this.sLo = 0;
    this.nextU32();
    const sum = this.sLo + (initStateLo >>> 0);
    this.sLo = sum >>> 0;
    this.sHi = (this.sHi + (initStateHi >>> 0) + (sum > 0xffffffff ? 1 : 0)) >>> 0;
    this.nextU32();
  }

  /** Next unsigned 32-bit output. */
  nextU32(): number {
    const hi = this.sHi;
    const lo = this.sLo;
    [this.sHi, this.sLo] = mulAdd64(hi, lo, MULT_HI, MULT_LO, this.iHi, this.iLo);
    /* xorshifted = ((old >> 18) ^ old) >> 27, truncated to 32 bits; rot = old >> 59 */
    const xh = hi ^ (hi >>> 18);
    const xl = lo ^ ((lo >>> 18) | (hi << 14));
    const xorshifted = ((xl >>> 27) | (xh << 5)) >>> 0;
    const rot = hi >>> 27;
    return ((xorshifted >>> rot) | (xorshifted << ((32 - rot) & 31))) >>> 0;
  }

  /** Float in [0, 1). */
  next(): number {
    return this.nextU32() / 4294967296;
  }

  /** Float in [min, max). */
  range(min: number, max: number): number {
    return min + (max - min) * this.next();
  }

  /** Integer in [min, max] inclusive, without modulo bias (Lemire-style rejection). */
  int(min: number, max: number): number {
    const span = max - min + 1;
    if (span <= 0 || span > 4294967296) throw new RangeError('int(): bad range');
    const limit = 4294967296 - (4294967296 % span);
    let x = this.nextU32();
    while (x >= limit) x = this.nextU32();
    return min + (x % span);
  }
}

/** FNV-1a 32-bit hash of a string, with a caller-chosen offset basis. */
export function fnv1a32(text: string, basis = 0x811c9dc5): number {
  let h = basis >>> 0;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h;
}

/** A named stream derived from the world seed: the same name always gives the same sequence,
    and different names give independent sequences (different PCG increments). */
export function stream(name: string, worldSeed: number = WORLD_SEED): Pcg32 {
  return new Pcg32(0, worldSeed >>> 0, fnv1a32(name, 0x050c5d1f), fnv1a32(name));
}

/** Smooth 1D value noise in [0, 1], built from a seeded lattice. Used for ink pressure and wobble. */
export class ValueNoise1D {
  private readonly lattice: Float32Array;

  constructor(rng: Pcg32, size = 256) {
    this.lattice = new Float32Array(size);
    for (let i = 0; i < size; i++) this.lattice[i] = rng.next();
  }

  sample(x: number): number {
    const n = this.lattice.length;
    const xi = Math.floor(x);
    const t = x - xi;
    const a = this.lattice[((xi % n) + n) % n] ?? 0;
    const b = this.lattice[(((xi + 1) % n) + n) % n] ?? 0;
    const s = t * t * (3 - 2 * t);
    return a + (b - a) * s;
  }
}
