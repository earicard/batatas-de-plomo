# External art — sprite sheets, portraits and background layers

The game ships with procedural (code-drawn) art. Any piece of it can be replaced by an original PNG without touching the engine:

1. Put PNGs under `assets/` (e.g. `assets/sprites/ricardo.png`).
2. Describe them in `assets/manifest.json`.
3. `python3 build.py` embeds every referenced image as a data URL in `dist/index.html` (still one self-contained file; works as the claude.ai artifact and on any static host).

Anything missing or failing to load falls back to procedural art automatically. Combat timing, hitboxes and collision never depend on the art.

**Start from the templates:** `python3 tools/export_templates.py` renders the current Ricardo into `assets/templates/ricardo_template.png` (every animation, correct cell size and foot anchor) plus `ricardo_template.json` (the matching manifest entry), and exports all background layers to `assets/templates/backgrounds/`. Paint over those and keep cell positions and anchors.

## Coordinate system
- Game logic runs at **384×216**. The backbuffer is rendered at **2×** (768×432), so art drawn at **density 2** keeps full detail: one game pixel = 2×2 image pixels.
- Ricardo is ~58 game px tall (≈116 px at density 2). Plain NPCs are 34–44 game px; bosses 55–70.
- Walkable band: y 140–197 outdoors, 152–206 indoors. The sidewalk/facade line is y = 132.

## Character sprite sheets — `characters.<key>`
Keys: `ricardo`; enemies `choro`, `malandro`, `motorizado`, `buscapleitos`, `pavosaurio`, `gymbro`; bosses `jefecito`, `temu`, `mototaxi`, `trafico`, `dolar`; civilians `civ_<role>` (`civ_business`, `civ_senora`, `civ_viejo`, `civ_jogger`, `civ_worker`, `civ_trendy`, `civ_tourist`, `civ_gym`, `civ_police`, `civ_vendor`, `civ_staff`, `civ_none`).

```json
"ricardo": {
  "image": "sprites/ricardo.png",
  "frameW": 160, "frameH": 152,          // one cell, image pixels; cells are read left→right, top→bottom
  "density": 2,                          // image px per game px
  "anchor": [68, 144],                   // foot point inside a cell (image px); placed on the character's ground position
  "facing": 1,                           // 1 = art faces right, -1 = faces left (it is mirrored automatically)
  "hand": [100, 70, -1.0],               // optional weapon grip [x, y, angle radians] in cell px; per-anim or per-frame "hand" overrides
  "anims": {
    "idle":  { "frames": [0, 1], "fps": 4 },
    "walk":  { "frames": [2, 3, 4, 5], "fps": 10 },
    "punch": { "frames": [12, 13, 14, 15], "sync": "attack" },            // attack anims stretch over the attack's real duration
    "pat":   { "frames": [40, 41], "durations": [0.3, 0.2] },             // per-frame seconds instead of fps
    "victory": { "frames": [60, 61, 62, 63], "fps": 5, "loop": true },
    "kick":  { "frames": [{ "i": 20 }, { "i": 21, "hand": [96, 60, 0], "ax": 70, "ay": 144 }] }  // frame objects may override anchor/hand
  }
}
```
Frames are either a cell index or `{ "i", "ax", "ay", "hand" }`. `"loop": false` holds the last frame.

### Ricardo animation names
`idle walk run jump land bellyhit` · attacks (time-synced to combat): `punch cross slap kick roundhouse jumpkick uppercut mandarria pechazo lipazo barrigazo bellyslam batatazo terremoto nacional volumen weapon` · idles: `flex pat scratchb scratch belly breath laugh watch yawn stretch salsa victory`.

### Enemy / NPC / boss animation names
`idle walk windup strike ouch hurt ko (lying: fall/down/KO) getup dizzy surrender flee dance flex ride charge slam nego`.

Missing names fall back along a chain (e.g. `cross → punch`, `barrigazo → lipazo → belly → idle`, `batatazo → roundhouse → kick`), then to procedural art, so you can ship a few great frames first.

**Design rules that must survive any art:** see `art/ART_SPEC_RICARDO.md` §3 (V6 identity: shirtless, slicked-back black hair, stubble, barrel chest, big round beer belly — never a six-pack — normal thighs, absurd calves, blue jeans, brown leather belt and boots).

