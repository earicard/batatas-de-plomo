# RICARDO V7 — Batch A5 Running

**Integration candidate; not gameplay-approved.**

Import animation key `run`; six distinct PNGs in `frames_176x168`, row-major in the 3×2 sheet. 176×168 RGBA, density 2, right-facing, anchor [80,160]. Palette `v7_palette_v1` included, nearest CIELAB ΔE76 without dithering; binary alpha. Original eight generated source poses and the approved master are preserved.

Playback: 1–6 loop, 70 ms each (14.29 FPS, 420 ms per cycle). This is a proposed art cadence from the 13–16 FPS handoff range, not a change to running speed. No baked world translation.

| Frame | Suggested phase | Lowest opaque Y | Lowest 3-row X span(s) |
|---|---|---:|---|
| 1 | A flight / forward reach | 154 | [[112, 122]] |
| 2 | A landing / compression | 159 | [[40, 76]] |
| 3 | A push-off / opposite knee drive | 159 | [[33, 51]] |
| 4 | B flight / forward reach | 155 | [[113, 121]] |
| 5 | B landing / compression | 159 | [[40, 75]] |
| 6 | B push-off / recovery | 159 | [[42, 62]] |

Ground reference: bottom visible pixel y=159 (anchor y=160); flight poses intentionally leave 4–5 px gap. The span is a measurement of the lowest visible pixels, not a proven contact point. Compare contact frames against engine movement; no engine speed supplied. Both landing poses favor the near leg visually, so verify alternation and gait before approval. No actual-game validation. Face feature clusters are reused, but outer hair and clothing are pose-specific. See validation JSON for exact measurements.
