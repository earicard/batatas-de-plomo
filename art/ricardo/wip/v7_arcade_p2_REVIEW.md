# V7 Arcade Transformation Preview 2 — scale test, combat feedback, fixes (2026-11-30)

**Build:** `dist/preview_v7_arcade_p2.html`, standalone, delivered as `BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_2.html`.

Experimental only:
- Production art and the live artifact are unchanged.
- No Ricardo artwork was generated or redrawn.
- V7 art, animation timing, movement speeds, combat mechanics and infinite health are as in Preview 1.

**Preview 1 is preserved** as a stable milestone:
- Git tag `v7-arcade-preview-1` (commit d84d554).
- `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_1.html`, the file that was delivered.

## 1. Character-scale test (lab, experimental)
- **ESCALA** (key H) in the lab draws the target dummy at 37, 44, 48, 52, 56 or 60 game px.
- The dummy's hitbox (`w` 7) and the damage edge are unchanged.
- **Overlays:**
  - Target height line.
  - Body-zone bar: head 84–100 %, neck 74–84 %, chest 55–74 %, belly 36–55 %, legs below.
  - Dummy ground anchor.
  - **DMG** line at the real damage edge.
  - The **actual contact point**: the leading tip of the drawn pose, measured from the sheet pixels, red cross.
  - A text readout of the contact height, % of target height and zone.
- **Test:** `test/v7_scale.py`.
- **Captures:** `art/ricardo/wip/v7_scale_screens/` (18 screenshots + `scale_grid_jab_cross_kick_37-60px.png` + `scale_contacts.json`).

Measured V7 contact points (current art). Each cell shows % of target height and the body zone:

| Attack | Tip ahead / damage edge | Contact centre (span) | 37 px | 44 px | 48 px | 52 px | 56 px | 60 px |
|---|---|---|---|---|---|---|---|---|
| Jab | 31.5 / 29.5 | 50.6 (48–53.5) | 137 % above | 115 % above | 106 % above | 97 % head | 90 % head | 84 % head |
| Cross | 33.5 / 31.5 | 52.2 (48.5–55.5) | 141 % above | 119 % above | 109 % above | 100 % head (top) | 93 % head | 87 % head |
| Front kick | 33.5 / 37.5 | 43.8 (35–51.5) | 118 % above | 100 % head | 91 % head | 84 % head | 78 % neck | 73 % chest |

**Reading:**
- **Reach is fine** for all three: the tip is within 2 px of the damage edge.
- **The problem is height.** Today's 37 px enemies are hit in the air above their heads.
- **On the proposed scale:**
  - Choros at 48–52 px: jab and cross land on or above the top of the head (97–109 %).
  - Gym bros at 54–60 px: the punches land on the face (84–93 %).
  - The front kick lands on the head of anyone 44–52 px tall, and only reaches the chest at 60 px.
- **Conclusion:** the proposed scale fixes the punches only for the tallest regular enemies. The kick needs new art at any scale.

### Recommended future scale (artistic targets; NPCs not resized, hitboxes unchanged)
The proposed bands are adopted. Choros should sit at the top of their band (50–52 px), because the most frequent enemy then reads as a solid opponent next to a 67 px Ricardo.

| Group | Height (game px) |
|---|---|
| Ricardo | 67 |
| Civilians | 46–50 |
| Choros | 48–52 (50–52 preferred) |
| Malandros | 50–54 |
| Gym bros | 54–60 |
| Jefecitos | 62–76 |
| Major bosses | 70–88 |

Data: `art/scale/v7_character_scale.json`, also used by the supporting-art validator.

### Revised contact heights for the artwork department
**Standard target:** a 50 px opponent. Values are game px above the ground at the contact cell; sheet cell y = 160 − 2h.

| Attack | Target height | Cell y | On a 50 px target | Lands on 44 px … 60 px | Change from current art |
|---|---|---|---|---|---|
| **Jab** | 42–46 | 68–76 | face (84–92 %) | head … face/neck | ≈ 6–8 px lower (≈ 12–16 sheet px) |
| **Cross** | 40–45 | 70–80 | face/jaw (80–90 %) | head … neck/chest | ≈ 8–12 px lower |
| **Front kick** | 24–30 | 100–112 | belly / lower chest (48–60 %) | chest … belly | ≈ 14–20 px lower: a real chamber-to-belly kick |
| Slap | 42–46 | 68–76 | face | — | — |
| Roundhouse | 40–46 | 68–80 | head | — | — |
| Uppercut | 38–46, rising | 68–84 | chin | — | — |
| Jump kick | 30–40 | 80–100 | chest | — | — |

**Reach stays as it is:** jab ≈ 31.5, cross ≈ 33.5, kick ≈ 33.5 game px ahead; the contact cell sits over the damage window.

