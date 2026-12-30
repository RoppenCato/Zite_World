"""The tailor's shop: what the magician's clothes are cut and sewn from (Percy, AD's helper for cloth, 2026-12-30). from sew import *      it brings zw, rig, man, the hero's body (B) and the smithy's ornaments (arms.py) too.
Every garment is a NET laid over the body's own shape, so that the same design fits him and her:
  c = Cut('m')                          his measures: c.J joints, c.hip(angle, z) and c.torso(angle, z) how far the body stands out there, c.on(p, out) points brought `out` metres off the skin
  cone(c, prof, ..)                     what hangs from the waist: skirts, coat tails. prof [(z, half width, before, behind)]; it never goes nearer to the body than `snug`; folds
  sleeve(c, prof, ..)                   a left sleeve, its mouth hanging `droop` low; twin(part) is the right one
  yoke(c, ..)                           what lies on the shoulders: collars, capelets, mantles; neck to hem, angle by angle
  cape(c, ..)                           what hangs down the back, on the nine cape bones
  head_(rings) / brim(..)               hats: rings from below upward
  body_(c, ..)                          the robe's upper part, neck to hips, from the body's own field
ANGLES go 0 before, 90 his left, 180 behind, 270 his right (degrees); the net's columns run that way, its rows downward (hats: upward).
A net's skin: n.skin(col, lab, cols)    lab[row, column] a number for each cell, cols their colours: edges between colours are clean; -1 leaves a hole.
A net bears ornaments: n.on(shape, angle or column, row or z, ..)   any flat thing made for the side -y (arms.py: moon, star, plate, line, leafp; zw: rune) is laid on the cloth and goes with it.
A part is (Skin, weights); a piece is a list of parts; c.piece('chest', [parts]) paints it (finish) and hangs it on the hero as chest_m or chest_f. s.k (0 to 1) of a skin keeps violet shade off yellow and white.
WHERE PIECES MEET: ../armor_w/SEAMS.md. The long skirt (legs) lies .012 off down to z .90 and stays under BACK (its half depth behind) so that a cape of any chest goes over it.
drape(angle, z)                         the skirt's shares of hips, thighs, shins: learnt by drape.py"""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_H, os.path.join(_H, '..', 'hero'), os.path.join(_H, '..', 'weapons')]
from zw import *
from rig import *
from man import *
import body as B
from arms import path, sym, circle, rays_out, crescent, shift, plate, steel_, sheen, twin as _twoside, two, mx, ice_, wood_, bark_, line, bolt, shard, cut as gemcut, orbstone, gemstone, star, moon, leafp, flower_, bloom, shell, scarab, wing, fur, curl, root, spike, rod, turned, faced, LAPIS, TURQ, SAP, WISP, FROST, BOLT, VOID, STAR, RUNE
AD = os.path.abspath(os.path.join(_H, '..', '..', '..', '..')); WORK = os.path.join(AD, 'work', 'armor_m'); OUTM = os.path.join(AD, 'out', 'game', 'models', 'armor')
rad = np.radians
_metal = metal
def metal(s, kind='steel', mask=None, **k):
    """zw.metal, its light the same from before and from behind: the player sees himself from behind"""
    if s.n is None: s.normals()
    n = s.n; s.n = n * [1, 0, 1] - np.abs(n) * [0, 1, 0]; _metal(s, kind, mask, **k); s.n = n; return s
def backless(s):
    """a thing that lies on cloth needs no back"""
    e = s.p[s.f]; n = unit(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])); hid = (n[:, 1] > .97) & (e[:, :, 1].min(1) > s.p[:, 1].max() - .0025)
    if not hid.any() or hid.all(): return s
    u, inv = np.unique(s.f[~hid], return_inverse=True); o = copy(s); o.p, o.f = s.p[u], inv.reshape(-1, 3); [setattr(o, k, getattr(s, k)[u]) for k in ('c', 'w', 'a', 'k', 'n') if getattr(s, k) is not None]; o.uv = None; return o
def wide_(f): return f
# ---------------------------------------------------------------- the body as a tailor knows it
def _field(sex):
    if (sex, True) not in B._F:
        os.makedirs(WORK, exist_ok=True); p = os.path.join(WORK, 'field_%s.npz' % sex); src = os.path.join(_H, '..', 'hero', 'body.py')
        if os.path.exists(p) and os.path.getmtime(p) > os.path.getmtime(src): z = np.load(p); f = Field.__new__(Field); f.lo, f.vox, f.d = z['lo'], float(z['vox']), z['d']; f.n = np.array(f.d.shape); f.far = .3; f.ax = [f.lo[i] + np.arange(f.n[i]) * f.vox for i in range(3)]; B._F[(sex, True)] = f
        else: f = B.field(sex); t = p + '.%d.npz' % os.getpid(); np.savez(t, d=f.d, lo=f.lo, vox=f.vox); os.replace(t, p)
    return B.field(sex)
def crop(f, lo, hi):
    """a part of a field, its own copy"""
    a = np.maximum(((np.asarray(lo, float) - f.lo) / f.vox).astype(int), 0); b = np.minimum(((np.asarray(hi, float) - f.lo) / f.vox).astype(int) + 2, f.n); g = Field.__new__(Field); g.vox = f.vox; g.lo = f.lo + a * f.vox; g.d = f.d[a[0]:b[0], a[1]:b[1], a[2]:b[2]].copy(); g.n = np.array(g.d.shape); g.far = .3; g.ax = [g.lo[i] + np.arange(g.n[i]) * g.vox for i in range(3)]; return g
_D = np.load(os.path.join(_H, 'drape.npz')) if os.path.exists(os.path.join(_H, 'drape.npz')) else None
def lab_(q): return lab(C(q))
def drape(th, z):
    """[5, n] the shares of Hips, LeftUpLeg, RightUpLeg, LeftLeg, RightLeg at angles (degrees) and heights"""
    W, Z = _D['W'].astype(float), _D['Z'][::-1]; r = len(Z) - 1 - np.interp(z, Z, np.arange(len(Z))); a = (np.asarray(th, float) % 360) / 360 * W.shape[2]; i = np.minimum(r.astype(int), len(Z) - 2); k = a.astype(int) % W.shape[2]; u, v = r - i, a - np.floor(a); q = (k + 1) % W.shape[2]; return W[:, i, k] * (1 - u) * (1 - v) + W[:, i + 1, k] * u * (1 - v) + W[:, i, q] * (1 - u) * v + W[:, i + 1, q] * u * v
