# V7 Arcade Transformation Preview 9 — "Arcade Polish" (experimental, 2026-12-01)

**Builds:**
- **Stable checkpoint** (compatibility backgrounds): `dist/preview_v7_arcade_p9.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_9.html` (17.2 MB).
- **Native-parallax evaluation:** `dist/preview_v7_arcade_p9_native.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_9_Native_Parallax.html` (21.1 MB).

Both share the same engine and content; only the street background mode differs. Preview 8 is preserved byte-for-byte, production is unchanged, Ricardo stays invincible, and no gameplay features were added.

## 1. Native parallax evaluation (`test/v7_p9_metrics.py`, `p9_metrics.json`)
| Metric | Native (district-aware layers) | Compatibility strips |
|---|---|---|
| Street background PNGs (compressed) | 9,147,909 B (13 images; shared sky / Ávila embedded once) | 6,189,279 B (3 images) |
| Street backgrounds decoded (RGBA bitmaps) | 42.8 MB | 13.3 MB |
| All embedded art, compressed / decoded | 15.5 MB / 112.6 MB | 12.5 MB / 83.0 MB |
| HTML file | 21.1 MB | 17.2 MB |
| Startup: load event / title ready (desktop, 3-run mean) | 0.82 s / 0.91 s | 0.89 s / 0.97 s |
| Startup: title ready, mobile emulation + 4× CPU throttle | 4.2 s | 3.9 s |
| JS heap at title | 42 MB | 48 MB |
| Desktop FPS (5 cameras + full-street run sweep) | 61 everywhere; sweep 60.3, worst frame 22 ms | 60–61; sweep 60.3, worst frame 22 ms |
| Mobile emulation (844×390 @3x, touch) + 4× CPU throttle | **38–53 fps**; sweep 47.8, worst frame 38 ms | **52–58.5 fps**; sweep 58.2, worst frame 42 ms |

**Startup and heap readings:** the startup differences are within run-to-run noise. The JS heap does not include decoded image memory.

**Recommendation:**
- **Desktop:** native parallax is production-viable.
- **Mobile:** on a throttled mobile profile it costs roughly 10–20 fps, because each district draws 5 full-screen layers (4 with alpha) instead of 1 opaque strip.
- **Decision:** keep the compatibility strips as the default for the stable checkpoint and ship native as the evaluation build. Both stay switchable from the manifest.

**Options to close the mobile gap** (none implemented; this is an art/engineering decision):
- Pre-flatten sky + clouds per district.
- Ship the distant layers (sky / Ávila / skyline) at density 1.
- Select the mode per device.

**Renderer work done for both modes** (presentation only, pixel-identical output, verified 1:1 by `test/v7_p7.py`):
- Wide background strips are now blitted for their visible columns only, instead of the whole strip plus clipping.
- When illustrated districts cover every column, the hidden procedural sky / Ávila / skyline / street are no longer drawn. The guacamaya flock still updates; it is just not drawn behind the art.

**Fallback:**
- Region layers that fail to load leave the procedural scene.
- Compatibility mode needs only a manifest change: `--bg` the three `manifest_preview_compat.json` files instead of `art/environments/native_p7/manifest_native_regions.json`.

## 2. Cinematic asset paths: resolved
- **The cause:** Previews 1–6 embedded the intro under `../../cinema/…` keys, while the engine looks images up as `cinema/…`. As a result:
  - every illustrated intro panel fell back to the procedural placeholder;
  - the mayor and secretary portraits were missing.
- **The fix:** `preview.py` (Preview 7) now copies every cinema image next to the preview manifest and keeps the engine key.
- **Verified in P9 and P9 native** (new `__B.cineData` debug hook, `test/v7_p9.py`):
  - All 13 keys named by the running build's own tables resolve to loaded images: 9 shot backgrounds, 2 telephone-beat line backgrounds, 2 speaker portraits.
  - The mayor and secretary portraits are drawn during a post-mission mayor call.
