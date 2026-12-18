# Echoes of the Fallen: handoff prompt

You are continuing **Echoes of the Fallen**, a Chrome-only, first-person pen-and-ink horror game. Everything is generated at runtime. Read this file, then `DECISIONS.md`, `BACKLOG.md` and `PHASE-3-REPORT.md` before changing anything.

## Rules that never bend

- **Stack:** TypeScript strict, Vite, three.js WebGPU with TSL, Rapier, recast, inkjs. WebGPU only; no WebGL fallback.
- **No asset files:**
  - No CDN and no downloaded models, textures or sounds. Every mesh, texture, sound, voice and letter is generated in code.
  - Web references, blueprints and photos may inform a design. They are never shipped or loaded.
- **Determinism:**
  - PCG32 seeded with 1987 (`src/core/rng.ts`).
  - Every generator exports `VERSION`. Bump it whenever its output changes, because generated output is cached in OPFS by version.
- **Tuning:** all numbers live in `src/core/tuning.ts`. No magic numbers in code.
- **Hard gates:** the §10 budgets (`ZONE_BUDGETS`, frame time, GPU memory, JS heap, bundle size). Measure; never assume.
- **Banned:** placeholders, TODOs, stubs, mocks, `speechSynthesis`, and system-font text in 3D. 3D lettering is Hershey strokes via `letters()`.
- **Privacy:**
  - Camera and microphone stay off until the consent form is signed.
  - Nothing about the player leaves the device. No telemetry, no third-party scripts.
- **Honesty:**
  - No fake system dialogs, no notifications, no history tricks.
  - Every §9 meta feature has an off switch and is taught before it can hurt the player.
- **Process:**
  - Decide and record the decision in `DECISIONS.md` (numbered; next is 118). Don't ask the user.
  - Never claim something works without proof: tests, the puppeteer evidence scripts, screenshots.
  - Commit only at phase ends, unless the user asks.
- **Windows:** inline Python edits must use `python -X utf8`, or `§` gets corrupted.

## Where the build is

| Phase | State |
|---|---|
| P0 Foundation | Done (`fe25a22` and earlier) |
| P1 Ink and voice | Done (`fe25a22`) |
| P2 Ridge (Level 1) | Done (`ec77313`) |
| P3 Facility (Labs and Wards, Levels 2 and 3) | Done (`b9e2e5d`), plus the playtest pass below |
| P4 Core and Echo | **Not started** |
| P5 Polish | **Not started** |

**Checks at the time of this commit:**
- 229 unit tests pass (`npx vitest run`).
- `tools/p3-evidence.mjs` passes 34/34 and `tools/p3-ridge.mjs` passes 4/4.
- Wards: p95 frame time 6.98 ms, 50 draw calls. Labs: 180 k triangles and 125 draw calls, against a 600 k / 250 budget.
- The build is about 1.84 MB brotli, against 6 MB.

**Running it:**
- `npx vite build`, then `node node_modules/vite/bin/vite.js preview --port 4173`, then open `http://localhost:4173/?power=low-power`.
- Debug shortcuts in the console:
  - `__echoesBoot.gate.skipDrive()` skips the drive.
  - `__echoesBoot.facility.enter()` enters the facility once the cast is meshed (`facility.castReady`).

### The playtest pass in this commit (DECISIONS 114–117)

- **Keyboard and trackpad:**
  - Space photographs and Q raises the camera, alongside the mouse buttons.
  - The arrow keys look around (`KEY_LOOK`).
  - Prompts show `[E]` (or `[A]` on gamepad).
  - The context menu is suppressed, so a two-finger click raises the camera.
- **Teaching cards** are a band low on the screen (`HUD.teach`).
- **Document props** (`documents()` in `src/gen/interiors.ts`):
  - Logs are clipboards, files are manila folders, Vorne's log is a reel-to-reel recorder.
  - Loose pages are parts named `doc:<anchor>`. `FacilityLevel.takeDoc()` hides them when taken and on load.
- **Lift front** (`liftFront()`): frame, B2 floor dial, sill, call buttons, OUT OF ORDER sign.
- **Room dressing** (`dress()` and `clutter()`, `INTERIOR_DRESSING`):
  - Seeded props along every wall.
  - Clearance is checked against doors, the lift, anchors and colliders.
  - `interiors` VERSION is 3.

## Map of the code

- **`src/main.ts`:** boot, consent, save resume. `boot.facility` is created lazily after `gate.ready`.
- **`src/levels/gate.ts`:** the Ridge (Level 1) and the shared frame loop.
  - Handles input, the HUD, interaction, the camera and Ink.
  - `setActive(false)` hides the Ridge while inside.
