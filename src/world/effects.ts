import * as THREE from 'three';
/** Smoke, sparks and falling snow: small drawn puffs, a fixed number of them, no pictures needed. */
const MAX = 420;
export type Puff = 'smoke' | 'soot' | 'spark' | 'powder' | 'breath';
const KIND: Record<Puff, { k: number; life: number; size: number; grow: number; rise: number; drag: number }> = {
  smoke: { k: 0, life: 5.5, size: 0.22, grow: 0.42, rise: 0.55, drag: 0.7 },
  soot: { k: 1, life: 4, size: 0.25, grow: 0.6, rise: 0.8, drag: 0.9 },
  spark: { k: 2, life: 0.7, size: 0.011, grow: 0, rise: -9, drag: 0.4 },
  powder: { k: 3, life: 1.7, size: 0.16, grow: 0.5, rise: -2.4, drag: 1.6 },
  breath: { k: 4, life: 1.5, size: 0.05, grow: 0.22, rise: 0.12, drag: 2.2 },
};
export class Effects {
  readonly mesh: THREE.Points;
  private p = new Float32Array(MAX * 3);
  private a = new Float32Array(MAX * 4);
  private v = new Float32Array(MAX * 3);
  private life = new Float32Array(MAX);
  private kind: Puff[] = new Array<Puff>(MAX).fill('smoke');
  private next = 0;
  private u = { uSize: { value: 1 }, uLight: { value: new THREE.Color(0.1, 0.13, 0.18) } };
  constructor() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3));
    g.setAttribute('puff', new THREE.BufferAttribute(this.a, 4));
    g.setAttribute('vel', new THREE.BufferAttribute(this.v, 3));
    const m = new THREE.ShaderMaterial({
      uniforms: this.u,
      transparent: true,
      depthWrite: false,
      vertexShader: `attribute vec4 puff; attribute vec3 vel; uniform float uSize; varying vec4 vP; varying vec3 vD; void main(){ vP=puff; vD=vec3(1.,0.,0.); vec4 v=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*v; gl_PointSize=puff.y<=0.?0.:clamp(uSize*puff.x/max(-v.z,.15),1.5,900.); if(puff.z>1.5&&puff.z<2.5&&puff.y>0.){ vec4 b=projectionMatrix*modelViewMatrix*vec4(position-vel*.022,1.); vec2 q=(gl_Position.xy/gl_Position.w-b.xy/max(b.w,.05)); q.x*=projectionMatrix[1][1]/projectionMatrix[0][0]; float l=length(q)+1e-5, px=l*uSize*.5/projectionMatrix[1][1]; float w=max(uSize*puff.x*.5/max(-v.z,.15),1.6); gl_PointSize=clamp(max(px,w*2.),3.,240.); vD=vec3(q.x/l,-q.y/l,w/gl_PointSize); } if(puff.y<=0.)gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader: `varying vec4 vP; varying vec3 vD; uniform vec3 uLight;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){ vec2 c=gl_PointCoord-.5; float r=length(c); if(r>.5)discard; float k=vP.z; if(k>1.5&&k<2.5){ float al=dot(c,vD.xy), ac=abs(c.x*vD.y-c.y*vD.x); float a=smoothstep(.5,.1,abs(al))*smoothstep(vD.z,vD.z*.2,ac); gl_FragColor=vec4(mix(vec3(3.2,.9,.16),vec3(5.5,3.6,1.7),vP.y)*a,a*min(1.,vP.y*2.)); return; }
 float q=n(c*5.+vP.w)*.6+n(c*11.+vP.w*2.)*.4; float a=smoothstep(.5,.12,r+(.5-q)*.28)*vP.y; vec3 col=k<.5?uLight*1.5:k<1.5?uLight*.38:k<3.5?uLight*4.2:uLight*2.2; gl_FragColor=vec4(col*(.7+.6*q),a*(k<.5?.20:k<1.5?.42:k<3.5?.5:.10)); }`,
    });
    this.mesh = new THREE.Points(g, m);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 6;
  }
  add(kind: Puff, x: number, y: number, z: number, vx = 0, vy = 0, vz = 0, spread = 0.1): void {
    const i = this.next;
    this.next = (i + 1) % MAX;
    const r = (): number => (Math.random() - 0.5) * 2 * spread;
    this.p.set([x + r() * 0.4, y + r() * 0.3, z + r() * 0.4], i * 3);
    this.v.set([vx + r(), vy + r(), vz + r()], i * 3);
    this.life[i] = 1;
    this.kind[i] = kind;
    this.a.set([KIND[kind].size * (0.8 + Math.random() * 0.5), 0.001, KIND[kind].k, Math.random() * 40], i * 4);
  }
  burst(kind: Puff, n: number, at: THREE.Vector3, speed: number, up = 0): void {
    for (let i = 0; i < n; i++) {
      const a = Math.random() * 6.283,
        e = Math.random() * 2 - 0.6,
        s = speed * (0.35 + Math.random() * 0.65);
      this.add(kind, at.x, at.y, at.z, Math.cos(a) * s, e * s + up, Math.sin(a) * s, 0.05);
    }
  }
  clear(): void {
    this.life.fill(0);
    for (let i = 0; i < MAX; i++) this.a[i * 4 + 1] = 0;
  }
  update(dt: number, wx: number, wz: number, screenH: number, fov: number, glow: number): void {
    this.u.uSize.value = screenH / Math.tan((fov * Math.PI) / 360);
    this.u.uLight.value.setRGB(0.055 + glow * 0.05, 0.072 + glow * 0.035, 0.105 + glow * 0.02);
    for (let i = 0; i < MAX; i++) {
      if (this.life[i]! <= 0) continue;
      const K = KIND[this.kind[i]!],
        l = (this.life[i] = this.life[i]! - dt / K.life);
      if (l <= 0) {
        this.a[i * 4 + 1] = 0;
        continue;
      }
      const j = i * 3,
        d = Math.exp(-K.drag * dt),
        w = K.k === 2 ? 0 : 1;
      this.v[j] = (this.v[j]! - wx * w) * d + wx * w;
      this.v[j + 2] = (this.v[j + 2]! - wz * w) * d + wz * w;
      this.v[j + 1] = K.k === 2 || K.k === 3 ? this.v[j + 1]! * d + K.rise * dt : (this.v[j + 1]! - K.rise) * d + K.rise;
      for (let q = 0; q < 3; q++) this.p[j + q] = this.p[j + q]! + this.v[j + q]! * dt;
      this.a[i * 4] = this.a[i * 4]! + K.grow * dt;
      const t = 1 - l;
      this.a[i * 4 + 1] = Math.min(1, t * 9) * (K.k === 2 ? l : l * l * (3 - 2 * l));
    }
    const g = this.mesh.geometry;
    g.attributes['position']!.needsUpdate = true;
    g.attributes['puff']!.needsUpdate = true;
    g.attributes['vel']!.needsUpdate = true;
  }
}
