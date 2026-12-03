# PROGRESS — Batatas de Plomo

Last update: 2026-12-01 · **Version 4.0** (+ V6 art pipeline prep, not yet live)

## Preview 13.1 "Mundo ilustrado" (experimental, 2026-12-03; production unchanged)
- Preview 13 playtested and approved by Ricardo ("great"); 13.1 adds his follow-ups. Prop/weapon intake contract `handoffs/from-engineering/ART_SPEC_PROPS_WEAPONS_V7.md` (outside the repo), render-only path with per-item procedural fallback (`artSheet` / `drawPropSheet` / `drawWeaponSheet`), validator `tools/pipeline/prop_check.py`, `preview.py --props`.
- Intake: PROP_01 V0.1 trash / box / table / chair / barrel / domino (chair, table, domino drawn 1.25x via `tools/pipeline/prop_scale.py`, collision unchanged); `silla` weapon = engineering integration check from the chair cell (stopgap until carried-chair art); CIV_M03 El Abuelito `civ_viejo_v7` bind {fem false, named false}; DOG Batch B Rev3 (dog_c/d/e) on DOG_01_AMBIENT_MAPPING_V1, owner-follow unchanged; Chacao domino players moved to the table ends (392/428 @165).
- Tests: `test/v7_p13.py` keyboard-only route (90/90 on 13.1); `v7_p11` waits on game state (load flake + Carmen race fixed); `v7_p10_1` version-aware dog keys. Full regression on 13.1: 29 PASS, 1 FLAKY (`v7_p7` cam sample under load, passes alone), 0 FAIL. Mechanics differential vs P12 identical. Release `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_13_1.html` (sha256 77fc06ab…, deterministic; scripts `tools/release/previews/p13_1_{compat,native}.sh`).

## Preview 12 "Caracas Viva" (experimental, 2026-12-02; production unchanged)
- Intake: B3 Front Kick Rev2, El Pavito (civ_trendy_v7), illustrated sedan / jeep / por puesto (pixel-exact, own left lettering, lamps, NIGHT-001 214/214); dog Batch B Rev2 validated (runtime deferred); screen-gag art validated only.
- Housekeeping (HQ Sync V5.5): regression harness with exit codes, version-aware expectations and a ≤3-parallel runner (dead mission/run checks repaired; J J J / door / mayor-call test defects explained and fixed); reconciled outstanding issues; isolated render-only NPC/prop scale evaluation (1.35× recommended, not active); readability findings R1–R12; reproducible build scripts and export tool. Review `art/ricardo/wip/v7_p12_REVIEW.md`.

## Preview 11 "Caracas Viva Integration" (experimental, 2026-12-01; production unchanged)
- HQ Sync V5.4 P0 closed: B1 Jab Rev2 + B2 Cross Rev2 (art only, mechanics identical to P10.1 by differential test), ENV_06 Arepera (V1.0 validated, V1.1 active, Operación Tequeño end to end), ENV_04 bakery door V1.1. `test/v7_p11.py` 136/136 + 28/28 (V1.0 eval); NIGHT-001 214/214; full regression on P11 + production; mobile 4x 59.5–61 fps compat. Review `art/ricardo/wip/v7_p11_REVIEW.md`.

## Preview 10.1: ambient resting dogs (experimental, 2026-12-01; production unchanged)
- HQ approved both dog coats for experimental use. Five resting dogs are drawn from data (manifest `dogs`; presentation only). Two placements were moved off interaction spots after testing. `test/v7_p10_1.py` 84/84 on both builds; NIGHT-001 214/214; full regression on P10.1 + production. Jab/Cross Rev 2, the Arepera and the revised doors are not received yet. Review `art/ricardo/wip/v7_p10_1_REVIEW.md`.

## V7 Arcade Transformation Preview 10 "Caracas Viva" (experimental, 2026-12-01; production unchanged)
- Data-driven vehicle sprites with procedural fallback (cars, jeeps, por puestos, motos, bikes; distance-driven wheels, colour variants, `drive_left`, lamp cells after the NIGHT-001 composite, `parked`, experimental `traffic.extra`) + contract `art/ART_SPEC_VEHICLES_V7.md` + validator `tools/pipeline/vehicle_sheet.py`; traffic unchanged without data.
- NPC_01 El Panadero (named NPC via npcSheets, 7 states); DOG_BATCH_A `dog_v7` / `dog_b_v7` on the owner-follow path with distance-driven gait; resting placements proposed (not active); ¡Contra la pantalla! dog art contract only.
- Tests: `test/v7_p10.py` 48/48, `test/v7_vehicles.py` 17/17 ×2, NIGHT-001 214/214, full regression on both P10 builds + production. Review `art/ricardo/wip/v7_p10_REVIEW.md`.

