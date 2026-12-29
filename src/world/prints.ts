import * as THREE from 'three';
import type { Land } from './land';
/** Marks pressed into the snow: boots, the Walker's long feet, tyres. The oldest make room for new ones. */
export class Prints {
  readonly mesh: THREE.InstancedMesh;
  private next = 0;
  private kind: THREE.InstancedBufferAttribute;
  private born: THREE.InstancedBufferAttribute;
  private age = { value: 0 };
  private m = new THREE.Matrix4();
  private q = new THREE.Quaternion();
  private n = new THREE.Vector3();
  private f = new THREE.Vector3();
  private r = new THREE.Vector3();
  constructor(
    private land: Land,
    private max = 900,
  ) {
    const g = new THREE.PlaneGeometry(1, 1);
    g.rotateX(-Math.PI / 2);
    this.kind = new THREE.InstancedBufferAttribute(new Float32Array(max), 1);
    g.setAttribute('kind', this.kind);
    this.born = new THREE.InstancedBufferAttribute(new Float32Array(max), 1);
    g.setAttribute('born', this.born);
    const mat = new THREE.MeshStandardMaterial({
      color: 0x5f7391,
      roughness: 1,
      transparent: true,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -4,
      polygonOffsetUnits: -4,
    });
    mat.onBeforeCompile = (s) => {
      s.uniforms['uFallen'] = this.age;
      s.vertexShader = s.vertexShader
        .replace(
          '#include <common>',
          '#include <common>\nattribute float kind,born; uniform float uFallen; varying float vK,vA; varying vec2 vP;',
        )
        .replace(
          '#include <begin_vertex>',
          '#include <begin_vertex>\nvK=kind; vP=uv-.5; vA=1.-smoothstep(.01,.085,uFallen-born);',
        );
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>
varying float vK,vA; varying vec2 vP;
float el(vec2 p,vec2 c,vec2 r){return length((p-c)/r)-1.;}`,
        )
        .replace(
          '#include <map_fragment>',
          `float d;
 if(vK<.5){ d=min(el(vP,vec2(0.,.13),vec2(.3,.3)),el(vP,vec2(0.,-.27),vec2(.23,.17))); }
 else if(vK<1.5){ d=min(el(vP,vec2(0.,-.18),vec2(.17,.28)),el(vP,vec2(0.,.1),vec2(.24,.16))); for(int i=0;i<4;i++){float a=(float(i)-1.5)*.13; d=min(d,el(vP,vec2(a,.3+.05*cos(a*9.)),vec2(.045,.17)));} }
 else { d=max(abs(vP.x)*2.2-1.,abs(vP.y)*2.-1.); d=max(d,-.15+.12*sin(vP.y*50.)); }
 float a=smoothstep(.12,-.25,d); if(a<.02)discard; diffuseColor.rgb*=mix(1.,.55,smoothstep(0.,-.8,d)); diffuseColor.a*=a*.86*vA;`,
        );
    };
    this.mesh = new THREE.InstancedMesh(g, mat, max);
    this.mesh.frustumCulled = false;
    this.mesh.receiveShadow = true;
    this.mesh.renderOrder = 1;
    this.clear();
  }
  clear(): void {
    this.m.makeScale(0, 0, 0);
    for (let i = 0; i < this.max; i++) this.mesh.setMatrixAt(i, this.m);
    this.mesh.instanceMatrix.needsUpdate = true;
  }
  /** Snow that has fallen so far, in metres: it fills the old marks. */
  set fallen(m: number) {
    this.age.value = m;
  }
  /** kind 0 boot, 1 Walker, 2 tyre. `yaw` is the direction of travel. */
  add(x: number, z: number, yaw: number, kind: 0 | 1 | 2, w: number, l: number): void {
    const [sx, sz] = this.land.slope(x, z, 0.3),
      y = this.land.height(x, z) + 0.012;
    this.n.set(-sx, 1, -sz).normalize();
    this.f.set(Math.sin(yaw), 0, Math.cos(yaw));
    this.f.addScaledVector(this.n, -this.f.dot(this.n)).normalize();
    this.r.crossVectors(this.f, this.n).normalize();
    /* The plane's -z edge is the top of the drawing, so it must point the way the foot goes. */
    this.m.makeBasis(this.r, this.n, this.f.clone().negate());
    this.q.setFromRotationMatrix(this.m);
    this.m.compose(new THREE.Vector3(x, y, z), this.q, new THREE.Vector3(w, 1, l));
    const i = this.next;
    this.next = (i + 1) % this.max;
    this.mesh.setMatrixAt(i, this.m);
    this.kind.setX(i, kind);
    this.born.setX(i, this.age.value);
    this.born.needsUpdate = true;
    this.mesh.instanceMatrix.needsUpdate = true;
    this.kind.needsUpdate = true;
  }
}
