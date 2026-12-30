"""The icons' painter: plain Python with numpy and PIL. A picture is light: 512 x 512, linear, may be brighter than white; done() turns it into a painting of 128.
    p = P('#1a0a2e', '#7a2fd0')          a dark ground, a glow of light behind (more: at=, r=, kind=)
    p.obj('sword', x=0, y=0, size=1.0, rot=0, key='#fff2dc', rl='#ff9a4a', rr='#6aa8ff')       a thing photographed by studio.py; each of its lights gets a colour here
    p.glow(x, y, r, col, k)  p.rays(...)  p.fire(mask, ...)  p.bolt(points)  p.slash(...)  p.shape(mask, ...)  p.sparks(...)  p.smoke(...)  p.ring(...)  p.shards(...)
    im = p.done()                         a PIL picture, 128 x 128
Places: x to the right, y up, the square goes from -1 to 1. Angles in degrees against the clock, 0 to the right."""
import math, os, functools
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..')); OBJ = os.path.join(ROOT, 'work', 'icons', 'obj'); OUT = os.path.join(ROOT, 'out', 'game', 'ui', 'icons'); WORK = os.path.join(ROOT, 'work', 'icons')
N = 512; F = np.float32
_a = (np.arange(N, dtype=F) + .5) / N * 2 - 1; X, Y = np.meshgrid(_a, -_a); RR = np.hypot(X, Y)
def lin(c): c = np.asarray(c, F); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
@functools.lru_cache(None)
def _hex(h): h = h.lstrip('#'); return tuple(lin([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]).tolist())
NAMES = dict(red='#ff3a2a', blood='#c8102a', deepred='#5a0616', orange='#ff8a1e', amber='#ffb42e', gold='#ffd35a', yellow='#ffe85a', white='#ffffff', cream='#fff0cc', steel='#a8c4ee', sky='#58b8ff', blue='#2f6bff', cyan='#5ff0ff', ice='#c4f6ff', teal='#1fd6b8', green='#4fe05a', lime='#b8f03a', violet='#9a4cff', pink='#ff62c8', magenta='#ff3ad0', indigo='#3a2cc8', navy='#0c1440', night='#0a0820', ember='#ff5a12', lilac='#cfa8ff', turquoise='#26e0d8', volt='#ffe98a')
def C(c):
    """a colour: a name, '#rrggbb', or (colour, how strong)"""
    if isinstance(c, tuple) and len(c) == 2: return C(c[0]) * c[1]
    return np.array(_hex(NAMES.get(c, c)), F) if isinstance(c, str) else np.asarray(c, F)
def mix(a, b, t): return C(a) * (1 - t) + C(b) * t
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def rng(s): return np.random.RandomState(s)
def ramp(v, stops):
    """a field of numbers as colours: stops [(value, colour) ...]"""
    z = [q for q, _ in stops]; c = np.array([C(k) for _, k in stops]); v = np.asarray(v); return np.stack([np.interp(v, z, c[:, i]) for i in range(3)], -1).astype(F)
FIRE = [(0, (0, 0, 0)), (.12, '#3a0410'), (.30, '#b81408'), (.48, '#ff4a08'), (.66, '#ff9a14'), (.82, ('#ffd848', 1.5)), (1.0, ('#fff6c8', 2.6))]
FROST = [(0, (0, 0, 0)), (.15, '#04123a'), (.35, '#0f4ac0'), (.55, '#2fa8ff'), (.75, ('#8cecff', 1.2)), (1, ('#ffffff', 2.2))]
ARCANE = [(0, (0, 0, 0)), (.15, '#1a0440'), (.35, '#5a14c0'), (.55, '#b03cff'), (.75, ('#ff8cf0', 1.2)), (1, ('#ffffff', 2.2))]
STORM = [(0, (0, 0, 0)), (.15, '#14083a'), (.35, '#4a22c8'), (.55, '#8a6cff'), (.75, ('#fff08a', 1.3)), (1, ('#ffffff', 2.4))]
NATURE = [(0, (0, 0, 0)), (.15, '#04240c'), (.35, '#0c7a24'), (.55, '#3ad83a'), (.75, ('#c8ff6a', 1.2)), (1, ('#ffffe0', 2.2))]
SHADOW = [(0, (0, 0, 0)), (.15, '#0a0428'), (.35, '#2c1284'), (.55, '#6a34e0'), (.75, ('#b48cff', 1.1)), (1, ('#f0e0ff', 2.0))]
HOLY = [(0, (0, 0, 0)), (.15, '#3a1a04'), (.35, '#b8640a'), (.55, '#ffb42a'), (.75, ('#ffe88a', 1.3)), (1, ('#fffff0', 2.5))]
BLOOD = [(0, (0, 0, 0)), (.15, '#20020a'), (.35, '#7a0414'), (.55, '#d8142a'), (.78, ('#ff5a4a', 1.2)), (1, ('#ffe0c8', 2.0))]
# ================================================================ fields
def blur(a, s):
    """soft by s (part of the half picture), a [N, N] or [N, N, 3]"""
    px = s * N / 2
    if px < .3: return a
    if a.ndim == 3: return np.stack([blur(a[..., i], s) for i in range(a.shape[2])], -1)
    q = min(int(px * 3) + 1, N // 2); m = N + 2 * q; b = np.pad(a.astype(F), q, mode='edge'); f = np.fft.rfftfreq(m); g = np.fft.fftfreq(m); G = np.exp(-2 * (math.pi * px) ** 2 * f ** 2)[None] * np.exp(-2 * (math.pi * px) ** 2 * g ** 2)[:, None]
    return np.fft.irfft2(np.fft.rfft2(b) * G, s=(m, m))[q:-q, q:-q].astype(F)
def samp(a, x, y):
    """a field taken at other places (x, y in -1..1); outside: the edge"""
    u = np.clip((x + 1) * N / 2 - .5, 0, N - 1.001); v = np.clip((1 - y) * N / 2 - .5, 0, N - 1.001); i, j = u.astype(np.int32), v.astype(np.int32); fu, fv = (u - i).astype(F), (v - j).astype(F)
    if a.ndim == 3: fu, fv = fu[..., None], fv[..., None]
    return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv
_G = rng(11).rand(256, 256).astype(F)
def noise(x, y, seed=0):
    """soft noise 0..1"""
    x = np.asarray(x, F) + seed * 13.37; y = np.asarray(y, F) + seed * 7.77; i, j = np.floor(x).astype(np.int32), np.floor(y).astype(np.int32); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); i0, i1, j0, j1 = i & 255, (i + 1) & 255, j & 255, (j + 1) & 255
    return (_G[j0, i0] * (1 - u) + _G[j0, i1] * u) * (1 - v) + (_G[j1, i0] * (1 - u) + _G[j1, i1] * u) * v
