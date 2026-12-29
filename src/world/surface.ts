import * as THREE from 'three';
import { TIER } from '../render/tier';
import { PADS } from './land';

/** Photo textures for everything. Models carry no texture picture of their own: each corner says which of the surfaces
 *  it is made of (uv.x, see SURF in art/common.py) and how open to the air it is (uv.y, 0 deep in a corner). The surface is
 *  then laid on from three sides, in the model's own space, so nothing is stretched and nothing slides. */
export const SURFACES = [
  'plain',
  'snow',
  'rock',
  'bark',
  'needle',
  'wood',
  'concrete',
  'clay',
  'paint',
  'rust',
  'steel',
  'fabric',
  'wool',
  'leather',
  'rubber',
  'paper',
  'earth',
  'ice',
  'skin',
  'grime',
  'tile',
  'terrazzo',
  'ceiling',
  'flesh',
] as const;
type Name = (typeof SURFACES)[number];
/** metres one tile covers, how strongly the photo colours, how deep its relief is, how much its own roughness counts */
const TILE: Record<Name, readonly [number, number, number, number]> = {
  plain: [1, 0, 0, 0],
  snow: [1.7, 0.5, 0.8, 0],
  rock: [1.9, 0.95, 1.1, 0.5],
  bark: [0.85, 1, 1.2, 0.4],
  needle: [0.45, 0.55, 0.6, 0],
  wood: [1.05, 0.95, 0.95, 0.5],
  concrete: [1.9, 0.95, 0.9, 0.5],
  clay: [0.7, 0.85, 0.9, 0.4],
  paint: [1.5, 1, 0.8, 0.7],
  rust: [0.9, 1, 1, 0.7],
  steel: [0.7, 0.8, 0.5, 0.7],
  fabric: [0.15, 0.7, 0.9, 0],
  wool: [0.24, 0.9, 1.1, 0],
  leather: [0.22, 0.8, 0.8, 0.5],
  rubber: [0.4, 0.6, 0.7, 0.4],
  paper: [0.35, 0.7, 0.5, 0],
  earth: [1.4, 1, 1.1, 0.5],
  ice: [1.8, 0.8, 0.5, 0],
  skin: [0.11, 0.55, 0.45, 0.2],
  grime: [1.6, 0.55, 0.12, 0],
  tile: [0.9, 0.95, 0.55, 0.85],
  terrazzo: [1.1, 0.8, 0.25, 0.5],
  ceiling: [3.6, 0.9, 0.9, 0.3],
  flesh: [0.26, 0.9, 1.2, 0.6],
};
const N = SURFACES.length,
  /** pixels of one tile in the files */ FILE = 512;
