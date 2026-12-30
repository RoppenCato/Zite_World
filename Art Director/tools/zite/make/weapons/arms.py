"""The smithy: what all weapons of Zite World are put together from. from arms import *     (it brings zw too). s.k (nought to 1) keeps violet shade off yellow petals and the like, which would turn brown. Run: python tools/zite/bl.py tools/zite/make/weapons/run.py 00,01 [sword,axe] [try]
The grip's middle is the nought, the length goes along z, the edge to +x, the flat sides to -y and +y. All that lies on a flat side is made for -y and laid on both with two(s).
  outlines (x, z):   path([(x, z), (x, z, 1) ..])  through the points, a third number 1 makes a corner;  sym(half)  the right half from below upward, and its twin
  plate(outline, thick, edge, lip, holes, grid, relief)   anything flat, any outline, with holes: a face, and an edge ground down over `edge` metres to `lip` (part of the thickness); a narrow place becomes a roof by itself.
        .d how far each corner lies from the outline, .rim 1 on the ground edge and 0 on the face, .top(x, z) how high the face lies there
  steel_(s, kind, face, rim)   painted metal, both sides alike;   line(P, w, y)   a raised line on a flat side (gold wire, sap, a crack);   bolt(a, b)   a little lightning
  grip haft collar knob  star moon sun gemstone shard bud flower_ leafp shell scarab wing fur curl root spike rune2"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
LAPIS, TURQ, SAP, WISP, FROST, BOLT, VOID, STAR, RUNE = '#2f57e0', '#25d3c4', '#35f0cf', '#9dff7a', '#7fe6ff', '#fff27a', '#c05cff', '#fff0a8', '#5fc8ff'
METAL.update(silver=('#4a56b0', '#8b9de2', '#d3deff', '#ffffff'), steel=('#434f8c', '#8296c6', '#c6d6f4', '#ffffff'))      # a tone deeper than zw's: a blade in the sun must not go white
# ---------------------------------------------------------------- outlines
def path(P, n=5, closed=True):
    P = [(p[0], p[1], p[2] if len(p) > 2 else 0) for p in P]; m = len(P); o = []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2)); A, B, C_, D = (np.array(q[:2], float) for q in (a, b, c, d)); L = np.linalg.norm(C_ - B); o.append(B)
        if b[2] and c[2] or L < 1e-6: continue
        t1 = (C_ - B) if b[2] or (not closed and i == 0) else unit(C_ - A) * L; t2 = (C_ - B) if c[2] or (not closed and i == m - 2) else unit(D - B) * L
        for k in range(1, n): t = k / n; o.append((2 * t ** 3 - 3 * t * t + 1) * B + (t ** 3 - 2 * t * t + t) * t1 + (3 * t * t - 2 * t ** 3) * C_ + (t ** 3 - t * t) * t2)
    if not closed: o.append(np.array(P[-1][:2], float))
    return np.array(o)
def sym(H): H = [tuple(p) + ((0,) if len(p) < 3 else ()) for p in H]; return H + [(-x, z, c) for x, z, c in H[::-1] if abs(x) > 1e-6]
def circle(r, n=20, c=(0, 0), k=1.0, a0=0.0): a = np.arange(n) / n * TAU + a0; return np.stack([c[0] + np.cos(a) * r, c[1] + np.sin(a) * r * k], 1)
def rays_out(n, r0, r1, c=(0, 0), a0=0.0, w=.5, r_mid=None):
    """a star's outline; w: how broad a ray's foot is; r_mid: every other ray so long"""
    o = []
    for i in range(n): a = a0 + i / n * TAU; h = math.pi / n * w; R1 = r_mid if r_mid and i % 2 else r1; o += [(c[0] + math.cos(a - h) * r0, c[1] + math.sin(a - h) * r0), (c[0] + math.cos(a) * R1, c[1] + math.sin(a) * R1), (c[0] + math.cos(a + h) * r0, c[1] + math.sin(a + h) * r0)]
    return np.array(o)
def crescent(r, w, open_=.55, c=(0, 0), a0=0.0, n=14):
    """a moon: r its outer radius, w how thick its middle is, open_ how far its horns stand apart (radians each side); its belly looks along a0"""
    t = np.linspace(-(math.pi - open_), math.pi - open_, n * 2 + 1); out = np.stack([np.cos(t), np.sin(t)], 1) * r; tip = out[-1]; x0 = r - w; k = (tip[1] ** 2 + (tip[0]) ** 2 - x0 ** 2) / (2 * (x0 - tip[0])) if abs(x0 - tip[0]) > 1e-6 else 1e3; cx = -k; ri = x0 + k; a1 = math.atan2(tip[1], tip[0] - cx); t2 = np.linspace(a1, -a1, n * 2 + 1)[1:-1]; inn = np.stack([cx + np.cos(t2) * ri, np.sin(t2) * ri], 1); o = np.concatenate([out, inn]); ca, sa = math.cos(a0), math.sin(a0); return o @ np.array([[ca, sa], [-sa, ca]]) + np.array(c)
def ribbon(P, L, R_=None, n=5, tip=True):
    """an outline along a middle line P [(x, z)], L and R_ how wide it is to the left and the right at each point (n places between two points); tip: it ends in a point"""
    P = np.asarray(P, float); m = (len(P) - 1) * n + 1; T = np.linspace(0, 1, m); Q = np.array([spline(np.concatenate([P, P[:, :1] * 0], 1), t)[:2] for t in T]); D = unit(np.gradient(Q, axis=0)); N = np.stack([-D[:, 1], D[:, 0]], 1); R_ = L if R_ is None else R_; f = lambda w: np.interp(T, np.linspace(0, 1, len(w)), w)[:, None]; a, b = Q + N * f(L), Q - N * f(R_); return np.concatenate([b[:-1], Q[-1:], a[:-1][::-1]]) if tip else np.concatenate([b, a[::-1]])
def shift(o, d=(0, 0), a=0.0, k=1.0): ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); return (np.asarray(o, float)[:, :2] * k) @ np.array([[ca, sa], [-sa, ca]]) + np.array(d, float)
def _seg(L): A = np.concatenate([q for q in L]); B = np.concatenate([np.roll(q, -1, 0) for q in L]); return A, B
def _dist(P, A, B):
    P = np.atleast_2d(P); d = B - A; l = (d * d).sum(1) + 1e-18; t = np.clip(((P[:, None] - A) * d).sum(2) / l, 0, 1); return np.sqrt((((P[:, None] - A) - t[..., None] * d) ** 2).sum(2).min(1))
def _in(P, A, B):
    P = np.atleast_2d(P); y = P[:, None, 1]; c = (A[:, 1] > y) != (B[:, 1] > y); x = A[:, 0] + (y - A[:, 1]) * (B[:, 0] - A[:, 0]) / np.where(np.abs(B[:, 1] - A[:, 1]) < 1e-15, 1e-15, B[:, 1] - A[:, 1]); return ((c & (P[:, None, 0] < x)).sum(1) % 2) == 1
def plate(out, thick, edge=.03, lip=.15, holes=(), grid=.05, relief=None, col='steel', ang=14, step=None):
    L = [np.asarray(o, float)[:, :2] for o in (out, *holes)]; L = [q[np.linalg.norm(q - np.roll(q, 1, 0), axis=1) > 1e-5] for q in L]; A, B = _seg(L); P, E, h = [], [], thick / 2; n0 = 0
    for q in L:
        n = len(q); P.append(q); E += [(n0 + i, n0 + (i + 1) % n) for i in range(n)]; n0 += n
    for q in L:
        n = len(q); e1, e2 = unit(q - np.roll(q, 1, 0)), unit(np.roll(q, -1, 0) - q); m = np.stack([-e1[:, 1] - e2[:, 1], e1[:, 0] + e2[:, 0]], 1); m = np.where(np.linalg.norm(m, axis=1, keepdims=True) < 1e-6, np.stack([-e1[:, 1], e1[:, 0]], 1), m); m = unit(m); s = np.where(_in(q + m * 1e-4, A, B), 1, -1)[:, None]; m = m * s; cs = np.maximum(np.abs(m[:, 0] * -e1[:, 1] + m[:, 1] * e1[:, 0]), .16); best = np.zeros(n)
        for t in np.linspace(.12, 1, 12): r = edge * t; c = q + m * (r / cs)[:, None]; ok = (_dist(c, A, B) > r * .96) & _in(c, A, B); best = np.where(ok & (best >= (t - .09) * edge) if t > .13 else ok, r, best)
        c = q + m * (best / cs)[:, None]; ok = best > edge * .1; i0 = n0; idx = np.full(n, -1); idx[ok] = np.arange(ok.sum()) + n0; P.append(c[ok]); n0 += int(ok.sum())
        for i in range(n):
            a, b = idx[i], idx[(i + 1) % n]
            if a >= 0 and b >= 0 and np.linalg.norm(c[i] - c[(i + 1) % n]) > 1e-4: E.append((int(a), int(b)))
    lo, hi = L[0].min(0), L[0].max(0)
    if grid:
        X, Z = np.meshgrid(np.arange(lo[0], hi[0] + grid, grid), np.arange(lo[1], hi[1] + grid, grid * .87)); X = X + (np.arange(X.shape[0]) % 2)[:, None] * grid / 2; g = np.stack([X.ravel(), Z.ravel()], 1); g = g[_in(g, A, B)]
        if len(g): g = g[_dist(g, A, B) > edge + grid * .38]; P.append(g); n0 += len(g)
    P = np.concatenate(P); r = delaunay_2d_cdt([Vector(p) for p in P], E, [], 0, 1.5e-3 if edge > .008 else 4e-4); v = np.array([tuple(q) for q in r[0]]); f = np.array(r[2], int); f = f[_in(v[f].mean(1), A, B)]; u, inv = np.unique(f, return_inverse=True); v, f = v[u], inv.reshape(-1, 3); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f = np.where((a > 0)[:, None], f, f[:, ::-1]); f = f[np.abs(a) > 1e-9]
    def top(x, z, full=True):
        p = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)), -1).reshape(-1, 2); d = _dist(p, A, B); y = h * (lip + (1 - lip) * np.clip(d / edge, 0, 1)); y = y + (relief(p[:, 0], p[:, 1], d) if relief and full else 0); return y if np.ndim(x) or np.ndim(z) else float(y[0])
    y = top(v[:, 0], v[:, 1]); n = len(v); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = {(a, b) for a, b in e.tolist()}; rim = np.array([(a, b) for a, b in e.tolist() if (b, a) not in key]); p = np.concatenate([np.stack([v[:, 0], -y, v[:, 1]], 1), np.stack([v[:, 0], y, v[:, 1]], 1)]); a, b = rim.T; F = np.concatenate([f, f[:, ::-1] + n, np.stack([b, a, a + n], 1), np.stack([b, a + n, b + n], 1)]); s = crisp(paint_(Skin(p, F), col), ang); s.d = _dist(s.p[:, [0, 2]], A, B); s.top = top; s.edge = edge
    s.rim = ((np.abs(s.n[:, 1]) < .985) & (s.d < edge * 1.02)).astype(float) if edge < 9 else s.d * 0; return s
# ---------------------------------------------------------------- paint
def steel_(s, kind='steel', face=None, rim=None, much=.8, rimmuch=.85, k=1.0):
    """painted metal, the same on both flat sides; face: a colour laid over the face, rim: over the ground edge"""
    if s.n is None: s.normals()
    n = s.n.copy(); s.n = n * [1, 1, 1]; s.n[:, 1] = -np.abs(n[:, 1]); metal(s, kind, k=k); s.n = n
    if hasattr(s, 'rim'):
        if face is not None: dye(s, face, (1 - s.rim) * much)
        if rim is not None: dye(s, rim, s.rim * rimmuch)
    return s
def sheen(s, seed=0, k=.45, f=5.0, much=.36, col='white'):
    """slanting lights on a polished face, as a painter lays them"""
    u = (s.p[:, 0] * .9 + s.p[:, 2]) * f; return dye(s, col, ss(1 - much, 1 - much + .16, noise(u + seed * 3.1, np.full(len(u), seed * 1.7 + .5))) * k * (1 - (s.rim if hasattr(s, 'rim') else 0)))
def shimmer(s, col, z0, z1, k=.7): return dye(s, col, ss(z0, z1, s.p[:, 2]) * k)
def twin(s):
    """its twin on the other flat side"""
    o = copy(s); o.p = o.p * [1, -1, 1]; o.f = o.f[:, ::-1]; o.n = None if o.n is None else o.n * [1, -1, 1]; return o
def two(*L): s = fuse(list(L)); return fuse([s, twin(s)])
def mx(s): return fuse([s, mirror(s)])
def ice_(s, col='#6fd0ff', a=.55, seed=0, lo='#3f7be8', hi='#eafcff', z=None):
    """clear ice or crystal: each plane its own tone, light gathered toward the tips; it shines a little"""
    n = s.n if s.n is not None else s.normals(); q = np.round(n * [4, 3, 4]); v = noise(q[:, 0] * 2.3 + seed, np.abs(q[:, 1]) * 3.1, q[:, 2] * 1.9); z0, z1 = z or (s.p[:, 2].min(), s.p[:, 2].max()); t = np.clip((s.p[:, 2] - z0) / (z1 - z0 + 1e-6), 0, 1); w = fbm(s.p[:, 0] * 11 + seed, s.p[:, 1] * 11, s.p[:, 2] * 6, 2); L = np.clip(.12 + .50 * t + (v - .5) * 1.1 + (w - .5) * .5, 0, 1); s.c = np.where(L[:, None] < .5, mix(np.broadcast_to(C(lo), s.p.shape), np.broadcast_to(C(col), s.p.shape), np.clip(L * 2, 0, 1)), mix(np.broadcast_to(C(col), s.p.shape), np.broadcast_to(C(hi), s.p.shape), np.clip(L * 2 - 1, 0, 1))); s.a = np.minimum(s.a, a + (1 - L) * .3); return s
def bark_(s, col='bark', light='#c08a5c', dark='barkviolet', seed=0, f=14): streaks(s, light, seed, 2, f, .42, .12, .75); streaks(s, dark, seed + 7, 2, f, .42, .12, .75); return s
def wood_(s, col='wood', seed=0, f=16): paint_(s, col); streaks(s, sunny(C(col), 1), seed, 2, f, .42, .1, .6); streaks(s, dusky(C(col), .8), seed + 5, 2, f, .38, .1, .6); return s
# ---------------------------------------------------------------- hafts, grips, pommels
def grip(z0, z1, r=.021, col='leather', col2=None, turns=6, n=7, belly=.12, deep=.13):
    """a thick grip wound with a strap; col2: the thread in the groove"""
    turns = min(turns, 8); m = int(turns * 3.2); T = np.linspace(0, 1, m + 1); A = np.arange(n) / n * TAU; R_ = []; w = []
    for t in T: ph = np.cos(A - t * turns * TAU); q = r * (1 + belly * math.sin(math.pi * t)) * (1 + deep * np.where(ph > 0, ph * .8, ph * .25)); w.append(ph); R_.append(np.stack([np.cos(A) * q, np.sin(A) * q, A * 0 + z0 + (z1 - z0) * t], 1))
    s = loft(np.array(R_), col); w = np.concatenate([np.concatenate(w), [0, 0]]); dye(s, sunny(C(col), .8), ss(.2, 1, w) * .6); dye(s, col2 or dusky(C(col), 1), ss(-.35, -.9, w) * .9); return s
def haft(z0, z1, r, col='wood', n=7, bow=(0, 0), wob=.12, seed=0, seg=None, knots=0, paint=True, metal_=None):
    """a long haft from z0 to z1; r: its radius (a number or several from below upward); bow: how far its middle stands out (x, y)"""
    m = seg or max(5, int((z1 - z0) / .09)); T = np.linspace(0, 1, 5); P = [(bow[0] * math.sin(math.pi * t), bow[1] * math.sin(math.pi * t), z0 + (z1 - z0) * t) for t in T]; g = rng(seed); K = [(g.uniform(.1, .95), g.uniform(0, TAU)) for _ in range(knots)]
    calm = lambda t: .12 if -.43 < z0 + (z1 - z0) * t < .19 else 1.0      # smooth under the grips
    s = pipe(P, r, n, m, col, bump=lambda t, a: calm(t) * (wob * (noise(np.cos(a) + seed, np.sin(a), t * 7) - .5) * 2 + sum(.5 * math.exp(-((t - u) / .025) ** 2) * np.maximum(0, np.cos(a - v)) ** 2 for u, v in K)))
    if metal_: s = steel_(crisp(s, 60), metal_)
    elif paint: wood_(s, col, seed, 20)
    q = np.array([spline(np.array(P, float), u) for u in np.linspace(0, 1, 40)]); s.ax = lambda z: np.stack([np.interp(z, q[:, 2], q[:, 0]), np.interp(z, q[:, 2], q[:, 1]), np.asarray(z) * 0], -1); return s
def collar(z, r, h=.03, kind='iron', n=8, sq=(1, 1), fat=.25, col=None):
    """a ring of metal round a haft or grip"""
    s = crisp(loft(turn_rings([(r * .9, z - h / 2), (r * (1 + fat), z - h * .30), (r * (1 + fat), z + h * .30), (r * .9, z + h / 2)], n, sq), col or 'steel', (False, False)), 40); return s if col else steel_(s, kind)
def turn_rings(prof, n, sq=(1, 1)): A = np.arange(n) / n * TAU; return np.array([np.stack([np.cos(A) * r * sq[0], np.sin(A) * r * sq[1], A * 0 + z], 1) for r, z in prof])
def knob(z, r, kind='iron', k=(1, 1, 1), n=10, m=7, col=None, rough=0): s = ball((0, 0, z), (r * k[0], r * k[1], r * k[2]), col or 'steel', n, m, rough); return s if col else steel_(s, kind)
def turned(prof, kind='steel', n=12, sq=(1, 1), col=None, ang=38):
    prof = prof if prof[0][1] <= prof[-1][1] else prof[::-1]; s = crisp(turn(prof, n, col or 'steel', sq), ang); return s if col else steel_(s, kind)
def rod(P, r, kind='gold', n=6, seg=None, flat=None, ends=('round', 'round'), up=(0, 1, 0), col=None): s = pipe(P, r, n, seg, col or 'gold', flat, up, ends=ends); return s if col else steel_(crisp(s, 60), kind)
def spike(P, r, kind=None, col=None, n=6, seg=None, ridges=0, flat=None, power=.8, ang=50):
    s = crisp(horn(P, r, n, col or 'bone', seg, .03, ridges, flat, (0, 1, 0), power), ang); return steel_(s, kind) if kind else s
def nails(L, r=.012, kind='iron', y=.0): return fuse([steel_(ball((x, y if len(p) < 1 else p[0], z), (r, r * .7, r), 'steel', 6, 4), kind) for x, z, *p in L])
def bar(a, b, w, t, kind='steel', bevel=.006, col=None, top=1.0): s = box((w, t, np.linalg.norm(np.subtract(b, a))), bevel, col or 'steel', top=top); s = at(crisp(s, 30), np.add(a, b) / 2, aim(np.subtract(b, a), (0, -1, 0))); return s if col else steel_(s, kind)
# ---------------------------------------------------------------- ornaments (made for the side -y, in the x-z plane)
def line(P, w, y=0.0, col='gold', a=1.0, taper=(1, 1), h=None, seg=None, metal_=None, smooth=True):
    """a raised line along (x, z) points at the height y (a number or top(x, z) of a plate); taper: how thin its ends are (1: to a point, 0: not); a under 1: it shines"""
    P = np.asarray(P, float)[:, :2]; m = seg or max(2, (len(P) - 1) * (4 if smooth and len(P) > 2 else 1)); T = np.linspace(0, 1, m + 1); Q = np.array([spline(np.concatenate([P, P[:, :1] * 0], 1), t)[:2] for t in T]) if smooth and len(P) > 2 else np.array([[np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)] for t in (np.linspace(0, 1, len(P)) if len(P) > 2 and not smooth else T)]); T = np.linspace(0, 1, len(Q)); D = unit(np.gradient(Q, axis=0)); N = np.stack([-D[:, 1], D[:, 0]], 1); k = np.minimum(np.where(T < .3, lerp(1, T / .3, taper[0]), 1), np.where(T > .7, lerp(1, (1 - T) / .3, taper[1]), 1)); k = np.maximum(k, .08) * w / 2; h = w * .35 if h is None else h; Y = y(Q[:, 0], Q[:, 1]) if callable(y) else np.full(len(Q), float(y)); f = []; p = np.stack([np.stack([Q[:, 0] + N[:, 0] * k * s, -(Y + b), Q[:, 1] + N[:, 1] * k * s], 1) for s, b in ((1, -.003), (.55, h), (-.55, h), (-1, -.003))], 1).reshape(-1, 3)
    for i in range(len(Q) - 1):
        for j in range(3): q = i * 4 + j; f += [(q, q + 4, q + 5), (q, q + 5, q + 1)]
    s = paint_(Skin(p, f), col); s.normals()
    if s.n[:, 1].mean() > 0: s.f = s.f[:, ::-1]; s.n = None; s.normals()
    s = crisp(s, 35)
    if metal_: steel_(s, metal_)
    if a < 1: s.a[:] = a
    return s
def bolt(a, b, r=.008, amp=.03, n=5, seed=0, col=BOLT, a_=.08):
    """a little lightning from a to b"""
    a, b = np.asarray(a, float), np.asarray(b, float); g = rng(seed); P = [a + (b - a) * (i / n) + (V(*g.uniform(-1, 1, 3)) * amp * (1 if i % 2 else -1) if 0 < i < n else 0) for i in range(n + 1)]; L = []
    for i in range(n): L.append(box((r * 2, r * 2, np.linalg.norm(P[i + 1] - P[i]) + r), r * .5, col)); L[-1] = at(L[-1], (P[i] + P[i + 1]) / 2, aim(P[i + 1] - P[i]), (1 if 0 < i < n - 1 else .75, 1 if 0 < i < n - 1 else .75, 1))
    return glow(fuse(L), col, a_)
def shard(L, r, n=5, col='violet', seed=0, a=.3, low=.36, lo=None, hi='white', flat=1.0):
    """a splinter pointed at both ends, its middle at the nought, L long"""
    g = rng(seed); A = (np.arange(n) + g.uniform(-.2, .2, n)) / n * TAU; q = np.stack([np.cos(A) * r, np.sin(A) * r * flat, g.uniform(-.06, .06, n) * L + L * (low - .5)], 1) * [1, 1, 1]; up = q * [.62, .62, 1] + [0, 0, L * .30]; s = loft(np.array([q, up]), col, ((g.uniform(-.2, .2) * r, 0, -L / 2), (g.uniform(-.2, .2) * r, 0, L / 2))).facet(); s.normals(); return ice_(s, col, a, seed, lo or tone(C(col), .66, 1.15, -12), hi)
def cut(r, col='cyan', n=8, a=.25, k=(1, 1, 1), seed=0, hi='white', lo=None):
    """a cut stone: a ball of flat faces"""
    s = ball((0, 0, 0), (r * k[0], r * k[1], r * k[2]), col, n, max(4, n // 2 + 1)).facet(); s.normals(); return ice_(s, col, a, seed, lo or tone(C(col), .62, 1.2, -10), hi)
def orbstone(r, col, a=.2, hi='white', lo=None, n=14, m=10, swirl=.5, seed=0):
    """a smooth ball with light turning in it"""
    s = ball((0, 0, 0), r, col, n, m); p = s.p / r; w = fbm(p[:, 0] * 1.6 + seed + p[:, 2] * swirl, p[:, 1] * 1.6, p[:, 2] * 2.2 - p[:, 0] * swirl, 3); t = np.clip((w - .32) / .36, 0, 1); lo = C(lo) if lo is not None else tone(C(col), .62, 1.2, -16); col, lo, hi = tone(C(col), .86, 1.18), tone(lo, .85, 1.15), mix(C(hi), C(col), .30); s.c = np.where(t[:, None] < .5, mix(np.broadcast_to(lo, s.p.shape), np.broadcast_to(C(col), s.p.shape), np.clip(t * 2, 0, 1)), mix(np.broadcast_to(C(col), s.p.shape), np.broadcast_to(C(hi), s.p.shape), np.clip(t * 2 - 1, 0, 1))); s.a[:] = np.clip(.34 + .5 * a - .22 * np.clip(t * 2 - 1, 0, 1), 0, 1); return s
def gemstone(x, z, r, col, y=.0, kind='gold', a=.35, k=1.0, n=8):
    """a stone in a rim of metal, on the flat side at height y"""
    s = cut(r, col, n, a, (1, .62, k), 3); ri = steel_(crisp(at(turn([(r * .8, -.004), (r * 1.34, -.004), (r * 1.28, r * .34), (r * .98, r * .42), (r * .9, r * .2)], max(8, n), 'gold', (1, k)), (0, 0, 0), (90, 0, 0)), 40), kind); return at(fuse([s, ri]), (x, -y, z))
def star(n, r0, r1, thick, kind='gold', a0=math.pi / 2, w=1.0, r_mid=None, col=None, a=1.0, y=0.0):
    s = plate(rays_out(n, r0, r1, a0=a0, w=w, r_mid=r_mid), thick, r0 * .9, .1, grid=0, ang=10)
    if col is None: steel_(s, kind)
    else: paint_(s, col); dye(s, sunny(C(col), 1), ss(.2, -.4, s.n[:, 0] - s.n[:, 2] * .6) * .7); dye(s, dusky(C(col), .5), ss(.2, .8, s.n[:, 0] - s.n[:, 2] * .6) * .5); s.a[:] = a
    return at(s, (0, -y, 0))
def moon(r, w, thick, open_=.6, a0=0.0, kind='silver', edge=None, n=12, **k): s = plate(crescent(r, w, open_, a0=a0, n=n), thick, edge or w * .5, .12, grid=0, ang=20); return steel_(s, kind, **k)
def leafp(L, W, thick=.02, col='leaf', kind=None, bend_=0.0, wide=.4, tip='leaf2', curl=0.0, rings=4, soft=.8):
    """a stout leaf, petal, feather or small blade standing up from the nought along z, broad side to -y, with a ridge (some 30 triangles); bend_: its tip goes to +x; curl: its tip comes forward"""
    T = [0, wide * .5, wide, lerp(wide, 1, .52)] if rings == 4 else [0, wide, lerp(wide, 1, .5)]; k = [.22, .80, 1.0, .70] if rings == 4 else [.25, 1.0, .72]; s = crisp(loft(np.array([[(W / 2 * q, 0, L * t), (0, thick / 2 * (.7 + .3 * q), L * t), (-W / 2 * q, 0, L * t), (0, -thick / 2 * (.7 + .3 * q), L * t)] for t, q in zip(T, k)]), col, (True, (0, 0, L))), 12)
    if kind: steel_(s, kind)
    else: dye(s, tip, ss(.3, 1, s.p[:, 2] / L) * .8); dye(s, sunny(C(tip), .8), (s.n[:, 0] < -.05).astype(float) * .55); dye(s, tone(C(col), .82, 1.12, -14), (s.n[:, 0] > .05).astype(float) * .55); s.k[:] = .8; s.a[:] = soft
    if bend_ or curl: t = s.p[:, 2] / L; s.p = s.p + np.stack([bend_ * L * t * t, -curl * L * t * t, -abs(bend_) * L * .3 * t * t], 1); s.n = None; s = crisp(s, 16)
    return s
def flower_(r, n=11, soft=.6, petal='yellow', tip='orange', heart='#8a4a2c', seeds='amber', L=None, W=None, layers=1, cup=10, hk=.42, thick=.010, both=True, ns=7):
    """a flower's face in the x-z plane, looking to -y (both: and to +y), r wide each way: heavy petals, a domed heart with seeds"""
    L = L or r * .78; W = W or TAU * r * .62 / n * 1.2; o = []
    for j in range(layers):
        for i in range(n): k = 1 - .14 * j; q = at(leafp(L * k, W * k, thick, petal, None, tip=tip, wide=.55, soft=soft), (0, 0, r * .24), (0 if both else cup + 9 * j, 0, 0)); o.append(at(q, (0, (-thick * j if not both else thick * .5 * (-1) ** i), 0), (0, (i + j * .5) / n * 360, 0)))
    for sg in ((1, -1) if both else (1,)):
        h = at(turn([(r * hk, 0), (r * hk * .92, r * hk * .28), (r * hk * .55, r * hk * .50), (0, r * hk * .56)], 10, heart), (0, 0, 0), (90 * sg, 0, 0)); h.normals(); q = h.p / (r * hk); dye(h, seeds, ss(.62, .95, np.hypot(q[:, 0], q[:, 2])) * .8); o.append(h)
        for i in range(ns): t = i * 2.4; d = r * hk * .27 * math.sqrt(i); o.append(ball((math.cos(t) * d, -sg * r * hk * .56 * math.sqrt(max(.05, 1 - (d / (r * hk)) ** 2)), math.sin(t) * d), (r * .055,) * 3, seeds, 4, 3))
    return fuse(o)
