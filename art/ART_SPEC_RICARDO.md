# RICARDO — External Art Production Spec (V6)

**Status:** ACTIVE · V6 artistic direction APPROVED as baseline (2026-11-30); final animation set not yet approved · owner of this spec: dev/pipeline thread
**Batches and remaining artwork:** `art/ART_BATCHES_RICARDO.md` (anatomy refinements, idle behaviour, batches A–D).
**Visual reference:** `art/ricardo/concepts/v6/approved/` — C (hybrid) preferred; A guides in-game sprite rendering; B guides anatomy, portraits, cinematics. Concepts are the quality benchmark, **not** production assets.

This document is what the external art workflow must satisfy. Everything below was measured from the live game (`assets/manifest.json`, `src/04b_assets.js`, `src/06_entities.js`) and verified with the pipeline in `tools/pipeline/`.

---

## 1. Two delivery options (pick per batch)

| | **Option P — Production cells** (preferred if the tool can do exact pixels) | **Option S — Source renders** (image-model friendly) |
|---|---|---|
| What | Final pixel art, one 176×168 cell per frame | One high-res render per frame; the pipeline downsamples/cleans/aligns |
| Canvas | exactly **176×168** (or **1408×1344** = exact 8× of the cell) | **1024×1024** (whole cell mapped at 5.82×) — `art/templates/v6/ricardo_source_guide_1024.png` |
| Placement | feet on ground line, anchor at x 80 (8×: 640) | same canvas, same camera distance and character size for every frame of a batch |
| Pipeline | validate → assemble | `import_art.py` → validate → assemble |

**Scale lock (critical for Option S):** every frame of a batch must be drawn at the **same character size and camera distance**, whatever the pose. Either draw on the guide canvas (feet on the red line, idle head-top on the green line → the pipeline uses a fixed mapping: `--canvas 1024`), or deliver the batch's idle frame first and keep every other frame at the identical scale (the pipeline then reuses the idle frame's `scale` from its report: `--scale <value>`). A kick or crouch is never rescaled to "fit" — size drift is rejected (standing height 134 ± 8 px).

Templates (guides only; **never** include guide lines in delivered art): `art/templates/v6/ricardo_cell_guide_x1.png`, `ricardo_cell_guide_x8.png`, `ricardo_source_guide_1024.png`.

## 2. The sheet contract (live — do not change)

| Item | Value |
|---|---|
| Cell size | **176 × 168 px** |
| Density | **2** sheet px = 1 game px (game logic 384×216, backbuffer 768×432) |
| Anchor (feet point) | **[80, 160]** in cell px. Ground line = y 160 (bottom outline pixel may sit on y 160–161) |
| Room around anchor | **80 px behind**, **95 px ahead**, **160 px above** the feet. Nothing may touch the cell edge |
| Facing | **right** (`facing: 1`). The engine mirrors for left — no text or one-sided logos |
| Sheet layout | 8 columns × 11 rows = 1408 × 1848, frames 0–82 left→right, top→bottom (the assembler builds this) |
| Frames | **set by the manifest.** The live sheet has 83 frames / 38 animations (§5); new art may use more frames per animation where it improves quality, plus the optional `to_relaxed`, `to_fight`, `look` animations |
| Format | PNG-32 RGBA, sRGB, no colour profile tricks |
| Transparency | **binary alpha only** (0 or 255). No semi-transparent edges, no anti-aliasing to the background, no glow |
| Scale | **idle/stance height 134 px ± 8** (head top ≈ y 27 → feet y 160) = 67 game px. Same scale in every frame |
| Weapon grip | per-frame `hand: [x, y, angle]` in **cell px**; set by the dev thread from the delivered art (§6) |
| Portraits | 80 × 80 cells, 7 expressions (§7) |

### Scale and detail ceiling (important)
- 134 px tall ≈ the V4 Ricardo. A 1400-px concept is reduced **~10×**. At this size the head is ~20 px, an eye 2–3 px, a fist ~14 px. **Chest hair, stubble texture and denim stitching become noise** — keep them as a few deliberate pixel clusters, not texture.
- Verified: concept C downsampled to 134 px fits with 47 px spare ahead and 47 behind; it reads well at Plaza Altamira (`assets/preview/fitcheck_C/game_plaza_altamira.png`).
- **Reach limit:** fists/feet must stay ≤ **95 px ahead** of the anchor (the V4 punch already reaches 94). If the heavier build needs more reach, do **not** shrink the character — tell the dev thread; the fix is a manifest-only cell change (proposal: 208×176, anchor [96,168]); hitboxes do not depend on art.

