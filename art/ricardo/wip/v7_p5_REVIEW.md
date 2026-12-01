# V7 Arcade Transformation Preview 5 — "Caracas Viva" (experimental, 2026-12-01)

Build: `dist/preview_v7_arcade_p5.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_5.html`. Preview 4 is preserved byte-for-byte. Production is unchanged and Ricardo is still invincible (hp = Infinity). Una Siestica and ¡Contra la pantalla! are not implemented.

## What changed
1. **No V4 Ricardo frames in V7 mode.**
   - Before: Preview 4's V7 sheets filled every undelivered animation with V4 cells, so the slap finisher, uppercut, specials and weapons switched to the old Ricardo.
   - Now: every V7 sheet holds only delivered V7 cells (55). Animations without art are built from those cells as documented **PROVISIONAL** substitutes (`art/ricardo/wip/v7_play/provisional_v7.json`).
2. **B4 slap v1 integrated as genuine V7 art.**
   - 3 cells; syncWeights 0.11/0.10/0.21 s; the contact cell is on screen for the whole 0.12–0.20 s damage window.
   - The recovery cell is pixel-identical to the Rev 2 guard.
3. **A1 Revision 2 integrated.**
   - 4 distinct cells, sequence 1-2-3-4-3-2-1, 2.4 s. The Rev 1 cells are kept in `v7_play/_superseded_a1_rev1/`.
   - Rev 2 frame 1 is pixel-identical to A3 `to_relaxed` frame 1 and to slap frame 3, so **the A3 endpoint jump is fixed.**
   - After `to_fight` / `to_relaxed` the breathing cycle now restarts on its frame 1 (engine, presentation only).
4. **Engine (render only):**
   - A `contact` window for provisional attacks keeps the contact pose on screen over each attack's real ATK damage window, whatever its timing (weapons included).
   - Per-frame `flip` (used for the spin).
   - `__B.startAtk` / `__B.weaponAtk` added as test hooks.
   - The ATK and weapon tables are identical to production (checked in the test).

## Animation coverage matrix (Ricardo, V7 mode)

| Action (how to trigger) | Animation | Status | Source |
|---|---|---|---|
| Fighting idle | idle | **V7** | A1 Rev 2 |
| Relaxed idle (after about 5 s calm) | relaxed | **V7** | A2 |
| Fight ↔ relaxed | to_relaxed / to_fight | **V7** | A3 (endpoints now continuous) |
| Walk | walk | **V7** | A4 |
| Run (Shift) | run | **V7** | A5 |
| Jump / land | jump / land | **V7** | A6 |
| Jab (J) | punch | **V7** | B1 |
| Cross (J J) | cross | **V7** | B2 |
| Slap finisher (J J J), La Cachetada | slap | **V7 (new)** | B4 v1 |
| Front kick (K) | kick | **V7** | B3 |
| Roundhouse (K K / up+K) | roundhouse | PROVISIONAL | front kick cells (straight, not turning) |
| Uppercut, El Mollejazo (up+J) | uppercut | PROVISIONAL | land 1 dip + jump 2 rise (no upward fist) |
| La Mandarria (down+J) | mandarria | PROVISIONAL | jump 2 then land crouch at the shock wave (no overhead hammer) |
| El Lipazo (down+K) | lipazo | PROVISIONAL | cross coil + run 2 lunge (belly not thrust) |
| El Pechazo (run+J) | pechazo | PROVISIONAL | V7 run cycle |
| El Barrigazo (run+K) | barrigazo | PROVISIONAL | V7 run cycle |
| Jump kick (air K / air J) | jumpkick | PROVISIONAL | front-kick contact cell held in the air |
| La Lipa de Plomo (air down+K) | bellyslam | PROVISIONAL | jump 3–4, then V7 land |
| El Batatazo (L) | batatazo | PROVISIONAL | front-kick contact mirrored every 0.07 s |
| El Terremoto (up+L) | terremoto | PROVISIONAL | knee raise (kick 2–3) + stomp crouch (land 1) |
| Volumen Permanente (Shift+L standing) | volumen | PROVISIONAL (weakest) | idle + power crouch; no flex |
| El Batatazo Nacional (down+L) | nacional | PROVISIONAL | idle charge, crouch/rise, crash |
| All 20 weapons (J holding one) | weapon | PROVISIONAL | V7 cross with measured grips; thrust, not swing |
| Victory, belly-hit jiggle | victory, bellyhit | ALIAS → idle | no V7 art |
| Personality reactions (pat, flex, salsa, yawn…) | 10 anims | ALIAS → relaxed | no V7 art |
| stance / reference / profile | — | ALIAS → idle | not reachable in gameplay |
| **Legacy V4 inside V7 gameplay** | — | **none** | — |
| **Missing** | — | **none** | — |

Provisional entries are **not completed animations**; each will be replaced automatically when its V7 art is delivered (the pipeline ignores a provisional entry once the art exists, as happened with the slap). V4 art still appears only in the Operación Batata cinematic panels (separate initiative) and when F2 switches to the live sheet on purpose.

## Continuity findings (measured silhouette difference)
- **Slap:** starts 3.1 % from the Rev 2 idle and ends identical. Cross → slap: 37.8 %, because the cross was drawn on the Rev 1 stance.
- **Jab / cross / front kick** were drawn on the **A1 Rev 1** stance (narrower feet, different guard). Against the Rev 2 idle their first and last cells differ by 47 % (jab), 47 % / 37 % (cross) and 20 % / 33 % (kick); against Rev 1 the figures were 21 / 18 / 28 / 13 / 16 / 19 %. So **a stance jump is now visible entering and leaving the jab, cross and kick.**
  - Fix: when the deferred attack revision happens, rebase B1–B3 on the Rev 2 canonical pose (frame 1 of both the idle and the slap).
  - No engineering workaround was applied, because the attacks must not be redrawn yet.
- **Fight → relaxed:** `to_relaxed` begins on the canonical pose, while the idle may be mid-breath at that moment. The largest Rev 2 breathing delta is 0.41 %, which is not visible.

## Supporting cast / environment
No civilian, shopkeeper, dog or ENV_01 production package has been delivered, so nothing was integrated and the engine hooks are ready (see the civilian, dog and environment specs). CHORO_01 C1 is unchanged.

## Testing (all pass)
- **`test/v7_p5.py`: 114 checks.**
  - Sheet audit; ATK tables identical to production.
  - All 16 attacks and 4 weapons, both facings: one V7 animation per attack, with the contact pose over the whole damage window.
  - J J J (jab > cross > slap) and K K, both facings; damage within the production range.
  - 10 movement→attack interruptions through real input, including relaxed → jab.
  - A1 Rev 2 / A3 continuity; V7 choros; interior; save isolation; F2; no console errors.
- **Preview 5 against the earlier suites:**
  - Passing: v7_p2 37/37 (cinematic skip, saves, timers, production isolation), v4_cine 19/19, v4_nav_save 21/21, mobile (60 fps, 0 errors).
  - v7_p4 20/21: the only failure is the title check, which expects "Preview 4".
  - v7_arcade and v7_a2a6: the only failures are checks that asserted the old "whole live V4 animation" behaviour that this preview removes on purpose.
- **Production build:** run, mission, v2, v3, mobile, v4_cine, v4_nav_save and v6_lab all pass; hp stays Infinity.
