# V7 Preview 11 "Caracas Viva Integration" — engineering review (2026-12-01)

**Directive:** HQ Sync V5.4, P0.
**Baseline:** Preview 10.1 (commit aa35ed2). The compatibility renderer stays the default; native parallax is an evaluation build only.
**Unchanged:** production (`dist/index.html` was rebuilt locally only; the artifact was not republished), Ricardo hp = Infinity, and all Previews 1–10.1, byte-identical in `releases/`.

| Build | Bytes | SHA-256 |
|---|---|---|
| `dist/preview_v7_arcade_p11.html` (compat, default) | 18,190,663 | `1d14e3001f04436eb87f2ce2cb77a500bed3f6467f0db2e649ab6faaa897297c` |
| `dist/preview_v7_arcade_p11_native.html` (evaluation) | 22,138,167 | `6565efe67b0234593d8fdaa9db74e34d006dc9e49b084fae61b2d1fe93097697` |
| `dist/preview_v7_arcade_p11_arepera_v10_eval.html` (ENV_06 V1.0 base validation only; not released) | 18,184,073 | `5606476874de3e6636ff6423cf016e34bed56e4062fccc81f05e634d41bfa329` |

## Handoff intake
- `BDP_Preview11_Priority_Art_Handoff_V1.zip`: all 5 nested archives match `SHA256SUMS.txt`, and each package's own `SHA256SUMS.txt` verifies.
- The originals are stored unchanged:
  - `art/handoffs/preview11/`
  - `art/ricardo/sources/b1_jab_rev2/`
  - `art/ricardo/sources/b2_cross_rev2/`
  - `art/environments/env06_arepera/v1_0/`
  - `art/environments/env06_arepera/v1_1/`
  - `art/environments/env04_panaderia/door_v1_1/`
- No QA or review art was imported into the runtime.

| Item | Exact version integrated | Status |
|---|---|---|
| B1 Jab Rev2 | `RICARDO_V7_BATCH_B1_JAB_REV2` (zip `09505a96…`): 3 cells, sheet `15a337ae…` | **Integrated** (experimental) |
| B2 Cross Rev2 | `RICARDO_V7_BATCH_B2_CROSS_REV2` (zip `e650808f…`): 4 cells | **Integrated** (experimental) |
| ENV_06 Arepera V1.0 | `ENV_06_…Production_V1_0` (zip `1fb44a3d…`), room `caaafba3…` | **Validated as base** in the eval build. Archived, not embedded in P11. |
| ENV_06 door V1.1 | `ENV_06_…Door_Revision_V1_1` (zip `00756234…`), room `40b8e3dc…` | **Integrated**: the only active Arepera room |
| ENV_04 door V1.1 | `ENV_04_…Door_Revision_V1_1` (zip `7bdfcb62…`), room `e60e04d8…` | **Integrated**: replaces ENV_04 V1.0, which is archived and not embedded |

Rejected or deferred from this handoff: **none**. B3 Rev2 is still outstanding; it was not part of this handoff.

## 1. B1 Jab Rev2 + B2 Cross Rev2 (art only)
**How it was integrated**
- New batch `art/ricardo/wip/v7_play_p11`. The P10.1 batch `v7_play` is untouched.
- Only `punch` and `cross` were replaced.
- Local atlas indices were remapped to global sheet cells:
  - punch: sequence [1,2,3,2,1], cells 24/25/26;
  - cross: sequence [1,2,3,4,1], cells 33–36;
  - both use `contact` [2,2], which is a sequence position.
- Timings come from the packages: punch [.02,.02,.07,.045,.045] and cross [.025,.025,.08,.055,.055]. They fit the unchanged ATK windows (jab a=[.04,.11], cross a=[.05,.13]).
- Both packages are already aligned: frame 1 is pixel-identical to `idle_01`, with the sole at y159. No offset was applied.

**Technical decision: the provisional weapon swing and the lipazo reused the B2 v1 cross cells.**
- They have measured grip points.
- To change nothing but punch and cross, the five v1 cross cells are kept as an archived bank, `crossv1`. Only those two provisional substitutes use it.
- This needed a small `tools/pipeline/sheet.py` addition: provisional entries may reference an archived cell bank.
- The sheet still holds 66 cells. No V4 cells are used, and no frames from different versions are mixed inside one animation.

**Mechanics: `test/v7_p11.py`, both builds**
- `__B.ATK` and the weapon tables are identical to production (`v7_p5`).
- Hit or miss at 2/10/20/24/26/27/28/30/34 px is identical to P10.1 for jab and cross in both facings: 30 hits of 36.
- These timelines are identical to P10.1, in both facings:
  - J J J goes punch → cross → slap;
  - jab followed by K is interrupted into a kick;
  - jab followed by a walk input.
- The contact cell is on screen for the whole damage window, and the hitstop holds it.
- Wind-up cells come before contact and recovery cells after; Ricardo recovers to idle.
- Hit flash draws the Rev2 cells as a white silhouette.
- Mirroring is done by the renderer.

**Contact at actual size** (`v7_p11_screens/*_{jab,cross}_contact_dir{R,L}.png`; frozen mid-window at the engine range, with CHORO_01 C1)

