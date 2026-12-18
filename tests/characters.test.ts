import { describe, expect, it } from 'vitest';
import { PerspectiveCamera, Vector3 } from 'three';
import {
  SkinnedBody, Tess, TESS_POSES, TESS_POSE_DEFS, bodyMaterial, cpuBodyMesher, poseTess, tessBodyData, tessPackData, tessPrimitives,
  tessSkeleton, type SkinnedData, type TessPose,
} from '../src/gen/characters';
import { HandsRig, armData } from '../src/systems/hands';
import { paramsHash } from '../src/gen/opfs-cache';
import { FACE } from '../src/core/tuning';
import { HANDS, TESS, TESS_PACK } from '../src/core/tuning';

/* CPU builds shared by the tests below (the game meshes on the GPU; the CPU path is the
   reference it is checked against in tests/generators.test.ts). */
let bodies: Record<TessPose, SkinnedData> | null = null;
const tessBodies = async (): Promise<Record<TessPose, SkinnedData>> => {
  if (!bodies) {
    const out = {} as Record<TessPose, SkinnedData>;
    for (const p of TESS_POSES) out[p] = (await tessBodyData(p, cpuBodyMesher)).data;
    bodies = out;
  }
  return bodies;
};
let arms: { right: SkinnedData; left: SkinnedData } | null = null;
const marenArms = async (): Promise<{ right: SkinnedData; left: SkinnedData }> => {
  arms ??= { right: (await armData('right', cpuBodyMesher)).data, left: (await armData('left', cpuBodyMesher)).data };
  return arms;
};
const makeTess = async (): Promise<Tess> => {
  const b = await tessBodies();
  return new Tess(b, null, {
    primitives: tessPrimitives(),
    bodyTriangles: Object.fromEntries(TESS_POSES.map((p) => [p, b[p].indices.length / 3])) as Record<TessPose, number>,
    headTriangles: FACE.triangles,
    cached: false, gpuMs: 0, totalMs: 0,
  });
};

