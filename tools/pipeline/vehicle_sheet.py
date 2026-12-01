#!/usr/bin/env python3
"""Validate V7 vehicle sheets in a manifest (contract: art/ART_SPEC_VEHICLES_V7.md).

  python3 tools/pipeline/vehicle_sheet.py --manifest <manifest.json> [--root <dir images are relative to>] [--report out.json]

Checks only; never edits art. Exit code 1 when an ERROR is found (WARN does not fail).
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image

# S1 footprint = the current procedural drawCar / drawMoto envelope in game px (length, height above the ground line)
S1 = {'car': (46, 26), 'taxi': (46, 26), 'jeep': (40, 24), 'utility': (46, 28), 'bus': (64, 32), 'moto': (28, 21), 'bike': (26, 20)}
TOL_L, TOL_H = 3, 4          # allowed growth over the S1 envelope (game px); shrink is a WARN beyond 4 px
MAX_COLORS = 48
BASE_KINDS = ['car', 'jeep', 'bus', 'moto', 'bike']


def base_kind(key, V):
    if key in S1: return key
    for k, d in V.items():   # variants inherit the kind that lists them
        if key in (d.get('variants') or []): return base_kind(k, V)
    return None


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--manifest', required=True); ap.add_argument('--root'); ap.add_argument('--report')
    a = ap.parse_args(); M = json.load(open(a.manifest, encoding='utf-8')); root = a.root or os.path.dirname(os.path.abspath(a.manifest))
    V = M.get('vehicles') or {}; out = {'vehicles': {}, 'errors': [], 'warnings': []}
    def err(k, m): out['errors'].append(f'{k}: {m}')
    def warn(k, m): out['warnings'].append(f'{k}: {m}')
    if not V: err('manifest', 'no "vehicles" block')
    for key, d in V.items():
        kind = base_kind(key, V); rep = out['vehicles'].setdefault(key, {'kind': kind})
        if not kind: warn(key, 'unknown kind (not car/taxi/jeep/utility/bus/moto/bike or a listed variant): only used if the engine asks for it'); kind = 'car'
        for f in ('image', 'frameW', 'frameH', 'anims'):
            if f not in d: err(key, f'missing "{f}"')
        if 'image' not in d or 'frameW' not in d or 'frameH' not in d: continue
        p = os.path.join(root, d['image'])
        if not os.path.exists(p): err(key, f'image not found {p}'); continue
        im = Image.open(p); rep['size'] = im.size
        if im.mode != 'RGBA': err(key, f'image mode {im.mode}, need RGBA with transparency'); im = im.convert('RGBA')
        A = np.array(im); fw, fh, den = d['frameW'], d['frameH'], d.get('density', 2)
        if im.width % fw or im.height % fh: err(key, f'sheet {im.size} not a whole grid of {fw}x{fh}')
        if den != 2: warn(key, f'density {den} (V7 contract is 2)')
        cols, rows = max(1, im.width // fw), max(1, im.height // fh); n = cols * rows
        ax, ay = d.get('anchor', [fw // 2, fh])
        al = A[..., 3]; semi = int(((al > 0) & (al < 255)).sum())
        if semi: warn(key, f'{semi} semi-transparent px (pixel art should be 0/255 alpha; glass tint may use a flat alpha)')
        cs = set(map(tuple, A[al > 0][:, :3].reshape(-1, 3).tolist())); rep['colors'] = len(cs)
        if len(cs) > MAX_COLORS: err(key, f'{len(cs)} colours > {MAX_COLORS}')
        an = d['anims']
        if 'drive' not in an: err(key, 'missing anims.drive')
        if 'drive_left' in an and 'lights' in an and 'lights_left' not in an: warn(key, 'drive_left without lights_left: left-bound lamps will not glow at night')
        L0, H0 = S1.get(kind, S1['car'])
        for name, sp in an.items():
            fr = [f if isinstance(f, int) else f.get('i') for f in sp.get('frames', [])]
            if not fr: err(key, f'{name}: no frames'); continue
            bad = [f for f in fr if not isinstance(f, int) or f < 0 or f >= n]
            if bad: err(key, f'{name}: frame indices out of range {bad} (sheet has {n} cells)'); continue
            if name.startswith('lights'):
                dr = an.get('drive_left' if name == 'lights_left' else 'drive', {}).get('frames', [])
                if len(fr) not in (1, len(dr)): err(key, f'{name}: {len(fr)} frames, need 1 or the same count as its drive anim ({len(dr)})')
                continue
            ext = []
            for i in fr:
                c = al[(i // cols) * fh:(i // cols + 1) * fh, (i % cols) * fw:(i % cols + 1) * fw] > 0
                ys, xs = np.nonzero(c)
                if not len(xs): err(key, f'{name}: cell {i} is empty'); continue
                if xs.min() == 0 or xs.max() == fw - 1 or ys.min() == 0: warn(key, f'{name}: cell {i} touches the cell edge (clipping risk)')
                ext.append(((xs.max() - xs.min() + 1) / den, (ay - ys.min()) / den, (ys.max() + 1 - ay) / den, (xs.min() - ax) / den, (xs.max() + 1 - ax) / den))
            if not ext: continue
            Lm, Hm, below = max(e[0] for e in ext), max(e[1] for e in ext), max(e[2] for e in ext)
            rep[name] = {'frames': len(fr), 'length': round(Lm, 1), 'height': round(Hm, 1), 'below_ground': round(below, 1),
                         'x_span': [round(min(e[3] for e in ext), 1), round(max(e[4] for e in ext), 1)]}
            if Lm > L0 + TOL_L: err(key, f'{name}: length {Lm:.1f} game px > S1 {L0} (+{TOL_L})')
            if Hm > H0 + TOL_H: err(key, f'{name}: height {Hm:.1f} game px > S1 {H0} (+{TOL_H})')
            if Lm < L0 - 4 or Hm < H0 - 4: warn(key, f'{name}: {Lm:.1f}x{Hm:.1f} game px is much smaller than S1 {L0}x{H0}')
            if below > 2: err(key, f'{name}: {below:.1f} game px below the anchor (ground line); max 2 (contact shadow)')
            if name in ('drive', 'drive_left') and kind not in ('moto', 'bike') and len(fr) < 2: warn(key, f'{name}: single frame, wheels will not turn')
        wp = d.get('wheelPx', 6); rep['wheelPx'] = wp
        if not (2 <= wp <= 16): warn(key, f'wheelPx {wp} outside 2..16')
        bm = d.get('beam')
        if bm is not None and (len(bm) != 3 or bm[2] < 0): err(key, f'beam must be [dx, y, len>=0], got {bm}')
        for v in d.get('variants') or []:
            if v not in V: err(key, f'variant "{v}" has no entry')
    T = M.get('traffic')
    if T:
        for x in T.get('extra', []):
            if x.get('kind') not in V: warn('traffic', f'extra kind {x.get("kind")} has no sheet: it never spawns')
            if not (0 <= x.get('weight', 0) <= 0.5): warn('traffic', f'extra {x.get("kind")} weight {x.get("weight")} (keep <= 0.5)')
    for v in M.get('parked', []):
        if v.get('kind') not in V: warn('parked', f'{v} has no sheet: not drawn')
    print(json.dumps(out, indent=1, ensure_ascii=False))
    print('RESULT', 'FAIL' if out['errors'] else 'PASS', f"{len(out['errors'])} errors, {len(out['warnings'])} warnings")
    if a.report: json.dump(out, open(a.report, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    sys.exit(1 if out['errors'] else 0)


if __name__ == '__main__':
    main()
