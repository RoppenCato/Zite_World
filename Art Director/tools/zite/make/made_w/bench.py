"""The smith's bench: what the twelve MADE sets of the warrior are cut, stitched, riveted and beaten from (docs/made-gear.md).      from bench import *      brings the armourer's forge (../armor_w/forge.py) and all it knows
    u = Bench('m')      a Suit of the forge, and more:  u.only('L' or 'R', piece, skin, w, st=)  one side alone;   u.coatw  weights for coats, belts, aprons from collar to hem;   u.stiffw(p)  the coat's weights at one point, for a thing that hangs there and stays stiff
SHEETS (everything is laid on one)     a Sheet is a surface f(a, v): a degrees round (0 front, 90 his left, 180 back; for `flat` metres to the right), v along it
    bod(u, part, off)  the body, `off` metres out (a number or f(a, v)); v is the height (torso, leg) or x (arm)       dom(u, prof, c, roll)  a pauldron, v 0 rim .. 1 top       bowl(rows)  a helm or hat, rows (z, half width, half depth, middle y)       neck(u)  a collar       flat(w, l, bulge)  a plate hanging from its nought       cap_(cape)  a cape
    reg(a0, a1, v0, v1)  a part of a sheet, its bounds numbers or functions;   rim(sh, g, d)  the line d metres inside its border
WORK OF THE HAND
    cells(sh, g, na, nv, puff, cols, kind='dia'|'hex', metal=)     puff over 0: quilting, every lozenge its own little cushion;  under 0: a metal beaten in dents
    ribs(sh, E, S, axis, puff, cols)      rolls: axis 'v' rings one over the other (E heights, S angles), 'a' upright tubes (E angles, S heights)
    sheet(sh, g, na, nv, col)             plain cloth or plate;   band(sh, line, w, h, col)  a strap;   pipe_(sh, line, r, col)  piping, a rolled edge;   cord(sh, line, r, col)  a twisted rope
    stitch(sh, line, col, w, l, gap)      long stitches;   rivets(sh, line, r, kind, gap)      patch buckle button toggle tassel mark (the hammer, the smith's own mark)
    put(sh, s, a, v)                      any flat thing made for -y, bent onto the sheet"""
import os, sys
_M = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [_M, os.path.normpath(os.path.join(_M, '../armor_w'))]
import forge as FO
from forge import *
WORK = FO.WORK = os.path.normpath(os.path.join(_M, '../../../../work/made_w')); OUT = FO.OUT
_dr = np.load(os.path.join(_M, '../armor_m/drape.npz'))
# ---------------------------------------------------------------- weights
class Bench(Suit):
    def add(u, piece, s, *a, **k):
        n0 = len(u.L[piece]); r = Suit.add(u, piece, s, *a, **k); f = sys._getframe(1)
        while f and not os.path.basename(f.f_code.co_filename).startswith('m'): f = f.f_back
        u.led = getattr(u, 'led', {}); q = (piece, f.f_lineno if f else 0); u.led[q] = u.led.get(q, 0) + sum(len(z.f) for z, _ in u.L[piece][n0:]); return r
    def only(u, side, piece, s, w=None, st=False, k=None):
        u.add(piece, s, w, twin=True, st=st, k=k); u.L[piece].pop(-1 if side == 'L' else -2)
    def coatw(u, p):
        """collar to hem: the back's bones above, hips at the belt, below it the shares of hips, thighs and shins the mage's skirts were taught (armor_m/drape.py)"""
        p = np.asarray(p, float); x, y, z = p.T; W, Z = _dr['W'].astype(float), _dr['Z'][::-1]; o = np.zeros((len(u.m.order), len(p))); r = len(Z) - 1 - np.interp(z, Z, np.arange(len(Z))); th = np.degrees(np.arctan2(x, -(y - .012))) % 360; a = th / 360 * W.shape[2]; i = np.minimum(r.astype(int), len(Z) - 2); k = a.astype(int) % W.shape[2]; f, g = r - i, a - np.floor(a); q = (k + 1) % W.shape[2]; D = W[:, i, k] * (1 - f) * (1 - g) + W[:, i + 1, k] * f * (1 - g) + W[:, i, q] * (1 - f) * g + W[:, i + 1, q] * f * g
        s1, s2, s3 = ss(1.00, 1.07, z), ss(1.09, 1.17, z), ss(1.18, 1.28, z)
        for b, d in zip(('Hips', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'), D): o[u.m.ix(b)] += d * (1 - s1)
        o[u.m.ix('Spine')] += s1 * (1 - s2); o[u.m.ix('Spine1')] += s2 * (1 - s3); o[u.m.ix('Spine2')] += s3; return o / np.maximum(o.sum(0), 1e-9)
    def stiffw(u, p): W = u.coatw(np.asarray(p, float)[None]); return lambda q: np.repeat(W, len(q), 1)
    def ownat(u, p):
        """the skin's weights at one point, for a stiff thing on a limb"""
        s = Skin(np.asarray(p, float)[None] + np.eye(3) * 1e-3, [(0, 1, 2)]); W = u.own(s, np.full(3, np.sign(p[0]) if abs(p[0]) > .03 else 0)).mean(1, keepdims=True); return lambda q: np.repeat(W, len(q), 1)
# ---------------------------------------------------------------- sheets
class Sheet:
    def __init__(o, f, cen, ea=1.0, ev=.004): o.f, o.c, o.ea, o.ev = f, cen, ea, ev
    def __call__(o, a, v): a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); return o.f(a, v)
    def fr(o, a, v):
        """place, to the right, outward, up; and how many metres one step of a and of v are (v's sign: does it go up?)"""
        a, v = np.broadcast_arrays(np.asarray(a, float), np.asarray(v, float)); p = o.f(a, v); d1 = (o.f(a + o.ea, v) - o.f(a - o.ea, v)) / (2 * o.ea); d2 = (o.f(a, v + o.ev) - o.f(a, v - o.ev)) / (2 * o.ev); e1 = unit(d1); n = unit(np.cross(d1, d2)); n = n * np.where((n * (p - o.c(a, v))).sum(-1) < 0, -1, 1)[..., None]; e2 = np.cross(e1, -n); return p, e1, n, e2, np.linalg.norm(d1, axis=-1), (d2 * e2).sum(-1)
    def P(o, a, v, out=0.0): p, _, n, *_ = o.fr(a, v); return p + n * np.asarray(out, float)[..., None] if np.ndim(out) else p + n * out
    def up(o, d):
        """the same sheet, d metres further out"""
        return Sheet(lambda a, v: o.P(a, v, d(a, v) if callable(d) else d), o.c, o.ea, o.ev)
def bod(u, part, off=.03, hull=True): return Sheet(lambda a, v: u.surf(part, v, a, off(a, v) if callable(off) else off, hull), lambda a, v: u.cen(part, v))
def _curve(P, n=60):
    """a smooth line through points, by its length 0..1"""
    P = np.asarray(P, float); Q = np.array([spline(P, t) for t in np.linspace(0, 1, n)]) if len(P) > 2 else P; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q[:, :2], axis=0), axis=1))]); L = L / L[-1]; return lambda v: [np.interp(v, L, Q[:, i]) for i in range(Q.shape[1])]
