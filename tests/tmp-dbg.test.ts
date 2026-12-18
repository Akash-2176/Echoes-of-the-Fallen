import { it } from 'vitest';
import { writeFileSync, readFileSync, existsSync } from 'node:fs';
import { Vector3, PerspectiveCamera } from 'three';
import { cpuBodyMesher, packSkinned, unpackSkinned } from '../src/gen/characters';
import { HandsRig, armData } from '../src/systems/hands';
it('dbg', async () => {
  const f = 'tests/tmp/arms.bin';
  let r, l;
  if (existsSync(f + '.r')) { r = unpackSkinned(readFileSync(f + '.r').buffer.slice(0) as ArrayBuffer); l = unpackSkinned(readFileSync(f + '.l').buffer.slice(0) as ArrayBuffer); }
  else { const t0 = performance.now(); r = (await armData('right', cpuBodyMesher)).data; l = (await armData('left', cpuBodyMesher)).data; console.log('mesh ms', performance.now() - t0); writeFileSync(f + '.r', new Uint8Array(packSkinned(r))); writeFileSync(f + '.l', new Uint8Array(packSkinned(l))); }
  const rig = new HandsRig(r, l);
  const cam = new PerspectiveCamera(70, 16 / 9, 0.05, 100); cam.updateMatrixWorld();
  for (let i = 0; i < 60; i++) rig.update(1 / 60, cam);
  console.log('beam', rig.beamWorld().toArray().map(v => v.toFixed(2)), 'lens', rig.lensWorld().toArray().map(v => v.toFixed(3)), 'leftpalm', rig.left.palm().toArray().map(v => v.toFixed(3)), 'leftwrist', rig.left.wrist.toArray().map(v => v.toFixed(3)));
  const target = new Vector3(0.06, -0.12, -0.42);
  let c: boolean | null = null;
  void rig.reachTo(target, { grip: 'hand' }).then((x) => { c = x; });
  for (let i = 0; i < 200; i++) { rig.update(1 / 60, cam); await Promise.resolve(); if (i % 20 === 0) console.log(i, (rig as any).phase, 'palm', rig.right.palm().toArray().map(v => v.toFixed(3)), 'wrist', rig.right.wrist.toArray().map(v => v.toFixed(3)), 'planned', (rig as any).planned.toArray().map((v: number) => v.toFixed(3))); }
  console.log('contact', c, rig.right.palm().distanceTo(target));
}, 300000);
