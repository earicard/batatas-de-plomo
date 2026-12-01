# V7 Arcade Transformation Preview 3: HUD portraits, A3 timing, CHORO_01 (2026-11-30)

**Build:** `dist/preview_v7_arcade_p3.html`, delivered as `BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_3.html`.

**Status:** experimental.
- Production art is unchanged and Ricardo stays invincible.
- No artwork was generated or redrawn on the engineering side.
- Preview 2 is kept as delivered in `releases/`.
- Everything from Preview 2 is still in: idle, relaxed, walk, run, jump, land, jab, cross and front kick; the scale test; combat feedback (F3); the single intro skip; exact timer restore; preview save isolation.

## 1. V7 HUD portraits
Source: `art/ricardo/sources/v7_hud_portraits/` (package + zip, unedited).

**Validation:**

| Check | Result |
|---|---|
| Cells | 7 cells, 80×80 |
| Palette | V7 v1: 0 off-palette pixels, 46–47 colours per cell |
| Alpha | binary, nothing touching the edges |
| Sheet | the 4×2 sheet matches the single PNGs pixel for pixel |

**Integration:**
- The pipeline (`preview.py --portraits`) adds `portraits.ricardo_v7`, which every experimental Ricardo sheet uses through `characters.ricardo_exp*.portrait`. Whenever V7 art is active, the HUD (34 px) and every dialogue box (44 px: cinematics, mayor calls) show the V7 face.
- F2 back to V4 art shows the V4 portraits, so the two generations never mix.

**Expression mapping:** the game names are mapped onto the package names; nothing was renamed in the art.

| Game expression | Package portrait | When it shows |
|---|---|---|
| smirk | grin | default |
| serious | serious | attacking, boss fights; also used as `neutral` |
| laugh | laughing | combo ≥ 5, laughing / belly-pat reactions |
| sad | disappointed | belly-hit wobble |
| hungry | hungry | food buff |
| yawn | yawning | yawn reaction |
| shout | shouting | **new:** during big attacks (slap, roundhouse, uppercut and the specials: Batatazo, Terremoto, Volumen, Nacional, lipazo …); the cell existed but was never selected |

**Readability:** checked at gameplay resolution on desktop (1152×648), mobile portrait (390×844) and mobile landscape (844×390, touch layout). All seven read clearly at 34 px; the faces sit on the HUD's purple box (transparent background).

**Captures:** `v7_p3_screens/hud_*` and `dialogue_ricardo_V7_desktop.png`.

## 2. A3 transition timing (authoritative)
- **Values:** `to_relaxed` **570 ms** and `to_fight` **260 ms**, recorded in `art/ricardo/timing/v7_defaults.json`. When the transition cells are delivered, the pipeline splits these totals over the cells unless the batch gives its own durations.
- **No cells yet:** the presentation-board frames are not production cells, so the switch stays an instant swap.
- **Input and interruption:** the engine plays the transitions as visuals only. Walking, attacking or jumping interrupts them at once, and input is never blocked.

## 3. CHORO_01
- **Sources:** both approved concept boards are stored byte-for-byte in `art/choro/v7/choro_01/source/`. Design B (cream tank top) is the primary choro; design A (windbreaker) is the future variant.
- **Lab references:**
  - `tools/pipeline/concept_ref.py` cuts the two board poses (fighting stance and standing front view) out of the approved board. This is background keying only; nothing is redrawn.
  - Both are scaled so the standing pose measures **50 game px**, which makes the fighting stance **45 px**.
  - They are mirrored to face Ricardo and saved as density-2 references: `art/choro/v7/choro_01/lab_ref/`. They are not game sprites.
  - In the lab, **ESCALA** now cycles 37–60 px, then CHORO_01_FIGHT and CHORO_01_STAND, each with the contact point, body zones, damage edge and anchor.

**Contact against CHORO_01 (current V7 attack art):**

| Attack | Contact height | vs fighting stance (45 px) | vs standing (50 px) |
|---|---|---|---|
| Jab | 50.6 | 113 %, above the head | 101 %, top of the head |
| Cross | 52.2 | 116 %, above | 104 %, above |
| Front kick | 43.8 | 97 %, head | 88 %, head |

This confirms the Preview 2 recommendation: Ricardo's revised contact heights (jab 42–46, cross 40–45, kick 24–30) will land on the face and belly of a 46–48 px fighting stance. The choro spec therefore asks for a **shallow, head-high stance (46–48 px)**.

**Engineering spec for the full choro library:** `art/ART_SPEC_CHORO_V7.md`. It covers keys, cell size and density, anchor, heights, speeds, attack timing and reach, hit reactions, knockdown, KO, recovery, weapons (none in the current engine), frame counts, palette and delivery order.

## 4. Engine preparation for illustrated enemies (no art yet)
- **States by name:** `npcAnim` now passes lying and airborne states through by name (`fall`, `down`, `ko`, `kod`).
- **`NPC_FALLBACK`:** with only the required set (idle, walk, hurt, ko), every enemy state resolves to sheet art, so a choro never drops to procedural art mid-fight. With the full library, every state plays its own animation (tested).
- **One-shot NPC animations** (`loop: false`) start with the state and hold their last cell, so windup, strike, recover, hurt and getup can be timed exactly.
- **`kodHead`** (manifest): where the engine draws the KO stars and Z on a lying sheet character.

## 5. Tests

| Test | Checks | Coverage |
|---|---|---|
| **`v7_p3`** | 21 | portrait set; all 7 contextual expressions; F2 → V4 portrait; dialogue box; lab references and contact readings; NPC fallback chain (required set and full library); mobile portrait and landscape |
| `v7_p2` | 37 | |
| `v7_a2a6` | 26 | |
| `v7_jab` | 34 | |
| `v7_arcade` | 28 | |
| `v7_run` | 26 | |
| `v7_scale` | 3 | |
| `v7_support` | 6 | |
| `v4_cine` | 19 | |
| `v4_nav_save` | 21 | |
| `v6_lab` | 14 | |
| `run`, `mission`, `v2`, `v3`, `mobile` | pass | |

- No console errors.
- hp = Infinity throughout.
- `v7_run` had one input-ordering flake (passed on re-run).

## Remaining artwork needs
1. **Ricardo:** the A3 transition cells (`to_relaxed`, `to_fight`) as separate transparent cells.
2. **CHORO_01 sprites:** batches C1–C3 per `art/ART_SPEC_CHORO_V7.md`. The first goal is the C1 fight set (idle, walk, windup, strike, recover, hurt, ko).
3. **Choro and speaker portraits:** `portraits.choro`, plus the mayor and secretary, for dialogue.
4. **Ricardo combat contact revision:** stays on hold until the choro is in game at its final scale, as requested.
