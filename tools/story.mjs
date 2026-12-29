/* Does the story of Areas 3 to 5 go on to its end? Nobody walks here: every step is set off once, in order.
   node tools/story.mjs 3|4|5 [ending: burn stay leave carry] [port] */
import { launch, sleep } from './play.mjs';
import { stub } from './stub.mjs';
const [, , area = '3', kind = 'burn', port = `54${area}0`] = process.argv,
  api = await launch({ out: '.scratch/story', port: Number(port), width: 640, height: 360 }),
  { ev } = api;
let bad = 0;
const T0 = Date.now(),
  ok = (v, t) => {
    console.log(`${((Date.now() - T0) / 1000).toFixed(0)}s`.padStart(4), v ? '  ok  ' : '  NO  ', t);
    if (!v) bad++;
    return v;
  },
  till = async (f, ms, ...a) => {
    const t = Date.now();
    while (Date.now() - t < ms) {
      if (await ev(f, ...a)) return true;
      await sleep(60);
    }
    return false;
  };
const use = (id) =>
    ev((id) => {
      const g = window.echoes.game,
        t = g.things.find((k) => k.id === id);
      g.ui.hush();
      const l = t.label();
      if (l === null) return `no label on ${id}`;
      t.use();
      return l;
    }, id),
  hit = (id) =>
    ev((id) => {
      const s = window.echoes.game.subjects.find((k) => k.id === id);
      if (!s.on()) return `${id} is not there`;
      s.hit();
      return s.text;
    }, id),
  put = (x, z, tx = 0, tz = 0) =>
    ev(
      (x, z, tx, tz) => {
        const p = window.echoes.game.player;
        p.put(x, z, Math.atan2(-(tx - x), -(tz - z)));
      },
      x,
      z,
      tx,
      tz,
    ),
  S = (k) => ev((k) => window.echoes.game.state[k], k);
const hush = () => ev(() => window.echoes.ui.hush()),
  mode = (m) => window.echoes.game.mode === m,
  log = (...a) => console.log('      ', ...a);
