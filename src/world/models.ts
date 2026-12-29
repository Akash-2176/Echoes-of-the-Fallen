import * as THREE from 'three';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { clone as cloneSkinned } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { TIER } from '../render/tier';
import type { Solid, Solids } from './solids';
import { get } from '../get';
import { loadSurfaces, surfaced } from './surface';
import { weld } from './weld';
export { BURN } from './surface';

export const MODELS = [
  'guard_hut',
  'false_wall',
  'fence_panel',
  'gate',
  'lamp_post',
  'shed',
  'generator',
  'fusebox',
  'bridge',
  'lift_house',
  'brazier',
  'sign_ashmoor',
  'car',
  'pine_a',
  'pine_b',
  'pine_c',
  'pine_far',
  'dead_tree',
  'fallen_pine',
  'rock_a',
  'rock_b',
  'rock_c',
  'stump',
  'log_pile',
  'bush_snow',
  'snow_figure',
  'ridge_far',
  'reeds',
  'ice_slab',
  'walker',
  'tess',
  'frozen_man',
  'hands',
  'camera35',
  'fuse',
  'film_box',
  'note',
  'flashlight',
] as const;
/** Only for Area 2: loaded while the lift goes down. */
export const LABS = [
  'labs_shell',
  'lab_bench',
  'glassware',
  'microscope',
  'centrifuge',
  'terminal',
  'tape_recorder',
  'desk_steel',
  'chair_lab',
  'stool_lab',
  'gas_bottle',
  'trolley',
  'cabinet_file',
  'breaker_panel',
  'hospital_bed',
  'eeg',
  'fume_hood',
  'shelf_unit',
  'bookcase',
  'cell',
  'sealed_door',
  'lab_door',
  'lab_lift_doors',
  'tube_lamp',
  'red_lamp',
  'lantern',
  'desk_lamp',
  'logbook',
  'key_board',
  'key_vorne',
  'wall_map',
  'wall_phone',
  'mold',
  'echo',
  'calendar_wall',
  'papers_a',
  'papers_b',
  'papers_c',
  'papers_floor',
  'notice_board',
  'clipboard_chart',
  'poster_eeg',
  'poster_safety',
  'drawing_a',
  'drawing_b',
  'drawing_c',
  'sign_containment',
  'sign_exit',
  'door_plates',
  'clock_wall',
  'reagent_shelf',
  'sink_unit',
  'slide_box',
  'telephone_desk',
  'radio_small',
  'wheelchair',
  'iv_stand',
  'crate_stack',
  'filing_boxes',
  'coat_stand',
  'waste_bin',
  'cable_mess',
  'ashtray',
  'mug',
  'broken_glass',
  'vent_grille',
  'ceiling_panel_fallen',
] as const;
/** Things the lower areas have in common with the Labs. */
const DEEP = [
  'lab_lift_doors',
  'lantern',
  'desk_lamp',
  'tube_lamp',
  'red_lamp',
  'desk_steel',
  'chair_lab',
  'cabinet_file',
  'shelf_unit',
  'bookcase',
  'filing_boxes',
  'papers_a',
  'papers_b',
  'papers_c',
  'papers_floor',
  'waste_bin',
  'mug',
  'ashtray',
  'clock_wall',
  'vent_grille',
  'tape_recorder',
  'coat_stand',
  'telephone_desk',
  'crate_stack',
  'broken_glass',
  'cable_mess',
] as const;
/** Only for Area 3. */
export const WARDS = [
  ...DEEP,
  'wards_shell',
  'wheelchair',
  'iv_stand',
  'trolley',
  'calendar_wall',
  'notice_board',
  'clipboard_chart',
  'poster_safety',
  'sign_exit',
  'sink_unit',
  'gas_bottle',
  'ceiling_panel_fallen',
  'wall_phone',
  'radio_small',
  'drawing_a',
  'drawing_b',
  'drawing_c',
  'reagent_shelf',
  'ward_door',
  'cell_door',
  'code_door',
  'ward_wall_false',
  'ward_counter',
  'ward_bed',
  'ward_bed_shape',
  'bed_child',
  'doll',
  'ward_screen',
  'cell_keys',
  'cell_key',
  'patient_file',
  'nurse_book',
  'ward_board',
  'ward_plates',
  'candle',
  'candle_stand',
  'pew',
  'altar',
  'table_two',
  'chair_wood',
  'bathtub_ward',
  'ect_unit',
  'couch_treat',
  'tv_stand',
  'armchair_ward',
  'table_games',
  'gurney',
  'drip_pump',
  'radiator_old',
  'linen_cart',
  'medicine_cabinet',
  'slippers',
  'walking_frame',
  'pill_cups',
  'books_pile',
  'picture_frame_wall',
  'wraith',
  'thomas',
  'carl',
  'helen',
] as const;
/** Only for Area 4. */
export const CORE = [
  ...DEEP,
  'core_shell',
  'lab_door',
  'gas_bottle',
  'sign_exit',
  'sign_containment',
  'poster_safety',
  'core_heart',
  'core_bridge',
  'valve_station',
  'cabin_desk',
  'conduit_chair',
  'main_switch',
  'pump_big',
  'transformer',
  'tank_tall',
  'cable_drum',
  'tool_cart',
  'locker_row',
  'mould_rack',
  'core_growth_a',
  'core_growth_b',
  'ward_wall_false',
  'valve_chart',
  'vorne_diary',
  'helmet_hook',
  'still_a',
  'still_b',
  'still_c',
  'carl',
] as const;
/** Only for Area 5. */
export const ECHO = [
  ...DEEP,
  'echo_shell',
  'lab_door',
  'trolley',
  'calendar_wall',
  'notice_board',
  'stool_lab',
  'drawing_a',
  'drawing_b',
  'drawing_c',
  'cell',
  'echo',
  'hospital_bed',
  'ward_bed',
  'gurney',
  'pew',
  'chair_wood',
  'table_two',
  'conduit_chair',
  'home_table',
  'home_dresser',
  'home_stove',
  'home_window',
  'photo_family',
  'clock_tall',
  'archive_desk',
  'cabinet_tower',
  'door_alone',
  'matches',
  'candle',
  'wheelchair',
  'still_a',
  'wraith',
  'archivist',
  'thomas',
  'carl',
  'vorne',
  'helen',
  'wall_phone',
  'sign_exit',
  'doll',
] as const;
export type ModelName =
  (typeof MODELS)[number] | (typeof LABS)[number] | (typeof WARDS)[number] | (typeof CORE)[number] | (typeof ECHO)[number];