describe('Tess Harlan (§7, §13 Level 1 beat 4)', () => {
  it('is built from 20 to 40 SDF primitives (§12)', () => {
    const n = tessPrimitives();
    expect(n).toBeGreaterThanOrEqual(20);
    expect(n).toBeLessThanOrEqual(40);
  });

  it('stays inside the §7 triangle budget in every pose, with her face', async () => {
    const b = await tessBodies();
    for (const p of TESS_POSES) {
      const tris = b[p].indices.length / 3;
      expect(tris).toBeLessThanOrEqual(TESS.bodyTriangles);
      expect(tris).toBeGreaterThan(TESS.bodyTriangles * 0.9);
      expect(tris + FACE.triangles).toBeLessThanOrEqual(TESS.totalTriangles);
    }
  }, 120000);

  it('has a bloodied bandage and boots drawn as spot black', async () => {
    const b = (await tessBodies())['slumped-reaching'];
    const solid = b.spot.reduce((n, v) => n + (v === 1 ? 1 : 0), 0);
    expect(solid).toBeGreaterThan(50);
    expect(solid).toBeLessThan(b.spot.length * 0.25);
  }, 120000);

  it('skins to exactly the posed mesh at its bind pose, and weights sum to one', async () => {
    const data = (await tessBodies())['left-behind'];
    const skel = tessSkeleton();
    poseTess(skel, 'left-behind');
    const body = new SkinnedBody(data, bodyMaterial(), 'test', 3);
    body.skin(skel);
    let maxErr = 0;
    const v = new Vector3();
    for (let i = 0; i < data.positions.length / 3; i++) {
      body.vertex(i, v);
      maxErr = Math.max(maxErr, Math.abs(v.x - data.positions[i * 3]!), Math.abs(v.y - data.positions[i * 3 + 1]!), Math.abs(v.z - data.positions[i * 3 + 2]!));
    }
    expect(maxErr).toBeLessThan(1e-5);
    for (let i = 0; i < data.weights.length; i += 4) expect(data.weights[i]! + data.weights[i + 1]! + data.weights[i + 2]! + data.weights[i + 3]!).toBeCloseTo(1, 5);
  }, 120000);

  it('puts her hand where the reaching pose holds it out, and the pack beside her or on her back', async () => {
    const tess = await makeTess();
    tess.setPose('slumped-reaching');
    tess.update(0);
    const def = TESS_POSE_DEFS['slumped-reaching'];
    const wrist = new Vector3(...def.armR.wrist);
    /* The palm anchor sits a hand's breadth beyond the wrist target, held out toward the player (+z). */
    expect(tess.handAnchor.position.distanceTo(wrist)).toBeLessThan(0.11);
    expect(tess.handAnchor.position.z).toBeGreaterThan(0.3);
    expect(tess.packAnchor.position.distanceTo(new Vector3(...TESS.packGround))).toBeLessThan(1e-6);

    tess.setPose('standing-helped');
    tess.update(0);
    const chest = tess.skeleton.headOf(tess.skeleton.idx('chest'));
    expect(tess.packAnchor.position.distanceTo(chest)).toBeLessThan(0.3);
    expect(tess.packAnchor.position.z).toBeLessThan(chest.z);
    /* Standing, the head is up near 1.5 m; curled, it is down by the knees. */
    expect(tess.skeleton.headOf(tess.skeleton.idx('head')).y).toBeGreaterThan(1.35);
    tess.setPose('left-behind');
    tess.update(0);
    expect(tess.skeleton.headOf(tess.skeleton.idx('head')).y).toBeLessThan(0.85);
  }, 120000);

  it('blends between poses smoothly over the transition time', async () => {
    const tess = await makeTess();
    tess.setPose('slumped-reaching');
    tess.update(0);
    tess.setPose('standing-helped', 2);
    const heights: number[] = [];
    for (let i = 0; i < 150; i++) { tess.update(1 / 60); heights.push(tess.skeleton.rootPos.y); }
    expect(tess.moving).toBe(false);
    /* Monotonic rise, no jumps bigger than a frame's worth of the eased curve. */
    for (let i = 1; i < heights.length; i++) {
      expect(heights[i]!).toBeGreaterThanOrEqual(heights[i - 1]! - 1e-6);
      expect(heights[i]! - heights[i - 1]!).toBeLessThan(0.02);
    }
  }, 120000);

  it('follows a live reach target with her hand', async () => {
    const tess = await makeTess();
    tess.setPose('slumped-reaching');
    const target = new Vector3(-0.1, 0.68, 0.36);
    tess.setReachTarget(target);
    for (let i = 0; i < 120; i++) tess.update(1 / 60);
    expect(tess.handAnchor.position.distanceTo(target)).toBeLessThan(0.03);
  }, 120000);

  it('is deterministic', async () => {
    const a = (await tessBodies())['standing-helped'];
    const b = (await tessBodyData('standing-helped', cpuBodyMesher)).data;
    expect(paramsHash(Array.from(b.positions))).toBe(paramsHash(Array.from(a.positions)));
    expect(paramsHash(Array.from(b.weights))).toBe(paramsHash(Array.from(a.weights)));
  }, 120000);

  it('has a full pack within its budget', async () => {
    const p = await tessPackData(cpuBodyMesher);
    expect(p.data.indices.length / 3).toBeLessThanOrEqual(TESS_PACK.triangles);
    expect(p.primitives).toBeGreaterThanOrEqual(8);
  }, 120000);
});