class Cut:
    def __init__(c, sex='m'):
        c.sex = sex; c.f = _field(sex); c.m = B.hero(sex); c.J = c.m.J; c.he = sex == 'm'; c.done = {}; c._w = {}
        c.th = np.arange(0, 360, 5.0); c.zz = np.arange(.50, 1.345, .02); T, Z = np.meshgrid(rad(c.th), c.zz, indexing='ij'); c.R0 = c.ray(np.stack([T * 0, T * 0 + .012, Z], -1).reshape(-1, 3), np.stack([np.sin(T), -np.cos(T), T * 0], -1).reshape(-1, 3), 0.0, .30).reshape(T.shape); c.R0 = np.where(c.zz[None] > 1.2, np.minimum(c.R0, .225), c.R0)
    def ray(c, o, d, out, far, step=.006):
        """how far along each ray from o the skin (and `out` more) ends, coming from outside"""
        t = np.arange(far, 0, -step); v = c.f.at((o[:, None] + d[:, None] * t[None, :, None]).reshape(-1, 3)).reshape(len(o), -1) - (out if np.isscalar(out) else np.asarray(out)[:, None]); i = np.where((v < 0).any(1), (v < 0).argmax(1), len(t) - 1); j = np.maximum(i - 1, 0); a, b = v[np.arange(len(o)), j], v[np.arange(len(o)), i]; k = np.where((a > 0) & (b < 0), a / np.maximum(a - b, 1e-9), 0); return t[j] + (t[i] - t[j]) * k
    def torso(c, th, z):
        """the body's half width from the middle line at an angle (degrees) and height, .5 to 1.34"""
        th, z = np.broadcast_arrays(np.asarray(th, float) % 360, np.asarray(z, float)); a = th / 5; i = a.astype(int) % 72; j = (i + 1) % 72; u = a - np.floor(a); r = np.clip((z - c.zz[0]) / .02, 0, len(c.zz) - 1.001); k = r.astype(int); v = r - k; R_ = c.R0; return (R_[i, k] * (1 - u) + R_[j, k] * u) * (1 - v) + (R_[i, k + 1] * (1 - u) + R_[j, k + 1] * u) * v
    def grad(c, p, e=.004): return unit(np.stack([c.f.at(p + np.eye(3)[i] * e) - c.f.at(p - np.eye(3)[i] * e) for i in range(3)], -1))
    def on(c, p, out=0.0, n=6):
        """points brought to `out` metres off the skin; for points not further than 6 cm from it"""
        p = np.asarray(p, float).reshape(-1, 3).copy(); far = np.maximum(np.asarray(out, float) - .02, 0)
        for _ in range(n): p -= c.grad(p) * (c.f.at(p) - np.minimum(out, .02))[:, None] * .9
        return p + (c.grad(p) * np.broadcast_to(far, len(p))[:, None] if np.any(far) else 0)
    def wear(c, p): return B.wear(c.m, np.asarray(p, float).reshape(-1, 3))
    def solid(c, n, b): return c.m.solid(range(n), b)
    def lay(c, s, side='back', at_=(0, 1.2), out=.03, rigid=None):
        """a flat thing made for the side -y laid on his breast ('front') or back, its nought at (x, z); it follows the body's swell; rigid: a bone it all goes with"""
        s = backless(copy(s)); k = 1 if side == 'front' else -1; x, z, h = s.p[:, 0] * k + at_[0], s.p[:, 2] + at_[1], -s.p[:, 1]; o = np.stack([x, x * 0 + .012, z], 1); d = np.tile([0, -1.0 * k, 0], (len(x), 1)); y = c.ray(o, d, .012, .30); q = o + d * y[:, None]; g = c.grad(q); g = unit(g * [1, 1, .6] + d * .4); s.p = q + g * (h + out - .012)[:, None]; W = c.solid(len(x), rigid) if rigid else c.wear(q); s.n = None; f = s.f; e = s.p[f]; bad = (np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]).sum(0) * 0).sum(); s = crisp(s, 42); W = _follow(q, W, s, h + out - .012, g) if len(s.p) != len(x) else W; return (s, W)
    def piece(c, name, parts, reach=.09, ao=.62, edge=.42, sun=.30, low=.38, brush=.45, rays=14, budget=None):
        """painted last, all of one hand, and hung on the hero"""
        K, W = [], []
        def go(q):
            if q is None: return
            if isinstance(q, list): [go(z) for z in q]; return
            k, w = q
            if isinstance(k, (list, tuple)): k = fuse(list(k))
            w = c.solid(len(k.p), w) if isinstance(w, str) else w; assert w.shape == (len(c.m.order), len(k.p)), (name, w.shape, len(k.p)); K.append(k); W.append(w)
        go(parts); s = fuse(K); os.environ.get('STAT') and print('      ', name, len(s.f), '=', ' '.join(str(len(k.f)) for k in K)); a = s.a.copy(); s.a = a * (1 - .85 * np.clip(s.k, 0, 1)); s.leaf = False; s = finish(s, ao=ao, reach=reach, edge=edge, sun=sun, low=low, brush=brush, ground=None, rays=rays); s.a = a; s.k[:] = 0; s.w[:] = 0; n = '%s_%s' % (name, c.sex); c.m.add(n, s, np.concatenate(W, 1)); c.done[n] = len(s.f); return s
def _follow(q, W, s, h, g):
    P = q + g * np.asarray(h)[:, None]; o = np.zeros((len(W), len(s.p)))
    for i in range(0, len(s.p), 1024): o[:, i:i + 1024] = W[:, ((s.p[i:i + 1024, None] - P[None]) ** 2).sum(2).argmin(1)]
    return o
def twin(part):
    """the same on his right: (Skin, weights) turned round, every Left bone's share given to the Right"""
    if isinstance(part, list): return [twin(q) for q in part]
    s, W = part; order = B.hero.order_ if hasattr(B.hero, 'order_') else B.hero('m').order; B.hero.order_ = order; sw = lambda n: n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if 'Left' in n or 'Right' in n else 'capeR' + n[5] if n.startswith('capeL') else 'capeL' + n[5] if n.startswith('capeR') else n
    if isinstance(W, str): return (mirror(s), sw(W))
    return (mirror(s), W[[order.index(sw(n)) for n in order]])
def pair(part): return [part, twin(part)]
def zones(s, lab, cols):
    """every face its own colour by lab [faces], with clean edges and the roundness kept; lab -1: that face is left out"""
    if s.n is None: s.normals()
    lab = np.asarray(lab); keep = lab >= 0; f, lab = s.f[keep], lab[keep]; key = f.ravel() * 64 + np.repeat(lab, 3); u, inv = np.unique(key, return_inverse=True); v = u // 64; o = Skin(s.p[v], inv.reshape(-1, 3)); o.n, o.w, o.k, o.a = s.n[v], s.w[v], s.k[v], s.a[v]; o.c = np.array([C(q) for q in cols])[u % 64]; o.src = v; o.lab = u % 64; return o
