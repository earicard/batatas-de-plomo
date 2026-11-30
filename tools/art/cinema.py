"""OPERACIÓN BATATA — illustrated cinematic panels (768x432, density 2) + dialogue portraits.
Everything is drawn with the raster engine (shaded volumes, banded ramps, dithering)."""
import math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from raster import Canvas, hexrgb, BAYER
from ricardo import Body, pose, render, SKIN, JEANS, HAIR, OUT

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
OUTDIR = os.path.join(ROOT, 'assets', 'cinema'); os.makedirs(OUTDIR, exist_ok=True)
W, H = 768, 432


def grad(c, x0, y0, x1, y1, cols, dither=True):
    """vertical banded gradient through a list of colours"""
    cols = np.array([hexrgb(k) for k in cols], float)
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, (y1 - y0 - 1)) * (len(cols) - 1)
        for x in range(int(x0), int(x1), 1) if False else [None]:
            pass
        row = np.arange(int(x0), int(x1))
        tt = t + (BAYER[y % 4, row % 4] * 0.9 if dither else 0)
        i = np.clip(np.floor(tt + 0.5), 0, len(cols) - 1).astype(int)
        c.rgb[y, int(x0):int(x1)] = cols[i]; c.a[y, int(x0):int(x1)] = True


def rect(c, x, y, w, h, col): c.px(x, y, col, int(w), int(h))


def ridge(c, y_base, amp, seed, cols, x0=0, x1=W, rough=1.0, top_col=None, freq=1.0):
    r = np.random.RandomState(seed); ph = r.rand(4) * 6
    xs = np.arange(x0, x1)
    hts = y_base - amp * (0.55 * np.sin(xs / 140 * freq + ph[0]) + 0.3 * np.sin(xs / 61 * freq + ph[1]) + 0.15 * np.sin(xs / 23 * freq + ph[2]) * rough + 0.45)
    for i, x in enumerate(xs):
        top = int(hts[i])
        for y in range(top, H):
            d = (y - top) / 90
            k = min(len(cols) - 1, int(d * len(cols) + BAYER[y % 4, x % 4] * 0.9))
            c.rgb[y, x] = hexrgb(cols[max(0, k)]); c.a[y, x] = True
        if top_col: c.rgb[top, x] = hexrgb(top_col)
    return hts


def windows(c, x, y, w, h, wall, lit=0.35, seed=1, gx=10, gy=12, ww=5, wh=6):
    r = np.random.RandomState(seed)
    rect(c, x, y, w, h, wall)
    for yy in range(y + 6, y + h - 8, gy):
        for xx in range(x + 4, x + w - ww - 2, gx):
            rect(c, xx - 1, yy - 1, ww + 2, wh + 2, '#2a2430')
            rect(c, xx, yy, ww, wh, '#ffd27a' if r.rand() < lit else '#3a4a68')


def save(c, name): c.image().save(os.path.join(OUTDIR, name), optimize=True); print('wrote', name)


