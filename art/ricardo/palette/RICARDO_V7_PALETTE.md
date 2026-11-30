# Ricardo V7 canonical palette — v7_palette_v1 (APPROVED 2026-11-30)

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

## Colours (index, hex, RGB)
| # | Hex | RGB |
|---|---|---|
| 0 | `#4C598F` | 76, 89, 143 |
| 1 | `#EA935D` | 234, 147, 93 |
| 2 | `#82472C` | 130, 71, 44 |
| 3 | `#0D0D15` | 13, 13, 21 |
| 4 | `#A3714D` | 163, 113, 77 |
| 5 | `#3A2014` | 58, 32, 20 |
| 6 | `#170F0C` | 23, 15, 12 |
| 7 | `#3C446C` | 60, 68, 108 |
| 8 | `#866345` | 134, 99, 69 |
| 9 | `#988984` | 152, 137, 132 |
| 10 | `#49485E` | 73, 72, 94 |
| 11 | `#D68050` | 214, 128, 80 |
| 12 | `#F9B683` | 249, 182, 131 |
| 13 | `#515F95` | 81, 95, 149 |
| 14 | `#1C1E30` | 28, 30, 48 |
| 15 | `#EC9B67` | 236, 155, 103 |
| 16 | `#363D61` | 54, 61, 97 |
| 17 | `#23273E` | 35, 39, 62 |
| 18 | `#A45A38` | 164, 90, 56 |
| 19 | `#6D4E37` | 109, 78, 55 |
| 20 | `#635858` | 99, 88, 88 |
| 21 | `#5E3420` | 94, 52, 32 |
| 22 | `#C9764A` | 201, 118, 74 |
| 23 | `#F6A269` | 246, 162, 105 |
| 24 | `#485384` | 72, 83, 132 |
| 25 | `#B98761` | 185, 135, 97 |
| 26 | `#B0623D` | 176, 98, 61 |
| 27 | `#462618` | 70, 38, 24 |
| 28 | `#726C7C` | 114, 108, 124 |
| 29 | `#E28A56` | 226, 138, 86 |
| 30 | `#985334` | 152, 83, 52 |
| 31 | `#8A5737` | 138, 87, 55 |
| 32 | `#434D78` | 67, 77, 120 |
| 33 | `#754A2E` | 117, 74, 46 |
| 34 | `#3E3433` | 62, 52, 51 |
| 35 | `#633D26` | 99, 61, 38 |
| 36 | `#8D4C2F` | 141, 76, 47 |
| 37 | `#F8AE79` | 248, 174, 121 |
| 38 | `#2A2F4B` | 42, 47, 75 |
| 39 | `#5C5F7E` | 92, 95, 126 |
| 40 | `#CE8C5D` | 206, 140, 93 |
| 41 | `#BC6B43` | 188, 107, 67 |
| 42 | `#F19A63` | 241, 154, 99 |
| 43 | `#56659A` | 86, 101, 154 |
| 44 | `#6A3A24` | 106, 58, 36 |
| 45 | `#21130D` | 33, 19, 13 |
| 46 | `#F6A771` | 246, 167, 113 |
| 47 | `#522D1C` | 82, 45, 28 |
| 48 | `#DC8A59` | 220, 138, 89 |
| 49 | `#764128` | 118, 65, 40 |
| 50 | `#515D8C` | 81, 93, 140 |
| 51 | `#5B6BA0` | 91, 107, 160 |
| 52 | `#2E1A11` | 46, 26, 17 |
| 53 | `#9E613E` | 158, 97, 62 |
| 54 | `#27201F` | 39, 32, 31 |
| 55 | `#3D3744` | 61, 55, 68 |
| 56 | `#4F3726` | 79, 55, 38 |
| 57 | `#F7BE8E` | 247, 190, 142 |
| 58 | `#060405` | 6, 4, 5 |
| 59 | `#303656` | 48, 54, 86 |
| 60 | `#F5985E` | 245, 152, 94 |
| 61 | `#B8744B` | 184, 116, 75 |
| 62 | `#151622` | 21, 22, 34 |
| 63 | `#CBB1A2` | 203, 177, 162 |