def fbm(x, y, seed=0, o=4):
    s, a, t = 0, 1.0, 0
    for k in range(o): s = s + a * noise(x * 2 ** k, y * 2 ** k, seed + k * 5); t += a; a *= .5
    return s / t
def ridge(x, y, seed=0, o=3):
    s, a, t = 0, 1.0, 0
    for k in range(o): s = s + a * (1 - np.abs(2 * noise(x * 2 ** k, y * 2 ** k, seed + k * 5) - 1)); t += a; a *= .5
    return s / t
def turned(x, y, a, cx=0, cy=0): t = math.radians(a); x, y = x - cx, y - cy; return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
def disc(x, y, r, soft=.012): return ss(soft, -soft, np.hypot(X - x, Y - y) - r)
def poly(P, soft=0.0):
    """a filled outline, points (x, y); a list of outlines fills them all"""
    k = 3; im = Image.new('L', (N * k, N * k)); d = ImageDraw.Draw(im); L = P if isinstance(P[0][0], (list, tuple, np.ndarray)) else [P]
    for q in L: d.polygon([((x + 1) * N * k / 2, (1 - y) * N * k / 2) for x, y in q], fill=255)
    a = np.asarray(im.resize((N, N), Image.BOX), F) / 255; return blur(a, soft) if soft else a
def smooth(P, n=8, closed=False):
    """a soft line through points"""
    P = np.asarray(P, float); m = len(P); o = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed: o.append(P[-1])
    return np.array(o)
def stroke(P, w):
    """how deep each place lies in a line through P that is w wide (a number or one for each point; from its middle): over nought inside; and how far along (0..1)"""
    P = np.asarray(P, F); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)); best = np.full((N, N), -9, F); T = np.zeros((N, N), F); L = np.concatenate([[0], np.cumsum(np.hypot(*(P[1:] - P[:-1]).T))]); L = L / max(L[-1], 1e-6)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; r = max(w[i], w[i + 1]) + .30; x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1])); c0, c1 = max(0, int((x0 - r + 1) * N / 2)), min(N, int((x1 + r + 1) * N / 2) + 2); r0, r1 = max(0, int((1 - y1 - r) * N / 2)), min(N, int((1 - y0 + r) * N / 2) + 2)
        if c1 <= c0 or r1 <= r0: continue
        x, y = X[r0:r1, c0:c1] - a[0], Y[r0:r1, c0:c1] - a[1]; d = b - a; t = np.clip((x * d[0] + y * d[1]) / (d @ d + 1e-9), 0, 1); q = w[i] + (w[i + 1] - w[i]) * t - np.hypot(x - d[0] * t, y - d[1] * t); B = best[r0:r1, c0:c1]; m = q > B; B[m] = q[m]; T[r0:r1, c0:c1][m] = (L[i] + (L[i + 1] - L[i]) * t)[m]
    return best, T
def cover(d, soft=.008): return ss(-soft, soft, d)
def dist(m):
    """how far each place inside a shape lies from its edge (jump flooding)"""
    h = N // 2; a = m.reshape(h, 2, h, 2).mean((1, 3)) < .5; I, J = np.meshgrid(np.arange(h), np.arange(h), indexing='ij'); big = 10 ** 6; si, sj = np.where(a, I, big), np.where(a, J, big); bd = np.where(a, 0, 4 * 10 ** 12).astype(np.int64); s = h // 2
    while s:
        for di in (-s, 0, s):
            for dj in (-s, 0, s):
                if di == dj == 0: continue
                i, j = np.clip(I + di, 0, h - 1), np.clip(J + dj, 0, h - 1); a_, b_ = si[i, j], sj[i, j]; d = (a_ - I).astype(np.int64) ** 2 + (b_ - J).astype(np.int64) ** 2; q = d < bd; bd = np.where(q, d, bd); si = np.where(q, a_, si); sj = np.where(q, b_, sj)
        s //= 2
    d = np.sqrt(np.minimum(bd, h * h * 4)).astype(F) / h * 2; return np.asarray(Image.fromarray(d).resize((N, N), Image.BILINEAR), F)
