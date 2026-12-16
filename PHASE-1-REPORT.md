# Phase 1 report: Ink and voice

**Gate (§17):** "A still frame reads as pen and ink in a blind test; the voice line is intelligible to 4 of 5 listeners." Scope: the full ink pipeline on a test scene; the Klatt voice speaking "I remember you. Let me out." with lip sync; Hershey lettering; one HTML-in-Canvas document. The continuation prompt adds the SDF library, GPU marching cubes with an OPFS cache, and one Weeping Angel.

**Result:**
- **Automated gates: PASSED.** 16 December 2026, Google Chrome 158.0.8127.108, Windows 11.
- **Human gates: PENDING HUMAN.** Three kits are ready:
  - voice listening test
  - ink blind test
  - documents Ctrl+F and screen-reader check

**GPU used for every measurement:** NVIDIA GeForce RTX 4050 Laptop GPU (WebGPU adapter: vendor `nvidia`, architecture `lovelace`). Pages request `powerPreference: 'low-power'`, but Chrome on Windows ignores it and this machine has no integrated GPU (DECISIONS 22–24, 39). The §10 reference laptop (Intel Iris Xe) has not been measured.

## What was built

| Area | Files | Notes |
|---|---|---|
| Voice synth | `src/audio/worklets/klatt-synth.ts`, `klatt.ts`, `voice-mix.ts` | The voice runs in an AudioWorklet:<br>• Klatt cascade-parallel synth with a Rosenberg glottal pulse, a nasal pole/zero and five cascade formants, a parallel fricative bank and lip radiation.<br>• Jitter, shimmer, breath, vocal fry and lip noise are applied per glottal period.<br>• One pure module serves the worklet and Node. Their output is bit-identical. |
| Speech front end | `src/audio/g2p.ts`, `lexicon.ts`, `phonemes.ts`, `prosody.ts`, `voice-params.ts` | • Letter-to-sound rules, plus a lexicon of the game's names.<br>• Prosody: declination, lexical stress, question rise, comma breaths and the 400 ms ellipsis.<br>• A 12-viseme lip timeline and word timings are built from the same phoneme segments. |
| Voices | `src/audio/voices.ts`, `tuning.ts` (`VOICES`) | • Every §8 profile.<br>• The Echo: 19 copies of Maren, each detuned, offset 20–80 ms and spread in stereo.<br>• Carl switches between four voices mid-sentence.<br>• Vorne's tapes have tape processing: band limit, hiss, wow, flutter, saturation.<br>• Thomas Cole hums the six-note hum. |
| Ink pipeline | `src/render/ink/*.ts`, `src/render/viewfinder.ts` | All nine §5 passes, in order:<br>1. G-buffer MRT<br>2. light bands with rim, and fog<br>3. inverted-hull contours sized in pixels<br>4. Sobel on depth, normals and object id<br>5–6. wobble, and boil on twos<br>7. hatching pinned to the view sphere<br>8. paper<br>9. Echo bleed<br><br>Also: the low-Resolve look, the viewfinder negative with Echo-trace glow, spot blacks, and creature silhouettes. |
| Test scene | `src/levels/wards.ts` | A ward room with a bed, a chair, a standing Angel, one bulb and fog. Also a corridor, Maren's notebook, and a hidden "let me out" Echo trace. |
| SDF and meshing | `src/gen/sdf.ts`, `src/gen/mesher.ts`, `src/gen/opfs-cache.ts` | • SDF tree evaluated on the CPU, plus WGSL codegen from the same tree.<br>• Marching-cubes table derived in code.<br>• GPU marching cubes in WebGPU compute, deterministic and checked against the CPU.<br>• Welding, quadric simplification (with importance and locking), and baked normals and AO.<br>• OPFS cache keyed by generator, version and a parameter hash. |
| Weeping Angel | `src/gen/characters.ts`, `src/gen/textures.ts` | • The §12 recipe, extended to 35 primitives.<br>• IK arm raised to the face.<br>• 48³ GPU mesh simplified to 8,000 triangles.<br>• TSL marble with grime in crevices from the baked AO.<br>• Drawn as a black silhouette. |
| Faces | `src/gen/faces.ts`, `tuning.ts` (`FACE`, `VISEME_SHAPES`, `FACE_PRESETS`) | • Parametric SDF head with 30 controls and six character presets.<br>• The mouth is carved as a slit opening into a cavity, with teeth and a tongue.<br>• Eight blend shapes (morph targets); the 12 visemes are weight vectors over them, blended with coarticulation.<br>• Eyes, lids, brows and gaze.<br>• Spot-black hair, brows, irises and mouth; age lines drawn as pen strokes. |
| Documents | `src/text/documents.ts` | Maren's journal page is live HTML in an HTML-in-Canvas canvas, drawn onto a 3D notebook:<br>• Hershey script writes on stroke by stroke.<br>• Mouse drag on the 3D page makes a real DOM selection.<br>• Find and the accessibility tree see the text.<br>• Falls back to drawing the ink directly where HTML-in-Canvas is missing. |
| Tools | `tools/p1-voice.mjs`, `p1-ink.mjs`, `p1-documents.mjs`, `p1-lipsync.mjs`, `asr-check.ps1`, `lab/` | The evidence runs below. The `lab/` pages are development-only and are not in `dist`. |

