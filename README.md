# Echoes of the Fallen

A first-person horror game that runs in your browser. Some things here are lies, and only your camera can tell.

### [Play it now](https://akash-2176.github.io/Echoes-of-the-Fallen/)

| | |
|---|---|
| ![The Gate](docs/gate.jpg) | ![The Wards](docs/wards.jpg) |
| ![The Core](docs/core.jpg) | ![The Echo](docs/echo.jpg) |

Winter 1987. You are Dr. Maren Cole. Your old teacher sent one message from a closed laboratory: "They remember us." You drive up into the snow to find him. Five areas, one story, five endings. An area you have reached can be started again from the menu.

**You need** a computer with a mouse and keyboard, a graphics card and an up-to-date Chrome or Edge. It does not work on phones. Headphones are best. The first start loads about 14 MB and can take half a minute. The game saves in your browser.

**Please note:** darkness, pursuit and sudden sounds.

## Keys

| Key | What it does |
|---|---|
| W A S D, mouse | move, look, drive |
| Shift | run (loud) |
| C | walk quietly |
| Right mouse or Q | raise the camera |
| Left mouse or Space | take the photo |
| R | put in a new roll of film |
| J or Tab | your photos |
| E / F | use / flashlight |
| H | show the way |
| Esc or P | pause |

## Run it on your own computer
    npm install      (first time only)
    npm run build
    npm run preview

Then open http://localhost:4180.

## Where things are
- `GAME.md`: the rules of the game. `ART.md`: the look, the map and the list of models.
- `src/`: the game. `src/game/play.ts` is what every area shares, `game.ts` is Area 1, `labs.ts` is Area 2. Areas 3 to 5 also share `under.ts` (doors, film, papers, Tess and her lantern) and `src/world/floor.ts` (a building made from its plan): `wards.ts`, `core.ts`, `echo.ts`. Their words are in `deepscript.ts`, their monsters in `wraith.ts` (the Echoes) and `still.ts` (the Still). All numbers to tune are in `src/config.ts`.
- `art/`: Blender scripts for every model (`sh art/build.sh <group>/<model>`), references in `art/refs/`.
- `public/textures/`: photo textures (CC0), packed by `art/textures.py`; sources in `art/refs/textures.md`.
- `public/audio/`: sounds, all CC0 or public domain; sources in `art/refs/sound.md`.

## Checks
Most of these need Chrome on Windows; pictures go to `.scratch/`.

    npx vitest run
    PART=1 node tools/play.mjs tools/through.mjs    (a robot plays Area 1 to the fire; PART=2 to the power, PART=3 down into Area 2)
    node tools/play.mjs tools/more.mjs              (caught, wrong choice, pause, save)
    PART=1 node tools/play.mjs tools/feel.mjs       (exact pointing, the canal; PART=2 the Walker and the light, the storm)
    PART=1 node tools/play.mjs tools/labs.mjs       (Area 2: PART=1 to 5; PART=4 with CELL=release, purge or walk)
    node tools/play.mjs tools/smooth.mjs            (car stutter and speed)
    node tools/play.mjs tools/smooth-labs.mjs       (speed in the Labs)
    node tools/story.mjs 3                          (Areas 3, 4 or 5: every step of the story once, nobody walks; Area 3 with PART=1 to 3, Area 5 with burn, stay, leave or carry)
    node tools/stills.mjs 3                         (still pictures of the rooms of Area 3, 4 or 5)
    node tools/smooth-deep.mjs 4                    (speed in Area 3, 4 or 5)
    node tools/holes.mjs 3                          (Area 3, 4 or 5: rooms that are hidden to save time must never leave a gap)
    node tools/check-audio.mjs