const blank = (): THREE.DataArrayTexture => {
  const t = new THREE.DataArrayTexture(new Uint8Array(4 * N).fill(128), 1, 1, N);
  t.needsUpdate = true;
  return t;
};
/** A cloud of random numbers, 32 on each side. The shaders read their noise from it: one look instead of eight long sums. */
const CLOUD = 32;
function cloud(): THREE.Data3DTexture {
  const d = new Uint8Array(CLOUD ** 3);
  for (let z = 0, i = 0; z < CLOUD; z++)
    for (let y = 0; y < CLOUD; y++)
      for (let x = 0; x < CLOUD; x++) {
        const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
        d[i++] = Math.round((s - Math.floor(s)) * 255);
      }
  const t = new THREE.Data3DTexture(d, CLOUD, CLOUD, CLOUD);
  t.format = THREE.RedFormat;
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}
const HEATS = 12;
/** Weather and textures, shared by every material of the game. */
export const AIR = {
  uSc: { value: blank() },
  uSn: { value: blank() },
  uCloud3: { value: cloud() },
  /** how many of the warm places count */ uHeats: { value: 0 },
  /** 0 bare, 1 everything that faces up is white */
  uSnow: { value: 0.4 },
  /** warm places: x, z, how far the melting reaches, strength */
  uHeat: { value: Array.from({ length: HEATS }, () => new THREE.Vector4(0, 0, 1, 0)) },
  /** roofs: no snow falls below them */
  uDry: { value: PADS.map((p) => new THREE.Vector4(p[0], p[1], p[2] - 0.1, p[3] - 0.1)) },
  /** nothing closer to the eye than this gets snow: hands, camera, the inside of the car */
  uBare: { value: 1.2 },
  /** 1 while the finder is open: the Walker then burns bright, which the negative turns into a black shape against pale mist */
  uBurn: { value: 0 },
  uGust: { value: new THREE.Vector3() },
};
export const BURN = AIR.uBurn;
const POINTS = 9;
/** Indoors a lamp must not shine through the walls: each point light only reaches its own room. x0, z0, x1, z1. */
export const ROOMS = {
  on: false,
  uRoom: { value: Array.from({ length: POINTS }, () => new THREE.Vector4(-1e4, -1e4, 1e4, 1e4)) },
};
const LIT = THREE.ShaderChunk.lights_fragment_begin.replace(
  'getPointLightInfo( pointLight, geometryPosition, directLight );',
  `getPointLightInfo( pointLight, geometryPosition, directLight );
 { vec4 rB=uRoom[UNROLLED_LOOP_INDEX]; vec2 rO=max(rB.xy-rW,rW-rB.zw); directLight.color*=1.-smoothstep(.02,.32,max(rO.x,rO.y)); }`,
);
if (!LIT.includes('uRoom')) throw new Error('three.js has changed how it adds up point lights');

const f3 = (v: number): string => v.toFixed(4);
export const NOISE = `
float dh(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float dn(vec3 p){vec3 i=floor(p),f=p-i;return texture(uCloud3,(i+f*f*(3.-2.*f)+.5)/${CLOUD}.).r;}`;
export const lib = (): string => `
precision highp sampler2DArray; precision highp sampler3D;
uniform sampler2DArray uSc,uSn; uniform sampler3D uCloud3; uniform int uHeats; uniform float uSnow,uBare,uBurn; uniform vec4 uHeat[${HEATS}]; uniform vec4 uDry[${PADS.length}];${NOISE}
/* One side of the three: colour, relief and roughness, added up by weight. */
void sSide(float w,vec2 uv,vec2 gx,vec2 gy,float l,vec3 N,vec3 px,vec3 py,inout vec4 c,inout vec4 m,inout vec3 rel){
 if(w<.012)return; vec4 a=textureGrad(uSc,vec3(uv,l),gx,gy), b=textureGrad(uSn,vec3(uv,l),gx,gy); c+=w*vec4(a.rgb*a.rgb,a.a); m+=w*b;
 vec3 q1=cross(py,N), q0=cross(N,px), T=q1*gx.x+q0*gy.x, B=q1*gx.y+q0*gy.y; float d=max(dot(T,T),dot(B,B)); vec2 t=b.xy*2.-1.; if(d>0.)rel+=w*(T*t.x+B*t.y)*inversesqrt(d); }
void sTri(vec3 p,vec3 n,vec3 dx,vec3 dy,float l,vec3 N,vec3 px,vec3 py,out vec4 c,out vec4 m,out vec3 rel){
${
  TIER.lean
    ? ` /* only the side it faces most, with a ragged border between two sides */
 vec3 w=abs(n)+(dn(p*23.)-.5)*vec3(.22,-.22,.11); c=vec4(0.); m=vec4(0.); rel=vec3(0.);
 if(w.x>w.y&&w.x>w.z)sSide(1.,p.zy,dx.zy,dy.zy,l,N,px,py,c,m,rel); else if(w.y>w.z)sSide(1.,p.xz,dx.xz,dy.xz,l,N,px,py,c,m,rel); else sSide(1.,p.xy,dx.xy,dy.xy,l,N,px,py,c,m,rel); }`
    : ` vec3 w=abs(n)+1e-4; w=pow(w,vec3(6.)); w/=w.x+w.y+w.z; w=max(w-.08,0.); w/=w.x+w.y+w.z; c=vec4(0.); m=vec4(0.); rel=vec3(0.);
 sSide(w.x,p.zy,dx.zy,dy.zy,l,N,px,py,c,m,rel); sSide(w.y,p.xz,dx.xz,dy.xz,l,N,px,py,c,m,rel); sSide(w.z,p.xy,dx.xy,dy.xy,l,N,px,py,c,m,rel); }`
}
float sMelt(vec3 w){ if(uHeats==0)return 0.; float m=0., g=(dn(w*2.3)-.5)*.3; for(int i=0;i<uHeats;i++){ vec4 h=uHeat[i]; m=max(m,h.w*(1.-smoothstep(h.z*.45,h.z,distance(w.xz,h.xy)+g*h.z))); } return m; }
float sRoof(vec3 w){ float k=1.; for(int i=0;i<${PADS.length};i++){ vec4 r=uDry[i]; if(abs(w.x-r.x)<r.z&&abs(w.z-r.y)<r.w&&w.y<2.5)k=0.; } return k; }
`;
/* Eyes and film both give way in strong light: whatever is lit by a lamp close by keeps its drawing instead of going white. */
THREE.ShaderChunk.lights_fragment_end += `
{ float mD=max(reflectedLight.directDiffuse.r,max(reflectedLight.directDiffuse.g,reflectedLight.directDiffuse.b)); if(mD>.42) reflectedLight.directDiffuse*=(.42+(mD-.42)/(1.+(mD-.42)*1.35))/mD;
  float mS=max(reflectedLight.directSpecular.r,max(reflectedLight.directSpecular.g,reflectedLight.directSpecular.b)); if(mS>.12) reflectedLight.directSpecular*=(.12+(mS-.12)/(1.+(mS-.12)*3.2))/mS; }`;
