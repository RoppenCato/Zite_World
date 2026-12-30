"""The tailor's bench: what the twelve MADE sets of robes are sewn, knitted and woven with (Percy, AD's helper, 2026-12-30). docs/made-gear.md says what they are. from bench import *     brings sew.py (../armor_m) and all it brings.
Everything small that a hand has made is put together from ONE thing, a plump lozenge (almonds): a stitch, a loop of wool, a straw, a thread of a fringe.
  A WAY is a line on something, with its outward side and its weights:
     around(N, row)                       round a net at a row (a broken number is fine)      down(N, column, r0, r1)   along its rows      along(N, [(column, row) ..])  any
     onbody(c, [(x, y, z) ..], out)       on his body                                          flatway([(x, z) ..])      in the plane, for ornaments made for the side -y
     a(N, angle) gives a net's column for an angle
  running(way)         long stitches, a little uneven           cord(way)          a thread, a seam's roll, embroidery
  rope(way)            a twisted cable of wool                  plait(way)         a plait, also a row of knit loops
  fringe(N, row, n)    threads hanging from a hem               tassel  pompom  button  toggle  bead_  dot  patch  needle      things, made for the side -y (N.on, c.lay, pin)
  ribbed(N)  rolled(N, k)  quilted   change a net's shape       weave(N, rows, key)  a pattern for its cells, given as words
  THE UPPER PART: bust(c) neck, shoulders and the beginnings of the sleeves; tent(c, prof) all that hangs from under the arms: loose or drawn in by a belt"""
import os, sys
_M = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_M, '..', 'armor_m'))
import sew
from sew import *
WORK = os.path.join(AD, 'work', 'made_m'); sew.WORK = WORK
THREAD = '#fff2d2'
# ---------------------------------------------------------------- ways
class Way:
    def __init__(w, P, N, W=None): w.P, w.N, w.W = np.asarray(P, float), unit(N), W; w.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(w.P, axis=0), axis=1))]); w.L = w.s[-1]
    def at(w, t):
        """places, outward sides, directions, weights at the lengths t"""
        t = np.asarray(t, float); f = lambda A: np.stack([np.interp(t, w.s, A[:, i]) for i in range(A.shape[1])], 1); P = f(w.P); e = max(.004, w.L * .01); D = unit(f(w.P) * 0 + np.stack([np.interp(t + e, w.s, w.P[:, i]) - np.interp(t - e, w.s, w.P[:, i]) for i in range(3)], 1)); N = unit(f(w.N)); W = w.W if w.W is None or isinstance(w.W, str) else np.stack([np.interp(t, w.s, q) if q.any() else t * 0 for q in w.W]); return P, N, D, W
def along(N, pts, m=None):
    """a way over a net through (column, row) numbers"""
    pts = np.asarray(pts, float); d = np.abs(np.diff(pts, axis=0)).max(1); m = m or int(max(2, d.sum() * 2 + 2)); u = np.concatenate([[0], np.cumsum(d)]); t = np.unique(np.concatenate([np.linspace(0, u[-1], m), u])); k, r = np.interp(t, u, pts[:, 0]), np.interp(t, u, pts[:, 1]); k = k if N.closed else np.clip(k, 0, N.n - 1); f = lambda A: N._bil(A, r, k); return Way(f(N.P), f(N.N), N.W if isinstance(N.W, str) else f(np.moveaxis(N.W, 0, -1)).T)
def around(N, row, k0=0, k1=None): return along(N, [(k0, row), (k1 if k1 is not None else (N.n if N.closed else N.n - 1), row)])
def down(N, k, r0=0, r1=None): return along(N, [(k, r0), (k, r1 if r1 is not None else N.m - 1)])
def a(N, ang): return float(N.col_(ang))
def onbody(c, P, out=.026, m=None):
    P = np.asarray(P, float); m = m or max(8, len(P) * 6); Q = np.array([spline(P, u) for u in np.linspace(0, 1, m)]) if len(P) > 2 else np.linspace(P[0], P[1], m); Q = c.on(Q, .012); g = c.grad(Q); return Way(Q + g * (out - .012), g, c.wear(Q))
def flatway(P, closed=False, smooth=0):
    P = np.asarray(P, float)
    if smooth: P = path([tuple(p) for p in P], smooth, closed)
    P = np.concatenate([P, P[:1]]) if closed else P; return Way(np.stack([P[:, 0], P[:, 0] * 0, P[:, 1]], 1), np.tile([0, -1.0, 0], (len(P), 1)))
