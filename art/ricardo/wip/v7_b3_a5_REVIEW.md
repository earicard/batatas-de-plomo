# Ricardo V7 — B3 front kick, A5 run, and Arcade Transformation Preview 1 (2026-11-30)

**Status:** experimental only. Production art and the live artifact are unchanged. No artwork was generated or redrawn on the engineering side. B1 jab and B2 cross: `art/ricardo/wip/v7_b1_b2_REVIEW.md`.

## Milestone build — `dist/preview_v7_arcade_p1.html`
**BATATAS DE PLOMO — V7 ARCADE TRANSFORMATION PREVIEW 1 · EXPERIMENTAL**
- A standalone single file (≈ 4.5 MB, every image embedded). It boots to the title screen with V7 Ricardo already active, and the title screen says it is a preview.
- F2 switches between the V7 sheets and V4. `#lab` opens the animation lab.
- The manifest flag `milestone` drives this. Production has no such flag, so production behaves as before.
- Save data is the normal game save.

### Sheets in the build

| Sheet | idle | walk | run | jab | cross | front kick |
|---|---|---|---|---|---|---|
| **V7_PLAY (default)** | A1, 2.4 s | A4 matched-8 (0.77 s) | A5 foot-matched (0.42 s) | cells 2–6 | cells 2–6 | cells 1–6 |
| V7_RUN_70MS | same | same | 70 ms × 6 (delivered) | same | same | same |
| V7_WALK7 | same | 7-step zero-slide | matched | same | same | same |
| V7_ART_TIMING | same | matched-8 | 70 ms | delivered 0.25 s timing | delivered timing | delivered timing |

- **Fallbacks are whole live V4 animations:** slap, roundhouse, uppercut, jump kick, mandarria, pechazo, barrigazo, lipazo, batatazo, terremoto, nacional, weapon swings, jump and land, hurt, victory.
- **Animations aliased to the V7 idle:** relaxed and the personality reactions.
- Across a whole gameplay run, no animation was ever drawn with frames from two versions.

## Integration status — basic combat

| Animation | Status |
|---|---|
| **Quick jab** (B1) | **Integrated (experimental):** synced to `ATK.jab` and tested in gameplay. Still an art candidate: contact height and guard correction pending. |
| **Powerful cross** (B2) | **Integrated (experimental):** synced to `ATK.cross` and tested. Still an art candidate: contact height and rear-boot pivot pending. |
| **Front kick** (B3) | **Integrated (experimental):** synced to `ATK.kick` and tested. Still an art candidate: contact height too high. |
| Slap, roundhouse, uppercut, jump kick | Not delivered. Live V4 is used, as whole animations. |

None of these are production-approved.

## B3 front kick

### Timing
The engine values on the current branch are unchanged: `ATK.kick` d 0.32 s, damage window 0.09–0.18 s, r [4, 34]. A 7-px-wide enemy is hit when its centre is −3 … 37.5 game px ahead.

The art-thread timing `[0.03,0.03,0.03,0.09,0.06,0.08]` is correct:
- Cell 4 covers exactly 0.09–0.18 s.
- Every cell lasts at least 30 ms, so no cell is skipped at 60 fps.
- It is used as delivered.
- Cell 1 (weight shift) is kept, because it differs from the guard (IoU 0.85 vs idle) and is part of the kick.

### Gameplay results
- In every kick tested (idle, walk, jab→cross→kick, mashing), the damage window showed cell 4 on every display frame.
- The hp drop always happened on cell 4.
- The engine's hit-stop holds the contact pose.

### Reach
The boot tip at x 147 is 33.5 game px ahead; the engine hit edge is 37.5. ✔

### Contact height — too high
The outer boot sits 35–51.5 game px above the ground. The lab dummy (choro, a typical enemy) is about 37 game px tall.
- The sole meets the **top of the enemy's head**, not the torso (`compare_V4_vs_V7_kick_contact.png`).
- V4's kick hits the chest.
- Against shorter NPCs it passes over them.
- Horizontal reach being correct does not make this correct.
- **Target:** boot centre about 15–25 game px above ground (cell y ≈ 110–130).

### Supporting foot
- The supporting boot stays at x 35–55/57 with its sole at y 159 in every cell, so it is stable.
- That stability comes from the art thread's whole-frame alignment, so a natural pivot cannot be confirmed. The boot shape barely changes (no visible heel rotation).

