"""The sums the bake is made of: noise, blur, distance, lines, erosion. Only numpy; rows are shared between threads. Owner: Ross.
Every field is float32, [row, column] = [z, x], 2 m a step; row 0 is the north edge (z = -1536), column 0 the west."""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np

SIZE = 3072.0
HALF = 1536.0
STEP = 2.0
N = 1537
f32 = np.float32
_pool = ThreadPoolExecutor(max(4, min(14, (os.cpu_count() or 8) - 2)))

AX = (np.arange(N, dtype=f32) * STEP - HALF)
X, Z = np.meshgrid(AX, AX)          # x grows with the column, z with the row


def rows(fn, n, parts=28):
    """fn(a, b) for slices of rows, by threads."""
    cut = np.linspace(0, n, min(parts, n) + 1).astype(int)
    list(_pool.map(lambda k: fn(cut[k], cut[k + 1]), range(len(cut) - 1)))


def many(fns):
    return list(_pool.map(lambda f: f(), fns))


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(f32) if isinstance(t, np.ndarray) else t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


_tab = {}


def _grads(seed):
    if seed not in _tab:
        a = np.random.default_rng(seed * 7919 + 17).random((256, 256), dtype=f32) * 2 * np.pi
        _tab[seed] = (np.cos(a).astype(f32).ravel(), np.sin(a).astype(f32).ravel())
    return _tab[seed]


def noise(x, z, wide, seed):
    """Soft noise, about -1..1, `wide` metres from one hill to the next. x and z may be bent beforehand."""
    x = np.asarray(x, f32); z = np.asarray(z, f32)
    x, z = np.broadcast_arrays(x, z)
    gx, gz = _grads(seed)
    out = np.empty(x.shape, f32)
    ox = (seed * 37.31) % 251 + 1000.5; oz = (seed * 91.73) % 241 + 1000.5

    def part(a, b):
        u = x[a:b] / f32(wide) + f32(ox); v = z[a:b] / f32(wide) + f32(oz)
        iu = np.floor(u); iv = np.floor(v)
        fu = u - iu; fv = v - iv
        i0 = iu.astype(np.int32) & 255; j0 = (iv.astype(np.int32) & 255) << 8
        i1 = (i0 + 1) & 255; j1 = (j0 + 256) & 65535
        su = fu * fu * fu * (fu * (fu * 6 - 15) + 10); sv = fv * fv * fv * (fv * (fv * 6 - 15) + 10)
        k = j0 + i0; a00 = gx[k] * fu + gz[k] * fv
        k = j0 + i1; a10 = gx[k] * (fu - 1) + gz[k] * fv
        k = j1 + i0; a01 = gx[k] * fu + gz[k] * (fv - 1)
        k = j1 + i1; a11 = gx[k] * (fu - 1) + gz[k] * (fv - 1)
        t0 = a00 + (a10 - a00) * su; t1 = a01 + (a11 - a01) * su
        out[a:b] = (t0 + (t1 - t0) * sv) * f32(1.5)
    if out.ndim < 2 or out.shape[0] < 64: part(0, out.shape[0])
    else: rows(part, out.shape[0])
    return out


def fbm(x, z, wide, octaves, seed, gain=0.5, lac=2.03):
    out = noise(x, z, wide, seed); a = 1.0; s = 1.0
    for k in range(1, octaves):
        a *= gain; s += a; wide /= lac
        out += noise(x, z, wide, seed + k) * f32(a)
    return out / f32(s)


def ridged(x, z, wide, octaves, seed, gain=0.5, lac=2.1):
    """0..1, sharp crests: mountains and their arms."""
    out = None; a = 1.0; s = 0.0; w = f32(1.0)
    for k in range(octaves):
        r = 1 - np.abs(noise(x, z, wide, seed + k)) * f32(1.25)
        r = np.clip(r, 0, 1); r *= r
        r *= w; w = np.clip(r * 1.6, 0, 1)
        out = r * f32(a) if out is None else out + r * f32(a)
        s += a; a *= gain; wide /= lac
    return np.clip(out / f32(s) * 1.25, 0, 1)


