# Art and build contract

Read GAME.md first. This file is the contract between the game code and everyone who makes models or sounds.

## Look
Clean, simple, slightly low-poly 3D shapes. **No outlines, no hatching.** Every surface carries a photo texture (CC0) with wear: scratches, dirt in corners, chipped paint, rust running down. The model says which one (`surface()` in common.py); the game lays it on (`src/world/surface.ts`). Large clear silhouettes, believable real-world proportions, small bevels that catch light. Cold blue night, deep shadow, white-blue snow, and **warm orange means safe**. Never use orange or strong yellow on anything that is not a safe light or a thing that leads to one. One rare red: only for danger or a stop sign-like marking.
Snow lies on the top faces of everything that stands outdoors: thick, soft, rounded, slightly overhanging caps, modelled as geometry (material `snow`).
It is 1987, a closed research station in the Appalachian mountains.

## Units and axes
- Metres, real size. Model in Blender with Z up and the **front facing -Y**. The exporter turns this into Y up, front facing +Z in the game.
- Origin on the ground at the centre of the footprint, unless the object table says otherwise.

## How to build
- One Blender Python script per model: `art/<group>/<model>.py`, using `art/common.py`. Rebuild with `art/build.sh <group>/<model>`.
- `finish()` in common.py bakes colour and soft shading into vertices, exports `public/models/<model>.glb`, and renders previews to `art/previews/`. **Open the previews and look at them. Fix what looks wrong and repeat**, comparing with the reference, until it is clearly recognisable and good. Expect three or more rounds for an important object.
- Use only palette materials via `mat("name")`. If a colour is truly missing, add it to your own script with `mat("name", hex, kind)`; do not edit common.py.
- Separate nodes: parts that move or are hidden must be separate objects with the exact names in the table, origin at the hinge or axle. Everything else: join into one object named like the model.
- Collision: add simple boxes named `col_*` (axis-aligned boxes, any rotation around the up axis allowed). They are never drawn. Needed for everything the player can touch. A doorway needs at least 1.0 m clear width and 2.1 m height.
- Markers: empties named `at_*` mark points the game uses.
- Triangle limits are in the table. The whole area must run in a browser.

## References
For **every object**, search online for real photographs or drawings of the real thing (Keenable or Firecrawl search tools, or web search) and look at at least one image where you can download it. Write in `art/refs/<group>.md`, per object: links, real dimensions used, and the 3 to 6 features that make it recognisable. References inform shape only. Never copy them into the project, never ship or trace someone's model or picture. Keep downloaded pictures in the scratchpad.

## Map (game coordinates: x east, z south, travel is north = -z, y up)
Road comes from (0, 300) to the car park at (0, 22). Fallen pine across the road at (0, 13). Fence line along z = 0 with the vehicle gate at x = 0. The guard hut stands **in the fence line** at (8, 0): front door on its south side (+z), back door on its north side (-z). A canal 4.3 m deep with sheer walls runs east-west at z = -24, from fence to fence; nobody can climb out of it. The bridge spans it at (6, -24). Generator shed at (-14, -36). Clearing with five figures around (18, -46). Lift house at (0, -72).

## Objects
### buildings
| Model | Size (w x d x h) | Triangles | Named nodes and markers |
|---|---|---|---|
| `guard_hut` | 5 x 4 x 3.2, walk-in, interior finished (desk, chair, shelf with film boxes, coat hook, wall phone, stove, calendar, window each side) | 14 k | `door_front` (hinge), `at_lamp` (ceiling), `at_stove`, `at_camera` and `at_note` (on desk), `at_film` (shelf), `col_*`. The back doorway is an open hole 1.1 x 2.15 m with `at_wall` at its floor centre |
| `false_wall` | 1.3 x 0.35 x 2.3 brick wall that fills the back doorway | 1.5 k | `col_wall` |
| `fence_panel` | 3 x 0.1 x 2.4 chain link with barbed wire top | 1.5 k | wires as thin geometry, large mesh spacing (about 15 cm) |
| `gate` | 6 wide, two leaves | 5 k | `leaf_l`, `leaf_r` (hinge origins), posts, `col_l`, `col_r` parented to the leaves |
| `lamp_post` | 5 m high, 1950s-80s industrial | 1 k | `bulb` (glow), `at_light` |
| `shed` | 5 x 4 x 3.2 corrugated metal, open doorway to the south | 6 k | `at_lamp`, `at_generator`, `at_fusebox`, `col_*` |
| `generator` | 2 x 0.9 x 1.3 diesel generator set | 7 k | `fan`, `lever`, `at_smoke` |
| `fusebox` | 0.5 x 0.18 x 0.7 | 1.5 k | `cover` (hinge), `at_fuse` |
| `bridge` | 2 wide, spans 7 along Y, timber with rails | 3 k | deck at z = 0, `col_deck`, `col_rail_l`, `col_rail_r` |
| `lift_house` | 8 x 6 x 5 concrete, sign ASHMOOR (geometry) | 9 k | `door_l`, `door_r` (sliding), lift car visible inside, `at_lamp`, `at_inside`, `at_tess_a` and `at_tess_b` (left and right of the entrance, outside), `col_*` |
| `brazier` | burning oil drum 0.6 x 0.9 | 1 k | `embers` (glow), `at_light` |
| `sign_ashmoor` | 2.4 x 2 road sign, wooden posts | 1.5 k | text as geometry: ASHMOOR RESEARCH STATION / CLOSED 1987 |

