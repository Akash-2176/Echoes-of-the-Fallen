/* Looks from many spots with the unseen rooms hidden and with everything shown; both pictures must be the same.  node tools/holes.mjs <3, 4 or 5>   Pairs that differ go to .scratch/holes. */
import { writeFileSync } from 'node:fs';
import { launch, sleep } from './play.mjs';
import { stub } from './stub.mjs';
const n = Number(process.argv[2]),
  api = await launch({ out: '.scratch/holes', port: 5600 + n, width: 640, height: 360 }),
  { ev } = api;
try {
  await stub(api);
  await ev(async (n) => {
    const { enterArea } = await import('/src/game/state.ts'),
      s = enterArea(n, null);
    if (n === 5) s.echo.plain = false;
    await window.echoes.play(true, s);
  }, n);
  await sleep(1200);
  for (const open of [false, true]) {
    const r = await ev(
      async (open, n) => {
        const m = await import('/tools/holes-lib.ts');
        return m.run(open, 1.5, 14000);
      },
      open,
      n,
    );
    for (const [id, a, b] of r.keep) {
      writeFileSync(`.scratch/holes/${n}${open ? 'o' : 'c'}-${id}-a.png`, Buffer.from(a, 'base64'));
      writeFileSync(`.scratch/holes/${n}${open ? 'o' : 'c'}-${id}-b.png`, Buffer.from(b, 'base64'));
    }
    delete r.keep;
    console.log(n, open ? 'doors open ' : 'doors as is', JSON.stringify(r).replace(/\],\[/g, ']\n  ['));
  }
} catch (e) {
  console.error(e);
} finally {
  await api.close();
}
process.exit(0);