# ---------------------------------------------------------------- nets
class Net:
    """points [m rows, n columns, 3] with weights [bones, m, n]; closed: the last column goes on into the first; up: its rows go upward (hats)"""
    def __init__(s, P, W, closed=False, up=False, ang=None):
        s.P = np.asarray(P, float); s.m, s.n = s.P.shape[:2]; s.W = W if isinstance(W, str) else np.asarray(W).reshape(-1, s.m, s.n); s.closed, s.up = closed, up; s.ang = ang; s._n = None; s.fold = np.zeros((s.m, s.n))
    @property
    def nc(s): return s.n if s.closed else s.n - 1
    def _faces(s): i, k = np.meshgrid(np.arange(s.m - 1), np.arange(s.nc), indexing='ij'); i, k = i.ravel(), k.ravel(); a, d = i * s.n + k, i * s.n + (k + 1) % s.n; b, c = a + s.n, d + s.n; alt = (i + k) % 2 == 0; f = np.stack([np.where(alt[:, None], np.stack([a, b, c], 1), np.stack([a, b, d], 1)), np.where(alt[:, None], np.stack([a, c, d], 1), np.stack([b, c, d], 1))], 1).reshape(-1, 3); return f[:, ::-1] if s.up else f
    @property
    def N(s):
        if s._n is None: k = Skin(s.P.reshape(-1, 3), s._faces()); s._n = k.normals().reshape(s.m, s.n, 3)
        return s._n
    def skin(s, col='linen', lab=None, cols=None, fold=.55, hem=None, lining=None, k=0.0, ramp=None, a=1.0):
        """(Skin, weights). fold: how strongly its folds are painted; hem: metres its last row is turned in (gives the edge a thickness); lining: a colour for an inner side, a second skin a little within; k: how much shade is kept off it; ramp: colours along its rows [(0..1, colour) ..] where the label is 0; a under 1: it shines"""
        P, W, F_, fl = s.P, s.W, s._faces(), s.fold; L = np.zeros(s.m - 1 and (s.m - 1, s.nc), int) if lab is None else np.broadcast_to(np.asarray(lab), (s.m - 1, s.nc)); L = np.repeat(L.ravel(), 2); q = Skin(P.reshape(-1, 3), F_); q.n = s.N.reshape(-1, 3).copy(); o = zones(q, L, cols or [col]); src = o.src; fv = np.asarray(fl).reshape(-1)[src]
        if ramp is not None: t = (src // s.n) / (s.m - 1); lo = np.array([lab_(q) for _, q in ramp]); g = unlab(np.stack([np.interp(t, [q for q, _ in ramp], lo[:, i]) for i in range(3)], 1)); o.c = np.where((o.lab == 0)[:, None], g, o.c)
        c0 = o.c; o.a[:] = a
        if fold: o.c = np.where((fv < 0)[:, None], mix(o.c, dusky(tone(c0, .92, 1.12), .55), np.clip(-fv, 0, 1) * fold), mix(o.c, sunny(c0, .7), np.clip(fv, 0, 1) * fold))
        o.k[:] = k; WW = s.W if isinstance(s.W, str) else s.W.reshape(len(s.W), -1)[:, src]; out = [(o, WW)]; lastlab = L.reshape(s.m - 1, s.nc, 2)[-1, :, 0]
        if hem:
            e = Net(np.stack([P[-1], P[-1] - s.N[-1] * hem]), 'x' if isinstance(s.W, str) else np.stack([s.W[:, -1], s.W[:, -1]], 1), s.closed, s.up); e.W = s.W if isinstance(s.W, str) else e.W; z = e.skin(ramp[-1][1] if ramp is not None and cols is None else col, lastlab[None], cols if ramp is None or cols is None else [ramp[-1][1], *cols[1:]], 0, k=k, a=a); dye(z[0], dusky(z[0].c, .5), .6); out.append(z)
        if lining: e = Net(P - s.N * (hem or .006), s.W, s.closed, s.up); z = e.skin(lining, np.where(np.asarray(L.reshape(s.m - 1, s.nc, 2)[..., 0]) < 0, -1, 0), [lining], 0, k=k); z[0].f = z[0].f[:, ::-1]; z[0].n = -z[0].n; out.append(z)
        return out if len(out) > 1 else out[0]
    def _bil(s, A, i, k):
        i = np.clip(i, 0, s.m - 1.0001); i0 = i.astype(int); u = (i - i0)[:, None]
        if s.closed: k = np.mod(k, s.n); k0 = k.astype(int) % s.n; k1 = (k0 + 1) % s.n
        else: k0 = np.clip(k.astype(int), 0, s.n - 2); k1 = k0 + 1
        v = (k - np.floor(k) if s.closed else k - k0)[:, None]; return (A[i0, k0] * (1 - v) + A[i0, k1] * v) * (1 - u) + (A[i0 + 1, k0] * (1 - v) + A[i0 + 1, k1] * v) * u
    def col_(s, ang): return np.interp(np.asarray(ang, float) % 360 if s.closed else ang, np.append(s.ang, s.ang[0] + 360) if s.closed else s.ang, np.arange(s.n + (1 if s.closed else 0)))
    def place(s, x, z, h, k0, i0):
        """points x along the columns, z up, h out, from the net's place (row i0, column k0)"""
        kk = np.full(s.m, float(k0)); col = s._bil(s.P, np.arange(s.m, dtype=float), kk); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(col, axis=0), axis=1))]); l0 = np.interp(i0, np.arange(s.m), L); i = np.interp(l0 + (z if s.up else -z), L, np.arange(s.m)); e = .5; w = np.linalg.norm(s._bil(s.P, i, np.full(len(x), k0 + e)) - s._bil(s.P, i, np.full(len(x), k0 - e)), axis=1) / (2 * e) if s.closed or True else 1; k = k0 + (-x if s.up and False else x) / np.maximum(w, 1e-4)
        if not s.closed: k = np.clip(k, 0, s.n - 1)
        n = unit(s._bil(s.N, i, k)); over = np.maximum(0, (l0 + (z if s.up else -z)) - L[-1]); d = unit(col[-1] - col[-2]); p = s._bil(s.P, i, k) + n * h[:, None] + d * over[:, None]; W = None if isinstance(s.W, str) else s._bil(np.moveaxis(s.W, 0, -1), i, k).T; return p, W, i, k
    def on(s, shape, ang=0, row=None, z=None, out=.004, size=1.0, turn=0.0, fine=0, crisp_=42):
        """a flat thing made for -y (x along the cloth, z up it) laid on the net at an angle and a row (or height z); fine: how often it is divided first, so that it can bend"""
        q = backless(copy(shape))
        if turn or size != 1: q = at(q, (0, 0, 0), (0, turn, 0), size)
        if fine: q = subdivide(q, fine)
        k0 = float(s.col_(ang)) if s.ang is not None else float(ang)
        if row is None: c = s._bil(s.P, np.arange(s.m, dtype=float), np.full(s.m, k0))[:, 2]; row = float(np.interp(z, c[::-1], np.arange(s.m)[::-1])) if c[0] > c[-1] else float(np.interp(z, c, np.arange(s.m)))
        p, W, i, k = s.place(q.p[:, 0], q.p[:, 2], -q.p[:, 1] + out, k0, row); q.p = p; q.n = None; src = np.arange(len(p)); q.w = src.astype(float); r = crisp(q, crisp_); idx = r.w.astype(int); r.w = np.zeros(len(r.p)); return (r, s.W if isinstance(s.W, str) else W[:, idx])
def folds(n, m, k, amp, seed=0, sharp=.25, grow=1.3, closed=True):
    """[m, n] of folds: k of them round, growing downward: (metres out, -1..1 for the paint)"""
    g = rng(seed); u = np.arange(n) / (n if closed else n - 1); a = u * k * TAU + .9 * np.sin(u * TAU * 2 + g.uniform(0, 6)) + .5 * np.sin(u * TAU * 3 + g.uniform(0, 6)); w = np.sin(a) + sharp * np.sin(2 * a + 1); h = .75 + .5 * noise(u * k * .5 + seed, seed * 1.3) if closed else 1; t = np.linspace(0, 1, m) ** grow; w = w * h; return t[:, None] * w[None] * amp, t[:, None] ** .6 * w[None]
# ---------------------------------------------------------------- what hangs from the waist
BACK = [(1.0, .125), (.90, .150), (.72, .180), (.52, .218), (.30, .28), (.12, .34), (0, .37)]
def flare(a, f=.62, b=1.0, z1=.12):
    """the long skirt's profile: a: how wide its hem is (half); f: before against that; behind: BACK, times b"""
    Z = [z1, .30, .52, .72, .86, .92, 1.0]; k = [1.0, .87, .70, .53, .42, .385, .38]; bz, by = np.array(BACK[::-1]).T; return [(z, max(a * q, .0), a * q * lerp(f, .8, ss(.12, .8, z)), float(np.interp(z, bz, by)) * b) for z, q in zip(Z, k)]