def rad_(x): return np.sin(rad(x)), np.cos(rad(x))
# ---------------------------------------------------------------- the one small thing
_A6 = np.array([(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]); _A8 = np.array([(0, 1, 6), (1, 2, 6), (2, 7, 6), (2, 3, 7), (3, 4, 7), (4, 5, 7), (5, 6, 7), (5, 0, 6)])
def almonds(A, B, N, w=.013, h=.006, col=THREAD, W=None, e=(.45, .45), fine=False, k=.7, out=0.0, dark=.45, light=.35):
    """plump lozenges from the places A to B (each [n, 3]) lying on the side N, w wide, h thick; e: how wide their ends are against the middle; W: weights at A and at B; col: one colour or one for each. A Skin, or (Skin, weights)"""
    A, B, N = (np.asarray(q, float).reshape(-1, 3) for q in (A, B, N)); n = len(A); N = unit(np.broadcast_to(N, A.shape)); D = B - A; X = unit(np.cross(D, N)); w, h = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (w, h)); V_ = [(0, -e[0], 0), (0, e[0], 0), (.5, 1, 0), (1, e[1], 0), (1, -e[1], 0), (.5, -1, 0)] + ([(.28, 0, 1), (.72, 0, 1)] if fine else [(.5, 0, 1)]); F_ = _A8 if fine else _A6; m = len(V_)
    p = np.stack([A + D * t + X * w * x / 2 + N * (h * y + out) for t, x, y in V_], 1); s = Skin(p.reshape(-1, 3), (np.arange(n)[:, None, None] * m + F_[None]).reshape(-1, 3)); s.n = unit(np.stack([N if y else N * .45 + X * np.sign(x) * .9 for t, x, y in V_], 1).reshape(-1, 3)); c = np.broadcast_to(C(col), (n, 3)); lo, hi = dusky(c, dark), sunny(c, light); s.c = np.stack([hi if y else lo if t in (0, 1) else mix(lo, c, .5) for t, x, y in V_], 1).reshape(-1, 3); s.k[:] = k
    if W is None: return s
    if isinstance(W, str): return (s, W)
    WA, WB = W if isinstance(W, (list, tuple)) else (W, W); return (s, np.stack([WA * (1 - t) + WB * t for t, x, y in V_], 2).reshape(len(WA), -1))
def running(y, L=.036, gap=.024, w=.013, h=.006, col=THREAD, seed=1, wob=.16, out=.002, k=.8, ends=0.0):
    """a running stitch: long, a little uneven, never hair-thin. ends: how much is left free at both ends"""
    g = rng(seed); S = y.L - 2 * ends; n = max(1, int(round(S / (L + gap)))); p = S / n; t = ends + (np.arange(n) + .5) * p + g.uniform(-.10, .10, n) * p; l = L * (p / (L + gap)) * g.uniform(.80, 1.15, n) / 2; A, NA, _, WA = y.at(t - l); B, NB, _, WB = y.at(t + l); N = unit(NA + NB); X = unit(np.cross(B - A, N)); q = g.uniform(-1, 1, (n, 2)) * wob * w; return almonds(A + X * q[:, :1], B + X * q[:, 1:], N, w * g.uniform(.88, 1.12, n), h, col, WA if WA is None or isinstance(WA, str) else (WA, WB), out=out, k=k)
def cross(y, L=.034, step=.05, w=.012, h=.006, col=THREAD, seed=1, slant=1.0, out=.002, k=.8, both=False):
    """stitches lying across a way (an edge sewn over); both: crosses"""
    g = rng(seed); n = max(1, int(round(y.L / step))); t = (np.arange(n) + .5) * y.L / n; P, N, D, W = y.at(t); X = unit(np.cross(D, N)); o = []
    for s in ((1, -1) if both else (1,)): d = unit(X + D * s * slant * g.uniform(.7, 1.3, (n, 1))); l = L * g.uniform(.85, 1.15, (n, 1)) / 2; o.append(almonds(P - d * l, P + d * l, N, w, h, col, W, out=out + (.003 if s < 0 else 0), k=k))
    return o if both and W is not None else fuse(o) if both else o[0]
