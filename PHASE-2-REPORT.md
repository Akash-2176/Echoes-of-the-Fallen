# Phase 2 report: The Ridge

Gate (§17 P2): playable from the consent form to the facility door; 60 fps measured on the low-power GPU; all §10 budgets reported.

**Result:** the automated play-through passes all 18 checks (`node tools/p2-evidence.mjs`). It goes from the consent form, through the drive, the guard hut, Choice 1, the four towers, the desktop-radio offer and nightfall, to the facility door. Every §10 runtime budget is measured and met.

The integrated-GPU frame time and the felt, heard and walked parts are PENDING HUMAN (below). This machine has a single GPU, a GeForce RTX 4050 Laptop. Chrome returns it for the low-power request, so no Iris Xe-class number exists yet (DECISIONS 24).

Ink story first: Level 1's script, `src/story/level1.ink`, was written and tested before the systems that play it.

## What was built

| Area | Modules |
|---|---|
| Story | `src/story/level1.ink`: drive radio, presenter's date, hut, journal, keycard, Tess and Choice 1, warning, four towers, signal, desktop-radio offer, door. `src/story/bridge.ts`: Ink compiled at build time by `tools/lib/vite-ink.mjs`, with tally deltas from tuning and save round-trip. An open choice survives other stitches (DECISIONS 70). |
| Level 1 | `src/levels/gate.ts` assembles the level. `gate-beats.ts` holds the §13 beat logic, `gate-drive.ts` the 132 s drive along the graded road. |
| Terrain | `src/gen/terrain.ts`: fBm and ridged noise, 140 k erosion droplets, road grading at most 11 %, pads, lake basin. Generated in a worker (`world.worker.ts`) and cached in OPFS. `src/render/terrain-lod.ts`: CDLOD, one draw call. |
| Sky and water | `src/render/weather.ts`: dusk to night over 6 min, sun then moon, fog and exposure, rain as ink strokes. `src/render/water.ts`: Lake Hollow with rain rings. |
| Vegetation | `src/gen/trees.ts`, `rocks.ts`, `src/render/scatter.ts`: 6 species with near and far LODs, rocks, chunked instanced scatter, colliders. |
| Buildings | `src/gen/buildings.ts`, `props.ts`: guard hut, diner, gas station, 4 relay towers, lake-house shell, facility front, fence with the gate, lamps (one wrong-coloured), car, dead radio, portable radio, keycard, pack, battery. A journal notebook is in `gate.ts`. |
| Player | `src/systems/physics.ts` (Rapier), `player.ts` (walk, sprint, ladder, lost thread), `flashlight.ts`, `batteries.ts`, `interact.ts` (press and hold), `gamepad.ts` (dual-rumble heartbeat, trigger rumble), `input.ts` (virtual device). |
| Characters | `src/gen/characters.ts`: Tess in 3 poses, with face, hand and pack anchors. `src/systems/hands.ts`: Maren's hands, with IK reach, hesitation and the flashlight. `src/systems/hud.ts`: subtitles, prompts, battery, cards, offers. |
| Shadow Walkers | `src/gen/walker.ts`: 7 instanced SDF parts posed on twos. `src/systems/ai/navmesh.ts`: Recast, with lit and dark polygons. `src/systems/ai/walkers.ts`: the full state machine, spawning and the fence crossing. |
| Audio | `src/audio/ridge-audio.ts`, `music.ts` (drone, towers, dread and night stems), `foley.ts`, `radio.ts` (AM chain, programmes, tuning), `mix.ts`, `reverb-ir.ts`. |
| SQ-02 | `src/ui/desktop-radio.ts`: Document Picture-in-Picture radio, offered once, with an Off button (DECISIONS 83). |

## Gate evidence

### A. Play-through (`node tools/p2-evidence.mjs`, output in `evidence/p2/`)

Output: `report.json`, `evidence-run.txt` and `stills/01-09`. The run used the real game, Chrome at 1920 × 1080 with `?power=low-power`, adapter `nvidia lovelace`.

Between objectives the run moves Maren with the level's evidence hooks. Every action goes through real input: interact presses and holds, HUD buttons and the story's variables.

| Check | Result |
|---|---|
| Consent form drawn | 0.34 s (limit 2 s) |
| First playable, first visit | 3.1 s from load; 2.8 s from Sign (limit 8 s) |
| First playable, from cache | 1.6 s from load; 1.4 s from Sign (limit 3 s) |
| Drive with the radio | Vorne's broadcast lines subtitled while tuned |
| Arrival | Out of the car at the gate |
| Guard hut | Radio lifted, keycard under it taken, log book read |
| Choice 1 | By Tess's hand: `tess_helped`, tally +2; she stands and walks to the gate with her pack |
| Four towers | Each repaired by a 2.5 s hold; `signal_complete`. Tower 2 needs a second hold (Known issues 3). |
| Desktop radio offer | Shown with "Take the radio" and "Leave it"; declined |
| Nightfall | Night 1.0. The first Walker crosses the east fence about 130 m away (§13); a second spawns in the dark. |
| Facility door | Keycard swipe, the §13 line, end card (`stills/09-facility-door.png`) |
| Runtime errors | None (boot errors and console) |

### B. §10 budgets

Measured at night on the grounds unless noted.

