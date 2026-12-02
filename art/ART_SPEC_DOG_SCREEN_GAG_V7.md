# ART_SPEC_DOG_SCREEN_GAG_V7 — "¡Contra la pantalla!" dog art (preparation only)

Status: **ART INTAKE CONTRACT v0.1 — 2026-12-01.** This is artwork preparation only.
- The feature is NOT implemented and NOT active.
- No runtime reads this art yet.
- Dog collision, behaviour, hitboxes and combat are unchanged: dogs stay ambient.
- The display-only screen-space animation and its safe recovery are a later, separate engineering task that needs HQ authorisation.

## The gag (for the artists)
A street dog comically "hits the arcade glass":
1. a frontal, foreshortened surprised face, wide eyes, floppy ears, paws splayed;
2. the nose and paw pads flatten against the glass;
3. optionally, a dizzy-but-unhurt recovery.

The dog always ends normal and happy. It is cartoon elastic slapstick only: no wounds, blood, broken bones, tears of pain or lasting injury.

## Per dog identity
Make one set per approved coat. Keep the coat, markings and collar identical to its ambient sheet.

| Pose | Cells | Content |
|---|---|---|
| `splat` | 1–2 | Full frontal impact: face and paws flattened against the glass, eyes wide. The pads and nose read as flat pink/dark shapes. |
| `slide` (optional) | 2 | The dog slowly peels or slides down the glass, still flattened. |
| `dizzy` (optional) | 2 | Unhurt recovery: eyes spiralling or crossed, goofy grin, tongue out. No stars: the engine adds those. |

## Format
- **Transparent isolated PNG master** at any resolution (≥ 512 px tall).
- **Gameplay-size cells:**
  - **256 × 224 sheet px at density 2**, which is 128 × 112 logical px, a bit over half the 216-px screen height. This is the proposed default; final overlay size is set by the later engineering contract.
  - One row per pose, left to right.
  - Anchor = the cell centre [128, 112].
- Binary alpha, nearest-neighbour clean, V7 cel style, **≤ 32 colours** (the coat palette plus pads, tongue and eye whites).
- Bake **nothing else** into the cells: no glass, cracks, smudge, text, stars, shadow, motion lines or background.
- Also deliver a nearest-neighbour preview of the cells at 1× and 4×.
- The 112 × 72 ambient sheets and their manifests stay unchanged. This is a separate package.

## Package
`Characters/Dogs/DOG_SCREEN_GAG_ART_V1/<CONCEPT_ID>/`:
- `gag_<engine key>.png`, e.g. `gag_dog_v7.png`;
- `master_<engine key>.png`;
- `manifest_fragment.json`, using the shape below;
- `preview_1x.png` and `preview_4x.png`;
- `NOTES.md`.

```json
{ "screenGag": { "gag_dog_v7": { "image": "gag_dog_v7.png", "frameW": 256, "frameH": 224, "density": 2, "anchor": [128, 112],
  "dog": "dog_v7", "anims": { "splat": { "frames": [0, 1] }, "slide": { "frames": [2, 3] }, "dizzy": { "frames": [4, 5] } } } } }
```

**Validation (since Preview 12):** `python3 tools/pipeline/support_sheet.py --manifest <manifest_fragment.json>` understands `screenGag`. It checks:
- the cell grid (256×224 default, density 2) and the anchor at the cell centre;
- the `gag_<dog key>` naming and the required `dog` link;
- binary alpha and ≤ 32 colours;
- that `splat` is present (`slide` / `dizzy` optional), frame indices and edge clearance.

It always notes that the art is validated as artwork only. The V2 review set (5 splats: caramel, black-white, Perrita, Peludo, Manchado) passes with 0 errors (Preview 12 report).

Engineering will not wire any of this into gameplay until the feature is authorised.
