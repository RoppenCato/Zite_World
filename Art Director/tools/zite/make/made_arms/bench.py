"""The bench: what the 72 weapons MADE BY HAND are put together from (docs/made-gear.md). from bench import *     brings the smithy (weapons/arms.py) and zw too; same grip, axes and sides as there.
Run: python tools/zite/bl.py tools/zite/make/made_arms/run.py 02,03 [sword,staff] [try]       each tier is a file m01.py .. m12.py with a function for every kind; it gives (skin, tip)
All that lies on a flat side is made for -y and laid on both with two(s).
  metal    beaten(outline, thick, ..)  a plate in flat dents like a copper pan;  ground(outline, ..)  a blade with a ground edge;  scratch(b, P, n, L)  file marks on it;  studs([(x, z)], r, y)  domed rivets;  roll(P, r)  a rolled edge
  flat     raised(outline, y, h)  a shape lying on a side;  patch(outline, y, col)  one in other stuff, stitched on;  seam(P, y, n)  long stitches along a line, cross=: across it;  stitch3(A, B, N)  the same anywhere
  cloth    quilted(outline, (w, h), puff)  padded lozenges;  tassel  pom  bow_knot  cable (knitted)
  wood     lathe(profile, col)  turned;  banded(profile, cols)  each step in its own colour;  gored(profile, cols)  each gore;  staves(outline, n, ..)  boards cut to an outline;  scales(z0, z1)  a riveted wooden handle;  tool(z0, z1)  a turned one
  cord     whip(z0, z1, r or (w, d))  wound round a grip, haft or blade;  cord(P, r)  a laid rope;  basket(profile, stakes)  woven round;  mat(half width, ..)  woven flat
  marks    smith(x, z, y, r)  the stamped hammer;  quill(x, z, y, r)  the scribe's quill
  light    lamp(col)  honest light only: a flame, a coal, a chip of Zite: zite(r)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'weapons')]
from arms import *
import arms
_oa = on_arm
def on_arm(s, *a, **k):
    if isinstance(s, (list, tuple)): s = fuse(s)
    if os.environ.get('V'): print('   shield', len(s.f))
    return _oa(s, *a, **k)
sys.path.insert(0, HERE)
LIT, FLAME = '#ffd06a', '#fff2a8'
METAL.update(copper=('#8a2f48', '#d9603a', '#ff9d62', '#ffeccb'), tin=('#5a5f9c', '#a9b2d8', '#e4e6f6', '#ffffff'), bright=('#3b4fa4', '#7f9ade', '#bcd0f6', '#ffffff'), redcopper=('#8a2f48', '#e0653c', '#ff9f6c', '#ffe9c8'), black=('#2a2350', '#494a86', '#8a8fc6', '#e4e2ff'), violetiron=('#2c1f62', '#54409e', '#9583da', '#e9dcff'), enamel=('#0d6f8c', '#19b9b4', '#6df0dc', '#f2fffb'))
# ---------------------------------------------------------------- skins
def split(s, cols):
    """each face its own colour, with clean borders; call crisp() after"""
    i = s.f.ravel(); q = Skin(s.p[i], np.arange(len(i)).reshape(-1, 3)); q.a, q.w, q.k = s.a[i], s.w[i], s.k[i]; q.c = np.repeat(np.asarray(cols, float), 3, 0); q.n = None; return q
def tidy(s):
    """corners alike in place, look and colour made one"""
    if s.n is None: s.normals()
    k = np.concatenate([np.round(s.p / 1e-5), np.round(s.n * 60), np.round(s.c * 255), np.round(s.a[:, None] * 99)], 1).astype(np.int64); _, u, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); q = Skin(s.p[u], inv.ravel()[s.f]); q.c, q.a, q.w, q.k, q.n = s.c[u], s.a[u], s.w[u], s.k[u], s.n[u]; return q
def cols_(L): return np.array([C(c) for c in L])
def _faces(m, n, N, foot=True):
    j = np.arange(N); q = m * n * 2; return np.where(j < q, (j % (m * n)) // n, np.where((j < q + n) & foot, 0, m - 1)), np.where(j < q, j % n, (j - q) % n)
def banded(prof, cols, n=12, ang=42, sq=(1, 1), bump=None):
    """turned, each step of the profile in its own colour (cols: one for each step, or fewer: they come round again; a name that is a METAL is painted as metal)"""
    if prof[0][1] > prof[-1][1]: cols = [cols[i % len(cols)] for i in range(len(prof) - 1)][::-1]; prof = prof[::-1]
    s = turn(prof, n, 'white', sq, bump); row, _ = _faces(len(prof) - 1, n, len(s.f), prof[0][0] > .002); g = [cols[i % len(cols)] for i in range(len(prof) - 1)]; c = cols_([q if isinstance(q, str) and q.startswith('#') or q in PAL and q not in METAL else '#ffffff' for q in g]); s = crisp(split(s, c[row]), ang)
    for q in {q for q in g if q in METAL}: z = [(prof[i][1], prof[i + 1][1]) for i in range(len(g)) if g[i] == q]; m = (s.c > .999).all(1) & np.any([(s.p[:, 2] >= min(a, b) - 1e-6) & (s.p[:, 2] <= max(a, b) + 1e-6) for a, b in z], 0); metal(s, q, m.astype(float))
    return tidy(s)
def gored(prof, cols, n=12, per=1, ang=60, sq=(1, 1), bump=None, shift_=0, step=0):
    """turned, each gore (per: so many sides) in its own colour; step: each row moves on by so many"""
    prof = prof if prof[0][1] <= prof[-1][1] else prof[::-1]; s = turn(prof, n, 'white', sq, bump); row, k = _faces(len(prof) - 1, n, len(s.f), prof[0][0] > .002); return tidy(crisp(split(s, cols_(cols)[((k + shift_) // per + row * step) % len(cols)]), ang))
def cosy(s, col, k=.5, f=60, seed=0): return dye(s, col, noise(s.p[:, 0] * f + seed, s.p[:, 1] * f, s.p[:, 2] * f) * k)
# ---------------------------------------------------------------- metal
def beaten(o, thick, edge=.012, lip=.5, cell=.05, deep=.004, kind='copper', face=None, rim=None, holes=(), much=.5, relief=None, ang=27, seed=0, shine=.30):
    """a plate beaten in flat dents, like a copper pan; cell: how far the blows lie apart"""
    o = np.asarray(o, float)[:, :2]; lo = o.min(0); hx_ = cell / 1.72
    def rel(x, z, d):
        r = np.round((z - lo[1]) / (hx_ * .87)); a = np.round((x - lo[0] - np.mod(r, 2) * hx_ / 2) / hx_) - np.floor(r / 2); c = np.mod(a - r, 3) == 0; return np.where(c, -deep * (.6 + .8 * noise(x * 40 + seed, z * 40)), deep * .3) * ss(edge * .9, edge + hx_ * .3, d) + (relief(x, z, d) if relief else 0)
    def low(x, z): r = np.round((z - lo[1]) / (hx_ * .87)); a = np.round((x - lo[0] - np.mod(r, 2) * hx_ / 2) / hx_) - np.floor(r / 2); return (np.mod(a - r, 3) == 0) & (np.abs(z - lo[1] - r * hx_ * .87) < hx_ * .06)
    s = plate(o, thick, edge, lip, holes, hx_, rel, ang=ang); s.rim = ((np.abs(s.n[:, 1]) < math.cos(math.radians(21))) & (s.d < edge * 1.02)).astype(float); steel_(s, kind, face, rim, much, .8); m = (s.d > edge * 1.05).astype(float); v = .55 + .9 * noise(s.p[:, 0] * 31 + seed, s.p[:, 2] * 31); L_ = low(s.p[:, 0], s.p[:, 2]); s.c = np.where((m * L_)[:, None] > 0, dusky(s.c, .55 * v), np.where(m[:, None] > 0, sunny(s.c, .5 * v), s.c)); return sheen(s, seed, shine, 5) if shine else s
def ground(o, thick=.034, edge=.024, kind='bright', face='#5b75cc', rim='#eaf3ff', lip=.12, grid=.06, much=.66, holes=(), seed=1, shine=.32, dent=0.0, cell=.06, **k):
    """a blade: its face a tone deeper, its edge ground bright; dent: how deep the hammer's marks stay in the face"""
    if dent: return beaten(o, thick, edge, lip, cell, dent, kind, face, rim, holes, much, seed=seed, shine=shine)
    return sheen(steel_(plate(o, thick, edge, lip, holes, grid, **k), kind, face, rim, much, .85), seed, shine, 4.5)
