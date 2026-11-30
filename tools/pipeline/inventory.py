#!/usr/bin/env python3
"""Generate the complete Ricardo frame inventory from the LIVE manifest + ATK timing.
Writes art/RICARDO_FRAME_INVENTORY.md, .csv and .json (machine-readable for the art workflow)."""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from contract import *

# attack timing from src/06_entities.js ATK: total duration d, active (hit) window a=[start,end] in seconds
ATK = {'punch': (0.20, 0.04, 0.11), 'cross': (0.24, 0.05, 0.13), 'slap': (0.42, 0.12, 0.20), 'kick': (0.32, 0.09, 0.18), 'roundhouse': (0.42, 0.12, 0.24),
       'uppercut': (0.42, 0.10, 0.20), 'mandarria': (0.52, 0.22, 0.30), 'jumpkick': (0.60, 0.0, 0.60), 'pechazo': (0.46, 0.05, 0.42), 'batatazo': (0.62, 0.10, 0.52),
       'terremoto': (1.15, 0.55, 0.65), 'lipazo': (0.48, 0.15, 0.27), 'barrigazo': (0.62, 0.05, 0.56), 'bellyslam': (0.90, None, None), 'volumen': (1.25, 0.62, 0.72),
       'nacional': (2.30, 1.65, 1.85), 'weapon': (None, None, None)}
POSE = {
 'reference': ['Neutral model pose: standing straight, arms relaxed at sides, belly forward, 3/4 view facing right'],
 'idle': ['Fighting idle A — exhale: stance, fists loosely up, chest/belly low', 'Fighting idle B — inhale: chest and belly rise 1-2 px, shoulders up 1 px (same feet)'],
 'stance': ['Fighting stance A: knees bent, lead (near) foot forward, fists up guarding, torso twisted, belly forward', 'Fighting stance B: same, small bob (1 px down)'],
 'profile': ['Strict side view facing right, standing, arms relaxed (QA / cinematics)'],
 'walk': ['Walk 1: contact — near foot forward heel down, far arm forward', 'Walk 2: passing — near leg under body, body up 1 px', 'Walk 3: contact — far foot forward, near arm forward', 'Walk 4: passing — far leg under body'],
 'run': ['Run 1: push-off, strong forward lean, near leg back', 'Run 2: airborne passing, belly bounce up', 'Run 3: push-off, far leg back', 'Run 4: airborne passing, belly bounce down'],
 'jump': ['Jump 1: launch — crouched push, arms swinging up', 'Jump 2: airborne tuck — knees up, fists up'],
 'land': ['Land: squash — knees bent deep, belly drops, arms out for balance'],
 'punch': ['Jab 1: wind-up — near fist pulled back to chin', 'Jab 2: CONTACT — near arm fully extended at chest height, shoulder rotated in', 'Jab 3: recover — arm returning to guard'],
 'kick': ['Front kick 1: chamber — near knee raised to belly height', 'Front kick 2: CONTACT — near leg fully extended forward at belly height, sole forward', 'Front kick 3: retract — knee chambered, returning'],
 'lipazo': ['Lipazo 1: wind-up — lean back, belly pulled in', 'Lipazo 2: CONTACT — hips and BELLY thrust forward (belly leads the silhouette)', 'Lipazo 3: recover to stance'],
 'cross': ['Cross 1: wind-up — far (rear) fist cocked, torso twisted back', 'Cross 2: CONTACT — far arm fully extended, torso rotated forward', 'Cross 3: recover'],
 'slap': ['Slap 1: raise — open hand high behind', 'Slap 2: CONTACT — open-hand backhand swing through at head height', 'Slap 3: follow-through'],
 'roundhouse': ['Roundhouse 1: chamber — knee up, hips turning', 'Roundhouse 2: CONTACT — leg extended at head height, body tilted back', 'Roundhouse 3: recover'],
 'jumpkick': ['Flying kick: airborne, near leg fully extended forward-down, far leg tucked, arms back'],
 'uppercut': ['Uppercut 1: crouch-load — knees bent, fist low', 'Uppercut 2: CONTACT — rising, fist fully extended overhead', 'Uppercut 3: settle'],
 'mandarria': ['Mandarria 1: both fists clasped high overhead', 'Mandarria 2: CONTACT — clasped fists smashed down in front, knees bent'],
 'pechazo': ['Pechazo 1: lean-in — shoulder and chest forward', 'Pechazo 2: CONTACT — chest/shoulder lunge, far leg extended back'],
 'barrigazo': ['Barrigazo 1: running belly ram — belly thrust forward, arms back', 'Barrigazo 2: held ram — same, belly ripple'],
 'bellyslam': ['Belly slam: airborne belly-flop, body near horizontal, falling, arms and legs spread'],
 'batatazo': ['Batatazo 1: wind-up — twist, far calf loaded', 'Batatazo 2: CONTACT — spinning calf kick, leg out to the side', 'Batatazo 3: recover'],
 'terremoto': ['Terremoto 1: near knee lifted high, arms up', 'Terremoto 2: IMPACT — stomp, knees bent wide, fists down'],
 'nacional': ['Barrigazo Nacional 1: power-up — fists clenched at hips, chest out', 'Nacional 2: peak flex — double biceps, belly forward', 'Nacional 3: finishing strike — belly and arms forward'],
 'volumen': ['Volumen 1: inhale — chest and belly swell, shoulders up', 'Volumen 2: release — expanded pose, arms out'],
 'weapon': ['Weapon 1: EMPTY gripping fist raised high behind the head (weapon drawn by engine)', 'Weapon 2: swing through — gripping fist forward at chest height', 'Weapon 3: follow-through — fist low and forward'],
 'flex': ['Flex 1: double biceps, fists at head height', 'Flex 2: same, belly pushed out (alternate beat)'],
 'pat': ['Pat 1: near hand raised over belly', 'Pat 2: hand patting the belly (belly ripples)'],
 'scratchb': ['Scratch 1: hand on belly side', 'Scratch 2: hand moved (scratching)'],
 'belly': ['Proudly looks down at his belly, hands on hips'],
 'breath': ['Breath in: chest/belly expanded', 'Breath out: relaxed'],
 'laugh': ['Laugh 1: head back, mouth open, hand on belly', 'Laugh 2: shoulders shaking (1 px), belly bounce'],
 'watch': ['Checks his bare wrist, impatient'],
 'yawn': ['Yawn: mouth wide, one arm stretched up'],
 'stretch': ['Stretch: both arms up overhead'],
 'salsa': ['Salsa 1: step left, hips', 'Salsa 2: step back, arms up', 'Salsa 3: step right, spin start', 'Salsa 4: return, arms out'],
 'victory': ['Victory 1: fist raised high, grin', 'Victory 2: fist pump, belly out'],
 'bellyhit': ['Belly hit 1: belly dents inward from a hit — NO pain, unimpressed face', 'Belly hit 2: belly rebounds outward (ripple)'],
 'relaxed': ['Relaxed 1: weight on one leg, hand on belly', 'Relaxed 2: tiny shift / breath'],
}
_, r = live(); rows = []
for i, anim, k, n, timing, hand in frame_table(r):
    a = r['anims'][anim]
    if a.get('sync') == 'attack':
        d, s0, s1 = ATK[anim]
        if d:
            fs, fe = (k - 1) / n * d, k / n * d   # even spread over the attack duration
            dur = round(d / n, 3); active = s0 is not None and fe > s0 and fs < s1
            tim = f'{fs:.3f}-{fe:.3f}s of {d}s' + (' · HIT ACTIVE' if active else '')
        else: dur = ''; tim = 'weapon swing (duration = weapon speed + 0.12 s)'; active = False
    else:
        dur = round(1 / a['fps'], 3) if 'fps' in a else ''; tim = f"{a.get('fps')} fps loop"; active = False
    rows.append({'index': i, 'file': cell_name(anim, k), 'anim': anim, 'frame': k, 'of': n, 'cell_w': CELL_W, 'cell_h': CELL_H,
                 'anchor_x': ANCHOR[0], 'anchor_y': ANCHOR[1], 'density': DENSITY, 'seconds': dur, 'timing': tim,
                 'grounded': anim not in AIRBORNE, 'hit_range_game_px': CONTACT.get(anim, ''), 'grip_cell_xy': hand[:2] if hand else '',
                 'pose': POSE[anim][k - 1]})
