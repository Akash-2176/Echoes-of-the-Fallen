import type { Line } from '../ui/screen';
export type L = Omit<Line, 'pos' | 'after'>;
const by =
  (who: Line['who'], name: string) =>
  (text: string): L => ({ who, name, text });
export const maren = by('maren', 'Maren'),
  tess = by('tess', 'Tess'),
  carl = by('carl', 'Carl'),
  father = by('father', 'Your father'),
  vorne = by('vorne', "Vorne's tape"),
  diary = by('vorne', "Vorne's diary"),
  keeper = by('archivist', 'The Archivist'),
  old = by('vorne', 'Vorne'),
  helen = by('helen', 'Helen');
const false_ = (l: L): L => ({ ...l, wrong: true }),
  nurse = by('system', "The nurse's book"),
  file = by('system', 'Patient file'),
  memo = by('system', 'A note'),
  machine = by('vorne', 'The machine');
const CELL = (n: number): string => `Tess, cell ${n}`;

/** Area 3, The Wards. */
export const WARDS = {
  ride: [tess('Now it is the Wards. I can smell the floor polish.'), tess('Whatever you hear in there, do not')],
  gone: [maren('Tess?')],
  lantern: [maren('Her lantern. She would never leave her lantern.')],
  calls: [
    false_(tess('Maren! Over here! I found the way!')),
    false_(tess('Why are you standing there? Come.')),
    false_(tess('Maren. Look at me.')),
  ],
  nobody: [maren('There is nobody inside that coat.')],
  moves: [maren('It stopped. It stopped when I looked away.')],
  stories: [maren("It has Tess's face. It does not have Tess's voice.")],
  cells: [maren('Three cells. Somebody is crying in there. In all three.')],
  locked: [maren('Locked. The nurses must have had the keys.')],
  book: [
    nurse('Night rule, for the new ones: do not answer them, and do not look. It is the looking that feeds them.'),
    nurse('The director has changed the numbers on his door again. Always the three who do not wake up.'),
    nurse('"In the order in which they left us," he says. He thinks that is kind.'),
  ],
  memo: [memo('To all night staff: when the breakers fall, AIR first. Not the lamps. Nobody dies of the dark. T.H.')],
  board: [maren('Twelve beds. Three black tags.')],
  keys: [maren('Three keys, and no numbers on them.')],
  ask: maren('Tell me what you switch on first, when all the breakers fall.'),
  right: (n: number): L => ({ who: 'tess', name: CELL(n), text: 'The air. Always the air. Maren? Is that really you?' }),
  wrong: (n: number, k: number): L => ({
    who: 'tess',
    name: CELL(n),
    text: k
      ? 'The lift. We have to get out of here. Please, open the door.'
      : 'The lamps. It was so dark, I was so afraid. Open the door.',
  }),
  out: [
    tess('The doors of the lift opened, and you walked out. You did not turn round once.'),
    tess('Then somebody took my hand. I thought it was you.'),
    maren('I never left the lift.'),
    tess("I know that now. Vorne's room is behind the north hall. I will wait at my lantern. It is the only thing here I trust."),
  ],
  bad: 'You opened the wrong door.',
  file3: [
    file('Subject 3. Ruth Abel, 61, seamstress. "I came so that somebody would listen."'),
    file('Did not wake on 2 November.'),
  ],
  file7: [
    file('Subject 7. Helen Marsh, 9. Brought by her aunt. Asks why the doors lock from the outside.'),
    file('Did not wake on 19 October.'),
  ],
  file12: [
    file('Subject 12. Carl Reedish, 45, miner. Laughs in his sleep.'),
    file("Did not wake on 14 November. Moved to the director's own room."),
  ],
  helen: [maren('Stars on the wall. This was a child’s room.')],
  hidden: [maren('Someone did not want this to be found.')],
  sheet: [maren('There was somebody under that sheet.')],
  brick: [maren('Bricks. The plan at the desk shows a door here.')],
  code: [maren('Ten buttons. Four numbers.')],
  codeBad: [maren('No. That was loud.')],
  dinner: [false_({ ...father('Maren? Your dinner is getting cold.'), wrong: false })],
  no: [maren('No. Not you.')],
  father: [
    father('You look tired. Sit down for a moment.'),
    maren('You have been dead for eleven years.'),
    father('I know. You were there. You held the microphone.'),
  ],
  sit: [
    father('They are not angry with you. They are only afraid that nobody will remember them.'),
    father('Down there, do not look at the light. Look at what stands behind you. I will help, if I can.'),
    father('Go on now. I will clear the table.'),
  ],
  hand: [father('There. That was not so bad.'), maren('I cannot see him any more. But I can hear him.')],
  photo: [father('Oh.'), father("That is all right, Maren. That's all right.")],
  carlSleeps: [maren('Subject 12. The pump is still running. After eleven years.')],
  tape: [
    vorne('Day sixty-one. They are not patients any more. They are tenants.'),
    vorne('Carl is a door that I keep a little open. If the pump stops, the door will close.'),
    vorne('Then I shall need another one. I have thought of whom to ask.'),
  ],
  wake: [carl('Is it morning?'), maren('Nearly.'), carl('I was in a house full of doors. A man was counting them.')],
  fetch: [
    tess('Carl? Carl Reedish! You used to bring me coffee.'),
    tess('Can you walk? Good. Both of you, stay close to me.'),
    tess('If the lamps go, stay in my light. And look at nothing but the lantern.'),
  ],
  lamps: [tess('There go the lamps. Keep walking.')],
  crowd: ['Maren.', 'Look at me.', 'You were there.', 'Do you remember my name?', 'We remember you.', 'Only one look.'].map((t) =>
    false_({ who: 'echo', name: 'Somebody', text: t }),
  ),
  back: [tess('Stay with the light, Maren!')],
  shrink: [tess('Do not look at them! The light gets smaller!')],
  down: [carl('Down there it is warmer. I do not like that.'), tess('Three to go down. That button was always painted over.')],
  help: {
    cells: tess('I am in here!'),
    wait: tess('Three who did not wake up. Their files should still be in the ward somewhere.'),
    door: tess('North hall, behind the chapel. He had a lock with numbers.'),
    lift: tess('Stay in the light.'),
  },
} as const;

