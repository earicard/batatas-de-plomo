# CIV_M01 — El Señor V7 v1
Experimental integration candidate, not final art approval.

- Atlas `civ_m01.png`, 8 columns, 176×128 cells, density 2, anchor [80,120], facing right, height 49 logical pixels. Individual cells in `frames_176x128/`.
- `animation_manifest.json` proposes `civ_none_v7` for the ordinary adult male (spec lists `civ_none`); verify actual placement/mapping before installing. No new engine key or mechanics required. `image` path is proposed.
- Six states supplied: idle, walk, talk, flee, hurt, ko. Walk nominal 28 px/s, flee nominal 90 px/s. Walk bottom-band registrations approximate the 4.48 sheet px per 80 ms target, not a validated anatomical foot lock. Flee stride sync unverified.
- Hurt 80 ms impact then 320 ms held recoil; non-looping. KO two 120 ms cells, no stars or text intentionally included. Engine draws effects.
- Palette fitted once for whole sheet (<=48 colors), nearest CIELAB, no dithering, binary alpha. Preserve Ricardo palette unchanged.
- Approved master preserved as original bytes. Dedicated walk source; other action art extracted from lower-resolution presentation study. Board text/timing is NOT authoritative. See JSON metadata and validation.
- Run official support_sheet.py and inspect gait, face/clothing continuity, talk seams, grounding and both facings in game. Do not overwrite live art until approved.