## Gate evidence

### A. Voice (`node tools/p1-voice.mjs`, output in `evidence/p1/voice/`)

| WAV | Line | Duration |
|---|---|---|
| `maren-let-me-out.wav` | Maren: "I remember you. Let me out." (gate line) | 3.03 s |
| `echo-let-me-out.wav` | the Echo chorus, same line | 2.53 s |
| `thomas-hum.wav` | Thomas Cole hums A4 C5 D5 C5 A4 G4 | 6.49 s |
| `tess-light-low.wav` | Tess: "Thanks. Now keep your light low. They follow it." | 4.45 s |
| `carl-are-you-real.wav` | Carl, switching voices: "Are you... real? We are all real, down here." | 4.45 s |
| `vorne-tape-cathedral.wav` | Vorne on tape: "The Echo isn't a prison. It's a cathedral." | 4.01 s |

All checks pass:
- Every line renders through the AudioWorklet in Chrome.
- The worklet output matches the Node render; worst difference −156 dB.
- Renders match the golden hashes in `tests/golden/`.
- One voice costs at most 1.33 % of a core. The 19-layer Echo chorus costs 8.3 %, under the §8 15 % mix budget.
- The gate line has a 21-key lip timeline (`*.lips.json`); a waveform PNG is next to each WAV.

**Automated intelligibility proxy** (offline Windows recognizer, `evidence/p1/voice/report.json` → `asr`): a closed-set pick of the right sentence from 20 confusable ones.
- Right for Maren's line and for Carl's line.
- Wrong for the Echo ("I remember who let me out"), Tess ("They saw it") and Vorne ("is a prison").
- Free dictation of synthetic speech is poor (0–33 % words).

This is a harsher listener than people and is not the gate.

### B. Lip sync (`node tools/p1-lipsync.mjs`, output in `evidence/p1/lipsync/`)

| Check | Result |
|---|---|
| 12 distinct mouth shapes: lips shut for M/B/P, widest for AA | PASS. Modelled lip gaps in mm:<br>• rest 5.4<br>• MBP 0.5<br>• FV 4.1<br>• TH 11.5<br>• LTDN 12.8<br>• KG 15.3<br>• SZ 8.9<br>• R 10.6<br>• OO 7.7<br>• AA 33.2<br>• OH 21.2<br>• EE 11.7 |
| Frames follow the face model (ink between the lips against the modelled gap) | PASS, r = 0.897 |
| The mouth follows the voice (opening against loudness, lag scan ±4 frames) | PASS: best r = 0.591 at +1 frame (33 ms), r = 0.555 at zero lag |
| Lips shut on every M, B and P of the line | PASS: gaps 0.93, 0.52 and 0.52 mm at "reMeMBer" and "Me" |
| Console clean | PASS |

Files:
- `maren-lipsync.webm`: 30 fps video with the voice WAV as its soundtrack.
- `visemes.png`: the 12 shapes.
- `cast.png`: the six character heads.

Each head is 12,000 triangles from about 30 primitives and builds in about 3.2 s on first launch; later launches load it from the OPFS cache.