def _box(a, r):
    """Box blur along the rows (axis 0), r cells each way, the edge repeated."""
    n = a.shape[0]
    p = np.concatenate([np.repeat(a[:1], r + 1, 0), a, np.repeat(a[-1:], r, 0)], 0)
    c = np.cumsum(p, 0, dtype=np.float64)
    return ((c[2 * r + 1:] - c[:n]) / (2 * r + 1)).astype(f32)


def blur(a, metres, step=STEP):
    """A soft (three times boxed) blur; metres is about the standard deviation."""
    a = np.asarray(a, f32); s = metres / step
    if s < 0.4: return a.copy()
    if s > 14 and min(a.shape) > 400:     # a wide blur is made on a coarser net
        k = 4
        c = down(a, k); c = blur(c, metres, step * k)
        return up(c, k, a.shape)
    w = np.sqrt(4 * s * s + 1); r = max(1, int(round((w - 1) / 2)))
    for _ in range(3):
        a = _slabs(a, r); a = _slabs(a.T, r).T
    return a


def _slabs(a, r):
    out = np.empty_like(a)
    cut = np.linspace(0, a.shape[1], 13).astype(int)
    list(_pool.map(lambda k: out.__setitem__((slice(None), slice(cut[k], cut[k + 1])), _box(a[:, cut[k]:cut[k + 1]], r)), range(12)))
    return out


def down(a, k):
    """Every k-th point, each the mean of those about it. For a grid of n*k+1 points."""
    b = a
    r = k // 2
    if r > 0:
        b = _slabs(b, r); b = _slabs(b.T, r).T
    return b[::k, ::k].copy()


def up(c, k, shape):
    """The way back, smooth (cubic)."""
    def one(c, n):
        t = np.arange(n, dtype=f32) / k
        i = np.minimum(t.astype(int), c.shape[0] - 1); f = (t - i)[:, None].astype(f32)
        g = lambda q: c[np.clip(i + q, 0, c.shape[0] - 1)]
        p0, p1, p2, p3 = g(-1), g(0), g(1), g(2)
        return p1 + f * 0.5 * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0)))
    return one(one(c, shape[0]).T, shape[1]).T.astype(f32)


def look(a, x, z):
    """The field's value at places (metres), between its points."""
    u = np.clip((np.asarray(x, f32) + HALF) / STEP, 0, N - 1.001); v = np.clip((np.asarray(z, f32) + HALF) / STEP, 0, N - 1.001)
    i = u.astype(np.int32); j = v.astype(np.int32); u = u - i; v = v - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def at(a, x, z):
    """The field's value at the nearest point."""
    i = np.clip(np.rint((np.asarray(x) + HALF) / STEP).astype(int), 0, a.shape[1] - 1); j = np.clip(np.rint((np.asarray(z) + HALF) / STEP).astype(int), 0, a.shape[0] - 1)
    return a[j, i]


def away(mask, most, step=STEP):
    """Metres to the nearest point of the mask, exact up to `most`."""
    big = f32(most * 1.5 + 10)
    g = np.where(mask, f32(0), big).astype(f32)
    for j in range(1, g.shape[0]): np.minimum(g[j], g[j - 1] + step, out=g[j])
    for j in range(g.shape[0] - 2, -1, -1): np.minimum(g[j], g[j + 1] + step, out=g[j])
    g *= g; out = g.copy(); K = int(most / step) + 1; w = g.shape[1]

    def part(a, b):
        s = g[a:b]; o = out[a:b]
        for k in range(1, K + 1):
            q = f32((k * step) ** 2)
            np.minimum(o[:, k:], s[:, :-k] + q, out=o[:, k:]); np.minimum(o[:, :w - k], s[:, k:] + q, out=o[:, :w - k])
    rows(part, g.shape[0], 14)
    return np.minimum(np.sqrt(out), f32(most))


def signed(mask, most):
    """Metres to the mask's edge: more than nought inside."""
    return away(~mask, most) - away(mask, most)


