/* Ridge props (§13 Level 1): the station wagon Maren drives up the mountain (a first-person
   interior with a radio whose tuning dial and needle move), the dead radio the keycard lies
   under, the keycard, a D-cell flashlight battery, Tess's full hiking pack with its water bottle,
   and the portable transistor radio offered for the desktop radio (§9 feature 1).

   Built with the building kit: small closed meshes, flat-shaded, one group per material, so
   addContourHull() welds a clean outline round each (§5 pass 3). Pure data, worker-safe;
   propToThree() makes the three.js group. Axes per prop: x right, y up, -z forward (the car's
   nose and every prop's front face point along -z). */

import { Group } from 'three';
import { BATTERY_RIG, PROPS_KIT as PK } from '../core/tuning';
import { stream } from '../core/rng';
import { Kit, kitToThree, partToThree, rx, ry, trianglesOf, type Anchor, type GeoGroup, type Part, type Vec3 } from './buildings';

export const VERSION = 1;

export interface PropData {
  name: string;
  groups: GeoGroup[];
  /** Moving pieces: the steering wheel, the tuning dial and its needle. */
  parts: Part[];
  /** Points in the prop's own frame. */
  anchors: Record<string, Anchor>;
  /** Bounding size (x, y, z) in metres. */
  size: Vec3;
  stats: { triangles: number; drawCalls: number };
}

function finishProp(name: string, k: Kit, parts: Part[], size: Vec3): PropData {
  const groups = k.groups();
  return {
    name, groups, parts, anchors: { ...k.anchors }, size,
    stats: {
      triangles: trianglesOf(groups) + parts.reduce((s, p) => s + trianglesOf(p.groups), 0),
      drawCalls: groups.length + parts.reduce((s, p) => s + p.groups.length, 0),
    },
  };
}

/* ---------- The station wagon ---------- */

/** Maren's car: an old wood-panelled station wagon. Left-hand drive; the interior is built for
    the first-person camera at anchors.driverEye. */
