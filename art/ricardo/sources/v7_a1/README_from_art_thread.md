# Ricardo V7 — Batch A1 candidate
Source: supplied 1536x1024 RGBA sheet, split row-major into six 512x512 tiles.
Source alpha is present (max 254); apparent brown backdrop is mostly fully transparent RGB.
All frames use the same transform: crop x=0..511, y=0..489, resize 144x137 Lanczos, place at (9,23) in 176x168 cell. Binary alpha threshold >=128; clear RGB of transparent pixels.
Canonical palette candidate uses nearest CIELAB color from the supplied V6 50-color palette; original-color normalized frames retained for comparison. No anatomical edits.
Manifest suggestion: idle, frames idle_01 through idle_06, 7 fps loop, density 2, anchor [80,160], facing right.
Visible heights 133–134 px. Bottom exclusive y=160. Both boot contact x ranges in bottom four rows match across all six frames (35–54, 90–125 inclusive); not proof of identical boot art. Adjacent alpha mask symmetric difference / union 1.10–3.99%, including loop wrap. Face and clothing shading vary; inspect actual animation for flicker. No engine/runtime validation performed. Experimental only, no production replacement. Review whether canonical palette preserves V7 art sufficiently.