def cord(y, w=.012, h=.006, col=THREAD, seg=None, out=.001, k=.7, taper=0.0, closed=False):
    """a thread or a rolled seam lying along a way: a little roof"""
    m = seg or max(2, int(y.L / max(.018, w * 1.6))); t = np.linspace(0, y.L, m + 1); P, N, D, W = y.at(t); X = unit(np.cross(D, N)); f = np.minimum(1, np.minimum(t, y.L - t) / max(1e-6, taper) + .12)[:, None] if taper else 1.0; p = np.stack([P - X * w / 2 * f + N * out, P + N * (out + h) , P + X * w / 2 * f + N * out], 1); i = np.arange(m)[:, None] * 3; F_ = np.concatenate([i + q for q in ((0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4))]); s = Skin(p.reshape(-1, 3), F_); s.normals(); fl = (np.repeat(N, 3, 0) * s.n).sum() < 0; s.f = s.f[:, ::-1] if fl else s.f; s.n = unit(np.stack([N * .5 - X, N, N * .5 + X], 1).reshape(-1, 3)); c = C(col); s.c = np.tile(np.stack([dusky(c, .4), sunny(c, .3), dusky(c, .4)]), (m + 1, 1)); s.k[:] = k
    return s if W is None else (s, W) if isinstance(W, str) else (s, np.repeat(W, 3, 1))
def rope(y, w=.05, pitch=.042, h=.018, col=THREAD, out=.0, turn=1, over=1.5, fine=True, k=.6, col2=None, e=(.5, .5), slim=.92):
    """a twisted cable: strands lying aslant, one over the next; col2: every other strand"""
    n = max(2, int(round(y.L / pitch))); t = (np.arange(n) + .5) * y.L / n; d = y.L / n * over / 2; A, N, D, WA = y.at(t - d); B, NB, _, WB = y.at(t + d); X = unit(np.cross(D, N)) * w / 2 * .82 * turn; c = np.broadcast_to(C(col), (n, 3)).copy()
    if col2 is not None: c[1::2] = C(col2)
    return almonds(A - X, B + X, N, y.L / n * slim * 1.5, h, c, WA if WA is None or isinstance(WA, str) else (WA, WB), e, fine, k, out)
def plait(y, w=.05, pitch=.036, h=.012, col=THREAD, out=.0, up=False, fine=False, k=.6, col2=None, e=(.55, .35), fat=.62, over=1.55):
    """a plait, or a row of knitted loops: two strands meet in the middle, again and again (a V; up: its point upward)"""
    n = max(2, int(round(y.L / pitch))); p = y.L / n; t = (np.arange(n) + .5) * p; d = p * over / 2 * (-1 if up else 1); A, N, D, WA = y.at(t - d); B, _, _, WB = y.at(t + d); X = unit(np.cross(D, N)) * w / 2; q = lambda c: np.broadcast_to(C(c), (n, 3)); W = lambda Z: None if WA is None else WA if isinstance(WA, str) else Z; pr = lambda M: np.concatenate([M, M]); WW = None if WA is None else WA if isinstance(WA, str) else (np.concatenate([WA, WA], 1), np.concatenate([WB, WB], 1)); return almonds(np.concatenate([A - X * .86, A + X * .86]), np.concatenate([B - X * .16, B + X * .16]), pr(N), w * fat, h, np.concatenate([q(col), q(col2 or col)]), WW, e, fine, k, out)
_O = {}
def armdown(W, n, d=(0, 0, -1)):
    """which way is down once his arms hang: for what goes with an arm it is along the arm"""
    if W is None or isinstance(W, str): return np.broadcast_to(np.asarray(d, float), (n, 3))
    o = _O.setdefault('o', B.hero('m').order); q = lambda s: sum(W[o.index(s + b)] for b in ('Arm', 'ForeArm')); l, r = q('Left')[:, None], q('Right')[:, None]; return np.asarray(d, float) * (1 - l - r) + V(1, 0, -.30) * l + V(-1, 0, -.30) * r
