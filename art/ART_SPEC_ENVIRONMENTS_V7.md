# V7 environments: preliminary engineering specification (illustrated Caracas)

**Status:** 2026-11-30, preliminary, for the artwork department. Nothing is rebuilt until artwork is approved.

**The engine already draws manifest background layers** (`backgrounds.<scene>` in `src/04b_assets.js`; procedural art is the fallback). This spec sets the contract for illustrated V7 backgrounds.

**Reference location:** **Plaza Altamira** (Altamira district, street x 2560–3840).

## 0. Approved requirement: architectural authenticity
- Named, enterable and mission-relevant Caracas locations **keep their recognisable real-world architectural identity**: silhouette, signature features, materials, proportions.
- They are drawn as **original illustrations**; real businesses are scenery only, with no copied logos or photos.
- **Centro San Ignacio** must show its distinctive **rounded twin structures**, not a generic rectangular block.
- The same principle applies to **El Alazán, Miga's, Arturo's, Metro Altamira**, the Panadería, the Mercado de Chacao, Plaza Francia (obelisk and fountains), the Ávila and every other featured establishment.
- **Generic filler buildings** between landmarks are free, but stay plausible for 1990s Caracas: Chacao / Altamira mid-rise blocks, awnings, rejas, tropical trees, cables.

## 1. Screen and units

| Item | Value |
|---|---|
| Logic resolution | 384 × 216 game px |
| Backbuffer | 768 × 432 (**density 2**): all background art is delivered at 2 px per game px |
| Full-height layer | **432 px** tall (216 game px) |
| Scale reference | Ricardo 67 game px tall; adults 46–50; doors and storefronts scaled to them (a shop door about 30–34 game px tall, about 18–24 wide) |
| Camera | horizontal only (the street scrolls in x); y is fixed. No zoom except brief cinematic punch-ins, which may enlarge any layer by about 3×, so keep line work clean |

## 2. Scenes (current engine geometry; doors and walkable bands must match)

### Exterior streets

| Scene | Width (game px) | Walkable band (feet y) | Entrances (door x) / exits |
|---|---|---|---|
| `street` (Chacao 0–1280, Av. Miranda 1280–2560, **Altamira 2560–3840**) | **3840** | **140–197** | mercado 151 · arepera 779 · tasca 1084 · gym 1582 · ropa 1813 · Centro San Ignacio 2002 · Arturo's 2181 · **Metro Altamira 3341** · **Panadería 3466** · exit to La Castellana at 3834 |
| `castellana` | **1920** | 140–197 | El Alazán 306 · Miga's 1210 · back to the street at 6 |

### Interiors (walkable band 152–206, exit door x)

| Interior | Width | Exit x |
|---|---|---|
| mercado | 576 | 24 |
| arepera | 420 | 400 |
| tasca | 420 | 24 |
| gym | 480 | 460 |
| ropa | 384 | 364 |
| arturos | 420 | 24 |
| panaderia | 384 | 30 |
| sanignacio | 640 | 24 |
| metro | 640 | 24 |
| alazan | 420 | 24 |
| migas | 384 | 24 |

- **Doors:** the visible door / entrance centre must sit at the listed x (±4 game px). Engineering can move a door coordinate if the illustration needs it, but the art and the data must agree.
- **Building base line:** façades meet the sidewalk at **y 132** (BASE). The sidewalk / plaza floor runs from about 132 to 198. The road (cars, drawn by the engine) is the bottom strip, about 198–216.
- **Interiors:** the back wall and counter end at about y 150. Shop staff stand at y 152 facing the room. The floor is 152–206.

## 3. Layers and parallax (manifest `backgrounds.<scene>`)
Each layer is `{ "id", "image", "parallax", "x", "y", "density": 2, "repeat", "front" }`. Draw order is back to front:

| id | Parallax | Content | Notes |
|---|---|---|---|
| `sky` | 0 | sky gradient, sun / moon handled by the engine | replaces the procedural sky; day version only (the engine tints night, §6) |
| `clouds` | 0.04 | optional cloud band | `repeat: true` |
| `avila` | 0.04–0.08 | El Ávila mountain range | the city's signature backdrop; can be two layers (far 0.04, near 0.08) |
| `skyline` | 0.3 | distant Caracas towers | `repeat: true` allowed |
| `street` | **1.0** | the playable façade strip: buildings, storefronts, entrances, sidewalk / plaza floor, fixed street furniture | must match doors and the walkable band; scene width × 2 px wide |
| *(extra ids)* | any | mid-ground details (a second building row, trees behind the plaza) | drawn after `street`, before characters |
| *(extra, `front: true`)* | 1.0–1.3 | **foreground occluders**: lamp posts, tree trunks, kiosk roofs, bus-stop roofs, overhanging signs | drawn **over the characters**; keep them thin and sparse; never over the walkable band for more than about 12 game px of width |

