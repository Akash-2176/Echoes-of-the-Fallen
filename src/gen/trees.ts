/* Trees (§12 "Space-colonization branching, 6 species presets, needles as instanced cards";
   §6 "6 grown pine species"; used for "Pines, dead birches").

   Each tree is grown, not modelled:
     1. A trunk (the leader) is laid from below the ground to the trunk top, bent by the species'
        lean and wind, with a little seeded wobble.
     2. Attraction points fill the species' crown envelope (cone, dome or ovate; optionally in
        clumps and flagged to the lee side of the wind).
     3. Space colonization (Runions, Lane and Prusinkiewicz 2007) grows branches from the trunk
        toward the points, bent by tropism (droop or lift) and wind, killing points it reaches.
     4. Radii follow the pipe model from the twig tips down to the trunk.
     5. Bark: generalized cylinders along the skeleton's chains (parallel-transported frames).
        Thin twigs below a radius are left to the needles.
     6. Needles: cards (a folded, drooping spray of 4 triangles) at the outer nodes. Their normals
        are the crown's (outward from the crown axis), so the ink bands shade a pine as one mass.
     7. Far LOD: a trunk prism plus a tiered shell fitted to the needle cards per height band and
        sector, so the far tree keeps the near tree's silhouette (or, for dead trees, the trunk
        and main limbs as thin prisms).

   Pure: typed arrays out, no three.js, no DOM, so it runs in a worker. Deterministic: every
   random draw comes from a PCG32 stream named by species, variant and seed. */

import { stream, type Pcg32 } from '../core/rng';
import { TREES, TREES_LOOK, WORLD_SEED } from '../core/tuning';

export const VERSION = 1;

export type SpeciesName = keyof typeof TREES.species;
export const SPECIES: readonly SpeciesName[] = ['spruce', 'whitePine', 'ridgePine', 'youngPine', 'snag', 'deadBirch'];

/** Surface kinds, written per vertex into `tone[1]` for the material. */
export const KIND_BARK = 0;
export const KIND_NEEDLES = 1;
export const KIND_BIRCH = 2;
export const KIND_ROCK = 3;

/** One mesh: positions and normals (xyz), tone (spot-black amount 0..1, surface kind) per vertex. */
export interface VegMesh {
  positions: Float32Array;
  normals: Float32Array;
  tone: Float32Array;
  indices: Uint32Array;
}

export interface TreeVariant {
  species: SpeciesName;
  variant: number;
  near: VegMesh;
  far: VegMesh;
  heightM: number;
  /** Trunk radius at breast height, for collision. */
  trunkRadiusM: number;
  /** Bounding sphere around the origin (the trunk's foot at the ground). */
  boundRadiusM: number;
  crownRadiusM: number;
  stats: { nodes: number; nearTris: number; farTris: number; sprays: number; ms: number };
}

type Preset = (typeof TREES.species)[SpeciesName];

/* ---------- Mesh builder ---------- */

class Builder {
  p: number[] = [];
  n: number[] = [];
  t: number[] = [];
  i: number[] = [];
  vert(x: number, y: number, z: number, nx: number, ny: number, nz: number, ink: number, kind: number): number {
    this.p.push(x, y, z);
    const l = Math.hypot(nx, ny, nz) || 1;
    this.n.push(nx / l, ny / l, nz / l);
    this.t.push(ink, kind);
    return this.p.length / 3 - 1;
  }
  tri(a: number, b: number, c: number): void { this.i.push(a, b, c); }
  get tris(): number { return this.i.length / 3; }
  build(): VegMesh {
    return { positions: new Float32Array(this.p), normals: new Float32Array(this.n), tone: new Float32Array(this.t), indices: new Uint32Array(this.i) };
  }
}

export const triangleCount = (m: VegMesh): number => m.indices.length / 3;

/* ---------- Skeleton ---------- */

interface Skeleton {
  x: number[]; y: number[]; z: number[];
  parent: number[];
  depth: number[]; // segments away from the trunk (0 on the trunk)
  trunk: boolean[];
  children: number[][];
  radius: Float64Array;
  tipDist: Int32Array; // segments to the nearest twig tip below this node
}

const smooth = (e0: number, e1: number, x: number): number => {
  const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0)));
  return t * t * (3 - 2 * t);
};

/** Crown radius (as a fraction of the crown's maximum) at height fraction h of the crown. */
function envelope(p: Preset, h: number): number {
  if (h < 0 || h > 1) return 0;
  switch (p.shape) {
    case 'cone': return Math.pow(1 - h, p.shapePower) * smooth(-0.05, 0.12, h);
    case 'dome': return Math.pow(Math.max(0, 1 - Math.pow(h, 3)), p.shapePower) * smooth(-0.1, 0.25, h);
    case 'ovate': return Math.pow(Math.sin(Math.PI * Math.min(1, h * 0.92 + 0.04)), p.shapePower);
  }
}

