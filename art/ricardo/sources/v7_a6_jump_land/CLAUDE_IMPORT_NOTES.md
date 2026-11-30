# Ricardo V7 — A6 Jump and landing

## Import
- `jump`: four unique frames (preload, takeoff, tucked airborne, descent-ready).
- `land`: two unique frames (deep compression, recovery toward guard).
- `frames_176x168/ricardo_jump_01.png`…`04.png`; `ricardo_land_01.png`…`02.png`.
- 176×168 RGBA, density 2, anchor [80,160], right-facing, V7 palette v1.
- `timing.json`: suggested seconds per phase; land is a one-shot. Do not loop the whole jump animation during flight.
- Crouch only when the engine permits pre-launch anticipation; takeoff at launch, hold tucked frame during ascent/apex, use descent-ready frame before contact. Land on actual collision, not a timer.
- Engine owns all world-space vertical and horizontal movement; no trajectory is embedded. Airborne feet rise locally due to tuck, not simulated flight.
- Recovery returns to existing `idle`; use canonical idle already in the engine.
- Source artwork, individual source cells, palette and validation included.

## Review
Common scale from extended takeoff. Grounded soles terminate at row 159, adjacent to anchor baseline 160. Different poses naturally change boot spacing; check the idle-to-crouch and landing-to-idle transition in engine. Faces and textures may vary between illustrated poses. GIFs are phase-order previews only, without actual game movement. No game code or live asset changes.
