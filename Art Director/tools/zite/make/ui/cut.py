"""Flat things that look cut out of night glass with a rim of light gold, like the game's boards: a shape is a mask, the rest is reckoned from how far each point lies from its edge.
Used by pointers.py, marks.py, maps.py. Everything is drawn SS times too large and made small at the end. Coordinates are those of a picture 64 wide, whatever its size."""
import numpy as np
from PIL import Image, ImageDraw
SS = 8
def C(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255
def _edt1(g):
    n = g.shape[0]; o = np.empty_like(g); j = np.arange(n, dtype=np.float32)
    for i in range(n): o[i] = (g + ((i - j) ** 2)[:, None]).min(0)
    return o
def far(m):
    """how far each point of a mask (bool) lies inside its edge, in points of the large picture; 0 outside"""
    g = np.where(m, 1e9, 0).astype(np.float32); return np.sqrt(_edt1(_edt1(g).T).T)
def gauss(a, r):
    """a field blurred by r points"""
    if r < .3: return a
    n = int(r * 3 + 2); q = np.pad(a, n, mode='edge'); h, w = q.shape; f = np.fft.rfft2(q); u = np.fft.fftfreq(h)[:, None]; v = np.fft.rfftfreq(w)[None]; return np.fft.irfft2(f * np.exp(-2 * (np.pi * r) ** 2 * (u * u + v * v)), (h, w))[n:-n, n:-n].astype(np.float32)
def signed(m): return far(m) - far(~m)
class Pen:
    """draws masks: poly, disc, ell, cap (a stick with round ends, two thicknesses), ring, over a picture `size` wide whose drawing is 64 wide"""
    def __init__(s, size, wide=64.0, ss=SS, at=(0, 0)): s.at, s.size, s.n, s.k = at, size, size * ss, size * ss / wide; s.y, s.x = np.mgrid[0:s.n, 0:s.n].astype(np.float32); s.x = (s.x + .5) / s.k - at[0]; s.y = (s.y + .5) / s.k - at[1]
    def poly(s, p): im = Image.new('L', (s.n, s.n)); ImageDraw.Draw(im).polygon([((a + s.at[0]) * s.k, (b + s.at[1]) * s.k) for a, b in p], fill=255); return np.asarray(im) > 127
    def disc(s, x, y, r): return (s.x - x) ** 2 + (s.y - y) ** 2 < r * r
    def ell(s, x, y, a, b, turn=0): t = np.radians(turn); u, v = s.x - x, s.y - y; return ((u * np.cos(t) + v * np.sin(t)) / a) ** 2 + ((-u * np.sin(t) + v * np.cos(t)) / b) ** 2 < 1
    def ring(s, x, y, r, w): return np.abs(np.hypot(s.x - x, s.y - y) - r) < w / 2
    def cap(s, a, b, ra, rb=None):
        rb = ra if rb is None else rb; ax, ay = a; dx, dy = b[0] - ax, b[1] - ay; t = np.clip(((s.x - ax) * dx + (s.y - ay) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1); return np.hypot(s.x - ax - t * dx, s.y - ay - t * dy) < ra + (rb - ra) * t
    def round(s, x0, y0, x1, y1, r): u = np.maximum(np.maximum(x0 + r - s.x, s.x - x1 + r), 0); v = np.maximum(np.maximum(y0 + r - s.y, s.y - y1 + r), 0); return (np.hypot(u, v) < r) & (s.x > x0) & (s.x < x1) & (s.y > y0) & (s.y < y1)
    def soft(s, m, r):
        """a mask with its corners rounded by r"""
        return gauss(m.astype(np.float32), r * s.k) > .5
class Sheet:
    """the picture as it grows: colour and cover, both large"""
    def __init__(s, pen): s.p = pen; s.c = np.zeros((pen.n, pen.n, 3), np.float32); s.a = np.zeros((pen.n, pen.n), np.float32)
    def lay(s, col, a):
        """col over it, a how much (0 to 1)"""
        a = np.clip(a, 0, 1).astype(np.float32); col = np.broadcast_to(np.asarray(col, np.float32), s.c.shape); o = a + s.a * (1 - a); s.c = (col * a[..., None] + s.c * (s.a * (1 - a))[..., None]) / np.maximum(o, 1e-6)[..., None]; s.a = o; return s
    def blur(s, m, r): return np.clip(gauss(np.clip(m, 0, 1).astype(np.float32), r * s.p.k), 0, 1)
    def shade(s, m, dx=1.2, dy=1.8, r=1.6, a=.6, col='#07081f'): return s.lay(C(col), np.roll(s.blur(m, r), (int(dy * s.p.k), int(dx * s.p.k)), (0, 1)) * a)
    def glow(s, m, col, r=3.0, a=.8): b = s.blur(m, r); return s.lay(C(col), np.clip(b * 1.6, 0, 1) * a)
    def cut(s, m, body=('#4650c8', '#14163f'), rim=('#fffbe6', '#eeb04a'), line='#090a22', out=1.1, wide=2.2, inner=.7, bevel=5.0, facet=None, gloss=.35):
        """the piece itself: a dark line round it, the light rim, a thin dark line, the body, lit from the upper left. facet: a field from 0 (lit) to 1 (in shade) for bodies with planes"""
        p = s.p; d = signed(m) / p.k; aa = lambda v: np.clip(v * p.k / 2 + .5, 0, 1)
        gy, gx = np.gradient(gauss(d, .5 * p.k)); l = np.hypot(gx, gy) + 1e-6; lit = (gx + gy) / l * .7071      # 1 where the edge looks to the light
        s.lay(C(line), aa(d + out)); t = np.clip(.5 - lit * .62, 0, 1)[..., None]; s.lay(C(rim[0]) * (1 - t) + C(rim[1]) * t, aa(d)); s.lay(C(line), aa(d - wide))
        t = np.clip((p.x + p.y) / 92 - .12, 0, 1) if facet is None else np.clip(facet, 0, 1); b = C(body[0]) * (1 - t[..., None]) + C(body[1]) * t[..., None]; e = np.clip(1 - (d - wide - inner) / bevel, 0, 1) ** 1.6; b = b + (e * lit * gloss)[..., None] * np.array([.9, .95, 1.2]); s.lay(np.clip(b, 0, 1), aa(d - wide - inner)); return d
    def chisel(s, m, cols=('#fffad2', '#ffcf3a', '#d9780f'), line='#120a2c', out=4.0, rim=None, deep=99.0, flat=0.0):
        """cut like a letter in gold: two slopes that meet in a ridge along its middle. cols: lit, level, in shade; out: the dark edge outside it; rim: (colour, how wide) a second, light line outside that; flat: how much of the top is level"""
        p = s.p; d = signed(m) / p.k; aa = lambda v: np.clip(v * p.k / 2 + .5, 0, 1); gy, gx = np.gradient(gauss(d, .35 * p.k)); l = np.hypot(gx, gy) + 1e-6; lit = (gx * .55 + gy * .83) / l; q = np.clip(l * p.k * 1.4, 0, 1)
        if rim: s.lay(C(rim[0]), aa(d + out + rim[1]))
        s.lay(C(line), aa(d + out)); up = np.clip(lit, 0, 1)[..., None]; dn = np.clip(-lit, 0, 1)[..., None]; b = C(cols[1]) * (1 - up - dn) + C(cols[0]) * up + C(cols[2]) * dn
        if flat: t = np.clip((d - d.max() * (1 - flat)) * 3, 0, 1)[..., None]; b = b * (1 - t) + C(cols[1]) * t
        e = np.clip(1 - np.abs(d - .9) / .7, 0, 1)[..., None] * np.clip(lit, 0, 1)[..., None]; b = b * (1 - e * .7) + e * .7; s.lay(np.clip(b, 0, 1), aa(d)); return d
    def spark(s, x, y, r, col='#ffffff', a=1.0):
        """a star of four thin rays"""
        u, v = np.abs(s.p.x - x), np.abs(s.p.y - y); f = np.clip(1 - np.sqrt(u / r) - np.sqrt(v / r), 0, 1); return s.lay(C(col), np.clip(f * 5, 0, 1) * a)
    def small(s, size=None):
        n = size or s.p.size; k = s.p.n // n; a = s.a.reshape(n, k, n, k).mean((1, 3)); c = (s.c * s.a[..., None]).reshape(n, k, n, k, 3).mean((1, 3)) / np.maximum(a, 1e-6)[..., None]
        return Image.fromarray((np.dstack([np.clip(c, 0, 1), a]) * 255 + .5).astype(np.uint8), 'RGBA')
