import * as THREE from 'three';
import { clamp, damp, smooth } from '../rng';
/** The night's weather: light snowfall, gusts, and every few minutes a storm that rolls in, whites everything out and passes. The moon travels all the while. */
export class Weather {
  /** 0 calm, 1 the height of a storm */
  storm = 0;
  /** strength of the present gust, 0 to 1 */
  gust = 0;
  /** snow lying on roofs, branches and rocks, 0 to 1 */
  cover = 0.42;
  /** metres of snow per second */
  fall = 0.0002;
  /** direction the wind blows towards */
  readonly dir = new THREE.Vector2(0.94, 0.34);
  readonly moon = new THREE.Vector3();
  time = 0;
  private next = 1e9;
  private left = 0;
  private gustT = 0;
  private gustTo = 0;
  private turn = 0;
  onStorm: (on: boolean) => void = () => {};
  onGust: (k: number) => void = () => {};
  constructor() {
    this.moveMoon();
  }
  /** The first storm comes this many seconds from now. */
  plan(sec: number): void {
    this.next = sec;
  }
  calm(): void {
    this.left = 0;
    this.storm = 0;
    this.next = 1e9;
    this.gustTo = 0;
  }
  begin(sec = 38): void {
    if (this.left > 0) return;
    this.left = sec;
    this.next = 1e9;
    this.turn = (this.turn + 2.4) % 6.28;
    this.onStorm(true);
  }
  get storming(): boolean {
    return this.left > 0;
  }
  private moveMoon(): void {
    const a = -0.89 + (this.time / 1500) * 1.15,
      e = 0.66 + 0.16 * Math.sin((this.time / 1500) * 2.4);
    this.moon.set(Math.sin(a) * Math.cos(e), Math.sin(e), Math.cos(a) * Math.cos(e));
  }
  /** Moonlight left after the clouds. */
  get moonlight(): number {
    return 1 - 0.72 * smooth(0.1, 0.8, this.storm);
  }
  update(dt: number): void {
    this.time += dt;
    this.moveMoon();
    if (this.left > 0) {
      if ((this.left -= dt) <= 0) {
        this.next = 150 + 80 * Math.abs(Math.sin(this.time));
        this.onStorm(false);
      }
    } else if ((this.next -= dt) <= 0) this.begin();
    this.storm = damp(this.storm, this.left > 0 ? 1 : 0, this.left > 0 ? 0.3 : 0.22, dt);
    if (this.storm < 0.002 && this.left <= 0) this.storm = 0;
    if ((this.gustT -= dt) < 0) {
      const on = this.gustTo < 0.2;
      this.gustTo = on ? 0.55 + 0.45 * Math.random() : 0.05;
      this.gustT = on ? 1.6 + Math.random() * 1.8 : (this.storm > 0.3 ? 1.2 : 8) + Math.random() * (this.storm > 0.3 ? 2 : 10);
      if (on) this.onGust(this.gustTo);
    }
    this.gust = damp(this.gust, this.gustTo, 1.3, dt);
    const a = 0.35 + 0.3 * Math.sin(this.time * 0.05) + this.turn * smooth(0, 0.4, this.storm);
    this.dir.set(Math.cos(a), Math.sin(a));
    this.fall = 0.00022 + 0.0042 * this.storm * this.storm;
    this.cover = clamp(this.cover + (this.fall * 3.2 - (this.cover - 0.38) * 0.0016) * dt, 0, 1);
  }
  /** Metres per second at head height. */
  get wind(): number {
    return 0.5 + this.gust * 2.8 + this.storm * (5.5 + 4.5 * this.gust);
  }
}
