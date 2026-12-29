# Areas 3, 4 and 5: every new model and sound

The contract between art, sound and code. **Names of models, nodes, clips and markers are fixed.** Sizes may change by a few percent.
Story: `GAME.md`. Plans: `art/wards/plan.json`, `art/core/plan.json`, `art/echo/plan.json`. House style, colours, kit: as in Area 2 (`ART.md`, `art/refs/labs.md`, `art/labs/_lab.py`).
Front of every object is -Y in Blender (+Z in the game). Origin on the floor in the middle of the object, or on the wall for things that hang. `col_*` boxes for everything she could walk into. `at_*` are empties. Things that glow use the glow material (k_glow) as an own node, so that they can be switched.
Budget: small thing 300 to 2 k triangles, furniture 2 to 6 k, big machine 10 to 25 k, shell 100 k at most, person or monster 12 to 20 k. All new files together at most 35 MB.

**Lessons from the user's last test, for everything here:** nothing may float when a part moves (a wheel sits ON the leaf that opens, as its child); hands hold things as real hands do; no room without something to look at; text on paper agrees with the story and does not explain too much; visible wear on everything; faces move.

## Shared story facts
Ashmoor station, 1987; now it is 1998, eleven years later. Dr. Elias (A. on old doors: "Dr. A. Vorne" stays as it is) Vorne, director. Tess Harlan, night technician. Nurse L. Penn. Subject 3 Ruth Abel, 61, fell asleep 2 November 1987. Subject 7 Helen Marsh, 9, 19 October 1987. Subject 12 Carl Reedish, 45, 14 November 1987. Thomas Cole, Maren's father, died 1987, chess player and clock mender. Clocks stopped at 03:20. The door code is therefore 7312 (Helen, Ruth, Carl). Do not write the code anywhere.

## Shells (role: prop-artist A)
| Model | From | Notes |
|---|---|---|
| `wards_shell` | `art/wards/plan.json` | looks: `wardhall` sea-green gloss paint to 1.4 m, dirty white above, brown lino with worn path, radiators, handrail along the walls, pipes; `dorm` tall windows-that-are-only-lightboxes (dead), iron columns; `dayroom` faded yellow, parquet; `bath` white tiles, floor drains, dry; `chapel` plain wood panel to 1.2 m, plaster, small round blind window behind the altar place (north is the door, altar at the SOUTH wall z -21.4); `treat` cold grey-green; `padded` canvas padding with scratches; `child` pale pink paper with small stars, half torn; `office`, `nurse` cream; `private` dark wood panels, carpet |
| `core_shell` | `art/core/plan.json` | `corehall` raw concrete 9.5 m high with ribs, big ducts and cable trays, crane rail, steel floor plates around the pit; the PIT is a real round hole (radius 6.4, 14 m deep, warm orange deep down) with an island column (radius 2.7); a railing around the pit at radius 6.7 except where the bridge lands (x -0.9 to 0.9 at the south) and around the island except the same; `pump`, `plant`, `cabin`, `cast` (casting moulds, dust), `tunnel` (low, pipes), `private` as in the Wards |
| `echo_shell` | `art/echo/plan.json` | `memory` = the Labs corridor (mint tiles, cream) but too clean and too even, as remembered; `vest` = bare dark room, both EXACTLY alike when seen from their own door; `home` = a kitchen of a small American house 1960s-70s, wallpaper, lino |
Door kinds: `leaf`, `cell` and `code` get a frame only (the game places the leaf model), `open` a frame without leaf.

## Big things of the Core (prop-artist A)
| Model | Size | Nodes |
|---|---|---|
| `core_heart` | stands on the island behind the chair, 2.4 m wide, 7.5 m high: glass and steel column full of amber light, magnetic-tape drums and ribs like a chest | `glow_core` (glow), `ring_1`, `ring_2`, `ring_3` (turn about the up axis), `at_light`, `col_` |
| `core_bridge` | steel bridge 1.8 wide, from its hinge 3.9 long, with rails | `span` (turns about x at the hinge; rotation 0 = lying flat, +Z of the game towards the hinge side; the game lifts it by 75 degrees), `col_deck`, `col_rail_l`, `col_rail_r` |
| `valve_station` | pipe stand 1.5 high, hand wheel 0.5 m at height 1.15 facing the front, dial above it 0 to 6 | `wheel` (turns about z), `needle` (rotation z 0 at number 0, minus 0.6 rad per number), `band_red`, `band_blue`, `band_yellow` (the game shows one), `col_` |
| `cabin_desk` | control desk 3.6 x 0.9, stands at the window | `needle_0` to `needle_2`, `lamp_0` to `lamp_2` (glow), `bridge_lever` (turns about x), `at_lever`, `col_` |
| `conduit_chair` | heavy chair with straps and a ring over the head | `band` (comes down 0.25 in y), `at_seat`, `col_` |
| `main_switch` | knife switch cabinet 1.2 x 1.9 with thick cables | `lever` (turns about x), `lamp` (glow), `col_` |
| `pump_big`, `transformer`, `tank_tall`, `cable_drum`, `tool_cart`, `locker_row`, `mould_rack` | real sizes, for cover in the hall and rooms (at least 1.9 high for pump, transformer, tank, lockers, mould_rack) | `rotor` in `pump_big`; `col_` |
| `core_growth_a`, `core_growth_b` | amber root-like growths, 2 to 3 m, for floor and wall | none |
| `rail_3m` | railing 3 m | `col_` |