export interface SurfaceOpts {
  /** can snow lie on it */ snow?: boolean;
  /** extra shader lines at the end; may change diffuseColor, normal, roughnessFactor, totalEmissiveRadiance */ extra?: string;
}
export function surfaced(m: THREE.MeshStandardMaterial, key: string, o: SurfaceOpts = {}): THREE.MeshStandardMaterial {
  const row = (i: 0 | 1 | 2 | 3, g: (v: number) => number = (v) => v): string => SURFACES.map((s) => f3(g(TILE[s][i]))).join(',');
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, AIR);
    if (ROOMS.on) s.uniforms['uRoom'] = ROOMS.uRoom;
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vDp,vDn; varying vec2 vSu; uniform vec3 uGust;')
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>\nvDp=position; vDn=normal; vSu=uv;
#ifdef USE_INSTANCING
 { float sl=floor(uv.x+.02); if(sl==1.||sl==3.||sl==4.){ vec3 o=instanceMatrix[3].xyz; float a=min(position.y*.1,1.6); a*=a; vec3 q=vec3(uGust.x,0.,uGust.z)*mat3(instanceMatrix); float ph=o.x*.37+o.z*.23; transformed+=q*a*(.16+.11*sin(uGust.y*1.7+ph)+.05*sin(uGust.y*4.3+ph*2.)); float l=length(position.xz); transformed.y+=sin(uGust.y*3.1+ph+position.x*2.+position.y)*.022*l*length(uGust.xz); } }
