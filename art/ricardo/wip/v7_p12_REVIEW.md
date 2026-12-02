# V7 Preview 12 "Caracas Viva": engineering review (2026-12-02)

**Directives:** HQ Sync V5.5 (housekeeping and Preview 12 preparation) and the Preview 12 artwork intake V1.
**Baseline:** Preview 11 (commit `6e80291`). The compatibility renderer stays the default; native parallax is an evaluation build only.
**Unchanged:** production (no republish), Ricardo hp = Infinity, and all Previews 1–11, byte-identical in `releases/`.

| Build | Bytes | SHA-256 |
|---|---|---|
| `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_12.html` (compat, default) | 18,561,906 | `667d91d6d0abd4eee1c7d145423e1fc5d5b39f85bf14a7a2059ed7ffa899756c` |
| `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_12_Native_Parallax.html` (evaluation) | 22,509,410 | `d8e19e19529345c2c3d1b81ca7451ee434ece1cd8cd461fcd19772cc965b1b85` |

Build commands: `tools/release/previews/p12_compat.sh` and `p12_native.sh`.

## Intake reconciliation (against Preview 11)
- `BDP_Preview12_Art_Handoff_V1.zip`: all 6 nested archives match `SHA256SUMS.txt`, and each vehicle package's internal sums verify.
- None of them duplicates a Preview 11 asset; Preview 11 art is not reopened. Punch, cross, slap, uppercut, roundhouse, jump kick, idle, walk, run, weapon and lipazo are pixel- and timing-identical to P11 (checked by `test/v7_p12.py`).
- Originals are stored unchanged in `art/handoffs/preview12/`, `art/ricardo/sources/b3_kick_rev2/`, `art/civilians/civ_m02/v1/`, `art/vehicles/VEH_0{1,2,3}_*/` and `art/dogs/dog_batch_b_rev2_v5_5/`.

| Package (zip sha256) | Exact version | Disposition |
|---|---|---|
| RICARDO_V7_BATCH_B3_FRONT_KICK_REV2 (`08af2489…`) | 5 cells, sheet `209568b1…` | **Integrated**: `kick` only |
| CIV_M02_EL_PAVITO_V7_v1 (`31f0d493…`) | 18 cells, `civ_m02.png` `384f59a8…` | **Integrated** as `civ_trendy_v7`: adult men of role trendy |
| VEH_01_Sedan_V7_v1_0 (`1d60b5fb…`) | white `6ae93725…`, red `90bce5ad…`, blue `ccf7d3a6…`, yellow `87e67ac2…` | **Integrated** (`car` + 3 variants) |
| VEH_02_Jeep_V7_v1_0 (`eb298a76…`) | olive `89920ed2…`, blue `998f4cb0…` | **Integrated** (`jeep` + 1 variant) |
| VEH_03_Por_Puesto_V7_v1_0 (`067ff89d…`) | tricolor `e1486758…`, green `2029c752…` | **Integrated** (`bus` + 1 variant, own left-facing lettering) |
| DOG_BATCH_B_REV2 V5.5 (`3d38aa56…`), 3 ambient coats | dog_c / d / e v0.2 review | **Validated (official PASS), runtime deferred**: needs an HQ mapping or placement decision. See `art/dogs/dog_batch_b_rev2_v5_5/ENGINEERING_EVALUATION_P12.md` |
| Dog screen-gag V2 review art | 5 splats | **Validated as artwork only** (new `screenGag` checks); not imported, feature inactive |

**Excluded per HQ (not waited on):** older civilian and street-worker partials, and new environment packages (none delivered).