## Preview 9.1 — NIGHT-001 fix (2026-12-01; production artifact unchanged)
- Night lights no longer bleed through characters / cars / props (were added after the sprites). Background tint + emissive lights before the foreground; foreground layer tinted separately; headlights / rain / bubbles as before. `test/v7_night.py` 214/214 on production, P9.1 compat and native (negative control with the old order: 19 failures). Full regression on P9.1 passes. Review `art/ricardo/wip/NIGHT-001_REVIEW.md`.

## V7 Arcade Transformation Preview 9 "Arcade Polish" (experimental, 2026-12-01; production unchanged)
- Native parallax evaluated (separate build): desktop 61 fps, mobile 4x-throttle 38–53 fps vs compat 52–58; 9.1 MB vs 6.2 MB street art, 42.8 vs 13.3 MB decoded → compat stays default. Renderer: visible-column blits, hidden procedural layers skipped.
- Cinema asset keys verified (13/13 + mayor-call portraits); compact location tag for illustrated rooms with painted signs; `npcSheets` for named NPC art; intake guide for jab/cross/kick Rev 2, El Pavito, El Panadero, Arepera; NPC scale investigation (procedural 31–38 px vs V7 48–50; bakery door art undersized). Tests `test/v7_p9.py` (31) + p8/p7/p5 suites on P9. Review `art/ricardo/wip/v7_p9_REVIEW.md`.

## V7 Arcade Transformation Preview 8 (experimental, 2026-12-01; production unchanged)
- CIV_F01 La Señora (6 states, generic señoras only; Carmen / witnesses keep identity via bind `named`), illustrated bakery (ENV_04) and gym (ENV_05) rooms with every interaction intact, V7 mayor/secretary portraits, V1.1 calves/face reveals. Tests `test/v7_p8.py` (43) + v7_p7 (77) + v7_p5 (114) on P8. Review `art/ricardo/wip/v7_p8_REVIEW.md`.

## V7 Arcade Transformation Preview 7 "Caracas Poblada" (experimental, 2026-12-01; production unchanged)
- All three street districts illustrated (compat strips, 6.19 MB); district-aware `region` renderer built + verified (native eval build, not released over budget). B6 roundhouse + B7 jump kick: every basic attack is genuine V7 (15 V7, 10 provisional, no V4). CIV_M01 El Señor (6 states, bound to adult men of role none). V7 intro (9 panels + telephone beats).
- Fixed: preview builds never loaded the intro panels (asset key mismatch since Preview 1); NPC talk/phone/work mapping unreachable. Tests: `test/v7_p7.py` (77), `v7_p5` on P7 (114). Review `art/ricardo/wip/v7_p7_REVIEW.md`.

## V7 Arcade Transformation Preview 6 "Altamira Viva" (experimental, 2026-12-01; production unchanged)
- First illustrated exterior: ENV_01 Plaza Altamira (V1.1 compatibility image, one street extra layer at x 2560; other districts procedural, verified at 11 camera positions); doors / exit / fountain / domino / pigeons / traffic engine-driven on top; night glow clipped off the painting.
- B5 uppercut integrated (genuine V7; contact over 0.10–0.20 s; recovers into A1 Rev 2). Coverage: 13 V7, 12 provisional, no V4. Tests `test/v7_p6.py` (60) + `v7_p5` on P6 (114). Review `art/ricardo/wip/v7_p6_REVIEW.md`.

## V7 Arcade Transformation Preview 5 "Caracas Viva" (experimental, 2026-12-01; production unchanged)
- `dist/preview_v7_arcade_p5.html` (Preview 4 preserved byte-for-byte): no V4 Ricardo cells in V7 mode. Undelivered animations are PROVISIONAL V7 substitutes (`provisional_v7.json`); engine `contact` window keeps the contact pose over each attack's real damage window; per-frame `flip`.
- Integrated B4 slap v1 (genuine V7) and A1 Revision 2 idle (A3 endpoints now pixel-continuous; breathing restarts on frame 1 after a transition).
- Finding: jab/cross/kick were drawn on the A1 Rev 1 stance → visible stance jump against the Rev 2 idle (rebase in the deferred attack revision).
- Coverage matrix + tests: `art/ricardo/wip/v7_p5_REVIEW.md`, `test/v7_p5.py` (114). No supporting-cast or ENV_01 packages delivered yet.