- **Shot-by-shot proof:** in P7, P8 and P9, `test/v7_p7.py` checked the background drawn at every intro shot and line beat, and `test/v7_p8.py` checked the 44×44 portrait slot.

## 3. Redundant interior location banners
- **What changed:** an illustrated room whose art already shows the shop sign now gets a compact location tag (1× text, below the HUD) instead of the large 2× banner. This is the manifest field `"signage": true` on its room layer, set for the bakery and gym via `art/environments/env0{4,5}_*/manifest_p9.json`; the delivered packages are untouched.
- **What stays the same:**
  - The HUD keeps showing the location name.
  - Procedural interiors (tasca, arepera, metro…) and street districts keep the large banner.
- Verified for 5 interiors plus the street (`test/v7_p9.py`).

## 4. Prepared for the incoming art
See `art/INTAKE_NEXT_ART_P9.md` for exact keys, commands and checks. In short:
- **Jab / cross / kick Rev 2:** a cell swap plus timing, with continuity targets against `idle_01`.
- **El Pavito:** `civ_trendy` with a men-only bind.
- **El Panadero:** the new **`npcSheets`** manifest map (npcId → sheet). Named NPCs get their own art as data; tested.
- **Arepera:** a room layer with `signage`.

## 5. Interior NPC scale investigation (no resizing, no collision change)
| Figure | Standing height (game px) |
|---|---|
| Ricardo V7 | 67 |
| CHORO_01 V7 / El Señor / La Señora (V7 civilian contract 46–50) | 50 / 49 / 48 |
| Procedural civilians and shop staff (legs + torso + head, measured in play: 36 street, 5 bakery, 6 gym, 6 arepera, 6 tasca) | **31–38** (≈ 33–41 with hair) |
| Gym art: exit door / lockers | ≈ 70 / ≈ 56 |
| Bakery art: back counter / painted SALIDA door | ≈ 33 / **≈ 38** |

**Findings:**
- **Procedural characters:** they are about 0.65–0.8× the V7 scale, so they read as small in front of illustrated rooms. The gym art matches the V7 scale well.
- **Bakery door:** it is drawn smaller than any character (≈ 38 px against 48–67 px people). That is an art-scale issue for the Environments department, not an engine one.
- **Recommendation:** keep replacing procedural NPCs with V7 sheets (El Panadero next) rather than scaling procedural sprites. If a stop-gap is wanted later, a render-only per-scene scale for *procedural* NPCs (collision unchanged) is possible, but it was not implemented, as instructed.

## 6. Regression report
| Suite | Result |
|---|---|
| `test/v7_p9.py` (new): cinema keys P9 + native, mayor-call portraits, banners (5 interiors + street), npcSheets, native region spans / stacks at 6 cameras incl. both boundaries, night | **31 / 31** |
| `test/v7_p8.py` on P9 (La Señora, bakery, gym, portraits, reveals) | 43 / 43 |
| `test/v7_p7.py` on P9 (3 districts pixel-exact, boundaries, 9 doors, intro beats, El Señor, B6 / B7, fps) | 77 / 77 |
| `test/v7_p5.py` on P9 (all attacks and weapons, combos, interruptions, transitions, saves) | 114 / 114 |
| v7_p2, v4_cine, v4_nav_save, mobile on P9 and on P9 native | 37 / 19 / 21 / 60 fps, both builds |
| mission, v3 (all missions + bosses), run, v2 on P9 | pass, hp Infinity, 0 errors |
| Production build: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | all pass |

**Test updates:**
- `test/v7_p7.py` now expects visible-column blits (destination x clipped to 0), matching the new renderer.
- Its El Señor check recruits a generic civilian when the random crowd has none.

## 7. Limitations
- **Native parallax on mobile:** 38–53 fps under 4× throttle; this is why it is not the default.
- **Location tag:** the compact tag sits below the HUD; when an announcement is showing, the tag waits (as the large banner did).
- **Carried over from earlier previews:**
  - the jab / cross / kick stance jump;
  - 10 provisional specials;
  - procedural NPC scale;
  - daytime-only street art;
  - intro Ricardo identity drift.
