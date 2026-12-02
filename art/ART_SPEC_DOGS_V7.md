# V7 street dogs ("perros callejeros"): preliminary engineering specification

**Status:** 2026-11-30, preliminary; updated 2026-12-01 (Preview 10: distance-driven gait, `support_sheet.py` validates dog sheets, first candidates `dog_v7` / `dog_b_v7` evaluated in `art/dogs/DOG_BATCH_A_ENGINEERING_EVALUATION.md`). Ambient art only: no animal AI and no new gameplay mechanics.

**Engine:** ready (`drawDogSheet` in `src/04b_assets.js`). Without a sheet, the old procedural dog is drawn.

## Where dogs are used today
- **Current use:** dogs exist only as **companions on a leash**. A señora strolling on Av. Miranda is generated with a dog that follows a short distance ahead of her (`e.dog`, follow position `e.dogX`).
- **No AI:** the dog has no behaviour of its own. It mirrors its owner: walking while she walks, standing while she pauses.
- **Resting dogs (Preview 10.1, experimental):** loose dogs use the same sheet at fixed positions given as data. Manifest:
  `"dogs": [{"scene", "x", "y", "dir", "key"}]`. Each plays `rest`, falling back to `stand`, then `idle`. It is depth-sorted, has a contact shadow, and has no AI, hitbox, sound or interaction. It is skipped when the sheet is missing or V4 art is active.
  - Placement rules: at least 40 px from doors and interaction spots, at least 25 px from props, at least 60 px from exits, and inside the walk band.
  - Current placements: `art/dogs/dog_batch_a_v1/ambient_resting_dogs_v1.json`.
  - A sheet without `rest` still works, but a standing dog that never moves looks odd: deliver `rest`.
- **Validator:** `python3 tools/pipeline/support_sheet.py --manifest <manifest>` checks dog sheets: cell grid, binary alpha, edge contact, ≤ 24 colours, stand / walk / rest, head top 18–22 game px, walk `speed`, variants.

## Sheet format

| Item | Value |
|---|---|
| Cell | **112 × 72 px** |
| Density | **2** |
| Anchor | **[56, 64]**: the ground point under the middle of the body. Paws end on row 63. |
| Facing | right (head toward the right edge); the engine mirrors for left |
| Alpha | binary, nothing touching the edge, no shadow (the engine draws it) |
| Keys | `dog` (live) / `dog_v7` (experimental, used only while V7 art is active) |
| Variants | `"variants": ["dog_b_v7", "dog_c_v7"]` (other sheet keys, same cells and timing). Each dog picks one by its owner's id |

## Size (game px)
Ordinary mixed-breed Caracas street dogs (cacri), medium build:

| Measurement | Game px |
|---|---|
| Height at the shoulder | **14–17** |
| Head top | 18–22 |
| Body length, nose to tail base | **26–32** |
| Ricardo, for reference | 67 |
| An adult | 46–50 |

## Animations (minimum)

| Key | Cells | Timing | Loop | Used when |
|---|---|---|---|---|
| `stand` | 2–3 | 0.4–0.6 s per cell | yes | the owner is stopped: breathing, tail wag, ear twitch |
| `walk` | 4–6 | foot-matched at **28 px/s**; declare `"speed": 28` | yes | the owner is walking. Since Preview 10 a walk with `speed` is played by the distance the dog walked (`dogOdo / speed`), so it stays foot-matched at any owner speed (22–34 px/s) and never strides in place |
| `rest` | 1–2 | 1.0 s per cell | yes | the owner has stood still for more than 4 s: lying down, head on paws |

**Fallback:** `walk` and `rest` fall back to `stand`, then `idle`.

**Optional for later** (not used yet):
- `sniff`
- `scratch`
- `bark`, as a 2-cell gag; it would need a trigger, which is not planned

## Palette and style
- **Palette:** ≤ 24 colours per dog, binary alpha, V7 style (cel shading, dark outline, same light).
- **Look:** friendly, slightly scruffy everyday mutts: tan / caramel, black-and-white, brindle, short coat. They look **healthy and cared for**; nothing distressing, and no mange or injuries.
- **Variants:** 3 coat variants with the same cells is enough.

## Behaviour rules (engine)
- **No combat:** dogs are never hit, have no hitbox and never block movement.
- **Layering:** a dog is drawn with its owner (same depth sort), slightly ahead of her.
- **No new mechanics** in this phase.
