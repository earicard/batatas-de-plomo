# CHORO_01 (V7) — engineering specification for the complete animation library

**C1 first fight set: DELIVERED and integrated (experimental, Preview 4).** Technical acceptance passed (0 validator errors). Requested fixes: walk planted foot moving back about 7.4 sheet px per cell; C2/C3 next. Measured anatomy (game px): face 37–44, neck 34–37, chest 28–34, stomach 21–28 (`art/ricardo/wip/v7_p4_REVIEW.md`).

**Status (2026-11-30):** CHORO_01 design B (cream tank top, backward red cap, gold chain, red bandana, loose jeans, worn sneakers) is APPROVED as the primary choro. Design A (purple/turquoise windbreaker) is reserved as a future clothing variant.

This spec lists only what the **current engine** can use. Anything not listed here is not called by the game today, so please do not draw it yet.

- **Engine:** `src/06_entities.js` (`ETYPES.choro`, `updEnemy`, `hitEnt`); state → animation mapping in `src/04b_assets.js` (`npcAnim`, `NPC_FALLBACK`).
- **Validator:** `python3 tools/pipeline/support_sheet.py --manifest <preview manifest>`.
- **Lab:** the approved concept is already in the Preview 3 lab as a contact reference (ESCALA → CHORO_01_FIGHT / CHORO_01_STAND).
- **Common rules** for every supporting character: `art/ART_SPEC_SUPPORTING_V7.md`.

## 1. Sheet format

