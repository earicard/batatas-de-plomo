# DOG_BATCH_A — engineering evaluation (Preview 10, 2026-12-01)

Packages, kept byte-for-byte under `art/dogs/dog_batch_a_v1/` (SHA-256 verified against the HQ `SHA256SUMS.txt` / `batch_index.json`):

- `DOG_01_CARAMEL_V7_v0_1_CANDIDATE` gives engine key **`dog_v7`**.
- `DOG_02_BLACK_WHITE_V7_v0_1_CANDIDATE` gives engine key **`dog_b_v7`**.

The original `manifest.json` files are untouched. `engine_intake.json` next to each PNG is only the wrapper that `preview.py --npc dog=… / dog_b=…` reads.

**Concept IDs vs engine keys:**
- The candidates are new provisional identities. They are not the board's DOG_01–DOG_04.
- Engine keys stay neutral (`dog_v7`, `dog_b_v7`, later `dog_c_v7` …).
- The concept ID lives in the package name only.
- When the board dogs arrive (Perrita with red collar, Peludo, Manchado), each gets its own new key. Nothing is overwritten.

## Result: PASS (experimental, Preview 10 only)

| Check | Result |
|---|---|
| Official validator (`support_sheet.py`, now dog-aware) | 0 errors. Cells 112×72, density 2, anchor [56,64], binary alpha, no edge contact, 24 colours each, stand / walk / rest present, walk declares `speed` 28. |
| Scale (game px) | Head top: stand 20.5–21.5, walk 18.5–20.0 (spec 18–22). Next to a 49-px adult and Ricardo at 67 px, it reads as a medium cacri. HQ's note stands: a few walk cells dip the shoulder below 14 px. This is cosmetic and goes to art review. |
| Owner-follow | The dog-walker señora on Av. Miranda (x 2000) is unchanged and is still the only dog. Stopped → `stand`. Still for more than 4 s → `rest`. Walking → `walk`. The dog keeps its place about 6–14 px ahead of her. |
| **Gait (global-time issue)** | **Fixed in the engine.** A `walk` that declares `speed` is now played by the distance the dog actually walked (`dogOdo / speed`), not by the clock. The cells are foot-matched at any owner speed (22–34 px/s) and do not stride when nothing moves. Test: anim time equals `dogOdo / 28` (deviation 0.000 s). Sheets without `speed` keep the old clock behaviour. |
| Variant identity | Chosen by the owner's id: even ids get `dog_v7`, odd ids get `dog_b_v7`. It is stable for the dog's whole life (tested ids 10 and 11). |
| Mirroring | Follows the owner's facing (transform +1 / −1 tested). The art faces right. |
| Depth | Drawn inside the owner's draw slot (y + 4). It sorts with her and never covers Ricardo wrongly. |
| Night / rain / outage | The dog is in the tinted foreground layer (NIGHT-001): mean brightness 101 → 65 at night. Still drawn in rain and outage. NIGHT-001 suite 214/214 on Preview 10. |
| Fallback | Without the dog sheets the procedural dog is drawn again, with no errors. |
| Combat | None. The dog is not an entity: no hitbox, no damage, no blocking. |
| Production | Untouched. The keys are used only while V7 art is active (`dog_v7` path). |

Screens: `art/ricardo/wip/v7_p10_screens/*_dog_*.png`. Test: `test/v7_p10.py` (both P10 builds).

## Proposal: fixed ambient resting dogs (NOT active)

This is data to switch on after HQ approves the coats. It needs one small engine hook (about 10 lines): a manifest `dogs` list drawn like `parked` vehicles. Each entry is depth-sorted, plays `rest` (with `stand` as fallback), has no AI, no hitbox and no sound, and is skipped when the sheet is missing. Placements keep clear of the 7 street doors (±30 px), breakable props (±25 px), the kiosk counters and mission spawn points.

```json
"dogs": [
  { "scene": "street",     "x": 470,  "y": 150, "dir": -1, "key": "dog_v7",   "note": "Chacao, beside the domino table" },
  { "scene": "street",     "x": 2345, "y": 152, "dir": -1, "key": "dog_b_v7", "note": "Av. Miranda, in the kiosk's shade" },
  { "scene": "street",     "x": 3050, "y": 150, "dir": 1,  "key": "dog_v7",   "note": "Plaza Altamira, between the planters" },
  { "scene": "street",     "x": 3540, "y": 150, "dir": -1, "key": "dog_b_v7", "note": "outside Panadería La Flor (door 3466 + 74)" },
  { "scene": "castellana", "x": 900,  "y": 150, "dir": 1,  "key": "dog_v7",   "note": "La Castellana sidewalk between the planters" }
]
```

There are at most 5 dogs, and never two on one screen (they are 300 px or more apart). Before enabling:
- run NIGHT-001;
- run test/v7_p10.py extended with these placements (visibility, depth against actors walking past, door and prop clearance);
- check the fps on mobile.

## Open items for art

- Walk shoulder dip in cells 3–4.
- Recover the approved board and compare identities.
- Next batch: collared Perrita and Peludo, then the Manchado. New keys for each; existing files are not replaced.
