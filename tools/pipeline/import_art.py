#!/usr/bin/env python3
"""Import one externally generated Ricardo pose into the live sprite-cell contract.

This is IMAGE PROCESSING only (background removal, crop, resample, palette cleanup, alignment).
It never draws character anatomy.

  python3 tools/pipeline/import_art.py SRC.png --pose stance --out art/ricardo/wip/stance_C_v001.png
      [--height 134] [--colors 48] [--anchor-x auto|<px in source>] [--grounded/--airborne] [--bg-tol 26]

Contract (from assets/manifest.json, characters.ricardo): 176x168 cell, density 2, anchor [80,160].
Default target height 134 px = current V4 idle height (y 27..161), so gameplay scale is unchanged.
Writes: the 176x168 cell PNG, a 4x zoom PNG and a JSON report (bbox, clipping, colors, anchor, warnings).
"""
import argparse, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage

CELL_W, CELL_H, ANCHOR = 176, 168, (80, 160)


def remove_background(rgb, tol):
    """Flood the flat studio background (and its soft drop shadow) inward from the image border.
    A pixel is 'background-like' if it is low-saturation and not dark; the dark character outline stops the fill."""
    f = rgb.astype(float)
    bg = np.median(np.concatenate([f[:8].reshape(-1, 3), f[-8:].reshape(-1, 3), f[:, :8].reshape(-1, 3), f[:, -8:].reshape(-1, 3)]), axis=0)
    mx, mn = f.max(2), f.min(2); sat = (mx - mn) / np.maximum(mx, 1); lum = f @ [0.299, 0.587, 0.114]
    near_bg = np.abs(f - bg).max(2) < tol
    shadowish = (sat < 0.16) & (lum > 70) & (lum < bg @ [0.299, 0.587, 0.114] + 10)      # grey/mauve floor shadow
    cand = near_bg | shadowish
    lab, _ = ndimage.label(cand)
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); border = border[border > 0]
    bgmask = np.isin(lab, border)
    # enclosed background pockets (e.g. between the legs, sealed off by the floor shadow): large near-bg regions
    lab_n, nn = ndimage.label(near_bg)
    if nn:
        sizes = ndimage.sum(near_bg, lab_n, range(1, nn + 1))
        big = 1 + np.where(sizes > 0.0008 * near_bg.size)[0]; bgmask |= np.isin(lab_n, big)
    fg = ~bgmask
    fg = ndimage.binary_opening(fg, iterations=1)
    lab2, n = ndimage.label(fg)          # keep every substantial part (boots can be cut off by a keyed outline), drop specks/labels
    if n > 1:
        sizes = ndimage.sum(fg, lab2, range(1, n + 1)); keep = 1 + np.where(sizes >= 0.02 * sizes.max())[0]; fg = np.isin(lab2, keep)
    return fg, bg


def resample(rgb, mask, scale):
    """Area-average downscale with alpha premultiplied, then a hard alpha cut (pixel art has no partial alpha)."""
    h, w = mask.shape; nw, nh = max(1, round(w * scale)), max(1, round(h * scale))
    a = mask.astype(float)
    pre = np.dstack([rgb.astype(float) * a[..., None], a * 255])
    im = Image.fromarray(np.clip(pre, 0, 255).astype(np.uint8), 'RGBA').resize((nw, nh), Image.BOX)
    p = np.array(im).astype(float); al = p[..., 3] / 255
    col = np.where(al[..., None] > 0, p[..., :3] / np.maximum(al[..., None], 1e-6), 0)
    return np.clip(col, 0, 255).astype(np.uint8), al >= 0.5


def quantize(rgb, mask, colors):
    if not colors: return rgb
    px = rgb[mask]
    if len(px) == 0: return rgb
    pal_img = Image.fromarray(px.reshape(-1, 1, 3)).quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = np.array(pal_img.convert('RGB')).reshape(-1, 3); out = rgb.copy(); out[mask] = q; return out


def outline(rgb, mask, col=(26, 14, 10)):
    """Re-assert a 1-px dark outline on the silhouette edge (downscaling thins the concept's line art)."""
    edge = mask & ~ndimage.binary_erosion(mask, structure=np.ones((3, 3)))
    lum = rgb.astype(float) @ [0.299, 0.587, 0.114]
    out = rgb.copy(); dark = edge & (lum > 60); out[dark] = col; return out


