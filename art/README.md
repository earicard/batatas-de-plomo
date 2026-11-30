# art/ — versioned character artwork (not loaded by the game)

The game only loads what `assets/manifest.json` points at. This folder holds the art *history and pipeline stages*.

| Folder | Status | Rule |
|---|---|---|
| `ricardo/concepts/v6/approved/` | **APPROVED reference** (visual benchmark, not game assets) | read-only; C preferred, A = sprite rendering, B = anatomy/portraits/cinema |
| `ricardo/sources/<batch>/` | RAW deliveries from the external art workflow | never edited; re-deliveries = new batch |
| `ricardo/wip/<batch>/` | WORK IN PROGRESS — processed cells + previews | nothing here is live |
| `ricardo/production/v6/` | **APPROVED production cells** | only after the human approval gate; assembled into `assets/sprites/ricardo.png` |
| `templates/v6/` | layout guides (ground line, anchor, scale, reach) | guides only — never in delivered art |

Current state (2026-11-30): concepts + master model sheet + animation reference sheet approved as reference. Deliveries received: `sources/idle_v1` (6-frame fighting idle study) and `sources/combat_v1` (relaxed idle, punch contact, kick contact). Under review: `wip/vs01` (see `wip/vs01/REVIEW.md`). **No production cells yet**; live game still uses the V4 sheet.
`ricardo/wip/fitcheck_C/` = technical fit check of concept C (downsampled to the live scale) — evaluation only, not a production asset.

Spec: `ART_SPEC_RICARDO.md`. Tools: `tools/pipeline/` (`import_art.py`, `sheet.py split|assemble|validate`, `preview.py`, `make_templates.py`).
