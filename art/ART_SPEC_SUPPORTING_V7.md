# V7 supporting artwork — engine contract (portraits, enemies, civilians, bosses, backgrounds)

**Status:** engine and manifest ready (Arcade Transformation Preview 2, 2026-11-30); no supporting artwork delivered yet. The artwork department produces the art. Nothing here is drawn procedurally. Experimental art goes into preview manifests first; production `assets/manifest.json` changes only after approval.

**Validate a delivery:** `python3 tools/pipeline/support_sheet.py --manifest <manifest.json> [--report out.json]`

**Scale targets:** `art/scale/v7_character_scale.json`

**CHORO_01 (approved, first illustrated enemy):** complete engineering spec in `art/ART_SPEC_CHORO_V7.md` (cell 176×128, anchor [80,120], density 2, height 50, fighting stance 46–48). Enemy sheets may set `kodHead` and use `loop: false` one-shots timed by state.

## Common rules (all character sheets)
- PNG sheet, cells in rows, **density 2** (sheet px = 2 × game px), **binary alpha**, characters **facing right** (the engine mirrors them), nothing touching the cell edge.
- `anchor` = `[x, y]` in sheet px: the point between the feet on the ground. Standing frames have their feet on `anchor.y` (±2 px); lying frames (`ko`, `down`, `kod`, `fall`) are exempt.
- **Do not copy existing game sprites or copyrighted characters**; all villains and gangs are fictional; real businesses are scenery only.
- Cartoon slapstick: no blood or gore; KO = stars / Z.
- `height` (game px): the standing height of the art. The engine uses it to place speech bubbles and hit effects. Hitboxes (`w`), damage and AI never change with the art.
- Palette: one shared palette per character, same rules as Ricardo (V7 palette for skin and denim tones where they share materials). The sheet stays below 64 colours where practical.

## Characters — `characters.<key>`
```json
"choro": { "image": "sprites/v7/choro.png", "frameW": 120, "frameH": 128, "density": 2, "anchor": [60, 120], "height": 50,
  "anims": { "idle": { "frames": [0, 1], "fps": 3 }, "walk": { "frames": [2, 3, 4, 5], "fps": 8 }, "hurt": { "frames": [6] }, "ko": { "frames": [7, 8], "fps": 6 },
             "windup": { "frames": [9] }, "strike": { "frames": [10, 11], "fps": 10 }, "getup": { "frames": [12, 13], "fps": 6 }, "flee": { "frames": [2, 3, 4, 5], "fps": 12 } } }
```

| Group | Keys | Required anims | Recommended | Target height (game px) |
|---|---|---|---|---|
| Choros | `choro` | idle, walk, hurt, ko | windup, strike, getup, flee, dizzy, surrender, down | 48–52 (50–52 preferred) |
| Malandros | `malandro`, `motorizado`, `buscapleitos`, `pavosaurio` | idle, walk, hurt, ko | same | 50–54 |
| Gym bros | `gymbro`, `civ_gym` | idle, walk, hurt, ko | same | 54–60 |
| Civilians | `civ_<role>`: `civ_business`, `civ_jogger`, `civ_senora`, `civ_viejo`, `civ_worker`, `civ_trendy`, `civ_tourist`, `civ_none`, `civ_staff`, `civ_police` | idle, walk, flee, ko | hurt, scared, getup, down | 46–50 |
| Jefecitos | `jefecito` | idle, walk, hurt, ko | windup, strike, charge, getup, down, nego | 62–76 |
| Major bosses | `temu`, `mototaxi`, `trafico`, `dolar` | idle, walk, hurt, ko | same | 70–88 |

- Frame sizes are free per character. They must hold the tallest pose plus a margin (e.g. a 50 px choro at density 2: about 120 × 128).
- Missing animations fall back along `ANIM_FALLBACK` (e.g. `windup` → idle, `strike` → punch). If nothing matches, that state is drawn by the procedural sprite. Ship the required set so a character never switches style mid-fight.
- Bosses with vehicles (`mototaxi`) keep the engine-drawn motorbike unless a later spec adds vehicle sheets.

