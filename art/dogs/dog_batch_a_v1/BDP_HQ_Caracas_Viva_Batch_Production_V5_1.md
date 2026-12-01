# BATATAS DE PLOMO — Caracas Viva batch production V5.1
2026-12-01 | HQ queue amendment to Dispatch V5

## Decision
Replace the one-character-per-response instruction with a bounded multi-character production batch. Individual versioned archives remain checkpoints, not approval gates. Reuse the existing approved masters and the technical contracts inside /Batatas de Plomo/Engineering/BDP_Engineering_Checkpoint_Preview9_1_2026-12-01.zip. No changes to gameplay, approved identities, existing releases, or production. Preview 9.1 is the latest verified archived executable; reconcile any newer engineering release before integration.

## Characters: human cast batch A
1. Recover NPC_01_EL_PANADERO_V7_v0_1_PARTIAL.zip. Preserve its ten usable cells and idle/walk/talk/work. Add dedicated flee, hurt, KO; improve serving pose only if needed. Named binding npcIds [panadero], not generic staff.
2. CIV_M02 El Pavito: complete six states, bind generic adult male trendy only (fem:false, old:false, named:false).
3. CIV_M03 El Abuelito and CIV_F02 La Abuelita: complete six states for each; coordinate older-role demographic bindings with Engineering. Preserve cane/basket identities.
4. If capacity permits, CIV_M05 Vendedor ambulante and CIV_M04 Limpiabotas, using original approved concepts and appropriate stationary work poses. No new engine interactions assumed.

Use consistent 176x128 cells, density 2, anchor [80,120], transparent binary alpha, approved character scales and direction. All six states required for complete civilian candidates (idle, walk, talk, flee, hurt, KO); shop work where appropriate. Prefer economical genuine poses: 2–3 idle, 4–6 walk (or more when required by the contract), 2–3 talk, 4–6 flee, 1–2 hurt and 1–2 KO. These are planning targets, not permission to violate the existing specification. Match engine speeds, ensure foot planting, and verify actual-size readability. Do not use wrong identities or relabel fallback art as dedicated animation. Reuse a consistent normalization and validation pipeline across assets. Simple palette variants are supplementary, not substitutes for unique identities.

## Parallel dogs workstream (separate conversation recommended)
Recover approved four-dog concept board from Library. Produce first two distinct complete dog candidates in one batch, starting with the owner-follow dog matching the approved design, then a second mixed-breed street dog. Third/fourth coat variants if capacity permits. Follow ART_SPEC_DOGS_V7.md in the engineering checkpoint: 112x72 density 2 anchor [56,64], paws row 63, right-facing, binary alpha, <=24 colors per dog; shoulder 14–17, head 18–22, body 26–32 logical px; stand 2–3, walk 4–6 at speed 28, rest 1–2. Existing owner-follow behavior first. No baked leash/shadow, no new combat or AI. Save in Characters/Dogs if folder created, otherwise Characters. Coordinate exact variant IDs with Engineering. Do not delay first dog for all variants.

## Batch execution and delivery
Attempt several deliverables within the same execution where feasible; no approval pause between characters. Deposit each complete package immediately in /Batatas de Plomo/Characters (or Dogs subfolder). Keep the original and per-character manifest, atlas, cells, timing, palette, preview, validation and import notes. At most two targeted corrective generation retries per blocked asset in this batch; record blocker, preserve partial candidate and move to next asset. Do not abandon whole batch because one character fails. Never claim a missing state is complete. At end produce CAST_BATCH_A_HANDOFF_V1.zip or DOG_BATCH_A_HANDOFF_V1.zip with completed original ZIPs and a status index; clearly separate partials. If tools or execution capacity prevent more work, return the real completed checkpoint and remaining queue. No promise of work after response ends. No need to ask HQ to approve each successful intermediate package.

## Other workstreams
Environment: sedan V0.1 is visual only; pending ART_SPEC_VEHICLES_V7.md. Reuse masters, plan jeep and bus while waiting, do not finalize incompatible atlases. Cinematics: remain paused after QA. Engineering: finish currently assigned integration; provide vehicle specification and asset hook; integrate complete civilian/dog packages incrementally with NIGHT-001 and full gameplay regression. B3 Front Kick Rev2 and signature attacks stay queued, not erased. Keep invincibility and previous builds unchanged.

## Acceptance
HQ reviews consolidated batches and individual exceptions, not every pose. Official validator and runtime checks remain Engineering gates. Creative director retains final art direction approval. No direct conversation dispatch is claimed.
