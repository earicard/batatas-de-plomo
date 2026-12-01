# CHORO_01 — V7 C1 First Fight Set

Integration candidate; do not promote directly to production. Import `choro_01.png` as 176×128 cells, density 2, anchor [80,120], height 50. Atlas is packed row-major, 8 columns. `animation_manifest.json` provides zero-based atlas indices; `timing.json` provides one-based local cell sequences. Source art and approved Design A/B archive included.

Strike cell 02 covers 0.05–0.17 s, matching hit at 0.06 s. Windup 0.38 s; strike 0.25 s; recover 0.40 s. Nonlooping states hold final cell. Hurt 0.08 s + 0.50 s hold. KO 0.12 s per cell, loop. Walk 0.08 s per cell; do not change engine speed.

`choro_palette_v1_candidate.json` contains one shared palette of 48 colors; 18 shared V7 tones plus a choro-specific fitted ramp. No dithering. Engineering approval and in-engine gait/contact checks required.

Preview GIFs loop for inspection, even when the engine state is one-shot.

See `validation/validation_report.json` for actual checks and limitations. No unsupported animations or Ricardo revisions.