## Preview 4 acceptance + art-department specs (2026-12-01; production and P4 unchanged)
- Preview 4 preserved in `releases/`. New specs for the artwork department: `art/ART_SPEC_CIVILIANS_V7.md` (cell 176×128 anchor [80,120], heights, engine states → anim names, minimum set idle/walk/talk/flee/hurt/ko, per-shop sheets, variants, fallback), `art/ART_SPEC_DOGS_V7.md` (stand/walk/rest only), `art/ART_SPEC_ENVIRONMENTS_V7.md` (Plaza Altamira reference, layer ids, parallax, door x positions, walkable band, authenticity requirement); `art/ART_SPEC_CHORO_V7.md` §9 (C1 kept; walk fix, C2/C3).
- Engine prep only (render; no new mechanics): `sheetKey` honours `e.sheet`, `lookKind`, `"variants"`; civilians get `talk`/`phone`/`work` anims (fallback idle); locomotion anims with `"speed"` scale playback to the actual walk/flee speed; `drawDogSheet` (`dog`/`dog_v7`, stand/walk/rest) with procedural fallback. Regression: all V7 + core suites pass; hp stays Infinity.

## V7 Arcade Transformation Preview 4: first fully illustrated fight (experimental, 2026-11-30; live unchanged)
- `dist/preview_v7_arcade_p4.html` (Preview 3 kept in `releases/`): CHORO_01 C1 (23 cells) as `characters.choro_v7`, used for every choro while V7 art is active (F2 = live choros). All states drawn from the sheet; strike contact held 0.12 s into `ouch` (presentation only); 4-enemy fights at 61 fps.
- A3 transitions integrated (`to_relaxed` 570 ms / `to_fight` 260 ms, shared bank via `cells_from`); interruptible, no input delay.
- Contact vs the real choro: current jab/cross above the head, kick on the face. Definitive revision: jab 38–42, cross 34–39, kick 23–30 game px. Lab V7 view draws the real choro with measured body zones.
- Environmental authenticity requirement recorded (documentation only). Review `art/ricardo/wip/v7_p4_REVIEW.md`; test `test/v7_p4.py` (21).

## V7 Arcade Transformation Preview 3 (experimental, 2026-11-30; live unchanged)
- `dist/preview_v7_arcade_p3.html` (Preview 2 kept in `releases/`): V7 HUD + dialogue portraits (7 expressions, contextual; `shout` now used for big attacks), A3 transition timing recorded (570 / 260 ms; cells pending), CHORO_01 approved concept as lab contact references (`tools/pipeline/concept_ref.py`), full choro engineering spec `art/ART_SPEC_CHORO_V7.md`.
- Engine for illustrated enemies: lying/airborne states by name, `NPC_FALLBACK` (required set never drops to procedural art), one-shot NPC animations timed by state, `kodHead`. Review `art/ricardo/wip/v7_p3_REVIEW.md`; test `test/v7_p3.py` (21).

## V7 Arcade Transformation Preview 2 (experimental, 2026-11-30; live unchanged)
- **A2 relaxed + A6 jump/land integrated** (`art/ricardo/wip/v7_a2a6_REVIEW.md`): relaxed 3.0 s breathing (reactions alias to it); jump cells driven by real vz (`sync: "air"`), land synced to touchdown (`sync: "land"`, `LAND_T` 0.18) — physics unchanged (`JUMP_VZ` 230 named, not changed); `test/v7_a2a6.py` (26). Consolidated V7: idle, relaxed, walk, run, jump, land, jab, cross, front kick (`art/ricardo/V7_ANIMATION_INVENTORY.md`).
- `dist/preview_v7_arcade_p2.html`: same V7 art/timing/mechanics as Preview 1 (preserved: tag `v7-arcade-preview-1`, `releases/`).
- Lab character-scale test (ESCALA / H: dummies 37–60 px, contact point from the sheet pixels, body zones, DMG edge); recommended scale + revised contact heights (`art/scale/v7_character_scale.json`, review `art/ricardo/wip/v7_arcade_p2_REVIEW.md`).
- Optional combat feedback `src/07e_juice.js` (preview only, F3): sparks, speed lines, kick ring, recoil, dust trails, layered sound, per-attack hitstop/shake; mechanics identical.
- Fixes (production too): one Escape skips Operación Batata + bakery intro (world still initialised, no input leak); timed missions restore the exact saved time (valid / expired / missing / invalid).
- Preview saves isolated (`batatas_plomo_v1_v7preview`) + one-way "Importar progreso".
- Supporting-art manifest: `portraits.<who>`, `characters.ricardo_exp.portrait` (V7 HUD portrait), NPC sheet `height`; contract `art/ART_SPEC_SUPPORTING_V7.md`; validator `tools/pipeline/support_sheet.py`.
- Tests: `v7_p2` (37), `v7_scale`, `v7_support`; `v4_cine` updated for the single skip.