def normal(h, k=1.0):
    gy, gx = np.gradient(h, 2 / N); nx, ny, nz = -gx * k, gy * k, np.ones_like(h); l = np.sqrt(nx * nx + ny * ny + 1); return nx / l, ny / l, nz / l
def arc(cx, cy, r, a0, a1, n=40, ry=None, tilt=0):
    """points along an arc; ry: an ellipse, tilt: turned"""
    t = np.radians(np.linspace(a0, a1, n)); x, y = np.cos(t) * r, np.sin(t) * (r if ry is None else ry); q = math.radians(tilt); return list(zip((cx + x * math.cos(q) - y * math.sin(q)).tolist(), (cy + x * math.sin(q) + y * math.cos(q)).tolist()))
def star(n, r, r2, x=0, y=0, a=90): return [(x + (r if i % 2 == 0 else r2) * math.cos(math.radians(a + 180 * i / n)), y + (r if i % 2 == 0 else r2) * math.sin(math.radians(a + 180 * i / n))) for i in range(2 * n)]
def place(P, x=0, y=0, s=1.0, rot=0, flip=False):
    """an outline set somewhere else"""
    P = np.asarray(P, float) * [(-1 if flip else 1), 1]; t = math.radians(rot); return np.stack([x + s * (P[:, 0] * math.cos(t) - P[:, 1] * math.sin(t)), y + s * (P[:, 0] * math.sin(t) + P[:, 1] * math.cos(t))], 1)