- **`src/levels/facility.ts`:** the interior host.
  - The interior sits at `FACILITY.originM = [4000, 0, 0]`.
  - Cast (molds, wraiths, Carl, Tess), interactables, the beats-to-world wiring, saves.
  - Evidence hooks: `probe()`, `anchors()`, `photoNow()`.
- **`src/levels/labs.ts`, `src/levels/wards.ts`:** Level 2 and 3 beat machines.
- **`src/gen/interiors.ts`:** the facility generator: rooms, maze, props, parts, anchors, documents, lift, dressing.
  - Kit API: `boxC`, `box`, `cyl`, `beam`, `sphere`, `extrude`, `col`, `anchor`, `at(tr|ry|rx|rz)`.
- **`src/gen/buildings.ts`:** the Ridge's buildings and the `Kit`.
- **`src/gen/cast.ts` and `src/gen/cast.worker.ts`:** the CPU mesher in a worker for molds, figures, Tess and the arms. Results are cached in OPFS (`GeneratorCache`).
- **`src/gen/characters.ts`, `src/systems/hands.ts`:** Maren's arms and hands (first person).
- **`src/systems/hud.ts`:** prompts, subtitles, cards and documents. All HUD text is drawn by the game, not by the system.
- **`src/systems/input.ts`:** `KEY_BINDINGS` and remapping; mouse, keyboard and gamepad.
- **`src/audio/*`:** Klatt voice, foley, mix.
- **`src/story/level1.ink`, `src/story/facility.ink`:** the two Ink stories, synced through `story:variable`.
- **`tests/`:** vitest. **`tools/`:** puppeteer evidence (`p2-*.mjs`, `p3-evidence.mjs`, `p3-ridge.mjs`, `lib/png.mjs`).

## The user's open requests (do these next, in this order)

1. **Readable documents.**
   - The notebook text in the document view is far too small at 1080p. Scale the document's type so body text is at least about 22 px at 1080p.
   - Remove the handwriting "write-on" animation: show the page at once.
2. **Proximity sound.**
   - Positional sound sources in the world with distance falloff and occlusion damping through walls. Examples: hum from lamps, a buzz from tube lights, drips, vents, a ticking clock, radios, the molds' breathing.
   - All synthesized with WebAudio, not samples.
   - Must stay within the mix and CPU budget.
3. **Backpack / inventory.**
   - A drawn satchel view opened with a key (e.g. Tab or I, remappable, plus the gamepad), listing every note, page, tape, photo and collectable taken. Each item can be re-read.
   - Persist it in the save.
4. **Better hands.** Redesign Maren's first-person hands and arms: knuckles, nails, sleeve folds, a clear thumb, believable grip poses on the camera and flashlight. Stay inside the §7 triangle budget.
5. **Better props everywhere.** Use real-world references and blueprints for each object (lift, gurney, trolley, IV stand, filing cabinet, reel-to-reel, etc.) and build them procedurally to those proportions.
6. **Navigation and guidance.**
   - A drawn map of the zone, revealed as explored, showing Maren's position and heading.
   - A current objective line, plus a direction cue toward it. The cue must respect the horror tone and be switchable off.
   - An actions list showing the controls for the current device.
   - A short guide or help page.
7. **Developer metrics overlay** (toggle, off by default): FPS, frame time, CPU frame cost, GPU timing (via timestamp queries where available), draw calls, triangles, JS heap and the zone budget against use.

## Then the phases left

- **P4 Core and Echo:**
  - Weeping Angels with look-away (they move only after two failed visibility frames in a row; taught first; disabled on low scare).
  - The Core arena, tapes, the conduit choice, Echo, the Archivist.
  - All five endings, SQ-08, memory across visits.
  - Exit gate: all 81 choice routes pass the ending test (§18).
- **P5 Polish:**
  - Optional senses (blink, microphone, controller light), all behind consent.
  - Accessibility, Compute Pressure scaling, mix, performance, localisation hooks.
  - Exit gate: every §10 budget met and the accessibility checklist passed.
- **Cut line if time runs short:** side quests. Keep SQ-01, SQ-02 and SQ-06.

## Things to take care of

- The cast mesh takes a while on the first boot. The facility can't be entered until `castReady`. Later boots hit the OPFS cache, so bump `VERSION` when changing a generator.
- Evidence scripts start their own Vite server on fixed ports (5195–5197). Don't run two that share a port. Running the Ridge script alongside the facility script can time out on a busy GPU; run them one after the other.
- Anchors face the side Maren stands on: the approach point is `pos + (sin rotY, cos rotY) * d`.
- The interior is pushed with `tr(O)`, so anchors and colliders are in world coordinates. Subtract `O` for room-local maths.
- Ink markup with braces (Carl's voice switch `\{1\}`) must be escaped in Ink. The subtitle formatter strips it.
- Moving or adding an interactable means checking that dressing doesn't block it. `INTERIOR_DRESSING.anchorClearM` keeps props clear of anchors.