### C. Ink (`node tools/p1-ink.mjs`, output in `evidence/p1/ink/`)

| Check | Result |
|---|---|
| Echo trace glows only in the viewfinder | PASS: 0 accent pixels to the eye, 6,977 in the viewfinder |
| Viewfinder is a negative | PASS: per-pixel luminance correlation −0.987; paper median 163 → 90 |
| Echo bleed adds the accent colour | PASS: 0 % → 9.4 % of pixels |
| Lines change only on boil steps (12 per second) | PASS: 23 steps in 2 s, at least 8,581 pixels changed per step, 0 between steps |
| Reduced motion freezes the boil | PASS: 0 pixels changed |
| Hatching is pinned to the world under rotation (yaw 22° → 26°) | PASS: 77.6 % of hatch pixels reproject onto hatch. The screen-space control does not reproject (12.9 %) and stays on the same pixels (86 %) |
| GPU time p95 within 16.7 ms at 1920 × 1080 | PASS: GPU p95 2.56 ms; frame interval p95 14.1 ms |
| Console clean | PASS (the Windows `powerPreference` notice is recorded in `platformNotices`) |

Frame times over 600 frames each:

| Run | GPU p50 / p95 / max | CPU encode p95 | Frame interval p95 |
|---|---|---|---|
| Headless, low-power request | 2.75 / 3.47 / 12.32 ms | 2.77 ms | 14.2 ms |
| Headful, low-power request (gate figure) | 2.23 / 2.56 / 10.09 ms | 2.59 ms | 14.1 ms |

The GPU figures come from WebGPU timestamp queries (`report.json → frameTimes`).

Evidence files:
- **Stills** (`stills/`):
  - `default.png`
  - `viewfinder.png` and `viewfinder-trace-wall.png`
  - `echo-bleed.png`
  - `low-resolve.png`
  - `angel-closeup.png`
  - `pass-1.png` … `pass-9.png`: the chain cut after each pass
- **Boil**: `boil/boil.webm` (2 s at 60 fps). Frames `f000`–`f003` are kept as stills.
- **Hatching pair** (`hatching/`):
  - `frame-yaw22.png` / `frame-yaw26.png`: full frames
  - `world-pinned-*.png` and `screen-space-control-*.png`: the hatch masks

### D. Documents (`node tools/p1-documents.mjs`, output in `evidence/p1/documents/`)

| Check | Result |
|---|---|
| The page is live HTML drawn with HTML-in-Canvas | PASS |
| Writing appears stroke by stroke | PASS: ink above the ruled-paper baseline grows 0 → 336 → 1,083 → 2,297 → 4,491 px at 0 / 10 / 30 / 60 / 100 % of pen time |
| Dragging across the 3D page selects the real text | PASS: "flashlight, two batteries" |
| The selection repaints the page texture | PASS: paint count 178 → 191 |
| The highlight is drawn on the 3D page | PASS: 3,354 amber pixels with the selection, 0 without |
| Find locates a phrase and highlights it | PASS: `window.find('thirty-nine years')` selects exactly that phrase; 2,315 amber pixels |
| Screen readers get the page text | PASS: the full CDP accessibility tree has an article, a heading, paragraphs, and the whole text in order as StaticText |
| Console clean | PASS |

Files:
- `write-on-*.png` and `write-on.webm`: the first 6 s of the write-on.
- `selection.png`
- `find.png`

### E. Unit tests (`npm test`): 65 passed, 0 failed (`evidence/p1/tests.txt`)

The test files (`voice` and `generators` and `faces` are new in P1):
- `rng`, `core`, `tuning`, `migration`, `hershey`: from P0
- `voice`: G2P, prosody, the synthesizer, the profiles, and the golden hashes of all six lines
- `generators`:
  - SDF primitives and hashing
  - the derived case table
  - watertight and outward meshes
  - determinism
  - simplification
  - AO and normals
  - IK
  - the Angel's primitive count, triangle budget and height
  - the OPFS cache: build once, version invalidation, and the pack/unpack round trip
- `faces`:
  - 30 controls
  - distinct heads per character
  - budget and carved mouth
  - determinism
  - per-viseme mouth opening
  - shapes reached on time
  - lips shut on every M, B and P of the gate line