## JSON definition (`art/ricardo/palette/v7_palette_v1.json`)
```json
{
 "name": "Ricardo V7 canonical palette",
 "version": "v7_palette_v1",
 "status": "APPROVED 2026-11-30 \u2014 canonical for all Ricardo V7 batches",
 "n": 64,
 "method": "k-means (63) in CIELAB over all six V7 Batch A1 idle frames (original colours) + teeth tone sampled from V7",
 "reserved": {
  "teeth": [
   203,
   177,
   162
  ]
 },
 "quality": {
  "mean_deltaE76_vs_original_A1": 1.92,
  "colours_used_by_A1": 64
 },
 "usage": "Every V7 frame must use only these colours (binary alpha). Map with nearest colour in CIELAB, no dithering. Never map teeth/eye whites to denim; never introduce new colours without a new palette version.",
 "colors": [
  [
   76,
   89,
   143
  ],
  [
   234,
   147,
   93
  ],
  [
   130,
   71,
   44
  ],
  [
   13,
   13,
   21
  ],
  [
   163,
   113,
   77
  ],
  [
   58,
   32,
   20
  ],
  [
   23,
   15,
   12
  ],
  [
   60,
   68,
   108
  ],
  [
   134,
   99,
   69
  ],
  [
   152,
   137,
   132
  ],
  [
   73,
   72,
   94
  ],
  [
   214,
   128,
   80
  ],
  [
   249,
   182,
   131
  ],
  [
   81,
   95,
   149
  ],
  [
   28,
   30,
   48
  ],
  [
   236,
   155,
   103
  ],
  [
   54,
   61,
   97
  ],
  [
   35,
   39,
   62
  ],
  [
   164,
   90,
   56
  ],
  [
   109,
   78,
   55
  ],
  [
   99,
   88,
   88
  ],
  [
   94,
   52,
   32
  ],
  [
   201,
   118,
   74
  ],
  [
   246,
   162,
   105
  ],
  [
   72,
   83,
   132
  ],
  [
   185,
   135,
   97
  ],
  [
   176,
   98,
   61
  ],
  [
   70,
   38,
   24
  ],
  [
   114,
   108,
   124
  ],
  [
   226,
   138,
   86
  ],
  [
   152,
   83,
   52
  ],
  [
   138,
   87,
   55
  ],
  [
   67,
   77,
   120
  ],
  [
   117,
   74,
   46
  ],
  [
   62,
   52,
   51
  ],
  [
   99,
   61,
   38
  ],
  [
   141,
   76,
   47
  ],
  [
   248,
   174,
   121
  ],
  [
   42,
   47,
   75
  ],
  [
   92,
   95,
   126
  ],
  [
   206,
   140,
   93
  ],
  [
   188,
   107,
   67
  ],
  [
   241,
   154,
   99
  ],
  [
   86,
   101,
   154
  ],
  [
   106,
   58,
   36
  ],
  [
   33,
   19,
   13
  ],
  [
   246,
   167,
   113
  ],
  [
   82,
   45,
   28
  ],
  [
   220,
   138,
   89
  ],
  [
   118,
   65,
   40
  ],
  [
   81,
   93,
   140
  ],
  [
   91,
   107,
   160
  ],
  [
   46,
   26,
   17
  ],
  [
   158,
   97,
   62
  ],
  [
   39,
   32,
   31
  ],
  [
   61,
   55,
   68
  ],
  [
   79,
   55,
   38
  ],
  [
   247,
   190,
   142
  ],
  [
   6,
   4,
   5
  ],
  [
   48,
   54,
   86
  ],
  [
   245,
   152,
   94
  ],
  [
   184,
   116,
   75
  ],
  [
   21,
   22,
   34
  ],
  [
   203,
   177,
   162
  ]
 ],
 "hex": [
  "#4C598F",
  "#EA935D",
  "#82472C",
  "#0D0D15",
  "#A3714D",
  "#3A2014",
  "#170F0C",
  "#3C446C",
  "#866345",
  "#988984",
  "#49485E",
  "#D68050",
  "#F9B683",
  "#515F95",
  "#1C1E30",
  "#EC9B67",
  "#363D61",
  "#23273E",
  "#A45A38",
  "#6D4E37",
  "#635858",
  "#5E3420",
  "#C9764A",
  "#F6A269",
  "#485384",
  "#B98761",
  "#B0623D",
  "#462618",
  "#726C7C",
  "#E28A56",
  "#985334",
  "#8A5737",
  "#434D78",
  "#754A2E",
  "#3E3433",
  "#633D26",
  "#8D4C2F",
  "#F8AE79",
  "#2A2F4B",
  "#5C5F7E",
  "#CE8C5D",
  "#BC6B43",
  "#F19A63",
  "#56659A",
  "#6A3A24",
  "#21130D",
  "#F6A771",
  "#522D1C",
  "#DC8A59",
  "#764128",
  "#515D8C",
  "#5B6BA0",
  "#2E1A11",
  "#9E613E",
  "#27201F",
  "#3D3744",
  "#4F3726",
  "#F7BE8E",
  "#060405",
  "#303656",
  "#F5985E",
  "#B8744B",
  "#151622",
  "#CBB1A2"
 ]
}
```
