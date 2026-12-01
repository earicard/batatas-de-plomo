# Ricardo V6 — remaining artwork requirements (batches A–D)

**Status (2026-11-30):** **V7 is the new experimental character baseline** (from the artwork thread); V6 artistic direction remains the approved style. Final production set NOT approved. Live Ricardo stays V4 until coverage avoids obvious regressions.

## A2 relaxed + A6 jump / land integrated (2026-11-30) — `art/ricardo/wip/v7_a2a6_REVIEW.md`
- `relaxed` (A2): 4 cells, sequence 1-2-3-4-3-2, 3.0 s, boots/lower legs pixel-identical, head stable; personality reactions alias to it. Automatic relax / return to fighting unchanged; no transition art yet (instant swap, no input delay).
- `jump` / `land` (A6): jump cells chosen from the real vertical speed (takeoff / tuck / descent), landing synced to touchdown + the engine's 0.18 s landing window; physics unchanged; crouch cell 1 unused in play (no anticipation phase).
- Consolidated V7: idle, relaxed, walk, run, jump, land, jab, cross, front kick — inventory `art/ricardo/V7_ANIMATION_INVENTORY.md`.
- Optional next: `to_relaxed` / `to_fight` (2–3 cells, feet planted), landing cell 2 closer to the fighting idle stance.

## Preview 4: DEFINITIVE combat contact revision, measured against the real CHORO_01 sprite (2026-11-30) — `art/ricardo/wip/v7_p4_REVIEW.md`
| Attack | Contact centre (game px) | Cell y | Now | Lands on CHORO_01 |
|---|---|---|---|---|
| Jab | **38–42** | 76–84 | 50.6 (above head) | mouth / cheek (face 37–44) |
| Cross | **34–39** (aim 36–38) | 82–92 | 52.2 (above head) | jaw / chin |
| Front kick | **23–30** | 100–114 | 43.8 (face) | stomach / lower chest (21–34) |

**Keep:**
- **Reach:** unchanged (31.5 / 33.5 / 33.5 game px).
- **Contact cell:** stays cell 4, with the same anticipation and recovery counts.
- **Feet:** planted on the canonical guard.

**Draw:**
- Punches angled about 15–20° down.
- Kick chambered to the stomach.
- **Deliver A1 Rev 2** (the A3 transition bank starts on it; our integrated A1 idle differs by 7.8 %).

**Integrated in this build:**
- **A3 transitions:** `to_relaxed` 570 ms, `to_fight` 260 ms, one shared image bank.

## Preview 3 — HUD portraits, A3 timing, CHORO_01 (2026-11-30) — `art/ricardo/wip/v7_p3_REVIEW.md`
- **V7 HUD portraits integrated** (7 expressions, `portraits.ricardo_v7`; game names smirk/serious/laugh/sad/hungry/yawn/shout → grin/serious/laughing/disappointed/hungry/yawning/shouting). Used for HUD + dialogue whenever V7 art is active.
- **A3 authoritative timing:** `to_relaxed` 570 ms, `to_fight` 260 ms (`art/ricardo/timing/v7_defaults.json`); cells still to be delivered as separate transparent cells (board frames are not production cells). Visual only, interruptible, no input delay.
- **CHORO_01 approved** (design B tank top; design A windbreaker = future variant), concept references in the lab; full engineering spec `art/ART_SPEC_CHORO_V7.md`. Ricardo's attack revision waits until the choro is in game at final scale.