def fringe(N, row, n, L=.09, w=.020, col=THREAD, cols=None, out=.003, k0=0, k1=None, seed=1, h=.008, down=(0, 0, -1), off=.18, e=(.45, .85), odd=.14, k=.6, fine=False, sink=.008):
    """threads hanging from a net's row (its hem): each goes with its own place"""
    g = rng(seed); k1 = k1 if k1 is not None else (N.n if N.closed else N.n - 1); kk = k0 + (k1 - k0) * (np.arange(n) + .5) / n; rr = np.full(n, float(row)); P = N._bil(N.P, rr, kk); M = unit(N._bil(N.N, rr, kk)); W = N.W if isinstance(N.W, str) else N._bil(np.moveaxis(N.W, 0, -1), rr, kk).T; d = np.asarray(down, float); D = unit(armdown(W, n, d) + M * off + g.normal(0, .07, (n, 3))); A = P + M * out - D * sink; l = L * g.uniform(1 - odd, 1 + odd, n)[:, None]; c = np.array([C(cols[i % len(cols)]) for i in range(n)]) if cols else col; H = unit(M - D * (M * D).sum(1)[:, None]); return almonds(A, A + D * l, H, w, h, c, W, e, fine, k)
# ---------------------------------------------------------------- things a tailor has in his drawer (made for the side -y, the nought in the middle)
def tent2(P, w=.010, h=.005, col=THREAD, closed=False, smooth=0, taper=0.0, k=.8, seg=None): return cord(flatway(P, closed, smooth), w, h, col, seg, 0, k, taper)
def needle(L=.062, thread='#ffd45a', turn=-28, steel='#eef4ff'):
    """the maker's mark: a needle with a loop of thread"""
    s = almonds([[0, 0, -L / 2]], [[0, 0, L / 2]], [0, -1, 0], L * .17, .009, steel, None, (.12, .75), True, 1, .003, .25, .5); e = almonds([[0, -.0085, L * .28]], [[0, -.0085, L * .42]], [0, -1, 0], L * .062, .002, '#3a3170', None, (.5, .5), k=1); P = [(0, L * .36), (L * .30, L * .44), (L * .46, L * .10), (L * .14, -L * .10), (-L * .30, L * .02), (-L * .42, -L * .26), (-L * .14, -L * .42)]; q = tent2(P, L * .10, .006, thread, smooth=2, k=1); q.p[:, 1] -= .001; return at(fuse([q, s, e]), (0, 0, 0), (0, turn, 0))
def grid2(w, h, nx=3, nz=3, col='cream', thick=.007, seed=0, wob=.06, rnd=.22):
    """a piece of cloth lying flat, its corners cut round, no edge quite straight"""
    g = rng(seed); u, v = np.meshgrid(np.linspace(-1, 1, nx + 1), np.linspace(-1, 1, nz + 1)); q = 1 - rnd * (np.abs(u) * np.abs(v)) ** 6; x, z = u * w / 2 * q, v * h / 2 * q; x = x + g.uniform(-1, 1, x.shape) * wob * w * .5 * (np.abs(u) == 1); z = z + g.uniform(-1, 1, x.shape) * wob * h * .5 * (np.abs(v) == 1); n = nx + 1; P = np.stack([x, x * 0 - thick, z], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(nz), np.arange(nx), indexing='ij'); q = (i * n + k).ravel(); f = [np.stack([q, q + 1, q + n + 1], 1), np.stack([q, q + n + 1, q + n], 1)]; rim = np.concatenate([np.arange(n), np.arange(1, nz + 1) * n + nx, nz * n + np.arange(nx - 1, -1, -1), np.arange(nz - 1, 0, -1) * n]); m = len(rim); lo = P[rim] * [1.03, 0, 1.03]; r = np.arange(m); j = (r + 1) % m; b = len(P); f += [np.stack([rim[r], b + r, b + j], 1), np.stack([rim[r], b + j, rim[j]], 1)]; s = Skin(np.concatenate([P, lo]), np.concatenate(f)); s.rim2 = lo[:, [0, 2]]; return dye(s, col, 1.0)
def patch(w, h, col='cream', thread=THREAD, seed=0, over=True, nx=3, nz=3, L=.032, wd=.011, stripes=None, spots_=None):
    """a patch sewn on: over: stitches across its edge, else within it"""
    s = grid2(w, h, nx, nz, col, seed=seed)
    if stripes: x = s.p[:, 0] / w * stripes[1]; dye(s, stripes[0], (np.abs((x % 1) - .5) < .27).astype(float))
    r = s.rim2; o = [s]
    if over: y = flatway(r * .97, True); q = cross(y, L, L * 1.45, wd, .006, thread, seed, .25); q.p[:, 1] -= .006; o.append(q)
    else: y = flatway(r * (1 - .034 / min(w, h) * 1.2), True); q = running(y, L, L * .55, wd, .006, thread, seed); q.p[:, 1] -= .007; o.append(q)
    if spots_: o += [at(dot(q[2], spots_), (q[0], -.007, q[1])) for q in _spots(w, h, seed)]
    return fuse(o)
