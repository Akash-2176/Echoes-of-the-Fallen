import * as THREE from 'three';
import { TIER } from '../render/tier';
import { CAR, FIGURES, LAMPS, LAMP_RADIUS, PLACE, TRUE_FIGURE } from '../config';
import { rng, damp, smooth } from '../rng';
import { Drifts } from './drifts';
import { Effects } from './effects';
import { CANAL, FENCES, Land, PADS, YARD, canalMid, fbm, outside, roadHeading, roadX, wade } from './land';
import { dissolvable, LAYER, Models, Placed, reflecting, setLayer, type Cut } from './models';
import { Prints } from './prints';
import { Snow } from './snow';
import { Solids, type Solid } from './solids';
import type { Emitter, Haven, Stage, Surface } from './stage';
import { AIR, lib, ROOMS } from './surface';
import { Weather } from './weather';

const STORM = new THREE.Color(0.03, 0.041, 0.06),
  WARM = new THREE.Color(1, 0.56, 0.24),
  COLD = new THREE.Color(0.62, 0.8, 1);

export class Level implements Stage {
  readonly scene = new THREE.Scene();
  readonly land = new Land();
  readonly solids = new Solids();
  readonly prints = new Prints(this.land);
  readonly snow: Snow;
  readonly drifts = new Drifts();
  readonly weather = new Weather();
  readonly effects = new Effects();
  /** where trees and bushes stand inside the grounds */ readonly trees: [number, number][] = [];
  readonly bushes: [number, number][] = [];
  readonly emitters: Emitter[] = [];
  readonly havens: Haven[] = [];
  readonly moon = new THREE.DirectionalLight(0xa9c1e6, 1.02);
  hut!: Placed;
  wall!: Placed;
  wallCut!: Cut;
  gate!: Placed;
  shed!: Placed;
  generator!: Placed;
  fusebox!: Placed;
  bridge!: Placed;
  lift!: Placed;
  car!: Placed;
  brazier!: Placed;
  figures: Placed[] = [];
  figureCut!: Cut;
  man!: Placed;
  fuse!: Placed;
  fuseIn!: Placed;
  note!: Placed;
  cameraProp!: Placed;
  filmHut!: Placed;
  filmShed!: Placed;
  lampBulbs: { mat: THREE.MeshBasicMaterial; e: Emitter; h: Haven }[] = [];
  shedLamp!: Emitter;
  stove!: Emitter;
  readonly doorMid = new THREE.Vector3();
  hutDoor!: Solid;
  liftDoor!: Solid;
  private shedGlow!: THREE.MeshBasicMaterial;
  callLamp!: THREE.MeshBasicMaterial;
  runLamp!: THREE.MeshBasicMaterial;
  /** the two lamps of the lift: dark until there is power */ liftLamps: Emitter[] = [];
  private liftGlow!: THREE.MeshBasicMaterial;
  private pool: THREE.PointLight[] = [];
  private sky: THREE.Mesh;
  private ridge!: THREE.Object3D;
  private ridgeMat = new THREE.MeshBasicMaterial({ color: 0x080f1b, fog: false });
  private roots = new THREE.Group();
  private hemi = new THREE.HemisphereLight(0x5a759f, 0x222d42, 0.52);
  private skyU = { uMoon: { value: new THREE.Vector3() }, uCloud: { value: 0 } };
  /** The nearest lamp or fire throws real, moving shadows. */
  readonly key = new THREE.SpotLight(0xffffff, 0, 16, 1.18, 0.85, 1.7);
  private keyOf: Emitter | null = null;
  private lookT = 0;
  private keyK = 0;
  private carHeat = 0;
  private heatOf: { x: number; z: number; r: number; k: () => number }[] = [];
  constructor(readonly models: Models) {
    this.scene.fog = new THREE.FogExp2(0x0c1524, 0.0118);
    this.scene.background = null;
    this.scene.add(this.roots);
    this.scene.add(this.hemi);
    this.key.castShadow = this.key.visible = TIER.key > 0;
    this.key.shadow.mapSize.setScalar(TIER.key || 1);
    this.key.shadow.camera.near = 0.25;
    this.key.shadow.bias = -0.003;
    this.key.shadow.normalBias = 0.03;
    this.scene.add(this.key, this.key.target);
    const m = this.moon;
    m.castShadow = TIER.moon > 0;
    m.shadow.mapSize.setScalar(TIER.moon || 1);
    const c = m.shadow.camera;
    c.left = c.bottom = -34;
    c.right = c.top = 34;
    c.near = 10;
    c.far = 170;
    m.shadow.bias = -0.0006;
    m.shadow.normalBias = 0.05;
    this.scene.add(m, m.target);
    for (let i = 0; i < TIER.lamps; i++) {
      const l = new THREE.PointLight(0xffffff, 0, 14, 1.7);
      this.pool.push(l);
      this.scene.add(l);
    }
    this.sky = this.makeSky();
    this.scene.add(this.sky);
    this.snow = new Snow(
      PADS.map((p) => [p[0], p[1], p[2], p[3]] as const),
      TIER.flakes,
    );
    this.scene.add(this.snow.mesh, this.prints.mesh, this.effects.mesh);
    this.ground();
    this.station();
    this.forest();
    this.heats();
  }
  /** What shiny things reflect: night sky, moon, a dark line of trees, pale snow. Drawn once. */
  reflect(renderer: THREE.WebGLRenderer): void {
    const s = new THREE.Scene(),
      m = new THREE.ShaderMaterial({
        side: THREE.BackSide,
        vertexShader: 'varying vec3 d; void main(){d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
        fragmentShader: `
varying vec3 d; void main(){ vec3 n=normalize(d); float a=atan(n.x,n.z); float line=.13+.05*sin(a*7.)+.04*sin(a*17.+1.)+.03*sin(a*41.);
 vec3 c=mix(vec3(.05,.085,.16),vec3(.012,.02,.05),smoothstep(.1,.8,n.y)); c=mix(vec3(.004,.007,.012),c,smoothstep(line-.02,line+.02,n.y)); c=mix(vec3(.075,.10,.155),c,smoothstep(-.03,.0,n.y));
 float k=dot(n,normalize(vec3(-.52,.62,.42))); c+=vec3(.5,.62,.85)*pow(max(k,0.),40.)*.5+vec3(6.,7.,8.5)*smoothstep(.985,.995,k); gl_FragColor=vec4(c,1.);}`,
      });
    s.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m));
    const p = new THREE.PMREMGenerator(renderer);
    this.env = p.fromScene(s, 0.012, 0.1, 50).texture;
    p.dispose();
    this.groundMat.envMap = this.env;
    this.groundMat.envMapIntensity = 0.8;
    this.groundMat.needsUpdate = true;
    reflecting(this.scene, this.env);
  }
  private env: THREE.Texture | null = null;
  /** Called when this place comes on stage: what is shared by all places is set for this one. */
  enter(): void {
    if (this.env) reflecting(this.scene, this.env);
    ROOMS.on = false;
  }
  private makeSky(): THREE.Mesh {
    const mat = new THREE.ShaderMaterial({
      uniforms: this.skyU,
      side: THREE.BackSide,
      depthWrite: false,
      depthTest: false,
      vertexShader:
        'varying vec3 d; void main(){d=position; vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.); gl_Position=p.xyww;}',
      fragmentShader: `
varying vec3 d; uniform vec3 uMoon; uniform float uCloud; float h(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float hn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(vec3(i,1.)),h(vec3(i+vec2(1,0),1.)),f.x),mix(h(vec3(i+vec2(0,1),1.)),h(vec3(i+vec2(1,1),1.)),f.x),f.y);}
void main(){ vec3 n=normalize(d); float y=max(n.y,0.); vec3 c=mix(vec3(.0085,.0175,.042),vec3(.0016,.0035,.013),smoothstep(0.,.55,y)); c+=vec3(.012,.022,.04)*exp(-y*9.);
 vec3 m=normalize(uMoon); float a=dot(n,m); vec3 face=floor(n*70.);
 vec2 cp=n.xz/(y+.16)*1.3; float cl=hn(cp+uMoon.xz*6.)*.55+hn(cp*2.3+uMoon.xz*11.)*.3+hn(cp*5.1)*.15; float thick=smoothstep(.62-uCloud*.7,.9-uCloud*.55,cl)*smoothstep(-.02,.12,n.y);
 vec3 q=n*190.; vec3 i=floor(q); float s=h(i); float r=length(fract(q)-.5); c+=step(.9972,s)*smoothstep(.34,.0,r)*vec3(.5,.62,.8)*smoothstep(.12,.4,y)*(1.-smoothstep(.9,.97,a))*(1.-thick);
 c=mix(c,vec3(1.5,1.7,1.95)*(.86+.14*h(face)),smoothstep(.99945,.9996,a)*(1.-thick*.97));
 c+=(vec3(.05,.08,.13)*pow(max(a,0.),24.)+vec3(.16,.22,.32)*pow(max(a,0.),420.))*(1.-.55*uCloud); c=mix(c,vec3(.016,.024,.040)+vec3(.05,.066,.09)*pow(max(a,0.),7.)*(1.-.7*uCloud),thick*.85); gl_FragColor=vec4(c,1.);}`,
    });
    const s = new THREE.Mesh(new THREE.SphereGeometry(10, 32, 20), mat);
    s.frustumCulled = false;
    s.renderOrder = -10;
    return s;
  }
  private ground(): void {
    const { xs, zs, h } = this.land,
      w = xs.length,
      d = zs.length,
      pos = new Float32Array(w * d * 3),
      col = new Float32Array(w * d * 3),
      idx = new Uint32Array((w - 1) * (d - 1) * 6);
    /* red: how much of the ploughed road shows; green: the canal bed */
    for (let j = 0; j < d; j++)
      for (let i = 0; i < w; i++) {
        const k = j * w + i,
          x = xs[i]!,
          z = zs[j]!;
        pos.set([x, h[k]!, z], k * 3);
        col.set(
          [
            z > -1 ? smooth(3.7, 2.2, Math.abs(x - roadX(z))) * (0.55 + 0.45 * fbm(x * 1.7, z * 0.3)) : 0,
            smooth(2.5, 1.9, Math.abs(z - canalMid(x))) * (x < 0 ? smooth(60, 48, -x) : smooth(122, 100, x)),
            0,
          ],
          k * 3,
        );
      }
    let n = 0;
    for (let j = 0; j < d - 1; j++)
      for (let i = 0; i < w - 1; i++) {
        const a = j * w + i,
          b = a + 1,
          e = a + w,
          f = e + 1;
        idx.set([a, e, b, b, e, f], n);
        n += 6;
      }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('ground', new THREE.BufferAttribute(col, 3));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    g.computeVertexNormals();
    const mat = new THREE.MeshStandardMaterial({ roughness: 0.93 });
    mat.name = 'k_ground';
    this.groundMat = mat;
    mat.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, AIR, {
        uTrod: { value: this.drifts.tex },
        uArea: { value: this.drifts.area },
        uFresh: this.fresh,
      });
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec3 ground; varying vec3 vW,vGn,vG;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position; vGn=normal; vG=ground;');
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>
varying vec3 vW,vGn,vG; uniform sampler2D uTrod; uniform vec4 uArea; uniform float uFresh;${lib()}
float gn(vec2 p){return dn(vec3(p,3.));}
float trod(vec2 p){ vec2 u=(p-uArea.xy)/uArea.zw; return texture2D(uTrod,u).r; }`,
        )
        .replace(
          '#include <normal_fragment_maps>',
          `#include <normal_fragment_maps>
 { vec3 px=dFdx(-vViewPosition), py=dFdy(-vViewPosition), dx=dFdx(vW), dy=dFdy(vW), gnr=normalize(vGn), N=normal; vec4 c,b; vec3 rel; float eye=length(vViewPosition);
 float n1=dn(vW*.31), n2=dn(vW*1.9), n3=dn(vW*6.3);
 float rocky=smoothstep(.34,.47,1.-gnr.y+(n1-.5)*.24+(n2-.5)*.16+(n3-.5)*.08);
 float ice=vG.y*(1.-rocky)*smoothstep(.40,.56,n1*.6+n2*.4+.06-uFresh*.5); float ml=max(sMelt(vW),0.)*sRoof(vW)*(1.-rocky);
 /* snow */
 sTri(vW/1.7,gnr,dx/1.7,dy/1.7,1.,N,px,py,c,b,rel); vec3 col=vec3(.72,.80,.91)*mix(vec3(1.),c.rgb*2.5,.5)*(.95+.1*n1); vec3 off=rel*.7; float rough=.93;
 col=mix(col,vec3(.40,.47,.56)*(.8+.4*n3),vG.x*(1.-smoothstep(.12,.34,uFresh))*.8);
 float near=smoothstep(26.,3.,eye); if(${TIER.lean ? 'false' : 'near>0.'}){ vec2 e=vec2(.03,0.), q=vW.xz; float a=gn(q*3.1)*.09+gn(q*11.)*.028, bx=gn((q+e)*3.1)*.09+gn((q+e)*11.)*.028, bz=gn((q+e.yx)*3.1)*.09+gn((q+e.yx)*11.)*.028; off-=(viewMatrix*vec4(vec3(bx-a,0.,bz-a)/.03,0.)).xyz*near*.5*(1.-ml); }
 /* wind ripples across open snow */ { float r1=sin(vW.x*2.1+vW.z*.7+n1*5.)*.5+.5; col*=.97+.05*r1; }
 /* where people have walked: pressed down, with a soft edge */
 if(vW.x>uArea.x&&vW.z>uArea.y&&vW.x<uArea.x+uArea.z&&vW.z<uArea.y+uArea.w&&eye<45.){ float wob=(n3-.5)*.22; vec2 q=vW.xz+wob; float t=trod(q); if(t>.004){ float tx=trod(q+vec2(.22,0.))-trod(q-vec2(.22,0.)), tz=trod(q+vec2(0.,.22))-trod(q-vec2(0.,.22)); float dp=min(uFresh*2.6,.55); off+=(viewMatrix*vec4(tx,0.,tz,0.)).xyz*dp*2.2; col*=1.-t*dp*(.34+.3*n3); } }
 if(rocky>.004){ vec4 c2,b2; vec3 r2; sTri(vW/3.4,gnr,dx/3.4,dy/3.4,2.,N,px,py,c2,b2,r2); vec3 rk=vec3(.175,.200,.235)*c2.rgb*2.5*(.7+.6*n1); float ledge=smoothstep(.52,.70,gnr.y+(b2.b-.5)*.5+(n2-.5)*.35); rk=mix(rk,col,ledge*.85); col=mix(col,rk,rocky); off=mix(off,r2*1.2*(1.-ledge*.6),rocky); rough=mix(rough,.78,rocky); }
 if(ml>.004){ vec4 c2,b2; vec3 r2; sTri(vW/1.4,gnr,dx/1.4,dy/1.4,16.,N,px,py,c2,b2,r2); float m2=smoothstep(.28,.62,ml+(n2-.5)*.35+(n3-.5)*.2); float pud=smoothstep(.60,.72,n2*.6+n1*.4)*m2; col=mix(col*mix(1.,.72,smoothstep(.02,.3,ml)),vec3(.085,.070,.055)*c2.rgb*2.5,m2); off=mix(off,r2*(1.-pud),m2); rough=mix(mix(rough,.55,smoothstep(.02,.3,ml)),mix(.62,.06,pud),m2); }
 if(ice>.004){ vec4 c2,b2; vec3 r2; sTri(vW/2.6,gnr,dx/2.6,dy/2.6,17.,N,px,py,c2,b2,r2); col=mix(col,mix(vec3(.05,.085,.12),vec3(.30,.40,.50),c2.r*1.1),ice); off=mix(off,r2*.35,ice); rough=mix(rough,.10+.25*c2.g,ice); }
 col*=1.-.45*vG.y*(1.-ice)*smoothstep(-1.,-3.5,vW.y);
 diffuseColor.rgb=col; normal=normalize(N+off); roughnessFactor=rough; sSpark=(1.-rocky)*(1.-ml)*(1.-ice); }`,
        )
        .replace('uniform float roughness;', 'uniform float roughness; float sSpark=0.;')
        .replace(
          '#include <opaque_fragment>',
          `vec2 gp=floor(vW.xz*85.); float gl=step(.9975,dh(vec3(gp,1.)))*smoothstep(9.,1.,vViewPosition.z)*pow(max(0.,sin(dh(vec3(gp+7.,2.))*50.+dot(cameraPosition,vec3(3.,2.,3.)))),6.); outgoingLight+=outgoingLight*gl*5.*sSpark;
