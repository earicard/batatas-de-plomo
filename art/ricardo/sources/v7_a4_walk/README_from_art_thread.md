# Ricardo V7 A4 walking — experimental candidate

Source: user-supplied 1774 × 887 RGBA image, 4 columns × 2 rows, read left-to-right top-to-bottom. Cropped from a presentation sheet, not separately rendered aligned source poses.

All eight images use one scaling factor (134/427), a fixed cell-center x reference mapped to x=80, and a common ground datum per row (435 / 438 source pixels), mapped near y=160. No independent pose resizing, no per-frame horizontal recentering, no anatomy redrawing. Lanczos resize, alpha threshold 128, CIELAB nearest palette color, no dithering. Root alignment is approximate and requires lab validation.

176×168, density 2, intended anchor [80,160], facing right, binary alpha, approved v7_palette_v1. timing.json proposes 10 fps / 0.8 s cycle, sequence 1–8. The engine should adjust phase timing or travel speed if appropriate after measuring planted-foot movement; do not force all feet to stay fixed relative to the sprite during walking.

Technical checks: all 8 frames correct dimensions, binary alpha, 64-color palette membership, no opaque pixels touching cell boundaries. See validation.json for bounds and color error. No runtime testing, no foot-contact tracking, no motion approval. Ground line alignment is approximate; phase transitions (particularly 3→4, 7→8, 8→1), alternating steps, upper body jitter, and static shading need inspection in lab. Source has partial alpha / colored edge pixels; assess edge cleanup visually.

Experimental preview only. Keep production unchanged. Do not alter collision logic or mix V4/V6/V7 inside one animation. Original-color variant is reference only.