## Preview 2 — character scale + revised contact heights (2026-11-30) — `art/ricardo/wip/v7_arcade_p2_REVIEW.md`
- **Future scale (experimental targets, `art/scale/v7_character_scale.json`):** Ricardo 67 · civilians 46–50 · choros 48–52 (50–52 preferred) · malandros 50–54 · gym bros 54–60 · jefecitos 62–76 · major bosses 70–88 game px. NPCs are not resized yet; hitboxes unchanged.
- **Revised contact heights (standard target = 50 px opponent; supersedes the interim 30–36 px request):** jab 42–46 (cell y 68–76), cross 40–45 (70–80), front kick 24–30 (100–112), slap 42–46, roundhouse 40–46, uppercut 38–46 rising, jumpkick 30–40. Reach unchanged (jab ≈ 31.5, cross ≈ 33.5, kick ≈ 33.5 game px). Lab scale test: current jab/cross land on or above the head of 44–52 px targets, kick on the head of 44–52 px.
- Supporting art (portraits, enemies, civilians, bosses, backgrounds): `art/ART_SPEC_SUPPORTING_V7.md`.

## Arcade Transformation Preview 1 (2026-11-30) — `dist/preview_v7_arcade_p1.html`
Consolidated experimental V7 Ricardo, boots to the title with V7 active (F2 = V4). Integrated (experimental, engine-synced, gameplay-tested): **A1 idle (2.4 s), A4 walk (matched-8), A5 run (foot-matched 0.42 s), B1 jab, B2 cross, B3 front kick.** Everything else = whole live V4 animations. None production-approved. Reviews: `art/ricardo/wip/v7_b1_b2_REVIEW.md`, `art/ricardo/wip/v7_b3_a5_REVIEW.md`.
- **Engine-verified timing:** jab `[2,3,4,5,6]` weights `[0.02,0.02,0.07,0.05,0.04]` (0.20 s, window 0.04–0.11); cross `[2,3,4,5,6]` `[0.025,0.025,0.08,0.045,0.065]` (0.24 s, 0.05–0.13; delivered 15 ms cells can be skipped at 60 fps); kick as delivered `[0.03,0.03,0.03,0.09,0.06,0.08]` (0.32 s, 0.09–0.18); run `[0.075,0.065,0.07,0.085,0.041,0.084]` (net foot slide ≈ 0 vs 2.3 game px at 70 ms). Damage always lands on contact cell 4.
- **Corrections, ranked:** (1) contact height — see Preview 2 targets above (jab 42–46, cross 40–45, kick 24–30 game px for a 50 px opponent); (2) one canonical guard/stance at attack start/end (rear boot on the idle position); (3) face/texture flicker (face 50–92 %, legs 20–66 % per cell); (4) run: alternate the landing leg, equal flight heights, land nearer the body centre; (5) profile vs three-quarter locomotion; (6) cross rear-boot heel pivot (toe fixed); (7) walk A4 corrections; (8) remaining animations incl. relaxed, slap, roundhouse, uppercut, jump/land, reactions, specials, weapons, portrait.
- **Timing deliverables:** give durations for the real attack (`jab 0.20, cross 0.24, kick 0.32 s`, windows above), no cell shorter than 20 ms; contact cell over the window.

