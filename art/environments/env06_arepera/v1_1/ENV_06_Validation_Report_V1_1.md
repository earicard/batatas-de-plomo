# ENV_06 — Arepera La Reina | targeted door revision V1.1

HQ authorized targeted scale correction. No new interior. V1.0 package and production PNG are unchanged. The existing high-resolution source door and SALIDA sign were locally resampled; no generation or restyling of the room.

## Registration
- Scene `arepera`; 420×216 game pixels, 840×432 density-2 production.
- Door outer frame 36×76 game px (72×152 sheet); center X400, frame top Y70 and base Y146, interaction at Y152. Opening is smaller than outer frame; intended to admit 48–50 px adult with headroom and accommodate exaggerated 67 px Ricardo (close fit). The entrance center, threshold, floor and walkable feet band Y152–206 are unchanged.
- Exactly two edited rectangles: frame (764, 140, 836, 292), sign (771, 113, 829, 135); coordinates are half-open sheet bounds. Pixel equality outside both rectangles and for every row y292 onward: PASS. PNG 679,424 bytes, within 1 MB.
- Actual native-resolution comparison uses embedded Preview 6 `ricardo_exp4` and `choro_v7` idle frames, not newly generated sprites. Choro is a 47 px opponent scale proxy, not a civilian; the civilian reference band is 48–50 game px per spec. Both are comparison only, at feet Y152.
- Manifest change only image path; no engine/geometry edits. Exact camera crops from the revised continuous master included.

## Validation and remaining limits
Pixel and manifest checks are performed on source package and new files. The V1.0 source PNG SHA-256 is `caaafba34b02f4d9a3c8ddaf0d0c39af6df93a9c6235860d755edbbebeef74ed`. Revised PNG SHA-256 is `40b8e3dc40d4e5c8cd8cae2458a28ef405789b694b2800c7c323d23a2605e9de`. No change to character or interaction assets. Door/sign edges are local rectangular composites; visual acceptance is pending. Runtime regression against latest Preview 8/9 remains required; no claims about callback, save or mission execution.

## Actual Preview 6 renderer smoke test
- Archived executable initialized in an isolated Chromium document harness, exposing the original renderer and interaction functions. No shipping executable modified. Same scene object retained while switching only the room manifest entry.
- 3/3 actual 768×432 renderer captures equal the new master crop pixel-for-pixel.
- Before/after scene metadata, 10 prop entries, 6 entity entries and 8 interactables identical. At the existing exit coordinate, `nearestInteract` returns [400, 152, 'Salir a la calle']. Zero page errors.
- Exit callback, complete quest execution, save/load and actual Preview 9 integration not tested.
- Artistic inspection: frame and sign align with existing tiled wall; remaining 6 logical px difference between threshold art Y146 and walkable/interaction Y152 is original layout. Ricardo is broader than a normal human and may appear to turn sideways to pass the door; no gameplay geometry changed.
