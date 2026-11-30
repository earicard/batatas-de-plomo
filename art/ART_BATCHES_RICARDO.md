# Ricardo V6 — remaining artwork requirements (batches A–D)

**Status (2026-11-30):** V6 artistic direction APPROVED as the baseline. Final production animation set NOT approved. Live Ricardo stays V4 until coverage avoids obvious regressions.
**Canonical reference:** the current V6 art (`art/ricardo/wip/v6_pc1/`, concepts + sheets in `art/ricardo/concepts/v6/approved/`).
**Technical contract:** `art/ART_SPEC_RICARDO.md` (cell 176×168, density 2, anchor [80,160], binary alpha, right-facing, one shared palette). **Frame counts are set by the manifest** — more frames than the old 83 are welcome where they improve the animation.

## 0. Global art refinements (apply to every new batch)
Artistic guidance, not geometric scaling — redraw, never stretch parts of existing images:
- **Belly ≈ +20 % more prominent** — still one integrated torso shape (chest → belly → belt), overhanging the belt naturally.
- **Calves ≈ +25–35 % bigger** — enormous calf *muscles* under stretched denim (a visible muscle shape, fabric tension lines), **not** inflated trousers; thighs stay comparatively normal.
- Keep: chest, shoulders, arms/forearms, face, jet-black hair, jeans, brown belt, brown leather boots, cel shading, dark outlines, consistent lighting.
- Avoid: spherical muscles, geometric parts, heavy dithering, primitive faces, balloon trousers, pre-rendered 3D look.
- **Palette:** use `art/ricardo/palette/v6_palette_v1.json` (48 shared colours + reserved ivory `#ECE2CE` / `#FAF4E8` for teeth and eye highlights). Never map teeth to denim. Denim stitching = subtle 1-px marks, never bright skin-orange streaks.
- **Standing height** stays 134 ± 8 px (so the belly/calf increase is mass, not height). Width may grow; nothing may touch the cell edge.
- Deliver each pose **rendered separately on one shared transparent canvas per animation** (same camera, same scale), not cropped from presentation sheets.
- **Feet:** grounded frames keep the planted boot(s) on the same pixels as the fighting idle (rear boot centre ≈ x 40, front ≈ x 112 in the current idle; re-measure after the calf update). No sliding.

## Engine behaviour the art must serve (implemented)
| State | Animation | When |
|---|---|---|
| Fighting idle | `idle` | combat, hostile within ~170 px, boss fight, < 5 s after attacking / being hit |
| Relaxed idle | `relaxed` | after ~5 s without combat |
| Transitions | `to_relaxed`, `to_fight` (optional, one-shot) | when the state flips (skipped if absent) |
| Personality | `pat`, `scratchb`, `flex` (calves), `stretch`, `look`, `yawn`, `laugh`, `salsa`, `belly`, `breath`, `watch` | every ~3.5 s while relaxed |
| Menus | `stance` | title / pause |

## Batch A — core locomotion (next)
| Anim | Frames (suggested) | Timing | Requirements |
|---|---|---|---|
| `idle` (fighting, breathing) | 4–6 | 6–8 fps loop | **locked feet, constant stance width, same face, same guard/hands**; only chest + belly rise/fall 1–3 px; no flicker; frame-to-frame silhouette change ≤ 6 % |
| `relaxed` | 2–4 | 2–4 fps loop | weight on one leg, hands relaxed, same rules as above |
| `to_relaxed` / `to_fight` | 2–3 each | ~10 fps one-shot | guard drops / rises; feet stay planted |
| `walk` | 6–8 | 9–12 fps | centred on the anchor (no baked travel); heavy, belly bounce |
| `run` | 6 | 13–16 fps | forward lean, belly bounce, calves prominent |
| `jump` | 2–3 | 4–8 fps | launch crouch, airborne tuck (airborne frames: no ground) |
| `land` | 1–2 | 8 fps | squash, belly drop |

## Batch B — basic combat (contact verified with the lab dummy: fist/boot must reach the dummy, not pass it)
Contact targets in sheet px ahead of the anchor (hit range ×2; tolerance +28): jab **52–64**, cross **56–70**, slap **60–74**, kick **68–84**, roundhouse **72–88**, uppercut **56–70**, jumpkick **64–80**. Attack frames are spread over the real attack duration; the contact pose must cover the hit window (see `art/RICARDO_FRAME_INVENTORY.md`). Extra frames can be weighted (`syncWeights`) so the contact frame lines up with the hit.
| Anim | Frames | Requirements |
|---|---|---|
| `punch` (quick jab) | 3–4 | minimal torso rotation, lead arm, fast extension, distinct anticipation, convincing contact, fast recovery, both boots planted |
| `cross` | 3–4 | **current V6 punch = approved cross contact** (reach 88 px is 2 game px over tolerance — trim ~4–6 px of arm extension or accept); add wind-up + recovery |
| `slap` | 3 | open-hand backhand at head height |
| `kick` (front kick) | 4–6 | anticipation, chamber, extension/contact, retraction, recovery — **supporting boot fixed at the idle rear-boot position in every frame**; contact at belly height; giant calf visible on extension and recovery |
| `roundhouse` | 3–4 | head-height kick (the current V6 kick contact pose suits this) with the planted foot fixed |
| `uppercut` | 3 | crouch-load, rising, settle |
| `jumpkick` | 1–2 | airborne, leg extended forward-down |

## Batch C — signature moves
`lipazo` (belly leads the silhouette), `pechazo`, `barrigazo` + `nacional` (El Barrigazo Nacional), `bellyslam` (La Lipa de Plomo, airborne), `batatazo` (spinning calf kick), `terremoto` (El Terremoto de Altamira stomp), `volumen` (Volumen Permanente swell), Santísima Trinidad (uses `lipazo` + `batatazo` + `nacional` frames in sequence). 2–4 frames each; belly and calves are the stars.

## Batch D — personality
`pat`, `scratchb`, `flex` (calf flex), `salsa` (4+), `laugh`, `yawn`, `victory` (2+), `bellyhit` (harmless ripple, unimpressed face — Ricardo never shows pain), optional `look` (look around) and `stretch`.

## Weapons
Gripping fists in `weapon` and attack frames; the engine draws the weapon. Grip points are measured by the dev pipeline from the delivered pixels.

## Rules for every batch
- Validate and preview each batch independently (lab + real combat + animated previews).
- **No animation may mix V4 and V6 frames; no white sneakers with leather boots.** Until a batch lands, its animations stay fully V4 in previews.
- Keep the original source packages (`art/ricardo/sources/<batch>/`).
- Live replacement only when coverage avoids obvious regressions (at least Batches A + B, plus fallbacks for C/D) and after approval.