/** Area 4, The Core. */
export const CORE = {
  arrive: [
    carl('It is still beating.'),
    tess('Nobody came down here without a reason. Into the cabin, quick. There is glass, and I have the lantern.'),
  ],
  told: [
    tess('That is the bridge, standing up. It comes down when the pressure is right in all three pipes. Red, blue, yellow.'),
    maren('Right means what?'),
    tess('Only he knew. He never told us a number, he said: read.'),
    carl('That one there is Owen. He had the locker next to mine.'),
  ],
  beat: [maren('The lamps go out with every beat.')],
  closer: [maren('That one was further away.')],
  dust: [maren('Plaster dust. And a footprint in it.')],
  pinned: [maren('Now it will stay.')],
  chart: [diary('Heart at rest: red four, blue two, yellow five. Never more than six.')],
  diary: [
    diary('The first voice we kept was no patient. M. brought him herself. Her father.'),
    diary('She sat beside him with the microphone until he stopped talking. She was twenty-six.'),
    diary('I have never told her that he is still in there.'),
  ],
  after: [maren('It was me. It began with me.')],
  read2: [diary('The heart opens for one mind at a time. It does not matter whose. It has to be willing, or asleep.')],
  wall: [maren('The yellow pipe goes straight into the bricks.')],
  father: [father('Behind you, Maren.'), father('Turn round.'), father('Not that way. Look back.')],
  noBridge: [maren('It wants the right pressure first.')],
  horn: [tess('That was wrong! Maren, they are moving!')],
  bridge: [tess('It is coming down! You did it!'), carl('Then I have to come with you. It knows me.')],
  vorne: [
    machine('Maren. You took your time.'),
    machine('Come in. I have kept everything for you. But somebody has to hold the door.'),
  ],
  choose: [maren('A chair for one. Carl knows the way in. And over there is the main switch.')],
  self: [tess('No. Get up. Maren, get up!'), maren('If I am not back when the lantern is empty, go.')],
  carl: [carl('It is all right. I was never really out.'), tess('Maren. Look at him. Look at what you are doing.')],
  break: [tess('What did you do? It is coming apart!'), machine('That is not a door, child. That is a wall you have broken.')],
  help: {
    read: tess('He wrote everything down. His study is on the other side of the hall.'),
    valves: tess('Follow the coloured pipes. I can see two of them from here.'),
    lever: tess('The lever is right here on the desk. Tell me when, or do it yourself.'),
    go: tess('Go. I will hold the light.'),
  },
} as const;

