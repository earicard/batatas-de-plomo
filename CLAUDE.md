# CLAUDE.md — RICARDO: BATATAS DE PLOMO

Retro 2D beat 'em up set in Altamira/Chacao, Caracas. "Un hombre. Dos batatas. Cero consecuencias."

## Permanent rules (never break)
- RICARDO NO RECIBE DAÑO. hp = Infinity; enemy hits only trigger `ricardoHit()` comedy (clang, attacker hurts hand, deadpan line). Never add damage/death/stun to Ricardo for balance.
- Ricardo: always shirtless, jet-black slicked hair, barrel chest, blue jeans, white sneakers, ABSURD calves (`CW` row widths in src/04_sprites.js). Cosmetics must not change this.
- Title "BATATAS DE PLOMO" is never translated. Spanish (Caraqueño) first; every string is `"es|en"` and goes through `tr()` / `T()`.
- Cartoon slapstick only: no blood/gore; characters go unconscious (stars/Z) and recover or flee. No score for hitting civilians.
- Real businesses are scenery only; all villains/gangs are fictional.
- Pixel art is generated in code (5x7 bitmap font with accents, rect-based sprites at 384x216, nearest-neighbor). Music is original pattern data synthesized with Web Audio — never copy existing melodies.

## Workflow
Edit `src/*.js` → `python3 build.py` (concatenates src in name order into `shell.html` → `dist/index.html`) → run `test/*.py` (Playwright) → commit → republish `dist/index.html` to the claude.ai artifact (slug ad2ea3d7-98fd-4a05-add9-b925ea2d7324) with publish_files. Debug hooks in the page: `window.__G` (state) and `window.__B` (enterScene, startMission, spawnGroup, ...).

## Modules
1. 01_core — utils, bitmap font (`GL` glyphs + `ACC` accents), input (keyboard/gamepad/touch → `IN`, `inPress`, `inHeld`, `buffered`)
2. 02_audio — synth (`INST`, `DRUM`, `SFX`) + 16-step pattern sequencer; `TRACKS` = data-driven songs
3. 03_text — `UI` strings, `L` comedy pools by category, `QA` setup/punchline pairs, `SIGNS`, `SLOGANS`, `TIPS`, `ANNOUNCE`
4. 04_sprites — `drawRicardo`, generic human rig (`drawHuman`, `mkPerson` presets, `mkEnemyLook`, `mkBossLook`), vehicles/animals, `WEAPONS`, `PROPS`
5. 05_world — Ávila/skyline/street prerender (`buildStreet`; Chacao 0–1280, Av. Miranda 1280–2560, Altamira 2560–3840), `buildInteriors`
6. 06_entities — `ATK` attack table, player update/combat, enemy AI (`ETYPES`), civilians, bosses (`BOSSES`)
7. 07_game — state `G`, scenes/doors, comedy engine (`say`, `runTalk`), interactions, `MISSIONS`, `ACH`, `EVENTS`, rendering, HUD, menus, intro, main loop
8. 08_touch — touch pad/buttons + responsive layout; `shell.html` holds CSS

## Conventions
- Extend data tables (WEAPONS, PROPS, ETYPES, BOSSES, MISSIONS, TRACKS, L pools) instead of adding engine code.
- Regression checks after any change: no console errors; `__G.p.hp === Infinity` after taking hits; enter/exit an interior; finish a mission; 60 FPS. Keep PROGRESS.md and TODO.md current.
