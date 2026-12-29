import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/courier-prime/400.css';
import './ui/style.css';
import * as THREE from 'three';
import { Sound } from './audio/sound';
import { Gate } from './game/game';
import { Heart } from './game/core';
import { Last } from './game/echo';
import { Deep } from './game/labs';
import type { Play } from './game/play';
import { enterArea, enterLabs, loadState, loadStory, saveState, type State } from './game/state';
import { Ward } from './game/wards';
import { Input } from './input';
import { Picture } from './render/picture';
import { build, choose, fingers, TIER } from './render/tier';
import { readSettings, Screen } from './ui/screen';
import { Touch } from './ui/touch';
import type { Floor } from './world/floor';
import { Labs } from './world/labs';
import { Level } from './world/level';
import { CORE, ECHO, LABS, Models, WARDS, type ModelName } from './world/models';

type Below = Deep | Ward | Heart | Last;
type Num = 2 | 3 | 4 | 5;
/** The areas under the ground: their files, what the loading screen says, and what is built from them. */
const FILES: Record<Num, readonly ModelName[]> = { 2: LABS, 3: WARDS, 4: CORE, 5: ECHO },
  SAYS: Record<Num, string> = { 2: 'Going down', 3: 'Going down to the Wards', 4: 'Going down to the Core', 5: 'Remembering' };
const numOf = (g: Play): 1 | Num =>
  g instanceof Deep ? 2 : g instanceof Ward ? 3 : g instanceof Heart ? 4 : g instanceof Last ? 5 : 1;