def _spots(w, h, seed): g = rng(seed); return [(w * x, h * z, min(w, h) * .13) for x, z in ((-.24, .22), (.22, .10), (-.08, -.24))]
def dot(r, col='cream', thread=None, n=9, thick=.008, seed=0):
    """a round of felt; thread: sewn on with a cross or, larger, with stitches round it"""
    g = rng(seed); A = np.arange(n) / n * TAU; q = r * (1 + g.uniform(-.06, .06, n)); P = np.concatenate([[[0, -thick * 1.25, 0]], np.stack([np.cos(A) * q * .86, A * 0 - thick, np.sin(A) * q * .86], 1), np.stack([np.cos(A) * q, A * 0, np.sin(A) * q], 1)]); k = np.arange(n); j = (k + 1) % n; s = Skin(P, np.concatenate([np.stack([k * 0, k + 1, j + 1], 1), np.stack([k + 1, k + 1 + n, j + 1 + n], 1), np.stack([k + 1, j + 1 + n, j + 1], 1)])); s = dye(s, col, 1.0); s.k[:] = .6
    if thread: o = [almonds([[-r * .34, 0, -r * .30 * d]], [[r * .34, 0, r * .30 * d]], [0, -1, 0], r * .20, .005, thread, out=thick * 1.2 + (d < 0) * .002, k=.9) for d in (1, -1)]; s = fuse([s, *o])
    return s
def button(r=.022, col='#c98a4e', thread=THREAD, n=10, rim=None):
    """a large button of turned wood or horn, a cross of thread in its middle"""
    s = crisp(turn([(r * .80, 0), (r, r * .20), (r * .96, r * .42), (r * .74, r * .48), (r * .60, r * .34), (0, r * .34)], n, col), 34); dye(s, dusky(C(col), .6), (np.hypot(s.p[:, 0], s.p[:, 1]) < r * .66) * .45); s = at(s, (0, 0, 0), (90, 0, 0)); o = [almonds([[-r * .30, 0, -r * .30 * d]], [[r * .30, 0, r * .30 * d]], [0, -1, 0], r * .20, r * .14, thread, out=r * .34 + (d < 0) * .001, k=.9) for d in (1, -1)]; s.k[:] = .4; return fuse([s, *o])
def toggle(L=.075, r=.013, col='#c98a4e', loop='#7a4636', wide=.055):
    """a wooden toggle lying across, in a loop of cord on both sides"""
    b = crisp(pipe([(-L / 2, 0, 0), (0, 0, 0), (L / 2, 0, 0)], [r * .62, r, r * .62], 7, 4, col, ends=('flat', 'flat')), 50); wood_(b, col, 3, 30); b.p[:, 1] -= r * .9; b.n = None; b = crisp(b, 50); o = [tent2([(x * L * .10, -.002), (x * (L * .5 + wide * .5), .014), (x * (L * .5 + wide), 0), (x * (L * .5 + wide * .5), -.014), (x * L * .10, .002)], .011, .007, loop, smooth=2) for x in (1, -1)]; return fuse([*o, b])
def bead_(r=.018, col='#c98a4e', n=7, m=5, sq=(1, 1, 1)): s = ball((0, 0, 0), (r * sq[0], r * sq[1], r * sq[2]), col, n, m); dye(s, sunny(C(col), 1), ss(.1, .9, s.p[:, 2] / r) * .5); s.k[:] = .4; return s
def pompom(r=.07, col='#f2b02e', n=44, seed=0, thick=.42, core=.80):
    """a bobble of wool: a ball bristling with short ends"""
    b = ball((0, 0, 0), r * core, dusky(C(col), .35), 9, 6, .06, seed); d = on_ball(n, seed); g = rng(seed); c = np.array([tone(C(col), g.uniform(.94, 1.10), 1, g.uniform(-7, 7)) for _ in range(len(d))]); t = unit(np.cross(d, g.normal(size=d.shape))); q = almonds(d * r * .60 - t * r * .30, d * r * .60 + t * r * .30, d, r * thick, r * .42, c, None, (.35, .35), k=.7, dark=.55, light=.5); return fuse([b, q])