HEART = [(0, .52), (.13, .74), (.36, .86), (.62, .80), (.80, .58), (.80, .28), (.64, -.02), (.36, -.40), (.0, -.84)]; HEART = HEART + [(-x, y) for x, y in HEART[-2:0:-1]]
DROP = [(0, .95), (.10, .62), (.30, .22), (.50, -.10), (.58, -.42), (.46, -.74), (.20, -.92), (0, -.95)]; DROP = DROP + [(-x, y) for x, y in DROP[-2:0:-1]]
@functools.lru_cache(64)
def _obj(name): f = os.path.join(OBJ, name + '.npz'); z = np.load(f); return {k: z[k].astype(F) for k in z.files}
# ================================================================ the picture
class P:
    def __init__(p, deep='#120a26', light='#5a2a9a', at=(0, .05), r=1.05, k=1.0, cloud=.55, seed=1, dark=None):
        """deep: the colour of the corners, light: the glow behind; cloud: how much painted mist lies in it"""
        d = np.hypot(X - at[0], Y - at[1]) / r; n = fbm(X * 1.7 + 5, Y * 1.7, seed, 4); n2 = fbm(X * 3.1 + n * 2.2, Y * 3.1 + n * 1.4, seed + 3, 4); g = np.exp(-(d * (1 + (n - .5) * cloud * 1.2)) ** 2 * 1.9) * (1 + (n2 - .5) * 2.0 * cloud)
        p.i = C(deep) * (.45 + .75 * n2[..., None]) + C(light) * np.clip(g, 0, None)[..., None] * k; p.seed = seed; p.m = np.zeros((N, N), F)
    # ---- laying on
    def add(p, m, col, k=1.0): p.i = p.i + (m[..., None] * C(col) * k if m.ndim == 2 else m * k); return p
    def over(p, m, col, k=1.0): m = np.clip(m * k, 0, 1)[..., None]; p.i = p.i * (1 - m) + (C(col) if not (isinstance(col, np.ndarray) and col.ndim == 3) else col) * m; return p
    def dark(p, m, k=1.0, tint='#0a0418'):
        """shade: what lies beneath sinks away"""
        m = np.clip(m * k, 0, 1)[..., None]; p.i = p.i * (1 - m) + C(tint) * m * .5; return p
    def glow(p, x=0, y=0, r=.5, col='white', k=1.0, pow_=2.0, sx=1.0, sy=1.0): d = np.hypot((X - x) / sx, (Y - y) / sy) / r; return p.add(np.exp(-(d ** pow_) * 2.2), col, k)
    def halo(p, x, y, r, col, k=1.0): d = np.hypot(X - x, Y - y); return p.add(1 / (1 + (d / r) ** 2 * 6) * ss(2.2, 0, d), col, k)
    def flare(p, x, y, r, col='white', k=1.0, n=4, a=0, thin=.05, core=True):
        """a star of light: long thin beams"""
        dx, dy = X - x, Y - y; o = np.zeros((N, N), F)
        for i in range(n):
            t = math.radians(a + 180 * i / n); u, v = np.abs(dx * math.cos(t) + dy * math.sin(t)), np.abs(-dx * math.sin(t) + dy * math.cos(t)); L = r * (1 if i % 2 == 0 else .6); o = np.maximum(o, np.clip(1 - u / L, 0, 1) ** 2 * np.exp(-(v / (thin * r * (1.05 - np.clip(u / L, 0, 1)) + 1e-4)) ** 2))
        p.add(o, col, k * 2.2)
        if core: p.glow(x, y, r * .28, 'white', k * 1.6); p.glow(x, y, r * .75, col, k * .7)
        return p
    def rays(p, x=0, y=0, n=14, col='gold', k=.6, r0=.0, r1=1.5, seed=3, a0=0, a1=360, soft=.35):
        """beams of light from a point"""
        d = np.hypot(X - x, Y - y); a = np.degrees(np.arctan2(Y - y, X - x)) % 360; g = rng(seed); o = np.zeros((N, N), F)
        for i in range(n):
            c = a0 + (a1 - a0) * (i + g.uniform(.15, .85)) / n; w = (a1 - a0) / n * g.uniform(.16, .46); q = np.abs((a - c + 180) % 360 - 180); o = np.maximum(o, np.exp(-(q / w) ** 2 * (1 / soft) * .5) * g.uniform(.4, 1) * ss(r1 * g.uniform(.7, 1.15), r0, d))
        return p.add(o * ss(r0 * .5, r0 + .12, d), col, k)
    def sparks(p, n=40, col='amber', k=1.6, x=0, y=0, r=1.2, size=(.006, .022), seed=5, vel=None, from_=.0, tail=.0):
        """bright grains; vel (dx, dy) or 'out': each drawn out that way by `tail`"""
        g = rng(seed)
        for _ in range(n):
            t = g.uniform(0, TAU); d = from_ + (r - from_) * g.uniform(0, 1) ** .6; a, b = x + math.cos(t) * d, y + math.sin(t) * d; s = g.uniform(*size) * (1.3 if g.rand() < .12 else 1)
            if abs(a) > 1.05 or abs(b) > 1.05: continue
            c0, c1, r0, r1 = _win(a, b, s * 5 + tail)
            if c1 <= c0 or r1 <= r0: continue
            x_, y_ = X[r0:r1, c0:c1] - a, Y[r0:r1, c0:c1] - b
            if vel is not None and tail: v = np.array([math.cos(t), math.sin(t)]) if isinstance(vel, str) else np.array(vel, float) / (math.hypot(*vel) + 1e-9); L = tail * g.uniform(.4, 1.2); u = np.clip(x_ * v[0] + y_ * v[1], -L, 0); e = np.hypot(x_ - v[0] * u, y_ - v[1] * u) / (s * (1 + u / L * .85)); f = np.exp(-e * e * 1.2) + .16 * np.exp(-e * .8)
            else: e = np.hypot(x_, y_) / s; f = np.exp(-e * e * 1.2) + .16 * np.exp(-e * .9)
            p.i[r0:r1, c0:c1] += (f * k * g.uniform(.5, 1.6))[..., None] * mix(col, 'white', g.uniform(0, .5))
        return p
    def smoke(p, m, col='#3a2a5a', k=.7, f=2.4, seed=9, lit=None, up=.0):
        """mist or smoke where m is; lit: a colour on its upper left"""
        w = fbm(X * f * .7, Y * f * .7 - up, seed, 3); n = fbm(X * f + w * 2.4, Y * f + w * 1.7 - up, seed + 2, 5); a = np.clip(m * ss(.30, .68, n * .75 + m * .25), 0, 1); p.over(a, col, k)
        if lit is not None: nx, ny, _ = normal(blur(n, .012), .5); p.add(a * np.clip(-nx * .6 + ny * .8, 0, 1) ** 1.5, lit, k * 1.4)
        return p
    # ---- fire and what is like it
    def fire(p, m, up=90, long=.5, f=3.2, ramp_=FIRE, k=1.0, seed=2, steps=22, wild=1.0, core=.5, cover_=.85, thin=1.0):
        """flames that lick off a shape m (0..1) the way `up` (degrees); long: how far; f: how fine the tongues; core: how white it is within"""
        t = math.radians(up); dx, dy = math.cos(t), math.sin(t); u = X * -dy + Y * dx; v = X * dx + Y * dy; w = fbm(X * 1.6, Y * 1.6, seed + 4, 2); n = noise(u * f + w * 1.2 * wild, v * f * .22 + 3, seed); n2 = noise(u * f * 2.4 + w * 1.5, v * f * .40, seed + 7); L = long * (.16 + 1.05 * ss(.22, .80, n) + .55 * ss(.35, .85, n2)) * .75; ms = blur(m, .012); q0 = (np.sin(v * f * 2.4 + w * 8 + seed) * .06 + (fbm(X * f * .8, Y * f * .8, seed + 21, 2) - .5) * .22) * wild; h = m * 1.0
        for i in range(1, steps + 1):
            s = i / steps; q = q0 * s * 1.5; h = np.maximum(h, samp(ms, X - dx * L * s - dy * q, Y - dy * L * s + dx * q) * (1 - s ** (1.25 / thin)))
        n3 = fbm(u * f * 1.8 + w * 2.4, v * f * .75, seed + 9, 4); n4 = ridge(u * f * 1.1 + w * 1.6, v * f * .5, seed + 31, 3); h = blur(np.clip(h ** 1.1 * (.40 + core * .42 + .62 * (n3 - .35) + .42 * (n4 - .55)), 0, 1.12), .005); p.heat(h, ramp_, k, cover_); return p
    def heat(p, h, ramp_=FIRE, k=1.0, cover_=.85):
        """a field of heat 0..1 as colours, laid over"""
        a = np.clip(ss(.04, .42, h) * cover_, 0, 1)[..., None]; p.i = p.i * (1 - a) + ramp(h, ramp_) * k; return p
    def flame(p, x=0, y=-.6, w=.4, h=1.3, ramp_=FIRE, lean=0, seed=1, k=1.0, f=3.2, hollow=0.0, wild=1.0, cover_=.9):
        """one great flame standing at x, y"""
        a, b = turned(X, Y, lean, x, y); t = np.clip(b / h, -.4, 1.2); wob = np.sin(b * 5.2 / h + seed * 1.7) * .10 * w * np.clip(t, 0, 1) * 2.2 * wild + (fbm(a * 2.2 + 3, b * 2.2 - seed, seed, 3) - .5) * w * 1.1 * np.clip(t + .1, 0, 1) * wild; prof = w * np.where(t < .22, np.sqrt(np.clip(1 - ((.22 - t) / .34) ** 2, 0, 1)), np.clip(1 - (t - .22) / .80, 0, 1) ** .80); d = 1 - np.abs(a + wob) / (prof + 1e-3); n = fbm(a * f * 1.3, b * f * .55 - 2, seed + 5, 4); tong = noise(a * f * 2.2 / max(w, .2) * .4 + 9, b * 1.6, seed + 6); q = np.clip(d, 0, 1) ** .72 * (1.06 - .55 * np.clip(t, 0, 1)) * (.62 + .72 * n) - np.clip(t - .35, 0, 1) * tong * .75
        if hollow: q = q - hollow * np.exp(-((a / (w * .4)) ** 2 + ((t - .12) / .2) ** 2))
        return p.heat(blur(np.clip(q, 0, 1.1), .006), ramp_, k, cover_)
    # ---- lightning
    def bolt(p, P_, w=.022, col='#a98cff', core='white', k=1.0, rough=.16, seed=1, branch=4, glow=.09, taper=True, fork=.5):
        """a bolt of lightning through points; branch: how many side arms"""
        g = rng(seed); lines = []
        def jag(a, b, r, lv):
            if lv == 0 or np.hypot(*(b - a)) < .05: return [a, b]
            m = (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]) * g.uniform(-r, r); q = jag(a, m, r * .95, lv - 1); return q[:-1] + jag(m, b, r * .95, lv - 1)
        P_ = np.asarray(P_, float); L = []
        for a, b in zip(P_[:-1], P_[1:]): q = jag(a, b, rough * 1.35, 4); L += q[:-1] if len(L) == 0 or True else q
        L.append(P_[-1]); L = np.array(L); lines.append((L, [w, w * .85, w * (.25 if taper else .8)]))
        for _ in range(branch):
            i = g.randint(int(len(L) * .12), max(int(len(L) * .85), 2)); d = L[min(i + 3, len(L) - 1)] - L[max(i - 1, 0)]; d = d / (np.hypot(*d) + 1e-6); a = g.choice([-1, 1]) * g.uniform(.45, 1.05); e = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]) * g.uniform(.5, 1.1) * fork; q = np.array(jag(L[i], L[i] + e, rough * 1.5, 3)); lines.append((q, [w * .55, w * .10]))
            if g.rand() < .5: j = len(q) // 2; e2 = np.array([e[0] * math.cos(-a) - e[1] * math.sin(-a), e[0] * math.sin(-a) + e[1] * math.cos(-a)]) * .5; lines.append((np.array(jag(q[j], q[j] + e2, rough * 1.5, 2)), [w * .32, w * .06]))
        m = np.zeros((N, N), F); far = np.zeros((N, N), F)
        for q, r in lines: d, _ = stroke(q, r); m = np.maximum(m, cover(d, .006)); far = np.maximum(far, np.exp(np.minimum(d, 0) / (glow * .30)) * (r[0] / w) ** .5)
        p.add(blur(m, glow * 1.5), col, k * 2.4); p.add(far, col, k * .85); p.over(m, mix(core, col, .06) * 2.2 * k, 1.0); p.m = m; return p
    # ---- blows
    def slash(p, cx, cy, r, a0, a1, w=.22, col='#ff5a2a', core='#fff4d8', k=1.0, ry=None, tilt=0, seed=1, hot=1.0, inner=True, streak=.7, tail=1.0):
        """a blow's arc: thin ends, a hot outer edge, streaks trailing within; it goes from a0 (thin tail) to a1 (the blade)"""
        t = math.radians(tilt); x, y = X - cx, Y - cy; x, y = x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t); y = y * (r / (ry or r)); d = np.hypot(x, y); a = np.degrees(np.arctan2(y, x)); s = 1 if a1 > a0 else -1; u = ((a - a0) * s) % 360 / abs(a1 - a0); on = u <= 1; u = np.clip(u, 0, 1); W = w * np.clip(np.sin(np.pi * u ** (1.0 + .7 * tail)), 0, 1) ** .72 + 1e-3; v = (r - d) / W if inner else (d - r) / W
        n = noise(v * 7 + 3, u * 3.0, seed) * .6 + noise(v * 17, u * 5, seed + 2) * .4; body = np.where((v > 0) & (v < 1), (1 - v) ** 1.25, 0) * (1 - streak + streak * 1.5 * n); edge = np.exp(-((v - .06) * W / .013) ** 2) * ss(0, .25, u) * ss(1, .93, u) + np.exp(-(np.clip(-v, 0, None) * W / .010) ** 2) * (v < 0) * .0; soft = np.where(v < 0, np.exp(v * W / .035), 1) * np.clip(1 - v, 0, 1) * ss(0, .3, u) * ss(1, .9, u); body, edge, soft = body * on, edge * on, soft * on
        a_ = np.clip(body * 1.25 + edge, 0, 1); p.over(blur(a_, .003), C(col) * .55, .62); p.add(blur(soft, .02), col, .50 * k); p.add(body, col, 1.7 * k); p.add(body ** 2.2, core, 1.0 * k * hot); p.add(edge, core, 2.4 * k * hot); p.add(blur(edge, .03), col, 1.6 * k); return p
    def cut(p, a, b, w=.06, col='#ff2a2a', core='#fff0d8', k=1.0, bend=.0, dark=None, glow=.10):
        """a straight cut from a to b, thin at both ends"""
        a, b = np.array(a, float), np.array(b, float); m = (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]) * bend; q = smooth([a, m, b], 12); d, t = stroke(q, w * np.clip(np.sin(np.linspace(0, np.pi, len(q))), 0, 1) ** .8 + .001); e = cover(d, .006)
        if dark is not None: d2, _ = stroke(q + [.0, -.0], w * 1.7 * np.clip(np.sin(np.linspace(0, np.pi, len(q))), 0, 1) ** .8); p.over(cover(d2, .02), dark, .9)
        p.add(np.exp(np.minimum(d, 0) / (glow * .4)) * (d < 0), col, .9 * k); p.over(e, C(col) * 1.5 * k); p.add(cover(d - w * .42, .012), core, 2.2 * k); return p
    def ring(p, x=0, y=0, r=.7, w=.03, col='gold', k=1.0, ry=None, tilt=0, glow=.08, core='white', a0=None, a1=None, broken=0.0, seed=2):
        """a ring of light; ry: lying down"""
        t = math.radians(tilt); u, v = X - x, Y - y; u, v = u * math.cos(t) + v * math.sin(t), -u * math.sin(t) + v * math.cos(t); s = r / (ry or r); q = np.hypot(u, v * s); g = np.hypot(u, v * s * s) / (q + 1e-6); d = np.abs(q - r) / np.maximum(g, .3); a = np.degrees(np.arctan2(v * s, u)) % 360; f = np.ones((N, N), F)
        if a0 is not None: z = (a - a0) % 360; L = (a1 - a0) % 360 or 360; f = ss(0, 12, z) * ss(L, L - 12, z)
        if broken: f = f * ss(broken - .1, broken + .1, noise(a / 14, q * 2, seed))
        p.add(np.exp(-(d / glow) ** 1.1) * f, col, .8 * k); p.add(cover(w * .5 - d, .006) * f, mix(core, col, .35), 1.6 * k); return p
    # ---- shapes with a painter's light on them
    def shape(p, m, col, lit='white', shade=None, bevel=.10, relief=1.3, k=1.0, gloss=.5, rim=None, light=(-.55, .65), seed=3, tex=.18, inner=None, shadow=.55, flat_=False, top=None, bump=None):
        """a shape m as a soft relief: bevel: how broad its edge rounds; col, shade (below), top (above): its colours; gloss: a clear light; rim: a colour along the edge away from the light; inner: a glow within; bump: a field that stands out of it"""
        m = np.clip(m, 0, 1); d = dist(m); e = np.clip(d / bevel, 0, 1); h = np.sqrt(np.clip(1 - (1 - e) ** 2, 0, 1)) * bevel * relief; h = blur(h, .008 + bevel * .12)
        if bump is not None: h = h + bump
        n = fbm(X * 5, Y * 5, seed, 4); h = h + (n - .5) * tex * .08; nx, ny, nz = normal(h, 1.0); l = np.array([light[0], light[1], .62]); l = l / np.linalg.norm(l); t = np.clip(nx * l[0] + ny * l[1] + nz * l[2], 0, 1); c = C(col); sh = C(shade) if shade is not None else c * np.array([.30, .22, .42], F)
        g = np.clip((Y + 1) / 2, 0, 1)[..., None]; base = c if top is None else c * (1 - g) + C(top) * g; o = sh + (base - sh) * (ss(.10, .85, t) * (1 + (n - .5) * tex * 2))[..., None]
        if gloss: hx, hy, hz = l[0], l[1], l[2] + 1; q = np.sqrt(hx * hx + hy * hy + hz * hz); s = np.clip((nx * hx + ny * hy + nz * hz) / q, 0, 1); o = o + C(lit) * (s ** 38 * 1.6 * gloss + ss(.80, 1.0, t) * .22 * gloss)[..., None]
        if rim is not None: o = o + C(rim) * (np.clip(-(nx * .75 - ny * .0) * light[0] / abs(light[0]) * 1.0 - ny * .55, 0, 1) ** 1.6 * 2.2)[..., None]
        if inner is not None: o = o + C(inner) * (ss(0, bevel * 1.6, d) ** 1.5 * (.5 + n))[..., None]
        if shadow: q = blur(m, .05); p.dark(samp(q, X - .035, Y + .05), shadow)
        p.over(m, o * k); p.m = m; p.d = d; return p
    def obj(p, name, x=0, y=0, size=1.0, rot=0, key=('#fff0dc', .72), rl=('#ffb26a', 1.0), rr=('#8ab4ff', 1.0), amb=('#b0a8ff', .60), low=('#7a4cff', .25), glow=1.0, flip=False, shadow=.7, tint=None, mono=0.0, cap=None, line=.35, aura=None, dim=1.0, sat=1.0, fade=None, alpha=1.0, squash=1.0, turnlights=True):
        """a thing photographed by studio.py. size 1: fills the square; rot against the clock; key amb rl rr low: the colour (and strength) of each light; glow: what shines by itself (a colour may be given); aura: light round its outline (colour, strength, how far); line: a dark soft outline; mono: 1 takes its own colours away first; cap: no light on it stronger than this (mirrors); tint: multiplies its own colours; dim: all of it; fade (x0, y0, x1, y1): vanishes from the first point to the second"""
        o = _obj(name); t = math.radians(-rot); u, v = (X - x) / size, (Y - y) / size / squash; u, v = u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t); u = -u if flip else u; ins = ((np.abs(u) < 1) & (np.abs(v) < 1)); a = samp(o['a'], u, v) * ins; c = np.zeros((N, N, 3), F)
        if flip: rl, rr = rr, rl
        for n_, q in (('key', key), ('amb', amb), ('rl', rl), ('rr', rr), ('low', low)):
            if q is not None: w = samp(o[n_], u, v); w = w if cap is None else w * (cap / np.maximum(cap, w.max(-1, keepdims=True))); c += w * C(q)
        if mono: c = c * (1 - mono) + c.max(-1, keepdims=True) * mono
        if tint is not None: c = c * C(tint)
        if sat != 1.0: g = c.mean(-1, keepdims=True); c = np.maximum(g + (c - g) * sat, 0)
        if 'glow' in o and glow: c += samp(o['glow'], u, v) * (C(glow) if not isinstance(glow, (int, float)) else glow)
        c = c * ins[..., None] * dim
        if fade is not None: q = np.array(fade[2:], float) - fade[:2]; z = ((X - fade[0]) * q[0] + (Y - fade[1]) * q[1]) / (q @ q); f = 1 - np.clip(z, 0, 1); c = c * f[..., None]; a = a * f
        a = a * alpha; c = c * alpha
        if aura is not None: q = aura if isinstance(aura, tuple) else (aura, 1.0); r = q[2] if len(q) > 2 else .10; p.add(np.clip(blur(a, r) * 1.5, 0, 1.3), q[0], q[1]); p.add(blur(a, r * .35), q[0], q[1] * .8)
        if shadow: p.dark(samp(blur(a, .045), X - .04, Y + .06), shadow)
        if line: p.dark(np.clip(blur(a, .014) * 2.2, 0, 1) * (1 - a), line * 1.6)
        p.i = p.i * (1 - a[..., None]) + c; p.m = a; return p
    def rim(p, col='white', k=1.0, a=135, w=.03, m=None):
        """light along the edge of the last thing (or of m), on the side the angle says"""
        m = p.m if m is None else m; t = math.radians(a); q = np.clip(m - samp(blur(m, w * .5), X + math.cos(t) * w, Y + math.sin(t) * w), 0, 1); return p.add(q * m, col, k * 2)
    def sil(p, name, x=0, y=0, size=1.0, rot=0, col='#0a0618', rim=None, k=1.0, w=.035, a=90, flip=False, squash=1.0, aura=None, alpha=1.0, two=None):
        """a thing as a dark figure with light along its edge"""
        o = _obj(name)['a']; t = math.radians(-rot); u, v = (X - x) / size, (Y - y) / size / squash; u, v = u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t); u = -u if flip else u; m = samp(o, u, v) * ((np.abs(u) < 1) & (np.abs(v) < 1)) * alpha
        if aura is not None: q = aura if isinstance(aura, tuple) else (aura, 1.0); r = q[2] if len(q) > 2 else .08; p.add(np.clip(blur(m, r) * 1.5, 0, 1.3), q[0], q[1]); p.add(blur(m, r * .3), q[0], q[1] * .8)
        p.over(m, col); p.m = m
        if rim is not None: p.rim(rim, k, a, w)
        if two is not None: p.rim(two, k * .8, a + 180, w)
        return p
    def shards(p, L, cols=('#0f4ab8', '#4fc4ff', '#d8fbff'), k=1.0, rim='white', shadow=.5, seed=2, glow=.35):
        """ice, crystal, splinters: L [(x, y, long, wide, angle)], x, y the foot; each with facets of its own light"""
        g = rng(seed)
        for x, y, L_, w, a in L:
            j = g.uniform(-.25, .25); t = math.radians(a); ax, ay = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); o = np.array([x, y]); q = lambda u, v: o + ax * u * L_ + ay * v * w; A, B, T_ = q(0, -.62), q(0, .62), q(1, j * .4); s1, s2 = q(.62, -1), q(.70, 1); m1, m0 = q(.58, j), q(0, j * .6)
            whole = poly([A, s1, T_, s2, B])
            if shadow: p.dark(samp(blur(whole, .03), X - .03, Y + .04), shadow)
            f = [(poly([A, s1, m1, m0]), .30), (poly([m0, m1, s2, B]), .74), (poly([s1, T_, m1]), .52), (poly([m1, T_, s2]), 1.0)]; u, _ = turned(X, Y, a, x, y); z = np.clip(u / L_, 0, 1); n = fbm(X * 6 + a, Y * 6, seed, 3)
            if ay[1] < 0: f = [(m, 1.25 - s) for m, s in f]
            for m, s in f: p.over(m, ramp(np.clip(s * .72 + z * .26 + (n - .5) * .22, 0, 1), [(0, cols[0]), (.55, cols[1]), (1, cols[2])]) * k)
            e = np.zeros((N, N), F)
            for a_, b_ in ((m0, m1), (m1, T_), (s1, m1), (m1, s2)): e = np.maximum(e, cover(stroke([a_, b_], .004)[0], .005))
            p.add(e, rim, .55 * k); ed = np.zeros((N, N), F)
            for a_, b_ in ((s2, T_), (B, s2)): ed = np.maximum(ed, cover(stroke([a_, b_], .007)[0], .006))
            p.add(ed * whole, rim, 1.1 * k); p.add(whole * np.exp(-((z - .3) / .25) ** 2), cols[1], glow * k)
        return p
    def line(p, P_, w=.02, col='white', k=1.0, glow=.06, gcol=None, soft=.006):
        d, _ = stroke(P_, w); p.add(np.exp(np.minimum(d, 0) / (glow * .4)) * (d < 0), gcol or col, .7 * k); p.over(cover(d, soft), C(col) * k); return p
    def speed(p, a=0, n=16, col='white', k=.8, seed=4, w=(.004, .02), L=(.5, 1.4), x=0, y=0, spread=1.0, clear=0.0):
        """streaks of speed that run the way a"""
        g = rng(seed); t = math.radians(a); d, e = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)])
        for _ in range(n):
            o = g.uniform(-1, 1) * spread
            if abs(o) < clear: continue
            c = np.array([x, y]) + e * o + d * g.uniform(-.8, .5); l = g.uniform(*L); q, z = stroke([c - d * l / 2, c + d * l / 2], [0, g.uniform(*w), 0]); p.add(cover(q, .006) * z, col, k * g.uniform(.4, 1.3))
        return p
    def drops(p, L, col='#d0101e', lit='#ff8a7a', k=1.0):
        """drops of blood, water, slime: [(x, y, size, angle)], angle: which way they fall (270 down)"""
        for x, y, s, a in L: m = poly(smooth(place(DROP, x, y, s, a - 270), 6, True)); p.shape(m, col, lit, bevel=s * .5, gloss=1.1, rim=lit, shadow=.35, tex=.05, k=k)
        return p
    def stars(p, n=60, col='white', k=1.0, seed=8, x=0, y=0, r=1.4): return p.sparks(n, col, k, x, y, r, (.003, .010), seed)
    # ---- the last hand
    def done(p, vig=.55, exposure=1.0, contrast=1.10, sat=1.12, oil=3, sharp=.55, size=128, big=False):
        i = np.maximum(p.i, 0) * exposure * (1 - vig * ss(.72, 1.42, RR))[..., None]
        L = i.max(-1, keepdims=True); T = np.where(L < .55, L, .55 + .45 * (1 - np.exp(-(L - .55) / .45))); o = i * T / np.maximum(L, 1e-6); w = np.clip((L - 1.0) / 3.2, 0, 1) ** .8; o = o * (1 - w) + w       # bright light goes to white, colour stays until then
        o = srgb(o).astype(F); g = (o @ np.array([.3, .56, .14], F))[..., None]; o = np.clip(g + (o - g) * sat, 0, 1); o = np.clip(o + (contrast - 1) * 1.6 * o * (1 - o) * (2 * o - .82), 0, 1)
        if oil: o = kuwahara(o, oil)
        im = Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8))
        if big: return im
        im = im.resize((size, size), Image.LANCZOS)
        if sharp: a = np.asarray(im, F) / 255; b = _soft(a); im = Image.fromarray((np.clip(a + (a - b) * sharp, 0, 1) * 255 + .5).astype(np.uint8))
        return im