export function buildCar(): PropData {
  const C = PK.car;
  const k = new Kit();
  /* Four draw calls for the body: paint (with the wood panels), chrome, interior and tyres. */
  k.remap = { wood: 'paint', dark: 'interior', trim: 'chrome' };
  const halfW = C.widthM / 2, L2 = C.lengthM / 2, wb2 = C.wheelbaseM / 2, tr2 = C.trackM / 2, R = C.wheelRadiusM;
  const belt = C.beltM, roofY = C.heightM - 0.05, ride = C.rideM;
  /* The body side profile in (forward u, up v), extruded across the width. */
  const arch = (uc: number): Array<[number, number]> => {
    const out: Array<[number, number]> = [];
    const r = R + 0.08;
    for (let i = 0; i <= 8; i++) {
      const a = Math.PI - (i / 8) * Math.PI;
      out.push([uc + r * Math.cos(a), R + r * Math.sin(a)]);
    }
    return out;
  };
  const profile: Array<[number, number]> = [
    [-L2 + 0.05, ride + 0.02], ...arch(-wb2), ...arch(wb2), [L2 - 0.08, ride + 0.02], [L2 + 0.02, 0.45], [L2, 0.72],
    [L2 - 0.15, 0.82], [1.05, 0.93], [-L2 + 0.08, belt + 0.02], [-L2 + 0.02, 0.75], [-L2, 0.42],
  ];
  /* u forward maps to -z; the extrusion runs along +x. */
  {
    k.push(ry(Math.PI / 2)); // profile x (forward) -> -z, extrusion z -> +x
    k.extrude('paint', profile, -halfW, halfW);
    /* Wheel-well liners close the arch tunnels between the wheels. */
    for (const uc of [-wb2, wb2]) k.box('dark', [uc - R - 0.06, ride, -tr2 + 0.12], [uc + R + 0.06, ride + 0.46, tr2 - 0.12]);
    /* Interior: floor pan and the dashboard. */
    k.box('interior', [-L2 + 0.15, ride, -halfW + 0.08], [1.0, ride + 0.06, halfW - 0.08]);
    k.extrude('interior', [[1.02, 0.93], [0.62, 0.93], [0.52, 0.86], [0.55, 0.62], [0.75, 0.45], [1.02, 0.45]], -halfW + 0.08, halfW - 0.08);
    k.pop();
  }
  /* The greenhouse: A, B, C and D pillars, the roof, the windscreen header and cowl. The glass is
     left out so the first-person camera sees the road; rain on the windscreen is a screen effect. */
  const pillar = (u0: number, v0: number, u1: number, v1: number): void => {
    for (const s of [-1, 1]) k.beam('paint', [s * (halfW - 0.06), v0, -u0], [s * (halfW - 0.18), v1, -u1], 0.08, 0.1);
  };
  pillar(1.0, belt, 0.25, roofY - 0.03);
  pillar(-0.45, belt, -0.45, roofY - 0.03);
  pillar(-1.45, belt, -1.45, roofY - 0.03);
  pillar(-L2 + 0.08, belt + 0.02, -L2 + 0.18, roofY - 0.03);
  k.box('paint', [-halfW + 0.15, roofY - 0.05, -0.28], [halfW - 0.15, roofY, L2 - 0.14]);
  k.beam('paint', [-halfW + 0.18, roofY - 0.06, -0.25], [halfW - 0.18, roofY - 0.06, -0.25], 0.08, 0.06);
  k.beam('paint', [-halfW + 0.06, belt, -1.0], [halfW - 0.06, belt, -1.0], 0.06, 0.05);
  k.beam('paint', [-halfW + 0.18, roofY - 0.06, L2 - 0.18], [halfW - 0.18, roofY - 0.06, L2 - 0.18], 0.08, 0.06);
  for (const s of [-1, 1]) {
    k.beam('chrome', [s * (halfW + 0.004), belt - 0.01, -1.0], [s * (halfW + 0.004), belt - 0.01, L2 - 0.1], 0.012, 0.02);
    k.beam('chrome', [s * 0.62, roofY + 0.07, -0.1], [s * 0.62, roofY + 0.07, L2 - 0.3], 0.035, 0.035); // roof rack
    for (const zz of [-0.05, 1.0, L2 - 0.35]) k.box('chrome', [s * 0.62 - 0.02, roofY, zz - 0.02], [s * 0.62 + 0.02, roofY + 0.07, zz + 0.02]);
    /* Wood panelling between the arches, door shut lines, the mirror. */
    k.box('wood', [s > 0 ? halfW : -halfW - 0.012, 0.47, -(wb2 - R - 0.1)], [s > 0 ? halfW + 0.012 : -halfW, 0.84, wb2 - R - 0.1]);
    for (const u of [0.95, -0.45, -1.4]) k.box('dark', [s > 0 ? halfW + 0.012 : -halfW - 0.016, 0.36, -u - 0.006], [s > 0 ? halfW + 0.016 : -halfW - 0.012, belt, -u + 0.006]);
    k.box('chrome', [s * (halfW + 0.02) - 0.03, 1.02, -0.92], [s * (halfW + 0.16) + 0.03, 1.12, -0.86]);
    /* Inner door cards. */
    k.box('interior', [s > 0 ? halfW - 0.08 : -halfW + 0.04, ride + 0.06, -1.0], [s > 0 ? halfW - 0.04 : -halfW + 0.08, belt, L2 - 0.12]);
  }
  /* Bumpers, grille, lamps, plate. */
  k.box('chrome', [-halfW + 0.02, 0.33, -L2 - 0.1], [halfW - 0.02, 0.48, -L2 + 0.04]);
  k.box('chrome', [-halfW + 0.02, 0.33, L2 - 0.04], [halfW - 0.02, 0.48, L2 + 0.1]);
  k.box('dark', [-0.55, 0.5, -L2 - 0.03], [0.55, 0.7, -L2 + 0.02]);
  for (let i = 0; i < 6; i++) k.box('chrome', [-0.53, 0.52 + i * 0.03, -L2 - 0.035], [0.53, 0.53 + i * 0.03, -L2 - 0.02]);
  for (const s of [-1, 1]) {
    k.cyl('chrome', [s * 0.72, 0.61, -L2 + 0.02], [s * 0.72, 0.61, -L2 - 0.03], 0.085, 0.085, 10);
    k.box('dark', [s * 0.8 - 0.08, 0.55, L2 - 0.01], [s * 0.8 + 0.08, 0.85, L2 + 0.02]);
  }
  k.box('trim', [-0.15, 0.5, L2 + 0.01], [0.15, 0.65, L2 + 0.03]);
  /* Dashboard detail: the instrument hood and gauges in front of the driver, the radio in the
     centre (its dial and needle are parts), the column, the mirror and visors. */
  const dx = C.driverX;
  k.box('interior', [dx - 0.24, 0.93, -0.68], [dx + 0.24, 1.0, -0.5]);
  for (const gx of [-0.1, 0.1]) k.cyl('trim', [dx + gx, 0.86, -0.58], [dx + gx, 0.86, -0.555], 0.06, 0.06, 12);
  const radio: Vec3 = [0.0, 0.73, -0.535];
  k.box('dark', [radio[0] - 0.12, radio[1] - 0.06, radio[2] - 0.18], [radio[0] + 0.12, radio[1] + 0.06, radio[2]]);
  k.box('trim', [radio[0] - 0.09, radio[1] + 0.02, radio[2]], [radio[0] + 0.06, radio[1] + 0.045, radio[2] + 0.004]); // dial window
  for (let b = 0; b < 5; b++) k.box('chrome', [radio[0] - 0.08 + b * 0.03, radio[1] - 0.04, radio[2]], [radio[0] - 0.06 + b * 0.03, radio[1] - 0.015, radio[2] + 0.012]);
  k.cyl('chrome', [radio[0] - 0.095, radio[1] - 0.025, radio[2]], [radio[0] - 0.095, radio[1] - 0.025, radio[2] + 0.022], 0.016, 0.016, 10);
  k.anchor('radioAnchor', radio, 0);
  const hub: Vec3 = [dx, 0.9, -0.14];
  k.cyl('dark', [dx, 0.8, -0.56], hub, 0.03, 0.03, 8);
  k.box('dark', [-0.05, 1.27, -0.32], [0.05, 1.33, -0.29]);
  for (const s of [-1, 1]) k.box('interior', [s * 0.42 - 0.18, roofY - 0.07, -0.25], [s * 0.42 + 0.18, roofY - 0.055, -0.05]);
  /* Bench seats, front and rear, and the cargo floor. */
  for (const [z0, z1] of [[0.05, 0.6], [1.15, 1.65]] as const) {
    k.box('interior', [-halfW + 0.1, 0.42, z0], [halfW - 0.1, 0.58, z1]);
    k.beam('interior', [0, 0.58, z1], [0, 1.12, z1 + 0.14], C.widthM - 0.24, 0.14, [0, 0, 1]);
  }
  k.box('interior', [-halfW + 0.1, 0.5, 1.75], [halfW - 0.1, 0.54, L2 - 0.12]);
  /* Moving parts. */
  const parts: Part[] = [];
  const dial = new Kit();
  dial.cyl('chrome', [0, 0, 0], [0, 0, 0.024], 0.018, 0.016, 12);
  dial.box('chrome', [-0.003, 0.008, 0.024], [0.003, 0.016, 0.027]); // pointer ridge
  parts.push({ name: 'tuningDial', position: [radio[0] + 0.085, radio[1] - 0.025, radio[2]], rotY: 0, groups: dial.groups(), axis: [0, 0, 1] });
  const needle = new Kit();
  needle.box('dark', [-0.0015, -0.011, 0], [0.0015, 0.011, 0.002]);
  parts.push({ name: 'tuningNeedle', position: [radio[0] - 0.085, radio[1] + 0.0325, radio[2] + 0.004], rotY: 0, groups: needle.groups(), axis: [1, 0, 0] });
  k.anchor('needleMin', [radio[0] - 0.085, radio[1] + 0.0325, radio[2] + 0.004]);
  k.anchor('needleMax', [radio[0] + 0.055, radio[1] + 0.0325, radio[2] + 0.004]);
  const steer = new Kit();
  const tilt = -0.5; // the wheel faces the driver, tipped back
  steer.at(rx(tilt), () => {
    steer.torus('dark', 0.19, 0.016, 24, 6);
    steer.cyl('dark', [0, 0, -0.03], [0, 0, 0.03], 0.045, 0.04, 10);
    for (const a of [0, (2 * Math.PI) / 3, (4 * Math.PI) / 3]) steer.beam('dark', [0, 0, 0], [Math.sin(a) * 0.185, -Math.cos(a) * 0.185, -0.02], 0.03, 0.012);
  });
  parts.push({ name: 'steeringWheel', position: hub, rotY: 0, groups: steer.groups(), axis: [0, -Math.sin(tilt), Math.cos(tilt)] });
  /* Wheels are part of the body (the drive is seen from the driver's seat). */
  for (const [sx, sz] of [[-1, -1], [1, -1], [-1, 1], [1, 1]] as const) {
    const half = C.tyreWidthM / 2, cx = sx * tr2, cz = sz * wb2;
    k.cyl('tyre', [cx - half, R, cz], [cx + half, R, cz], R, R, 16);
    k.cyl('tyre', [cx + sx * half, R, cz], [cx + sx * (half + 0.015), R, cz], R * 0.6, R * 0.5, 12); // hubcap
    k.anchor(sx < 0 ? (sz < 0 ? 'wheelFL' : 'wheelRL') : (sz < 0 ? 'wheelFR' : 'wheelRR'), [cx, R, cz]);
  }
  k.anchor('driverEye', [C.eye[0], C.eye[1], C.eye[2]], 0);
  k.anchor('passengerSeat', [-C.driverX, 0.58, 0.32], 0);
  k.anchor('driverDoor', [-halfW - 0.6, 0, -0.2], -Math.PI / 2);
  k.anchor('tailgate', [0, 0, L2 + 0.7], Math.PI);
  return finishProp('car', k, parts, [C.widthM, C.heightM, C.lengthM]);
}