/** Drawing layers: what everyone sees, what only the eye sees (lies), what only the finder sees (hidden things). */
export const LAYER = { both: 0, eye: 1, finder: 2 } as const;

const std = (p: THREE.MeshPhysicalMaterialParameters): THREE.MeshStandardMaterial =>
  new THREE.MeshStandardMaterial({ vertexColors: true, ...p });
/** One material per kind of surface; the colour and the soft shading are baked into the corners, the texture comes from surface.ts. */
export const MATERIAL: Record<string, THREE.Material> = {
  k_matte: surfaced(std({ roughness: 0.9 }), 'std'),
  k_gloss: surfaced(std({ roughness: 0.34 }), 'std'),
  k_metal: surfaced(std({ roughness: 0.46, metalness: 0.45 }), 'std'),
  k_paint: surfaced(
    new THREE.MeshPhysicalMaterial({
      vertexColors: true,
      roughness: 0.42,
      metalness: 0.25,
      clearcoat: 1,
      clearcoatRoughness: 0.12,
      envMapIntensity: 1.5,
    }),
    'paint',
  ),
  k_mirror: std({ roughness: 0.04, metalness: 1, envMapIntensity: 1.8 }),
  k_chrome: std({ roughness: 0.16, metalness: 0.95, envMapIntensity: 1.6 }),
  k_leather: surfaced(std({ roughness: 0.55 }), 'soft', { snow: false }),
  k_cloth: surfaced(std({ roughness: 0.95 }), 'soft', { snow: false }),
  k_knit: surfaced(std({ roughness: 1 }), 'soft', { snow: false }),
  k_skin: surfaced(std({ roughness: 0.62 }), 'soft', { snow: false }),
  k_wetskin: surfaced(std({ roughness: 0.56, envMapIntensity: 0.8 }), 'wetskin', {
    snow: false,
    extra: `diffuseColor.rgb*=mix(.26,.6,smoothstep(.12,.4,diffuseColor.r)); float rim=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.5); totalEmissiveRadiance+=vec3(.05,.08,.14)*rim*vSu.y*vSu.y+uBurn*vec3(1.1)*(.55+.9*rim); roughnessFactor=mix(roughnessFactor,.75,dn(vDp*22.));`,
  }),
  k_moldskin: surfaced(std({ roughness: 0.4, envMapIntensity: 0.9 }), 'moldskin', {
    snow: false,
    extra: `float rim=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.2); diffuseColor.rgb*=.82+.3*dn(vDp*31.); roughnessFactor=mix(roughnessFactor,.22,smoothstep(.45,.75,dn(vDp*14.))); totalEmissiveRadiance+=vec3(.10,.018,.012)*rim*diffuseColor.r+uBurn*vec3(.95)*(.42+.9*rim);`,
  }),
  k_glow: new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(3, 3, 3) }),
  k_glass: new THREE.MeshStandardMaterial({
    color: 0x8fb0c4,
    roughness: 0.08,
    transparent: true,
    opacity: 0.13,
    depthWrite: false,
  }),
};
for (const [k, m] of Object.entries(MATERIAL)) m.name = k;
/** How far a thing has dissolved, 0 to 1, shared by all its parts. */
export interface Cut {
  value: number;
  root: THREE.Object3D;
}
export function dissolvable(root: THREE.Object3D): Cut {
  const cut: Cut = { value: 0, root },
    made = new Map<THREE.Material, THREE.Material>();
  root.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    const src = o.material as THREE.Material;
    let m = made.get(src);
    if (!m) {
      m = src.clone();
      const fine = src.onBeforeCompile;
      m.onBeforeCompile = (s, r) => {
        fine.call(src, s, r);
        s.uniforms['uCut'] = cut;
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vCutP;')
          .replace('#include <begin_vertex>', '#include <begin_vertex>\nvCutP=position;');
        s.fragmentShader = s.fragmentShader
          .replace(
            '#include <common>',
            `#include <common>
varying vec3 vCutP; uniform float uCut;
float ch(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float cn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(ch(i),ch(i+vec3(1,0,0)),f.x),mix(ch(i+vec3(0,1,0)),ch(i+vec3(1,1,0)),f.x),f.y),mix(mix(ch(i+vec3(0,0,1)),ch(i+vec3(1,0,1)),f.x),mix(ch(i+vec3(0,1,1)),ch(i+vec3(1,1,1)),f.x),f.y),f.z);}`,
          )
          .replace(
            '#include <opaque_fragment>',
            `float cE=0.; if(uCut>0.){float n=cn(vCutP*5.)*.7+cn(vCutP*17.)*.3; float d=n-uCut*1.12+.06; if(d<0.)discard; cE=smoothstep(.09,0.,d);}
#include <opaque_fragment>
gl_FragColor.rgb+=cE*vec3(.75,1.05,1.5)*2.4;`,
          );
      };
      m.customProgramCacheKey = () => `cut:${src.customProgramCacheKey()}`;
      made.set(src, m);
    }
    o.material = m;
  });
  return cut;
}
/** Gives every shiny surface the surroundings of the place she is in. */
export function reflecting(scene: THREE.Scene, t: THREE.Texture): void {
  for (const k of ['k_paint', 'k_mirror', 'k_chrome', 'k_metal', 'k_gloss', 'k_glass', 'k_wetskin', 'k_leather', 'k_moldskin']) {
    const x = MATERIAL[k] as THREE.MeshStandardMaterial;
    if (!x.envMap) x.needsUpdate = true;
    x.envMap = t;
  }
  scene.traverse((o) => {
    if (!(o instanceof THREE.Mesh) || !(o.material instanceof THREE.MeshStandardMaterial)) return;
    const m = o.material,
      name = m.name;
    if (name.startsWith('k_') && m !== MATERIAL[name] && (MATERIAL[name] as THREE.MeshStandardMaterial | undefined)?.envMap) {
      if (!m.envMap) m.needsUpdate = true;
      m.envMap = t;
    }
  });
}
export function setLayer(root: THREE.Object3D, layer: number): void {
  root.traverse((o) => o.layers.set(layer));
}