def dom(u, prof, c=(.040, 0, -.012), roll=32, sq=(1, 1.05), pitch=0, yaw=0, drop=None, pw=2.0):
    """as he stands with hanging arms: add with st=True and PW(d). prof [(radius, height)] from the rim upward; drop(a): how much lower the rim hangs there; pw over 2: squarer"""
    M = tiltM(roll, pitch, yaw); C0 = u.A + V(*c) * u.k; g = _curve([(r, z, 0) for r, z in prof]); r0 = max(q[0] for q in prof); lo = M @ V(0, 0, min(q[1] for q in prof) - r0 * .4) * u.k + C0; q_ = lambda t: np.sign(t) * np.abs(t) ** (2 / pw)
    def f(a, v):
        vv = np.clip(v, 0, 1); r, z, _ = g(vv); r = np.maximum(r, 1e-4); z = z + (v - vv) * .1; t = np.radians(a); z = z - (drop(a) * (r / r0) ** 2 if drop else 0); return (np.stack([q_(np.sin(t)) * r * sq[0], -q_(np.cos(t)) * r * sq[1], z], -1) * u.k) @ M.T + C0
    s = Sheet(f, lambda a, v: np.broadcast_to(lo, np.shape(a) + (3,)), 1.0, .01); s.M = M; return s
def bowl(rows, pw=2.0, low=None, tilt=0.0, c=(0, .01, 1.70)):
    """rows (z, half width, half depth, middle y) from below upward; v 0..1; low(a): how much lower it hangs there, all at the foot, nothing at the top"""
    g = _curve([(r[1], r[0], r[2], r[3]) for r in rows]); z0, z1 = rows[0][0], rows[-1][0]; q_ = lambda t: np.sign(t) * np.abs(t) ** (2 / pw); M = R(tilt, 0, 0); c = np.asarray(c, float); mid = V(0, .01, min(1.70, (z0 + z1) / 2)); mid = (mid - c) @ M.T + c
    def f(a, v): vv = np.clip(v, 0, 1); x, z, y, yc = g(vv); z = z + (v - vv) * .1; t = np.radians(a); z = z - (low(a) * (1 - vv) ** 2 if low else 0); p = np.stack([q_(np.sin(t)) * np.maximum(x, 1e-4), yc - q_(np.cos(t)) * np.maximum(y, 1e-4), z], -1); return (p - c) @ M.T + c
    return Sheet(f, lambda a, v: np.broadcast_to(mid, np.shape(a) + (3,)), 1.0, .01)
def neck(u, h=.05, off=0.0, flare=.010, front=.75):
    """a collar, v 0 at the breast .. 1 its upper rim; low in front for the chin"""
    a0, b0 = (.118, .098) if not u.f else (.092, .084)
    def f(a, v): d = 1 - np.maximum(0, np.cos(np.radians(a))) ** .7 * front; k = .012 * (1 - np.clip(v, 0, 1)) + flare * np.clip(v, 0, 1); t = np.radians(a); return np.stack([np.sin(t) * (a0 + off + k), .018 - np.cos(t) * (b0 + off + k), 1.456 + .012 * v + (.020 + (h - .012) * v) * d], -1)
    return Sheet(f, lambda a, v: np.stack([a * 0, a * 0 + .018, f(a, v)[..., 2]], -1), 1.0, .02)
def flat(bulge=0.0, w=.1, l=.2):
    """a flat sheet looking to -y: a metres to the right, v metres upward; bulge: its middle swells forward (over the half width w and the length l below the nought)"""
    return Sheet(lambda a, v: np.stack([a, -bulge * np.clip(1 - (a / w) ** 2, 0, 1) * (1 - np.clip(-v / l * 2 - 1, -1, 1) ** 2 * .7), v], -1), lambda a, v: np.stack([a, a * 0 + 9.0, v], -1), .003, .003)
