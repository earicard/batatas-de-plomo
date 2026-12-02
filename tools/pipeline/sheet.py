#!/usr/bin/env python3
"""Split / assemble / validate Ricardo sprite sheets against the live contract (image processing only).

  python3 tools/pipeline/sheet.py split    [--sheet assets/sprites/ricardo.png] --out DIR
  python3 tools/pipeline/sheet.py assemble --cells DIR --out PNG [--manifest-out JSON] [--fill-live]
                                           [--as-exp] [--allow-extend] [--timing timing.json] [--hands hands.json]
  python3 tools/pipeline/sheet.py validate [--manifest JSON] [--key ricardo|ricardo_exp] [--allow-extend] [--report out.json]

Cells: ricardo_<anim>_<NN>.png (NN = 1-based frame within the animation), 176x168 RGBA.
--as-exp      write the new sheet as characters.ricardo_exp next to the untouched live characters.ricardo
              (preview builds: lab + F2 switch). Without it the new sheet replaces characters.ricardo in the
              OUTPUT manifest only (used for the final production assembly after approval).
--allow-extend  an animation may have more cells than the live contract (e.g. a 6-frame idle); indices are
              renumbered, timing kept or overridden by --timing {"idle": {"fps": 8}, "punch": {"syncWeights": [1,2,3,1]}}.
"""
import argparse, json, os, sys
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


def provided(cells_dir, anim):
    n = 0
    while os.path.exists(os.path.join(cells_dir, cell_name(anim, n + 1))): n += 1
    return n