# ---------- generic people (mayor, secretary, thugs) ----------
def person(c, ox, oy, s, skin, suit, shirt='#f0ece4', tie='#b02030', hair='#2a1a10', hairstyle='comb', glasses=False, must=True, female=False, scale_body=1.0):
    S = ['#3a1c10', '#5a2e1a', '#7a4426', '#9a5c34', '#b87648', '#d09464', '#e4b282'] if skin == 'med' else ['#4a2a1a', '#6e4428', '#946038', '#b47c4c', '#cc9866', '#e2b688', '#f2d0a8']
    SU = {'navy': ['#0c1024', '#141a36', '#1e284c', '#2a3864', '#3a4c80'], 'red': ['#3a0810', '#5a1018', '#801824', '#a82432', '#cc3a44'],
          'gray': ['#1c1c22', '#2c2c34', '#3e3e48', '#54545e', '#6e6e7a'], 'black': ['#08080a', '#121216', '#1c1c22', '#2a2a32', '#3a3a44'],
          'blue': ['#0e1a38', '#1a2c58', '#243e7a', '#30529c', '#4068b8'], 'green': ['#0c2410', '#163a1a', '#205026', '#2e6a34', '#428a46']}[suit]
    B = Body(c, ox, oy, s)
    B.ell(0, -40, 34 * scale_body, 30, SU, gain=1.1)                           # torso / jacket
    B.ell(-30 * scale_body, -42, 12, 22, SU); B.ell(30 * scale_body, -42, 12, 22, SU)   # shoulders/arms
    if not female:
        c.poly([B.P(-8, -70), B.P(8, -70), B.P(4, -40), B.P(-4, -40)], [shirt], idx=0)
        c.poly([B.P(-3, -66), B.P(3, -66), B.P(5, -38), B.P(0, -32), B.P(-5, -38)], ['#5a0c14', tie], idx=1)
    else:
        B.ell(0, -64, 12, 8, S)
    B.ell(0, -74, 9, 6, S)                                                     # neck
    B.ell(0, -96, 17, 21, S, gain=1.1)                                         # head
    B.ell(-17, -94, 3.5, 6, S, flat=3); B.ell(17, -94, 3.5, 6, S, flat=3)       # ears
    if hairstyle == 'comb':
        B.ell(0, -113, 15, 6, [hair, '#3a2818', '#4a3424'], flat=1); B.px(-14, -108, hair, 6, 8); B.px(9, -108, hair, 6, 8)
        for i in range(5): B.px(-10 + i * 5, -116 + (i % 2), '#5a4434', 4, 1)
    elif hairstyle == 'bun':
        B.ell(0, -110, 18, 12, [hair, '#3a1c20', '#5a2a30'], gain=1.2); B.ell(0, -126, 9, 7, [hair, '#3a1c20', '#5a2a30']); B.ell(-15, -96, 5, 14, [hair, '#3a1c20'])
    elif hairstyle == 'cap':
        B.ell(0, -110, 18, 10, ['#5a0c10', '#8a1418', '#b02028', '#d03a40'], gain=1.2); B.px(-24, -104, '#5a0c10', 20, 4)
    # face
    for ex in (-7, 7):
        B.px(ex - 3, -99, '#f4efe6', 6, 3); B.px(ex - 1, -99, '#141018', 3, 3); B.px(ex - 4, -103, hair if not female else '#2a1810', 8, 2)
    if glasses:
        for ex in (-7, 7): B.px(ex - 5, -101, '#2a2a2a', 10, 1); B.px(ex - 5, -96, '#2a2a2a', 10, 1); B.px(ex - 5, -101, '#2a2a2a', 1, 6); B.px(ex + 4, -101, '#2a2a2a', 1, 6)
        B.px(-2, -100, '#2a2a2a', 4, 1)
    B.ell(0, -92, 3.5, 5, S, gain=1.2)
    if must: B.ell(0, -86, 10, 3.5, [hair, '#3a2818', '#4e3826'], gain=1.3)
    else: B.px(-4, -84, '#b83a4a' if female else S[1], 8, 2)
    return B


def thug(c, ox, oy, s, kind):
    B = Body(c, ox, oy, s)
    cols = {'choro': ['#7a0c10', '#a01418', '#c82028', '#e03a40'], 'malandro': ['#0c0c10', '#18181e', '#26262e', '#363640'], 'gym': ['#8a8a8a', '#b0b0b0', '#d0d0d0', '#eeeeee']}[kind]
    S = ['#3a1c10', '#5a2e1a', '#7a4426', '#9a5c34', '#b87648', '#d09464']
    B.cap((0, -30), (0, -6), 6, 5, ['#121828', '#1c2440', '#283458'], edge=2); B.cap((10, -30), (12, -6), 6, 5, ['#121828', '#1c2440', '#283458'], edge=2)
    w = 1.5 if kind == 'gym' else 1.0
    B.ell(5, -48, 15 * w, 20, cols, gain=1.1, edge=2)
    B.cap((-8 * w, -60), (-14 * w, -32), 5 * w, 4, S, edge=2); B.cap((18 * w, -60), (24 * w, -32), 5 * w, 4, S, edge=2)
    B.ell(6, -78, 10, 12, S, gain=1.1)
    B.ell(6, -86, 11, 5, ['#08080a', '#16161c', '#24242c'] if kind != 'choro' else ['#5a0c10', '#8a1418', '#b02028'])
    B.px(1, -79, '#f4efe6', 4, 2); B.px(9, -79, '#f4efe6', 4, 2); B.px(3, -79, '#111', 2, 2); B.px(11, -79, '#111', 2, 2)   # wide shocked eyes
    B.ell(7, -71, 3, 3, ['#3a0e10', '#5a1418'])                                                                                  # gasp


