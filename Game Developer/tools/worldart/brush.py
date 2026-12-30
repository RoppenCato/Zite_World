"""A small paint box for pictures that repeat without a seam: noise made in the frequency domain (it closes by itself) and brush strokes laid one over the other round the edge. Owner: Keith."""
import numpy as np
from PIL import Image

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def noise(n, seed, slope=2.0, low=2, high=None, even=True):
    """Clouds of all sizes, repeating. slope: how much larger the large ones are; low, high: the largest and smallest, in waves across. even: every value as often as every other"""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    q = np.hypot(*np.meshgrid(f, f))
    a = np.where(q >= low, np.maximum(q, 1e-6) ** (-slope), 0)
    if high: a = a * np.exp(-(q / high) ** 2)
    o = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real
    if not even:
        o = (o - o.mean()) / o.std()
        return np.clip(o / 5 + .5, 0, 1).astype(np.float32)
    k = np.empty(n * n, np.float32)
    k[np.argsort(o, axis=None)] = np.linspace(0, 1, n * n, dtype=np.float32)
    return k.reshape(n, n)

def cells(n, many, seed, jitter=1.0, squash=(1., 1.), warp=None):
    """The nearest and second nearest of some points, repeating: f1, f2 (in cells), which one, and the way to it"""
    r = np.random.default_rng(seed)
    g = max(1, int(round(many ** .5)))
    P = np.array([((i + .5 + (r.random() - .5) * jitter) / g, (j + .5 + (r.random() - .5) * jitter) / g) for j in range(g) for i in range(g)]) * n
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    if warp is not None: x = x + warp[0]; y = y + warp[1]
    f1 = np.full((n, n), 1e9, np.float32); f2 = f1.copy(); who = np.zeros((n, n), np.int32); dx = np.zeros((n, n), np.float32); dy = dx.copy()
    for k, (px, py) in enumerate(P):
        ax = (x - px + n / 2) % n - n / 2; ay = (y - py + n / 2) % n - n / 2
        d = np.hypot(ax * squash[0], ay * squash[1])
        m = d < f1
        f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1); who[m] = k; dx[m] = ax[m]; dy[m] = ay[m]
    c = n / g
    return f1 / c, f2 / c, who, dx / c, dy / c

class Canvas:
    def __init__(s, n, colour=(.5, .5, .5), high=0.):
        s.n = n; s.c = np.empty((n, n, 3), np.float32); s.c[:] = colour; s.h = np.full((n, n), high, np.float32)
    def stroke(s, x, y, long, wide, turn, col, high=None, much=1., tip=None, bend=0., bristle=.35, pointed=.8, rnd=None):
        """One stroke of a brush from (x, y) on: long, wide in points, turn in radians. tip: the colour it ends in; pointed: 0 a daub, 1 a blade of grass; high: how high it lies (for what shows through)"""
        k = int(long / 2 + wide + abs(bend) * long + 3); cx = x + np.cos(turn) * long / 2; cy = y + np.sin(turn) * long / 2
        X0, Y0 = int(cx) - k, int(cy) - k
        gx = np.arange(X0, X0 + 2 * k + 1); gy = np.arange(Y0, Y0 + 2 * k + 1)
        px = gx[None, :] - x; py = gy[:, None] - y
        u = (px * np.cos(turn) + py * np.sin(turn)) / long; v = -px * np.sin(turn) + py * np.cos(turn) - bend * long * u * u
        w = wide * .5 * np.clip(np.where(u < .3, .55 + 1.5 * u, 1.) * (1 - pointed * np.clip(u, 0, 1) ** 1.6), 0, 1)
        a = np.clip((w - np.abs(v)) / 1.4 + .5, 0, 1) * np.clip(u * long / 2 + .5, 0, 1) * np.clip((1 - u) * long / 2 + .5, 0, 1)
        if rnd is not None and bristle > 0:
            t = rnd.random(9); q = np.interp(np.clip(v / max(wide, 1) + .5, 0, 1), np.linspace(0, 1, 9), t); shade_ = 1 + (q - .5) * bristle
        else: shade_ = 1.
        col = np.asarray(col, np.float32); c = col if tip is None else col[None, None] * (1 - np.clip(u, 0, 1))[..., None] + np.asarray(tip, np.float32)[None, None] * np.clip(u, 0, 1)[..., None]
        ix = np.ix_(gy % s.n, gx % s.n); a = (a * much)[..., None]
        s.c[ix] = s.c[ix] * (1 - a) + c * (shade_[..., None] if rnd is not None and bristle > 0 else 1.) * a
        if high is not None: s.h[ix] = s.h[ix] * (1 - a[..., 0]) + high * a[..., 0]

def blur(a, r):
    """Soft, round the edge"""
    n = a.shape[0]; f = np.fft.fftfreq(n); g = np.exp(-2 * (np.pi * r) ** 2 * (f[:, None] ** 2 + f[None, :] ** 2))
    if a.ndim == 2: return np.fft.ifft2(np.fft.fft2(a) * g).real.astype(np.float32)
    return np.dstack([blur(a[..., i], r) for i in range(a.shape[2])])

def relief(h, much, from_=(-.6, -.7)):
    """Light from the upper left on a height"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5
    return (gx * from_[0] * -1 + gy * from_[1] * -1) * -much

def save(path, rgb, a=None, **o):
    q = np.clip(rgb, 0, 1) if a is None else np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])
    Image.fromarray((q * 255 + .5).astype(np.uint8)).save(path, **o)
