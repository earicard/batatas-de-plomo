# Ricardo V7 — B5 Uppercut v1 (experimental candidate)

Action `upper`, animation `uppercut`, EL MOLLEJAZO. Preview 4 engine inspected: duration 0.42 s, active window 0.10–0.20 s, nominal forward range 28 logical pixels. No mechanics changes.

Atlas 4 columns × 1 row, 176×168 cells, density 2, anchor [80,160], right-facing. Four distinct images; playback 1,2,3,4,1; durations 30/70/120/150/50 ms. Contact frame 03 shown 100–220 ms. Use `sync: attack` and supplied syncWeights, not uniform time slicing. Manifest indices are local zero-based, remap if appending to larger atlas. Hand points approximate. Frame 01 is the exact A1 Revision 2 neutral PNG, reused on recovery; both boots and all rows ≥137 identical in all frames.

Source folder contains untouched generated sheet and original A1 master; source_frames are isolated raw action poses, not corrected final composites. Normalized PNGs are authoritative for integration. Palette JSON copied from approved V7 package. Existing gameplay sprites unchanged.

Independent technical validation included; engine integration/visual acceptance pending. Minor neck/cuff seam and pose-dependent texture variations remain. Verify uppercut apex against target dummy, mirrored playback, and transitions from other attacks.
