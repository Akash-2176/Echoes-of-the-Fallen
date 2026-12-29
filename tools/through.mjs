/* Plays Area 1 the way a player does: steering, walking, looking, using, photographing. In three parts, so that they can run at once:
   PART=1 from the menu to the fire, PART=2 from the fire to the power, PART=3 from the power down into Area 2. */
const PART = process.env.PART ?? '1';
export default async (g) => {
  const { page, ev, sleep, shot, walk, look, use, photo, state } = g,
    fail = [],
    ok = (c, t) => {
      console.log(`${c ? 'ok  ' : 'FAIL'} ${t}`);
      if (!c) fail.push(t);
    };
  const end = () => {
    if (g.logs.some((x) => x.startsWith('pageerror') || x.startsWith('error'))) fail.push('errors on the page');
    console.log(fail.length ? `FAILED: ${fail.join('; ')}` : `ALL OK, part ${PART}`);
    if (fail.length) throw new Error('playthrough failed');
  };
  let w, l;
  if (PART === '1') {
    console.log('loaded in', g.bootMs, 'ms');
    await shot('00-menu');
    await g.begin();
    await sleep(800);
    await shot('01-car');
    /* Steers by aiming at a point on the road ahead. */
    const drive = await ev(async () => {
      const { game, input: I } = window.echoes,
        c = game.car,
        { roadX } = await import('/src/world/land.ts');
      const t0 = performance.now();
      let off = 0;
      return new Promise((r) => {
        const f = () => {
          off = Math.max(off, Math.abs(c.x - roadX(c.z)));
          const a = Math.atan2(-(roadX(c.z - 9) - c.x), 9),
            e = Math.atan2(Math.sin(a - c.heading), Math.cos(a - c.heading));
          I.held.delete('left');
          I.held.delete('right');
          if (Math.abs(e) > 0.03) I.held.add(e > 0 ? 'left' : 'right');
          I.held.delete('forward');
          I.held.delete('back');
          if (c.z < 34) {
            if (c.speed > 0.4) I.held.add('back');
          } else if (c.speed < 13) I.held.add('forward');
          if ((c.z < 36 && Math.abs(c.speed) < 0.5) || performance.now() - t0 > 60000) {
            I.held.clear();
            r({ z: c.z, off, s: (performance.now() - t0) / 1000 });
            return;
          }
          requestAnimationFrame(f);
        };
        f();
      });
    });
    ok(
      drive.z < 36 && drive.off < 4.4,
      `drove up the road in ${drive.s.toFixed(0)} s, at most ${drive.off.toFixed(1)} m from the middle`,
    );
    await shot('02-parked');
    await page.keyboard.press('KeyE');
    await sleep(2200);
    ok((await state()).arrived, 'got out of the car');
    await shot('03-carpark');
    const [dx, wx] = await ev(() => [window.echoes.level.doorMid.x, window.echoes.level.wall.root.position.x]);
    w = await walk(dx, 3.6);
    ok(w.d < 0.8, `walked round the tree to the hut (${w.d} m left)`);
    await use('door');
    await sleep(900);
    await shot('04-hut-door');
    w = await walk(dx - 0.4, 0.7, { straight: true, ms: 6000 });
    ok(w.d < 0.8, 'went in');
    await walk(7.7, 0.75, { straight: true, ms: 1500 });
    await use('note');
    await sleep(1500);
    await shot('05-note');
    await use('camera');
    await sleep(500);
    ok((await state()).camera, 'took the camera');
    await look(wx, 1.3, -2);
    await sleep(300);
    await shot('06-false-wall');
    l = await photo('07-finder-wall');
    ok(l === 'wall', `the finder marks the wall (${l})`);
    await sleep(1100);
    await shot('08-wall-going');
    await sleep(1500);
    await walk(wx, -0.6, { straight: true, ms: 4000 });
    w = await walk(wx, -4.5, { straight: true, ms: 7000 });
    ok(w.z < -3.5, 'walked out where the wall was');
    await walk(6, -18.2);
    await look(6, 0.4, -24);
    await sleep(400);
    await shot('09-gap');
    l = await photo('10-finder-bridge');
    ok(l === 'bridge', `the finder marks the bridge (${l})`);
    await sleep(500);
    await shot('11-bridge');
    ok((await state()).walker === 'coming', 'the Walker heard it');
    await sleep(3500);
    await ev(() => {
      const { game: g } = window.echoes,
        p = g.player;
      p.yaw = Math.atan2(-(g.walker.x - p.pos.x), -(g.walker.z - p.pos.z));
      p.pitch = -0.03;
    });
    await sleep(300);
    await shot('12-eye-sees-nothing');
    await page.keyboard.down('KeyQ');
    await sleep(900);
    await shot('13-finder-sees-it');
    await page.keyboard.up('KeyQ');
    await sleep(500);
    w = await walk(7.6, -31, { run: true });
    ok(w.mode === 'walk' && w.d < 0.9, 'ran over the bridge to the fire');
    await sleep(600);
    ok(await ev(() => window.echoes.game.haven?.name === 'fire'), 'the fire is a safe place');
    await look(3, 1.2, -38);
    await sleep(400);
    await shot('14-fire');
    return end();
  }
  if (PART === '2') {
    await g.from({ arrived: true, camera: true, note: true, wall: true, bridge: true, film: 4, x: 7.6, z: -31 });
    await sleep(800);
    await page
      .waitForFunction(() => window.echoes.game.walker.state === 'away', { timeout: 45000 })
      .catch(() => fail.push('the Walker never left'));
    w = await walk(-14, -33.2);
    ok(w.d < 1, `reached the shed (${JSON.stringify(w)})`);
    await walk(-14, -33, { straight: true, ms: 2000 });
    await walk(-13.9, -35.2, { straight: true, ms: 3000 });
    await walk(-12.9, -36.3, { straight: true, ms: 3000 });
    await use('box');
    ok((await state()).box, 'opened the fuse box');
    await sleep(500);
    await shot('15-shed');
    await walk(-13.9, -35.2, { straight: true, ms: 3000 });
    await walk(-14, -32.8, { straight: true, ms: 3000 });
    w = await walk(17, -46.2);
    ok(w.d < 1, `reached the clearing (${JSON.stringify(w)})`);
    await look(23.5, 1.2, -49.5);
    await sleep(300);
    await shot('16-figures');
    l = await photo('17-finder-man');
    ok(l === 'man', `the finder marks the frozen man (${l})`);
    await sleep(2300);
    await walk(22.2, -48.6, { near: 0.4 });
    await use('fuse');
    ok((await state()).fuse, 'took the fuse');
    await shot('18-man');
    /* It may well catch her on the way back or in the shed. Then she wakes at the fire, and goes again from the frozen man. */
    let falls = 0;
    for (; falls < 4 && !(await state()).placed; falls++) {
      if (falls) {
        console.log('     caught on the way back; once more');
        await g.from({
          arrived: true,
          camera: true,
          note: true,
          wall: true,
          bridge: true,
          box: true,
          man: true,
          fuse: true,
          film: 4,
          x: 22.2,
          z: -48.6,
        });
        await sleep(500);
      }
      w = await walk(-14, -33.2, { run: true, ms: 30000 });
      if (w.mode !== 'walk') continue;
      await walk(-14, -33, { straight: true, ms: 2000 });
      await walk(-13.9, -35.2, { straight: true, ms: 3000 });
      await walk(-12.9, -36.3, { straight: true, ms: 3000 });
      await use('box');
    }
    ok((await state()).placed, 'put the fuse in');
    const gen = Date.now();
    await use('lever', 0);
    await page.keyboard.down('KeyE');
    await page.waitForFunction(() => window.echoes.game.state.power, { timeout: 8000 }).catch(() => {});
    await page.keyboard.up('KeyE');
    console.log('     lever held for', Date.now() - gen, 'ms');
    ok((await state()).power, 'started the generator');
    await sleep(1200);
    await shot('19-power');
    return end();
  }
  await g.from({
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
    film: 4,
    x: -12.9,
    z: -36.3,
  });
  await sleep(600);
  await page.waitForFunction(() => window.echoes.game.ringing, { timeout: 12000 });
  ok(!(await ev(() => window.echoes.game.tess[0].placed.root.visible)), 'nobody is at the lift before somebody has spoken');
  const call = await use('phone');
  ok((await state()).called, `answered the intercom (${call})`);
  await sleep(400);
  await look(-2, 1.2, -69.4);
  await shot('19b-window');
  await sleep(6000);
  await walk(-13.9, -35.2, { straight: true, ms: 3000 });
  await walk(-14, -32.8, { straight: true, ms: 3000 });
  await walk(-13, -31.5);
  await look(0, 2, -60);
  await sleep(300);
  await shot('20-lamps');
  w = await walk(-1.5, -62, { run: true, ms: 40000 });
  ok((await state()).met || w.d < 1, `followed the lamps (${JSON.stringify(w)})`);
  await walk(0, -64.6);
  await look(0, 1.5, -69);
  await page.waitForFunction(() => window.echoes.game.state.met, { timeout: 9000 }).catch(() => {});
  ok((await state()).two, 'the light went out and there were two');
  ok((await state()).met, 'met the two');
  await shot('21-two');
  await page.keyboard.down('KeyQ');
  await sleep(1000);
  await shot('22-finder-two');
  await page.keyboard.up('KeyQ');
  await sleep(700);
  const real = (await state()).real;
  await ev((r) => {
    const { game: g } = window.echoes,
      p = g.player,
      q = g.tess[r ? 0 : 1].pos;
    p.yaw = Math.atan2(-(q.x - p.pos.x), -(q.z - p.pos.z));
    p.pitch = 0;
  }, real);
  l = await photo('23-finder-false');
  ok(l === 'false', `the finder marks the false one (${l})`);
  await sleep(900);
  await shot('24-unmasked');
  ok((await state()).chosen, 'the real Tess comes along');
  const i = await ev(() => {
    const p = window.echoes.level.lift.at('at_inside');
    return [p.x, p.z];
  });
  await walk(0, i[1] + 3, { straight: true, run: true, ms: 6000 });
  w = await walk(i[0], i[1], { straight: true, run: true, ms: 6000 });
  ok(w.mode === 'lift', `got into the lift (${JSON.stringify(w)})`);
  await ev(() => {
    const p = window.echoes.game.player;
    p.yaw = Math.PI;
  });
  await sleep(900);
  await shot('25-doors');
  await page.waitForFunction(() => window.echoes.game.mode === 'end', { timeout: 25000 });
  await sleep(1500);
  await shot('26-end');
  ok(true, 'reached the end card');
  const down = Date.now();
  ok(
    await page
      .waitForFunction(() => window.echoes.game.swarm && window.echoes.game.mode !== 'menu', { timeout: 40000 })
      .then(
        () => true,
        () => false,
      ),
    `the lift ride ends in Area 2 (after ${Date.now() - down} ms)`,
  );
  await page.waitForFunction(() => window.echoes.game.mode === 'walk', { timeout: 15000 }).catch(() => {});
  await sleep(1500);
  await shot('27-labs');
  ok((await state()).area === 2, 'and it is saved there');
  end();
};
