# Animation coverage matrix — Preview 12 "Caracas Viva" (2026-12-02)

Ricardo: jab and cross **Rev2** (Preview 11) and front kick **Rev2** (Preview 12). The provisional weapon swing / lipazo keep the archived B2 v1 cross cells (`crossv1`); the provisional batatazo / terremoto keep the archived B3 v1 kick cells (`kickv1`). Everything else is unchanged from Preview 9.1. New in P10: El Panadero, two dog candidates, vehicle sheet support (no vehicle art delivered yet).

## Ricardo (V7 mode, sheet `ricardo_exp`; 66 delivered V7 cells, **no V4 cells**)
| Action (input) | Animation | Status | Source package |
|---|---|---|---|
| Fighting idle | idle | **V7** | A1 Revision 2 |
| Relaxed idle (after about 5 s calm) | relaxed | **V7** | A2 |
| Fight ↔ relaxed | to_relaxed / to_fight | **V7** | A3 |
| Walk / run | walk / run | **V7** | A4 / A5 |
| Jump / land | jump / land | **V7** | A6 |
| Jab (J) | punch | **V7** | B1 **Rev2** |
| Cross (J J) | cross | **V7** | B2 **Rev2** |
| Slap finisher (J J J) | slap | **V7** | B4 |
| Front kick (K) | kick | **V7** | B3 **Rev2** |
| Roundhouse (K K / up + K) | roundhouse | **V7** | B6 |
| Uppercut (up + J) | uppercut | **V7** | B5 |
| Jump kick (air K / air J) | jumpkick | **V7** | B7 |
| Mandarria (down + J) | mandarria | PROVISIONAL V7 substitute | reuses delivered V7 cells |
| Lipazo (down + K) | lipazo | PROVISIONAL | " |
| Pechazo (run + J) / Barrigazo (run + K) | pechazo / barrigazo | PROVISIONAL | V7 run cycle |
| Lipa de Plomo (air down + K) | bellyslam | PROVISIONAL | jump / land cells |
| Batatazo (L) | batatazo | PROVISIONAL | mirrored front-kick contact (archived B3 v1 cells `kickv1`) |
| Terremoto (up + L) / Volumen (Shift + L) / Nacional (down + L) | terremoto / volumen / nacional | PROVISIONAL | idle / kick (archived B3 v1) / land cells |
| All 20 weapons | weapon | PROVISIONAL | archived B2 v1 V7 cross cells with grip points |
| Victory, belly-hit | victory / bellyhit | alias → idle | — |
| Personality reactions (10) | flex, pat, yawn… | alias → relaxed | — |

**Totals:** 15 genuine V7 animations · 10 provisional V7 substitutes · aliases for the rest · no V4 frames · nothing missing.

**Portraits:** V7 HUD and dialogue portraits (7 expressions).

## Supporting cast
| Character | Engine key | Art | States |
|---|---|---|---|
| CHORO_01 | choro_v7 | V7 C1 | idle, walk, windup, strike, recover, hurt, ko (C2/C3 pending; engine falls back) |
| El Señor (CIV_M01) | civ_none_v7 | V7 v1 — generic adult men of role `none` only | idle, walk, talk, flee, hurt, ko |
| La Señora (CIV_F01) | civ_senora_v7 | V7 v1 — generic señoras only (not grey-haired, not named story NPCs) | idle, walk, talk, flee, hurt, ko |
| El Panadero (NPC_01) | civ_panadero_v7 (npcSheets `panadero`) | V7 v1 — the named panadero only | idle, walk, talk, work, flee, hurt, ko |
| Street dogs (DOG_BATCH_A, approved for experimental use) | dog_v7 + variant dog_b_v7 | V7 v0.1: owner-follow dog + 5 ambient resting dogs (P10.1) | stand, walk (distance-driven), rest |
| Vehicles: sedan (4 paints), jeep (2), por puesto (2) | vehicles.car / jeep / bus | **V1.0 illustrated** (traffic + detour carts) | drive, lights; bus also drive_left + lights_left |
| Vehicles: moto, bike | vehicles.moto / bike | engine ready, no art delivered (procedural moto; bike traffic off) | — |
| El Pavito (CIV_M02) | civ_trendy_v7 (bind: adult men, role trendy, not named) | **V1** | idle, walk, talk, flee, hurt, ko |
| Street dogs Batch B Rev2 (Perrita, Peludo, Manchado) | dog_c/d/e_v7 | validated, **not in runtime** (mapping decision pending) | stand, walk, rest |
| Everyone else (civilians, staff, named NPCs, other enemies, bosses) | — | procedural | — |

## Environments
| Scene | Art |
|---|---|
| Street: Chacao / Av. Miranda / Altamira | ENV_02 / ENV_03 / ENV_01 compatibility strips (native parallax: evaluation build only) |
| Panadería La Flor de Altamira | ENV_04 room **V1.1** (door revision) |
| Gimnasio El Tronco | ENV_05 room |
| Arepera La Reina (ENV_06) | **V1.1 room** (door revision); V1.0 validated and archived |
| La Castellana and 9 other interiors | procedural |

## Cinematics
- **Intro:** 9 panels and 2 telephone beats are V7. The calves and face panels are V1.1.
- **Mayor / secretary portraits:** V7.