/* ---------- Radios ---------- */

/** A 1970s portable radio, dead: speaker grille, dial window, two knobs, a carry handle and a
    bent telescopic aerial. The keycard lies under it on the guard hut desk. */
export function buildDeadRadio(): PropData {
  const [w, h, d] = PK.deadRadio.size;
  const k = new Kit();
  k.remap = { trim: 'metal' };
  k.box('dark', [-w / 2, 0, -d / 2], [w / 2, h, d / 2]);
  k.box('metal', [-w / 2 - 0.004, 0.008, -d / 2 + 0.006], [w / 2 + 0.004, h - 0.008, -d / 2 + 0.012]); // trim band
  /* Speaker grille: horizontal slats on the left of the front face (-z). */
  for (let i = 0; i < 9; i++) k.box('metal', [-w / 2 + 0.02, 0.03 + i * 0.014, -d / 2 - 0.004], [-0.01, 0.036 + i * 0.014, -d / 2]);
  k.box('trim', [0.0, h - 0.07, -d / 2 - 0.003], [w / 2 - 0.02, h - 0.035, -d / 2]); // dial window
  k.box('dark', [0.05, h - 0.068, -d / 2 - 0.005], [0.053, h - 0.037, -d / 2 - 0.003]); // needle
  for (const x of [0.04, 0.11]) k.cyl('metal', [x, 0.05, -d / 2], [x, 0.05, -d / 2 - 0.018], 0.014, 0.012, 10);
  /* Handle: two lugs and a bar. */
  for (const x of [-w / 2 + 0.04, w / 2 - 0.04]) k.box('metal', [x - 0.008, h, -0.01], [x + 0.008, h + 0.035, 0.01]);
  k.beam('dark', [-w / 2 + 0.04, h + 0.035, 0], [w / 2 - 0.04, h + 0.035, 0], 0.016, 0.014);
  /* The aerial, bent at its second section. */
  k.cyl('metal', [w / 2 - 0.02, h, d / 2 - 0.015], [w / 2 - 0.02, h + 0.14, d / 2 - 0.015], 0.004, 0.004, 5, false);
  k.cyl('metal', [w / 2 - 0.02, h + 0.14, d / 2 - 0.015], [w / 2 - 0.12, h + 0.2, d / 2 - 0.015], 0.003, 0.003, 5, false);
  k.anchor('keycardUnder', [0, 0, 0]);
  return finishProp('deadRadio', k, [], [w, h + 0.2, d]);
}

