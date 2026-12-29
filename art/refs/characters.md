# References: characters and things held in the hand

Pictures were looked at while modelling; none is copied into the project. Built with `sh art/build.sh characters/<model>`.
`_kit.py` = sculpting and rig helpers, `_head.py` = face, eyes, hat (shared by `tess` and `frozen_man`). All clips run at 30 frames a second.

## walker (2.63 m standing straight, about 2.2 m as it stands and walks)
- Bog bodies and dried skin: https://en.wikipedia.org/wiki/Tollund_Man , https://en.wikipedia.org/wiki/Osterby_Man , https://en.wikipedia.org/wiki/Gebelein_predynastic_mummies
- Posture: grey heron https://en.wikipedia.org/wiki/Grey_heron , shoebill https://en.wikipedia.org/wiki/Shoebill , mantis https://en.wikipedia.org/wiki/European_mantis , gibbon https://en.wikipedia.org/wiki/Gibbon
- Bones: shoulder girdle https://en.wikipedia.org/wiki/Shoulder_girdle , serratus anterior https://en.wikipedia.org/wiki/Serratus_anterior_muscle , wasting https://en.wikipedia.org/wiki/Cachexia
- Walk and run: Muybridge 1887, https://commons.wikimedia.org/wiki/File:A_naked_man_speed-walking._Collotype_after_Muybridge,_1887._Wellcome_L0075727.jpg , https://commons.wikimedia.org/wiki/File:Man_in_pelvis_cloth_running_at_a_half-mile_gait_(rbm-QP301M8-1887-060).jpg
- Features: 1 neck pushed forward and lower than the hump of the back; 2 collar bones, shoulder blades and spine standing free under the skin; 3 deep ribs over a belly that is not there; 4 hands almost at the knees, fingers hooked; 5 skin torn into strips from arms, ribs and hips, always hanging straight down; 6 a face that dried while it was screaming: lids sunk on clouded eyes, lips drawn back from worn teeth, strings of skin across the open mouth.
- Open mouth of dried bodies: the mummies of Guanajuato https://en.wikipedia.org/wiki/Mummies_of_Guanajuato , "screaming mummy" of Deir el-Bahari (press pictures, popsci.com). Only the shape of jaw, lips and lids was used.
- Head: `_walkerhead.py` (own fine grid, bones and the function `face()` that every clip uses).

## mold (labs)
- Octopus stinkhorn, Clathrus archeri https://en.wikipedia.org/wiki/Clathrus_archeri : arms that burst out of a bud, wrinkled and chambered, dark slime on the inside. Raspberry-like body, legs as bundles of wires as before.

## echo (labs)
- Maren, same coat and gloves as `hands`. Hair with a centre part, combed over the skull and lying on the shoulders: `_head.parted_hair()`; living face: `_head.face_bones()`, `face_weights()`, `mimic()` (also used by `tess`).

## tess (1.68 m without the hood, 1.77 m to the tips of the fur)
- Woman in a fur hood, frost on the ruff: explorersweb.com, article on parka ruffs
- Fur ruff round a face: https://commons.wikimedia.org/wiki/File:Eskimo_woman_in_fur_parka_with_fur_trim_(4951753576).jpg
- Station parka of 1987 ("Big Red"): antarcticsurplus.com, Parka #78. Long to the thigh, large flap pockets, storm flap with snaps.
- Profile: https://commons.wikimedia.org/wiki/File:Profile_Photographic_Portrait_of_Blonde_Young_Woman.jpg
- Arm sling: https://commons.wikimedia.org/wiki/File:Image_from_page_108_of_%22The_operating_room_and_the_patient;_a_manual_of_pre-_and_post-operative_treatment%22_(1913).jpg
- Features: 1 fur ruff standing out round the face; 2 knitted hat with turned-up brim, brown hair escaping; 3 white sling, two bands to the neck, gloved hand out of its end; 4 tired eyes, worried brows, cold red cheeks and nose; 5 storm flap, big pockets, drawstrings; 6 laced winter boots.

## frozen_man (1.85 m, same as snow_figure)
- Same head and coat references as Tess, made male. Beard: press pictures of runners and skiers with frozen beards (dark at the root, white at the ends, icicles under the moustache), `_head.beard()`. Features: head bowed, eyes shut, iced beard, snow lying on every upward surface, one open palm held out, arm held in against the cold. `at_fuse` lies in the palm.

## fuse (knife-blade cartridge fuse), film_box (35 mm film carton), note (folded paper)
- Fuse: Cefco and Economy knife-blade cartridge fuses, photographs on eBay. Paper tube, brass caps, flat blades at both ends, printed band.
- `fuse` lies along X with its origin on the ground in the middle. `note` lies flat and is read from the front (-Y in Blender, +Z in the game).

## hands, camera35, flashlight
These were passed to another artist; these are only the references gathered before that.
- Cameras: Pentax K1000 143 x 91 x 48 mm https://en.wikipedia.org/wiki/Pentax_K1000 , Nikon FM 142 x 90 x 61 mm https://en.wikipedia.org/wiki/Nikon_FM , Canon AE-1 141 x 87 x 48 mm https://en.wikipedia.org/wiki/Canon_AE-1
- Hands: female hand length about 174 to 181 mm, breadth 76 to 80 mm.

## Movement
| model | clip | seconds | loops | speed over the ground that keeps the feet still |
|---|---|---|---|---|
| walker | `walk` | 2.500 (three double steps) | yes | 1.9 m/s (0.8 m a step) |
| walker | `run` | 1.533 (two double steps) | yes | 4.35 m/s (1.7 m a step) |
| walker | `idle` | 8.00 | yes | |
| walker | `reach` | 1.60 | no | made for an eye 1.5 m in front and 1.62 m up; the jaw drops at 0.75 to 0.85 s; steps forward by itself |
| walker | `scream` | 0.90 | no | |
| walker | `frozen` | 1.00 | still pose | |
| mold | `fold` / `ready` / `flinch` | 4.00 / 2.00 / 1.00 | yes | |
| mold | `open` | 0.60 | no | |
| mold | `crawl` | 0.900 (three double steps) | yes | 3.5 m/s (1.05 m a double step) |
| mold | `grab` | 1.20 | no | made for an eye 1.12 m in front and 1.62 m up; at 0.32 s the mouth is round the face |
| echo | `stand` / `press` / `walk` | 5.00 / 2.00 / 1.00 | yes / no / yes | walk 1.2 m/s |
| tess | `idle` / `talk` | 4.00 / 3.00 | yes | |
| tess | `follow` | 0.867 | yes | 1.52 m/s (at rate 1.7: 2.6 m/s) |
| tess | `look_up` | 3.00 | yes | up at 0.7 s, held to 2.3 s, back at 3.0 s |