def bloom(n, L, W, out=40, r0=.02, z=0.0, col='yellow', tip='orange', kind=None, thick=.010, curl=.0, wide=.55, turn_=0.0, seed=None, k=(1, 1), soft=.65):
    """petals standing in a ring round z, leaning `out` degrees outward (0 up, 90 flat, over 90 hanging); curl over 0: their tips bend outward, under 0 inward"""
    g = rng(seed or 0); o = []
    for i in range(n): q = leafp(L * (g.uniform(.9, 1.1) if seed else 1), W, thick, col, kind, tip=tip, wide=wide, curl=curl, soft=soft); o.append(at(q, tuple(R(0, 0, (i + turn_) / n * 360) @ V(0, -r0, 0) * [k[0], k[1], 1] + V(0, 0, z)), R(0, 0, (i + turn_) / n * 360) @ R(out, 0, 0)))
    return fuse(o)
def vine(z0, z1, r, turns=2.5, w=.007, col='leafdark', a0=0.0, leaves_=5, L=.07, W=.045, lc='leaf', lt='leaf2', kind=None, n=5, seed=0):
    """a runner winding up a haft, with leaves"""
    m = int(turns * 7); T = np.linspace(0, 1, m); P = [(math.cos(a0 + t * turns * TAU) * (r + w * .4), math.sin(a0 + t * turns * TAU) * (r + w * .4), z0 + (z1 - z0) * t) for t in T]; s = rod(P, [w, w, w * .6], kind or 'gold', 4, m + 2, col=None if kind else col); o = [s]
    for i in range(leaves_): t = (i + .6) / leaves_; a = a0 + t * turns * TAU; o.append(at(leafp(L * (1.1 - .3 * t), W * (1.1 - .3 * t), .008, lc, None, tip=lt, curl=.3), (math.cos(a) * r, math.sin(a) * r, z0 + (z1 - z0) * t), R(0, 0, math.degrees(a) + 90) @ R(38, 0, 0)))
    return fuse(o)
