# Ricardo V7 — B1 quick jab + B2 powerful cross: integration review (2026-11-30)

**Status:** experimental only. Production (`assets/sprites/ricardo.png`, `assets/manifest.json`, `dist/index.html`) unchanged. No artwork was generated or redrawn on the engineering side; the delivered cells were only moved as whole frames (+1 px down).

## Experimental playable baseline — `dist/preview_v7_play.html`
WIP batch `art/ricardo/wip/v7_play/` (cells stored once, several timings over the same cells). F2 in gameplay and VISTA in the lab switch sheets.

| Sheet | idle | walk | jab (`punch`) | cross |
|---|---|---|---|---|
| **V7_PLAY (default)** | A1, 2.4 s | A4 aligned, matched-8 `[0.05,0.10,0.04,0.16,0.07,0.17,0.11,0.07]` (0.77 s) | cells 2–6, weights `[0.02,0.02,0.07,0.05,0.04]` | cells 2–6, weights `[0.025,0.025,0.08,0.045,0.065]` |
| V7_WALK7 | same | 7-step zero-slide `[1,2,3,5,6,7,8]` | default | default |
| V7_JAB6 | same | matched-8 | all 6 cells `[0.0133,0.0133,0.0134,0.07,0.05,0.04]` | default |
| V7_ART_TIMING | same | matched-8 | delivered 40/40/40/50/40/40 ms (stretched to 0.2 s) | delivered 15/20/15/80/45/65 ms |
| V4 (live) | — | — | — | — |

Everything not delivered (relaxed/personality → V7 idle alias; run → V7 walk alias; slap, kick, specials, weapons → whole live V4 animations). No animation contains frames from two versions.

## Engine timing (confirmed on the current branch, unchanged)
| Attack | `ATK` | Damage window | Hit check (7-px enemy) |
|---|---|---|---|
| jab | d 0.20 s | 0.04–0.11 s | centre −5 … 29.5 game px ahead |
| cross | d 0.24 s | 0.05–0.13 s | centre −5 … 31.5 game px ahead |

The art is stretched over the real attack clock (`syncWeights`); nothing in `ATK`, `hitBox`, buffering or chains was changed.

## Recommended timing (default sheet)
- **Jab:** sequence `[2,3,4,5,6]`, weights `[0.02,0.02,0.07,0.05,0.04]` → cell 4 covers exactly 0.04–0.11 s. Delivered cell 1 (guard) is dropped: the canonical V7 idle guard is already on screen right before the attack. The delivered 0.25 s timing squeezed into 0.2 s puts cells 2–3 inside the damage window (measured `[2,2,2,2,2,2,3,4]`) — contact would show ~56 ms after the hit.
- **Cross:** the art-thread values 15/20/15/80/45/65 ms are mathematically right (cell 4 = 0.05–0.13 s), but 15 ms cells are shorter than one 60-fps display frame (16.7 ms) and are skipped whenever no frame lands inside them (≈ 10 % per cell; also at any frame hitch). Recommended `[2,3,4,5,6]` with `[0.025,0.025,0.08,0.045,0.065]`: same contact window, every wind-up cell ≥ 1.5 display frames. Cell 1 dropped for the same reason as the jab (and in the jab→cross chain, jab 6 precedes it; silhouette IoU jab 6 → cross 2 = 0.85).
- **Measured in gameplay (60 fps):** jab cells per display frame `2,2,3,4×9,5×3,6×2`; cross `2,2,3,4×9,5×2,6×4`. Cell 4 includes the engine's hit-stop, so the contact pose is held on impact. **The enemy loses hp on a frame showing cell 4 in every jab and cross tested.**

## Contact, reach, height
| | jab cell 4 | cross cell 4 |
|---|---|---|
| Fist reach (rightmost opaque) | x 143 → **31.5 game px** | x 147 → **33.5 game px** |
| Engine hit edge | 29.5 | 31.5 |
| Overshoot (tolerance +14) | +2.0 ✔ | +2.0 ✔ |
| Fist centre (grip) | cell (138, 59) | cell (142, 56) |
| Fist height above ground | ≈ 50 game px | ≈ 52 game px |

**Height issue:** the lab dummy (choro, the typical enemy) is ≈ 37 game px tall, so both contact fists pass **≈ 14 game px above the enemy's head** (`lab_*_contact_V7_x3.png`). Hits register (the engine checks depth, not height), but visually Ricardo punches the air above them. See corrections.