def slope(h, step=STEP):
    """Steepness as rise over run."""
    gz, gx = np.gradient(h, step)
    return np.sqrt(gx * gx + gz * gz)


# ---------------------------------------------------------------- lines (roads, rivers, chasms)

def curve(pts, every=3.0):
    """A smooth line through the points (centripetal Catmull-Rom), a point each `every` metres."""
    p = np.asarray(pts, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        t0 = 0; t1 = t0 + max(1e-3, np.linalg.norm((b - a)[:2])) ** 0.5; t2 = t1 + max(1e-3, np.linalg.norm((c - b)[:2])) ** 0.5; t3 = t2 + max(1e-3, np.linalg.norm((d - c)[:2])) ** 0.5
        n = max(2, int(np.linalg.norm((c - b)[:2]) / every))
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b; A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    out.append(p[-2][None])
    return np.vstack(out)


def length(p):
    return np.concatenate([[0], np.cumsum(np.hypot(np.diff(p[:, 0]), np.diff(p[:, 1])))])


def near_line(lines, reach, values=1):
    """For lines of points (x, z, v1, v2 ...): metres to the nearest line (up to reach) and the values there. Exact, piece by piece."""
    d = np.full((N, N), f32(reach), f32); v = [np.zeros((N, N), f32) for _ in range(values)]
    for p in lines:
        p = np.asarray(p, float)
        for a, b in zip(p[:-1], p[1:]):
            i0 = max(0, int((min(a[0], b[0]) - reach + HALF) / STEP)); i1 = min(N, int((max(a[0], b[0]) + reach + HALF) / STEP) + 2)
            j0 = max(0, int((min(a[1], b[1]) - reach + HALF) / STEP)); j1 = min(N, int((max(a[1], b[1]) + reach + HALF) / STEP) + 2)
            if i0 >= i1 or j0 >= j1: continue
            x = X[j0:j1, i0:i1] - f32(a[0]); z = Z[j0:j1, i0:i1] - f32(a[1]); ex, ez = b[0] - a[0], b[1] - a[1]
            t = np.clip((x * f32(ex) + z * f32(ez)) / f32(ex * ex + ez * ez + 1e-9), 0, 1)
            q = np.hypot(x - t * f32(ex), z - t * f32(ez)); w = d[j0:j1, i0:i1]; m = q < w
            w[m] = q[m]
            for k in range(values): v[k][j0:j1, i0:i1][m] = (f32(a[2 + k]) + t * f32(b[2 + k] - a[2 + k]))[m]
    return (d, *v)


def inside(poly, x=X, z=Z):
    """Which points lie in a closed line."""
    p = np.asarray(poly, f32); r = np.zeros(x.shape, bool)
    for (x0, z0), (x1, z1) in zip(p, np.roll(p, -1, 0)):
        if z0 == z1: continue
        r ^= ((z0 > z) != (z1 > z)) & (x < (x1 - x0) * (z - z0) / (z1 - z0) + x0)
    return r


# ---------------------------------------------------------------- a floor through given heights; rain

def floor_through(value, weight, base, pull, step, rounds=260):
    """The smoothest land through given heights (weight 1: fast), drawn a little (`pull`) towards `base` elsewhere. Coarse to fine."""
    levels = [(value, weight, base)]
    while min(levels[-1][0].shape) > 40:
        v, w, b = levels[-1]
        sw = down(w, 2) + 1e-6
        levels.append((down(v * w, 2) / sw, np.clip(sw * 2.0, 0, 1) * (sw > 2e-3), down(b, 2)))
    h = None
    for i, (v, w, b) in reversed(list(enumerate(levels))):
        h = b * (1 - w) + v * w if h is None else up(h, 2, v.shape)
        s = step * 2 ** i; k = pull * s * s
        for _ in range(rounds):
            p = np.pad(h, 1, mode="edge")
            m = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 0.25
            m = (m + k * b) / (1 + k)
            h = m * (1 - w) + v * w
    return h.astype(f32)


def rain(h, where, drops=900000, steps=46, batch=60000, seed=5, dig=0.34, rest=0.3, carry=5.0, turn=0.12, cell=STEP):
    """Water runs down and takes ground with it: the gullies and fans that make a mountain a mountain. `where` 0..1: how much may change."""
    rng = np.random.default_rng(seed); h = h.astype(f32).copy(); n = h.shape[0]
    p = np.clip(where, 0, 1).ravel().astype(np.float64); p = p / p.sum(); cp = np.cumsum(p)
    for _ in range(max(1, drops // batch)):
        k = np.searchsorted(cp, rng.random(batch)); k = np.minimum(k, n * n - 1)
        x = (k % n + rng.random(batch)).astype(f32); y = (k // n + rng.random(batch)).astype(f32)
        dx = np.zeros(batch, f32); dy = np.zeros(batch, f32); vel = np.ones(batch, f32); water = np.ones(batch, f32); mud = np.zeros(batch, f32)
        live = np.ones(batch, bool)
        for _s in range(steps):
            i = np.clip(x.astype(np.int32), 1, n - 3); j = np.clip(y.astype(np.int32), 1, n - 3); u = np.clip(x - i, 0, 1); v = np.clip(y - j, 0, 1)
            q = j * n + i; H = h.ravel()
            a, b, c, d = H[q], H[q + 1], H[q + n], H[q + n + 1]
            gx = (b - a) * (1 - v) + (d - c) * v; gy = (c - a) * (1 - u) + (d - b) * u
            here = (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v
            dx = dx * turn - gx * (1 - turn); dy = dy * turn - gy * (1 - turn)
            l = np.sqrt(dx * dx + dy * dy) + 1e-6; dx /= l; dy /= l
            x2 = x + dx; y2 = y + dy
            i2 = np.clip(x2.astype(np.int32), 1, n - 3); j2 = np.clip(y2.astype(np.int32), 1, n - 3); u2 = np.clip(x2 - i2, 0, 1); v2 = np.clip(y2 - j2, 0, 1); q2 = j2 * n + i2
            there = (H[q2] * (1 - u2) + H[q2 + 1] * u2) * (1 - v2) + (H[q2 + n] * (1 - u2) + H[q2 + n + 1] * u2) * v2
            fall = there - here
            can = np.maximum(-fall / cell, 0.01) * vel * water * carry
            up_ = fall > 0
            lay = np.where(up_, np.minimum(fall, mud), np.maximum(0, mud - can) * rest)
            take = np.where(up_ | (mud > can), 0, np.minimum((can - mud) * dig, -fall))
            m = (take - lay) * live
            m *= where.ravel()[q]
            mud += m
            w = np.concatenate([m * (1 - u) * (1 - v), m * u * (1 - v), m * (1 - u) * v, m * u * v])
            h -= np.clip(np.bincount(np.concatenate([q, q + 1, q + n, q + n + 1]), weights=w, minlength=n * n), -.1, .14).reshape(n, n).astype(f32)      # many drops in one place dig no deeper than one
            vel = np.sqrt(np.maximum(vel * vel - fall * 0.6, 0.02)); vel = np.minimum(vel, 6); water *= 0.965
            x, y = x2, y2; live &= (x > 2) & (y > 2) & (x < n - 4) & (y < n - 4)
    return h


def slide(h, where, most, rounds=30, step=STEP):
    """What is steeper than `most` (rise over run) slips down: screes. A soft mending of spikes."""
    h = h.copy(); t = f32(most * step)
    for _ in range(rounds):
        for ax in (0, 1):
            d = np.diff(h, axis=ax); e = np.sign(d) * np.maximum(np.abs(d) - t, 0) * 0.25
            if ax == 0: e *= (where[1:] + where[:-1]) * 0.5; h[1:] -= e; h[:-1] += e
            else: e *= (where[:, 1:] + where[:, :-1]) * 0.5; h[:, 1:] -= e; h[:, :-1] += e
    return h