#endif`,
      );
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>
varying vec3 vDp,vDn; varying vec2 vSu; float sCover=0.;${ROOMS.on ? `uniform vec4 uRoom[${POINTS}];` : ''}${lib()}
const float S_F[${N}]=float[${N}](${row(0, (v) => 1 / v)}); const float S_C[${N}]=float[${N}](${row(1)}); const float S_R[${N}]=float[${N}](${row(2)}); const float S_G[${N}]=float[${N}](${row(3)});`,
      )
      .replace(
        '#include <normal_fragment_maps>',
        `#include <normal_fragment_maps>
 { int sl=int(vSu.x+.02); float grain=fract(vSu.x+.02), ao=vSu.y; vec3 px=dFdx(-vViewPosition), py=dFdy(-vViewPosition), wp=cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz, dx=dFdx(vDp), dy=dFdy(vDp);
 if(sl>0){ float fq=S_F[sl]; vec3 p=vDp*fq, n0=vDn, ex=dx*fq, ey=dy*fq; vec4 c,b; vec3 rel;
  if(grain>.4){p=p.zyx;n0=n0.zyx;ex=ex.zyx;ey=ey.zyx;} else if(grain>.15){p=p.yxz;n0=n0.yxz;ex=ex.yxz;ey=ey.yxz;}
  sTri(p,n0,ex,ey,float(sl),normal,px,py,c,b,rel);
  float big=dn(vDp*1.7+3.), wear=smoothstep(.34,.72,big*.75+.35*${TIER.lean ? 'big' : 'dn(vDp*7.)'}); vec3 det=mix(vec3(1.),c.rgb*2.5,S_C[sl]);
  bool man=(sl>=5&&sl<=10)||(sl>=20&&sl<=22); float metal=b.a;
  if(sl==8){ /* paint: chips and scratches down to rusty metal, but in patches */ float k=c.a*(.25+.75*wear); vec3 own=c.rgb; det=mix(min(c.rgb*2.5,vec3(1.35)),vec3(1.),c.a); diffuseColor.rgb=mix(diffuseColor.rgb*det,own*(.35+.65*ao),k); metalnessFactor=mix(metalnessFactor,.35,k); }
  else if(sl==9||sl==10){ diffuseColor.rgb=mix(diffuseColor.rgb*mix(det,vec3(1.),c.a*.8),c.rgb*(.35+.65*ao),c.a*(.4+.6*wear)); metalnessFactor=mix(metalnessFactor,.1,c.a); }
  else diffuseColor.rgb*=det;
  if(man){ /* dirt gathers in corners and low down; rust and water run down */
   float dirt=smoothstep(.45,1.05,(1.-ao)*.85+dn(vDp*3.1+9.)*.55); float run=${TIER.lean ? '0.' : 'smoothstep(.62,.86,dn(vec3(vDp.x*9.,vDp.y*.9,vDp.z*9.)))*smoothstep(.35,.6,dn(vDp*1.3+20.))*(1.-smoothstep(.5,.9,abs(vDn.y)))'};
   diffuseColor.rgb*=mix(vec3(1.),vec3(.42,.36,.30),dirt*.75); diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*(sl==5||sl==6?vec3(.5,.48,.46):vec3(.62,.36,.22)),run*.7); roughnessFactor=mix(roughnessFactor,.92,max(dirt,run)*.7); }
  roughnessFactor=clamp(mix(roughnessFactor,b.b,S_G[sl]),.05,1.); normal=normalize(normal+rel*S_R[sl]);
 }
 ${
   o.snow === false
     ? ''
     : `if(sl==1){ float ml=sMelt(wp); if(ml>.02){ float m2=smoothstep(.25,.6,ml+(dn(wp*2.)-.5)*.3); diffuseColor.rgb=mix(diffuseColor.rgb*(1.-.3*ml),vec3(.07,.058,.047)*(.7+.6*dn(wp*9.)),m2); roughnessFactor=mix(roughnessFactor,.45,m2); } }
 float up=dot(normal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz); float eye=length(vViewPosition);
 if(uSnow>.01&&up>.1&&eye>uBare&&sl!=1&&sl!=17){ float ml=sMelt(wp), rf=sRoof(wp); float n=dn(wp*vec3(5.,5.,5.))*.6+dn(wp*19.)*.4;
  sCover=smoothstep(.0,.28,up*ao*1.25+(n-.5)*.55-1.02+uSnow*1.02)*rf*(1.-ml)*smoothstep(uBare,uBare+.5,eye);
  diffuseColor.rgb=mix(diffuseColor.rgb*mix(1.,.62,ml*rf*smoothstep(.1,.6,up)),vec3(.70,.78,.88)*(.86+.2*n),sCover); roughnessFactor=mix(mix(roughnessFactor,.28,ml*rf*smoothstep(.3,.8,up)*.7),.94,sCover); metalnessFactor*=1.-sCover;
  ${TIER.lean ? '' : 'if(eye<14.&&sCover>.01){ vec3 e=wp*9.; float a=dn(e); vec3 g=vec3(dn(e+vec3(.3,0,0))-a,0.,dn(e+vec3(0,0,.3))-a); normal=normalize(normal-(viewMatrix*vec4(g,0.)).xyz*sCover*1.1*smoothstep(14.,3.,eye)); }'} }`
 }
 ${o.extra ?? ''} }`,
      )
      .replace(
        '#include <lights_physical_fragment>',
        `#include <lights_physical_fragment>
