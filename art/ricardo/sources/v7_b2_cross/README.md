# Ricardo V7 B2 — Powerful cross candidate

Original 1536×1024 RGBA sheet split into six 512×512 source cells, row-major. Common scale 134/482 (142×142 resized cell), offset (9,23) into 176×168 cells. Lanczos downsampling, alpha threshold 128, CIELAB nearest canonical V7 palette, no dithering. No redraw or per-frame resizing. Original-color variant is reference only. Original palette file is included unchanged (its metadata says provisional; user approved it subsequently).

Frame 4 proposed contact. Estimated upper-body extent 67 source px / 33.5 game px ahead of anchor x80. Height 133–134 px; bottom opaque row 158 for all frames. Front boot x bounds vary by up to 2 source px; rear boot left edge varies by 9 source px (4.5 game px). This may include foot rotation and shape changes, not only sliding; check in lab. Frame 3 is a foreshortened intermediate pose with shorter visual extent; check whether frame 3→4 looks too abrupt. Static shading and face differences not independently corrected. No game runtime test.

Earlier supplied V4 HTML lists cross duration 0.24 s, active window 0.05–0.13 s. Provisional timing.json holds frame 4 exactly over that interval (15/20/15/80/45/65 ms). Confirm against current branch and actual damage trigger, and ensure short frames display at target FPS; use sync weights or a shorter sequence if needed. The two inspection GIFs deliberately use long holds; cross_timing_preview.gif approximates nominal timing at GIF's 10ms resolution. All GIFs repeat for inspection only; actual attack is one shot.

Keep experimental only, preserve gameplay hitboxes and live art. Validate contact, rear-foot pivot, transition from jab, and guard/recovery continuity. Use approved V7 guard endpoints if appropriate. 
