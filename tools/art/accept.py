import sys
from PIL import Image
sys.path.insert(0, '.')
from ricardo import render, POSES
picks = [('reference', 0), ('stance', 0), ('profile', 0), ('punch', 1), ('kick', 1), ('lipazo', 1)]
cells = []
for n, i in picks:
    c, _ = render(POSES[n][i]); cells.append(c.image())
W, H = 176, 168; sc = 3
sheet = Image.new('RGBA', (W * 3 * sc, H * 2 * sc), (138, 160, 186, 255))
for k, im in enumerate(cells):
    sheet.alpha_composite(im.resize((W * sc, H * sc), Image.NEAREST), ((k % 3) * W * sc, (k // 3) * H * sc))
sheet.save('/home/claude/batatas/test/art/accept.png')
# also at game scale (1x of game = 0.5 of image)
g = Image.new('RGBA', (W * 6, H), (138, 160, 186, 255))
for k, im in enumerate(cells): g.alpha_composite(im, (k * W, 0))
g.save('/home/claude/batatas/test/art/accept_1x.png')
