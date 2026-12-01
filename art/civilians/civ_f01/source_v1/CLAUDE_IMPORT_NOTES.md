# CIV_F01 La Señora V7 v1 — experimental integration candidate

Supersedes v0.1 partial; preserve that archive and the approved master. All 10 distinct idle/walk PNGs, their indices, timing and original palette are byte-for-byte preserved; only the previous temporary reactions have been replaced. Eight newly illustrated reaction poses from the isolated sheet, normalized in the existing palette using CIELAB DeltaE76 without dithering. Two talk gestures composite the original lower legs below row 88.

Use `civ_f01.png` at `sprites/v7/civ_f01.png`; merge `animation_manifest.json` with proposed `civ_senora_v7` key, 176x128 cells, eight columns, density 2, anchor [80,120], height 48. Confirm appropriate NPC placement so unrelated characters are not overwritten. Engine source Preview 6 confirms scared→flee and 90 logical px/s movement, hurt 0.4s and one-shot last-frame hold. Hurt has a single 80 ms pose held by engine for remainder; KO is one 120 ms cell repeated while engine controls lying time. No gameplay changes.

All six states are present. Walk 28 px/s and flee 90 px/s nominal. Flee uses 4 cells at 80 ms with two contact frames and two flight frames, but actual anatomical alternation and foot-speed synchronization are not confirmed. Source poses vary slightly in facial and floral textures, and talk leg join may be visible. Inspect bag/arm continuity, gait, contact and both mirrored directions in actual gameplay. Official support_sheet.py validator not available; independent image, atlas and GIF validation passed. Static source inspection only, no runtime test.

Do not classify as final production approval until engineering and HQ review.