const V = new THREE.Vector3(),
  Q = new THREE.Quaternion(),
  S = new THREE.Vector3(),
  E = new THREE.Euler();
const PLAIN = THREE.Object3D.prototype.updateMatrixWorld;
/** Things that are hidden with their room, or drawn as part of a bundle, need no new position for every picture. Who asks for one place gets it all the same. */
export function lazy(o: THREE.Object3D): void {
  o.updateMatrixWorld = function (force?: boolean): void {
    if (this.visible) PLAIN.call(this, force);
  };
}
export class Placed {
  readonly nodes = new Map<string, THREE.Object3D>();
  readonly solids: Solid[] = [];
  constructor(
    readonly root: THREE.Object3D,
    readonly clips: readonly THREE.AnimationClip[],
  ) {
    root.traverse((o) => {
      if (o.name && !this.nodes.has(o.name)) this.nodes.set(o.name, o);
    });
  }
  node(n: string): THREE.Object3D {
    const o = this.nodes.get(n);
    if (!o) throw new Error(`${this.root.name}: the model has no part called ${n}`);
    return o;
  }
  has(n: string): boolean {
    return this.nodes.has(n);
  }
  at(n: string): THREE.Vector3 {
    return this.node(n).getWorldPosition(new THREE.Vector3());
  }
  enable(on: boolean): void {
    for (const s of this.solids) s.on = on;
  }
}
/** people and monsters of Areas 3 to 5 */
const WELD = new Set<string>(['still_a', 'still_b', 'still_c', 'wraith', 'carl', 'thomas', 'vorne', 'helen', 'archivist']);
export interface PlaceOpts {
  rot?: number;
  layer?: number;
  solids?: Solids;
  tag?: string;
  scale?: number;
  shadow?: boolean;
}
/** What stands in the woods a hundred times: from far away its light copy is drawn. */
const FOREST = ['pine_a', 'pine_b', 'pine_c', 'dead_tree', 'fence_panel', 'rock_a', 'rock_b', 'rock_c'] as const;
interface Grove {
  mesh: THREE.InstancedMesh;
  near: THREE.BufferGeometry;
  far: THREE.BufferGeometry | null;
}
const open = async (l: GLTFLoader, url: string): Promise<GLTF> =>
  l.parseAsync(await get(url), THREE.LoaderUtils.extractUrlBase(url));
