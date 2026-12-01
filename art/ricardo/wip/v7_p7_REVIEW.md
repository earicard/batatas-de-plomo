# V7 Arcade Transformation Preview 7 — "Caracas Poblada" (experimental, 2026-12-01)

**Build:** `dist/preview_v7_arcade_p7.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_7.html` (15.1 MB).
- **Baseline:** Preview 6. Previews 1–6 are preserved byte-for-byte.
- **Production:** unchanged.
- **Gameplay:** Ricardo stays invincible; no new gameplay.

## 1. What was integrated
| Package | Status | Notes |
|---|---|---|
| B6 roundhouse v1 | **genuine V7** | 4 cells, played 1-2-3-4-2-1; syncWeights sum 0.42 s. Contact cell 4 shown 0.12–0.25 s, covering the 0.12–0.24 s damage window. Frame 1 is pixel-identical to the A1 Rev 2 guard. |
| B7 jump kick v1 | **genuine V7** | 3 cells, played 1-2-3-2 over the unchanged 0.6 s air attack. All cells are active-extension contact poses. Head height matches the A6 jump cells (top row 26/27). |
| CIV_M01 El Señor v1 | **integrated** | Six states (idle, walk, talk, flee, hurt, KO); details in §3. Validator: 0 errors; flee frames 2 and 5 are flight frames 3 and 5 px up. |
| ENV_02 Chacao + ENV_03 Miranda (+ ENV_01) | **compatibility strips, all three districts** | X0–1280, X1280–2560, X2560–3840. Details in §2. |
| V7 cinematic intro | **9 direct replacements + 2 telephone beats** | Details in §4. |

## 2. Backgrounds
**Release path: compatibility strips.** HQ accepted the budget for this path (6.19 MB). Total raw PNG bytes: 6,189,279 (ENV_02 2,076,372 · ENV_03 2,056,629 · ENV_01 2,056,278).

**District-aware parallax renderer (built and verified).**
- A layer can now carry `"region": [x0, x1]`. Its whole stack (sky, Ávila, skyline, street, each at its own parallax) is clipped to that street span on screen.
- Such a layer never replaces procedural art elsewhere. Layers without `region` behave exactly as before.
- The night lit-window glow is kept off every illustrated span.
- Evaluation build: `dist/preview_v7_arcade_p7_native_eval.html` (not published). Results:
  - 60 fps.
  - Clean split at the X1280 and X2560 boundaries.
  - 15 region layers, 13 unique images; identical sky/Ávila images are embedded once.

**Why the release still uses the compatibility strips:** native art needs 9,147,909 unique bytes (a 19 MB HTML), well above the accepted 6.19 MB. HQ budget approval is needed to switch; it is a manifest-only change.

**What runs on top of the art and still works:**
- every door, the metro spot, props, pigeons and traffic;
- the fountain and the gym-sign gag;
- missions and bosses;
- night (tint only), rain and mobile.

**Seams:** visible only where two districts meet on screen (sky/Ávila differ).

## 3. El Señor (CIV_M01)
- **Sheet:** `characters.civ_none_v7`.
- **Who gets it:** new manifest field `"bind": {"fem": false, "old": false}`, so only ordinary adult men of role `none` use his art. Women, older men and every other role keep their own procedural look, so unrelated identities are not replaced. In play: 2 of 36 street civilians.
- **Six states, both facings:**
  - idle, walk (28 px/s), talk (in a conversation), flee, hurt, KO;
  - hit → hurt → flee, with no score.
- **Bug found and fixed (Preview 4 engine prep):** the `talk` / `phone` / `work` mapping was unreachable, because idle/walk returned first. It now works. No earlier release had talk art, so nothing changed for them.

## 4. Cinematic intro
- **Image keys (bug fixed):** every earlier preview build (Previews 1–6) embedded the intro panels under `../../cinema/…` keys. The engine looks them up as `cinema/…`, so the Preview 1–6 intros showed the procedural fallback and the old 96 px mayor/secretary portraits never loaded. `preview.py` now keeps the engine keys; `--cinema` adds or replaces panels.
- **Nine replacements, as mapped by the handoff:** panorama, TV, office, apartment/prudente, belly, fists, calves, face, title.
- **Telephone beats (evaluated and adopted):**
  - The engine gained a data-driven line-level `bg`, which switches the illustration from that line on.
  - It applies only if the image is embedded; production is unchanged.
  - The beats: the Sunday wide shot on the ring; the relaxed phone shot from "Aló."; the serious phone shot from "..." through "Se prendió el peo."; the Sunday shot again for "sea prudente… ¿Con qué?".
