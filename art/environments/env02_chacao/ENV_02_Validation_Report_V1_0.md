# ENV_02 Chacao — Validation report V1.0

**Status:** static validation and Preview 4 compatibility background smoke test PASS. Preview 6 release regression pending; native parallax conditional. HQ approved general visual direction, not final engineering certification.

## Sources and geometry
Read the complete ART_SPEC_ENVIRONMENTS_V7.md and inspected Preview 4 engine source (buildStreet, newScene, DOORS, drawLayer, drawStreetRest, drawNight). Used the approved Chacao street illustration, not independently generated review-board panels. Production width 2560 × 432, world X0–1280, density 2, viewport 384 × 216 logical / 768 × 432 raster. Façade baseline sheet Y264; feet Y280–394; curb Y396, asphalt Y404–431.

| Landmark | World X | Sheet X |
|---|---:|---:|
| Mercado | 151 | 302 |
| Plaza Bolívar | 450 | 900 |
| Sr. Pérez / mission | 470 | 940 |
| Iglesia center | 636 | 1272 |
| Arepera | 779 | 1558 |
| Metro artwork origin | 970 | 1940 |
| Metro arrival / interaction | 993 | 1986 |
| Tasca | 1084 | 2168 |
| East boundary | 1280 | 2560 |

Door centers visually registered to these targets (not automated pixel recognition). Mercado opening is deliberately broad. Metro X993 is the existing spot/arrival, not a new door. Preserved arepera entrance with local panel relocation; reconstructed missing commercial block between Arepera and Metro using approved generic artwork with Spanish repair-shop sign. Reinstated Calle Elice sign at X300 and existing signal housing at X1270, without baked animation. Source-approved art uses a directional Miranda sign near the boundary. No new interactive geography, objects, civilians, traffic, birds, effect sprites or front occluders.

## PNGs and manifests
| Asset | Dimensions | Bytes | Parallax |
|---|---|---:|---:|
| `backgrounds/env02_sky.png` | 768 × 432 | 2,038 | 0 |
| `backgrounds/env02_clouds.png` | 1280 × 432 | 17,781 | 0.04 |
| `backgrounds/env02_avila.png` | 1536 × 432 | 304,693 | 0.08 |
| `backgrounds/env02_skyline.png` | 2880 × 432 | 550,444 | 0.3 |
| `backgrounds/env02_street.png` | 2560 × 432 | 2,089,575 | 1 |
| `backgrounds/env02_flat_compat.png` | 2560 × 432 | 2,076,372 | 1 |

Active native total 2,964,531 bytes; compatibility 2,076,372 bytes. Each below 4,000,000 bytes individually; **do not embed both alternatives**. Note spec budget is per street scene, so cumulative ENV01+ENV02 active bytes may exceed the original 4 MB scene budget: two compat strips total 4,132,650 bytes. Engineering/HQ must explicitly accept cumulative budget or compress in the target pipeline. Independent layer artwork remains an approximation; no global reserved-ID import into a partial district on Preview 4.

## Camera continuity
Seven raw crops 768 × 432, all exactly equal to their continuous master slices; 10 pairwise overlapping crop comparisons passed byte-for-byte. Sprite comparison uses actual Preview 4 embedded ricardo_exp4 idle cell (134 px tall) and choro_v7 idle cell (94 px tall), at density 2, feet Y180 and Y174. Characters only in review images. Raw crops and review board are static previews, not runtime gameplay.

## Actual background-render smoke test
Temporary Chromium harness loaded unmodified Preview 4 renderer functions with manifest data injected in a disposable test copy; no delivered engine changes. All five interior camera captures match the master pixel-for-pixel; sampled cross-boundary at camera X1100 leaves uncovered Miranda pixels unchanged and illustrated pixels equal master. With the original ENV01 compatibility overlay active, sampled Miranda X1500 and Altamira X2878 are unchanged after adding ENV02. Native five layer keys load, but native partial-region fallback is unsafe; native Metro screenshot shows cutout seams. Zero page errors in the harness. Actual screenshots: runtime_metro.png, runtime_east_boundary.png, runtime_native_metro.png. ENV01 compatibility file matches the earlier preserved ZIP's SHA-256. No full gameplay, night, rain, mission, performance, save, mobile or Preview 6 regression was executed.

## Artistic authenticity and limitations
Historical research checked the actual church facade and plaza context: https://guiaccs.com/obras/iglesia-de-san-jose-y-plaza-bolivar-de-chacao/ ; https://www.desdelaplaza.com/raiz/plaza-bolivar-chacao-la-historia-pueblo-se-levanto/ ; https://fundaayc.com/2023/08/13/algo-mas-sobre-la-postal-no-368/ . The current equestrian statue was inaugurated in 1995; a standing statue is plausible for a 1993-inspired period, but the exact older statue appearance is not verified. The modern market replaced informal stalls; the approved arched market facade is an interpretation, not verified historical architecture. The approved church differs in tower/pediment/door arrangement from photographic references (e.g. https://www.religiondigital.org/baltazar_porras/anos-Parroquia-Chacao-religion-iglesia-caracas-templo-tradcicion-feligreses_7_2164353556.html). Metro and fictional businesses are stylized. HQ should consider these specific authenticity exceptions before final artistic sign-off. Native sky/foreground cutout, repeated generic skyline and reconstructed mountain contain minor compositing seams. Compatibility strip intentionally preserves general approved direction; clear visible style transition at procedural Miranda boundary is expected until its artwork is integrated. Existing night lighting maps are unchanged and may misalign. Optional front occlusion omitted for readability.

## Release recommendation
Use district-only compatibility fragment after confirming renderer ordering in actual target build. Preserve ENV01, existing geometry and interaction data. Confirm total asset budget with Engineering; use one alternative only. Test all doors, Metro arrival/travel, Plaza mission, interaction props, traffic, camera sweep, night/weather, save/load and mobile in Preview 6 or next candidate. HQ final acceptance and Engineering release sign-off remain pending.
