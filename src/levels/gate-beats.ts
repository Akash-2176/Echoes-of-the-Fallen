/* Level 1 beats (§13): the order of the Gate, as pure logic over the story bridge.
   The level feeds it what Maren does (positions, objects used, time) and carries out what it
   asks for (speak lines, place Tess, send the first Walker, save, offer the desktop radio,
   end). Story state stays in Ink; this only decides when each stitch runs. */

import { DUSK_TO_NIGHT_S, GATE_BEATS as B, RIDGE_LAYOUT as L } from '../core/tuning';
import type { StoryBridge, StoryLine } from '../story/bridge';

export const VERSION = 1;

export type GateBeat = 'drive' | 'arrived' | 'grounds' | 'tess' | 'ridge' | 'done';

export type BeatAction =
  | { type: 'lines'; lines: StoryLine[] }
  | { type: 'save'; checkpoint: string }
  | { type: 'leaveCar' }
  | { type: 'openJournal' }
  | { type: 'revealKeycard' }
  | { type: 'placeTess' }
  | { type: 'tessOutcome'; outcome: 'help' | 'take' | 'leave' }
  | { type: 'firstWalker' }
  | { type: 'towerRepaired'; tower: number; signalComplete: boolean }
  | { type: 'offerPip' }
  | { type: 'doorLocked' }
  | { type: 'end' };

/** Objects Maren can act on in Level 1. */
export type GateUse =
  | 'car-door' | 'journal' | 'dead-radio' | 'keycard' | 'tess-hand' | 'tess-pack'
  | 'tower-1' | 'tower-2' | 'tower-3' | 'tower-4' | 'pip-radio' | 'door';

export class GateBeats {
  beat: GateBeat = 'drive';
  /** Seconds since the car stopped at the gate: the dusk clock (§6). */
  duskS = 0;
  private radioLifted = false;
  private inHut = false;
  private leftHutWithKeycard = false;
  private tessSpoken = false;
  private warned = false;
  private walkerSent = false;

  constructor(private readonly story: StoryBridge, private readonly act: (a: BeatAction) => void) {}

  private say(path: string, args: Array<number | string | boolean> = []): StoryLine[] {
    const step = this.story.run(path, args);
    if (step.lines.length) this.act({ type: 'lines', lines: step.lines });
    return step.lines;
  }

  /** Level 1 is over (a save from inside the facility): nothing more happens on the Ridge. */
  finish(): void { this.beat = 'done'; this.walkerSent = true; }

  /** The car has stopped short of the gate. */
  arrive(): void {
    if (this.beat !== 'drive') return;
    this.beat = 'arrived';
    this.say('gate.arrive');
    this.act({ type: 'save', checkpoint: 'gate' });
    this.act({ type: 'leaveCar' });
  }

  tick(dt: number, maren: { x: number; z: number }, night: number): void {
    if (this.beat === 'drive' || this.beat === 'done') return;
    this.duskS += dt;
    /* §13 beat 2: at nightfall the first Walker crosses a fence line, far away, once. */
    if (!this.walkerSent && night >= B.firstWalkerAtNight && this.duskS >= DUSK_TO_NIGHT_S * B.firstWalkerAfterFraction) {
      this.walkerSent = true;
      this.act({ type: 'firstWalker' });
    }
    const hut = Math.hypot(maren.x - L.guardHut.x, maren.z - L.guardHut.z);
    const nowInHut = hut < B.hutRadiusM;
    if (nowInHut && !this.inHut) {
      this.say('gate.hut');
      this.act({ type: 'save', checkpoint: 'guard_hut' });
    }
    this.inHut = nowInHut;
    if (this.beat === 'arrived') this.beat = 'grounds';
    /* §13 beat 4: leaving the hut with the keycard, Tess is at the gate. */
    if (this.beat === 'grounds' && this.story.get<boolean>('has_keycard') && hut > B.tessAppearsBeyondHutM && !this.leftHutWithKeycard) {
      this.leftHutWithKeycard = true;
      this.beat = 'tess';
      this.act({ type: 'placeTess' });
    }
    if (this.beat === 'tess') {
      const tess = Math.hypot(maren.x - B.tessAt[0], maren.z - B.tessAt[1]);
      if (!this.tessSpoken && tess < B.tessSpeaksWithinM) {
        this.tessSpoken = true;
        this.say('gate.tess_meet');
      }
      /* Walking away is a choice too: one warning, then it is made. */
      if (this.tessSpoken && !this.warned && tess > B.tessWarnBeyondM) {
        this.warned = true;
        this.say('gate.tess_warn');
      }
      if (this.tessSpoken && tess > B.tessLeaveBeyondM) this.choose('leave');
    }
  }

  use(what: GateUse): void {
    switch (what) {
      case 'car-door':
        break;
      case 'journal':
        if (!this.story.get<boolean>('journal_read')) this.say('gate.journal');
        this.act({ type: 'openJournal' });
        break;
      case 'dead-radio':
        if (this.radioLifted) return;
        this.radioLifted = true;
        this.act({ type: 'revealKeycard' });
        break;
      case 'keycard':
        if (!this.radioLifted || this.story.get<boolean>('has_keycard')) return;
        this.say('gate.keycard');
        break;
      case 'tess-hand':
        if (this.beat === 'tess' && this.tessSpoken) this.choose('help');
        break;
      case 'tess-pack':
        if (this.beat === 'tess' && this.tessSpoken) this.choose('take');
        break;
      case 'tower-1': case 'tower-2': case 'tower-3': case 'tower-4': {
        const n = Number(what.slice(-1));
        if (this.story.get<boolean>(`tower_${n}`)) return;
        this.say('gate.tower', [n]);
        const signalComplete = this.story.get<boolean>('signal_complete');
        this.act({ type: 'towerRepaired', tower: n, signalComplete });
        if (signalComplete && !this.story.get<boolean>('pip_offered')) {
          this.story.run('gate.pip_offer');
          this.act({ type: 'offerPip' });
        }
        break;
      }
      case 'pip-radio':
        break;
      case 'door':
        if (!this.story.get<boolean>('has_keycard') || this.beat === 'tess' || this.beat === 'grounds' || this.beat === 'arrived') {
          this.act({ type: 'doorLocked' });
          return;
        }
        this.say('gate.door');
        this.act({ type: 'save', checkpoint: 'facility_door' });
        this.beat = 'done';
        this.act({ type: 'end' });
        break;
    }
  }

  private choose(option: 'help' | 'take' | 'leave'): void {
    if (this.beat !== 'tess' || !this.story.openChoices().includes(option)) return;
    const step = this.story.choose(option);
    if (step.lines.length) this.act({ type: 'lines', lines: step.lines });
    this.act({ type: 'tessOutcome', outcome: option });
    this.act({ type: 'save', checkpoint: 'tess' });
    this.beat = 'ridge';
  }
}