def along(P, n, off=.5):
    """n places spread along a line of points: (places, directions)"""
    P = np.asarray(P, float)[:, :2]; d = np.linalg.norm(np.diff(P, axis=0), axis=1); c = np.concatenate([[0], np.cumsum(d)]); t = (np.arange(n) + off) / n * c[-1]; f = lambda t: np.stack([np.interp(t, c, P[:, i]) for i in (0, 1)], 1); e = c[-1] * .004; return f(t), unit(f(np.minimum(t + e, c[-1])) - f(np.maximum(t - e, 0)))
def flats(A, B, w, top, lift, col, mixin=.7):
    """flat strokes from A to B (x, z) a hair above a face"""
    A, B = np.asarray(A, float), np.asarray(B, float); D = unit(B - A); N = np.stack([-D[:, 1], D[:, 0]], 1) * w / 2; q = np.stack([A + N, A - N, B - N * .5, B + N * .5], 1).reshape(-1, 2); y = top(q[:, 0], q[:, 1]) if callable(top) else np.full(len(q), top); p = np.stack([q[:, 0], -(y + lift), q[:, 1]], 1); i = np.arange(len(A))[:, None] * 4; f = np.concatenate([i + [0, 1, 2], i + [0, 2, 3]]); s = paint_(Skin(p, f), col); s.normals()
    if s.n[:, 1].mean() > 0: s.f = s.f[:, ::-1]; s.normals()
    s.a[:] = 1; return s
def scratch(b, P, n=9, L=.022, slant=35, w=.0045, col='white', lift=.0012):
    """the file's marks: short slanting strokes along a line (x, z) on both sides of a plate"""
    A, D = along(P, n); c, s = math.cos(math.radians(slant)), math.sin(math.radians(slant)); E = np.stack([D[:, 0] * c - D[:, 1] * s, D[:, 0] * s + D[:, 1] * c], 1); k = (.7 + .6 * noise(np.arange(n) * 1.7, 3.1))[:, None]; return two(flats(A - E * L / 2 * k, A + E * L / 2 * k, w, b.top, lift, col))
