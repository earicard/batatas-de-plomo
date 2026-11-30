# Ricardo V7 canonical palette — v7_palette_v1 (PROVISIONALLY APPROVED 2026-11-30)

64 colours. Use for ALL V7 batches. Files:
- v7_palette_v1.json — source of truth (colors as RGB + hex, reserved teeth tone, method, quality)
- v7_palette_v1.gpl  — GIMP / Aseprite / Krita palette
- v7_palette_v1.hex  — plain hex list (Lospec / Paint.NET / Photoshop import)
- v7_palette_v1.png, v7_palette_v1_swatch_labeled.png — swatches

Rules
- Every opaque pixel of a V7 frame must be one of these 64 colours; alpha is binary (0 or 255).
- Map with nearest colour in CIELAB, no dithering. Teeth use the reserved teeth tone (203,177,162) — never denim, never a bright ivory.
- Do not add colours; a new colour needs a new palette version (v7_palette_v2) agreed with the dev thread.
- Built from the six V7 Batch A1 frames: mean ΔE76 1.92 vs the original colours, lowest frame-to-frame flicker of all variants tested.

Delivery format for subtle animations (breathing etc.)
- One PNG per DISTINCT image: ricardo_<anim>_<NN>.png, 176×168, anchor (80,160), facing right.
- Repeats, holds and ping-pong go in timing.json — no duplicated images:
  {"idle": {"sequence": [1,2,3,4,4,5,6,6], "durations": [0.40,0.30,0.30,0.45,0.35,0.30,0.40,0.30]}}
- Breathing cycles of 2–3 s are supported (durations in seconds per step).
- Pixels that do not move (boots, lower legs, face) should be identical in every frame.