| Attack | Fist reach ahead of anchor | Fist height above ground | Target (scale doc, 50-px opponent) |
|---|---|---|---|
| Jab | 32 px | 36.5–43 px | jab 38–42 |
| Cross | 35.5 px | 33.5–40.5 px | cross 34–39 |

- The art reaches beyond the engine hit range (26 / 28), as the art notes intended.
- At range the bodies overlap, which HQ expected.
- **Artistic notes for the art department:** some local stretching remains on the fist arm, as the art thread itself noted. Nothing blocking.

## 2. ENV_06 Arepera (V1.0 validated first, then V1.1 active)
- **Manifest:**
  - only `backgrounds.arepera` was merged, with one `room` layer;
  - `"signage": true` (`manifest_p11.json` adapter, art unchanged): the room art shows its own sign, so the compact location tag is used, as for ENV_04/05.
- **Room geometry** is unchanged:
  - room 420 px wide; camera 0–36, scrolling monotonically in both directions;
  - feet y 152–206; entrance at street X779; exit at X400/Y152, returning to the street at X779;
  - Carmen at X130 and staff at X70;
  - 10 props, including 6 chairs (each one can be picked up) and the sartén box (breaking it drops the sartén).
- **Operación Tequeño** works end to end:
  - Carmen starts the mission;
  - the Plaza Bolívar X470 fight spawns;
  - the box is collected;
  - delivering it completes the mission, with the reward (tequeño weapon and achievement);
  - saving in the Arepera, reloading and continuing restores the room and the completed mission.

  All of this passes on the V1.0 eval build (28/28) and on P11 compat and native.
- **Screenshots:** camera X0/18/36 on V1.0 (`eval_*`) and V1.1 (`compat_*`, `native_*`), plus the threshold, Carmen, mission done and after-continue shots.

## 3. ENV_04 bakery door V1.1
- Only `backgrounds.panaderia` was swapped (`door_v1_1/manifest_p11.json`, `signage` kept).
- Camera 0. Exit at X30/Y152 returns to street X3466. The panadero (marroncito giver) still talks.
- The door now reads at character scale: 36×76 game px, against about 38 px before.

## 4. Regression (P11 executables)
Heavy suites ran at most 3 at a time. Grouped runs and isolated reruns are reported separately.

| Suite | Compat | Native | Notes |
|---|---|---|---|
| `test/v7_p11.py` (B1/B2, doors, Arepera) | 63/63 | 63/63 | plus 10/10 offline sheet/manifest checks (136 total); 28/28 on the V1.0 eval build |
| NIGHT-001 `test/v7_night.py` | 214/214 | — | covers production, P11 compat and P11 native |
| `test/v7_p10_1.py` resting dogs | 41/42 | 41/42 | title check only (expects "10.1") |
| `test/v7_p10.py` Panadero and owner-follow dog | 23/24 | 23/24 | title check only (expects "ARCADE 10") |
| `test/v7_vehicles.py` | 17/17 | 17/17 | |
| `test/v7_p9.py` | 31/31 | | Grouped run 30/31: the old check expected the Arepera to show the large banner. The test now reads the expectation from the manifest, and the isolated rerun passed 31/31 with the compact tag. |
| `v7_p8` on P11 | 41/43 | | Title check, plus the old "arepera: procedural interior unchanged" check. Both are expected changes from P11 by design. |
| `v7_p7` on P11 | 76/77 | | title check only |
| `v7_p5` on P11 (all attacks, both facings) | 114/114 | | grouped run, clean |
| `v7_p2` on P11 | 37/37 | | grouped run, clean |
| `v4_cine` / `v4_nav_save` / mobile | 19 / 21 / 60.5 fps | 19 / 21 / 60.5 fps | |
| mission, v3, run, v2 on P11 | pass, hp inf, 0 errors | | |
| Production smoke: run, mission, v2, v3, mobile, v4_cine, v4_nav_save | pass, hp inf, 0 errors | | |

There were **0 console errors** in every suite. Ricardo's hp stays Infinity.

**Performance**
- **Street, mobile with 4× CPU throttle:** compat 59.5–61 fps (run sweep 60.3), native 45.5–59.5 fps (run sweep 57). Source: `p11_metrics.json`.
- **Rooms, mobile with 4× throttle:** Arepera 59.7–60.4 fps, bakery 60.4 fps, Castellana 59.5 fps (compat). Source: `p11_room_fps_mobile4x.json`.
- **Desktop:** 61 fps.
- **Size:** compat HTML grows by 0.76 MB against P10.1 (the Arepera room).

## Known issues / not in scope
- Procedural NPCs (31–38 px) and the procedural tables and chairs look small and flat inside the illustrated rooms. This is existing behaviour; a render-only scale needs HQ authorisation.
- The live V7 punch and cross frames 2+ keep the V4 contract's grip-point data. These points are unused, because unarmed attacks draw no weapon.
- Native parallax is still evaluation-only: mobile drops to about 45 fps at Av. Miranda.
- The motorcycle and bicycle traffic, the ¡Contra la pantalla! feature, the B3 Rev2 kick, specials and weapons are all unchanged and inactive or outstanding.
