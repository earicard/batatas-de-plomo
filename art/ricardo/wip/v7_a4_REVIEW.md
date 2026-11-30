# Ricardo V7 — Batch A4 (walk) — integration review

**Status (2026-11-30):** EXPERIMENTAL preview only; production untouched. No anatomy changes, no redrawing; the only image operation is a whole-frame vertical shift for root alignment.
**Originals:** `art/ricardo/sources/v7_a4_walk/` (zip, sheet, 8 sources, palette + original-colour frames, timing, validation, README) — unedited.
**Preview:** `dist/preview_v7_walk.html` — lab opens on `walk` with V4 | V7 as delivered (10 fps) | V7 aligned + foot-matched (8 steps) | V7 aligned + foot-matched (7 steps). New lab **treadmill** (`CINTA`, key T): the ground scrolls at Ricardo's real speed (walk 72, run 135 game px/s), so foot sliding is visible. Frame-rate comparison: `dist/preview_v7_walk_fps.html` (8 / 9 / 10 / 11 / 12 fps side by side).
**Screens / GIFs / video:** `art/ricardo/wip/v7_a4_screens/`. **Test:** `test/v7_walk.py` (17 checks, all pass).

## 1. Contract checks — pass
8 unique frames, 176×168, binary alpha, all pixels in `v7_palette_v1`, height 133–135, nothing clipped, density 2, anchor [80,160]. Head stays at x 80–81 in every frame (upper body is horizontally stable).

## 2. Root alignment
The two sheet rows used different ground lines: the planted boot rests on **y 158 in frames 1–4 and on y 159–160 in frames 5–8**, so a planted foot hops 1–2 px at 4→5 and 8→1.
Fix in the pipeline (no redraw): whole-frame vertical shift so every planted boot rests on y 159, the same row as the V7 idle — `dy = {1:+1, 2:+1, 3:+1, 4:+1, 5:0, 6:+1, 7:0, 8:−1}` (`wip/v7_slice_al/ALIGNMENT.json`). No horizontal shift is needed.

## 3. Foot contact and sliding (world space, walk speed 72 game px/s = 144 sheet px/s)
Planted-boot contact-patch movement inside the sprite per step (sheet px; negative = backwards, as it should be):
| Step | 1→2 | 2→3 | 3→4 | 4→5 | 5→6 | 6→7 | 7→8 | 8→1 |
|---|---|---|---|---|---|---|---|---|
| Planted boot | A −6.8 | A −15.1 | A **−0.7** | A −23.1 | B −9.6 | B −25.3 | B −15.4 | B −9.1 |
Step A (boot A planted, frames 1→5) travels 45.7 px, step B (frames 5→1) 59.4 px — **the two steps differ by 30 %**. One cycle covers 52.6 game px, so feet match the body at a 0.73 s cycle. The spacing per frame is very uneven (0.7 to 25.3 px), so **no uniform frame rate can stop the sliding**:
| Timing | Cycle | Mean slide / step | Max |
|---|---|---|---|
| 8 fps | 1.00 s | 3.98 game px | 8.65 |
| 9 fps | 0.89 s | 3.48 | 7.65 |
| 10 fps (delivered) | 0.80 s | 3.29 | 6.85 |
| 11 fps | 0.73 s | 3.29 | 6.20 |
| 12 fps | 0.67 s | 3.29 | 6.65 |
| **foot-matched, 8 steps (recommended)** | **0.77 s** | **0.56** | 2.53 (only at 3→4) |
| foot-matched, frame 4 dropped | 0.73 s | 0.00 | 0.00 |
| foot-matched + 30 ms holds on the contact poses | 0.83 s | 0.86 | 2.53 |
Reference — **live V4 walk**: its contact patches never move backwards (98 → 108/61 → 71 → 84.5), so its feet slide with the body at the full speed (~8 game px per frame at 9 fps).
Holding the contact poses for weight costs ≈ 2.2 game px of slide per 30 ms with the current art and an unchanged movement engine — so heavier contacts are best done in the art (spacing), not with holds.