/** The trunk's axis offset (x toward the lee) at height fraction t of the trunk. */
function leanAt(p: Preset, H: number, t: number, wobble: (t: number) => [number, number]): [number, number] {
  const [wx, wz] = wobble(t);
  return [p.lean * H * t * t + wx, wz];
}

function grow(p: Preset, H: number, rng: Pcg32): Skeleton {
  const seg = p.segmentM;
  const S: Skeleton = { x: [], y: [], z: [], parent: [], depth: [], trunk: [], children: [], radius: new Float64Array(0), tipDist: new Int32Array(0) };
  const add = (x: number, y: number, z: number, parent: number, depth: number, trunk: boolean): number => {
    S.x.push(x); S.y.push(y); S.z.push(z); S.parent.push(parent); S.depth.push(depth); S.trunk.push(trunk); S.children.push([]);
    const id = S.x.length - 1;
    if (parent >= 0) S.children[parent]!.push(id);
    return id;
  };
  /* Trunk wobble: two low-frequency sines with seeded phases. */
  const ph = [rng.range(0, 6.283), rng.range(0, 6.283), rng.range(0, 6.283), rng.range(0, 6.283)];
  const wob = H * 0.012;
  const wobble = (t: number): [number, number] => [
    wob * (Math.sin(t * 7.1 + ph[0]!) + 0.5 * Math.sin(t * 13.3 + ph[1]!)),
    wob * (Math.sin(t * 6.3 + ph[2]!) + 0.5 * Math.sin(t * 11.7 + ph[3]!)),
  ];
  const snapAt = p.snap[1] > 0 ? rng.range(p.snap[0], p.snap[1]) : 1;
  const trunkTop = H * Math.min(p.trunkTop, snapAt);
  const sink = TREES.trunkSinkM;
  const steps = Math.max(2, Math.ceil((trunkTop + sink) / seg));
  let prev = -1;
  for (let k = 0; k <= steps; k++) {
    const y = -sink + (trunkTop + sink) * (k / steps);
    const [ox, oz] = leanAt(p, H, Math.max(0, y) / H, wobble);
    prev = add(ox, y, oz, prev, 0, true);
  }

  /* Attraction points in the crown envelope. */
  const crownLo = H * p.crownBase, crownHi = H * Math.min(1, snapAt);
  const R = H * p.crownRadius;
  const ax: number[] = [], ay: number[] = [], az: number[] = [];
  const centres: Array<[number, number, number]> = [];
  for (let c = 0; c < p.clumps; c++) {
    const h = rng.range(0.1, 0.95);
    const ang = rng.range(0, Math.PI * 2);
    const r = R * envelope(p, h) * rng.range(0.45, 0.95);
    centres.push([Math.cos(ang) * r, crownLo + h * (crownHi - crownLo), Math.sin(ang) * r]);
  }
  const clumpR = R * 0.45;
  let guard = 0;
  while (ax.length < p.attractors && guard++ < p.attractors * 60) {
    let x: number, y: number, z: number;
    if (centres.length) {
      const c = centres[rng.int(0, centres.length - 1)]!;
      x = c[0] + rng.range(-1, 1) * clumpR;
      y = c[1] + rng.range(-1, 1) * clumpR * 0.45; // flattened clumps: layered pads
      z = c[2] + rng.range(-1, 1) * clumpR;
    } else {
      x = rng.range(-R, R);
      y = rng.range(crownLo, crownHi);
      z = rng.range(-R, R);
    }
    const h = (y - crownLo) / Math.max(1e-6, crownHi - crownLo);
    const [ox, oz] = leanAt(p, H, Math.min(1, Math.max(0, y / H)), wobble);
    const dx = x, dz = z;
    const limit = R * envelope(p, h);
    if (Math.hypot(dx, dz) > limit) continue;
    /* Flagged crowns: branches only on the lee side (+x), the windward side stripped. */
    if (p.flag > 0 && dx < -limit * (1 - p.flag) * 0.6) continue;
    ax.push(x + ox); ay.push(y); az.push(z + oz);
  }

  /* Space colonization with incremental nearest-node tracking: nodes are only ever added, so
     each point compares itself with the new nodes only. */
  const na = ax.length;
  const alive = new Uint8Array(na).fill(1);
  const closest = new Int32Array(na).fill(-1);
  const closestD2 = new Float64Array(na);
  const infl2 = (seg * TREES.influenceSegments) ** 2, kill2 = (seg * TREES.killSegments) ** 2;
  closestD2.fill(infl2);
  const consider = (from: number, to: number): void => {
    for (let a = 0; a < na; a++) {
      if (!alive[a]) continue;
      for (let v = from; v < to; v++) {
        const d2 = (S.x[v]! - ax[a]!) ** 2 + (S.y[v]! - ay[a]!) ** 2 + (S.z[v]! - az[a]!) ** 2;
        if (d2 < kill2 && !S.trunk[v]) { alive[a] = 0; break; }
        if (d2 < closestD2[a]!) { closestD2[a] = d2; closest[a] = v; }
      }
    }
  };
  consider(0, S.x.length);
  const trop = p.tropism, wind = p.wind;
  for (let it = 0; it < TREES.maxIterations; it++) {
    const count = S.x.length;
    const sx = new Float64Array(count), sy = new Float64Array(count), sz = new Float64Array(count), sn = new Int32Array(count);
    for (let a = 0; a < na; a++) {
      if (!alive[a]) continue;
      const v = closest[a]!;
      if (v < 0) continue;
      const dx = ax[a]! - S.x[v]!, dy = ay[a]! - S.y[v]!, dz = az[a]! - S.z[v]!;
      const l = Math.hypot(dx, dy, dz) || 1;
      sx[v] = sx[v]! + dx / l; sy[v] = sy[v]! + dy / l; sz[v] = sz[v]! + dz / l; sn[v] = sn[v]! + 1;
    }
    const start = S.x.length;
    for (let v = 0; v < count; v++) {
      if (!sn[v] || S.depth[v]! >= p.maxDepth) continue;
      if (S.trunk[v] && S.y[v]! < crownLo - seg * 2) continue;
      const mag = Math.hypot(sx[v]!, sy[v]!, sz[v]!) / sn[v]!;
      if (mag < 0.15) continue; // balanced pulls: no clear direction
      let dx = sx[v]! / sn[v]! / mag, dy = sy[v]! / sn[v]! / mag, dz = sz[v]! / sn[v]! / mag;
      /* Tropism grows with distance from the trunk, so branches leave it level then droop. */
      const bend = Math.min(1, (S.depth[v]! + 1) / 6);
      dy += trop * bend;
      dx += wind * bend;
      const l = Math.hypot(dx, dy, dz) || 1;
      const nx = S.x[v]! + dx / l * seg, ny = S.y[v]! + dy / l * seg, nz = S.z[v]! + dz / l * seg;
      let dup = false;
      for (const c of S.children[v]!) if ((S.x[c]! - nx) ** 2 + (S.y[c]! - ny) ** 2 + (S.z[c]! - nz) ** 2 < (seg * 0.45) ** 2) { dup = true; break; }
      if (dup) continue;
      add(nx, ny, nz, v, S.depth[v]! + 1, false);
    }
    if (S.x.length === start) break;
    consider(start, S.x.length);
  }

  /* Pipe-model radii, scaled so the trunk at the ground has the species' radius. */
  const n = S.x.length;
  const r = new Float64Array(n);
  const tip = new Int32Array(n).fill(1 << 20);
  const e = TREES.pipeExponent;
  for (let v = n - 1; v >= 0; v--) {
    const ch = S.children[v]!;
    if (!ch.length) { r[v] = 1; tip[v] = 0; continue; }
    let s = 0;
    for (const c of ch) { s += r[c]! ** e; tip[v] = Math.min(tip[v]!, tip[c]! + 1); }
    r[v] = s ** (1 / e);
  }
  /* The trunk tapers at least linearly to its top, whatever the branching. */
  const groundIdx = Math.round(sink / ((trunkTop + sink) / steps));
  const scale = p.trunkRadiusM / r[Math.min(groundIdx, n - 1)]!;
  for (let v = 0; v < n; v++) r[v] = r[v]! * scale;
  for (let v = 0; v <= steps; v++) {
    const t = Math.max(0, S.y[v]!) / Math.max(1e-6, trunkTop);
    const taper = p.trunkRadiusM * (1 - 0.85 * t);
    r[v] = Math.max(r[v]!, taper);
  }
  S.radius = r;
  S.tipDist = tip;
  return S;
}

