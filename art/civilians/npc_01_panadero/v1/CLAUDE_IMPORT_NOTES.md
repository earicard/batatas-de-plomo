# NPC_01_EL_PANADERO_V7_v1
ALL_REQUIRED_STATES_PRESENT_EXPERIMENTAL
Manifest key `civ_panadero`. Intake: `preview.py --npc civ_panadero=<manifest>`. Preview 9.1 contracts: 176x128, density 2, anchor [80,120], height 49, right-facing, <=48 palette colors. Binding: {"npcIds": ["panadero"]}. Do not change any gameplay, unrelated NPCs or previous builds.

- All ten partial gameplay PNGs, original master, palette and idle/walk/talk/work timings preserved byte-for-byte where applicable.
- Four newly illustrated fleeing poses, one flinch and one lying KO; no fallback substitute.
- Run poses favor similar leg silhouettes and smiling expressions; precise alternation and frightened expression need review. Airborne clearance is authored, not engine world-space movement.
- Existing six-step walk includes a neutral pose and has not been anatomically foot-matched. Work uses original tray pose and localized variation.
- Named NPC only: panadero at x250,y152. Preserve all other staff.
- Validate with official support_sheet.py and test all states both directions. Walk/flee speed tags are nominal; anatomical foot synchronization not certified. GIFs loop for inspection only; manifest governs playback. Runtime not tested.
