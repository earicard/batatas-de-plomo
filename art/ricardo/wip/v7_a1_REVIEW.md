# Ricardo V7 — Batch A1 (fighting breathing idle) — integration review

**Status (2026-11-30):** V7 = new EXPERIMENTAL baseline. Not live. Anatomy untouched; no frames generated or redrawn.
**Originals:** `art/ricardo/sources/v7_a1/` (zip, 6×512² sources, original sheet, both normalized variants, GIFs, README) — unedited.
**Preview:** `dist/preview_v7_a1.html` — lab opens with **V4 | V6 | V7-ORIG | V7-PAL-V6 | V7-PAL-V7** side by side at Plaza Altamira; F2 cycles all five during play.
**Screens / GIFs:** `art/ricardo/wip/v7_a1_screens/`.

## Configuration
`idle` = `ricardo_idle_01..06`, **7 fps** loop, density 2, anchor [80,160], facing right. Grip points measured from the front fist (`hands.json`, cell px ≈ [116–118, 74–76]). Three variants: `wip/v7_a1_orig` (original colours), `wip/v7_a1_canon` (V6 palette), `wip/v7_a1_v7pal` (proposed V7 palette).
In previews, standing/personality animations the batch has not delivered reuse its own idle (`--idle-alias`), so Ricardo stays V7 while standing or relaxed; walking and attacks are fully V4 until their batches land (no mixing inside an animation).

## Verified
| Check | Result |
|---|---|
| Cells, alpha | 176×168, binary alpha, 0 partial pixels |
| Height / ground | 133–134 px, lowest pixel y 159 (ground 160 ✓) |
| Boot contact | identical bounds in all 6 frames (x 35–54 and 90–125, centres 44 / 108) — feet locked ✓ |
| Silhouette change | 1.10–3.99 % per step incl. 6→1 ✓ |
| Loop 6→1 | silhouette 1.36 % ✓; texture jump on the legs (16–17 % of leg pixels change, highest of the loop) |
| Guard / hands | front fist moves 1–2 px through the loop ✓ |
| Gameplay | idle at Plaza Altamira ✓, weapon held at the measured grip ✓, relaxed after 5 s ✓, back to fighting near enemies ✓, combat ✓, hp ∞ ✓, 61 fps, 0 console errors |

## Remaining technical issues (art side)
1. **Face shimmer:** after compensating for the breathing motion, 22–49 % of face pixels still change between frames (stubble, teeth and shading are re-rendered each frame). Visible at zoom, mild at 1×. Request: one face, carried rigidly with the breathing (shift only).
2. **Static-area texture flicker:** lower legs 6–16 % and boots 1–8 % of pixels change per frame although they should not move. Request: boots and lower legs pixel-identical across all frames.
3. **Original-colour variant is not pixel art:** ~5 250 colours per frame (19 879 across the loop) from Lanczos resampling — breaks the ≤ 64-colour rule. Use a palette variant for production.
4. **V6 palette damages V7:** mean ΔE 4.6 vs the original colours, teeth become a bright ivory blob that blinks on/off between frames, static flicker rises to 18–19 %.

## Canonical V7 palette — APPROVED 2026-11-30
`art/ricardo/palette/v7_palette_v1.json` (+ swatch): 64 colours, k-means in CIELAB over all six V7 frames + a teeth tone sampled from V7 (203,177,162).
| Variant | Colours | ΔE vs original | Leg / boot flicker |
|---|---|---|---|
| V7 original colours | 19 879 | 0 | 8.7 % / 4.0 % |
| V7 on V6 palette | 49 | 4.63 | 18.4 % / 19.2 % |
| **V7 on V7 palette** | **64** | **1.92** | **9.7 % / 6.8 %** |
Approved as the canonical V7 palette (`v7_palette_v1.json`, `.gpl`, `.hex`). All future V7 batches use it.

## Timing — approved defaults (2026-11-30)
Fighting idle ≈ 2.4 s `[0.45,0.35,0.35,0.55,0.35,0.35]`, relaxed ≈ 3.0 s `[0.55,0.40,0.40,0.70,0.45,0.50]` (`art/ricardo/timing/v7_defaults.json`); 2.8 s holds variant kept as the lab alternative. Preview `dist/preview_v7_current.html`. Next: A1 Revision 2 from one canonical pose.

## Timing variants (2026-11-30, no new art)
A1 = exhale (f1) → peak inhale (f4) → exhale (f6). Engine-verified variants over the same six cells: 7 fps (0.86 s), 2.4 s `[0.45,0.35,0.35,0.55,0.35,0.35]`, 3.0 s `[0.55,0.40,0.40,0.70,0.45,0.50]`, 2.8 s sequence `[1,2,3,4,4,5,6,6]` with holds. Preview `dist/preview_v7_a1_timing.html`; test `test/v7_timing.py`.
