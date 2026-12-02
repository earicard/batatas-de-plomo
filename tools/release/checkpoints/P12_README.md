# BDP Engineering Checkpoint — Preview 12 "Caracas Viva" (2026-12-02)

This export was built by `tools/release/make_checkpoint.py tools/release/checkpoints/P12.json` from committed files only.
- `BUILD_INFO.json` records the commit.
- `MANIFEST.sha256` lists every file.
- The ZIP is deterministic: the same commit and spec give a byte-identical ZIP.

**Unchanged:**
- Production (no republish; publication stays frozen).
- Ricardo hp = Infinity.
- Previews 1–11, byte-identical in `releases/`.
- The compatibility renderer remains the default; native parallax is an evaluation build only.
- Motorcycle and bicycle traffic and ¡Contra la pantalla! stay inactive.

## Playable (01_Playable)
| Build | Bytes | SHA-256 |
|---|---|---|
| BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_12.html (compat, default) | 18,561,906 | `667d91d6d0abd4eee1c7d145423e1fc5d5b39f85bf14a7a2059ed7ffa899756c` |
| BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_12_Native_Parallax.html (evaluation) | 22,509,410 | `d8e19e19529345c2c3d1b81ca7451ee434ece1cd8cd461fcd19772cc965b1b85` |

**Links:**
- https://claude.ai/artifact/F6FXJQFwJW2M1ZcTEmMSWo (compat)
- https://claude.ai/artifact/8H65ZezCABx5VBez8bRX1D (native)

These are the exact files the final regression ran on (`06_Regression_and_Performance/P12_final/summary.md`, which repeats the hashes).

**Final regression results**
- 24 PASS, 4 FLAKY (all pass in isolation) and 1 FAIL.
- The FAIL was a test-timing defect in `run.py`: it also failed on production.
- The defect is fixed; the clean rerun is in `P12_final_runfix`: run 7/7 and prod_run 7/7.
- NIGHT-001: 214/214.

## Integrated (exact versions in 06_Regression_and_Performance/v7_p12_REVIEW.md)
- **B3 Front Kick Rev2.** The B3 v1 cells are archived as `kickv1` for the provisional batatazo / terremoto.
- **El Pavito V1.** Adult male trendy civilians only.
- **Illustrated vehicles V1.0:**
  - sedan in 4 paints;
  - jeep in 2;
  - por puesto in 2, with its own left-facing lettering and lamps.

**Validated but not in the runtime:**
- Dog Batch B Rev2: Perrita, Peludo and Manchado. They pass the official validator; the runtime waits for an HQ decision on coat mapping or placements.
- Screen-gag V2 art: validated as artwork only.

**Excluded per HQ:** civilian and worker partials, and environment packages (none delivered).

## Requested by the departments
- `07_Artwork_Intake_Specs/v7_character_scale.json`: the exact scale file the official `support_sheet.py` needs.
- `07_Artwork_Intake_Specs/support_sheet.py`: the official validator, now with `screenGag` support (gag-aware validation contract in `ART_SPEC_DOG_SCREEN_GAG_V7.md`).
- `vehicle_sheet.py`.

## Contents
- **01_Playable:** both builds.
- **02_Integrated_Art_Intake:** handoff README and sums; per-package import notes and fragments; the Ricardo P12 timing / provisional / alignment data; the dog evaluation.
- **03_Screenshots:** actual-build captures:
  - kick contact in both facings and both renderers;
  - El Pavito states;
  - traffic by day, at night, night with rain, outage and fallback;
  - scale-evaluation comparisons;
  - readability evidence (desktop and mobile).
- **04_NIGHT-001:** `v7_night.py`, the report and screenshots.
- **05_Animation_Coverage:** the P12 matrix and the V7 inventory.
- **06_Regression_and_Performance:**
  - the review;
  - runner summaries: first run, test-repair reruns and final run, each with grouped and isolated results;
  - raw logs;
  - performance JSON.
- **07_Artwork_Intake_Specs:** all specs, the scale JSON, the validators, the scale evaluation and the readability review.
- **08_Project_Status:** TODO, PROGRESS, CLAUDE.md and `OUTSTANDING_TECHNICAL_ISSUES.md` (reconciled).
- **09_Tests_and_Tools:**
  - the harness, the runner and its README;
  - the P12 tests;
  - the preview build scripts;
  - the export tool;
  - the pipeline (`preview.py`, `sheet.py`).