### Weight transfer, chamber and extension
- **Weight transfer:** the head travels 27 sheet px (13.5 game px) back at contact, a strong lean-back counterbalance that reads naturally.
- **Knee chamber:** cell 3, knee/boot at 22–28 game px. ✔
- **Extension:** cell 4. ✔
- **Retraction:** cell 5 at 20–25 game px. ✔
- **Recovery:** cell 6, both feet down, front boot to x 129 (idle 125). ✔

### Transitions
Silhouette IoU (overlap, 1.0 = identical):
- cross 6 → kick 1: 0.82
- kick 6 → idle: 0.83

Both are acceptable but visible, the same guard issue as the jab and cross.

### Face and texture flicker
Motion-compensated within ±2 px:
- **Face:** 78–92 %, partly because the head moves up to 13 px between cells.
- **Supporting leg:** 23–56 %.

## A5 run

### Import
- Imported under `run`: six cells, source poses 4, 7, 3, 5, 6, 8.
- All eight source poses are kept in `art/ricardo/sources/v7_a5_run/`.

### Airborne frames
- Cells 1 and 4 keep their 5 px and 4 px airborne clearance; they were not grounded.
- The validator now accepts intentional flight frames for `run` (up to 8 px) as a warning.

### Speed
The world run speed is unchanged: 135 game px/s, measured 134–136 for every variant.

### Foot slide (in gameplay, at the real speed)
"Net stance slide" is how far the planted boot drifts in the world from landing (cell 2/5) to push-off (cell 3/6). This is the same metric as the A4 walk.

Grounded boot positions (sheet px):

| Cell | Boot position |
|---|---|
| 2 | 40–76 |
| 3 | 26–55 |
| 5 | 40–75 |
| 6 | 30–63 |

| Timing | Cycle | Measured net slide (game px) | Analytic (A / B stance) |
|---|---|---|---|
| **Foot-matched `[0.075,0.065,0.07,0.085,0.041,0.084]`** | 0.42 s | **0.8–1.0** (one display frame of quantisation) | 0.0 / 0.0 |
| 70 ms × 6 (delivered, 14.29 fps) | 0.42 s | 2.3–2.4 | 0.7 / 3.9 |
| 13 fps | 0.46 s | 3.3 | 1.7 / 4.9 |
| 14 fps | 0.43 s | 2.4 | 0.9 / 4.1 |
| 15 fps | 0.40 s | 1.9 | 0.3 / 3.5 |
| 16 fps | 0.375 s | 1.7 | 0.3 / 2.9 |

**Recommendation:** foot-matched durations, which keep the same 0.42 s cycle and the same half-cycle length.
- Stance B (cells 5→6) moves the boot back only 11 sheet px, while stance A (cells 2→3) moves it back 17.5. No uniform rate can fit both.
- The 70 ms variant stays available in the build (V7_RUN_70MS).
- Within a cell the boot always travels with the body (9 game px over a 65 ms cell). Six frames at 135 px/s cannot avoid this; it reads as speed, not as sliding.

### Strides and alternation
- Both landings put the boot at the same place (40–76 vs 40–75), so stride lengths are equal.
- The two landing cells are near-duplicates (legs IoU 0.83, torso 0.82, head 0.91): **the near leg is the stance leg in both**.
- At gameplay size (67 px tall, 0.21 s per half-cycle) this reads as a single-leg gallop or limp more than as a clear left-right alternation.
- It is noticeable on the 0.25× treadmill, mild at full speed, and most visible when running toward the camera's side.

### Vertical rhythm
- The head top is at y 31 in flight A (cell 1) but y 23 in flight B (cell 4): an 8 sheet px (4 game px) difference between the two halves of the cycle, which adds to the limp feel.
- Landing compression is 2–4 px (cells 2 and 5 vs the push-offs). ✔

### Other observations
- **Landing position:** the landing boot (x 40–76) is behind the body's centre (anchor x 80), so the foot appears to land already pushing.
- **Arms:** consecutive silhouette IoU is 0.46–0.69, normal for a six-frame run. The fist/grip point alternates sides cell by cell (it follows the near arm), so arm swing should be checked by eye in the quarter-speed treadmill GIF.
- **Face / texture:** the face clusters are reused (good), but hair, denim and boots are re-rendered per pose.
- **Loop:** the 6 → 1 seam changes no more than the other steps (IoU 0.57).
- **Weapon grip:** measured per run cell; the grip follows the run.
- **View:** the run is in profile like the walk, while the idle and attacks are three-quarter. Every walk→attack or run→attack transition turns the body; decide on the three-quarter locomotion direction.

