#!/usr/bin/env python3
"""Layout guide templates for external Ricardo artwork (guides only — no character drawing).
Writes art/templates/v6/:
  ricardo_cell_guide_x8.png        1408x1344  exact 8x of one 176x168 cell (production / pixel-art delivery)
  ricardo_cell_guide_x1.png        176x168    the cell at real size (transparent, guides only)
  ricardo_source_guide_1024.png    1024x1024 canvas for image models: the whole cell mapped at 1024/176 = 5.82x
"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from contract import *
OUT = os.path.join(ROOT, 'art', 'templates', 'v6'); os.makedirs(OUT, exist_ok=True)


def guide(W, H, s, ox, oy, bg=(216, 208, 204, 255)):
    """s = image px per sheet px; (ox, oy) = where the cell's top-left sits on the canvas."""
    im = Image.new('RGBA', (W, H), bg); d = ImageDraw.Draw(im)
    X = lambda x: ox + x * s; Y = lambda y: oy + y * s
    d.rectangle([X(0), Y(0), X(CELL_W) - 1, Y(CELL_H) - 1], outline=(90, 90, 90, 255), width=max(1, int(s // 2)))
    d.line([X(0), Y(ANCHOR[1]), X(CELL_W), Y(ANCHOR[1])], fill=(220, 40, 40, 255), width=max(1, int(s // 2)))               # ground line
    d.line([X(ANCHOR[0]), Y(0), X(ANCHOR[0]), Y(CELL_H)], fill=(40, 90, 220, 255), width=max(1, int(s // 3)))                # anchor x
    top = ANCHOR[1] - IDLE_HEIGHT
    d.line([X(0), Y(top), X(CELL_W), Y(top)], fill=(40, 160, 60, 255), width=max(1, int(s // 3)))                         # idle head-top
    for lim, col in ((top - HEIGHT_TOL, (40, 160, 60, 120)), (top + HEIGHT_TOL, (40, 160, 60, 120))): d.line([X(0), Y(lim), X(CELL_W), Y(lim)], fill=col, width=1)
    for name, gpx in (('punch', CONTACT['punch']), ('kick', CONTACT['kick']), ('mandarria', CONTACT['mandarria'])):
        x = X(ANCHOR[0] + gpx * DENSITY); d.line([x, Y(top), x, Y(ANCHOR[1])], fill=(230, 140, 20, 200), width=1)
        if s >= 4: d.text((x + 3, Y(top) + 4 + 14 * list(CONTACT).index(name) % 60), f'{name} contact', fill=(160, 90, 0, 255))
    if s >= 4:
        d.text((X(2), Y(ANCHOR[1]) + 6), 'GROUND (feet touch this line)', fill=(170, 20, 20, 255))
        d.text((X(ANCHOR[0]) + 4, Y(2)), 'ANCHOR X (between the feet, under the body mass)', fill=(20, 50, 170, 255))
        d.text((X(2), Y(top) - 14), f'IDLE HEAD TOP ({IDLE_HEIGHT} px at 1x)', fill=(20, 110, 40, 255))
        d.text((X(2), Y(2)), 'CELL EDGE: nothing may touch or cross it', fill=(60, 60, 60, 255))
        d.text((X(2), Y(CELL_H) - 14), 'facing RIGHT  |  no floor shadow  |  no text  |  no weapon in hand', fill=(60, 60, 60, 255))
    return im


guide(CELL_W * 8, CELL_H * 8, 8, 0, 0).save(os.path.join(OUT, 'ricardo_cell_guide_x8.png'))
g1 = guide(CELL_W, CELL_H, 1, 0, 0, bg=(0, 0, 0, 0)); g1.save(os.path.join(OUT, 'ricardo_cell_guide_x1.png'))
# square canvas for image models: the full cell scaled by 1024/176, centred vertically
s = 1024 / CELL_W; W = H = 1024; oy = round((H - CELL_H * s) / 2)
im = guide(W, H, s, 0, oy); im.save(os.path.join(OUT, 'ricardo_source_guide_1024.png'))
print('templates ->', OUT, os.listdir(OUT))