def shell(R_, thick=.05, spread=66, n=9, cols=('#ffe8d0', '#ff9f86'), deep=.35, both=True, a0=0.0):
    """a scallop's shell: its hinge at the nought, fan upward (+z), ribs"""
    t = np.radians(np.linspace(-spread, spread, n * 4 + 1)); rr = R_ * (1 - .10 * (np.abs(t) / math.radians(spread)) ** 2) * (1 + .045 * np.cos((t / math.radians(spread) * n / 2 + .5 * (n % 2 == 0)) * TAU)); o = np.concatenate([[(R_ * .13, 0)], np.stack([np.sin(t[::-1]) * rr, np.cos(t[::-1]) * rr], 1), [(-R_ * .13, 0)]]); u = lambda x, z: np.arctan2(x, z) / math.radians(spread)
    s = plate(o, thick, R_ * .16, .25, grid=R_ * .13, relief=lambda x, z, d: thick * deep * np.cos((u(x, z) * n / 2 + .5 * (n % 2 == 0)) * TAU) * ss(0, R_ * .25, np.hypot(x, z)) * ss(0, R_ * .1, d) + thick * .5 * np.clip(1 - (np.hypot(x, z) / R_ - .5) ** 2 * 4, 0, 1), ang=60); q = np.hypot(s.p[:, 0], s.p[:, 2]) / R_; c = np.cos((u(s.p[:, 0], s.p[:, 2]) * n / 2 + .5 * (n % 2 == 0)) * TAU); paint_(s, cols[0]); dye(s, cols[1], ss(.15, 1, q) * .75); dye(s, cols[0], ss(.0, 1, c) * .75); dye(s, dusky(C(cols[1]), .7), ss(0, -1, c) * .6); return s