def oval_r(th, a, f, b): s, co = np.sin(rad(th)), np.cos(rad(th)); return 1 / np.sqrt((s / a) ** 2 + (co / np.where(co > 0, f, b)) ** 2)
class Hang:
    """the surface of a skirt: r(angle, z), for the skirt itself and for whatever hangs over it"""
    def __init__(h, c, prof, snug=.022): h.c, h.prof, h.snug = c, sorted(prof), snug; h.z = np.array([p[0] for p in h.prof]); h.a, h.f, h.b = (np.array([p[i] for p in h.prof], float) for i in (1, 2, 3))
    def r(h, th, z): th, z = np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float)); q = oval_r(th, np.interp(z, h.z, h.a), np.interp(z, h.z, h.f), np.interp(z, h.z, h.b)); t = h.c.torso(th, np.maximum(z, .62)) + h.snug * 1.0; e = q - t; k = .03; return np.where(z > .60, t + np.maximum(e, 0) + np.exp(-np.abs(e) / k) * k * .35, q)
    def pt(h, th, z, out=0.0): r = h.r(th, z) + out; return np.stack([r * np.sin(rad(th)), .012 - r * np.cos(rad(th)), np.broadcast_to(np.asarray(z, float), r.shape)], -1)
    def W(h, th, z):
        """weights: drape's below, the body's own near the belt"""
        th, z = (q.ravel() for q in np.broadcast_arrays(np.asarray(th, float), np.asarray(z, float))); D = drape(th, z); o = np.zeros((len(h.c.m.order), len(z))); [o.__setitem__(h.c.m.ix(b), D[i]) for i, b in enumerate(('Hips', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'))]; t = ss(.95, 1.04, z)
        if t.max() > 0: j = t > 0; r = h.c.torso(th[j], z[j]); w = h.c.wear(np.stack([r * np.sin(rad(th[j])), .012 - r * np.cos(rad(th[j])), z[j]], 1)); w[[h.c.m.ix(b) for b in ('LeftUpLeg', 'RightUpLeg')]] *= .0; w /= np.maximum(w.sum(0), 1e-9); o[:, j] = o[:, j] * (1 - t[j]) + w * t[j]
        return o
def cone(c, prof, z0=1.0, n=40, m=9, snug=.022, k=11, amp=.018, seed=0, hem=None, a0=0, a1=360, rows=None, sharp=.25, grow=1.3, z1=None):
    """a skirt from z0 to the lowest of prof. hem(angle): its lower edge there, metres added; rows: extra heights as parts 0..1 of the length (for clean bands); a0, a1: only that part of the round (an open front: 20, 340)"""
    h = prof if isinstance(prof, Hang) else Hang(c, prof, snug); z1 = z1 if z1 is not None else h.z[0]; closed = a1 - a0 >= 360; T = np.linspace(0, 1, m) if rows is None else np.asarray(rows, float); th = a0 + (a1 - a0) * np.arange(n) / (n if closed else n - 1); low = np.array([z1 + (hem(a) if hem else 0) for a in th]); Zs = z0 + (low[None] - z0) * T[:, None]; TH = np.broadcast_to(th, Zs.shape); fo, pa = folds(n, len(T), k * (a1 - a0) / 360, amp, seed, sharp, grow, closed); u = T[:, None]; fo = np.interp(T, np.linspace(0, 1, 40), np.linspace(0, 1, 40) ** grow)[:, None] * (fo[-1] if amp else 0) if len(T) > 1 else fo; pa = (T[:, None] ** .6) * pa[-1]; N = Net(h.pt(TH, Zs, fo), h.W(TH, Zs), closed, False, th); N.fold = pa; N.h = h; N.th, N.Z = TH, Zs; return N
def flap(h, ang, z0, z1, wid, out=.012, m=7, n=5, curl=0.0, cup=.0, sway=0.0, tip=0.0, end=0.0):
    """a panel hanging over a skirt's surface: at an angle, from z0 down to z1; wid: its width (a number, or several from above to below); out: how far off (a number or several); curl: its end stands further out; cup: its sides nearer; tip: its middle longer than its sides (metres, or under nought a swallow's tail); end: how it leans aside (degrees at its foot)"""
    T = np.linspace(0, 1, m); w = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(wid))), np.atleast_1d(wid)); o = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(out))), np.atleast_1d(out)) + curl * T ** 4; X = np.linspace(-1, 1, n); Zs = z0 + (z1 - z0) * T[:, None] - tip * (1 - np.abs(X)[None]) * T[:, None] ** 3; r = h.r(np.full(m, float(ang)), Zs[:, n // 2]); TH = ang + end * T[:, None] ** 1.5 + np.degrees((X[None] * w[:, None] / 2) / np.maximum(r, .05)[:, None]); P = h.pt(TH, Zs, o[:, None] + cup * (1 - X[None] ** 2) * np.minimum(1, w[:, None] * 8)); N = Net(P, h.W(TH, Zs), False, False, None); N.fold = np.broadcast_to((1 - np.abs(X) * 2)[None] * .5, (m, n)).copy(); N.h = h; return N
def tongue(N, ang, row, L, wid, out=.010, m=6, n=3, curl=0.0, cup=0.0, lean=0.0, rim=0.0, bow=None):
    """a petal, leaf, feather or strap laid on any net along its rows: from an angle and a row, L metres long, wid (a number or several along it) wide; curl: how far its tip stands off, cup: how far its middle does; lean: metres its tip goes aside; rim: the part of its half width that is border (then n is 5 and lab_rim() names the cells); bow(t): metres more off the cloth"""
    T = np.linspace(0, 1, m); w = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(wid))), np.atleast_1d(wid)); X = np.array([-1, -1 + rim, 0, 1 - rim, 1]) if rim else np.linspace(-1, 1, n); n = len(X); x = X[None] * w[:, None] / 2 + (lean * T ** 1.4)[:, None]; o = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(out))), np.atleast_1d(out)) + curl * T ** 2.2 + (np.array([bow(t) for t in T]) if bow else 0); h = o[:, None] + cup * (1 - X[None] ** 2) * (w / max(w.max(), 1e-6))[:, None]; z = np.broadcast_to((T * L * (1 if N.up else -1))[:, None], x.shape); k0 = float(N.col_(ang)) if N.ang is not None else float(ang); p, W, _, _ = N.place(x.ravel(), z.ravel(), h.ravel(), k0, row); q = Net(p.reshape(m, n, 3), N.W if isinstance(N.W, str) else W, False, N.up, None); q.fold = np.broadcast_to((1 - np.abs(X) * 2)[None] * .6, (m, n)).copy(); return q
def rimmed(N, last=True):
    """labels for a tongue or flap with rim: 0 the field, 1 the border (its sides, and its last row)"""
    l = np.zeros((N.m - 1, N.nc), int); l[:, 0] = l[:, -1] = 1
    if last: l[-1] = 1
    return l
def pin(N, ang, row, s, out=.0, up=(0, 0, 1), level=True, turn=0.0):
    """a stiff thing (made with its face to -y, its nought where it is fastened) set on a net at an angle and a row; all of it goes with that one place"""
    k0 = float(N.col_(ang)) if N.ang is not None else float(ang); p, W, i, k = N.place(np.zeros(1), np.zeros(1), np.zeros(1), k0, row); n = unit(N._bil(N.N, i, k)[0]); n = unit(n * [1, 1, 0]) if level else n; z = unit(np.asarray(up, float) - n * (n @ np.asarray(up, float))); M = np.stack([np.cross(-n, z), -n, z], 1); q = at(s, p[0] + n * out, M @ R(0, turn, 0)); return (q, N.W if isinstance(N.W, str) else np.repeat(W, len(q.p), 1))
def piping(N, row, r=.007, col='gold', out=.0, n=4, kind=None, every=1):
    """a cord or wire along a row of a net"""
    i = int(row); P = N.P[i] + N.N[i] * out; idx = np.arange(0, N.n, every); P = P[idx]; P = np.concatenate([P, P[:1]]) if N.closed else P; m = len(P); D = unit(np.gradient(P, axis=0)); D[0] = D[-1] = unit(P[1] - P[-2]) if N.closed else D[0]; A = np.arange(n) / n * TAU; nn = N.N[i][idx]; nn = np.concatenate([nn, nn[:1]]) if N.closed else nn; b = np.cross(D, nn); G = P[:, None] + nn[:, None] * (np.cos(A) * r)[None, :, None] + b[:, None] * (np.sin(A) * r)[None, :, None]; s = loft(G, col, (False, False)); s.normals(); c = G.mean(1); bad = ((s.n[:m * n] - 0) * (G.reshape(-1, 3) - np.repeat(c, n, 0))).sum() < 0; s.f = s.f[:, ::-1] if bad else s.f; s.normals(); kind and metal(s, kind); j = np.append(idx, idx[0]) if N.closed else idx; return (s, N.W if isinstance(N.W, str) else np.repeat(N.W[:, i][:, j], n, 1))
def furry(part, n, ln=.06, wd=.035, col='#e8f2ff', tip='white', flow=(0, 0, -1), where=None, seed=0, lift=.5, k=.5):
    """tufts of fur on a part, going with it"""
    s, W = part; f = fur_on(s, n, ln, wd, flow, col, tip, where, seed, lift, 2); f.k[:] = k; f.w[:] = 0; return (f, W if isinstance(W, str) else W[:, f.root])
def hoodw(c, p, z0=1.50, z1=1.62): t = ss(z0, z1, p[..., 2]).ravel(); return c.m.share(Skin(np.zeros((len(t), 3)), [[0, 0, 0]]), {'Head': t, 'Neck': (1 - t) * .6, 'Spine2': (1 - t) * .4})
def hood(c, rings, n=22, tilt=0.0):
    """a hood: rings from the neck up [(z, half width, half depth, middle y, open: degrees of the face each side[, x])]"""
    P = []
    for q in rings: th = np.linspace(q[4], 360 - q[4], n); P.append(ring_(q[1], q[2], q[0], n, (q[5] if len(q) > 5 else 0, q[3]), tilt, 2.0, th))
    P = np.array(P); return Net(P, hoodw(c, P), False, True, None)
