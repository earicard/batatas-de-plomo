#!/usr/bin/env python3
"""Cut a pose out of an APPROVED concept board for lab contact testing only (never a game sprite):
keys the dark brown presentation background, keeps the figure, scales it so a reference standing pose measures the
target height, writes a density-2 RGBA reference with a JSON (anchor, heights). Image processing only — no redraw.

  python3 tools/pipeline/concept_ref.py --board board.png --stand x0,y0,x1,y1 --pose x0,y0,x1,y1 --height 50 --out dir/name [--mirror]
"""
import argparse, json, numpy as np
from PIL import Image
from scipy import ndimage


def cut(im, box):
    x0, y0, x1, y1 = box; c = im[y0:y1, x0:x1] / 255.0
    mx, mn = c.max(-1), c.min(-1); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    bg = (r >= g) & (g >= b) & (mx < 0.42) & (s > 0.35)          # dark warm presentation background
    fg = ndimage.binary_opening(~bg, iterations=1)
    lab, n = ndimage.label(fg); sizes = ndimage.sum(fg, lab, range(1, n + 1))
    keep = ndimage.binary_fill_holes(np.isin(lab, [i + 1 for i, sz in enumerate(sizes) if sz >= 0.02 * sizes.max()]))
    ys, xs = np.nonzero(keep); out = np.zeros(c.shape[:2] + (4,), np.uint8); out[..., :3] = (c * 255).astype(np.uint8); out[..., 3] = keep * 255
    return out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


ap = argparse.ArgumentParser(); ap.add_argument('--board', required=True); ap.add_argument('--stand', required=True); ap.add_argument('--pose', required=True)
ap.add_argument('--height', type=float, default=50); ap.add_argument('--out', required=True); ap.add_argument('--mirror', action='store_true'); a = ap.parse_args()
im = np.array(Image.open(a.board).convert('RGB')).astype(float)
stand = cut(im, [int(v) for v in a.stand.split(',')]); pose = cut(im, [int(v) for v in a.pose.split(',')])
sc = a.height * 2 / stand.shape[0]                                   # density 2: game px * 2
pim = Image.fromarray(pose).resize((max(1, round(pose.shape[1] * sc)), max(1, round(pose.shape[0] * sc))), Image.LANCZOS)
p = np.array(pim); p[..., 3] = np.where(p[..., 3] >= 128, 255, 0)
if a.mirror: p = p[:, ::-1]
pad = 4; can = np.zeros((p.shape[0] + pad, p.shape[1] + 2 * pad, 4), np.uint8); can[:p.shape[0], pad:pad + p.shape[1]] = p
ys, xs = np.nonzero(can[..., 3] > 0); bot = ys.max(); feet = np.nonzero(can[bot - 3:bot + 1, :, 3].any(0))[0]
anchor = [int(round((feet.min() + feet.max()) / 2)), int(bot + 1)]
Image.fromarray(can).save(a.out + '.png')
meta = {'image': a.out.split('/')[-1] + '.png', 'density': 2, 'anchor': anchor, 'standHeight': a.height, 'poseHeight': round((bot + 1 - ys.min()) / 2, 1),
        'scale': round(sc, 4), 'note': 'concept reference cut from an approved presentation board, for lab contact tests only; not a game sprite'}
json.dump(meta, open(a.out + '.json', 'w'), indent=1); print(meta)