| Item | Value |
|---|---|
| Cell | **176 × 128 px** (same width as Ricardo's cells, so the pipeline tools apply unchanged) |
| Density | **2** (sheet px = 2 × game px) |
| Anchor | **[80, 120]**: the point between the feet on the ground. Standing soles end on row y 119. |
| Facing | right (toward the right edge); the engine mirrors for left |
| Alpha | binary (0 / 255), no semi-transparent pixels, nothing touching the cell edge |
| Space | 80 px behind the anchor (lying poses, recoil), 96 px ahead (strike, lying head), 120 px above the ground |
| Delivery | one PNG per cell, `choro_<anim>_NN.png`, all on the same canvas/scale, plus `timing.json` (sequence / durations / loop) — same package layout as Ricardo's V7 batches |
| Not in the art | shadow, hit flash (white silhouette), KO stars / Z, speech bubbles, dust — the engine draws them |

## 2. Heights and scale

| | Game px | Sheet px |
|---|---|---|
| Ricardo, standing | 67 | 134 |
| **CHORO_01 standing (relaxed / walking)** | **50** (band 48–52) | 100 |
| **CHORO_01 fighting stance** | **46–48** (concept pose measures 45) | 92–96 |
| Lying (down / KO) | 12–18 tall, 44–56 long | — |

- Manifest field `"height": 50` (bubbles and hit effects follow the art).
- **Hitbox:** half-width 7 game px. Neither the hitbox nor damage changes with the art.
- **Why 46–48 for the fighting stance:** Ricardo's revised contact heights (jab 42–46, cross 40–45, front kick 24–30 game px) are tuned for a 50 px opponent. In the lab, the concept fighting pose (45 px) is hit above the head by the current jab and cross (113 % / 116 % of its height) and on the head by the current kick (97 %). Keep the head high: a shallow crouch, chin up, and the guard below the face.
- **Face location:** about 40–46 game px above the ground in the fighting stance.

## 3. Behaviour the art must serve (current engine; values in game px and seconds)

| Behaviour | Engine value | Art implication |
|---|---|---|
| Approach / circle speed | 46 px/s horizontal, 27.6 px/s in depth | `walk` foot-matched to 46 px/s. The same cycle is used walking toward, away from or sideways relative to Ricardo; the choro always faces him while approaching. |
| Hold-off distance | waits about 54 px from Ricardo; steps in to 24 px to attack | `idle` = fighting stance (shown while stopped near Ricardo) |
| Attack trigger | when \|dx\| < 30 and \|dy\| < 8; at most 2 enemies attack at once | — |
| Windup | **0.38 s** | one-shot, holds the last cell |
| Strike | **0.25 s**; the hit is tested once at **0.06 s**: Ricardo is hit if \|dx\| < 34 and \|dy\| < 10 | the contact cell must be on screen from 0.06 s to at least 0.15 s |
| Recover | **0.40 s**, then back to approach; next attack after 1.4–2.4 s (cooldown) | — |
| Hitting Ricardo (he never takes damage) | 65 % `ouch` 1.0 s (shakes the hurt hand) · 35 % bounces off the belly into `fall` | comedy: Ricardo's belly is a steel mattress |
| Hit by Ricardo (normal) | `hurt` for the attack's stun (jab 0.30, cross 0.35, kick 0.50 s), knocked back (jab 50, cross 70, kick 150 px/s, sliding to a stop) | `hurt` holds through the stun and the slide |
| Launched (big hits, kick bounce, carts, earthquake…) | `fall`: airborne arc (gravity 620 px/s², launch 60–290), may bounce once, then `down` **0.8 s**, `getup` **0.35 s**, back to approach | `fall` reads airborne (no ground contact) |
| Knocked out (hp ≤ 0) | `ko`: launched (vz ≥ 150, vx ≥ 170) → lands → `kod` **2.6 s** lying unconscious (engine stars + Z) → `dizzy` **1.0 s** standing woozy (engine stars) → `flee` | KO is cartoon: eyes X/spirals, no blood |
| Gives up (after ≥ 3 failed attacks, random) | `surrender` **2.6 s** hands up, then `flee`; or flees directly | — |
| Flee | runs away at **120 px/s**, facing away, until off-screen (counts as defeated) | `flee` = scared sprint |
| Spin hits (Batatazo) | engine flips facing rapidly | no art |
| Bickering between two enemies | speech bubbles only | no art |
| Weapons | **enemies do not carry or use weapons in the current engine** (roadmap) | no weapon animations now; keep the hands readable for later |

## 4. Required animation keys

**Required first** (the character never falls back to procedural art):

| Key | Cells | Timing | Loop | Notes |
|---|---|---|---|---|
| `idle` | 4 | 0.8–1.2 s cycle | yes | fighting stance, guard up, slight bounce on the balls of the feet; **feet locked** |
| `walk` | 6–8 | **foot-matched to 46 px/s** (planted foot moves back about 92 sheet px/s, e.g. 8 cells × 0.08 s, stride about 29 game px) | yes | guard stays up; no baked travel |
| `hurt` | 2 | impact 0.08 s + recoil hold | **no** | head snaps back, cap shifts, comic face; holds the last cell |
| `ko` | 1–2 | 0.12 s per cell | yes | airborne unconscious tumble (also used for `fall` / `down` / `kod` until those arrive) |

**Full library** (each replaces its fallback as soon as it is delivered):

| Key | Cells | Timing (must fit the engine time) | Loop | Notes |
|---|---|---|---|---|
| `windup` | 2–3 | total **0.38 s** | no | cocky pull-back, shouting |
| `strike` | 2–3 | total **0.25 s**; contact cell covering **0.06–0.15 s** or later | no | straight punch at **Ricardo's belly / lower chest** (see §5) |
| `recover` | 1–2 | total **0.40 s** | no | back to guard |
| `ouch` | 2–4 | 1.0 s | yes | shaking the punching hand, hopping in pain |
| `fall` | 1–2 | 0.1 s per cell | yes | airborne, flung backward (no ground line) |
| `down` | 1–2 | 0.8 s | yes | lying on his back, dazed but conscious |
| `getup` | 2–3 | total **0.35 s** | no | scrambles up to the fighting stance |
| `kod` | 1–2 | 0.5 s per cell | yes | lying unconscious, eyes X; give `kodHead` (§6) |
| `dizzy` | 2–4 | 1.0 s | yes | standing, woozy sway; the engine draws stars above the head |
| `surrender` | 2 | 0.3 s per cell | yes | hands up, pleading |
| `flee` | 6 | foot-matched to **120 px/s** | yes | scared sprint, arms flailing; drawn facing the travel direction |

Fallback chain: `strike` → `windup` → `idle`, `recover` → `idle`, `ouch` → `hurt`, `fall` / `down` / `kod` → `ko`, `getup` → `idle`, `dizzy` → `kod`, `surrender` → `hurt`, `flee` → `walk`.

**Totals:** about **14 cells** for the required set, **36–44 cells** for the full library.

**Not used by the choro now** (do not draw): taunt or flex (gym bros only), ride / dismount (motorizado), throw, grab, weapon attacks, jump, run (other than `flee`), victory, talk.

## 5. Choro attack art: reach and contact

- **Fist tip at contact:** **26–32 game px ahead of the anchor** (sheet x 132–144). The engine tests 34 px, so the art may stop a little short but must not overshoot by more than about 6 px.
- **Contact height:** **26–40 game px above the ground** (sheet y 40–68). That is Ricardo's belly / lower chest: the joke is that the punch bounces off the belly.
- **Feet:** the planted feet stay on the idle position through `windup` / `strike` / `recover` (no sliding).

## 6. Manifest entry (example, experimental build)
```json
"choro": { "image": "sprites/v7/choro_01.png", "frameW": 176, "frameH": 128, "density": 2, "anchor": [80, 120], "height": 50, "kodHead": [-18, 6],
  "anims": { "idle": { "frames": [0, 1, 2, 3], "durations": [0.25, 0.25, 0.25, 0.25] },
             "walk": { "frames": [4, 5, 6, 7, 8, 9, 10, 11], "durations": [0.08, 0.08, 0.08, 0.08, 0.08, 0.08, 0.08, 0.08] },
             "windup": { "frames": [12, 13], "durations": [0.18, 0.2], "loop": false },
             "strike": { "frames": [14, 15, 16], "durations": [0.05, 0.12, 0.08], "loop": false },
             "hurt": { "frames": [19, 20], "durations": [0.08, 0.5], "loop": false },
             "ko": { "frames": [30, 31], "fps": 8 } } }
```
- **`loop: false`** animations play from the start of the state and hold their last cell.
- **`kodHead`** is `[ahead, up]` in game px: where the engine draws the KO stars and Z on the lying body (negative = behind the anchor).
- Grip points are not needed while enemies carry no weapons.

## 7. Palette
- One shared palette for all choro cells, **≤ 48 colours**, binary alpha, no dithering, V7 rendering style (cel shading, dark outlines, same light direction as Ricardo).
- **Shared materials:** jeans denim and boot/sneaker leather should reuse V7 palette ramps where possible.
- **Skin:** the choro's skin is a separate ramp (distinct from Ricardo's).
- **Signature colours:** cream tank top, red cap and bandana, gold chain.
- Engineering will measure the delivered cells and propose a canonical `choro_palette_v1` exactly as for Ricardo (CIELAB, flicker check).
- **Variant (design A, windbreaker):** a separate sheet `choro_b` (same cells, poses and anchors) or a recolour. The engine will pick variants per spawned enemy when they arrive.