def edge_(N, r=.012, col='gold', n=4, kind=None, bottom=False):
    """a roll along a hood's opening: up one side, over the top, down the other"""
    P = np.concatenate([N.P[:, 0], N.P[::-1, -1][1:]]); W = np.concatenate([N.W[:, :, 0], N.W[:, ::-1, -1][:, 1:]], 1) if not isinstance(N.W, str) else None; keep = np.concatenate([[True], np.linalg.norm(np.diff(P, axis=0), axis=1) > .006]); P, W = P[keep], None if W is None else W[:, keep]; m = len(P); T = np.linspace(0, 1, int(m * 1.3)); s = pipe(P, r, n, len(T) - 1, col, ends=(None, None)); kind and metal(s, kind); j = np.linspace(0, m - 1, len(T)); i = np.minimum(j.astype(int), m - 2); u = j - i; w = N.W if W is None else np.repeat(W[:, i] * (1 - u) + W[:, i + 1] * u, n, 1); return (s, w)
def flat(o, thick=.012, col='white'):
    """a cut-out that lies on cloth: a front and its edge, no back; outline [(x, z)]"""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    o = np.asarray(o, float); o = o if (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum() > 0 else o[::-1]; n = len(o); T = np.array([t if np.cross(np.append(o[t[1]] - o[t[0]], 0), np.append(o[t[2]] - o[t[0]], 0))[2] > 0 else t[::-1] for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in o]])]); k = np.arange(n); j = (k + 1) % n; p = np.concatenate([np.stack([o[:, 0], np.full(n, y), o[:, 1]], 1) for y in (-thick / 2, thick / 2)]); s = Skin(p, np.concatenate([T, np.stack([k, k + n, j + n], 1), np.stack([k, j + n, j], 1)])); s = crisp(s, 30); return dye(s, col, 1.0)
def rune_(i, h, thick=.13, col=RUNE, a=.08, deep=.012, both=False):
    """zw.SIGNS made to lie on cloth: each line one flat band with mitred corners, its middle at the nought; both: written on both sides"""
    import zw; L = []; r = h * thick / 2
    for P in zw.SIGNS[i % 10]:
        p = np.array([(x * .62, z - .5) for x, z in P], float) * h; ring = len(p) > 3 and np.linalg.norm(p[0] - p[-1]) < h * .01; p = p[:-1] if ring else p; n = len(p); mid = p.mean(0); w_ = np.linalg.norm(p - mid, axis=1).mean()
        if ring and w_ < r * 1.6: L.append(flat(mid + (p - mid) * (1 + r / w_), deep, col)); continue      # too small for a hole (the eye's pupil)
        d = unit(np.diff(np.concatenate([p, p[:1]]), axis=0)); d = d if ring else np.concatenate([d[:n - 1], d[n - 2:n - 1]]); b = np.roll(d, 1, 0) if ring else np.concatenate([d[:1], d[:-1]])
        m = unit(b + d); q = np.stack([-m[:, 1], m[:, 0]], 1); q = q * (r / np.maximum((q * np.stack([-d[:, 1], d[:, 0]], 1)).sum(1), .55))[:, None]
        if not ring: p = p.copy(); p[0] -= d[0] * r * .5; p[-1] += d[-1] * r * .5
        A, B_ = p + q, p - q; V_ = np.concatenate([np.stack([Q[:, 0], np.full(n, y), Q[:, 1]], 1) for y in (-deep / 2, deep / 2) for Q in (A, B_)]); k = np.arange(n if ring else n - 1); e = (k + 1) % n; F = []      # corners: before left, before right, behind left, behind right
        for a_, b_, c_, e_ in ((k, k + n, e + n, e), (k + 2 * n, k, e, e + 2 * n), (k + n, k + 3 * n, e + 3 * n, e + n)): F += [np.stack([a_, b_, c_], 1), np.stack([a_, c_, e_], 1)]
        if not ring: z_ = n - 1; F += [np.array([[0, 2 * n, 3 * n], [0, 3 * n, n], [z_, z_ + n, z_ + 3 * n], [z_, z_ + 3 * n, z_ + 2 * n]])]
        s = Skin(V_, np.concatenate(F)); s = crisp(s, 30); L.append(dye(s, col, 1.0))
        if both: L.append(at(L[-1], (0, 0, 0), (0, 0, 180)))
    s = glow(fuse(L), col, a); s.k[:] = 1; return s
def halo(r0, r1, thick=.014, n=30, holes=True):
    """a thin ring standing up, seen from both sides"""
    A = np.arange(n) / n * TAU; m, w = (r0 + r1) / 2, (r1 - r0) / 2; G = np.array([[(math.sin(t) * (m + dr * w), dy * thick / 2, math.cos(t) * (m + dr * w)) for dr, dy in ((1, 0), (0, -1), (-1, 0), (0, 1))] for t in np.append(A, 0)]); s = loft(G, 'gold', (False, False)); s.normals(); c = np.repeat(G.mean(1), 4, 0); s.f = s.f[:, ::-1] if ((s.p[s.f].mean(1) - c[s.f].mean(1)) * np.cross(s.p[s.f[:, 1]] - s.p[s.f[:, 0]], s.p[s.f[:, 2]] - s.p[s.f[:, 0]])).sum() < 0 else s.f; s.normals(); return s
def beetle(L, stone=TURQ):
    """the smithy's scarab in few planes: a gold body, a stone back parted down the middle, six legs"""
    o = [metal(ball((0, .0, -L * .02), (L * .30, L * .12, L * .44), 'gold', 8, 5), 'gold'), metal(ball((0, 0, L * .42), (L * .19, L * .11, L * .15), 'gold', 6, 4), 'gold')]
    for x in (1, -1):
        g = ball((x * L * .125, -L * .075, -L * .07), (L * .135, L * .12, L * .35), stone, 6, 5); dye(g, '#ffffff', ss(.10, .30, g.p[:, 2] / L) * .5); glow(g, None, .4); o.append(g)
        for z, a in ((.24, 50), (-.02, 90), (-.28, 130)): t = math.radians(a); o.append(flat([(x * L * .24, z * L - .02 * L), (x * L * (.24 + .28 * math.sin(t)), L * (z + .28 * math.cos(t))), (x * L * .24, z * L + .05 * L)][::x], .008, '#ffc447'))
    s = fuse(o); s.k[:] = .6; return s
LEAF = [.12, .62, .95, 1.0, .86, .55, .04]      # widths along a leaf; PETAL is broad near its end
PETAL = [.35, .60, .82, .97, 1.0, .80, .10]
def wid(shape, w): return [q * w for q in shape]
# ---------------------------------------------------------------- sleeves
class Arm:
    """the left arm's axis and how thick it is, for sleeves and cuffs; x from .19 (the shoulder) to .73 (the wrist)"""
    def __init__(a, c):
        a.c = c; a.x = np.linspace(.17, .76, 21); R_ = []; J = c.J; ax = np.stack([a.x, np.interp(a.x, [.192, .474, .728], [J['LeftArm'][1], J['LeftForeArm'][1], J['LeftHand'][1]]), np.interp(a.x, [.192, .474, .728], [J['LeftArm'][2], J['LeftForeArm'][2], J['LeftHand'][2]])], 1); a.ax = ax
        ph = rad(np.arange(0, 360, 30.0)); O = np.repeat(ax, 12, 0); D = np.tile(np.stack([ph * 0, np.sin(ph), -np.cos(ph)], 1), (21, 1)); r = c.ray(O, D, 0.0, .17, .004).reshape(21, 12); r = np.minimum(r, .11 + .06 * ss(-.1, .5, -np.cos(ph))); a.r = r;      # upward room for his broad shoulder (z 1.55); downward it would run into the trunk
        a.ph = np.arange(0, 360, 30.0)
    def skin(a, x, ph):
        x, ph = np.broadcast_arrays(np.asarray(x, float), np.asarray(ph, float) % 360); u = np.clip((x - a.x[0]) / (a.x[1] - a.x[0]), 0, 19.999); i = u.astype(int); u = u - i; v = ph / 30; k = v.astype(int) % 12; v = v - np.floor(v); j = (k + 1) % 12; return (a.r[i, k] * (1 - v) + a.r[i, j] * v) * (1 - u) + (a.r[i + 1, k] * (1 - v) + a.r[i + 1, j] * v) * u
    def pt(a, x, ph, r): x, ph, r = np.broadcast_arrays(x, ph, r); return np.stack([x, np.interp(x, a.ax[:, 0], a.ax[:, 1]) + r * np.sin(rad(ph)), np.interp(x, a.ax[:, 0], a.ax[:, 2]) - r * np.cos(rad(ph))], -1)
    def W(a, x, ph): x, ph = (q.ravel() for q in np.broadcast_arrays(np.asarray(x, float), np.asarray(ph, float))); xx = np.minimum(x, .715); return a.c.wear(a.pt(xx, ph, a.skin(xx, ph)))