def despeckle(rgb, mask):
    """Remove orphan pixels: any opaque pixel with <=1 opaque 8-neighbours is cleared."""
    n = ndimage.convolve(mask.astype(int), np.ones((3, 3), int), mode='constant') - mask
    m = mask & (n > 1); return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('--pose', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--height', type=int, default=134, help='target silhouette height in sheet px (density 2)')
    ap.add_argument('--colors', type=int, default=48); ap.add_argument('--bg-tol', type=float, default=26)
    ap.add_argument('--anchor-x', default='auto'); ap.add_argument('--airborne', action='store_true')
    ap.add_argument('--no-outline', action='store_true')
    ap.add_argument('--canvas', choices=['auto', '1024', 'x8'], default='auto',
                    help='auto: scale from silhouette height (standing poses / loose concepts). 1024 or x8: source drawn on the '
                         'guide canvas -> fixed scale and position (pose-independent)')
    ap.add_argument('--scale', type=float, help='fixed source->sheet scale (e.g. from the batch idle report) instead of --height')
    ap.add_argument('--no-snap-ground', action='store_true', help='canvas modes: do not snap the feet to the ground line')
    a = ap.parse_args()

    src = np.array(Image.open(a.src).convert('RGBA'))
    rgb = src[..., :3]; mask = src[..., 3] > 127
    if mask.all(): mask, bg = remove_background(rgb, a.bg_tol)
    ys, xs = np.where(mask); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    if a.canvas != 'auto':   # fixed mapping: the source canvas IS the cell, scaled
        s_ = 1024 / CELL_W if a.canvas == '1024' else 8.0; H0 = src.shape[0]
        coy = round((H0 - CELL_H * s_) / 2) if a.canvas == '1024' else 0
        a.scale = 1 / s_; fixed_origin = (-0 / s_, -coy / s_)
    else: fixed_origin = None
    cx0_src, cy0_src = x0, y0
    rgb, mask = rgb[y0:y1 + 1, x0:x1 + 1], mask[y0:y1 + 1, x0:x1 + 1]
    # anchor x: centre between the two feet (lowest 3% of the silhouette), unless given in source px
    foot = mask[int(mask.shape[0] * 0.97):]; fx = np.where(foot.any(0))[0]
    ax_src = (fx.min() + fx.max()) / 2 if a.anchor_x == 'auto' else float(a.anchor_x) - x0
    scale = a.scale if a.scale else a.height / mask.shape[0]
    small, sm = resample(rgb, mask, scale)
    sm = despeckle(small, sm)
    small = quantize(small, sm, a.colors)
    if not a.no_outline: small = outline(small, sm)
    h, w = sm.shape
    ax = round(ax_src * scale)
    if fixed_origin is not None:   # position comes from the canvas, not from the silhouette
        ox = round(cx0_src * scale + fixed_origin[0]); oy = round(cy0_src * scale + fixed_origin[1])
        if not a.airborne and not a.no_snap_ground: oy = ANCHOR[1] - h + 1
    else:
        ox, oy = ANCHOR[0] - ax, ANCHOR[1] - h + 1 if not a.airborne else ANCHOR[1] - h - 16
    cell = np.zeros((CELL_H, CELL_W, 4), np.uint8)
    warn = []
    cx0, cy0 = max(0, ox), max(0, oy); cx1, cy1 = min(CELL_W, ox + w), min(CELL_H, oy + h)
    if (cx0, cy0, cx1, cy1) != (ox, oy, ox + w, oy + h):
        lost = int(sm.sum() - sm[cy0 - oy:cy1 - oy, cx0 - ox:cx1 - ox].sum())
        warn.append(f'CLIPPED: sprite {w}x{h} at ({ox},{oy}) exceeds the {CELL_W}x{CELL_H} cell; {lost} opaque px lost '
                    f'(room: {ANCHOR[0]} px behind / {CELL_W - ANCHOR[0] - 1} px ahead of the anchor, {ANCHOR[1]} px above the feet)')
    sub = sm[cy0 - oy:cy1 - oy, cx0 - ox:cx1 - ox]
    cell[cy0:cy1, cx0:cx1, :3][sub] = small[cy0 - oy:cy1 - oy, cx0 - ox:cx1 - ox][sub]; cell[cy0:cy1, cx0:cx1, 3][sub] = 255
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    Image.fromarray(cell).save(a.out)
    Image.fromarray(cell).resize((CELL_W * 4, CELL_H * 4), Image.NEAREST).save(a.out.replace('.png', '_x4.png'))
    ncol = len(np.unique(cell[cell[..., 3] > 0][:, :3], axis=0))
    rep = {'pose': a.pose, 'src': a.src, 'src_bbox': [int(x0), int(y0), int(x1), int(y1)], 'scale': round(scale, 5),
           'sprite_wh': [int(w), int(h)], 'cell_offset': [int(ox), int(oy)], 'anchor': list(ANCHOR), 'anchor_x_src': round(float(ax_src + x0), 1),
           'reach_ahead_px': int(ox + w - 1 - ANCHOR[0]), 'reach_behind_px': int(ANCHOR[0] - ox), 'colors': ncol,
           'game_px_tall': round(h / 2, 1), 'warnings': warn}
    json.dump(rep, open(a.out.replace('.png', '.json'), 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    main()
