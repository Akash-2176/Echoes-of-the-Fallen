/* Plays Area 2 the way a player does. In five parts that can run at once:
   PART=1 from the menu to the first Mold, PART=2 the logs and the breakers, PART=3 the office and the key, PART=4 the sealed door, the cell and the end card (CELL=release, purge or walk), PART=5 the Molds: one that is left alone, one that hunts, being caught, saving. */
const PART = process.env.PART ?? '1',
  CELL = process.env.CELL ?? 'release';
export default async (g) => {
  const { page, ev, sleep, shot, walk, look, use, photo, state, to } = g,
    fail = [],
    t0 = Date.now(),
    ok = (c, t) => {
      console.log(`${c ? 'ok  ' : 'FAIL'} ${String(Math.round((Date.now() - t0) / 1000)).padStart(3)}s ${t}`);
      if (!c) fail.push(t);
    },
    name = (n) => shot(`L${PART}-${n}`);
  const end = () => {
    if (g.logs.some((x) => x.startsWith('pageerror') || x.startsWith('error'))) fail.push('errors on the page');
    console.log(
      fail.length
        ? `FAILED: ${fail.join('; ')}`
        : `ALL OK in ${Math.round((Date.now() - t0) / 1000)} s, Area 2 part ${PART}${PART === '4' ? ` (${CELL})` : ''}`,
    );
    if (fail.length) throw new Error('Area 2 playthrough failed');
  };
  const labs = async () => (await state()).labs,
    till = (f, ms = 15000, ...a) =>
      page.waitForFunction(f, { timeout: ms }, ...a).then(
        () => true,
        () => false,
      ),
    quiet = () =>
      ev(() => {
        const e = window.echoes,
          u = e.game.swarm.update;
        e.game.swarm.quietly ??= u;
        e.game.swarm.update = () => {};
      });
  const go = async (id, o) => {
      const w = await to(id, o);
      if (w.d > 0.8) {
        ok(false, `reached ${id} (${JSON.stringify(w)})`);
        await name(`stuck-${id}`);
      }
      return w;
    },
    open = async (id) => {
      await go(`door_${id}`);
      const p = await use(`door_${id}`);
      await sleep(900);
      ok(await ev((d) => window.echoes.level.doors.get(d).to === 1, id), `opened the door ${id} (${p})`);
    };
  const speed = (v) =>
      ev((v) => {
        window.echoes.speed = v;
      }, v),
    talk = async () => {
      await speed(3);
      await till(() => !window.echoes.game.ui.busy, 20000);
      await speed(1);
    };
  const from = (labs, o = {}) =>
    ev(
      (s) => {
        const e = window.echoes;
        localStorage.setItem('echoes.save.1', JSON.stringify(s));
        return e.play(true);
      },
      {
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
        ...o,
        labs: { told: true, log1: true, chair: 2, ...labs },
      },
    );
  if (PART === '1') {
    await ev(() => localStorage.setItem('echoes.story.1', JSON.stringify({ reached: 2, real: 0 })));
    const t = Date.now();
    await ev(() => document.getElementById('area2').click());
    ok(
      await till(() => window.echoes.game.swarm && window.echoes.game.mode === 'lift', 40000),
      `Area 2 starts from the menu (${Date.now() - t} ms)`,
    );
    await sleep(1500);
    await name('00-lift');
    ok(await till(() => window.echoes.game.mode === 'walk', 9000), 'the lift doors open');
    await sleep(2500);
    await name('01-doors');
    await speed(3);
    ok(await till(() => window.echoes.game.state.labs.told, 40000), 'Tess says what has to be done');
    await speed(1);
    await name('02-tess');
    await quiet();
    await open('night');
    await go('log1');
    await look(
      ...(await ev(() =>
        window.echoes.game.things
          .find((k) => k.id === 'log1')
          .pos()
          .toArray(),
      )),
    );
    await sleep(300);
    await name('03-log1');
    const p = await use('log1');
    ok((await labs()).log1, `read the first log (${p})`);
    await sleep(1800);
    ok((await labs()).chair === 1, 'a chair is standing in the hall');
    await talk();
    const f = (await go('film_night')) && (await use('film_night'));
    ok((await state()).rolls > 0, `took film (${f})`);
    await ev(() => {
      delete window.echoes.game.swarm.update;
    });
    await walk(-0.3, -5.6);
    await look(0.75, 0.6, -9.6);
    await sleep(1500);
    await name('04-chair');
    ok(await till(() => window.echoes.game.state.taught.includes('once:chair'), 5000), 'she sees the chair');
    await walk(0, -6.4, { straight: true, ms: 3000 });
    await look(0.75, 0.6, -9.6);
    await talk();
    await sleep(600);
    await name('05-breathes');
    let l = await photo('06-finder-chair');
    ok(l === 'mold0', `the finder marks it (${l})`);
    await sleep(300);
    await name('07-unmasked');
    await sleep(900);
    await name('08-unmasked');
    ok((await labs()).chair === 2, 'the photo shows what it is');
    return end();
  }
  if (PART === '2') {
    let l;
    await from({ doors: ['night'] });
    await quiet();
    await ev(() => window.echoes.game.swarm.clear());
    await sleep(500);
    await open('prep_b');
    await go('log2');
    await use('log2');
    ok((await labs()).log2, 'read the second log');
    await name('09-log2');
    await open('sleep_a');
    await go('log3');
    await use('log3');
    ok((await labs()).log3, 'read the third log');
    await name('10-log3');
    await open('power');
    await walk(4.35, -11);
    await look(5.8, 1.45, -11);
    await sleep(400);
    await name('11-panel');
    await talk();
    l = await photo('12-finder-panel');
    ok(l === 'names', `the finder reads the old names (${l})`);
    await sleep(1800);
    await name('13-names');
    ok((await labs()).names, 'the paint is gone');
    const lever = async (k) => {
      await walk(4.9, -11 + (await ev((k) => window.echoes.game.things.find((t) => t.id === `lever_${k}`).pos().z + 11, k)), {
        near: 0.3,
        ms: 3000,
      });
      return use(`lever_${k}`);
    };
    console.log('     ', await lever(0));
    ok(
      await till(() => window.echoes.game.state.labs.on === 0 && window.echoes.game.quake > 0.3, 3000),
      'the wrong breaker throws them all off',
    );
    await name('14-trip');
    await sleep(2500);
    for (const k of [1, 3, 0, 2]) {
      console.log('     ', await lever(k));
      await sleep(500);
    }
    ok((await labs()).on === 4, 'all four are on');
    await name('15-on');
    await walk(3.4, -11, { straight: true });
    await sleep(1600);
    ok(await till(() => window.echoes.game.state.labs.power, 9000), 'the power is on');
    await walk(0, -10.6);
    await look(0, 1.5, -25);
    await sleep(500);
    await name('16-light');
    return end();
  }
  if (PART === '3') {
    await from({ log2: true, log3: true, names: true, on: 4, power: true, doors: ['night', 'power', 'prep_b', 'sleep_a'] });
    await quiet();
    await ev(() => window.echoes.game.swarm.clear());
    await sleep(600);
    await go('sealed');
    let p = await use('sealed');
    ok(!(await labs()).open, `the sealed door wants a key (${p})`);
    await talk();
    await name('00-sealed');
    await open('office');
    await go('recorder');
    await name('01-recorder');
    await use('recorder');
    ok((await labs()).tape, 'played the tape');
    await sleep(2500);
    await name('02-tape');
    await talk();
    const h = await ev(() => {
      const L = window.echoes.level,
        h = L.hook.root,
        p = h.position,
        r = h.rotation.y;
      return [p.x + Math.sin(r) * 1.3, p.z + Math.cos(r) * 1.3, p.x, p.y, p.z];
    });
    await walk(h[0], h[1]);
    await look(h[2], h[3], h[4]);
    await sleep(400);
    await name('03-hook');
    let l = await photo('04-finder-hook');
    ok(l === 'hook', `the finder sees the key (${l})`);
    await sleep(1500);
    await name('05-key');
    p = await use('key');
    ok((await labs()).key, `took the key (${p})`);
    for (const [i, x, z, tx, ty, tz] of [
      [0, 9.6, -20.6, 12.2, 1.62, -19.4],
      [1, -11.2, -18, -12.7, 1.35, -17.1],
    ]) {
      await ev((x, z) => window.echoes.game.player.put(x, z, 0), x, z);
      await look(tx, ty, tz);
      await sleep(900);
      if (!i) await name('06-wall');
      l = await photo(`07-finder-art${i}`);
      ok(l === `art${i}` && (await labs()).art[i], `the finder sees a drawing, and the photo keeps it (${l})`);
      await sleep(1500);
      await name(`08-art${i}`);
    }
    return end();
  }
  if (PART === '4') {
    await from(
      {
        log2: true,
        log3: true,
        names: true,
        on: 4,
        power: true,
        tape: true,
        hook: true,
        key: true,
        doors: ['night', 'power', 'prep_b', 'sleep_a', 'office'],
      },
      { x: -1, z: -26 },
    );
    await quiet();
    await ev(() => window.echoes.game.swarm.clear());
    await sleep(600);
    let p, l;
    await go('sealed');
    p = await use('sealed');
    ok(await till(() => window.echoes.game.state.labs.open, 9000), `the sealed door opens (${p})`);
    await name('06-open');
    await sleep(2500);
    await name('07-tess-walks');
    await walk(-2.4, -35.2, { ms: 30000 });
    await look(-2.4, 1.4, -38);
    await sleep(500);
    await name('08-cell');
    await page.keyboard.down('KeyQ');
    await sleep(1600);
    await name('09-finder-echo');
    await page.keyboard.up('KeyQ');
    await sleep(500);
    l = await photo('10-finder-echo2');
    ok(l === 'echo', `the finder marks the one in the cell (${l})`);
    ok(
      await ev(() => {
        let n = 0;
        window.echoes.level.echo.root.traverse((o) => {
          if (o.isMesh && o.layers.mask & 3 && o.visible) n++;
        });
        return window.echoes.game.state.labs.figure && n > 0;
      }),
      'the photo makes her real',
    );
    await name('10-real');
    ok(await till(() => window.echoes.game.state.labs.seen, 12000), 'they have met');
    await sleep(1500);
    await name('11-voice');
    await talk();
    await sleep(1500);
    await talk();
    if (CELL !== 'walk') {
      const id = CELL === 'release' ? 'wheel' : 'purge';
      await go(id);
      await look(
        ...(await ev(
          (id) =>
            window.echoes.game.things
              .find((k) => k.id === id)
              .pos()
              .toArray(),
          id,
        )),
      );
      await sleep(300);
      console.log('     ', await ev(() => document.getElementById('prompt').textContent));
      await page.keyboard.down('KeyE');
      await sleep(1200);
      await name('12-hold');
      ok(await till((c) => window.echoes.game.state.labs.choice === c, 5000, CELL), `chose: ${CELL}`);
      await page.keyboard.up('KeyE');
      await sleep(1700);
      await name('13-after');
      await sleep(1500);
      await name('14-after');
      await talk();
    }
    await ev(() => window.echoes.game.swarm.clear());
    await walk(0, -43.2);
    await look(0, 1.4, -47);
    await sleep(700);
    await name('15-lift');
    ok(await ev(() => window.echoes.game.gates[1] > 0.8), 'the service lift is open');
    const w = await walk(0.2, -45.7, { straight: true, ms: 5000 });
    ok(w.mode === 'lift', `went in (${JSON.stringify(w)})`);
    ok(await ev((c) => window.echoes.game.state.labs.choice === c, CELL), `the game remembers: ${CELL}`);
    await ev(() => {
      window.echoes.game.player.yaw = Math.PI;
    });
    await sleep(1500);
    await name('16-down');
    ok(await till(() => window.echoes.game.mode === 'end', 30000), 'the end of Area 2');
    await sleep(1500);
    await name('17-end');
    ok(
      await ev(() => JSON.parse(localStorage.getItem('echoes.story.1')).reached === 3 && !localStorage.getItem('echoes.save.1')),
      'the story is saved',
    );
    ok(await till(() => document.getElementById('menu').classList.contains('on'), 15000), 'back in the menu');
    await sleep(800);
    await name('18-menu');
    return end();
  }
  /* The Molds. */
  await from({ power: false, chair: 2, log2: true, doors: ['prep_b'] }, { x: 0, z: -12 });
  await quiet();
  await ev(() => {
    const s = window.echoes.game.swarm;
    s.clear();
    delete s.update;
  });
  await sleep(400);
  const put = (spot, x, z, away) =>
      ev(
        async (spot, x, z, away) => {
          const { SPOTS } = await import('/src/game/mold.ts'),
            e = window.echoes,
            g = e.game,
            m = g.swarm.put(0, spot),
            p = g.player,
            s = SPOTS[spot];
          p.put(x, z, Math.atan2(-(s.x - x), -(s.z - z)) + (away ? Math.PI : 0));
          return [m.x, m.z];
        },
        spot,
        x,
        z,
        away,
      ),
    m0 = () =>
      ev(() => {
        const g = window.echoes.game,
          m = g.swarm.molds[0],
          p = g.player.pos;
        return {
          s: m.state,
          d: +Math.hypot(m.x - p.x, m.z - p.z).toFixed(2),
          x: +m.x.toFixed(2),
          z: +m.z.toFixed(2),
          mode: g.mode,
        };
      });
  const free = await ev(async () => {
    const { SPOTS } = await import('/src/game/mold.ts'),
      { game: g, level: L } = window.echoes,
      bad = [];
    for (const d of L.doors.values()) d.shut.on = false;
    L.sealedLeaf.on = false;
    g.paths.rebuild();
    SPOTS.forEach((s, i) => {
      const near = L.solids.near(s.x, s.z).filter((b) => {
        if (!b.on || b.tag === 'thin' || b.y0 > 1) return false;
        const x = s.x - b.x,
          z = s.z - b.z;
        return Math.abs(x * b.c - z * b.s) < b.hx + 0.16 && Math.abs(x * b.s + z * b.c) < b.hz + 0.16;
      });
      if (near.length) bad.push(`spot ${i} stands in ${near[0].tag}`);
      if (!g.paths.find(0, -8, s.x, s.z)) bad.push(`no way to spot ${i}`);
    });
    for (const t of g.things) {
      const q = t.pos(),
        w = g.paths.find(0, -8, q.x, q.z),
        e = w?.at(-1);
      if (!e || Math.hypot(e[0] - q.x, e[1] - q.z) > t.reach) bad.push(`${t.id} cannot be reached`);
    }
    for (const d of L.doors.values()) d.shut.on = !d.to;
    L.sealedLeaf.on = true;
    g.paths.rebuild();
    return bad;
  });
  ok(!free.length, `every hiding place is free and everything can be reached ${free.join(', ')}`);
  await put(3, 0, -11);
  await sleep(4000);
  let m = await m0();
  ok(m.s === 'still', `while she looks at it, it does not move (${JSON.stringify(m)})`);
  await put(3, 0, -11, true);
  const a = await m0();
  await page.keyboard.press('Space');
  await ev(() => {
    const g = window.echoes.game;
    g.swarm.hear(g.player.pos.x, g.player.pos.z);
  });
  await sleep(3500);
  m = await m0();
  ok(m.d < a.d - 0.4 || m.mode === 'caught', `behind her back it comes closer (${a.d} m, then ${m.d} m, ${m.s})`);
  await ev(() => {
    const g = window.echoes.game,
      p = g.player,
      q = g.swarm.molds[0];
    p.yaw = Math.atan2(-(q.x - p.pos.x), -(q.z - p.pos.z));
  });
  await sleep(250);
  await name('01-closer');
  await ev(() => {
    const g = window.echoes.game;
    g.swarm.clear();
  });
  await put(1, 0, -6.6);
  await sleep(100);
  ok(
    await till(
      () => ['wake', 'leap', 'chase'].includes(window.echoes.game.swarm.molds[0].state) || window.echoes.game.mode === 'caught',
      9000,
    ),
    'who comes too near wakes it',
  );
  await speed(0.12);
  for (let i = 0; i < 5; i++) {
    await name(`02-wake${i}`);
    await sleep(500);
  }
  await speed(1);
  ok(await till(() => window.echoes.game.mode === 'caught', 14000), 'it catches her when she stands still');
  await speed(0.12);
  for (let i = 0; i < 6; i++) {
    await name(`03-grab${i}`);
    await sleep(550);
  }
  await speed(1);
  ok(await till(() => window.echoes.game.mode === 'walk', 14000), 'she wakes up again');
  const s = await state();
  ok(s.labs.log2 && s.labs.chair === 2 && s.caught === 1, 'and nothing that she did is lost');
  await name('04-again');
  await ev(() => {
    const g = window.echoes.game;
    g.swarm.clear();
  });
  await put(3, 0, -13.4);
  await ev(() => {
    const g = window.echoes.game;
    g.swarm.hear(g.player.pos.x, g.player.pos.z);
  });
  await till(() => window.echoes.game.swarm.molds[0].active, 6000);
  const r = await walk(-0.6, -0.4, { run: true, ms: 9000 });
  m = await m0();
  ok(r.mode === 'walk', `running to Tess's lantern saves her (${JSON.stringify(m)})`);
  await sleep(3500);
  m = await m0();
  ok(m.mode === 'walk' && m.d > 1.2, `it does not come into the light (${JSON.stringify(m)})`);
  await name('05-light');
  /* Save and continue. */ await ev(() => window.echoes.game.keep?.());
  const s0 = await state();
  await page.reload();
  await page.waitForFunction(() => window.echoes, { timeout: 40000 });
  await ev(() => document.getElementById('continue').click());
  ok(await till(() => window.echoes.game.swarm && window.echoes.game.mode === 'walk', 40000), 'Continue goes back to Area 2');
  const s1 = await state();
  ok(JSON.stringify(s0.labs) === JSON.stringify(s1.labs), 'with everything as it was');
  await sleep(1500);
  await name('06-continue');
  return end();
};
