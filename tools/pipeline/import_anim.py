#!/usr/bin/env python3
"""Batch-import one animation of externally produced frames into contract cells (image processing only).

Input: transparent PNG frames (a folder, a list of files, or one strip/grid image). Frames of one animation
must share the same canvas and camera, so ONE scale and ONE offset are applied to all of them -> no jitter.

  python3 tools/pipeline/import_anim.py art/ricardo/sources/idle01/ --anim idle --batch idle01 --fps 8
  python3 tools/pipeline/import_anim.py strip.png --strip 6 --anim idle --batch idle01 --fps 8
  python3 tools/pipeline/import_anim.py sheet.png --grid 3x2 --anim idle --batch idle01

Options:
  --height 134        standing height (sheet px) the REFERENCE frame is scaled to (contract 134 +-8)
  --ref 1             reference frame for scale/anchor (1-based)   --scale S  explicit scale instead of --height
  --align canvas      one shared offset for all frames (default; keeps loops steady)
  --align feet        snap every frame's feet to the ground line (only for sources with drifting canvases)
  --colors 48         shared palette across the whole animation (0 = keep colours)
  --airborne          do not snap to the ground (jump / jumpkick / bellyslam)
  --start N           first frame number to write (default 1)
Writes art/ricardo/wip/<batch>/ricardo_<anim>_NN.png (+ _x4 zooms), <anim>_report.json, <anim>_loop.gif (3x, ground + anchor marks).
"""
import argparse, glob, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from contract import *
from import_art import remove_background, resample, outline, despeckle


