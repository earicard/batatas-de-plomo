#!/usr/bin/env python3
"""Deliberate palette corrections on delivered V6 cells (image processing only — no redrawing).

  python3 tools/pipeline/palette_fix.py IN_DIR OUT_DIR

1. Canonical V6 palette = the delivered 48 shared colours + reserved IVORY tones for teeth / eye highlights
   (art/ricardo/palette/v6_palette_v1.json + swatch). Every output pixel is a member of it.
2. Teeth / face fix: denim-blue pixels inside the head region (top 20 % of the silhouette) -> nearest ivory.
3. Seam-stitching fix: thin bright warm (skin-highlight) strokes inside the denim, incl. the outer seam at the silhouette edge, -> blended 65 % toward the local
   denim colour, snapped to the palette (keeps a subtle seam, removes the bright streak). Thick warm shapes
   (fists resting on the thigh, belt, buckle, boots) are left untouched.
Writes corrected cells with the same names, plus palette_fix_report.json and palette_fix_before_after.png.
"""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
from contract import ROOT

IVORY = [(236, 226, 206), (250, 244, 232)]   # teeth / eye highlight (reserved, neutral warm white)


def canonical_palette(cells):
    pal = set()
    for a in cells: pal |= set(map(tuple, a[a[..., 3] > 0][:, :3].tolist()))
    pal = sorted(pal) + [c for c in IVORY if c not in pal]
    return np.array(pal, int)


def nearest(pal, rgb): return pal[np.argmin(((pal[None, :, :] - rgb.reshape(-1, 1, 3)) ** 2).sum(2), axis=1)].reshape(rgb.shape)


def fix(a, pal):
    m = a[..., 3] > 0; c = a[..., :3].astype(int); out = c.copy(); rep = {}
    ys, xs = np.where(m); top, bot = ys.min(), ys.max()
    denim = m & (c[..., 2] > c[..., 0] + 25) & (c[..., 2] > 70)
    k = np.ones((7, 7), int); opq = ndimage.convolve(m.astype(int), k, mode='constant'); den = ndimage.convolve(denim.astype(int), k, mode='constant')
    frac = den / np.maximum(opq, 1)
    # 2. teeth: bright denim-coloured pixels in the head band that sit inside skin (a raised jean cuff does not)
    head = np.zeros_like(m); head[top:top + int((bot - top) * 0.2)] = True
    skin = m & (c[..., 0] > c[..., 2] + 30) & (c.sum(2) > 300)
    sk = ndimage.convolve(skin.astype(int), np.ones((5, 5), int), mode='constant') / np.maximum(ndimage.convolve(m.astype(int), np.ones((5, 5), int), mode='constant'), 1)
    teeth = head & denim & (c.sum(2) > 200) & (frac < 0.25) & (sk >= 0.4)   # inside the face (not hair sheen, not a raised jean cuff)
    if teeth.any(): out[teeth] = nearest(np.array(IVORY), c[teeth]); rep['teeth_px'] = int(teeth.sum())
    # 3. thin warm strokes inside denim (below the belt)
    warm = m & (c[..., 0] > c[..., 2] + 20) & (c.sum(2) > 400)          # bright skin-highlight tones (leather/belt are darker)
    lab, n = ndimage.label(warm, structure=np.ones((3, 3))); fixed = 0
    for i in range(1, n + 1):
        comp = lab == i; area = comp.sum(); cy, cx = np.where(comp)
        thick = area / max(np.ptp(cy) + 1, np.ptp(cx) + 1)
        if thick <= 2.2 and frac[comp].mean() >= 0.18:
            # local denim mean around the stroke
            ring = ndimage.binary_dilation(comp, iterations=3) & denim
            if ring.sum() < 3: continue
            dm = c[ring].mean(0); out[comp] = nearest(pal, (0.35 * c[comp] + 0.65 * dm).astype(int)); fixed += int(area)
    if fixed: rep['stitch_px'] = fixed
    res = a.copy(); res[..., :3] = out.astype(np.uint8); return res, rep


def main():
    src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
    files = sorted(f for f in glob.glob(os.path.join(src, '*.png')) if not f.endswith('_x4.png') and 'preview' not in f)
    cells = [np.array(Image.open(f).convert('RGBA')) for f in files]
    pal = canonical_palette(cells)
    pdir = os.path.join(ROOT, 'art', 'ricardo', 'palette'); os.makedirs(pdir, exist_ok=True)
    pj = os.path.join(pdir, 'v6_palette_v1.json')
    if os.path.exists(pj): pal = np.array(json.load(open(pj))['colors'], int)    # keep one canonical palette across batches
    else:
        json.dump({'version': 1, 'note': '48 shared colours of the approved V6 deliveries + reserved ivory (teeth / eye highlights)', 'reserved': IVORY, 'colors': pal.tolist()}, open(pj, 'w'), indent=0)
        sw = Image.new('RGB', (len(pal) * 12, 12)); [sw.paste(tuple(map(int, col)), (i * 12, 0, i * 12 + 12, 12)) for i, col in enumerate(pal)]; sw.resize((len(pal) * 24, 24), Image.NEAREST).save(os.path.join(pdir, 'v6_palette_v1.png'))
    report, pairs = {}, []
    for f, a in zip(files, cells):
        b, rep = fix(a, pal); name = os.path.basename(f); Image.fromarray(b).save(os.path.join(dst, name)); report[name] = rep or {'changed': 0}
        extra = set(map(tuple, b[b[..., 3] > 0][:, :3].tolist())) - set(map(tuple, pal.tolist()))
        if extra: report[name]['off_palette'] = len(extra)
        pairs.append((name, a, b))
    json.dump(report, open(os.path.join(dst, 'palette_fix_report.json'), 'w'), indent=1); print(json.dumps(report, indent=1))
    # before / after (3x, only frames that changed)
    ch = [p for p in pairs if (p[1] != p[2]).any()]
    if ch:
        S = Image.new('RGB', (2 * 176 * 3 + 30, len(ch) * (168 * 3 + 20)), (36, 36, 44)); d = ImageDraw.Draw(S)
        for r, (n, a, b) in enumerate(ch):
            for k, im in enumerate((a, b)):
                bg = Image.new('RGBA', (176, 168), (70, 70, 82, 255)); bg.alpha_composite(Image.fromarray(im)); S.paste(bg.convert('RGB').resize((528, 504), Image.NEAREST), (10 + k * 538, r * 524 + 16))
            d.text((10, r * 524 + 2), f'{n}: before | after', fill='white')
        S.save(os.path.join(dst, 'palette_fix_before_after.png'))


if __name__ == '__main__':
    main()