## 1. B3 Front Kick Rev2
- **Batch:** `art/ricardo/wip/v7_play_p12` is P11's batch plus the kick. The P11 batch is untouched.
- **Kick timing:** 5 cells, sequence 1-2-3-4-5-1, `contact` [3,3], syncWeights [.03,.03,.03,.09,.07,.07]. That gives 0.32 s, and the contact cell covers the unchanged ATK window 0.09–0.18 s.
- **Alignment:** frame 1 is byte-identical to the A1 Rev2 guard, and the support boot is identical. Used as delivered, with no offset.
- **Archived v1 cells:** the provisional batatazo (6 frames) and terremoto (2 frames) were drawn from the B3 v1 kick cells. Following the precedent HQ approved for `crossv1`, those cells are kept as an archived bank, `kickv1`, so both substitutes are unchanged (verified pixel by pixel).
- **Runtime checks (`test/v7_p12.py`, both builds and both facings):**
  - the contact cell is shown for the whole damage window, and hitstop holds it;
  - the kick connects at 27 px and recovers to idle;
  - hit or miss at 2–38 px is identical to P11;
  - K K gives kick then roundhouse (chain at 0.16 s), J J K and kick-then-J are identical to P11.
- **Contact** (package geometry, confirmed in the captures `v7_p12_screens/*_kick_contact_dir{R,L}.png`):
  - boot tip 34 logical px ahead, which is the edge of the unchanged 34-px range;
  - contact centre 27 px above ground (HQ target 23–30);
  - the full boot edge spans 19.5–34.5 px.

## 2. El Pavito (CIV_M02 V1)
- **Official validator:** PASS, 0 errors (`support_sheet.py` with the exact `art/scale/v7_character_scale.json`). Height 49 game px, civilian scale class. Warnings: `scared` / `getup` / `down` missing (they fall back), and the flee flight frames are 4–6 sheet px airborne, which is intentional.
- **Binding:** `{"fem": false, "old": false, "named": false}`. In La Castellana no woman, elder, story NPC or other role used the sheet. The boutique vendedora (trendy, woman, named) keeps her look. A forced adult male trendy civilian gets the sheet; the same civilian as a woman does not.
- **States:** idle, walk, talk, flee, hurt and KO all come from his sheet in both facings. Walk playback is speed-scaled (declared walk 28 / flee 90).
- **Open for art (HQ note):** foot planting in the walk was not verified by the department. In motion it reads correctly at gameplay size; a frame-level foot-slide audit belongs to the next art pass.

## 3. Illustrated vehicles (VEH_01–03 V1.0)
- **Validator:** `vehicle_sheet.py` (identical to the copy in the package) passes with 0 errors and 0 warnings, on each fragment and on the merged preview manifest.
- **Size:** exactly at the S1 footprint: sedan 46×26, jeep 40×24, por puesto 64×32 logical px, nothing below ground.
- **How they are staged:** only the atlases, under `sprites/v7/`, through the new `preview.py --vehicles`. Only `vehicles` entries are merged. There are no `traffic` or `parked` entries.
- **Runtime checks:**
  - every paint, both facings and wheel cells at distance 0/7/13/19 are drawn **pixel-exact** from the sheet;
  - the left-bound por puesto uses its own lettered `drive_left` cells, so the mirrored "POR PUESTO" (known issue R11) is fixed for the illustrated bus;
  - colour mapping is index mod 4; the detour carts keep red, yellow and blue;
  - all lamp pixels lie on the body;
  - day, night, night with rain, and outage are captured;
  - traffic kinds are unchanged (car / jeep / bus);
  - with the sheets removed, traffic falls back to procedural.
- **NIGHT-001:** 214/214, with the real sheets on screen. The bus beam uses the contract example [30,198,30].
- **Bus legibility (department note):** the small lettering reads at density 2. At 1× it is legible as a word shape but not crisp. Accepted for experimental use.

## 4. Housekeeping (HQ Sync V5.5)
1. **Harness exit codes and version-aware expectations.** See `test/README_REGRESSION.md`.
   - Every suite now exits non-zero on failure.
   - `mission.py` and `run.py` had been dead checks since v4: they stayed inside the intro cinematic. They now really play the game and assert tequeño, Jefecito and leg day.
   - The new runner `test/run_regression.py` reports grouped and isolated results separately.