# ---------- panels ----------
def caracas_sunset():
    c = Canvas(W, H)
    grad(c, 0, 0, W, 300, ['#2a1c4a', '#4a2a5a', '#7a3a5a', '#b84a4a', '#e0703a', '#f4a040', '#f8c870'])
    c.ell(560, 230, 34, 34, ['#f8c860', '#fcd880', '#fde8a8', '#fff4d0'], flat=3)
    ridge(c, 250, 120, 3, ['#4a3a6a', '#3a3058', '#2e2848'], freq=0.8, rough=0.6)                       # far ridge
    hts = ridge(c, 290, 150, 7, ['#3a5a3a', '#2e4a34', '#243c2c', '#1a2e22'], top_col='#6a8a4a', freq=0.9)  # El Ávila
    px = int(np.argmin(hts[100:600])) + 100; hy = int(hts[px])
    rect(c, px - 6, hy - 30, 13, 31, '#d8d0c0'); rect(c, px + 3, hy - 30, 4, 31, '#a8a098')                 # Hotel Humboldt
    for i in range(7): rect(c, px - 5, hy - 28 + i * 4, 11, 1, '#ffd27a')
    r = np.random.RandomState(4); x = 0
    while x < W:
        bw, bh = r.randint(26, 60), r.randint(60, 170); windows(c, x, H - 60 - bh, bw, bh, ['#4a3a5a', '#3a3050', '#5a4a6a'][r.randint(3)], lit=0.45, seed=r.randint(999)); x += bw + r.randint(0, 6)
    # Plaza Francia obelisk + plaza
    ox = 380; rect(c, 300, H - 70, 160, 14, '#c8b8a0'); rect(c, ox - 22, H - 96, 44, 26, '#e8e0d0')
    for y in range(0, 200):
        hw = int(12 - y * 0.045); rect(c, ox - hw, H - 96 - y, hw, 1, '#f4eee4'); rect(c, ox, H - 96 - y, hw, 1, '#c8bcac')
    for y in range(12): w2 = max(1, (12 - y) // 2); rect(c, ox - w2, H - 296 - y, w2 * 2, 1, '#e8dcc8')
    # Venezuelan flags
    for fx in (250, 520):
        rect(c, fx, H - 190, 3, 130, '#ddd')
        for k, col in enumerate(['#f4c820', '#1a3aa0', '#d01c28']): rect(c, fx + 3, H - 190 + k * 10, 40, 10, col)
        for k in range(8): c.px(fx + 13 + k * 3, H - 179 + (1 if k in (0, 7) else 0) - (1 if k in (3, 4) else 0), '#ffffff')
    # street + traffic lights
    grad(c, 0, H - 60, W, H, ['#3a3040', '#2a2430', '#1c1820'], dither=True)
    for k in range(20): rect(c, k * 44, H - 30, 22, 3, '#e8d8a0')
    for i in range(14): x = 20 + i * 54; rect(c, x, H - 46, 34, 14, ['#c02828', '#e8c040', '#2850a0', '#ddd'][i % 4]); rect(c, x + 2, H - 52, 26, 6, '#2a3a4a'); rect(c, x + 30, H - 44, 4, 3, '#ffe9a0')
    # guacamayas
    for i in range(5):
        bx, by = 120 + i * 34, 90 + (i % 2) * 12
        c.ell(bx, by, 9, 4, ['#8a0c10', '#d02020', '#f04040'], flat=1); c.ell(bx - 4, by - 5 + (i % 2) * 8, 7, 3, ['#1a3aa0', '#2a5ad0'], flat=1); c.px(bx + 8, by - 1, '#f4d020', 3, 2)
    c.outline('#140a10')
    save(c, 'c1_caracas.png')


def office(tv_on=True):
    c = Canvas(W, H)
    grad(c, 0, 0, W, 300, ['#6a5040', '#7a5c48', '#8a6a52'])
    for x in range(0, W, 48): rect(c, x, 0, 2, 300, '#5a4232')
    grad(c, 0, 300, W, H, ['#4a2a1a', '#3a2014', '#2a160e'])
    # window with Caracas at dusk
    rect(c, 40, 40, 180, 140, '#2a1a10'); grad(c, 46, 46, 214, 174, ['#3a2a5a', '#b84a4a', '#f4a040'])
    for i in range(6): rect(c, 50 + i * 28, 120 - (i % 3) * 18, 22, 60 + (i % 3) * 18, '#3a3050')
    rect(c, 128, 46, 4, 128, '#2a1a10')
    # Venezuelan flag + municipal map
    rect(c, 600, 30, 3, 190, '#c8b080')
    for k, col in enumerate(['#f4c820', '#1a3aa0', '#d01c28']): rect(c, 603, 36 + k * 22, 90, 22, col)
    rect(c, 250, 50, 150, 100, '#e8dcc0'); rect(c, 256, 56, 138, 88, '#cfe0c0')
    for i in range(9): rect(c, 262 + i * 14, 64 + (i * 23) % 60, 10, 8, ['#e8c060', '#d06060', '#6080c0'][i % 3])
    c.line([(262, 120), (300, 96), (340, 108), (388, 70)], '#a02020', 2)
    # TV with exaggerated report
    rect(c, 430, 60, 140, 100, '#1a1a1e'); rect(c, 438, 68, 124, 80, '#3a7ad0' if tv_on else '#203040')
    if tv_on:
        rect(c, 438, 130, 124, 18, '#d01c28'); rect(c, 444, 80, 30, 40, '#f0d0a0'); rect(c, 480, 74, 70, 50, '#e8c040')
    rect(c, 470, 160, 60, 8, '#2a2a2e')
    # desk
    rect(c, 0, 300, W, 8, '#2a160e')
    c.poly([(80, 290), (690, 290), (730, 360), (40, 360)], ['#3a1c0c', '#5a2e14', '#7a4220', '#94562c'], shade_y=1.0)
    rect(c, 40, 360, 690, 72, '#3a1c0c'); rect(c, 60, 360, 650, 4, '#7a4220')
    # props: rotary phone, lamp, coffee, documents, fan
    c.ell(200, 290, 34, 12, ['#3a0808', '#6a1010', '#8a1818', '#b02424'], gain=1.2); c.ell(200, 278, 26, 12, ['#3a0808', '#6a1010', '#8a1818', '#b02424']); c.ell(200, 282, 9, 9, ['#e8e0d0', '#ffffff'], flat=0)
    c.cap((172, 264), (228, 264), 6, 6, ['#3a0808', '#6a1010', '#9a1c1c', '#c02828'])
    c.ell(600, 300, 22, 5, ['#2a5a2a', '#3a7a3a']); c.cap((600, 296), (620, 230), 3, 3, ['#2a2a2a', '#555']); c.ell(630, 228, 22, 12, ['#1a5a2a', '#2a7a3a', '#3a9a4a'])
    c.poly([(330, 280), (420, 276), (426, 300), (334, 304)], ['#f4f0e4'], idx=0); c.poly([(350, 270), (430, 268), (434, 290), (354, 292)], ['#e8e0c8'], idx=0)
    c.ell(520, 288, 12, 5, ['#f4f4f0', '#ffffff']); c.ell(520, 284, 10, 3, ['#4a2a14', '#6a3a1a'])
    c.ell(700, 150, 26, 26, ['#808890', '#a0a8b0', '#c0c8d0'], gain=1.0); c.cap((700, 176), (700, 290), 3, 3, ['#606870', '#8a9098'])
    return c


def mayor_office():
    c = office(True)
    person(c, 384, 300, 1.25, 'light', 'navy', hairstyle='comb', glasses=True, must=True)
    # mayor's hand on the phone receiver, sweat drops
    c.cap((336, 262), (350, 206), 11, 9, ['#0c1024', '#141a36', '#1e284c', '#2a3864'])                                  # sleeve
    c.ell(352, 200, 9, 9, ['#4a2a1a', '#946038', '#cc9866', '#e2b688'])                                              # hand
    c.cap((356, 168), (360, 214), 6, 6, ['#3a0808', '#6a1010', '#9a1c1c', '#c02828'])                                # receiver at his ear
    c.line([(360, 214), (330, 240), (240, 250), (206, 266)], '#5a0c0c', 2)                                          # curly cord
    for (x, y) in ((420, 150), (436, 140), (350, 146)): c.ell(x, y, 3, 5, ['#6aa0d0', '#a0d0f0', '#ffffff'], flat=1)
    c.outline('#140a10'); save(c, 'c2_office.png')


def tv_report():
    c = Canvas(W, H)
    grad(c, 0, 0, W, H, ['#203a60', '#2a4a78', '#365a90'])
    # 4 panels of chaos
    panels = [(30, 40), (400, 40), (30, 220), (400, 220)]
    bgs = [['#e8a050', '#f0c070'], ['#5a6a7a', '#7a8a9a'], ['#d8c8a8', '#e8dcc0'], ['#b8c8a0', '#d0e0b8']]
    for k, (x, y) in enumerate(panels):
        rect(c, x - 4, y - 4, 348, 168, '#0a0a10'); grad(c, x, y, x + 340, y + 160, bgs[k])
    for i in range(3): thug(c, 90 + i * 70, 196, 1.4, ['choro', 'malandro', 'choro'][i])          # malandros running
    for i in range(6): rect(c, 420 + i * 52, 150, 44, 20, ['#c02828', '#e8c040', '#2850a0'][i % 3]); rect(c, 424 + i * 52, 142, 30, 8, '#2a3a4a')   # traffic
    for i in range(4): thug(c, 70 + i * 80, 376, 1.3, 'gym')                                         # gym gang posing
    person(c, 560, 376, 0.85, 'med', 'gray', shirt='#f4f0e4', tie='#d4a020', hairstyle='cap', glasses=False)   # jefecito in the plaza
    for i in range(5): c.ell(450 + i * 18, 368, 8, 6, ['#a0703a', '#c08a4a']); c.ell(452 + i * 18, 362, 4, 4, ['#e03030', '#f04040'])  # crates & fruit
    rect(c, 0, H - 44, W, 44, '#d01c28'); rect(c, 0, H - 44, 160, 44, '#f4c820')
    c.outline('#140a10'); save(c, 'c4_tv.png')


def apartment():
    c = Canvas(W, H)
    grad(c, 0, 0, W, 320, ['#5a6a4a', '#647454', '#6e7e5c'])
    grad(c, 0, 320, W, H, ['#8a5a3a', '#7a4e32', '#6a422a'])
    for x in range(0, W, 40): rect(c, x, 320, 1, 112, '#5a3a22')
    # window over Caracas at sunset
    rect(c, 470, 40, 250, 170, '#3a2a1a'); grad(c, 478, 48, 712, 202, ['#4a2a5a', '#c85a4a', '#f4a040', '#f8c870'])
    ridge(c, 150, 60, 7, ['#3a5a3a', '#2e4a34'], x0=478, x1=712, freq=1.4)
    for i in range(7): windows(c, 482 + i * 32, 140 + (i % 3) * 10, 26, 62 - (i % 3) * 10, '#3a3050', lit=0.5, seed=i, gx=8, gy=9, ww=3, wh=4)
    rect(c, 592, 48, 4, 154, '#3a2a1a'); rect(c, 478, 122, 234, 4, '#3a2a1a')
    # framed photo of Ricardo flexing his calves
    rect(c, 300, 50, 90, 70, '#8a6a2a'); rect(c, 306, 56, 78, 58, '#e8dcc0')
    ph = Canvas(78, 58); ph_b = Body(ph, 36, 56, 0.42); ph_b.draw(pose(elN=(52, -96), haN=(46, -118), elF=(-44, -96), haF=(-38, -118), nearFront=True, farFront=True, calf=4, ex='laugh'))
    c.rgb[56:114, 306:384][ph.a] = ph.rgb[ph.a]
    # CRT TV on a stand + standing fan
    rect(c, 40, 230, 150, 110, '#2a2a2e'); rect(c, 50, 240, 110, 84, '#4a8ad0'); rect(c, 166, 250, 16, 50, '#1a1a1e'); rect(c, 60, 340, 120, 40, '#4a3020')
    for i in range(6): rect(c, 56 + i * 17, 280 + (i % 2) * 8, 12, 30, ['#f0d060', '#3060c0', '#e02020'][i % 3])
    c.ell(240, 170, 26, 26, ['#808890', '#a0a8b0', '#c0c8d0']); c.cap((240, 196), (240, 330), 3, 3, ['#606870', '#8a9098']); c.ell(240, 334, 20, 5, ['#4a5058', '#707880'])
    # dumbbells as doorstops
    rect(c, 720, 220, 40, 170, '#6a4a2a'); rect(c, 726, 226, 28, 160, '#8a6438')
    for dx in (690, 740): c.ell(dx, 392, 9, 9, ['#1a1a1e', '#3a3a40', '#5a5a64']); c.cap((dx - 9, 392), (dx + 9, 392), 3, 3, ['#6a6a74', '#9a9aa4'])
    # armchair
    c.ell(330, 330, 120, 60, ['#3a1010', '#5a1a1a', '#7a2626', '#9a3434'], gain=1.1)
    c.ell(250, 300, 34, 70, ['#3a1010', '#5a1a1a', '#7a2626', '#9a3434']); c.ell(420, 300, 34, 70, ['#3a1010', '#5a1a1a', '#7a2626', '#9a3434'])
    # coffee table with tequeños + Polar-style beer bottles (fictional label)
    c.poly([(470, 360), (640, 360), (660, 380), (450, 380)], ['#4a2a14', '#6a3e1e', '#8a5228'], shade_y=1.0); rect(c, 460, 380, 8, 40, '#3a2010'); rect(c, 640, 380, 8, 40, '#3a2010')
    c.ell(520, 358, 30, 8, ['#d8d8d0', '#f4f4ec'])
    for k in range(6): c.cap((500 + k * 8, 356 - (k % 2) * 3), (506 + k * 8, 350 - (k % 2) * 3), 3, 3, ['#a06020', '#d08a3a', '#f0b860'])
    for k in range(3): c.cap((580 + k * 14, 358), (580 + k * 14, 330), 5, 4, ['#2a3a10', '#3a5a18', '#5a8a2a']); c.px(578 + k * 14, 340, '#f4f4f0', 5, 6)
    # RICARDO: sitting, feet on the table, beer in hand
    B = Body(c, 330, 382, 1.55)
    B.draw(pose(ty=-8, hipN=(14, -38), kneeN=(52, -42), ankN=(92, -30), hipF=(-4, -38), kneeF=(42, -36), ankF=(84, -22), liftN=0,
                nearFront=True, elN=(46, -74), haN=(40, -98), farFront=True, elF=(-6, -62), haF=(12, -56), fistF='open', ex='smirk', jig=1))
    c.cap((390, 236), (392, 212), 6, 5, ['#2a3a10', '#3a5a18', '#5a8a2a', '#7aaa3a'])   # beer at his mouth
    c.outline('#140a10'); save(c, 'c3_apartment.png')
    return c


def ricardo_big(name, p, s, ox, oy, bg, crop=None, extra=None):
    c = Canvas(W, H); grad(c, 0, 0, W, H, bg)
    if extra: extra(c)
    B = Body(c, ox, oy, s); B.draw(p)
    c.outline('#140a10'); save(c, name)


def closeups():
    dark = ['#0a0a14', '#14142a', '#1e1e3e', '#2a2a52']
    def speed(c):
        r = np.random.RandomState(2)
        for i in range(40): y = r.randint(0, H); rect(c, 0, y, W, 1, '#3a3a6a')
    ricardo_big('c5_face.png', pose(ex='serious', chest=1), 5.2, 384 - 8 * 5.2, 216 + 118 * 5.2, dark, extra=speed)
    ricardo_big('c5_belly.png', pose(ex='serious', bel=3, chest=1), 4.0, 384 - 10 * 4.0, 216 + 66 * 4.0, ['#3a0a0a', '#5a1010', '#7a1818', '#9a2020'], extra=speed)
    ricardo_big('c5_fists.png', pose(nearFront=True, farFront=True, elN=(44, -70), haN=(50, -88), elF=(10, -72), haF=(26, -94), ex='serious'), 4.2, 384 - 38 * 4.2, 216 + 92 * 4.2, dark, extra=speed)
    ricardo_big('c5_calves.png', pose(calf=4, ex='serious'), 4.0, 384 - 2 * 4.0, 216 + 24 * 4.0, ['#0a1430', '#142050', '#1e2e70', '#2a3e90'], extra=speed)


def title_reveal():
    c = Canvas(W, H)
    grad(c, 0, 0, W, 280, ['#2a1c4a', '#5a2a5a', '#a8444a', '#e8703a', '#f8b050'])
    ridge(c, 240, 110, 3, ['#4a3a6a', '#3a3058'], freq=0.8, rough=0.6)
    ridge(c, 280, 140, 7, ['#3a5a3a', '#2e4a34', '#243c2c'], top_col='#6a8a4a', freq=0.9)
    ox = 560; rect(c, 470, H - 120, 180, 20, '#c8b8a0')
    for y in range(0, 230):
        hw = int(12 - y * 0.04); rect(c, ox - hw, H - 120 - y, hw, 1, '#f4eee4'); rect(c, ox, H - 120 - y, hw, 1, '#c8bcac')
    for y in range(12): w2 = max(1, (12 - y) // 2); rect(c, ox - w2, H - 350 - y, w2 * 2, 1, '#e8dcc8')
    grad(c, 0, H - 100, W, H, ['#a06048', '#8a5040', '#703e34'])
    for x in range(0, W, 32): rect(c, x, H - 100, 1, 100, '#6a3a2a')
    for i, (x, k) in enumerate([(100, 'choro'), (160, 'malandro'), (640, 'malandro'), (700, 'choro')]): thug(c, x, H - 30, 1.7, k)
    B = Body(c, 380, H - 14, 2.55)
    B.draw(pose(ex='smirk', calf=3, chest=1, nearFront=True, farFront=True, elN=(46, -80), haN=(-10, -82), elF=(-42, -80), haF=(16, -86), fistN='open', fistF='open',
                ankN=(22, -6), kneeN=(20, -26), ankF=(-20, -6), kneeF=(-16, -26)))
    c.outline('#140a10'); save(c, 'c6_title.png')


def portraits():
    # dialogue portraits 96x96 for the mayor and the secretary
    for name, kw in (('p_alcalde', dict(skin='light', suit='navy', hairstyle='comb', glasses=True, must=True)), ('p_secretaria', dict(skin='med', suit='red', hairstyle='bun', glasses=False, must=False, female=True))):
        c = Canvas(96, 96); grad(c, 0, 0, 96, 96, ['#2a3a5a', '#3a4a6a'] if name == 'p_alcalde' else ['#5a2a3a', '#6a3a4a'])
        person(c, 48, 150, 0.95, **kw); c.outline('#140a10'); save(c, name + '.png')


if __name__ == '__main__':
    caracas_sunset(); mayor_office(); tv_report(); apartment(); closeups(); title_reveal(); portraits()


def register():
    import json
    mp = os.path.join(ROOT, 'assets', 'manifest.json'); m = json.load(open(mp, encoding='utf-8'))
    files = sorted(f for f in os.listdir(OUTDIR) if f.endswith('.png'))
    m['cinema'] = {f[:-4]: {'image': 'cinema/' + f} for f in files}
    json.dump(m, open(mp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print('manifest: cinema', len(files))


if __name__ == '__main__':
    register()