const where = (n: string, lite = TIER.lite && !(TIER.near && (FOREST as readonly string[]).includes(n))): string =>
  `${lite ? 'lite' : 'models'}/${n}.glb`;
/** Gives a loaded model the game's own surfaces. */
function dress(g: GLTF): void {
  g.scene.traverse((o) => {
    if (!(o instanceof THREE.Mesh)) return;
    const n = (o.material as THREE.Material).name.replace(/[._]\d+$/, '');
    const m = MATERIAL[n];
    if (m) o.material = m;
    else if (!o.name.startsWith('col_')) throw new Error(`unknown surface ${n}`);
  });
}
export class Models {
  private gltf = new Map<ModelName, GLTF>();
  /** the light copies of the forest, when the rest is drawn in full */ private light = new Map<string, THREE.BufferGeometry[]>();
  private groves: Grove[] = [];
  has(n: string): boolean {
    return this.gltf.has(n as ModelName);
  }
  async load(progress: (f: number) => void): Promise<void> {
    await Promise.all([loadSurfaces(() => undefined), this.fetch(MODELS, progress), TIER.near ? this.thin() : undefined]);
  }
  private async thin(): Promise<void> {
    const loader = new GLTFLoader();
    await Promise.all(
      FOREST.map(async (n) => {
        const l: THREE.BufferGeometry[] = [];
        (await open(loader, where(n, true))).scene.traverse((o) => {
          if (o instanceof THREE.Mesh && !o.name.startsWith('col_')) l.push(o.geometry as THREE.BufferGeometry);
        });
        this.light.set(n, l);
      }),
    );
  }
  /** Far groups of trees take their light copies, and those lost in the mist are left out. */
  distance(eye: THREE.Vector3): void {
    for (const { mesh, near, far } of this.groves) {
      const s = mesh.boundingSphere!,
        d = s.center.distanceTo(eye) - s.radius,
        g = far && d > TIER.near ? far : near;
      mesh.visible = d < TIER.far;
      if (mesh.geometry !== g) mesh.geometry = g;
    }
  }
  /** The models of a later area. */
  async more(names: readonly ModelName[], progress: (f: number) => void = () => undefined): Promise<void> {
    await this.fetch(
      names.filter((n) => !this.gltf.has(n)),
      progress,
    );
  }
  /** Brings files into the browser's own store, one after the other, without unpacking them: no stutter now, no wait later. */
  async ahead(names: readonly ModelName[]): Promise<void> {
    for (const n of names) if (!this.gltf.has(n)) await get(where(n), { priority: 'low' } as RequestInit).catch(() => undefined);
  }
  private async fetch(names: readonly ModelName[], progress: (f: number) => void): Promise<void> {
    const loader = new GLTFLoader();
    let done = 0;
    await Promise.all(
      names.map(async (n) => {
        const g = await open(loader, where(n));
        dress(g);
        if (WELD.has(n)) weld(g.scene, g.animations);
        /* only now: a model that is here is ready, even when another one fails and the area is tried again later */
        this.gltf.set(n, g);
        progress(++done / names.length);
      }),
    );
  }
  /** Puts one copy into the scene and turns its col_ boxes into solids. */
  place(name: ModelName, parent: THREE.Object3D, pos: readonly [number, number, number], o: PlaceOpts = {}): Placed {
    const g = this.gltf.get(name)!,
      root = cloneSkinned(g.scene);
    root.name = name;
    root.position.set(...pos);
    root.rotation.y = o.rot ?? 0;
    root.scale.setScalar(o.scale ?? 1);
    parent.add(root);
    root.updateWorldMatrix(true, true);
    const p = new Placed(root, g.animations),
      cols: THREE.Object3D[] = [];
    root.traverse((c) => {
      if (c.name.startsWith('col_')) cols.push(c);
      else if (c instanceof THREE.Mesh) {
        c.castShadow = c.receiveShadow =
          (o.shadow ?? true) && c.material !== MATERIAL['k_glass'] && c.material !== MATERIAL['k_glow'];
        if (c instanceof THREE.SkinnedMesh) {
          /* A person moves inside a ball twice the size of the resting shape; without that ball three.js would measure every point again and again. */
          const b = c.geometry as THREE.BufferGeometry;
          if (!b.boundingSphere) b.computeBoundingSphere();
          c.boundingSphere = b.boundingSphere!.clone();
          c.boundingSphere.radius *= 2.2;
          c.frustumCulled = name !== 'hands';
        }
      }
    });
    for (const c of cols) {
      if (o.solids && c instanceof THREE.Mesh) {
        const geo = c.geometry as THREE.BufferGeometry;
        geo.computeBoundingBox();
        const b = geo.boundingBox!;
        c.matrixWorld.decompose(V, Q, S);
        const size = b.getSize(new THREE.Vector3()).multiply(S).multiplyScalar(0.5),
          mid = b.getCenter(new THREE.Vector3()).applyMatrix4(c.matrixWorld);
        p.solids.push(
          o.solids.add(
            mid.x,
            mid.z,
            size.x,
            size.z,
            E.setFromQuaternion(Q, 'YXZ').y,
            mid.y - size.y,
            mid.y + size.y,
            o.tag ?? name,
          ),
        );
      }
      c.visible = false;
    }
    if (o.layer) setLayer(root, o.layer);
    return p;
  }
  /** Many copies in few draw calls, grouped by neighbourhood so that what is out of view is not drawn. */
  scatter(
    name: ModelName,
    parent: THREE.Object3D,
    spots: readonly { x: number; y: number; z: number; rot: number; scale: number }[],
    o: { chunk?: number; shadow?: boolean; solids?: Solids; always?: boolean } = {},
  ): void {
    const g = this.gltf.get(name)!,
      chunk = o.chunk ?? 40,
      groups = new Map<string, THREE.Matrix4[]>(),
      M = new THREE.Matrix4(),
      up = new THREE.Vector3(0, 1, 0);
    g.scene.updateWorldMatrix(true, true);
    for (const s of spots) {
      const m = new THREE.Matrix4().compose(
        new THREE.Vector3(s.x, s.y, s.z),
        new THREE.Quaternion().setFromAxisAngle(up, s.rot),
        new THREE.Vector3(s.scale, s.scale, s.scale),
      );
      const k = `${Math.floor(s.x / chunk)},${Math.floor(s.z / chunk)}`,
        l = groups.get(k);
      if (l) l.push(m);
      else groups.set(k, [m]);
      if (o.solids)
        g.scene.traverse((c) => {
          if (!c.name.startsWith('col_') || !(c instanceof THREE.Mesh)) return;
          const geo = c.geometry as THREE.BufferGeometry;
          geo.computeBoundingBox();
          const b = geo.boundingBox!;
          M.multiplyMatrices(m, c.matrixWorld).decompose(V, Q, S);
          const size = b.getSize(new THREE.Vector3()).multiply(S).multiplyScalar(0.5),
            mid = b.getCenter(new THREE.Vector3()).applyMatrix4(M);
          o.solids!.add(mid.x, mid.z, size.x, size.z, E.setFromQuaternion(Q, 'YXZ').y, mid.y - size.y, mid.y + size.y, name);
        });
    }
    let part = 0;
    g.scene.traverse((c) => {
      if (!(c instanceof THREE.Mesh) || c.name.startsWith('col_')) return;
      const far = this.light.get(name)?.[part++] ?? null;
      for (const l of groups.values()) {
        const im = new THREE.InstancedMesh(c.geometry as THREE.BufferGeometry, c.material as THREE.Material, l.length);
        l.forEach((m, i) => im.setMatrixAt(i, M.multiplyMatrices(m, c.matrixWorld)));
        im.castShadow = o.shadow ?? true;
        im.receiveShadow = o.shadow ?? true;
        im.computeBoundingSphere();
        im.matrixAutoUpdate = false;
        parent.add(im);
        if (!o.always) this.groves.push({ mesh: im, near: im.geometry, far });
      }
    });
  }
}
