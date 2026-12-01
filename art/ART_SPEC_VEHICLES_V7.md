# ART_SPEC_VEHICLES_V7 — illustrated vehicles (cars, jeeps, por puestos, utility, motorcycles, bicycles)

Status: **CONTRACT v1.0 — 2026-12-01** (Engineering). Written from the live renderer (`drawCar` / `drawMoto` in
`src/04_sprites.js`, `vehicleSheet` / `drawVehicleSheet` / `drawVehicleLights` in `src/04b_assets.js`, traffic and night
code in `src/07_game.js`). Engine support ships in Preview 10 with procedural fallback; test: `test/v7_vehicles.py`;
validator: `tools/pipeline/vehicle_sheet.py`.

Permanent rules still apply: cartoon slapstick only, real businesses as scenery only (no real brand logos or plates),
fictional gangs only, no copied game sprites. Vehicles never hurt Ricardo (hp = Infinity) and never kill anyone.

## 0. Authoritative scale decision (answers HQ Sync V5.2)

**S1 = the current gameplay footprint is the production scale.** The illustrated sheet replaces the drawing only; the lane,
speeds, spawn, headlight beam, carts and depth stay exactly as they are.

| kind | engine key | S1 length | S1 height (ground → roof) | wheels (centre x) | notes |
|---|---|---|---|---|---|
| sedan / hatchback | `car` | **46** | **26** | ±14 | 3 of 5 regular spawns |
| taxi (optional variant of `car`) | `taxi` → variant of `car` | 46 | 26 | ±14 | roof sign may add +3 height |
| jeep / rústico | `jeep` | **40** | **24** | ±11 | 1 of 5 spawns |
| por puesto (minibus) | `bus` | **64** | **32** | ±23 | 1 of 5 spawns; reads "POR PUESTO" |
| utility pickup / van (optional) | variant of `car` or `jeep` | 46 | 28 | ±14 | same lane, same speeds |
| motorcycle | `moto` | **28** | **21** | ±10 | ridden by motorizados / mototaxi boss, parked, experimental traffic |
| bicycle (experimental) | `bike` | 26 | 20 | ±9 | experimental traffic only — no procedural version exists |

All numbers are **logical game px** (384x216 screen). Tolerance accepted by the validator: up to +3 px longer and +4 px taller;
more than 4 px smaller is a warning.

Why not the 64-wide sedan: the traffic lane is a stylised foreground strip (road y 198–216, the bottom 18 px of the
screen). A car's roof already rises to y 190, overlapping the curb and the lower 7 px of the walk band (y 140–197).
A 64-px sedan rises ~36 px, covers the feet of anyone standing near the curb, hides the beam geometry and makes
sedans as long as the por puesto (the only thing that tells them apart at speed). It is **not approved**. A future larger
scale ("S2") would be an engine change (lane, curb, beams, carts, test baselines) and needs a separate HQ decision.
Characters stay 46–54 px tall; vehicles in this lane are intentionally "toy-scale", like classic arcade foreground traffic.

## 1. Sheet format

- One PNG per vehicle (or per colour variant), RGBA, transparent background, **density 2** (sheet px = 2 x game px),
  nearest-neighbour friendly hard pixels (alpha 0 or 255; window glass may use one flat alpha), **<= 48 colours** per sheet.
- Grid of equal cells, read left→right, top→bottom; cell index = row * columns + column.
- **Faces right** (direction of travel = +x). The engine mirrors it for left-bound traffic unless you supply `drive_left`.
- **Anchor = ground contact under the centre of the wheelbase** (bottom of the tyres), in sheet px. Up to 2 game px
  (4 sheet px) below the anchor is allowed for a contact shadow; nothing else below the ground line.
- Recommended cells (sheet px; leave >= 4 px transparent margin on each side):

| kind | frameW x frameH | anchor | game-px cell |
|---|---|---|---|
| car / taxi / utility | 112 x 64 | [56, 60] | 56 x 32 |
| jeep | 104 x 60 | [52, 56] | 52 x 30 |
| bus (por puesto) | 144 x 80 | [72, 76] | 72 x 40 |
| moto | 72 x 52 | [36, 48] | 36 x 26 |
| bike | 64 x 52 | [32, 48] | 32 x 26 |

Other cell sizes are fine as long as `frameW`, `frameH` and `anchor` in the manifest are exact.

## 2. Animations (manifest `anims`)

