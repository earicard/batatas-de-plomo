#!/usr/bin/env python3
"""Split / assemble / validate Ricardo sprite sheets against the live contract (image processing only).

  python3 tools/pipeline/sheet.py split    [--sheet assets/sprites/ricardo.png] --out DIR
  python3 tools/pipeline/sheet.py assemble --cells DIR --out assets/preview/ricardo_preview.png
                                           [--manifest-out assets/preview/manifest.json] [--fill-live] [--hands hands.json]
  python3 tools/pipeline/sheet.py validate [--sheet PNG] [--manifest JSON] [--report out.json]

Cells are named ricardo_<anim>_<NN>.png (NN = 1-based frame within the animation), 176x168 RGBA.
assemble keeps frame order, timing and grip points from the live manifest; it never touches the live files
unless --out points at them explicitly.
"""
import argparse, json, os, shutil, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from contract import *


def cut(im, i):
    cols = im.width // CELL_W; return im.crop(((i % cols) * CELL_W, (i // cols) * CELL_H, (i % cols + 1) * CELL_W, (i // cols + 1) * CELL_H))


def cmd_split(a):
    im = Image.open(a.sheet).convert('RGBA'); os.makedirs(a.out, exist_ok=True)
    for i, anim, n, cnt, timing, hand in frame_table(): cut(im, i).save(os.path.join(a.out, cell_name(anim, n)))
    print('split', len(frame_table()), 'cells ->', a.out)


