import { describe, expect, it } from 'vitest';
import { Pcg32, ValueNoise1D, fnv1a32, stream } from '../src/core/rng';

/* Straight transcription of pcg32_random_r / pcg32_srandom_r in 64-bit BigInt arithmetic. */
class Pcg32Reference {
  private state = 0n;
  private inc = 0n;
  private static readonly MASK = (1n << 64n) - 1n;
  constructor(initState: bigint, initSeq: bigint) {
    this.inc = ((initSeq << 1n) | 1n) & Pcg32Reference.MASK;
    this.next();
    this.state = (this.state + initState) & Pcg32Reference.MASK;
    this.next();
  }
  next(): number {
    const old = this.state;
    this.state = (old * 6364136223846793005n + this.inc) & Pcg32Reference.MASK;
    const xorshifted = Number((((old >> 18n) ^ old) >> 27n) & 0xffffffffn);
    const rot = Number(old >> 59n);
    return ((xorshifted >>> rot) | (xorshifted << ((32 - rot) & 31))) >>> 0;
  }
}

const split = (v: bigint): [number, number] => [Number((v >> 32n) & 0xffffffffn), Number(v & 0xffffffffn)];

describe('PCG32', () => {
  it('matches the published pcg32 demo vector (seed 42, sequence 54)', () => {
    const rng = new Pcg32(0, 42, 0, 54);
    const out = Array.from({ length: 6 }, () => rng.nextU32());
    expect(out).toEqual([0xa15c02b7, 0x7b47f409, 0xba1d3330, 0x83d2f293, 0xbfa4784b, 0xcbed606e]);
  });

  it('matches a 64-bit BigInt reference for many seeds and sequences', () => {
    const seeds: Array<[bigint, bigint]> = [
      [0n, 0n], [1987n, 1n], [0xdeadbeefcafebaben, 0x0123456789abcdefn],
      [0xffffffffffffffffn, 0xffffffffffffffffn], [42n, 54n], [1n << 63n, 7n],
    ];
    for (const [s, q] of seeds) {
      const [sh, sl] = split(s);
      const [qh, ql] = split(q & ((1n << 63n) - 1n));
      const fast = new Pcg32(sh, sl, qh, ql);
      const ref = new Pcg32Reference(s, q & ((1n << 63n) - 1n));
      for (let i = 0; i < 5000; i++) expect(fast.nextU32()).toBe(ref.next());
    }
  });

  it('gives identical named streams and independent different streams', () => {
    const a1 = stream('terrain'), a2 = stream('terrain'), b = stream('trees');
    const xa = Array.from({ length: 32 }, () => a1.nextU32());
    expect(Array.from({ length: 32 }, () => a2.nextU32())).toEqual(xa);
    expect(Array.from({ length: 32 }, () => b.nextU32())).not.toEqual(xa);
  });

  it('keeps floats in [0, 1) and ints in range without bias drift', () => {
    const rng = stream('range-test');
    const counts = [0, 0, 0, 0, 0, 0];
    for (let i = 0; i < 60000; i++) {
      const f = rng.next();
      expect(f).toBeGreaterThanOrEqual(0);
      expect(f).toBeLessThan(1);
      const n = rng.int(0, 5);
      counts[n] = (counts[n] ?? 0) + 1;
    }
    for (const c of counts) expect(Math.abs(c - 10000)).toBeLessThan(500);
  });

  it('hashes with FNV-1a (known vectors)', () => {
    expect(fnv1a32('')).toBe(0x811c9dc5);
    expect(fnv1a32('a')).toBe(0xe40c292c);
    expect(fnv1a32('foobar')).toBe(0xbf9cf968);
  });

  it('produces smooth deterministic value noise in [0, 1]', () => {
    const n1 = new ValueNoise1D(stream('noise'));
    const n2 = new ValueNoise1D(stream('noise'));
    for (let x = -50; x < 50; x += 0.37) {
      const v = n1.sample(x);
      expect(v).toBe(n2.sample(x));
      expect(v).toBeGreaterThanOrEqual(0);
      expect(v).toBeLessThanOrEqual(1);
      expect(Math.abs(n1.sample(x + 0.001) - v)).toBeLessThan(0.01);
    }
  });
});
