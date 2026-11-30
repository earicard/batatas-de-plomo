# Ricardo V6 — vertical slice 1 review (idle_v1 + combat_v1)

**Status (updated 2026-11-30):** V6 direction APPROVED as baseline. Temporary approvals: idle = #1+#6, stance = #3+#5, relaxed pose; punch contact → **cross**; frames #2/#4 rejected; 6-frame loop NOT approved. Current preview: `wip/v6_temp1` (palette-corrected cells from `wip/v6_pc1`).

**Correction:** frame 2's "blue teeth" were the intended blue-black hair sheen; the real teeth errors were 1 px in each of frames 3, 4, 5 (fixed to ivory by `palette_fix.py`). Stitching streaks muted: relaxed 33 px, cross 66 px, kick 106 px.

Previous status: EXPERIMENTAL · nothing approved · live sheet `assets/sprites/ricardo.png` untouched · 83-frame contract preserved
**Preview:** `dist/preview_vs01.html` (opens in the animation lab; JUGAR = play at Plaza Altamira; F2 = V4/V6) · screens in `art/ricardo/wip/vs01/screens/`

## Storage
| Package | Originals (never edited) | Candidates as delivered | Preview batches |
|---|---|---|---|
| RICARDO_IDLE_V1_review.zip | `art/ricardo/sources/idle_v1/` (zip, GIF, 6×512² sources, README, validation) | `art/ricardo/wip/idle_v1/chatgpt_candidates/` | `wip/idle_v1_contract`, `wip/idle_v1_loop6` |
| RICARDO_COMBAT_KEYFRAMES_V1_review.zip | `art/ricardo/sources/combat_v1/` (zip, combat_reference, 3 sources, previews) | `art/ricardo/wip/combat_v1/chatgpt_candidates/` | `wip/vs01` (all four poses) |

## Hard contract checks — all 9 candidates PASS
176×168 · binary alpha (0 partial px) · 48 colours, one shared palette (combat frames share 48/48 with the idle study) · feet on y 160 · standing height 130–134 (contract 134±8) · nothing clipped · `sheet.py validate` 0 errors.

## Fighting idle study (6 frames)
| Measure | Result | Target |
|---|---|---|
| Rear / front boot drift across the loop | **9 / 7 sheet px** (4.5 / 3.5 game px) | ≤ 2 |
| Stance width (rear heel → front toe) | varies **16 px** (source 336–396 px) | constant |
| Silhouette change frame→frame | **12–21 %** | ~3–6 % for a breathing idle |
| Interior pixels changed, best pair (1↔6) | 31 % ("boiling" shading) | small, torso only |

- The drift is in the source animation itself (stance width changes), so no alignment can remove it; the art thread's per-frame boot-midpoint alignment is already the best possible.
- Guard, fist positions and expression change through the loop (grin → gritted teeth → grin); frame 2's front boot is 5 px narrower (shape pop).
- **Palette bug:** 1–2 teeth pixels in frames 2–5 map to a denim tone (94,113,155): the shared 48-colour palette has no white. Reserve a white/teeth colour.
- **Verdict:** as a 6-frame gameplay loop → not yet (skating + boil). For the existing contract:
  - `idle` = frames **1 + 6** (6 % silhouette change, boots within 1 px, same grin) — usable provisional pair.
  - `stance` = frames **3 + 5** (boots within 1 px, same focused face; stance is only used in menus).
  - Frames **2 and 4**: reject (boot pop, 4–9 px foot shifts).

## Combat keyframes
| Frame | Reach ahead of anchor | Hit range (engine) | Feet | Verdict |
|---|---|---|---|---|
| relaxed idle | 40 px | — | boots x≈50 / 104 (narrower stance) | good; jeans stitching became bright orange streaks on the rear leg |
| punch contact | **87 px = 44 game px** | jab 26 (+14 tolerance = 40) | rear boot holds (27–51 ✓), front boot steps +4–8 | **overshoots** by ~4 game px (live V4 punch overshoots more: 47). Torso turns to show the back → reads as a power `cross`, not a 0.2 s jab |
| kick contact | **66 px = 33 game px** | kick 34 | single planted boot under the anchor (x≈80) | reach ✓ · **planted foot pops ~32 px** (idle boots are at x≈40/112). Locking it to the rear boot would cut reach to 17 game px → needs a re-pose. Also head-height (roundhouse-like) rather than the belly-height front kick |

In-game (Plaza Altamira, real combat, frozen on the contact frame): punch and kick both connect (enemy hit, score registered), HP ∞, 0 console errors, 60 fps.

## Integration notes (dev side)
- `vs01` mapping: idle = idle_v1 #1/#6 · stance = #3/#5 · relaxed + reference = relaxed · punch_02 / kick_02 = contact frames · punch_01/03 and kick_01/03 = **placeholder** (idle #1) so no attack mixes V4 sneakers with V6 boots. Everything else = live V4 art.
- Weapon grip measured from pixels for punch_02 `[160, 68]`; all other grips still V4 → re-measure once frames are final.
- New validator checks: attack overshoot (> hit range + 14 game px) and planted-foot continuity vs the idle boots.

## Decisions for you
1. **Standing pose in gameplay** (`idle`): fighting idle (recommended for a brawler) or relaxed? `relaxed` is currently only used outside gameplay.
2. Punch art → use for **`cross_02`**, and request a shorter jab for `punch_02`?
3. Approve idle 1+6 / stance 3+5 as provisional, or wait for a clean breathing loop?

## Requests for the next art batch
- **Breathing idle:** same pose every frame; only chest/belly/shoulders move (1–3 px); feet locked; same expression; 4–6 frames on one canvas.
- **Jab contact:** fist 64–80 px ahead of the anchor (now 87), lead arm, torso not turned away.
- **Front kick contact:** planted (rear) boot stays at x 30–50 like the idle; kicking boot ≈ x 136–148 at belly height.
- Wind-up / recover frames: `punch_01/03`, `kick_01/03`.
- Palette: reserve white/teeth; denim stitching as subtle 1-px marks (not orange streaks).
- Render each pose separately on a shared transparent canvas (combat_v1 was cropped from a presentation sheet).
