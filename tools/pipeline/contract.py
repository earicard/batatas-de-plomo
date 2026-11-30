"""Single source of truth for the Ricardo sprite contract, read from the LIVE manifest.
Nothing here is hard-coded art: frame order, timing and grip points come from assets/manifest.json."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LIVE_MANIFEST = os.path.join(ROOT, 'assets', 'manifest.json')

CELL_W, CELL_H, DENSITY, ANCHOR, COLS = 176, 168, 2, (80, 160), 8
IDLE_HEIGHT = 134            # sheet px (67 game px), V4 idle silhouette y 27..161
HEIGHT_TOL = 8               # +/- sheet px allowed for standing frames
MAX_COLORS_FRAME = 64
AIRBORNE = {'jump', 'jumpkick', 'bellyslam'}   # feet may leave the ground line in these
# hit ranges from src/06_entities.js ATK (game px ahead of the anchor) -> where the art should make contact
CONTACT = {'punch': 26, 'cross': 28, 'slap': 30, 'kick': 34, 'roundhouse': 36, 'uppercut': 28, 'mandarria': 40,
           'jumpkick': 32, 'pechazo': 24, 'lipazo': 32, 'barrigazo': 28}

# grounded animations whose flight frames may lift the lowest pixel up to N sheet px (intentional airborne clearance, run A5: 4–5 px)
FLIGHT_LIFT = {'run': 8}
# middle of each attack's damage window as a fraction of its duration (ATK in src/06_entities.js: a / d)
CONTACT_MID = {'punch': 0.075 / 0.2, 'cross': 0.09 / 0.24, 'kick': 0.135 / 0.32, 'slap': 0.16 / 0.42, 'roundhouse': 0.18 / 0.42, 'uppercut': 0.15 / 0.42}


def live():
    m = json.load(open(LIVE_MANIFEST, encoding='utf-8'))
    return m, m['characters']['ricardo']


def frame_table(r=None):
    """[(index, anim, n_in_anim (1-based), count, timing, hand)] in sheet order."""
    if r is None: r = live()[1]
    rows = []
    for name, a in r['anims'].items():
        fr = a['frames']
        for k, f in enumerate(fr):
            i = f if isinstance(f, int) else f['i']
            timing = 'attack-sync' if a.get('sync') == 'attack' else (f"{a['fps']} fps" if 'fps' in a else f"durations {a.get('durations')}")
            rows.append((i, name, k + 1, len(fr), timing, (f.get('hand') if isinstance(f, dict) else None)))
    return sorted(rows)


def cell_name(anim, n): return f'ricardo_{anim}_{n:02d}.png'
