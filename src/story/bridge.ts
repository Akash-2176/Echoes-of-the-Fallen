/* The story bridge (§10, §14). Ink runs the story; this turns its output into world events.
   Story state lives only in Ink variables: the save system reads and writes them through
   toSave / fromSave, so story state and save state cannot disagree.

   The game enters a level's knot through named stitches (`run('gate.hut')`). Choices are never
   menus: when Maren acts on the object that carries a choice, the game calls `choose(label)`
   with that object's label, and the stitch the choice leads to runs. */

import { Story } from 'inkjs';
import { TALLY_DELTAS, TALLY_MAX, TALLY_MIN } from '../core/tuning';
import type { EventBus } from '../core/events';
import type { LevelId, SaveData } from '../systems/save';

export const STORY_BRIDGE_VERSION = 1;

export type LineSource = 'radio' | 'person' | 'page' | 'tape' | 'intercom';

export interface StoryLine {
  id: string;
  who: string;
  via: LineSource;
  text: string;
}

export interface StoryStep {
  lines: StoryLine[];
  /** Labels of the choices now open, if the story is waiting on a physical choice. */
  choices: string[];
}

export interface CompiledInk {
  json: string;
  variables: Record<string, boolean | number | string>;
}

type InkValue = boolean | number | string;

/** Variables that are story bookkeeping rather than flags, and map to their own save fields. */
const NON_FLAG = new Set(['level', 'checkpoint', 'tally']);

function tagValue(tags: readonly string[], key: string): string | undefined {
  const prefix = `${key}:`;
  for (const t of tags) {
    const s = t.trim();
    if (s.startsWith(prefix)) return s.slice(prefix.length).trim();
  }
  return undefined;
}

export class StoryBridge {
  readonly story: Story;
  private readonly declared: Record<string, InkValue>;

  constructor(compiled: CompiledInk, private readonly events?: EventBus) {
    this.story = new Story(compiled.json);
    this.declared = { ...compiled.variables };
    /* Tally weights come from tuning.ts (§11), never from the script. */
    this.story.BindExternalFunction('tally_delta', (choice: string, option: string) => {
      const table = TALLY_DELTAS as Record<string, Record<string, number>>;
      const d = table[choice]?.[option];
      if (d === undefined) throw new Error(`tally_delta: no weight for ${choice}/${option}`);
      return d;
    }, true);
    for (const name of Object.keys(this.declared)) {
      this.story.ObserveVariable(name, (_n: string, value: unknown) => {
        if (name === 'tally') this.clampTally(value as number);
        this.events?.emit('story:variable', { name, value: value as InkValue });
      });
    }
    /* Landing in the opening knot says nothing (the knot body is `-> DONE`). */
    this.story.ContinueMaximally();
  }

  /** Runs a stitch (`knot.stitch`) to its end or to its first choice. */
  run(path: string, args: InkValue[] = []): StoryStep {
    /* A choice waiting on a physical object stays open while other stitches run (the radio
       loop, a save point): its stitch is re-entered afterwards, silently. */
    const pending = this.pendingChoiceStitch();
    this.story.ChoosePathString(path, true, args);
    const step = this.drain();
    if (pending && step.choices.length === 0) {
      this.story.ChoosePathString(pending, true);
      const reopened = this.drain(false);
      if (reopened.lines.length) throw new Error(`choice stitch ${pending} must not speak when re-entered`);
      step.choices = reopened.choices;
    }
    return step;
  }

  /** The stitch (knot.stitch) holding the open choices, if any. */
  private pendingChoiceStitch(): string | null {
    const c = this.story.currentChoices[0];
    if (!c?.sourcePath) return null;
    const parts = c.sourcePath.split('.');
    return parts.length >= 2 ? `${parts[0]}.${parts[1]}` : null;
  }

  /** Takes the open choice with this label. Throws if it is not open. */
  choose(label: string): StoryStep {
    const choices = this.story.currentChoices;
    const i = choices.findIndex((c) => c.text.trim() === label);
    if (i < 0) throw new Error(`choose(${label}): open choices are ${choices.map((c) => c.text).join(', ') || 'none'}`);
    this.story.ChooseChoiceIndex(i);
    return this.drain();
  }

  openChoices(): string[] {
    return this.story.currentChoices.map((c) => c.text.trim());
  }

  /** True if the script declares this variable. */
  has(name: string): boolean { return name in this.declared; }

  get<T extends InkValue>(name: string): T {
    if (!(name in this.declared)) throw new Error(`story variable ${name} is not declared`);
    return this.story.variablesState.$(name) as T;
  }

  set(name: string, value: InkValue): void {
    if (!(name in this.declared)) throw new Error(`story variable ${name} is not declared`);
    this.story.variablesState.$(name, value);
  }

  /** Every boolean variable: the flags of the §11 save. */
  flags(): Record<string, boolean> {
    const out: Record<string, boolean> = {};
    for (const [name, initial] of Object.entries(this.declared)) {
      if (typeof initial === 'boolean') out[name] = this.get<boolean>(name);
    }
    return out;
  }

  /** Writes story state into a save (level, checkpoint, tally, flags); other fields are kept. */
  toSave(save: SaveData): SaveData {
    return {
      ...save,
      level: this.get<string>('level') as LevelId,
      checkpoint: this.get<string>('checkpoint'),
      tally: this.get<number>('tally'),
      flags: { ...save.flags, ...this.flags() },
    };
  }

  /** Restores story state from a save. Flags the script does not declare are ignored. */
  fromSave(save: SaveData): void {
    this.set('level', save.level);
    this.set('checkpoint', save.checkpoint);
    this.set('tally', save.tally);
    for (const [name, value] of Object.entries(save.flags)) {
      if (name in this.declared && !NON_FLAG.has(name) && typeof this.declared[name] === 'boolean') this.set(name, value);
    }
  }

  private clampTally(v: number): void {
    const c = Math.max(TALLY_MIN, Math.min(TALLY_MAX, v));
    if (c !== v) this.story.variablesState.$('tally', c);
  }

  private drain(announce = true): StoryStep {
    const lines: StoryLine[] = [];
    while (this.story.canContinue) {
      const text = this.story.Continue()?.trim() ?? '';
      if (!text) continue;
      const tags = this.story.currentTags ?? [];
      const id = tagValue(tags, 'id');
      const who = tagValue(tags, 'who');
      const via = tagValue(tags, 'via') as LineSource | undefined;
      if (!id || !who || !via) throw new Error(`story line without id/who/via tags: "${text}"`);
      const line: StoryLine = { id, who, via, text };
      lines.push(line);
      this.events?.emit('story:line', line);
    }
    const choices = this.openChoices();
    if (choices.length && announce) this.events?.emit('story:choices', { labels: choices });
    return { lines, choices };
  }
}
