# Vehicle production candidate V1.0 — HQ Dispatch V5.5

**Status:** Complete art-pipeline candidate; official offline validator passed; NOT integrated or runtime-certified. Engineering owns Preview 12 runtime intake and final artistic approval. Preview 11 remains untouched.

Source: actual Library V0.1 archives and `BDP_Preview10_1_Art_Contracts_V1.zip`. Existing source images included unchanged. The new pixel cells are derived from original art using localized cabin/body/axle registration and hand-defined pixel wheel geometry, four quarter-turn hub patterns, shared palette quantization and separate small emissive lamp cells. Original silhouette is intentionally modified to meet the toy-scale S1 footprint. All preview character/environment references are extracted from the existing Preview 9.1 executable and are non-runtime QA composites; Ricardo and the adult civilian are rendered to 67 and 49 logical pixels respectively. No engine executable or previously integrated character or background asset is included as a runtime dependency.

## Validation
- Official `vehicle_sheet.py`: PASS, 0 errors, 0 warnings. The original script and JSON/stdout are in validation/.
- Supplemental checks: binary alpha, four unique phases, constant alpha footprint, fixed anchor, nonempty separate lamps contained within the body, and direction-specific bus cells (where applicable).
- Art visually reviewed at enlarged scale. The toy-like cabin/arch proportions remain an intentional artistic compromise. No claim of full runtime performance or release certification.
- Individual PNG cells are under cells/; atlases at package root are the only runtime images. The GIFs are inspection-only; animation is distance-driven using wheelPx, not elapsed time. Palette and timing JSON are QA metadata.

## Claude / Engineering import
1. Stage only the root atlas PNGs into the actual project vehicle sprite directory (e.g. sprites/v7/); adjust `image` paths in a copy of manifest_fragment.json to the corresponding manifest-relative paths. Do not replace the asset manifest. Merge only `vehicles` entries; preserve all other entries. Never import individual inspection cells or source images into the runtime.
2. The four sedan paints follow the contract default order white/red/blue/yellow, maintaining the intended cart mapping. Jeep and bus each have two liveries. No traffic.extra or parked entries are added. Do not alter lanes, traffic, collisions, carts, spawns, beam defaults, or gameplay. Bus has its own left-facing lettered cells and matching lamps; other vehicles mirror at runtime. Bus uses contract example beam [30,198,30].
3. Run the original `tools/pipeline/vehicle_sheet.py` against the staged manifest. Run `test/v7_vehicles.py` and `test/v7_night.py` (including NIGHT-001) with real sheets, check day/night/rain/outage, both directions, distance-driven slow/fast motion, stationary/parked behavior, cart colors, fallback on absent/missing asset, and no light bleeding. Engineering must review actual in-game scale, lamp registration and performance before release. No new parked entries are authorized.
4. Preserve all completed ENV assets and Preview 11 handoff. Target incremental Preview 12 candidate intake only.

**Bus-specific limitation:** the inherited minibus source was isolated from a lower-resolution generated illustration. Directional panels are independently lettered POR PUESTO; the 3×5 pixel font is intended for density-2 inspection and may be hard to read at 1×. The lamps are manually registered small masks and require runtime review.