def studs(L, r=.011, y=0.0, kind='brass', h=.62, n=6, col=None):
    """domed rivet heads on the side -y; L: (x, z) or (x, z, y)"""
    A = np.arange(n) / n * TAU; o = []
    for q in L:
        x, z = q[:2]; yy = q[2] if len(q) > 2 else (float(y(x, z)) if callable(y) else y); R_ = [(1, -.12), (.80, .62), (0, 1)]; p = [(x + math.cos(a) * r * k, -(yy + r * h * u), z + math.sin(a) * r * k) for k, u in R_[:2] for a in A] + [(x, -(yy + r * h), z)]; f = []
        for i in range(n): j = (i + 1) % n; f += [(i, j, j + n), (i, j + n, i + n), (i + n, j + n, 2 * n)]
        o.append(Skin(np.array(p), f))
    s = fuse(o); paint_(s, col or 'gold'); s.normals(); return s if col else steel_(s, kind)
def ringp(r, n=16, c=(0, 0), k=1.0, a0=0.0): q = circle(r, n, c, k, a0); return np.concatenate([q, q[:1]])
def roll(P, r=.012, kind='brass', n=6, seg=None, closed=False, col=None, y=0.0):
    """a rolled edge along (x, z) points"""
    P = np.asarray(P, float)[:, :2]; P = np.concatenate([P, P[:1]]) if closed else P; Y = np.array([y(*q) if callable(y) else y for q in P]); Q = np.stack([P[:, 0], -Y, P[:, 1]], 1); s = pipe(Q, r, n, seg or len(P) - 1, col or 'gold', None, (0, 1, 0), ends=(None, None) if closed else ('round', 'round')); return s if col else steel_(s, kind)
def hoop(r, w, c=(0, 0, 0), rr=(90, 0, 0), n=16, m=5, kind='brass', k=(1, 1, 1), col=None, a0=0, a1=360):
    """a ring of wire; as it is it stands in the x-z plane"""
    T = np.radians(np.linspace(a0, a1, n + 1)); P = np.stack([np.cos(T) * r, np.sin(T) * r, T * 0], 1); full = abs(a1 - a0) >= 360; s = pipe(P, w, m, n, col or 'gold', None, (0, 0, 1), ends=(None, None) if full else ('round', 'round')); s = s if col else steel_(s, kind); return at(s, c, rr, k)
def washer(r, h, y=0.0, kind='brass', n=14, r0=None, x=0, z=0, col=None, dome=0.0):
    """a turned disc lying on the side -y, h thick; dome: how much higher its middle; r0: open in the middle"""
    P = [(r, -.002), (r, h * .6), (r * .92, h)] + ([(r0 or 0, h + dome)] if not r0 else [(r0, h), (r0 * .96, h * .3)]); s = crisp(loft(turn_rings(P, n), col or 'gold', (False, False)) if r0 else turn(P, n, col or 'gold'), 36); s = s if col else steel_(at(s, (0, 0, 0), (90, 0, 0)), kind); s = s if not col else at(s, (0, 0, 0), (90, 0, 0)); return at(s, (x, -y, z))
# ---------------------------------------------------------------- things lying on a side
def raised(o, y=0.0, h=.006, edge=None, lip=.35, col='copper', kind=None, holes=(), grid=0, face=None, rim=None, relief=None, ang=24, much=.5):
    """a flat shape lying on the side -y at the height y (a number or top(x, z)), h thick; it has no back"""
    q = plate(o, 2 * h, edge or h, lip, holes, grid, relief, ang=ang); q.p[:, 1] = np.minimum(q.p[:, 1], .003); f = q.f[(q.p[q.f][:, :, 1] < .0029).any(1)]; u, inv = np.unique(f, return_inverse=True); s = Skin(q.p[u], inv.reshape(-1, 3)); s.n, s.rim, s.d = q.n[u], q.rim[u], q.d[u]; paint_(s, col)
    if kind: steel_(s, kind, face, rim, much)
    elif rim: dye(s, rim, s.rim * .8)
    Y = y(s.p[:, 0], s.p[:, 2]) if callable(y) else y; s.p[:, 1] -= Y; t = q.top; s.top = lambda x, z: t(x, z) + (y(x, z) if callable(y) else y); return s
def stitch3(A, B, N, w=.008, h=.004, col='cream', sink=.0015):
    """raised stitches from A to B [k, 3], N the way out"""
    A, B = np.atleast_2d(np.asarray(A, float)), np.atleast_2d(np.asarray(B, float)); N = unit(np.broadcast_to(np.asarray(N, float), A.shape)); D = B - A; S = unit(np.cross(unit(D), N)) * w / 2; A, B = A - N * sink, B - N * sink; p = np.stack([A + S, A - S, B - S, B + S, A + D * .2 + N * (h + sink), B - D * .2 + N * (h + sink)], 1).reshape(-1, 3); i = np.arange(len(A))[:, None] * 6; f = np.concatenate([i + t for t in ([0, 1, 4], [1, 2, 5], [1, 5, 4], [2, 3, 5], [3, 0, 4], [3, 4, 5])]); s = paint_(Skin(p, f), col); s.normals()
    if (s.n[4::6] * N).sum(1).mean() < 0: s.f = s.f[:, ::-1]; s.normals()
    return s