## V7 Arcade Transformation Preview 1 (experimental, 2026-11-30; live unchanged)
- `dist/preview_v7_arcade_p1.html` (standalone, boots to the title with V7 Ricardo; manifest `milestone`; F2 = V4; `#lab` = lab): V7 idle, walk, **run (A5)**, **jab (B1)**, **cross (B2)**, **front kick (B3)**; everything else whole live V4 animations.
- Attack art synced to the unchanged `ATK` clock with `syncWeights`; contact cell 4 on screen for every display frame of every damage window (jab/cross/kick), hp drops on cell 4. Run: foot-matched durations (net slide ≈ 0 vs 2.3 game px at 70 ms; speed 135 unchanged).
- Pipeline: `preview.py --milestone`, timing-override check, validator contact frame from `syncWeights` + window, intentional run flight frames; lab sequences jab×3, walk>jab>walk; `__B.hitBox`, `__B.labAnims` debug hooks.
- Tests: `test/v7_jab.py` (34), `test/v7_arcade.py` (28), `test/v7_run.py` (26); captures `test/v7_jab_shots.py`, `test/v7_run_shots.py`. Reviews: `art/ricardo/wip/v7_b1_b2_REVIEW.md`, `art/ricardo/wip/v7_b3_a5_REVIEW.md`.

## V7 Batch A4 walk integrated (experimental, 2026-11-30; live unchanged)
- 8-frame V7 walk with root alignment (vertical shift) and foot-matched durations (0.77 s; mean slide 0.56 game px vs 3.3 at 10 fps); run aliases the walk at 135/72 speed; walk grips measured.
- Lab treadmill; fps comparison build (8–12 fps); `test/v7_walk.py` (17 gameplay/transition checks) + gameplay video. Review: `art/ricardo/wip/v7_a4_REVIEW.md`.

## V7 defaults approved (2026-11-30; live unchanged)
- `v7_palette_v1` APPROVED for all V7 batches. Breathing defaults: fighting idle 2.4 s, relaxed 3.0 s (`art/ricardo/timing/v7_defaults.json`, `--timing-defaults`; aliased relaxed gets its own timing); 2.8 s holds variant kept in the lab. Preview `dist/preview_v7_current.html`. Waiting for A1 Revision 2.

## V7 palette + timing (2026-11-30; live unchanged)
- V7 design approved; canonical V7 palette approved (`v7_palette_v1.json` + `.gpl`/`.hex`/swatches); `import_anim.py --palette`.
- Manifest: variable durations (`durations` / per-frame `d`), `sequence` with repeated cells stored once; engine returns the sequence position so lab, onion skin and grips stay correct; validator checks timing lengths.
- A1 timing variants 0.86 s / 2.4 s / 3.0 s / 2.8 s-with-holds (`dist/preview_v7_a1_timing.html`); `test/v7_timing.py` verifies engine timing within 10 ms.

## V7 Batch A1 integrated (experimental, 2026-11-30; live unchanged)
- V7 fighting breathing idle (6 frames, 7 fps) in three variants (original colours, V6 palette, proposed V7 palette) vs V4 and V6 in the lab and in gameplay. Review: `art/ricardo/wip/v7_a1_REVIEW.md`.
- Multi-sheet experimental support (`ricardo_exp*` + labels, `G.artKey`, F2 cycles, lab "all" view); preview idle-alias for undelivered standing/personality animations; validator ignores aliases and checks planted feet only for delivered animations.
- Proposed V7 palette (64 colours, CIELAB k-means, ΔE 1.92 vs original, least flicker).

