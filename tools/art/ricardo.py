"""Ricardo — definitive design (V4). Three-quarter view facing right.
Pecho de barril, senda lipa (one integrated torso volume), batatas de plomo.
Every pose is built from the same skeleton + volumes, so proportions stay consistent."""
import math
from raster import Canvas

SKIN = ['#4a2414', '#6e3820', '#904c2c', '#ae6438', '#c88050', '#dc9c68', '#eab886', '#f6d2a6']
BELLY = ['#4a2414', '#6e3820', '#904c2c', '#ae6438', '#c88050', '#dc9c68', '#ecbc8c', '#f8dab4']
JEANS = ['#0e1a38', '#1a2c58', '#243e7a', '#30529c', '#4068b8', '#5a86d0', '#86aee6']
SHOE = ['#5a5a66', '#8a8a96', '#b8b8c2', '#dcdce4', '#f4f4f8', '#ffffff']
HAIR = ['#050508', '#0c0c12', '#16161f', '#22222f', '#363648', '#4e4e66']
BELT = ['#1e0e06', '#34180a', '#4e2610', '#6a3618']
STUB = '#8a5a3a'
OUT = '#1c0c10'


def V(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


BASE = dict(
    tx=0, ty=0, lean=0, crouch=0, bel=0, chest=0, turn=0.0, ex='smirk', headDx=0, headDy=0, headDown=0,
    hipN=(10, -46), kneeN=(13, -25), ankN=(13, -6), hipF=(-8, -46), kneeF=(-12, -25), ankF=(-14, -6),
    shN=(30, -92), elN=(36, -66), haN=(34, -42), shF=(-27, -92), elF=(-33, -66), haF=(-31, -42),
    nearFront=False, farFront=False, fistN='fist', fistF='fist', calf=0, jig=0, liftN=0, liftF=0)


def pose(**kw):
    p = dict(BASE); p.update(kw); return p


class Body:
    def __init__(self, c, ox, oy, s=1.0):
        self.c, self.ox, self.oy, self.s = c, ox, oy, s

    def P(self, x, y): return (self.ox + x * self.s, self.oy + y * self.s)
    def R(self, r): return r * self.s

    def ell(self, x, y, rx, ry, ramp, **kw):
        X, Y = self.P(x, y); self.c.ell(X, Y, self.R(rx), self.R(ry), ramp, **kw)

    def cap(self, a, b, r1, r2, ramp, **kw):
        self.c.cap(self.P(*a), self.P(*b), self.R(r1), self.R(r2), ramp, **kw)

    def arc(self, cx, cy, rx, ry, a0, a1, col, w=1):
        n = int(max(rx, ry) * abs(a1 - a0) * self.s) + 2
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n; self.px(cx + math.cos(a) * rx, cy + math.sin(a) * ry, col, w, w)

    def px(self, x, y, col, w=1, h=1):
        X, Y = self.P(x, y); self.c.px(X, Y, col, max(1, round(w * self.s)), max(1, round(h * self.s)))

    # ---- limbs ----
    def leg(self, hip, knee, ank, near, calf, lift=0):
        J = JEANS if near else JEANS[:-1]
        ank = (ank[0], ank[1] - lift); knee = (knee[0], knee[1] - lift * 0.5)
        self.cap(hip, knee, 11, 8, J, edge=2 if not near else 0)
        dx, dy = ank[0] - knee[0], ank[1] - knee[1]; L = math.hypot(dx, dy) or 1
        ux, uy = dx / L, dy / L; bx, by = uy, -ux   # back of the leg (posterior)
        if bx > 0: bx, by = -bx, -by
        if abs(dx) > abs(dy): bx, by = (0.0, 1.0)
        cc = (knee[0] + ux * L * 0.42 + bx * 6, knee[1] + uy * L * 0.42 + by * 6)
        rot = math.atan2(uy, ux)
        self.cap(knee, ank, 8, 5.5, J)
        self.ell(cc[0], cc[1], 13.5 + calf * 0.6, 13.5 + calf, J, rot=rot, edge=2 if not near else 0, gain=1.2)   # LA BATATA
        self.ell(cc[0] - bx * 4 + ux * 2, cc[1] - by * 4 + uy * 2, 9, 7, J, rot=rot)   # tibialis side, keeps the shin attached
        # denim stress folds on the calf
        if near:
            for k in (-0.35, 0.05, 0.4):
                q = (cc[0] + ux * k * 10 + bx * 6, cc[1] + uy * k * 10 + by * 6); self.px(q[0], q[1], JEANS[6], 2, 1)
            self.px(knee[0] + 2, knee[1], JEANS[5], 3, 1)
        # sneaker
        fx = 1 if abs(dx) <= abs(dy) else (1 if dx > 0 else -1)
        if abs(dx) > abs(dy):
            self.ell(ank[0] + 3 * fx, ank[1] - 2, 6, 10, SHOE if near else SHOE[:-1], edge=2)
            self.px(ank[0] + 7 * fx, ank[1] - 9, SHOE[0], 1, 16)
        else:
            self.ell(ank[0] + 5, ank[1] + 2, 11.5, 5.5, SHOE if near else SHOE[:-1], edge=2)
            self.px(ank[0] - 6, ank[1] + 5, SHOE[1], 23, 2); self.px(ank[0] + 1, ank[1] - 1, SHOE[2], 6, 1)

    def arm(self, sh, el, ha, near, fist='fist', skip_upper=False):
        S = SKIN if near else SKIN[:-2]
        if not skip_upper:
            dx, dy = el[0] - sh[0], el[1] - sh[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
            self.cap(sh, el, 9, 7.5, S, edge=2)                                   # upper arm
            mid = V(sh, el, 0.45); fx, fy = -uy, ux
            if fx < 0: fx, fy = -fx, -fy
            self.ell(mid[0] + fx * 3, mid[1] + fy * 3, 11, 8, S, rot=math.atan2(dy, dx), edge=2, gain=1.25)  # biceps
            self.ell(mid[0] - fx * 3, mid[1] - fy * 3, 9, 6, S, rot=math.atan2(dy, dx))                       # triceps
            self.ell(sh[0] + ux * 3, sh[1] + 3 + uy * 3, 11, 11, S, rot=math.atan2(dy, dx), edge=2, gain=1.2)  # deltoid
            self.arc(sh[0] + ux * 3, sh[1] + 3 + uy * 3, 9, 9, math.atan2(dy, dx) + 0.6, math.atan2(dy, dx) + 2.2, S[1])
        dx, dy = ha[0] - el[0], ha[1] - el[1]; L2 = math.hypot(dx, dy) or 1
        self.cap(el, ha, 8.5, 5.5, S, edge=2)                                     # forearm
        self.ell(el[0] + dx / L2 * 6, el[1] + dy / L2 * 6, 9, 7, S, rot=math.atan2(dy, dx), gain=1.2)  # forearm bulk
        dx, dy = ha[0] - el[0], ha[1] - el[1]; L = math.hypot(dx, dy) or 1
        f = (ha[0] + dx / L * 4, ha[1] + dy / L * 4)
        if fist == 'open':
            self.ell(f[0], f[1], 6, 8, S, rot=math.atan2(dy, dx), edge=2)
        else:
            self.ell(f[0], f[1], 8, 7.5, S, edge=2, gain=1.2)                      # big fist
            for k in (-3, 0, 3):
                self.px(f[0] + dx / L * 4 - dy / L * k, f[1] + dy / L * 4 + dx / L * k, S[1])
        return f

    # ---- torso: chest + belly as ONE volume, shading does the separation ----
    def torso(self, p):
        tx, ty, bel, ch, k = p['tx'] + p['lean'], p['ty'] + p['crouch'], p['bel'], p['chest'], p['turn']
        jig = p['jig']
        # back / love handles and lower torso connect chest to belly
        self.ell(-12 * (1 - k) + tx * 0.6, -66 + ty, 16, 22, SKIN)
        # SENDA LIPA: big round belly, overhanging the belt
        bx = 10 + bel + tx * 0.6 + k * 6
        self.ell(bx, -64 + ty + jig, 27 + bel * 0.35, 22 + bel * 0.15, BELLY, gain=1.15)
        # barrel chest, overlapping the top of the belly
        self.ell(2 + tx + k * 3, -84 + ty, 32 + ch - k * 10, 15 + ch * 0.4, SKIN)
        # pecs (shading under them forms the natural crease above the belly)
        if k < 0.7:
            self.ell(-9 + tx + k * 10, -83 + ty, 13 * (1 - k * 0.6), 9, SKIN, gain=1.2)
            self.arc(-9 + tx + k * 10, -83 + ty, 13 * (1 - k * 0.6), 9, 0.3, 2.6, SKIN[1])
        self.ell(14 + tx + k * 2, -83 + ty, 15 + ch * 0.5, 10, SKIN, gain=1.2)
        self.arc(14 + tx + k * 2, -83 + ty, 15 + ch * 0.5, 10, 0.2, 2.8, SKIN[1])
        self.arc(14 + tx + k * 2, -83 + ty, 13 + ch * 0.5, 8, 0.4, 2.5, SKIN[2])
        self.px(1 + tx + k * 4, -92 + ty, SKIN[2], 1, 14)   # sternum
        nx = bx + 7 + bel * 0.3
        self.px(nx, -60 + ty + jig, SKIN[0], 2, 2); self.px(nx, -58 + ty + jig, SKIN[2], 2, 1)   # navel
        for (hx, hy) in ((4, -86), (6, -83), (5, -80), (8, -84), (3, -78), (nx - 1, -64), (nx, -67)):
            self.px(hx + tx * (0 if hy > -70 else 1), hy + ty, '#3a2014')
        self.px(20 + tx + k * 2, -82 + ty, '#7a3a22', 2, 2)   # near nipple
        return bx

    def belt(self, p, bx):
        ty = p['crouch'] + p['ty']
        self.ell(4 + p['lean'] * 0.4, -48 + ty * 0.5, 23, 8, JEANS)   # hips / waistband
        self.c.ell(*self.P(4 + p['lean'] * 0.4, -51 + ty * 0.5), self.R(23), self.R(3), BELT, flat=2)
        self.px(-14 + p['lean'] * 0.4, -52 + ty * 0.5, BELT[3], 3, 1)

    def head(self, p):
        tx, ty = p['tx'] + p['lean'] + p['headDx'], p['ty'] + p['crouch'] + p['headDy'] + p['headDown'] * 2
        k = p['turn']; ex = p['ex']
        self.ell(4 + tx, -101 + ty, 14, 9, SKIN)                     # thick neck
        self.ell(0 + tx + k * 4, -96 + ty, 25 - k * 12, 7, SKIN, gain=1.2)            # traps
        self.arc(4 + tx, -101 + ty, 12, 7, 0.4, 1.4, SKIN[2])
        hx, hy = 6 + tx + p['headDown'], -118 + ty
        self.ell(hx, hy, 13, 14.5, SKIN)                             # skull
        self.ell(hx + 3, hy + 8, 12, 8.5, SKIN)                      # big square jaw
        self.ell(hx + 4, hy + 12, 9.5, 4.5, SKIN, flat=3)            # stubble shadow / double chin
        for i in range(10):
            self.px(hx - 2 + (i * 7) % 13, hy + 7 + (i * 5) % 6, STUB)
        self.ell(hx - 7 + k * 2, hy + 1, 3, 4.5, SKIN, flat=3)       # ear
        self.px(hx - 7 + k * 2, hy, SKIN[1], 1, 3)
        # jet-black slicked hair with blue sheen
        self.ell(hx - 2, hy - 11, 13.5, 6.5, HAIR, gain=1.3)
        self.ell(hx - 9, hy - 5, 6, 8.5, HAIR)
        self.ell(hx + 8, hy - 11, 7, 3.5, HAIR, gain=1.3)
        self.px(hx + 9, hy - 8, HAIR[2], 4, 2)
        self.px(hx - 1, hy - 15, HAIR[5], 7, 1); self.px(hx - 5, hy - 13, HAIR[4], 5, 1); self.px(hx + 6, hy - 13, HAIR[4], 4, 1)
        self.px(hx - 6, hy + 2, HAIR[1], 2, 4)                       # sideburn
        # nose
        self.ell(hx + 13, hy + 2, 3.5, 5, SKIN, gain=1.2)
        self.px(hx + 12, hy + 7, SKIN[1], 3, 1)
        # eyes + brows by expression
        brow = 1 if ex in ('serious', 'shout') else 0
        eyesClosed = ex in ('laugh', 'yawn')
        for (ex_x, w) in ((hx + 7, 4), (hx + k * 3, 3)):
            if eyesClosed: self.px(ex_x, hy + 1, SKIN[1], w, 1)
            else:
                self.px(ex_x, hy, '#f4efe6', w, 2); self.px(ex_x + w - 2 + (1 if ex != 'sad' else -1), hy, '#14101a', 2, 2)
                if ex not in ('serious', 'shout'): self.px(ex_x, hy - 1, SKIN[2], w, 1)   # heavy lids = deadpan
            self.px(ex_x - 1, hy - 3 + brow + (1 if ex_x < hx + 3 else 0), HAIR[0], w + 2, 2)
        if ex == 'serious': self.px(hx + 4, hy - 2, HAIR[1], 2, 1)
        my = hy + 10
        if ex in ('shout', 'yawn'): self.ell(hx + 8, my, 3.5, 3, ['#3a0e10', '#5a1418', '#7a2024']); self.px(hx + 5, my - 2, '#f4f0e8', 6, 1)
        elif ex == 'laugh': self.px(hx + 4, my - 1, '#5a1418', 8, 3); self.px(hx + 4, my - 1, '#f4f0e8', 8, 1)
        elif ex == 'sad': self.px(hx + 5, my, SKIN[0], 6, 1); self.px(hx + 4, my + 1, SKIN[0], 1, 1); self.px(hx + 11, my + 1, SKIN[0], 1, 1)
        elif ex == 'hungry': self.px(hx + 5, my, SKIN[0], 6, 1); self.px(hx + 8, my + 1, '#d84a5a', 3, 2)
        else: self.px(hx + 5, my, SKIN[0], 6, 1); self.px(hx + 11, my - 1, SKIN[0], 1, 1)   # smirk

    def draw(self, p):
        o = p
        def arm_pt(n): return (o[n][0] + (o['tx'] + o['lean'] if n.startswith(('sh',)) else 0), o[n][1] + (o['ty'] + o['crouch'] if n.startswith('sh') else 0))
        shN, shF = arm_pt('shN'), arm_pt('shF')
        # far arm behind everything
        if not o['farFront']: self.arm(shF, o['elF'], o['haF'], False, o['fistF'])
        self.leg(o['hipF'], o['kneeF'], o['ankF'], False, o['calf'], o['liftF'])
        self.leg(o['hipN'], o['kneeN'], o['ankN'], True, o['calf'], o['liftN'])
        bx = 0
        self.belt(o, bx)
        # near arm hanging at the side sits BEHIND the belly
        if not o['nearFront']: hN = self.arm(shN, o['elN'], o['haN'], True, o['fistN'])
        bx = self.torso(o)
        self.head(o)
        if o['farFront']: self.arm(shF, o['elF'], o['haF'], False, o['fistF'])
        if o['nearFront']: hN = self.arm(shN, o['elN'], o['haN'], True, o['fistN'])
        else: self.ell(shN[0] + 3, shN[1] + 5, 10, 11, SKIN, gain=1.2); self.arc(shN[0] + 3, shN[1] + 5, 9, 10, 1.6, 2.9, SKIN[1])   # deltoid cap over the chest
        return hN


def render(p, w=176, h=168, ox=80, oy=160, s=1.0, outline=True):
    c = Canvas(w, h); b = Body(c, ox, oy, s); hand = b.draw(p)
    if outline: c.outline(OUT)
    return c, hand


# ---------------- poses ----------------
def walk(i):
    ph = i / 4 * 2 * math.pi; a = math.sin(ph) * 10
    return pose(ankN=(13 + a, -6), kneeN=(14 + a * 0.6, -25), ankF=(-14 - a, -6), kneeF=(-12 - a * 0.6, -25), liftN=max(0, -math.cos(ph)) * 4, liftF=max(0, math.cos(ph)) * 4,
                lean=2, ty=-abs(math.cos(ph)) * 2, jig=1 if i % 2 else 0, elN=(32 - a * 0.4, -68), haN=(30 - a * 0.7, -45), elF=(-28 + a * 0.4, -68), haF=(-27 + a * 0.7, -45))


def run(i):
    ph = i / 4 * 2 * math.pi; a = math.sin(ph) * 18
    return pose(ankN=(14 + a, -8 - max(0, -a) * 0.5), kneeN=(20 + a * 0.5, -28), ankF=(-12 - a, -8 - max(0, a) * 0.5), kneeF=(-6 - a * 0.5, -28), liftN=max(0, -math.cos(ph)) * 8, liftF=max(0, math.cos(ph)) * 8,
                lean=8, ty=-abs(math.cos(ph)) * 3, jig=2 if i % 2 else -1, ex='serious', nearFront=True, farFront=False,
                elN=(44 - a * 0.3, -76), haN=(52 - a * 0.6, -90 + a * 0.2), elF=(-30 + a * 0.4, -74), haF=(-20 + a * 0.6, -60))


STANCE = dict(ankN=(24, -6), kneeN=(22, -26), ankF=(-22, -6), kneeF=(-17, -26), crouch=3, nearFront=True, farFront=True,
              elN=(44, -70), haN=(50, -88), elF=(10, -72), haF=(26, -94), ex='serious')


def stance(i=0): return pose(**dict(STANCE, ty=i * 1, jig=i))


POSES = {
    'reference': [pose()],
    'idle': [pose(), pose(chest=1, bel=1, ty=-1)],
    'stance': [stance(0), stance(1)],
    'profile': [pose(turn=1.0, shN=(10, -92), elN=(16, -66), haN=(12, -42), shF=(4, -92), elF=(6, -66), haF=(4, -42))],
    'walk': [walk(i) for i in range(4)],
    'run': [run(i) for i in range(4)],
    'jump': [pose(ankN=(18, -16), kneeN=(24, -32), ankF=(-10, -12), kneeF=(-4, -30), liftN=4, nearFront=True, elN=(40, -80), haN=(48, -96), elF=(-36, -82), haF=(-44, -98), ex='shout', jig=-2),
             pose(ankN=(16, -8), kneeN=(20, -28), ankF=(-14, -6), kneeF=(-10, -27), jig=3, crouch=2)],
    'land': [pose(crouch=6, kneeN=(18, -22), kneeF=(-17, -22), jig=4, bel=2)],
    'punch': [pose(**dict(STANCE, lean=-3, elN=(26, -74), haN=(34, -86))),
              pose(**dict(STANCE, lean=8, ankN=(30, -6), kneeN=(30, -27), elN=(58, -90), haN=(82, -90), elF=(14, -76), haF=(24, -92), ex='shout', jig=1)),
              pose(**dict(STANCE, lean=4, elN=(48, -84), haN=(64, -88)))],
    'kick': [pose(**dict(STANCE, lean=-4, kneeN=(30, -44), ankN=(36, -26), liftN=0)),
             pose(**dict(STANCE, lean=-9, hipN=(14, -48), kneeN=(40, -52), ankN=(70, -54), calf=1, ex='shout', jig=2, elN=(30, -74), haN=(40, -90), elF=(-12, -80), haF=(-26, -70), farFront=False)),
             pose(**dict(STANCE, lean=-3, kneeN=(30, -40), ankN=(34, -20)))],
    'lipazo': [pose(**dict(STANCE, lean=-6, bel=-2, headDx=-4, elN=(14, -68), haN=(2, -56), elF=(-32, -70), haF=(-44, -58), nearFront=False, farFront=False, ex='serious')),
               pose(lean=6, bel=12, chest=-1, jig=2, headDx=-6, headDy=2, ankN=(32, -6), kneeN=(30, -26), ankF=(-20, -6), kneeF=(-14, -26),
                    elN=(10, -66), haN=(-6, -54), elF=(-34, -70), haF=(-48, -60), ex='shout'),
               pose(**dict(STANCE, lean=2, bel=5, jig=-1))],
}
for i, ex in enumerate(['smirk']): pass


# ---------------- full animation set ----------------
S = STANCE
def st(**kw): d = dict(S); d.update(kw); return pose(**d)
FLEX = dict(nearFront=True, farFront=True, elN=(52, -96), haN=(46, -118), elF=(-44, -96), haF=(-38, -118), fistN='fist', fistF='fist')
POSES.update({
    'cross': [st(lean=-4, elN=(28, -76), haN=(36, -88)), st(lean=10, chest=1, ankN=(32, -6), kneeN=(30, -27), elF=(40, -90), haF=(70, -92), elN=(34, -76), haN=(40, -92), ex='shout'), st(lean=4)],
    'slap': [st(lean=-6, elN=(18, -88), haN=(-2, -100), ex='serious'), st(lean=10, elN=(56, -96), haN=(80, -100), fistN='open', ex='shout', jig=1), st(lean=4, elN=(50, -80), haN=(62, -70), fistN='open')],
    'roundhouse': [st(lean=-6, kneeN=(28, -50), ankN=(30, -30)), st(lean=-12, hipN=(14, -52), kneeN=(38, -70), ankN=(66, -84), calf=2, ex='shout', jig=2, farFront=False, elF=(-30, -80), haF=(-44, -70)), st(lean=-4, kneeN=(30, -44), ankN=(36, -24))],
    'jumpkick': [pose(lean=-6, hipN=(14, -50), kneeN=(40, -48), ankN=(68, -46), kneeF=(-10, -34), ankF=(-24, -18), liftF=4, calf=1, nearFront=True, elN=(30, -80), haN=(42, -94), elF=(-36, -82), haF=(-50, -76), ex='shout')],
    'uppercut': [st(crouch=8, elN=(32, -62), haN=(40, -52), ex='serious'), st(crouch=-4, lean=4, elN=(44, -110), haN=(48, -134), ex='shout', jig=-2), st(lean=2, elN=(46, -100), haN=(48, -120))],
    'mandarria': [st(lean=-4, crouch=-2, elN=(24, -116), haN=(10, -132), elF=(-10, -116), haF=(-2, -132), ex='serious'), st(lean=10, crouch=8, elN=(56, -84), haN=(70, -60), elF=(40, -86), haF=(60, -62), ex='shout', jig=3, bel=2)],
    'pechazo': [st(lean=12, chest=3, bel=2, elN=(10, -78), haN=(-8, -66), elF=(-38, -78), haF=(-52, -68), nearFront=False, farFront=False, ex='shout', ankN=(30, -8), ankF=(-24, -10), liftF=3),
                st(lean=14, chest=3, bel=2, elN=(8, -78), haN=(-10, -66), elF=(-38, -78), haF=(-52, -68), nearFront=False, farFront=False, ex='shout', ankN=(18, -10), ankF=(-12, -6), liftN=3)],
    'barrigazo': [pose(lean=-2, bel=10, jig=2, headDx=-5, ex='shout', ankN=(30, -10), kneeN=(26, -28), ankF=(-24, -6), kneeF=(-16, -26), liftN=4, elN=(10, -70), haN=(-6, -58), elF=(-36, -72), haF=(-50, -60)),
                  pose(lean=-2, bel=11, jig=-1, headDx=-5, ex='shout', ankN=(8, -6), kneeN=(12, -25), ankF=(-30, -10), kneeF=(-22, -28), liftF=4, elN=(10, -70), haN=(-6, -58), elF=(-36, -72), haF=(-50, -60))],
    'bellyslam': [pose(bel=8, jig=3, ex='shout', kneeN=(26, -34), ankN=(16, -20), kneeF=(-4, -34), ankF=(-18, -20), liftN=6, liftF=6, nearFront=True, farFront=True, elN=(40, -112), haN=(30, -132), elF=(-30, -112), haF=(-18, -132))],
    'batatazo': [st(lean=-10, hipN=(14, -52), kneeN=(38, -60), ankN=(66, -64), calf=3, ex='shout', farFront=False, elF=(-36, -84), haF=(-54, -78)),
                 pose(turn=1.0, lean=-8, hipN=(6, -50), kneeN=(-20, -56), ankN=(-48, -58), calf=3, ex='shout', shN=(10, -92), elN=(30, -84), haN=(46, -86), shF=(4, -92), elF=(8, -70), haF=(6, -48), nearFront=True),
                 st(lean=-10, hipN=(14, -52), kneeN=(38, -60), ankN=(66, -64), calf=3, ex='shout', farFront=False, elF=(-36, -84), haF=(-54, -78))],
    'terremoto': [pose(**FLEX, chest=1, bel=2, calf=2, ex='serious'), pose(**FLEX, chest=2, bel=4, calf=4, jig=2, crouch=3, ex='shout')],
    'nacional': [pose(**FLEX, chest=2, bel=3, calf=3, ex='serious'), pose(**FLEX, chest=3, bel=4, calf=5, jig=2, ex='shout'), st(lean=-12, hipN=(14, -52), kneeN=(38, -70), ankN=(66, -84), calf=5, ex='shout', farFront=False, elF=(-30, -80), haF=(-44, -70))],
    'volumen': [pose(**FLEX, chest=2, bel=3, calf=2, ex='serious'), pose(**FLEX, chest=4, bel=7, calf=5, jig=3, ex='shout')],
    'weapon': [st(lean=-4, elN=(22, -108), haN=(10, -122), ex='serious'), st(lean=10, elN=(56, -92), haN=(76, -80), ex='shout', jig=1), st(lean=4, elN=(48, -82), haN=(62, -78))],
    'flex': [pose(**FLEX, chest=1, bel=1, calf=1), pose(**FLEX, chest=2, bel=2, calf=3, jig=1, ex='laugh')],
    'pat': [pose(elN=(40, -70), haN=(46, -60), nearFront=True, fistN='open', ex='laugh', jig=1), pose(elN=(42, -68), haN=(50, -62), nearFront=True, fistN='open', ex='laugh', jig=-1, bel=1)],
    'scratchb': [pose(elN=(40, -64), haN=(44, -52), nearFront=True, fistN='open', ex='serious'), pose(elN=(40, -62), haN=(46, -50), nearFront=True, fistN='open', ex='serious', jig=1)],
    'belly': [pose(elN=(42, -70), haN=(48, -60), nearFront=True, fistN='open', elF=(-20, -66), haF=(-4, -58), ex='smirk')],
    'breath': [pose(chest=1, bel=1, ex='serious'), pose(chest=3, bel=4, ty=-2, ex='serious')],
    'laugh': [pose(elN=(42, -70), haN=(48, -60), nearFront=True, fistN='open', ex='laugh', jig=2), pose(elN=(42, -70), haN=(48, -60), nearFront=True, fistN='open', ex='laugh', jig=-1, ty=-1)],
    'watch': [pose(nearFront=True, elN=(44, -78), haN=(34, -96), ex='serious')],
    'yawn': [pose(nearFront=True, elN=(46, -86), haN=(34, -108), ex='yawn', chest=1)],
    'stretch': [pose(**FLEX, chest=1, bel=2, ex='yawn')],
    'salsa': [pose(ankN=(20, -6), ankF=(-8, -6), liftF=4, lean=3, nearFront=True, farFront=True, elN=(46, -80), haN=(54, -96), elF=(-36, -96), haF=(-30, -116), ex='laugh', jig=1),
              pose(ankN=(13, -6), ankF=(-14, -6), lean=0, jig=-1, ex='laugh', nearFront=True, elN=(44, -76), haN=(50, -90)),
              pose(ankN=(4, -6), liftN=4, ankF=(-24, -6), lean=-3, nearFront=True, farFront=True, elN=(52, -96), haN=(46, -116), elF=(-36, -80), haF=(-44, -94), ex='laugh', jig=1),
              pose(ankN=(13, -6), ankF=(-14, -6), lean=0, jig=-1, ex='laugh', farFront=True, elF=(-36, -80), haF=(-44, -94))],
    'victory': [pose(nearFront=True, elN=(42, -70), haN=(48, -60), fistN='open', farFront=True, elF=(-44, -96), haF=(-38, -118), ex='laugh', calf=2, jig=1),
                pose(nearFront=True, elN=(44, -68), haN=(50, -62), fistN='open', farFront=True, elF=(-44, -96), haF=(-38, -118), ex='smirk', calf=4, jig=-1)],
    'bellyhit': [pose(jig=4, bel=-2, ex='sad'), pose(jig=-2, bel=2, ex='smirk')],
    'pechazo_hold': [],
})
del POSES['pechazo_hold']
POSES['idle'] = [st(), st(ty=1, jig=1)]          # in-game idle is the fighting stance
POSES['relaxed'] = [pose(), pose(chest=1, bel=1, ty=-1)]
ATTACK_SYNC = {'punch', 'cross', 'slap', 'kick', 'roundhouse', 'jumpkick', 'uppercut', 'mandarria', 'pechazo', 'lipazo', 'barrigazo', 'bellyslam', 'batatazo', 'terremoto', 'nacional', 'volumen', 'weapon'}
FPS = {'idle': 3, 'relaxed': 2, 'walk': 9, 'run': 13, 'jump': 4, 'land': 8, 'flex': 4, 'pat': 7, 'scratchb': 8, 'belly': 2, 'breath': 2, 'laugh': 8, 'watch': 2, 'yawn': 2, 'stretch': 2, 'salsa': 5, 'victory': 4, 'bellyhit': 10, 'stance': 3, 'reference': 1, 'profile': 1}
WEAPON_ANGLE = {'weapon': [-2.3, 0.45, 0.2]}
