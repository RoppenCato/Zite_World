"""Rocks cut by planes (a convex block struck by a mason: 60 to 90 triangles), crags made of several, veins that shine in them. No voxels, so quick, and crisp from afar."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
def _clip(polys, d, e):
    out, rim = [], []
    for q in polys:
        s = q @ d - e; n = len(q); r = []
        for i in range(n):
            j = (i + 1) % n
            if s[i] <= 0: r.append(q[i])
            if (s[i] <= 0) != (s[j] <= 0): t = s[i] / (s[i] - s[j]); p = q[i] + (q[j] - q[i]) * t; r.append(p); rim.append(p)
        if len(r) > 2: out.append(np.array(r))
    if len(rim) > 2:
        R_ = np.array(rim); c = R_.mean(0); x = unit(R_[0] - c); y = np.cross(d, x); a = np.arctan2((R_ - c) @ y, (R_ - c) @ x); R_ = R_[np.argsort(a)]; keep = [R_[0]]
        for p in R_[1:]:
            if np.linalg.norm(p - keep[-1]) > 1e-6 and np.linalg.norm(p - keep[0]) > 1e-6: keep.append(p)
        if len(keep) > 2: out.append(np.array(keep))
    return out
_CUBE = [q.copy() for q in block((2, 2, 2), sit=False).p.reshape(6, 4, 3)]
def hull(size, seed=0, cuts=13, col='#8c7cb4', light=None, snow=None, near=(.74, 1.04), tall=.35, var=.07, flat=.0):
    """one struck stone, its size (w, d, h), its middle at the nought: every plane a tone of its own, paler above. snow: a colour for what lies flat"""
    g = rng(seed * 13 + 5); P = _CUBE; D = on_ball(cuts * 2, seed)[:cuts]; D = D + g.normal(0, .25, D.shape); D[:, 2] *= (1 - tall); D = unit(D)
    for d in D: P = _clip(P, d, g.uniform(*near))
    P = _clip(P, unit(V(g.uniform(-.3, .3), g.uniform(-.3, .3), 1)), g.uniform(.70, .85) if not flat else flat); h = np.asarray(size, float) / 2; p, f, c = [], [], []; base = C(col); li = C(light) if light is not None else sunny(base, 1.0)
    for q in P:
        q = q * h; m = q.mean(0); n = unit(np.cross(q[1] - q[0], q[2] - q[1])); n = n if n @ m > 0 else -n; k = len(p); t = tone(base, g.uniform(1 - var, 1 + var), g.uniform(.92, 1.10), g.uniform(-7, 7)); t = mix(t, li, np.array(ss(.05, .95, n[2]) * .75 + ss(.2, 1, n @ unit(V(-.5, -.6, .4))) * .12)); t = C(snow) if snow is not None and n[2] > .52 else t
        p += [m] + list(q); c += [sunny(t, .25)] + [t] * len(q); r = [(k, k + 1 + i, k + 1 + (i + 1) % len(q)) for i in range(len(q))]; a = np.cross(q[1] - q[0], q[2] - q[0]) @ n; f += r if a > 0 else [(x, z, y) for x, y, z in r]
    s = Skin(np.array(p), f); s.c = np.array(c); s = s.facet(); s.c = s.c; return s
def vein(s, seed=0, w=.14, col='#f08a4a', a=.3, n=3, look_=(0, -1, .3)):
    """bright jagged seams across the larger faces of a stone that look to look_"""
    g = rng(seed + 77); T = s.p[s.f]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(N, axis=1); N = N / (A[:, None] + 1e-9); key = np.round(N, 3); u, inv = np.unique(key, axis=0, return_inverse=True); inv = np.ravel(inv); area = np.array([A[inv == i].sum() * max(0, .25 + u[i] @ unit(look_)) for i in range(len(u))]); o = []
    for i in np.argsort(-area)[:n]:
        q = T[inv == i].reshape(-1, 3); m = q.mean(0); d = u[i]; x = unit(np.cross(d, (g.normal(), g.normal(), 1.6))); y = np.cross(d, x); e = (q - m) @ y; lo, hi = e.min() * .82, e.max() * .82; ts = np.linspace(lo, hi, 6); wx = np.ptp((q - m) @ x) * .10; P = [m + y * t + x * g.uniform(-wx, wx) + d * .015 for t in ts]; W = w * np.array([.15, .8, 1.1, .7, 1, .1]); L_ = np.array([[p_ - x * k / 2, p_ + x * k / 2] for p_, k in zip(P, W)]).reshape(-1, 3); f = [t for j in range(5) for k in (2 * j,) for t in ((k, k + 1, k + 3), (k, k + 3, k + 2))]; r = Skin(L_, f); r.f = r.f if r.normals()[0] @ d > 0 else r.f[:, ::-1]; r.n = np.tile(d, (len(L_), 1)); r.paint(C(col)); r.a[:] = a; o.append(r)
    return fuse(o)
def crag(size, seed=0, p=(0, 0, 0), tris=420, rz=0.0, col='#8c7cb4', light='#b7a8d6', veins=.0, vein_='#f0762c', snow=.0, a=.3, cuts=11, sink=.3, n=None):
    """a rock of the mountain: a tall struck stone with lesser ones leaning on it, its size (w, d, h) over the ground, sunk a little; veins: how many seams of copper or crystal shine in it"""
    w, d, h = size; g = rng(seed * 7 + 1); n = n or (1 if tris < 170 else 3 if tris < 330 else 5); L = []; q = hull((w * (.86 if n > 1 else 1), d * (.86 if n > 1 else 1), h * (1 + sink)), seed, cuts, col, light, SNOW_ if snow else None); q.p[:, 2] += h * (1 + sink) / 2 - h * sink * .92; L.append(q)
    for i in range(n - 1): b = (i + g.uniform(-.2, .2)) / (n - 1) * TAU + seed; k = g.uniform(.42, .74); r = hull((w * g.uniform(.42, .56), d * g.uniform(.42, .56), h * k * 1.25), seed * 5 + i, 10, pick(g, (col, tone(C(col), .9)), .05), light, SNOW_ if snow else None); r = at(r, (0, 0, 0), (g.uniform(-7, 7), g.uniform(-7, 7), g.uniform(0, 90))); r.p += [math.cos(b) * w * .30, math.sin(b) * d * .30, h * k * 1.25 / 2 - h * .16]; L.append(r)
    s = fuse(L); z = s.p[:, 2]; dye(s, '#4c3f7a', ss(h * .30, -.05 * h, z) * .30)
    if veins: s = fuse([s] + [vein(q_, seed + i, .035 * (w + d) * .5 + .05, vein_, a, max(1, int(3 * veins))) for i, q_ in enumerate(L[:3])])
    return at(s, p, (0, 0, rz))
SNOW_ = '#f4f6ff'