## V6 approved as baseline (2026-11-30, repo only; live artifact unchanged)
- Fighting/relaxed idle behaviour in the engine (presentation only): fighting idle near hostiles / in combat, relaxed after ~5 s calm with personality reactions, optional `to_relaxed` / `to_fight` transitions.
- Canonical V6 palette (+ reserved ivory) and `palette_fix.py`: teeth fixed (frames 3–5; frame 2 was hair sheen), stitching streaks muted.
- Lab: transition sequences (idle>walk>run>idle, idle>jab>cross>kick>idle, idle>lipazo>batatazo>victory, idle>relaxed>pat>idle), hit dummy at max hit distance, wrapping buttons.
- Preview `v6_temp1`: temporarily approved frames, punch→cross, no animation mixes V4/V6. Remaining art: `art/ART_BATCHES_RICARDO.md`.

## V6 vertical slice 1 under review (repo only; live artifact unchanged)
- Animation lab (`src/07d_lab.js`, `#lab` or automatic in preview builds) + `characters.ricardo_exp` experimental sheet with F2 V4/V6 switch (render only; gameplay untouched). Optional `syncWeights` per attack animation.
- Pipeline: `import_anim.py` (batch transparent frames/strips, shared scale/offset/palette, loop GIF), `sheet.py` extended (experimental assembly, longer animations, overshoot + planted-foot checks), `inventory.py` (83-frame inventory md/csv/json).
- Received + stored: idle_v1 (6-frame fighting idle study), combat_v1 (relaxed, punch contact, kick contact). Review: `art/ricardo/wip/vs01/REVIEW.md`. All pass the hard contract; loop drift 9/7 px, punch overshoot, kick planted-foot pop reported.
- Found: live V4 punch/slap art also overshoots the hit range.

## V6 art pipeline prep (repo only; live artifact unchanged)
- Art direction change: external raster art is the source of truth; code-drawn Ricardo is retired (kept as fallback). Concepts A/B/C stored as approved references in `art/ricardo/concepts/v6/approved/`.
- Contract audited and frozen in `art/ART_SPEC_RICARDO.md` (176×168, density 2, anchor [80,160], 83 frames/38 anims, binary alpha, 134±8 px standing height, reach ≤95 px ahead, contact ranges, naming, folders, approval gates).
- `tools/pipeline/`: `import_art.py` (bg/shadow removal, crop, area-downsample, palette, outline, anchor alignment, clipping report), `sheet.py` (split/assemble/validate; round-trip of the live sheet is byte-identical; live sheet passes), `preview.py` (isolated `dist/preview_<batch>.html` + contact sheet + in-game shots), `make_templates.py` (guide canvases). `build.py --out`.
- Fit check: concept C at live scale fits the cell (47 px spare each side) and reads well at Plaza Altamira.
- **Bug found + fixed in repo:** V4 per-frame grip points were anchor-relative but read as cell coordinates → weapons drawn ~125 game px above Ricardo. Data converted to cell coordinates; generator fixed. Not yet republished.


## v4.0 (verified in headless Chrome: 0 console errors, 60 FPS, Ricardo hp stays Infinity)
- **Ricardo redesign:** new raster art engine (`tools/art/raster.py`: shaded ellipsoids/capsules, banded palette ramps, Bayer dithering, outline) and a definitive Ricardo (`tools/art/ricardo.py`): three-quarter view, barrel chest with pec planes, a round belly that sits *in* the torso and overhangs the belt (no more arm-like lump), slim thighs + absurd posterior calves, slicked hair, jeans, white sneakers. Acceptance renders: `test/art/accept.png` (reference, stance, profile, punch, kick, Lipazo).
- **Manifest populated:** `assets/sprites/ricardo.png` (83 frames: idle/walk/run/jump/all attacks and specials/reactions/victory) + `ricardo_portraits.png` (7 expressions). Used in gameplay, title, pause, ult overlay, HUD portrait and dialogue boxes. Procedural sprite remains the fallback.
- **OPERACIÓN BATATA:** illustrated opening (11 panels in `assets/cinema/`, all original raster art): Caracas 1993 panorama, TV news, mayor's office, Ricardo's apartment call ("¿Se fue la luz?" … "Se prendió el peo."), "¿Con qué?" gag, belly/fists/calves/face close-ups, title reveal over Plaza Altamira ("MUCHO PECHO. SENDA LIPA. BATATAS DE PLOMO."), then the bakery intro as tutorial. Original theme "Operación Batata" (unlocks in jukebox).
- **Cinematic system** (`src/07c_cinema.js`): shots with bg/zoom/pan/transitions/captions/sfx/music/silence, lines with speaker portraits, typewriter, punch-zoom, flash, shake, per-line auto-advance, safety auto-advance, skip (ESC/P/gamepad START/touch SKIP), anti-leak input guard. Plays on New Game only; "Ver intro" replays it from the title.
- **Mayor calls:** after each mission the corner payphone rings; 8 short exchanges with the mayor/secretary (portraits).
- **Map:** schematic metro-style map with colour-coded districts, La Castellana branch, metro line + stations, every venue (non-overlapping labels with leader lines), objective star, pending boss markers, legend.
- **Fixes:** timed steps (boss timer, combo challenge) now saved and resumed (`timer` in MD_KEYS, min 10 s on restore).
- **Tests:** `test/v4_cine.py` (full watch, skip immediately/halfway, advance, new game again, continue, replay, language, sound off, touch tap/skip, START, mayor call) and `test/v4_nav_save.py` (walk-only navigation through every transition + metro ride, timed-boss save/continue).


