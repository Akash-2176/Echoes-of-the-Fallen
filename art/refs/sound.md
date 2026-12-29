# Sounds: where every file comes from

All sources are **CC0 1.0** or marked **Public Domain** by the person who recorded and uploaded them. The licence was read on each source page (Internet Archive item data, OpenGameArt licence box, GitHub README) on 2026-12-24. Nothing needed an account. No credit is legally required; it is given here anyway.
Check with `node tools/check-audio.mjs`.

Not used: BigSoundBank and direct Kenney pack downloads (both refuse automated downloads), Freesound (needs an account), and Internet Archive uploads of commercial libraries (Sound Ideas, Lucasfilm, Universal, Valentino) that are labelled public domain by people who do not own them.

## Sources
| Key | Recording | Author | Licence |
|---|---|---|---|
| **USC** | Hollywood film sound effects of the USC Cinema and Sunset Editorial collections. Items named below, each at `https://archive.org/details/<item>` | USC / Sunset Editorial, various film sound recordists | CC0 1.0 |
| A1 | [Wind blowing in a resonant space, Olivais](https://archive.org/details/aporee_26500_30591) | Carlos Santos | Public Domain Mark |
| A2 | [Howling Wind (electrical wires), Cornwall](https://archive.org/details/aporee_30717_35328) | uploader djake, radio aporee | Public Domain Mark |
| A3 | [Creaking tree 1, Vogelsang](https://archive.org/details/aporee_54309_62127) | Peter Cusack | Public Domain Mark |
| A4 | [Creaking tree 2, bass vibrations and groans](https://archive.org/details/aporee_54310_62128) | Peter Cusack | Public Domain Mark |
| A5 | [Crackling fire, Dartington](https://archive.org/details/aporee_27776_32009) | TonyW | Public Domain Mark |
| A6 | [Camp Fire, Buryanek State Recreation Area](https://archive.org/details/aporee_57170_65434) | Matt Todd | Public Domain Mark |
| A7 | [Portable electric generator, Ringaudai](https://archive.org/details/aporee_54079_61811) | Marius Paulikas | Public Domain Mark |
| A8 | [Camera Shutter Sound (Olympus E-1, a digital single lens reflex)](https://archive.org/details/CameraShutterSound) | A Clock in the Kingdom | CC0 1.0 |
| O1 | [42 Snow and Gravel Footsteps](https://opengameart.org/content/42-snow-and-gravel-footsteps) | Corsica_S, submitted by qubodup | CC0 |
| O2 | [Walking on snow sound](https://opengameart.org/content/walking-on-snow-sound) | IgnasD | CC0 |
| O3 | [Steps in wood floor](https://opengameart.org/content/steps-in-wood-floor) | mikeask (Mehmet Adil) | CC0 |
| O4 | [Fantozzi's Footsteps](https://opengameart.org/content/fantozzis-footsteps-grasssand-stone) | Fantozzi, submitted by qubodup | CC0 |
| O5 | [50 RPG sound effects](https://opengameart.org/content/50-rpg-sound-effects) | Kenney | CC0 |
| O6 | [Some sounds](https://opengameart.org/content/some-sounds-0) | Ziph | CC0 |
| O7 | [202 More Sound Effects](https://opengameart.org/content/202-more-sound-effects) | OwlishMedia | CC0 |
| O8 | [Mechanical Sounds](https://opengameart.org/content/mechanical-sounds) | BMacZero | CC0 |
| O9 | [Metal Interactions](https://opengameart.org/content/metal-interactions) | qubodup | CC0 |
| O10 | [SFX: Circuit breaker](https://opengameart.org/content/sfx-circuit-breaker) | CleytonKauffman | CC0 |
| O11 | [Door Open, Door Close Set](https://opengameart.org/content/door-open-door-close-set) | qubodup | CC0 |
| O12 | [100 CC0 metal and wood SFX](https://opengameart.org/content/100-cc0-metal-and-wood-sfx) | rubberduck | CC0 |
| O13 | [Old elevator door](https://opengameart.org/content/old-elevator-door) | sinny | CC0 |
| O14 | [Various Paper Sound Effects](https://opengameart.org/content/various-paper-sound-effects) | Luckius | CC0 |
| O15 | [Ghost breath](https://opengameart.org/content/ghost-breath) | qubodup | CC0 |
| O16 | [Tree Creaking](https://opengameart.org/content/tree-creaking) | Department64, submitted by AntumDeluge | CC0 |
| O17 | [Ice breaking/shattering](https://opengameart.org/content/ice-breakingshattering) | IgnasD | CC0 |
| O18 | [CC0 Deep Monster Roar](https://opengameart.org/content/cc0-deep-monster-roar) | trazzz123 | CC0 |
| O19 | [Fireplace Sound loop](https://opengameart.org/content/fireplace-sound-loop) | PagDev | CC0 |
| M1 | [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE): cello section, contrabass, violin section | Versilian Studios | CC0 1.0 |
| M2 | [Versilian Community Sample Library](https://github.com/sgossner/VCSL): Steinway B, bowed vibraphone, tubular bells, gong | Versilian Studios and contributors | CC0 1.0 |

## Files
Everything was cut, cleaned of rumble, offset and noise where needed, levelled and saved as 48 kHz MP3. "Real" means one recording, only cleaned. "Layered" means several real recordings of the same kind of thing. "Built" means real recordings changed into something they were not.

Many old USC tapes begin with a spoken label. Every excerpt was checked on a spectrogram so that no voice is left in.

| File | Kind | From | What was done |
|---|---|---|---|
| step_snow_1..6 | layered | O1, O2 | six cleanest steps, a little of O2 for the crisp top |
| step_wood_1..5 | layered | O3 for the floor, O5 for the boot | aligned on the hit |
| step_concrete_1..5 | real | O4 (stone) | softer top, very short room |
| step_run_breath_1..2 | real | USC `Red_Library_Voices_Women` R15-54 | noise removed |
| wind_far | real, stereo | A1 | everything above about 1.1 kHz removed, noise between the tones removed, quiet moments made truly silent, 60 s loop |
| wind_gust_1..2 | layered, stereo | A2, USC `SSE_Library_WIND` Whistling wind; good rumble | faded in and out |
| wind_gust_3 | layered, stereo | A1, same USC wind | faded in and out |
| trees_creak_1..2 | real | A3 | noise removed |
| trees_creak_3 | real | A4 | two groans placed one after the other |
| car_engine, car_engine_high | real | USC `SSE_Library_VEHICLES` Large car interior start & drive; speeds | slow and fast part of the same drive, 9 s loops |
| car_start | layered | USC `Red_Library_Cars_3` R04-16, car_engine | starter and catch, then our engine |
| car_stop | layered | USC `GOLD_TAPE_13_13.1_Cars` G13.1-06, car_engine | the real stop, our engine running down under it |
| car_door | layered | USC `SSE_Library_VEHICLES` Car door movement, `GOLD_TAPE_31_Doors` G31-14 | handle and opening, then the slam |
| tyres_snow | built | O1 | short pieces of the snow steps, slowed and laid close together, 8 s loop |
| handbrake | real | O6 | trimmed |
| hut_stove | layered | A5, O19 | darkened as if inside an iron stove, 16 s loop |
| brazier | layered | A6, O6 (low flame) | open and bright, 16 s loop |
| lamp_hum | real | USC `GOLD_TAPE_32_Electricity` G32-17 | dark, 3 s loop |
| lamp_on | built | O10, O8, lamp_hum | breaker slowed to a heavy clunk, then a dying buzz |
| door_open, door_close | layered | O11, USC `Red_Library_Creaks` R26-05 | latch and creak |
| paper | real | O14 | trimmed |
| pickup | layered | O5 | leather and cloth |
| gate_open | layered | O12, USC `Red_Library_Doors` R26-04, `GOLD_TAPE_27_Creaks` G27-02, `GOLD_TAPE_31_Doors` G31-42 | latch, swing, squeak, stop |
| generator_start | built | USC `GOLD_TAPE_13_13.1_Cars` G13-01 (starter), `SSE_Library_MOTORS` Large industrial generator starting up, O8, generator | starter slowed down, then the real run-up |
| generator | layered | the same USC generator, USC `GOLD_TAPE_40_Motors` G40-14, A7 | 10 s loop |
| fuse_in | layered | O9, O5, O10 | scrape, then click |
| lever | layered | USC `SSE_Library_VEHICLES` Car gear shift lever, O10, O8 | slowed a little |
| lift_doors | layered | O13, USC `SSE_Library_DOORS` Elevator doors or large metal cabinet | slide and latch |
| lift_run | layered | USC `GOLD_TAPE_32_Electricity` G32-14 Steady Elevator, G40-14 | slowed, whine lowered, 9 s loop |
| camera_raise, camera_lower | layered | O5, O8 | cloth, strap, small click |
| shutter | real | A8 | one frame; the same mirror slap slowed down under it for weight |
| film_wind | built | O6 (handbrake ratchet), O8 | ratchet teeth made small and fast; no free recording of a film lever was found |
| camera_empty | layered | O7, O8 | dry click |
| flash_charge | built | USC G32-14, O10 | the motor's own whine, pulled upwards |
| vanish | built | M2 gong, O15, USC `Red_Library_Voices_Women` R15-55, O5 | all backwards, rising, then a sudden stop and a soft thud |
| appear | built | O17, O16, O5, USC R26-05, USC `Red_Library_Footsteps_2` R10-35 | ice, wood and snow, slowed, settling |
| walker_step_1..4 | layered | USC R10-35 Footsteps in Deep Snow, O5 | slowed to two thirds, low weight added |
| walker_breath | built | USC `Red_Library_Voices_Mixed` R15-47, `Red_Library_Animals_Horses_2` R14-04, R26-05 | half speed, in-breaths backwards, breaks off too early, 13 s loop |
| walker_near | built, stereo | M1 contrabass, A4, M2 gong | two notes a semitone apart, swelling |
| walker_scream | built | USC `Red_Library_Voices_Men_2` R28-48, `Red_Library_Voices_Women` R21-30, `GOLD_TAPE_12_Animals` G12-18, `Red_Library_Animals_Misc` R19-13, O18 | all slowed and falling, dull top so that it does not hurt |
| walker_freeze | built | O17, O12, R28-48 | the scream is cut off, ice closes, wood ticks |
| caught | built, stereo | O5, O18, R15-54, M1, M2 | |
| heartbeat | real | USC `SSE_Library_HUMAN` Human heartbeat | cleaned, exactly one beat a second, 8 s loop |
| tension | built, stereo | M1 contrabass and cello, M2 bowed vibraphone, A4 | 28 s loop |
| relief, sting_soft | built, stereo | M1, M2 | |
| theme | built, stereo | M2 Steinway B, bowed vibraphone, bells; M1 cello | own composition in D minor, 86 s, ends in silence |

### Added after the first playtest (`art/sound/b5.py`)
| Name | Source |
|---|---|
| key_1..14, key_space_1..3, key_return | OpenGameArt, "Keyboard Soundpack #1", CC0: single strokes of a real mechanical keyboard |
| owl_1..3 | Internet Archive aporee_54452_62284, tawny owls, Guillaume Capsowl Voisin, public domain mark; put far away |
| raven_1..2, wolf_1..2 | US National Park Service, Yellowstone sound library, public domain; put far away |
| storm | Internet Archive aporee_21474_24981 (strong wind in trees, Abbotsbury) and aporee_34636_39813 (gusty wind), public domain mark; 24 s stereo loop |
| rustle_1..3 | Internet Archive aporee_50463_57554, reeds, public domain mark |
| sparks_1..3 | USC Optical Sound Effects Library, electricity, CC0 |
| generator_cough, phone_ring, phone_pick, film_load, snow_fall_1..2, ice_1..2, fall_thud, fence_1..2 | layered from the recordings listed above |

Typing speed, loudness and each person's machine, and the rooms, are made by `src/audio/sound.ts` itself.
Loop files carry 0.1 s of their own end in front and 0.1 s of their start behind, so that the engine can loop them without a seam in every browser. The loop lengths stand in `sound.ts`.

### Area 2, the Labs (`art/sound/labs.py`, added 2026-12-25)
All new recordings come from **USC** (the USC Cinema and Sunset Editorial collections on the Internet Archive, CC0 1.0; the licence field of every item used was read on archive.org). Item pages: `https://archive.org/details/<item>`. They were downloaded into `agent-sound/usc` next to `sound-src`, slashes and spaces in the names replaced by `_`. The other sources are those in the table at the top.
Spoken tape labels were left out by looking at the spectrograms of every excerpt.

| File | Kind | From | What was done |
|---|---|---|---|
| step_tile_1..5 | layered | USC `Red_Library_Footsteps_1` R10-05 Footsteps on Hard Tile Floor, `Red_Library_Footsteps_4` R30-17 Slow Hard Footsteps in Small Room; OpenGameArt "Different steps on wood, stone, leaves, gravel" (gravel), CC0 | aligned on the heel, a little grit |
| glass_crunch_1..3 | built | USC `SSE_Library_GLASS` Small & medium glass breaking, Small glass breaks; R30-17; OpenGameArt "100 CC0 SFX #2", rubberduck | some thirty very short pieces of real glass under heel and toe |
| tube_buzz | built | USC `GOLD_TAPE_32_Electricity` G32-17 | the hum's own tones rebuilt at fixed levels, no noise between them, 4 s loop |
| tube_start_1..3 | built | USC `SSE_Library_MECHANICAL` Metal clicks; tube_buzz | clicks made small, bursts of hum |
| breaker_on, breaker_trip | layered | O10, O12, O9; USC `SSE_Library_DOORS` Jail door squeak, `SSE_Library_ELECTRICITY` Huge hissing electric sparks; G32-17 | slowed; the trip ends with the hum running down |
| power_up | built | G32-17, USC `SSE_Library_MACHINES` Iron lung start & stop, O10 | the hum pulled up from a third of its pitch, relays far away |
| door_steel | layered | USC Jail door squeak, `GOLD_TAPE_31_Doors` G31-15 Small Metal Door, O12 | latch, hinge, soft stop |
| door_locked | layered | USC G31-39 Locked Door, O7 | the real rattle, metal clicks on its beats |
| door_unlock | layered | O10, O9, G32-17 | the magnet's hum ends, the bolt falls |
| sealed_open | layered | USC G31-45 Very Heavy Metal Sliding Door, `SSE_Library_DOORS` Electric garage door motor, `GOLD_TAPE_39_Miscellaneous` G39-14 Rubber Plunger, O10, O12 | the plunger is the rubber seal letting go |
| key_take_1, key_turn | layered | O7, O9, Metal clicks | |
| book_page_1..2 | layered | O14, O5 | slowed a little |
| tape_click | real | USC `Red_Library_Machines_2` R19-49 Old Tape Recorder On and Off, O10 | the key of a real old recorder |
| tape_run | real | the same R19-49 | its motor tones kept, its noise taken down by 24 dB, small ticks of the reels, 6 s loop |
| mold_breath | built | USC `SSE_Library_CREATURES` Werewolf; heavy breathing (one performer, no words), G39-14, R26-20 | half speed, dark, half of the loop is silence, 8 s loop |
| mold_scrape_1..4 | layered | USC `Red_Library_Metal` R16-43 Metal Rattling and Dragging, R04-50 Metal Scraping, R16-30 Large Metal Squeak | the squeak cut into stick and slip |
| mold_open, mold_settle | built | USC `Red_Library_Foley_Props_1` R12-62 Bridle and Leather, `Red_Library_Foley_Props_4` R26-20 Saddle Leather, R27-09 Sticks or Bones Break, R21-39 Nut Shells Breaking, G39-14 | leather, shells, a short suck of rubber |
| mold_shriek_1..2 | built | USC `SSE_Library_CREATURES` Creature scream (parrot), Small monster or bats screaming (gulls); `GOLD_TAPE_12_Animals` G12-35 Bats Chirping; `SSE_Library_METAL` Sliding metal scrapes | bent upwards, torn 38 times a second, everything below 650 Hz removed; no human voice in it |
| mold_crawl_1..5 | built | R27-09, R21-39 | three to six dry ticks |
| mold_burn | built | the two shrieks, R21-39, R12-62, R27-09 | slowed, breaking up |
| wheel_turn | layered | USC `SSE_Library_METAL` Metallic crank noise, R16-30, `Red_Library_Metal` R16-29 Squeaky Wheel | |
| hatch_open | layered | USC `GOLD_TAPE_45_Submarine_Effects` G45-30 Submarine Hatch Opening, `SSE_Library_AIR` Steam or fire extinguisher blasts, O12 | a real submarine hatch |
| purge | built | USC Steam or fire extinguisher blasts, O9, O10, O12 | three valves, the tone of the gas climbs while the flow dies |
| cell_hum | built | USC G45-25 Submarine Battery Charger | slowed, only its tones, 8 s loop |
| glass_tap_1..2 | built | USC `Red_Library_Impacts` R28-55 Thumps on Large Hollow Wooden Surface, "100 CC0 SFX #2" glass | no free recording of a hand on thick glass was found |
| settle_1..5 | built | Metal clicks, O12, USC `SSE_Library_METAL` Steel girders | put far away; mono |
| lift_arrive | layered | our lift_run running down, O12, USC `Red_Library_Impacts` R19-29 Large Metal Door, `GOLD_TAPE_39_Miscellaneous` G39-10 Metal Spring Stretching | |
| chase_low | built, stereo | M1 contrabass and cello, R28-55 as a drum | own composition, limping 3+3+2 pulse on E, 16 s loop |

Not made: `lantern`. A flutter that goes everywhere with the player on a short loop is the constant rustle the user does not want.

### Areas 3, 4 and 5 (`art/sound/deep.py`, added 2026-12-25)
New recordings again from **USC** (CC0 1.0, item pages as above), downloaded into `agent-sound/usc3`; the ones marked with \* are already in the list of Area 2. New instruments: **VCSL** wine glasses and **VSCO 2 CE** horn and viola section (Versilian Studios, both CC0 1.0, github.com/sgossner), in `agent-sound/inst`. All other sources are those in the table at the top.
Spoken tape labels were left out by looking at the spectrograms, with one intended use of them: `tv_noise`.

| File | Kind | From | What was done |
|---|---|---|---|
| wraith_near | built | USC `Red_Library_Voices_Mixed` R15-52 Man Breathing In and Out, `Red_Library_Voices_Women` R15-55 Woman Breathing | 21 breaths in at different heights, two groups, silence between them, 10 s loop |
| wraith_call_1..2 | built | USC `Red_Library_Voices_Women` R21-31 Woman Moans; R15-52 | a falling voice at three heights under a long breath out |
| wraith_burn | layered | USC R17-48 Paper Crumpling, R09-73 Campfire Crackle, R09-72 Lighting of Torch, `GOLD_TAPE_28_29_30_Crowds` G29-58 Woman Gasps | |
| wraith_take | layered | USC `Red_Library_Crowds_Indoor_2` R27-20 Small Crowd Gasps; the breaths above | the blow is at 0.5 s |
| candle_light, match_strike | layered | USC `Red_Library_Foley_Props_1` R16-13 Match Being Struck and Lit, `Red_Library_Fire` R09-67 | two different matches |
| cell_knock | built | USC G17-14 Several Big Metal Hits\*, R15-07 Metal Clangs and Hollow Hits\* | knocks at 0, 0.23 and 0.47 s, the answer from inside at 1.15 s |
| cell_bolt, cell_open | layered | USC R04-50\*, Jail door squeak\*, R19-29\*; O10, O12 | |
| code_key, code_wrong, code_open | layered | O9, O10; USC `GOLD_TAPE_19_20_Bells_Buzzers` G20-36 Short Buzz, `SSE_Library_DOORS` Short door latch, R26-20 and R12-62 leather\*, G31-29 | |
| pump_beep, pump_off | built | USC `SSE_Library_MACHINES` EKG heart rate of 44 BPM, Metal clicks\*, G32-17 | the tone lowered to 784 Hz and softened; ticks are metal, nothing drips; 4 s loop |
| bed_creak_1..2 | layered | USC `Red_Library_Machines_1` R10-13 Bouncing on Squeaky Bed, `GOLD_TAPE_24_Body_Falls` G24-05 | |
| sheet_pull, file_open, keys_ring | layered | USC R26-10 Shaking Heavy Cloth, R19-10 Sheet of Paper, R09-42 Key Jingle\*; O5, O7, O14 | |
| door_wood | layered | USC R09-23 Door Open and Shut with Knob, G31-29 Glass Pane Door; aporee 54310 (tree creak); O13 glass | |
| lamps_die | built | O10, Metal clicks\*, G32-17 | 18 tubes, 0.12 s apart, last one at 2.04 s |
| tv_noise | built | G32-17; the tape labels of R17-42, R19-10, R09-72 | 60 Hz hum; the speech runs backwards and has nothing above 620 Hz, so no word is left; 8 s loop |
| watch_tick | built | USC `Red_Library_Machines_2` R28-23 Clock Ticking | single beats laid out at 5 a second, 4 s loop |
| core_beat, bed_core | built | R28-55\*, VCSL gong, M1 contrabass and cello, sines | bed_core has the beat of core_beat, 1.6 s; 16 s loop |
| core_idle | built | USC G45-17 Hum in Conning Tower\* | only its tones, half speed, 12 s loop |
| conduit_on, switch_break | layered | O10, O12, G32-17, USC Huge hissing electric sparks, R19-29\*, `SSE_Library_CERAMICS` Pottery falls and breaks | |
| horn_wrong | layered | USC `SSE_Library_HORNS` Fog horn with echo, `GOLD_TAPE_37_Horns` G37-08 Ship Horn | one blast of 2 s, the pitch gives way |
| bridge_down | layered | USC `Red_Library_Doors` R27-47 Drawbridge Opens, R18-08 Drawbridge, `Red_Library_Foley_Props_5` R27-41 Metal Gear Rattles, Steel girders\*, R19-29\*; O12 | lands at 4.75 s |
| still_scrape_1..4 | layered | USC R10-38 Shoes Scraping\*, `GOLD_TAPE_43_Seismic_Effects` G43-05 Small Rockslide, `SSE_Library_ROCKS` Heavy stone, `Red_Library_Foley_Props_4` R26-22 Hitting Objects on Stone Wall, R16-43\* | a short grind, then the foot is set down |
| still_crack, still_take | built | Pottery falls and breaks, R26-22, Heavy stone; M1 contrabass | the blow of the catch is at 0.36 s |
| valve_turn, valve_notch | layered | USC Metallic crank noise\*, R16-30\*, O9, O10 | 4 s loop |
| echo_door | layered | Short door latch, R09-23, G31-29 | the same door once more from the far end, 0.62 s later |
| echo_turn, echo_right, echo_wrong | built, stereo | VCSL gong and wine glasses, M1 contrabass, aporee 54309, O5, O12 | the turn lands at 2.1 s |
| clock_tall_tick | built | USC `Red_Library_Machines_2` R20-16 Mechanical Clock Tick-Tocks, R28-55\* | slowed, one beat a second, 4 s loop |
| archivist_step_1..3, archivist_take | layered | USC R16-38 Drawers Open Shut\*, `SSE_Library_DOORS` large metal cabinet latches, R22-37 Wooden Drawer Slide, R17-42 Paper Rattling, O5, O12 | the blow of the catch is at 0.42 s |
| archivist_roar | layered | "CC0 deep monster roar" (OpenGameArt), USC Dragon screams\*, R16-38, M1 cello | nine drawers fly open, faster and faster |
| archivist_paper_1..2 | layered | R17-42, USC R18-58 Crumple Heavy Paper, O5 | |
| fire_archive | built | USC `Red_Library_Fire` R30-09, R09-73 | the draught only below 520 Hz, the cracks laid in one by one, 12 s loop |
| white_wind | built, stereo | aporee 26500, USC `GOLD_TAPE_55_56_Weather-Wind` G55-12 Moaning Whistle Wind | nothing above 800 Hz, falls away on each side at its own time, 24 s loop |
| bed_wards | built, stereo | VCSL wine glasses | own composition: D and A, with E flat and B flat leaning on them; 24 s loop |
| bed_echo | built, stereo | VCSL piano and wine glasses, VSCO violas | the first two lines of `theme` at two thirds of the speed, thin and out of tune; 28 s loop |
| ending | built, stereo | VCSL piano and bowed vibraphone, VSCO cello, violas, horn | own composition: `theme` in the major |

Looked at but not used: `GOLD_TAPE_25_Clocks`; that item states no licence on archive.org.