def seam(P, y=0.0, n=8, w=.008, col='cream', gap=.42, h=.004, cross=None, slant=0, wob=.12):
    """long uneven stitches along (x, z) points; cross: they lie across the line, so long; slant: turned so many degrees"""
    A, D = along(P, n); g = rng(n); L = np.linalg.norm(np.diff(np.asarray(P, float)[:, :2], axis=0), axis=1).sum() / n * (1 - gap); E = D if cross is None else np.stack([-D[:, 1], D[:, 0]], 1); L = L if cross is None else cross; a = np.radians(slant + g.uniform(-1, 1, n) * wob * 60); E = np.stack([E[:, 0] * np.cos(a) - E[:, 1] * np.sin(a), E[:, 0] * np.sin(a) + E[:, 1] * np.cos(a)], 1); k = (L / 2 * g.uniform(1 - wob, 1 + wob, n))[:, None]; f = lambda q: np.stack([q[:, 0], -(y(q[:, 0], q[:, 1]) if callable(y) else np.full(n, float(y))), q[:, 1]], 1); return stitch3(f(A - E * k), f(A + E * k), (0, -1, 0), w, h, col)
def closed_(o): o = np.asarray(o, float)[:, :2]; return np.concatenate([o, o[:1]])
def patch(o, y=0.0, col='coral', thread='cream', n=9, h=.005, w=.007, L=.022, kind=None, rivets=None, **k):
    """a patch in other stuff, stitched on with long stitches over its edge (or riveted: rivets a METAL)"""
    o = np.asarray(o, float)[:, :2]; s = raised(o, y, h, h, .3, col, kind, **k); i = closed_(inset(o, .004)); yy = (lambda x, z: y(x, z) + h * .5) if callable(y) else y + h * .5
    if rivets: A, _ = along(closed_(inset(o, .013)), n); return [s, studs(A, .0075, (lambda x, z: y(x, z) + h * .9) if callable(y) else y + h * .9, rivets)]
    return [s, seam(i, yy, n, w, thread, cross=L, h=.004)]
# ---------------------------------------------------------------- the makers' marks
def smith(x, z, y=0.0, r=.016, disc='brass', ham='#3a2a6a', a=18):
    """the smith's stamp: a small hammer on a round of metal"""
    k = r * .80; o = np.array([(.17, -1.0), (.17, .22), (.78, .22), (.78, .72), (-.62, .72), (-.88, .47), (-.62, .22), (-.17, .22), (-.17, -1.0)]) * k + [0, k * .12]; return fuse([washer(r, r * .30, y, disc, 12, x=x, z=z), at(raised(o, 0, r * .16, r * .08, .5, ham), (x, -(y + r * .28), z), (0, a, 0))])
def quill(x, z, y=0.0, r=.016, disc='gold', col='#fff6dc', a=28):
    """the scribe's mark: a quill on a round"""
    k = r * .92; o = np.array([(-.03, -1.0), (.05, -.55), (.30, -.30), (.42, .10), (.36, .55), (.06, 1.0), (-.20, .62), (-.30, .20), (-.10, .10), (-.27, -.08), (-.05, -.50)]) * k; return fuse([washer(r, r * .30, y, disc, 12, x=x, z=z), at(raised(o, 0, r * .16, r * .08, .5, col), (x, -(y + r * .28), z), (0, a, 0))])
# ---------------------------------------------------------------- cloth and wool
def sheet(o, pts, front, back=0.0, col='violet', backcol=None, ang=60, holes=()):
    """a thing with an outline and corners of one's own: front(x, z, d) how far it swells to -y, d the way to the edge; its back is flat at +back"""
    L = [np.asarray(q, float)[:, :2] for q in (o, *holes)]; A, B = arms._seg(L); P, E, n0 = [], [], 0
    for q in L: n = len(q); P.append(q); E += [(n0 + i, n0 + (i + 1) % n) for i in range(n)]; n0 += n
    pts = np.asarray(pts, float); pts = pts[arms._in(pts, A, B)]; pts = pts[arms._dist(pts, A, B) > .010]; P.append(pts); P = np.concatenate(P); r = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1e-3); v = np.array([tuple(q) for q in r[0]]); f = np.array(r[2], int); f = f[arms._in(v[f].mean(1), A, B)]; u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = np.where((a > 0)[:, None], f, f[:, ::-1]); f = f[np.abs(a) > 1e-9]; d = arms._dist(v, A, B); top = lambda x, z: front(np.asarray(x, float), np.asarray(z, float), arms._dist(np.stack(np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))), 1), A, B)); n = len(v); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = {(i, j) for i, j in e.tolist()}; rim = np.array([(i, j) for i, j in e.tolist() if (j, i) not in key])
    p = np.concatenate([np.stack([v[:, 0], -front(v[:, 0], v[:, 1], d), v[:, 1]], 1), np.stack([v[:, 0], np.full(n, back), v[:, 1]], 1)]); a, b = rim.T; F = np.concatenate([f, f[:, ::-1] + n, np.stack([b, a, a + n], 1), np.stack([b, a + n, b + n], 1)]); c = np.where((np.arange(len(p)) < n)[:, None], C(col), C(backcol or col)); s = Skin(p, F); s.c = c; s = crisp(s, ang); s.top = lambda x, z: (lambda q: q if np.ndim(x) or np.ndim(z) else float(np.ravel(q)[0]))(top(x, z)); return s
