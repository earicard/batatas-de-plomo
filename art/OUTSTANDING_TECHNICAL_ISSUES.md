# Outstanding technical issues and dependencies: after Preview 12 (2026-12-02)

Kept in the repository from Preview 12 on; earlier copies existed only in the exports.
Reconciled against HQ Sync V5.5: dog coat approvals, delivered vs integrated vehicle art, and Preview 11/12 closures.

## Closed since the previous list
- **Preview 11:** B1 Jab Rev2, B2 Cross Rev2, ENV_06 Arepera (V1.1 active, V1.0 archived), ENV_04 bakery door V1.1.
- **Preview 12:**
  - B3 Front Kick Rev2;
  - CIV_M02 El Pavito V1 (`civ_trendy_v7`);
  - illustrated sedan (4 paints), jeep (2), por puesto (2, own left-facing lettering), which also closes the mirrored-"POR PUESTO" item for illustrated buses.
- **Dog coats:**
  - `dog_v7` and `dog_b_v7` are **approved for experimental use** (HQ, after P10.1);
  - the five resting dogs have been active in preview builds since P10.1;
  - earlier lists still said "awaiting approval", which is now corrected.
- **Harness:** exit codes, version-aware expectations, dead mission/run checks and the J J J / door / mayor-call test defects (`test/README_REGRESSION.md`).

## Art: status of delivered and integrated work
| Area | Delivered to engineering | In the runtime (preview builds) | Open |
|---|---|---|---|
| Ricardo V7 | idle A1 Rev2, relaxed, walk, run, jump/land, A3 transitions, jab Rev2, cross Rev2, slap, uppercut, roundhouse, jump kick, kick Rev2, portraits | all of these | **Not delivered:** specials (lipazo, pechazo, barrigazo, batatazo, terremoto, volumen, nacional, mandarria), weapon swing (provisional V7 substitutes from archived `crossv1` / `kickv1`), victory, reactions. **Art notes:** local stretching on the Rev2 fist arms; the kick boot edge spans 19.5–34.5 px. |
| Civilians | CIV_M01 El Señor, CIV_F01 La Señora, NPC_01 El Panadero, CIV_M02 El Pavito | all four | **Partials, not integration-ready (excluded by HQ):** El Abuelito, La Abuelita, vendor, limpiabotas, older street workers. **Open on delivered art:** Panadero gait planting and flee expression; Pavito walk foot-slide audit. |
| Dogs | Batch A `dog_v7`, `dog_b_v7`; Batch B Rev2 review `dog_c/d/e_v7` | Batch A: owner-follow dog plus 5 resting dogs | Batch B passes the official validator. Its runtime needs an HQ decision on coat mapping or placements (data only). Walk foot-contact review from the department. |
| Vehicles | VEH_01 sedan, VEH_02 jeep, VEH_03 por puesto (V1.0) | all three, regular traffic and detour carts | **Not delivered:** motorcycle, bicycle, taxi / utility variants. **Not authorised:** `parked` entries (the four baked parked motos remain hidden under the district art). |
| Environments | ENV_01–03 streets (compat strips + native evaluation), ENV_04 bakery V1.1, ENV_05 gym, ENV_06 Arepera V1.1 | all | **Not delivered:** further interiors and night street art. **Not designed:** district seams at x 1280 / 2560. |
| Screen-gag (¡Contra la pantalla!) | V2 review splats (5) | **none** (feature not implemented) | Faithful coat illustrations and `slide` / `dizzy` cells (department). Engineering contract for the overlay is still to be written once HQ authorises the feature. |

## Engineering decisions pending (HQ / creative director)
1. **Procedural NPC / prop scale.** Evaluation done; recommendation 1.35×, illustrated scenes only (`art/scale/PROCEDURAL_SCALE_EVALUATION_P12.md`). Not active.
2. **Readability fixes R1–R12** (`art/ricardo/wip/READABILITY_REVIEW_P11.md`). Presentation-only changes, awaiting scope approval. The largest are the doubled location labels, the mobile touch overlay, and the achievement toast over the walk band.
3. **Batch B dog activation.** Coat mapping or placements.
4. **Motorcycle / bicycle ambient traffic.** Off (no art, not authorised).
5. **Native parallax as default.** Blocked on mobile (about 35–45 fps at 4× throttle in some districts).
6. **Production publication.** Frozen. The production artifact still has the pre-NIGHT-001 order and V4 Ricardo.

## Known limitations
- **Procedural por puesto** (only when the sheet is missing): the lettering is mirrored when driving left.
- **Power outage:** traffic beams and lamp cells are suppressed (existing behaviour).
- **NIGHT-001 layered path:** about −7 fps under 4× mobile throttle where procedural lights are on screen.
- **Interaction priority:** a loose pickup beside a door takes the E key (R12).
- **Mayor call timing:** the call fires 5.2 s after a mission, retried while busy. Tests now wait for it; players may see it interrupt an action (by design).
- **Test harness:** run heavy suites at most 3 at a time (`test/run_regression.py`). Grouped flakes (cinematic shot order under load, mission timing under load) pass in isolation and are reported as FLAKY, not hidden.
- **Two-page chain comparisons** (`v7_p11`, `v7_p12`): these are load-sensitive when grouped, because input lands a frame later on one page. They pass in isolation (P12_final). Isolation is the authoritative signal for them.
- **Evidence folders:** suites write screenshots into fixed per-preview folders (`art/ricardo/wip/v7_pN_screens`). A run on a newer build overwrites older previews' evidence; the P12 run did this, and the evidence was restored from `d025f4a`. **To do:** write evidence under the runner's `--out` folder. Until then, restore older folders after a full run and commit only the current preview's evidence.
