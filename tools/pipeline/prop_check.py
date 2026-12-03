#!/usr/bin/env python3
"""Prop / weapon intake validator — handoffs/from-engineering/ART_SPEC_PROPS_WEAPONS_V7.md (V1).

  python3 tools/pipeline/prop_check.py path/to/manifest_fragment.json [--json report.json]

Checks every "props" / "weapons" entry of the fragment against the contract: cell size and anchor, binary alpha and
clean RGB under transparency, nothing below the ground line, padding, colour ceiling, atlas bytes, required states,
permitted visual box (props) and grip / length / thickness (weapons). Prints one line per cell; exit 1 on any error.
Rendering contract only: it never reads or changes HP, collision, placement or any engine data.
"""
import json, os, sys
from PIL import Image

STD, TALL = ((80, 80), (40, 72)), ((96, 112), (48, 104))
# kind: (cell, permitted W x H logical, required states)
PROPS = {
    'trash': (STD, (20, 24), ['intact']), 'box': (STD, (20, 18), ['intact']), 'chair': (STD, (18, 24), ['intact']),
    'table': (STD, (34, 20), ['intact']), 'crate': (STD, (24, 20), ['intact']), 'cone': (STD, (14, 18), ['intact']),
    'pot': (STD, (16, 28), ['intact']), 'barrel': (STD, (16, 21), ['intact']), 'cart': (STD, (26, 26), ['intact']),
    'domino': (STD, (34, 20), ['intact']), 'kiosk': (TALL, (40, 46), ['intact']), 'arcade': (TALL, (22, 46), ['intact']),
    'vending': (TALL, (22, 46), ['intact']), 'mannequin': (TALL, (24, 46), ['intact', 'fallen']), 'scale': (TALL, (16, 40), ['intact', 'broken']),
}
OPTIONAL = {'damaged', 'fallen', 'broken'}
FRUITS = {'#e8a020', '#e03030', '#60b030', '#f0d040', '#f07020', '#ffd840'}
# weapon id: procedural (length, thickness) in logical px — limits are +6 length, +4 thickness
WEAPONS = {'periodico': (14, 3), 'chancleta': (10, 5), 'escoba': (24, 5), 'pan': (18, 3), 'arepa': (9, 7), 'sarten': (17, 8), 'bandeja': (5, 12),
           'bate': (20, 4), 'silla': (14, 10), 'cuatro': (20, 8), 'barrera': (32, 3), 'mandarria': (20, 10), 'cono': (13, 6), 'platano': (20, 5),
           'tequeno': (16, 6), 'frescolita': (16, 7), 'queso': (12, 10), 'pollo': (16, 8), 'paraguas': (21, 6), 'dorada': (10, 6)}