/* ---------- Bark tubes ---------- */

interface Chain { nodes: number[] }

function chains(S: Skeleton): Chain[] {
  const out: Chain[] = [];
  const walk = (start: number, from: number): void => {
    const nodes = from >= 0 ? [from, start] : [start];
    let v = start;
    for (;;) {
      const ch = S.children[v]!;
      if (!ch.length) break;
      let best = ch[0]!;
      for (const c of ch) if (S.radius[c]! > S.radius[best]!) best = c;
      for (const c of ch) if (c !== best) walk(c, v);
      nodes.push(best);
      v = best;
    }
    out.push({ nodes });
  };
  walk(0, -1);
  return out;
}

interface BarkOpts { minRadius: number; stride: number; trunkSides: number; branchSides: number; kind: number; snapped: boolean; rng: Pcg32 }

function barkTubes(S: Skeleton, list: Chain[], o: BarkOpts, b: Builder): void {
  for (const ch of list) {
    const isTrunk = ch.nodes.length > 1 && S.trunk[ch.nodes[1]!]! && S.trunk[ch.nodes[0]!]!;
    const first = ch.nodes[isTrunk ? 0 : 1] ?? ch.nodes[0]!;
    if (S.radius[first]! < o.minRadius) continue;
    /* Rings: the chain's nodes at the stride, cut where the radius falls below the minimum. */
    const ring: number[] = [];
    for (let k = 0; k < ch.nodes.length; k++) {
      const v = ch.nodes[k]!;
      const last = k === ch.nodes.length - 1;
      if (k > 0 && S.radius[v]! < o.minRadius) { ring.push(v); break; }
      if (k === 0 || last || k % o.stride === 0) ring.push(v);
    }
    if (ring.length < 2) continue;
    const sides = isTrunk ? o.trunkSides : o.branchSides;
    /* Parallel-transported frame. */
    let tx = S.x[ring[1]!]! - S.x[ring[0]!]!, ty = S.y[ring[1]!]! - S.y[ring[0]!]!, tz = S.z[ring[1]!]! - S.z[ring[0]!]!;
    let tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
    let nx = Math.abs(ty) < 0.9 ? 0 : 1, ny = Math.abs(ty) < 0.9 ? 1 : 0, nz = 0;
    let d = nx * tx + ny * ty + nz * tz;
    nx -= d * tx; ny -= d * ty; nz -= d * tz;
    let nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    let prevRing = -1;
    const lastK = ring.length - 1;
    const taperTip = !(isTrunk && o.snapped) && S.radius[ring[lastK]!]! < o.minRadius * 1.6;
    for (let k = 0; k <= lastK; k++) {
      const v = ring[k]!;
      if (k > 0) {
        const a = ring[k - 1]!, c = ring[Math.min(lastK, k + 1)]!;
        tx = S.x[c]! - S.x[a]!; ty = S.y[c]! - S.y[a]!; tz = S.z[c]! - S.z[a]!;
        if (k === lastK) { tx = S.x[v]! - S.x[a]!; ty = S.y[v]! - S.y[a]!; tz = S.z[v]! - S.z[a]!; }
        tl = Math.hypot(tx, ty, tz) || 1; tx /= tl; ty /= tl; tz /= tl;
        d = nx * tx + ny * ty + nz * tz;
        nx -= d * tx; ny -= d * ty; nz -= d * tz;
        nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
      }
      const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx;
      const px = S.x[v]!, py = S.y[v]!, pz = S.z[v]!;
      if (k === lastK && taperTip) {
        /* A closed point at the twig end. */
        const tipV = b.vert(px, py, pz, tx, ty, tz, 0, o.kind);
        for (let s = 0; s < sides; s++) b.tri(prevRing + s, prevRing + (s + 1) % sides, tipV);
        break;
      }
      let rad = S.radius[v]!;
      if (isTrunk && k === 0) rad *= TREES.rootFlare;
      const base = b.p.length / 3;
      const jag = isTrunk && o.snapped && k === lastK;
      for (let s = 0; s < sides; s++) {
        const a = (s / sides) * Math.PI * 2;
        const cx = Math.cos(a), sx = Math.sin(a);
        const ox = nx * cx + bx * sx, oy = ny * cx + by * sx, oz = nz * cx + bz * sx;
        /* A snapped top: the last ring's rim is torn to different heights. */
        const rise = jag ? o.rng.range(0, 1) ** 2 * rad * 5 : 0;
        b.vert(px + ox * rad + tx * rise, py + oy * rad + ty * rise, pz + oz * rad + tz * rise, ox, oy, oz, 0, o.kind);
      }
      if (prevRing >= 0) {
        for (let s = 0; s < sides; s++) {
          const s1 = (s + 1) % sides;
          b.tri(prevRing + s, base + s, prevRing + s1);
          b.tri(prevRing + s1, base + s, base + s1);
        }
      }
      if (k === lastK) {
        /* Close the end: a sunken centre for the snapped trunk, a flat cap otherwise. */
        const sinkC = jag ? -rad * 0.8 : 0;
        const c = b.vert(px + tx * sinkC, py + ty * sinkC, pz + tz * sinkC, tx, ty, tz, jag ? 0.6 : 0, o.kind);
        for (let s = 0; s < sides; s++) b.tri(base + s, c, base + (s + 1) % sides);
      }
      prevRing = base;
    }
  }
}