def sleeve(c, prof, n=14, m=8, droop=35, slant=0.0, k=5, amp=.0, seed=0, rows=None, x0=.20, inner=None, sharp=1.6):
    """his left sleeve. prof [(x, off the skin above, off the skin where it hangs)]; droop: where it hangs to (degrees: 0 the arm's under side, 90 its hind side); slant: how much further out (x) the hanging side goes at the mouth. The rows run from the shoulder to the mouth"""
    a = c.arm = getattr(c, 'arm', None) or Arm(c); T = np.linspace(0, 1, m) if rows is None else np.asarray(rows, float); ph = np.arange(n) / n * 360 + droop; lowness = ((1 + np.cos(rad(ph - droop))) / 2) ** sharp; px = [p[0] for p in prof]; X = np.array([x0 + (px[-1] + slant * l - x0) * T for l in lowness]).T; X0 = np.broadcast_to((x0 + (px[-1] - x0) * T)[:, None], X.shape); hi, lo = np.interp(X0, px, [p[1] for p in prof]), np.interp(X0, px, [p[2] for p in prof]); fo, pa = folds(n, len(T), k, 1.0, seed); base = np.minimum(X, .735); r = a.skin(base, ph[None]) + hi + (lo - hi) * lowness + (T[:, None] ** 1.5) * fo[-1] * amp; P = a.pt(X, ph[None], r); N = Net(P, a.W(X, np.broadcast_to(ph, X.shape)), True, False, None); N.flipped = True; N.fold = T[:, None] ** .8 * pa[-1] * (1 if amp else .5); N.ph = ph; N.X = X; N.up = _inside(N); return N
def _inside(N):
    """whether the net's faces look inward as its rows run (then they are turned)"""
    N._n = None; N.up = False; c = N.P.mean(1, keepdims=True); q = bool(((N.N * (N.P - c)).sum(-1)).mean() < 0); N._n = None; return q
# ---------------------------------------------------------------- the shoulders
MID = V(0, .015, 1.350)
def ythe(th, a, b, c_, p=2.2): s = np.abs(np.sin(rad(th))) ** p; return np.where(np.cos(rad(th)) > 0, a, c_) * (1 - s) + b * s
def yoke(c, front=-20, side=24, back=-25, top=66, out=(.036, .052), behind=(.046, .068), n=36, m=6, k=9, amp=0.0, seed=0, hem=None, rows=None, a0=0, a1=360, p=2.2, flare=2.0, sharp=.25, topf=None):
    """what lies on his shoulders, seen from the middle of his breast (MID): each column goes from the neck (top degrees up) down to the hem: front, side, back degrees up (side about 24: on the upper arm; under 16 it goes into the arm). out: off the skin at the neck and at the hem, behind: the same at his back (a cape's top lies under it: SEAMS.md); hem(angle): degrees added there"""
    closed = a1 - a0 >= 360; th = a0 + (a1 - a0) * np.arange(n) / (n if closed else n - 1); T = np.linspace(0, 1, m) if rows is None else np.asarray(rows, float); low = ythe(th, front, side, back, p) + (np.array([hem(a) for a in th]) if hem else 0); tp = ythe(th, *(topf or (top, top, top))); E = tp[None] + (low - tp)[None] * T[:, None]; TH = np.broadcast_to(th, E.shape); D = np.stack([np.sin(rad(TH)) * np.cos(rad(E)), -np.cos(rad(TH)) * np.cos(rad(E)), np.sin(rad(E))], -1); far = c.ray(np.broadcast_to(MID, D.shape).reshape(-1, 3), D.reshape(-1, 3), .018, .46).reshape(E.shape); base = MID + D * far[..., None]; g = c.grad(base.reshape(-1, 3)).reshape(base.shape); g = unit(g + D * .7 + [0, 0, .15]); fo, pa = folds(n, len(T), k * (a1 - a0) / 360, amp, seed, sharp, 1.0, closed); bk = ss(-.1, .8, -np.cos(rad(th)))[None]; o = lerp(out[0], behind[0], bk) + (lerp(out[1], behind[1], bk) - lerp(out[0], behind[0], bk)) * T[:, None] ** flare - .012 + (T[:, None] * fo[-1] if amp else 0); P = base + g * np.broadcast_to(o, E.shape)[..., None]; W = c.m.smooth(Skin(base.reshape(-1, 3), Net(base, 'x', closed)._faces()), c.wear(base), 3); N = Net(P, W, closed, False, th); N.fold = T[:, None] * pa[-1]; N.E = E; N.base = base; return N
def ruff(c, z0, z1, r0, r1, n=28, m=4, tilt=0.0, open_=0, y=.018, k=0, amp=0.0, high=None, W=None, bow=.0):
    """a collar standing round the neck: from z0 (half widths r0 (x, y)) to z1 (r1); open_: degrees left open before, each side; high(angle): metres added to its top; tilt: how much its back stands higher"""
    a0, a1 = (0, 360) if not open_ else (open_, 360 - open_); cl = not open_; th = a0 + (a1 - a0) * np.arange(n) / (n if cl else n - 1); T = np.linspace(0, 1, m); s, co = np.sin(rad(th)), np.cos(rad(th)); top = z1 + np.array([(high(a) if high else 0) for a in th]) - tilt * co; R0 = np.array(r0, float); R1 = np.array(r1, float); P = np.stack([np.stack([s * (R0[0] + (R1[0] - R0[0]) * (t ** (1 + bow))), y - co * (R0[1] + (R1[1] - R0[1]) * (t ** (1 + bow))), z0 - tilt * .3 * co + (top - z0 + tilt * .3 * co) * t], 1) for t in T]); w = W if W is not None else np.repeat(c.m.share(Skin(np.zeros((1, 3)), [[0, 0, 0]]), {'Spine2': .8, 'Neck': .2}), P.shape[0] * n, 1); N = Net(P, w, cl, True, th); N.up = _inside(N) if cl else True; return N
# ---------------------------------------------------------------- the back
def cape(c, z0=1.44, z1=.30, w0=.36, w1=.78, n=15, m=10, wrap=.05, k=5, amp=.02, seed=0, hem=None, rows=None, out=.05, skirt=None, tuck=0.0, clear=.045):
    """down his back on the cape bones. w0, w1: its width above and below; wrap: how far its sides come forward; hem(u -1..1): metres added to its foot; skirt: the Hang it must lie behind"""
    T = np.linspace(0, 1, m) if rows is None else np.asarray(rows, float); U = np.linspace(-1, 1, n); low = z1 + np.array([(hem(u) if hem else 0) for u in U]); Zs = z0 + (low[None] - z0) * T[:, None]; hw = (w0 + (w1 - w0) * T ** .9)[:, None] / 2; X = U[None] * hw * -1; h = B.HANG; path_ = np.array([[1.50, .10], [1.47, .12], [1.30, .165], [1.06, .20], [.79, .235], [.52, .255], [.30, .29], [.10, .33]])[::-1]; back = np.interp(np.minimum(Zs, 1.30), c.zz, c.torso(180.0, c.zz)) + .012 + out * .75; Y = np.maximum(np.interp(Zs, path_[:, 0], path_[:, 1]) + out - .045, np.where(Zs < 1.32, back, 0))
    if skirt is not None: th = 180 + np.degrees(np.arctan2(X * -1, .25)); zz = np.minimum(Zs, 1.0); r = skirt.r(180 - np.degrees(np.arcsin(np.clip(X / np.maximum(skirt.r(180.0, zz) * 1.6, .1), -.9, .9))) * .0, zz); Y = np.maximum(Y, .012 + r * np.sqrt(np.maximum(.1, 1 - (X / (np.interp(zz, skirt.z, skirt.a) * 1.35)) ** 2)) + clear)
    fo, pa = folds(n, len(T), k, amp, seed, .25, 1.0, False); Y = Y - wrap * U[None] ** 2 * (1.3 - .5 * T[:, None]) + T[:, None] ** .8 * fo[-1]; top = Zs > 1.36
    if top.any(): q = np.stack([X, Y * 0 + .012, Zs], -1)[top]; d = np.tile([0, 1.0, 0], (len(q), 1)); yy = .012 + c.ray(q, d, .02, .30); Y[top] = np.maximum(yy + out * .6 - .01, 0) * ss(1.36, 1.40, Zs[top]) + Y[top] * (1 - ss(1.36, 1.40, Zs[top]))
    P = np.stack([X, Y, Zs], -1); p = P.reshape(-1, 3); a = np.stack([ss(.02, .19, p[:, 0]), 0 * p[:, 0], ss(-.02, -.19, p[:, 0])]); a[1] = 1 - a[0] - a[2]; W = sum(B.hang(c.m, p, ['cape%s%d' % (s, i) for i in (1, 2, 3)]) * a[j] for j, s in enumerate('LMR')); t = ss(1.33, 1.43, p[:, 2])
    if t.max() > 0: j = t > 0; q = p[j].copy(); q[:, 1] -= .03; W[:, j] = W[:, j] * (1 - t[j]) + c.wear(q) * t[j]
    N = Net(P, W, False, False, None); N.fold = T[:, None] ** .6 * pa[-1]; N.Z = Zs; N.U = U; return N
