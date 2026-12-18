/* The documents of Levels 2 and 3 (§13, §14 "Long speeches belong in Vorne's documents";
   "a fact reaches the player through a prop before it reaches them through a sentence").
   Shown as live pages (§9 feature 9). The breaker logs are built from the puzzle's seeded
   times, so the order on paper is the order the handles must go. */

import { FACILITY_CLOCK, LABS_BEATS as LB, SHUTDOWN_YEAR } from '../core/tuning';
import { stream } from '../core/rng';
import type { DocumentSpec } from '../text/documents';

export const VERSION = 1;

export interface BreakerLog { handle: number; hh: number; mm: number }
const LETTERS = ['A', 'B', 'C'] as const;

/** Three logs, each naming a handle and a time on the night of the shutdown (seeded). The
    handles go in the order of the times. */
export function breakerLogs(): { logs: BreakerLog[]; order: number[] } {
  const rng = stream('labs:breaker');
  const handles = [0, 1, 2];
  for (let i = handles.length - 1; i > 0; i--) { const j = rng.int(0, i); [handles[i], handles[j]] = [handles[j]!, handles[i]!]; }
  const hours = [...LB.logTimes.hours];
  for (let i = hours.length - 1; i > 0; i--) { const j = rng.int(0, i); [hours[i], hours[j]] = [hours[j]!, hours[i]!]; }
  const logs = handles.map((h, i) => ({ handle: h, hh: hours[i]!, mm: rng.int(LB.logTimes.minMin, LB.logTimes.maxMin) }));
  const order = [...logs].sort((a, b) => a.hh * 60 + a.mm - (b.hh * 60 + b.mm)).map((l) => l.handle);
  return { logs, order };
}

const hhmm = (l: BreakerLog): string => `${String(l.hh).padStart(2, '0')}:${String(l.mm).padStart(2, '0')}`;

export function breakerLogDoc(i: number): DocumentSpec {
  const { logs } = breakerLogs();
  const l = logs[i]!;
  const notes = [
    'Load shed on the east bus. Reset by hand, as instructed. Do not rush the sequence.',
    'Field reading climbing again. Second breaker closed early. The red lamp swung on its own.',
    'Third bank to closed. If the lights come back in the wrong order, start again from the first.',
  ];
  return {
    id: `breaker-log-${i}`, heading: `Experiment log, night shift`, dateline: `October ${SHUTDOWN_YEAR}`, font: 'simplex',
    paragraphs: [`${hhmm(l)}. Breaker ${LETTERS[l.handle]} to ON.`, notes[i]!, 'Initialled, T.H.'],
  };
}

export const VORNE_LOG: DocumentSpec = {
  id: 'vorne-log', heading: 'Personal log, E. Vorne', dateline: 'Day 60', font: 'script',
  paragraphs: [
    'We built a room to hold a voice, and it is holding us. Nineteen minds, wired in, and the field keeps every one.',
    'The staff call it the prison. They are wrong. The Echo is not a prison. It is a cathedral, and we are the stone.',
    'I chose this mountain because Maren Cole knew it. I will have to tell her that, if she ever comes.',
  ],
};

export const VORNE_PAGE_3: DocumentSpec = {
  id: 'vorne-journal-3', heading: 'Journal, page 3', dateline: `${FACILITY_CLOCK}, the last night`, font: 'script',
  paragraphs: [
    'The empty cell is not empty. It is where we put the part of each subject that would not come out.',
    'If anyone stands at that glass with this page, it will know them. I wrote this for whoever comes back.',
  ],
};

export const HELEN_PAGES: DocumentSpec[] = [
  ['Subject 7. That is me. They gave me this book so I would not forget my name.', 'My name is Helen Marsh.'],
  ['The nurse with the cold hands says the hum is good for us. I hum it in bed so I can sleep.'],
  ['There are nineteen of us. I count the beds every night. Last night there were twenty voices.'],
  ['Dr. Vorne cried today. He thinks we cannot see through the glass.'],
  ['If I forget, this is what I was: Helen Marsh, who liked oranges, who counted the beds.'],
].map((paragraphs, i) => ({ id: `helen-page-${i + 1}`, heading: `Notebook, page ${i + 1}`, dateline: 'water-damaged', font: 'script' as const, paragraphs }));

export const PATIENT_FILES: DocumentSpec[] = [
  { id: 'file-helen', heading: 'Patient file: Helen Marsh', dateline: 'Subject 7', font: 'simplex', paragraphs: ['Admitted 1986. Field response strong. Keeps a notebook; allow it.', 'Note: counts the beds aloud at night.'] },
  { id: 'file-carl', heading: 'Patient file: Carl Reedish', dateline: 'County maintenance', font: 'simplex', paragraphs: ['Came to fix the pumps. Wired in at Day 41 to steady the field.', 'Speaks in more than one voice since Day 52. Keep him sedated.'] },
  { id: 'file-19', heading: 'Patient file: Subject 19', dateline: 'no name given', font: 'simplex', paragraphs: ['Nineteen subjects, one response. See the photograph.', 'The faces in it do not match the people in the beds.'] },
];
