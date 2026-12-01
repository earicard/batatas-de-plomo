# V7 Arcade Transformation Preview 4: first fully illustrated fight (2026-11-30)

**Build:** `dist/preview_v7_arcade_p4.html`, delivered as `BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_4.html`.

**Status:** experimental integration candidate.
- Production art is unchanged and Ricardo stays invincible.
- Enemy AI and mechanics are unchanged.
- Preview 3 is preserved byte-for-byte in `releases/`.
- No artwork was generated or redrawn on the engineering side.

## 1. CHORO_01 C1 first fight set: technical acceptance
**Package:** `art/choro/v7/choro_01/sources/c1_first_fight/` (unedited, plus the zip). Its atlas and manifest are in `art/choro/v7/choro_01/wip/c1/`.

| Check | Result |
|---|---|
| Cells | 23 cells of 176×128, density 2, anchor [80,120], atlas 8 columns |
| Palette | 48 colours, exactly the candidate `choro_palette_v1_candidate` (0 off-palette); binary alpha; no edge contact |
| Official validator (`tools/pipeline/support_sheet.py`) | **0 errors**. Warnings: C2/C3 animations not yet delivered (expected); manifest `height` 50 is the standing / walking height, while the fighting stance measures 47.4 (kept: bubbles follow the taller walking pose) |
| Heights | fighting idle **47.0–47.5** (spec 46–48 ✔); walk **48–50** ✔; windup / strike / recover 44.5–47 |
| Ground | standing soles on row 119 in every cell; KO cells on row 118 (0.5 game px, invisible) |
| Strike | contact cell 2 of 3: fist tip **27.5 game px** ahead (spec 26–32 ✔), height **32 px** = Ricardo's belly ✔; covers 0.05–0.17 s (hit test at 0.06 ✔) |
| Timing | windup 0.38, strike 0.25, recover 0.40, hurt 0.08 + 0.5 hold (all one-shots, matching the engine); KO loop |
| Feet | boots and lower body locked in idle (rows 75–127) ✔ |

## 2. Gameplay integration (experimental V7 mode only)
- **Sheet:** `characters.choro_v7` is in the Preview 4 manifest.
- **Generation switch:** while V7 art is active, every choro is drawn from it in every state. F2 back to live art shows the original choro again, so generations never mix within a character.
- **Measured per display frame in real gameplay** (`test/v7_p4.py`, 21 checks):
  - **Approach / circling** uses the V7 `idle` and `walk`.
  - **Attack cycle:** windup → strike → (hits Ricardo) ouch, all drawn from V7 cells. Ricardo stays at hp = Infinity.
  - **Contact pose:** the strike's contact cell (atlas 15) is on screen at the 0.06 s hit. When the punch lands, the engine switches the choro to `ouch` at once (unchanged mechanic), which would cut the contact pose to one frame. The renderer now **holds the contact cell for 0.12 s into the ouch**, so the blow reads. This is presentation only.
  - **Ricardo's jab** → V7 `hurt`.
  - **KO:** `ko` launched → `kod` lying unconscious (V7 KO cells, engine stars and Z at `kodHead` [-18, 6]) → `dizzy` → `flee`. Every state is drawn from the sheet; none falls back to procedural art.
  - **Four choros at once:** all V7, facing left and right, depth-sorted correctly, 61 fps.
- **New engine support for illustrated enemies** (Preview 3 plus this build):
  - States are mapped to animations by name.
  - `NPC_FALLBACK` keeps a character on its own art.
  - One-shot animations are timed by the state.
  - `kodHead` places the KO stars.
  - The `<key>_v7` sheet switch.
  - The strike contact hold above.

## 3. Ricardo contact against the real CHORO_01
**Measured CHORO_01 anatomy** (C1 idle cell, game px above the ground; `wip/c1/engine.json`):

| Part | Height (game px) |
|---|---|
| Cap top | 47.5 |
| Face | **37–44** (eyes about 42, mouth about 39, chin 37) |
| Neck / shoulders | 34–37 |
| Chest + guard fists | 28–34 |
| Stomach | **21–28** (belt about 22) |
| Legs | below 21 |

**Current Ricardo art against the real choro** (lab, V7 view, the choro sprite at the maximum hit distance):

| Attack | Tip ahead | Contact centre (span) | Lands on CHORO_01 |
|---|---|---|---|
| Jab | 31.5 | **50.6** (48–53.5) | **above the head** (108 %) |
| Cross | 33.5 | **52.2** (48.5–55.5) | **above the head** (111 %) |
| Front kick | 33.5 | **43.8** (35–51.5) | **the face** |

### Definitive Ricardo attack revision (for the artwork department)
Your proposed targets are confirmed against the real sprite. They land on the intended zones.