| anim | required | content |
|---|---|---|
| `drive` | yes | right-facing wheel cycle. **4 frames recommended** (2 minimum), one quarter wheel turn per frame; body bob of 0–1 game px allowed. |
| `drive_left` | optional | true left-facing cells. Use it **only** when something must not mirror: lettering ("POR PUESTO", route boards, taxi sign text), asymmetric details. Same frame count as `drive`. |
| `lights` | optional (strongly recommended) | **emissive-only** cells: same grid position and anchor as `drive`, containing ONLY lamp pixels (headlights, tail lights, lit route board / interior glow), everything else transparent. 1 frame or the same count as `drive`. |
| `lights_left` | needed if `drive_left` exists | emissive cells matching `drive_left`. Without it left-bound vehicles get no lamp glow. |

**Wheel animation is distance-driven, not time-driven.** Frame = `floor(|distance travelled| / wheelPx) % frames`.
Set `wheelPx` (game px per frame, default 6). Procedural wheel diameter is 7 px (circumference ~22): with 4 frames use
`wheelPx` 5–6 for cars, 4–5 for motos and bikes. Consequences: a car in a jam (18 px/s) turns its wheels slowly, parked
vehicles show frame 0, nothing ever "skates". The bicycle pedal cycle follows the same rule.

## 3. Placement — where vehicles appear (unchanged geometry)

| use | position | depth | drawn with |
|---|---|---|---|
| **Traffic** (street + La Castellana) | ground at **y 216** (screen bottom), x moves; spawn every 1.4–4 s (jam 0.6–1 s), enters 60 px off-screen, speed 80–150 px/s (jam 18), culled outside −120 / +W+120 | in front of everything (front road strip) | `drawCar` → sheet `vehicles.<kind>` |
| **Detour carts** (Señor del Tráfico boss) | walk band, ground at cart y + 2, 170 px/s, red/yellow/blue cars | depth-sorted with the actors | `drawCar(kind car)` |
| **Ridden motos** | under the rider's feet (rider drawn 6 px up), moves with the rider | with the rider | `drawMoto` → `vehicles.moto` |
| **Dismounted motos** (`sc.motos`) | where the motorizado got off | with the actors | `drawMoto` frame 0 |
| **Parked** (new, data only) | manifest `parked` entries | depth-sorted with the actors | sheet only (no procedural fallback is added) |

Moto rider fit (keep for any moto sheet): seat top 14–17 game px above ground at x −6..+4; handlebar grip at about
(+8, −20) right-facing; the front wheel is the +x wheel. Riders are separate sprites — never bake a rider into a moto sheet.

The procedural street prerender also bakes four parked motos (x 1240, 1750, 2210, 3530 at y 144). They are currently
hidden under the illustrated district strips. Proposed `parked` replacements once a moto sheet is approved (§6).

## 4. Colours and variants

Regular traffic draws one of seven procedural body colours:
`#e0e0d8` white, `#c02828` red, `#2850a0` blue, `#e8c040` yellow, `#3a3a3a` charcoal, `#2a8a4a` green, `#8a5a3a` brown.

- A sheet without `variants` is used for every colour (paint the colour you want; the procedural colour is ignored).
- With `"variants": ["car_red", "car_blue", ...]` the engine maps the procedural colour index to `[base, ...variants]`
  (`index % (1 + variants.length)`), so each car keeps one stable look. Each variant is its own `vehicles.<key>` entry
  (own PNG or same PNG with other cells). Optional `"colors"` replaces the 7-colour table for the mapping.
- Recommended first delivery: sedan in 4 paints (white, red, blue, yellow — yellow can carry a taxi sign), jeep in 2,
  por puesto in 2 liveries (fictional route names only, e.g. "CHACAO – PETARE" is fine; no real operator logos).
- Detour carts use red / yellow / blue — make sure those three map to readable variants.

## 5. Night (NIGHT-001 contract — mandatory)

Night rendering order (do not try to bake night into the art):
1. background tinted, background light maps added;
2. foreground (actors, props, **all vehicles**) drawn into its own layer and tinted (source-atop) — vehicles darken like everyone else;
3. traffic headlight **beams** added (additive, alpha x night factor, never during a power outage);
4. traffic **`lights` cells** added untinted on top (additive, alpha x night factor), so lamps glow but never light anything behind them.