## Small things (prop-artist B)
**Wards**
| Model | What | Nodes |
|---|---|---|
| `ward_door` | wooden leaf 1.05 x 2.1, two small panes, chipped paint, brass plate | same nodes and hinge as `lab_door` (`leaf`) |
| `cell_door` | steel isolation door 1.05 x 2.1, closed slit at eye height, bolt, lock | `leaf`, `bolt` (child of leaf, slides in x), `plate_1`, `plate_2`, `plate_3`, `at_slit`, `at_lock` |
| `code_door` | padded leather door 1.2 x 2.15 and, on the wall 0.95 m to the right of its middle at height 1.3, a lock with ten round push buttons in 5 rows | `leaf`, `key_0` to `key_9` (children of `lock`), `lock`, `lamp` (glow), `at_lock` |
| `ward_wall_false` | bricked-up doorway 1.5 x 2.3 x 0.25 | whole model dissolves; `col_wall` |
| `ward_counter` | reception counter 3.4 x 0.75 x 1.1 with bell and visitors' book | `col_` |
| `ward_bed`, `ward_bed_shape` | iron bed 0.95 x 2.0 with straps; the second with somebody under the sheet | `at_chart` at the foot; `sheet` in the second (own node) |
| `bed_child`, `doll` | small bed with a quilt; a worn cloth doll sitting | `col_`, none |
| `ward_screen` | folding screen on wheels 1.9 x 1.7 | `col_` |
| `cell_keys` | ring with three big keys, hanging from a hook | none |
| `cell_key` | one of them, 11 cm, for the lock (tip towards -Y) | none |
| `patient_file` | brown folder 24 x 32 cm with a photo clip and a name | `name_3`, `name_7`, `name_12` (the game shows one) |
| `nurse_book` | open book, handwriting | none |
| `ward_board` | board 1.8 x 1.1 with 12 rows: number, name, bed, a coloured tag; three tags black | none |
| `ward_plates` | door plates like `door_plates` | `plate_dorm`, `plate_day`, `plate_bath`, `plate_chapel`, `plate_treat`, `plate_records`, `plate_nurse`, `plate_private` |
| `candle`, `candle_stand` | candle in a tin holder; chapel stand with 12 | `flame` (glow, own node), `at_light` |
| `pew`, `altar` | bench 2.2; plain table with cloth | `col_` |
| `table_two`, `chair_wood` | small table laid for two, chess board pushed aside, a pocket watch; wooden chair | `watch`, `at_light`; `col_` |
| `bathtub_ward` | treatment tub with a canvas cover, dry | `col_` |
| `ect_unit`, `couch_treat` | treatment machine with dials on a trolley; leather couch with straps | `needle`; `col_` |
| `tv_stand`, `armchair_ward`, `table_games` | 1970s television on a stand; worn armchair; table with a draughts game | `screen` (glow); `col_` |
| `gurney`, `drip_pump` | wheeled bed for Carl (lying surface 0.72 high, 2.05 long); drip stand with a pump | `at_body`; `switch`, `lamp` (glow), `col_` |
| `radiator_old`, `linen_cart`, `medicine_cabinet`, `slippers`, `walking_frame`, `pill_cups`, `books_pile`, `picture_frame_wall` | dressing | `col_` where big |
**Core papers:** `valve_chart` (a chart on a board: three coloured pipes RED 4, BLUE 2, YELLOW 5, coffee stain), `vorne_diary` (open book), `helmet_hook` (row of hooks with helmets and coats).
**The Echo**
| Model | What | Nodes |
|---|---|---|
| `home_table` | kitchen table laid for three, one plate turned over | `col_` |
| `home_dresser`, `home_stove`, `home_window` | dresser with plates; stove; a window with evening light | `col_`; `pane` (glow) |
| `photo_family` | framed photo 40 x 30: father, mother, girl of nine | `girl` (own node), `girl_turned` (the same girl seen from behind) |
| `clock_tall` | long-case clock 2.0 | `hand_h`, `hand_m` (turn about z), `pendulum`, `col_` |
| `archive_desk` | desk 4.2 x 1.4 x 0.95, buried in paper | `col_` |
| `cabinet_tower` | leaning stack of filing cabinets, 5 m | `col_` |
| `door_alone` | a free door in its frame, 1.05 x 2.1 | `leaf`, `light` (glow plane behind the opening), `col_l`, `col_r` |
| `matches` | match box, half open | none |