/** The small portable transistor radio Maren can take (the desktop radio, §9 feature 1): a
    leather case with a strap, round speaker grille, thumbwheel dial. */
export function buildPortableRadio(): PropData {
  const [w, h, d] = PK.portableRadio.size;
  const k = new Kit();
  k.remap = { dark: 'seat', trim: 'metal' };
  k.box('seat', [-w / 2, 0, -d / 2], [w / 2, h, d / 2]); // leather case
  k.box('dark', [-w / 2 + 0.008, 0.008, -d / 2 - 0.003], [w / 2 - 0.008, h - 0.008, -d / 2]);
  /* Round grille drawn as concentric rings of studs. */
  for (let r = 0; r < 3; r++) {
    const n = 6 + r * 6;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, rr = 0.008 + r * 0.01;
      k.box('metal', [-0.03 + Math.cos(a) * rr - 0.002, 0.05 + Math.sin(a) * rr - 0.002, -d / 2 - 0.006], [-0.03 + Math.cos(a) * rr + 0.002, 0.05 + Math.sin(a) * rr + 0.002, -d / 2 - 0.003]);
    }
  }
  k.box('trim', [0.02, 0.035, -d / 2 - 0.004], [w / 2 - 0.015, 0.07, -d / 2]);
  k.cyl('metal', [w / 2, 0.075, 0], [w / 2 + 0.006, 0.075, 0], 0.014, 0.014, 12); // thumbwheel
  k.beam('seat', [-w / 2 + 0.01, h, 0], [-w / 2 + 0.01, h + 0.06, 0.0], 0.01, 0.004);
  k.beam('seat', [-w / 2 + 0.01, h + 0.06, 0], [w / 2 - 0.01, h + 0.06, 0], 0.01, 0.004);
  k.beam('seat', [w / 2 - 0.01, h, 0], [w / 2 - 0.01, h + 0.06, 0], 0.01, 0.004);
  return finishProp('portableRadio', k, [], [w + 0.006, h + 0.06, d]);
}

