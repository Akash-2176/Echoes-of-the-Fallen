import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/examples/jsm/postprocessing/ShaderPass.js';

/** The last step: tone, colour, edges; and the black-and-white negative of the camera's finder. */
const FINAL = {
  uniforms: {
    tDiffuse: { value: null as THREE.Texture | null },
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
varying vec2 vUv; uniform sampler2D tDiffuse; uniform float uFinder,uLock,uDark,uFear,uTime,uAspect,uGrain,uExposure;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+uTime*7.13)*43758.5453);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float box(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){
  vec2 c=(vUv-.5)*vec2(uAspect,1.); vec3 col;
  if(uFinder>.5){
    /* A 3:2 window with soft corners, glass that bends a little, and everything outside it black. */
    vec2 uv=vUv+ (vUv-.5)*dot(c,c)*.055; float hy=.41, hx=min(hy*1.5,uAspect*.5-.04); hy=hx/1.5;
    float d=box(c,vec2(hx,hy),.035);
    vec3 s=aces(texture2D(tDiffuse,uv).rgb*uExposure*1.7); float l=pow(dot(s,vec3(.25,.6,.15)),1./2.2);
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
    vec3 s=texture2D(tDiffuse,vUv).rgb*uExposure; s=aces(s); s=pow(s,vec3(1./2.2));
    float l=dot(s,vec3(.3,.59,.11)); s=mix(vec3(l),s,1.12-uFear*.55); s+=(vec3(.0,.008,.025))*(1.-l);
    float v=smoothstep(.35,1.05,length(c)*(1.+uFear*.35)); s*=1.-v*(.42+.4*uFear);
    s+=(h(vUv*vec2(1731.,977.))-.5)*(.016+.03*uFear)*uGrain; col=s;
  }
  gl_FragColor=vec4(col*(1.-uDark),1.);
}`,
};
export type Quality = 'high' | 'medium' | 'low';
export class Picture {
  readonly renderer: THREE.WebGLRenderer;
  private composer: EffectComposer;
  private bloom: UnrealBloomPass;
  private final: ShaderPass;
  private see: RenderPass;
  private scale = 1;
  private quality: Quality = 'high';
  private slow = 0;
  private fast = 0;
  constructor(
    canvas: HTMLCanvasElement,
    private scene: THREE.Scene,
    private camera: THREE.PerspectiveCamera,
  ) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false });
    const r = this.renderer;
    r.outputColorSpace = THREE.LinearSRGBColorSpace;
    r.toneMapping = THREE.NoToneMapping;
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;
    r.info.autoReset = false;
    this.composer = new EffectComposer(r, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
    this.see = new RenderPass(scene, camera);
    this.composer.addPass(this.see);
    this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.34, 0.5, 1.0);
    this.composer.addPass(this.bloom);
    this.final = new ShaderPass(FINAL);
    this.composer.addPass(this.final);
    addEventListener('resize', () => this.resize());
    this.resize();
  }
  /** Another place comes on stage. */
  show(scene: THREE.Scene): void {
    this.scene = scene;
    this.see.scene = scene;
  }
  get u(): typeof FINAL.uniforms {
    return this.final.uniforms as typeof FINAL.uniforms;
  }
  setQuality(q: Quality): void {
    this.quality = q;
    this.scale = 1;
    this.bloom.enabled = q !== 'low';
    this.resize();
  }
  resize(): void {
    const w = innerWidth,
      h = innerHeight,
      cap = this.quality === 'high' ? 1.5 : this.quality === 'medium' ? 1 : 0.7;
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, cap) * this.scale);
    this.renderer.setSize(w, h, false);
    this.composer.setPixelRatio(this.renderer.getPixelRatio());
    this.composer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
    this.u.uAspect.value = w / h;
  }
  /** Fewer pixels when the computer cannot keep up, more again when it can. */
  adapt(dt: number): void {
    if (dt > 0.1) return;
    this.slow = dt > 1 / 52 ? this.slow + dt : Math.max(0, this.slow - dt * 0.7);
    this.fast = dt < 1 / 85 ? this.fast + dt : 0;
    if (this.slow > 1.5 && this.scale > 0.6) {
      this.scale = Math.max(0.6, this.scale - 0.15);
      this.slow = 0;
      this.resize();
    } else if (this.fast > 12 && this.scale < 1) {
      this.scale = Math.min(1, this.scale + 0.15);
      this.fast = 0;
      this.resize();
    }
  }
  get pixelScale(): number {
    return this.scale;
  }
  /** Draw everything once behind the loading bar, hidden things and the finder's picture too, so that nothing has to be prepared in the middle of play. */
  async warm(): Promise<void> {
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
      await this.renderer.compileAsync(this.scene, this.camera);
      for (const f of [0, 1]) {
        this.u.uFinder.value = f;
        this.draw(0);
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
    this.composer.render();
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
    this.composer.render();
  }
}