def load_frames(a):
    srcs = []
    for p in a.inputs:
        if os.path.isdir(p): srcs += sorted(glob.glob(os.path.join(p, '*.png')))
        else: srcs.append(p)
    if not srcs: sys.exit('no input frames')
    frames = []
    if a.strip or a.grid:
        if len(srcs) != 1: sys.exit('--strip/--grid take exactly one image')
        im = Image.open(srcs[0]).convert('RGBA'); cols, rows = (a.strip, 1) if a.strip else map(int, a.grid.lower().split('x'))
        fw, fh = im.width // cols, im.height // rows
        for r in range(rows):
            for c in range(cols): frames.append((f'{os.path.basename(srcs[0])}[{r * cols + c + 1}]', np.array(im.crop((c * fw, r * fh, (c + 1) * fw, (r + 1) * fh)))))
    else: frames = [(os.path.basename(p), np.array(Image.open(p).convert('RGBA'))) for p in srcs]
    if a.count: frames = frames[:a.count]
    return frames


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('inputs', nargs='+'); ap.add_argument('--anim', required=True); ap.add_argument('--batch', required=True)
    ap.add_argument('--strip', type=int); ap.add_argument('--grid'); ap.add_argument('--count', type=int)
    ap.add_argument('--height', type=int, default=IDLE_HEIGHT); ap.add_argument('--ref', type=int, default=1); ap.add_argument('--scale', type=float)
    ap.add_argument('--align', choices=['canvas', 'feet'], default='canvas'); ap.add_argument('--colors', type=int, default=48)
    ap.add_argument('--airborne', action='store_true'); ap.add_argument('--start', type=int, default=1); ap.add_argument('--fps', type=float, default=8)
    ap.add_argument('--palette', help='fixed palette JSON (e.g. art/ricardo/palette/v7_palette_v1.json): snap every pixel to it in CIELAB instead of building a palette'); ap.add_argument('--anchor-x', type=float, help='anchor x in the REFERENCE frame source px (default: midway between the feet)'); ap.add_argument('--bg-tol', type=float, default=26); ap.add_argument('--no-outline', action='store_true')
    a = ap.parse_args()
    out = os.path.join(ROOT, 'art', 'ricardo', 'wip', a.batch); os.makedirs(out, exist_ok=True)
    frames = load_frames(a); warn = []
    sizes = {f[1].shape[:2] for f in frames}
    if len(sizes) > 1 and a.align == 'canvas': warn.append(f'frames have different canvas sizes {sizes}: switching to --align feet'); a.align = 'feet'
    masks = []
    for name, arr in frames:
        rgb = arr[..., :3]; alpha = arr[..., 3]
        if (alpha < 250).mean() > 0.02: m = alpha > 127                       # real transparency
        else: m, _ = remove_background(rgb, a.bg_tol); warn.append(f'{name}: no transparency, background removed by colour key')
        masks.append(m)
    ref = a.ref - 1; ys, xs = np.where(masks[ref]); ry0, ry1 = ys.min(), ys.max()
    scale = a.scale or a.height / (ry1 - ry0 + 1)
    low = masks[ref][int(ry1 - (ry1 - ry0) * 0.03):ry1 + 1]; fx = np.where(low.any(0))[0]
    anchor_src = (a.anchor_x if a.anchor_x is not None else (fx.min() + fx.max()) / 2, ry1 + 0.5)                        # between the feet, on the ground
    # union crop so every frame is resampled on the SAME grid
    uy, ux = np.where(np.any(masks, axis=0)); U = (ux.min(), uy.min(), ux.max() + 1, uy.max() + 1)
    results = []
    for (name, arr), m in zip(frames, masks):
        rgb = arr[U[1]:U[3], U[0]:U[2], :3]; mm = m[U[1]:U[3], U[0]:U[2]]
        small, sm = resample(rgb, mm, scale); sm = despeckle(small, sm)
        results.append((name, small, sm))
    # fixed canonical palette (preferred for V7) or a shared palette built across the animation
    if a.palette:
        import json as _j
        from skimage import color as _skc
        pal = np.array(_j.load(open(a.palette))['colors'], float); plab = _skc.rgb2lab((pal / 255).reshape(-1, 1, 3)).reshape(-1, 3); q = []
        for name, s_, m_ in results:
            src = _skc.rgb2lab((s_[m_] / 255.0).reshape(-1, 1, 3)).reshape(-1, 3); idx = np.argmin(((src[:, None, :] - plab[None]) ** 2).sum(2), 1)
            s2 = s_.copy(); s2[m_] = pal[idx].astype(np.uint8); q.append((name, s2, m_))
        results = q; report_palette = a.palette
    elif a.colors:
        allpx = np.concatenate([s[m] for _, s, m in results]); pal = Image.fromarray(allpx.reshape(-1, 1, 3)).quantize(colors=a.colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        q = []
        for name, s, m in results:
            qi = np.array(Image.fromarray(s).quantize(palette=pal, dither=Image.Dither.NONE).convert('RGB')); s2 = s.copy(); s2[m] = qi[m]; q.append((name, s2, m))
        results = q
    ox = round(ANCHOR[0] - (anchor_src[0] - U[0]) * scale); oy = round(ANCHOR[1] + 1 - (anchor_src[1] - U[1]) * scale)
    report = {'palette': a.palette or f'shared {a.colors}', 'anim': a.anim, 'batch': a.batch, 'scale': round(scale, 6), 'align': a.align, 'ref_frame': a.ref, 'frames': [], 'warnings': warn}
    cells = []
    for k, (name, s, m) in enumerate(results):
        if not a.no_outline and not a.palette: s = outline(s, m)   # fixed palette: keep the artist's outline colours
        h, w = m.shape; px, py = ox, oy
        if a.align == 'feet':
            ys2, xs2 = np.where(m); bot = ys2.max(); lowx = np.where(m[max(0, bot - 3):bot + 1].any(0))[0]
            px = round(ANCHOR[0] - (lowx.min() + lowx.max()) / 2); py = ANCHOR[1] - bot
        cell = np.zeros((CELL_H, CELL_W, 4), np.uint8); fw = []
        x0, y0 = max(0, px), max(0, py); x1, y1 = min(CELL_W, px + w), min(CELL_H, py + h)
        sub = m[y0 - py:y1 - py, x0 - px:x1 - px]; lost = int(m.sum() - sub.sum())
        if lost: fw.append(f'CLIPPED {lost} px (outside the 176x168 cell)')
        cell[y0:y1, x0:x1, :3][sub] = s[y0 - py:y1 - py, x0 - px:x1 - px][sub]; cell[y0:y1, x0:x1, 3][sub] = 255
        bb = np.where(cell[..., 3] > 0); top, bot, lft, rgt = int(bb[0].min()), int(bb[0].max()), int(bb[1].min()), int(bb[1].max())
        if not a.airborne and abs(bot - ANCHOR[1]) > 2: fw.append(f'feet at y={bot} (ground {ANCHOR[1]}): frame not on the shared ground — check the source canvas')
        if lft <= 0 or rgt >= CELL_W - 1 or top <= 0: fw.append('touches the cell edge')
        fn = cell_name(a.anim, a.start + k); Image.fromarray(cell).save(os.path.join(out, fn))
        Image.fromarray(cell).resize((CELL_W * 4, CELL_H * 4), Image.NEAREST).save(os.path.join(out, fn.replace('.png', '_x4.png')))
        report['frames'].append({'file': fn, 'source': name, 'bbox': [lft, top, rgt, bot], 'height': ANCHOR[1] - top + 1, 'reach_ahead': rgt - ANCHOR[0], 'warnings': fw})
        cells.append(cell)
    # loop preview GIF (3x) on neutral grey with ground line + anchor tick
    gif = []
    for c in cells:
        bg = Image.new('RGBA', (CELL_W, CELL_H), (90, 90, 102, 255)); d = ImageDraw.Draw(bg)
        d.line([0, ANCHOR[1] + 1, CELL_W, ANCHOR[1] + 1], fill=(200, 60, 60, 255)); d.line([ANCHOR[0], ANCHOR[1] - 3, ANCHOR[0], ANCHOR[1] + 4], fill=(60, 140, 255, 255))
        bg.alpha_composite(Image.fromarray(c)); gif.append(bg.convert('RGB').resize((CELL_W * 3, CELL_H * 3), Image.NEAREST))
    gif[0].save(os.path.join(out, f'{a.anim}_loop.gif'), save_all=True, append_images=gif[1:], duration=int(1000 / a.fps), loop=0)
    feet = [f['bbox'] for f in report['frames']]
    report['loop_feet_drift_px'] = [max(b[0] for b in feet) - min(b[0] for b in feet), max(b[3] for b in feet) - min(b[3] for b in feet)]
    json.dump(report, open(os.path.join(out, f'{a.anim}_report.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in report.items() if k != 'frames'}, indent=1))
    for f in report['frames']: print(f"  {f['file']}: h={f['height']} reach={f['reach_ahead']} {'; '.join(f['warnings'])}")


if __name__ == '__main__':
    main()
