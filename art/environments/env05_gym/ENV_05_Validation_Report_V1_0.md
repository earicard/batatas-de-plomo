# ENV_05 — Gimnasio El Tronco | Validation V1.0

**Disposition:** PASS for asset structure and isolated Preview 6 rendering / interaction selection. Experimental integration candidate, not release certification. HQ artistic acceptance pending.

## Sources and scope
Read the full ART_SPEC_ENVIRONMENTS_V7.md and inspected the actual Library executable `BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_6.html`. SHA-256 of tested executable: `58cda35d6036bcb151e54803a54529140d83b2dc7ccff93418620c419b8cc86a`. No game source was modified; temporary isolated Playwright/Chromium harness injected the new image and one manifest entry in memory. Local storage was stubbed; no user save was touched. Existing ENV_01–04 artifacts were not changed or included.

## Geometry and visual registration
- Scene `gym`: 480 × 216 game px, 960 × 432 RGB PNG at density 2. Floor starts near Y146; walkable feet Y152–206. Horizontal camera X0–96; fixed Y.
- Exterior door street X1582; interior exit X460, Y152. Visual exit center approximately X460; visible doorway is wider/taller than procedural 20×38 game-pixel door, an artistic scale choice only.
- Reception (70,152) / legday; scale (120,160); trainer (150,190) / reto; mirror (250,152); barrel (420,170), mandarria drop. Four additional gym NPCs retain the engine's runtime-generated positions.
- Fixed rear-wall treadmills, bench press, dumbbell racks, mirror, lockers and reception desk are illustrative scenery; the scale and barrel are NOT baked into the art. No playable characters or dynamic props are in the runtime image. No front occluder added.
- V7 comparison uses the actual Preview 6 `ricardo_exp4` idle frame (134 sheet px visible, 67 game px) and `choro_v7` idle frame (94 sheet px visible, 47 game px), the latter a comparison reference rather than a change to gym enemy roster.

## Measured results
| Check | Result |
|---|---|
| Native PNG dimensions | PASS: 960 × 432 |
| Active artwork | PASS: 796,596 bytes / 1,000,000-byte target |
| Raw camera overlaps X0 / 48 / 96 | 3/3 pixel-exact |
| Actual Preview 6 background camera renders vs master | 3/3 pixel-exact |
| Geometry and complete interaction metadata | Identical before / after |
| Interactive prop entries | 2/2 unchanged |
| NPC entries | 6/6 unchanged |
| Interaction entries | 9/9 unchanged |
| Nearest interaction targets: exit, mirror, scale, reception, trainer | 5/5 correct |
| Other interior Arepera | Pixel-identical sampled background |
| Existing street manifest | Identical before / after |
| Browser page errors | 0 |
| Native and compatibility manifests | Identical |

See runtime_test.json for the recorded results and `previews/runtime_camera_*.png` for direct engine captures. `runtime_gameplay_768x432.png` shows live procedural NPCs and equipment; the character comparison crops are offline composites using embedded sprite cells. The gym `legday` defeat/boss (`temu`) and `reto` combo mission definitions remain present; mission execution not tested.

## Limitations and acceptance gates
The fictional gym is a period-inspired original illustration, not a photo-verified historical interior. The decorative exit has an enlarged doorway, the mirrors/CRT are static, and procedural civilian/prop style remains visibly different. The small flag and equipment details are illustrative, not verified period artifacts. Full entry/exit transitions, scale and mirror callback effects, mission combat and reward progression, save/load, controller input and performance have not been tested. The published Preview 6 executable is unmodified; import/regression in next release remains Engineering's responsibility. No new budget exception is needed for this interior alone; overall embedded build budget must be checked by Engineering.