def cap_(c): return Sheet(lambda a, v: c.at(-a, v), lambda a, v: np.stack([a * 0, a * 0 - 9.0, a * 0 + 1], -1), .02, .01)      # a -1..1 from his left to his right as seen from behind
# ---------------------------------------------------------------- parts of a sheet
def reg(a0, a1, v0, v1):
    q = lambda f, x: f(x) if callable(f) else f
    def g(s, t):
        s, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(t, float))
        if callable(a0) or callable(a1): v = v0 + (v1 - v0) * t; A, B_ = q(a0, v), q(a1, v); return A + (B_ - A) * s, v
        a = a0 + (a1 - a0) * s; A, B_ = q(v0, a), q(v1, a); return a, A + (B_ - A) * t
    g.closed = not callable(a0) and not callable(a1) and abs(a1 - a0 - 360) < 1e-6; return g
def rim(sh, g, d=0.0, n=10, sides='brtl'):
    """a line d metres inside the border of a part: b its foot, r its right side, t its top, l its left"""
    s = np.linspace(0, 1, 9); W = np.linalg.norm(np.diff(sh(*g(s, .5)), axis=0), axis=1).sum(); H = np.linalg.norm(np.diff(sh(*g(.5, s)), axis=0), axis=1).sum(); x, y = d / max(W, 1e-6), d / max(H, 1e-6); u_ = np.linspace(0, 1, n + 1); L = dict(b=(x + (1 - 2 * x) * u_, y + 0 * u_), r=(1 - x + 0 * u_, y + (1 - 2 * y) * u_), t=(1 - x - (1 - 2 * x) * u_, 1 - y + 0 * u_), l=(x + 0 * u_, 1 - y - (1 - 2 * y) * u_)); o = [np.stack(g(*L[c]), 1) for c in sides]; return np.concatenate([q if i == 0 else q[1:] for i, q in enumerate(o)])
def ring(v, n=24, a0=0, a1=360): a = np.linspace(a0, a1, n + 1); return np.stack([a, np.array([v(x) for x in a], float) if callable(v) else a * 0 + v], 1)
def upright(a, v0, v1, n=8): v = np.linspace(v0, v1, n + 1); return np.stack([np.array([a(x) for x in v], float) if callable(a) else v * 0 + a, v], 1)
def trace(sh, L, out=0.0, sub=4):
    """a line of (a, v) as points, ways outward, and length"""
    L = np.asarray(L, float); m = (len(L) - 1) * sub; t = np.linspace(0, len(L) - 1, m + 1); a, v = (np.interp(t, np.arange(len(L)), L[:, i]) for i in (0, 1)); p, _, n, *_ = sh.fr(a, v); p = p + n * out; return p, n, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
def _at(P, N, S, x): return np.stack([np.interp(x, S, P[:, i]) for i in range(3)], 1), unit(np.stack([np.interp(x, S, N[:, i]) for i in range(3)], 1))
def _line(sh, L, out, step=None, n=None, closed=False):
    P, N, S = trace(sh, L, out); m = n or max(1, int(round(S[-1] / step))); x = np.linspace(0, S[-1], m + 1); p, k = _at(P, N, S, x); T = np.gradient(p, axis=0)
    if closed: T[0] = T[-1] = p[1] - p[-2]
    T = unit(T); return p, k, T, np.cross(k, T)
def _skin(p, f, n, col): s = Skin(p, f); s.n = unit(n); return paint_(s, col)
def _grid(G, N, wrap=False):
    """a net of points [m, k, 3] and its ways outward, one skin; faces turned the way N looks"""
    m, k = G.shape[:2]; k1 = k if wrap else k - 1; i, j = np.meshgrid(np.arange(m - 1), np.arange(k1), indexing='ij'); a, b = (i * k + j).ravel(), (i * k + (j + 1) % k).ravel(); f = np.concatenate([np.stack([a, b, b + k], 1), np.stack([a, b + k, a + k], 1)]); p = G.reshape(-1, 3); n = N.reshape(-1, 3); q = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); f = f[:, ::-1] if (q * n[f[:, 0]]).sum() < 0 else f; ok = np.linalg.norm(q, axis=1) > 1e-10; return p, f[ok], n
def kind_(s, col, k=1.0):
    """a metal by its name (or four colours), or cloth"""
    if s.n is None: q = crisp(s, 40); s.p, s.f, s.c, s.a, s.w, s.k, s.n = q.p, q.f, q.c, q.a, q.w, q.k, q.n
    if isinstance(col, tuple) and col[0] == 'glow': return glow(s, col[1], col[2])
    if isinstance(col, tuple) or isinstance(col, str) and col in METAL: n = s.n.copy(); s.n = n * [1, 0, 1] - np.abs(n) * [0, .92, 0]; s.n = unit(s.n); metal(s, col, k=k); s.n = n; return s
    return paint_(s, col)
