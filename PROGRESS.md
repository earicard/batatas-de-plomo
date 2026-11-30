# PROGRESS — Batatas de Plomo

Last update: 2026-11-29 · **Version 3.0**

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
- No original painted sprite sheets or backgrounds are included yet — the pipeline, templates and fallbacks are ready, the art itself still has to be made (see ASSETS.md).
- Gamepad + simultaneous inputs verified only by code path, not on hardware; touch verified in emulation.
- La Castellana ends at a Palos Grandes barrier; Av. Luis Roche branch not built.
