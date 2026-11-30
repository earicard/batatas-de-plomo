# PROGRESS — Batatas de Plomo

Last update: 2026-11-29 · Build v0.1 · Phases 1–3 largely done, parts of 4.

## Working (verified in headless Chrome: 0 console errors, 60 FPS, Ricardo hp stays Infinity)
- Title screen (animated, rotating slogans, ES/EN toggle), skippable intro cinematic (choros, calf zoom, bass riff, title flash)
- Street: Chacao (Mercado, Plaza Bolívar, Iglesia San José, Metro Chacao, arepera, licorería), Av. Francisco de Miranda (gym, boutique, Centro San Ignacio, Arturo's, billboard, bus stop), Altamira (Edificio Altamira, Plaza Francia obelisk + fountain, Metro Altamira, panadería, Caracas Palace). Ávila parallax with Hotel Humboldt, skyline, traffic, day/night, rain, power outage
- 6 enterable interiors: panadería, arepera, Arturo's, Mercado de Chacao, Gimnasio El Tronco, boutique
- Combat: jab→cross→Cachetada Caraqueña, kick→roundhouse, Mollejazo (up+J), Mandarria (down+J), Pechazo (run+J), jump kick, Batatazo (L), Terremoto (up+L, unlocked by Leg Day), Batatazo Nacional (down+L, unlocked by Jefecito). Hitstop, shake, sparks, damage numbers, combo counter, announcer, slow-mo
- 19 weapons (pick up E, throw Q, chancletas boomerang), durability, descriptions; 13 prop types, breakable with drops
- Enemies: choro, malandro, motorizado, buscapleitos, pavosaurio, gym bro; surrender/flee/argue AI
- Bosses: El Jefecito de Altamira, El Mister Venezuela de Temu
- Missions: Operación Tequeño, El Marroncito Perdido, Nunca te Saltes Leg Day, El Jefecito de Altamira, Una Camisa para Ricardo, ¿Quién se comió mi Susy?
- Comedy engine: ~180 bilingual lines, cooldowns, no-repeat picking, QA punchlines, many visual gags; 12 random city events
- 8 original tracks, jukebox + hidden cassettes, 17 achievements, save/continue (localStorage), pause menu, map, gamepad, touch controls

## Known limitations
- Touch button labels are Spanish only
- Bosses use the generic rig at larger size
- Metro interior / Metro Malandro mission not built; Centro San Ignacio, pharmacy, barbería not enterable
