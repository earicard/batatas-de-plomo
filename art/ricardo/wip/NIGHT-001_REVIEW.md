# NIGHT-001 — night lights bleeding through characters (fixed in Preview 9.1, 2026-12-01)

**Report:** at night, white and yellow window squares showed through characters and foreground objects near El Alazán (La Castellana).

## Root cause (confirmed in the current renderer)
`drawNight()` ran last in `renderPlay`, after every sprite was drawn. It did two things in one pass:
1. it filled the ambient night tint;
2. it added the emissive light maps with `lighter` compositing: `AVILA_N`, `SKYLINE_N` and the street / La Castellana night canvas `sc.cvN` (the lit windows and street glow).

So the light maps were added on top of Ricardo, enemies, civilians, props, carts and cars wherever a lit window lay behind them. The registration was correct: the light maps use the same world offsets as their layers (Ávila 0.08, skyline 0.3, street 1:1, plus La Castellana's `pOff` 2000). The problem was only the **compositing order**. The illustrated-district clipping (Preview 6) already kept the procedural light maps off painted spans; it is kept unchanged.

## Fix (presentation only; lights, tint, colours and gameplay unchanged)
Night is now three separate parts (`src/07_game.js`):
1. **Ambient tint** (and power-outage darkness, composed exactly in a single fill) applied to the **background only**.
2. **Background emissive light** added on top of the tinted background, at the same strength as before. It is:
   - drawn before any foreground object;
   - clipped off illustrated district spans;
   - turned off during power outages, as before.
3. **Foreground layer.** Birds, motos, carts, props, characters, pickups, projectiles, particles, front layers and cars are drawn into a separate layer. That layer gets the same ambient tint where it is opaque (`source-atop`) and is then composited over the lit background, so **no background light can shine through an opaque sprite**.

Foreground lighting and overlays:
- **Car headlight beams** (intentional foreground lighting) are added afterwards, as before.
- **Rain** is drawn after the composite, with night-tinted colours. This is mathematically identical to tinting it afterwards.
- **Speech bubbles, the HUD and the location banner** stay untinted, as before.

When no background light is on screen, the renderer uses the old single tint over everything, which is exact and cheaper. That covers fully illustrated districts, power outages and daytime.

## Evidence
`test/v7_night.py`: **214 / 214**, run on production (procedural fallback everywhere), P9.1 compat and P9.1 native.
- **Locations:** Chacao, Av. Miranda, Altamira, La Castellana at El Alazán, and La Castellana at Miga's.
- **Probes:** Ricardo, an enemy, a car, a dialogue bubble.
- **Conditions:** night, night + rain, power outage.
- **Method:** the same frame is rendered with the engine's own `renderPlay()` with lights off, lights on, and lights off without the probe. Inside the probe's opaque pixels, "lights on" must equal "lights off" exactly.
- **Also verified:**
  - background lights still exist in procedural areas (11,000–47,000 lit pixels);
  - illustrated districts get none;
  - outages remove them.

**Negative control:** the same test against a build with the old order fails 19 cases (Ricardo, enemies, every district, including La Castellana / El Alazán with 775 bleeding pixels), so the test catches the bug.

**Light brightness:** lit-pixel counts are unchanged apart from the pixels now correctly covered by sprites. For example, at La Castellana / Miga's: 22,642 now vs 22,658 before.

**Screenshots:** `art/ricardo/wip/v7_night_screens/`, including `before_fix_La_Castellana_Alazan.png`.

## Performance (night, `night_fps.json`)
| | Desktop | Mobile emulation, 4× CPU throttle |
|---|---|---|
| La Castellana (procedural lights): before / after | 60.8 / 60.8 | 45 / 38 |
| Illustrated Altamira: before / after | 59.6 / 60.8 | 50 / 55 |

The separate foreground layer costs about 7 fps on a throttled mobile profile, and only where procedural night lights are on screen. Illustrated districts got faster.

**Possible further optimisation (not done):** composite only the foreground band.
