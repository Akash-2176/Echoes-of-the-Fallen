# Echoes of the Fallen

A first-person horror game that runs in your browser. Some things here are lies, and only your camera can tell.

### [Play it now](https://akash-2176.github.io/Echoes-of-the-Fallen/)

| | |
|---|---|
| ![The Gate](docs/gate.jpg) | ![The Wards](docs/wards.jpg) |
| ![The Core](docs/core.jpg) | ![The Echo](docs/echo.jpg) |

Winter 1987. You are Dr. Maren Cole. Your old teacher sent one message from a closed laboratory: "They remember us." You drive up into the snow to find him. Five areas, one story, five endings. An area you have reached can be started again from the menu.

**You need** an up-to-date browser on a computer, tablet or phone (Chrome, Edge, Firefox or Safari with WebGL 2). Play with mouse and keyboard, a gamepad, or your fingers; hold a phone sideways. Headphones are best. The first start loads about 12 to 14 MB. The game saves in your browser.

**Picture quality** is chosen by itself: a short test at the start picks High, Medium, Low or Very low for your device, and the game lowers the sharpness when it gets too slow. You can choose it yourself in Settings.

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

**With fingers:** slide the left thumb to walk or drive (push far to run), slide the right thumb to look, tap to use a thing. The round buttons are camera, flashlight, quiet walking, show the way, photos and pause.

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
- `public/lite/`: lighter copies of the models for weaker devices and for far trees, made by `node tools/lite.mjs` (run it again after changing a model).
- `src/render/tier.ts`: what each picture quality level may use. `src/ui/touch.ts`: the finger controls.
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
    node tools/metrics.mjs 1 5711 auto 844x390 touch   (time, memory and load of an area; high, medium, low, least or auto; SLOW=4 slows the processor down 4 times)
    node tools/looks.mjs 1,2 low                    (pictures of the areas at one quality level)
    node tools/touch.mjs                            (every finger control on a pretended phone; give a port and an address to test a hosted copy)
    node tools/dropped.mjs                          (does the game start, and go on, when the connection drops)
    node tools/check-audio.mjs