## Portraits — `portraits.<who>`
```json
"ricardo_v7": { "image": "sprites/v7/ricardo_portraits.png", "frameW": 96, "frameH": 96,
                "frames": { "smirk": 0, "neutral": 0, "grin": 1, "flex": 2, "deadpan": 3, "shock": 4, "angry": 5, "laugh": 6 } },
"alcalde":    { "image": "sprites/v7/alcalde_portraits.png", "frameW": 96, "frameH": 96, "frames": { "neutral": 0, "worried": 1, "shout": 2 } }
```
- **Ricardo's V7 HUD and dialogue portrait.**
  - The experimental sheet names its own set: `characters.ricardo_exp.portrait = "ricardo_v7"`. While V7 art is active, the HUD and every dialogue box use it, so V7 art never shows the V4 face. Live art keeps `portraits.ricardo`.
  - Expressions used by the game: `smirk`, `grin`, `flex`, `deadpan`, `shock`, `angry`, `laugh`.
- **Speaker portraits** for cinema lines and mayor calls: `portraits.<speaker id>` (`alcalde`, `secretaria`, plus any enemy or boss key that speaks).
  - A line's expression (`ex`) selects the frame; `neutral` (or `smirk`) is the default.
  - Without a manifest portrait the current cinema image is used.
- Square cells, 80–96 px. Drawn at 34 px (HUD) and 44 px (dialogue), so keep faces bold and readable.

## Background layers — `backgrounds.<scene id>`
**Environmental authenticity (approved requirement):**
- Named, enterable and mission-relevant Caracas locations keep their recognisable real-world architectural identity: silhouette, signature features and materials.
- Example: Centro San Ignacio's rounded twin structures, not a generic rectangle. The same applies to El Alazán, Miga's, Arturo's, Metro Altamira and the other featured establishments.
- Everything is original illustration; real businesses are scenery only. This is not scheduled yet.

```json
"street": [ { "id": "sky", "image": "bg/v7/sky.png", "parallax": 0, "density": 2 },
            { "id": "avila", "image": "bg/v7/avila.png", "parallax": 0.15, "density": 2, "repeat": true },
            { "id": "skyline", "image": "bg/v7/skyline.png", "parallax": 0.45, "density": 2, "repeat": true },
            { "id": "street", "image": "bg/v7/street.png", "parallax": 1, "density": 2 },
            { "id": "front_lamps", "image": "bg/v7/front.png", "parallax": 1.15, "density": 2, "front": true, "repeat": true } ]
```
- **Ids that replace procedural layers:** `sky`, `clouds`, `avila`, `skyline`, `street` (exteriors) and `room` (interiors). Any other id is an extra layer; `front: true` draws it over the characters.
- **Scenes:**
  - `street`: 3840 game px. Chacao 0–1280, Av. Miranda 1280–2560, Altamira 2560–3840.
  - `castellana`: 1920 px.
  - Interiors: the existing scene ids.
- **Size:** at density 2 a full-height layer is 432 px tall. A non-repeating layer must be at least scene width × parallax wide (validator check).
- **Gameplay ground band:** keep the walkable street area readable and uncluttered; props that collide are still engine objects. Doors and venue positions follow the current layout (`src/05_world.js`).
- Original illustrated Caracas: real businesses as scenery only, no real logos copied.

## Combat contact heights for Ricardo (for the next combat revision)
See `art/scale/v7_character_scale.json` and `art/ricardo/wip/v7_arcade_p2_REVIEW.md`. Standard target: a 50 px opponent.

| Attack | Contact height (game px) | Cell y |
|---|---|---|
| Jab | 42–46 | 68–76 |
| Cross | 40–45 | 70–80 |
| Front kick | 24–30 | 100–112 |
| Slap | 42–46 | 68–76 |
| Roundhouse | 40–46 | 68–80 |
| Uppercut | 38–46, rising | 68–84 |
| Jump kick | 30–40 | 80–100 |