# ---------------------------------------------------------------- the work of the hand
def cells(sh, g, na, nv, puff=.010, cols=('blue', 'navy'), kind='dia', metal=None, jit=0.0, seed=0, lean=None, vary=.05, pick=None, out=0.0, back=None, seam=.75):
    """every cell a cushion (or a dent) of its own: a middle and its corners, the corners' light turned as on a cushion. some 4 (dia) or 6 (hex) triangles each. pick(a, v): a colour for this cell; back: a colour for the other side of a thing that hangs"""
    closed = g.closed; r = rng(seed)
    if kind == 'dia':
        na += na % 2 if closed else 0; nr = na if closed else na + 1; I, Jx = np.meshgrid(np.arange(nv + 1), np.arange(nr), indexing='ij'); S, T = Jx / na, I / nv; mid = (I + Jx) % 2 == 1; ix = lambda i, j: i * nr + (j % nr if closed else j); F_ = []
        for i in range(nv):
            j = np.arange(na); p00, p01, p11, p10 = ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j); e = (i + j) % 2 == 0; F_ += [np.stack([p01, p11, p00], 1)[e], np.stack([p10, p00, p11], 1)[e], np.stack([p00, p01, p10], 1)[~e], np.stack([p11, p10, p01], 1)[~e]]
    else:
        na += (-na) % 3 if closed else 0; nr = na if closed else na + 2; I, Jx = np.meshgrid(np.arange(nv + 1), np.arange(nr) - (0 if closed else 1), indexing='ij'); S, T = (Jx + .5 * (I % 2)) / na, I / nv; q = np.where(I % 2 == 0, Jx - I // 2, Jx - (I - 1) // 2); mid = (q - I) % 3 == 0; S = S if closed else np.clip(S, 0, 1); ix = lambda i, j: i * nr + (j % nr if closed else j + 1); F_ = []
        for i in range(nv):
            lo, hi = (i, i + 1) if i % 2 == 0 else (i + 1, i); j = np.arange(na); k = np.arange(na) if closed else np.arange(na + 1); A, B_ = np.stack([ix(lo, j), ix(lo, j + 1), ix(hi, j)], 1), np.stack([ix(lo, k), ix(hi, k), ix(hi, k - 1)], 1); F_ += [A, B_] if i % 2 == 0 else [A[:, ::-1], B_[:, ::-1]]
    F_ = np.concatenate(F_); S, T, mid = S.ravel().astype(float), T.ravel().astype(float), mid.ravel()
    if jit: inn = (T > 1e-6) & (T < 1 - 1e-6) & (closed | ((S > 1e-6) & (S < 1 - 1e-6))); S = S + inn * r.uniform(-1, 1, len(S)) * jit / na; T = T + inn * r.uniform(-1, 1, len(T)) * jit / nv
    a, v = g(S, T); p, _, n, _, _, _ = sh.fr(a, v); pf = puff(a, v) if callable(puff) else np.full(len(a), float(puff)); up = np.where(mid, pf, 0.0) - (pf if metal and np.mean(pf) < 0 else 0) * 0; p = p + n * (up + out)[:, None]
    M = mid[F_]; c = np.take_along_axis(F_, M.argmax(1)[:, None], 1)[:, 0]; ok = M.any(1) & (np.linalg.norm(np.cross(p[F_[:, 1]] - p[F_[:, 0]], p[F_[:, 2]] - p[F_[:, 0]]), axis=1) > 1e-9); F_, c = F_[ok], c[ok]; key = F_.ravel() * len(p) + np.repeat(c, 3); _, i, inv = np.unique(key, return_index=True, return_inverse=True); vi, ci = F_.ravel()[i], np.repeat(c, 3)[i]; f = inv.ravel().reshape(-1, 3); q = p[vi]; N = n[vi]; d = p[vi] - p[ci]; d = d - N * (d * N).sum(1)[:, None]; h = np.linalg.norm(d, axis=1); w = (vi != ci).astype(float); lean = (.62 if metal is None else .24) if lean is None else lean; N = unit(N + unit(d) * (w * lean * np.sign(np.mean(pf)))[:, None])
    fn = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); f = np.where(((fn * N[f[:, 0]]).sum(1) < 0)[:, None], f[:, ::-1], f); s = Skin(q, f); s.n = N; tone_ = r.uniform(-1, 1, len(p))[ci]
    if metal is not None:
        kind_(s, metal); dye(s, '#ffffff', np.clip(tone_, 0, 1) * vary * 1.3 * (1 - w * .5)); dye(s, dusky(s.c, 1), np.clip(-tone_, 0, 1) * vary * 2 + w * .12)
        if pick is not None: s = _pick(s, pick, a[ci], v[ci], w, seam, None)
    else:
        s = _pick(s, pick, a[ci], v[ci], w, seam, cols); dye(s, sunny(s.c, 1), np.clip(tone_, 0, 1) * vary * 3); dye(s, dusky(s.c, 1), np.clip(-tone_, 0, 1) * vary * 3)
    if back is not None: b = copy(s); b.f = b.f[:, ::-1]; b.n = -n[vi]; b.p = b.p - n[vi] * ((up[vi]) + .010)[:, None]; paint_(b, back); s = fuse([s, b])
    return s
def _pick(s, pick, a, v, w, seam, cols):
    if pick is None: s.c = mix(np.broadcast_to(C(cols[0]), s.p.shape), np.broadcast_to(C(cols[1]), s.p.shape), w * seam); return s
    k = [pick(x, y) for x, y in zip(a, v)]; hi = np.array([C(q[0] if isinstance(q, tuple) else q) for q in k]); lo = np.array([C(q[1]) if isinstance(q, tuple) else dusky(C(q), .8) for q in k]); s.c = mix(hi, lo, w * seam); return s
