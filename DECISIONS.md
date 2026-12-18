# Decisions

Choices the design document does not settle, one line of reasoning each. Newest at the bottom.

## P0 Foundation

1. **Project location: `echoes/`, beside the earlier prototype.** The repository root already holds a CDN-based three.js prototype (`index.html`, `js/`); building in a subfolder keeps it intact and avoids two `index.html` entry points fighting.
2. **Hershey source files: `futural.jhf` (simplex), `scripts.jhf` (script), `rowmant.jhf` (triplex) from github.com/kamalmostafa/hershey-fonts.** These are the original .jhf glyph sets; only the glyph data is used (permissive licence), never the project's GPL library code. `tools/build-hershey.mjs` embeds them verbatim as strings in `src/text/hershey-data.ts`, so they stay traceable.
3. **Hershey metrics: cap height is 21 units (y -12 to +9), baseline at y = 9.** Text sizes in code are cap heights in CSS pixels; this matches the roman sets and keeps layout readable.
4. **Ink pressure and wobble for 2D lettering come from seeded 1D value noise per item.** Redraws (resize, focus) are pixel-identical, and every page is deterministic from the world seed.
5. **Paper base colour `#ECE5D3` and interface ink `#111417`.** The document gives zone colours but no paper colour; a warm bone reads as old paper. The ink is the Ridge ink from §5, the first zone the player sees.
6. **Interface pages (consent form, requirement page) are drawn with a 2D canvas, not WebGPU.** The requirement page must work where WebGPU does not, and the consent form must be on screen in under 2 s while three.js still loads. The TSL paper pass for the 3D frame comes with the ink pipeline in P1.
7. **Consent form accessibility: a visually hidden HTML form mirrors the drawing.** Screen readers and keyboards get real checkboxes and a real button; the canvas is `aria-hidden`. No system-font text is ever painted.
8. **Signature written on the form is "Maren Cole" in Hershey script.** The player signs as Maren, who is the one going in; it previews the handwriting style from §5.
9. **Settings footer omitted from the consent form in P0.** The document says the form can be reopened from Settings; there is no Settings screen until P5, and the form must not promise what does not exist yet.
10. **Capability check: Chrome is detected from User-Agent Client Hints brands "Google Chrome" or "HeadlessChrome".** Headless Chrome is the same browser under automated test; Chromium-based browsers without the Google Chrome brand are refused, as §10 names Google Chrome only.
11. **The renderer refuses three.js's automatic WebGL fallback.** `WebGPURenderer` silently falls back to WebGL2; §10 says there is no fallback renderer, so the backend is checked after `init()` and anything but WebGPU shows the requirement page.
12. **three.js is loaded as a lazy chunk.** The entry chunk (boot, consent form, Hershey data, save system) is 45 KB raw, so the first frame never waits for the 812 KB renderer chunk. This also starts the §10 "one entry chunk plus lazy chunks" layout.
13. **Fixed simulation step 1/60 s, frame clamp 0.25 s.** Matches the 60 fps target; the clamp stops a spiral after a tab stall. Both live in `tuning.ts`.
14. **PCG32 streams: state from the world seed, increment from an FNV-1a hash of the stream name.** Different names give different increments, so streams are independent; verified against a BigInt transcription of `pcg32_random_r` and the published demo vector.
15. **Save database layout: stores `saves`, `photos`, `meta`.** Photos are separate records referenced by id (§11). The IndexedDB version (store layout) is separate from the save-data schema version, so migrations of the data never require a store upgrade.
16. **Saves are validated on write as well as on read.** A bad save never reaches disk, which keeps "never silently broken" true in both directions.
17. **A new-game autosave is written when the consent form is signed.** §4 autosaves at each level start, and signing starts the opening drive (Level 1).
18. **Immersion requests run in this order inside the Sign click: audio, raw pointer lock, fullscreen, then keyboard lock.** Pointer lock and fullscreen both start before any `await`. Pointer lock goes first because `requestFullscreen` consumes the click's transient activation (found in the headful P0 run). Keyboard lock waits for fullscreen, which it needs. If raw pointer lock is refused, standard pointer lock is tried, then once more after fullscreen; after that, a click on the game asks again.
19. **Test and evidence tooling: Vitest, fake-indexeddb, puppeteer-core (dev dependencies only).** Vitest runs the unit tests in Node; fake-indexeddb gives Node a spec-compliant IndexedDB for save tests; puppeteer-core drives the installed Chrome for screenshots, timing and the real-browser save round trip, without downloading another browser. None of them ship in `dist`.
20. **Interpretation of "no magic numbers".** Gameplay, timing, budget, colour and audio values live in `tuning.ts` with their section. Page-layout geometry of a single interface page (margins, text sizes on the consent form) stays next to the layout code that uses it, because it is not tuning and moving it would make the layout unreadable.
21. **Boot facts are exposed on `window.__echoesBoot`.** It holds only timings, capability results and save state for the automated evidence run; nothing in it leaves the device.
22. **The adapter request passes no `powerPreference`.** Chrome on Windows ignores it and logs a warning (crbug.com/369219127); without it the console stays empty through boot, sign and reload.
23. **`--low-power` means the page requests `powerPreference: 'low-power'` (URL `?power=low-power`). It does not use Chrome's forcing switch.** The forcing switch (`--use-webgpu-power-preference=force-low-power`, kept behind `--force-low-power`) leaves a machine without an integrated GPU with no adapter, so nothing could be measured. Every report names the GPU actually used, from the WebGPU adapter info and the host's display-adapter list (`tools/host-gpus.mjs`).
24. **The build machine has one GPU, an NVIDIA GeForce RTX 4050 Laptop GPU, and no integrated GPU.** Low-power runs therefore run on the discrete GPU. Frame times are reported as measured on it, and the §10 reference-laptop (Iris Xe) check stays open until it can run on one.
25. **The Hershey acknowledgement ships with the font data.** The data's use restriction requires the credit to travel with it, so `HERSHEY_ACKNOWLEDGEMENT` is generated next to the glyph strings and kept in the entry bundle by `window.__echoesBoot.credits`. The licence text is copied to `tools/hershey-src/LICENSE-hershey.txt`.
26. **Evidence output folders are named by run mode:** `evidence/pN/` for the default headless run, and `evidence/pN/<headless|headful>[-lowpower][-forced]/` for the others, so no run overwrites another.