### nature (and the car)
| Model | Size | Triangles | Named nodes and markers |
|---|---|---|---|
| `car` | real 1980s boxy estate car (generic, no brand), full interior seen from the driver's seat | 22 k | `steering_wheel` (origin at hub, turning axis local Z), `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` (axle origins), `needle_speed`, `door_driver`, `at_eye` (driver's eye, left seat), `at_light_l`, `at_light_r`, `at_exit`, `col_*` |
| `pine_a`, `pine_b`, `pine_c` | 9, 13 and 17 m snowy conifers | 1.2 k each | `col_trunk`; must read as real spruces, not cones on sticks |
| `pine_far` | 13 m | 150 | for hundreds of distant copies |
| `dead_tree` | 8 m bare | 1.5 k | `col_trunk` |
| `fallen_pine` | 14 m lying along X across the road, root plate at one end | 4 k | `col_*` |
| `rock_a`, `rock_b`, `rock_c` | 0.8, 1.8 and 3.5 m | 600 | `col_*` |
| `stump`, `log_pile` | 0.6 m; 3 x 1.2 x 1.2 | 500; 2 k | `col_*` |
| `bush_snow` | 1 m | 400 | none |
| `snow_figure` | 0.9 x 0.9 x 1.85 human-like shape buried in snow; uneasy, faceless | 1.5 k | `col_body` |
| `ridge_far` | mountain silhouette ring, 700 m radius, peaks 90-220 m, open in no direction | 3 k | none |
| `reeds`, `ice_slab` | stream bed dressing | 300 | none |

### characters (and things held in the hand)
| Model | Size | Triangles | Named nodes, markers, animations |
|---|---|---|---|
| `walker` | 2.6 m, far too thin and tall, long arms, faceless, almost human | 12 k | armature; clips `idle`, `walk` (loop, 1.6 m stride pair), `run` (loop), `reach`, `frozen`; `at_eye` |
| `tess` | woman, about 35, 1.68 m, 1980s station parka with fur hood, wool hat, one arm in a sling | 14 k | armature; clips `idle` (cold, breathing), `talk` (small head and hand moves), `follow` (walk loop), `look_up`; real, sympathetic face |
| `frozen_man` | same height as `snow_figure`, frozen worker holding his open hand out | 8 k | static; `at_fuse` in the palm, `col_body` |
| `hands` | Maren's two gloved forearms and hands seen first person, origin at the eye, looking toward -Y | 9 k | armature; clips `rest`, `raise_camera`, `hold_camera`, `press_shutter`, `drive` (hands at 10 and 2 on a 38 cm wheel), `reach_out`; empty/bone `grip_r`, `grip_l` |
| `camera35` | 1970s-80s 35 mm SLR with flash, no brand | 4 k | `shutter_button`, `at_lens`, `at_finder` |
| `fuse` | industrial cartridge fuse 12 cm | 400 | none |
| `film_box`, `note`, `flashlight` | real size | 300 each; 1 k | flashlight `at_light` |

## Sounds
Everything is a real recording or built from one, licence CC0 or public domain only, each listed with link and licence in `art/refs/sound.md`. Silence is the base: no constant hiss, **no water or rain**. Ogg Opus or MP3 that plays in Chrome, Edge, Firefox and Safari, 48 kHz.

## Area 2: The Labs
Ground plan: `art/labs/plan.json` (rooms, doors, windows). Both the walls (`art/labs/shell.py`) and the game (`src/world/labs.ts`: lights, doors, sound, furniture tables) read it, so a room is moved in one place. x east, z south; the way goes north from the lift (0, 1.4) through the hall to the cross corridor (z -28.5), the sealed door (0, -30) and the service lift (0, -45).
- 1987. Mint tiles and cream paint in the halls, olive in the offices, pale blue in the sleep laboratory, bare concrete where only staff went. Forty years of damp: peeling paint, fallen ceiling boards, rust under every bolt.
- Light: red emergency lamps before the power, cold tubes after it (some are dying), and three warm lights that are safe: Tess's lantern, the night desk, Vorne's desk. Lamps do not shine through walls (`ROOMS` in `src/world/surface.ts`).
- Models: `art/labs/props_a.py` to `props_d.py` (one script, many objects, `ONLY=name`), `mold.py`, `echo.py`. References and the text on every paper: `art/refs/labs.md`.
- Written things carry the story and must agree with it: Dr A. Vorne, Tess Harlan (night technician), Helen Marsh (9, Subject 7), 19 November 1987, clocks stopped at 03:20.

## Areas 3 to 5: The Wards, The Core, The Echo
The full list of models, nodes, clips and sounds is the contract `art/refs/deep.md`. Ground plans: `art/wards/plan.json`, `art/core/plan.json`, `art/echo/plan.json`; the shells (`art/deep/shell.py`) and the walls of the game are both made from them, so change the plan, not the walls.
- **The Wards**: sea-green gloss paint, brown lino, warm lamps and candles. The chapel is the only warm-coloured big room.
- **The Core**: bare concrete, high and dark, one orange heart in the middle. The light goes out with every beat.
- **The Echo**: the Labs corridor without a scratch, a kitchen in evening light, then white: pale fog, snow, long soft shadows, and cabinets to the horizon.
- People: Tess, Carl, the father, Vorne, Helen (`art/deep/`). Monsters: the Echoes (`wraith`), the Still (`still_a`, `still_b`, `still_c`), the Archivist.