def ribs(sh, E, S, axis='v', puff=.014, cols=('blue', 'navy'), k=2, closed=None, seam=.75, lean=1.0, out=0.0, pick=None, back=None, metal=None):
    """rolls. E the seams between them (numbers, or functions of the other way), S where they are sampled along; k strips to a roll"""
    S = np.asarray(S, float); closed = abs(S[-1] - S[0] - 360) < 1e-6 if closed is None else closed; S = S[:-1] if closed else S; X = np.linspace(0, 1, k + 1); o = []; e = np.array([[q(x) if callable(q) else q for x in S] for q in E], float)
    for i in range(len(E) - 1):
        t = X[:, None]; along = e[i][None] * (1 - t) + e[i + 1][None] * t; other = np.broadcast_to(S[None], along.shape); a, v = (other, along) if axis == 'v' else (along, other); p, e1, n, e2, da, dv = sh.fr(a, v); h = np.sin(np.pi * X)[:, None] ** .6 * (1 if k > 2 else 1); pf = (puff(a, v) if callable(puff) else puff); G = p + n * (h * pf + out)[..., None]; sg = np.sign(np.sum((p[-1] - p[0]) * (e2 if axis == 'v' else e1)[0], -1)); d = (e2 if axis == 'v' else e1) * (sg[None] * (2 * t - 1) * np.broadcast_to(lean, along.shape))[..., None]; q = _skin(*_grid(G, unit(n + d), closed), cols[0]); c = np.repeat(np.abs(2 * X - 1), G.shape[1]); hi, lo = (cols if pick is None else (pick(i) if isinstance(pick(i), tuple) else (pick(i), dusky(C(pick(i)), .8)))); kind_(q, metal) if metal else None; q.c = mix(np.broadcast_to(C(hi), q.p.shape) if not metal else q.c, np.broadcast_to(C(lo), q.p.shape), c * seam * (1 if not metal else .3)); o.append(q)
        if back is not None: b = copy(q); b.f = b.f[:, ::-1]; b.n = -b.n; b.p = b.p + b.n * .008; paint_(b, back); o.append(b)
    return fuse(o)
def sheet(sh, g, na, nv, col, out=0.0, back=None, S=None, ang=None):
    """plain: na by nv; col a colour, a metal, or f(a, v) giving colours"""
    s = np.linspace(0, 1, na + 1); s = s[:-1] if g.closed else s; t = np.linspace(0, 1, nv + 1) if S is None else np.asarray(S, float); s, t = np.meshgrid(s, t); a, v = g(s, t); p, _, n, *_ = sh.fr(a, v); q = _skin(*_grid(p + n * (out(a, v)[..., None] if callable(out) else out), n, g.closed), 'stone'); q.a_, q.v_ = a.ravel(), v.ravel()
    if callable(col): q.c = np.asarray(col(a.ravel(), v.ravel()), float)
    else: kind_(q, col)
    if back is not None: b = copy(q); b.f = b.f[:, ::-1]; b.n = -b.n; b.p = b.p + b.n * .008; kind_(b, back); q = fuse([q, b])
    return crisp(q, ang) if ang else q
def band(sh, L, w=.05, h=.010, col='leather', out=0.0, step=.055, n=None, closed=False, edge=None, taper=None, th=None):
    """a strap along a line; edge: a colour for its rims"""
    p, N, T, S = _line(sh, L, out, step, n, closed); m = len(p); wd = np.full(m, w) if taper is None else np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(taper)), taper) * w; pr = [(-.5, -.004, -1), (-.5, h * .7, -1), (-.38, h, 0), (.38, h, 0), (.5, h * .7, 1), (.5, -.004, 1)] if edge is None else [(-.5, -.004, -1), (-.5, h, -1), (-.5, h, 0), (.5, h, 0), (.5, h, 1), (.5, -.004, 1)]
    G = np.stack([p + S * (x * wd)[:, None] + N * y for x, y, _ in pr], 1); D = np.stack([unit(N * (1 - .55 * abs(z)) + S * z * .8) for _, _, z in pr], 1); s = _skin(*_grid(G, D), 'stone'); kind_(s, col)
    if edge is None and not (isinstance(col, tuple) or isinstance(col, str) and col in METAL): z = np.tile([abs(q[2]) for q in pr], m); dye(s, dusky(C(col), .8), z * .5)
    elif edge is not None: z = np.tile([0, 0, 0, 0, 0, 0], m); dye(s, edge, np.tile([1, 1, 0, 0, 1, 1], m))
    return s
def pipe_(sh, L, r=.010, col='leather', out=0.0, step=.055, n=None, closed=False, full=False, seam=None, sides=None):
    """piping, a binding, a rolled edge: half round (or whole, for what hangs free)"""
    p, N, T, S = _line(sh, L, out, step, n, closed); k = sides or 4; th = np.arange(k) / k * TAU + TAU / 8 if full else np.radians([-15, 48, 132, 195][:k]); 
    if closed and full is not None: p, N, S = p[:-1], N[:-1], S[:-1]
    D = np.stack([S * math.cos(t) + N * math.sin(t) for t in th], 1); G = p[:, None] + D * r
    if closed: G, D = np.concatenate([G, G[:1]]), np.concatenate([D, D[:1]])
    s = _skin(*_grid(G, D, full), 'stone'); return kind_(s, col)