def quilted(o, cell=(.13, .16), puff=.022, base=.014, back=.012, col='navy', backcol='leather', light=None, deep=None, step=3, c=(0, 0), edge=.03, thread=None, tw=.007):
    """padded lozenges, soft and round to the edge; thread: long stitches in the seams"""
    o = np.asarray(o, float)[:, :2]; w, h = cell; lo, hi = o.min(0) - c, o.max(0) - c; m = int(max(np.abs([lo, hi]).max() * (1 / w + 1 / h) + 1, 1) * step); I, J = np.meshgrid(np.arange(-m, m + 1), np.arange(-m, m + 1)); u, v = I.ravel() / step, J.ravel() / step; pts = np.stack([(u + v) * w / 2 + c[0], (u - v) * h / 2 + c[1]], 1); pts = pts[(pts > o.min(0)).all(1) & (pts < o.max(0)).all(1)]
    uv = lambda x, z: ((x - c[0]) / w + (z - c[1]) / h, (x - c[0]) / w - (z - c[1]) / h); H = lambda x, z: (np.abs(np.sin(np.pi * uv(x, z)[0]) * np.sin(np.pi * uv(x, z)[1])) + 1e-9) ** .5
    s = sheet(o, pts, lambda x, z, d: base * .4 + (base * .6 + puff * H(x, z)) * ss(0, edge, d) ** .6, back, col, backcol); f = s.n[:, 1] < .5; q = H(s.p[:, 0], s.p[:, 2]); dye(s, light or sunny(C(col), .9), ss(.55, 1, q) * f * .7); dye(s, deep or dusky(C(col), 1), ss(.35, 0, q) * f * .8)
    if thread is None: return s
    A, B = [], []; k = int(m / step) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            for a, b in (((i, j + .18), (i, j + .82)), ((i + .18, j), (i + .82, j))): A.append(((a[0] + a[1]) * w / 2 + c[0], (a[0] - a[1]) * h / 2 + c[1])); B.append(((b[0] + b[1]) * w / 2 + c[0], (b[0] - b[1]) * h / 2 + c[1]))
    A, B = np.array(A), np.array(B); sg = arms._seg([o]); ok = np.all([arms._in(q, *sg) & (arms._dist(q, *sg) > edge * .8) for q in (A, B)], 0); A, B = A[ok], B[ok]; y3 = lambda q: np.stack([q[:, 0], -s.top(q[:, 0], q[:, 1]) - .001, q[:, 1]], 1); t = fuse([s, stitch3(y3(A), y3(B), (0, -1, 0), tw, .004, thread)]); t.top = s.top; return t
def tassel(p, L=.10, r=.020, col='red', head='gold', n=10, lean=(0, 0), tip=None):
    """a tassel hanging from p"""
    A = np.arange(n) / n * TAU; z = np.array([0, -.10, -.35, -1]) * L; R_ = []
    for i, (q, k) in enumerate(((0, .35), (0, .62), (1, .80), (1, 1.0))): w = np.where(np.arange(n) % 2, 1.12, .84) if q else 1; dz = np.where(np.arange(n) % 2, 0, .05 * L) if i == 3 else 0; R_.append(np.stack([np.cos(A) * r * k * w + lean[0] * z[i], np.sin(A) * r * k * w + lean[1] * z[i], z[i] + dz + 0 * A], 1))
    s = loft(np.array(R_[::-1]), col, (False, True)); q = np.hypot(s.p[:, 0] - lean[0] * s.p[:, 2], s.p[:, 1] - lean[1] * s.p[:, 2]); dye(s, dusky(C(col), 1), (np.arange(len(s.p)) % n % 2 == 0) * .55); dye(s, tip or sunny(C(col), 1), ss(-.5 * L, -L, s.p[:, 2]) * .45); s = crisp(s, 50); b = ball((0, 0, .010), (r * .62, r * .62, r * .55), head if head in PAL else 'gold', 7, 5); b = steel_(b, head) if head in METAL else paint_(b, head); return at(fuse([s, b]), p)
def pom(c, r, col='cream', n=10, m=7, seed=0):
    """a bobble of wool"""
    s = ball((0, 0, 0), r, col, n, m, .10, seed); s.normals(); k = np.round(noise(s.p[:, 0] / r * 5 + seed, s.p[:, 1] / r * 5, s.p[:, 2] / r * 5) * 3) / 3; dye(s, sunny(C(col), 1), ss(.5, 1, k) * .7); dye(s, dusky(C(col), 1), ss(.5, 0, k) * .5); s.p = s.p * (1 + (k - .5) * .16)[:, None]; return at(s, c)
def bow_knot(c, w, col='red', deep=None, y=0.0, tails=True, th=.022):
    """a tied bow on the side -y"""
    L = []
    for x in (1, -1):
        s = pipe([(0, 0, 0), (x * w * .28, -.006, w * .20), (x * w * .52, -.004, w * .10), (x * w * .50, 0, -w * .10), (x * w * .24, -.004, -w * .10), (0, 0, 0)], [w * .06, w * .10, w * .12, w * .12, w * .10, w * .06], 6, 10, col, .5, (0, 1, 0), ends=(None, None)); L.append(s)
        if tails: L.append(crisp(pipe([(0, -.002, 0), (x * w * .14, -.004, -w * .28), (x * w * .26, 0, -w * .60)], [w * .06, w * .09, w * .10], 5, 4, col, .35, (0, 1, 0), ends=(None, 'flat')), 50))
    L.append(ball((0, -.008, 0), (w * .11, w * .10, w * .11), deep or col, 7, 5)); s = fuse(L); dye(s, deep or dusky(C(col), 1), ss(w * .26, 0, np.hypot(s.p[:, 0], s.p[:, 2])) * .5); return at(s, (c[0], -y - th * .5, c[1]))