**Grip points (`hand`) are CELL coordinates** (x right, y down from the cell's top-left), not offsets from the anchor. (V4 bug fixed 2026-11-30: the generated sheet stored anchor-relative values, so held weapons floated ~125 game px above Ricardo.)

## Portraits — `portraits.ricardo`
```json
"ricardo": { "image": "sprites/ricardo_portraits.png", "frameW": 64, "frameH": 64,
             "frames": { "smirk": 0, "serious": 1, "laugh": 2, "sad": 3, "hungry": 4, "yawn": 5 } }
```
Drawn into the 34×34 HUD box (square cells, 64 px or more recommended).

## Background layers — `backgrounds.<sceneId>`
Scenes: `street` (Chacao → Altamira, 3840 game px wide), `castellana` (1920), interiors `panaderia arepera arturos mercado gym ropa tasca sanignacio metro alazan migas`.
```json
"street": [
  { "id": "sky",     "image": "bg/sky.png",     "parallax": 0,    "density": 2, "y": 0 },
  { "id": "clouds",  "image": "bg/clouds.png",  "parallax": 0.05, "density": 2, "repeat": true },
  { "id": "avila",   "image": "bg/avila.png",   "parallax": 0.08, "density": 2, "y": 0 },
  { "id": "skyline", "image": "bg/skyline.png", "parallax": 0.3,  "density": 2 },
  { "id": "street",  "image": "bg/street.png",  "parallax": 1,    "density": 2 },
  { "id": "trees",   "image": "bg/trees.png",   "parallax": 1,    "density": 2 },
  { "id": "wires",   "image": "bg/wires.png",   "parallax": 1.15, "density": 2, "front": true }
]
```
- `sky`, `clouds`, `avila`, `skyline`, `street` (outdoors) and `room` (interiors) **replace** the matching procedural layer; any other id is an **extra** layer drawn over the background, or in front of the characters with `"front": true`.
- `parallax`: 0 = fixed to the screen, 1 = moves with the street. A full-width `street` layer for the main street is 3840×216 game px = 7680×432 at density 2 (split into several layers with `x` offsets if a tool limits image size).
- Night lighting, rain and the day cycle are tinted on top automatically.

Flagship target: **Plaza Altamira** (`street`, x 2560–3840) — Plaza Francia, the whole obelisk (base ~y 94, tip ~y 0), reflecting pool and fountains, Edificio Altamira, the Metro entrance, and El Ávila with the Hotel Humboldt behind.

## Status (v4)
- **Populated:** `characters.ricardo` → `sprites/ricardo.png` (176×168 frames, density 2, anchor [80,160], 83 frames, hand grip points per frame), `portraits.ricardo` → `sprites/ricardo_portraits.png` (80 px cells), `cinema.*` → `cinema/*.png` (768×432 panels, 96 px dialogue portraits for the mayor and secretary).
- All of these are generated by `tools/art/*.py` (original raster art). To change Ricardo, edit `tools/art/ricardo.py` and run `python3 tools/art/build_ricardo.py`; panels: `python3 tools/art/cinema.py`.
- **Not yet supplied (procedural fallback in use):** enemy/NPC/boss sheets, background layers.

## Cinematic panels — `cinema.<id>`
`{ "image": "cinema/c1_caracas.png" }`. Panels are 768×432 (2× the logic resolution); the player pans/zooms inside them. Shots reference them by image path in `CINEMAS` (`src/07c_cinema.js`). Dialogue portraits are square (any size, drawn at 44 px).

## V7 supporting art (prepared, 2026-11-30)
Contract: `art/ART_SPEC_SUPPORTING_V7.md`. New manifest fields: `portraits.<who>` for any speaker (cinema / mayor calls use them before the cinema image), `characters.ricardo_exp.portrait` (portrait set used while that experimental Ricardo sheet is active), `characters.<enemy|boss|civ_role>.height` (game px; bubbles and hit effects follow the art, hitboxes unchanged). Validate with `python3 tools/pipeline/support_sheet.py --manifest <file>`; scale targets `art/scale/v7_character_scale.json`.
