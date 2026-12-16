# Phase 0 report: Foundation

**Gate (§17):** boots to a drawn consent form in under 2 s; save and reload round-trip passes.
**Result: PASSED** on 16 December 2026, Google Chrome 158.0.8127.108 (headless), Windows 11, NVIDIA Lovelace GPU.

## What was built

| Area | Files | Notes |
|---|---|---|
| Project | `package.json`, `tsconfig.json`, `vite.config.ts`, `index.html` | TypeScript 7 strict (plus `noUncheckedIndexedAccess`), Vite 8, ES modules. COOP and COEP headers in dev and preview; the page is cross-origin isolated. |
| Boot | `src/main.ts`, `src/boot/capability.ts` | Desktop Google Chrome 157+ check from client hints, then a WebGPU adapter request. three.js loads as a lazy chunk behind the form. |
| Requirement page | `src/boot/unsupported.ts` | Ink-drawn on paper; names Chrome 157 and WebGPU and what was missing; also in a live region for screen readers. |
| Consent form | `src/boot/consent-form.ts` | The six §9 lines with their defaults, drawn in Hershey ink. Each line says what is read and that nothing leaves the device. Click a line to toggle it; Sign writes "Maren Cole" on stroke by stroke (instant with reduced motion). A hidden HTML form mirrors it for keyboards and screen readers. Stored choices come back on the next visit. |
| Sign | `src/audio/engine.ts`, `src/systems/immersion/immersion-mode.ts` | Inside the click: audio unlocked, fullscreen, Keyboard Lock, pointer lock with `unadjustedMovement`, each with its documented fallback. |
| Renderer | `src/render/renderer.ts`, `src/render/render-system.ts` | three.js `WebGPURenderer`; refuses three's automatic WebGL fallback. The render system keeps a 600-frame window of frame times. |
| Core | `src/core/rng.ts`, `events.ts`, `ecs.ts`, `time.ts`, `tuning.ts` | PCG32 streams from world seed 1987; typed event bus; ECS with the fixed 11-step order; fixed-step clock; every number from §§2–16 named with its section. |
| Lettering | `src/text/hershey-data.ts`, `src/text/hershey-render.ts`, `tools/build-hershey.mjs` | Original simplex, script and triplex `.jhf` data embedded as strings; parser, layout, word wrap, ink pressure and wobble, write-on by stroke length. |
| Paper | `src/render/ink/paper.ts` | Seeded tile with grain, mottle and fibres, generated once; vignette. |
| Saves | `src/systems/save.ts` | IndexedDB stores for saves, photos and meta; schema v1 exactly as §11; validation on read and write; migration runner; newer saves refused with a clear message; erase all memory. A new-game autosave is written at Sign. |
| Input | `src/systems/input.ts` | Key state, raw mouse deltas while pointer-locked, Esc and pointer-lock events. |
| Tooling | `tools/size.mjs`, `tools/p0-evidence.mjs` | Brotli size gate and asset audit; the browser evidence run below. |

## Gate evidence

### Browser run (`npm run evidence:p0`, output in `evidence/p0/`)

Fresh Chrome profile, cache disabled, network throttled to 50 Mbps down with 20 ms latency, production build served by `vite preview`.

| Check | Result | Measured |
|---|---|---|
| First frame under 2 s (cold, 50 Mbps) | PASS | 165 ms |
| WebGPU renderer started, no fallback | PASS | adapter: nvidia, lovelace |
| Cross-origin isolated | PASS | `crossOriginIsolated === true` |
| Canvas click toggles the accessible checkbox | PASS | Controller light: on |
| Sign starts the frame loop | PASS | 352 frames, p95 7.09 ms |
| Audio unlocked by the Sign click | PASS | AudioContext `running` |
| Autosave and consent written to IndexedDB | PASS | level `gate`, checkpoint `opening_drive` |
| **Save and reload round-trip** | **PASS** | Save read back after reload deep-equals the record read directly from IndexedDB before reload |
| Consent choices restored after reload | PASS | Controller light still on |
| Unsupported browser sees the requirement page | PASS | Live region: "…needs desktop Google Chrome 157 or later, with WebGPU. WebGPU is not available." |

Immersion requests in the Sign click: fullscreen granted, Keyboard Lock granted, pointer lock `unadjusted` (raw). Browser console: empty.

Screenshots: `01-consent-form.png`, `02-row-toggled.png`, `03-after-sign.png`, `04-after-reload.png`, `05-unsupported.png`.

### Unit tests (`npm test`): 29 passed, 0 failed

- **PCG32:** matches the published demo vector (seed 42, sequence 54: `0xa15c02b7 0x7b47f409 0xba1d3330 …`) and a BigInt transcription of `pcg32_random_r` for 30,000 outputs across six seeds, including all-ones and high-bit seeds. Named streams are repeatable and independent; `int()` is unbiased within 5%.
- **ECS:** systems run in the §10 order whatever the registration order.
- **Saves:** the §11 example validates; bad fields rejected; schema 2 refused with "newer version"; a synthetic 0→1 migration runs and validates; round trip across close and reopen; photos kept separately; invalid saves refused on write; erase all memory.
- **Also:** event bus, fixed clock, Hershey data integrity and layout, tuning (tally range −7 to +7, §11 values, §9 defaults).

### Size and asset audit (`npm run test:size`)

| File | Brotli | Raw |
|---|---|---|
| `assets/renderer-*.js` (three.js, lazy) | 175,843 B | 811,583 B |
| `assets/index-*.js` (entry) | 16,754 B | 45,316 B |
| `index.html` | 335 B | 892 B |
| `assets/render-system-*.js` | 318 B | 561 B |
| **Total** | **193,250 B (0.19 MB of 6 MB)** | |

