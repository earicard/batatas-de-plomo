# art/ — versioned character artwork (not loaded by the game)

The game only loads what `assets/manifest.json` points at. This folder holds the art *history and pipeline stages*.

| Folder | Status | Rule |
|---|---|---|
| `ricardo/concepts/v6/approved/` | **APPROVED reference** (visual benchmark, not game assets) | read-only; C preferred, A = sprite rendering, B = anatomy/portraits/cinema |
| `ricardo/sources/<batch>/` | RAW deliveries from the external art workflow | never edited; re-deliveries = new batch |
| `ricardo/wip/<batch>/` | WORK IN PROGRESS — processed cells + previews | nothing here is live |
| `ricardo/production/v6/` | **APPROVED production cells** | only after the human approval gate; assembled into `assets/sprites/ricardo.png` |
| `templates/v6/` | layout guides (ground line, anchor, scale, reach) | guides only — never in delivered art |

Current state (2026-11-30): concepts approved; **no production cells yet**. Live game still uses the V4 code-generated sheet.
`ricardo/wip/fitcheck_C/` = technical fit check of concept C (downsampled to the live scale) — evaluation only, not a production asset.

Spec: `ART_SPEC_RICARDO.md`. Tools: `tools/pipeline/` (`import_art.py`, `sheet.py split|assemble|validate`, `preview.py`, `make_templates.py`).