## P1 Ink and voice

27. **The Klatt synthesizer is one pure TypeScript module (`src/audio/worklets/klatt-synth.ts`) used by both the AudioWorklet and the Node tests.** Structure after Klatt (1980) and chdh/klatt-syn (cascade with nasal pole/zero and five formants, parallel fricative bank, lip-radiation difference), with a Rosenberg glottal pulse. Because it is pure, a worklet render can be compared to a direct render: they are bit-identical, and the golden hashes in `tests/golden/` pin every P1 line.
28. **Phoneme targets use the ARPAbet set with Klatt's published formant table; names of the game (Ashmoor, Vorne, Tess, Lake Hollow…) come from `lexicon.ts`; every other word goes through letter-to-sound rules in `g2p.ts`.** No pronouncing dictionary is shipped: the lexicon holds only words the rules get wrong.
29. **Voice profiles are the §8 table; values the table does not give (breathiness, fry, tremor, formant scale per character) are named in `tuning.ts` as human-tunable.** A failed listening test means editing numbers there.
30. **Carl's mid-sentence voice switch is written in the line as `{n}` markers** (n = which of the four voices takes over). The writer controls where the switch falls: the new voice's profile applies from the marked sound on, and the formant and pitch tracks glide into it across the segment boundary.
31. **Thomas Cole's hum is sung two octaves below the written notes** (`HUM_TRANSPOSE_OCTAVES`). §8 gives the notes A4 to G4, which is out of a man's humming range; the melody is unchanged.
32. **The P1 evidence lines for Tess, Carl and Vorne were chosen to fit §14's rules** (14 words or fewer, the speakers' situations in §13). They are evidence lines, not final script; the Ink story files (P2 onward) own the script.
33. **An offline Windows speech recognizer is used as an automated intelligibility proxy (`tools/asr-check.ps1`), never as a gate and never in the game.** It is a harsher listener than people on synthetic speech; the five-listener test in `evidence/p1/human-tests/voice` decides.
34. **The ink pipeline lives in `src/render/ink/pipeline.ts`, an extra file beside the seven named pass files.** The passes stay one per file as the architecture lists them; the pipeline only wires them in the §5 order, with a `stage` uniform that cuts after any pass for evidence.
35. **Hatching is pinned to the view sphere, not to screen space or object UVs.** Lines are evaluated on two latitude-longitude frames blended near the vertical, with a whole number of cycles per turn, so they never swim when the camera turns and never pinch at a pole. Verified by reprojection in `tools/p1-ink.mjs`.
36. **The viewfinder negative is a luminance negative, not an RGB inversion.** RGB inversion of warm paper gives navy; inverting luminance keeps the zone's ink hue on dark paper, as §5's "white lines on black" intends.
37. **Echo bleed (pass 9) thresholds a blurred line mask, jittered by the paper grain,** so the bleed spreads like ink into paper fibres instead of a smooth glow.
38. **The low-Resolve look (not specified beyond "dread") is: boil 2.2 times stronger, a ghost line offset 3.5 px at 45 % strength, a heavy vignette, and shadow bands pushed darker.** All four are numbers in `INK.lowResolve*`.
39. **Chrome's console notice that Windows ignores `powerPreference` is filtered from the "console clean" checks and recorded in each report's `platformNotices`.** It is a platform notice, not an error of the game.
40. **Development pages live in `lab/` (`ink.html`, `face.html`).** They drive the real modules for evidence tools; Vite builds only `index.html`, so nothing in `lab/` reaches `dist`.
41. **Live documents: the HTML-in-Canvas 2D path (`drawElementImage` into a 2D canvas, uploaded as a texture), not `drawElementImageToTexture`.** The direct WebGPU upload returned empty textures in Chrome 158; the 2D path paints the DOM, its selection highlight and find highlight. When HTML-in-Canvas is missing, the page's ink is drawn straight into the canvas and the article stays in the page for find and screen readers (§17 risk mitigation).
42. **The page text is real HTML, laid out by line: each written line is one absolutely positioned box holding transparent inline spans whose letter-spacing matches the Hershey glyph widths.** Selection, Ctrl+F and screen readers use it; the browser's serif font only measures the spans and is never painted (no system-font text in 3D). Lines are boxes rather than individually positioned words so that find matches phrases within a line.
43. **The marching-cubes case table is derived in code by tracing face loops, not copied from a published table.** GPU meshing writes edge ids with a sort key and the CPU sorts them, so the GPU output is deterministic and checked triangle-for-triangle against the CPU reference.
44. **Meshing helpers live in `src/gen/mesher.ts` (an extra file next to `sdf.ts`).** It holds marching cubes, welding, quadric simplification (with per-vertex importance and locking) and baked AO, shared by every SDF generator.
45. **The Weeping Angel gets a veil, wings, hands and feet beyond the §12 worked example, for 35 primitives**, inside §12's 20 to 40.
46. **Faces (§7, §12): an SDF head of about 30 primitives driven by 30 named controls (each -1 to 1).** The document names the controls, not their ranges; the ranges and the six character presets are in `tuning.ts` (`FACE_PRESETS`).
47. **The mouth is carved, not split.** A slit between the lips opens into a carved cavity, so the lips part on their own topology. The cavity walls are drawn as spot black, with teeth and a tongue inside. Splitting the mesh along the lips was tried first and dropped: at 2.8 mm cells the slit has too few shared vertices to split cleanly.
48. **The 12 visemes are weight vectors over eight blend shapes** (jaw, wide, round, tuck, press, upper lip, brow raise, brow furrow), stored as relative morph targets. Shapes are reached 60 ms after a phoneme starts, with the move beginning 30 ms early (coarticulation). The contour hull shares the head's morph weights.
49. **Spot blacks: dark hair, brows, irises and the open mouth are written into the hull channel and drawn as solid ink.** The ink bands deliberately ignore most albedo, so dark features would otherwise vanish. Grey hair (Thomas, Vorne, Ruth) is shaded and hatched like skin.
50. **Age lines are drawn as pen strokes in the skin shader, not carved.** Creases carved into a 2.8 mm mesh became jagged trenches filled with ink.
51. **The lips are locked during mesh simplification** (they keep full marching-cubes detail); the eyes' error is weighted 400 times. Without the lock, the simplifier collapses the flat walls of the slit.
52. **The production entry (`main.ts`) does not change in P1.** P1's gate is on the test scene, so the ink pipeline, faces, documents and voice reach `dist` when `main.ts` starts Level 1 in P2.
53. **Lip-sync proof is measured, not just shown.** The ink between the lips in each frame must track the face model's lip gap (r over 0.8). The modelled opening must correlate with the voice's loudness, best within one frame of zero lag. The lips must shut on every M, B and P of the line.
54. **Creatures are drawn as black silhouettes: their shadow and mid bands are solid ink, and only the lit side shows paper and hatching** (G-buffer flag `id.a = 0.75`, set by `silhouetteInk`). The Angels' grey marble otherwise read as a pale outlined shape at 40 px, failing self-review question 2. The viewfinder evidence check now tests the negative by per-pixel luminance correlation and median, because a black silhouette turns into a large white area in the negative and skews the mean.