#include <opaque_fragment>`,
        );
    };
    const mesh = new THREE.Mesh(g, mat);
    mesh.receiveShadow = true;
    mesh.castShadow = true;
    this.scene.add(mesh);
  }
  private groundMat!: THREE.MeshStandardMaterial;
  private fresh = { value: 0.1 };
  private y(x: number, z: number): number {
    return this.land.height(x, z);
  }
  emit(pos: THREE.Vector3, o: { cold?: boolean; power: number; range: number; on?: boolean; flicker?: number }): Emitter {
    const e: Emitter = {
      pos,
      color: o.cold ? COLD : WARM,
      power: o.power,
      range: o.range,
      level: 0,
      target: o.on ? 1 : 0,
      flicker: o.flicker ?? 0,
    };
    this.emitters.push(e);
    return e;
  }
  private haven(name: string, x: number, z: number, r: number, on: boolean): Haven {
    const h = { name, x, z, r, on };
    this.havens.push(h);
    return h;
  }
  private ownGlow(root: THREE.Object3D): THREE.MeshBasicMaterial {
    let made: THREE.MeshBasicMaterial | null = null;
    root.traverse((o) => {
      if (o instanceof THREE.Mesh && o.material instanceof THREE.MeshBasicMaterial) {
        made ??= o.material.clone();
        o.material = made;
      }
    });
    if (!made) throw new Error(`${root.name}: nothing glows here`);
    return made;
  }
  private station(): void {
    const M = this.models,
      R = this.roots,
      S = this.solids,
      at = (x: number, z: number, up = 0): [number, number, number] => [x, this.y(x, z) + up, z];
    const [hx, hz] = PLACE.hut;
    this.hut = M.place('guard_hut', R, [hx, 0, hz], { solids: S, tag: 'hut' });
    const wp = this.hut.at('at_wall');
    this.wall = M.place('false_wall', R, [wp.x, wp.y, wp.z], { solids: S, tag: 'wall' });
    this.wallCut = dissolvable(this.wall.root);
    setLayer(this.wall.root, LAYER.eye);
    this.stove = this.emit(this.hut.at('at_stove').add(new THREE.Vector3(0, 0.5, 0)), {
      power: 5,
      range: 6,
      on: true,
      flicker: 0.25,
    });
    this.emit(this.hut.at('at_lamp').add(new THREE.Vector3(0, -0.2, 0)), { power: 5, range: 9, on: true, flicker: 0.03 });
    this.haven('hut', hx, hz, 2.9, true);
    const dm = new THREE.Box3().setFromObject(this.hut.node('door_front')).getCenter(this.doorMid);
    this.hutDoor = S.add(dm.x, dm.z, 0.55, 0.06, 0, 0, 2.2, 'door');
    this.cameraProp = M.place('camera35', R, this.hut.at('at_camera').toArray(), { rot: 0.5 });
    this.note = M.place('note', R, this.hut.at('at_note').toArray(), { rot: -0.2 });
    this.filmHut = M.place('film_box', R, this.hut.at('at_film').toArray(), { rot: 0.3 });
    /* Fence: along the front, and all around the grounds. */
    const panels: { x: number; y: number; z: number; rot: number; scale: number }[] = [],
      panel = (x: number, z: number, rot: number): void => {
        panels.push({ x, y: this.y(x, z) - 0.08, z, rot, scale: 1 });
      };
    const short = M.place('fence_panel', R, [4.25, this.y(4.25, 0) - 0.08, 0]);
    short.root.scale.x = 2.5 / 3;
    for (let x = 12; x < YARD.front; x += 3) panel(x, 0, 0);
    for (let x = -4.5; x > -YARD.front; x -= 3) panel(x, 0, 0);
    for (const x of [-YARD.x, YARD.x])
      for (let z = -1.5; z > YARD.north; z -= 3) {
        if (Math.abs(z - canalMid(x)) > CANAL.rim + 1.2) {
          panel(x, z, Math.PI / 2);
          continue;
        }
      }
    /* Where the canal runs under the fence, bars go down to its bed. */
    for (const x of [-YARD.x, YARD.x])
      for (const dz of [-4.4, -1.45, 1.45, 4.4])
        for (let up = 0; up < 3; up++) {
          const low = Math.abs(dz) < 2,
            y = low ? this.y(x, canalMid(x)) - 0.1 + up * 2.05 : this.y(x, canalMid(x) + dz * 1.05) - 0.12;
          if (!low && up) continue;
          panels.push({ x, y, z: canalMid(x) + dz, rot: Math.PI / 2, scale: 1 });
        }
    for (let x = -YARD.x + 1.5; x < YARD.x; x += 3) panel(x, YARD.north, 0);
    M.scatter('fence_panel', R, panels, { chunk: 24 });
    for (const f of FENCES) S.add(f[0], f[1], f[2], f[3], 0, f[4], f[5], 'thin');
    this.gate = M.place('gate', R, at(0, 0), { solids: S, tag: 'thin' });
    const pine = PLACE.pine;
    M.place('fallen_pine', R, at(pine[0], pine[1]), { solids: S });
    M.place('sign_ashmoor', R, at(roadX(PLACE.sign[1]) + 6, PLACE.sign[1]), { solids: S, rot: -0.25 });
    /* The gap: a bridge that only the finder sees. */
    const [bx, bz] = PLACE.bridge,
      by = Math.max(this.y(bx, bz + 3.4), this.y(bx, bz - 3.4)) + 0.04;
    this.bridge = M.place('bridge', R, [bx, by, bz], { solids: S, tag: 'bridge' });
    this.setBridge(false);
    const fire = PLACE.brazier;
    this.brazier = M.place('brazier', R, at(fire[0], fire[1]), { solids: S });
    this.emit(this.brazier.at('at_light').add(new THREE.Vector3(0, 0.35, 0)), { power: 15, range: 13, on: true, flicker: 0.35 });
    this.haven('fire', fire[0], fire[1], 4.6, true);
    const [sx, sz] = PLACE.shed;
    this.shed = M.place('shed', R, [sx, 0, sz], { solids: S });
    this.generator = M.place('generator', R, this.shed.at('at_generator').toArray(), {
      solids: S,
      rot: this.turn(this.shed, 'at_generator'),
    });
    this.fusebox = M.place('fusebox', R, this.shed.at('at_fusebox').toArray(), { rot: this.turn(this.shed, 'at_fusebox') });
    this.shedLamp = this.emit(this.shed.at('at_lamp').add(new THREE.Vector3(0, -0.2, 0)), { power: 5.5, range: 9 });
    this.haven('shed', sx, sz, 3.6, false);
    this.shedGlow = this.ownGlow(this.shed.root);
    this.callLamp = this.ownGlow(this.shed.node('call_lamp'));
    this.callLamp.color.setScalar(0.06);
    this.runLamp = this.ownGlow(this.generator.node('run_lamp'));
    this.runLamp.color.setScalar(0.06);
    const fb = this.fusebox.at('at_fuse');
    this.fuseIn = M.place('fuse', R, fb.toArray(), { rot: this.turn(this.shed, 'at_fusebox') });
    this.fuseIn.root.rotateZ(Math.PI / 2);
    this.fuseIn.root.visible = false;
    const ph = this.shed.at('at_phone');
    this.filmShed = M.place('film_box', R, [ph.x - 0.07, 1.47, sz - 0.41], { rot: 1.9 });
    /* Five shapes under the snow. One of them is not a post. */
    FIGURES.forEach(([x, z], i) => {
      const f = M.place('snow_figure', R, at(x, z, -0.05), { solids: S, rot: i * 1.9 });
      this.figures.push(f);
    });
    const tf = this.figures[TRUE_FIGURE]!;
    this.figureCut = dissolvable(tf.root);
    setLayer(tf.root, LAYER.eye);
    this.man = M.place('frozen_man', R, at(...FIGURES[TRUE_FIGURE]!), {
      rot: Math.atan2(17 - FIGURES[TRUE_FIGURE]![0], -46 - FIGURES[TRUE_FIGURE]![1]),
      layer: LAYER.finder,
    });
    this.fuse = M.place('fuse', R, this.man.at('at_fuse').toArray(), { rot: 0.6, layer: LAYER.finder });
    this.lift = M.place('lift_house', R, [PLACE.lift[0], 0, PLACE.lift[1]], { solids: S, tag: 'lift' });
    this.liftLamps = [
      this.emit(this.lift.at('at_lamp'), { cold: true, power: 9, range: 13, flicker: 0.12 }),
      this.emit(this.lift.at('at_inside').add(new THREE.Vector3(0, 2, 0)), { cold: true, power: 4, range: 5 }),
    ];
    this.liftGlow = this.ownGlow(this.lift.root);
    this.liftDoor = S.add(PLACE.lift[0], this.lift.at('door_l').z, 1.1, 0.08, 0, 0, 2.4, 'door');
    for (const [x, z] of LAMPS) {
      const p = M.place('lamp_post', R, at(x, z), { solids: S, rot: Math.atan2(-x, 0.001) });
      const l = p.at('at_light'),
        mat = this.ownGlow(p.root),
        e = this.emit(l, { power: 42, range: 15 });
      this.lampBulbs.push({ mat, e, h: this.haven('lamp', l.x, l.z, LAMP_RADIUS, false) });
    }
    this.car = M.place('car', R, [CAR.start[0], this.y(CAR.start[0], CAR.start[1]), CAR.start[1]], {});
    this.ownGlow(this.car.root).color.setScalar(0.85);
    this.ridge = M.place('ridge_far', R, [0, -14, 0], { shadow: false }).root;
    const far = this.ridgeMat;
    this.ridge.traverse((o) => {
      if (o instanceof THREE.Mesh) {
        o.material = far;
        o.frustumCulled = false;
      }
    });
  }
  private turn(p: Placed, n: string): number {
    return new THREE.Euler().setFromQuaternion(p.node(n).getWorldQuaternion(new THREE.Quaternion()), 'YXZ').y;
  }
  private forest(): void {
    const M = this.models,
      R = this.roots,
      r = rng(1987),
      kinds = {
        pine_a: [],
        pine_b: [],
        pine_c: [],
        pine_far: [],
        dead_tree: [],
        rock_a: [],
        rock_b: [],
        rock_c: [],
        stump: [],
        bush_snow: [],
      } as Record<
        'pine_a' | 'pine_b' | 'pine_c' | 'pine_far' | 'dead_tree' | 'rock_a' | 'rock_b' | 'rock_c' | 'stump' | 'bush_snow',
        { x: number; y: number; z: number; rot: number; scale: number }[]
      >;
    const put = (k: keyof typeof kinds, x: number, z: number, s: number, sink = 0.1): void => {
      kinds[k].push({ x, y: this.y(x, z) - sink * s, z, rot: r() * 6.283, scale: s });
    };
    const taken: [number, number, number][] = [];
    const free = (x: number, z: number, d: number): boolean =>
      taken.every(([a, b, e]) => (a - x) ** 2 + (b - z) ** 2 > Math.max(d, e) ** 2);
    /* Trees stand where trees can: thick on gentle ground, thin on steep ground, none on bare rock or in the canal. */
    const steep = (x: number, z: number): number => Math.hypot(...this.land.slope(x, z, 1.6)),
      canal = (x: number, z: number): boolean => Math.abs(z - canalMid(x)) < 4.4;
    const grow = (x: number, z: number, thick: number): void => {
      const g = steep(x, z),
        d = 2.6 + r() * 2.4 + g * 1.2;
      if (g > 1.15 || canal(x, z) || r() < g * 0.55 || fbm(x / 14 + 3, z / 14) < thick || !free(x, z, d)) return;
      taken.push([x, z, d]);
      const t = r();
      put(t < 0.32 ? 'pine_a' : t < 0.66 ? 'pine_b' : t < 0.95 ? 'pine_c' : 'dead_tree', x, z, 0.72 + r() * 0.5);
    };
    for (let i = 0; i < 4200; i++) {
      const z = 30 + r() * 288,
        side = r() < 0.5 ? -1 : 1,
        x = roadX(z) + side * (7.4 + r() ** 1.5 * 46);
      grow(x, z, 0.36);
    }
    for (let i = 0; i < 2600; i++) {
      const z = -120 + r() * 152,
        side = r() < 0.5 ? -1 : 1,
        x = side * (YARD.x + 3 + r() ** 1.4 * 40);
      if (Math.abs(z) < 2.4) continue;
      grow(x, z, side < 0 ? 0.36 : 0.42);
    }
    for (let i = 0; i < 520; i++) {
      const x = (r() - 0.5) * 72,
        z = YARD.north - 3 - r() * 38;
      grow(x, z, 0.4);
    }
    for (let i = 0; i < 70; i++) {
      const side = r() < 0.6 ? -1 : 1,
        x = side * (YARD.x + 4 + r() * 34),
        z = -84 + r() * 106;
      if (Math.abs(z) < 3 || canal(x, z) || !free(x, z, 2)) continue;
      const q = r();
      put(q < 0.4 ? 'rock_a' : q < 0.75 ? 'rock_b' : 'rock_c', x, z, 0.8 + r() * 1.3, 0.35);
    }
    /* Inside the fence: a few trees and stones that make the open snow easier to read. */
    const inside: readonly (readonly [keyof typeof kinds, number, number, number])[] = [
      ['pine_b', -26, -10, 1],
      ['pine_a', -20.5, -15, 0.9],
      ['pine_c', 27, -11, 0.95],
      ['pine_a', 22, -7, 0.85],
      ['dead_tree', 14.5, -15, 1],
      ['rock_b', -9, -12, 1],
      ['rock_a', -6.4, -10.8, 1.1],
      ['stump', 11, -9, 1],
      ['pine_c', -27, -46, 1],
      ['pine_b', -23, -55, 1],
      ['pine_a', -28, -33, 1],
      ['pine_b', 29, -38, 1],
      ['pine_c', 30.5, -52, 1],
      ['pine_a', 26, -58, 0.95],
      ['pine_b', 13, -61, 0.95],
      ['pine_a', 28, -30, 0.8],
      ['dead_tree', 10.5, -52, 0.95],
      ['pine_c', -15, -63, 1],
      ['pine_a', -17, -57, 0.8],
      ['rock_c', -20, -70, 1],
      ['rock_b', 14, -70, 1.1],
      ['rock_a', 11, -39, 1],
      ['stump', 25, -40, 1],
      ['stump', 15, -56, 0.9],
      ['rock_b', 22, -66, 0.9],
      ['bush_snow', -5, -34, 1],
      ['bush_snow', 2.5, -40, 1.1],
      ['bush_snow', -16, -48, 1],
      ['bush_snow', 9, -47, 0.9],
      ['bush_snow', 13, 8, 1],
      ['bush_snow', -11, 6, 1.2],
      ['rock_b', 14.5, 13, 1],
      ['pine_a', 17, 6, 1],
      ['pine_b', -14, 14, 1],
      ['pine_a', -19, 5, 1],
      ['pine_b', 24, 14, 1],
    ];
    for (const [k, x, z, s] of inside) {
      put(k, x, z, s, 0.06);
      if (k.startsWith('pine')) this.trees.push([x, z]);
      if (k === 'bush_snow') this.bushes.push([x, z]);
    }
    for (const k of ['pine_a', 'pine_b', 'pine_c'] as const)
      for (const t of kinds[k]) if (outside(t.x, t.z) > 0 && outside(t.x, t.z) < 9 && t.z < 30) this.trees.push([t.x, t.z]);
    /* The far slopes, up to the tree line. */
    for (let i = 0; i < 5200; i++) {
      const a = r() * 6.283,
        d = 70 + r() ** 0.7 * 290,
        x = Math.cos(a) * d,
        z = 40 + Math.sin(a) * d * 1.1;
      const rd = Math.abs(x - roadX(z));
      if ((z > 28 && z < 330 && rd < 55) || (z <= 30 && z > -124 && Math.abs(x) < 76)) continue;
      const g = steep(x, z),
        top = this.y(x, z);
      if (g > 1.05 || r() < g * 0.5 || top > 34 + 26 * fbm(x / 40, z / 40) || fbm(x / 21, z / 21 + 5) < 0.4) continue;
      put('pine_far', x, z, 0.8 + r() * 0.55, 0.3);
    }
    for (const [k, l] of Object.entries(kinds) as [keyof typeof kinds, typeof kinds.pine_a][])
      if (l.length)
        M.scatter(k, R, l, {
          chunk: k === 'pine_far' ? 170 : TIER.moon ? 34 : 50,
          always: k === 'pine_far',
          shadow: k !== 'pine_far',
          ...(k === 'pine_far' ? {} : { solids: this.solids }),
        });
    const bed: typeof kinds.pine_a = [],
      ice: typeof bed = [];
    for (let i = 0; i < 64; i++) {
      const x = -44 + r() * 88,
        z = canalMid(x) + (r() - 0.5) * 2.7;
      if (this.y(x, z) > -3.4) continue;
      (r() < 0.45 ? ice : bed).push({ x, y: this.y(x, z), z, rot: r() * 6.28, scale: 0.8 + r() * 0.5 });
    }
    M.scatter('reeds', R, bed);
    M.scatter('ice_slab', R, ice);
    M.place('log_pile', R, [-18.6, this.y(-18.6, -38), -38], { solids: this.solids, rot: Math.PI / 2 });
  }
  wade(x: number, z: number): number {
    return wade(x, z);
  }
  surface(x: number, y: number, z: number): Surface {
    return y < this.y(x, z) + 0.03 ? 'snow' : z < -60 || x < -8 ? 'concrete' : 'wood';
  }
  pit(x: number, y: number, z: number): boolean {
    return y < -2.4 && Math.abs(z - canalMid(x)) < 3.2;
  }
  roofed(x: number, z: number): boolean {
    return PADS.some((p) => Math.abs(x - p[0]) < p[2] && Math.abs(z - p[1]) < p[3]);
  }
  floor(x: number, z: number, from = 1): number {
    return Math.max(this.y(x, z), this.solids.floor(x, z, this.y(x, z) + from));
  }
  setWall(gone: boolean, now: boolean): void {
    this.wall.enable(!gone);
    if (now) this.wallCut.value = gone ? 1 : 0;
    this.wall.root.visible = !gone || !now;
  }
  setBridge(real: boolean): void {
    this.bridge.enable(real);
    setLayer(this.bridge.root, real ? LAYER.both : LAYER.finder);
  }
  setMan(real: boolean, now: boolean): void {
    const l = real ? LAYER.both : LAYER.finder;
    setLayer(this.man.root, l);
    setLayer(this.fuse.root, l);
    if (now) this.figureCut.value = real ? 1 : 0;
  }
  lampsTo(n: number): void {
    this.lampBulbs.forEach((l, i) => {
      const on = i < n;
      l.e.target = on ? 1 : 0;
      l.h.on = on;
    });
  }
  havenAt(x: number, z: number, margin = 0): Haven | null {
    for (const h of this.havens) if (h.on && (h.x - x) ** 2 + (h.z - z) ** 2 < (h.r + margin) ** 2) return h;
    return null;
  }
  /** Warm things that melt the snow around them. */
  private heats(): void {
    const lamp = (n: string): Haven => this.havens.find((h) => h.name === n)!;
    const H = this.heatOf;
    H.push(
      { x: PLACE.hut[0], z: PLACE.hut[1], r: 4.3, k: () => 0.75 },
      { x: this.brazier.root.position.x, z: this.brazier.root.position.z, r: 4.4, k: () => 1 },
      {
        x: PLACE.shed[0],
        z: PLACE.shed[1],
        r: 4.2,
        k: () => (this.shedHeat = damp(this.shedHeat, lamp('shed').on ? 0.85 : 0, 0.05, this.step)),
      },
      { x: PLACE.lift[0], z: PLACE.lift[1] + 1.5, r: 5, k: () => 0.3 },
    );
    for (const l of this.lampBulbs) {
      let k = 0;
      H.push({ x: l.h.x, z: l.h.z, r: 2, k: () => (k = damp(k, l.h.on ? 0.6 : 0, 0.05, this.step)) });
    }
  }
  /** Chimneys, the fire, and the generator's flue. */
  running = 0;
  soot = 0;
  private puff = 0;
  private smoke(dt: number, eye: THREE.Vector3, W: Weather, screenH: number, fov: number): void {
    this.effects.update(dt, W.dir.x * W.wind * 0.55, W.dir.y * W.wind * 0.55, screenH, fov, this.keyK);
    this.soot = Math.max(0, this.soot - dt / 5);
    if ((this.puff -= dt) > 0) return;
    this.puff = 0.11;
    const E = this.effects,
      near = (x: number, z: number, d: number): boolean => Math.hypot(x - eye.x, z - eye.z) < d;
    const [sx, sz] = PLACE.shed;
    if (this.running > 0.05 && near(sx, sz, 60)) {
      if (this.soot > 0.02) {
        for (let i = 0; i < 3; i++) E.add('soot', sx - 1.07, 3.5, sz - 1.04, 0, 1.6, 0, 0.3);
        if (Math.random() < this.soot * 0.8) E.add('soot', sx - 1.07, 1.62, sz - 1.04, 0.35, 0.05, 0.45, 0.35);
      } else if (Math.random() < 0.75) E.add('smoke', sx - 1.07, 3.5, sz - 1.04, 0, 1.1, 0, 0.12);
    }
    const f = this.brazier.root.position;
    if (near(f.x, f.z, 40)) {
      if (Math.random() < 0.4) E.add('smoke', f.x, f.y + 1.5, f.z, 0, 0.9, 0, 0.16);
      if (Math.random() < 0.22 + 0.4 * W.gust)
        E.add(
          'spark',
          f.x,
          f.y + 1.1,
          f.z,
          (Math.random() - 0.5) * 0.8,
          2.6 + Math.random() * 1.6,
          (Math.random() - 0.5) * 0.8,
          0.2,
        );
    }
    const h = this.stove.pos;
    if (near(h.x, h.z, 45) && Math.random() < 0.4) E.add('smoke', h.x, 3.75, h.z, 0, 0.8, 0, 0.1);
  }
  private shedHeat = 0;
  private step = 0; /** The bonnet is hot when she leaves the car, and cools. */
  parked(x: number, z: number): void {
    this.carHeat = 1;
    this.carAt.set(x, z);
  }
  private carAt = new THREE.Vector2();
  /** Sees through snowfall and fog: how far things can be made out now, 1 on a clear night. */
  get sight(): number {
    return 1 - 0.55 * smooth(0.15, 0.9, this.weather.storm);
  }
  update(dt: number, time: number, eye: THREE.Vector3, screenH: number, fov: number, inCar: boolean): void {
    const W = this.weather,
      st = W.storm;
    this.step = dt;
    W.update(dt);
    this.drifts.update(dt, W.fall);
    this.prints.fallen = this.drifts.fallen;
    this.fresh.value = this.drifts.depth;
    this.sky.position.copy(eye);
    this.ridge.position.set(eye.x * 0.9, -14 + eye.y * 0.8, eye.z * 0.9);
    this.skyU.uMoon.value.copy(W.moon);
    this.skyU.uCloud.value = st;
    const fog = this.scene.fog as THREE.FogExp2;
    fog.density = (0.0118 + 0.034 * smooth(0.05, 1, st)) * (1 + 0.12 * W.gust * st);
    fog.color.setRGB(0.0052, 0.0105, 0.0205).lerp(STORM, smooth(0, 0.8, st));
    this.ridgeMat.color.setHex(0x080f1b).lerp(fog.color, smooth(0.02, 0.4, st));
    this.ridge.visible = st < 0.42;
    this.hemi.intensity = 0.52 + 0.2 * st;
    this.moon.intensity = 1.02 * W.moonlight;
    /* The shadow map moves in whole texels, so shadow edges do not swim. */
    const t = 68 / 2048,
      sx = Math.round(eye.x / t) * t,
      sz = Math.round(eye.z / t) * t;
    this.moon.target.position.set(sx, eye.y - 1.6, sz);
    this.moon.position.set(sx, eye.y, sz).addScaledVector(W.moon, 82);
    this.moon.target.updateMatrixWorld();
    AIR.uSnow.value = W.cover;
    AIR.uBare.value = inCar ? 2.7 : 1.15;
    AIR.uGust.value.set(
      W.dir.x * (0.12 + W.gust * 0.5 + st * (0.9 + 0.7 * W.gust)),
      time,
      W.dir.y * (0.12 + W.gust * 0.5 + st * (0.9 + 0.7 * W.gust)),
    );
    this.carHeat = Math.max(0, this.carHeat - dt / 260);
    const hv = AIR.uHeat.value;
    this.heatOf.forEach((h, i) => hv[i]!.set(h.x, h.z, h.r, h.k() * (1 - 0.25 * st)));
    hv[11]!.set(this.carAt.x, this.carAt.y, 2.6, this.carHeat * 0.75);
    /* only the warm places near her, the nearest first in the list */
    let warm = 0;
    for (let i = 0; i < hv.length; i++) {
      const h = hv[i]!;
      if (h.w <= 0.004 || Math.hypot(h.x - eye.x, h.y - eye.z) > 90 + h.z) continue;
      if (i !== warm) hv[warm]!.copy(h);
      warm++;
    }
    AIR.uHeats.value = warm;
    this.snow.update(dt, eye, W.dir, W.wind, st, screenH, fov, inCar);
    if ((this.lookT -= dt) < 0) {
      this.lookT = 0.25;
      this.models.distance(eye);
    }
    const near: [number, Emitter][] = [];
    for (const e of this.emitters) {
      e.level = damp(e.level, e.target, e.target > e.level ? 7 : 9, dt);
      if (e.level > 0.004) near.push([e.pos.distanceTo(eye), e]);
    }
    near.sort((a, b) => a[0] - b[0]);
    /* The strongest light near her gets a shadow map; it takes over most of that lamp's light. */
    let best: Emitter | null = null,
      bs = 0.05;
    for (const [d, e] of near) {
      if (d > 15) break;
      const v = (e.power * e.level) / (3 + d * d);
      if (v > bs) {
        bs = v;
        best = e;
      }
    }
    const flick = (e: Emitter): number =>
      1 - e.flicker * (0.5 + 0.25 * Math.sin(time * 11.3 + e.pos.x) + 0.25 * Math.sin(time * 23.7 + e.pos.z * 3));
    if (best !== this.keyOf) {
      this.keyK = Math.max(0, this.keyK - dt * 5);
      if (this.keyK === 0) this.keyOf = best;
    } else this.keyK = Math.min(1, this.keyK + dt * 3);
    const ke = this.keyOf,
      K = this.key;
    if (ke) {
      K.position.copy(ke.pos);
      K.color.copy(ke.color);
      K.distance = ke.range * 1.15;
      K.intensity = ke.power * ke.level * flick(ke) * this.keyK * 1.15;
      if (ke.pos.y - this.y(ke.pos.x, ke.pos.z) > 1.7) K.target.position.set(ke.pos.x + 0.02, ke.pos.y - 3, ke.pos.z);
      else {
        K.target.position.set(eye.x, Math.min(eye.y - 1, ke.pos.y), eye.z);
      }
    } else {
      K.intensity = 0;
    }
    K.target.updateMatrixWorld();
    this.pool.forEach((l, i) => {
      const n = near[i];
      if (!n) {
        l.intensity = 0;
        return;
      }
      const e = n[1],
        cut = near[TIER.lamps] ? smooth(near[TIER.lamps][0], near[TIER.lamps][0] - 6, n[0]) : 1;
      const f = 1 - e.flicker * (0.5 + 0.25 * Math.sin(time * 11.3 + e.pos.x) + 0.25 * Math.sin(time * 23.7 + e.pos.z * 3));
      l.position.copy(e.pos);
      l.color.copy(e.color);
      l.distance = e.range;
      l.intensity = e.power * e.level * f * cut * (e === ke && TIER.key ? 1 - 0.78 * this.keyK : 1);
    });
    this.shedGlow.color.setScalar(0.08 + 3.4 * this.shedLamp.level);
    this.liftGlow.color.setScalar(0.05 + 2.9 * this.liftLamps[0]!.level);
    this.smoke(dt, eye, W, screenH, fov);
    const fl = this.brazier.node('flames'),
      q = 1 + 0.09 * Math.sin(time * 13.1) + 0.06 * Math.sin(time * 29.3);
    fl.scale.set(2 - q, q, 2 - q);
    fl.rotation.y = Math.sin(time * 1.7) * 0.25;
    for (const l of this.lampBulbs) l.mat.color.setScalar(0.08 + 2.3 * l.e.level);
  }
}
/** Where the car starts, facing up the road. */
export const carStartHeading = (): number => roadHeading(CAR.start[1]);
