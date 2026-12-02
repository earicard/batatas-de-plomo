# DOG_BATCH_A — engineering evaluation (Preview 10 / 10.1, 2026-12-01)

Packages, kept byte-for-byte under `art/dogs/dog_batch_a_v1/` (SHA-256 verified against the HQ `SHA256SUMS.txt` / `batch_index.json`):

- `DOG_01_CARAMEL_V7_v0_1_CANDIDATE` gives engine key **`dog_v7`**.
- `DOG_02_BLACK_WHITE_V7_v0_1_CANDIDATE` gives engine key **`dog_b_v7`**.

The original `manifest.json` files are untouched. `engine_intake.json` next to each PNG is only the wrapper that `preview.py --npc dog=… / dog_b=…` reads.

**Concept IDs vs engine keys:**
- The candidates are new provisional identities. They are not the board's DOG_01–DOG_04.
- Engine keys stay neutral (`dog_v7`, `dog_b_v7`, later `dog_c_v7` …).
- The concept ID lives in the package name only.
- When the board dogs arrive (Perrita with red collar, Peludo, Manchado), each gets its own new key. Nothing is overwritten.

## Result: PASS. Both coats approved by HQ for experimental use (2026-12-01)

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

## Ambient resting dogs: ACTIVE in Preview 10.1 (experimental)

HQ approved both coats for experimental use on 2026-12-01. In Preview 10.1 the five placements are drawn from data:
- data: `art/dogs/dog_batch_a_v1/ambient_resting_dogs_v1.json`, merged with `preview.py --ambient`;
- engine: manifest `dogs` → `restDogList` / `drawRestDog` in `src/07_game.js`.

Each dog plays `rest` (falling back to `stand`, then `idle`) and is depth-sorted with the actors. Each has the normal contact shadow. A dog has no entity, AI, hitbox, sound or interaction.

Keys ending in `_v7` are drawn only while V7 art is active. With V4 art (F2), or with a missing sheet, that placement is simply skipped. Production has no `dogs` data, so nothing changes there.

| # | Scene | x, y | Coat | Where | Clearance (door / prop / interaction spot) |
|---|---|---|---|---|---|
| 1 | street | 470, 150 | dog_v7 | Chacao, beside the domino table | 309 / 60 / 523 |
| 2 | street | **2368**, 152 | dog_b_v7 | Av. Miranda, beside the kiosk | 187 / 42 / 44 |
| 3 | street | **3010**, 150 | dog_v7 | Plaza Altamira, between the planter and the fountain | 331 / 60 / 60 |
| 4 | street | 3540, 150 | dog_b_v7 | outside Panadería La Flor | 74 / 60 / 470 |
| 5 | castellana | 900, 150 | dog_v7 | La Castellana sidewalk | 310 / 140 / — |

**Testing moved two dogs.** Dogs 2 and 3 as first proposed (x 2345 and 3050) sat 21 px and 20 px from interaction spots: the "Leer valla" billboard (2324) and "Mirarse en la fuente" (3070). That is right where Ricardo stands to use them. Dog 2 moved to 2368 and dog 3 to 3010. The rule is now at least 40 px from doors and interaction spots, 25 px from props and 60 px from scene exits.

Verified by `test/v7_p10_1.py`, 84/84 on both P10.1 builds:
- **Each dog:**
  - drawn from its coat with `rest`, inside the walk band;
  - the clearances above;
  - the interaction list near it is identical with and without the dog;
  - Ricardo walks straight through its spot without being blocked;
  - the depth key sits between Ricardo behind and Ricardo in front.
- **Draw order:** Ricardo in front of a dog is drawn after it, and Ricardo behind it is drawn before it.
- **Night:** the dogs are tinted at night (NIGHT-001 suite 214/214 on P10.1).
- **Entrances:** the bakery entrance next to dog 4 and the El Alazán entrance in La Castellana are both entered by walking.
- **Unchanged:** the owner-follow dog, hp = Infinity, and no console errors.
- **Fallback:** V4 art gives no resting dogs; a missing sheet skips only those placements.

## Open items for art

- Walk shoulder dip in cells 3–4.
- Recover the approved board and compare identities.
- Next batch: collared Perrita and Peludo, then the Manchado. New keys for each; existing files are not replaced.