## v3.0 (verified in headless Chrome: 0 console errors, 60 FPS, Ricardo hp stays Infinity)
- **Art pipeline:** `assets/manifest.json` + PNG sprite sheets (frames, fps or per-frame durations, attack-synced anims, anchors, facing/flip, weapon grip points, per-frame overrides), Ricardo portraits, and background layers per scene (replace sky/clouds/avila/skyline/street/room or add extra and foreground layers with parallax). `build.py` embeds images as data URLs; procedural art is the fallback. `tools/export_templates.py` exports a paint-over Ricardo sheet (34 anims, 2x density) + manifest and every background layer. Verified end-to-end with a recolored test sheet (`test/assets/`).
- **Rendering:** 2x backbuffer (768×432) while gameplay stays 384×216, so density-2 art keeps full detail. Procedural art looks the same as v2 (no fake "upscale" claim).
- **World:** connected-scene system (walk off the end of Altamira → **La Castellana**, a 1920 px side street with Plaza La Castellana, El Alazán, Miga's, residential towers, Palos Grandes barrier). New enterable: **Centro San Ignacio** (mall atrium, escalator gag), **Metro station** (ticket booth, turnstiles, escalator, platform, animated train you can ride to Chacao), **El Alazán**, **Miga's**. 12 interiors total.
- **Bosses:** El Rey del Mototaxi (rides his bike in charges, haggles mid-fight), El Señor del Tráfico (drops cones, sends cars, health bar stalls during "HAY TRÁFICO" then catches up), Don Dólar Paralelo (bar shows a live exchange rate, random "DEVALUACIÓN x2").
- **Missions (new objective types):** Metro Malandro (protect a tres leches cake across 2 waves), Tarifa Dinámica (90 s timed boss), La Cola Eterna (boss), El Peo del Pago Móvil (3-witness mystery across Miga's/Arturo's/Tasca, then boss), Reto del Tronco (15-hit combo in 40 s). 11 missions total; failure resets cleanly.
- **Save v3:** destroyed props and item positions per scene, active mission with step data (remaining enemies, boss HP/phase, ambush progress, witnesses found, cake HP/wave, shirt mission restarts in the boutique), reward double-claim guards. Reads v2 saves.
- **UI/input:** speech bubbles stack without overlapping each other or the HUD; paged pause pages (up/down, tap halves), windowed jukebox; touch Run button no longer overridden by the stick; NPC talk beats item pickup when both are in reach; mission timers, cake meter, boss gimmick readouts.
- **Music:** La Santísima Trinidad now plays its theme as a 2-bar stinger and returns to the previous track.

## Known limitations
- Ricardo and the cinematic are original procedural *raster* art (generated by code, 16-bit look): clearly better than v3 but not hand-painted commercial pixel art; the chest still reads a bit lumpy. Enemies, NPCs, bosses and backgrounds are still the simpler procedural style — no external sheets for them yet (see ASSETS.md).
- Gamepad + simultaneous inputs verified only by code path, not on hardware; touch verified in emulation.
- La Castellana ends at a Palos Grandes barrier; Av. Luis Roche branch not built.