## P2: The Ridge

55. **Ink is compiled at build time by a Vite plugin (`tools/lib/vite-ink.mjs`).** An `.ink` import yields the story JSON and the declared variables; only the inkjs runtime ships. Tally weights are not written in the script: Ink calls `EXTERNAL tally_delta(choice, option)`, bound by the story bridge to `TALLY_DELTAS` in `tuning.ts`.
56. **The game enters the Level 1 knot through named stitches, and a choice is taken by its label when Maren acts on the object that carries it.** Tess's hand is Help and her pack is Take. Walking away is Leave: Tess calls out once (`tess_warn`) when Maren starts to go, and the choice locks if she keeps walking.
57. **Tess is mid-forties (§7).** Her "last shift" was the last shift of the caretaker contract that patrolled the sealed site, not 1987. She walked its halls at night for two years, which is also why she has a Night Shift Pass (SQ-03).
58. **Radio text.** Vorne's four-line loop is the storyline's warning, and SQ-02 restores a fifth line: "If Maren Cole hears this... I chose this mountain because of you." That line ties to D-05. The presenter is on a fictional station, Hollow County Radio, and names Friday, the twenty-third of October, twenty twenty-six (D-01).
59. **The Ridge map is 1792 m square: 7 x 7 chunks of 256 m, 3.2 km² (§2 "about 3 km²").** The road climbs about 1.4 km from the southern valley to the gate. The grounds sit on a saddle at 262 m below a northern crest. The four towers stand on raised summits, and Lake Hollow lies in a western basin. The coordinates are in `RIDGE_LAYOUT`.
60. **Terrain is fractal noise and droplet erosion on a 2 m grid, upsampled bicubically to the 1 m grid with 1 m detail added.** The road and the building pads are then cut in. The road's profile is half a steady ramp and half the ground, with its grade capped at 11 % by clamping both ways.
61. **The terrain is drawn as instanced 32 x 32-quad patches on a quadtree (CDLOD) in one draw call.** Level 0 has 1 m spacing and each level doubles it. Vertices geomorph toward the next level, so levels meet without cracks. Heights come from the same 1 m field physics uses, read in the vertex shader. Normals are a mipmapped texture, so far terrain does not shimmer.
62. **The Sobel depth term is now a second difference across the centre (plus a weak first-derivative term).** A plane seen at a grazing angle has a large first derivative and was filling hillsides with ink. A second difference is zero on planes and still fires on silhouettes and creases. This applies to every zone.
63. **Fog distances and the edge fade are per zone (`ZONE_FOG`).** The Ridge sees 420 m at dusk and 170 m at night. A paper exposure value darkens the drawing at night, to 0.62.
64. **Dusk is one low sun (7° falling to -5°, west-south-west, with shadows) and then moonlight from the east.** The fog darkens toward night. Shadow Walkers come out when night passes 0.85.
65. **Rain is drawn as ink strokes written to the G-buffer's line channel**, in a box that travels with the camera. Fog thins them like any other line. The amount follows the dread stem.
66. **Ridge generation runs in a worker (`src/gen/world.worker.ts`), cached in OPFS under the terrain generator's version.**
67. **The opening drive follows the graded road with a corner-aware speed profile, about 132 s from the valley to a stop 22 m short of the gate.** If the player never turns the dial, it slips to the presenter's station at 52 s.
68. **Terrain receives shadows but casts none.** With the sun at 7° and falling, terrain shadows run hundreds of metres, past any shadow map the low-power budget allows, and end on a straight line at its edge (seen on Lake Hollow). Slopes facing away from the sun already darken through their normals. Trees, rocks, buildings and characters still cast shadows. This also removes the terrain's shadow draw.
69. **Lake Hollow's water is a flat disc at the lake level, with rain rings drawn in the line channel.** Each 1.6 m cell holds one ripple site with its own phase, active in proportion to the rain. Rings fade out by 26 m, where they would be thinner than a pixel. A low roughness (0.07) keeps the sun's reflection to a small glint rather than a sheet.
70. **A choice waiting on a physical object stays open while other stitches run.** `StoryBridge.run` re-enters the choice's stitch silently afterwards. The radio loop and save points can play while Tess waits for Maren's answer, and walking away after her warning is still the Leave choice.
71. **Maren is "in the dark" when she is outside every lit volume. Her own flashlight does not make her safe.** Walkers see her from 32 m with it on, against 18 m with it off. It repels only the Walkers held in its cone, so one behind her can still catch her. Inside a lamp's light she cannot be seen or caught.
72. **A Walker's lit time toward Despawn adds up over its whole life** (a lamp, or the beam with line of sight). The 0.3 s repel hold resets whenever the beam leaves it.
73. **Wander and Stalk paths use only dark navmesh polygons; Flee may cross lit ones to get out.** A polygon touching a lamp's sphere is lit, so any point on a dark polygon is outside every lamp. Polygons not connected to the grounds are disabled (roofs, pockets).
74. **Walker random points come from the seeded `walkers` PCG32 stream** (a polygon chosen by area), not Detour's generator, so a run is reproducible.
75. **A Walker is seven rigid SDF parts with overlapping ball joints, one InstancedMesh per part:** 7 draw calls for any number of Walkers. They have no contour hull (instanced meshes take none). The silhouette fill and the Sobel edges outline them.
76. **Walkers move on twos:** the whole figure, root position included, is sampled at 12 Hz from the simulation clock and held in between. Joint angles carry seeded value noise.
77. **Navmesh build:** terrain sampled at 4 m, 0.6 m voxels, 19.2 m tiles, 42° slope, 2.0 m clearance (Walkers stoop under doorways), over 700 × 700 m around the grounds. It is cached as Detour bytes. Feet follow the 1 m terrain.
78. **Walkers wander at 0.45 × 3.2 m/s; Stalk and Flee run at 3.2 m/s.** The scripted first fence crossing ends early if Maren comes within 60 m.
79. **Despawn is a 1 s screen-dither dissolve** driven by a per-instance presence value.
80. **Level 1 waits only for what the drive needs.** Before the loop starts it builds the terrain renderer, buildings, props, vegetation and physics. The audio and car radio come next (the radio comes on 3 s in), then the trunk and rock colliders, the Walkers' navmesh and bodies, Tess and Maren's hands. All of these build during the 132 s drive (§10 "streams the Ridge in as the car climbs"). A beat that needs a late piece waits for it. Measured first playable: 3.0 s cold and 1.4 s cached, against 8 s and 3 s.
81. **The level builds while the signature is being written.** The frame loop starts when both are done.
82. **A first visit stutters during the drive** while Tess (about 19 s) and the hands (about 16 s) are meshed on the GPU for the first time. The car runs on the frame clock, so it slows rather than jumps. From the OPFS cache they load in under a second. Moving the meshing to a worker is in BACKLOG.md.
83. **The desktop radio (SQ-02) is a Document Picture-in-Picture window**, drawn in the game's Hershey ink, with an Off button and an aria-live line. It opens only from the HUD offer that explains it, after the fourth tower. Closing the window turns it off. The game never opens it otherwise, and nothing is sent anywhere. Where Chrome lacks the API, the offer is skipped and the beat moves on.
84. **The car radio's dial is the strafe axis (A/D, left stick)** at 160 kHz/s across the AM band the audio module defines (530–1700 kHz). Ashmoor is at 1610 kHz and Hollow County Radio at 920 kHz. Radio subtitles are shown only while a station is tuned in (tune ≥ 0.5).
85. **One dusk clock.** The level's elapsed time drives the sky and the beats (`GateBeats.duskS`), so night, the first Walker and the fog never disagree.
86. **Lifting the dead radio retires it as an interactable.** The keycard under it then takes the focus, which the evidence run proved was otherwise impossible.
87. **The first fence crossing (§13) retries once a second for up to 60 s** when no place 60–170 m in front of Maren qualifies. Ordinary night spawning runs meanwhile.
88. **A reach to a target just past arm's length ends at the closest point after 0.3 s** (`HANDS.settleS`), so a slightly far object can never hang the hands.
89. **All tuning lives in `src/core/tuning.ts`.** The audio workstream's draft table and the characters' table were merged into it. The audio `RAIN` became `RAIN_AUDIO`, beside the visual `RAIN`.
90. **The radio chain has a second high-pass after its saturation stage.** It keeps 95.5 % of the broadcast's energy inside §8's 300 Hz–3.4 kHz (94.9 % before).
91. **Test adjustments, each for a stated reason:**
    - Snags (bare trees, about 500 triangles near) must only have a smaller far LOD; the 8× rule is for foliage trees.
    - The terrain test's 4 s time limit became an 8 s regression guard under the parallel suite; the §10 budget is measured in the browser worker (2.0–2.3 s cold).
    - The hands' hesitation test measures "no forward progress while short of the object", which is what §7 asks, rather than "wrist motionless".

