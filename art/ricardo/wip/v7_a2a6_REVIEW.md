# Ricardo V7 — A2 relaxed breathing + A6 jump / land: integration review (2026-11-30)

**Status:** experimental only, part of **V7 Arcade Transformation Preview 2** (`dist/preview_v7_arcade_p2.html`).
- Production art and the live artifact are unchanged.
- No Ricardo artwork was generated or redrawn.
- Jump physics are unchanged (launch speed 230, gravity 620, horizontal 70 / 130).
- Ricardo stays invincible.

**Sources:** stored unedited in `art/ricardo/sources/v7_a2_relaxed/` and `v7_a6_jump_land/` (with the zips).
**Cells:** in `art/ricardo/wip/v7_play/`, used as delivered (no shifts needed).

## Technical validation of the packages

| Check | A2 `relaxed` | A6 `jump` / `land` |
|---|---|---|
| Unique cells | 4 (sequence 1-2-3-4-3-2) | 4 + 2 |
| Cell / density / anchor / facing | 176×168 / 2 / [80,160] / right | same |
| Palette | V7 v1, 64 colours, binary alpha | V7 v1, binary alpha |
| Ground | soles y 159 in every cell | grounded cells y 159; airborne tuck 16 px, descent 5 px above the sole |
| Clipping | none | none (validator) |
| Height | 134 px (top y 26 = fighting idle) | takeoff 134; tuck and descent keep the head line at y 26: **no baked trajectory**, the engine supplies all height |
| Pixel stability | **boots and lower legs pixel-identical** across all cells; changes only in rows 46–84 (chin, chest, belly); head rows 26–45 unchanged | each pose drawn separately: face and denim differ between poses |
| Validator (`sheet.py`) | no errors | no errors (`jump` is in the airborne set) |

## Integration

### Relaxed (key `relaxed`)
- **Timing:** the delivered sequence and durations (0.65 / 0.36 / 0.38 / 0.57 / 0.50 / 0.54). The measured cycle in gameplay is 2.99–3.00 s.
- **Personality reactions** (pat, yawn, stretch, salsa, belly, breath, watch, laugh, flex) now reuse the relaxed animation. They only happen while relaxed. They share its clock, so the breathing never restarts or jumps when a reaction starts.
- **Behaviour is unchanged:**
  - Ricardo relaxes after about 5 s of calm (measured 4.98 s).
  - When an enemy comes within range he returns to the V7 fighting idle on the next frame (27 ms).
  - Attacking, walking, running or jumping leaves relaxed immediately.
  - Jab latency from relaxed is 31 ms, the same as from the fighting stance (27 ms, one display frame of noise).
- **Transition:** there is no transition art yet, so the change is an instant swap. That is the cleanest option and adds no input delay.
  - The stance width changes visibly: relaxed boots are at x 56–70 / 83–110, the fighting idle at 35–54 / 90–125.
  - The optional `to_relaxed` / `to_fight` one-shots are already supported by the engine when delivered.
- **Weapon grip:** measured on the relaxed cells (the near hand hanging at the hip, cell 115, 94).

### Jump (key `jump`)
The art is **driven by the real physics** (manifest `sync: "air"`). The pose comes from Ricardo's vertical speed, not from a timer:

| Phase | Cell | Vertical speed |
|---|---|---|
| Takeoff | 2 | vz above 138 (first ~0.15 s) |
| Tucked | 3 | around the apex (vz 138 … −69) |
| Descent-ready | 4 | vz below −69 |

- Verified on every display frame in gameplay.
- **Cell 1 (pre-launch crouch) is not used in play.** The engine launches on the press with no anticipation phase, and showing a crouch first would either delay the jump or show a crouch while already rising. It stays in the sheet for the lab and the 0.13 s time-based lab preview.
- **Physics, measured:**

  | Jump | Measured | Physics |
  |---|---|---|
  | Stationary: peak height | 44.7 game px | analytic 42.7 (discrete integration) |
  | Stationary: air time | 0.71 s | 0.74 s |
  | Moving: horizontal speed | 71 px/s | 70 |
  | Running: horizontal speed | 132 px/s | 130 |

  There is no double displacement: the art keeps the head line and only tucks the legs.

