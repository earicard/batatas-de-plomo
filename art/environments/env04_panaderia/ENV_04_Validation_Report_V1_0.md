# ENV_04 — Panadería La Flor de Altamira | validation V1.0
Date: 2026-12-01. Candidate for HQ artistic acceptance and experimental integration.

## Authority and scope
Read full HQ dispatch V2 and ART_SPEC_ENVIRONMENTS_V7.md. Checked Preview 4 actual `buildInteriors`, `newScene`, `interactables`, `nearestInteract`, `enterScene`, `drawSkyAndBack`, and manifest draw functions. Preview 7 playable HTML/report was not available in inspected Engineering directory. Existing exterior files were not edited or bundled.

## Registration and asset checks
- Scene key `panaderia`; 384 × 216 game px; 768 × 432 RGB PNG; density 2; `room`, x0 y0, parallax 1, repeat false, front false.
- Room asset 596,215 bytes (0.596 MB decimal), within 1 MB interior target. One active image. Both manifest alternatives are identical; merge one only.
- Floor starts at sheet y292 (game y146); feet band game y152–206 / sheet y304–412; no furniture, actors or dynamic effects baked in walkable region. Counters/display cases behind the actors, end at y146. Source door reduced to game 20×38, center x30, threshold y146; SALIDA sign above. Intentional exaggerated Ricardo/door scale inherited from engine dimensions.
- Exterior entrance world x3466; interior exit x30; coffee x180 y152; panadero x250 y152 (marroncito); display x330 y152; fixed civilian x150 y190. Existing two tables (80,182 and 330,190), three chairs (60,180; 100,184; 310,188), staff and three customers remain engine-controlled. No new triggers, collision or gameplay geometry.
- Actual-resolution full camera crop matches the single master; width equals viewport so camera x0 is the sole valid position. Geometry proof is annotated separately. V7 scale composite uses actual Preview 4 embedded `ricardo_exp4` idle frame (134 px tall) and `choro_v7` idle frame (94 px tall); CHORO is comparison-only, not an added bakery NPC.

## Actual Preview 4 smoke test
Temporary in-memory Chromium harness; no shipping HTML modified. File and localhost navigation were blocked; direct document-content harness succeeded with an isolated localStorage stub. Invoked original renderer/scene/interactions functions before and after adding the one manifest room entry. Captures in previews/ and exact structured evidence in runtime_test.json.
- Exact native render vs production RGB PNG: PASS (768×432 pixel equality).
- Same scene metadata, five props, two spots, staff, eight interactable entries: PASS (before/after equal).
- Nearest interaction at x30/180/330, y152: PASS 3/3 (exit, coffee, display); exterior door lookup x3466: PASS.
- Arepera procedural background unchanged: PASS (data URL equality).
- Live `renderPlay()` with V7 Ricardo, original NPCs and furniture: rendered and visually inspected; no page errors.
- Not tested: invoking interaction callbacks to completion, entry/exit transition, reward/secret state, actual save persistence (stub), Preview 7+ regression, performance. No runtime certification beyond this test.

## Artistic limitations and decisions
Fictionalized period-inspired interior, not an independently verified historical photograph of this named bakery. Warm timber, cream/blue tile, display cases, coffee machine and bakery signage match existing exterior palette; source original generated illustration retained in source/. Exit resized/re-registered to engine rather than moving interaction; exaggerated relative size is visible. Some fine texture and tile repetition remain. Existing procedural staff/civilians/furniture visibly differ from illustrated V7 sprites; character department/Engineering to handle separately. Counter ends at y146 rather than the prior procedural case y138, within the spec's approximate wall/counter y150 allowance. No optional occlusion or night layer. No changes to ENV_01–03 or engine.

## Disposition
Asset validation and P4 rendering smoke test pass. HQ artistic acceptance and actual target-build interaction/save/performance regression pending. Do not activate a second compatibility room entry. No exterior budget increase; additional 596,215 raw PNG bytes for this interior.