#ifdef USE_CLEARCOAT
 material.clearcoat*=1.-sCover;
#endif`,
      );
    if (ROOMS.on)
      s.fragmentShader = s.fragmentShader.replace(
        '#include <lights_fragment_begin>',
        `vec2 rW=(cameraPosition+(vec4(-vViewPosition,0.)*viewMatrix).xyz).xz;\n${LIT}`,
      );
  };
  m.customProgramCacheKey = () => `surface:${key}${ROOMS.on ? ':rooms' : ''}`; // the level is the same for the whole visit
  return m;
}

async function strip(name: string): Promise<Uint8ClampedArray> {
  const r = await fetch(`textures/${name}.webp`);
  if (!r.ok) throw new Error(`textures/${name}.webp: ${r.status}`);
  const T = TIER.texel,
    blob = await r.blob(),
    /* not every browser knows these wishes; without them the picture is nearly the same */
    b = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }).catch(() =>
      createImageBitmap(blob),
    ),
    c = document.createElement('canvas');
  c.width = T;
  c.height = T * N;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.imageSmoothingQuality = 'high';
  /* tile by tile, so that a smaller one takes nothing from its neighbours */
  if (T === FILE) g.drawImage(b, 0, 0);
  else for (let i = 0; i < N; i++) g.drawImage(b, 0, i * FILE, FILE, FILE, 0, i * T, T, T);
  b.close();
  const d = g.getImageData(0, 0, T, T * N).data;
  c.width = c.height = 0;
  return d;
}
/** Two stacks of twenty pictures: colour + chipped places, and relief + roughness + metal. */
export async function loadSurfaces(progress: () => void): Promise<void> {
  const [c, n, m] = (await Promise.all(['surf_c', 'surf_n', 'surf_m'].map((k) => strip(k)))) as [
    Uint8ClampedArray,
    Uint8ClampedArray,
    Uint8ClampedArray,
  ];
  const a = new Uint8Array(c.length),
    b = new Uint8Array(c.length);
  for (let i = 0; i < a.length; i += 4) {
    a[i] = c[i]!;
    a[i + 1] = c[i + 1]!;
    a[i + 2] = c[i + 2]!;
    a[i + 3] = m[i]!;
    b[i] = n[i]!;
    b[i + 1] = n[i + 1]!;
    b[i + 2] = n[i + 2]!;
    b[i + 3] = m[i + 1]!;
  }
  for (const [u, d] of [
    [AIR.uSc, a],
    [AIR.uSn, b],
  ] as const) {
    const t = new THREE.DataArrayTexture(d, TIER.texel, TIER.texel, N);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.minFilter = THREE.LinearMipmapLinearFilter;
    t.magFilter = THREE.LinearFilter;
    t.generateMipmaps = true;
    t.anisotropy = TIER.lean ? 1 : 4;
    t.needsUpdate = true;
    /* the graphics card has it now, the copy in memory can go */
    t.onUpdate = () => {
      t.image = { ...t.image, data: null as unknown as Uint8Array<ArrayBuffer> };
      t.onUpdate = null;
    };
    u.value.dispose();
    u.value = t;
  }
  progress();
}
