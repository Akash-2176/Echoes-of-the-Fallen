/* Level 3, the Wards (§6, §13). P1 builds one ward room, which is also the §17 P1 ink test
   scene: a bed, a chair, a standing figure (a Weeping Angel), one practical light (a bare bulb)
   and fog down the corridor through the doorway. Maren's journal lies open on the bed (the P1
   live document), and words on the wall are an Echo trace, visible only in the viewfinder.
   The rest of the Wards is built in P3 from the same kit. */

import {
  BoxGeometry, BufferGeometry, CylinderGeometry, Float32BufferAttribute, Group, HemisphereLight, Mesh,
  type Object3D, PointLight, SphereGeometry, Vector3, type Scene,
} from 'three';
import { MeshStandardNodeMaterial, MeshBasicNodeMaterial } from 'three/webgpu';
import { addContourHull, traceMaterial } from '../render/ink/gbuffer';
import { TRACE_LAYER } from '../render/viewfinder';
import { getFont, textStrokes } from '../text/hershey-render';
import { buildNotebook, type LivePage } from '../text/documents';

export const VERSION = 1;

export interface WardRoom {
  root: Group;
  figure: Object3D;
  bulb: PointLight;
  echoAt: Vector3;
  /** The open journal, when a page was given. */
  notebook: (Group & { rightPage: Mesh }) | null;
}

function mat(hex: string): MeshStandardNodeMaterial {
  const m = new MeshStandardNodeMaterial({ color: hex, roughness: 0.95, metalness: 0 });
  return m;
}