## P3: the facility

92. **The facility interior sits at x = 4000 m, far from the Ridge terrain.** The facility door and the surface lift teleport Maren between them. The Ridge is hidden while she is inside (`GateLevel.setActive`), and the facility then does that frame's hands, audio, ink render and camera grab itself.
93. **The facility reuses the Ridge's lamp lights as a fixed pool of six** (`FACILITY.lightPool`). The nearest switched-on facility lamps take them each frame. Their Ridge positions are saved and restored on the way out. The light count never changes, so no shader recompiles at the door.
94. **Two Ink stories, one state.** `level1.ink` and `facility.ink` both declare the flags they share. A `story:variable` event in either sets the same name in the other (`StoryBridge.has`). The save carries the union.
95. **The camera is Maren's own.** It is taught on first raise in corridor A (§13 Level 2 beat 3). Photos are 320 × 180 JPEGs, twelve kept, the oldest deleted (`CAMERA_RIG`).
96. **Molds, wraiths, Carl and Ruth are meshed once in a rest pose, on the CPU, in one worker** (`cast.worker.ts`), then skinned by dual quaternions. A failed worker falls back to the GPU mesher in place. Creatures are posed on twos, like the Walkers.
97. **BACKLOG 2 closed the same way.** Tess's poses and Maren's arms go through the same worker (`packed` option on `buildTess`/`buildHands`). The first-visit drive no longer meshes on the main thread.
98. **The wraith tell (§7):** in each phrase one word, never the last, is flattened by 40 cents (`WRAITH_TELL_CENTS_FLAT`) through the Score's F0 frames. In the hum, one note is flattened, never the last.
99. **Choice 2's visible consequences.**
    - Release: the glass rises, the vent hangs open, and bare footprints run from the stair into the Wards.
    - Walk away: the figure stays at the glass, then stands at the far end of each Wards room Maren enters.
    - Purge: gas fills the cell, the figure slumps, and ash drifts and lies on the Wards floors.
