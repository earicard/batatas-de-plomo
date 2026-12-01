# ENV_01 Plaza Altamira — Production V1.0 validation report
Date: 2026-12-01

**Status: PASS — static asset checks and Preview 4 background-render smoke test. Preview 5 release acceptance pending.**

## Delivered
Five separable 432 px high PNG layers; density 2; exact Altamira street sheet 2560 × 432; native manifest fragment, district-only compatibility PNG and manifest, gameplay composite, five native-resolution character scale crops and geometry proof. This is the first production candidate, not another concept. Approved source artworks remain unchanged.

| Layer | Pixels | Parallax | Bytes |
|---|---:|---:|---:|
| sky | 768 × 432 | 0 | 2,183 |
| clouds | 1280 × 432 | 0.04 | 49,048 |
| avila | 1536 × 432 | 0.08 | 700,184 |
| skyline | 2880 × 432 | 0.3 | 567,674 |
| street | 2560 × 432 | 1 | 2,157,215 |

Active separated art: **3,476,304 bytes**, below 4,000,000 bytes. Compatibility art alone: 2,056,278 bytes. Do not embed both alternatives. ZIP includes review assets and both alternatives, so its size is not the game art budget.

## Geometry
The mapping uses the supplied world-coordinate control points and density 2. World X2560–3840; baseline Y132 (sheet Y264); walkable feet Y140–197 (sheet 280–394); road begins Y198 (sheet Y396). Door and fountain artwork warped to control points; visual center is approximate within the illustrated opening. No game data changed.

| Anchor | World X | Local sheet X |
|---|---:|---:|
| fountain left | 2840 | 560 |
| obelisk center | 3070 | 1020 |
| fountain right | 3300 | 1480 |
| metro art origin | 3318 | 1516 |
| metro entrance | 3341 | 1562 |
| bakery entrance | 3466 | 1812 |
| la castellana exit | 3834 | 2548 |

Native 768 × 432 crops show actual embedded Ricardo idle (134 sheet px tall = 67 game px) and CHORO_01 idle (94 sheet px tall = 47 game px, within fighting stance target). Sprites are used only in review images. No characters or destructible props are baked into art. No permanent pigeons or traffic. Water basin and live jets align in the actual background-render test. Preserved La Castellana directional sign at existing world X3762–3838. No optional foreground occluder layer: intentionally omitted for readability and to minimize integration scope.

## Browser smoke test — performed
Opened a temporary in-memory instrumented copy of Preview 4 in headless Chromium, using its existing drawSkyAndBack/drawLayer functions and embedded asset loader. Tested both manifest alternatives; no production game file was changed.
- 384 × 216 logic, 768 × 432 render; street width 3840; feet band 140–197; door positions 3341 and 3466 confirmed from initialized scene.
- Compatibility manifest: loaded PNG; Altamira camera changed; uncovered camera X1000 pixel-identical to baseline; left 320 sheet pixels at camera X2400 pixel-identical to baseline.
- All five separated layers loaded; no browser page errors during the test.
- Actual engine-rendered background captures in previews/ show fountain jets over the new basin.
- These are background-render smoke tests, not full gameplay tests. Preview 5 HTML was not retrieved from the Library. Night/rain, doors, actual gameplay/collision/traffic, character interactions and complete navigation need Engineering regression testing.

## Integration decision / limitation
Preview 4 drawLayersById('street','street') returns true whenever a loaded street layer exists, even when the layer is offscreen. This suppresses procedural rendering across the entire 3840 px street. Installing manifest.json alone would leave uncovered regions without their procedural foreground. To ship the first district without engine modifications, use **manifest_preview_compat.json** and only env01_flat_compat.png. Its extra layer is drawn over the existing procedural street in X2560–3840 and before live fountain effects/entities/traffic; it preserves the uncovered districts, but depth is flattened (no independent parallax). Use the five-layer manifest only when Engineering has confirmed region-aware fallback in the target build. The separate PNGs are already available, so later integration does not require repainting.

## Artistic review / known limitations
Retains the approved Plaza Altamira composition, obelisk, fountain, El Ávila, modernist apartment blocks, tropical planting, Metro and bakery signage. La Flor de Altamira's 1993 facade was not independently verified; the illustrated bakery is a period-inspired interpretation, not an exact historic reconstruction. Minor mirrored filler and compositing seams remain, especially at district ends and the narrow Metro spacer. Secondary non-enterable Caracas Palace/café signage from procedural art is not recreated in this first delivery. The 1993 architecture authenticity addendum remains mandatory for future named/enterable locations, including Centro San Ignacio's rounded twin structures. No changes to gameplay geography.

## Next action
Engineering: merge the compatibility manifest fragment (or the separated fragment only after validating partial-region fallback), embed the referenced PNGs, then test all camera positions, district transition, Metro/bakery entry/exit, La Castellana exit, fountain/pigeons/domino table/traffic, day/night/rain, and character readability in Preview 5 successor. HQ: approve candidate artwork for next playable build.