# ---------------------------------------------------------------- the head
def ring_(rx, ry, z, n, c=(0, .012), tilt=0.0, sq=2.0, th=None):
    """one ring of a hat, angle 0 before: half widths rx, ry at the height z; tilt: degrees its back lies lower"""
    th = np.arange(n) / n * 360 if th is None else th; s, co = np.sin(rad(th)), np.cos(rad(th)); e = 2 / sq; x, y = np.sign(s) * np.abs(s) ** e * rx, -np.sign(co) * np.abs(co) ** e * ry; return np.stack([x + c[0], y * math.cos(rad(tilt)) + c[1], z - y * math.sin(rad(tilt))], 1)
def hat(rings, n=24, tilt=8, tip=None, W='Head', twist=0.0):
    """rings [(z, rx, ry[, x, y[, tilt]])] from below upward; tip (x, y, z): drawn to a point"""
    P = [ring_(q[1], q[2], q[0], n, (q[3], q[4]) if len(q) > 4 else (0, .012), q[5] if len(q) > 5 else tilt) for q in rings]
    if tip is not None: P.append(np.tile(np.asarray(tip, float), (n, 1)) + ring_(.003, .003, 0, n, (0, 0), 0))
    return Net(np.array(P), W, True, True, np.arange(n) / n * 360)
def brim(r0, r1, z, n=28, m=4, tilt=8, droop=None, c=(0, .012), W='Head', thick=.010, bow=1.0):
    """a hat's brim: inner half widths r0 (x, y), outer r1, at height z; droop(angle, t): metres it sinks at the part t of its width. gives the upper net and the under one"""
    th = np.arange(n) / n * 360; T = np.linspace(0, 1, m); up, lo = [], []
    for t in T: q = ring_(lerp(r0[0], r1[0], t), lerp(r0[1], r1[1], t), z, n, c, tilt); q[:, 2] -= np.array([droop(a, t) if droop else 0 for a in th]); up.append(q); lo.append(q - [0, 0, thick * (1 - .45 * t)])
    a = Net(np.array(up), W, True, False, th); b = Net(np.array(lo + [up[-1]]), W, True, True, th); a.up = a.N[..., 2].mean() < 0; a._n = None; b.up = not a.up; b._n = None; return a, b
# ---------------------------------------------------------------- the robe's upper part, hands, feet
def lump(f, tris, inside=None, relax=1):
    s = f.mesh(tris); s.relax(relax, .3); return s
def body_(c, out=.020, tris=900, z0=.89, x1=.34, neck=1.535, col='linen', more=None, vneck=0.0, relax=2, squash=.35):
    """neck to hips, with the beginnings of the sleeves; out: a number or a function of X, Y, Z; vneck: how deep it is open before (metres); squash: the hollows filled as cloth fills them"""
    f = crop(c.f, (-x1 - .05, -.24, z0 - .06), (x1 + .05, .24, neck + .10)); X, Y, Z = f.grid()[1:]; d = f.d
    if squash:      # cloth goes from height to height: a wide soft ball against the skin
        q = Field.__new__(Field); q.__dict__ = {**f.__dict__, 'd': np.clip(d, -.05, .06)}; q.smooth(14); d = np.minimum(d, q.d * 1.0 + .012 * (1 - squash))
    f.d = (d - (out(X, Y, Z) if callable(out) else out) - .006 * ss(.16, .20, np.abs(X)) * ss(1.43, 1.49, Z)).astype(np.float32)      # a little more on the shoulder's top, which bends most when the arm hangs
    if more: more(f, c)
    nk = neck - .055 * ss(-.02, -.09, Y) - vneck * np.maximum(0, 1 - np.abs(X) / (.035 + vneck * .28)) * (Y < .0) + .08 * ss(.115, .150, np.abs(X)); f.d = np.maximum(f.d, np.maximum(np.maximum(z0 - Z, Z - nk), np.abs(X) - x1)).astype(np.float32); s = lump(f, tris, relax=relax); p = s.p; deep = c.f.at(p) < -.004; s.f = s.f[~deep[s.f].all(1)]; u, inv = np.unique(s.f, return_inverse=True); s = Skin(p[u], inv.reshape(-1, 3)); s.normals(); paint_(s, col); return s
def worn(c, s, soft=1): return (s, c.m.smooth(s, c.wear(c.on(s.p, .0, 3)), soft))
def band(c, z0, z1, out=.03, thick=.014, n=30, col='leather', lab=None, cols=None, tilt=0.0, bulge=.0, k=0.0, hang=None, m=1):
    """a belt or sash round the waist or ribs, `out` off the skin; tilt: metres it sits lower before; hang: a skirt it must lie over"""
    th = np.arange(n) / n * 360; T = [0, 0, *np.linspace(0, 1, m + 2)[1:-1], 1, 1]; O = [-.012, thick * .8, *[thick * (1 + bulge)] * m, thick * .8, -.012]; P, Zs = [], []
    for t, o in zip(T, O): z = z1 + (z0 - z1) * t - tilt * np.cos(rad(th)); r = c.torso(th, z) + out + o; r = np.maximum(r, hang.r(th, z) + .006 + o) if hang else r; P.append(np.stack([r * np.sin(rad(th)), .012 - r * np.cos(rad(th)), z], 1)); Zs.append(z)
    P = np.array(P); h = Hang(c, [(0, .1, .1, .1), (1.2, .1, .1, .1)]); N = Net(P, h.W(np.broadcast_to(th, P.shape[:2]), np.array(Zs)), True, False, th); return N
def strip(c, P, w, out=.03, th=.008, col='gold', cols=None, rim=.0, m=None, n=1, a=1.0, side=None, k=0.0, taper=(0, 0)):
    """a band lying on his body along the points P (each near the skin): w wide, `out` off it; rim: how broad its border is (cols: field, border)"""
    P = np.asarray(P, float); m = m or max(3, len(P) * 3); Q = np.array([spline(P, u) for u in np.linspace(0, 1, m + 1)]); Q = c.on(Q, .012); g = c.grad(Q); D = unit(np.gradient(Q, axis=0)); S_ = unit(np.cross(g, D)); T = np.linspace(0, 1, m + 1); wk = np.minimum(np.where(T < .25, lerp(1, T / .25, taper[0]), 1), np.where(T > .75, lerp(1, (1 - T) / .25, taper[1]), 1)); wk = np.maximum(wk, .08); xs = [-1, *([-1 + 2 * rim / w] if rim else []), *(np.linspace(-1, 1, n + 1)[1:-1] * (1 - 2 * rim / w)), *([1 - 2 * rim / w] if rim else []), 1]; cols_ = [(.5 * (a_ + b_)) for a_, b_ in zip(xs, xs[1:])]; G = []
    for x in [xs[0], *xs, xs[-1]]: G.append(c.on(Q + S_ * (x * w / 2 * wk)[:, None], .012))
    G = np.array(G).transpose(1, 0, 2); gg = c.grad(G.reshape(-1, 3)).reshape(G.shape); o = np.full(G.shape[:2], out - .012 + th); o[:, 0] = o[:, -1] = out - .012 - .012; PP = G + gg * o[..., None]; N = Net(PP, c.wear(G), False, False, None); lab = np.array([1 if rim else 0] + [1 if rim and abs(q) > 1 - 2 * rim / w else 0 for q in cols_] + [1 if rim else 0]); N.up = bool((N.N * gg).sum() < 0); N._n = None; s, W = N.skin(col, np.tile(lab, (N.m - 1, 1)), cols or [col, col], 0, k=k); s.a[:] = a; return (s, W)
