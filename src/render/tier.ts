/** How much picture a device can carry. Four levels; a short test at the start chooses one, or the player does in the settings. */
export type Quality = 'high' | 'medium' | 'low' | 'least';
export interface Tier {
  readonly name: Quality;
  /** pixels drawn at most, in millions, and how many for each point of the screen */ readonly pixels: number;
  readonly ratio: number;
  /** soft edges: samples for each pixel */ readonly samples: number;
  /** light that spills over */ readonly glow: boolean;
  /** size of the shadow pictures of moon, nearest lamp and flashlight; 0 = no shadow */ readonly moon: number;
  readonly key: number;
  readonly torch: number;
  /** lamps that really shine at the same time */ readonly lamps: number;
  /** simpler surfaces: one side of the texture instead of three, less dirt */ readonly lean: boolean;
  /** pixels of one texture tile */ readonly texel: number;
  /** the light copies of all models */ readonly lite: boolean;
  /** metres from which the forest uses its light copies, and from which it is not drawn */ readonly near: number;
  readonly far: number;
  readonly flakes: number;
  /** a shadow picture is renewed every so many frames */ readonly pace: number;
  /** full stereo needs more work than simple stereo */ readonly hrtf: boolean;
  readonly rate: number;
}
const T = (name: Quality, o: Omit<Tier, 'name'>): Tier => ({ name, ...o });
export const TIERS: Record<Quality, Tier> = {
  high: T('high', {
    pixels: 3.7,
    ratio: 1.5,
    samples: 4,
    glow: true,
    moon: 2048,
    key: 1024,
    torch: 1024,
    lamps: 7,
    lean: false,
    texel: 512,
    lite: false,
    near: 48,
    far: 230,
    flakes: 11000,
    pace: 2,
    hrtf: true,
    rate: 44100,
  }),
  medium: T('medium', {
    pixels: 1.5,
    ratio: 2,
    samples: 4,
    glow: true,
    moon: 1024,
    key: 512,
    torch: 512,
    lamps: 5,
    lean: false,
    texel: 512,
    lite: true,
    near: 20,
    far: 170,
    flakes: 7000,
    pace: 3,
    hrtf: true,
    rate: 44100,
  }),
  low: T('low', {
    pixels: 0.8,
    ratio: 2,
    samples: 0,
    glow: false,
    moon: 0,
    key: 0,
    torch: 0,
    lamps: 4,
    lean: true,
    texel: 256,
    lite: true,
    near: 0,
    far: 135,
    flakes: 4000,
    pace: 1,
    hrtf: false,
    rate: 32000,
  }),
  least: T('least', {
    pixels: 0.42,
    ratio: 1.5,
    samples: 0,
    glow: false,
    moon: 0,
    key: 0,
    torch: 0,
    lamps: 3,
    lean: true,
    texel: 128,
    lite: true,
    near: 0,
    far: 105,
    flakes: 2000,
    pace: 1,
    hrtf: false,
    rate: 32000,
  }),
};
/** The level the world was built with. It is set once, before anything is built. */
export let TIER: Tier = TIERS.high;
export const build = (q: Quality): void => {
  TIER = TIERS[q];
};
const ORDER: readonly Quality[] = ['high', 'medium', 'low', 'least'],
  WORN = 'echoes.worn';
export const lower = (q: Quality): Quality => ORDER[Math.min(ORDER.length - 1, ORDER.indexOf(q) + 1)]!;
const worse = (a: Quality, b: Quality): Quality => (ORDER.indexOf(a) > ORDER.indexOf(b) ? a : b);
/** The game was too slow even with the fewest pixels: start one level lower next time. */
export function wear(): void {
  try {
    localStorage.setItem(WORN, lower(TIER.name));
  } catch {
    /* private window: nothing is kept */
  }
}
export function unwear(): void {
  try {
    localStorage.removeItem(WORN);
  } catch {
    /* private window: nothing is kept */
  }
}
/** What the test found; shown by tools/metrics.mjs. `gpu`: ms for the test picture, `cpu`: ms for the test sum. */
export const FOUND = { gpu: 0, cpu: 0, touch: false, soft: false };