## 4. Recommended order and durations
- **Default (keeps all 8 delivered frames):** sequence `1-2-3-4-5-6-7-8`, durations **`[0.05, 0.10, 0.04, 0.16, 0.07, 0.17, 0.11, 0.07]`** (0.77 s) — mean slide 0.56 game px.
- **Alternative (zero slide):** sequence `1-2-3-5-6-7-8`, durations `[0.05, 0.10, 0.17, 0.07, 0.17, 0.11, 0.06]` (0.73 s).
- **Run** (no run art yet): in previews `run` reuses the V7 walk at the engine's speed ratio (135/72), so walk → run never swaps to V4 art.
- Weakness of both: the contact pose (frame 1) shows for only 50 ms because the art moves the planted foot just 6.8 px from frame 1 to 2.

## 5. Animation evaluation
| Item | Finding |
|---|---|
| Frames 3 and 4 | near-duplicates: planted boot moves 0.7 px, silhouette changes 12 %; only the swing foot and arm differ slightly |
| 7 → 8 and 8 → 1 | **near-arm discontinuity:** the near arm is forward (fist over the belly) in frames 5, 6 and 8 but swung back at the side in frame 7 (whose torso also turns more frontal, belt visible straight across); the arm goes forward → back → forward → back across 6 → 7 → 8 → 1. The legs in frame 7 are in the correct phase, so reordering cannot fix it |
| Alternating feet | correct: boot A planted frames 1–5, boot B frames 5–1; the near arm opposes the legs in frames 1–6 |
| Upper body | head x 80–81 and head top y 27 in every frame — stable, but **no vertical bob** at all (a heavyweight usually dips 1–2 px on contact) |
| Face shimmer | 25 % of face pixels change per step after motion compensation (A1 idle: 23 %) — the face is re-rendered every frame |
| Denim / torso | 56 % / 34 % changed per step, but most of that is real limb motion (legs bending, arms crossing the torso); not a clean flicker measure |
| Belly | moves with the torso; reads well; frame 7 shows a different (more frontal) belly/belt silhouette |
| View | the walk is a strict side profile while the V7 idle is three-quarter, so idle ↔ walk turns the body abruptly — decide whether that is acceptable |
| Weapon | grip points measured from the near fist for all 8 frames; a held weapon follows the walk (7 distinct grip positions over a cycle) |

## 6. Gameplay and transitions (real game, Plaza Altamira) — all pass
idle → walk · walk → fighting idle · relaxed → walk with direction reversal · walk → relaxed (after 5 s) · walk → run (V7 walk alias) · diagonal up-right / down-left · weapon-equipped walk · walk → punch · walk → kick (attacks start from walking; punch/kick are still entirely V4 animations) · hits register · hp ∞ · 60 fps · world walk speed unchanged (72 px/s). No animation mixes V4 and V7 frames.

## 7. Artwork corrections requested (for the art thread)
1. **Even foot spacing:** the planted boot should move backwards by about the same amount every frame (≈ 14 sheet px per frame at 10 fps for 72 game px/s), and both steps should have the same length (now 45.7 vs 59.4 px).
2. **Frame 4:** make it a distinct passing pose (e.g. the "up" position with a 1–2 px body rise) or drop it.
3. **Near-arm continuity in frames 7–8:** the near arm should swing back steadily from frame 5 to frame 1; frame 7's arm and torso orientation break the cycle.
4. **One ground line** for all frames (now 1–2 px apart between the sheet's rows; corrected in the pipeline for the preview).
5. **One canonical head** carried through the cycle (face shimmer).
6. Optional for weight: a 1–2 px body dip on the contact frames (1 and 5), with the boots staying on the ground.
7. Decide the walk's viewing angle (profile vs the idle's three-quarter view).
8. Render poses separately on one transparent canvas instead of cropping them from a presentation sheet.