def _pads(p, N, T, w, l, h, col, sink=.002, end=.72):
    m = len(p); S = np.cross(N, T); w, l, h = (np.broadcast_to(np.asarray(q, float), (m,))[:, None] for q in (w, l, h)); b = p - N * sink; r = np.maximum(l / 2 - w * .38, l * .16); Q = np.stack([b - T * l / 2 - S * w / 2 * end, b - T * l / 2 + S * w / 2 * end, b + T * l / 2 + S * w / 2 * end, b + T * l / 2 - S * w / 2 * end, p - T * r + N * h, p + T * r + N * h], 1); D = np.stack([-T * .5 - S * .8 + N * .45, -T * .5 + S * .8 + N * .45, T * .5 + S * .8 + N * .45, T * .5 - S * .8 + N * .45, N - T * .2, N + T * .2], 1); f = np.array([(0, 3, 5), (0, 5, 4), (1, 4, 5), (1, 5, 2), (0, 4, 1), (3, 2, 5)]); q = Q[0]; f = f if m == 0 or np.dot(np.cross(q[3] - q[0], q[5] - q[0]), D[0][0] + D[0][4]) > 0 else f[:, ::-1]; F_ = (f[None] + np.arange(m)[:, None, None] * 6).reshape(-1, 3); s = _skin(Q.reshape(-1, 3), F_, D.reshape(-1, 3), 'stone'); kind_(s, col); s.k[:] = .6; return s
def stitch(sh, L, col='cream', w=.016, l=.036, gap=.026, h=.006, out=0.0, seed=0, jit=.14, spin=0.0, off=0.0, cross=False):
    """long stitches along a line, a little uneven; spin: they lie so many degrees across it (90: a whipped edge); cross: every one an X"""
    P, N, S = trace(sh, L, out); m = max(1, int(round(S[-1] / (l + gap if abs(spin) < 60 else w + gap)))); r = rng(seed + 11); x = (np.arange(m) + .5) / m * S[-1]; x = np.clip(x + r.uniform(-1, 1, m) * jit * gap, 0, S[-1]); p, n = _at(P, N, S, x); e = .010; p1, _ = _at(P, N, S, np.minimum(x + e, S[-1])); p0, _ = _at(P, N, S, np.maximum(x - e, 0)); T = unit(p1 - p0); B_ = np.cross(n, T); ll = l * r.uniform(1 - jit, 1 + jit * .6, m); o = []
    for sp in ((spin,) if not cross else (45, -45)): q = np.radians(sp + r.uniform(-1, 1, m) * jit * 40); o.append(_pads(p + B_ * off, n, unit(T * np.cos(q)[:, None] + B_ * np.sin(q)[:, None]), w, ll, h * (1 if sp >= 0 else 1.35), col))
    return fuse(o)
def cord(sh, L, r=.012, col='rope', out=0.0, col2=None, lay=1.9, spin=38, seed=0):
    """a rope: its strands lie slantwise one behind the other"""
    P, N, S = trace(sh, L, out); st = r * lay; m = max(2, int(round(S[-1] / st))); x = (np.arange(m) + .5) / m * S[-1]; p, n = _at(P, N, S, x); p1, _ = _at(P, N, S, np.minimum(x + .008, S[-1])); p0, _ = _at(P, N, S, np.maximum(x - .008, 0)); T = unit(p1 - p0); B_ = np.cross(n, T); q = math.radians(spin); s = _pads(p, n, T * math.cos(q) + B_ * math.sin(q), r * (.65 + .45 * lay), r * (1.4 + .85 * lay), r * 1.1, col, end=.8)
    if col2: dye(s, col2, np.repeat(np.arange(m) % 2, 6)[:len(s.p)])
    return s
def rivets(sh, L, r=.012, kind='brass', gap=.07, n=None, out=0.0, pts=None, k=6, h=.6):
    """domed heads in a row (or at the points pts)"""
    if pts is not None: q = np.asarray(pts, float); p, _, N, *_ = sh.fr(q[:, 0], q[:, 1]); p = p + N * out
    else: P, N_, S = trace(sh, L, out); m = n or max(1, int(round(S[-1] / gap))); e = 0 if np.linalg.norm(P[0] - P[-1]) > .02 else .5; x = (np.arange(m) + .5) / m * S[-1]; p, N = _at(P, N_, S, x)
    u_ = np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]]); A = unit(np.cross(u_, N)); B_ = np.cross(N, A); th = np.arange(k) / k * TAU; D = A[:, None] * np.cos(th)[None, :, None] + B_[:, None] * np.sin(th)[None, :, None]; m = len(p); two_ = r > .0155; Rg = [(1, -.10, .95, .35)] + ([(.66, h * .78, .6, .8)] if two_ else []) + [(0, h, 0, 1)]; Q, Dn = [], []
    for a, b, c, d in Rg[:-1]: Q.append(p[:, None] + D * r * a + N[:, None] * r * b); Dn.append(unit(D * c + N[:, None] * d))
    Q.append(p[:, None] + N[:, None] * r * h); Dn.append(N[:, None]); f = []; t = np.arange(k); t2 = (t + 1) % k; c = 0
    for i in range(len(Rg) - 2): f += [np.stack([t + c, t2 + c, t2 + c + k], 1), np.stack([t + c, t2 + c + k, t + c + k], 1)]; c += k
    f.append(np.stack([t + c, t2 + c, t * 0 + c + k], 1)); f = np.concatenate(f); w = c + k + 1; s = _skin(np.concatenate(Q, 1).reshape(-1, 3), (f[None] + np.arange(m)[:, None, None] * w).reshape(-1, 3), np.concatenate(Dn, 1).reshape(-1, 3), 'stone'); return kind_(s, kind)