def cmd_assemble(a):
    m, r = live()
    if a.base_manifest: m = json.load(open(a.base_manifest, encoding='utf-8'))   # add another experimental sheet to an existing preview manifest
    liveim = Image.open(os.path.join(ROOT, 'assets', r['image'])).convert('RGBA')
    timing = json.load(open(a.timing)) if a.timing else {}
    tdef = json.load(open(a.timing_defaults)) if a.timing_defaults else {}
    def default_durations(name, n):   # cycle split over n steps; weighted when the preset matches the step count
        pr = tdef.get(name)
        if not pr or not n: return None
        w = pr.get('weights%d' % n) or [1.0] * n; tot = sum(w)
        return [round(pr['cycle'] * x / tot, 4) for x in w]
    hands = json.load(open(a.hands)) if a.hands else {}
    cells, anims, delivered, filled, bases = [], {}, [], 0, {}
    prov = {k: v for k, v in (json.load(open(a.provisional, encoding='utf-8')) if a.provisional else {}).items() if not k.startswith('_')}
    for name, an in r['anims'].items():
        live_fr = an['frames']; n_live = len(live_fr); n_new = provided(a.cells, name)
        if name in prov and not n_new: continue   # built below from delivered V7 cells (no V4 cells in this sheet)
        if a.idle_alias and name in IDLE_FAMILY and not n_new and provided(a.cells, 'idle'): continue   # aliased to the batch idle below
        if n_new > n_live and not a.allow_extend: sys.exit(f'ERROR {name}: {n_new} cells > contract {n_live} (use --allow-extend)')
        n = max(n_live, n_new) if a.allow_extend else n_live
        if n_new: delivered.append(name)
        if 0 < n_new < n: print(f'note: {name} has {n_new}/{n} new cells; the rest keep live art' + ('' if a.fill_live else ' -> ERROR (no --fill-live)'))
        new = {k: v for k, v in an.items() if k != 'frames'}
        if n != n_live: new.pop('durations', None); new.pop('syncWeights', None)
        tm = dict(timing.get(name, {})); seq = tm.pop('sequence', None)
        if n_new and 'durations' not in tm and 'fps' not in tm and default_durations(name, len(seq) if seq else max(n_live, n_new) if a.allow_extend else n_live):
            tm['durations'] = default_durations(name, len(seq) if seq else max(n_live, n_new) if a.allow_extend else n_live)
        new.update(tm); fr = []
        if 'durations' in tm: new.pop('fps', None)
        if seq and n_new:
            # explicit playback order over the delivered cells (repeats / ping-pong / holds) — each cell stored once
            if any(not (1 <= c <= n_new) for c in seq): sys.exit(f'ERROR {name}: sequence {seq} refers to cells outside 1..{n_new}')
            base = len(cells); bases[name] = base
            for c in range(n_new):
                im_ = Image.open(os.path.join(a.cells, cell_name(name, c + 1))).convert('RGBA')
                if im_.size != (CELL_W, CELL_H): sys.exit(f'ERROR {name} cell {c + 1}: {im_.size}')
                cells.append(im_)
            for k, c in enumerate(seq):
                lf = live_fr[min(c - 1, n_live - 1)]; hand = hands.get(f'{name}_{c:02d}', lf.get('hand') if isinstance(lf, dict) else None)
                fr.append({'i': base + c - 1, **({'hand': hand} if hand else {})})
            if 'durations' in new and len(new['durations']) != len(seq): sys.exit(f'ERROR {name}: {len(new["durations"])} durations for {len(seq)} sequence steps')
            new['frames'] = fr; new['cells'] = n_new; anims[name] = new; continue
        for k in range(n):
            p = os.path.join(a.cells, cell_name(name, k + 1))
            if k < n_new:
                c = Image.open(p).convert('RGBA')
                if c.size != (CELL_W, CELL_H): sys.exit(f'ERROR {p}: {c.size}, expected {CELL_W}x{CELL_H}')
            elif a.fill_live: lf = live_fr[min(k, n_live - 1)]; c = cut(liveim, lf if isinstance(lf, int) else lf['i']); filled += 1
            else: sys.exit(f'ERROR missing cell {p} (use --fill-live to keep the live frame)')
            lf = live_fr[min(k, n_live - 1)]; hand = hands.get(f'{name}_{k + 1:02d}', lf.get('hand') if isinstance(lf, dict) else None)
            fr.append({'i': len(cells), **({'hand': hand} if hand else {})}); cells.append(c)
        new['frames'] = fr; anims[name] = new
    # animations outside the live contract (e.g. to_relaxed / to_fight): assembled from the batch's timing.json;
    # "cells_from": another animation's cell bank is reused (no duplicated images), e.g. to_fight = to_relaxed played backwards
    for name, tm0 in timing.items():
        if name in r['anims'] or not isinstance(tm0, dict): continue
        tm = dict(tm0); seq = tm.pop('sequence', None); src = tm.pop('cells_from', name); n_new = provided(a.cells, src)
        if not n_new: continue
        if src not in bases:
            bases[src] = len(cells)
            for c in range(n_new):
                im_ = Image.open(os.path.join(a.cells, cell_name(src, c + 1))).convert('RGBA')
                if im_.size != (CELL_W, CELL_H): sys.exit(f'ERROR {src} cell {c + 1}: {im_.size}')
                cells.append(im_)
        seq = seq or list(range(1, n_new + 1))
        if any(not (1 <= c <= n_new) for c in seq): sys.exit(f'ERROR {name}: sequence {seq} outside 1..{n_new}')
        if 'durations' in tm and len(tm['durations']) != len(seq): sys.exit(f'ERROR {name}: {len(tm["durations"])} durations for {len(seq)} steps')
        fr = []
        for c in seq:
            hand = hands.get(f'{src}_{c:02d}'); fr.append({'i': bases[src] + c - 1, **({'hand': hand} if hand else {})})
        anims[name] = dict(tm, frames=fr, cells=n_new, **({'cellsFrom': src} if src != name else {})); delivered.append(name)
    # PROVISIONAL V7 substitutes (--provisional): undelivered animations assembled from cells already in this sheet, so the
    # experimental Ricardo never switches to V4 art mid-combat. Marked provisional + aliasOf; contact window handled by the engine.
    extra = {}
    def cell_of(src, c):
        if src in bases: return bases[src] + c - 1
        if src in anims and src in delivered and not anims[src].get('aliasOf'): return anims[src]['frames'][c - 1]['i']
        # archived bank (e.g. "crossv1:3" = ricardo_crossv1_03.png kept after a revision replaced cross): stored once, used only by provisional entries
        f = os.path.join(a.cells, cell_name(src, c))
        if os.path.exists(f):
            if (src, c) not in extra:
                im_ = Image.open(f).convert('RGBA')
                if im_.size != (CELL_W, CELL_H): sys.exit(f'ERROR {src} cell {c}: {im_.size}')
                extra[(src, c)] = len(cells); cells.append(im_)
            return extra[(src, c)]
        sys.exit(f'ERROR provisional: {src}:{c} is not a delivered cell')
    for name, pv in prov.items():
        if name in delivered: print(f'note: {name} has delivered V7 art; provisional entry ignored'); continue
        if name not in r['anims']: sys.exit(f'ERROR provisional: unknown animation {name}')
        fr = []
        for k, ref in enumerate(pv['cells']):
            src, c = ref.split(':'); c = int(c); hand = hands.get(f'{src}_{c:02d}')
            fr.append({'i': cell_of(src, c), **({'hand': hand} if hand else {}), **({'flip': 1} if k in pv.get('flip', []) else {})})
        c0, c1 = pv['contact']; n = len(fr); d0, a0, a1 = pv['atk']; a0 = min(a0, d0); a1 = min(max(a1, a0), d0)
        w = [a0 / max(c0, 1)] * c0 + [(a1 - a0) / (c1 - c0 + 1)] * (c1 - c0 + 1) + ([(d0 - a1) / (n - 1 - c1)] * (n - 1 - c1) if n - 1 > c1 else [])
        if n - 1 == c1 and d0 > a1: w[-1] += d0 - a1
        w = [round(max(x, 0.0), 4) for x in w]
        anims[name] = {**{k: v for k, v in r['anims'][name].items() if k not in ('frames', 'fps', 'durations', 'syncWeights', 'hand')}, 'frames': fr, 'contact': [c0, c1],
                       'syncWeights': w, 'provisional': True, 'aliasOf': pv['cells'][0].split(':')[0], 'note': pv.get('note', ''),
                       **({'contactLoop': pv['contactLoop']} if pv.get('contactLoop') else {})}
    # preview option: undelivered run reuses this batch's own walk, sped up by the engine's speed ratio (135/72), so walk->run never swaps art
    if a.idle_alias and 'walk' in delivered and 'run' not in delivered and 'run' in anims:
        wk = anims['walk']; ru = {k: v for k, v in wk.items()}; ru['aliasOf'] = 'walk'; ratio = 72 / 135
        if wk.get('durations'): ru['durations'] = [round(x * ratio, 4) for x in wk['durations']]; ru.pop('fps', None)
        else: ru['fps'] = round((wk.get('fps') or 10) / ratio, 2)
        anims['run'] = ru
    # preview option: undelivered standing/personality animations reuse this batch's own delivered idle (whole animation, no V4/V7 mixing)
    if a.idle_alias and 'idle' in delivered:
        for name in IDLE_FAMILY:
            if name in r['anims'] and name not in delivered:
                # personality reactions only happen while relaxed: once a relaxed animation is delivered they reuse it (no pop to the fighting idle)
                src = 'relaxed' if name in RELAXED_FAMILY and 'relaxed' in delivered else 'idle'
                anims[name] = {k: v for k, v in anims[src].items()}; anims[name]['aliasOf'] = src
                if src == 'relaxed': continue
                tdur = (timing.get(name) or {}).get('durations') or default_durations(name, len(anims[name]['frames']))
                if tdur and len(tdur) == len(anims[name]['frames']): anims[name]['durations'] = tdur; anims[name].pop('fps', None)
    rows = (len(cells) + COLS - 1) // COLS
    sheet = Image.new('RGBA', (COLS * CELL_W, rows * CELL_H), (0, 0, 0, 0))
    for i, c in enumerate(cells): sheet.paste(c, ((i % COLS) * CELL_W, (i // COLS) * CELL_H))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); sheet.save(a.out, optimize=True)
    if a.manifest_out:
        mdir = os.path.dirname(os.path.abspath(a.manifest_out)); os.makedirs(mdir, exist_ok=True)
        m2 = json.loads(json.dumps(m))
        def fix(o):
            if a.base_manifest: return   # every live image path re-pointed relative to the new manifest
            if isinstance(o, dict):
                for k2, v in o.items():
                    if k2 == 'image' and isinstance(v, str): o[k2] = os.path.relpath(os.path.join(ROOT, 'assets', v), mdir)
                    else: fix(v)
            elif isinstance(o, list): [fix(v) for v in o]
        fix(m2)
        entry = {k: v for k, v in r.items() if k != 'anims'}; entry.update(image=os.path.relpath(os.path.abspath(a.out), mdir), anims=anims, delivered=delivered)
        if a.label: entry['label'] = a.label
        if a.as_exp: m2['characters'][a.key] = entry; m2['preview'] = True
        else: m2['characters']['ricardo'] = entry
        json.dump(m2, open(a.manifest_out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(f'assembled {len(cells)} frames ({len(cells) - filled} new, {filled} live) -> {a.out}; delivered: {delivered}')


def bbox(c):
    ys, xs = np.where(c[..., 3] > 0)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None


RELAXED_FAMILY = ('breath', 'pat', 'scratchb', 'belly', 'laugh', 'watch', 'yawn', 'stretch', 'salsa', 'flex')
IDLE_FAMILY = ('relaxed', 'reference', 'stance', 'profile', 'breath', 'pat', 'scratchb', 'belly', 'laugh', 'watch', 'yawn', 'stretch', 'salsa', 'victory', 'flex', 'bellyhit')


def contact_frame(n, an=None, name=None):
    # 1-based. With syncWeights: the sequence position on screen at the middle of the real damage window; else 3 frames -> 2, 4 -> 3
    w = (an or {}).get('syncWeights')
    if w and name in CONTACT_MID:
        tot, acc, s = sum(w), 0.0, CONTACT_MID[name] * sum(w)
        for k, x in enumerate(w):
            if s < acc + x: return k + 1
            acc += x
    return n - 1 if n >= 3 else n


def cmd_validate(a):
    m = json.load(open(a.manifest, encoding='utf-8')); r = m['characters'][a.key]
    base = os.path.dirname(os.path.abspath(a.manifest)); sheet_path = os.path.join(base, r['image'])
    im = np.array(Image.open(sheet_path).convert('RGBA')); errs, warns, info = [], [], {}
    for k, v in (('frameW', CELL_W), ('frameH', CELL_H), ('density', DENSITY)):
        if r.get(k) != v: errs.append(f'manifest {k}={r.get(k)} (contract {v})')
    if list(r.get('anchor', [])) != list(ANCHOR): errs.append(f'manifest anchor={r.get("anchor")} (contract {list(ANCHOR)})')
    if im.shape[1] % CELL_W or im.shape[0] % CELL_H: errs.append(f'sheet {im.shape[1]}x{im.shape[0]} is not a multiple of the cell')
    _, lr = live(); live_counts = {n: len(an['frames']) for n, an in lr['anims'].items()}
    for n, c in live_counts.items():
        got = len(r['anims'].get(n, {}).get('frames', []))
        if r['anims'].get(n, {}).get('aliasOf'): continue   # preview alias of a delivered animation, not delivered art
        if got == 0: errs.append(f'animation {n} missing')
        elif got < c: errs.append(f'animation {n}: {got} frames < contract {c}')
        elif got > c and not a.allow_extend: errs.append(f'animation {n}: {got} frames > contract {c} (extension not allowed)')
    extra = set(r['anims']) - set(live_counts) - {'to_relaxed', 'to_fight'}   # one-shot transitions the engine plays when present
    if extra: warns.append(f'extra animations not used by the engine: {sorted(extra)}')
    for name, an in r['anims'].items():   # timing data must match the frame list
        if an.get('durations') is not None:
            if len(an['durations']) != len(an['frames']): errs.append(f'animation {name}: {len(an["durations"])} durations for {len(an["frames"])} frames')
            if any((not isinstance(x, (int, float))) or x <= 0 for x in an['durations']): errs.append(f'animation {name}: durations must be > 0 s')
        if an.get('syncWeights') is not None and len(an['syncWeights']) != len(an['frames']): errs.append(f'animation {name}: syncWeights length != frames')
    cols = im.shape[1] // CELL_W; ncells = cols * (im.shape[0] // CELL_H); palette = set()
    for name, an in r['anims'].items():
        n = len(an['frames'])
        for k, f in enumerate(an['frames']):
            i = f if isinstance(f, int) else f['i']; hand = f.get('hand') if isinstance(f, dict) else None; tag = f'{name}_{k + 1:02d} (#{i})'
            if i >= ncells: errs.append(f'{tag}: index outside the sheet'); continue
            c = im[(i // cols) * CELL_H:(i // cols + 1) * CELL_H, (i % cols) * CELL_W:(i % cols + 1) * CELL_W]
            al = c[..., 3]; b = bbox(c)
            if b is None: errs.append(f'{tag}: empty frame'); continue
            partial = int(((al > 0) & (al < 255)).sum())
            if partial: errs.append(f'{tag}: {partial} semi-transparent px (alpha must be 0 or 255)')
            edge = int((al[0] > 0).sum() + (al[:, 0] > 0).sum() + (al[:, -1] > 0).sum())
            if edge: errs.append(f'{tag}: touches the cell edge ({edge} px) — likely clipped')
            lift = ANCHOR[1] - 1 - b[3]
            if (name in FLIGHT_LIFT or (an.get('provisional') and an.get('aliasOf') in FLIGHT_LIFT)) and 2 < lift <= FLIGHT_LIFT.get(name, FLIGHT_LIFT.get(an.get('aliasOf'), 0)): warns.append(f'{tag}: airborne frame, lowest pixel {lift} px above the ground (intentional flight, max {FLIGHT_LIFT.get(name, 8)})')
            elif name not in AIRBORNE and abs(b[3] - ANCHOR[1]) > 2: errs.append(f'{tag}: feet at y={b[3]}, expected {ANCHOR[1]}±2 (anchor)')
            if b[3] > ANCHOR[1] + 2: errs.append(f'{tag}: pixels below the ground line (y={b[3]})')
            cols_ = {tuple(p) for p in c[al > 0][:, :3]}; palette |= cols_
            if len(cols_) > MAX_COLORS_FRAME: warns.append(f'{tag}: {len(cols_)} colours (target <= {MAX_COLORS_FRAME})')
            if name in ('idle', 'stance', 'relaxed', 'breath'):
                h = ANCHOR[1] - b[1] + 1
                if abs(h - IDLE_HEIGHT) > HEIGHT_TOL: errs.append(f'{tag}: standing height {h}px, contract {IDLE_HEIGHT}±{HEIGHT_TOL} (scale drift)')
            if hand and not (0 <= hand[0] < CELL_W and 0 <= hand[1] < CELL_H): errs.append(f'{tag}: grip point {hand[:2]} outside the cell (must be cell coordinates)')
            if name in CONTACT and k + 1 == contact_frame(n, an, name):
                reach = (b[2] - ANCHOR[0]) / DENSITY
                if reach < CONTACT[name] - 6: warns.append(f'{tag}: visual reach {reach:.0f} game px < hit range {CONTACT[name]} (attack will look short)')
                if reach > CONTACT[name] + 14: warns.append(f'{tag}: visual reach {reach:.0f} game px > hit range {CONTACT[name]}+14 (art overshoots: enemies standing just out of range still look hit)')
            info[tag] = {'bbox': b, 'colors': len(cols_)}
        # loop jitter: feet x/y should not wander in looping standing animations
        if name in ('idle', 'stance', 'breath', 'relaxed') and n > 1:
            feet = []
            for f in an['frames']:
                i = f if isinstance(f, int) else f['i']; c = im[(i // cols) * CELL_H:(i // cols + 1) * CELL_H, (i % cols) * CELL_W:(i % cols + 1) * CELL_W]
                low = c[ANCHOR[1] - 6:ANCHOR[1] + 2, :, 3] > 0; xs = np.where(low.any(0))[0]
                if len(xs): feet.append((xs.min(), xs.max()))
            if feet and (max(x[0] for x in feet) - min(x[0] for x in feet) > 2 or max(x[1] for x in feet) - min(x[1] for x in feet) > 2):
                warns.append(f'{name}: feet move {max(x[0] for x in feet) - min(x[0] for x in feet)}/{max(x[1] for x in feet) - min(x[1] for x in feet)} px across the loop (sliding?)')
    # foot continuity: grounded attack/stance frames should keep a boot where the idle boots are (else the foot pops)
    def boot_centres(i):
        c = im[(i // cols) * CELL_H:(i // cols + 1) * CELL_H, (i % cols) * CELL_W:(i % cols + 1) * CELL_W, 3][ANCHOR[1] - 5:ANCHOR[1] + 2] > 0
        xs = np.where(c.any(0))[0]; runs = []
        if not len(xs): return runs
        s0 = p0 = xs[0]
        for x in xs[1:]:
            if x > p0 + 2: runs.append((s0 + p0) / 2); s0 = x
            p0 = x
        runs.append((s0 + p0) / 2); return runs
    idf = r['anims'].get('idle', {}).get('frames', [])
    if idf:
        ref = boot_centres(idf[0] if isinstance(idf[0], int) else idf[0]['i'])
        dl = r.get('delivered')
        for name in ('stance', 'punch', 'cross', 'slap', 'kick', 'lipazo'):
            if dl is not None and name not in dl: continue   # animation still uses live art in this sheet
            for k, f in enumerate(r['anims'].get(name, {}).get('frames', [])):
                bc = boot_centres(f if isinstance(f, int) else f['i'])
                if bc and ref and min(abs(b - q) for b in bc for q in ref) > 8:
                    warns.append(f'{name}_{k + 1:02d}: no boot within 8 px of the idle boots {[round(x) for x in ref]} (boots at {[round(x) for x in bc]}) — the planted foot will pop')
    res = {'sheet': sheet_path, 'key': a.key, 'frames': sum(len(an['frames']) for an in r['anims'].values()), 'sheet_colors': len(palette), 'errors': errs, 'warnings': warns}
    if a.report: json.dump({**res, 'frames_info': info}, open(a.report, 'w'), indent=1)
    print(json.dumps(res, indent=1)); sys.exit(1 if errs else 0)


ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
s = sp.add_parser('split'); s.add_argument('--sheet', default=os.path.join(ROOT, 'assets', 'sprites', 'ricardo.png')); s.add_argument('--out', required=True)
s = sp.add_parser('assemble'); s.add_argument('--cells', required=True); s.add_argument('--out', required=True); s.add_argument('--manifest-out')
s.add_argument('--fill-live', action='store_true'); s.add_argument('--as-exp', action='store_true'); s.add_argument('--allow-extend', action='store_true')
s.add_argument('--timing'); s.add_argument('--hands'); s.add_argument('--provisional'); s.add_argument('--idle-alias', action='store_true'); s.add_argument('--timing-defaults'); s.add_argument('--key', default='ricardo_exp'); s.add_argument('--label'); s.add_argument('--base-manifest')
s = sp.add_parser('validate'); s.add_argument('--manifest', default=LIVE_MANIFEST); s.add_argument('--key', default='ricardo'); s.add_argument('--allow-extend', action='store_true'); s.add_argument('--report')
a = ap.parse_args(); {'split': cmd_split, 'assemble': cmd_assemble, 'validate': cmd_validate}[a.cmd](a)
