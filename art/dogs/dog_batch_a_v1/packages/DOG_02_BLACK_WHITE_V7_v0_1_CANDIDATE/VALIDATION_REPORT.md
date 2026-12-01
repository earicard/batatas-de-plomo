# DOG_02_BLACK_WHITE — candidate validation

Status: structurally validated, complete pose coverage, **not approved for production**.

- Eight unique RGBA cells, 112×72, 4×2 atlas (448×144), density 2, anchor [56,64], right-facing, all bottom occupied rows 63, no edge contact.
- 24 shared opaque RGB colors, alpha values exactly 0/255. Atlas extracts byte-equivalent to individual cell pixels.
- Two standing, four walking, two resting; standing 0.5 s, walking 0.14 s, resting 1 s per cell. All loops; walk speed declared 28.
- Contact sheet visually inspected: no apparent separate leash, shadow or FX; identity and pose readability at art review remain required.
- Static anatomy: approximate standing shoulder 14.1–14.4 game px, head 20.4–21.6, body length 28.4–29.0 depending on dog. Dynamic shoulder estimates fall below 14 in several walking poses, flag for review.
- Walk timing is a nominal stride estimate, not proven foot matching. Official validator, gameplay, direction mirroring, NIGHT-001 and full regression not run.
- Previously approved board not recovered; source is a newly illustrated provisional candidate, not the approved master.

See validation_report.json for per-frame alpha, bounds, source geometry and hashes.
