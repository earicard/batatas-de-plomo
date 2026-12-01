# V7 Arcade Transformation Preview 8 (experimental, 2026-12-01)

- **Build:** `dist/preview_v7_arcade_p8.html` → `releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_8.html` (17.2 MB).
- **Baseline:** Preview 7, which was complete and published before this work started. Previews 1–7 are preserved byte-for-byte.
- **Production:** unchanged. Ricardo stays invincible. No new features, scenes or geometry.

## 1. Assets actually activated
| Package (HQ Dispatch V3) | Status | Runtime bytes |
|---|---|---|
| CIV_F01 La Señora v1 | **active** as `civ_senora_v7` — six states: idle, walk 28 px/s, talk, flee 90 px/s, hurt (single 80 ms pose, held), KO (single cell) | 97,136 |
| ENV_04 Panadería La Flor de Altamira | **active**: `backgrounds.panaderia` room layer (full room, no engine change) | 596,215 |
| ENV_05 Gimnasio El Tronco | **active**: `backgrounds.gym` room layer (480 px room, camera 0–96) | 796,596 |
| Mayor / secretary portraits (96×96 crops of CIN_02) | **active**, same engine keys `cinema/p_alcalde.png`, `cinema/p_secretaria.png`; drawn in the 44×44 dialogue slot | 35,218 |
| CIN_08 calves V1.1 / CIN_09 face V1.1 | **active**, replacing V1.0 after the zoom, caption and identity review below; V1.0 kept in `art/cinematics/intro_v1_0/` | 262,256 |

The street backgrounds are unchanged: three compatibility strips, 6,189,279 bytes.

**Review of the V1.1 reveal panels:**
- **Calves:** the panel now shows the calves through the jeans. The BATATAS caption is readable at both zoom ends, and the boot toes are cropped as intended.
- **Face:** the hairline is closer to the reference. A longer nape and stronger stubble remain.

## 2. Identity binding (unrelated NPCs preserved)
- **La Señora** is bound with `{"fem": true, "old": false, "named": false}`. She appears only on generic women of role `senora`: 6 of 36 street civilians.
  - Grey-haired señoras keep their own look.
  - Named story NPCs keep their own look: Carmen at the arepera and the Miga's witness.
- **El Señor** now also carries `named: false`.
- **New bind key `named`:** it compares the entity's story id (`npcId`).

## 3. Coverage matrix
**Ricardo:** unchanged from Preview 7.
- 15 genuine V7 animations: idle, relaxed, to_relaxed, to_fight, walk, run, jump, land, jab, cross, slap, uppercut, front kick, roundhouse, jump kick.
- 10 PROVISIONAL V7 substitutes: mandarria, lipazo, pechazo, barrigazo, belly-slam, batatazo, terremoto, volumen, nacional, weapon swing.
- No V4 frames.

**Supporting cast:**
| Character | Art | States |
|---|---|---|
| CHORO_01 | V7 C1 | idle, walk, windup, strike, recover, hurt, ko (others fall back) |
| El Señor (CIV_M01) | V7 v1 | idle, walk, talk, flee, hurt, ko |
| La Señora (CIV_F01) | V7 v1 | idle, walk, talk, flee, hurt, ko |
| every other civilian, enemy, boss | procedural | — |

**Environments:**
- Illustrated: Chacao, Av. Miranda and Altamira (street strips), the bakery and the gym.
- Still procedural: the other 10 interiors and La Castellana.

**Intro:** all 9 panels and both telephone beats are V7, and the portraits are V7 too.

## 4. Regression report (actual Preview 8 HTML)
| Suite | Result |
|---|---|
| `test/v7_p8.py` (new) | **43 / 43** — details below |
| `test/v7_p7.py` on P8 | 77 / 77 — districts, boundaries, all 9 street doors, intro beats and skip, El Señor, B6/B7, per-district fps |
| `test/v7_p5.py` on P8 | 114 / 114 — every attack and weapon in both facings, combos, interruptions, transitions, saves |
| v7_p2, v4_cine, v4_nav_save, mobile on P8 | 37 / 37, 19 / 19, 21 / 21, 60.5 fps 0 errors |
| mission, v3 (all missions incl. legday / reto, bosses incl. temu), run, v2 on P8 | pass, hp Infinity, 0 errors |
| Production build: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | all pass |

**What `test/v7_p8.py` checks:**
- **Intro:**
  - The new portraits are drawn at 44×44.
  - The V1.1 calves and face panels are drawn.
- **La Señora:**
  - Binding, plus Carmen keeping her own look.
  - All six states in both facings.
  - The speed-synced walk and flee.
  - A hit gives no score.
- **Bakery:**
  - The art is drawn 1:1 and the geometry is unchanged.
  - Interactions: door X3466 in, the coffee reward (+40), the display secret, talking to the panadero and customers, chairs still destructible, and exit x30 back to X3466.
- **Gym:**
  - Art at camera 0, mid and 96.
  - Interactions: the mirror flex line, reception at (70,152), the scale and barrel props, barrel → mandarria drop, legday active, and exit back to X1582.
- **Other interiors:** they are still procedural.
- **General:** save isolation; 60.8 fps fighting 3 choros in the bakery; hp Infinity; 0 console errors.

## 5. Limitations / outstanding defects
- **La Señora:**
  - Foot alternation and flee foot-speed sync are unverified anatomically.
  - Hurt and KO are single poses.
  - Facial and floral texture varies slightly between poses, and the leg join may be visible in talk.
- **Interiors:**
  - The illustrated rooms make the procedural actors look small; HQ already noted the bakery scale concern. The panadero, customers and gym bros are still procedural, and El Panadero art is next.
  - The painted signs duplicate the engine's scene-name banner on entry.
- **Carried from Preview 7:**
  - The jab, cross and front kick stance jump.
  - 10 provisional specials.
  - Daytime-only street art with seams between districts.
  - Native parallax not released, because it is over budget.
  - Intro Ricardo has long hair (identity drift).