def scarab(L, body='#2a2450', gold='gold', stone=TURQ, wings=False, a=.3):
    """a beetle seen from above on the side -y, head up, L long, its middle at the nought"""
    k = L; o = []; sh = ball((0, 0, -.10 * k), (.30 * k, .20 * k, .40 * k), 'violet', 10, 7); q = sh.p / k; paint_(sh, stone); steel_(sh, ('#0f5a7a', TURQ, '#8dfff0', '#ffffff')); dye(sh, 'gold', ss(.030, .012, np.abs(q[:, 0]))); dye(sh, 'gold', ss(.235, .275, np.abs(q[:, 0]) / np.sqrt(np.clip(1 - ((q[:, 2] + .1) / .42) ** 2, .02, 1)))); o.append(sh); o.append(at(steel_(ball((0, 0, 0), (.26 * k, .17 * k, .13 * k), 'gold', 9, 5), gold), (0, 0, .26 * k))); o.append(steel_(ball((0, 0, .42 * k), (.14 * k, .12 * k, .10 * k), 'gold', 7, 4), 'obsidian'));
    for x in (1, -1):
        o.append(spike([(x * .06 * k, -.02 * k, .46 * k), (x * .16 * k, -.05 * k, .58 * k), (x * .05 * k, -.06 * k, .68 * k)], .035 * k, gold, n=5, seg=4)); o.append(glow(ball((x * .09 * k, -.10 * k, .45 * k), .035 * k, WISP if 0 else stone, 5, 4), stone, .15))
        for z, e, u in ((.20, .34, .20), (-.05, .02, .20), (-.28, -.42, .22)): o.append(rod([(x * .20 * k, 0, z * k), (x * .40 * k, -.05 * k, (z + (e - z) * .35 + .05) * k), (x * (.42 + u * .4) * k, .0, (e + .02) * k)], [.035 * k, .032 * k, .018 * k], gold, 4, 3, ends=(None, 'tip')))
    return fuse(o)
