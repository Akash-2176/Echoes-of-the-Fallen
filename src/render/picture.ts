import * as THREE from 'three';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import { Glow } from './glow';
import { TIER, TIERS, wear, type Quality, type Tier } from './tier';
export type { Quality } from './tier';

/** The last step: tone, colour, edges; and the black-and-white negative of the camera's finder. */
const FINAL = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
    tGlow: { value: null as THREE.Texture | null },
    uGlow: { value: 0 },
    uFinder: { value: 0 },
    uLock: { value: 0 },
    uDark: { value: 0 },
    uFear: { value: 0 },
    uTime: { value: 0 },
    uAspect: { value: 1.6 },
    uGrain: { value: 1 },
    uExposure: { value: 1.15 },
  },
  vertexShader: 'varying vec2 vUv; void main(){vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `
varying vec2 vUv; uniform sampler2D tDiffuse,tGlow; uniform float uGlow; uniform float uFinder,uLock,uDark,uFear,uTime,uAspect,uGrain,uExposure;
vec3 seen(vec2 p){vec3 s=texture2D(tDiffuse,p).rgb; if(uGlow>.5)s+=texture2D(tGlow,p).rgb; return s;}
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+uTime*7.13)*43758.5453);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){
  vec2 c=(vUv-.5)*vec2(uAspect,1.); vec3 col;
  if(uFinder>.5){
    /* A 3:2 window with soft corners, glass that bends a little, and everything outside it black. */
    vec2 uv=vUv+ (vUv-.5)*dot(c,c)*.055; float hy=.41, hx=min(hy*1.5,uAspect*.5-.04); hy=hx/1.5;
    float d=box(c,vec2(hx,hy),.035);
    vec3 s=aces(seen(uv)*uExposure*1.7); float l=pow(dot(s,vec3(.25,.6,.15)),1./2.2);
    float n=1.-l; n=smoothstep(.03,.97,n); n=mix(n,n*n*(3.-2.*n),.35);
    if(uFinder>1.5){ /* a developed print: the true tones back, warm grey paper */ float q=1.-n; q=pow(q,.82)*1.12; q*=1.-.3*smoothstep(.2,.62,length(c)); q+=(h(vUv*vec2(1731.,977.))-.5)*.07; gl_FragColor=vec4(vec3(.055,.05,.048)+vec3(.90,.87,.81)*clamp(q,0.,1.),1.); return; }
    n*=1.-.42*smoothstep(.18,.62,length(c)); n+=(h(vUv*vec2(1731.,977.))-.5)*.055*uGrain;
    /* Corner marks and the focus ring, light on dark and dark on light. Drawn here and not by the page: an animated circle over the game made the browser stop for most of a second. */
    vec2 m=abs(c)-vec2(.243,.153); float w=.0011, e=fwidth(c.y);
    float mark=(1.-smoothstep(w,w+e,min(max(abs(m.x),abs(m.y+.016)-.016),max(abs(m.y),abs(m.x+.016)-.016))))*.7;
    float r=length(c), ring=1.-smoothstep(w,w+e,abs(r-mix(.034,.019,uLock))-uLock*.0011), dotIn=(1.-smoothstep(.0035,.0035+e,r))*uLock;
    mark=max(mark,max(ring*mix(.65,1.,uLock),dotIn)); n=mix(n,n>.45?n*.12:.88+n*.12,mark);
    col=vec3(n*.955,n*.975,n); col*=smoothstep(.0015,-.0025,d)*(1.-.5*smoothstep(-.03,0.,d));
  } else {
    vec3 s=seen(vUv)*uExposure; s=aces(s); s=pow(s,vec3(1./2.2));
    float l=dot(s,vec3(.3,.59,.11)); s=mix(vec3(l),s,1.12-uFear*.55); s+=(vec3(.0,.008,.025))*(1.-l);
    float v=smoothstep(.35,1.05,length(c)*(1.+uFear*.35)); s*=1.-v*(.42+.4*uFear);
    s+=(h(vUv*vec2(1731.,977.))-.5)*(.016+.03*uFear)*uGrain; col=s;
  }
  gl_FragColor=vec4(col*(1.-uDark),1.);
}`,
};
/** How far the picture is reduced while playing: fewer pixels first, then what else can be spared without a new preparation. */
const FEWEST = 0.55;
export class Picture {
  readonly renderer: THREE.WebGLRenderer;
  /** what the eye sees, before tone and grain */ private readonly raw: THREE.WebGLRenderTarget;
  private readonly glow = new Glow(0.34, 0.5, 1);
  private readonly last: THREE.ShaderMaterial;
  private readonly quad: FullScreenQuad;
  private tier: Tier = TIER;
  private scale = 1;
  /** 0 nothing spared, 1 shadows are renewed less often, 2 no glow either */ private spare = 0;
  private lights: { l: THREE.Light & { shadow: THREE.LightShadow }; every: number; at: number }[] = [];
  private count = 0;
  constructor(
    canvas: HTMLCanvasElement,
    private scene: THREE.Scene,
    private camera: THREE.PerspectiveCamera,
  ) {
    this.renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: false,
      powerPreference: 'high-performance',
      stencil: false,
      depth: false,
    });
    const r = this.renderer;
    r.outputColorSpace = THREE.LinearSRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = TIER.moon + TIER.key + TIER.torch > 0;
    r.shadowMap.type = THREE.PCFShadowMap;
    r.info.autoReset = false;
    this.raw = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: TIER.samples });
    this.raw.resolveDepthBuffer = false;
    this.last = new THREE.ShaderMaterial({
      ...FINAL,
      uniforms: THREE.UniformsUtils.clone(FINAL.uniforms) as typeof FINAL.uniforms,
      depthTest: false,
      depthWrite: false,
    });
    this.quad = new FullScreenQuad(this.last);
    addEventListener('resize', () => this.resize());
    this.show(scene);
    this.resize();
  }
  /** Another place comes on stage. */
  show(scene: THREE.Scene): void {
    this.scene = scene;
    this.lights = [];
    scene.traverse((o) => {
      const l = o as THREE.Light & { shadow?: THREE.LightShadow };
      if (!l.isLight || !l.castShadow || !l.shadow || o.userData['own']) return;
      l.shadow.autoUpdate = false;
      l.shadow.needsUpdate = true;
      /* the flashlight moves with her eye: its shadows must follow every time */
      const every = o.userData['quick'] ? 1 : TIER.pace;
      this.lights.push({ l: l as THREE.Light & { shadow: THREE.LightShadow }, every, at: this.lights.length });
    });
  }
  get u(): typeof FINAL.uniforms {
    return this.last.uniforms as typeof FINAL.uniforms;
  }
  /** Pixels, soft edges and glow change at once; the rest of a level is built in and changes with the next start. */
  setQuality(q: Quality): void {
    if (this.tier === TIERS[q]) return;
    this.tier = TIERS[q];
    this.scale = 1;
    this.spare = 0;
    if (this.raw.samples !== this.tier.samples) {
      this.raw.samples = this.tier.samples;
      this.raw.dispose();
    }
    this.resize();
  }
  resize(): void {
    const w = Math.max(1, innerWidth),
      h = Math.max(1, innerHeight),
      T = this.tier,
      r = Math.min(devicePixelRatio, T.ratio, Math.sqrt((T.pixels * 1e6) / (w * h))) * this.scale;
    this.renderer.setPixelRatio(r);
    this.renderer.setSize(w, h, false);
    const W = this.renderer.domElement.width,
      H = this.renderer.domElement.height;
    this.raw.setSize(W, H);
    if (T.glow) this.glow.setSize(W, H);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.u.uAspect.value = w / h;
  }
  private sum = 0;
  private n = 0;
  private calm = 0;
  private patience = 14;
  /** what one picture took before the last reduction, to see whether that helped */ private before = 0;
  private useless = 0;
  private bad = 0;
  /** Called for every picture with the seconds since the last one: less when the device cannot keep up, more again when it can. */
  adapt(dt: number): void {
    if (dt > 0.25) return;
    this.sum += dt;
    if (++this.n < 20 || this.sum < 1.2) return;
    const mean = this.sum / this.n;
    this.sum = this.n = 0;
    if (mean > 1 / 50) {
      this.calm = 0;
      /* Fewer pixels did not help: either the screen itself is limited to 30, or it is not the pixels. */
      if (this.before && mean > this.before * 0.94) this.useless++;
      else this.useless = 0;
      this.before = mean;
      if (this.useless >= 2) {
        if (this.spare < 2) {
          this.spare++;
          this.useless = 0;
        } else if (this.scale < 1 && this.scale !== 0.85) {
          /* nothing helps: then at least it may be sharp */ this.scale = 0.85;
          this.resize();
        }
        if (mean > 1 / 26) this.tired();
        return;
      }
      if (this.scale > FEWEST) {
        this.scale = Math.max(FEWEST, this.scale - (mean > 1 / 32 ? 0.25 : 0.13));
        this.resize();
      } else if (this.spare < 2) this.spare++;
      else this.tired();
    } else {
      this.before = 0;
      this.useless = 0;
      this.bad = 0;
      this.calm += 1;
      if (this.calm < this.patience || (this.scale === 1 && !this.spare)) return;
      this.calm = 0;
      /* a careful try; each one that fails makes the next one wait longer */ this.patience = Math.min(120, this.patience * 2);
      if (this.spare) this.spare--;
      else {
        this.scale = Math.min(1, this.scale + 0.13);
        this.resize();
      }
    }
  }
  /** Too slow for several seconds with everything reduced: remember a lower level for the next start. */
  private tired(): void {
    if (++this.bad === 4) {
      wear();
      this.onTired();
    }
  }
  onTired: () => void = () => {};
  get pixelScale(): number {
    return this.scale;
  }
  /** Makes the programs for a list of things at the same time, without stopping the page. */
  private async make(list: readonly THREE.Object3D[]): Promise<void> {
    const r = this.renderer,
      some = {
        traverse: (f: (o: THREE.Object3D) => void) => list.forEach(f),
        traverseVisible: () => undefined,
      } as unknown as THREE.Object3D;
    /* programs differ by what they draw into: ask for them as they will be used */
    r.setRenderTarget(this.raw);
    const done = r.compileAsync(some, this.camera, this.scene);
    r.setRenderTarget(null);
    await done;
  }
  /** Only what the present view shows: enough for the menu. */
  async first(): Promise<void> {
    const C = this.camera,
      F = new THREE.Frustum(),
      list: THREE.Object3D[] = [];
    this.scene.updateMatrixWorld();
    C.updateMatrixWorld();
    F.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(C.projectionMatrix, C.matrixWorldInverse));
    this.scene.traverseVisible((o) => {
      if (
        ((o as THREE.Mesh).isMesh || (o as THREE.Points).isPoints) &&
        o.layers.test(C.layers) &&
        (!o.frustumCulled || F.intersectsObject(o))
      )
        list.push(o);
    });
    await this.make(list);
    performance.mark('compiled');
    this.draw(0);
    this.renderer.getContext().finish();
  }
  /** The programs for everything in this place, seen or not. */
  async programs(): Promise<void> {
    const list: THREE.Object3D[] = [];
    this.scene.traverse((o) => list.push(o));
    await this.make(list);
  }
  /** Draw everything once behind the loading bar, hidden things and the finder's picture too, so that nothing has to be prepared in the middle of play. */
  async warm(): Promise<void> {
    await this.programs();
    const mask = this.camera.layers.mask,
      back: (() => void)[] = [];
    this.camera.layers.enableAll();
    this.scene.traverse((o) => {
      const v = o.visible,
        c = o.frustumCulled;
      let light = false;
      o.traverse((k) => {
        if ((k as THREE.Light).isLight) light = true;
      });
      if (!light || (o as THREE.Mesh).isMesh) o.visible = true;
      o.frustumCulled = false;
      back.push(() => {
        o.visible = v;
        o.frustumCulled = c;
      });
    });
    try {
      for (const f of [0, 1]) {
        this.u.uFinder.value = f;
        for (const { l } of this.lights) l.shadow.needsUpdate = true;
        this.paint();
        this.renderer.getContext().finish();
      }
    } finally {
      for (const f of back) f();
      this.u.uFinder.value = 0;
      this.camera.layers.mask = mask;
    }
    this.draw(0);
  }
  /** The picture in the finder as a small developed print. */
  snap(): string {
    const f = this.u.uFinder.value,
      d = this.u.uDark.value,
      e = this.u.uExposure.value;
    this.u.uFinder.value = 2;
    this.u.uDark.value = 0;
    this.u.uExposure.value = e * 0.8;
    this.paint();
    this.u.uExposure.value = e;
    this.u.uFinder.value = f;
    this.u.uDark.value = d;
    const src = this.renderer.domElement,
      H = src.height,
      hx = Math.min(0.615, (src.width / H) * 0.5 - 0.04),
      w = 2 * hx * H,
      h = w / 1.5,
      c = document.createElement('canvas');
    c.width = 480;
    c.height = 320;
    const g = c.getContext('2d');
    if (!g) return '';
    g.imageSmoothingQuality = 'high';
    g.drawImage(src, (src.width - w) / 2, (H - h) / 2, w, h, 0, 0, 480, 320);
    return c.toDataURL('image/jpeg', 0.74);
  }
  draw(time: number): void {
    this.u.uTime.value = time % 61;
    this.renderer.info.reset();
    this.count++;
    for (const { l, every, at } of this.lights) {
      const n = every * (this.spare ? 2 : 1);
      if (l.intensity > 0 && (this.count + at) % n === 0) l.shadow.needsUpdate = true;
    }
    this.paint();
  }
  private paint(): void {
    const r = this.renderer,
      on = this.tier.glow && this.spare < 2;
    r.setRenderTarget(this.raw);
    r.render(this.scene, this.camera);
    if (on) this.u.tGlow.value = this.glow.render(r, this.raw.texture);
    this.u.uGlow.value = on ? 1 : 0;
    this.u.tDiffuse.value = this.raw.texture;
    r.setRenderTarget(null);
    this.quad.render(r);
  }
}