2. **Reconciled outstanding issues:** `art/OUTSTANDING_TECHNICAL_ISSUES.md`, now kept in the repository.
3. **No assertion was weakened.** Every test change makes the scenario deterministic or version-aware, and each one is documented in place:
   - the scene for the combo test;
   - one target per strike, held inside the range;
   - waiting for the mayor call;
   - door tests clear loose pickups first (finding R12).

   These repairs explain the old intermittent "J J J first-burst miss" (an enemy drifting to the jab's 26-px range edge) and the v2 door failures (the mayor-call cinematic arriving 5.2 s after a mission).
4. **NPC / prop scale:** isolated render-only evaluation; see `art/scale/PROCEDURAL_SCALE_EVALUATION_P12.md`. Recommendation 1.35×, not activated.
5. **Readability:** 12 findings recorded in `art/ricardo/wip/READABILITY_REVIEW_P11.md`. One cause was found: the interior name banner (`G.distT`) produces both the doubled labels and the stale room label outside.
6. **Reproducible exports:**
   - `tools/release/make_checkpoint.py` (committed files only, `MANIFEST.sha256`, `BUILD_INFO.json`, deterministic ZIP);
   - `tools/release/previews/*.sh` (exact build commands);
   - `test/run_regression.py`.

## 5. Regression (actual P12 executables; heavy suites at most 3 at a time)
Full runner on the release builds: `test/reports/P12/summary.md`. Re-run after the test repairs: `test/reports/P12_final/summary.md`.

**First full run:**
- **16 suites passed outright,** including:
  - NIGHT-001 214;
  - `v7_p12` 144, `v7_p10_1` 84, `v7_p10` 48;
  - `v7_vehicles` 17 + 17;
  - `v7_p9` 31, `v7_p8` 43, `v7_p7` 77;
  - mobile, `v4_nav_save` and `v3` on both renderers and on production.
- **Eight suites were FLAKY** (they failed grouped and passed in isolation): `v7_p11`, mission, `v4_cine`, `v4_cine_native`, run, prod_run, prod_mobile and prod_v4_cine.
- **Five suites FAILED, all test defects, since repaired:**
  - `v7_p5`: the cell bound came from the P5 batch folder;
  - `v7_p2`: the combo ran inside a restored interior with a drifting target;
  - v2 and prod_v2: doors were pressed inside the mayor-call cinematic;
  - prod_mission: the same mayor call.

  After the repairs all five pass on P12 and on production (`test/reports/P12_fixes*`, plus the final run).

**Final full run on the published release files** (`test/reports/P12_final/summary.md`, git `d025f4a`, hashes match §0):
- **24 PASS** grouped. These include:
  - NIGHT-001 214/214;
  - all five suites repaired after the first run;
  - every production suite except prod_run.
- **4 FLAKY** (failed grouped, passed in an isolated rerun):
  - `v7_p12` (140 → 144 PASS alone) and `v7_p11` (126 → 136): the chain/interruption comparison between two pages running in parallel is timing-sensitive under load (input lands one frame later on one page). Same class as the first run. Alone, both match the reference releases exactly.
  - `v7_p7` (75 → 77).
  - prod_run (see below).
- **1 FAIL, `run`:** "map opens" failed in both the grouped and the isolated run. prod_run failed the same check against **production**, so it is not a P12 regression. It was a defect in my V5.5 repair: the test read `G.mode` after pressing M a second time, which had already closed the map.
  - Fix: read the mode while the map is open, and add a "map closes back to play" check (the assertion was strengthened, not loosened).
  - The prod_run isolated rerun already used the fixed file, which is why it shows 6 PASS lines.
  - Clean rerun of both suites with the fixed test: `test/reports/P12_final_runfix/summary.md`. **run PASS 7/7, prod_run PASS 7/7.**
- **Net result:** no suite fails on P12 that passes on production, and no failure reproduces alone.
- **Known limitation:** grouped parallel runs of the two-page chain comparisons (`v7_p11`, `v7_p12`) stay load-sensitive. Isolation is the authoritative signal for those, and the runner reports them as FLAKY rather than hiding them.

There were 0 console errors and hp stayed Infinity in every suite.

**Performance**
- **Same-session A/B, P11 against P12 compat, mobile with 4× CPU throttle:** P11 44–57.5 fps, P12 48.5–60.5 fps; run sweep 54.7–54.8 against 53.7–56.7. No measurable cost from the vehicle sheets. Absolute numbers vary between sessions on this machine.
- **Desktop:** 60–61 fps.
- **Size:** compat +0.37 MB against P11 (8 vehicle atlases, Pavito, kick).