async function start(): Promise<void> {
  const settings = readSettings(),
    can = choose();
  if (!can) throw new Error('this browser cannot draw in 3D (it needs WebGL 2). Please try a newer browser');
  const best = settings.quality === 'auto' ? can : settings.quality;
  build(best);
  document.body.dataset['level'] = best;
  performance.mark('chosen');
  const canvas = document.getElementById('view') as HTMLCanvasElement,
    sound = new Sound(),
    ui = new Screen(sound, settings, best),
    input = new Input(canvas),
    models = new Models(),
    view = new THREE.PerspectiveCamera(64, 1, 0.05, 1400);
  let a = 0,
    b = 0;
  const show = (): void => ui.loading(a * 0.6 + b * 0.25, 'Loading');
  await Promise.all([
    models.load((f) => {
      a = f;
      show();
    }),
    sound.load((f) => {
      b = f;
      show();
    }),
  ]);
  performance.mark('files');
  ui.loading(0.88, 'Laying the snow');
  await new Promise((r) => setTimeout(r, 30));
  const level = new Level(models),
    pic = new Picture(canvas, level.scene, view);
  performance.mark('level');
  level.reflect(pic.renderer);
  const gate = new Gate(level, view, pic, sound, input, ui);
  let game: Play = gate;
  const apply = (): void => {
    const s = ui.settings;
    sound.setVolume('master', s.master);
    sound.setVolume('music', s.music);
    sound.setVolume('letters', s.letters);
    pic.setQuality(s.quality === 'auto' ? TIER.name : s.quality);
  };
  ui.onSettings = apply;
  apply();
  performance.mark('game');
  ui.loading(0.94, 'Preparing the picture');
  gate.update(0.016);
  await pic.first();
  await ui.warm();
  performance.mark('menu');
  ui.loading(1, 'Ready');
  /* The rest of the first area is prepared while the player reads the menu, and finished when the game starts. */
  let rested = false;
  const later = new Promise<void>((r) => setTimeout(r, 400)).then(() => pic.programs()).catch(() => undefined),
    finish = async (): Promise<void> => {
      if (rested) return;
      ui.loading(0.9, 'Preparing the picture');
      ui.show('loading');
      await later;
      await rest();
      busy = true;
      try {
        await pic.warm();
        pic.snap();
        gate.finder.drop();
        rested = true;
      } finally {
        busy = false;
      }
      performance.mark('warm');
    };
  /* Each area below is fetched and built the first time it is needed, while the picture is black. */
  const below = new Map<Num, Promise<Below>>();
  let busy = false;
  const rest = (): Promise<void> => new Promise((r) => setTimeout(r, 30));
  const raise = async (n: Num, tell: (f: number) => void): Promise<Below> => {
    let m = 0,
      s = 0;
    const say = (): void => tell(m * 0.6 + s * 0.2);
    await Promise.all([
      models.more(FILES[n], (f) => {
        m = f;
        say();
      }),
      sound.loadLate((f) => {
        s = f;
        say();
      }, n),
    ]);
    await rest();
    let g: Below;
    if (n === 2) {
      const place = new Labs(models);
      await rest();
      place.reflect(pic.renderer);
      g = new Deep(place, view, pic, sound, input, ui, gate.album);
    } else {
      g = new { 3: Ward, 4: Heart, 5: Last }[n](models, view, pic, sound, input, ui, gate.album);
      await rest();
      g.level.reflect(pic.renderer);
    }
    g.onEnd = menu;
    if (n < 5) (g as Deep | Ward | Heart).onNext = (st) => follow(g, (n + 1) as Num, st);
    tell(0.88);
    await rest();
    busy = true;
    const was = game,
      card = document.getElementById('card')!,
      words = card.classList.contains('on') ? card.innerHTML : null;
    g.level.enter();
    pic.show(g.level.scene);
    g.restore(n === 2 ? enterLabs(null) : enterArea(n, null));
    g.update(0.016);
    await pic.warm();
    pic.snap();
    g.finder.drop();
    g.toMenu();
    const back = was === gate ? level : (was as Below).level;
    back.enter();
    pic.show(back.scene);
    if (words !== null) ui.card(words);
    busy = false;
    tell(1);
    return g;
  };
  const labs = (n: Num = 2, tell: (f: number) => void = () => undefined): Promise<Below> => {
    let p = below.get(n);
    if (!p) {
      p = raise(n, tell).catch((e: unknown) => {
        below.delete(n);
        busy = false;
        throw e;
      });
      below.set(n, p);
    }
    return p;
  };
  const swap = (g: Play): void => {
    game = hooks.game = g;
    const n = numOf(g),
      p = n === 1 ? level : (g as Below).level;
    hooks.level = p;
    p.enter();
    pic.show(p.scene);
    sound.setTheme((['gate', 'labs', 'wards', 'core', 'echo'] as const)[n - 1]!);
  };
  /* The way down: the card at the end of an area stays until the next one is ready, but at least long enough to read. */
  const follow = (from: Play, n: Num, st: State): void => {
    const t0 = performance.now(),
      next = n === 2 ? st : enterArea(n, st);
    saveState(next);
    void labs(n)
      .then(async (g) => {
        await new Promise((r) => setTimeout(r, Math.max(0, 7000 - (performance.now() - t0) / hooks.speed)));
        if (game !== from || from.mode !== 'end') return;
        if (from === gate) gate.leave();
        else from.toMenu();
        ui.card(null);
        ui.fade(1, 0);
        swap(g);
        g.begin(next);
      })
      .catch(lost);
  };
  let paused = true,
    inGame = false;
  const menu = (): void => {
    inGame = false;
    paused = false;
    input.unlock();
    if (game !== gate) {
      game.toMenu();
      swap(gate);
    }
    gate.toMenu();
    ui.enable('continue', !!loadState());
    for (const n of [2, 3, 4, 5]) ui.enable(`area${n}`, loadStory().reached >= n);
    ui.show('menu');
  };
  /* A later area could not be brought: back to the menu, where "Continue" tries again. */
  const lost = (e: unknown): void => {
    console.error(e);
    ui.fade(1, 0);
    menu();
    ui.card('<h2>The connection was lost</h2><p>Your game is saved. Tap here, then choose Continue to try again.</p>', true);
    const away = (): void => {
      ui.card(null);
      removeEventListener('pointerdown', away);
      removeEventListener('keydown', away);
    };
    addEventListener('pointerdown', away);
    addEventListener('keydown', away);
  };
  const play = async (cont: boolean, from?: State): Promise<void> => {
    if (busy) return;
    void settle();
    const s = from ?? (cont ? loadState() : null);
    await sound.resume();
    await input.lock();
    if (s && s.area > 1) {
      const n = s.area as Num,
        t = SAYS[n];
      ui.loading(0, t);
      ui.show('loading');
      const g = await labs(n, (f) => ui.loading(f, t));
      if (game !== gate) game.toMenu();
      else gate.leave();
      swap(g);
    } else {
      if (game !== gate) swap(gate);
      await finish();
    }
    inGame = true;
    paused = false;
    ui.show(null);
    game.begin(s);
    canvas.focus();
  };
  gate.onDown = (st) => follow(gate, 2, st);
  const pause = (): void => {
      if (!inGame || paused) return;
      paused = true;
      input.unlock();
      ui.show('pause');
      void sound.suspend();
    },
    resume = async (): Promise<void> => {
      void settle();
      await input.lock();
      await sound.resume();
      paused = false;
      ui.show(null);
    };
  ui.on('new', () => void play(false).catch(lost));
  ui.on('continue', () => void play(true).catch(lost));
  for (const n of [2, 3, 4, 5] as const)
    ui.on(`area${n}`, () => {
      const s = n === 2 ? enterLabs(null) : enterArea(n, null);
      saveState(s);
      void play(true, s).catch(lost);
    });
  ui.on('resume', () => void resume());
  ui.on('retry', () => {
    game.retry();
    void resume();
  });
  ui.on('quit', () => {
    void sound.resume();
    menu();
  });
  ui.on('open-settings', () => {
    ui.buildSettings(() => ui.show('menu'));
    ui.show('settings');
  });
  ui.on('pause-settings', () => {
    ui.buildSettings(() => ui.show('pause'));
    ui.show('settings');
  });
  const album = (from: 'menu' | 'pause' | null): void => {
    if (!from) {
      paused = true;
      input.unlock();
      void sound.suspend();
    }
    ui.album(game.album, () => {
      if (from) ui.show(from);
      else void resume();
    });
    ui.show('album');
  };
  ui.on('open-album', () => album('menu'));
  ui.on('pause-album', () => album('pause'));
  let albumOpen = false;
  const flip = (): void => {
    albumOpen = document.getElementById('album')!.classList.contains('on');
    if (albumOpen) document.getElementById('albumback')!.click();
    else if (inGame && !paused) album(null);
  };
  input.onUnlock = pause;
  /* Fingers: the buttons on the glass, the whole screen, and a screen that stays awake. */
  const touch = new Touch(input, canvas);
  input.touch = touch;
  input.onWay = (w) => document.body.classList.toggle('touch', w === 'touch');
  if (fingers()) input.by('touch');
  let awake: { release(): Promise<void> } | null = null;
  const settle = async (): Promise<void> => {
    if (input.way !== 'touch') return;
    try {
      if (!document.fullscreenElement) await document.documentElement.requestFullscreen({ navigationUI: 'hide' });
      await (screen.orientation as ScreenOrientation & { lock?(o: string): Promise<void> }).lock?.('landscape');
    } catch {
      /* an iPhone knows no full screen for pages, and some browsers do not turn: the game works without */
    }
    try {
      awake ??= await navigator.wakeLock.request('screen');
      (awake as WakeLockSentinel).addEventListener('release', () => (awake = null), { once: true });
    } catch {
      /* not known here */
    }
  };
  pic.onTired = () => {
    if (settings.quality === 'auto') ui.hint('Picture', 'This is hard work for your device. The next start will be lighter.', 7);
  };
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault();
    paused = true;
    void sound.suspend();
    ui.card(
      '<h2>The picture was lost</h2><p>Your device needed the graphics chip for something else. Tap to go on from the last warm light.</p>',
      true,
    );
    addEventListener('pointerdown', () => location.reload(), { once: true });
  });
  canvas.addEventListener('click', () => {
    if (inGame && !paused && input.way !== 'touch' && !input.locked) void input.lock();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause();
  });
  gate.onEnd = menu;
  /* For the checks in tools/: the parts of the running game, and a way to run it faster. */
  const stats = { ms: 0, frames: 0, worst: 0 },
    hooks: {
      game: Play;
      level: Level | Labs | Floor;
      gate: Gate;
      pic: Picture;
      view: THREE.PerspectiveCamera;
      input: Input;
      ui: Screen;
      sound: Sound;
      stats: typeof stats;
      speed: number;
      play: typeof play;
      labs: typeof labs;
      isPaused: () => boolean;
    } = { game, level, gate, pic, view, input, ui, sound, stats, speed: 1, play, labs, isPaused: () => paused };
  (window as unknown as { echoes: typeof hooks }).echoes = hooks;
  menu();
  /* Browsers allow sound only after a click or a key: the menu music starts then. */ for (const e of ['pointerdown', 'keydown'])
    addEventListener(
      e,
      () => {
        if (!inGame) void sound.resume();
      },
      { once: true },
    );
  let last = performance.now();
  const ahead = new Set<number>();
  let beenIn = 0;
  const frame = (now: number): void => {
    requestAnimationFrame(frame);
    const raw = (now - last) / 1000;
    last = now;
    if (busy) return;
    const dt = Math.min(0.05, Math.max(0.0001, raw)),
      t0 = performance.now();
    input.poll(dt);
    if (input.take('album')) flip();
    if (input.take('pause')) {
      if (document.getElementById('album')!.classList.contains('on')) flip();
      else if (paused && inGame) void resume();
      else pause();
    }
    if (!paused) game.update(dt * hooks.speed);
    pic.draw(game.time);
    input.endFrame();
    if (input.way === 'touch') {
      const S = game.state;
      touch.update({
        free: inGame && !paused && (game.mode === 'walk' || game.mode === 'drive'),
        driving: game.mode === 'drive',
        camera: S.camera,
        finder: game.finder.raised,
        shots: S.film,
        rolls: S.rolls,
        use: inGame && !paused && ui.asking,
      });
    }
    if (inGame && !paused) {
      const n = numOf(game) + 1;
      beenIn = n > 2 ? beenIn + raw : 0;
      if (n <= 5 && !ahead.has(n) && (n === 2 ? gate.state.called : beenIn > 60)) {
        ahead.add(n);
        beenIn = 0;
        void models.ahead(FILES[n as Num]);
        void sound.loadLate(undefined, n as Num);
      }
    }
    if (inGame && !paused) pic.adapt(raw);
    stats.ms += performance.now() - t0;
    stats.frames++;
    stats.worst = Math.max(stats.worst, raw * 1000);
  };
  requestAnimationFrame(frame);
}
start().catch((e: unknown) => {
  console.error(e);
  const t = document.getElementById('loadtext');
  if (t) t.textContent = `The game could not start: ${e instanceof Error ? e.message : String(e)}`;
});
