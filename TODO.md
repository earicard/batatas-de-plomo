# TODO — Batatas de Plomo (prioritized)

## High
- **NIGHT-001 fixed in Preview 9.1.** Optional: cheaper night foreground compositing for weak mobiles (−7 fps under 4x throttle where procedural lights are on screen). The production artifact still has the bug until the next production publish.
- **Preview 9 "Arcade Polish" delivered (experimental).** Decide: native parallax default (needs mobile optimisation: pre-flattened sky+clouds or density-1 distant layers) vs compat. Art intake ready (`art/INTAKE_NEXT_ART_P9.md`). Environments: bakery door art undersized vs character scale. Optional later: render-only scale for procedural NPCs in illustrated rooms (not authorised yet).
- **Preview 8 delivered (experimental).** Next per HQ Dispatch V3: CIV_M02 El Pavito, NPC_01 El Panadero (bakery staff), ENV_06 Arepera interior; then jab/cross/front-kick A1 Rev 2 continuity + contact heights. Pending decision: native parallax budget.
- **Preview 7 "Caracas Poblada" delivered (experimental).** Decisions pending: native parallax budget (9.1 MB vs 6.19 MB approved; manifest-only switch). Art next: CIV_F01 La Señora, El Pavito, El Panadero; bakery interior; mayor/secretary portraits; CIN_08/09 refinements; jab/cross/front-kick Rev 2 + contact heights; provisional specials/weapon swing.
- **Preview 6 "Altamira Viva" delivered (experimental).** Engineering decision pending: district-aware background layers (needed for ENV_01 separated parallax and to remove the X2560 sky seam). Art: remaining provisional Ricardo attacks, jab/cross/kick rebase on A1 Rev 2, night variant of ENV_01 (optional), next districts, civilians/dog, CHORO C2/C3.
- **Preview 5 "Caracas Viva" delivered (experimental).** Next art priorities: (1) V7 art to replace PROVISIONAL substitutes (see matrix in `art/ricardo/wip/v7_p5_REVIEW.md`: uppercut, roundhouse, jump kick, specials, weapon swing, victory/reactions); (2) rebase jab/cross/front kick on the A1 Rev 2 canonical pose when the deferred attack revision starts (stance jump measured 20–47 % silhouette); (3) civilians, dog, ENV_01 Plaza Altamira packages (engine ready); (4) CHORO_01 C2/C3.
- **Preview 4 ACCEPTED and preserved** (`releases/BATATAS_DE_PLOMO_V7_Arcade_Transformation_Preview_4.html`; `dist/preview_v7_arcade_p4.html` must stay identical — next preview gets a new name). Revised priorities (2026-12-01): (1) **A1 Revision 2** idle package (fixes the A3 endpoint jump; not received yet) → integrate into `v7_play` idle cells; (2) civilians per `art/ART_SPEC_CIVILIANS_V7.md` (V1: 4 pedestrians + panadero + vendedor + limpiabotas); (3) street dog per `art/ART_SPEC_DOGS_V7.md` (art only, no AI); (4) CHORO_01 maintenance per `art/ART_SPEC_CHORO_V7.md` §9 (walk fix, C2 knockdowns/dizzy, C3 hurt-hand/surrender/flee); (5) Plaza Altamira environment package per `art/ART_SPEC_ENVIRONMENTS_V7.md` — do NOT rebuild scenes before art is approved. Ricardo jab/cross/kick revision specs stay in `art/ricardo/wip/v7_p4_REVIEW.md` — **on hold, do not revise yet**.
- **Future comedic feature (HIGH priority, roadmap only — do NOT implement yet): "¡Contra la pantalla!"** Exaggerated arcade screen-launch reaction in the spirit of classic arcade beat 'em ups (original execution, no copying): a lightweight character (choros, civilians knocked by accident stay excluded unless scripted) is launched toward the camera, tumbles and rotates while growing in perspective, smacks into the screen glass comically (squash, cartoon stars, a crack-free "glass" bump, slide down), then recovers or flees — non-graphic slapstick only.
  - Approach to evaluate: reusable screen-space sprite transforms applied to existing cells (scale up over time, rotation, perspective path toward the viewer, squash-on-impact, slide-down), drawn above the HUD layer; reuse each character's `ko`/`fall` cells instead of new full animation libraries. At most one optional "pressed against the glass" cell per character later.
  - Needs: a trigger rule (which attacks / which enemy weights), a cap so it stays rare and funny, hitstop + camera shake from 07e_juice, and dedicated future sound design (whoosh, glass thump, squeak while sliding).
  - Constraint: RICARDO NO RECIBE DAÑO unaffected; presentation only; no blood.