def put(sh, s, a, v, out=0.0, spin=0.0, k=1.0, stiff=False, tip=0.0, lx=.05, cullit=True):
    """a flat thing made for -y (its right +x, its up +z), bent onto the sheet round (a, v); stiff: only set there"""
    s = fuse(s) if isinstance(s, (list, tuple)) else copy(s)
    if s.n is None: s.normals()
    if stiff: p, e1, n, e2, _, _ = sh.fr(a, v); return at(s, p + n * out, np.stack([e1, -n, e2], 1) @ R(0, spin, 0) @ R(tip, 0, 0), k)
    s = at(cull(s) if cullit else s, (0, 0, 0), (0, spin, 0), k); s = refine(s, lx) if lx else s; _, _, _, _, da, dv = sh.fr(a, v); A, V_ = a + s.p[:, 0] / da, v + s.p[:, 2] / dv
    for _ in range(2): _, _, _, _, d1, _ = sh.fr((A + a) / 2, V_); A = a + s.p[:, 0] / d1
    p, e1, n, e2, _, _ = sh.fr(A, V_); N = s.n; s.p = p + n * (out - s.p[:, 1])[:, None]; s.n = unit(e1 * N[:, :1] - n * N[:, 1:2] + e2 * N[:, 2:]); return s
# ---------------------------------------------------------------- small things, flat, made for -y
FL = flat()
def poly(P, col='steel', y=0.0, h=.006, bev=.25):
    """a small flat shape [(x, z)] with a bevelled rim, no back: some 4 triangles a corner"""
    P = np.asarray(P, float); ar = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); P = P if ar > 0 else P[::-1]; c = P.mean(0); q = c + (P - c) * (1 - bev); n = len(P); i = np.arange(n); j = (i + 1) % n; p = np.concatenate([np.stack([P[:, 0], P[:, 0] * 0 - y, P[:, 1]], 1), np.stack([q[:, 0], q[:, 0] * 0 - y - h, q[:, 1]], 1), [[c[0], -y - h, c[1]]]]); s = Skin(p, np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1), np.stack([i + n, j + n, i * 0 + 2 * n], 1)])); s = crisp(s, 20); return kind_(s, col)
def mark(k=1.0, metal_='brass', dark='#2c2452'):
    """the smith's own mark: a small stamped hammer on a round tin"""
    return fuse([poly(circle(.021 * k, 8), metal_, 0, .006, .2), at(roof((-.011 * k, .0055 * k), (.011 * k, .0055 * k), .0100 * k, .003, dark), (0, -.0062, 0)), at(roof((0, .003 * k), (0, -.014 * k), .0062 * k, .003, dark), (0, -.0060, 0))])
def buckle(w=.07, h=.07, kind='brass', r=.0085, prong=True, col=None):
    q = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2)]); k = .24 * min(w, h); P = [(-w / 2 + k, -h / 2), (w / 2 - k, -h / 2), (w / 2, -h / 2 + k), (w / 2, h / 2 - k), (w / 2 - k, h / 2), (-w / 2 + k, h / 2), (-w / 2, h / 2 - k), (-w / 2, -h / 2 + k), (-w / 2 + k, -h / 2)]; o = [pipe_(FL, P, r, kind, n=8, closed=True, out=.004)]
    if prong: o.append(at(roof((-w * .5, 0), (w * .56, 0), r * 1.7, r * 1.3), (0, -.008, 0))); kind_(o[-1], kind)
    return fuse(o)
def button(r=.020, col='palewood', thread='cream', k=8): s = turn([(r, 0), (r * 1.0, r * .28), (r * .72, r * .46), (r * .60, r * .34), (0.0, r * .30)], k, col); s = crisp(at(s, (0, 0, 0), (90, 0, 0)), 40); kind_(s, col); q = _pads(np.array([[0, -r * .34, 0]] * 2), np.array([[0, -1.0, 0]] * 2), unit(np.array([[1.0, 0, 1], [1, 0, -1]])), r * .30, r * 1.1, r * .16, thread); return fuse([s, q])
def toggle(l=.060, r=.011, col='wood', cordc='cream', loop=.05):
    """a wooden peg across, and the two cords that hold it"""
    a = np.arange(5) / 5 * TAU + .3; X = [(-.5, .55), (-.36, 1.0), (.36, 1.0), (.5, .55)]; G = np.array([[(l * x, -r * .9 - math.sin(t) * r * k, math.cos(t) * r * k) for t in a] for x, k in X]); p = loft(G, col); p = crisp(p, 50); o = [p]
    if loop: o += [at(roof((0, s * .004), (s_ * .012, s * loop), .009, .006, cordc), (0, -.002, 0)) for s in (1, -1) for s_ in (1, -1)]
    return fuse(o)
def tassel(l=.075, r=.016, col='mustard', kn=None, seed=0):
    """hangs from its nought"""
    a = np.arange(5) / 5 * TAU; G = np.array([[(math.cos(t) * r * k, math.sin(t) * r * k, z * l) for t in a] for z, k in ((-1, 1.15), (-.32, .62), (-.18, .92), (0, .30))]); s = loft(G, col, (True, False)); s = crisp(s, 50); z = s.p[:, 2] / l; dye(s, kn or dusky(C(col), .7), np.exp(-((z + .32) / .07) ** 2)); dye(s, dusky(C(col), .8), ss(-.75, -1, z) * .45); return s
def darts(P, D, w, l, col, N=(0, -1.0, 0)):
    """flat narrow lozenges at the points P along D: the punch's dents, 2 triangles each"""
    P, D, N = np.asarray(P, float).reshape(-1, 3), unit(np.asarray(D, float).reshape(-1, 3)), np.asarray(N, float); S = np.cross(N, D); m = len(P); Q = np.stack([P - D * l / 2, P + S * w / 2, P + D * l / 2, P - S * w / 2], 1); f = np.array([(0, 1, 2), (0, 2, 3)]); q = Q[0]; f = f if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), N) > 0 else f[:, ::-1]; s = Skin(Q.reshape(-1, 3), (f[None] + np.arange(m)[:, None, None] * 4).reshape(-1, 3)); s.n = np.tile(unit(N), (4 * m, 1)); return paint_(s, col)
