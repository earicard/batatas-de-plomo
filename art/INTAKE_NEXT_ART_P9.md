# Intake readiness for the incoming artwork (prepared in Preview 9)

Every package below drops into the existing pipeline **as data**. No engine change is expected. Each one gets its own commit and a new numbered preview; earlier releases are never overwritten.

## Ricardo jab / cross / front-kick revisions (B1/B2/B3 Rev 2)
- **Where the cells go:**
  - Replace the cells in `art/ricardo/wip/v7_play/`: `ricardo_punch_NN.png` (jab), `ricardo_cross_NN.png`, `ricardo_kick_NN.png`.
  - Move the current cells to `v7_play/_superseded_b123_rev1/` first, the same way A1 Rev 1 was retired.
- **Timing:**
  - Put the package's `sequence` and `syncWeights` (seconds; their sum must equal the ATK duration: jab 0.20, cross 0.24, kick 0.32) into **every** `v7_play/timing*.json`.
  - Add any hand points to `hands.json`.
- **Must stay unchanged:** ATK timing, damage and reach (`src/06_entities.js`).
- **Contact targets** (game px above the ground, measured against the real CHORO_01): jab 38–42, cross 34–39 (ideally 36–38), front kick 23–30.
- **Continuity check:** the first and last displayed cells should be pixel-identical (or nearly) to A1 Rev 2 `idle_01`. That pose is shared by the slap, uppercut and roundhouse recovery and by the A3 transitions; the uppercut and roundhouse already use `idle_01`.
- **Validation:**
  - `test/v7_p5.py` with `P_BUILD=<new preview>`: the contact pose must cover the whole damage window, both facings, the J J J and K K combos.
  - `test/v7_p6.py`, the uppercut part: recovery into `idle_01`.
  - Silhouette check vs `idle_01`: the same script as the Preview 5 review.

## El Pavito (CIV_M02)
- **Sheet key:** the civilian sheet key follows the procedural role. Engine roles: business, jogger, senora, viejo, worker, trendy, tourist, none, gym.
- **Likely role:** El Pavito (young, flashy, sunglasses) matches `trendy`. That means the manifest key `civ_trendy`, which becomes `characters.civ_trendy_v7`, with `"bind": {"fem": false, "old": false, "named": false}` so women and story NPCs of that role keep their look.
- **Different identity:** if HQ intends a different role, only the key changes.
- **Import:**
  - Wrap the package manifest the same way as `art/civilians/civ_m01/wip/animation_manifest.json`.
  - Build with `--npc civ_trendy=art/civilians/civ_m02/wip/animation_manifest.json`.
  - Validate with `tools/pipeline/support_sheet.py`, then run `test/v7_p7.py`-style state checks (all six states, both facings).

## El Panadero (NPC_01)
- **Binding:** the bakery's panadero is a named NPC (`npcId: 'panadero'`, staff at x 250, y 152). The new manifest field **`npcSheets`** (Preview 9) binds a named NPC to its own sheet with no code.
  - In the package manifest entry, add `"npcIds": ["panadero"]`.
  - `preview.py --npc civ_panadero=<manifest>` then writes `characters.civ_panadero_v7` plus `npcSheets.panadero = "civ_panadero"`. Tested in `test/v7_p9.py` with a stand-in sheet.
- **States:**
  - `idle` and `talk` are required.
  - `work` is what a fixed shop staff member shows while idle (it falls back to idle when missing).
  - hurt / flee / ko for being hit, as for every civilian.
- **Scale:** draw him at the V7 civilian scale (standing height 46–50 game px). The illustrated counter is about 33 px tall at the back-wall baseline (y 146).

## Arepera interior (ENV_06)
- **Scene:** `arepera`, room width 420 (camera 0–36), feet band y 152–206.
- **Engine actors and props (keep clear):**
  - Carmen (named, x 130), staff at x 70, customers.
  - The arepera's tables and chairs as engine props.
- **Integration:** a `backgrounds.arepera` `room` layer, exactly like ENV_04 / ENV_05: merge only that entry. Add `"signage": true` when the art shows the shop sign, so the location tag becomes compact.
- **Carmen:** she stays procedural until her own sheet exists. She is excluded from La Señora's art (`named: false`).

## Native parallax (if HQ switches)
- The release manifest swap is `--bg art/environments/native_p7/manifest_native_regions.json` in place of the three compat strips. Measurements are in `art/ricardo/wip/v7_p9_REVIEW.md`.
