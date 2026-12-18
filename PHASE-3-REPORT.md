# Phase 3 report: the facility

Gate (§17 P3): every Level 2 and 3 choice produces a visible change.

**Result:** 38 of 38 automated checks pass: `node tools/p3-evidence.mjs` and `node tools/p3-ridge.mjs`, output in `evidence/p3/`. Every option of Choice 2 and Choice 3 sets its own story outcome. Stills from fixed viewpoints differ for every pair of options (mean luminance difference, threshold 1.5).

| Comparison | Mean difference (0–255) |
|---|---|
| Choice 2 at the glass: release / walk / purge | 30.1 to 41.6 |
| Choice 2 in the first Wards hall: footprints / watcher / ash | 2.8 to 11.0 |
| Choice 3 in the heart: listen / banish / absorb | 2.9 to 4.6 |
| Choice 3 in Vorne's office: cardigan / cracked mirror / floured sleeves | 2.4 to 3.1 |

Wards budgets on this machine's adapter:

| Measure | Value |
|---|---|
| Frame time p95 | 6.98 ms |
| Draw calls | 50 |
| Triangles | 104 k |
| GPU memory | 262 MB |
| JS heap | 163 MB |

Unit tests: 229 pass (`npm test`). Build: 1.84 MB brotli of 6 MB. Asset audit: 0 files not allowed.

## What was built

- **Facility:**
  - `src/gen/interiors.ts`: the Labs and the Wards, with a seeded maze and its heart.
  - `src/levels/facility.ts`: assembly, doors, the light pool, and the choices' consequences.
  - `labs.ts` and `wards.ts`: beats.
  - `src/story/facility.ink`: the script.
  - `documents-p3.ts`: logs, Vorne's pages, Helen's pages and the patient files.
- **Cast:**
  - `src/gen/cast.ts`: Flesh Molds with a breathing deformer, and figures for Carl, Ruth, Thomas, wraiths and the creature, posed by DQ skinning.
  - `cast.worker.ts`: meshes them all, and now Tess and Maren's arms too (BACKLOG 2, closed).
- **Systems:**
  - `camera.ts`: viewfinder, photographs and subjects.
  - `resolve.ts` (§11).
  - `ai/molds.ts`, `ai/wraiths.ts` with followers, and `ai/facility-nav.ts`.
  - `immersion/haunted-tab.ts` (§9 feature 2, with an off switch).
  - `audio/wraith-voice.ts` (the flat-word tell).
- **Side quests:**
  - SQ-01: cassette, then the hum on the lake-house piano.
  - SQ-03: badge by the shed, and the robbed branch.
  - SQ-04: Ruth.
  - SQ-05: Helen's pages.
  - SQ-06: Carl.
  - SQ-07: the census.
- **BACKLOG 3:** stills in `evidence/p3/buildings` and `evidence/p3/vegetation`, also closed.

Decisions 92–113 are in `DECISIONS.md`.

## PENDING HUMAN

`evidence/p3/human-tests/INSTRUCTIONS.md` has six tests:

1. Frame time on an Iris Xe-class laptop.
2. Choice 2 judged by eye.
3. Resolve and the father.
4. Hearing the wraith tell.
5. The haunted tab.
6. Fear versus confusion.

This machine has one GPU, so the integrated-GPU number is still owed (DECISIONS 24).