`tsc --noEmit` is clean.

### F. Size and asset audit (`npm run test:size`, `evidence/p1/size.txt`)

193,454 B brotli of the 6 MB limit. `dist` holds 4 files (`index.html` plus three JS chunks), none disallowed. P1's systems enter `dist` when `main.ts` starts Level 1 in P2 (DECISIONS 52), so this number will grow then.

## Human gates: PENDING HUMAN

| Test | Kit | Pass rule |
|---|---|---|
| Voice intelligibility (§17 gate) | `evidence/p1/human-tests/voice/`:<br>• `INSTRUCTIONS.md`<br>• `RESULTS.csv`<br>• `ANSWER-KEY.md`<br>• `clip-1..4.wav` | 4 of 5 listeners write clip 1 ("I remember you. Let me out.") word for word, with no subtitles and at most two plays |
| Ink blind test (§17 gate) | `evidence/p1/human-tests/ink/`:<br>• `INSTRUCTIONS.md`<br>• `RESULTS.csv`<br>• `ANSWER-KEY.md`<br>• `image-1..4.png` | 4 of 5 people, shown image 1 alone, say drawing, ink, sketch or comic |
| Documents: Chrome's find bar and Narrator | `evidence/p1/human-tests/documents/`:<br>• `INSTRUCTIONS.md`<br>• `RESULTS.csv` | Every step yes |

If a test fails, edit the numbers in `src/core/tuning.ts`; no code needs to change:
- **Voice:** `VOICES`, `VOICE_*`
- **Ink:** `INK`
- **Faces:** `FACE`, `VISEME_SHAPES`

## Self-review

1. **Would this screenshot pass as a panel from a printed graphic novel?**
   - Room scene (`stills/default.png`): mostly yes. It has:
     - ink contours of varying weight
     - three-band shading with crosshatching
     - a solid black figure
     - paper grain
   - Faces (`lipsync/cast.png`) read as drawn but crude: egg-shaped heads, large eyes, light hair caps on the grey-haired characters.
   - The human blind test decides; faces will need art passes as characters appear (P2 Tess, P3 Carl).
2. **Does every enemy and choice object read as a black silhouette at 40 px?**
   - The Angel, the only enemy in P1, now does (`evidence/p1/silhouette/angel-40px.png`). This was fixed during review: before, it read as a pale outlined shape (DECISIONS 54).
   - There are no choice objects yet.
3. **Is every spoken line intelligible with subtitles off?** Not yet proven:
   - The listening test is PENDING HUMAN.
   - The machine proxy picks the right sentence for Maren and Carl but not for the Echo, Tess or Vorne. Those three are the most at risk.
4. **Does every choice visibly change the world later?** There are no choices in P1.
5. **Are the §10 budgets met on the low-power GPU?**
   - Ink frame GPU p95 is 2.56 ms of 16.7 ms.
   - One voice uses 1.33 % of a core; the Echo chorus uses 8.3 % (15 % budget).
   - Bundle: 0.19 MB of 6 MB.
   - Measured on the RTX 4050, not on Iris Xe.
6. **Asset audit:** 4 files in `dist`, HTML and JS only.
7. **81-route ending test:** from P4.

## Known issues

1. **No integrated GPU here.** All "low-power" numbers come from the RTX 4050 (DECISIONS 24). The Iris Xe budget check is open.
2. **Generation runs on the main thread.**
   - A head takes about 3.2 s and the Angel about 0.7 s to build on first launch.
   - §17 says to generate in workers behind the consent form and drive. That move is due in P2, when Level 1 builds many meshes.
3. **The voice proxy fails on three of five spoken lines** (Echo, Tess, Vorne). If people also fail them, tune the profiles first:
   - the Echo's detune
   - Tess's rasp
   - Vorne's tape band limit
4. **Faces are stylised and similar in outline.** The presets vary features more than overall head shape.
5. **The production entry still ends after the consent form** with the P0 note. P1 runs through `lab/` pages until P2 wires Level 1 (DECISIONS 52).
6. **Evidence screenshots are 1080p PNGs.** `evidence/p1` is about 97 MB; the tools delete raw video frames after encoding.