def tassel(L=.11, r=.020, col='#f2b02e', head=None, n=7, cut=.02):
    """a tassel hanging down from the nought"""
    s = turn([(r * .95, -L), (r * 1.05, -L * .72), (r * .80, -L * .42), (r * .42, -L * .30), (r * .62, -L * .18), (r * .55, -L * .08), (r * .12, 0)], n * 2, col); th = np.round(np.arctan2(s.p[:, 1], s.p[:, 0]) / TAU * n * 2).astype(int); low = s.p[:, 2] < -L * .9; s.p[:, 2] -= np.where(low & (th % 2 == 0), cut * L * 6, 0); dye(s, dusky(C(col), .7), (th % 2 == 0) * ss(-L * .28, -L * .6, s.p[:, 2]) * .55); dye(s, head or col, ss(-L * .30, -L * .24, s.p[:, 2])); s.k[:] = .5; s.n = None; return s
def bow(w=.30, h=.17, col='#a33a86', tail=.26, seed=0, dark=None, stripes=None, thick=.055, knot=.040, tails=True, tw=.085):
    """a great knot: two loops full of air, a knot, two ends"""
    o = []; dk = dark or dusky(C(col), .7)
    for x in (1, -1):
        U = np.linspace(0, 1, 7); R_ = []
        for u in U: hh = h * (.16 + .84 * math.sin(min(1, u * 1.15) * math.pi / 2) ** .9) * (1 if u < .8 else 1 - (u - .8) * 1.9) / 2; yy = thick * math.sin(math.pi * min(1, .10 + u * .85)) ** .8; c0 = V(x * (knot * .5 + u * w / 2), -thick * .5, -.02 * u); t = np.arange(8) / 8 * TAU; R_.append(np.stack([c0[0] + 0 * t, c0[1] + np.sin(t) * yy, c0[2] + np.cos(t) * hh * (1 + .12 * np.cos(3 * t))], 1))
        s = loft(np.array(R_), col, (True, True)); s.normals(); m = s.p.mean(0); s.f = s.f[:, ::-1] if ((s.p - m) * s.n).sum() < 0 else s.f; s.n = None; s.normals()
        if stripes is not None: dye(s, stripes, (np.sin(np.abs(s.p[:, 0]) / w * 2 * TAU * 2.0) > .2) * .8)
        dye(s, dk, ss(knot * 2.0, knot * .6, np.abs(s.p[:, 0])) * .7); o.append(s)
        if tails: q = lock([V(x * .012, -.018, -.01), V(x * (.05 + .02 * (x > 0)), -.034, -tail * .45), V(x * .075, -.022, -tail * (1.0 if x > 0 else .84))], [tw * .45, tw * .9, tw * 1.05], [.012] * 3, (0, -1, 0), col, None, 5, .15, 6); dye(q, stripes if stripes is not None else dk, ss(-tail * .78, -tail * .80, q.p[:, 2]) * (.9 if stripes is not None else .5)); o.append(q)
    k = ball((0, -thick * .62, 0), (knot, thick * .75, knot * 1.15), col, 8, 6); dye(k, dk, (np.sin(k.p[:, 0] / knot * 5) > .5) * .4); return fuse([*o, k])
# ---------------------------------------------------------------- nets bent to a craft
def ribbed(N, amp=.006, each=1, r0=0, r1=None, paint=.8):
    """ribs along a net's rows: every other `each` columns stand out"""
    r1 = N.m if r1 is None else r1; k = np.arange(N.n) // each % 2; o = np.where(k == 0, 1.0, -1.0)[None] * ((np.arange(N.m) >= r0) & (np.arange(N.m) < r1))[:, None]; N.P = N.P + N.N * (o * amp)[..., None]; N._n = None; N.fold = np.where(o != 0, o * paint, N.fold); return N
def rolls(k, q=4, r0=0.0, r1=1.0):
    """rows for k fat rolls, q steps each: (rows 0..1, how far each stands out 0..1)"""
    t = np.linspace(0, 1, k * q + 1); return r0 + (r1 - r0) * t, np.abs(np.sin(math.pi * k * t)) ** .62
def rolled(N, o, amp=.03, paint=1.0):
    """a net blown up into rolls: o from rolls(), one for each row"""
    o = np.asarray(o, float)[:, None]; N.P = N.P + N.N * (o * np.broadcast_to(amp, o.shape))[..., None]; N._n = None; N.fold = np.broadcast_to((o * 1.7 - 1) * paint, (N.m, N.n)).copy(); return N