## Ground, feet, guard
- Both batches came with the bottom row at y 158 (idle/walk: 159) → moved +1 px as whole frames (`v7_play/ALIGNMENT.json`). Now all V7 cells share one ground line.
- **Front boot:** jab x 90–91 / 125–127, cross 90–92 / 127–129 → stable within ±1 sheet px, same position as the idle (90–125). ✔
- **Rear boot, jab:** 28–30 / 48–51, stable within ±1 during the jab, but 5 px further back than the idle (35–54) → 2.5 game px pop entering/leaving the jab.
- **Rear boot, cross:** left edge 30 → 26 → 21 → 22 → 24 → 30, right (toe) edge 51 → 49 → 46 → 47 → 47 → 52, width constant (21–25). The **whole boot translates back 9 px and returns**; a pivot would keep the toe fixed and swing the heel. **Verdict:** at real speed (cells 2–3 are on screen ≈ 50 ms) it reads as a brace / weight shift and is acceptable for experimental gameplay; in the 0.25× lab GIF it reads as a slide. Correction requested below.
- **Guard:** delivered guard cells are close to, not identical to, the A1 guard (silhouette IoU vs idle 1: jab 1 = 0.89, jab 6 = 0.84, cross 1 = 0.90, cross 6 = 0.88; idle frames among themselves 0.95–0.99). Dropping cell 1 and ending on cell 6 → idle gives the smallest jumps the delivered art allows.

## Pose quality
- **Cross:** clear shoulder and torso rotation, rear shoulder driven through, hips open, rear leg extended; reads as a heavier blow than the jab. Cell 3 is foreshortened (reach 15 game px) and cell 4 jumps to 33.5 (+18.5 px in one display frame) → a snap; with the two 25 ms load cells it reads as power, not as a missing frame. Keep unless play-testers see a teleport (option: one in-between at ≈ 25 game px).
- **Jab:** minimal rotation, fast lead-arm extension, both boots planted — correct for a quick jab.
- **Facial consistency / texture flicker (motion-compensated, % of pixels changing between consecutive cells):** jab face 50–76 %, legs 20–54 %; cross face 51–78 %, legs 51–66 % (A1 idle: face 21–50 %, legs 7–19 %). Every cell is re-rendered. At 0.2–0.24 s this is barely visible in play, clearly visible in slow motion.

## Combo / gameplay tests (`test/v7_jab.py`, 33 checks, all pass, 60 fps, no console errors)
idle → jab → idle · contact cell in the damage window · hp drop on cell 4 · no root motion · reach vs `hitBox` · 5 separate jabs · jab → cross chain (buffering unchanged) · idle → jab → cross → idle · jab → cross → slap (slap = whole live animation) · jab → cross → kick · cross → walk · walk → jab → walk · mashing punch/kick (jab/cross always V7 cells, other attacks always whole live animations, windows always on cell 4) · direction reversal mid-combat (left jab hits the enemy behind) · alternative sheets · `ATK.jab` / `ATK.cross` unchanged · hp = Infinity under enemy attacks (RICARDO NO RECIBE DAÑO).
Regression: `run`, `mission`, `v2`, `v3`, `mobile`, `v4_cine`, `v4_nav_save`, `v6_lab`, `v7_timing`, `v7_walk` all pass; production build unchanged.

## Required art corrections (art thread)
1. **Contact height:** lower jab and cross contact so the fist meets the enemy's face/upper chest — fist centre ≈ 30–36 game px above ground (cell y ≈ 88–100 instead of 56–59). Ricardo is twice an enemy's height; aim the blow down.
2. **Rear boot:** jab — keep the rear boot on the idle position (x 35–54); cross — keep the rear toe fixed (≈ x 51–54) and rotate the heel out for the pivot instead of translating the boot 9 px.
3. **Guard endpoints:** make jab 1/6 and cross 1/6 pixel-identical to the canonical A1 guard (or deliver from the A1 Revision 2 canonical pose), so attacks can start and end on the exact idle frame.
4. **Flicker:** same canonical-pose method as A1 Rev 2 — one face, pixel-identical boots/lower legs; only arms/torso/shoulders change.
5. **Timing deliverables:** deliver timing as durations for the real attack (jab 0.20 s, cross 0.24 s) with no cell shorter than 20 ms; the engine maps them with `syncWeights`.

## Captures (`art/ricardo/wip/v7_b1_b2_screens/`)
- Gameplay: `gameplay_idle_walk_jab_cross_plaza_V7.gif` (real gameplay in Plaza Altamira), `gameplay_full_test_run.webm` (whole test run).
- Contact: `lab_jab_contact_V7_x1|x3.png`, `lab_cross_contact_V7_x1|x3.png` (hit dummy at the max hit distance, guides), onion skins, V4 comparisons, every sequence position (`lab_*_seqN_cellM_x2.png`), side-by-side sheets.
- Motion: `lab_jab|cross_V7_realtime.gif`, `lab_jab|cross_V7_quarter_speed.gif`, lab sequences `idle>jab>cross>kick>idle`, `idle>jab x3>idle`, `walk>jab>walk>idle`.