## 8. Delivery order (suggested)
1. **C1 — first fight:** `idle`, `walk`, `windup`, `strike`, `recover`, `hurt`, `ko`. Enough for V7 Ricardo vs V7 choro in real gameplay.
2. **C2 — knockdowns:** `fall`, `down`, `getup`, `kod`, `dizzy`.
3. **C3 — comedy and exits:** `ouch`, `surrender`, `flee`.
4. **Then:** the windbreaker variant, portraits (`portraits.choro`: neutral, cocky, hurt, scared) for dialogue lines.

## 9. CHORO_01 maintenance: required corrections and next batches (recorded 2026-11-30)
The C1 implementation is preserved as it is: Preview 4, `characters.choro_v7`. The items below are for the following art batches. None is an engine change.

| # | Item | Current (C1) | Required |
|---|---|---|---|
| 1 | **Walk correction** | the planted foot stays still in the cell, so it slides forward about 3.7 game px per 80 ms cell at the engine's 46 px/s | the planted foot moves **back about 7.4 sheet px per 0.08 s cell** through each contact phase (46 px/s × 2 × 0.08). Keep 8 cells, 0.64 s, the guard up and the walking height (48–50); optionally crouch 1–2 px to blend with the 47 px stance. Declare `"speed": 46` in the manifest so the engine also scales the cycle when the walk is reused at other speeds |
| 2 | **Knockdown poses** (C2) | `fall`, `down` and `kod` reuse the KO lying cells | `fall` (1–2, airborne, flung back), `down` (1–2, lying dazed but conscious, 0.8 s), `kod` (1–2, unconscious, eyes X; `kodHead` for the engine stars), `getup` (2–3, 0.35 s, no loop) |
| 3 | **Dizzy** (C2) | `dizzy` reuses the lying KO: he stays down 1 s, then pops up to flee | standing woozy sway, 2–4 cells, 1.0 s loop; engine stars above the head |
| 4 | **Hurt-hand reaction** (C3) | `ouch` = 0.12 s held strike contact, then `hurt` | `ouch`, 2–4 cells, 1.0 s loop: shaking the punching hand, hopping in pain after hitting Ricardo's belly |
| 5 | **Surrender** (C3) | reuses `hurt` | hands up, pleading; 2 cells, 2.6 s state |
| 6 | **Fleeing** (C3) | reuses `walk`; at 120 px/s it slides heavily | scared sprint, 6 cells, foot-matched at **120 px/s** (`"speed": 120`), arms flailing, drawn facing the travel direction |
| 7 | Palette | `choro_palette_v1_candidate` passes | approve as `choro_palette_v1` once C2 confirms it in lying poses |
| 8 | Windbreaker variant (design A) and `portraits.choro` | — | after C3: same cells as a variant sheet (`"variants"`), plus portraits (neutral, cocky, hurt, scared) |