/* ---------- Needle cards ---------- */

interface Spray { bx: number; by: number; bz: number; dx: number; dy: number; dz: number; sx: number; sy: number; sz: number; len: number; wid: number }

function sprays(S: Skeleton, p: Preset, H: number, count: number, rng: Pcg32): Spray[] {
  if (count <= 0) return [];
  const cands: number[] = [];
  const n = S.x.length;
  let trunkTopY = 0;
  for (let v = 0; v < n; v++) if (S.trunk[v]) trunkTopY = Math.max(trunkTopY, S.y[v]!);
  for (let v = 1; v < n; v++) {
    if (S.trunk[v]) {
      if (S.y[v]! > trunkTopY - H * p.leaderSprays) cands.push(v);
      continue;
    }
    if (S.tipDist[v]! <= p.sprayReach) cands.push(v);
  }
  /* Seeded shuffle, then cycle through the candidates until the species' count is placed. */
  for (let k = cands.length - 1; k > 0; k--) {
    const j = rng.int(0, k);
    const t = cands[k]!; cands[k] = cands[j]!; cands[j] = t;
  }
  const out: Spray[] = [];
  if (!cands.length) return out;
  for (let k = 0; k < count; k++) {
    const v = cands[k % cands.length]!;
    const par = S.parent[v]!;
    /* Anywhere along the twig's last segment, so the cards spread instead of bunching at nodes. */
    const u = rng.range(0.15, 1);
    let dx = S.x[v]! - S.x[par]!, dy = S.y[v]! - S.y[par]!, dz = S.z[v]! - S.z[par]!;
    if (S.trunk[v]) {
      /* Leader sprays fan out from the trunk top. */
      const a = rng.range(0, Math.PI * 2);
      dx = Math.cos(a); dz = Math.sin(a); dy = rng.range(0.2, 0.9);
    }
    let l = Math.hypot(dx, dy, dz) || 1;
    dx /= l; dy /= l; dz /= l;
    /* Spread around the twig a little, and droop. */
    dx += rng.range(-0.35, 0.35); dz += rng.range(-0.35, 0.35); dy += rng.range(-0.2, 0.2) - p.sprayDroop;
    l = Math.hypot(dx, dy, dz) || 1;
    dx /= l; dy /= l; dz /= l;
    /* Side vector: level across the spray, rolled a little. */
    let sx = -dz, sy = 0, sz = dx;
    const sl = Math.hypot(sx, sz) || 1;
    sx /= sl; sz /= sl;
    const roll = rng.range(-0.45, 0.45);
    const ux = sy * dz - sz * dy, uy = sz * dx - sx * dz, uz = sx * dy - sy * dx;
    const c = Math.cos(roll), s = Math.sin(roll);
    const rx = sx * c + ux * s, ry = sy * c + uy * s, rz = sz * c + uz * s;
    const scale = rng.range(0.75, 1.2) * (S.trunk[v] ? 0.8 : 1) * TREES_LOOK.spraySizeScale;
    const len = p.sprayLengthM * scale, wid = p.sprayWidthM * scale;
    const ax = S.x[par]! + (S.x[v]! - S.x[par]!) * u, ay = S.y[par]! + (S.y[v]! - S.y[par]!) * u, az = S.z[par]! + (S.z[v]! - S.z[par]!) * u;
    out.push({ bx: ax - dx * len * 0.3, by: ay - dy * len * 0.3, bz: az - dz * len * 0.3, dx, dy, dz, sx: rx, sy: ry, sz: rz, len, wid });
  }
  return out;
}

