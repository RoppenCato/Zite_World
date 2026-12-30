"""What the creatures of this folder share: signs laid on a skin, a few flat shapes, checks. from aid import * (after zw, rig)
    stroke(P, w, col, a)          a painted line in the x-z plane (points (x, z)), its width w at each point; a: under 1 it shines
    moon(r), star(r, n), ring(r, w), curl(r, turns), dot(r), sign(i, h)      flat shapes round the nought, facing -y
    lay(skin, shape, at, out, up, lift, k, roll)     the flat shape laid on the skin like a decal: at: a point near its middle, out: from where it is laid on (outward); .root: the skin's nearest corner for each of its own (weights: W[:, d.root])
    near(skin, p)                 the skin's nearest corners to points"""
from zw import *; from rig import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector as Vec
import zw
def leaf(L, W, col='leaf', bend_=.25, fold=.25, n=5, tip=None, wide=.42, sway=1.0, thick=0.0):
    """zw.leaf, tried again when its last corner is no number (some values of `wide`)"""
    for k in (0, .003, .007, .011):
        with np.errstate(invalid='ignore'): s = zw.leaf(L, W, col, bend_, fold, n, tip, wide + k, sway, thick)
        if np.isfinite(s.p).all(): return s
    raise ValueError('leaf')
def flat_(p, f, col, a): s = Skin(np.array(p, float), np.array(f)); s = paint_(s, col); s.a[:] = a; return s
def stroke(P, w, col='cyan', a=.15, n=None, ends=True):
    P = np.asarray(P, float); n = n or max(4, len(P) * 3); T = np.linspace(0, 1, n + 1); Q = np.array([spline(P, t) for t in T]) if len(P) > 2 else P[0] + (P[1] - P[0]) * T[:, None]; w = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)); D = unit(np.gradient(Q, axis=0)); N = np.stack([-D[:, 1], D[:, 0]], 1); p, f = [], []
    for i in range(n + 1): p += [(*(Q[i] - N[i] * w[i] / 2), ), (*(Q[i] + N[i] * w[i] / 2), )]
    for i in range(n): k = i * 2; f += [(k, k + 2, k + 3), (k, k + 3, k + 1)]
    return flat_([(x, 0, z) for x, z in p], f, col, a)
def fan_(o, col, a, rings=2):
    o = np.asarray(o, float); c = o.mean(0); n = len(o); p = [(c[0], 0, c[1])]; f = []
    for r in range(1, rings + 1): p += [(*(c + (q - c) * r / rings), ) for q in o]
    p = [q if len(q) == 3 else (q[0], 0, q[1]) for q in p]; f += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for r in range(1, rings):
        for i in range(n): x, y = 1 + (r - 1) * n + i, 1 + (r - 1) * n + (i + 1) % n; f += [(x, x + n, y + n), (x, y + n, y)]
    return flat_(p, f, col, a)
def moon(r=.1, fat=.42, col='cyan', a=.12, n=16, turn_=0.0):
    t = np.linspace(-2.15, 2.15, n + 1); c = np.stack([np.cos(t), np.sin(t)], 1) * r * .82; w = fat * r * 1.15 * np.cos(t / 2.15 * math.pi / 2) ** .75; q = math.radians(turn_); M = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]); s = stroke(c @ M.T, w, col, a, n); return s
def star(r=.05, n=4, inner=.34, col='white', a=.1, turn_=0.0): t = np.arange(2 * n) / (2 * n) * TAU + math.pi / 2 + math.radians(turn_); k = np.where(np.arange(2 * n) % 2 == 0, r, r * inner); return fan_(np.stack([np.cos(t) * k, np.sin(t) * k], 1), col, a, 1)
def dot(r=.03, col='cyan', a=.12, n=8): t = np.arange(n) / n * TAU; return fan_(np.stack([np.cos(t) * r, np.sin(t) * r], 1), col, a, 1)
def ring(r=.08, w=.02, col='cyan', a=.12, n=18, part=1.0, sq=1.0): t = np.linspace(0, TAU * part, n + 1); return stroke(np.stack([np.cos(t) * r, np.sin(t) * r * sq], 1), [w] * 2, col, a, n)
def curl(r=.1, turns=1.4, w=.025, col='cyan', a=.12, n=20): t = np.linspace(0, 1, n + 1); g = TAU * turns * t; q = r * (1 - t) ** .8 + r * .08; return stroke(np.stack([np.cos(g) * q, np.sin(g) * q], 1), [w * .3, w, w, w * .8], col, a, n)
def sign(i, h=.12, thick=.12, col='cyan', a=.12): return fuse([stroke([((x0 - .25) * h, (z0 - .5) * h), ((x1 - .25) * h, (z1 - .5) * h)], [h * thick] * 2, col, a, 1) for x0, z0, x1, z1 in RUNES[i % 10]])
from zw import _RUNES as RUNES
def near(k, p):
    from mathutils.kdtree import KDTree
    t = KDTree(len(k.p)); [t.insert(Vec(q), i) for i, q in enumerate(k.p)]; t.balance(); return np.array([t.find(Vec(q))[1] for q in p])
