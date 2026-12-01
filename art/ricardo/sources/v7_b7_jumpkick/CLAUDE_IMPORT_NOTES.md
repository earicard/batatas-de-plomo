# B7 Jump Kick v1 — experimental candidate

Use `jumpkick` for engine action/pose `jkick`. Preview 4 source: ATK.jkick d=0.6, a=[0,0.6], r=[2,32], dmg=22, kb=190, launch=60, air=1. Engine may terminate attack on landing; do not alter physics, damage or hit logic. Preview 6 handoff archive was inspected but contains no updated engine code.

176 × 168 cells, density 2, anchor [80,160], right-facing. Use the local atlas indices from the manifest, remapping when merged. Sync to attack progress, durations 100/160/220/120 ms, sequence 1/2/3/2. All three distinct frames depict active extension. No grounded guard frame, takeoff or landing is included in attack playback; existing A6 jump/land and A1 guard handle these states. No world-space movement baked in. Hand coordinates approximate.

Source is one new high-resolution illustrated pose and two localized trailing-leg variations. Static torso/head/front leg are locked in normalized images; source original preserved. Canonical A1 reference included for inspection only. No new palette colors; CIELAB mapping without dithering (reserved teeth highlight exception).

Review hair and body continuity, root alignment, actual airborne target contact, short and long jumps, landing interrupts and both facings in Preview 6. Official validator and engine runtime not run here.