/** The crown's shape per height band and sector: centroid and outer radius, fitted to points. */
interface CrownBands {
  lo: number; hi: number; bands: number; sectors: number;
  cx: Float64Array; cz: Float64Array; radius: Float64Array; // radius[b * sectors + s]
}

function fitCrown(pts: number[], bands: number, sectors: number): CrownBands {
  let lo = Infinity, hi = -Infinity;
  for (let k = 1; k < pts.length; k += 3) { lo = Math.min(lo, pts[k]!); hi = Math.max(hi, pts[k]!); }
  const B: CrownBands = { lo, hi, bands, sectors, cx: new Float64Array(bands), cz: new Float64Array(bands), radius: new Float64Array(bands * sectors) };
  const cnt = new Int32Array(bands);
  const band = (y: number): number => Math.min(bands - 1, Math.max(0, Math.floor((y - lo) / Math.max(1e-6, hi - lo) * bands)));
  for (let k = 0; k < pts.length; k += 3) { const b = band(pts[k + 1]!); B.cx[b] = B.cx[b]! + pts[k]!; B.cz[b] = B.cz[b]! + pts[k + 2]!; cnt[b] = cnt[b]! + 1; }
  for (let b = 0; b < bands; b++) if (cnt[b]) { B.cx[b] = B.cx[b]! / cnt[b]!; B.cz[b] = B.cz[b]! / cnt[b]!; }
  /* Empty bands borrow their neighbour's centre. */
  for (let b = 1; b < bands; b++) if (!cnt[b]) { B.cx[b] = B.cx[b - 1]!; B.cz[b] = B.cz[b - 1]!; }
  for (let k = 0; k < pts.length; k += 3) {
    const b = band(pts[k + 1]!);
    const dx = pts[k]! - B.cx[b]!, dz = pts[k + 2]! - B.cz[b]!;
    const s = Math.floor(((Math.atan2(dz, dx) / (Math.PI * 2)) + 1) * sectors) % sectors;
    const i = b * sectors + s;
    B.radius[i] = Math.max(B.radius[i]!, Math.hypot(dx, dz));
  }
  /* Bands the needles missed take the larger of their neighbours' radii, so the shell never
     pinches to the trunk. */
  const bandMax = (b: number): number => { let m = 0; for (let s = 0; s < sectors; s++) m = Math.max(m, B.radius[b * sectors + s]!); return m; };
  for (let b = 0; b < bands; b++) {
    if (bandMax(b) > 0) continue;
    let lo = b - 1, hi = b + 1;
    while (lo >= 0 && bandMax(lo) === 0) lo--;
    while (hi < bands && bandMax(hi) === 0) hi++;
    for (let s = 0; s < sectors; s++) {
      const a = lo >= 0 ? B.radius[lo * sectors + s]! : 0, c = hi < bands ? B.radius[hi * sectors + s]! : 0;
      B.radius[b * sectors + s] = Math.max(a, c);
    }
  }
  /* Smooth around each band and fill empty sectors. */
  for (let b = 0; b < bands; b++) {
    const row = B.radius.slice(b * sectors, (b + 1) * sectors);
    let mx = 0;
    for (const r of row) mx = Math.max(mx, r);
    for (let s = 0; s < sectors; s++) {
      const a = row[(s + sectors - 1) % sectors]!, c = row[(s + 1) % sectors]!, m = row[s]!;
      B.radius[b * sectors + s] = Math.max(mx * 0.3, 0.5 * m + 0.25 * (a + c));
    }
  }
  return B;
}

