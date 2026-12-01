# Ricardo V7 — HUD portraits

Seven expressive portraits. The approved Ricardo master remains unchanged.

- `portraits_80x80/`: seven transparent 80×80 RGBA PNGs.
- `ricardo_v7_hud_sheet_80x80_4x2.png`: 320×160; row-major order grin, serious, laughing, disappointed / hungry, yawning, shouting, empty.
- `ricardo_v7_hud_strip_80x80.png`: 560×80 alternative strip in the same order.
- `portraits.json`: proposed mapping (zero-based indices); adapt names to actual HUD manifest.
- `source/`: generated original sheet and approved master reference. `source_frames/`: individual source cells.
- `palette/`: exact supplied canonical JSON; CIELAB nearest mapping, binary alpha, no dithering; reserved teeth highlight overrides.
- `validation/`: pixel checks and enlarged native-cell review.

HUD portraits are stills: no timing.json is needed. 80×80 is the known HUD cell requirement; no world-space anchor or animation timing should be inferred. The original gameplay master and batches are unchanged. Separate expressions may show minor illustration variation; review in HUD before final acceptance.
