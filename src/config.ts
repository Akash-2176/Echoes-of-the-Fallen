/** Every number that shapes how the game plays. Metres, seconds, radians. */
export const PLAYER = {
  eye: 1.62, radius: 0.3, height: 1.72, step: 0.45, gravity: 16,
  walk: 2.5, run: 4.9, tired: 3.0, finderWalk: 1.3, sneak: 1.25, sneakEye: 0.5, accel: 11,
  staminaS: 6, recoverS: 5, strideWalk: 0.74, strideRun: 1.15, maxSlope: 1.05,
  bobM: 0.022, fov: 64, finderFov: 42,
};
export const CAR = {
  start: [0, 286] as const, accel: 5.2, brake: 9, reverse: 3, topSpeed: 17, drag: 0.22, wheelbase: 2.7,
  steerMax: 0.5, steerSpeed: 2.4, steerReturn: 3.2, grip: 5.5, bankAt: 3.9, bankWall: 5.4, stopZ: 18.5, exitZ: 46,
};
export const CAMERA = { shots: 6, rolls: 2, loadS: 2.1, raiseS: 0.45, cooldownS: 1.1, range: 26, frame: 0.72, freezeS: 5 };
export const WALKER = {
  walk: 1.9, run: 4.35, arriveS: 2.2, spawnMin: 24, spawnMax: 42, seeRun: 19, seeWalk: 12, seeStill: 7, seeTorch: 7, feel: 3.2,
  noticeS: 0.9, searchS: 16, waitS: 15, leaveS: 12, catchM: 1.15, edgeM: 0.9, strideWalk: 0.8, strideRun: 1.7,
};
/** Places, in game coordinates (see ART.md, Map). */
export const PLACE = {
  gate: [0, 0], hut: [8, 0], stream: -24, bridge: [6, -24], brazier: [9.5, -31.5], shed: [-14, -36], clearing: [18, -46], lift: [0, -72], pine: [-2.4, 13], sign: [8.5, 58],
} as const;
export const FIGURES: readonly (readonly [number, number])[] = [[13.5, -43.5], [17, -48.5], [21.5, -44], [23.5, -49.5], [18.6, -53]];
export const TRUE_FIGURE = 3;
export const LAMPS: readonly (readonly [number, number])[] = [[-9.5, -31], [-7, -42], [-1.5, -49.5], [-3.6, -57.5], [3.6, -63], [-3.4, -5], [3.2, -14]];
export const LAMP_RADIUS = 5.2;
