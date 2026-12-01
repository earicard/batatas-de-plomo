# CLAUDE.md — RICARDO: BATATAS DE PLOMO

Retro 2D beat 'em up set in Altamira/Chacao, Caracas. "Un hombre. Dos batatas. Cero consecuencias."

## Permanent rules (never break)
- RICARDO NO RECIBE DAÑO (current build; a future knock-out/wake-up mode is roadmap only, see TODO.md). hp = Infinity; enemy hits only trigger `ricardoHit()` comedy (clang, attacker hurts hand, deadpan line). Never add damage/death/stun to Ricardo for balance.
- Ricardo (V6 identity, approved concepts in `art/ricardo/concepts/v6/approved/`): heavyweight strongman, always shirtless, jet-black slicked-back hair, short dark stubble, mischievous grin, enormous barrel chest/shoulders/arms, big round beer belly ("senda lipa", never six-pack abs) over a brown leather belt, normal thighs, ABSURD calves, blue jeans, brown leather boots. (Live V4 sheet still shows white sneakers until V6 cells are approved.) Cosmetics must not change this.
- Title "BATATAS DE PLOMO" is never translated. Spanish (Caraqueño) first; every string is `"es|en"` and goes through `tr()` / `T()`.
- Cartoon slapstick only: no blood/gore; characters go unconscious (stars/Z) and recover or flee. No score for hitting civilians.
- Real businesses are scenery only; all villains/gangs are fictional.
- Art (V6 decision): character artwork is EXTERNAL raster art (source of truth). Do NOT draw Ricardo (or final character art) with code — Canvas/SVG/coordinate anatomy/procedural pixels are only for placeholders, debugging, VFX and image processing. Dev thread owns the pipeline: `art/ART_SPEC_RICARDO.md` (exact contract), `tools/pipeline/` (import/validate/assemble/preview). Never replace `assets/sprites/ricardo.png` until a preview is approved. V6 direction approved 2026-11-30; **V7 (artwork thread) design APPROVED; A1 breathing idle is the experimental baseline; canonical palette `art/ricardo/palette/v7_palette_v1.json` (APPROVED)** (`art/ricardo/wip/v7_a1_REVIEW.md`); production set not yet — see `art/ART_BATCHES_RICARDO.md`. Never mix V4/V6/V7 frames inside one animation. Manifest timing: `fps`, `durations`, per-frame `d`, `sequence` (repeats reuse cells), `syncWeights` (spec §5b); approved V7 breathing defaults: fighting idle 2.4 s, relaxed 3.0 s (`art/ricardo/timing/v7_defaults.json`). Experimental V7 stays out of production until locomotion + combat art is ready. **Consolidated experimental build: `dist/preview_v7_arcade_p3.html` (V7 Arcade Transformation Preview 3; Previews 1–2 preserved in `releases/`; V7 HUD/dialogue portraits `portraits.ricardo_v7` via `characters.ricardo_exp*.portrait`; CHORO_01 approved — spec `art/ART_SPEC_CHORO_V7.md`, lab refs via `labRefs`; manifest `milestone` boots to the title with V7; batch `art/ricardo/wip/v7_play/`: idle, relaxed, walk, run, jump, land, jab, cross, front kick (inventory `art/ricardo/V7_ANIMATION_INVENTORY.md`; jump/land art follows the physics via `sync: "air"`/`"land"`, physics unchanged) — attack art synced to the unchanged ATK clock via `syncWeights`, contact cell 4 over the damage window). Preview/milestone builds save under `batatas_plomo_v1_v7preview` (never the production key; one-way import). Optional combat feedback `07e_juice` only when `milestone.juice` (F3). Future character scale + contact heights: `art/scale/v7_character_scale.json`; supporting art contract `art/ART_SPEC_SUPPORTING_V7.md` (validator `tools/pipeline/support_sheet.py`).** Idle behaviour: `idle` = fighting (combat/hostiles near), `relaxed` after ~5 s calm (`RELAX_AFTER`, `RELAX_REACTS` in 06_entities). `tools/art/` (V4 code-generated Ricardo + cinema panels) is legacy: it produced the current live sheet and stays as fallback only. Other characters: procedural by default (5x7 bitmap font, outlined rect sprites); logic at 384x216, backbuffer 2x (768x432), nearest-neighbor. External PNG sheets/backgrounds via assets/manifest.json override it (see ASSETS.md) — never copy existing game sprites. Music is original pattern data synthesized with Web Audio — never copy existing melodies.

