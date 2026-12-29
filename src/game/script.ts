import type { Line } from '../ui/screen';
type L = Omit<Line, 'pos' | 'wrong' | 'after'>;
const maren = (text: string): L => ({ who: 'maren', name: 'Maren', text }),
  radio = (text: string): L => ({ who: 'radio', name: 'Car radio', text }),
  vorne = (text: string): L => ({ who: 'vorne', name: "Vorne's note", text }),
  tess = (text: string): L => ({ who: 'radio', name: 'Intercom, Tess', text });
/** Every spoken or written line in Area 1. */
export const SCRIPT = {
  drive: [
    radio('The pass above Ashmoor is closed tonight. Snow until morning. Stay at home.'),
    maren('Eleven years since they shut the station. Eleven years without a word from Vorne.'),
    maren('Then one letter. Three words. "They remember us."'),
  ],
  arrive: [maren('A tree across the road. I walk from here.')],
  gate: [maren('No power. The hut still has a stove and a battery lamp. The gate has nothing.')],
  note: [
    vorne('Maren. If you came, take the camera. Do not trust your eyes here. Trust the glass.'),
    vorne('A lie cannot survive a photograph. And a thing that is hidden can be brought back by one.'),
    vorne('It hears the shutter. Stay in the warm light. V.'),
  ],
  camera: [maren('His old camera. A full roll in it. Six photos.')],
  wall: [maren('Bricks. In a guard hut? There should be a back door here.')],
  wallGone: [maren('It was never there.'), maren('And something out there heard me.')],
  gap: [maren('The old canal. Sheer walls, and nothing to hold on to. There must have been a bridge.')],
  bridge: [maren('That is real. I can stand on that.')],
  prints: [maren('Those are not my footprints.')],
  hearth: [maren('A fire. After eleven years. Somebody lit this tonight.')],
  fire: [maren('It will not come into the light.')],
  box: [
    maren(
      'One fuse is missing. There is a tag. "Taken out for safety while I mend the lamp line in the clearing. Do NOT start. Halloran."',
    ),
    maren('So he still has it.'),
  ],
  figures: [maren('Five of them, under the snow. Are those posts?')],
  man: [maren('Halloran. I am sorry.')],
  fuse: [maren('Still in his hand. Thank you.')],
  power: [
    tess('Hello? The lights came on. Is somebody in the shed? It is Tess. Tess Harlan.'),
    maren('Tess? Where are you?'),
    tess('At the lift. Look out of the north window. I am waving.'),
  ],
  hail: [
    {
      who: 'radio',
      name: 'Loudspeaker',
      text: 'Is somebody there? It is Tess. Tess Harlan. I am at the lift. Please hurry.',
    } as L,
  ],
  two: [maren('The light went out for a moment. Now there are two of them.')],
  storm: [maren('Here comes the weather. I can hardly see. But it cannot hear me well in this either.')],
  deep: [maren('The snow is up to my waist here. No way through.')],
  empty: [maren('No film left, and no spare roll. There are more in the guard hut.')],
  stream: [maren('Ice. Every wall is ice. I cannot climb out.'), maren('It heard me fall.')],
} as const;
export const TESS = {
  /** Spoken in turn by the two at the lift; the first by whoever stands on the left. */
  meet: [
    'Maren? Thank God. The lift has power. Take me down with you.',
    'No. Do not listen to her. That is not me.',
    'It came out of the snow an hour ago. It took my face.',
    'You have his camera. So look at us. Please, look.',
  ],
  idle: ['It is cold, Maren. Please.', 'You know me. You know my voice.'],
  chosen: 'Go, go! Into the lift!',
  inside: 'I lit the fire, hoping somebody would come. You looked. Nobody else ever looked.',
} as const;
