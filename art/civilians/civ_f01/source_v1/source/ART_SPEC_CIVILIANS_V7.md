# V7 civilians and friendly NPCs: engineering specification

**Status:** 2026-11-30, for the artwork department. This is engineering's definitive specification for the current engine. The engine is ready for these sheets (Preview 4 code); no civilian art has been delivered yet.

**Aim:** bring the supporting cast up to Ricardo's V7 quality with a small, reusable animation set. Civilians do not need a combat library.

**Related documents:**
- Common rules for supporting art: `art/ART_SPEC_SUPPORTING_V7.md`
- Scale targets: `art/scale/v7_character_scale.json`
- Enemy example: `art/ART_SPEC_CHORO_V7.md`
- Validator: `python3 tools/pipeline/support_sheet.py --manifest <manifest>`

## 1. Sheet format (same as CHORO_01)

| Item | Value |
|---|---|
| Cell | **176 × 128 px** |
| Density | **2** (sheet px = 2 × game px) |
| Anchor | **[80, 120]**: the point between the feet on the ground. Standing soles end on row 119. |
| Facing | right; the engine mirrors for left |
| Alpha | binary; nothing touching the cell edge |
| Delivery | one PNG per cell plus an atlas (8 columns), `animation_manifest.json` (zero-based atlas indices), `timing.json`, palette JSON, preview GIFs, validation report: the C1 package layout, which the pipeline already imports |
| Not in the art | shadow, hit flash, KO stars / Z, speech bubbles, dust (the engine draws them) |
| Seated / small props | a seated shoe-shiner, a vendor's cart or a radio may extend behind or ahead of the anchor inside the cell; the shoe-shiner's stool is part of the art |

## 2. Heights (game px, standing, feet on the anchor)

| Group | Height | Manifest key(s) |
|---|---|---|
| Adult men | 48–50 | `civ_business`, `civ_worker`, `civ_trendy`, `civ_tourist`, `civ_none`, `civ_police` |
| Adult women | 46–49 | same keys; deliver as variants (§7) |
| Older adults | 45–48 (slight stoop allowed) | `civ_viejo`, `civ_senora` |
| Gym-goers | 54–60 | `civ_gym` |
| Shopkeepers / staff | 46–50 | `civ_staff` (default), or a named sheet per shop (§5) |
| Street vendor | 46–50 (+ cart or tray art) | `civ_vendor` |
| Shoe-shiner (limpiabotas) | seated, about 34–38 tall including the stool; 48 standing | `civ_limpiabotas` (new placement; see §5) |
| Ricardo, for reference | 67 | — |

- Set `"height"` in the manifest to the standing height; speech bubbles and effects follow it.
- **Hitboxes do not change** (half-width 7 game px).
- **No minors:** the current game has no children, and the art should not add any.

## 3. What the engine does with civilians (current behaviour, `updNPC` in `src/06_entities.js`)

| State / behaviour | Engine | Animation used (fallback in brackets) |
|---|---|---|
| Strolling | walks to random points around a home spot at **22–34 px/s** (joggers 70); slow drift in depth (12 px/s) | `walk` |
| Pausing | stands 1.5–5 s, then walks on | `idle` |
| Talking | in a conversation with Ricardo (faces him), or while saying a speech bubble | **`talk`** (idle) |
| On the phone | ambient NPCs flagged `phoneIdle` (e.g. people waiting in La Castellana) | **`phone`** (idle) |
| Shop staff | fixed behind the counter or at the stall, facing the room; steps back to the spot at 40 px/s if pushed | **`work`** (idle); `walk` while stepping back |
| Frightened | after a fight or a hit nearby: runs away from Ricardo at **90 px/s** for 2 s | `flee` (walk) |
| Salsa event | dances up to 20 s | **`dance`** (idle) |
| Hit by Ricardo (civilians can be hit; no score) | `hurt` 0.4 s, then frightened | `hurt` (idle) |
| Launched (carts, earthquake, big hits) | `fall` airborne, then `down` 1.2 s, then `getup` 0.4 s, then frightened | `fall` / `down` (`ko`), `getup` (idle) |
| Knocked out (rare) | `ko` airborne, then `kod` lying **5 s** (engine stars / Z), then gets up with a "recovered" line | `ko`, `kod` (`ko`) |
| Walking a dog | the dog follows (see `ART_SPEC_DOGS_V7.md`) | `walk` / `idle` |

- **Walk speed:** a walk animation may declare `"speed": <game px/s it was drawn for>`. The engine then plays it faster or slower to match each NPC's actual speed: 22–34 strolling, 90 frightened. One walk cycle therefore serves every speed.
- Draw the walk at **28 px/s**, foot-matched: the planted foot moves back about 4.5 sheet px per 0.08 s cell, or 28 × 2 × cell duration in general.
- **Layering:** characters are depth-sorted by their ground y (anchor). Keep everything that should sort with the body inside the character's own cell (bags, trays, radio). The engine shadow sits under the anchor.

## 4. Animation sets

### Minimum reusable set (every civilian)

