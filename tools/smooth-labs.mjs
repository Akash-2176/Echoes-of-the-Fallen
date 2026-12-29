/* How fast the Labs run: turns all the way round in every room, with the power off and on, and during an attack. Frame times in ms: middle, slowest 1 %, worst. */
export default async (g) => {
  const { ev, sleep } = g;
  let bad = 0;
  const start = (labs) =>
    ev((labs) => {
      const e = window.echoes;
      localStorage.setItem(
        'echoes.save.1',
        JSON.stringify({
          area: 2,
          arrived: true,
          camera: true,
          taught: ['roll', 'haven', 'haven2'],
          film: 6,
          rolls: 1,
          real: 0,
          photos: 0,
          caught: 0,
          seconds: 0,
          x: -0.4,
          z: -2,
          yaw: 0,
          labs: { told: true, log1: true, log2: true, log3: true, chair: 2, ...labs },
        }),
      );
      return e.play(true);
    }, labs);
  const run = async (n, x, z, o = {}) => {
    const r = await ev(
      async (x, z, o) => {
        const e = window.echoes,
          G = e.game,
          p = G.player,
          t = [];
        if (!o.attack) G.swarm.clear();
        p.put(x, z, 0);
        if (o.attack) {
          for (let k = 0; k < 3; k++) G.swarm.put(k, k);
          G.swarm.onCatch = () => {};
          G.swarm.rage({ x, y: 0, z, noise: 1, yaw: 0 });
        }
        await new Promise((r) => setTimeout(r, 250));
        e.stats.ms = e.stats.frames = 0;
        let last = performance.now();
        const t0 = last;
        await new Promise((done) => {
          const f = (now) => {
            t.push(now - last);
            last = now;
            if (!o.attack) p.yaw = ((now - t0) / 2600) * 6.283;
            if (now - t0 > 2600) done();
            else requestAnimationFrame(f);
          };
          requestAnimationFrame(f);
        });
        t.shift();
        t.sort((a, b) => a - b);
        return {
          mid: t[t.length >> 1],
          slow: t[Math.floor(t.length * 0.99)],
          worst: t.at(-1),
          cpu: e.stats.ms / e.stats.frames,
          calls: e.pic.renderer.info.render.calls,
        };
      },
      x,
      z,
      o,
    );
    console.log(
      n.padEnd(22),
      Object.entries(r)
        .map(([k, v]) => `${k} ${v.toFixed(1)}`)
        .join('  '),
    );
    if (r.mid > 16.8 || r.worst > 70) bad++;
  };
  const rooms = {
    hall: [0, -3],
    night: [-4, -4.6],
    power: [3.8, -11],
    prep: [-6, -14.7],
    sleep: [6, -19],
    cross: [0, -28.5],
    office: [-9, -32],
    store: [9, -33],
    contain: [1, -35],
  };
  await start({ power: false });
  await sleep(800);
  for (const n of ['hall', 'prep', 'sleep']) await run(`${n}, red light`, ...rooms[n]);
  await start({
    power: true,
    on: 4,
    names: true,
    tape: true,
    hook: true,
    key: true,
    open: true,
    doors: ['night', 'power', 'prep_b', 'sleep_a', 'office', 'store'],
  });
  await sleep(800);
  for (const [n, p] of Object.entries(rooms)) await run(n, ...p);
  await run('three Molds attack', 0, -3, { attack: true });
  console.log(bad ? `${bad} places are too slow` : 'ALL OK, the Labs run smoothly');
  if (bad) throw new Error('too slow');
};
