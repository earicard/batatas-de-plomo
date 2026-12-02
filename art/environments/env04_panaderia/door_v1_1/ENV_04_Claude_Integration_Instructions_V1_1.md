# ENV_04 V1.1 — Claude import

Replace only the active `backgrounds.panaderia` room image with `backgrounds/env04_panaderia_room_v1_1.png` (add the new PNG to asset data and use the matching path). Merge the single scene entry from `manifest.json`; do not replace the global manifest. Native and compatibility entries are identical; do not activate both. Preserve V1.0 and released builds, including old image and package in archive (do not embed both unnecessarily). No coordinate, door, NPC, prop, quest or renderer changes.

Test at camera X 0; walk to exit X30, Y152, enter/leave and verify return position and unchanged interactions. Compare against supplied native crops; check 48–50 px civilian and 67 px Ricardo readability at threshold. Run prior mission and save regressions on actual target build. Only activate on artistic acceptance.