Asset audit: 4 files, all HTML or JavaScript; no images, fonts, audio or models.

## Self-review

1. **Would this screenshot pass as a panel from a printed graphic novel?** The consent form and requirement page read as pen on paper: wobbling strokes, uneven pressure, fibre paper. The 3D frame after Sign does not yet: it is a flat paper-coloured clear, because the ink pipeline is P1's scope.
2. **Does every enemy and choice object read as a black silhouette at 40 px?** Not applicable: none exist until P2.
3. **Is every spoken line intelligible with subtitles off?** Not applicable: no voice until P1.
4. **Does every choice visibly change the world later?** Not applicable: no story choices until P2.
5. **Are all §10 budgets met?** Measured now: download 0.19 MB (limit 6 MB); first frame 165 ms (limit 2,000 ms). Not yet meaningful: frame time, draw calls, triangles and memory, because there is no scene. The p95 of 7.09 ms above is for an empty scene on a discrete GPU, not the Iris Xe reference laptop, which was not available for this run.
6. **Asset audit:** passed, as above.
7. **81-route ending test:** not applicable until P4.

## Known gaps

- **Consent settings stored but not yet used:** headphones, haptics, controller light, camera blink and microphone. They are stored and restored; the features they switch on arrive in P2 (haptics) and P5 (light, blink, microphone).
- **Still to come:** the opening drive, Settings (and reopening the form from it), the pause menu behind Esc, and the TSL paper pass on the 3D frame.
- **Not yet run:** first-playable timing (§10, under 8 s) needs Level 1 (P2), and the reference-laptop (Intel Iris Xe) performance run.
- **No integrated GPU on the build machine.** Every frame time in this project is measured with the low-power request (below), but on this machine it still runs on the RTX 4050 Laptop GPU. The §10 reference (Intel Iris Xe) needs a run on a machine that has one.

## Close-out (Step 0)

### Immersion in a visible window (`node tools/p0-evidence.mjs --headful`)

The headless run cannot prove fullscreen or locks, so the gate was repeated in a visible Chrome 158 window. The tool clicks Sign as a real input event, then reads `document.fullscreenElement`, the immersion report and `document.pointerLockElement`.

| Check | Result |
|---|---|
| Fullscreen granted in a visible window | PASS (`fullscreenElement` set) |
| Keyboard Lock granted | PASS (`navigator.keyboard.lock()` resolved, no notes) |
| Raw (unadjusted) pointer lock granted | PASS (`unadjusted`, `pointerLockElement` is the game canvas) |
| Every other P0 check | PASS |

**A race found and fixed.** The first low-power headful run failed the pointer-lock check: "A user gesture is required to request Pointer Lock." `requestFullscreen` consumes the click's transient activation, and pointer lock was requested only after fullscreen and keyboard lock had resolved, so it passed or failed on timing. Pointer lock is now requested first, inside the click, before fullscreen; if it is still refused, it is retried once the document is fullscreen. After the fix, three headful low-power runs in a row and one headful default run all granted raw pointer lock. DECISIONS #18 is updated.

### Low-power GPU (`--low-power`)

`--low-power` adds `?power=low-power` to the URL. The page then passes `powerPreference: 'low-power'` to `navigator.gpu.requestAdapter`. Without the flag it passes no preference (DECISIONS #22). Every frame-time figure from now on is from a low-power run.

**GPU actually obtained: NVIDIA GeForce RTX 4050 Laptop GPU** (WebGPU adapter `nvidia` / `lovelace`; driver 32.0.15.9166). This is the only display adapter on the machine; `Win32_VideoController` lists no integrated GPU. Chrome on Windows also ignores `powerPreference` and logs so ("currently ignored when calling requestAdapter() on Windows", crbug.com/369219127). These four warnings are the only console lines in low-power runs.

Chrome's switch that does force the preference (`--use-webgpu-power-preference=force-low-power`, tool flag `--force-low-power`) leaves this machine with no adapter at all. The game then correctly shows the requirement page, and the gate fails at "WebGPU renderer started": `evidence/p0/headless-lowpower-forced/run.log`.

| Run (output folder) | GPU requested | Adapter granted | First frame | Frame p95 (empty scene) | Gate |
|---|---|---|---|---|---|
| headless (`evidence/p0/`) | default | nvidia lovelace | 152 ms | 7.16 ms | PASS |
| headful (`evidence/p0/headful/`) | default | nvidia lovelace | 134 ms | 7.14 ms | PASS |
| headless, low power (`evidence/p0/headless-lowpower/`) | low-power | nvidia lovelace | 144 ms | 7.18 ms | PASS |
| headful, low power (`evidence/p0/headful-lowpower/`) | low-power | nvidia lovelace | 137 ms | 7.20 ms | PASS |
| headless, forced low power (`evidence/p0/headless-lowpower-forced/`) | forced | none | — | — | FAIL (no adapter on this machine) |

The p95 of about 7.2 ms is the 7–8 ms clamp of a 144 Hz laptop panel with an empty scene, so it says nothing yet about the §10 budget.

### Licence and credit

- `tools/hershey-src/LICENSE-hershey.txt` holds the licence and use restriction distributed with the Hershey data. `tools/hershey-src/NOTICE.md` explains how the project complies.
- The acknowledgement the restriction requires ships inside the game bundle (`HERSHEY_ACKNOWLEDGEMENT` in `src/text/hershey-data.ts`, read in `window.__echoesBoot.credits`). It is confirmed present in `dist/assets/index-*.js`. P4's windshield credits will draw it.
- README.md has a Credits section.

### Backlog

`BACKLOG.md` was created. Entry 1 is "Consent form reopenable from Settings (section 9)", scheduled for P5.