| Attack | Contact centre, game px above ground | Sheet y (cell 176×168, anchor y 160) | Current | Move the fist / boot | Lands on |
|---|---|---|---|---|---|
| **Jab** | **38–42** | 76–84 | 50.6 (y 59) | **17–25 sheet px lower** | mouth / cheek |
| **Cross** | **34–39** (aim 36–38) | 82–92 | 52.2 (y 56) | **26–36 sheet px lower** | jaw / chin; at 34 the neck. Keep it above the guard fists (≤ 34) |
| **Front kick** | **23–30** | 100–114 | 43.8 (boot centre y 72) | **28–42 sheet px lower** | stomach / lower chest |

**Keep unchanged:**
- **Reach:** the leading tip at 31.5 (jab), 33.5 (cross) and 33.5 (kick) game px ahead of the anchor.
- **Contact cell:** the contact cell stays the 4th cell, with the same number of anticipation and recovery cells, so the engine's damage sync stays exact.
- **Feet:** both boots planted on the canonical guard positions.

**Draw:**
- **Punch angle:** Ricardo (67 px) punches down at a 47 px opponent, so aim the arms about 15–20° below horizontal; do not shrink him.
- **Kick:** a true chambered front kick to the stomach, with the supporting boot fixed (the A6/B3 rule).
- **Guard endpoints:** start and end every attack on the **canonical fighting idle**. The A3 bank's cell 01 is byte-identical to the *A1 Revision 2* idle, which engineering has not received. Our integrated A1 idle differs by 7.8 % of its silhouette (front boot 8 px further back), so **please deliver the A1 Rev 2 package**. Then idle, A3 and the attack endpoints will all match.

## 4. A3 stance transitions
**Package:** `art/ricardo/sources/v7_a3_transitions/` (unedited, plus the zip).

| Check | Result |
|---|---|
| Cells | 6 cells, 176×168, V7 palette, binary alpha |
| Cell 06 | byte-identical to our A2 relaxed 01 ✔ |
| Cell 01 | byte-identical to *A1 Rev 2* idle, not to our A1 idle (see above) |

**Integration:**
- `to_relaxed` plays 1→6, durations 70/90/100/110/120/80 ms (**570 ms**).
- `to_fight` plays 6→1, 30/40/50/50/50/40 ms (**260 ms**). It reuses the same six images: the pipeline's new `cells_from` stores each image once.
- Weapon grips are interpolated from idle to relaxed.

**Measured in gameplay:**
- to_relaxed about 555 ms; to_fight about 240 ms (frame sampling).
- A jab pressed during a transition starts in about 17–27 ms (test overhead included).
- Walking interrupts at once.
- Relaxing after about 5 s calm and returning to the fighting stance when an enemy approaches are unchanged.
- **Remaining:** the A1 → A3 endpoint pop until A1 Rev 2 arrives; both endpoints have different boot spacing, so the feet travel during the transition (inherent in the design, as noted by the art team).

## 5. Remaining artwork limitations (CHORO_01 C1)
1. **Walk foot sync.** The planted foot does not travel backward through the contact cells, so at the engine's 46 px/s it slides forward about 3.7 game px per 80 ms cell. For a matched walk, the planted foot should move back about **7.4 sheet px per cell** (8 × 0.08 s cycle).
2. **Walk ↔ idle height change.** Walking measures 48–50 px and the fighting stance 47–47.5 px: a 1–1.5 px dip when he stops. It is acceptable; a slightly crouched walk would remove it.
3. **Missing C2 states.** `fall`, `down`, `getup`, `kod` and `dizzy` reuse the KO cells. So `dizzy` (standing woozy, 1 s) shows him still lying, then he pops up to flee; `getup` pops from lying to the idle stance.
4. **Missing C3 states.**
   - `ouch` reuses `hurt` (after the held strike contact).
   - `surrender` reuses `hurt`.
   - `flee` reuses `walk` at 120 px/s: strong sliding until a scared sprint is delivered.
5. **Palette:** `choro_palette_v1_candidate` passes; engineering proposes approving it as `choro_palette_v1` after C2 confirms it holds across lying poses.

## 6. Recommended next artwork assignment
1. **Ricardo combat contact revision:** jab, cross and front kick per §3, plus the **A1 Rev 2 idle package**. This is the most visible remaining problem: blows still pass over the choro's head.
2. **CHORO_01 C2 knockdowns:** `fall`, `down`, `getup`, `kod`, `dizzy` (spec §4), plus the walk planted-foot fix.
3. **CHORO_01 C3:** `ouch`, `surrender`, `flee`; then `portraits.choro`.

## 7. Captures (`art/ricardo/wip/v7_p4_screens/`)
**Gameplay GIFs:**
- `gameplay_ricardo_vs_three_choros_V7.gif`
- `gameplay_choro_attack_belly_ouch_V7.gif` (+ `_third_speed`)
- `gameplay_jab_hurt_kick_ko_lying_dizzy_flee_V7.gif`
- `gameplay_A3_to_relaxed_to_fight_V7.gif`

**Stills:**
- `gameplay_four_choros_V7.png` / `_live_V4.png`
- Lab contact `lab_{jab,cross,kick}_vs_CHORO_01_V7(_x1).png`
- `p4_report.json`

**Video:** the full test run (`gameplay_p4_test_run.webm`).