| Budget | Measured | Limit |
|---|---|---|
| Frame time p95 | 7.0 ms (mean 6.9 ms), RTX 4050; Iris Xe PENDING HUMAN | 16.7 ms |
| Draw calls | 64 | 350 (Ridge); 400 (§10) |
| Triangles on screen | 438 k | 1.2 M |
| GPU memory | 253 MB | 900 MB |
| JS heap | 134 MB | 600 MB |
| Download | 1.73 MB brotli (`evidence/p2/size.txt`) | 6 MB |
| First frame and first playable | See A | 2 s; 8 s cold, 3 s cached |
| Audio CPU | 60 s of the full Ridge mix rendered in 5.9 s, about 10 % of one core (`evidence/p2/audio/report.json`) | 15 % |
| Terrain generation | 2.0–2.3 s in the worker; 0.03 s from cache | Behind the form |

### C. Audio (`node tools/p2-audio.mjs`, output in `evidence/p2/audio/`)

All checks pass:
- no clipping in 8 renders;
- the drone sits 12.0 dB under dialogue, with a further 4 dB duck while anyone speaks;
- radio band: 95.5 % of the energy inside 300 Hz–3.4 kHz (DECISIONS 90);
- tuning static falls 18 dB on station;
- rain follows dread (r 0.99);
- heartbeat timing within 0.65 ms, rising 34.6 dB as Resolve falls;
- the generated rooms reach their T60 within 20 %.

### D. Workstream evidence

- `evidence/p2/walkers/`: 40 px silhouettes, walking on twos, state trace, navmesh overlays.
- `evidence/p2/player/`: flashlight at night, ladder, batteries, run log.
- `evidence/p2/p1-regression/`: the P1 ink checks re-run after this phase's Sobel change. All 8 pass, with ink GPU p95 at 4.0 ms.

### E. Unit tests (`npm test`): 205 passed, 0 failed (`evidence/p2/tests.txt`)

19 files: story, beats, drive, terrain, vegetation, buildings, player, walkers, characters, audio, and P0/P1.

## Human gates: PENDING HUMAN

Kit: `evidence/p2/human-tests/INSTRUCTIONS.md`, with results in `RESULTS.csv`.

| Test | Pass rule |
|---|---|
| 1. The walk on an Iris Xe-class laptop | Reach the end card on foot; `frameStats().p95Ms` under 16.7 |
| 2. Choice 1, three runs | A non-player can tell help, take and leave apart from a screenshot |
| 3. Controller | Two-beat heartbeat that follows the heart rate; triggers pulse; the haptics switch stops it |
| 4. Desktop radio | Opens only on accept, stays on top, plays, and stops on Off and on close |
| 5. The date on the car radio | Written down with subtitles covered |

The P1 voice and ink kits (`evidence/p1/human-tests/`) still apply; P2 adds the presenter's voice to them.

## Self-review

1. **Would a screenshot pass as a printed graphic-novel panel?**
   - Mostly yes:
     - the drive through inked pines (`01`)
     - arrival at the fence (`02`)
     - the hut desk in the flashlight's pool (`03`)
     - Tess walking off with her pack (`05`)
     - the facility at night (`08`)
     - the end card (`09`)
   - Weakest: wide terrain at dusk, which flattens to mid-grey hatching in the distance, and the low-poly crowns on distant trees.
2. **Does every enemy and choice object read as a black silhouette at 40 px?**
   - Walkers: yes (`evidence/p2/walkers/silhouette-40px-strip.png`).
   - Tess reads as a dark figure with a light pack at play distance (`05`). Her and the keycard's 40 px crops were not made.
3. **Is every line intelligible with subtitles off?** Not proven:
   - The new presenter voice joins the P1 listening test.
   - Human test 5 checks the date.
4. **Does every choice change the world?**
   - Choice 1 sets Tess's pose: standing and walking with the pack after help, left behind after take or leave. The pack goes with Maren after take.
   - Its story flags are saved for her later scenes (P3–P4).
5. **Are the §10 budgets met?** Yes, every runtime budget on this machine (table B). The integrated-GPU frame time is open.
6. **Asset audit:** 9 files in `dist`, all code. Nothing is loaded at runtime but code (`tools/size.mjs`).
7. **81-route ending test:** from P4, when the later choices exist.

## Known issues

1. **No integrated GPU here.** The 7.0 ms p95 is an RTX 4050 number (DECISIONS 24); human test 1 decides.
2. **The first visit's drive stutters for about 35 s** while Tess and the hands are meshed on the GPU for the first time. The car slows rather than jumps. From cache, the drive is smooth (DECISIONS 82, BACKLOG 2).
3. **Tower 2's junction box sits on a slope.** Standing still to hold interact, Maren slides enough to lose focus. The run needed a second hold there, consistently. Fix candidates: a flat pad under each tower's foot (`terrain.padFootprints`), or holds that tolerate a small drift.
4. **The desktop radio's accept path is untested by automation.** Headless Chrome cannot open Picture-in-Picture windows; human test 4 covers it.
5. **The buildings' and vegetation's own stills** were not saved before those workstreams stopped (BACKLOG 3). Both appear in the play-through stills.
6. **Night spawning in the evidence run took 2 Walkers in 45 s.** The intervals are 18–40 s by design; the Walkers' own trace covers stalking, fleeing and catching.
7. **Evidence size:** `evidence/p2` is about 150 MB, mostly audio WAVs and the Walker video.
