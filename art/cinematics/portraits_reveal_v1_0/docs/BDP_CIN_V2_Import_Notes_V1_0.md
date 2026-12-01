# Cinematics dispatch V2 — incremental handoff
2026-12-01. Preserve the approved V1.0 intro package and existing engine assets. No script, timings, localization, skip, shot switching or engine changes.

## Portrait candidates
`runtime/portraits/p_alcalde.png` and `runtime/portraits/p_secretaria.png` are direct crops of approved CIN_02 original (see validation for crop coordinates and hashes). 96×96 opaque RGBA, 64 colors, exact nearest-neighbor 192×192 review versions included. Preview 4 contains both named assets and displays at 44×44 logical pixels in `cineBox`; actual backbuffer behavior and any `drawPortraitAsset` override must be checked by Engineering. Use original speaker keys and existing fallback behavior. No new speaker keys.

## Reveal candidates (not automatic replacements)
`optional/reveals/c5_calves.png` and `optional/reveals/c5_face.png` are 768×432 V1.1 alternatives. Corresponding 384×216 images are in `art/`. Original V1.0 remains authoritative until HQ and Engineering review. Existing Preview 4 calves zoom [1.2,1.0], at [[0.5,0.75],[0.5,0.6]], caption BATATAS, auto 1.3; face zoom [1.25,1.0], at [[0.5,0.3],[0.5,0.45]], auto 1.4. Preserve these. Calves now dominate composition, boot toes intentionally offscreen; check clipping under zoom. Face hairline closer to reference, nape length and stronger upper-lip stubble remain. Lower dark bands are roughly y=174–215; engine dialogue box begins at y=154 and overlaps art where used. No baked text. Check center caption visibility at both zoom endpoints. Do not modify the original intro package.

## Validation and blockers
PNG sizes, opacity, palette counts, 2× equality and ZIP CRC validated. Actual pixel review visually inspected, not live runtime. Preview 7 build not present in inspected Engineering folder; use existing Preview 4 key mapping as reference only. Engineering must confirm keys, portraits, dialogue, zoom and captions in current build. Source provenance and hashes are recorded in validation JSON; CIN_02 original is already archived separately. New refinement source included unchanged. No further cinematic panels authorized.