- **Sizes:**
  - A non-repeating layer must be at least `scene width × parallax` game px wide (validator check).
  - Long layers may be split into segments: several layers with the same `id` and different `x`. Recommended segment width: **1920 game px = 3840 sheet px**.
- **Interiors:** one `room` layer (parallax 1, interior width × 432), plus optional extra / front layers (counters, hanging lamps, shelves in front).
- **Animated details** (fountain water, traffic lights, metro train, neon) stay engine-drawn effects for now. Leave clean space where the existing effects run: the Plaza Francia fountain jets at x 2844–3300 and the gym sign at x 1512.

## 4. Walkable areas, collision and occlusion
- **Ground only:** the engine's ground is a flat band, so no slopes or stairs on the playable floor. Steps, planters or benches drawn on the floor must be either:
  - decorative and flat, or
  - existing **props**, which are engine objects with their own art and breakage: trash cans, crates, pots, chairs, tables, kiosk, domino tables, vending machine, barrels, cart, cones.
- **Prop positions:** the current props are at fixed x / y; the art should not paint duplicates of them. A future props sheet can restyle them (`PROPS` keys; separate spec).
- **Depth sorting:** characters and props are depth-sorted by ground y. Background art is always behind them; `front` layers are always in front. No per-pixel occlusion masks in this phase.
- **Doors** need a clear, readable threshold at the sidewalk edge (y 132–140), where Ricardo stands to enter.

## 5. Storefronts and entrances (featured locations)
Every enterable building needs:
- **Its authentic façade identity** (§0).
- **A readable, original name sign.** The engine draws gameplay labels separately; the art may include the shop name in the period style.
- **A clear door / opening at the door x.**
- **A matching interior:** colours and materials consistent with the façade.

**Signs:** in-art text in Spanish. Gameplay-relevant text (prompts, district names) stays engine-drawn.

## 6. Lighting, weather, palette
- **Light and time of day:**
  - Deliver **daytime** art lit from the same direction as the V7 characters.
  - The engine applies time of day, night tint and rain over the art (outdoors).
  - A separate night or lit-window layer is optional later (`front`/extra layer with emissive windows).
- **Palette and format:** no fixed palette, but keep the V7 painterly pixel-art look:
  - cel-style shading, limited gradients, no photo textures;
  - indexed PNG where possible.
- **File-size budget:** the standalone HTML embeds everything. Aim for **≤ 4 MB per street scene** (all layers) and ≤ 1 MB per interior.
- **Readability:**
  - Characters must read clearly in front of the `street` layer.
  - Keep a calmer value band behind the walkable area (about y 100–200). Avoid busy high-contrast patterns behind the fighters.

## 7. Plaza Altamira reference package (first environment)
- **Scope:** street x **2560–3840** (1280 game px = 2560 sheet px wide; 432 tall). Include:
  - Plaza Francia: the obelisk, the fountains / water mirror, benches, palms and the plaza floor;
  - the surrounding Altamira buildings;
  - the **Metro Altamira entrance at x 3341**;
  - **Panadería La Flor de Altamira at x 3466**;
  - the street end toward La Castellana at 3834.
- **Layers:** `sky` (shared), `avila`, `skyline`, the `street` segment, plus up to 2 `front` occluders (lamp posts, palm trunks).
- **Engine and gameplay overlays to leave clear:**
  - fountain jets 2844–3300;
  - pigeons 2880–3260 (engine sprites);
  - the domino table prop at 3180.
- **Approval flow:** lab / gameplay preview at actual scale with V7 Ricardo and CHORO_01, then the rest of Altamira, Av. Miranda, Chacao, La Castellana and the interiors.

## 8. Not in this phase
- Environmental rebuild or new locations.
- Destructible background elements.
- Vertical scrolling.
- Per-pixel occlusion or lighting.
