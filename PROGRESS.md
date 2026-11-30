# PROGRESS — Batatas de Plomo

Last update: 2026-11-29 · **Version 2.0** (artifact version 1796005370-0dab, public link)

## v2.0 (verified in headless Chrome: 0 console errors, 60 FPS, Ricardo hp stays Infinity)
- **Ricardo redesign:** heavyweight strongman — barrel chest, prominent beer belly ("senda lipa", no six-pack), giant calves, thick neck, big fists. Belly jiggles on walk/run/land/when punched. New idles: hands on belly, belly pat, belly scratch, deep breath, look at belly, laugh. Expressive faces (smirk/serious/shout/laugh/sad/hungry/yawn) and an HUD portrait that changes with the situation.
- **Sprite pipeline:** every character is rendered once per pose into a cached canvas with a deliberate dark pixel outline (src/04a_ricardo.js `sprite()`); white hit-flash silhouettes. NPCs got eye whites, hair highlights, torso shading, hands, more height/width/belly variety and gait speed. Bosses are larger; Temu has a sculpted six-pack and tiny legs.
- **New attacks:** Lipazo (Down+K), Barrigazo Nacional (Run+K), Lipa de Plomo (in air Down+K, shockwave), Volumen Permanente (Shift+L, costs 40), La Santísima Trinidad (Pechazo → Lipazo → Batatazo within 2.5 s), Rebote Caraqueño (enemy punches bounce off the belly; attackers sometimes fall over).
- **Combat feel:** attack input buffering (keeps the direction held at press time), same-frame direction taps, bigger starburst impact graphic, longer hitstop, camera zoom pulses on big moves, enemies spin on launches, flying enemies smash props, "¿¡Qué!?" disbelief on getting up.
- **Bug fixed:** props had no `z`, so `Math.abs(p.z - e.z)` was NaN and directional attacks never hit props. Ordinary punches now break props; the Susy mission completes.
- **Caracas:** whole obelisk visible, distant blue ridge behind El Ávila plus forest texture and drifting clouds, overhead cables, traffic lights, tropical bushes/flowers, parked motorbikes, manholes/drains, more palms, Malta/Cocosette/Polar ads.
- **Interiors:** new Tasca El Despecho (bartender "¿Otra Polar?", jukebox unlocks Caracas de Noche, dominoes, arcade); bakery bread baskets/trays, gym treadmills/barbell/"DEFINICIÓN OPCIONAL", Arturo's trays/"COMBO LIPA".
- **Systems:** Metro fast travel Chacao ↔ Altamira (after the turnstile gag); versioned world save (scene, position, weapon + durability, active mission/step, coffee, day, score) with autosave every 15 s and on scene changes; Continue restores it safely.
- **UI:** portrait HUD, mission tracker hidden during dialogue, district banner moved low, announcements moved below the tracker, touch labels follow ES/EN, a touch Run button.
- **Audio:** 4 new tracks (Senda Lipa Funk, Gaitas de Plomo, Caracas de Noche, La Santísima Trinidad) — 12 total; night music; boing/pat/eat SFX.
- **Humor:** ~60 new bilingual lines (lipa jokes, QA punchlines, Temu rivalry "dos por ciento de pierna"), 8 new slogans, 9 tips, new stats sheet, 15 new achievements (32 total). Eating gives a 10 s COMBO X2.

## Still from v1
Title + intro, 3 districts, 7 interiors, 19 weapons, 6 enemy types, 2 bosses, 6 missions, 12 city events, map, pause, jukebox, gamepad, touch.

## Known limitations
- Characters are still built from rectangles in code (now outlined and better shaded), not hand-drawn sprite sheets; internal resolution is still 384x216.
- Only two Metro stations; no side streets yet (world is one long street with a wider walk band).
- El Alazán, Miga's, Centro San Ignacio stores, pharmacy not enterable.
- Belly-bounce enemies don't drop carried objects (enemies carry none).