def cable(P, r, col='lilac', deep=None, n=5, turns=None, up=(0, 1, 0), light=None):
    """a knitted cable: two thick strands twisted, along points"""
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); t = turns or max(1, round(L / (r * 7))); m = int(t * 6) + 1; T = np.linspace(0, 1, m); Q = np.array([spline(P, u) for u in T]) if len(P) > 2 else P[0] + (P[1] - P[0]) * T[:, None]; D = unit(np.gradient(Q, axis=0)); U = np.asarray(up, float); U = unit(U - D * (D @ U)[:, None]); S = np.cross(D, U); o = []
    for k in (0, 1): a = T * t * math.pi + k * math.pi; q = Q + S * (np.cos(a) * r * .85)[:, None] - U * (np.sin(a) * r * .5)[:, None]; s = pipe(q, r * .78, n, m - 1, col, ends=('round', 'round')); o.append(s)
    s = fuse(o); s.normals(); dye(s, light or sunny(C(col), 1), ss(.3, 1, -(s.n @ np.asarray(up, float))) * .4); return s
# ---------------------------------------------------------------- wood
def grain(s, col='wood', seed=0, axis=2, f=16, k=.6):
    paint_(s, col); streaks(s, sunny(C(col), 1), seed, axis, f, .42, .1, k); streaks(s, dusky(C(col), .8), seed + 5, axis, f, .38, .1, k); return s
def lathe(prof, col='wood', n=12, seed=0, ang=40, sq=(1, 1), f=16, bump=None): prof = prof if prof[0][1] <= prof[-1][1] else prof[::-1]; return grain(crisp(turn(prof, n, col, sq, bump), ang), col, seed, 2, f)
def pole(z0, z1, r, col='wood', n=8, seed=0, rings=(), ringcol=None, seg=8, bow=(0, 0), taper=1.0):
    """a turned pole: straight, slightly swelling; rings: heights of turned beads, in ringcol"""
    T = np.linspace(0, 1, seg + 1); P = [(r * lerp(1, taper, t) * (1 + .10 * math.sin(math.pi * t)), z0 + (z1 - z0) * t) for t in T]; s = grain(turn(P, n, col), col, seed, 2, 20); s.normals(); L = [s]
    for z in rings: k = np.interp(z, [q[1] for q in P], [q[0] for q in P]); L.append(banded([(k * .9, z - .016), (k * 1.32, z - .008), (k * 1.32, z + .008), (k * .9, z + .016)], [ringcol or col], n, 60))
    return fuse(L)
def staves(o, n, thick=.026, cols=('wood',), gap=.004, edge=.006, horiz=False, seed=0, wob=.12, y=None, f=9):
    """boards laid side by side and cut to an outline together; cols come round; wob: how uneven their widths; gives a list"""
    o = np.asarray(o, float)[:, :2]; ax = 1 if horiz else 0; g = rng(seed); lo, hi = o[:, ax].min(), o[:, ax].max(); w = 1 + g.uniform(-wob, wob, n) * 2; x = lo + np.concatenate([[0], np.cumsum(w)]) / w.sum() * (hi - lo); L = []
    def clip(P, v, sg):
        r = []
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; ia, ib = (a[ax] - v) * sg >= 0, (b[ax] - v) * sg >= 0
            if ia: r.append(a)
            if ia != ib: t = (v - a[ax]) / (b[ax] - a[ax]); r.append(a + (b - a) * t)
        return np.array(r)
    for i in range(n):
        q = clip(clip(o, x[i] + gap / 2, 1), x[i + 1] - gap / 2, -1); q = q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > .002]
        if len(q) < 3: continue
        c = tone(C(cols[i % len(cols)]), g.uniform(.94, 1.05), g.uniform(.95, 1.08), g.uniform(-5, 5)); s = grain(plate(q, thick * g.uniform(.9, 1.12), edge, .5, grid=0), c, seed + i, 0 if horiz else 2, f); L.append(at(s, (0, y[i % len(y)] if y else 0, 0)))
    return L
def scales(z0, z1, w=.048, t=.040, col='redwood', tang='bright', rivet='brass', seed=0, n=3, shape='belly', back=0.0):
    """a handle of two wooden scales riveted over the blade's own tang, as on a good knife"""
    L = z1 - z0; h = w / 2; S = {'belly': [(1.0, .62), (.94, .80), (1.02, 1.0), (1.18, 1.10), (.96, .92)], 'beak': [(1.5, .5), (.90, .78), (1.08, 1.0), (1.05, 1.05), (.95, .95)], 'straight': [(1.1, 1.1), (1, 1), (1.05, 1.05), (1, 1), (1, 1)]}[shape]; Z = [0, .22, .5, .78, 1]; o = path([(a * h, z0 + L * q, 1 if q in (0, 1) else 0) for (a, b), q in zip(S, Z)] + [(-b * h, z0 + L * q, 1 if q in (0, 1) else 0) for (a, b), q in list(zip(S, Z))[::-1]], 3); o = o + [back, 0]
    g = grain(plate(o, t, .013, .45, grid=0, ang=40), col, seed, 2, 26); k = steel_(plate(inset(o, -.0045), t * .30, .002, .9, grid=0), tang); r = two(studs([(back * 1.0 + .001, z0 + L * q) for q in np.linspace(.16, .84, n)], .0085, t / 2 - .0015, rivet)); return [g, k, r]
