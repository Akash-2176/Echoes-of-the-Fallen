/* What the straight playthrough does not touch: caught, the wrong Tess, out of film, pause, settings, save and continue. */
export default async (g) => {
  const { from, at, ev, page, sleep, shot, state } = g;
  let bad = 0;
  const ok = (c, t) => {
    console.log(c ? 'ok  ' : 'FAIL', t);
    if (!c) bad++;
  };
  const wait = async (f, ms, ...a) => {
    try {
      await page.waitForFunction(f, { timeout: ms, polling: 100 }, ...a);
      return true;
    } catch {
      return false;
    }
  };
  const base = { arrived: true, camera: true, note: true, wall: true, bridge: true };
  await from({ ...base, x: 4, z: -11 });
  await sleep(400);
  await ev(() => {
    window.echoes.speed = 2;
    const w = window.echoes.game.walker;
    w.hear(4, -11, [-10, -11]);
  });
  ok(await wait(() => window.echoes.game.mode === 'caught', 30000), 'the Walker catches someone who stands still');
  await ev(() => {
    window.echoes.speed = 1;
  });
  await sleep(380);
  await shot('caught');
  ok(await wait(() => window.echoes.game.mode === 'walk', 12000), 'play goes on after being caught');
  let s = await state();
  ok(s.caught === 1 && s.bridge && s.camera, `nothing is lost (caught ${s.caught})`);
  const p = await ev(() => {
    const P = window.echoes.game.player.pos;
    return [P.x, P.z, window.echoes.game.walker.state];
  });
  ok(p[2] === 'away', `back at ${p[0].toFixed(1)}, ${p[1].toFixed(1)}, the Walker is ${p[2]}`);
  await ev(() => {
    window.echoes.speed = 1;
  });
  await sleep(900);
  await shot('caught-back');
  await from({ ...base, box: true, man: true, fuse: true, placed: true, power: true, called: true, two: true, x: 0.6, z: -63 });
  await sleep(900);
  await ev(() => {
    const G = window.echoes.game,
      t = G.things.find((k) => k.id === `tess${1 - G.state.real}`).pos();
    G.player.put(t.x, t.z + 1.7, 0);
  });
  await sleep(500);
  const line = await g.use(`tess${1 - (await state()).real}`);
  ok(/Take her/.test(String(line)), `can take the wrong one (${line})`);
  ok(await wait(() => window.echoes.game.mode === 'caught', 2000), 'the wrong one ends it');
  await sleep(330);
  await shot('wrong');
  ok(await wait(() => window.echoes.game.mode === 'walk', 12000), 'and play goes on');
  s = await state();
  ok(s.power && !s.chosen, 'the power is still on, the choice is open again');
  await from({ ...base, film: 0, rolls: 1, x: 5, z: -11 });
  await sleep(600);
  await g.photo();
  s = await state();
  ok(s.film === 0 && s.photos === 0, 'no photo without film');
  await page.keyboard.press('KeyR');
  await sleep(2600);
  s = await state();
  ok(s.film === 6 && s.rolls === 0, `a new roll goes in (${s.film} photos, ${s.rolls} rolls)`);
  await g.photo();
  await sleep(900);
  ok(await ev(() => document.getElementById('print').classList.contains('on')), 'the photo is shown');
  await page.keyboard.press('KeyJ');
  await sleep(300);
  ok(
    await ev(
      () =>
        window.echoes.isPaused() &&
        document.querySelectorAll('#prints img').length === window.echoes.game.album.prints.length &&
        window.echoes.game.album.prints.length > 0,
    ),
    'the album opens and time stops',
  );
  await page.keyboard.press('Escape');
  await sleep(400);
  ok(!(await ev(() => window.echoes.isPaused())), 'Esc goes back to the game');
  await page.keyboard.press('Escape');
  await sleep(300);
  let paused = await ev(() => window.echoes.isPaused());
  if (!paused) {
    await page.keyboard.press('KeyP');
    await sleep(300);
    paused = await ev(() => window.echoes.isPaused());
  }
  ok(paused, 'pause opens');
  const t0 = await ev(() => window.echoes.game.time);
  await sleep(400);
  ok(t0 === (await ev(() => window.echoes.game.time)), 'time stands still in pause');
  await shot('pause');
  const click = (id) =>
    ev((id) => {
      const b = [...document.querySelectorAll('button')].find((k) => k.id === id || k.dataset.do === id || k.dataset.act === id);
      b?.click();
      return !!b;
    }, id);
  ok(await click('pause-settings'), 'settings open');
  await sleep(300);
  await shot('settings');
  await page.reload({ waitUntil: 'load' });
  await page.waitForFunction(() => window.echoes, { timeout: 60000 });
  await sleep(600);
  ok(await ev(() => window.echoes.game.album.prints.length > 0), 'the photos are still there after closing the page');
  ok(await click('continue'), 'continue is offered after closing the page');
  await sleep(900);
  s = await state();
  ok(s.mode === 'walk' && s.bridge && s.film === 5, `continues where it was saved (${s.goal})`);
  await shot('continued');
  console.log(bad ? `${bad} FAILED` : 'ALL OK, more');
};
