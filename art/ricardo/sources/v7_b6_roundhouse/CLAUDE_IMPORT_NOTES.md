# B6 Roundhouse v1 — provisional experimental candidate

Engine Preview 4 ATK.round: d=0.42, a=[0.12,0.24], r=[-6,36], pose=kickhi. POSE2ANIM maps kickhi to roundhouse. No mechanics changes.

Atlas four 176×168 cells, density 2, anchor [80,160]. Playback 1,2,3,4,2,1 with 30/60/30/130/90/80 ms; use syncWeights with sync:attack. Frame 4 contact from 120–250 ms; remap local zero-based indices if merged. Frame 1 exact A1 guard; no need to import duplicate idle assets separately.

Normalized PNGs are authoritative; raw source is a presentation board, included only for provenance. Disregard its printed values and B7 art.

## Limitations
- Both generation attempts produced presentation boards instead of isolated high-resolution cells. Three action poses were extracted from the second board, segmented, shadow-trimmed, and mapped to the canonical palette; board claims and its B7 art are not authoritative or delivered as B7 assets.
- The source has longer hair and incidental wrist jewelry. Local tinting reduces jewelry; residual bands, hair variation, pose-dependent calf/torso shape and texture differences remain. The poses are not approved standalone masters.
- Common 0.60 scaling with localized upper-body registration (up to 17 sheet px) on chamber and high extension; no full-cell translation during the attack beyond source registration. The pivot sole center stays within 1 px of A1, but sole shape changes substantially and exact boot-pixel locking is not achieved.
- Full high extension is brief (90–120 ms); the lower sweep is the measured contact pose (120–250 ms). Retraction reuses the chamber, which may cause an abrupt rotation reversal.
- Reach measured on the visually identified farthest kicking boot; contact height is measured, not a separate approved target. Hand points are approximate. Preview 4 engine source was checked; Preview 6 actual runtime, contact behavior, and official validator not tested.

Run official validator and verify hit alignment, both facings, combo from front kick, pose continuity and recovery in Preview 6.