- **Current priority order:** supporting cast artwork + authentic Caracas environments first; Ricardo's jab/cross/kick refinements stay deferred; `dist/preview_v7_arcade_p4.html` preserved as the current experimental build.
- **Character scale decision** (Preview 2 proposal in `art/scale/v7_character_scale.json`) → then NPC/boss/civilian V7 sheets, V7 portraits (`ricardo_v7` + speakers), illustrated backgrounds per `art/ART_SPEC_SUPPORTING_V7.md`; decide whether combat feedback (07e_juice) goes to production
- **V7 art corrections (ranked, art thread) — see `art/ricardo/wip/v7_b3_a5_REVIEW.md`:** 1 contact height (revised in `art/ricardo/wip/v7_arcade_p2_REVIEW.md`: jab 42–46, cross 40–45, kick 24–30 game px for a 50 px opponent), 2 one canonical guard/stance at attack start/end, 3 face/texture flicker, 4 run leg alternation + equal flight heights, 5 profile vs 3/4 locomotion, 6 cross heel pivot, 7 walk fixes; then relaxed pose, slap, roundhouse, uppercut, jump/land, reactions, specials, weapons, portrait
- **Arcade Transformation Preview 2 feedback** (Preview 1 = stable milestone): play-test `dist/preview_v7_arcade_p1.html`; decide run timing (foot-matched default vs 70 ms) and production gate
- **V7 A1 revision (art thread):** one rigid face across the loop, pixel-identical boots/lower legs, smooth 6→1 seam (V7 palette v1 approved; next A1 via localized transforms of the canonical pose, delivered as unique cells + timing.json sequence/durations); integrate A1 Revision 2 (single canonical pose; defaults 2.4 s fighting / 3.0 s relaxed) and re-measure flicker
- **V7 A4 walk corrections (art thread):** even planted-foot spacing + equal steps, distinct frame 4, near-arm continuity f7–f8, one ground line, canonical head, profile vs 3/4 decision
- **V6/V7 art (external), next = jab, cross, front kick; rest of Batch A** (breathing fighting idle with locked feet, relaxed, transitions, walk, run, jump, land) per `art/ART_BATCHES_RICARDO.md`; then B (jab, cross wind-up/recover, slap, front kick with planted boot, roundhouse, uppercut, jumpkick), C, D. Previous: decisions on vs01 (`art/ricardo/wip/vs01/REVIEW.md`: standing pose, punch→cross, idle 1+6 / stance 3+5) → next batch: breathing idle (feet locked), jab ≤80 px reach, front kick with planted rear boot, wind-up/recover frames → approval → remaining frames → portraits → cinema panels
- Re-tune weapon grip points from the approved V6 art (cell coordinates)
- After Ricardo V6: external sheets for choro/malandro/bosses + mayor/secretary, then painted Plaza Altamira background layers (same pipeline)
- Remaining bosses: El Fiscal de las Batatas, El Jefe de los Jefecitos (final)
- Missions: El Último Cachito, La Guerra de las Arepas, El Permiso de las Batatas, La Cola que Nunca Avanza, El Jefecito Invitational, Batatas Sin Fronteras
- Los Palos Grandes / Av. Luis Roche branch, Parque del Este

## Medium
- Real underground Metro ride scene between stations; more stations
- Enemies carrying items; armed malandros
- Key remapping UI; gamepad hardware test
- Endgame: Temu rematch, boss rush

## Optional / deferred
- Christmas gaitas street event, celebrity cameo, tailor gag, cosmetic accessories (always shirtless)

## Environmental authenticity (approved requirement — documentation only, not started)
- Named, enterable and mission-relevant Caracas locations must keep their recognisable real-world architectural identity (silhouette, signature features, materials), drawn as original illustrations; real businesses remain scenery only.
- Centro San Ignacio: its distinctive rounded twin structures, not a generic rectangular building. Same principle for El Alazán, Miga's, Arturo's, Metro Altamira and every other featured establishment.
- Applies to the future V7 background overhaul (`art/ART_SPEC_SUPPORTING_V7.md` backgrounds); no environmental work in the current iteration.

## Long-term creative direction (documentation only — NOT implemented; current rule stays RICARDO NO RECIBE DAÑO)
- Ricardo may eventually take damage but can never be permanently defeated: at zero health he falls unconscious / asleep, a short humorous illustrated cinematic plays, and he wakes with full health — normally at the same spot, keeping progress, equipment and money; special scripted missions may wake him somewhere else. Keep the original invincibility mode as a gameplay option.
- Bosses get personalities, backstories, distinctive fighting styles and illustrated intro cinematics.
- Future cinematics: professionally illustrated sequential panels in the spirit of classic arcade beat 'em up storytelling (original art, no copying).
- Expand Caracas gradually: recognisable locations, exploration, entertaining interactions, cultural authenticity.
- Establishments: meaningful activities, conversations, food, minigames, optional missions.
- Keep the current balance of Venezuelan humour — not every interaction absurd.