/** Crown normal at a point: outward from the crown axis, tipped up. */
function crownNormal(C: CrownBands, x: number, y: number, z: number): [number, number, number, number] {
  const b = Math.min(C.bands - 1, Math.max(0, Math.floor((y - C.lo) / Math.max(1e-6, C.hi - C.lo) * C.bands)));
  const dx = x - C.cx[b]!, dz = z - C.cz[b]!;
  const d = Math.hypot(dx, dz);
  const s = Math.floor(((Math.atan2(dz, dx) / (Math.PI * 2)) + 1) * C.sectors) % C.sectors;
  const rRel = d / Math.max(1e-3, C.radius[b * C.sectors + s]!);
  const h = (y - C.lo) / Math.max(1e-6, C.hi - C.lo);
  const up = 0.35 + 0.5 * h;
  const inv = d > 1e-4 ? 1 / d : 0;
  return [dx * inv, up, dz * inv, rRel];
}

function needleCards(list: Spray[], C: CrownBands, spot: number, f: number, b: Builder): void {
  for (const s of list) {
    const ux = s.sy * s.dz - s.sz * s.dy, uy = s.sz * s.dx - s.sx * s.dz, uz = s.sx * s.dy - s.sy * s.dx;
    const L = s.len, W = s.wid / 2;
    const pts: Array<[number, number, number]> = [
      [s.bx, s.by, s.bz],
      [s.bx + s.dx * L * 0.42 + s.sx * W - ux * f * W, s.by + s.dy * L * 0.42 + s.sy * W - uy * f * W, s.bz + s.dz * L * 0.42 + s.sz * W - uz * f * W],
      [s.bx + s.dx * L * 0.48 + ux * 0.05 * L, s.by + s.dy * L * 0.48 + uy * 0.05 * L, s.bz + s.dz * L * 0.48 + uz * 0.05 * L],
      [s.bx + s.dx * L * 0.42 - s.sx * W - ux * f * W, s.by + s.dy * L * 0.42 - s.sy * W - uy * f * W, s.bz + s.dz * L * 0.42 - s.sz * W - uz * f * W],
      [s.bx + s.dx * L, s.by + s.dy * L - L * 0.12, s.bz + s.dz * L],
    ];
    const ids = pts.map(([x, y, z]) => {
      const [nx, ny, nz, rRel] = crownNormal(C, x, y, z);
      /* Spot black in the crown's core and underside: pines read as ink masses. */
      const ink = spot * smooth(TREES_LOOK.crownInk[0], TREES_LOOK.crownInk[1], rRel);
      return b.vert(x, y, z, nx, ny, nz, ink, KIND_NEEDLES);
    });
    b.tri(ids[0]!, ids[1]!, ids[2]!);
    b.tri(ids[0]!, ids[2]!, ids[3]!);
    b.tri(ids[2]!, ids[1]!, ids[4]!);
    b.tri(ids[2]!, ids[4]!, ids[3]!);
  }
}

/* ---------- Far LOD ---------- */