| Key | Cells | Timing | Loop | Notes |
|---|---|---|---|---|
| `idle` | 2–4 | 1.6–2.4 s cycle | yes | relaxed standing, subtle breathing; **feet locked** |
| `walk` | 6–8 | foot-matched at 28 px/s (`"speed": 28`) | yes | neutral, readable gait; older adults slower and shorter steps |
| `talk` | 2–4 | 0.25–0.4 s per cell | yes | hand gestures, head tilt, mouth open; feet locked |
| `flee` | 4–6 | foot-matched at 90 px/s (`"speed": 90`) | yes | frightened run: arms up, panicked face; may reuse the walk at 90 px/s until delivered |
| `hurt` | 1–2 | 0.08 s + hold | **no** | comic flinch |
| `ko` | 1–2 | 0.12 s per cell | yes | lying dazed (covers `fall`, `down`, `kod` until those exist); cartoon only |

With `idle` + `walk` + `ko` alone, the validator passes and no state falls back to procedural art. `talk`, `flee` and `hurt` are strongly recommended.

### Optional, by role

| Key | Who | Cells | Notes |
|---|---|---|---|
| `work` | shop staff, vendors, shoe-shiner | 2–6 loop | baker kneading or serving, vendor calling out, limpiabotas brushing a shoe with the radio beside him |
| `phone` | trendy / business ambient NPCs | 2–3 loop | on a 1990s handheld or brick phone |
| `dance` | anyone near the salsa event | 4 loop | simple salsa step |
| `getup` | anyone | 2 (0.4 s, no loop) | — |
| `scared` | — | — | not needed: `scared` uses `flee` |

**Not used by civilians now** (do not draw): attacks, windup, strike, recover, ouch, surrender, dizzy, jump, run (other than `flee`), weapon handling.

## 5. Placement, shopkeepers and special characters
- **Shop staff** stand at y 152 (just in front of the back wall / counter) in interiors and face the room. A shop can use its own sheet through the NPC's `sheet` field (e.g. `sheet: 'civ_panadero'` for the bakery). Without one, staff use `civ_<look>`: `civ_staff`, `civ_senora`, `civ_viejo`, `civ_vendor`, `civ_gym`, `civ_trendy`.

| Requested character | Key | Placement | Status |
|---|---|---|---|
| Bakery workers | `civ_panadero` / `civ_panadera` | Panadería La Flor de Altamira | the art can be used as soon as it is assigned with `sheet` (one data line) |
| Street vendors | `civ_vendor` | market stalls, street kiosk, random vendor event | — |
| Shoe-shiner with portable radio | `civ_limpiabotas` | street, seated | **new placement**: engineering adds one data line once the art exists; no new mechanics |

- **Conversation:** NPCs with dialogue (mission givers, Q&A characters) use `talk` while speaking and `idle` otherwise. Portraits are optional: `portraits.<npcId>`, 80×80, `neutral` plus one or two expressions.

## 6. Palette
- One palette per character sheet, **≤ 48 colours**, binary alpha, no dithering, V7 rendering style: cel shading, dark outlines, Ricardo's light direction.
- **Shared ramps:** denim, leather and common skin tones can share ramps with `v7_palette_v1` / the choro palette.
- **Clothing:** early-1990s Caracas everyday clothing. Readable silhouettes at 46–50 px. Avoid high-frequency patterns that shimmer when mirrored or scaled.
- **Content:** no real brand logos, as with storefronts.

## 7. Clothing and character variations
- **Variants:** a sheet can list `"variants": ["civ_senora_b_v7", "civ_senora_c_v7"]` (other sheet keys with the same cells and timing). Each spawned NPC picks one by id, so a crowd isn't identical.
- **Suggested first variants:**
  - 2–3 adult men
  - 2–3 adult women
  - 1 older man, 1 older woman
  - 1 worker
  - 1 business person
- **Same body, new colours:** recolour-only variants are fine. Deliver the full cell set per variant; the engine doesn't recolour at runtime.

## 8. Generation and fallback rules
- **Generation switch:** an experimental V7 civilian sheet is named `<key>_v7` (e.g. `civ_senora_v7`). It is used only while V7 art is active; F2 shows the old look. A character never mixes generations: every state uses its own V7 cells or a related V7 animation through the fallback chain.

| Requested animation | Falls back to |
|---|---|
| `talk` | `idle` |
| `phone` | `idle` |
| `work` | `idle` |
| `dance` | `idle` |
| `flee` | `walk` |
| `scared` | `flee`, then `walk` |
| `hurt` | `idle` |
| `fall` | `ko` |
| `down` | `ko` |
| `kod` | `ko` |
| `getup` | `idle` |

## 9. Suggested delivery order
1. **V1 street crowd:** 4 sheets (adult man, adult woman, older man, older woman) with `idle`, `walk`, `talk`, `flee`, `hurt`, `ko`.
2. **V2 shop staff:** panadero / panadera, arepera señora, vendor, each with `work`.
3. **V3 special characters:** limpiabotas with radio (seated `work`), police officer, gym-goer, tourist; then variants.