def wing(L, n=5, W=.07, thick=.016, a0=10, a1=80, cols=('white', LAPIS), kind=None, spine='gold', shrink=.45, step=.045, curve=.18):
    """a wing of stout feathers from the nought out to +x: the first feather points a0 degrees over level, the last a1"""
    o = []
    for i in range(n): t = i / max(1, n - 1); a = lerp(a0, a1, t); l = L * (1 - shrink * t); q = leafp(l, W * (1 - .25 * t), thick, cols[i % len(cols)], kind, tip=cols[i % len(cols)], wide=.66, bend_=-curve); o.append(at(q, (step * (n - 1 - i) * .35, -.004 * i, step * i), (0, 90 - a, 0)))
    if spine: o.append(rod([(0, 0, -.01), (step * n * .45, -.008, step * n * .35), (0, -.008, step * n)], [thick * 1.3, thick * 1.1, thick * .7], spine, 6, 6, .7))
    return fuse(o)
def fur(c, r, h, n=60, ln=.05, wd=.03, col='#dfe8ff', tip='white', flow=(0, 0, -1), k=(1, 1), seed=0, up=False):
    """a collar of thick white fur, its middle at c, r wide, h high"""
    b = ball(c, (r * k[0], r * k[1], h / 2), dusky(C(col), .25), 10, 7); b.normals(); f = fur_on(b, n, ln, wd, (0, 0, 1) if up else flow, col, tip, None, seed, .55); return fuse([b, f])