def lay(k, shape, at_, out=(0, 0, 1), up=(0, 0, 1), lift=.008, size=1.0, roll=0.0, far=None):
    if not hasattr(k, 'tree') or k.tree[1] != len(k.f): k.tree = (BVHTree.FromPolygons(k.p.tolist(), k.f.tolist()), len(k.f))
    t = k.tree[0]; d = unit(out); M = aim_face(d, up) @ R(0, roll, 0); s = copy(shape); q = np.asarray(at_, float) + (s.p * [1, 0, 1] * size) @ M.T; far = far or float(np.linalg.norm(np.ptp(k.p, 0))) * .5; o = np.zeros_like(q); n_ = np.zeros_like(q); Z = Vec(-d)
    for i, z in enumerate(q):
        h = t.ray_cast(Vec(z + d * far), Z)
        if h[0] is None or (np.array(h[0]) - z) @ d < -far * .8: h = t.find_nearest(Vec(z))
        nn = np.array(h[1]); nn = nn if nn @ d > 0 else -nn; o[i] = np.array(h[0]) + nn * (lift - s.p[i, 1] * size); n_[i] = nn
    s.p = o; e = s.p[s.f[0]]; s.n = unit(n_); s.f = s.f if np.cross(e[1] - e[0], e[2] - e[0]) @ d > 0 else s.f[:, ::-1]; s.root = near(k, s.p)
    if np.ptp(s.p, 0).max() > 1.9 * np.ptp(shape.p, 0).max() * size: print('    a sign fell over an edge and is left out', np.round(at_, 2)); return None
    return s
def aim_face(d, up=(0, 0, 1)):
    """a thing that faces -y turned to face d, its z as near `up` as may be"""
    y = -unit(d); u = np.asarray(up, float); x = np.cross(y, u); x = unit(x) if np.linalg.norm(x) > 1e-3 else unit(np.cross(y, (0, 1, 0))); return np.stack([x, y, np.cross(x, y)], 1)
def shine(c, r, col='cyan', a=.1, n=8, m=6): s = ball(c, r, col, n, m); s.a[:] = a; return s
def gem_eye(c, r, d, col='cyan', rim='ink', a=.1):
    """a bead of an eye: dark rim, a bright heart, a glint"""
    c = np.asarray(c, float); d = unit(d); o = ball(c, r, rim, 9, 6); i = ball(c + d * r * .30, r * .80, col, 9, 6); i.a[:] = a; dye(i, 'white', ss(.35, .95, (i.p - c) @ d / r) * .35); u = V(0, 0, 1) - d * d[2]; g = ball(c + unit(d + unit(u) * .55 + V(.25, 0, 0)) * r * 1.02, r * .22, 'white', 5, 4); g.a[:] = .05; return fuse([o, i, g])
# ---------------------------------------------------------------- movements of a man, laid end to end
def chained(m, name, segs, fade=.07, loop=False, also=None, **kw):
    """a movement for a Man out of parts of lent ones: segs [(source, from s, to s, secs it shall take), ...]; to = from: a pose held. fade: seconds the joints take. also(u, p, s) as in lend"""
    S_ = [m._src(q[0]) for q in segs]; T = np.cumsum([0] + [q[3] for q in segs]); tot = T[-1]
    def pose(i, t):
        q, h = S_[i]; _, a, b, d = segs[i]; x = float(np.clip((a + (b - a) * (t - T[i]) / max(d, 1e-6)) * 30, 0, len(q) - 1)); j = int(x); w = x - j; k = min(j + 1, len(q) - 1); return q[j] * (1 - w) + q[k] * w, h[j] * (1 - w) + h[k] * w
    def f(u, p):
        t = min(u * tot, tot - 1e-6); i = min(int(np.searchsorted(T, t, 'right') - 1), len(segs) - 1); D, h = pose(i, t)
        for j, w in ((i + 1, .5 * (1 - (T[i + 1] - t) / fade)) if i + 1 < len(segs) and T[i + 1] - t < fade else (i, 0), (i - 1, .5 * (1 - (t - T[i]) / fade)) if i and t - T[i] < fade else (i, 0)):
            if w > 0: E, g = pose(j, t); D, h = D * (1 - w) + E * w, h * (1 - w) + g * w
        U, _, Vt = np.linalg.svd(D); m.lay(p, U @ Vt, h, u=u, s=u * tot, also=also, **{**{k: v for k, v in m.nature.items() if k != 'also'}, **kw})
    m.clip(name, tot, f, loop)
