# ENV_06 — Arepera La Reina | Production validation V1.0

Date: 2026-12-01. HQ dispatch V3/V4. Status: production candidate, ready for experimental integration; HQ artistic acceptance and target-build regression pending.

## Sources and preservation
- Read Engineering `ART_SPEC_ENVIRONMENTS_V7.md`, `BDP_HQ_Department_Dispatch_2026-12-01_V3.md`, V4 and HQ candidate render QA. Inspected actual archived `BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_6.html`, SHA-256 `58cda35d6036bcb151e54803a54529140d83b2dc7ccff93418620c419b8cc86a`. Preview 8/9 HTML not present in inspected Engineering inventory. No released build or ENV_01–05 assets edited.
- Preview 6 source: `buildInteriors`, `newScene`, `DOORS`, `IEXIT`, `interactables`, `nearestInteract`, `MISSIONS.tequeno`, `drawSkyAndBack`, `drawLayer` and `drawLayersById`.

## Geometry and asset
- Scene `arepera`; width 420, height 216 logical pixels; density 2, master 840 × 432. Camera X0–36; logical viewport 384 × 216. Floor starts Y146 (sheet row 292), walkable feet Y152–206. Exterior world entry X779; exit X400 Y152 (door center sheet X800, door 44 × 76 sheet pixels; sign centered above). Original counter X40–240 is interpreted in the back wall. Staff X70 Y152 and Carmen X130 Y152. Three tables at (230,176), (300,190), (360,170); six chairs at ±18 X with existing Y offsets; box (30,170) drops `sarten`. All remain dynamic. No foreground occluder.
- `backgrounds/env06_arepera_room.png`: 674,489 bytes (0.674 MB); under 1,000,000 byte interior target. Identical native and compatibility manifests use full `room` entry, parallax 1, x0/y0, density 2, no repeat/front. No partial-scene fallback workaround needed.

## Actual renderer smoke test
Temporary Playwright Chromium harness injected only new PNG and Arepera manifest entry into memory using existing engine functions. Source file unchanged. requestAnimationFrame suppressed, storage stubbed, no live save touched; canvas transform set to existing density 2. `runtime_test.json` retains snapshots and actual results. Same cached scene used before/after to avoid random civilian placement differences. Captures are forced states, not release gameplay recordings.

| Test | Result |
|---|---|
| PNG dimensions/decode | PASS |
| Raw camera crop vs continuous master | 3/3 exact |
| All pairwise crop overlaps | 3/3 exact |
| Actual renderer background vs master | 3/3 pixel-identical (X0,18,36) |
| Scene snapshots including mission definition | Equal |
| Existing props | 10/10 unchanged (3 tables, 6 chairs, box) |
| NPC entries | 6/6 unchanged (Carmen, staff, 4 customers) |
| Interaction entries | 8/8 unchanged |
| Nearest selectable targets | 8/8 exact (Carmen, exit, six chairs) |
| Non-interactive staff X70 | No target, as expected |
| Other manifest entries | Unchanged |
| Gym fallback render | Identical before/after |
| Browser page errors | 0 |

Scale comparison uses the active embedded `ricardo_exp` Ricardo and choro through the actual renderer at their existing game sizes, not regenerated figures. Full render at X18 shows the real procedural staff, customers, furniture and HUD. Static background includes the cooler, fixed kitchen equipment, menu and counter, no characters or movable floor furniture. Character preview uses isolated test enemy, not a new scene entity or mission change.

## Limitations / approval gates
- Original fictional, period-inspired interior; no verified historical interior photographs. Minor vertical tile stretch/seam around registered exit and intentionally small inherited exit relative to Ricardo. Static griddle steam and cooler are decorative. Procedural NPCs and furniture remain visually inconsistent with V7 Ricardo and background; no blanket rescaling authorized. HUD overlaps upper signage in actual render; existing location notification semantics retained, no UI changes.
- Preview 6 isolated background rendering and selection tests only. No callbacks executed, no complete mission, combat, enter/exit, dialogue progression, save, weather, mobile/FPS or actual Preview 8/9 regression. Existing prior room and exterior artwork not re-embedded. No native exterior optimization or additional interior initiated; V4 requires actual P8 review before next interior.
- Engineering should merge only new Arepera entry and image, test against actual latest build, keep released builds unchanged. See Claude instructions. HQ acceptance pending.