100. **Choice 3's visible consequences.**
    - Listen: Thomas sits at the kitchen table, the candles stop guttering, and his cardigan is on Vorne's office chair.
    - Banish (photograph him): he breaks into ink shards on the heart floor, and Vorne's mirror is cracked.
    - Absorb (take his hand): he dissolves, and flour stays on Maren's sleeves.
101. **The "motor pool" of SQ-03 is the Ridge's maintenance shed.** Its door is rusted shut, so the badge lies on a crate outside that door, unless the Angel took Tess. In the robbed branch the Tess-wraith wears it, and photographing it is how it is returned. Keeping the badge and swiping the pass reader sets `badge_taken`.
102. **SQ-01's hum is played on the lake-house piano in P3** (13 keys, G4 to G5). Humming into the microphone is a §9 optional sense and waits for P5 with the other senses.
103. **The census (SQ-07) is saved as one flag** (`census_done`). Partial progress is kept for the session only. Nineteen plates are photographed one by one.
104. **Helen Marsh speaks only through her pages and one recorded line.** Her voice profile is a separate older-female Klatt profile (`VOICES.helen`).
105. **The haunted tab (§9 feature 2) is on by default, with its consent-form row and an off switch.** While the tab is hidden its title and icon change. On return the nearest mold or decoy has turned to face Maren. Nothing happens while the tab is visible.
106. **Removed the P2 debugging test `tests/tmp-dbg.test.ts`.** It printed values and asserted nothing.
107. **The P3 evidence check for "visible change"** is the mean per-pixel luminance difference between stills from fixed viewpoints, which must exceed 1.5 / 255 for every pair of options.
108. **The navmesh build-time test takes the best of three builds.** Under the full parallel suite, the new cast test meshes on the CPU in another worker, and one run measured 1594 ms against the 1500 ms budget. The budget is unchanged. The best of three measures the build's own cost, not that contention.
109. **The facility's footsteps include concrete,** a harder and brighter thud than linoleum (`FOLEY_STEPS.concrete`). The breaker room, the stair and the pass are concrete.
110. **Teaching cards are a paper band low on the screen** (`HUD.teach`), so the thing being taught stays in view. Story cards (lost thread, end of build) stay full-screen.
111. **Cell glass is drawn as glints on its plane, not as a pane,** like the Ridge's windows. The figure behind it must stay visible through the ink. The collider still holds.
112. **Carl's voice-switch markup is escaped in Ink** (`\{1\}`), so it reaches the voice intact. The subtitle strips it.
113. **A load into the maze heart replays the father's arrival once the cast has been meshed.** On a resume, the first frame can find Maren in the heart before the worker has finished.
114. **Keyboard alone, or a trackpad, plays the whole game.** The keyboard path:
     - Space takes a photograph and Q raises the camera, alongside the mouse buttons.
     - The arrow keys look around (`KEY_LOOK`).
     - Prompts name the key: `[E]` on keyboard, `[A]` on gamepad.
     A trackpad's tap and two-finger click map to the mouse buttons, so it needs nothing else.