## 3. Art rules for every delivered frame

1. **One character only**, full body, nothing cropped (feet, fists and hair inside the canvas).
2. **Background:** transparent (preferred). If the tool cannot: one flat colour (#D8D0CC neutral or pure #00FF00), **no gradient, no vignette, no texture**.
3. **No floor shadow, no ground, no scenery, no text, no logos, no speed lines/impact FX, no dust** — the engine draws its own shadow and effects. (The concepts' floor shadow leaves debris between the boots after cut-out.)
4. **No weapon in hand.** Weapon frames show an empty gripping fist; the engine draws bat/pipe/etc. at the grip point.
5. **Same camera, same lens, same lighting** in every frame: upper-left-front key light, 3/4 view facing right (except `profile`).
6. **Identity locks** (from the approved concepts): slicked-back jet-black hair, short dark stubble, mischievous grin; enormous barrel chest and shoulders; huge arms/forearms; big round beer belly overhanging a **brown leather belt (gold/brass buckle)**; normal thighs; **absurd calves**; blue jeans; **brown lace-up leather boots**; shirtless.
7. **Outline:** 1 sheet-px dark outline (warm near-black, e.g. #1a0e0a, not pure #000) after reduction. Option S: the pipeline re-asserts it.
8. **Palette:** ≤ 64 colours per frame, one shared palette across the sheet: `art/ricardo/palette/v6_palette_v1.json` (48 delivered colours + reserved ivory `#ECE2CE` / `#FAF4E8` for teeth and eye highlights). Never map facial whites to denim; denim stitching = subtle 1-px marks. `tools/pipeline/palette_fix.py` applies these corrections to delivered cells. **V7:** `art/ricardo/palette/v7_palette_v1.json` — **APPROVED canonical V7 palette (2026-11-30)** (64 colours, CIELAB, incl. V7 teeth tone; also `.gpl` for GIMP/Aseprite, `.hex`, swatches). Every V7 frame uses only these colours; `import_anim.py --palette art/ricardo/palette/v7_palette_v1.json` snaps deliveries to it.
9. **Consistency over beauty:** a frame that is gorgeous but a different size or face from its neighbours is rejected by validation.

## 4. Grounding, anchor and motion rules
- **Grounded frames:** lowest boot pixel on y 160 (±2). The anchor x (80) sits **between the feet under the body mass** in idle/stance; in walk/run it is the centre of gravity, so the body does not slide when frames swap.
- **Airborne frames** (`jump`, `jumpkick`, `bellyslam`): do not draw a ground; place the body as if the anchor were the shadow point. The engine adds jump height.
- **Do not bake movement into position:** walk/run frames stay centred on the anchor (the engine moves the character).
- **Attack contact frames** (frame 2 of each attack) must visibly reach the game's hit range, measured ahead of the anchor in **sheet px**: punch 52 · cross 56 · slap 60 · kick 68 · roundhouse 72 · uppercut 56 · mandarria 80 · jumpkick 64 · lipazo 64 · barrigazo 56 · pechazo 48. **Target window: that value to +28 sheet px** (the engine hits an enemy whose *centre* is in range, so the fist may enter the furthest hittable body). Beyond that the art overshoots (enemies just out of range look hit). Hard limit 95.
- **Planted foot continuity:** in grounded attack frames at least one boot must stay where an idle boot is (idle boots centre ≈ x 40 and x 112 in the current V6 fighting idle) — otherwise the foot pops when the attack starts.
- **Belly attacks** (`lipazo`, `barrigazo`, `bellyslam`, `volumen`) are signature moves: the belly leads the silhouette.
- Ricardo **never shows pain** (`bellyhit` is a comedic ripple; he is invincible).

## 5. Animation sequences (exact — 38 animations, 83 frames)
"attack-sync": the frames are stretched evenly across the attack's real duration (column shows that duration). fps animations loop.

| # | Anim | Frames (sheet index) | Timing | Pose / beat | Airborne |
|---|---|---|---|---|---|
| 1 | `reference` | 1 (0–0) | 1 fps | Neutral model-sheet pose, arms relaxed (docs/QA only) |  |
| 2 | `idle` | 2 (1–2) | 3 fps | Default idle: relaxed fighting readiness, breathing (frame 2 = inhale, chest/belly up ~1-2 px) |  |
| 3 | `stance` | 2 (3–4) | 3 fps | Fighting stance: knees bent, lead foot forward, fists up, belly forward |  |
| 4 | `profile` | 1 (5–5) | 1 fps | Strict side view, standing (cinematics/QA) |  |
| 5 | `walk` | 4 (6–9) | 9 fps | Walk cycle: contact, passing, contact (other leg), passing |  |
| 6 | `run` | 4 (10–13) | 13 fps | Run cycle (4): heavy, forward lean, belly bounce |  |
| 7 | `jump` | 2 (14–15) | 4 fps | 1 = launch (crouch-push), 2 = airborne tuck | yes |
| 8 | `land` | 1 (16–16) | 8 fps | Landing squash, knees bent |  |
| 9 | `punch` | 3 (17–19) | attack-sync, total 0.20s | Jab: 1 wind-up, 2 FULL extension (contact), 3 recover |  |
| 10 | `kick` | 3 (20–22) | attack-sync, total 0.32s | Front kick: chamber knee, FULL extension (contact), retract |  |
| 11 | `lipazo` | 3 (23–25) | attack-sync, total 0.48s | Belly bump: wind-up lean back, belly thrust forward (contact), recover |  |
| 12 | `cross` | 3 (26–28) | attack-sync, total 0.24s | Rear-hand cross: wind-up, extension with torso rotation, recover |  |
| 13 | `slap` | 3 (29–31) | attack-sync, total 0.42s | Open-hand backhand slap: raise, swing through (contact), follow-through |  |
| 14 | `roundhouse` | 3 (32–34) | attack-sync, total 0.42s | High roundhouse: chamber, extension at head height (contact), recover |  |
| 15 | `jumpkick` | 1 (35–35) | attack-sync, total 0.60s | Airborne flying kick, leg fully extended | yes |
| 16 | `uppercut` | 3 (36–38) | attack-sync, total 0.42s | Crouch-load, rising uppercut fully extended overhead (contact), settle |  |
| 17 | `mandarria` | 2 (39–40) | attack-sync, total 0.52s | Two-fist overhead hammer: raised high, smashed down in front (contact) |  |
| 18 | `pechazo` | 2 (41–42) | attack-sync, total 0.46s | Shoulder/chest charge: lean-in, lunge (contact) |  |
| 19 | `barrigazo` | 2 (43–44) | attack-sync, total 0.62s | Running belly ram: thrust, held thrust |  |
| 20 | `bellyslam` | 1 (45–45) | attack-sync, total 0.90s | Airborne belly-flop, body horizontal, falling | yes |
| 21 | `batatazo` | 3 (46–48) | attack-sync, total 0.62s | Spinning calf kick: wind-up, spin with leg out, recover |  |
| 22 | `terremoto` | 2 (49–50) | attack-sync, total 1.15s | Ground stomp special: knee lifted high, stomp (impact) |  |
| 23 | `nacional` | 3 (51–53) | attack-sync, total 2.30s | Super: power-up pose, peak flex, finishing strike |  |
| 24 | `volumen` | 2 (54–55) | attack-sync, total 1.25s | Special: inhale (chest/belly swell), release (expand) |  |
| 25 | `weapon` | 3 (56–58) | attack-sync (weapon swing) | Weapon swing, EMPTY gripping fist (weapon drawn by engine): raised, swing through, follow-through |  |
| 26 | `flex` | 2 (59–60) | 4 fps | Double-biceps flex (2 alternating beats) |  |
| 27 | `pat` | 2 (61–62) | 7 fps | Pats his own belly (2-beat loop) |  |
| 28 | `scratchb` | 2 (63–64) | 8 fps | Scratches belly (2-beat loop) |  |
| 29 | `belly` | 1 (65–65) | 2 fps | Proudly looks down at his belly |  |
| 30 | `breath` | 2 (66–67) | 2 fps | Deep breath in / out (idle variant) |  |
| 31 | `laugh` | 2 (68–69) | 8 fps | Big belly laugh, shoulders shaking (2-beat loop) |  |
| 32 | `watch` | 1 (70–70) | 2 fps | Checks wrist (no watch needed) - impatient |  |
| 33 | `yawn` | 1 (71–71) | 2 fps | Yawn, arm stretched up |  |
| 34 | `stretch` | 1 (72–72) | 2 fps | Arms-up stretch |  |
| 35 | `salsa` | 4 (73–76) | 5 fps | Salsa dance loop (4) |  |
| 36 | `victory` | 2 (77–78) | 4 fps | Victory pose loop (2) |  |
| 37 | `bellyhit` | 2 (79–80) | 10 fps | Takes a hit to the belly: belly ripples, NO pain (2 frames, comedy) |  |
| 38 | `relaxed` | 2 (81–82) | 2 fps | Casual idle, weight on one leg (2-frame loop) |  |


The table is the **live V4 layout**. V6 may add frames per animation (approved 2026-11-30: do not artificially restrict to 83); the manifest decides count and timing (`fps`, `durations`, or `syncWeights` for attacks).

**Idle semantics (engine, implemented):** `idle` = fighting idle (combat, hostiles near, just after attacking); `relaxed` = calm idle after ~5 s without combat, with personality reactions every ~3.5 s; optional one-shot `to_relaxed` / `to_fight`; `stance` = menus only.

## 5b. Timing, repeated frames and sequences (manifest — no duplicate images)
Each animation in `timing.json` (per batch) / the manifest may use:
| Field | Meaning |
|---|---|
| `fps` | uniform frame rate (default) |
| `durations` | seconds per sequence step, e.g. `[0.45, 0.35, 0.35, 0.55, 0.35, 0.35]` (a 2.4 s breathing cycle); overrides `fps` |
| `d` on a frame object | per-frame seconds (alternative to `durations`) |
| `sequence` | playback order over the delivered cells (1-based), e.g. `[1, 2, 3, 4, 4, 5, 6, 6]` — **repeats and holds reuse the same cell**; each image is stored once |
| `loop: false` | play once and hold the last step |
| `syncWeights` | attacks only: relative length of each frame within the real attack duration (put the contact frame on the hit window) |
**Approved default breathing timing (V7, 2026-11-30):** fighting `idle` ≈ **2.4 s** per cycle, `relaxed` ≈ **3.0 s** per cycle (`art/ricardo/timing/v7_defaults.json`; applied by `sheet.py assemble --timing-defaults` when a batch gives no explicit durations — weighted holds at inhale peak / exhale rest for 6 steps, otherwise an even split). Alternative kept in the lab: 2.8 s sequence with holds `[1,2,3,4,4,5,6,6]`. Refine after the revised artwork lands.
Deliver each distinct image once (`ricardo_<anim>_<NN>.png`) and describe holds / ping-pong / repeats with `sequence` + `durations`. Grip points follow the cell (`hands.json` keys `<anim>_<NN>`). The validator rejects a `durations`/`syncWeights` list whose length differs from the sequence and any duration ≤ 0. The lab shows sequence position, cell number and step duration (`3/8 c14 450ms`) and the cycle length.

## 6. Naming and folders

```
art/ricardo/concepts/v6/approved/   approved concept references (read-only)
art/ricardo/sources/<batch>/        raw deliveries, never edited          e.g. sources/vs01/ricardo_punch_02.png
art/ricardo/wip/<batch>/            pipeline output under review           (cells + preview_<batch>.png)
art/ricardo/production/v6/          APPROVED cells only (source of the live sheet)
assets/preview/<batch>/             preview sheet + manifest + validation + in-game shots (not live)
assets/sprites/ricardo.png          LIVE sheet — replaced only after approval
```
- **Frame file name:** `ricardo_<anim>_<NN>.png` — anim exactly as in §5, `NN` = 1-based frame within that animation, 2 digits. Example: `ricardo_kick_02.png` = kick contact frame.
- **Batches** (`<batch>`): `vs01`, `vs02`… (vertical slices), then `set01`… Never overwrite a delivered file: re-deliveries go in a new batch.
- Optional per-batch `notes.md` (tool, settings, seed, which concept used).
- **Portraits:** `ricardo_portrait_<expr>.png`; **cinema panels:** `cinema_<id>.png` (ids in §7).

## 7. Portraits and cinematic panels (later batches)
- **Portraits:** 80×80 (or 320×320 = 4×), head + shoulders, 3/4 facing right, expressions `smirk serious laugh sad hungry yawn shout`. Shown at **34 px (HUD)** and **44 px (dialogue)** — must read at 34 px. Transparent or flat background.
- **Cinema panels:** 16:9, deliver **1536×864** (shown at 768×432); ids `c1_caracas c2_office c3_apartment c4_tv c5_face c5_belly c5_fists c5_calves c6_title p_alcalde p_secretaria`. Keep the bottom ~30% free of key detail (dialogue box). The engine pans/zooms up to 1.5× inside a panel — leave margin.
- **Size budget** (the game is one self-contained HTML, images are embedded base64 ≈ +33%): sprite sheet PNG ≤ 1.5 MB; each panel ≤ 300 KB (PNG-8 or JPEG q85).

## 8. Acceptance pipeline (dev thread)

```
python3 tools/pipeline/import_art.py SRC.png --pose kick --canvas 1024 --out art/ricardo/wip/vs01/ricardo_kick_02.png   # Option S, guide canvas
python3 tools/pipeline/import_art.py SRC.png --pose kick --scale 0.0948 --out ...    # Option S, scale locked to the batch idle report
python3 tools/pipeline/import_anim.py art/ricardo/sources/<batch>/ --anim idle --batch <batch> --fps 8   # transparent frames, one shared scale/offset
python3 tools/pipeline/preview.py --batch vs01
python3 tools/pipeline/sheet.py validate --manifest assets/preview/vs01/manifest.json --key ricardo_exp
```
`preview.py --batch <batch>` assembles the cells as `characters.ricardo_exp` next to the untouched live sheet and builds `dist/preview_<batch>.html`: it opens in the **animation lab** (Plaza Altamira / Chacao / interior / flat; V4 | V6 | side by side; pause, frame step, speed, onion skin, guides with anchor, ground, 67-px height line, hit range and grip point; zoom 1–3×). Several batches can be compared in one build (`--batch a:LABEL --batch b:LABEL ...`, sheets `ricardo_exp`, `ricardo_exp2`, …); JUGAR plays the real game with the selected sheet; **F2 cycles live V4 and every experimental sheet** during play. Previews alias undelivered standing/personality animations to the batch's own idle, and an undelivered `run` to the batch's walk at the engine's speed ratio (135/72). The lab **treadmill** (CINTA / T) scrolls the ground at the real walk (72) / run (135) game px/s to expose foot sliding.
**Locomotion rule:** in walk/run frames the planted boot must move backwards inside the cell by world speed × frame duration (walk: 144 sheet px/s ⇒ 14.4 px per 0.1 s). Uneven spacing cannot be fixed by a uniform frame rate; foot-matched `durations` are the fallback. Live builds have no V6 sheet and open the lab only via `#lab`.
Batch import of transparent frames: `import_anim.py <dir|strip.png> --anim idle --batch <batch> [--strip 6] [--fps 8]` (one shared scale + offset, shared palette, loop GIF, drift report). Longer animations (e.g. 6-frame idle) are allowed in previews (`--allow-extend`, `timing.json`); the live contract stays 83 frames until a change is approved.
Complete per-frame inventory: `art/RICARDO_FRAME_INVENTORY.md|csv|json`.

**Automatic rejection:** wrong cell size · semi-transparent pixels · touching the cell edge · feet off the ground line (grounded anims) · standing height outside 134±8 · grip point outside the cell · structure/order mismatch. **Warnings:** > 64 colours · attack contact frame shorter than the hit range or more than 14 game px beyond it · grounded attack with no boot where an idle boot is (foot pop) · feet moving > 2 px across a standing loop.

**Human approval gates:** (1) vertical slice: idle, stance, punch contact, kick contact → (2) full idle loop → (3) remaining sets. Only after approval are cells copied to `art/ricardo/production/v6/` and assembled into `assets/sprites/ricardo.png`.

## 9. Vertical slice 1 — exact deliverable (`vs01`)
| File | Pose |
|---|---|
| `ricardo_idle_01.png` | idle, exhale |
| `ricardo_stance_01.png` | fighting stance |
| `ricardo_punch_02.png` | jab, full extension (fist ≈ 52 px ahead of anchor; ≤ 95) |
| `ricardo_kick_02.png` | front kick, full extension (boot ≈ 68 px ahead; ≤ 95) |
Then `vs02`: `ricardo_idle_01/02.png` (the full 2-frame idle loop as specified), plus `ricardo_stance_02.png`.
