"""Great crystals with flat cut faces: a body cut out of a block by planes, each face with a bright edge and its own light within. For the Zite, the isles, the peaks, the tombs.
    F = cutout([(n, d) ..])                the faces (polygons) of what is left where n . x <= d for all planes
    F = needle(h, r, ...)                  the planes of a crystal with a point at both ends, already cut
    s = facets(F, col, edge=.8, a=.4)      the skin: col(p, n, i) colour of points on face i; edge: how broad the light on the edges is"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *
import zw
def cutout(planes, big=1e3):
    b = big; Q = [np.array(q, float) * b for q in ([(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)], [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)], [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)])]
    for n, d in planes:
        n = np.asarray(n, float); l = np.linalg.norm(n); n = n / l; d = d / l; out, rim = [], []
        for q in Q:
            t = q @ n - d; r = []
            for i in range(len(q)):
                j = (i + 1) % len(q)
                if t[i] <= 0: r.append(q[i])
                if (t[i] < 0 < t[j]) or (t[j] < 0 < t[i]): x = q[i] + (q[j] - q[i]) * (t[i] / (t[i] - t[j])); r.append(x); rim.append(x)
            if len(r) > 2: out.append(np.array(r))
        if len(rim) > 2:
            rim = np.array(rim); _, k = np.unique(np.round(rim / (big * 1e-6)).astype(int), axis=0, return_index=True); rim = rim[k]; c = rim.mean(0); u = unit(np.cross(n, (0, 0, 1.0) if abs(n[2]) < .9 else (1.0, 0, 0))); v = np.cross(n, u); a = np.arctan2((rim - c) @ v, (rim - c) @ u); rim = rim[np.argsort(a)]
            if len(rim) > 2: out.append(rim)
        Q = out
    return [q for q in map(tidy, Q) if len(q) > 2]
def tidy(q):
    k = np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-3 * max(1e-3, np.ptp(q, 0).max()); return q[k]
def normal(q): c = q - q.mean(0); return unit(np.cross(c, np.roll(c, -1, 0)).sum(0))
def planes_of(F): return [(normal(q), normal(q) @ q.mean(0)) for q in F]
def needle(h, r, n=6, tip=.3, foot=.35, wide=.55, seed=0, skew=.12, lean=(0, 0), sharp=1.0, cuts=0, base=0.0, squash=1.0):
    """a crystal h high from the nought, a point at both ends: r at its widest (at `wide` of its height), tip and foot: what part of the height the points take; skew: how uneven; cuts: corners struck off"""
    g = rng(seed); P = []; A = (np.arange(n) + g.uniform(-.5, .5, n) * skew * 2.2) / n * TAU + g.uniform(0, 1); w = h * wide
    for i, a in enumerate(A):
        q = V(math.cos(a), math.sin(a) * squash, 0); rr = r * g.uniform(1 - skew, 1 + skew * .5); up = rr * .10 / max(h * (1 - tip) - w, .1); dn = rr * .28 / max(w - h * foot, .1)
        P.append((V(q[0], q[1], up), rr + up * w)); P.append((V(q[0], q[1], -dn), rr - dn * w))
        k = g.uniform(.82, 1.25) if i % 2 else g.uniform(.95, 1.5); s = rr / (h * tip) * k; P.append((V(q[0], q[1], s), s * h)); k = g.uniform(.8, 1.3); s = rr / (h * foot) * k; P.append((V(q[0], q[1], -s), 0.0))
    for i in range(cuts): a = g.uniform(0, TAU); z = g.uniform(.25, .8) * h; d = unit(V(math.cos(a), math.sin(a), g.uniform(-.9, .9))); P.append((d, d @ V(0, 0, z) + r * g.uniform(.80, .92)))
    F = cutout(P, h * 4); X = np.concatenate(F); lo, hi = X[X[:, 2].argmin()], X[X[:, 2].argmax()]; F = [(q - [0, 0, lo[2]]) * [1, 1, h / (hi[2] - lo[2])] - np.outer(1 - (q[:, 2] - lo[2]) / (hi[2] - lo[2]), [lo[0], lo[1], 0]) for q in F]      # its lower point at the nought, h high
    if lean[0] or lean[1]: F = [q + np.outer(q[:, 2], (lean[0], lean[1], 0)) for q in F]
    return F
def draw_in(o, w):
    """a convex outline [n, 2] (against the clock), its edge i (from i to i + 1) drawn in by w[i]"""
    d = unit(np.roll(o, -1, 0) - o); m = np.stack([-d[:, 1], d[:, 0]], 1); c = (m * o).sum(1) + w; m0, c0 = np.roll(m, 1, 0), np.roll(c, 1); D = m0[:, 0] * m[:, 1] - m0[:, 1] * m[:, 0]; D = np.where(np.abs(D) < 1e-3, 1e-3, D); return np.stack([(c0 * m[:, 1] - m0[:, 1] * c) / D, (m0[:, 0] * c - c0 * m[:, 0]) / D], 1)
def facets(F, col, edge=.8, a=.4, ea=.12, seed=0, etone=None, ek=.45, inner=True, sub=1):
    """each face: a bright rim `edge` broad, within it a fan of planes about a point aside from its middle, each of another tone (light broken in the glass). edge 0: no rim, a third of the triangles"""
    g = rng(seed); L = []; E = None if etone is None else C(etone)
    for i, q in enumerate(F):
        m = len(q); cen = q.mean(0); n = normal(q); u = unit(q[1] - q[0]); v = np.cross(n, u); o = np.stack([(q - cen) @ u, (q - cen) @ v], 1); size = math.sqrt(abs((o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum()) / 2); w = min(edge, size * .08) * g.choice([.35, .7, 1.25], m); z = draw_in(o, w); z = z if ((z - o) ** 2).sum(1).max() < (size * .8) ** 2 else o * .9; q2 = cen + z[:, :1] * u + z[:, 1:] * v if edge > 0 else q; k = np.arange(m); k2 = (k + 1) % m
        p = np.concatenate([q, q2]); f = np.concatenate([np.stack([k, k2, k2 + m], 1), np.stack([k, k2 + m, k + m], 1)]); s = Skin(p, f); s.n = np.tile(n, (len(p), 1)); c = col(p, s.n, i); s.c = tone(c, 1.0 + ek * .55, .82) if E is None else mix(c, np.broadcast_to(E, p.shape), np.full(len(p), ek)); s.a = np.full(len(p), ea); L += [s] if edge > 0 else []
        t = g.dirichlet(np.ones(m) * 2.2) if inner else np.ones(m) / m; mid = (q2 * (t * .55 + .45 / m)[:, None]).sum(0); P, Fa, K = [], [], []
        for j in range(m): n0 = len(P); P += [mid, q2[j], q2[(j + 1) % m]]; Fa.append((n0, n0 + 1, n0 + 2)); K += [g.normal() if inner else 0] * 3
        s = Skin(np.array(P), Fa); s.w = np.array(K) * 1.0 + 0.0; s = subdivide(s, sub); K = s.w.copy(); s.w = np.zeros(len(s.p)); s.n = np.tile(n, (len(s.p), 1)); s.c = col(s.p, s.n, i); s.c = tone(s.c, 1, 1); q_ = lab(s.c); q_[:, 0] *= 1 + K * .055; s.c = unlab(q_); s.a = np.full(len(s.p), float(a)); L.append(s)
    return fuse(L)
def glass(stops, h, z0=0.0, seed=0, hot=None, hotr=20.0, hk=.8, up=.13, var=.16, along=(0, 0, 1), warm='#ffb4e0'):
    """a colour for facets(): stops [(0..1, colour)] along the height h from z0; each face another tone, light gathers toward `hot` (a point within)"""
    X = np.array([t for t, _ in stops]); Y = np.array([lab(C(c)) for _, c in stops]); d = np.asarray(along, float)
    def f(p, n, i):
        t = np.clip((p @ d - z0) / h, 0, 1); q = np.stack([np.interp(t, X, Y[:, k]) for k in range(3)], 1); r = noise(i * 1.73 + seed, i * .91 + seed * 2.3, .5); q[:, 0] *= 1 + (r - .5) * 2 * var + n[:, 2] * up; an = (noise(i * 2.31 + seed, i * 1.17, 7.7) - .5) * .7; ca, sa = np.cos(an), np.sin(an); q[:, 1], q[:, 2] = q[:, 1] * ca - q[:, 2] * sa, q[:, 1] * sa + q[:, 2] * ca
        if hot is not None: k = np.exp(-(np.linalg.norm(p - np.asarray(hot), axis=1) / hotr) ** 2) * hk; q = q + (lab(C(warm)) - q) * k[:, None]
        q[:, 0] = np.clip(q[:, 0], .2, .97); return unlab(q)
    return f
def sign(i, h, w=.13, deep=.05, col='cyan', a=.08):
    """zw's sign i in plain bars: few triangles, for what is seen from afar. Stands at the nought, faces -y, its middle at x 0"""
    L = []
    for x0, z0, x1, z1 in zw._RUNES[i % 10]:
        l = math.hypot(x1 - x0, z1 - z0) * h + h * w * .7; X, Y, Z = h * w / 2, h * deep / 2, l / 2; p = np.array([(x, y, z) for x in (-X, X) for y in (-Y, Y) for z in (-Z, Z)]); f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; s = Skin(p, f); s.paint(C(col)); s.a = np.full(8, a); s = s.facet(); s.normals(); L.append(at(s, ((x0 + x1) / 2 * h - .25 * h, 0, (z0 + z1) / 2 * h), aim((x1 - x0, 0, z1 - z0), (0, -1, 0))))
    return fuse(L)
