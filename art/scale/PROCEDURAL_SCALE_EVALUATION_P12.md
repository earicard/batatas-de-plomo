# Procedural NPC / prop scale — isolated render-only evaluation (HQ Sync V5.5 item 4, 2026-12-02)

**Status: EVALUATION ONLY. Not active in any release or candidate. Activation needs creative-director approval.**

## Problem
The V7 illustrated cast is much taller than the procedural humans that still fill the streets and rooms. Procedural tables, chairs, boxes and planters also look like dollhouse furniture in front of the painted interiors and storefronts.

| Character | Height (logical px) |
|---|---|
| Ricardo | 67 |
| El Señor | 48 |
| La Señora | about 47 |
| El Panadero | 49 |
| CHORO_01 | 50 |
| Procedural adults (median, measured in-game) | 30–40, median about 35 |

## Mechanism (engine, default off)
- **Manifest switch:** `"procScale": {"npc": k, "enemy": k, "props": k, "boss": k?, "scenes": "illustrated" | [scene ids]}`. The data is merged with `preview.py --ambient <file>`. No release or candidate manifest contains it, so every build draws exactly as before.
- **What is scaled:** only the *drawing*, about each figure's ground anchor:
  - procedural humans (NPCs and enemies; bosses only if `boss` is given);
  - procedural props;
  - the overlay anchors that hang off a head: speech bubbles, the `!` mission marker, enemy hp bars and KO stars.
- **What is never scaled:**
  - entity coordinates, collision, hit, hurt and interaction boxes, AI;
  - sheet (V7) characters, Ricardo, dogs and weapons.
- **Where it applies:** with `"scenes": "illustrated"`, only in scenes that have background art (the three street districts, the bakery, the gym and the Arepera). Procedural rooms (tasca, mercado, metro…) and La Castellana stay at 1×.
- **Code:** `procScale` / `procScaleKind` / `illustratedScene` in `src/07_game.js`, used only by `drawEntity`, `drawProp` and `headH`. `headH` is used only for drawing.

## Evaluation builds (not released)
| Build | npc / enemy / props scale |
|---|---|
| `dist/preview_v7_arcade_p12_prep.html` | reference, no `procScale` (identical to P11 behaviour) |
| `dist/preview_v7_arcade_p12_scale_eval_125.html` | 1.25 |
| `dist/preview_v7_arcade_p12_scale_eval_135.html` | 1.35 |
| `dist/preview_v7_arcade_p12_scale_eval_150.html` | 1.5 |

Build scripts: `tools/release/previews/p12_scale_eval_*.sh`. Data: `art/scale/procscale_eval_*.json`.

## Results (`test/v12_scale_eval.py`, 91/91, exit 0)
- **Gameplay is unchanged.** In every scene and at every scale, the interaction list, prop boxes and NPC coordinates are identical with the scale on and off (same instant). Prop kinds, x positions and boxes match the reference build. Jab hit or miss at 10, 20, 26, 30 and 34 px against a procedural enemy matches the reference. hp = Infinity.
- **Scope holds.** The scale applies only in illustrated scenes. The procedural tasca and La Castellana stay at 1×. Sheet NPCs and Ricardo are never scaled.
- **Drawn heights of procedural adults** (logical px; 1× in-game sample: 30–40, median about 35):

| Scale | Range | Median | Pixel grid on the 2× backbuffer | Read against the V7 cast (47–50) |
|---|---|---|---|---|
| 1.25 | 38–50 | about 44 | 2.5 px per logical px (slightly uneven) | still a little small |
| **1.35** | **42–53** | **about 47** | 2.7 px (slightly uneven) | **best match** |
| 1.5 | 45–59 | about 53 | 3 px (perfectly even) | tallest NPCs approach Ricardo (67) and lose the contrast that makes him a giant |

- **Screens:** `art/ricardo/wip/v12_scale_eval/compare_<scene>.png`, four columns: 1.0 / 1.25 / 1.35 / 1.5. Scenes: bakery, Arepera, gym, Chacao, Av. Miranda, tasca (procedural control) and La Castellana.

## Recommendation (for approval; not activated)
- **Scale:** 1.35 for `npc`, `enemy` and `props`, in illustrated scenes only. Bosses stay at 1×; their art is pending.
- **Why:** procedural adults land at the V7 cast height. Furniture reads as furniture in front of the painted rooms.
- **Trade-off:** the slightly uneven pixel grid is barely visible at gameplay size.
- **If HQ prefers pixel-perfect blocks:** 1.5 is the alternative, with the cost that some NPCs look too tall next to Ricardo.
- **Not addressed by any scale:** mixing flat procedural figures with painted V7 art is a style gap. Only illustrated civilians close it.
- **Activation would add** to the candidate's data: one `--ambient art/scale/procscale_eval_135.json`. It would also need a re-run of NIGHT-001, the combat suites and mobile fps.