TAU = 2 * math.pi
def _win(x, y, r): return max(0, int((x - r + 1) * N / 2)), min(N, int((x + r + 1) * N / 2) + 1), max(0, int((1 - y - r) * N / 2)), min(N, int((1 - y + r) * N / 2) + 1)
def _soft(a): b = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode='edge'); b = (b[:-2] + 2 * b[1:-1] + b[2:]) / 4; return (b[:, :-2] + 2 * b[:, 1:-1] + b[:, 2:]) / 4
def kuwahara(o, r):
    """a painter's strokes: each place takes the calmest of the four fields round it"""
    q = np.pad(o, ((r, r), (r, r), (0, 0)), mode='edge').astype(np.float64); l = q @ np.array([.3, .56, .14]); s = np.concatenate([q, l[..., None] ** 2, l[..., None]], -1); c = np.cumsum(np.cumsum(np.pad(s, ((1, 0), (1, 0), (0, 0))), 0), 1); n = r + 1; b = (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n ** 2; v = b[..., 3] - b[..., 4] ** 2; H, W = o.shape[:2]; best, out = None, None
    for dy in (0, r):
        for dx in (0, r):
            a, w = b[dy:dy + H, dx:dx + W, :3], v[dy:dy + H, dx:dx + W]
            if best is None: best, out = w.copy(), a.copy()
            else: m = w < best; best[m] = w[m]; out[m] = a[m]
    return out.astype(F)