115. **Every document has a thing in the world.**
     - Shift logs are clipboards. The patient files are open manila folders. Vorne's log is a reel-to-reel recorder.
     - Each loose page is its own part, `doc:<anchor>`. It disappears when taken and stays gone after a load, from the `page_n` and `vorne_page3` flags.
     - Page 4 now lies on a packing crate in the annex, not in mid-air by a shelf.
116. **The surface lift reads as a lift.** It has:
     - Architrave and header, a floor dial with its needle stopped at B2, and a ribbed sill.
     - A door seam with kick plates.
     - Round call buttons under an OUT OF ORDER sign, and a SURFACE LIFT plate.
     The dial sits below the 3.2 m ceiling.
117. **The rooms are dressed by a seeded pass, `dress()` (`INTERIOR_DRESSING`).**
     - Each room has its own list of props: trolleys, bins, boxes, notices, IV stands, lockers, drums and more. They are placed along the walls with gaps between them.
     - Props never go in a doorway (lift doors included) or within reach of an interactable, and never overlap existing furniture.
     - Wall-mounted kinds have no collider.
     - Floor clutter (papers, fallen ceiling tiles, cable) has no collider.
     - Labs: 180 k triangles and 125 draw calls, inside the §10 budget of 600 k / 250. `interiors` VERSION is now 3.