def tool(z0, z1, r=.024, col='redwood', n=10, seed=0, ring=None, sq=(1, .92)):
    """a turned handle, like a chisel's; ring: the colour of a painted line round its belly"""
    L = z1 - z0; P = [(r * .55, z0), (r * .98, z0 + L * .05), (r * 1.16, z0 + L * .20), (r * 1.14, z0 + L * .36), (r * .96, z0 + L * .56), (r * .90, z0 + L * .70), (r * 1.06, z0 + L * .86), (r * .92, z1)]; s = [lathe(P, col, n, seed, 50, sq, 24)]
    if ring: s += [banded([(r * 1.13, z0 + L * .24), (r * 1.20, z0 + L * .27), (r * 1.20, z0 + L * .31), (r * 1.12, z0 + L * .34)], [ring], n, 60, sq)]
    return s
# ---------------------------------------------------------------- cord, reed, rope
def whip(z0, z1, r, cw=.0075, col='rope', col2=None, every=3, n=8, k=2.6, tilt=.10, c=(0, 0), light=None):
    """cord wound round, turn beside turn; r: a radius, or (width, depth) for a flat thing; col2: every so-many-th turn in another colour"""
    m = max(1, int(round((z1 - z0) / (2 * cw)))); cw = (z1 - z0) / (2 * m); sec = oval(2 * r, 2 * r, n) if np.ndim(r) == 0 else oval(r[0], r[1], n, k, math.pi / n if k > 3 else 0); N = unit(sec); R_, cl = [], []; a, b = C(col), C(col2 or col)
    for i in range(m):
        for u, z in ((.10, .12), (1.0, .55), (1.0, 1.45), (.10, 1.88)) if cw > .017 else ((.30, .06), (1.0, 1.0)):
            q = sec + N * cw * u; R_.append(np.stack([q[:, 0] + c[0], q[:, 1] + c[1], z0 + cw * (2 * i + z) + tilt * q[:, 0]], 1)); w = b if col2 and i % every == every - 1 else a; cl.append(dusky(w, .9) if u < .5 else sunny(w, .35))
    q = sec + N * cw * .05; R_.append(np.stack([q[:, 0] + c[0], q[:, 1] + c[1], z1 + tilt * q[:, 0]], 1)); cl.append(dusky(a, .9)); s = loft(np.array(R_), col); s.c = np.concatenate([np.repeat(np.array(cl), n, 0), [cl[0], cl[-1]]]); return s
def cord(P, r=.010, col='rope', deep=None, n=6, pitch=5.0, ends=('round', 'round'), seg=None, up=(0, 0, 1)):
    """a laid rope along points: two strands seen turning"""
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); t = max(1, L / (r * pitch)); m = seg or max(3, int(t * 3)); s = pipe(P, r, n, m, col, None, up, ends=ends, bump=lambda u, a: .16 * np.cos(2 * a - u * t * TAU)); T = np.linspace(0, 1, m + 1); A = np.arange(n) / n * TAU; w = np.concatenate([np.cos(2 * A - u * t * TAU) for u in T]); k = 1 if ends[0] == 'round' else 0; w = np.concatenate([np.zeros(n * k), w, np.zeros(n) if ends[1] == 'round' else [], np.zeros(2)]); w = w[:len(s.p)] if len(w) >= len(s.p) else np.pad(w, (0, len(s.p) - len(w))); dye(s, deep or dusky(C(col), 1), ss(0, -1, w) * .8); dye(s, sunny(C(col), 1), ss(.2, 1, w) * .5); return s
def basket(prof, stakes=16, rows=8, a=.006, cols=('straw',), stake='wood', rs=.006, lift=.006, sq=(1, 1), ribs=True, caps=(True, True)):
    """woven round: a profile [(radius, z)] from below upward, `rows` rushes going in and out past the stakes"""
    P = np.asarray(prof, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); f = lambda t: (np.interp(t * d[-1], d, P[:, 0]), np.interp(t * d[-1], d, P[:, 1])); A = np.arange(stakes) / stakes * TAU; w = np.where(np.arange(stakes) % 2, 1, -1); L = []
    for j in range(rows):
        R_ = []
        for q, u in ((.02, 0), (.5, 1), (.98, 0)): r, z = f((j + q) / rows); e = .01; r1, z1 = f(min(1, (j + q) / rows + e)); r0, z0 = f(max(0, (j + q) / rows - e)); t = unit(V(r1 - r0, z1 - z0)); nx, nz = t[1], -t[0]; o = a * w * (1 if j % 2 else -1) + lift * u; R_.append(np.stack([np.cos(A) * (r + nx * o) * sq[0], np.sin(A) * (r + nx * o) * sq[1], z + nz * o], 1))
        s = loft(np.array(R_), cols[j % len(cols)], (False, False)); c = C(cols[j % len(cols)]); i = np.arange(len(s.p)) // stakes; dye(s, dusky(c, 1), (i != 1) * .55); dye(s, sunny(c, 1), (i == 1) * .35 * (np.tile(w, 3) * (1 if j % 2 else -1) > 0)); L.append(s)
    if ribs:
        for k in range(stakes): Q = [(math.cos(A[k]) * r * sq[0], math.sin(A[k]) * r * sq[1], z) for r, z in (f(t) for t in np.linspace(0, 1, max(3, min(6, len(P)))))]; L.append(pipe(Q, rs, 4, len(Q) - 1, stake, ends=(None, None)))
    return fuse(L)