Rules for artists:
- Paint `drive` cells as **daytime** art with lamps "off but visible" (lens colour). The glow is the `lights` cells.
- `lights` cells: only lamp pixels, fully opaque, warm white headlights (~#ffe9a0), red tail lights (~#e03030),
  optional dim interior / route-board glow. No halos larger than 1 game px; no beams (the engine draws the beam).
- Beam: default rectangle from x = 22 px ahead of the centre, screen y 200, 10 px tall, 30 px long, colour
  rgba(255,240,180,0.25). If your headlight sits elsewhere, set `"beam": [dx, y, len]` (dx from centre in the travel
  direction, y = screen top of the 10-px beam, len 0 = no beam, e.g. bicycles without lamps).
- Parked vehicles and detour carts are tinted but do not get lamp glow (they are "off").
- Rain is drawn over the tinted frame; nothing to paint. During a power outage (*apagón*) the current engine suppresses
  both the beams and the lamp cells (existing behaviour, preserved).

The NIGHT-001 regression (`test/v7_night.py`, 214 checks) and `test/v7_vehicles.py` (no light bleeding through vehicle
pixels, lamp cells glow) must pass before any vehicle sheet enters a preview.

## 6. Manifest (assets manifest, merged by `preview.py --bg` / build)

```json
{
  "vehicles": {
    "car":      { "image": "sprites/v7/veh_sedan_white.png", "frameW": 112, "frameH": 64, "density": 2, "anchor": [56, 60],
                  "wheelPx": 6, "anims": { "drive": { "frames": [0, 1, 2, 3] }, "lights": { "frames": [4] } },
                  "variants": ["car_red", "car_blue", "car_yellow"] },
    "car_red":  { "image": "sprites/v7/veh_sedan_red.png",  "frameW": 112, "frameH": 64, "density": 2, "anchor": [56, 60], "wheelPx": 6, "anims": { "drive": { "frames": [0, 1, 2, 3] }, "lights": { "frames": [4] } } },
    "bus":      { "image": "sprites/v7/veh_porpuesto.png", "frameW": 144, "frameH": 80, "density": 2, "anchor": [72, 76], "wheelPx": 6,
                  "anims": { "drive": { "frames": [0, 1, 2, 3] }, "drive_left": { "frames": [4, 5, 6, 7] },
                             "lights": { "frames": [8] }, "lights_left": { "frames": [9] } }, "beam": [30, 198, 30] },
    "moto":     { "image": "sprites/v7/veh_moto.png", "frameW": 72, "frameH": 52, "density": 2, "anchor": [36, 48], "wheelPx": 5,
                  "anims": { "drive": { "frames": [0, 1, 2, 3] }, "lights": { "frames": [4] } }, "beam": [12, 204, 18] },
    "bike":     { "image": "sprites/v7/veh_bike.png", "frameW": 64, "frameH": 52, "density": 2, "anchor": [32, 48], "wheelPx": 4,
                  "anims": { "drive": { "frames": [0, 1, 2, 3] } }, "beam": [0, 0, 0] }
  },
  "traffic": { "enabled": false, "extra": [ { "kind": "moto", "weight": 0.15, "speed": [90, 160] },
                                             { "kind": "bike", "weight": 0.08, "speed": [30, 45], "laneY": 212 } ] },
  "parked":  [ { "scene": "street", "kind": "moto", "x": 1240, "y": 144, "dir": 1, "col": "#c02828" } ]
}
```

- `traffic.extra` (experimental motorcycles / bicycles): each regular spawn becomes that kind with probability `weight`;
  kinds without a sheet never spawn; extras are quiet (no car horn). `enabled: false` or absent = traffic exactly as today.
- `parked`: scene id, kind, world x, ground y (walk band 140–197), facing, colour (selects the variant). Only drawn if the sheet exists.
- Missing image, bad entry or no `vehicles` block → the procedural vehicle is drawn (traffic, carts, motos). Bicycles and
  parked entries simply do not appear. No crash, no console error (covered by the test).

## 7. Delivery package

```
VEH_<ID>_<NAME>_V7_v<x.y>/
  veh_<name>[_<paint>].png        gameplay sheet(s), density 2
  manifest_fragment.json          the "vehicles" entries (+ optional traffic / parked proposals)
  palette.json                    colours used
  preview/<name>_drive_4x.gif     inspection only (the manifest governs playback)
  validation/actual_size_384x216.png   vehicle on the road strip next to a 50-px character and Ricardo (67 px)
  source/                         original masters (any resolution)
  NOTES.md                        what is final, what needs review
```

Run `python3 tools/pipeline/vehicle_sheet.py --manifest manifest_fragment.json` before handing off (checks grid, anchor,
S1 envelope, colours, frame counts, lights/left pairs, variants). Engineering then runs `test/v7_vehicles.py` and
`test/v7_night.py` with the real sheets.

## 8. Not in scope

No new traffic kinds or behaviours, no collisions or vehicle damage, no change to the lane, speeds, carts, horn, beam
default or mission logic. Bicycles and motorcycle traffic stay experimental (`traffic.enabled`) until HQ approves them.