## People and monsters
| Model | Artist | What | Clips |
|---|---|---|---|
| `wraith` | character A | 1.95 m, a long torn hospital gown that hangs in the air, thin arms, bowed head with wet hair and a face that is only an open hollow with folds; no legs, the gown ends in threads 0.15 above the floor. Bone `head` | `drift` loop 3 s, `call` loop 2.4 s (one arm beckons, head comes up), `burnt` once 1.1 s, `take` once 1.3 s (the folds of the face open, hands close around the viewer; made for a distance of 1.1 m) |
| `still_a`, `still_b`, `still_c` | character A | worker in overalls, nurse, patient: grey as dry plaster, cracked, dust in the folds, eyes closed or covered; 1.75 m. Bone `head` | five single poses `p0` (standing, hands over the face) `p1` (one step, head up) `p2` (arms half out) `p3` (arms out, mouth open) `p4` (right in front, hands at the viewer's throat), and `take` once 0.9 s from p3 to p4 with cracks opening in the face |
| `archivist` | character A | 3.1 m, bent under his own weight: a body of file drawers, folders and paper strips, long arms, on it the tired face of Vorne, too big. Bone `head` | `sit` loop, `rise` once 2.2 s, `stand` loop, `walk` loop 1.2 s, `point` once 1.2 s, `roar` once 1.6 s (drawers fly open), `take` once 1.2 s |
| `thomas` | character B | Maren's father, 64, cardigan, kind, tired; sits on a chair (seat 0.45). Bone `head`, `hand_r` | `sit` loop 5 s (breathes, blinks), `talk` loop, `look_up` once 1.2 s, `hand` once 1.4 s and holds (offers his right hand, palm up) |
| `carl` | character B | Carl Reedish, 45, big, shaven head with small round marks, ward pyjamas, blanket round his shoulders. Bone `head` | `lie` loop (on his back, origin under the middle of the body, back at height 0.72), `wake` once 3 s (sits up on the edge), `idle` loop, `walk` loop 1.3 s (heavy, 1.15 m per loop), `talk` loop, `seated` loop (for the chair, seat 0.48) |
| `vorne` | character B | Dr. Elias Vorne, 71, thin, white hair, cardigan and tie; small. Bone `head` | `sit` loop, `talk` loop |
| `helen` | character B | Helen Marsh, 9, long nightgown, short dark hair, calm; an ordinary child in ordinary clothes, 1.32 m. Bone `head` | `idle` loop, `wave` once 1.4 s |

## Sounds (role: sound-designer)
All late files (loaded with their area). Loops as in the existing engine. No water, no hiss, no constant rustle.
Themes for danger: `wards` (choir-like bowed glass, no melody), `core` (deep slow pulse), `echo` (the title theme, slowed and thin). Rooms: `ward` (long hall), `chapel`, `hall` (huge), `white` (outside without echo).
| Name | What |
|---|---|
| `wraith_near` loop | many people breathing in, very soft; follows it |
| `wraith_call`, `wraith_burn`, `wraith_take` | a drawn-out breath with a voice in it; paper burning and a gasp; the catch |
| `candle_light` | match and flame, 1.2 s |
| `cell_knock`, `cell_bolt`, `cell_open` | three knocks on steel and one from inside; bolt; heavy door |
| `code_key`, `code_wrong`, `code_open` | push button; dull buzz; lock and leather door |
| `pump_beep` loop, `pump_off` | drip pump: soft tick with a tone every 2 s; stops |
| `bed_creak`, `sheet_pull`, `file_open`, `keys_ring` | |
| `door_wood` | old wooden door with panes |
| `lamps_die` | row of lamps goes out from far to near, 2.4 s |
| `tv_noise` loop | very soft, 60 Hz hum and a far voice without words |
| `watch_tick` loop | pocket watch |
| `core_beat` | one heartbeat of the machine, 1.6 s, felt more than heard |
| `core_idle` loop | the machine far away; no hiss |
| `still_scrape` (4 variants), `still_crack`, `still_take` | plaster foot on concrete; one cracks; the catch |
| `valve_turn` loop, `valve_notch` | wheel under load; one number further |
| `horn_wrong`, `bridge_down`, `conduit_on`, `switch_break` | |
| `echo_door`, `echo_turn`, `echo_right`, `echo_wrong` | door of the endless corridor; the world turns over once; a wrong thing taken away; back to the start |
| `clock_tall_tick` loop | |
| `archivist_step`, `archivist_roar`, `archivist_paper`, `archivist_take` | |
| `fire_archive` loop, `match_strike` | |
| `white_wind` loop | almost nothing, wide |
| Letter voices | new `Voice` names: `father` (soft old typewriter, slow), `carl` (deep, uneven), `archivist` (heavy, many keys at once), `helen` (light, small); `echo` exists. A line with `wrong: true` has the wrong note |
| Music | `ending` (60 to 90 s, calm, for the last pictures; not a loop) |

## Pictures looked at for the machines and people of Areas 3 to 5

Only looked at. No picture is in the game, and nobody is modelled on a real person.

| For | Picture |
|---|---|
| Pump | Wikimedia Commons, `Warman_centrifugal_pump.jpg` (licence not checked) |
| Transformers | Alamy 3E4JRWD, Dreamstime 492647014 |
| Cable drum | Alamy 2C8YP80 |
| Father, Carl, Vorne, Helen | product photos of cardigans and nightgowns, old painted head studies |