- **Unchanged:** script, captions, timing, music, zoom, transitions, localization and skip.

## 5. Animation coverage (Ricardo, V7 mode)
**Genuine V7 (15):**
- idle (A1 Rev 2), relaxed, to_relaxed, to_fight;
- walk, run, jump, land;
- jab, cross, slap, uppercut, front kick, roundhouse, jump kick.

All basic attacks now use dedicated V7 art.

**PROVISIONAL V7 substitutes (10):** mandarria, lipazo, pechazo, barrigazo, belly-slam, batatazo, terremoto, volumen, nacional, weapon swing. They are not finished animations; the full matrix is in `art/ricardo/wip/v7_p5_REVIEW.md`.

**Aliases:** victory and belly-hit → idle; personality reactions → relaxed.

**No V4 frames and nothing missing.**

## 6. Regression report (all on the actual Preview 7 HTML)
| Suite | Result |
|---|---|
| `test/v7_p7.py` (new) | **77 / 77** — see the list below |
| `test/v7_p5.py` on P7 | **114 / 114** — all attacks and 4 weapons in both facings; J J J (jab › cross › slap) and K K (kick › roundhouse) with production damage; 10 movement interruptions; transitions; choros; interior; saves |
| v7_p2 (cinematic skip, save isolation and import, timers) | 37 / 37 |
| v4_cine (full watch, skip, advance, language, touch, START) | 19 / 19 |
| v4_nav_save (walk-only navigation through every transition + metro ride) | 21 / 21 |
| mission, v3 (all bosses and missions), run, v2 | pass, hp Infinity, 0 errors |
| mobile | 60 fps, 0 errors |
| v7_p4 | 20 / 21 — the only failure is the title check, which expects "Preview 4" |
| Production build: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | all pass |

**What `test/v7_p7.py` covers:**
- exactly three strips embedded and no native layers;
- at 12 camera positions, each strip is drawn at the expected screen x, with more than 95 % of district pixels matching 1:1;
- running across X1280 and X2560, and walking back;
- all 9 street doors plus the La Castellana exit;
- the intro background checked at every shot and line beat, including both telephone switches, and Escape skip;
- El Señor binding and all six states in both facings, plus the civilian hit;
- the roundhouse and the jump kick in each district;
- 60.4–60.8 fps with 3 choros per district;
- hp Infinity and 0 console errors.

**Intermittent test-input timing:** in 2 of 4 runs of the v7_p5 suite, the first quick J J J burst in one facing was not registered by the harness (no game error). A follow-up of 12 identical bursts registered every one, and the latest full run was 114 / 114.

## 7. Outstanding artistic defects / limitations
- **Ricardo:**
  - Jab, cross and front kick are still drawn on the A1 Rev 1 stance: there is a stance jump against Rev 2. The authorized revision is a separate art dependency.
  - B6 has longer hair in its pulled-back / high-extension cells, residual wrist-band tint, and a chamber-reuse rotation reversal on retraction.
  - B7 hair and body continuity are as noted in the package.
  - 10 specials and weapons are still PROVISIONAL.
- **El Señor:** walk foot-lock is approximate and flee stride sync is unverified (per the package). He has no `scared`, `getup` or `down` animations, so the engine falls back to related ones.
- **Intro:**
  - Cinematic Ricardo has long hair and a hairy chest (an identity drift from the V6/V7 canon); the face panel shows hair/stubble drift.
  - CIN_08 shows boots and jeans, not the calves.
  - The mayor and secretary dialogue boxes still use the old 96 px portraits, which no longer match their new scene identities. New portraits are in production.
- **Backgrounds:** flattened parallax inside each district; seams where districts meet; daytime-only art (night is tint only); the San Ignacio chronology and Arturo's facade are unverified, as stated in the handoff.
