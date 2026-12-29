import * as THREE from 'three';
/** Falling snow in a box that follows the viewer. Nothing falls under a roof. */
export class Snow {
  readonly mesh: THREE.Points;
  private u: {
    uT: { value: number };
    uEye: { value: THREE.Vector3 };
    uSize: { value: number };
    uDry: { value: THREE.Vector4[] };
    uNear: { value: number };
    uGust: { value: THREE.Vector2 };
    uStorm: { value: number };
    uWind: { value: THREE.Vector2 };
  };
  private t = 0;
  private wind = new THREE.Vector2();
  constructor(roofs: readonly (readonly [number, number, number, number])[], count = 11000) {
    const g = new THREE.BufferGeometry(),
      a = new Float32Array(count * 3);
    for (let i = 0; i < a.length; i++) a[i] = Math.random();
    g.setAttribute('position', new THREE.BufferAttribute(a, 3));
    this.u = {
      uT: { value: 0 },
      uEye: { value: new THREE.Vector3() },
      uSize: { value: 1 },
      uDry: { value: roofs.map((r) => new THREE.Vector4(...r)) },
      uNear: { value: 0.25 },
      uGust: { value: new THREE.Vector2() },
      uStorm: { value: 0 },
      uWind: { value: new THREE.Vector2(1, 0) },
    };
    const m = new THREE.ShaderMaterial({
      uniforms: this.u,
      transparent: true,
      depthWrite: false,
      vertexShader: `
uniform float uT,uSize,uNear; uniform vec3 uEye; uniform vec2 uGust,uWind; uniform float uStorm; uniform vec4 uDry[${roofs.length}]; varying float vA; varying vec3 vL;
void main(){ const vec3 B=vec3(34.,16.,34.); float s=fract(position.x*91.7+position.z*13.3);
 vec3 p=position*B; p.y-=uT*(.75+.7*s); float w=fract(position.y*57.3+position.x*7.1); float on=step(w,.42+.58*uStorm); p.xz+=uGust*(.7+.6*s); p.x+=sin(uT*(.6+s)+s*40.)*.35; p.z+=cos(uT*(.5+s)+s*70.)*.35;
 p=mod(p-uEye+B*.5,B)-B*.5+uEye; vec4 v=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; float d=-v.z; float k=on;
 /* In a storm each flake is drawn as a short streak along the wind, as the eye would see it. */ vec4 v2=v+viewMatrix*vec4(uWind.x,-1.2,uWind.y,0.)*.028; vec2 s1=v.xy/max(d,.1), s2=v2.xy/max(-v2.z,.1); vec2 dr=s2-s1; float len=length(dr)*max(d,.2)/.016*smoothstep(.08,.5,uStorm); vL=vec3(normalize(dr+1e-5),1.+min(len,9.));
 for(int i=0;i<${roofs.length};i++){vec4 r=uDry[i]; if(abs(p.x-r.x)<r.z&&abs(p.z-r.y)<r.w&&p.y<uEye.y+9.&&p.y<4.)k=0.;}
 vA=k*smoothstep(uNear,uNear+.8,d)*smoothstep(17.,8.,d)*(.35+.5*s); vA*=1.+.6*uStorm; gl_PointSize=max(1.,uSize*(.010+.012*s)/max(d,.2)*vL.z); }`,
      fragmentShader: `
varying float vA; varying vec3 vL; void main(){ vec2 c=gl_PointCoord-.5; c.y=-c.y; float al=dot(c,vL.xy), ac=dot(c,vec2(-vL.y,vL.x))*vL.z; float r=length(vec2(al,ac)); float a=smoothstep(.5,.12,r)*vA; if(a<.01)discard; gl_FragColor=vec4(.46,.55,.70,a); }`,
    });
    this.mesh = new THREE.Points(g, m);
    this.mesh.frustumCulled = false;
    this.mesh.renderOrder = 5;
  }
  update(
    dt: number,
    eye: THREE.Vector3,
    wind: THREE.Vector2,
    speed: number,
    storm: number,
    screenH: number,
    fov: number,
    inCar: boolean,
  ): void {
    this.t = (this.t + dt) % 4000;
    this.wind.addScaledVector(wind, speed * dt);
    this.u.uStorm.value = storm;
    this.u.uWind.value.copy(wind).multiplyScalar(speed);
    this.u.uT.value = this.t;
    this.u.uEye.value.copy(eye);
    this.u.uGust.value.copy(this.wind);
    this.u.uSize.value = (screenH / Math.tan((fov * Math.PI) / 360)) * 0.5 * 2;
    this.u.uNear.value = inCar ? 2.6 : 0.25;
  }
}