These targets work across the whole 44–60 px range: blows land on the face or chest, never above the head. This replaces the earlier interim request (fists 30–36 px), which was sized for today's 37 px enemies.

## 2. Combat feedback (optional; preview builds only)
**What it is:**
- `src/07e_juice.js`, on in the milestone build and **F3** toggles it. Production has no `milestone`, so it is off there.
- Presentation only: damage, hitboxes, knockback velocities, attack timing and buffering are identical with it on or off (tested with a scripted kick: same damage, velocity and state).

**What it adds:**

- **Impact sparks:**
  - Cartoon starburst at the target's upper body.
  - For the V7 art, placed at min(art contact height, 82 % of the target's height; 55 % for the kick), so effects sit on the body even while the art contact is high.
- **Directional punch effects:** speed lines along the punch direction; the cross adds a star spray.
- **Kick impact:** bigger starburst, ground shock ring, stars and dust on both sides.
- **Enemy recoil:** a 3 px render-only snap back that decays over 0.14 s.
- **Knockback:** unchanged velocities, plus dust trails while a knocked-back target slides on the ground.
- **Sound:** an extra layer on the impact frame (jab blip, cross second punch, kick thump), in sync with the existing hit sound.
- **Hitstop per attack:**

  | Attack | Hitstop (s) |
  |---|---|
  | Jab | 0.06 |
  | Cross | 0.09 |
  | Kick | 0.10 |
  | Everything else (unchanged) | 0.07 |

- **Camera shake:**

  | Attack | Shake |
  |---|---|
  | Jab | 1.5 |
  | Cross | 2.6 |
  | Kick | 3 |

- **Comic words** (¡PAF! ¡PUM! ¡TAS! ¡ZAS! ¡PLAF! ¡BUM!) on some cross and kick hits.

Everything is non-graphic: stars, rings, puffs and words.

**Captures:**
- `art/ricardo/wip/v7_arcade_p2_screens/combat_feedback_ON.gif`, `combat_feedback_OFF.gif`, `combat_feedback_ON_third_speed.gif`
- `feedback_kick_impact_on.png`

## 3. Fixes
- **Single full-introduction skip:**
  - Escape during Operación Batata now skips the bakery introduction too.
  - `startIntro()` still builds the world (scene, intro choros, district), then `endIntro()` starts gameplay.
  - The skip press is swallowed (no attack, no pause).
  - This applies to production too, since it is the reported bug.
  - Skipping the bakery intro on its own still takes one press.
- **Timed missions:** the saved remaining time is restored exactly.
  - **Valid:** 23.5 s and 3.2 s are kept as is (3.2 s used to become 10 s).
  - **Expired:** at 0 s or below the clock stays expired, and the step fails cleanly when it runs (it can be retried).
  - **Missing or invalid:** the step's own start value is used (40 s for the Tronco challenge, or the boss timer's default).
- **Save isolation:**
  - Preview and milestone builds store progress under `batatas_plomo_v1_v7preview`; production keeps `batatas_plomo_v1`.
  - A preview build never writes the production key.
  - **Importar progreso / Import progress** (title menu, preview builds only) copies the production save into the preview namespace. It is one-way and only reads production.

## 4. Supporting-artwork integration (prepared, no art)
- **Manifest support:**
  - `portraits.<who>` for any speaker.
  - `characters.ricardo_exp.portrait`: the V7 HUD and dialogue portrait set, used only while V7 art is active.
  - `characters.<enemy|boss|civ_role>` with a `height` field (for bubbles and effects).
  - `backgrounds.<scene>` layers (already supported).
- **Contract:** `art/ART_SPEC_SUPPORTING_V7.md`.
- **Validator:** `tools/pipeline/support_sheet.py`. It checks:
  - Required and recommended animations, binary alpha, edges, feet on the anchor.
  - Measured height against the scale band.
  - Portrait expressions.
  - Background width and density.
- **Plumbing test:** `test/v7_support.py` runs on a test-only manifest that re-maps existing images. It checks the V7 portrait switch, speaker portraits, the enemy sheet and its height, and that the hitbox is unchanged.

## Regression
| Test | Checks / result |
|---|---|
| `v7_p2` (skip, timers, saves, feedback, mechanics) | 37 |
| `v7_scale` | 3 |
| `v7_support` | 6 |
| `v7_arcade` | 28 |
| `v7_run` | 26 |
| `v7_jab` | 34 |
| `v7_walk` | 17 |
| `v7_timing` | 14 |
| `v6_lab` | 14 |
| `v4_cine` | 19, updated for the single skip |
| `v4_nav_save` | 21 |
| `run`, `mission`, `v2`, `v3`, `mobile` | pass |

- No console errors.
- hp = Infinity throughout.
- 60 fps.