def cmd_assemble(a):
    m, r = live(); rows = frame_table(r); n = max(x[0] for x in rows) + 1
    sheet = Image.new('RGBA', (COLS * CELL_W, ((n + COLS - 1) // COLS) * CELL_H), (0, 0, 0, 0))
    liveim = Image.open(os.path.join(ROOT, 'assets', r['image'])).convert('RGBA')
    missing, used = [], []
    for i, anim, k, cnt, timing, hand in rows:
        p = os.path.join(a.cells, cell_name(anim, k))
        if os.path.exists(p):
            c = Image.open(p).convert('RGBA')
            if c.size != (CELL_W, CELL_H): sys.exit(f'ERROR {p}: {c.size}, expected {CELL_W}x{CELL_H}')
            used.append(cell_name(anim, k))
        elif a.fill_live: c = cut(liveim, i); missing.append(cell_name(anim, k))
        else: sys.exit(f'ERROR missing cell {p} (use --fill-live to keep the live frame)')
        sheet.paste(c, ((i % COLS) * CELL_W, (i // COLS) * CELL_H))
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True); sheet.save(a.out, optimize=True)
    if a.manifest_out:
        m2 = json.loads(json.dumps(m)); rr = m2['characters']['ricardo']
        rr['image'] = os.path.relpath(a.out, os.path.dirname(os.path.abspath(a.manifest_out)))
        if a.hands:
            hands = json.load(open(a.hands))           # {"punch_02": [x, y, angle]} in CELL coordinates
            for name, an in rr['anims'].items():
                for k, f in enumerate(an['frames']):
                    key = f'{name}_{k + 1:02d}'
                    if key in hands and isinstance(f, dict): f['hand'] = hands[key]
        # keep every other referenced image (portraits, cinema) pointing at the live files
        def fix(o):
            if isinstance(o, dict):
                for k2, v in o.items():
                    if k2 == 'image' and isinstance(v, str) and o is not rr: o[k2] = os.path.relpath(os.path.join(ROOT, 'assets', v), os.path.dirname(os.path.abspath(a.manifest_out)))
                    else: fix(v)
            elif isinstance(o, list): [fix(v) for v in o]
        fix(m2)
        json.dump(m2, open(a.manifest_out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'assembled {len(used)} new + {len(missing)} live cells -> {a.out}')


def bbox(c):
    ys, xs = np.where(c[..., 3] > 0)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None


def cmd_validate(a):
    m = json.load(open(a.manifest, encoding='utf-8')); r = m['characters']['ricardo']
    base = os.path.dirname(os.path.abspath(a.manifest)); sheet_path = a.sheet or os.path.join(base, r['image'])
    im = np.array(Image.open(sheet_path).convert('RGBA')); errs, warns, info = [], [], {}
    for k, v in (('frameW', CELL_W), ('frameH', CELL_H), ('density', DENSITY)):
        if r.get(k) != v: errs.append(f'manifest {k}={r.get(k)} (contract {v})')
    if list(r.get('anchor', [])) != list(ANCHOR): errs.append(f'manifest anchor={r.get("anchor")} (contract {list(ANCHOR)})')
    if im.shape[1] % CELL_W or im.shape[0] % CELL_H: errs.append(f'sheet {im.shape[1]}x{im.shape[0]} is not a multiple of the cell')
    live_rows = frame_table(); rows = frame_table(r)
    if [(x[0], x[1], x[2]) for x in rows] != [(x[0], x[1], x[2]) for x in live_rows]: errs.append('frame order/animation structure differs from the live contract')
    cols = im.shape[1] // CELL_W; ncells = cols * (im.shape[0] // CELL_H)
    palette = set()
    for i, anim, k, cnt, timing, hand in rows:
        tag = f'{anim}_{k:02d} (#{i})'
        if i >= ncells: errs.append(f'{tag}: index outside the sheet'); continue
        c = im[(i // cols) * CELL_H:(i // cols + 1) * CELL_H, (i % cols) * CELL_W:(i % cols + 1) * CELL_W]
        al = c[..., 3]; b = bbox(c)
        if b is None: errs.append(f'{tag}: empty frame'); continue
        partial = int(((al > 0) & (al < 255)).sum())
        if partial: errs.append(f'{tag}: {partial} semi-transparent px (alpha must be 0 or 255)')
        edge = int((al[0] > 0).sum() + (al[:, 0] > 0).sum() + (al[:, -1] > 0).sum())
        if edge: errs.append(f'{tag}: touches the cell edge ({edge} px) — likely clipped')
        if anim not in AIRBORNE and abs(b[3] - ANCHOR[1]) > 2: errs.append(f'{tag}: feet at y={b[3]}, expected {ANCHOR[1]}±2 (anchor)')
        if b[3] > ANCHOR[1] + 2: errs.append(f'{tag}: pixels below the ground line (y={b[3]})')
        cols_ = {tuple(p) for p in c[al > 0][:, :3]}; palette |= cols_
        if len(cols_) > MAX_COLORS_FRAME: warns.append(f'{tag}: {len(cols_)} colours (target <= {MAX_COLORS_FRAME})')
        if anim in ('idle', 'stance', 'relaxed', 'breath'):
            h = ANCHOR[1] - b[1] + 1
            if abs(h - IDLE_HEIGHT) > HEIGHT_TOL: errs.append(f'{tag}: standing height {h}px, contract {IDLE_HEIGHT}±{HEIGHT_TOL} (scale drift)')
        if hand and not (0 <= hand[0] < CELL_W and 0 <= hand[1] < CELL_H): errs.append(f'{tag}: grip point {hand[:2]} outside the cell (must be cell coordinates)')
        if anim in CONTACT and k == 2:
            reach = (b[2] - ANCHOR[0]) / DENSITY
            if reach < CONTACT[anim] - 6: warns.append(f'{tag}: visual reach {reach:.0f} game px < hit range {CONTACT[anim]} (attack will look short)')
        info[tag] = {'bbox': b, 'colors': len(cols_)}
    res = {'sheet': sheet_path, 'frames': len(rows), 'sheet_colors': len(palette), 'errors': errs, 'warnings': warns}
    if a.report: json.dump({**res, 'frames_info': info}, open(a.report, 'w'), indent=1)
    print(json.dumps(res, indent=1)); sys.exit(1 if errs else 0)


ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
s = sp.add_parser('split'); s.add_argument('--sheet', default=os.path.join(ROOT, 'assets', 'sprites', 'ricardo.png')); s.add_argument('--out', required=True)
s = sp.add_parser('assemble'); s.add_argument('--cells', required=True); s.add_argument('--out', required=True); s.add_argument('--manifest-out'); s.add_argument('--fill-live', action='store_true'); s.add_argument('--hands')
s = sp.add_parser('validate'); s.add_argument('--sheet'); s.add_argument('--manifest', default=LIVE_MANIFEST); s.add_argument('--report')
a = ap.parse_args(); {'split': cmd_split, 'assemble': cmd_assemble, 'validate': cmd_validate}[a.cmd](a)
