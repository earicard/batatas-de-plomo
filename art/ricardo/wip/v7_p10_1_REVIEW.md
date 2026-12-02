# V7 Preview 10.1 "Caracas Viva": ambient resting dogs (2026-12-01)

**Builds**
- `dist/preview_v7_arcade_p10_1.html` (compat, 17,428,820 bytes)
- `dist/preview_v7_arcade_p10_1_native.html` (native parallax, 21,376,324 bytes)

Release copies are in `releases/…Preview_10_1*.html`. Preview 10 is frozen.

**Unchanged:** production (no `dogs` data there; the artifact was not republished), Ricardo hp = Infinity, and Previews 1–10.

## Change
HQ approved both coats (`dog_v7` caramel, `dog_b_v7` black-and-white) for experimental use. The five resting-dog placements are now drawn from data, as follows:
- **Manifest:** `dogs`, built from `art/dogs/dog_batch_a_v1/ambient_resting_dogs_v1.json` with `preview.py --ambient`.
- **Engine:** `restDogList` / `drawRestDog`, about 6 lines in `src/07_game.js`.
- **Behaviour:** presentation only. Each dog plays `rest`, depth-sorted, with a contact shadow. Dogs have no entity, AI, hitbox, sound or interaction. They are skipped under V4 art or when a sheet is missing.
- **Debug:** `__B.interactables` and `__B.restDogList`.

Testing moved two dogs off interaction spots:
- dog 2 from 2345 to 2368 (it was 21 px from the billboard spot);
- dog 3 from 3050 to 3010 (it was 20 px from the fountain spot).

Placements and clearances: `art/dogs/DOG_BATCH_A_ENGINEERING_EVALUATION.md`.

**Still disabled:** motorcycle / bicycle traffic (`traffic` is absent). ¡Contra la pantalla! is not implemented.

## Regression (P10.1 executables)
| Suite | Result |
|---|---|
| `test/v7_p10_1.py` resting dogs | **84/84**, both builds |
| NIGHT-001 `test/v7_night.py` | **214/214**: production, P10.1 compat, P10.1 native |
| `test/v7_p10.py` Panadero + owner-follow dogs | 48/48 |
| `test/v7_vehicles.py` | 17/17, each build |
| `v7_p9` | 31/31 |
| `v7_p5` | 114/114 |
| `v7_p2` | 37/37 |
| `v7_p8` | 42/43, title check only |
| `v7_p7` | 76/77, title check only |
| `v4_cine` / `v4_nav_save` / mobile | 19 / 21 / 60.5 fps, both builds |
| mission, v3, run, v2 on P10.1 | pass, hp inf |
| Production run, mission, v2, v3, mobile, v4_cine, v4_nav_save | pass, hp inf, 0 errors |

There were 0 console errors.

In a grouped run, v7_p5 hit the known J J J first-burst miss (dir 1) and v7_p2 failed 2 checks. Both suites pass in full when run alone (114/114 and 37/37).

## Previously dispatched items: NOT integrated (never received in this workspace)
- **B1 Jab Rev 2, B2 Cross Rev 2:** no package has arrived. Every handoff received so far (Preview 5–8 packages, Initial Cast + Dogs V1) contains B1–B7 v1 only. The live V7 jab and cross are still the Rev 1 cells (`ricardo_cross_01–06` …).
- **Illustrated Arepera (ENV_06):** no package received. The Arepera stays procedural; the room layer with `signage` is ready (`art/INTAKE_NEXT_ART_P9.md`).
- **Revised interior doors (2):** no package received. HQ Sync V5.2 itself lists "Existing door revisions still pending integration".

All of these integrate as soon as the files are attached; the intake paths are ready.
