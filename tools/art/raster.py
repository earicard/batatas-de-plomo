"""Tiny pixel-art raster engine: shaded volumes (ellipsoids, tapered capsules) quantized to
hand-picked palette ramps with ordered dithering, plus selective outlines.

All original art for Batatas de Plomo is produced with this module (no external images)."""
import numpy as np
from PIL import Image

BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - 0.47) * 0.85


def hexrgb(h):
    h = h.lstrip('#'); h = ''.join(ch*2 for ch in h) if len(h) == 3 else h; return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


class Canvas:
    def __init__(self, w, h, light=(0.45, -0.62, 0.64)):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.uint8)
        self.a = np.zeros((h, w), bool)
        self.L = np.array(light) / np.linalg.norm(light)

    # --- helpers ---
    def _box(self, x0, y0, x1, y1):
        x0, y0 = max(0, int(np.floor(x0))), max(0, int(np.floor(y0)))
        x1, y1 = min(self.w, int(np.ceil(x1)) + 1), min(self.h, int(np.ceil(y1)) + 1)
        if x0 >= x1 or y0 >= y1: return None
        ys, xs = np.mgrid[y0:y1, x0:x1]
        return x0, y0, xs + 0.5, ys + 0.5

    def _shade(self, mask, nx, ny, nz, ramp, x0, y0, amb=0.18, gain=1.0, edge=0, flat=None, bias=0.0):
        cols = np.array([hexrgb(c) for c in ramp])
        if flat is not None:
            idx = np.full(mask.shape, flat)
        else:
            t = np.clip(nx * self.L[0] + ny * self.L[1] + nz * self.L[2], -1, 1)
            t = amb + (1 - amb) * np.clip(t * gain + bias, 0, 1)
            h, w = mask.shape
            by = BAYER[(np.arange(y0, y0 + h) % 4)[:, None], (np.arange(x0, x0 + w) % 4)[None, :]]
            idx = np.clip(np.floor(t * (len(ramp) - 1) + 0.5 + by * 0.9), 0, len(ramp) - 1).astype(int)
        if edge:
            m = mask
            inner = m.copy()
            inner[1:, :] &= m[:-1, :]; inner[:-1, :] &= m[1:, :]; inner[:, 1:] &= m[:, :-1]; inner[:, :-1] &= m[:, 1:]
            rim = m & ~inner
            idx = np.where(rim, np.minimum(idx, edge - 1), idx)
        sl = (slice(y0, y0 + mask.shape[0]), slice(x0, x0 + mask.shape[1]))
        self.rgb[sl][mask] = cols[idx[mask]]
        self.a[sl] |= mask

    # --- primitives ---
    def ell(self, cx, cy, rx, ry, ramp, rot=0.0, edge=0, clip=None, **kw):
        r = max(rx, ry) + 1
        b = self._box(cx - r, cy - r, cx + r, cy + r)
        if not b: return
        x0, y0, X, Y = b
        c, s = np.cos(rot), np.sin(rot)
        u = ((X - cx) * c + (Y - cy) * s) / rx
        v = (-(X - cx) * s + (Y - cy) * c) / ry
        d = u * u + v * v
        m = d <= 1
        if clip is not None: m &= clip(X, Y)
        if not m.any(): return
        nz = np.sqrt(np.clip(1 - d, 0, 1))
        nx, ny = u * c - v * s, u * s + v * c
        self._shade(m, nx, ny, nz, ramp, x0, y0, edge=edge, **kw)

    def cap(self, p1, p2, r1, r2, ramp, edge=0, clip=None, **kw):
        (ax, ay), (bx, by) = p1, p2
        r = max(r1, r2) + 1
        b = self._box(min(ax, bx) - r, min(ay, by) - r, max(ax, bx) + r, max(ay, by) + r)
        if not b: return
        x0, y0, X, Y = b
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / L2, 0, 1)
        px, py = ax + t * dx, ay + t * dy
        rr = r1 + (r2 - r1) * t
        ex, ey = X - px, Y - py
        d = (ex * ex + ey * ey) / (rr * rr)
        m = d <= 1
        if clip is not None: m &= clip(X, Y)
        if not m.any(): return
        nz = np.sqrt(np.clip(1 - d, 0, 1))
        self._shade(m, ex / rr, ey / rr, nz, ramp, x0, y0, edge=edge, **kw)

    def poly(self, pts, ramp, idx=None, edge=0, shade_y=None):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        b = self._box(min(xs), min(ys), max(xs), max(ys))
        if not b: return
        x0, y0, X, Y = b
        m = np.zeros(X.shape, bool); n = len(pts); j = n - 1
        for i in range(n):
            xi, yi = pts[i]; xj, yj = pts[j]
            cond = ((yi > Y) != (yj > Y)) & (X < (xj - xi) * (Y - yi) / ((yj - yi) or 1e-9) + xi)
            m ^= cond; j = i
        if not m.any(): return
        if shade_y is not None:
            nz = np.ones(X.shape); ny = -(Y - (min(ys) + max(ys)) / 2) / ((max(ys) - min(ys)) / 2 + 1e-6) * shade_y
            self._shade(m, np.zeros(X.shape), ny, nz, ramp, x0, y0, edge=edge)
        else:
            self._shade(m, None, None, None, ramp, x0, y0, edge=edge, flat=len(ramp) - 1 if idx is None else idx)

    def px(self, x, y, col, w=1, h=1):
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        if x0 < x1 and y0 < y1:
            self.rgb[y0:y1, x0:x1] = hexrgb(col); self.a[y0:y1, x0:x1] = True

    def line(self, pts, col, w=1):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(max(abs(bx - ax), abs(by - ay))) + 1
            for i in range(n + 1):
                t = i / max(1, n); self.px(ax + (bx - ax) * t - w // 2, ay + (by - ay) * t - w // 2, col, w, w)

    def outline(self, col='#1a0e14'):
        a = self.a; o = np.zeros_like(a)
        o[1:, :] |= a[:-1, :]; o[:-1, :] |= a[1:, :]; o[:, 1:] |= a[:, :-1]; o[:, :-1] |= a[:, 1:]
        o &= ~a
        self.rgb[o] = hexrgb(col); self.a |= o

    def image(self):
        arr = np.dstack([self.rgb, (self.a * 255).astype(np.uint8)])
        return Image.fromarray(arr, 'RGBA')