### Land (key `land`)
- **Synced to the engine's landing window** (`sync: "land"`, the existing 0.18 s `landT`).
  - Cell 1 (deep compression) starts on the exact frame Ricardo touches the ground (z = 0).
  - Then cell 2 (recovery), then the V7 fighting idle.
- The package suggested 0.13 + 0.13 s. The landing time was not lengthened, because the engine's landing window stays 0.18 s.
- **Responsiveness is kept:**
  - Moving or attacking on touchdown skips the landing pose (the engine's priority).
  - A jab pressed on touchdown starts immediately with the V7 jab.

### Combined
- **Airborne attacks:** the jump kick works unchanged and is still a whole live V4 animation.
- **Reversal in the air:** the art just follows the facing.
- **Weapons:** jumping with the bat follows grips measured per jump and land cell.

## Consolidated V7 character (experimental build)
**Integrated:** fighting breathing idle (A1), relaxed breathing idle (A2), walk (A4), run (A5), jump and land (A6), quick jab (B1), powerful cross (B2), front kick (B3).

**Aliases:**
- Personality reactions → relaxed.
- Stance, reference, victory, belly-hit → fighting idle.

**Fallbacks:** every other animation is the whole live V4 animation.

The full table is in `art/ricardo/V7_ANIMATION_INVENTORY.md`. No animation mixes generations; this is checked in every gameplay test.

## Gameplay tests
**`test/v7_a2a6.py`:** 26 checks, all pass, 60 fps, no console errors.
- **Relaxed:** relax timing; relaxed art incl. reactions; 3.0 s breathing; no drift; enemy-approach return to fighting; no attack delay; relaxed → walk / run → relaxed; weapon grip.
- **Jump and land:** stationary, moving and running jumps (height, air time, speeds unchanged); phase-synced airborne cells; landing on contact; land → idle; reversal in the air; jump kick; landing into a jab; jumping with a weapon.
- **Invincibility:** hp = Infinity throughout.

**Earlier suites:** also pass.

## Captures (`art/ricardo/wip/v7_a2a6_screens/`)
- **Gameplay:**
  - `gameplay_relaxed_to_combat_V7.gif` (relaxed → enemy approaches → fighting stance → jab, cross, kick)
  - `gameplay_relaxed_breathing_3s_V7.gif`
  - `gameplay_jumps_stationary_moving_running_V7.gif` (+ `_third_speed`)
  - The full test video.
- **Lab:**
  - Every relaxed / jump / land step at ×2; V4 vs V7 side by side.
  - Sequences `idle>jump>land>idle`, `relaxed>idle>walk>relaxed`, `idle>relaxed>pat>relaxed>idle`.
  - The lab shows jumps at a fixed lift; real height only in gameplay.

## Remaining artwork limitations
1. **Relaxed ↔ fighting:** no transition art, so the stance width and arms pop on the swap. Optional `to_relaxed` / `to_fight` (2–3 cells each, feet planted) would smooth it.
2. **Jump crouch (cell 1)** is unused in play. If wanted, it could become part of a future jump-kick or belly-slam windup, not the basic jump.
3. **Landing → idle:** land cell 2 vs the fighting idle has silhouette IoU 0.65 (overlap; 1.0 = identical). The boot spacing differs slightly (land 40–68 / 88–124 vs idle 35–54 / 90–125). Visible as a small settle.
4. **Jump and land poses are illustrated separately:** face, denim and boots are not pixel-identical between poses. The same flicker note as the combat batches applies.
5. **Jump kick and belly-slam** (airborne attacks) are still V4.
6. **Contact heights** of the existing attacks wait for the character-scale decision (Preview 2); no revision is requested until then.
