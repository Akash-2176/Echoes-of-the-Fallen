/* Level 2, "The Labs" (§13): the dead lift, the breaker room under one red bulb and its puzzle,
   the camera tutorial, the corridor of Flesh Molds, Vorne's personal log, and the containment
   room where the figure at the glass speaks in Maren's own voice. Choice 2 is made at the
   release valve, the walk-away door or the purge lever.

   Pure beat logic over the story bridge, like the Gate's: the facility level feeds it rooms,
   uses and photos, and carries out what it asks for. */

import { LABS_BEATS as LB } from '../core/tuning';
import type { StoryBridge, StoryLine } from '../story/bridge';
import { breakerLogDoc, breakerLogs, HELEN_PAGES, VORNE_LOG, VORNE_PAGE_3 } from '../story/documents-p3';
import type { DocumentSpec } from '../text/documents';

export const VERSION = 1;

export type CellOutcome = 'release' | 'walk' | 'purge';
export type LabsAction =
  | { type: 'lines'; lines: StoryLine[] }
  | { type: 'save'; checkpoint: string }
  | { type: 'doc'; spec: DocumentSpec }
  | { type: 'teach'; lines: string[] }
  | { type: 'handles'; down: boolean[] }
  | { type: 'power' }
  | { type: 'tessRest' }
  | { type: 'cellSpeaks' }
  | { type: 'cellOutcome'; outcome: CellOutcome }
  | { type: 'enterWards' }
  | { type: 'toRidge' }
  | { type: 'badgeGiven' };

export type LabsUse =
  | 'log0' | 'log1' | 'log2' | 'handle0' | 'handle1' | 'handle2' | 'vorneLog'
  | 'page1' | 'page2' | 'page3' | 'page4' | 'page5' | 'vornePage3' | 'lift'
  | 'valve' | 'lever' | 'walk-away' | 'badge-give';

export const CAMERA_TEACH = ['Hold Q or the right mouse button to raise the camera.', 'Press Space or click to take a photograph.'];

export class LabsBeats {
  readonly order: number[];
  private readonly down = [false, false, false];
  private step = 0;
  private logsRead = 0;
  private readonly seen = new Set<string>();
  private spoke = false;

  constructor(private readonly story: StoryBridge, private readonly act: (a: LabsAction) => void) {
    this.order = breakerLogs().order;
  }

  private say(path: string, args: Array<number | string | boolean> = []): StoryLine[] {
    const step = this.story.run(path, args);
    if (step.lines.length) this.act({ type: 'lines', lines: step.lines });
    return step.lines;
  }
  private flag(name: string): boolean { return this.story.get<boolean>(name); }

  get powered(): boolean { return this.flag('power_on'); }
  get choiceMade(): boolean { return this.flag('cell_released') || this.flag('cell_walked') || this.flag('cell_purged'); }

  /** Stepping out of the lift (the first time from the facility door). */
  arrive(): void {
    this.say('labs.arrive');
    this.act({ type: 'save', checkpoint: 'labs_lift' });
    if (this.flag('tess_helped')) this.act({ type: 'tessRest' });
    if ((this.flag('tess_helped') || this.flag('tess_left')) && !this.flag('badge_asked')) this.say('labs.badge_ask');
  }

  enterRoom(room: string): void {
    if (this.seen.has(room)) return;
    this.seen.add(room);
    if (room === 'breaker') { this.say('labs.breaker_room'); this.act({ type: 'save', checkpoint: 'breaker_room' }); }
    if (room === 'corridorA' && !this.flag('camera_taught')) { this.say('labs.camera_teach'); this.act({ type: 'teach', lines: CAMERA_TEACH }); }
    if (room === 'containment') { this.story.run('labs.containment'); this.act({ type: 'save', checkpoint: 'containment' }); }
    if (room === 'stair' && this.choiceMade) this.act({ type: 'enterWards' });
  }

  /** The figure is in view (the level checks line of sight in the containment room). */
  seeFigure(): void {
    if (this.spoke || this.choiceMade) return;
    this.spoke = true;
    this.say('labs.cell_speaks');
    this.act({ type: 'cellSpeaks' });
  }

  traceSeen(): void { if (!this.flag('trace_seen')) this.say('labs.trace'); }
  moldLunged(harmless: boolean): void { if (harmless && !this.flag('mold_met')) this.say('labs.mold_first'); }

  use(id: LabsUse): void {
    if (id.startsWith('log')) {
      const i = Number(id.slice(3));
      this.act({ type: 'doc', spec: breakerLogDoc(i) });
      this.say('labs.log', [Math.min(3, ++this.logsRead)]);
      return;
    }
    if (id.startsWith('handle')) { this.handle(Number(id.slice(6))); return; }
    if (id.startsWith('page')) {
      const n = Number(id.slice(4));
      this.act({ type: 'doc', spec: HELEN_PAGES[n - 1]! });
      this.say('labs.page', [n]);
      return;
    }
    switch (id) {
      case 'vorneLog': this.act({ type: 'doc', spec: VORNE_LOG }); this.say('labs.vorne_log'); this.act({ type: 'save', checkpoint: 'vorne_lab' }); break;
      case 'vornePage3': this.act({ type: 'doc', spec: VORNE_PAGE_3 }); this.say('labs.vorne_page'); break;
      case 'lift': if (this.powered) this.act({ type: 'toRidge' }); else this.say('labs.arrive'); break;
      case 'badge-give': this.say('labs.badge_give'); this.act({ type: 'badgeGiven' }); break;
      case 'valve': this.choose('release'); break;
      case 'lever': this.choose('purge'); break;
      case 'walk-away': this.choose('walk'); break;
    }
  }

  photo(subjects: readonly string[]): void {
    if (subjects.includes('emptyCell')) this.say('labs.empty_cell');
    if (subjects.includes('trace')) this.traceSeen();
  }

  private choose(outcome: CellOutcome): void {
    if (this.choiceMade) return;
    if (!this.spoke) this.seeFigure();
    const step = this.story.choose(outcome);
    if (step.lines.length) this.act({ type: 'lines', lines: step.lines });
    this.act({ type: 'cellOutcome', outcome });
    this.act({ type: 'save', checkpoint: this.story.get<string>('checkpoint') });
  }

  private handle(h: number): void {
    if (this.powered || this.down[h]) return;
    if (this.order[this.step] === h) {
      this.down[h] = true;
      this.step++;
      this.act({ type: 'handles', down: [...this.down] });
      if (this.step === LB.breakerHandles) { this.say('labs.power'); this.act({ type: 'power' }); this.act({ type: 'save', checkpoint: 'breaker_room' }); }
    } else {
      this.down.fill(false);
      this.step = 0;
      this.act({ type: 'handles', down: [...this.down] });
      this.say('labs.breaker_wrong');
    }
  }
}