## Batch A1 results (V7 fighting breathing idle) — see `art/ricardo/wip/v7_a1_REVIEW.md`
- **Integrated** as `idle` (6 frames, 7 fps) in three variants; compared with V4 and V6 in the lab and in real gameplay. All hard checks pass; feet locked (identical boot bounds), silhouette change 1.1–4.0 % incl. the 6→1 seam, guard stable, weapon grip measured.
- **Fix in the next A1 revision:** face shimmer (22–49 % of face pixels re-rendered per frame — keep one face, shift only); texture flicker on lower legs (6–16 %) and boots (1–8 %) — make boots/lower legs pixel-identical; leg texture jump at the 6→1 seam.
- **Palette:** V6 palette degrades V7 (ΔE 4.6, blinking ivory teeth). **V7 palette `art/ricardo/palette/v7_palette_v1.json` APPROVED (2026-11-30)** — 64 colours, ΔE 1.9, least flicker; all future V7 batches use it (also `.gpl` / `.hex`).
- **Timing (approved defaults):** fighting idle ≈ 2.4 s per breath, relaxed ≈ 3.0 s; 2.8 s held variant kept in the lab (`art/ricardo/timing/v7_defaults.json`). Current preview: `dist/preview_v7_current.html` (V4 | V6 | V7 | V7-HOLDS-2.8S).
- **Next delivery: Batch A1 Revision 2** — approved palette, built from a single canonical source pose (localized transforms, pixel-preserving) to remove face and static-texture flicker; unique cells + `timing.json` sequence/durations.
- **Status:** V7 character design APPROVED (anatomy, proportions, face, clothing, direction are fixed). A1 stays the experimental baseline until the revision arrives. Timing variants of A1 for evaluation (no new art): 7 fps (0.86 s), 2.4 s, 3.0 s, and a 2.8 s sequence with held inhale/exhale (`[1,2,3,4,4,5,6,6]`) — preview `dist/preview_v7_a1_timing.html`. A1 measurements: frame 4 = peak inhale (largest area, widest chest, shoulders up), frames 6/1 = exhale rest.
- Original-colour cells (~5 000 colours/frame) are reference only, not production pixel art.
**Canonical reference:** V7 Batch A1 (`art/ricardo/sources/v7_a1/`); V6 art (`art/ricardo/wip/v6_pc1/`) and concepts/sheets in `art/ricardo/concepts/v6/approved/` for style.
**Technical contract:** `art/ART_SPEC_RICARDO.md` (cell 176×168, density 2, anchor [80,160], binary alpha, right-facing, one shared palette). **Frame counts are set by the manifest** — more frames than the old 83 are welcome where they improve the animation.

## 0. Global art refinements (apply to every new batch)
Artistic guidance, not geometric scaling — redraw, never stretch parts of existing images:
- **Belly ≈ +20 % more prominent** — still one integrated torso shape (chest → belly → belt), overhanging the belt naturally.
- **Calves ≈ +25–35 % bigger** — enormous calf *muscles* under stretched denim (a visible muscle shape, fabric tension lines), **not** inflated trousers; thighs stay comparatively normal.
- Keep: chest, shoulders, arms/forearms, face, jet-black hair, jeans, brown belt, brown leather boots, cel shading, dark outlines, consistent lighting.
- Avoid: spherical muscles, geometric parts, heavy dithering, primitive faces, balloon trousers, pre-rendered 3D look.
- **Palette:** V7 batches → proposed `art/ricardo/palette/v7_palette_v1.json` (64 colours incl. V7 teeth tone) once approved; V6 assets → `v6_palette_v1.json`. Never map teeth to denim or to a bright ivory that blinks. Denim stitching = subtle 1-px marks, never bright skin-orange streaks.
- **Standing height** stays 134 ± 8 px (so the belly/calf increase is mass, not height). Width may grow; nothing may touch the cell edge.
- Deliver each pose **rendered separately on one shared transparent canvas per animation** (same camera, same scale), not cropped from presentation sheets.
- **Feet:** grounded frames keep the planted boot(s) on the same pixels as the fighting idle (V7 A1: rear boot x 35–54, front x 90–125). No sliding.

## Batch A4 results (V7 walk, 8 frames) — see `art/ricardo/wip/v7_a4_REVIEW.md`
- Integrated in the preview (`dist/preview_v7_walk.html`) with root alignment (vertical shift only) and foot-matched durations `[0.05,0.10,0.04,0.16,0.07,0.17,0.11,0.07]` (0.77 s): mean planted-foot slide 0.56 game px per step vs 3.3 at 10 fps (V4 slides ≈ 8 px per frame). Alternative: drop frame 4 → zero slide.
- All gameplay transitions pass (idle/relaxed ↔ walk, reversal, diagonal, run via walk alias, weapon, walk → punch/kick); world speed unchanged.
- **Corrections requested:** even planted-foot spacing (≈ 14 sheet px per frame at 10 fps) and equal step lengths (now 45.7 vs 59.4 px); distinct frame 4 (now ≈ frame 3); near-arm continuity in frames 7–8; one ground line; one canonical head; optional 1–2 px body dip on contacts; decide profile vs three-quarter walk view.

