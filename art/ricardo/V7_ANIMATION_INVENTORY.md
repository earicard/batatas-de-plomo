# Ricardo V7 — animation inventory (experimental build, 2026-11-30)

Build: `dist/preview_v7_arcade_p2.html` (sheet `ricardo_exp` = V7_PLAY). Generated from `assets/preview/v7_arcade_p2/manifest.json`.
No animation mixes generations: each is entirely V7, a V7 alias (another whole V7 animation reused) or entirely live V4.

**V7 integrated (9):** idle, walk, run, jump, land, punch, kick, cross, relaxed.

| Animation | Status | Art | Timing |
|---|---|---|---|
| `cross` | **V7 integrated** — B2 **Rev2** (Preview 11; v1 archived, its cells kept only for the provisional weapon / lipazo substitutes) | 4 cells, 5 steps [1,2,3,4,1], contact [2,2] | attack-synced, weights [0.025, 0.025, 0.08, 0.055, 0.055] |
| `idle` | **V7 integrated** — A1 | 6 cells, 6 steps | 2.40 s cycle, 6 steps |
| `jump` | **V7 integrated** — A6 | 4 cells, 4 steps | physics-synced (vz), weights [0, 0.2, 0.45, 0.35] |
| `kick` | **V7 integrated** — B3 **Rev2** front kick (Preview 12; v1 archived, its cells kept only for the provisional batatazo / terremoto) | 5 cells, 6 steps [1,2,3,4,5,1], contact [3,3] | attack-synced, weights [0.03, 0.03, 0.03, 0.09, 0.07, 0.07] |
| `land` | **V7 integrated** — A6 | 2 cells, 2 steps | landing-synced (0.18 s) |
| `punch` | **V7 integrated** — B1 **Rev2** jab (Preview 11; v1 archived) | 3 cells, 5 steps [1,2,3,2,1], contact [2,2] | attack-synced, weights [0.02, 0.02, 0.07, 0.045, 0.045] |
| `relaxed` | **V7 integrated** — A2 | 4 cells, 6 steps | 3.00 s cycle, 6 steps |
| `run` | **V7 integrated** — A5 | 6 cells, 6 steps | 0.42 s cycle, 6 steps |
| `walk` | **V7 integrated** — A4 | 8 cells, 8 steps | 0.77 s cycle, 8 steps |
| `barrigazo` | live V4 (whole animation, fallback) | 2 V4 frames | — |
| `batatazo` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `belly` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `bellyhit` | V7 alias of `idle` (whole animation) | — | as `idle` |
| `bellyslam` | live V4 (whole animation, fallback) | 1 V4 frames | — |
| `breath` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `flex` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `jumpkick` | live V4 (whole animation, fallback) | 1 V4 frames | — |
| `laugh` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `lipazo` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `mandarria` | live V4 (whole animation, fallback) | 2 V4 frames | — |
| `nacional` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `pat` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `pechazo` | live V4 (whole animation, fallback) | 2 V4 frames | — |
| `profile` | live V4 (whole animation, fallback) | 1 V4 frames | — |
| `reference` | V7 alias of `idle` (whole animation) | — | as `idle` |
| `roundhouse` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `salsa` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `scratchb` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `slap` | **V7 B4 slap v1** (Preview 5) | 3 cells, syncWeights 0.11/0.10/0.21 | contact cell 2 over 0.12–0.20 s |
| `stance` | V7 alias of `idle` (whole animation) | — | as `idle` |
| `stretch` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `terremoto` | live V4 (whole animation, fallback) | 2 V4 frames | — |
| `uppercut` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `victory` | V7 alias of `idle` (whole animation) | — | as `idle` |
| `volumen` | live V4 (whole animation, fallback) | 2 V4 frames | — |
| `watch` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |
| `weapon` | live V4 (whole animation, fallback) | 3 V4 frames | — |
| `yawn` | V7 alias of `relaxed` (whole animation) | — | as `relaxed` |

Unused delivered cells kept in the sheet for the lab: `jump` cell 1 (pre-launch crouch — the engine has no anticipation phase, so it is skipped in play rather than delaying the jump).
**Preview 7:** `roundhouse` = **V7 B6** (4 cells, 1-2-3-4-2-1, contact cell 4 over 0.12–0.25 s); `jumpkick` = **V7 B7** (3 cells, 1-2-3-2, all active). **Preview 6:** `uppercut` = **V7 B5 uppercut v1** (4 cells, 1-2-3-4-1, contact frame 3 over 0.10–0.20 s). **Preview 5:** idle replaced by A1 Revision 2 (4 cells, 1-2-3-4-3-2-1, 2.4 s); every other row marked "live V4" is now a PROVISIONAL V7 substitute (no V4 cells in V7 mode) — full matrix in `art/ricardo/wip/v7_p5_REVIEW.md`.

Still needed for a full V7 Ricardo: roundhouse, uppercut, jump kick, belly-slam, specials (lipazo, pechazo, barrigazo, batatazo, terremoto, volumen, nacional, mandarria), weapon swing, personality reactions (now aliased to relaxed), victory, belly-hit reaction, stance/reference, transitions `to_relaxed` / `to_fight` (optional), portraits.

## Portraits and transitions (Preview 3, 2026-11-30)
| Asset | Status |
|---|---|
| HUD / dialogue portraits (7: smirk, serious, laugh, sad, hungry, yawn, shout) | **V7 integrated** (`portraits.ricardo_v7`, `art/ricardo/sources/v7_hud_portraits/`) |
| `to_relaxed` | **V7 integrated — A3** (6 cells, 570 ms; starts on A1 Rev 2 idle, pending) |
| `to_fight` | **V7 integrated — A3** (same 6 cells reversed via `cells_from`, 260 ms) |