/* ---------- Small pickups ---------- */

/** The facility keycard: a thin card with a magnetic stripe, a photo window and a clip slot. */
export function buildKeycard(): PropData {
  const [w, h, t] = PK.keycard.size;
  const k = new Kit();
  k.remap = { dark: 'trim', metal: 'trim' }; // raised stripe, photo and slot read by their edges
  /* Lying flat: w along x, h along z, t up. */
  k.box('trim', [-w / 2, 0, -h / 2], [w / 2, t, h / 2]);
  k.box('dark', [-w / 2, t, h / 2 - 0.014], [w / 2, t + 0.0004, h / 2 - 0.006]); // stripe
  k.box('metal', [-w / 2 + 0.006, t, -h / 2 + 0.008], [-w / 2 + 0.026, t + 0.0004, -h / 2 + 0.032]); // photo
  k.box('dark', [w / 2 - 0.016, t, -h / 2 + 0.004], [w / 2 - 0.006, t + 0.0004, -h / 2 + 0.008]); // clip slot
  return finishProp('keycard', k, [], [w, t, h]);
}

/** A D-cell flashlight battery: the body, the shoulder and the positive nub. */
export function buildBattery(): PropData {
  const r = BATTERY_RIG.cellRadiusM, l = BATTERY_RIG.cellLengthM;
  const k = new Kit();
  k.remap = { metal: 'fabric' };
  k.cyl('fabric', [0, 0, 0], [0, l - 0.003, 0], r, r, 14);
  k.cyl('metal', [0, l - 0.003, 0], [0, l, 0], r * 0.92, r * 0.85, 14);
  k.cyl('metal', [0, l, 0], [0, l + 0.0015, 0], r * 0.3, r * 0.3, 8);
  k.cyl('metal', [0, -0.0005, 0], [0, 0.0015, 0], r * 0.95, r * 0.95, 14);
  return finishProp('battery', k, [], [2 * r, l + 0.0015, 2 * r]);
}

/* ---------- Tess's pack (§13 beat 4, Choice 1) ---------- */

/** A full hiking pack: main bag, lid, front pocket, side pockets (a water bottle in one),
    shoulder straps, hip belt and a sleeping mat strapped under. Stands upright, back panel at +z,
    so the front faces -z. */
