# Claude integration instructions — ENV_01 Plaza Altamira / Preview 6

**Handoff V1.1 — documentation-only revision of production artwork V1.0.**

## Objective
Integrate only ENV_01 into the next playable build. Preserve Preview 5 Caracas Viva, its existing animations, mechanics, missions, saves, collision, camera and other districts. Do not regenerate art or import character art from the review images. Save a new versioned Preview 6 build; retain Preview 5 unchanged.

## Recommended release path: district-only compatibility
1. Inspect the actual Preview 5 manifest, ASSET_DATA loader and background drawing order. Confirm the Preview 4 extra-layer convention still applies; do not assume it. Verify that `env01_altamira` is not already present. If already integrated, compare file hashes and avoid duplicating it.
2. Copy `backgrounds/env01_flat_compat.png` to the matching asset path and embed its bytes under the exact manifest image key using the current asset pipeline. Merge the single entry from `manifest_preview_compat.json` into `backgrounds.street`; retain every unrelated entry. Do not replace the whole manifest. Ensure the new layer draws after the procedural static street and before dynamic effects and entities, without globally suppressing fallback. Use the supplied `id: env01_altamira`, x: 2560, y: 0, density: 2, parallax: 1, repeat: false, front: false, if confirmed compatible by the target renderer.
3. Do not embed the five independent layer files alongside the compatibility image. Only one alternative is active. The compatibility image flattens parallax; no engine rewrite is needed if the Preview 4 convention persists.
4. Keep all engine-controlled fountain jets/ripples, pigeons, domino table, props, traffic, interaction markers, lighting and weather. No new doors, collision, triggers or geography.

## Optional full separated parallax
Only if the current renderer demonstrably supports district-aware fallback and shared distant layer behavior, use the five PNGs and `manifest.json` instead. Verify that out-of-district procedural backgrounds remain intact at every camera position. Do not blindly import its `street` id in a renderer with scene-wide fallback suppression. If that condition fails, ship the compatibility path; defer parallax changes to Engineering approval.

## Acceptance checks on actual Preview 6 candidate
- Confirm all required embedded image keys resolve, no JS/page errors, and no duplicate layers. Active art: compatibility 2,056,278 bytes; separated 3,476,304 bytes (not both).
- Logical viewport 384 × 216; density 2; Altamira X2560–3840; street sheet 2560 × 432; facade baseline Y132; walkable feet band Y140–197. Check doors against existing engine data: Metro X3341, bakery X3466, La Castellana exit X3834. Fountain X2840–3300; obelisk X3070; Metro art origin X3318; domino table X3180. Keep all world positions and gameplay rules unchanged.
- Test camera sweep and transitions at X2560 and district end, all entrance/exit paths, boss mission and combat with actual Ricardo and CHORO_01, traffic, props, pigeons, fountain animation, day/night/rain and mobile. Compare uncovered regions with unmodified Preview 5. Watch for seams and character occlusion; verify save/load and previous district interactions remain functional.
- Record target build filename, manifest path/entries, active asset bytes, actual screenshots (fountain, obelisk, Metro, bakery, boundary), test outcomes and unresolved issues. If a check fails, retain prior build and report cause; do not certify release on the basis of this package alone.

## Existing evidence and scope
See `ENV_01_Validation_Report_V1_0.md`, `validation_report.json`, `runtime_test.json` and `previews/` for prior static checks and Preview 4 background-render smoke test. Preview 5/6 full regression has not been performed by Environmental Art. Artwork is unchanged in this handoff; no engine code, animation libraries, or previously integrated production assets are supplied. Character sprites in review PNGs are for visual comparison only. The exact 1993 bakery facade is unverified; minor seams, simplified filler and omitted optional foreground occluders remain. HQ artistic acceptance and Engineering release sign-off remain required.
