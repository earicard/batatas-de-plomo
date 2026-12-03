# CIV_M03 El Abuelito — v1 candidate

Preserves original v0.2 idle cells and palette. Six state candidate, not approved production. Import `characters.civ_viejo_v7` from animation_manifest.json, image path relative to manifest. Keep original partial archive. 176×128, density 2, anchor [80,120], height 47. Walk nominal 28, flee nominal 90; verify anatomical foot and cane tracking at runtime before approving. Engine handles motion, effects, shadow. No new placement or mechanics.

## Limitations
- Anatomical foot/cane tracking and walk/flee speed synchronization not established; repeated similar phases and cane placement vary.
- Talk and hurt use separately illustrated poses, foot and cane pixels not locked.
- Action source has baked checkerboard removed by color segmentation; minor fringe or white-detail loss possible.
- Action character facial and clothing detail varies relative to idle.
- Official validator blocked by missing art/scale/v7_character_scale.json; runtime not tested.
