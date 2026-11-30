# Ricardo V7 B1 quick jab — experimental candidate

Source: supplied 1536×1024 RGBA presentation sheet, split into six 512×512 cells in row-major order. Source preserved. All frames normalized with a common scale (134/479), common cell-center x datum mapped to anchor x=80 and common ground datum (488) mapped near y=160. Lanczos downsample, binary alpha threshold 128, CIELAB nearest-color mapping to the approved V7 64-color palette, no dithering. No per-frame resizing, no redraw, no forced foot alignment. Original-color variant reference only. Inspect possible colored edge artifacts.

Candidate contact frame 4 (1-based). See validation.json for approximate visual reach, ground, silhouette bounds and boot region changes. Boot changes are not necessarily displacement: inspect actual planted-foot coordinates and shading in lab. Compare to actual current V7 idle; the source pose is not pixel-identical to A1. No game runtime or contact window testing performed.

The timing.json is only a provisional 0.25s one-shot timing suggestion (40/40/40/50/40/40ms), based on previously shown lab attack duration; engine must confirm current duration and synchronize the contact frame with the actual damage window, not change the engine to suit the art. GIFs have longer guard holds for visual readability and are not exact engine playback.

Keep original source files, integrate in experimental preview only, preserve invincibility/hitboxes. Do not mix art versions within an animation. If the source jab guard or recovery differs visibly from the approved idle, use the validated canonical V7 guard pose for endpoints if appropriate, without redrawing or introducing a discontinuity.
