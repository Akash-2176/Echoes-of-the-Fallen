/* Does the car shake against the view? Steps the real game at 60, 90 and 144 frames a second and measures the seat-to-eye gap. Also times real frames in five places. */
export default async (g) => {
  await g.begin();
  await g.sleep(300);
  const r = await g.ev(() => {
    const { game: G, input: I, view: V } = window.echoes,
      out = {};
    for (const hz of [60, 90, 144]) {
      let lo = 1e9,
        hi = 0;
      G.car.z = 280;
      I.held.add('forward');
      for (let i = 0; i < hz * 4; i++) {
        I.moveY = 1;
        I.moveX = Math.sin(i / hz);
        G.update(1 / hz);
        const d = V.position.distanceTo(G.car.model.at('at_eye'));
        lo = Math.min(lo, d);
        hi = Math.max(hi, d);
      }
      out[hz] = { speed: +G.car.speed.toFixed(1), swingMm: +((hi - lo) * 1000).toFixed(4) };
    }
    I.held.clear();
    return out;
  });
  console.log('car against view:', JSON.stringify(r));
  if (Object.values(r).some((x) => x.swingMm > 0.5)) throw new Error('the car shakes');
  const base = {
    arrived: true,
    camera: true,
    note: true,
    wall: true,
    bridge: true,
    box: true,
    man: true,
    fuse: true,
    placed: true,
    power: true,
  };
  const spots = {
    road: null,
    carpark: [0, 21, 8, 1, 0],
    yard: [6, -12, -5, 1, -40],
    fire: [9, -28, -8, 1, -45],
    lamps: [-10, -33, 0, 2, -72],
    lift: [0, -60, 0, 2, -72],
  };
  for (const [n, p] of Object.entries(spots)) {
    if (p) {
      await g.from({ ...base, x: p[0], z: p[1] });
      await g.at(...p);
    } else {
      await g.begin();
    }
    await g.sleep(700);
    const m = await g.ev(async () => {
      const e = window.echoes,
        S = e.stats,
        t = [];
      let last = performance.now();
      S.ms = S.frames = 0;
      await new Promise((r) => {
        const f = (n) => {
          t.push(n - last);
          last = n;
          if (t.length > 170) r();
          else requestAnimationFrame(f);
        };
        requestAnimationFrame(f);
      });
      t.shift();
      t.sort((a, b) => a - b);
      const i = e.pic.renderer.info.render;
      return {
        median: +t[85].toFixed(1),
        p95: +t[161].toFixed(1),
        cpu: +(S.ms / S.frames).toFixed(2),
        scale: e.pic.pixelScale,
        calls: i.calls,
        tris: Math.round(i.triangles / 1000),
      };
    });
    console.log(n.padEnd(8), JSON.stringify(m));
  }
};