def fastest(m, src, bone='RightHand'):
    """when that hand is fastest and where it is lowest or foremost, to know when a lent blow lands: (seconds, seconds)"""
    from man import PAR, SRC, _LN
    q, h = m._src(src); P = []
    for D, g in zip(q, h):
        W = {'Hips': g}; G = dict(zip(_LN, D))
        for n in _LN[1:]: W[n] = W[PAR[n]] + G[PAR[n]] @ (SRC[n] - SRC[PAR[n]])
        P.append(W[bone])
    P = np.array(P); v = np.linalg.norm(np.diff(P, axis=0), axis=1) * 30; return int(v.argmax()) / 30, int(P[:, 1].argmin()) / 30, round(float(v.max()), 1)
def cost(parts, n=14):
    """the dearest parts of a thing, in triangles: to know where to save"""
    q = sorted(((len(s.f), i, '%02x%02x%02x' % tuple((np.clip(s.c.mean(0), 0, 1) * 255).astype(int)), np.round(s.p.mean(0), 2).tolist()) for i, (s, _) in enumerate(parts)), reverse=True); print('   cost', sum(a for a, *_ in q), '; '.join('%d #%d %s %s' % a for a in q[:n]))
def world_of(m, name, f):
    """where every bone is in that picture of a finished clip: (turns, places)"""
    Q, T = m.clips[name]; f = f % len(Q); G, P = {}, {}
    for i, b in enumerate(m.order): a = m.bones[b][0]; G[b] = Q[f, i] if a is None else G[a] @ Q[f, i]; P[b] = m.head[b] + T[f, i] if a is None else P[a] + G[a] @ (m.head[b] - m.head[a] + T[f, i])
    return G, P
def own_way(m, name, bone, fn):
    """a finished clip in which one bone goes its own way through the world. fn(u, G, P) -> (turn, place) or None: as it was"""
    Q, T = m.clips[name]; n = len(Q); i = m.ix(bone); a = m.bones[bone][0]
    for f in range(n):
        G, P = world_of(m, name, f); o = fn(f / (n - 1), G, P)
        if o is not None: Q[f, i] = G[a].T @ o[0]; T[f, i] = G[a].T @ (np.asarray(o[1], float) - P[a]) - (m.head[bone] - m.head[a])
def turned(p, b, M, k): U, _, V_ = np.linalg.svd(p.R.get(b, np.eye(3)) * (1 - k) + M * k); p.R[b] = U @ V_
def bring(m, p, bones, to, pole, k=1.0):
    """an arm (or any chain) brought to a place of the world, k: how far"""
    if k < .01: return
    old = {b: p.R.get(b, np.eye(3)).copy() for b in bones}; reach_to_(m, p, bones, to, pole)
    for b in bones: M = p.R[b]; p.R[b] = old[b]; turned(p, b, M, k)
from many import reach_to as reach_to_
def beats(m, **t):
    """before saving: every blow at .45 of its clip, as the game plays them. t: clip=second at which it lands now. The way up keeps its rhythm; a clip whose blow lay far off gets a new length, so that what comes after keeps about its pace"""
    for name, at_ in t.items():
        Q, T = m.clips[name]; n = len(Q); D = (n - 1) / 30; new = D if abs(at_ / D - .45) < .045 else float(np.clip((D - at_) / .55, .78 * D, 1.30 * D)); k = int(round(new * 30)) + 1; u = np.linspace(0, 1, k); s = np.interp(u, [0, .45, 1], [0, at_ / D, 1]) * (n - 1); i = np.minimum(s.astype(int), n - 2); f = s - i
        A = Q[i] * (1 - f)[:, None, None, None] + Q[i + 1] * f[:, None, None, None]; U, _, V_ = np.linalg.svd(A); m.clips[name] = (U @ V_, T[i] * (1 - f)[:, None, None] + T[i + 1] * f[:, None, None]); print('  %-14s blow %.2f of %.2f s -> %.2f of %.2f s' % (name, at_, D, .45 * (k - 1) / 30, (k - 1) / 30))
def sound(s):
    """no corner without a normal: a normal of no length is no number to the shader, and with the glow one such corner can blacken the whole picture. Such a corner takes the normal of its face"""
    c = 0
    for _, k, W in s.parts:
        n = np.array(k.normals(), float); bad = ~(np.linalg.norm(n, axis=1) > .5)
        if not bad.any(): continue
        P = k.p[k.f]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); big = np.linalg.norm(fn, axis=1); n[bad] = (0, 0, 1)
        for i in np.argsort(big): n[k.f[i][bad[k.f[i]]]] = fn[i] / big[i] if big[i] > 1e-12 else (0, 0, 1)
        k.n = n; c += int(bad.sum())
    if c: print('  %d corners had no normal: mended' % c)
_save = Rig.save
def _sound_save(s, *a, **k): sound(s); return _save(s, *a, **k)
Rig.save = _sound_save