setTimeout(() => {
  console.log('  NO   the time is up', api.logs.slice(0, 4).join(' '));
  void api.close().finally(() => process.exit(1));
  setTimeout(() => process.exit(1), 4000);
}, 100000).unref();
try {
  const lacks = await stub(api);
  await ev(async (n) => {
    const { enterArea } = await import('/src/game/state.ts');
    localStorage.setItem(
      'echoes.story.1',
      JSON.stringify({ reached: 5, real: 0, cell: 'release', drawings: 3, father: 'hand', conduit: 'break', endings: [] }),
    );
    window.echoes.speed = 7;
    await window.echoes.play(true, enterArea(n, null));
  }, Number(area));
  const go = async (more = {}) => {
    await ev(
      async (n, st) => {
        const { enterArea } = await import('/src/game/state.ts'),
          s = enterArea(n, null);
        Object.assign(s.wards, st);
        s.x = 0;
        s.z = st.carl ? -39 : -3;
        await window.echoes.play(true, s);
      },
      3,
      { met: true, keys: true, tess: true, ...more },
    );
    await sleep(400);
  };
  if (area === '3' && !['2', '3'].includes(process.env.PART)) {
    ok(await till(() => window.echoes.game.mode === 'walk', 9000), 'the ride ends, Tess is gone');
    await sleep(300);
    log(await hit('echo0'));
    await sleep(600);
    ok((await S('wards')).met, 'the false Tess is burned');
    await ev(() => {
      window.echoes.game.haunt.enabled = false;
    });
    log(await use('keys'));
    await hush();
    log(await use('book'));
    const real = (await S('wards')).real,
      wrong = (real + 1) % 3;
    await put(-12.6, -13.7 - 3.6 * wrong, -14.1, -13.7 - 3.6 * wrong);
    await sleep(300);
    log(await use(`cell_${wrong + 1}`));
    await sleep(900);
    log(await use(`cell_${wrong + 1}`));
    ok(
      await till(
        (w) => window.echoes.game.haunt.all[1].state === 'stand' && window.echoes.game.state.wards.opened.includes(w),
        5000,
        wrong,
      ),
      'a wrong cell lets something out',
    );
    await ev(() => window.echoes.game.haunt.clear());
    if (await ev(() => window.echoes.game.mode !== 'walk')) {
      log('caught');
      await till(() => window.echoes.game.mode === 'walk', 6000);
    }
    await put(-12.6, -13.7 - 3.6 * real, -14.1, -13.7 - 3.6 * real);
    await sleep(200);
    log(await use(`cell_${real + 1}`));
    await sleep(700);
    log(await use(`cell_${real + 1}`));
    ok(await till(() => window.echoes.game.state.wards.tess, 5000), 'the right cell frees Tess');
    await put(-9, -8.6, 0, -8);
    ok(await till(() => window.echoes.game.carried, 22000), 'Tess walks to her lantern and takes it');
  } else if (area === '3') {
    if (process.env.PART === '3') {
      await go({ carl: true, code: true, father: 'hand' });
      await sleep(900);
    } else {
      await go();
      log(await use('file3'));
      await sleep(500);
      log(await hit('file7'));
      await sleep(300);
      log(await use('file7'));
      log(await hit('brick'));
      await sleep(300);
      log(await use('file12'));
      await sleep(300);
      ok(await ev(() => window.echoes.game.level.father.root.visible), 'the father sits in the chapel');
      await put(0, -31.5, 0, -24);
      await sleep(2500);
      await put(0, -26.6, 0, -24.4);
      ok(
        await till(() => {
          if (window.echoes.ui.busy) window.echoes.ui.skip();
          return window.echoes.game.called === 2;
        }, 12000),
        'he has spoken',
      );
      await hush();
      log(await use('hand'));
      ok((await S('wards')).father === 'hand', 'she takes his hand');
      await sleep(2200);
      await put(0.95, -34.8, 0.95, -36);
      await sleep(200);
      for (const k of [1, 2, 3, 4, 7, 3, 1, 2]) {
        log(await use(`key_${k}`));
        await sleep(180);
      }
      ok(await till(() => window.echoes.game.state.wards.code, 2000), '7312 opens the leather door');
      await sleep(500);
      await ev(() => window.echoes.game.haunt.clear());
      await put(0, -40, 1.4, -43.4);
      log(await use('pump'));
      ok(
        await till(() => {
          if (window.echoes.ui.busy) window.echoes.ui.skip();
          return window.echoes.game.state.wards.lead;
        }, 20000),
        'Carl wakes, and they start back',
      );
    }
    /* She stays beside Tess all the way. */ await ev(() => {
      const h = window.echoes;
      h.follow = setInterval(() => {
        const g = h.game;
        if (g.constructor.name !== 'Ward' || g.mode !== 'walk') return;
        const t = g.tess.pos,
          p = g.player;
        if (t.z > -0.5) {
          p.pos.x = -0.2;
          p.pos.z = 1.1;
        } else {
          p.pos.x = t.x + 1;
          p.pos.z = t.z - 0.8;
          g.level.solids.push(p.pos, 0.3, 0.3, 1.7);
        }
        if (h.ui.busy) h.ui.skip();
      }, 50);
    });
    ok(await till(() => window.echoes.game.mode === 'lift', 26000), 'all three reach the lift');
    log(
      await ev(() => {
        const g = window.echoes.game,
          f = (m) =>
            m.pos
              .toArray()
              .map((v) => +v.toFixed(1))
              .join(' ');
        return `Tess ${f(g.tess)} way ${g.tess.way.length}, Carl ${f(g.carl)} way ${g.carl.way.length}, mode ${g.mode}, light ${g.dim}, speeds ${g.mateSpeed(g.tess)} ${g.mateSpeed(g.carl)} v ${g.tess.v} ${g.carl.v}, player ${g.player.pos
          .toArray()
          .map((v) => +v.toFixed(1))
          .join(' ')}, frames ${window.echoes.stats.frames}`;
      }),
    );
    ok(
      await till(() => window.echoes.game.floor?.heart && window.echoes.game.mode !== 'menu', 40000),
      'Area 4 follows by itself',
    );
  } else if (area === '4') {
    ok(await till(() => window.echoes.game.mode === 'walk', 9000), 'the lift opens');
    await ev(() => {
      window.echoes.game.crowd.update = () => undefined;
    });
    await sleep(3500);
    await put(-6.6, -2.4, -7.6, -5);
    ok(
      await till(() => {
        if (window.echoes.ui.busy) window.echoes.ui.skip();
        return window.echoes.game.state.core.told;
      }, 15000),
      'Tess explains the valves',
    );
    await hush();
    await sleep(200);
    log(await use('lever'));
    await sleep(900);
    log(await use('chart'));
    log(await use('diary'));
    log(await hit('brick'));
    await hush();
    for (const [p, v] of [
      ['red', 4],
      ['blue', 2],
      ['yellow', 5],
    ]) {
      await ev(
        async (p, v) => {
          const g = window.echoes.game,
            t = g.things.find((k) => k.id === `valve_${p}`);
          g.holding(t, 0.01, true);
          while (Math.round(g.turnK[p]) !== v) g.holding(t, 0.05, false);
          g.let(t);
        },
        p,
        v,
      );
    }
    const c = await S('core');
    ok(c.red === 4 && c.blue === 2 && c.yellow === 5, 'the valves stay on 4, 2 and 5');
    await sleep(900);
    log(await use('lever'));
    ok(await till(() => window.echoes.game.state.core.bridge, 3000), 'the bridge comes down');
    await sleep(1200);
    await sleep(1000);
    await put(0, -16.2, 0, -19);
    await sleep(200);
    await put(-1.6, -18.4, 0, -19.4);
    ok(
      await till(() => {
        if (window.echoes.ui.busy) window.echoes.ui.skip();
        return window.echoes.game.spoke === 2;
      }, 12000),
      'Vorne has spoken',
    );
    await hush();
    await sleep(900);
    await till(() => window.echoes.game.carl.there, 6000);
    log(await use('carl'));
    ok(
      await till(() => window.echoes.game.floor?.archivist && window.echoes.game.mode !== 'menu', 40000),
      'Area 5 follows by itself',
    );
    ok((await ev(() => JSON.parse(localStorage.getItem('echoes.story.1')).conduit)) === 'carl', 'the choice is remembered');
  } else {
    await sleep(800);
    await put(0, 1.5, 0, 0);
    for (let r = 0; r < 5; r++) {
      await hush();
      log(await use('door_in'));
      await put(0.9, -14, 0, -18);
      await sleep(150);
      if (r === 1) {
        await put(15.7, -19.5, 14, -19.5);
        await use('door_out');
        ok(await till(() => window.echoes.game.player.pos.z > 0, 6000), 'without the photo she comes back to the start');
        ok((await S('echo')).round === 1, 'and the round repeats');
        await sleep(500);
        await use('door_in');
      }
      log(await hit(`wrong${r}`));
      await use('door_out');
      await sleep(150);
      await put(15.7, -19.5, 14, -19.5);
      ok(await till((r) => window.echoes.game.state.echo.round === r + 1, 6000, r), `round ${r + 1} is over`);
      await sleep(500);
    }
    await hush();
    log(await use('door_in'));
    ok(await till(() => window.echoes.game.state.echo.plain && window.echoes.game.mode === 'walk', 6000), 'the white');
    await sleep(900);
    await put(0, -73.5, 0, -90);
    await till(() => {
      window.echoes.ui.hush();
      return window.echoes.game.state.taught.includes('once:accuse');
    }, 4000);
    await hush();
    const lies = (await S('echo')).untrue,
      all = ['cell', 'father', 'conduit', 'tess'];
    ok(lies.length === 2 && lies[0] !== lies[1], `the lies: ${lies}`);
    for (const id of all) {
      await hush();
      await ev((id) => {
        const g = window.echoes.game,
          m = g.floor.scenes.find((s) => s.id === id).mid;
        const x = m.x * 0.62,
          z = m.z + 2.2;
        g.player.put(x, z, Math.atan2(-(m.x - x), -(m.z - z)));
      }, id);
      ok(await till((id) => window.echoes.game.state.taught.includes(`once:tell_${id}`), 3000, id), `he tells about: ${id}`);
    }
    const truth = all.find((k) => !lies.includes(k));
    await hush();
    log(await hit(`scene_${truth}`));
    await sleep(300);
    ok(await ev(() => window.echoes.game.A.mode === 'rise'), 'a photo of the truth makes him rise');
    await put(1.3, -62.2, 0, -90);
    for (const id of lies) {
      await hush();
      log(await hit(`scene_${id}`));
      await sleep(1500);
    }
    ok(await till(() => window.echoes.game.floor.vorne.root.visible, 9000), 'an old man is left');
    await put(1.2, -87, 1.4, -91);
    ok(
      await till(() => {
        if (window.echoes.ui.busy) window.echoes.ui.skip();
        return window.echoes.game.saidAll;
      }, 15000),
      'he has spoken',
    );
    await sleep(300);
    await hush();
    log(await use({ leave: 'gate' }[kind] ?? kind));
    ok(
      await till(() => window.echoes.game.mode === 'end' && document.getElementById('card').classList.contains('on'), 12000),
      'the end',
    );
    log((await ev(() => document.getElementById('card').innerText)).replace(/\n+/g, ' | '));
    await sleep(1200);
    await api.shot(`end-${kind}`);
    ok(await till(() => document.getElementById('menu').classList.contains('on'), 15000), 'back to the menu');
  }
  console.log(await lacks());
} catch (e) {
  console.error(e);
  bad++;
} finally {
  console.log(api.logs.length ? `PAGE: ${[...new Set(api.logs)].slice(0, 10).join('\n')}` : 'no page errors');
  await api.close();
}
console.log(bad ? `${bad} PROBLEMS` : 'ALL OK');
process.exit(bad ? 1 : 0);
