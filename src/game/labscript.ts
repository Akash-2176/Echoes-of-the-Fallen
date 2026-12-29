import type { Line } from '../ui/screen';
type L = Omit<Line, 'pos' | 'wrong' | 'after'>;
const maren = (text: string): L => ({ who: 'maren', name: 'Maren', text }),
  tess = (text: string): L => ({ who: 'tess', name: 'Tess', text }),
  log = (text: string): L => ({ who: 'tess', name: "Tess's night log", text }),
  tape = (text: string): L => ({ who: 'vorne', name: "Vorne's tape", text });
/** Every spoken or written line in Area 2. */
export const LABS = {
  arrive: [
    tess('That was too short. This is not the Wards.'),
    maren('Level 1. Laboratories.'),
    tess('I worked here. Nights. I kept the machines running while they slept.'),
  ],
  told: [
    tess('The lift has pulled the breakers out. The breaker room is up the corridor, on the right.'),
    tess('They must go on in the right order, or everything trips again. The order is in my night logs.'),
    tess('One log is at the night desk. The other two I left in the labs. I was always tired.'),
    tess('My arm is no good for those levers. I will hold the light. If anything moves, come back to me.'),
  ],
  log1: [
    log('If all four breakers fall: go by the times in my logs. The earliest first.'),
    log('01:50. Air on. Always the air first, or nobody down here wakes up.'),
  ],
  log2: [log('02:10. Lamps on. Somebody had moved all the stools in here again.')],
  log3: [
    log('02:45. Locks on. Subject 7 asked me why I lock the doors from the outside.'),
    log('03:20. The lift. Always the last one, it pulls the most.'),
  ],
  chair: [maren('That chair was not there.')],
  breathes: [maren('It breathed. The chair breathed.')],
  shown: [maren('It was never a chair.'), maren('How many chairs are there down here?')],
  behind: [maren('That stood somewhere else before.')],
  panel: [maren('Four levers. Somebody painted over the names.')],
  names: [maren('Now I can read them. Locks, air, lift, lamps.')],
  wrong: [maren('No. Something else comes before that.')],
  power: [
    maren('Light. Thank you, Tess.'),
    tess(
      'I can see the whole corridor! The locks are off too. Doctor Vorne had the key for Containment. His office is at the end, on the left.',
    ),
  ],
  office: [maren("Vorne's desk. His lamp is still warm.")],
  tape: [
    tape('Day sixty. We were wrong about what we built.'),
    tape('The Echo is not a prison for voices. It is a cathedral. They do not want to leave.'),
    tape('The Containment key hangs on my board. If the hook looks empty, good. Then nobody else has found it.'),
  ],
  hook: [maren('There was a key on that hook the whole time.')],
  key: [maren('Containment.')],
  locked: [maren('Locked. The lock has no power.')],
  sealed: [maren('No power, no lock, no door.')],
  needKey: [maren('CONTAINMENT. It wants a key. Vorne would have it.')],
  open: [tess('That was the big door! I am coming to you. Stay near my light.')],
  empty: [maren('A cell. There is nobody in it.')],
  echo: [
    { who: 'echo', name: 'The speaker on the cell', text: 'Maren.' },
    maren('That is my voice.'),
    { who: 'echo', name: 'The speaker on the cell', text: 'You drove away in the snow. I am the part of you that stayed.' },
    { who: 'echo', name: 'The speaker on the cell', text: 'Eleven years. Turn the wheel, and let me out.' },
  ] as L[],
  who: [tess('Maren? Who are you talking to? That cell has been empty for years.')],
  choose: [maren('The wheel opens the cell. The red lever says PURGE. Or I just go.')],
  release: [{ who: 'echo', name: 'Maren?', text: 'We are out. We remember the way.' }, maren('What did I just do?')] as L[],
  purge: [
    { who: 'echo', name: 'The speaker on the cell', text: 'No. No! You were me!', wrong: true } as L,
    maren('All of them heard that. Run!'),
  ],
  walk: [{ who: 'echo', name: 'The speaker on the cell', text: 'You turned away. We are still watching.' }] as L[],
  bye: {
    release: tess('There were two of you in the light just now. I am only tired. Yes?'),
    purge: tess('Do not look back at the door. Just let it close.'),
    walk: tess('Whatever it said to you in there, it said it to me too. Every night.'),
  },
  art: [
    [maren('A house, a sun, and somebody very tall.')],
    [maren('Chairs. One of them has eyes. She saw them too.')],
    [maren('Two girls, the same girl. And a line between them.')],
  ],
  help: {
    desk: tess('The night desk is the first door on the left. My lamp is on it.'),
    logs: tess('Look in the preparation lab, and next to the machines in the sleep lab.'),
    power: tess('Air at ten to two. After that, go by the clock.'),
    key: tess("Vorne's office. The end of the corridor, then left. He never lost anything, he hid it."),
    door: tess('The big door, straight ahead at the end of the corridor.'),
    lift: tess('The service lift is behind the cell. I am right here.'),
  },
} as const;
