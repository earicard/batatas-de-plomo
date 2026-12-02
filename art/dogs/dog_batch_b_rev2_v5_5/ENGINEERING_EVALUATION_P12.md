# DOG_BATCH_B Rev2 (V5.5): engineering evaluation (Preview 12, 2026-12-02)

**Package:** `DOG_BATCH_B_REV2_HANDOFF_V5_5.zip`, stored unchanged in this folder. It passes `SHA256SUMS.txt` in the Preview 12 handoff.

## Dependency requested by the department
The official validator could not start in the department's environment because it needs `art/scale/v7_character_scale.json`.
- That file is shipped unchanged in the Preview 12 engineering export (`07_Artwork_Intake_Specs/v7_character_scale.json`).
- `tools/pipeline/support_sheet.py` is shipped with it. It has the dog checks plus the new `screenGag` checks.
- Rule for the department: run the validator from the repository layout, so that `tools/pipeline/` sits next to `art/scale/`.

## Ambient coats: official validator PASS (0 errors, 0 warnings)
| Package | Engine key | Colours | Head top stand / walk (game px, spec 18–22) | Length stand / walk (bbox, game px) |
|---|---|---|---|---|
| DOG_03 La Perrita v0.2 | `dog_c_v7` | 24 | 21–22 / 19.5–20.5 | 37.5–39 / 40–43 |
| DOG_04 El Peludo v0.2 | `dog_d_v7` | 24 | 21–22 / 20 | 35.5–36 / 37–39.5 |
| DOG_05 Manchado v0.2 | `dog_e_v7` | 24 | 21.5–22 / 19.5–21 | 36.5–37 / 38–41.5 |

- All three use 112×72 cells, density 2, anchor [56,64], binary alpha, and stand / walk(speed 28) / rest.
- On the contact sheet the three coats read clearly and are distinct from Batch A: red-collared caramel, shaggy charcoal with tan beard, chestnut-and-white freckled.
- Each rest pose goes from lying alert to sleeping.

**Runtime decision: NOT added to the Preview 12 runtime (deferred, nothing rejected).**
- The packages carry no placement or variant link: the department wrote "No new placement or variant link changes".
- Adding them to `dog_v7.variants` would change which coat the existing owner-follow dog and the existing resting dogs show (coat = owner id mod number of coats). HQ asked to preserve existing behaviour.
- Embedding sheets that nothing draws would only add size.

**What HQ needs to decide to activate them** (data only; the engine is ready):
- (a) which resting-dog placements switch coat, for example the La Castellana dog becomes La Perrita; or
- (b) a new variant order for owner-follow dogs.

Either way, NIGHT-001 and `test/v7_p10_1.py` are re-run. The gait (the walk cells under the distance-driven player) still needs the department's foot-contact review.

## Screen-gag review art (V2): validated as ARTWORK ONLY, not imported, feature inactive
- `support_sheet.py` with `screenGag` support: all 5 splats PASS.
  - 256×224, anchor [128,112], density 2, binary alpha, 32 colours.
  - `dog` links: `dog_v7`, `dog_b_v7`, `dog_c_v7`, `dog_d_v7`, `dog_e_v7`.
- `splat` only; no `slide` / `dizzy` cells.
- The department's own notes stand: the black-white splat is a recolour, the Manchado ear differs, and collar fidelity needs review.
- Nothing reads `screenGag` at runtime, and ¡Contra la pantalla! is not implemented.
