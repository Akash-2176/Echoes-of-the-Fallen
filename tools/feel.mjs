/* The points of the first playtest: pointing is exact, the canal is a trap, the Walker comes back after the light, the storm fills the prints. PART=1 or 2. */
export default async (g) => {
  const { from, at, ev, page, sleep, shot, state } = g;
  let bad = 0;
  const ok = (c, t) => {
    console.log(c ? 'ok  ' : 'FAIL', t);
    if (!c) bad++;
  };
  const base = { arrived: true, camera: true, note: true, wall: true, bridge: true };
  const wait = async (f, ms, ...a) => {
    try {
      await page.waitForFunction(f, { timeout: ms, polling: 80 }, ...a);
      return true;
    } catch {
      return false;
    }
  };
  if (process.env.PART !== '2') {
    /* Every thing: how far beside it can one look and still get the words? */
    await from({ ...base, wall: false, bridge: false, x: 7.7, z: 0.7 });
    await sleep(500);
    const r = await ev(async () => {
      const THREE = await import('/node_modules/three/build/three.module.js');
      const G = window.echoes.game,
        V = window.echoes.view,
        keep = [V.position.clone(), V.quaternion.clone()],
        out = [];
      for (const t of G.things) {
        const c = t.pos(),
          root = t.at[0].obj;
        if (/tess/.test(t.id)) continue;
        let eye = null;
        for (const far of [1.4, 1.0, 1.9])
          for (let k = 0; k < 24 && !eye; k++)
            for (const up of [0.15, 0.45, 0.02]) {
              const e = new THREE.Vector3(
                c.x + Math.sin((k / 24) * 6.283) * far,
                c.y + up,
                c.z + Math.cos((k / 24) * 6.283) * far,
              );
              V.position.copy(e);
              V.lookAt(c);
              if (G.aim(t) >= 0) {
                eye = e;
                break;
              }
            }
        if (!eye) {
          out.push([t.id, 'never']);
          continue;
        }
        const R = new THREE.Raycaster();
        R.layers.enableAll();
        let worst = 0;
        const look = V.quaternion.clone();
        for (let k = 0; k < 16; k++) {
          const a = (k / 16) * 6.283;
          let aim = 0,
            real = 0;
          for (let d = 0; d < 0.9; d += 0.006) {
            V.quaternion
              .copy(look)
              .multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.sin(a) * d, Math.cos(a) * d, 0, 'YXZ')));
            if (G.aim(t) >= 0) aim = d;
            R.set(V.position, new THREE.Vector3(0, 0, -1).applyQuaternion(V.quaternion));
            if (
              R.intersectObjects(
                t.at.map((q) => q.obj),
                true,
              ).length
            )
              real = d;
          }
          worst = Math.max(worst, (aim - real) * eye.distanceTo(c));
        }
        out.push([t.id, +(worst * 100).toFixed(1)]);
        void root;
      }
      V.position.copy(keep[0]);
      V.quaternion.copy(keep[1]);
      return out;
    });
    console.log('words still shown this many cm beside the thing:', JSON.stringify(r));
    ok(
      r.every((x) => x[1] !== 'never'),
      'everything can be pointed at',
    );
    ok(
      r.every((x) => typeof x[1] === 'number' && x[1] < (x[0] === 'phone' ? 28 : x[0] === 'door' ? 16 : 9)),
      'nothing answers when one looks past it',
    );
    /* The canal. */
    await from({ ...base, x: 14, z: -17 });
    await sleep(300);
    await ev(() => {
      const G = window.echoes.game;
      G.player.yaw = 0;
      window.echoes.input.held.add('forward');
    });
    ok(await wait(() => window.echoes.game.player.trapped, 6000), 'she can fall in');
    const t0 = Date.now();
    ok(
      await wait(() => ['rim', 'leap', 'pit'].includes(window.echoes.game.walker.state), 12000),
      `it hears the fall and comes (${((Date.now() - t0) / 1000).toFixed(1)} s)`,
    );
    ok(
      await wait(() => window.echoes.game.mode === 'caught', 14000),
      `and gets her down there (${((Date.now() - t0) / 1000).toFixed(1)} s)`,
    );
    await ev(() => window.echoes.input.held.clear());
    ok(await wait(() => window.echoes.game.mode === 'walk', 12000), 'play goes on');
    ok(!(await ev(() => window.echoes.game.player.trapped)), 'outside the canal');
  } else {
    /* Into the light, out again: it must care about her every time. */
    await from({ ...base, x: 7.6, z: -31 });
    await sleep(400);
    for (let n = 1; n <= 2; n++) {
      await ev(() => {
        const G = window.echoes.game,
          W = G.walker;
        G.player.put(7.6, -31, 0);
        W.vanish();
        W.hear(7.6, -31, [-6, -44]);
      });
      ok(
        await wait(
          () => window.echoes.game.walker.state !== 'away' && window.echoes.game.walker.dist(window.echoes.game.player.pos) < 14,
          20000,
        ),
        `${n}: it comes to the fire`,
      );
      await ev(() => {
        const G = window.echoes.game;
        G.walker.last = { x: 7.6, z: -31, vx: 0, vz: 0 };
        G.walker.aware = 1;
        G.walker.state = 'chase';
        G.walker.repath = 0;
      });
      ok(await wait(() => ['wait', 'lurk'].includes(window.echoes.game.walker.state), 15000), `${n}: the light holds it off`);
      if (n === 2)
        ok(
          await wait(() => ['lurk', 'leave', 'search'].includes(window.echoes.game.walker.state), 25000),
          '2: it gives up and walks away',
        );
      await sleep(600);
      const st = await ev(() => window.echoes.game.walker.state);
      console.log('   at the light it is:', st);
      await ev(() => {
        const G = window.echoes.game,
          W = G.walker,
          p = G.player;
        const a = Math.atan2(W.x - 9.5, W.z + 31.5);
        p.put(9.5 + Math.sin(a) * 8.5, -31.5 + Math.cos(a) * 8.5, 0);
        window.__near = W.dist(p.pos);
      });
      const t = Date.now();
      const got = await wait(
        () => ['chase', 'notice', 'stalk'].includes(window.echoes.game.walker.state) || window.echoes.game.mode === 'caught',
        4000,
      );
      ok(
        got,
        `${n}: out of the light it hunts her again after ${((Date.now() - t) / 1000).toFixed(1)} s (${await ev(() => window.echoes.game.walker.state)}, ${await ev(() => window.__near.toFixed(1))} m)`,
      );
      await wait(() => window.echoes.game.mode === 'walk', 9000);
    }
    /* Walking right beside one that is on its way out. */
    await from({ ...base, x: 0, z: -40 });
    await sleep(300);
    await ev(() => {
      const G = window.echoes.game,
        W = G.walker;
      W.hear(0, -40, [-3, -44]);
    });
    await wait(() => window.echoes.game.walker.state !== 'away', 5000);
    await ev(() => {
      const W = window.echoes.game.walker;
      W.go?.();
    });
    await ev(() => {
      const G = window.echoes.game;
      window.__s = [G.walker.state];
    });
    ok(
      await wait(() => {
        const G = window.echoes.game;
        if (G.mode === 'walk' && G.walker.state === 'leave') {
          G.player.pos.x = G.walker.x + 2;
          G.player.pos.z = G.walker.z + 1;
        }
        return ['chase', 'notice'].includes(G.walker.state) || G.mode === 'caught';
      }, 9000),
      'one that is leaving turns on her when she walks beside it',
    );
    await wait(() => window.echoes.game.mode === 'walk', 9000);
    /* The storm. */
    await from({ ...base, x: 0, z: -40 });
    await ev(() => {
      window.echoes.game.walker.enabled = false;
      window.echoes.game.walker.vanish();
      window.echoes.level.drifts.tread(0, -40, 0.34, 0.45);
    });
    const a = await ev(() => {
      const L = window.echoes.level;
      L.weather.begin(30);
      return [L.drifts.depth, L.drifts.trodden(0, -40)];
    });
    await sleep(8000);
    await shot('storm');
    const b = await ev(() => {
      const L = window.echoes.level;
      return [L.drifts.depth, L.drifts.trodden(0, -40), L.weather.storm, L.sight];
    });
    console.log('   snow depth, print before and in the storm:', JSON.stringify(a.concat(b).map((v) => +v.toFixed(3))));
    ok(b[0] > a[0] && b[1] < a[1] && b[2] > 0.5, 'the storm piles up snow and covers prints');
  }
  const errs = g.logs.filter((x) => /^(pageerror|error)/.test(x));
  ok(!errs.length, 'no errors on the page');
  console.log(bad ? `${bad} FAILED` : 'ALL OK, feel');
  if (bad) throw new Error('failed');
};
