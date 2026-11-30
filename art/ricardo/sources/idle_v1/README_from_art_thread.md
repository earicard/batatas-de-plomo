# Ricardo idle study V1 — experimental handoff

Original approved Image 1 GIF and its six unaltered 512×512 RGBA source frames. Candidate cells are derived raster assets, not code-drawn art.

Contract read from `art/ART_SPEC_RICARDO.md`: 176×168 cells, density 2, anchor [80,160], standing target 134±8 px, binary alpha, right facing, shared palette. Candidates use a fixed scale based on first frame, midpoint of the bottom boot band for horizontal alignment, lowest opaque row at 160, and a shared 48-color palette without dithering. No per-frame rescaling or invented artwork.

The six-frame loop is a motion study only. The current 83-frame contract uses two idle frames and two stance frames at 3 fps, so do not insert this strip as a live sheet or overwrite existing assets. The generated movement includes guard changes and some foot drift; horizontal alignment is approximate, not independent foot locking. No grip points inferred. The dev pipeline must verify outline, contacts, character fit, hand points and in-game motion. Consider frame 1 as a candidate stance reference, not yet a distinct relaxed idle. Deliver true idle, punch and kick contact separately.

Suggested storage: `art/ricardo/sources/idle-study-v1/` (original GIF and sources) and `art/ricardo/wip/idle-study-v1/` (candidates and reports); let Claude assign the actual batch and file names. Do not use production/v6 until approved.
