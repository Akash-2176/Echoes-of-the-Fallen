import type { LoopHandle, Sound } from '../audio/sound';
import type { Level } from '../world/level';
import { smooth } from '../rng';
export interface Around {
  x: number;
  y: number;
  z: number;
  speed: number;
  running: boolean;
  outside: boolean;
  danger: number;
  near: number;
}
/** The sounds of the night. They answer to what happens: animals fall silent when something hunts, snow drops from branches when she runs past or takes a photo. */
export class Ambience {
  private wind: LoopHandle | null = null;
  private storm: LoopHandle | null = null;
  private fires: LoopHandle[] = [];
  private t = { animal: 14, wood: 9, snow: 12, rustle: 0, fence: 6 };
  private quiet = 0;
  private flip = 0;
  /** `wood`: trees and bushes close enough to the paths to matter. */
  constructor(
    private sound: Sound,
    private level: Level,
    private trees: readonly (readonly [number, number])[],
    private bushes: readonly (readonly [number, number])[],
  ) {
    level.weather.onGust = (k) => {
      if (!this.wind) return;
      const W = level.weather,
        l = this.at,
        a = Math.atan2(W.dir.y, W.dir.x) + Math.PI;
      sound.play('wind_gust', {
        pos: [l.x + Math.cos(a) * 14, l.y + 5, l.z + Math.sin(a) * 14],
        gain: (0.35 + 0.65 * k) * (l.outside ? 1 : 0.6),
      });
      if (k > 0.6 && Math.abs(l.z) < 26 && this.t.fence < 0) {
        this.t.fence = 14;
        sound.play('fence', { pos: [l.x < 0 ? -10 : 14, 1.2, 0], gain: 0.7, delay: 0.5 });
      }
    };
  }
  private at: Around = { x: 0, y: 0, z: 0, speed: 0, running: false, outside: true, danger: 0, near: 1e9 };
  start(): void {
    if (this.wind) return;
    this.wind = this.sound.loop('wind_far', { gain: 0 });
    this.storm = this.sound.loop('storm', { gain: 0 });
    const L = this.level,
      s = L.stove.pos,
      b = L.brazier.root.position;
    this.fires = [
      this.sound.loop('hut_stove', { pos: [s.x, s.y, s.z], gain: 0.7 }),
      this.sound.loop('brazier', { pos: [b.x, b.y + 0.8, b.z], gain: 0.8 }),
    ];
    this.t = { animal: 12, wood: 9, snow: 12, rustle: 0, fence: 6 };
  }
  stop(): void {
    this.wind?.stop(1);
    this.storm?.stop(1);
    for (const f of this.fires) f.stop(0.5);
    this.wind = this.storm = null;
    this.fires = [];
  }
  /** A tree near a point lets go of its snow. */
  shed(x: number, z: number, reach = 11, delay = 0): boolean {
    let best: readonly [number, number] | null = null,
      bd = reach;
    for (const t of this.trees) {
      const d = Math.hypot(t[0] - x, t[1] - z) + Math.random() * 5;
      if (d < bd && d > 2) {
        bd = d;
        best = t;
      }
    }
    if (!best) return false;
    const y = this.level.land.height(best[0], best[1]);
    this.sound.play('snow_fall', { pos: [best[0], y + 1.5, best[1]], delay });
    for (let i = 0; i < 26; i++) {
      const a = Math.random() * 6.28,
        r = 0.6 + Math.random() * 1.1;
      this.level.effects.add(
        'powder',
        best[0] + Math.cos(a) * r,
        y + 2.4 + Math.random() * 2.2,
        best[1] + Math.sin(a) * r,
        0,
        -0.6,
        0,
        0.4,
      );
    }
    return true;
  }
  /** A loud thing: a photo, a scream. Birds leave, branches drop their snow. */
  startle(x: number, z: number): void {
    this.shed(x, z, 13, 0.25);
    if (Math.random() < 0.5)
      this.sound.play('raven', { pos: [x + (Math.random() - 0.5) * 50, 14, z - 26], delay: 0.6, gain: 0.9 });
    this.t.animal = Math.max(this.t.animal, 16);
  }
  update(dt: number, p: Around): void {
    this.at = p;
    if (!this.wind) return;
    const W = this.level.weather,
      T = this.t,
      out = p.outside ? 1 : 0.5;
    for (const k of Object.keys(T) as (keyof typeof T)[]) T[k] -= dt;
    this.wind.setGain((0.2 + 0.35 * W.gust) * out * (1 - 0.6 * W.storm), 0.8);
    this.storm!.setGain(smooth(0.04, 0.9, W.storm) * (0.55 + 0.45 * W.gust), 0.5);
    this.storm!.setRate(0.92 + 0.12 * W.gust, 0.8);
    /* Something is out there: every animal within earshot stops. */
    this.quiet = p.near < 34 || p.danger > 0.3 ? 9 : this.quiet - dt;
    const far = (d: number, h: number): [number, number, number] => {
      const a = Math.random() * 6.283;
      return [p.x + Math.cos(a) * d, p.y + h, p.z + Math.sin(a) * d];
    };
    if (T.animal < 0) {
      T.animal = 22 + Math.random() * 34;
      if (this.quiet < 0 && W.storm < 0.25) {
        this.flip++;
        const n = this.flip % 5 === 3 ? 'wolf' : this.flip % 4 === 1 ? 'raven' : 'owl';
        this.sound.play(n, {
          pos: n === 'wolf' ? [-110, 30, p.z - 60] : far(n === 'raven' ? 34 : 30, 9),
          gain: n === 'wolf' ? 1 : 0.85,
        });
      }
    }
    if (T.wood < 0) {
      T.wood = (W.gust > 0.5 || W.storm > 0.4 ? 5 : 15) + Math.random() * 14;
      this.sound.play('trees_creak', { pos: far(13, 4), gain: 0.5 + 0.5 * W.gust });
    }
    if (T.snow < 0) {
      T.snow = (p.running ? 5 : 16) + Math.random() * 14;
      if (p.outside) this.shed(p.x, p.z, p.running ? 7 : 14);
    }
    if (T.rustle < 0 && p.speed > 0.6)
      for (const [x, z] of this.bushes)
        if (Math.hypot(x - p.x, z - p.z) < 1.25) {
          T.rustle = p.running ? 0.45 : 0.8;
          this.sound.play('rustle', { pos: [x, p.y + 0.3, z], gain: p.running ? 1 : 0.6 });
          break;
        }
  }
}
