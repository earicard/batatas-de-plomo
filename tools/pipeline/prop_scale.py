#!/usr/bin/env python3
"""Furniture scale-up for illustrated props (ART_SPEC_PROPS_WEAPONS_V7 §2.2, approved by Ricardo 2026-12-02).

  python3 tools/pipeline/prop_scale.py <fragment.json> <out_fragment.json> kind=scale [kind=scale ...]

Writes a derived atlas next to <out_fragment.json> in which every cell of the listed kinds is re-sampled
nearest-neighbour about the kind's anchor (ground contact stays on the anchor row, centre on the anchor column);
other cells are copied unchanged. Build-time, so the pixel cadence is fixed (no camera shimmer). 1.25 doubles exactly
every 4th source pixel. Rendering only: collision `w`, HP, placement and all mechanics are untouched.
"""
import json, os, sys, math, shutil
from PIL import Image


def main():
    src, out = sys.argv[1], sys.argv[2]
    scales = {k: float(v) for k, v in (a.split('=') for a in sys.argv[3:])}
    frag = json.load(open(src, encoding='utf-8')); base = os.path.dirname(os.path.abspath(src)); odir = os.path.dirname(os.path.abspath(out))
    atlases = {}
    for kind, d in frag['props'].items():
        atlases.setdefault(d['image'], []).append(kind)
    newfrag = json.loads(json.dumps(frag)); newfrag['note'] = (frag.get('note', '') + f' | DERIVED {os.path.basename(out)}: furniture scale-up ' +
        ', '.join(f'{k} x{s:g}' for k, s in scales.items()) + ' (nearest-neighbour about the anchor, build-time, tools/pipeline/prop_scale.py); collision unchanged.')
    for rel, kinds in atlases.items():
        im = Image.open(os.path.join(base, rel)).convert('RGBA'); outim = im.copy()
        for kind in kinds:
            s = scales.get(kind)
            if not s: continue
            d = frag['props'][kind]; fw, fh = d['frameW'], d['frameH']; ax, ay = d['anchor']; cols = im.width // fw
            cells = set(d['states'].values()) | {i for v in (d.get('variants') or {}).values() for i in v.values()}
            for i in sorted(cells):
                ox, oy = (i % cols) * fw, (i // cols) * fh; c = im.crop((ox, oy, ox + fw, oy + fh)).load()
                n = Image.new('RGBA', (fw, fh), (0, 0, 0, 0)); p = n.load()
                for y in range(fh):
                    sy = ay + math.floor((y + 0.5 - ay) / s)
                    if not 0 <= sy < fh: continue
                    for x in range(fw):
                        sx = ax + math.floor((x + 0.5 - ax) / s)
                        if 0 <= sx < fw: p[x, y] = c[sx, sy]
                outim.paste(n, (ox, oy))
        name = os.path.splitext(os.path.basename(rel))[0] + '_scaled.png'
        outim.save(os.path.join(odir, name), optimize=True)
        for kind in kinds: newfrag['props'][kind]['image'] = name
    if base != odir:
        for grp in ('weapons',):
            for k, d in newfrag.get(grp, {}).items():
                tgt = os.path.join(odir, os.path.basename(d['image'])); shutil.copy(os.path.join(base, frag[grp][k]['image']), tgt); d['image'] = os.path.basename(d['image'])
    json.dump(newfrag, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('wrote', out)


if __name__ == '__main__':
    main()