out = os.path.join(ROOT, 'art'); json.dump(rows, open(os.path.join(out, 'RICARDO_FRAME_INVENTORY.json'), 'w'), indent=1, ensure_ascii=False)
with open(os.path.join(out, 'RICARDO_FRAME_INVENTORY.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); [w.writerow({**x, 'grip_cell_xy': ' '.join(map(str, x['grip_cell_xy'])) if x['grip_cell_xy'] else ''}) for x in rows]
md = ['# Ricardo — complete frame inventory (live contract, 83 frames)', '',
      'Generated by `tools/pipeline/inventory.py` from `assets/manifest.json` and the ATK table. Every frame: **176×168 px RGBA, density 2, anchor (80,160), facing right**. '
      'Also as CSV/JSON (`art/RICARDO_FRAME_INVENTORY.csv|json`).', '',
      '- **seconds** = how long the frame is on screen (attack frames are spread evenly over the attack; `HIT ACTIVE` = the hit is live during this frame, so it must show the contact pose).',
      '- **grip** = current V4 weapon grip point (cell px); re-measured for the new art.', '- Airborne (no ground contact): `jump`, `jumpkick`, `bellyslam`.', '',
      '| # | File | Frames | Seconds | Timing | Hit range | Required pose |', '|---|---|---|---|---|---|---|']
for x in rows: md.append(f"| {x['index']} | `{x['file']}` | {x['frame']}/{x['of']} | {x['seconds']} | {x['timing']} | {x['hit_range_game_px']} | {x['pose']} |")
open(os.path.join(out, 'RICARDO_FRAME_INVENTORY.md'), 'w', encoding='utf-8').write('\n'.join(md) + '\n')
print(len(rows), 'frames ->', out)