def patch(w=.11, h=.10, col='orange', thread='cream', seed=0, hgt=.007, st=None):
    """a piece of other cloth, a little askew, sewn on with stitches over its edge"""
    r = rng(seed); q = np.array([(-1, -1), (0, -1.06), (1, -1), (1.05, 0), (1, 1), (0, 1.04), (-1, 1), (-1.05, 0)], float) * [w / 2, h / 2]; q = q * (1 + r.uniform(-.07, .07, (8, 1))); s = poly(q, col, 0, hgt, .12); L = np.concatenate([q, q[:1]]); return fuse([s, stitch(FL, L, thread, *(st or (.010, .024)), .020, .005, hgt * .4, seed, spin=88, jit=.2)])
# ---------------------------------------------------------------- plates
def beaten(sh, g, na, nv, kind='steel', deep=.0035, edge=None, r=.009, seed=0, rv=None, hexes=True, back=None, n=12, sides='brtl', pick=None, gap=.075, rr=.011, full=False, inn=.024, vary=.05):
    """a plate beaten in dents, its edge rolled over; rv: a metal for a row of rivets along the edge"""
    o = [cells(sh, g, na, nv, -deep, kind='hex' if hexes else 'dia', metal=kind, jit=.30, seed=seed, back=back, pick=pick, vary=vary, out=deep + .002)]
    if edge: o += [pipe_(sh, ring_line(g, q), r, edge, n=n if len(sides) == 4 and not g.closed else n, closed=True) for q in (0, 1) if ('b', 't')[q] in sides] if g.closed else [pipe_(sh, rim(sh, g, 0, 6, sides), r, edge, n=n, closed=len(sides) == 4, full=full)]
    if rv: o.append(rivets(sh, ring_line(g, .5) if g.closed else rim(sh, g, inn, 6, sides), rr, rv, gap))
    return fuse(o)
def ring_line(g, t, n=24): return np.stack(g(np.linspace(0, 1, n + 1), t), 1)
def topline(side=1.335, top=1.452, topb=None): return lambda a: side + (np.where(np.cos(np.radians(a)) > 0, top, topb or top) - side) * np.abs(np.cos(np.radians(a))) ** .8
def hangs(u, s, a, z=1.0, off=.050, flare=.24, x0=None):
    """a stiff plate made hanging from its nought, at the angle a on the hips; gives skin and weights"""
    q = hang_plate(u, s, a, z, off, flare); return q, (lambda p, a=a: u.skirtw(np.column_stack([np.full(len(p), .3 * math.sin(math.radians(a))), p[:, 1:]])))
def stands(u, s, a, z0=1.0, z1=.74, off0=.050, off1=.115, tip=0.0):
    """a flat stiff plate hanging from its nought at the angle a of the hips, not bent; off0, off1: how far out at its top and where it ends. gives skin and weights"""
    b = bod(u, 'torso', 0.0); m = lambda z, o: np.mean([b.P(np.array(a + d), np.array(z), o) for d in (-6, 0, 6)], 0); p, q = m(z0, off0), m(z1, off1); _, e1, n, *_ = b.fr(np.array(float(a)), np.array(.95)); d = unit(q - p); t = math.radians(a); n = unit(n * [1, 1, 0] * .5 + np.array([math.sin(t), -math.cos(t), 0]) * .5); n = unit(n - d * (n @ d)); x = np.cross(n, d); x = x if x @ e1 > 0 else -x; s = fuse(s) if isinstance(s, (list, tuple)) else s; return at(s, p, np.stack([x, -n, -d], 1) @ R(tip, 0, 0)), hipw(u, a)
def evenly(sh, v, n, a0=0.0):
    """n angles round a sheet at equal distances along it, the first at a0"""
    a = np.linspace(a0, a0 + 360, 181); p = sh(a, v); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); return [float(np.interp(i / n * S[-1], S, a)) for i in range(n)]
def hipw(u, a):
    """weights for a stiff thing at the angle a of the hips"""
    return lambda p: u.skirtw(np.column_stack([np.full(len(p), .3 * math.sin(math.radians(a))), p[:, 1:]]))
# ---------------------------------------------------------------- done
import traceback
out_args = args()
def deliver(tier, q, sexes='mf', out=None, only=None):
    FO.LEAN = getattr(q, 'FEW', 1.0); r = B.hero('m'); bad = 0
    for sx in sexes:
        u = Bench(sx); n = {}
        for p in only or PIECES:
            try: getattr(q, p)(u)
            except Exception: print('FAULT', tier, sx, p); print('\n'.join(traceback.format_exc().splitlines()[-9:])); bad = 1
        for p in PIECES:
            if u.L[p]: s, W = u.done(p); r.add('%s_%s' % (p, sx), s, W); n[p] = len(s.f)
        if '-led' in out_args: print('\n'.join('      %5d  %s line %d' % (v, *k) for k, v in sorted(u.led.items(), key=lambda q: -q[1])[:14]))
        print('   %s %s: %s = %d' % (tier, sx, ' '.join('%s %d' % z for z in n.items()), sum(n.values())))
    d = out or OUT; os.makedirs(d, exist_ok=True); r.save(os.path.join(d, 'made_warrior_%s.glb' % tier)); return bad