/** Area 5, The Echo. */
export const ECHO = {
  first: [maren('I know this corridor.')],
  again: [maren('That was the door I came in by.')],
  wrong: [maren('No. That one belongs here.')],
  missed: [maren('I have missed something.')],
  rounds: [
    [maren('Not a scratch on anything. This is how he remembers it.')],
    [maren('He forgot what time it stopped.')],
    [],
    [maren('That is our kitchen.')],
    [maren('Someone walked in front of me.')],
  ] as L[][],
  found: ['It was never that late.', 'It was never red.', 'She was looking at us.', 'He never sat there.', 'That was me.'],
  plain: [maren('Everything I walked past.')],
  sees: [
    keeper('Sit down, Maren Cole. There is a file on you.'),
    keeper('I keep what people do. Nobody else will. Look, here is all of it.'),
  ],
  accuse: [keeper('Four things. Two of them are not as they were. I am old. It happens.')],
  took: [[keeper('That was mine!')], [keeper('You take, and you take. What is left of me, if it is all true?')]],
  falseShot: [keeper('That was true. You would have liked it to be a lie.')],
  rise: 'He has filed you.',
  shown: [keeper('Stop it.'), old('Stop. Please.')],
  man: [
    old('I was so afraid that all of them would be gone. So I kept them. And then I could not find the way out.'),
    old('Do what you want with it. The matches are on the desk. The chair is free. The door was never locked.'),
  ],
  helen: [helen('Are we going home now?')],
  gate: [maren('It is not locked. It never was.')],
  kitchen: 'It is dark behind the window.',
  tell: {
    cell: {
      release: 'You opened the cell and let her walk.',
      purge: 'You burned what was in the cell.',
      walk: 'You left her behind the glass.',
    },
    father: {
      sit: 'You sat down at the table with him.',
      hand: 'You took his hand.',
      photo: 'You took a picture, and the chair was empty.',
      past: 'You walked past him. He was still talking.',
    },
    conduit: {
      self: 'You sat down in the chair yourself.',
      carl: 'You let Carl sit in the chair.',
      break: 'You broke the machine, and the chair stayed empty.',
    },
    tess: { yes: 'You took Tess out of the Wards.', no: 'You came too late for Tess. Look at her.' },
    nobody: 'There was nobody at the table. You ate alone.',
    always: 'You let Carl sit in the chair.',
    never: 'Nobody ever sat in that chair.',
    dead: 'You sat down at the table with him.',
  },
  cell: {
    release: ['You opened the cell and let her walk.', true],
    purge: ['You burned what was in the cell.', true],
    walk: ['You left her behind the glass.', true],
  } as Record<string, readonly [string, boolean]>,
} as const;

/** The last pictures: a title, and what is said under it. */
export interface End {
  title: string;
  lines: string[];
}
export function ending(
  kind: 'burn' | 'morning' | 'stay' | 'leave' | 'carry',
  o: { conduit: string; father: string; cell: string; drawings: number },
): End {
  const carlLives = o.conduit !== 'carl',
    last = carlLives
      ? 'Carl sat in the back of the car and named every tree.'
      : 'There was a blanket on the empty seat. Nobody spoke of it.';
  switch (kind) {
    case 'morning':
      return {
        title: 'Morning',
        lines: [
          'It burned for a day and a night, and nobody heard a voice in it.',
          'Helen Marsh woke up in a hospital two valleys away. She was twenty. The first thing she asked for was a pencil.',
          last,
          o.father === 'sit'
            ? 'At home you set the table for one. For the first time it was the right number.'
            : 'You wrote your father’s name on a stone, and the date under it.',
        ],
      };
    case 'burn':
      return {
        title: 'Quiet',
        lines: [
          'It burned for a day and a night.',
          last,
          o.drawings < 3
            ? 'On a wall in the Labs there is still a drawing by a child, that nobody has seen. Sometimes you wake up at twenty past three and do not know why.'
            : 'Three drawings lie in your desk. You know her name. That has to be enough.',
        ],
      };
    case 'stay':
      return {
        title: 'The Keeper',
        lines: [
          'Somebody has to remember them, you said. It sounded like your own idea.',
          'Tess waited until the lantern was empty. Then she took your camera, and went up alone.',
          'The last photo on the roll shows a desk without end, and somebody behind it who has just looked up.',
        ],
      };
    case 'leave':
      return {
        title: 'The Signal',
        lines: [
          'The door was never locked. You walked out, and did not look back.',
          last,
          'On the road down, the radio switched itself on. A man’s voice, very friendly: "They remember you."',
        ],
      };
    case 'carry':
      return {
        title: 'Crowded',
        lines: [
          'Twelve people walked out of that door, and you were the only one the snow could see.',
          o.cell === 'release'
            ? 'One of them has your face. You let her drive.'
            : 'Your father hums in the evening. The song he never finished.',
          last,
          'You are never alone now. You are not sure who is telling this.',
        ],
      };
  }
}