def weave(N, rows, key):
    """labels for a net's cells from words: each word is a row and runs round again and again; key: the letters in the order of the colours"""
    return np.array([[key.index(rows[min(i, len(rows) - 1)][k % len(rows[min(i, len(rows) - 1)])]) for k in range(N.nc)] for i in range(N.m - 1)])
def tuck(N, d=.014, rows=(0,)):
    """its first row drawn in, so that no edge stands open"""
    n = N.N.copy(); [N.P.__setitem__(r, N.P[r] - n[r] * d) for r in rows]; N._n = None; return N
# ---------------------------------------------------------------- the upper part
def bust(c, out=.020, tris=420, col='cream', z0=1.27, **k): return worn(c, body_(c, out, tris, z0=z0, col=col, **k))
def tent(c, prof, z0=1.338, snug=.026, **k):
    """what hangs from under his arms: prof [(z, half width, before, behind)], a small number lies close"""
    N = cone(c, Hang(c, prof, snug), z0, **k); return tuck(N, .012)
LONG = [(1.34, .1, .1, .1), (1.02, .1, .1, .1)]
def mark(N, ang, z, L=.062, turn=-28, thread='#ffd45a', out=.004): return N.on(needle(L, thread, turn), ang, z=z, out=out)
def markbody(c, side, xz, out=.028, L=.055, turn=-28, thread='#ffd45a'): return c.lay(needle(L, thread, turn), side, xz, out)
# ---------------------------------------------------------------- legs of their own
def shaft(c, sd, Z, O, n=14, sq=1.08):
    """rings round a shin (boots' shafts, stockings, leg warmers): heights and how far out (metres) from a boot's own shaft"""
    f = c.J[sd + 'Leg']; P = [ring_(.068 + .012 * ss(.12, .36, z) + o, (.068 + .012 * ss(.12, .36, z)) * sq + o, z, n, (f[0] * lerp(.93, .985, (z - .15) / .25), .016 + .012 * (z - .15) / .25), 0) for z, o in zip(Z, O)]; return Net(np.array(P), sd + 'Leg', True, True, np.arange(n) * 360 / n)
def legtube(c, prof, n=16, k=6, amp=.0, seed=0, sharp=.25):
    """his left trouser leg, wide: prof [(z, how wide: half, before and behind)] from above downward; twin() is the right one"""
    J = c.J; h, kn, an = J['LeftUpLeg'], J['LeftLeg'], J['LeftFoot']; zs = [an[2], kn[2], h[2]]; X = lambda z, i: np.interp(z, zs, [an[i], kn[i], h[i]]); Z = np.array([p[0] for p in prof]); r = np.array([p[1] for p in prof]); d = np.array([p[2] for p in prof]); th = np.arange(n) / n * 360; s, co = rad_(th); fo, pa = folds(n, len(Z), k, amp, seed, sharp, 1.0); P, Q = [], []
    for i, z in enumerate(Z): cx, cy = X(z, 0), X(z, 1) + .006; e = fo[i]; x = cx + s * (r[i] + e); x = np.maximum(x, .006 + .02 * (z < .60)); P.append(np.stack([x, cy - co * (d[i] + e), np.full(n, z)], 1)); Q.append(np.stack([cx + s * .070, cy - co * .070, np.full(n, z)], 1))
    P, Q = np.array(P), np.array(Q); W = c.wear(c.on(Q.reshape(-1, 3), 0.0, 4)); w = W[[c.m.ix('RightUpLeg')]].copy(); W[c.m.ix('LeftUpLeg')] += w[0]; W[c.m.ix('RightUpLeg')] = 0; N = Net(P, W, True, False, th); N.fold = pa; N.up = _in(N); return N
def _in(N): N._n = None; N.up = False; c = N.P.mean(1, keepdims=True); q = bool(((N.N * (N.P - c)).sum(-1)).mean() < 0); N._n = None; return q
def scallop(k, amp, sharp=.75):
    """a hem cut in round tongues, k of them: metres (or degrees) added at an angle"""
    return lambda q: amp * (1 - abs(math.sin(rad(q * k / 2))) ** sharp)
def tier(N, row, n, L, w, cols, h=.012, off=.10, seed=1, k0=0, k1=None, e=(.75, .70), odd=.12, out=.006, **q):
    """a row of rushes, broad threads laid side by side like thatch"""
    return fringe(N, row, n, L, w, cols[0], cols, out, k0, k1, seed, h, off=off, e=e, odd=odd, **q)