def curl(c, r, turns=1.4, a0=0.0, way=1, w=.012, tail=None, y=0.0, n=16, kind='silver', flat=False, r1=.12):
    """a volute of wire: from its tail (points before) winding in to c"""
    T = np.linspace(0, 1, n); P = [(c[0] + math.cos(math.radians(a0) + way * t * turns * TAU) * r * (1 - (1 - r1) * t), y, c[1] + math.sin(math.radians(a0) + way * t * turns * TAU) * r * (1 - (1 - r1) * t)) for t in T]; P = [tuple(q) if len(q) == 3 else (q[0], y, q[1]) for q in (tail or [])] + P; return rod(P, [w * .9, w * 1.1, w, w * .8, w * 1.1], kind, 4, len(P) + 2)
def root(P, r, col='bark', seed=0, n=6, seg=None, tip=True, twist=60): s = pipe(P, r, n, seg, col, ends=('round', 'tip' if tip else 'round'), twist=twist, bump=lambda t, a: .16 * np.cos(a * 3 + t * 9 + seed) + .16 * (noise(np.cos(a) + seed, np.sin(a), t * 9) - .5)); return bark_(s, col, seed=seed)
def rune2(i, h, x, z, y, col=RUNE, thick=.17, a=.08): return at(rune(i, h, thick, col, a, .008), (x, -y - .001, z - h / 2))
def cone_(prof, n, kind=None, col=None): s = turn(prof, n, col or 'steel').facet(); s.normals(); return steel_(s, kind) if kind else s
def faced(s): s = s.facet(); s.normals(); return s
def board(o, rim=.036, thick=.05, field=.034, curve=.30, kind='gold', col='violet', back='leather', grid=.10, edge=.018, face=None, rimc=None, out=0.0):
    """a shield's body from an outline: a rim of metal and a field of colour in it, swelling to the front (curve). gives [rim, field] and field.top; y(x, z) .y_ is how far forward the face lies"""
    o = np.asarray(o, float)[:, :2]; i = inset(o, rim); r = steel_(plate(o, thick, edge, .3, holes=[i[::-1]], grid=0, ang=24), kind, face, rimc, .6, .7); f = plate(inset(o, rim * .75), field, .004, .8, grid=grid, ang=24); paint_(f, col); dye(f, back, (f.n[:, 1] > .5).astype(float)); f.front = (f.n[:, 1] < .5).astype(float); c = o.mean(0); y = lambda x, z: curve * ((np.asarray(x) - c[0]) ** 2 + (np.asarray(z) - c[1]) ** 2) - curve * .10
    for q in (r, f): q.p[:, 1] += y(q.p[:, 0], q.p[:, 2])
    f.y_ = lambda x, z: field / 2 - y(x, z); return [r, f]
