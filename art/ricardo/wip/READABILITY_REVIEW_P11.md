# Readability review: dialogue, achievement and location overlays (HQ Sync V5.5 item 5)

Date: 2026-12-02. Build: Preview 11 data (`dist/preview_v7_arcade_p12_prep.html`, same presentation as P11).

Captures: desktop 1152×648 and mobile landscape 844×390 at 3× DPR, with touch controls. They are in `art/ricardo/wip/readability_p11/`, made by `test/readability_capture.py` (evidence only).

**These are recorded issues for targeted review. Nothing has been changed.** Fixes touch presentation code (bubbles, toasts, tags, touch layout) and need HQ scope approval.

| # | Where | Issue | Evidence | Severity |
|---|---|---|---|---|
| R1 | Bakery entry (illustrated room with painted sign) | **Two location overlays at once** for about 2 s on entering: the compact tag (top right) and a second line "PANADERÍA LA FLOR DE ALTAMIRA" drawn across the painted shop sign. The compact tag is also cut off on the left by the score panel ("LA FLOR DE ALTAMIRA"). | `desktop_location_panaderia_enter.png` | Medium |
| R2 | Arepera entry | Same doubled label: "AREPERA LA REINA" appears both under the score panel and over the painted "La Reina" crown. On mobile the second label sits between the HUD buttons. | `desktop/mobile_location_arepera_enter.png` | Medium |
| R3 | Procedural rooms (tasca) | The large centre banner works. A second scrolling name bar runs top-left and is clipped behind the score panel ("TASCA EL DESPECH…"). | `desktop_location_tasca_enter.png` | Low |
| R4 | Interaction prompt | "E: SALIR A LA CALLE" in the Arepera is drawn over the painted chalkboard menu and the door frame. On mobile it sits next to the E / L touch buttons. | `desktop_prompt_arepera_exit.png` | Low |
| R5 | Dialogue bubbles (street) | Stacked bubbles cover the speakers' heads, including Ricardo's face. While a scripted exchange plays, ambient one-liners from other NPCs keep appearing, so a reply can be visually replaced by an unrelated line. | `desktop_dialogue_centre.png`, `_ricardo_reply.png` | Medium |
| R6 | Bubble at the screen edge | Bubbles are clamped at the screen edge but lose their pointer to the speaker, so it is unclear who is talking. A left-edge ambient bubble starts at x = 0, touching the frame. | `desktop_dialogue_right_edge.png` | Low |
| R7 | Achievement toast | "★ LOGRO / MAESTRO DEL TEQUEÑO" is drawn at the bottom centre over the walk band and road traffic. It competes with characters and the por puesto. During a dialogue the same line was shown twice: a short bubble plus the full bubble. | `desktop_achievement_plus_dialogue.png` | Medium (duplicate bubble = bug to verify) |
| R8 | Mobile touch layout | The right-hand touch cluster (L / E / Q / J / K / jump) covers about 25 % of the play width at the bottom right, including NPCs, the achievement toast and the Arepera exit prompt area. The MAPA / ⇧ / II buttons sit between the portrait and the score in the HUD row. | `mobile_*.png` | Medium (mobile) |
| R9 | Weapon slot "MANO LIMPIA" | The bottom-left HUD box overlaps the lower walk band and characters walking there. | all | Low |
| R10 | Stale location label after scene changes | A faint, large "GIMNASIO EL TRONCO" was seen over the Chacao sidewalk after leaving the gym. **Cause found:** entering an interior sets the district banner to the room name for 2.5 s (`G.distName` / `G.distT`, `src/07_game.js` l.93). Back on the street the banner only refreshes when the district changes, so leaving within 2.5 s shows the room name outside. The same banner also causes the doubled labels in R1 / R2. | `art/ricardo/wip/v12_scale_eval/compare_street_700.png` | Low (confirmed) |
| R11 | Por puesto lettering | The procedural bus shows "POR PUESTO" mirrored when it drives left. This is already recorded; illustrated sheets fix it with `drive_left`. | `desktop_achievement_plus_dialogue.png` | Known |
| R12 | Interaction priority | A loose pickup next to a door takes the E key first (pickup priority 3 over door priority 2). Example: a sartén dropped near the Arepera door blocks entering. Found by the hardened v2 / run suites. | `test/v2.py` / `test/run.py` comments | Low (UX) |

## Suggested targeted fixes (for approval)
- **R1, R2:** in rooms with `"signage": true`, suppress the entry name line. The painted sign is the title.
- **R1, R3:** keep the compact tag inside its own panel so the score panel cannot clip it.
- **R5:**
  - Pause ambient one-liners while a scripted talk is running.
  - Offset stacked bubbles upward so faces stay visible.
- **R6:** keep a short pointer toward the speaker even when the bubble is clamped.
- **R7:**
  - Move the toast to the top-centre band under the HUD.
  - Investigate the duplicate bubble.
- **R8:** on mobile landscape, shrink or fade the touch buttons. Or use the letterbox side bars: the 844×390 viewport already has unused black margins left and right of the 16:9 game.
- **R12:** give doors priority over loose pickups when the player is inside the door's threshold.
