import * as THREE from 'three';
/** Plays the clips of an animated model, blending from one to the next. */
export class Actor {
  readonly mixer: THREE.AnimationMixer;
  private actions = new Map<string, THREE.AnimationAction>();
  current = '';
  constructor(
    readonly root: THREE.Object3D,
    clips: readonly THREE.AnimationClip[],
  ) {
    this.mixer = new THREE.AnimationMixer(root);
    for (const c of clips) this.actions.set(c.name, this.mixer.clipAction(c));
  }
  get names(): string[] {
    return [...this.actions.keys()];
  }
  play(name: string, o: { fade?: number; once?: boolean; rate?: number; restart?: boolean } = {}): THREE.AnimationAction {
    const a = this.actions.get(name);
    if (!a) throw new Error(`${this.root.name}: no movement called ${name}`);
    a.timeScale = o.rate ?? 1;
    if (this.current === name && !o.restart) return a;
    const old = this.actions.get(this.current);
    a.reset();
    a.setLoop(o.once ? THREE.LoopOnce : THREE.LoopRepeat, Infinity);
    a.clampWhenFinished = !!o.once;
    a.timeScale = o.rate ?? 1;
    a.play();
    if (old && old !== a) {
      a.crossFadeFrom(old, o.fade ?? 0.25, false);
    }
    this.current = name;
    return a;
  }
  rate(v: number): void {
    const a = this.actions.get(this.current);
    if (a) a.timeScale = v;
  }
  update(dt: number): void {
    this.mixer.update(dt);
  }
}
