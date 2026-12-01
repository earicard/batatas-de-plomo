# ENV_03 Avenida Francisco de Miranda — validation V1.0

**Status:** Production candidate; static and Preview 4 compatibility background smoke tests passed. Preview 6/7 integration, full regression, performance and final HQ artistic approval pending. No engine files or prior production assets modified.

## Inputs and reference study
- HQ dispatch 2026-12-01 V1, ART_SPEC_ENVIRONMENTS_V7.md, available Preview 4 HTML inspected. Preview 6 art-handoff ZIP contains art packages, not actual playable HTML. The target build and engineering report were not found in the Engineering folder; request engineering verification, not a new upload of already present materials.
- Avenue reference: https://commons.wikimedia.org/wiki/File:Av._Francisco_de_Miranda,_Chacao.jpg and https://commons.wikimedia.org/wiki/File:Francisco_de_Miranda_Avenue,_Caracas.jpg — commercial mid-rise blocks, urban scale, signage and traffic corridor.
- San Ignacio: https://centrosanignacio.com/nosotros/ ; https://fundaayc.com/2013/10/17/1998-centro-comercial-san-ignacio/ ; https://www.macuples.com/obra-11.html ; https://zona-arquitectura.blogspot.com/2014/11/centro-san-ignacio-caracasvenezuela.html . Photographic references viewed; elliptical red-brick and glass twin office volumes, rounded horizontal bands, entrance and terraced architecture. Inaugurated September 1998; construction 1993–1998 per https://fundaayc.com/2014/07/25/1949-se-inician-los-trabajos-de-construccion-de-la-nueva-sede-del-colegio-san-ignacio/ . Finished complex is an explicit fictional chronology exception to preserve the current engine mission and HQ mandate. Actual site is Avenida Blandín, not physically on Miranda; arcade geography is compressed. No copied photographs or logos.
- Arturo’s: https://elestimulo.com/bienmesabe/consumo/2023-08-25/vendieron-arturos-lo-que-se-sabe/ ; https://mapcarta.com/N8529749289 . Contemporary storefront photos and listing reviewed, exact historical branch facade not verified. Original red/cream storefront is a period-inspired approximation; HQ authenticity exception required before final acceptance.
- Original new illustrated strip; measured piecewise registration and continuous pavement. Shared sky and mountain palette sourced from ENV01 copies; original files untouched. Named fictional gym and boutique follow engine design, no new interactions.

## Geometry
World X1280–2560; 2560 × 432 PNG, density 2; viewport 384 × 216 game / 768 × 432 pixels; façade Y132, feet Y140–197, curb Y198, road Y202–216. All locations preserved from engine. Visually registered entrance centers; no automatic recognition or changes to triggers.

| Anchor | World X | Sheet X |
|---|---:|---:|
| west boundary | 1280 | 0 |
| street sign | 1300 | 40 |
| gym sign origin | 1512 | 464 |
| gym flex spot | 1520 | 480 |
| gym entrance | 1582 | 604 |
| bus stop center | 1689 | 818 |
| boutique entrance | 1813 | 1066 |
| san ignacio entrance | 2002 | 1444 |
| traffic boss and trash mission | 1950 | 1340 |
| arturos entrance | 2181 | 1802 |
| billboard interaction | 2324 | 2088 |
| east boundary | 2560 | 2560 |

## Checks performed
- PNG decode/dimensions, manifest paths, density, coordinates and SHA-256 recorded: PASS.
- 10/10 actual-resolution background crops match one three-district master; 20/20 overlapping pairs identical. Both ground boundary columns Y264–431 exactly match immutable adjacent master edge pixels. Both originals match their prior ZIP bytes.
- Actual P4 renderer in temporary Chromium harness: 10/10 camera positions (including both cross-boundary views) match the concatenated masters byte-for-byte; Chacao and Altamira sample renders unchanged; zero page errors. Real P4 embedded Ricardo (134 px visible standing height) and CHORO_01 (94 px fighting pose) composited into independent 768 × 432 comparison crops, not baked into layers.
- Gym sign animation: nominal world X1512–1652/Y92–103; engine text spills into X1502–1662/Y91–103. Actual measured changed rectangle at camera X1390 [224,182,544,206] fully inside reserved visual panel. No engine changes. Original text still extends outside yellow fill by design of engine; neutral margins make it readable.
- All five native assets loaded in isolated P4 render; **not safe to activate in P4 partial district**. Reserved layer IDs globally suppress fallback. Native cutout/sky seams remain visible and need review. Compatibility mode preserves all three districts. No foreground occluder delivered to avoid obscuring combat.
- No baked actors, vehicles, interactive props, or dynamic effects. Existing static bus shelter retained; integrated fixed architectural planters are behind feet band. Keep engine kiosk X2300, vending X1690, barrel X1520, trash, boxes, cones, traffic, NPCs, missions, and interactions. Runtime test is background-only; not an assertion that interaction/mission regression passed.

## Budget (decimal bytes)
- ENV03 compatibility: 2,056,629; separated layers: 3,409,441. Combined existing ENV01+ENV02: 4,132,650; all three compatibility: 6,189,279. Original street scene goal 4,000,000 bytes. The dispatch's temporary exception addresses only the first two districts: obtain a new explicit exception or optimize **new** assets after engineering profiling. Do not silently re-encode approved originals.

## Remaining acceptance gates
HQ must accept intentional 1998 San Ignacio appearance and branch approximation for Arturo’s, visual seams/edge changes, and final artwork. Engineering must check actual target renderer, overlays/door prompts, night procedural glow/weather, combat, all four doors, gym animation, billboard, mission/boss, traffic, camera sweep, mobile performance, save/load and package budget. Do not certify Preview 6/7 runtime on smoke test. See JSON and screenshots for measured evidence.