def hoop(r, w, t, n=64, col='cyan', a=.1, z=0.0, arc=(0, 360)):
    """a flat ring's band: r its middle, w how broad (outward), t how thick (up)"""
    full = arc[1] - arc[0] >= 360; m = n if full else n + 1; A = np.radians(np.linspace(arc[0], arc[1], n, endpoint=False) if full else np.linspace(arc[0], arc[1], m)); R_ = np.array([(r - w / 2, z - t / 2), (r + w / 2, z - t / 2), (r + w / 2, z + t / 2), (r - w / 2, z + t / 2)]); ring = np.array([[(x * math.cos(b), x * math.sin(b), y) for x, y in R_] for b in A])
    if full: ring = np.concatenate([ring, ring[:1]])
    s = loft(ring[:, ::-1], col, (not full, not full)); s = s.facet(); s.normals(); s.a = np.full(len(s.p), a); return s
def right(s):
    """each closed piece with its outside out (the game draws only the outer side): turns round the pieces that are inside out"""
    _, wd = np.unique(np.round(s.p / 1e-4).astype(np.int64), axis=0, return_inverse=True); wd = wd.ravel(); f = wd[s.f]; par = np.arange(wd.max() + 1)
    while True:
        m = par[f].min(1); q = par.copy(); [np.minimum.at(q, f[:, k], m) for k in range(3)]; q = q[q]
        if (q == par).all(): break
        par = q
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); _, ei, ec = np.unique(e[:, 0].astype(np.int64) * (wd.max() + 1) + e[:, 1], return_inverse=True, return_counts=True); odd = (ec[ei.ravel()] % 2).reshape(3, -1).any(0)
    lab_ = par[f[:, 0]]; u, inv = np.unique(lab_, return_inverse=True); T = s.p[s.f]; c = np.zeros((len(u), 3)); [np.add.at(c, inv, T[:, k]) for k in range(3)]; c /= np.maximum(np.bincount(inv), 1)[:, None] * 3; T = T - c[inv][:, None]; vol = np.bincount(inv, np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2]))); vol[np.bincount(inv, odd) > 0] = 0; return u, inv, vol      # what is open (a leaf, a pane) has no inside