def glove(c, out=.007, tris=300, col='leather', cut_=None, k=1.0, cols=None):
    """his left glove: the fist itself, `out` larger; cut_: metres from the wrist's joint beyond which it is open (half fingers: .078)"""
    s = B.fist(c.sex, 'Left', tris); s.normals(); s.p = s.p + s.n * out; O = c.J['LeftHand']; x = (s.p[:, 0] - O[0]) / (B.BIG * (1 if c.he else .94))
    if cut_: q = s.p[s.f].mean(1); t = (q[:, 0] - O[0]) / (B.BIG * (1 if c.he else .94)); th_ = (q[:, 1] - O[1]) / B.BIG < -.050; keep = (t < cut_) & ~(th_ & (t > .070)); s.f = s.f[keep]
    s.f = s.f[s.p[s.f][:, :, 0].min(1) > O[0] - .055]; u, inv = np.unique(s.f, return_inverse=True); s = Skin(s.p[u], inv.reshape(-1, 3)); s.normals(); paint_(s, col)
    N = cuff(c, .655, .748, out + .001, out + .003, n=10, m=4); N.W = c.wear(N.P).reshape(-1, N.m, N.n); t, W = N.skin(col, fold=0)      # the glove's wrist: closed also when the hand bends
    W = np.concatenate([c.solid(len(s.p), 'LeftHand'), W], 1); return (fuse([s, t]), W)
def cuff(c, x0=.60, x1=.715, r0=.012, r1=.03, n=16, m=4, droop=35, hang_=0.0, rows=None, bow=0.0, hem=None, **q):
    """a cuff on the left forearm from x0 to x1 (toward the hand), r0 and r1 off the skin"""
    a = c.arm = getattr(c, 'arm', None) or Arm(c); T = np.linspace(0, 1, m) if rows is None else np.asarray(rows, float); ph = np.arange(n) / n * 360 + droop; X = np.array([x0 + (x1 + (hem(p) if hem else 0) - x0) * T for p in ph - droop]).T; low = ((1 + np.cos(rad(ph - droop))) / 2) ** 1.6; r = a.skin(np.minimum(X, .735), ph[None]) + r0 + (r1 - r0) * T[:, None] ** (1 + bow) + hang_ * low * T[:, None]; N = Net(a.pt(X, ph[None], r), a.W(X, np.broadcast_to(ph, X.shape)), True, False, None); N.up = _inside(N); N.ang = np.arange(n) / n * 360; return N
def own_side(c, W, p):
    """each shoe goes with its own leg only"""
    W = W.copy()
    for i, n in enumerate(c.m.order):
        if n.startswith('Right'): W[i, p[:, 0] > 0] = 0
        if n.startswith('Left'): W[i, p[:, 0] < 0] = 0
    return W / np.maximum(W.sum(0), 1e-9)
def boots(c, z1=.39, out=.020, tris=700, toe=.0, up=.0, sole='darkleather', col='leather', top=None, wide=.0, heel=.0, slant=0.0, more=None):
    """both shoes: z1 their upper edge, toe: how much further they run to a point (metres), up: how far that point curls up; slant: how much higher before than behind"""
    f = crop(c.f, (-.26, -.42, -.03), (.26, .20, z1 + .10))
    if toe:
        lo = f.lo.copy();
        for x in (1, -1):
            s = 'Left' if x > 0 else 'Right'; O = c.J[s + 'ToeBase']; f.chain([O + V(x * .010, -.02, -.012), O + V(x * .012, -.085, -.014), O + V(x * .012, -.105 - toe * .6, -.014 + up * .30), O + V(x * .012, -.115 - toe, -.012 + up)], [.040, .032, .020, .012], .03)
    q = Field.__new__(Field); q.__dict__ = {**f.__dict__, 'd': np.clip(f.d, -.05, .06)}; q.smooth(16); X, Y, Z = f.grid()[1:]; ty = c.J['LeftToeBase'][1]; f.d = np.minimum(f.d, q.d - .004 + .03 * ss(.08, .12, Z) + .05 * ss(ty + .02, ty + .06, Y) + .06 * ss(.050, .030, np.abs(X)))
    for x in (1, -1): O = c.J['LeftToeBase' if x > 0 else 'RightToeBase']; f.ell((O[0] + x * .010, O[1] - .040, .034), (.054, .080, .040), .020)      # a round toe over his toes
    f.d = (f.d - out - wide * ss(z1 - .12, z1, Z) - .006 * ss(.10, .03, Z) - .025 * np.exp(-((Y + .048) / .050) ** 2 - ((Z - .112) / .042) ** 2) - .008 * ss(ty - .02, ty - .07, Y) * ss(.10, .05, Z)).astype(np.float32)      # room over the instep, which bends most in a sprint, and before the toes
    if more: more(f, c, X, Y, Z)
    f.d = np.maximum(np.maximum(f.d, .014 - np.abs(X)), np.maximum(Z - z1 - slant * ss(.06, -.06, Y - .02), -.013 - Z)).astype(np.float32); s = lump(f, tris); p = s.p; deep = c.f.at(p) < -.004; s.f = s.f[~deep[s.f].all(1)]; u, inv = np.unique(s.f, return_inverse=True); s = Skin(p[u], inv.reshape(-1, 3)); s.normals(); paint_(s, col); z = s.p[s.f].mean(1)[:, 2]; nz = np.cross(s.p[s.f[:, 1]] - s.p[s.f[:, 0]], s.p[s.f[:, 2]] - s.p[s.f[:, 0]]); W = c.wear(c.on(s.p, 0.0, 3)); W = own_side(c, W, s.p); lab = np.where((unit(nz)[:, 2] < -.72) & (z < .05), 1, 0); cols = [col, sole]
    if top: lab = np.where(z > z1 - top[0] + slant * ss(.06, -.06, s.p[s.f].mean(1)[:, 1] - .02), 2, lab); cols.append(top[1])
    o = zones(s, lab, cols); return (o, c.m.smooth(o, W[:, o.src], 1))
def trousers(c, out=.010, tris=700, col='linen', z0=.24, z1=1.06, puff=None, thigh=None):
    """close hose under a skirt, so that no skin shows through a slit; puff(X, Y, Z): metres wider (wide trousers); thigh: the colour above the knee, that of the skirt over it (a raised thigh may lift through it when he rides)"""
    f = crop(c.f, (-.34, -.26, z0 - .04), (.34, .28, z1 + .05)); X, Y, Z = f.grid()[1:]; f.d = np.maximum(f.d - out - (puff(X, Y, Z) if puff else 0), np.maximum(z0 - Z, Z - z1)).astype(np.float32); s = lump(f, tris); deep = c.f.at(s.p) < -.004; s.f = s.f[~deep[s.f].all(1)]; u, inv = np.unique(s.f, return_inverse=True); s = Skin(s.p[u], inv.reshape(-1, 3)); s.normals(); paint_(s, col); s = dye(s, thigh, ss(.46, .56, s.p[:, 2])) if thigh is not None else s; return (s, c.m.smooth(s, c.wear(c.on(s.p, 0.0, 3)), 2))
# ---------------------------------------------------------------- done
PIECES = 'head shoulders chest hands legs feet'.split()
def tint(part, col, mask=1.0): dye(part[0], col, mask(part[0].p) if callable(mask) else mask); return part
def shine(part, a=.2, col=None): glow(part[0], col, a); return part
def keep(part, k=.7):
    for q in (part if isinstance(part, list) else [part]): q[0].k[:] = k
    return part