function box(w: number, h: number, d: number, x: number, y: number, z: number, m: MeshStandardNodeMaterial): Mesh {
  const mesh = new Mesh(new BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

function chair(m: MeshStandardNodeMaterial): Group {
  const g = new Group();
  const seatH = 0.46, seat = 0.44, leg = 0.035;
  g.add(box(seat, 0.04, seat, 0, seatH, 0, m));
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const lx = x * (seat / 2 - leg), lz = z * (seat / 2 - leg);
    g.add(box(leg, seatH, leg, lx, seatH / 2, lz, m));
  }
  /* Back: two posts and three slats. */
  for (const x of [-1, 1]) g.add(box(leg, 0.5, leg, x * (seat / 2 - leg), seatH + 0.25, -(seat / 2 - leg), m));
  for (let i = 0; i < 3; i++) g.add(box(seat - 0.06, 0.05, 0.02, 0, seatH + 0.16 + i * 0.13, -(seat / 2 - leg), m));
  /* A stretcher between the front legs. */
  g.add(box(seat - 0.06, 0.025, 0.025, 0, 0.14, seat / 2 - leg, m));
  return g;
}

/** Ribbon geometry from pen strokes, lying in the XY plane, 1 unit = 1 metre. */
function strokeRibbon(strokes: Array<Array<[number, number]>>, width: number): BufferGeometry {
  const pos: number[] = [];
  const idx: number[] = [];
  for (const s of strokes) {
    for (let i = 0; i + 1 < s.length; i++) {
      const a = s[i], b = s[i + 1];
      if (!a || !b) continue;
      const dx = b[0] - a[0], dy = b[1] - a[1];
      const len = Math.hypot(dx, dy) || 1;
      const nx = (-dy / len) * width / 2, ny = (dx / len) * width / 2;
      const base = pos.length / 3;
      pos.push(a[0] + nx, -(a[1] + ny), 0, a[0] - nx, -(a[1] - ny), 0, b[0] + nx, -(b[1] + ny), 0, b[0] - nx, -(b[1] - ny), 0);
      idx.push(base, base + 1, base + 2, base + 1, base + 3, base + 2);
    }
  }
  const g = new BufferGeometry();
  g.setAttribute('position', new Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

export function buildWardRoom(scene: Scene, figure: Object3D, page: LivePage | null = null): WardRoom {
  const root = new Group();
  scene.add(root);
  const wall = mat('#B9B3A0'); // Wards bone (§5)
  const floor = mat('#6E6A5E');
  const wood = mat('#4A3E33');
  const trim = mat('#8C877A');

  /* Room 6 m x 5 m x 2.8 m, doorway in the back wall opening onto a 14 m corridor. */
  const W = 6, D = 5, H = 2.8, T = 0.12;
  root.add(box(W, T, D, 0, -T / 2, 0, floor));
  root.add(box(W, T, D, 0, H + T / 2, 0, wall));
  root.add(box(T, H, D, -W / 2, H / 2, 0, wall));
  root.add(box(T, H, D, W / 2, H / 2, 0, wall));
  root.add(box(W, H, T, 0, H / 2, D / 2, wall));
  const doorW = 1.1, doorH = 2.1, doorX = 1.3;
  root.add(box(doorX - doorW / 2 + W / 2, H, T, (-W / 2 + doorX - doorW / 2) / 2, H / 2, -D / 2, wall));
  root.add(box(W / 2 - doorX - doorW / 2, H, T, (doorX + doorW / 2 + W / 2) / 2, H / 2, -D / 2, wall));
  root.add(box(doorW, H - doorH, T, doorX, doorH + (H - doorH) / 2, -D / 2, wall));
  /* Door frame and a skirting board. */
  root.add(box(0.08, doorH, 0.18, doorX - doorW / 2, doorH / 2, -D / 2, trim));
  root.add(box(0.08, doorH, 0.18, doorX + doorW / 2, doorH / 2, -D / 2, trim));
  root.add(box(doorW + 0.16, 0.08, 0.18, doorX, doorH, -D / 2, trim));
  root.add(box(W - 2 * T, 0.12, 0.03, 0, 0.06, D / 2 - T / 2 - 0.015, trim));
  /* Corridor. */
  const C = 14, CW = 1.8;
  root.add(box(CW, T, C, doorX, -T / 2, -D / 2 - C / 2, floor));
  root.add(box(CW, T, C, doorX, H + T / 2, -D / 2 - C / 2, wall));
  root.add(box(T, H, C, doorX - CW / 2, H / 2, -D / 2 - C / 2, wall));
  root.add(box(T, H, C, doorX + CW / 2, H / 2, -D / 2 - C / 2, wall));
  root.add(box(CW, H, T, doorX, H / 2, -D / 2 - C, wall));

  /* A bed frame along the left wall, so the room reads as a ward. */
  const bed = new Group();
  bed.add(box(0.95, 0.08, 2.0, 0, 0.55, 0, trim));
  bed.add(box(0.9, 0.14, 1.9, 0, 0.66, 0, mat('#A8A291')));
  for (const [x, z] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) bed.add(box(0.04, 0.55, 0.04, x * 0.45, 0.275, z * 0.97, trim));
  bed.add(box(0.95, 0.5, 0.04, 0, 0.8, -0.99, trim));
  bed.position.set(-2.3, 0, -0.6);
  root.add(bed);
  addContourHull(bed);

  const c = chair(wood);
  c.position.set(0.15, 0, 0.35);
  c.rotation.y = 0.5;
  root.add(c);
  addContourHull(c);

  figure.position.set(1.25, 0, -1.25);
  figure.rotation.y = -0.35;
  figure.traverse((o) => { if ((o as Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  root.add(figure);
  addContourHull(figure);

  /* One practical light: a bare bulb on a cord. */
  const bulbPos = new Vector3(-0.4, 2.25, -0.2);
  const cord = new Mesh(new CylinderGeometry(0.006, 0.006, H - bulbPos.y, 6), mat('#1a1a1a'));
  cord.position.set(bulbPos.x, (H + bulbPos.y) / 2 + 0.04, bulbPos.z);
  root.add(cord);
  const glass = new Mesh(new SphereGeometry(0.045, 16, 12), new MeshBasicNodeMaterial({ color: '#FFF4D8' }));
  glass.position.copy(bulbPos);
  root.add(glass);
  const bulb = new PointLight('#F2C57C', 9, 0, 2);
  bulb.position.copy(bulbPos).add(new Vector3(0, -0.07, 0));
  bulb.castShadow = true;
  bulb.shadow.mapSize.set(1024, 1024);
  bulb.shadow.bias = -0.002;
  bulb.shadow.camera.near = 0.05;
  root.add(bulb);
  /* A little sky fill so the shadow band is not pure black in the G-buffer (the band still
     quantizes it). */
  root.add(new HemisphereLight('#9aa0a6', '#3a352e', 0.25));

  /* Echo trace: Maren's words on the wall above the bed, in Hershey script. */
  const font = getFont('script');
  const strokes = textStrokes(font, 'let me out', 0, 0, 0.32);
  const ribbon = new Mesh(strokeRibbon(strokes, 0.018), traceMaterial());
  ribbon.position.set(-W / 2 + T / 2 + 0.006, 1.75, 0.3);
  ribbon.rotation.y = Math.PI / 2;
  ribbon.layers.set(TRACE_LAYER);
  root.add(ribbon);

  /* Maren's journal, open on the mattress. */
  let notebook: WardRoom['notebook'] = null;
  if (page) {
    notebook = buildNotebook(page);
    notebook.position.set(-2.15, 0.733, 0.15);
    notebook.rotation.y = 0.35;
    root.add(notebook);
  }

  return { root, figure, bulb, echoAt: figure.position.clone().add(new Vector3(0, 1.2, 0)), notebook };
}
