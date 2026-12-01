# V7 Arcade Transformation Preview 10 "Caracas Viva" — engineering checkpoint (2026-12-01)

Builds:
- `dist/preview_v7_arcade_p10.html` (compat, 17,427,173 bytes);
- `dist/preview_v7_arcade_p10_native.html` (native parallax, 21,374,677 bytes).

Releases: `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_10*.html`.

Baseline: Preview 9.1, plus the intermediate 9.2 vehicle work (never released separately).

Unchanged:
- Production (`dist/index.html` rebuilt locally only; artifact ad2ea3d7… not republished).
- Ricardo hp = Infinity.
- Previews 1–9.1 are byte-identical in `releases/`.

## What's new
1. **Data-driven vehicle sprites, with procedural fallback.**
   - Manifest `vehicles.<kind>` covers car, jeep, bus (por puesto), moto, bike and colour variants.
   - The wheel cycle is driven by distance travelled.
   - `drive_left` and `lights_left` handle lettering that must not be mirrored.
   - Lamp cells are added after the NIGHT-001 composite.
   - A per-kind beam override is available.
   - `parked` vehicles are data only.
   - Experimental `traffic.extra` covers motorcycles and bicycles. It is off by default, and a kind only spawns when its sheet exists.
   - Without any data, traffic is exactly as before: same spawn, speeds, lane y 216, carts, horns and beams.
   - Contract: `art/ART_SPEC_VEHICLES_V7.md`. Validator: `tools/pipeline/vehicle_sheet.py`. Test: `test/v7_vehicles.py`.
   - Two fixes made while writing the spec:
     - a parked `bike` no longer draws the moto sheet;
     - left-bound vehicles with `drive_left` use `lights_left` (no mirrored lamp glow).
2. **NPC_01 El Panadero V7 v1.**
   - `civ_panadero_v7` via `npcSheets {panadero: civ_panadero}`.
   - Applies to the named panadero only. The other bakery staff and customers, and every street civilian, keep their art.
   - Seven states:
     - idle, walk, talk, flee, hurt and ko are verified in both facings;
     - `work` plays behind the counter.
   - His marroncito mission still starts.
   - Validator: 0 errors. Height 49 game px, 48 colours.
   - Notes:
     - flee cells 11 and 13 are authored 2 game px airborne (intentional);
     - `scared`, `getup` and `down` fall back.
   - HQ notes still open for art: gait planting, and the fleeing expression.
3. **Dogs: DOG_BATCH_A candidates** `dog_v7` (caramel) and `dog_b_v7` (black-and-white), on the owner-follow path.
   - The engine now plays a dog's `walk` by the distance it walked, so the gait is foot-matched at any owner speed (the HQ global-time issue).
   - Details and the proposed resting placements (data only, not active): `art/dogs/DOG_BATCH_A_ENGINEERING_EVALUATION.md`.
4. **¡Contra la pantalla! dog gag:** art intake contract only (`art/ART_SPEC_DOG_SCREEN_GAG_V7.md`). Nothing in the game changes.
5. **Validator:** `support_sheet.py` now recognises dog sheets (stand / walk / rest, head-top band, ≤ 24 colours, walk `speed`, variants).

## Regression (actual P10 executables)

| Suite | Result |
|---|---|
| `test/v7_night.py` NIGHT-001 (production, P10 compat, P10 native × 5 places × Ricardo / enemy / car / dialogue × night, rain, outage) | **214 / 214** |
| `test/v7_p10.py` (Panadero + dogs, both builds) | **48 / 48** |
| `test/v7_vehicles.py` (P10 compat / P10 native) | **17 / 17**, **17 / 17** |
| `test/v7_p9.py` (cinema keys, banners, npcSheets, regions) | 31 / 31 (the npcSheets check now restores the real mapping) |
| `v7_p8` on P10 | 42 / 43; the 1 fail is the title check (it expects "ARCADE 8") |
| `v7_p7` on P10 | 76 / 77; the 1 fail is the title check |
| `v7_p5` on P10 (all attacks, both facings) | 114 / 114 |
| `v7_p2` on P10 | 37 / 37 |
| `v4_cine` / `v4_nav_save` / mobile (P10 and P10 native) | 19 / 21 / 60.5 fps on each build |
| mission, v3, run, v2 on P10 | pass; hp inf; 0 errors |
| Production: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | all pass; hp inf; 0 errors |

There were 0 console errors in every suite. Ricardo's hp stays Infinity.

**Harness notes**, all passing when re-run on their own; each appeared only when 14 suites ran in parallel:
- Page-load timeouts (17–21 MB files).
- The known J J J first-burst miss in `v7_p2`.
- A La Señora sample in `v7_p8` caught mid ambient chat. It passed 4 of 6 runs; the same sample on P9.1 passed both runs.
- The production metro arrival check once.

Suites now run in groups of at most 3.

## Performance
- Size: +0.23 MB compared with P9.1. That is two 448×144 dog sheets plus the panadero sheet.
- Desktop: 60.5 fps (mobile suite) on both P10 builds.
- The vehicle path costs nothing without data: one manifest lookup per vehicle per frame.

## Known issues (unchanged, documented)
- **Procedural por puesto lettering is mirrored when the bus drives left.** This is existing behaviour; illustrated sheets fix it with `drive_left`.
- The procedural street's baked parked motos (x 1240 / 1750 / 2210 / 3530) are hidden under the illustrated districts. They come back via `parked` once a moto sheet is approved.
- The 64-px sedan candidate is not approved. S1 footprint rules (see the vehicle spec).