/** The far crown: tiered skirts for the cone species (spruce, young pine), or one continuous,
    irregular shell (twice as many rings) for the domed and flagged pines. */
function farShell(C: CrownBands, tiered: boolean, tiersIn: number, taper: number, spot: number, b: Builder): void {
  const tiers = tiered ? tiersIn : tiersIn * 2;
  const S = C.sectors;
  /* Resample the fitted bands to the tier count. */
  const tierR = (t: number, s: number): number => {
    const b0 = Math.min(C.bands - 1, Math.floor((t / tiers) * C.bands));
    const b1 = Math.min(C.bands - 1, Math.floor(((t + 1) / tiers) * C.bands - 1e-6));
    let r = 0;
    for (let k = b0; k <= b1; k++) r = Math.max(r, C.radius[k * S + s]!);
    return r;
  };
  const tierC = (t: number): [number, number] => {
    const k = Math.min(C.bands - 1, Math.floor(((t + 0.5) / tiers) * C.bands));
    return [C.cx[k]!, C.cz[k]!];
  };
  const tierH = (C.hi - C.lo) / tiers;
  const ringAt = (y: number, cx: number, cz: number, rs: (s: number) => number, ink: number): number => {
    const base = b.p.length / 3;
    for (let s = 0; s < S; s++) {
      const a = (s + 0.5) / S * Math.PI * 2;
      const r = rs(s);
      const x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r;
      const [nx, ny, nz] = crownNormal(C, x, y, z);
      b.vert(x, y, z, nx, ny, nz, ink, KIND_NEEDLES);
    }
    return base;
  };
  const strip = (lo: number, hi: number): void => {
    for (let s = 0; s < S; s++) {
      const s1 = (s + 1) % S;
      b.tri(lo + s, hi + s, lo + s1);
      b.tri(lo + s1, hi + s, hi + s1);
    }
  };
  /* Underside: a cone from the trunk below the lowest tier. */
  const [c0x, c0z] = tierC(0);
  const under = b.vert(c0x, C.lo - tierH * 0.15, c0z, 0, -1, 0, spot, KIND_NEEDLES);
  let prevTop = -1;
  if (!tiered) {
    for (let t = 0; t < tiers; t++) {
      const [cx, cz] = tierC(t);
      const f = t / (tiers - 1);
      const ink = spot * (TREES_LOOK.farInk[0] + (TREES_LOOK.farInk[1] - TREES_LOOK.farInk[0]) * f);
      const ring = ringAt(C.lo + (t + 0.5) * tierH, cx, cz, (s) => tierR(t, s) * (t === tiers - 1 ? 0.6 : 1), ink);
      if (t === 0) for (let s = 0; s < S; s++) b.tri(under, ring + s, ring + (s + 1) % S);
      else strip(prevTop, ring);
      prevTop = ring;
    }
  }
  for (let t = 0; tiered && t < tiers; t++) {
    const [cx, cz] = tierC(t);
    const yLo = C.lo + t * tierH - (t > 0 ? tierH * TREES_LOOK.farTierRise : 0);
    const yHi = C.lo + (t + 1) * tierH;
    const skirt = ringAt(yLo, cx, cz, (s) => tierR(t, s), spot * TREES_LOOK.farInk[0]);
    if (t === 0) for (let s = 0; s < S; s++) b.tri(under, skirt + s, skirt + (s + 1) % S);
    else strip(prevTop, skirt);
    const top = ringAt(yHi, cx, cz, (s) => tierR(t, s) * (t === tiers - 1 ? 0.25 : taper), spot * TREES_LOOK.farInk[1]);
    strip(skirt, top);
    prevTop = top;
  }
  const [tcx, tcz] = tierC(tiers - 1);
  const apex = b.vert(tcx, C.hi + tierH * TREES_LOOK.farApexRise, tcz, 0, 1, 0, 0, KIND_NEEDLES);
  for (let s = 0; s < S; s++) b.tri(prevTop + s, apex, prevTop + (s + 1) % S);
}

/* ---------- Species variants ---------- */