## Gameplay tests

### `test/v7_arcade.py` (28 checks)
Covers:
- Milestone boot, title and page title
- Walking and running in Plaza Altamira, Altamira, Av. Miranda and Chacao
- Reversal and diagonals
- walk → jab → cross → kick → walk, with contact cells in the damage window and hp dropping on cell 4
- `ATK.kick` unchanged
- Brawl with 4 enemies, including reversal
- A destructible object broken by V7 attacks
- Entering and leaving the panadería and the arepera
- Moving with a weapon, and the weapon swing
- Six special-move fallbacks
- hp = Infinity for the whole run
- No animation drawn with both V7 and live art
- 60 fps

### `test/v7_run.py` (26 checks)
Covers:
- Slide and speed for six timings
- walk → run → walk → idle; idle → run → abrupt stop (standing V7 idle the next frame)
- Running reversal and diagonals
- run → jab and run → kick (V7)
- Running + punch = Pechazo and running + kick = Barrigazo Nacional (whole live animations, unchanged)
- Running with the bat (grip follows the run cells)
- Invincibility while running through enemies
- 60 fps

### `test/v7_jab.py` (34 checks)
Jab and cross.

### Regression
`run`, `mission`, `v2`, `v3`, `mobile`, `v4_cine`, `v4_nav_save`, `v6_lab`, `v7_timing` and `v7_walk` all pass with no console errors. `mission` gives output identical to the pre-change build.

## Remaining art corrections, ranked
1. **Contact height for jab, cross and kick.** All three land above a typical enemy (37 game px tall): the jab fist is at about 50 px and the cross at about 52, so both pass over the enemy's head; the kick boot (35–51.5 px) meets the top of the head. Targets:
   - Fists: about 30–36 game px above the ground.
   - Kick boot: about 15–25 game px.

   This is the biggest readability problem: blows look like they miss.
2. **One canonical guard and stance.** Attack start and end cells should match the A1 guard. Right now the IoU is 0.83–0.90, and the rear boot is 5 px back in the jab and cross, which makes a visible pop on every attack. Build every batch from the single canonical pose (A1 Revision 2).
3. **Face and texture flicker** in every batch:
   - Face: 50–92 % of pixels change per cell.
   - Legs: 20–66 %.

   Use one face and pixel-identical boots and lower legs where they do not move.
4. **Run alternation.** Make the two landings show different legs, keep flight heights equal, and land the foot nearer the body's centre.
5. **Locomotion view.** Decide profile vs three-quarter, so walk and run match the idle and attacks (as requested for the walk).
6. **Cross rear boot.** Pivot the heel with the toe fixed instead of translating the boot 9 px.
7. **Walk** (from A4): even planted-foot spacing, a distinct frame 4, and near-arm continuity.
8. **Not yet delivered:**
   - The relaxed pose and personality reactions (aliased to the idle for now)
   - Slap, roundhouse, uppercut, jump kick
   - Jump and land, comedy hit reactions, victory
   - The specials and weapon swings
   - The HUD portrait, which still shows the V4 face

## Captures
- `art/ricardo/wip/v7_arcade_p1_screens/`:
  - Gameplay GIFs: Plaza walk+combat; walk/run through Altamira, Miranda and Chacao; walk→jab→cross→kick→walk; brawl; special fallbacks.
  - Full test video.
  - Lab contact screenshots for jab, cross and kick (×1, ×3, onion skin, every cell).
  - `compare_V4_vs_V7_{jab,cross,kick}_contact.png`.
  - Kick GIFs: real time and quarter speed, plus the jab>cross>kick sequence.
- `art/ricardo/wip/v7_a5_screens/`:
  - Treadmill V4 vs all run timings at 135 px/s.
  - Matched run at ×1 and quarter speed; the 70 ms run; the V4 run.
  - Every run cell; landing cells 2 vs 5.
  - Gameplay GIF: walk, run, turn, stop, combat.