## Subtle animations from one canonical pose (new approach, 2026-11-30)
For breathing, idles and other small motions the artwork workflow animates an existing canonical V7 pose with localized image transformations and pixel-preserving techniques instead of redrawing each frame. What the engine/pipeline needs from such a delivery:
- **Unique images only**, one per distinct pose, on the shared 176×168 canvas, anchor (80,160), binary alpha, V7 palette — holds, ping-pong and repeats go in `timing.json` (`sequence` + `durations`, spec §5b); nothing is duplicated.
- **Pixel preservation:** regions that do not move (boots, lower legs, usually the face) should be byte-identical across frames — the validator's foot check and the review's flicker metrics measure exactly this.
- **Breathing cycle 2–3 s** is supported (durations per step); hold longer on peak inhale and exhale rest.
- Grip points per distinct image are measured by the pipeline (`hands.json`).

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
| `idle` (fighting, breathing) — **A1 delivered (V7), revision requested** | 4–6 | 6–8 fps loop | **locked feet, constant stance width, same face, same guard/hands**; only chest + belly rise/fall 1–3 px; no flicker; frame-to-frame silhouette change ≤ 6 % |
| `relaxed` — **A2 integrated (V7, experimental)** | 4 | 3.0 s sequence | weight on one leg, hands relaxed, same rules as above |
| `to_relaxed` / `to_fight` | 2–3 each | ~10 fps one-shot | guard drops / rises; feet stay planted |
| `walk` — **A4 integrated (V7, experimental), corrections requested** | 6–8 | foot-matched durations | centred on the anchor (no baked travel); **planted boot moves back evenly (≈ 14 sheet px/frame at 10 fps for 72 game px/s)**; equal steps; heavy, belly bounce |
| `run` — **A5 integrated (V7, experimental)** | 6 | foot-matched 0.42 s (`[0.075,0.065,0.07,0.085,0.041,0.084]`) | forward lean, belly bounce, calves prominent; **alternate the landing leg (cells 2 and 5 now both near-leg), equal flight heights** |
| `jump` — **A6 integrated (V7, experimental)** | 4 | physics-synced | launch crouch, airborne tuck (airborne frames: no ground) |
| `land` — **A6 integrated (V7, experimental)** | 2 | touchdown-synced 0.18 s | squash, belly drop |

## Batch B — basic combat (contact verified with the lab dummy: fist/boot must reach the dummy, not pass it)
Contact targets in sheet px ahead of the anchor (hit range ×2; tolerance +28): jab **52–64**, cross **56–70**, slap **60–74**, kick **68–84**, roundhouse **72–88**, uppercut **56–70**, jumpkick **64–80**. Attack frames are spread over the real attack duration; the contact pose must cover the hit window (see `art/RICARDO_FRAME_INVENTORY.md`). Extra frames can be weighted (`syncWeights`) so the contact frame lines up with the hit.
| Anim | Frames | Requirements |
|---|---|---|
| `punch` (quick jab) — **B1 integrated (V7, experimental)** | 3–6 | minimal torso rotation, lead arm, fast extension, distinct anticipation, convincing contact, fast recovery, both boots planted |
| `cross` — **B2 integrated (V7, experimental)** | 3–6 | heavier rotation than the jab; **current V6 punch = approved cross contact** (reach 88 px is 2 game px over tolerance — trim ~4–6 px of arm extension or accept); add wind-up + recovery |
| `slap` | 3 | open-hand backhand at head height |
| `kick` (front kick) — **B3 integrated (V7, experimental); contact too high** | 4–6 | anticipation, chamber, extension/contact, retraction, recovery — **supporting boot fixed at the idle rear-boot position in every frame**; contact at belly height; giant calf visible on extension and recovery |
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