/** The kind of sum the game does all day: small steps through objects and numbers. The quickest of a few runs, in ms. */
function thinking(): number {
  let best = 1e9,
    keep = 0;
  for (let k = 0; k < 5; k++) {
    const t = performance.now(),
      m = Array.from({ length: 400 }, (_, i) => ({ a: new Float32Array(16).fill(i % 7), v: { x: i, y: 1, z: 2 } }));
    for (let r = 0; r < 160; r++)
      for (const o of m) {
        const e = o.a,
          x = o.v.x;
        for (let i = 0; i < 16; i++) e[i] = e[i]! * 0.98 + e[(i * 5) & 15]! * 0.01 + x * 1e-4;
        o.v.x = e[3]! + 1;
      }
    keep += m[7]!.a[3]!;
    best = Math.min(best, performance.now() - t);
  }
  return keep === 0.123 ? 0 : best;
}
/** A small picture with the same kind of work as the real one. Returns ms, or -1 without WebGL2. */
function painting(): { ms: number; soft: boolean } {
  const c = document.createElement('canvas');
  c.width = c.height = 512;
  const g = c.getContext('webgl2', { antialias: false, depth: false, powerPreference: 'high-performance' });
  if (!g) return { ms: -1, soft: true };
  const info = g.getExtension('WEBGL_debug_renderer_info'),
    who = String(info ? g.getParameter(info.UNMASKED_RENDERER_WEBGL) : g.getParameter(g.RENDERER)),
    end = (ms: number, soft = false): { ms: number; soft: boolean } => {
      g.getExtension('WEBGL_lose_context')?.loseContext();
      return { ms, soft };
    };
  /* no graphics chip at all: the processor paints */
  if (/swiftshader|llvmpipe|softpipe|software|basic render/i.test(who)) return end(999, true);
  const p = g.createProgram(),
    add = (type: number, src: string): void => {
      const s = g.createShader(type)!;
      g.shaderSource(s, src);
      g.compileShader(s);
      g.attachShader(p, s);
    };
  add(
    g.VERTEX_SHADER,
    `#version 300 es
void main(){vec2 p=vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.;gl_Position=vec4(p,0.,1.);}`,
  );
  add(
    g.FRAGMENT_SHADER,
    `#version 300 es
precision highp float; uniform sampler2D t; uniform float s; out vec4 o;
void main(){ vec2 u=gl_FragCoord.xy/97.; vec3 n=normalize(vec3(u-2.,1.)), c=vec3(0.); for(int i=0;i<24;i++){ float f=float(i)+s; vec4 x=texture(t,u*.31+f*.17); vec3 l=normalize(vec3(sin(f),1.,cos(f))+x.xyz), h=normalize(l+n); float d=max(dot(n,h),0.); c+=x.rgb*max(dot(n,l),0.)/(1.+f)+pow(d,12.+f)*.1; n=normalize(n+(x.xyz-.5)*.05);} o=vec4(c,1.);}`,
  );
  g.linkProgram(p);
  if (!g.getProgramParameter(p, g.LINK_STATUS)) return end(40);
  g.useProgram(p);
  const size = 256,
    d = new Uint8Array(size * size * 4).map((_, i) => (i * 7919) & 255);
  g.bindTexture(g.TEXTURE_2D, g.createTexture());
  g.texImage2D(g.TEXTURE_2D, 0, g.RGBA8, size, size, 0, g.RGBA, g.UNSIGNED_BYTE, d);
  g.generateMipmap(g.TEXTURE_2D);
  g.viewport(0, 0, 512, 512);
  const at = g.getUniformLocation(p, 's'),
    px = new Uint8Array(4),
    /* one read at the end makes the browser wait until everything is painted */
    run = (n: number): number => {
      const t0 = performance.now();
      for (let i = 0; i < n; i++) {
        g.uniform1f(at, i * 0.1);
        g.drawArrays(g.TRIANGLES, 0, 3);
      }
      g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px);
      return performance.now() - t0;
    };
  run(1);
  /* a chip that was asleep needs a moment to wake: the best of several, and more work until it can be measured */
  let n = 4,
    ms = 0;
  const t0 = performance.now();
  for (;;) {
    ms = Math.min(run(n), run(n), run(n));
    if (ms > 12 || n >= 256 || performance.now() - t0 > 260) break;
    n *= 4;
  }
  for (let i = 0; i < 3 && performance.now() - t0 < 200; i++) ms = Math.min(ms, run(n));
  return end(ms / n);
}
/** True when a finger is the main way to point. */
export const fingers = (): boolean =>
  matchMedia('(pointer: coarse)').matches || (navigator.maxTouchPoints > 1 && /iPad|iPhone|Macintosh/.test(navigator.userAgent));

/** Tests the device for a fifth of a second and says which level suits it; null when the browser cannot draw in 3D at all. */
export function choose(): Quality | null {
  const { ms, soft } = painting();
  if (ms < 0) return null;
  FOUND.gpu = ms;
  FOUND.soft = soft;
  FOUND.cpu = thinking();
  FOUND.touch = fingers();
  let q: Quality = ms < GPU[0] ? 'high' : ms < GPU[1] ? 'medium' : ms < GPU[2] ? 'low' : 'least';
  q = worse(q, FOUND.cpu < CPU[0] ? 'high' : FOUND.cpu < CPU[1] ? 'medium' : FOUND.cpu < CPU[2] ? 'low' : 'least');
  if (FOUND.touch) q = worse(q, 'medium');
  let worn: string | null = null;
  try {
    worn = localStorage.getItem(WORN);
  } catch {
    /* private window */
  }
  return worn && worn in TIERS ? worse(q, worn as Quality) : q;
}
/** ms of the two tests up to which a level is chosen. A good laptop (RTX 4050) needs 0.09 and 1.1 ms. */
const GPU = [0.36, 1.1, 3.6] as const,
  CPU = [2.8, 6, 12] as const;
