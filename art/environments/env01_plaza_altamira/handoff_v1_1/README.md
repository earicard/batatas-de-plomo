# ENV_01 Plaza Altamira — Production V1.0

## Immediate import (no renderer changes)
1. Copy `backgrounds/env01_flat_compat.png` to the same asset-relative path used by your manifest or update the image reference to the actual embedded key.
2. Merge the `backgrounds.street` array from `manifest_preview_compat.json` into the current game manifest. Retain all unrelated characters, portraits, scenes, and existing assets. Do not replace the entire manifest.
3. Embed the PNG as the matching ASSET_DATA key; run Preview 5 regression checks. The extra id is intentionally not `street`, so the procedural baseline stays active outside the district.
4. Do not load `manifest.json` together with the compatibility fragment. The five independent PNGs and native manifest are the forward production handoff for region-aware parallax integration.

## Layered integration
`manifest.json` contains the five separated layers with the engineering field names. Current Preview 4 has a scene-wide fallback switch; use only after Engineering confirms a compatible partial district implementation. Sky, clouds, Avila and skyline span the render requirements; street is exactly 2560 × 432 at world x2560. No foreground occluders required.

## Review
`ENV_01_Gameplay_Composite_V1_0.png` is a native-scale four-camera board. Individual native views, geometry guide, and actual Preview 4 background-render captures are in `previews/`. `ENV_01_Validation_Report_V1_0.md`, `validation_report.json`, and `runtime_test.json` document evidence and limitations.

No game code, approved originals, or character source assets are modified.