/** Grows one species variant: near and far LOD meshes plus its collision and culling sizes. */
export function growTree(species: SpeciesName, variant: number, seed = WORLD_SEED): TreeVariant {
  const t0 = performance.now();
  const p = TREES.species[species];
  const rng = stream(`trees:${species}:${variant}`, seed);
  const H = rng.range(p.heightM[0], p.heightM[1]);
  const S = grow(p, H, rng);
  const list = chains(S);
  const foliage = p.sprays > 0;
  const kind = species === 'deadBirch' ? KIND_BIRCH : KIND_BARK;
  const snapped = p.snap[1] > 0;

  /* Bark under its share of the near budget (thin branches dropped first; the needles hide
     them), then as many needle cards as the rest of the budget allows. */
  const barkBudget = foliage ? TREES.nearTrisMax * TREES_LOOK.barkTrisShare : TREES.nearTrisMax;
  let near = new Builder();
  let minR = p.minBarkRadiusM;
  for (let attempt = 0; attempt < 12; attempt++) {
    near = new Builder();
    barkTubes(S, list, { minRadius: minR, stride: foliage ? 2 : 1, trunkSides: p.barkSides, branchSides: p.branchSides, kind, snapped, rng: stream(`trees:${species}:${variant}:cap`, seed) }, near);
    if (near.tris <= barkBudget) break;
    minR *= 1.25;
  }
  const sprayCount = Math.min(Math.round(p.sprays * TREES_LOOK.sprayCountScale), Math.floor((TREES.nearTrisMax - near.tris) / TREES.sprayTris));

  /* The crown fit (from the needle cards) shapes their normals and the far shell. */
  const sp = sprays(S, p, H, sprayCount, rng);
  const sprayPts: number[] = [];
  for (const s of sp) sprayPts.push(s.bx + s.dx * s.len * 0.5, s.by + s.dy * s.len * 0.5, s.bz + s.dz * s.len * 0.5, s.bx + s.dx * s.len, s.by + s.dy * s.len - s.len * 0.12, s.bz + s.dz * s.len);
  const crown = foliage ? fitCrown(sprayPts, Math.max(8, p.farTiers * 2), TREES.farSides) : null;

  if (crown) needleCards(sp, crown, p.spot, p.sprayFold, near);

  /* Far. */
  const far = new Builder();
  if (crown) {
    /* Trunk prism to the crown, then the tiered shell. */
    const trunkNodes: number[] = [];
    for (let v = 0; v < S.x.length && S.trunk[v]; v++) trunkNodes.push(v);
    const inner = trunkNodes.filter((v) => S.y[v]! <= crown.lo + (crown.hi - crown.lo) * 0.3);
    const ends = inner.length >= 2 ? [inner[0]!, inner[inner.length - 1]!] : trunkNodes.slice(0, 2);
    barkTubes(S, [{ nodes: ends }], { minRadius: 0, stride: 1, trunkSides: 4, branchSides: 3, kind, snapped: false, rng }, far);
    farShell(crown, p.shape === 'cone', p.farTiers, p.farTierTaper, p.spot, far);
  } else {
    /* Dead trees: trunk and main limbs as thin prisms, thinned until under the budget. */
    let fr = p.minBarkRadiusM * 2.5;
    for (let attempt = 0; attempt < 16; attempt++) {
      const fb = new Builder();
      barkTubes(S, list, { minRadius: fr, stride: 3, trunkSides: 4, branchSides: 3, kind, snapped, rng: stream(`trees:${species}:${variant}:cap`, seed) }, fb);
      if (fb.tris <= TREES.farTrisMax || attempt === 15) { far.p = fb.p; far.n = fb.n; far.t = fb.t; far.i = fb.i; break; }
      fr *= 1.2;
    }
  }

  /* Sizes. */
  let bound = 0, crownR = 0, top = 0;
  for (let k = 0; k < near.p.length; k += 3) {
    const x = near.p[k]!, y = near.p[k + 1]!, z = near.p[k + 2]!;
    bound = Math.max(bound, Math.hypot(x, y, z));
    crownR = Math.max(crownR, Math.hypot(x, z));
    top = Math.max(top, y);
  }
  const nearMesh = near.build(), farMesh = far.build();
  return {
    species, variant, near: nearMesh, far: farMesh,
    heightM: top,
    trunkRadiusM: S.radius[Math.min(S.x.length - 1, Math.round(TREES.trunkSinkM / p.segmentM) + 2)]!,
    boundRadiusM: bound,
    crownRadiusM: crownR,
    stats: { nodes: S.x.length, nearTris: triangleCount(nearMesh), farTris: triangleCount(farMesh), sprays: sp.length, ms: performance.now() - t0 },
  };
}

/** Every species variant, in bucket order: species-major, then variant. */
export function generateTrees(seed = WORLD_SEED): TreeVariant[] {
  const out: TreeVariant[] = [];
  for (const s of SPECIES) for (let v = 0; v < TREES.variants; v++) out.push(growTree(s, v, seed));
  return out;
}

/** FNV-1a over a mesh's bytes: a geometry fingerprint for determinism checks and caches. */
export function meshHash(m: VegMesh): string {
  let h = 0x811c9dc5;
  for (const arr of [m.positions, m.normals, m.tone, m.indices]) {
    const bytes = new Uint8Array(arr.buffer, arr.byteOffset, arr.byteLength);
    for (let i = 0; i < bytes.length; i++) { h ^= bytes[i]!; h = Math.imul(h, 0x01000193) >>> 0; }
  }
  return h.toString(16).padStart(8, '0');
}