def bow_(s, curve=.30, c=(0, 0)): s.p[:, 1] += curve * ((s.p[:, 0] - c[0]) ** 2 + (s.p[:, 2] - c[1]) ** 2) - curve * .10; return s
def on_arm(s, back=.075, x=-.10, z=0.0, tilt=14):
    """a shield made with its face to -y, its back at about y .03, laid on the left forearm: turned about, `back` metres off the fist's middle (further at the elbow: tilt), with a grip in the hand and a strap. gives (skin, tip)"""
    M = R(0, 0, 180 - tilt); lo = s.p[:, 0].min(); s = at(s, (x, back, z), M); c = V(x, back, z); g = [rod([M @ V(-.10, .02, -.09) + c, V(0, 0, -.075), V(0, 0, .075), M @ V(-.10, .02, .09) + c], .017, col='leather', n=6, seg=9), lock([M @ V(.10, .02, -.075) + c, V(-.20, -.035, -.055), V(-.20, -.055, 0), V(-.20, -.035, .055), M @ V(.10, .02, .075) + c], [.035] * 5, [.009] * 5, (0, -1, 0), 'leather', None, 7, .1, 6)]
    return fuse([s, *g]), tuple(M @ V(0, -.12, 0) + c)
def on(h, *L):
    """things made round a straight haft, shifted to where this bent one goes"""
    s = fuse(list(L)); s.p = s.p + h.ax(s.p[:, 2]); return s
# ---------------------------------------------------------------- done
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'out', 'game', 'models', 'weapons')
def deliver(kind, tier, s, tip, out=None):
    s = fuse(s) if isinstance(s, (list, tuple)) else s; a = s.a.copy(); s.a = a * (1 - .85 * s.k); s = finish(s, ao=.65, reach=.06, edge=.40, sun=.26, low=.30, brush=.35, ground=None, rays=12); s.a = a; s.k[:] = 0; s.w[:] = 0; d = out or OUT; os.makedirs(d, exist_ok=True); n = len(s.f)
    if not 1000 <= n <= 4000: print('  !! %s_%s %d triangles' % (kind, tier, n))
    still(os.path.join(d, '%s_%s.glb' % (kind, tier)), s, {'tip': tuple(float(q) for q in tip)})