MAX_COLORS, MAX_BYTES, DEN, PAD = 48, 96 * 1024, 2, 2


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    path = sys.argv[1]; frag = json.load(open(path, encoding='utf-8')); base = os.path.dirname(os.path.abspath(path))
    errs, warns, rows = [], [], []
    def E(m): errs.append(m)
    imgs = {}
    def img(rel):
        if rel not in imgs:
            f = os.path.join(base, rel)
            if not os.path.exists(f): E(f'{rel}: image missing'); imgs[rel] = None
            else:
                if os.path.getsize(f) > MAX_BYTES: E(f'{rel}: {os.path.getsize(f)} bytes > {MAX_BYTES}')
                imgs[rel] = Image.open(f).convert('RGBA')
        return imgs[rel]

    def cell(tag, d, i):
        im = img(d['image'])
        if im is None: return None
        fw, fh = d['frameW'], d['frameH']; cols = im.width // fw; n = cols * (im.height // fh)
        if not isinstance(i, int) or i < 0 or i >= n: E(f'{tag}: cell index {i} outside atlas ({n} cells)'); return None
        c = im.crop(((i % cols) * fw, (i // cols) * fh, (i % cols + 1) * fw, (i // cols + 1) * fh)); px = c.load()
        alphas, dirty, cols_ = set(), 0, set()
        for y in range(fh):
            for x in range(fw):
                r, g, b, a = px[x, y]; alphas.add(a)
                if a == 0 and (r or g or b): dirty += 1
                if a: cols_.add((r, g, b))
        if not alphas <= {0, 255}: E(f'{tag}: non-binary alpha {sorted(alphas - {0, 255})[:5]}')
        if dirty: E(f'{tag}: {dirty} transparent pixels with non-zero RGB')
        if len(cols_) > MAX_COLORS: E(f'{tag}: {len(cols_)} opaque colours > {MAX_COLORS}')
        bb = c.getbbox()
        if not bb: E(f'{tag}: empty cell'); return None
        if bb[0] < PAD or bb[1] < PAD or bb[2] > fw - PAD or bb[3] > fh - PAD: E(f'{tag}: opaque bbox {bb} inside the {PAD}px padding')
        return c, bb, len(cols_)

    for kind, d in frag.get('props', {}).items():
        if kind not in PROPS: E(f'props.{kind}: unsupported kind (supported: {", ".join(PROPS)})'); continue
        (cw, ch), anc = PROPS[kind][0]; (pw, ph), req = PROPS[kind][1], PROPS[kind][2]
        if (d.get('frameW'), d.get('frameH')) != (cw, ch): E(f'props.{kind}: cell {d.get("frameW")}x{d.get("frameH")} != {cw}x{ch}')
        if list(d.get('anchor') or []) != list(anc): E(f'props.{kind}: anchor {d.get("anchor")} != {list(anc)}')
        if d.get('density', DEN) != DEN: E(f'props.{kind}: density {d.get("density")} != {DEN}')
        st = d.get('states') or {}
        for r in req:
            if r not in st: E(f'props.{kind}: required state "{r}" missing')
        for s in st:
            if s != 'intact' and s not in OPTIONAL: E(f'props.{kind}: unknown state "{s}"')
        sets = [('states', st)] + [(f'variants[{k}]', v) for k, v in (d.get('variants') or {}).items()]
        for k in (d.get('variants') or {}):
            if k not in FRUITS: E(f'props.{kind}: variant key {k} is not an engine fruit colour')
        if d.get('variants') and kind != 'crate': E(f'props.{kind}: variants are defined for crate only')
        if d.get('screen') and kind != 'arcade': E(f'props.{kind}: screen frames are defined for arcade only')
        allcells = [(f'{nm}.{s}', i) for nm, S in sets for s, i in S.items()] + [(f'screen[{n}]', i) for n, i in enumerate((d.get('screen') or {}).get('frames', []))]
        for tag, i in allcells:
            r = cell(f'props.{kind}.{tag}', d, i)
            if not r: continue
            c, bb, nc = r; ax, ay = anc
            if bb[3] > ay: E(f'props.{kind}.{tag}: {bb[3] - ay} opaque row(s) below the ground line y={ay}')
            if bb[3] < ay: warns.append(f'props.{kind}.{tag}: lowest opaque row {bb[3] - 1} is {ay - bb[3]} px above the ground line (floating)')
            half = max(ax - bb[0], bb[2] - ax) / DEN; hgt = (ay - bb[1]) / DEN
            if 2 * half > pw: E(f'props.{kind}.{tag}: visual width {2 * half:g} (centred on anchor) > permitted {pw}')
            if hgt > ph: E(f'props.{kind}.{tag}: visual height {hgt:g} > permitted {ph}')
            rows.append(f'OK   props.{kind}.{tag}: bbox {bb} -> {(bb[2] - bb[0]) / DEN:g}x{hgt:g} logical (permitted {pw}x{ph}), {nc} colours')

    for wid, d in frag.get('weapons', {}).items():
        if wid not in WEAPONS: E(f'weapons.{wid}: unsupported weapon id'); continue
        L0, T0 = WEAPONS[wid]; st = d.get('states') or {}
        if d.get('density', DEN) != DEN: E(f'weapons.{wid}: density != {DEN}')
        if d.get('frameW', 999) > 96 or d.get('frameH', 999) > 48: E(f'weapons.{wid}: cell {d.get("frameW")}x{d.get("frameH")} > 96x48')
        if 'held' not in st: E(f'weapons.{wid}: required state "held" missing')
        g = d.get('grip')
        if not (isinstance(g, list) and len(g) == 2): E(f'weapons.{wid}: grip [gx, gy] missing'); continue
        for s, i in st.items():
            if s not in ('held', 'ground'): E(f'weapons.{wid}: unknown state "{s}"'); continue
            r = cell(f'weapons.{wid}.{s}', d, i)
            if not r: continue
            c, bb, nc = r; px = c.load(); gx, gy = g
            near = any(0 <= gx + dx < c.width and 0 <= gy + dy < c.height and px[gx + dx, gy + dy][3] for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if not near: E(f'weapons.{wid}.{s}: grip {g} is not on / within 1 px of the sprite')
            L = (bb[2] - gx) / DEN; T = (bb[3] - bb[1]) / DEN
            if bb[0] < gx - 2 * DEN: E(f'weapons.{wid}.{s}: {(gx - bb[0]) / DEN:g} px of art behind the grip (art must point right from the grip)')
            if L > L0 + 6: E(f'weapons.{wid}.{s}: length {L:g} > {L0 + 6} (procedural {L0} + 6)')
            if T > T0 + 4: E(f'weapons.{wid}.{s}: thickness {T:g} > {T0 + 4} (procedural {T0} + 4)')
            rows.append(f'OK   weapons.{wid}.{s}: grip {g}, length {L:g}/{L0 + 6}, thickness {T:g}/{T0 + 4}, {nc} colours')

    for r in rows: print(r)
    for w in warns: print('WARN', w)
    for e in errs: print('ERROR', e)
    print(f'{path}: {len(rows)} cells checked, {len(errs)} errors, {len(warns)} warnings')
    if '--json' in sys.argv: json.dump({'errors': errs, 'warnings': warns, 'ok': rows}, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=1)
    sys.exit(1 if errs else 0)


if __name__ == '__main__':
    main()
