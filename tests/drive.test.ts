/* The opening drive (§13 beat 1): from the valley to a stop short of the open gate, within
   speed limits, long enough for the radio's beats, smooth. */
import { beforeAll, describe, expect, it } from 'vitest';
import { generateRidge } from '../src/gen/terrain';
import { DrivePath } from '../src/levels/gate-drive';
import { DRIVE, RIDGE_LAYOUT as L } from '../src/core/tuning';

let path: DrivePath;
beforeAll(() => { path = new DrivePath(generateRidge().road); }, 60000);

describe('opening drive', () => {
  it('lasts long enough for the radio beats (between the dial drift and three minutes)', () => {
    expect(path.durationS).toBeGreaterThan(DRIVE.dialDriftAtS + 40);
    expect(path.durationS).toBeLessThan(180);
  });

  it('starts at rest in the valley and stops short of the gate', () => {
    const a = path.poseAt(0), z = path.poseAt(path.durationS + 5);
    expect(a.speed).toBe(0);
    expect(a.z).toBeGreaterThan(800);
    expect(z.done).toBe(true);
    expect(z.speed).toBeLessThan(0.01);
    const toGate = Math.hypot(z.x - L.gate[0], z.z - L.gate[1]);
    expect(toGate).toBeGreaterThan(DRIVE.stopBeforeGateM * 0.5);
    expect(toGate).toBeLessThan(DRIVE.stopBeforeGateM * 2);
  });

  it('never exceeds cruise speed, accelerates and turns smoothly', () => {
    let prev = path.poseAt(0);
    const dt = 0.1;
    for (let t = dt; t < path.durationS; t += dt) {
      const p = path.poseAt(t);
      expect(p.speed).toBeLessThanOrEqual(DRIVE.cruiseMps + 1e-3);
      const moved = Math.hypot(p.x - prev.x, p.z - prev.z);
      expect(moved / dt).toBeLessThan(DRIVE.cruiseMps * 1.2);
      let dy = Math.abs(p.yaw - prev.yaw);
      if (dy > Math.PI) dy = 2 * Math.PI - dy;
      expect(dy / dt).toBeLessThan(0.9); // rad/s
      expect(p.s).toBeGreaterThanOrEqual(prev.s - 1e-3);
      prev = p;
    }
  });
});