export function buildPack(): PropData {
  const [w, h, d] = PK.pack.size;
  const rng = stream('props:pack');
  const k = new Kit();
  k.remap = { metal: 'dark' };
  /* The main bag, bulging: a side profile (z, y) extruded across x. */
  const bag: Array<[number, number]> = [[d / 2, 0.08], [d / 2, h - 0.08], [d / 2 - 0.04, h - 0.03], [-d / 2 + 0.06, h - 0.05], [-d / 2 - 0.02, h * 0.6], [-d / 2, 0.14], [-d / 2 + 0.05, 0.08]];
  k.push(ry(-Math.PI / 2)); // profile x -> +z (back panel), extrusion z -> -x (symmetric)
  k.extrude('fabric', bag, -w / 2, w / 2);
  k.pop();
  /* Lid with a buckle strap. */
  k.box('fabric', [-w / 2 - 0.01, h - 0.06, -d / 2 + 0.02], [w / 2 + 0.01, h + 0.04, d / 2 + 0.01]);
  k.box('dark', [-0.02, h * 0.62, -d / 2 - 0.045], [0.02, h + 0.0, -d / 2 - 0.03]);
  /* Front pocket. */
  k.box('fabric', [-w / 2 + 0.05, 0.16, -d / 2 - 0.06], [w / 2 - 0.05, h * 0.5, -d / 2 + 0.02]);
  /* Side pockets: one holds the water bottle. */
  for (const s of [-1, 1]) k.box('fabric', [s > 0 ? w / 2 - 0.01 : -w / 2 - 0.05, 0.1, -0.08], [s > 0 ? w / 2 + 0.05 : -w / 2 + 0.01, 0.3, 0.06]);
  const br = PK.pack.bottleRadiusM, bl = PK.pack.bottleM, bx = w / 2 + 0.02 + br * 0.4;
  const lean = rng.range(0.04, 0.1);
  k.at(rx(lean), () => {
    k.cyl('metal', [bx, 0.12, -0.01], [bx, 0.12 + bl, -0.01], br, br, 12);
    k.cyl('metal', [bx, 0.12 + bl, -0.01], [bx, 0.12 + bl + 0.02, -0.01], br * 0.6, br * 0.55, 10);
    k.cyl('dark', [bx, 0.12 + bl + 0.02, -0.01], [bx, 0.12 + bl + 0.045, -0.01], br * 0.65, br * 0.65, 10);
  });
  /* Shoulder straps on the back panel, the hip belt, compression straps. */
  for (const s of [-1, 1]) {
    k.beam('dark', [s * 0.08, h - 0.1, d / 2 + 0.02], [s * 0.1, h * 0.55, d / 2 + 0.06], 0.06, 0.025);
    k.beam('dark', [s * 0.1, h * 0.55, d / 2 + 0.06], [s * 0.13, 0.2, d / 2 + 0.03], 0.05, 0.02);
    k.beam('dark', [s * 0.06, 0.13, d / 2 + 0.02], [s * 0.24, 0.13, d / 2 - 0.08], 0.09, 0.03);
    k.box('dark', [s * w / 2 - 0.008, h * 0.4, -d / 2 + 0.02], [s * w / 2 + 0.008, h * 0.42, d / 2 - 0.02]);
  }
  /* Sleeping mat rolled under the bag. */
  k.cyl('fabric', [-w / 2 - 0.04, 0.06, 0], [w / 2 + 0.04, 0.06, 0], 0.07, 0.07, 12);
  k.anchor('handleAnchor', [0, h + 0.06, 0.02]);
  return finishProp('pack', k, [], [w + 0.12, h + 0.04, d + 0.1]);
}

/** Every prop, built once. */
export function buildRidgeProps(): Record<'car' | 'deadRadio' | 'portableRadio' | 'keycard' | 'battery' | 'pack', PropData> {
  return { car: buildCar(), deadRadio: buildDeadRadio(), portableRadio: buildPortableRadio(), keycard: buildKeycard(), battery: buildBattery(), pack: buildPack() };
}

/** A prop as a three.js group: one mesh per material plus its parts (named), ready for
    addContourHull(). */
export function propToThree(p: PropData): Group {
  const root = kitToThree(p.groups, p.name);
  for (const part of p.parts) root.add(partToThree(part));
  return root;
}