def mat(half, z0, z1, rows=12, stakes=7, a=.006, cols=('straw',), stake='wood', rs=.009, lift=.006, y=None, over=.02, up=True):
    """woven flat, its face to -y: half(z) how wide each way; rushes go in and out past upright stakes that stand out `over` at both ends"""
    L = []; X = np.linspace(-1, 1, stakes * 2 + 1); w = np.where(np.arange(len(X)) % 4 == 1, 1, np.where(np.arange(len(X)) % 4 == 3, -1, 0)); Y = y or (lambda x, z: 0 * x); dz = (z1 - z0) / rows
    for j in range(rows):
        R_ = []; zm = z0 + dz * (j + .5); h = half(zm)
        for q, u in ((-.49, 0), (0, 1), (.49, 0)): x = X * h; o = a * w * (1 if j % 2 else -1) + lift * u; R_.append(np.stack([x, -(Y(x, zm) + o), 0 * x + zm + q * dz], 1))
        R_ = np.array(R_); n = len(X); s = loft(R_, cols[j % len(cols)], (False, False), False); s.normals()
        if s.n[:, 1].mean() > 0: s.f = s.f[:, ::-1]; s.normals()
        c = C(cols[j % len(cols)]); i = np.arange(len(s.p)) // n; dye(s, dusky(c, 1), (i != 1) * .6); dye(s, sunny(c, 1), (i == 1) * .4 * (np.tile(w, 3) * (1 if j % 2 else -1) > 0)); L.append(s)
    for k in range(stakes if up else 0):
        u = X[2 * k + 1]; Z = [z for z in np.linspace(z0, z1, 41) if half(z) * 1.0 > .02]; Q = [z for z in np.linspace(Z[0] - over, Z[-1] + over, 7)]; L.append(pipe([(u * half(min(max(z, Z[0]), Z[-1])), -Y(u * half(min(max(z, Z[0]), Z[-1])), z), z) for z in Q], rs, 5, 6, stake, ends=('flat', 'flat')))
    return fuse(L)
# ---------------------------------------------------------------- light, glass
def lamp(s, col=LIT, core=FLAME, a=.08, c=None, r=.05):
    """honest light: a flame, lit paper, a coal; brightest near c"""
    paint_(s, col);
    if c is not None: dye(s, core, ss(r, 0, np.linalg.norm(s.p - np.asarray(c, float), axis=1)) * .9)
    s.a[:] = a; s.k[:] = .8; return s
def flame(p, h=.05, r=.014, a=.04):
    s = turn([(r * .5, 0), (r, h * .22), (r * .82, h * .45), (r * .40, h * .74), (0, h)], 7, FLAME); s.normals(); ramp(s, [(0, '#ff9a3c'), (h * .3, '#ffd34e'), (h * .7, '#fff6c0')]); s.p[:, 0] += .18 * h * (s.p[:, 2] / h) ** 2; s.a[:] = a; s.k[:] = .8; return at(s, p)
def zite(r=.016, k=(1, .62, 1.25), a=.10): s = cut(r, '#4a7cff', 6, a, k, 5, '#c8fff0', '#7a34f0'); return s
def button(x, z, y, r, kind='gold', chip=True):
    """the one chip of Zite, set like a button in a rim of gold"""
    return fuse([washer(r * 1.5, r * .42, y, kind, 12, r0=r * .86, x=x, z=z), at(zite(r * .92, (1, .55, 1)), (x, -(y + r * .30), z))])
def glassball(c, r, col='#e6f8ff', low=162, n=6, k=(1, 1, 1), a0=-52, w=.030):
    """glass one looks into: thin bright lines from the foot to a small seal at the crown, two of them broad as a window's light on it; low: where the glass goes into its foot (degrees from the crown)"""
    L = []
    for i in range(n):
        t = np.radians(np.linspace(3, low, 10)); q = np.linspace(0, 1, 10); wd = .0017 + (w if i == 0 else w * .55 if i == n // 2 + 1 else .0) * np.sin(np.clip((q - .10) / .62, 0, 1) * math.pi) ** 1.3 * r / .1; a = math.radians(a0) + i / n * TAU; d = V(math.cos(a), math.sin(a), 0); s_ = V(-math.sin(a), math.cos(a), 0); p = []
        for u, h in zip(t, wd): m = d * math.sin(u) + V(0, 0, math.cos(u)); p += [m * r + s_ * h, m * (r + .0025), m * r - s_ * h]
        f = []
        for b in range(9):
            for j in (0, 1): z = b * 3 + j; f += [(z, z + 3, z + 4), (z, z + 4, z + 1)]
        s = paint_(Skin(np.array(p), f), col); s.normals()
        if (s.n * s.p).sum(1).mean() < 0: s.f = s.f[:, ::-1]; s.normals()
        s.a[:] = .55; L.append(s)
    b = ball((0, 0, r * 1.02), (r * .09, r * .09, r * .07), col, 7, 5); b.a[:] = .55; return at(fuse([*L, b]), c, (0, 0, 0), k)
# ---------------------------------------------------------------- done
def give(kind, tier, s, tip, out=None):
    s = fuse(s) if isinstance(s, (list, tuple)) else s; n = len(s.f)
    if not 1000 <= n <= 3500: print('  !! made_%s_%02d: %d triangles' % (kind, tier, n))
    arms.deliver('made_' + kind, '%02d' % tier, s, tip, out)
