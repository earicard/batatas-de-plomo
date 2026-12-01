# V7 Arcade Transformation Preview 6 — "Altamira Viva" (experimental, 2026-12-01)

Build: `dist/preview_v7_arcade_p6.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_6.html` (baseline: Preview 5, preserved byte-for-byte). Production unchanged; Ricardo invincible; no new gameplay features.

## 1. ENV_01 Plaza Altamira — district-only compatibility layer (V1.1 recommended path)
- `backgrounds/env01_flat_compat.png` (2,056,278 bytes, SHA-256 `04724135…df90834`, matches the handoff) merged as the single entry `backgrounds.street[0] = {id: env01_altamira, x: 2560, y: 0, density: 2, parallax: 1, repeat: false, front: false}` via `preview.py --bg` (merges, keeps unrelated entries, refuses duplicate ids). **The five separated parallax layers are NOT embedded.**
- Renderer confirmed: an extra (non-reserved id) layer draws after the procedural street and before the fountain jets, gym sign, props, pigeons, entities, traffic, weather and night tint — no global fallback suppression; every other district stays procedural.
- **Why not the separated layers:** the renderer's `sky/clouds/avila/skyline/street` ids replace the procedural layer for the WHOLE scene (no district awareness), which would remove Chacao and Av. Miranda. Deferred to Engineering approval as the handoff instructs.
- One presentation-only engine fix: at night the procedural lit windows / street glow (`AVILA_N`, `SKYLINE_N`, street night canvas) were drawn over the painting and did not match it; they are now clipped out of screen spans covered by an opaque full-height illustrated layer. The district gets the uniform night tint and car headlights. Nothing changes where no such layer exists (production identical).
- Geometry verified in the build (engine data unchanged): Altamira X2560–3840, facade baseline Y132, walkable Y140–197; Metro art X3318 / interaction X3341, bakery X3466, La Castellana exit X3834, fountain X2840–3300 (engine jets on top), obelisk X3070, domino table X3180 (engine prop).

## 2. Ricardo B5 uppercut (El Mollejazo) — genuine V7
- 4 cells, playback 1-2-3-4-1, syncWeights 0.03/0.07/0.12/0.15/0.05 s (= 0.42 s, the unchanged ATK duration); contact frame 3 on screen for the whole 0.10–0.20 s damage window (measured in play, both facings); frame 1 (start and recovery) is pixel-identical to the A1 Rev 2 idle; grip points from the package. The provisional substitute is retired automatically.

## 3. Animation coverage matrix (Ricardo, V7 mode)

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
| Slap finisher (J J J), La Cachetada | slap | **V7** | B4 v1 |
| Front kick (K) | kick | **V7** | B3 |
| Roundhouse (K K / up+K) | roundhouse | PROVISIONAL | front kick cells (straight, not turning) |
| Uppercut, El Mollejazo (up+J) | uppercut | **V7 (new)** | B5 uppercut v1 |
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

Totals: **13 genuine V7 animations** (idle, relaxed, to_relaxed, to_fight, walk, run, jump, land, jab, cross, slap, uppercut, front kick; plus V7 portraits), **12 PROVISIONAL** V7 substitutes (roundhouse, mandarria, lipazo, pechazo, barrigazo, jump kick, belly-slam, batatazo, terremoto, volumen, nacional, weapon), aliases for victory/belly-hit/personality reactions, **no V4 and nothing missing**. Remaining continuity issue (unchanged from Preview 5): jab / cross / front kick drawn on the A1 Rev 1 stance — rebase them on the Rev 2 canonical pose in the deferred attack revision.

## 4. Regression report
| Suite (target) | Result |
|---|---|
| `test/v7_p6.py` (Preview 6) — env + uppercut | **60 / 60** — only the compat image embedded; manifest entry; at 11 camera positions (0 … 3432) the layer is drawn exactly at screen x = 2560 − camX and never when off screen; Altamira columns show the ENV_01 pixels 1:1 (100 % of samples); fountain jets animate on top; domino, pots, trash, barrel props; 7 engine pigeons; traffic; boundary run X2416 → 2861; Metro X3341 and bakery X3466 entered by the E key and exited back to the same spot; X3834 → La Castellana and back; night tint, no procedural glow (0.00 %), rain over the art; uppercut contact / recovery / both facings / lands; jab, kick, walk → up+punch; hp Infinity; 60.7 fps with 4 choros; 0 console errors |
| `test/v7_p5.py` against Preview 6 | **114 / 114** — every attack + 4 weapons both facings, J J J and K K combos with production damage, 10 movement interruptions, relaxed ↔ fight transitions, choros, interior, save isolation, F2 |
| v7_p2 (Preview 6: cinematic skip, saves isolated + import, timers, production comparison) | 37 / 37 |
| v4_cine, v4_nav_save, mobile (Preview 6) | 19 / 19, 21 / 21, 60.5 fps 0 errors |
| Production build: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | all pass, hp Infinity, 0 errors |

## 5. Unresolved / limitations
- Compatibility image flattens parallax inside Altamira (its sky and Ávila scroll 1:1 with the street); a hard sky/Ávila seam is visible at X2560 when the camera straddles the boundary (Chacao/Miranda procedural vs painted). Full parallax needs district-aware layers (engine change, deferred).
- The painting is day-only: night = uniform tint (no lit windows), no stars/moon behind the painted sky; sun/moon/procedural clouds hidden in the district.
- Handoff notes: 1993 bakery facade unverified; minor seams, simplified filler, no optional foreground occluders.
- Characters: provisional attacks and the jab/cross/kick stance mismatch above; civilians, dogs and CHORO C2/C3 still pending art; intro cinematic panels still V4 (separate initiative).
