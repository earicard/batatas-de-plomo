# ENV_04 — Panaderia La Flor de Altamira | targeted door revision V1.1

HQ authorized targeted scale correction. No new interior. V1.0 package and production PNG are unchanged. The existing high-resolution source door and SALIDA sign were locally resampled; no generation or restyling of the room.

## Registration
- Scene `panaderia`; 384×216 game pixels, 768×432 density-2 production.
- Door outer frame 36×76 game px (72×152 sheet); center X30, frame top Y70 and base Y146, interaction at Y152. Opening is smaller than outer frame; intended to admit 48–50 px adult with headroom and accommodate exaggerated 67 px Ricardo (close fit). The entrance center, threshold, floor and walkable feet band Y152–206 are unchanged.
- Exactly two edited rectangles: frame (24, 140, 96, 292), sign (31, 113, 89, 135); coordinates are half-open sheet bounds. Pixel equality outside both rectangles and for every row y292 onward: PASS. PNG 613,316 bytes, within 1 MB.
- Actual native-resolution comparison uses embedded Preview 6 `ricardo_exp4` and `choro_v7` idle frames, not newly generated sprites. Choro is a 47 px opponent scale proxy, not a civilian; the civilian reference band is 48–50 game px per spec. Both are comparison only, at feet Y152.
- Manifest change only image path; no engine/geometry edits. Exact camera crops from the revised continuous master included.

## Validation and remaining limits
Pixel and manifest checks are performed on source package and new files. The V1.0 source PNG SHA-256 is `caafe7e12cc182c52e57a95d339247c8c21b3c0191ac31daaf6b5a2ef0657ada`. Revised PNG SHA-256 is `e60e04d889c4d66b114a6dbe25b7df16f3c5813159bb9bb9c20cc0d686000253`. No change to character or interaction assets. Door/sign edges are local rectangular composites; visual acceptance is pending. Runtime regression against latest Preview 8/9 remains required; no claims about callback, save or mission execution.

## Actual Preview 6 renderer smoke test
- Archived executable initialized in an isolated Chromium document harness, exposing the original renderer and interaction functions. No shipping executable modified. Same scene object retained while switching only the room manifest entry.
- 1/1 actual 768×432 renderer captures equal the new master crop pixel-for-pixel.
- Before/after scene metadata, 5 prop entries, 5 entity entries and 8 interactables identical. At the existing exit coordinate, `nearestInteract` returns [30, 152, 'Salir a la calle']. Zero page errors.
- Exit callback, complete quest execution, save/load and actual Preview 9 integration not tested.
- Artistic inspection: frame and sign align with existing tiled wall; remaining 6 logical px difference between threshold art Y146 and walkable/interaction Y152 is original layout. Ricardo is broader than a normal human and may appear to turn sideways to pass the door; no gameplay geometry changed.
