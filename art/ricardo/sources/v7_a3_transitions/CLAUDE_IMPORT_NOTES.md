# Ricardo V7 — A3 Stance transitions

- Six shared images `frames_176x168/ricardo_transition_01.png` through `06.png`. Use the same shared image bank in both directions; if the engine requires per-key arrays, reference the files rather than duplicating them. Frame 01 and 06 are byte-identical to A1 Rev2 idle 01 and A2 relaxed 01.
- `to_relaxed` plays 1→6 (570 ms); `to_fight` plays 6→1 (260 ms). One-shot, not a looping state. On interruption by attack, gameplay responsiveness takes precedence; Claude owns the implementation.
- 176×168, density 2, anchor [80,160], right-facing, canonical palette `v7_palette_v1`, binary alpha, nearest CIELAB (no dithering). Timing durations in seconds. Preview GIFs loop for review only.
- Four illustrated intermediate poses were chosen; local lower-leg adjustments stage the closing/opening stance. The endpoints have different boot spacing, so two fixed feet throughout are impossible. Verify weight transfer, residual foot sliding, transition out of non-neutral breathing poses, and frame-to-frame face/texture consistency in-engine. The intermediate head art is not pixel-identical. No game test was performed.
- Original generated 3×2 sheet and six isolated source studies, both master references and full technical report are included.