## Workflow
Edit `src/*.js` (and optional `assets/`) → `python3 build.py` (concatenates src in name order into `shell.html` → `dist/index.html`) → run `test/*.py` (Playwright) → commit → republish `dist/index.html` to the claude.ai artifact (slug ad2ea3d7-98fd-4a05-add9-b925ea2d7324) with publish_files. Debug hooks in the page: `window.__G` (state) and `window.__B` (enterScene, startMission, spawnGroup, startCinema, mayorCall, ...).

## Modules
1. 01_core — utils, bitmap font (`GL` glyphs + `ACC` accents), input (keyboard/gamepad/touch → `IN`, `inPress`, `inHeld`, `buffered`)
2. 02_audio — synth (`INST`, `DRUM`, `SFX`) + 16-step pattern sequencer; `TRACKS` = data-driven songs
3. 03_text (+ 03a_text_v2 for v2 lines) — `UI` strings, `L` comedy pools by category, `QA` setup/punchline pairs, `SIGNS`, `SLOGANS`, `TIPS`, `ANNOUNCE`
4. 04_sprites — generic human rig (`drawHuman`, `mkPerson` presets, `mkEnemyLook`, `mkBossLook`), vehicles/animals, `WEAPONS`, `PROPS`
4b. 04b_assets — external sheets/portraits/background layers, anim-state mapping (`ricardoAnim`, `npcAnim`, `ANIM_FALLBACK`), template exporter
4a. 04a_ricardo — Ricardo v2 sprite (`CW` calves, `BF` belly, `CF` chest arrays), `rHead` expressions, `drawPortrait`, outlined sprite cache (`sprite`, `blitSprite`)
5. 05_world — Ávila/skyline/street prerender (`buildStreet`; Chacao 0–1280, Av. Miranda 1280–2560, Altamira 2560–3840), `buildInteriors`
6. 06_entities — `ATK` attack table, player update/combat, enemy AI (`ETYPES`), civilians, bosses (`BOSSES`)
7. 07_game — state `G`, scenes/doors, comedy engine (`say`, `runTalk`), interactions, `MISSIONS`, `ACH`, `EVENTS`, rendering, HUD, menus, intro, main loop
7b. 07b_v3 — La Castellana + new interiors (`V3_INTERIORS`), connected scenes (`exits`, `parentOf`, `routeX`), bosses mototaxi/trafico/dolar (`BOSS_HOOKS`), missions metromalandro/mototaxi/trafico/pagomovil/reto, `failMission`
5b. 05b_world_v3 — Castellana + San Ignacio/Metro/Alazán/Miga's backgrounds, metro train
7a. 07a_v2 — v2 data hooks (boss rivalry lines, new achievements), `saveWorld`/`loadWorld` (versioned save), `drawImpact`, `portraitEx`
7d. 07d_lab — animation lab (`#lab`, auto in preview builds): V4|V6 side by side, sequences, frame step, onion, guides, hit dummy, treadmill (ground scrolls at walk 72 / run 135 px/s), play-test; `characters.ricardo_exp*` (any number, each with `label`) + `G.artKey`, F2 cycles them (render only)
7e. 07e_juice — optional combat feedback (sparks, speed lines, recoil, dust, layered sound, per-attack hitstop/shake); presentation only, on only in milestone builds with `juice`
7c. 07c_cinema — data-driven cutscene player (`CINEMAS`, `startCinema`, `SPEAKERS`), `MAYOR_CALLS` + `mayorCall()`, schematic metro-style `renderMap()`
8. 08_touch — touch pad/buttons + responsive layout; `shell.html` holds CSS

## Conventions
- Extend data tables (WEAPONS, PROPS, ETYPES, BOSSES, MISSIONS, TRACKS, L pools) instead of adding engine code.
- Regression checks after any change: no console errors; `__G.p.hp === Infinity` after taking hits; enter/exit an interior; finish a mission; 60 FPS. Keep PROGRESS.md and TODO.md current.