describe("Maren's first-person hands (§7)", () => {
  const camera = (): PerspectiveCamera => {
    const c = new PerspectiveCamera(70, 16 / 9, 0.05, 100);
    c.position.set(3, 1.52, -2);
    c.rotation.set(0, 0.6, 0);
    c.updateMatrixWorld();
    return c;
  };
  const worldOf = (cam: PerspectiveCamera, local: Vector3): Vector3 => local.clone().applyMatrix4(cam.matrixWorld);

  it('meshes each arm within budget, deterministically', async () => {
    const a = await marenArms();
    expect(a.right.indices.length / 3).toBeLessThanOrEqual(HANDS.triangles);
    expect(a.left.indices.length / 3).toBeLessThanOrEqual(HANDS.triangles);
    const again = (await armData('right', cpuBodyMesher)).data;
    expect(paramsHash(Array.from(again.positions))).toBe(paramsHash(Array.from(a.right.positions)));
  }, 180000);

  it('reaches a target with two-bone IK and touches it within tolerance', async () => {
    const a = await marenArms();
    const rig = new HandsRig(a.right, a.left);
    const cam = camera();
    rig.update(0, cam);
    const target = worldOf(cam, new Vector3(0.06, -0.12, -0.42));
    expect(rig.inReach(target)).toBe(true);
    let contact: boolean | null = null;
    void rig.reachTo(target, { grip: 'hand' }).then((c) => { contact = c; });
    let t = 0;
    while (contact === null && t < 5) { rig.update(1 / 60, cam); await Promise.resolve(); t += 1 / 60; }
    expect(contact).toBe(true);
    const palm = rig.right.palm().applyMatrix4(cam.matrixWorld);
    expect(palm.distanceTo(target)).toBeLessThan(HANDS.contactToleranceM);
    /* Holding on while the target moves a little. */
    const moved = target.clone().add(new Vector3(0, 0.03, 0));
    rig.reachTo(moved, { grip: 'hand' });
    for (let i = 0; i < 90; i++) rig.update(1 / 60, cam);
    expect(rig.right.palm().applyMatrix4(cam.matrixWorld).distanceTo(moved)).toBeLessThan(HANDS.contactToleranceM);
  }, 180000);

  it('hesitates before a choice object: the hand stops short, then goes on', async () => {
    const a = await marenArms();
    const cam = camera();
    const target = worldOf(cam, new Vector3(-0.02, -0.18, -0.5));
    const timeTo = async (hesitate: boolean): Promise<{ s: number; stopped: boolean }> => {
      const rig = new HandsRig(a.right, a.left);
      rig.update(0, cam);
      let done = false;
      void rig.reachTo(target, { hesitate, grip: 'strap' }).then(() => { done = true; });
      /* Stopped short: no forward progress toward the object (holding or drawing back) while
         still more than 8 cm from it. */
      let t = 0, stillFrames = 0, lastDist = Infinity;
      while (!done && t < 8) {
        rig.update(1 / 60, cam);
        await Promise.resolve();
        const dist = rig.right.palm().applyMatrix4(cam.matrixWorld).distanceTo(target);
        if (dist > 0.08 && dist > lastDist - 0.0004) stillFrames++;
        lastDist = dist;
        t += 1 / 60;
      }
      expect(done).toBe(true);
      return { s: t, stopped: stillFrames > 10 };
    };
    const direct = await timeTo(false);
    const wary = await timeTo(true);
    expect(wary.s - direct.s).toBeGreaterThan(HANDS.hesitateS * 0.8);
    expect(wary.stopped).toBe(true);
  }, 180000);

  it('holds the flashlight in the left hand, beam ahead', async () => {
    const a = await marenArms();
    const rig = new HandsRig(a.right, a.left);
    const cam = camera();
    for (let i = 0; i < 60; i++) rig.update(1 / 60, cam);
    const fwd = new Vector3(0, 0, -1).transformDirection(cam.matrixWorld);
    expect(rig.beamWorld().dot(fwd)).toBeGreaterThan(0.95);
    /* The flashlight sits in the left fist: the lens is ahead of the palm, left of centre. */
    const lens = rig.lensWorld().applyMatrix4(cam.matrixWorld.clone().invert());
    expect(lens.x).toBeLessThan(0);
    expect(lens.z).toBeLessThan(-0.3);
    const palm = rig.left.palm();
    expect(palm.distanceTo(lens)).toBeLessThan(HANDS.flashlight.lengthM);
  }, 180000);

  it('trembles at low Resolve and is still at full Resolve', async () => {
    const a = await marenArms();
    const cam = camera();
    const spread = (tremble: number): number => {
      const rig = new HandsRig(a.right, a.left);
      rig.setTremble(tremble);
      for (let i = 0; i < 60; i++) rig.update(1 / 60, cam);
      const ps: Vector3[] = [];
      for (let i = 0; i < 60; i++) { rig.update(1 / 60, cam); ps.push(rig.left.palm()); }
      const mean = ps.reduce((m, p) => m.add(p), new Vector3()).divideScalar(ps.length);
      return Math.max(...ps.map((p) => p.distanceTo(mean)));
    };
    expect(spread(1)).toBeGreaterThan(spread(0) + HANDS.trembleM * 0.3);
  }, 180000);
});