def satchel(w=.20, h=.17, d=.07, col='#fff4da', flap_='#ffd04a', thread='#e63c3c', btn='#c07a42', seed=0):
    """a bag hanging with its back at the nought (its face to -y): a flap, a button, long stitches"""
    b = box((w, d, h), .028, col, (2, 1, 2), (0, -d / 2, 0), belly=.10); b = crisp(b, 50); f = grid2(w * 1.08, h * .62, 3, 2, flap_, .014, seed, .03, .5); f = at(f, (0, -d * 1.02, h * .22), (6, 0, 0)); r = running(flatway([(-w * .47, h * .30), (-w * .45, -h * .22), (0, -h * .26), (w * .45, -h * .22), (w * .47, h * .30)]), .034, .022, .014, .007, thread, seed); r = at(r, (0, -d * 1.02 - .013, h * .22), (6, 0, 0)); u = at(button(.024, btn, thread), (0, -d * 1.02 - .014, h * .02)); return fuse([b, f, r, u])
def hung(c, s, h, ang, z, out=.0, W=None):
    """a stiff thing with its back at the nought, set against a skirt's surface h (a Hang) at an angle"""
    r = float(h.r(np.array([float(ang)]), np.array([float(z)]))[0]) + out; q = at(s, (r * math.sin(rad(ang)), .012 - r * math.cos(rad(ang)), z), (0, 0, ang)); sd = 'LeftUpLeg' if 20 < ang % 360 < 160 else 'RightUpLeg' if 200 < ang % 360 < 340 else None; return (q, c.m.share(q, W or ({'Hips': .65, sd: .35} if sd else {'Hips': 1.0})))
def ringed_(k, r0=0.0, r1=1.0, band_=.10):
    """rows for k rolls with a cord's breadth between them: (rows, how far out each stands, labels of the cells: 0 roll, 1 cord)"""
    T, o, l = [0.0], [0.0], []
    for i in range(k):
        for t, q in ((band_, .12), (.5, 1.0), (1 - band_, .12)): T.append((i + t) / k); o.append(q)
        l += [1, 0, 0]
    T.append(1.0); o.append(0.0); l.append(1); return r0 + (r1 - r0) * np.array(T), np.array(o), np.array(l)
def lantern(N, o, l, amp, cols, cordcol, k=.5, a_=None, **q):
    """a net of rolls: dark in the creases, bright on the bellies, a coloured cord between; cols: dark, middle, bright"""
    o, l = np.asarray(o, float), np.asarray(l); rolled(N, o, amp, 0); out = N.skin(cols[1], np.repeat(l[:, None], N.nc, 1), [cols[1], cordcol], fold=0, **q); s = (out[0] if isinstance(out, list) else out)[0]; v = o[s.src // N.n][:, None] * 1.0; d, m, b = (np.broadcast_to(C(z), s.p.shape) for z in cols); c = np.where(v < .5, mix(d, m, np.clip(v[:, 0] * 2, 0, 1)), mix(m, b, np.clip(v[:, 0] * 2 - 1, 0, 1))); s.c = np.where((s.lab == 0)[:, None], c, s.c); s.k[:] = k
    if a_ is not None: s.a = np.where(s.lab == 0, 1 - a_ * v[:, 0], 1.0)
    return out
def put(N, s, ang, row=None, z=None, out=.006):
    """a flat thing set stiffly on a net, flat against it and upright, however its rows run (N.on bends it with them): for dots on scalloped cloth"""
    k = a(N, ang) if getattr(N, 'ang', None) is not None else float(ang); row = float(np.interp(-z, -N.P[:, int(round(k)) % N.n, 2], np.arange(N.m))) if z is not None else row; w = along(N, [(k, max(0, row - .12)), (k, min(N.m - 1, row + .12))], 5); p, n, d, W = w.at(np.array([w.L / 2])); p, n, d = p[0], n[0], d[0]; up = V(0, 0, 1.0) if abs(n[2]) < .8 else -d; up = unit(up - n * (up @ n)); M = np.stack([np.cross(-n, up) * -1, -n, up], 1); M[:, 0] *= np.sign(np.linalg.det(M)); s = copy(s); s.p = s.p @ M.T + p + n * out; s.n = None; s.normals(); return (s, W if isinstance(W, str) else np.repeat(W[:, :1], len(s.p), 1))
