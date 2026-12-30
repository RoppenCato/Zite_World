"""The armourer's forge: what every tier of the hero's armour is hammered from (SEAMS.md says where each piece ends).     from forge import *      it brings zw, rig, man, the weapons' smithy (arms.py) and the body as B
    u = Suit('m')                                   one body's set.   u.add('chest', skin, weights, twin=True, st=False)      piece: head shoulders chest hands legs feet
        weights: None (as the skin beneath), a bone's name, {'LeftArm': .4, 'LeftShoulder': .6} (numbers, or functions of the corners), or an array;  twin: the other side too, made by mirror;  st: modelled as he stands with his arms hanging (pauldrons), brought back by itself
    u.A   the shoulder's joint;   u.k  1 for him, .9 for her;  u.f  her?
PLACES ON THE BODY   part 'torso' (t: height; a: 0 front, 90 his left, 180 back), 'leg' (the left one; a 90 the outer side), 'arm' (the left one; t: x; a 0 front, 90 above, which is the outer side when it hangs)
    u.tube(part, [(t, off, tag) ..], n)             a ring round the body: rows upward on the outer side (and down again within, if one sees in); t and off numbers or functions of the angle in degrees; off: metres outside the skin (its hull: hollows bridged, as plate does).   a=(from, to) with thick=: a plate that goes only part of the way
    u.wrap(skin, part, t, a, out)                   something flat (made for the side -y, as all ornaments of arms.py are) bent onto the body there;  out a number or f(x, z);     u.seat(..) the same but stiff
    u.cloth(piece, tris, keep, off, col)            a second skin (B.shell), whole on both sides
    onto(skin, c, r, d, out, spin)                  something flat bent onto an egg (a helm, a pauldron): its middle c, radii r, the side d
SHEETS   net(P[m, n, 3], tag, closed, thick)        a net with thickness, each cell's tag its own colour with a sharp border
    mat(skin, {0: 'steel', 1: 'gold', 2: '#c04030', 3: ('glow', 'cyan', .2)})      paints by tag: a metal's name, a colour, or light
    helm([(z, half width, half depth, middle y, open half angle) ..], n, thick)     a helm's bowl with its opening for the face
    dome(r, prof, n, c, tilt)  a pauldron's shell;   skirtw  belts and skirts;   cape(u, ...)"""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__))
for _q in ('../hero', '../weapons', '../..'): sys.path.insert(0, os.path.normpath(os.path.join(_H, _q)))
from arms import *
from rig import *
from man import *
import body as B
import arms as _ar
_pa, _pl, _li = _ar.path, _ar.plate, _ar.line
def path(P, n=5, closed=True): return _pa(P, max(2, int(round(n * .55))), closed)
def plate(out, thick, edge=.03, lip=.15, holes=(), grid=.05, relief=None, col='steel', ang=14, step=None): return _pl(out, thick, edge, lip, holes, grid * 1.9, relief, col, ang, step)
def line(P, w, y=0.0, col='gold', a=1.0, taper=(1, 1), h=None, seg=None, metal_=None, smooth=True): return _li(P, w, y, col, a, taper, h, seg or (max(2, (len(P) - 1) * (2 if smooth and len(P) > 2 else 1))), metal_, smooth)
_ar.path, _ar.plate, _ar.line = path, plate, line; _ball = _ar.ball
def shell(R_, thick=.05, spread=66, n=9, cols=('#ffe8d0', '#ff9f86'), deep=.35, both=True, a0=0.0, back=True):
    """a scallop, its hinge at the nought, its fan upward: ribs and hollows"""
    A = np.radians(np.linspace(-spread, spread, 2 * n + 1)); rib = np.arange(2 * n + 1) % 2 == 1; P = []
    for q, h in ((.10, .5), (.50, 1.0), (.84, .75), (1.0, .10)): r = R_ * q * (1 - .10 * (A / A[-1]) ** 2) * np.where(rib, 1.0, 1 - .07 * q); P.append(np.stack([np.sin(A) * r, -thick * (h * (.55 + .45 * np.cos(A * .9))) - thick * deep * np.where(rib, 1, -.4) * q ** .5 * (h > .2), np.cos(A) * r], 1))
    s = net(np.array(P), 0, False, thick * .35, None, out=(0, -1, 0), back=back); q = np.hypot(s.p[:, 0], s.p[:, 2]) / R_; a = (np.arctan2(s.p[:, 0], s.p[:, 2]) / A[-1] + 1) * n; c = np.cos((a - 1) * math.pi); s.w[:] = 0; paint_(s, cols[0]); dye(s, cols[1], ss(.15, 1, q) * .7); dye(s, cols[0], ss(0, 1, c) * .8); dye(s, dusky(C(cols[1]), .7), ss(0, -1, c) * .6); return crisp(s, 60)
def roof(a, b, w, h=None, col='#ffffff', w2=None):
    """a raised stroke from a to b (x, z): four faces, its back left out"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = V(-d[1], d[0]); h = h or w * .5; w2 = w if w2 is None else w2; q = lambda p, y: V(p[0], y, p[1]); s = Skin(np.array([q(a + n * w / 2, 0), q(a - n * w / 2, 0), q(a + d * w * .3, -h), q(b + n * w2 / 2, 0), q(b - n * w2 / 2, 0), q(b - d * w2 * .3, -h)]), np.array([(0, 2, 5), (0, 5, 3), (1, 5, 2), (1, 4, 5), (0, 1, 2), (3, 5, 4)])); s = paint_(s, col); f = s.p[s.f]; m = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, 1] > 0; s.f[m] = s.f[m][:, ::-1]; return crisp(s, 20)
def ball(c, r, col='stone', n=12, m=8, rough=0.0, seed=0):
    """small balls need few faces"""
    q = float(np.max(r)); n, m = (min(n, 6), min(m, 3)) if q < .021 else (min(n, 7), min(m, 5)) if q < .04 else (n, m); return _ball(c, r, col, n, m, rough, seed)
def crystal(L, r, n=5, col='#6fd0ff', tip=.55, seed=0, foot=.25):
    """a long clear stone standing on the nought: foot, shoulder, point; no floor"""
    g = rng(seed); A = (np.arange(n) + g.uniform(-.16, .16, n)) / n * TAU; q = np.stack([np.cos(A), np.sin(A)], 1) * g.uniform(.84, 1.1, n)[:, None] * r; z = L * (1 - tip); P = np.array([np.concatenate([q * .62, np.full((n, 1), -foot * r * 2)], 1), np.concatenate([q, z + g.uniform(-.10, .10, (n, 1)) * L], 1), np.concatenate([q * 0 + g.uniform(-.25, .25, 2) * r, np.full((n, 1), L)], 1)]); s = net(P, 0, True, None, None, np.array([0, 0, L * .4])); s.w[:] = 0; paint_(s, col); s = s.facet(); s.normals(); return s
def hleaf(w, l, col, tip, th=.012, rib=None, prof=((0, .30), (.22, .82), (.52, 1.0), (.80, .52), (1, .03)), wr=.075, bow=.0, vein=0.0):
    """a leaf or long scale hanging from its nought along -z: two halves and a rib between them (some fifty triangles)"""
    P = [];
    for t, q in prof: k = min(wr, q * .5); P.append([(-w / 2 * q, th * .3, -l * t), (-w / 2 * k, -th * .9, -l * t), (w / 2 * k, -th * .9, -l * t), (w / 2 * q, th * .3, -l * t)])
    P = np.array(P); P[..., 1] -= bow * np.sin(np.array([q[0] for q in prof]) * math.pi)[:, None]; tg = np.tile([0., 1, 2], (len(prof) - 1, 1)); s = crisp(net(P, tg, False, th * .8, None, out=(0, -1, 0)), 14); k = [(np.abs(s.w - i) < .1).astype(float) for i in range(3)]; k[1] = k[1] * ss(-l * .93, -l * .80, s.p[:, 2]); paint_(s, col); dye(s, tip, ss(-l * .30, -l, s.p[:, 2]) * .8); dye(s, sunny(C(tip), .8), k[0] * .40); dye(s, tone(C(col), .80, 1.12, -12), k[2] * .55)
    if isinstance(rib, tuple) or rib in METAL: n = s.n.copy(); s.n[:, 1] = -np.abs(n[:, 1]); metal(s, rib, k[1]); s.n = n
    elif rib: dye(s, rib, k[1])
    s.w[:] = 0; return s
WORK = os.path.normpath(os.path.join(_H, '../../../../work/armor_w')); OUT = os.path.normpath(os.path.join(_H, '../../../../out/game/models/armor'))
PIECES = 'head shoulders chest hands legs feet'.split()
AA = np.arange(0, 361, 5.0); LEDGER = None; LEAN = 1.0
_bf = B.field
def _field(sex='m', hands=True):
    c = os.path.join(WORK, 'field_%s%d.npz' % (sex, hands)); src = os.path.join(_H, '../hero/body.py')
    if (sex, hands) not in B._F:
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(src): z = np.load(c); f = Field.__new__(Field); f.lo, f.vox, f.n, f.far, f.d = z['lo'], float(z['vox']), z['n'], float(z['far']), z['d']; f.ax = [f.lo[i] + np.arange(f.n[i]) * f.vox for i in range(3)]; B._F[(sex, hands)] = f
        else: os.makedirs(WORK, exist_ok=True); f = _bf(sex, hands); np.savez(c, lo=f.lo, vox=f.vox, n=f.n, far=f.far, d=f.d)
    return _bf(sex, hands)
B.field = _field
# ---------------------------------------------------------------- the body as maps: how far the skin lies from a line within, for each height and angle
TT = {'torso': np.arange(.80, 1.501, .01), 'leg': np.arange(.03, .901, .01), 'arm': np.arange(.20, .741, .01)}
def _maps(sex):
    c = os.path.join(WORK, 'maps_%s.npz' % sex)
    if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(os.path.join(_H, '../hero/body.py')): return dict(np.load(c))
    os.makedirs(WORK, exist_ok=True); f = B.field(sex, False); o = {}; ca, sa = np.cos(np.radians(AA)), np.sin(np.radians(AA)); rr = np.arange(0, .30, .002); g = np.exp(-np.arange(-3, 4) ** 2 / 2.0); g /= g.sum(); G = B.hero(sex)
    for part, T in TT.items():
        if part == 'torso': cen = np.stack([T * 0, np.interp(T, [.93, 1.09, 1.25, 1.33, 1.50], [.019, .003, .008, .012, .018]), T], 1); D = np.stack([sa, -ca, sa * 0], 1); w = (.200, .168)[sex == 'f']
        elif part == 'leg': cen = np.stack([np.interp(T, [.083, .30, .495, .70, .90], [.088, .094, .098, .103, .100]), np.interp(T, [.083, .13, .371, .495, .70, .90], [.008, .010, .022, .009, .006, .012]), T], 1); D = np.stack([sa, -ca, sa * 0], 1)
        else: cen = np.stack([T, np.interp(T, [.2, .33, .474, .73], [.018, .019, .022, .019]), np.interp(T, [.2, .33, .474, .73], [.0, .0, .0, .0]) + (1.452 + (1.42 - 1.452) * np.clip((T - .192) / .282, 0, 1))], 1); D = np.stack([sa * 0, -ca, sa], 1)
        P = cen[:, None, None] + D[None, :, None] * rr[None, None, :, None]; d = f.at(P.reshape(-1, 3)).reshape(P.shape[:3]) < 0
        if part == 'torso': d &= ((np.abs(P[..., 0]) / np.interp(P[..., 2], [1.30, 1.40, 1.50], [.30, w, w * .86])) ** 2.6 + (np.abs(P[..., 1] - .01) / .165) ** 2.6 < 1)
        if part == 'leg': d &= P[..., 0] > .004
        if part == 'arm': d &= P[..., 2] > 1.33 if part == 'x' else True
        R_ = np.where(d.any(2), rr[len(rr) - 1 - d[..., ::-1].argmax(2)] + .001, .03); n = 72
        def sm(q, na=1, nt=1):
            for _ in range(na): z = q[:, :n]; z = sum(g[i] * np.roll(z, i - 3, 1) for i in range(7)); q = np.concatenate([z, z[:, :1]], 1)
            for _ in range(nt): z = np.pad(q, ((3, 3), (0, 0)), 'edge'); q = sum(g[i] * z[i:i + len(q)] for i in range(7))
            return q
        raw = sm(R_); X, Y = raw[:, :n] * sa[:n], raw[:, :n] * ca[:n]; hh = np.stack([(X * sa[k] + Y * ca[k]).max(1) for k in range(n)], 1); co = np.cos(np.radians(AA[:n, None] - AA[None, :n])); q = np.where(co[None] > .15, hh[:, :, None] / np.maximum(co[None], .15), 9).min(1); q = np.concatenate([q, q[:, :1]], 1); hull = np.maximum(sm(q, 1, 3), raw); o[part + '_c'] = cen; o[part + '_r'] = raw; o[part + '_h'] = hull
    np.savez(c, **o); return o
# ---------------------------------------------------------------- the stance: as he stands, arms hanging
def _stance():
    c = os.path.join(WORK, 'stance.npz')
    if os.path.exists(c): return dict(np.load(c))
    m = B.hero('m'); m.lend('idle'); Q, _ = m.clips['idle']; G = {}
    for i, b in enumerate(m.order): p = m.bones[b][0]; G[b] = Q[0, i] if p is None else G[p] @ Q[0, i]
    S2 = G['Spine2']; F_ = np.diag([-1.0, 1, 1]); o = {}
    for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand'):
        l, r = S2.T @ G['Left' + b], F_ @ (S2.T @ G['Right' + b]) @ F_; U, _, W = np.linalg.svd(l + r); L_ = U @ W; o['Left' + b] = L_; o['Right' + b] = F_ @ L_ @ F_
    np.savez(c, **o); return o
class Suit:
    def __init__(u, sex='m'):
        u.sex = sex; u.f = sex == 'f'; u.k = .90 if u.f else 1.0; u.m = B.hero(sex); u.J = u.m.J; u.A = u.J['LeftArm']; u.M = _maps(sex); u.L = {p: [] for p in PIECES}; S_ = _stance(); m = u.m; u.G, u.P = {}, {}
        for b in m.order: p = m.bones[b][0]; u.G[b] = S_.get(b, np.eye(3) if p is None else u.G[p]); u.P[b] = m.head[b] if p is None else u.P[p] + u.G[p] @ (m.head[b] - m.head[p])
        u.GG = np.stack([u.G[b] for b in m.order]); u.OO = np.stack([u.P[b] - u.G[b] @ m.head[b] for b in m.order])
        nm = [b.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right') if 'Left' in b or 'Right' in b else ('cape' + {'L': 'R', 'M': 'M', 'R': 'L'}[b[4]] + b[5:]) if b.startswith('cape') else b for b in m.order]; u.swap = [m.ix(b) for b in nm]
    # -------------------- weights and posing
    def W(u, s, w):
        n = len(s.p)
        if w is None: return u.own(s, getattr(s, 'sd', None))
        if isinstance(w, str): return u.m.solid(s, w)
        if isinstance(w, dict): o = np.zeros((len(u.m.order), n)); [o.__setitem__(u.m.ix(b), o[u.m.ix(b)] + (v(s.p) if callable(v) else v)) for b, v in w.items()]; return o / np.maximum(o.sum(0), 1e-9)
        if callable(w): return w(s.p)
        return w
    def own(u, s, sd=None):
        """weights from the skin beneath, but only from the skin of its own side: what sits on one leg or arm takes nothing from the other. sd: +1 / -1 for each corner, else a piece on one side wholly counts as of that side, a piece over both by its corners"""
        x, z = s.p[:, 0], s.p[:, 2]; one = sd is None
        if sd is None:
            _, inv = np.unique(np.round(s.p / 1e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); g = np.arange(inv.max() + 1); F_ = inv[s.f]
            while True:
                h = g.copy(); m = g[F_].min(1)
                for k in range(3): np.minimum.at(h, F_[:, k], m)
                h = h[h]
                if (h == g).all(): break
                g = h
            c = np.unique(g[inv], return_inverse=True)[1].ravel(); N = np.bincount(c); mx = (np.bincount(c, x) / N)[c]; lo = np.full(len(N), 9.0); hi = -lo; np.minimum.at(lo, c, x); np.maximum.at(hi, c, x); sd = np.where((mx > .03) & (lo[c] > -.045), 1, np.where((mx < -.03) & (hi[c] < .045), -1, 0))
        f, W = B.flesh(u.sex); o = np.zeros((len(u.m.order), len(x)))
        for v in (-1, 0, 1):
            k = np.nonzero(sd == v)[0]
            if not len(k): continue
            q = np.nonzero(f.p[:, 0] * v > -.002)[0] if v else np.arange(len(f.p)); P = f.p[q]
            for a in range(0, len(k), 512): b = k[a:a + 512]; d = ((s.p[b][:, None] - P[None]) ** 2).sum(2); n = np.argpartition(d, 4, 1)[:, :4]; w = 1 / (np.take_along_axis(d, n, 1) + 1e-6); w /= w.sum(1, keepdims=True); o[:, b] = (W[:, q[n]] * w[None]).sum(2)
        o0 = o; o = u.m.smooth(s, o, 2 if one else 6); o = o if one else np.where(sd == 0, o0, o); free = np.where(z < 1.02, ss(.70, .74, z), 0); T = o.sum(0)
        for b in u.m.order:
            if b[:4] in ('Left', 'Righ'): i = u.m.ix(b); o[i] = np.where(sd * (1 if b[0] == 'L' else -1) < 0, o[i] * free, o[i])
        return o * (T / np.maximum(o.sum(0), 1e-9))
    def blend(u, W): return np.einsum('bn,bij->nij', W, u.GG), np.einsum('bn,bi->ni', W, u.OO)
    def pose(u, p, W): M, o = u.blend(W); return np.einsum('nij,nj->ni', M, p) + o
    def rest(u, p, W): M, o = u.blend(W); return np.linalg.solve(M, (p - o)[..., None])[..., 0]
    def add(u, piece, s, w=None, twin=False, st=False, k=None):
        if s is None: return
        cv = np.concatenate([q.cv for q in (s if isinstance(s, (list, tuple)) else [s])]) if all(hasattr(q, 'cv') for q in (s if isinstance(s, (list, tuple)) else [s])) else None; sd = getattr(s, 'sd', None); s = fuse(s) if isinstance(s, (list, tuple)) else copy(s)
        if not len(s.f): return
        if sd is not None: s.sd = sd
        if s.n is None: s.normals()
        s.w = np.zeros(len(s.p)); s.k = s.k if k is None else np.full(len(s.p), float(k)); W = u.W(s, w)
        if cv is not None and callable(w) and w == u.capew: G = Cape.last.g[2]; W = Cape.last.mix(w(G.reshape(-1, 3)).T.reshape(*G.shape[:2], -1), cv[:, 0], cv[:, 1]).T
        if st: M, _ = u.blend(W); p = u.rest(s.p, W); s.n = unit(np.einsum('nji,nj->ni', M, s.n)); s.p = p
        u.L[piece].append((s, W)); s.cape = bool(callable(w) and w == u.capew)
        s.worn = w is None
        if s.cape: u.cp = Cape.last
        if LEDGER is not None: fr = sys._getframe(1); fr = fr if fr.f_code.co_name != "<listcomp>" else fr.f_back; LEDGER.append((len(s.f) * (1 + twin), piece, "%d.%d" % (fr.f_lineno, fr.f_lasti)))
        if twin: t = mirror(s); t.cape = s.cape; t.worn = s.worn; u.L[piece].append((t, W[u.swap]))
        return s
    def done(u, piece, **how):
        L = u.L[piece]
        if piece == 'chest' and getattr(u, 'cp', None):      # nothing sticks through the cape
            for q, _ in L:
                if q.cape or getattr(q, 'worn', False): continue
                c = u.cp; x, y, z = q.p.T; z1 = np.array([c.z1(v) for v in np.zeros(1)]) if callable(c.z1) else c.z1; v = np.clip((c.z0 - z) / (c.z0 - np.min(z1)), 0, 1); w = np.interp(v, np.linspace(0, 1, len(c.wid)), c.wid); X = np.clip(x / w, -1, 1); m = c.on(X, v)[:, 1] - .034; k = ss(1.06, .98, np.abs(x) / w) * (y > .04) * ss(1.486, 1.470, z) * ss(-.02, .0, z - np.min(z1)); y2 = np.where(y > m, lerp(y, m - .06 * np.clip(y - m, 0, .1), k), y); q.p[:, 1] = y2
                C_ = u.cen('torso', np.clip(z, .80, 1.50)); dx, dy = x - C_[:, 0], y2 - C_[:, 1]; an = np.degrees(np.arctan2(dx, -dy)); sk = u._r('torso', np.clip(z, .80, 1.50), an, False) + .009; r = np.hypot(dx, dy); r0 = np.hypot(dx, y - C_[:, 1]); kk = np.where((y2 != y) & (r < sk) & (r > .02), np.minimum(sk, r0) / np.maximum(r, .02), 1)      # never under the skin
                q.p[:, 0] = C_[:, 0] + dx * kk; q.p[:, 1] = C_[:, 1] + dy * kk
        s = fuse([q for q, _ in L]); W = np.concatenate([w for _, w in L], 1); M, o = u.blend(W); t = copy(s); t.p = np.einsum('nij,nj->ni', M, s.p) + o; t.n = unit(np.einsum('nij,nj->ni', M, s.n)); a = s.a.copy(); t.a = a * (1 - .8 * np.clip(s.k, 0, 1)); h = dict(ao=.72, reach=.075, edge=.45, sun=.30, low=.34, brush=.38, ground=0.0 if piece == 'feet' else None, rays=14); h.update(how); finish(t, **h); s.c = t.c; s.a = a; s.k = np.zeros(len(s.p)); s.w = np.zeros(len(s.p)); return s, W
    # -------------------- places
    def _r(u, part, t, a, hull=True):
        T = TT[part]; R_ = u.M[part + ('_h' if hull else '_r')]; x = np.clip((np.asarray(t, float) - T[0]) / .01, 0, len(T) - 1.001); y = np.mod(np.asarray(a, float), 360) / 5; i, j = x.astype(int), np.minimum(y.astype(int), 71); f, g = x - i, y - j; return (R_[i, j] * (1 - f) + R_[i + 1, j] * f) * (1 - g) + (R_[i, j + 1] * (1 - f) + R_[i + 1, j + 1] * f) * g
    def cen(u, part, t):
        T = TT[part]; c = u.M[part + '_c']; t = np.asarray(t, float); o = np.stack([np.interp(t, T, c[:, i]) for i in range(3)], -1); o[..., 0 if part == 'arm' else 2] = t; return o
    def surf(u, part, t, a, off=0.0, hull=True):
        t, a, off = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float), np.asarray(off, float)); r = u._r(part, t, a, hull) + off; q = np.radians(a); s, c = np.sin(q), np.cos(q); D = np.stack([s * 0, -c, s], -1) if part == 'arm' else np.stack([s, -c, s * 0], -1); return u.cen(part, t) + D * r[..., None]
    def frame(u, part, t, a, hull=True):
        """(place, along the ring, outward, up)"""
        up = -1 if part == 'arm' else 1; p = u.surf(part, t, a, 0, hull); e1 = unit(u.surf(part, t, np.asarray(a) + 4, 0, hull) - u.surf(part, t, np.asarray(a) - 4, 0, hull)); e2 = unit(u.surf(part, np.asarray(t) + .012 * up, a, 0, hull) - u.surf(part, np.asarray(t) - .012 * up, a, 0, hull)); n = unit(np.cross(e2, e1)); n = -n if np.sum(n * (p - u.cen(part, t))) < 0 else n; return p, e1, n, e2
    def tube(u, part, rows, n=24, a=None, thick=None, tag=0, hull=True, A=None, col='stone', inner=None, start=0.0):
        closed = a is None; n = max(min(n, 9), int(round(n * .8 * LEAN))) if closed else max(4, int(round(n * .7 * LEAN))); A = np.asarray(A, float) if A is not None else (np.arange(n) / n * 360 + start if closed else np.linspace(a[0], a[1], n + 1)); P, tg = [], []
        for r in rows:
            t, off = (np.array([q(x) for x in A], float) if callable(q) else np.full(len(A), float(q)) for q in r[:2]); P.append(u.surf(part, t, A, off, hull)); tg.append(r[2] if len(r) > 2 else tag)
        P = np.array(P); k = len(A) if closed else len(A) - 1; return net(P, np.repeat(np.array(tg[:-1], float)[:, None], k, 1), closed, thick, inner, u.cen(part, np.full(P.shape[:2], 0.0) + P[..., 0 if part == 'arm' else 2]), col, back=False)
    def wrap(u, s, part, t, a, out=0.0, hull=True, spin=0.0, k=1.0, back=None):
        s = fuse(s) if isinstance(s, (list, tuple)) else copy(s)
        if spin or not np.isscalar(k) or k != 1: s = at(s, (0, 0, 0), (0, spin, 0), k)
        if s.n is None: s.normals()
        if back is False or back is None and not callable(out): s = cull(s)
        s = refine(s, {'torso': .075, 'leg': .042, 'arm': .036}[part])
        x, y, z = s.p.T; up = -1 if part == 'arm' else 1; tt = t + up * z; th = np.radians(AA); c, sn = np.cos(th), np.sin(th); ang = np.empty(len(x))
        for i in range(len(x)): r = u._r(part, np.full(len(AA), tt[i]), AA, hull); X, Y = r * sn, -r * c; L = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(Y)))]); L3 = np.concatenate([L[:-1] - L[-1], L[:-1], L + L[-1]]); A3 = np.concatenate([AA[:-1] - 360, AA[:-1], AA + 360]); ang[i] = np.interp(np.interp(a, A3, L3) + x[i], L3, A3)
        p, e1, n, e2 = u.frame(part, tt, ang, hull); fl = np.sign(np.sum(n * (p - u.cen(part, tt)), 1)); n = n * fl[:, None]; o = out(x, z) if callable(out) else out; N = s.n; s.p = p + n * (o - y)[:, None]; s.n = unit(e1 * N[:, :1] - n * N[:, 1:2] + e2 * N[:, 2:]); return s
    def seat(u, s, part, t, a, out=0.0, spin=0.0, hull=True, k=1.0, tip=0.0):
        """stiff; tip: its top leans outward so many degrees"""
        p, e1, n, e2 = u.frame(part, t, a, hull); M = np.stack([e1, -n, np.cross(e1, -n)], 1); return at(fuse(s) if isinstance(s, (list, tuple)) else s, p + n * out, M @ R(0, spin, 0) @ R(tip, 0, 0), k)
    def crop(u, lo, hi, hands=True):
        f = B.field(u.sex, hands); i0 = [max(0, int((lo[i] - f.lo[i]) / f.vox)) for i in range(3)]; i1 = [min(f.n[i], int((hi[i] - f.lo[i]) / f.vox) + 2) for i in range(3)]; g = Field.__new__(Field); g.vox = f.vox; g.lo = np.array([f.ax[i][i0[i]] for i in range(3)]); g.d = f.d[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]].copy(); g.n = np.array(g.d.shape); g.far = f.far; g.ax = [f.ax[i][i0[i]:i1[i]] for i in range(3)]; return g
    def cloth(u, tris, lo, hi, off, keep=None, col='linen', more=None, hands=True, ang=None, c=.007):
        """a second skin in the box lo..hi; off a number or f(X, Y, Z); keep(X, Y, Z) > 0 stays"""
        pad = .05; f = u.crop(np.array(lo) - pad, np.array(hi) + pad, hands); g = f.grid(); f.d = (f.d - (off(*g[1:]) if callable(off) else off)).astype(np.float32)
        if more: more(f)
        X, Y, Z = g[1:]; e = np.maximum.reduce(np.broadcast_arrays(lo[0] - X, X - hi[0], lo[1] - Y, Y - hi[1], lo[2] - Z, Z - hi[2])); f.d = np.maximum(f.d, e).astype(np.float32)
        if keep: f.d = np.maximum(f.d, -np.broadcast_to(np.asarray(keep(X, Y, Z), np.float32), f.d.shape))
        s = f.mesh(tris); s.relax(1, .3); lo_, hi_ = np.array(lo), np.array(hi); cap = lambda m: (np.minimum(np.abs(m - lo_), np.abs(m - hi_)).min(1) < .012) | ((np.abs(np.array([float(keep(*q)) for q in m])) < .016) if keep else False); s = u.clear(s, c, hands, cap=cap); paint_(s, col)
        if ang: s = crisp(s, ang)
        elif s.n is None: s.normals()
        return s
    def clear(u, s, c=.007, hands=True, it=6, cap=None, f=None):
        """pushes a second skin outward wherever the body would come through it, also in the middle of its triangles"""
        f = f or B.field(u.sex, hands); m = s.p[s.f].mean(1); s = drop_(s, ~((f.at(m) < -.007) & cap(m))) if cap else s; _, i, inv = np.unique(np.round(s.p / 1e-6).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); p = s.p[i].copy(); p0 = p.copy(); F_ = inv[s.f]; Bc = np.array([(1, 0, 0), (0, 1, 0), (0, 0, 1), (.5, .5, 0), (0, .5, .5), (.5, 0, .5), (.34, .33, .33), (.6, .2, .2), (.2, .6, .2), (.2, .2, .6)])
        for _ in range(it):
            Q = np.einsum('kc,fcj->fkj', Bc, p[F_]); q = Q.reshape(-1, 3); df = np.maximum((c(q) if callable(c) else c) - f.at(q), 0)
            if df.max() < 5e-4: break
            m = df > 0; g = np.zeros_like(q); h = .004; g[m] = unit(np.stack([f.at(q[m] + e) - f.at(q[m] - e) for e in np.eye(3) * h], 1)); D = (g * df[:, None]).reshape(Q.shape); best = np.zeros(len(p)); mv = np.zeros_like(p)
            for k in range(len(Bc)):
                for v in range(3):
                    if Bc[k, v] < .15: continue
                    L = np.linalg.norm(D[:, k], axis=1); o = np.argsort(L); w = L[o] > best[F_[o, v]]; mv[F_[o[w], v]] = D[o[w], k]; np.maximum.at(best, F_[:, v], L)
            p = p + mv * 1.05; e = p - p0; p = p0 + e * np.minimum(1, .016 / np.maximum(np.linalg.norm(e, axis=1), 1e-9))[:, None]
        s.p = p[inv]; s.n = None; return s
    def skirtw(u, p, top=.99, low=.84, much=.9):
        t = ss(top, low, p[:, 2]) * much; l = ss(-.05, .05, p[:, 0]); o = np.zeros((len(u.m.order), len(p))); o[u.m.ix('Hips')] = 1 - t; o[u.m.ix('LeftUpLeg')] = t * l; o[u.m.ix('RightUpLeg')] = t * (1 - l); return o
    def capew(u, p, soft=.05):
        w = np.interp(p[:, 2], [.3, .52, .79, 1.06, 1.34], [.23, .215, .207, .187, .17]); x = np.clip(p[:, 0] / w, -1, 1); wl, wr = ss(.1, .9, x), ss(-.1, -.9, x); return sum(k * B.hang(u.m, p, ['cape%s%d' % (c, i) for i in (1, 2, 3)], 'Spine2', soft) for c, k in (('L', wl), ('M', 1 - wl - wr), ('R', wr)))
# ---------------------------------------------------------------- nets
def refine(s, lx=.05, lz=None, it=3):
    """edges longer than lx across (and lz along) are halved, so that a flat thing can bend with what it lies on"""
    if s.n is None: s.normals()
    for _ in range(it):
        E = np.concatenate([s.f[:, [0, 1]], s.f[:, [1, 2]], s.f[:, [2, 0]]]); d = np.abs(s.p[E[:, 0]] - s.p[E[:, 1]]); m = d[:, 0] > lx
        if lz: m |= d[:, 2] > lz
        if not m.any(): break
        n = len(s.f); M = m.reshape(3, n).T; key = np.sort(E, 1); kk = key[:, 0] * (len(s.p) + 1) + key[:, 1]; U, i, inv = np.unique(kk[m], return_index=True, return_inverse=True); e = key[m][i]; mid = np.full(3 * n, -1); mid[m] = inv.ravel() + len(s.p); mid = mid.reshape(3, n).T; N0 = len(s.p); t = copy(s)
        for q, v in list(vars(s).items()):
            if isinstance(v, np.ndarray) and len(v) == N0 and q != 'f': w = (v[e[:, 0]] + v[e[:, 1]]) / 2; setattr(t, q, np.concatenate([v, unit(w) if q == 'n' else w]))
        F_ = []; c = M.sum(1); F_.append(s.f[c == 0])
        for r in range(3):
            f = np.roll(s.f, -r, 1); x = np.roll(mid, -r, 1); Mr = np.roll(M, -r, 1); k = (c == 1) & Mr[:, 0]; F_ += [np.stack([f[k, 0], x[k, 0], f[k, 2]], 1), np.stack([x[k, 0], f[k, 1], f[k, 2]], 1)]; k = (c == 2) & ~Mr[:, 2]; F_ += [np.stack([x[k, 0], f[k, 1], x[k, 1]], 1), np.stack([f[k, 0], x[k, 0], x[k, 1]], 1), np.stack([f[k, 0], x[k, 1], f[k, 2]], 1)]
        k = c == 3; f, x = s.f[k], mid[k]; F_ += [np.stack([f[:, 0], x[:, 0], x[:, 2]], 1), np.stack([x[:, 0], f[:, 1], x[:, 1]], 1), np.stack([x[:, 2], x[:, 1], f[:, 2]], 1), x]; t.f = np.concatenate(F_); s = t
    return s
def drop_(s, keep):
    """only the faces of `keep`"""
    if keep.all(): return s
    s = copy(s); u, inv = np.unique(s.f[keep], return_inverse=True); m = len(s.p); f = inv.reshape(-1, 3)
    for q, v in list(vars(s).items()):
        if isinstance(v, np.ndarray) and len(v) == m and q != 'f': setattr(s, q, v[u])
    s.f = f; return s
def cull(s, much=.30):
    """the back of a flat thing (made for -y) that lies on something else is never seen: away with it"""
    if getattr(s, 'keep', False): return s
    a, b, c = (s.p[s.f[:, i]] for i in range(3)); n = np.cross(b - a, c - a); k = n[:, 1] <= much * np.linalg.norm(n, axis=1)
    if k.all(): return s
    s = copy(s); u, inv = np.unique(s.f[k], return_inverse=True); m = len(s.p); s.f = inv.reshape(-1, 3)
    for q, v in list(vars(s).items()):
        if isinstance(v, np.ndarray) and len(v) == m and q != 'f': setattr(s, q, v[u])
    return s
def net(P, tag=0, closed=False, thick=None, inner=None, cen=None, col='stone', out=None, back=True):
    """back: True the whole back too; False only the edges; a number: the back of so many cells beside the edges"""
    P = np.asarray(P, float); m, n = P.shape[:2]; k1 = n if closed else n - 1; tag = np.broadcast_to(np.asarray(tag, float), (m - 1, k1)) if np.ndim(tag) != 2 else np.asarray(tag, float); du = np.gradient(P, axis=0); Q = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if closed else P; dv = np.gradient(Q, axis=1); dv = dv[:, 1:-1] if closed else dv; N = np.cross(du, dv); N = unit(N); ref = np.asarray(out, float) if out is not None else P - (P.reshape(-1, 3).mean(0) if cen is None else cen); fl = np.sign((np.cross(du, dv) * ref).sum()) or 1.0; N = N * fl
    i, k = np.meshgrid(np.arange(m - 1), np.arange(k1), indexing='ij'); a, b = (i * n + k).ravel(), (i * n + (k + 1) % n).ravel(); T = tag.ravel(); F1, F2 = np.stack([a, a + n, b + n], 1), np.stack([a, b + n, b], 1)
    if fl < 0: F1, F2 = F1[:, ::-1], F2[:, ::-1]
    F_, G = np.concatenate([F1, F2]), np.concatenate([T, T]); p = P.reshape(-1, 3)
    if thick:
        q = m * n; p = np.concatenate([p, p - N.reshape(-1, 3) * thick]); it = np.full(len(F_), float(inner)) if inner is not None else G; E = []
        if closed: r = np.arange(n); E += [(np.stack([r, np.roll(r, -1)], 1), T[:n], 1), (np.stack([r, np.roll(r, -1)], 1) + (m - 1) * n, T[-n:], -1)]
        else:
            r = np.arange(n - 1); E += [(np.stack([r, r + 1], 1), tag[0], 1), (np.stack([r, r + 1], 1) + (m - 1) * n, tag[-1], -1)]; r = np.arange(m - 1) * n; E += [(np.stack([r, r + n], 1), tag[:, 0], -1), (np.stack([r, r + n], 1) + n - 1, tag[:, -1], 1)]
        kb = np.ones(len(F_), bool) if back is True else np.zeros(len(F_), bool) if back is False else np.tile(((k < back) | (k >= k1 - back) | (i < 1)).ravel(), 2); Fs, Gs = [F_, F_[kb][:, ::-1] + q], [G, it[kb]]
        for e, t, sg in E:
            x, y = (e[:, 0], e[:, 1]) if sg * fl > 0 else (e[:, 1], e[:, 0]); Fs += [np.stack([x, y, y + q], 1), np.stack([x, y + q, x + q], 1)]; Gs += [t, t]
        F_, G = np.concatenate(Fs), np.concatenate(Gs)
    return tagged(p, F_, G, col)
def tagged(p, f, g, col='stone'):
    """corners split where the tag changes; the tag is kept in .w until mat() has painted it"""
    P = p[f]; ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-9; f, g = f[ok], g[ok]; key = np.stack([f.ravel(), np.round(np.repeat(g, 3) * 16).astype(int)], 1); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); s = Skin(p[f.ravel()[i]], inv.ravel().reshape(-1, 3)); s.w = np.repeat(g, 3)[i]; return paint_(s, col)
def tag_(s, t): s.w = np.full(len(s.p), float(t)); return s
def mat(s, M, ang=38):
    """paint by tag"""
    s = fuse([crisp(q, ang) if q.n is None else q for q in s]) if isinstance(s, (list, tuple)) else s
    if s.n is None: s = crisp(s, ang)
    for t, q in (M.items() if isinstance(M, dict) else {None: M}.items()):
        k = np.ones(len(s.p)) if t is None else (np.abs(s.w - t) < .01).astype(float)
        if not k.any(): continue
        if callable(q): q(s, k)
        elif isinstance(q, tuple) and q[0] == 'glow': glow(s, q[1], q[2], k)
        elif isinstance(q, tuple) or q in METAL: n = s.n.copy(); s.n[:, 1] = -np.abs(n[:, 1]) * .9; s.n = unit(s.n); metal(s, q, k); s.n = n
        else: dye(s, q, k)
    return s
def cloth_(s, col, seed=0, k=.5, f=7): paint_(s, col); streaks(s, sunny(C(col), .9), seed, 2, f, .42, .14, k); streaks(s, dusky(C(col), .7), seed + 5, 2, f, .40, .14, k); return s
def dir_(yaw, up): y, p = math.radians(yaw), math.radians(up); return V(math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))
def onto(s, c, r, d, out=0.0, spin=0.0, up=(0, 0, 1), k=1.0, M=None, back=False):
    s = fuse(s) if isinstance(s, (list, tuple)) else s
    if s.n is None: s.normals()
    s = refine(s if back else cull(s), float(np.min(r)) * .55, float(np.min(r)) * .55); s = at(s, (0, 0, 0), (0, spin, 0), k); c, r, d = np.asarray(c, float), np.broadcast_to(np.asarray(r, float), 3), unit(d); M = np.eye(3) if M is None else M
    if s.n is None: s.normals()
    d = M.T @ d; p0 = d / np.linalg.norm(d / r); n0 = unit(p0 / r ** 2); u_ = M.T @ np.asarray(up, float); e2 = u_ - n0 * (u_ @ n0); e2 = unit(e2) if np.linalg.norm(e2) > 1e-3 else unit(np.cross(n0, V(1, 0, 0))); e1 = np.cross(-n0, e2); q = unit(p0 + s.p[:, :1] * e1 + s.p[:, 2:] * e2); g = q / np.linalg.norm(q / r, axis=1)[:, None]; n = unit(g / r ** 2); o = out(s.p[:, 0], s.p[:, 2]) if callable(out) else out; f1 = unit(e1 - n * (n @ e1)[:, None]); f2 = np.cross(f1, -n); N = s.n; pn = g + n * (o - s.p[:, 1])[:, None]; s.p = pn @ M.T + c; s.n = unit(f1 * N[:, :1] - n * N[:, 1:2] + f2 * N[:, 2:]) @ M.T; return s
def egg(c, r, yaw, up, out=0.0, M=None): d = dir_(yaw, up); r = np.broadcast_to(np.asarray(r, float), 3); d = d if M is None else M @ d; q = d if M is None else M.T @ d; g = q / np.linalg.norm(q / r); n = unit(g / r ** 2); p = g + n * out; return (p if M is None else M @ p) + np.asarray(c, float), (n if M is None else M @ n)
# ---------------------------------------------------------------- helms and hoods
HC = V(0, .010, 1.700)
def helm(rows, n=18, thick=.010, tag=None, inner=9, top=None, pow_=2.0, A=None):
    """rows from below upward: (z or f(angle), half width, half depth, middle y, half the angle left open in front)"""
    m = len(rows); P = np.zeros((m, n + 1, 3))
    for i, (z, a, b, yc, op) in enumerate(rows):
        t = np.linspace(op, 360 - op, n + 1); q = np.radians(t); x, y = np.sin(q), -np.cos(q); x = np.sign(x) * np.abs(x) ** (2 / pow_); y = np.sign(y) * np.abs(y) ** (2 / pow_); P[i] = np.stack([a * x, yc + b * y, np.array([z(v) for v in t]) if callable(z) else t * 0 + z], 1)
    return net(P, tag if tag is not None else 0, False, thick, inner, np.array([0, .01, 1.68]), back=3)
def scarab(L, body='#2a2450', gold='gold', stone=TURQ, wings=False, a=.3):
    """the smith's beetle with fewer faces: seen from above on the side -y, head up"""
    k = L; sh = ball((0, 0, -.10 * k), (.30 * k, .20 * k, .40 * k), 'violet', 8, 5); q = sh.p / k; steel_(sh, ('#0f5a7a', TURQ, '#8dfff0', '#ffffff')); dye(sh, 'gold', ss(.05, .02, np.abs(q[:, 0]))); dye(sh, 'gold', ss(.22, .27, np.abs(q[:, 0]))); o = [sh, at(steel_(ball((0, 0, 0), (.26 * k, .17 * k, .13 * k), 'gold', 7, 4), gold), (0, 0, .26 * k)), steel_(ball((0, 0, .42 * k), (.14 * k, .12 * k, .10 * k), 'gold', 6, 4), 'obsidian')]
    for x in (1, -1):
        o.append(spike([(x * .06 * k, -.02 * k, .46 * k), (x * .17 * k, -.05 * k, .58 * k), (x * .05 * k, -.06 * k, .68 * k)], .035 * k, gold, n=4, seg=3))
        for z, e, u in ((.20, .34, .20), (-.05, .02, .20), (-.28, -.42, .22)): A, B_, D = (x * .20 * k, z * k), (x * .42 * k, (z + (e - z) * .35 + .06) * k), (x * (.44 + u * .4) * k, (e + .02) * k); o += [steel_(roof(A, B_, .075 * k, .05 * k), gold), steel_(roof(B_, D, .070 * k, .05 * k, w2=.02 * k), gold)]
    return fuse(o)
def nape(u, tags=(0, 1), n=2, a=(88, 272), out=.0, seg=9, z=1.625, wav=None):
    """a helm's neck guard: plates one over the other from ear to ear, flaring outward (seen from behind a helm is no longer a bullet)"""
    o = []; A = np.linspace(*a, seg + 1); q = np.radians(A); e = np.sin(np.linspace(0, math.pi, seg + 1)) ** .4; w = np.array([wav(x) if wav else 0 for x in A])
    for i in range(n):
        z0 = z - .040 * i; R_ = [(z0, .120 + .010 * i, .143 + .012 * i, tags[0]), (z0 - .028, .127 + .011 * i, .152 + .013 * i, tags[0]), (z0 - .048, .136 + .010 * i, .163 + .013 * i, tags[1]), (z0 - .049, .141 + .010 * i, .169 + .013 * i, tags[1]), (z0 - .061, .145 + .010 * i, .173 + .013 * i, tags[1])]
        P = np.array([np.stack([np.sin(q) * (x + out), .010 - np.cos(q) * (y + out), zz - (1 - e) * -.012 - w * (k > 1)], 1) for k, (zz, x, y, _) in enumerate(R_)]); o.append(net(P, np.repeat(np.array([r[3] for r in R_[:-1]], float)[:, None], seg, 1), False, .010, None, np.array([0, .01, 1.6]), back=False))
    return o
# ---------------------------------------------------------------- shoulders
def tiltM(roll, pitch=0, yaw=0): return R(0, 0, yaw) @ R(0, roll, 0) @ R(pitch, 0, 0)
def dome(prof, n=16, c=(0, 0, 0), roll=30, sq=(1, 1), pitch=0, yaw=0, tags=None, bump=None, k=1.0, drop=None):
    """a shell turned about its own axis, which leans `roll` degrees outward: prof [(radius, height, tag of the strip above) ..] from the rim upward; drop(angle in degrees, radius share): metres the rim hangs lower there (0 front, 90 outside, 180 behind)"""
    n = max(min(n, 9), int(round(n * .85 * LEAN))); A = np.arange(n) / n * TAU; P = []; r0 = max(q[0] for q in prof)
    for q in prof:
        r, z = q[:2]; e = 1 + (np.array([bump(math.degrees(a), z) for a in A]) if bump else 0); dz = np.array([drop(math.degrees(a), r / r0) for a in A]) if drop else 0; P.append(np.stack([np.sin(A) * r * e * sq[0], -np.cos(A) * r * e * sq[1], z - dz + A * 0], 1))
    P = np.array(P); tg = np.repeat(np.array([q[2] if len(q) > 2 else 0 for q in prof[:-1]], float)[:, None], n, 1); s = net(P, tg, True, None, None, np.array([0, 0, min(q[1] for q in prof) - r0 * .3])); M = tiltM(roll, pitch, yaw); s.p = (s.p * k) @ M.T + np.asarray(c, float); s.M = M; return s
PW = lambda d: {'LeftShoulder': 1 - d, 'LeftArm': d}
# ---------------------------------------------------------------- capes
CP = ([.16, .30, .52, .79, 1.06, 1.30, 1.40, 1.46, 1.485, 1.51], [.300, .282, .260, .238, .204, .172, .156, .134, .118, .092])
class Cape:
    def __init__(c, wid, z1, z0=1.485, wrap=(.10, .045, .025), fold=.012, nf=3.5, seed=0, side=None, lift=0.0, calm=(.40, .55, .22)): Cape.last = c; c.calm = calm; c.wid, c.z1, c.z0, c.wr, c.fold, c.nf, c.seed, c.lift = wid, z1, z0, wrap, fold, nf, seed, lift
    def at(c, X, v, out=0.0):
        """X -1..1 across, v 0..1 down"""
        X, v = np.broadcast_arrays(np.asarray(X, float), np.asarray(v, float)); z1 = c.z1(X) if callable(c.z1) else c.z1; z0 = c.z0 + .030 * np.abs(X) ** 2; z = z0 + (z1 - z0) * v; w = np.interp(v, np.linspace(0, 1, len(c.wid)), c.wid); k = np.interp(v, [0, .3, 1], c.wr); y = np.interp(z, *CP) + c.lift - k * np.abs(X) ** 2.2 + c.fold * (1 - .85 * np.exp(-((X / c.calm[1]) ** 4 + ((v - c.calm[0]) / c.calm[2]) ** 4))) * ss(.02, .5, v) * (.5 + v) * np.cos(X * math.pi * c.nf + c.seed + .8 * np.sin(v * 3 + c.seed)); return np.stack([X * w, y + out, z], -1)
    def make(c, n=13, m=10, hem=.05, side=.07, thick=.010, tags=(0, 1, 2), X=None):
        """tags: the cloth, its border, the lining"""
        X = np.concatenate([[-1], np.linspace(-1 + side, 1 - side, n - 2), [1]]) if side else np.linspace(-1, 1, n); v = np.concatenate([[0], np.linspace(.03, 1 - hem, m - 2) if hem else np.linspace(.03, 1, m - 1), [1] if hem else []]); P = c.at(X[None], v[:, None]); t = np.zeros((len(v) - 1, len(X) - 1)) + tags[0]
        if side: t[:, 0] = t[:, -1] = tags[1]
        if hem: t[-1] = tags[1]
        c.g = X, v, P; return net(P, t, False, thick, tags[2], out=(0, 1, 0))
    def on(c, X, v):
        if not hasattr(c, 'g'): return c.at(X, v)
        return c.mix(c.g[2], X, v)
    def mix(c, P, X, v):
        A, T, _ = c.g; X, v = np.clip(X, -1, .9999), np.clip(v, 0, .9999); i, j = np.clip(np.searchsorted(T, v, 'right') - 1, 0, len(T) - 2), np.clip(np.searchsorted(A, X, 'right') - 1, 0, len(A) - 2); f, g = ((v - T[i]) / (T[i + 1] - T[i]))[:, None], ((X - A[j]) / (A[j + 1] - A[j]))[:, None]; return (P[i, j] * (1 - f) + P[i + 1, j] * f) * (1 - g) + (P[i, j + 1] * (1 - f) + P[i + 1, j + 1] * f) * g
    def put(c, s, X, v, out=.012, k=1.0, spin=0.0):
        """a flat thing (made for -y) laid on the cape's back: X, v its middle; mirrored in nothing: +x of it is the viewer's right"""
        s = fuse(s) if isinstance(s, (list, tuple)) else s; s = at(s, (0, 0, 0), (0, spin, 0), k); s.n if s.n is not None else s.normals(); s = refine(cull(s), .06, .09); zc = c.at(X, v)[2]; hem = lambda q: c.z1(q) if callable(c.z1) else c.z1
        def XV(x, z):
            vv = np.full(len(x), float(v)); XX = np.full(len(x), float(X))
            for _ in range(4): XX = np.clip(X - x / np.interp(vv, np.linspace(0, 1, len(c.wid)), c.wid), -1, 1); a = c.z0 + .030 * XX ** 2; vv = (a - (zc + z)) / (a - hem(XX))
            return XX, vv
        f = lambda x, z: c.on(*XV(x, z)); x, z = s.p[:, 0], s.p[:, 2]; e = .01; P = f(x, z); ex = unit(f(x + e, z) - f(x - e, z)); ez = unit(f(x, z + e) - f(x, z - e)); n_ = unit(np.cross(ez, ex)); n_ = n_ * np.sign(n_[:, 1:2]); N = s.n; s.cv = np.stack(XV(x, z), 1); s.p = P + n_ * (out - s.p[:, 1])[:, None]; s.n = unit(ex * N[:, :1] - n_ * N[:, 1:2] + ez * N[:, 2:]); return s
# ---------------------------------------------------------------- hands and feet
def glove(u, tris=420, fat=.0065, col='leather', cut=.0):
    """the closed fist's own shape (body.fist), a little fatter; the left one"""
    k = B.BIG * (1 if not u.f else .94); w = 1.0 if not u.f else .92; O = u.J['LeftHand']; Q = lambda a, b, c: O + np.array([a, b, c]) * k; e = fat + .003; f = Field(O + V(-.10, -.12, -.12), O + V(.17, .10, .08), .0042)
    for y, l, r in ((-.0385, .97, .0150), (-.0125, 1.06, .0156), (.0125, 1.0, .0150), (.0362, .86, .0134)): f.chain([Q(.074, y * w, .008), Q(.081 + .038 * l, y * w * .98, -.001), Q(.082 + .044 * l, y * w * .96, -.036), Q(.093, y * w * .95, -.060), Q(.076, y * w * .92, -.056)], [r * k * w + e, r * k * 1.08 * w + e, r * k * 1.02 * w + e, r * .94 * k * w + e * .8, r * .80 * k * w + e * .6], .003)
    f.ell(Q(.050, .000, .001), np.array([.050, .045 * w, .0265 * w]) * k + e, .012 * k); f.limb(Q(-.06, 0, 0), Q(.02, 0, .001), .0300 * k * w + e, .0320 * k * w + e, .022 * k); f.ell(Q(.026, -.026, -.010), np.array([.032, .022, .022]) * k * w + e, .014 * k); f.chain([Q(.022, -.036, -.010), Q(.052, -.063 * w, -.022), Q(.086, -.062 * w, -.045), Q(.112, -.042 * w, -.054)], [.0200 * k * w + e, .0180 * k * w + e, .0165 * k * w + e, .0135 * k * w + e], .006 * k); s = f.mesh(int(tris * .66 * LEAN)); s.relax(1, .25); s.normals(); paint_(s, col); q = (s.p - O) / k
    gp = np.zeros(len(q)); [np.maximum(gp, np.exp(-((q[:, 1] - y * w) / .0042) ** 2) * ss(.070, .090, q[:, 0]), out=gp) for y in (-.0255, 0, .0243)]; dye(s, dusky(C(col), 1), gp * .8); return crisp(s, 60)
def boot(u, tris=300, toe=1.0, col='leather', up=.14, more=None, wide=1.0, long=1.0, sole='darkleather', ang=50):
    """the foot of a boot, the left one: large and round-toed, from the ground to `up`"""
    f = u.crop((-.02, -.33, -.02), (.26, .17, up + .03), False); f.d = (f.d - .018).astype(np.float32); f.far = .3; X, Y, Z = f.grid()[1:]; f.d = np.where(np.broadcast_to(X, f.d.shape) < .0, .1, f.d).astype(np.float32); f.ell((.106, -.120 * long, .040), (.070 * toe * wide, .115 * toe * long, .062 * toe), .03); f.ell((.090, .040, .045), (.054 * wide, .062, .070), .03)
    if more: more(f)
    f.halve(2, -.005, 1); f.halve(2, up, -1); s = f.mesh(int(tris * .70 * LEAN)); s.relax(1, .3); paint_(s, col); dye(s, sole, ss(.022, .014, s.p[:, 2])); return crisp(s, ang)
def lerp_(p, q, t): return tuple(a + (b - a) * t for a, b in zip(p, q))
# ================================================================ the usual pieces, in many cuts (all numbers keep to SEAMS.md)
def folds(seed, much=.004, f=(9, 9, 5)): return lambda X, Y, Z: much * (noise(X * f[0] + seed * 3.1, Y * f[1] + 5, Z * f[2] + seed) - .5) * 2
def trunk(u, col='linen', sleeve=.40, tris=900, low=.97, off=.020, seed=0, fold=.003, neck=.088, elbow=0.0, hole=1.115):
    """the cloth or leather under the plate, sleeves with it"""
    off = min(off, .014); fold = min(fold, .002); g = folds(seed, fold); off = .015 if u.f else off; pl = lambda X, Y, Z: ss(.004, -.018, Z - 1.335 - .115 * (np.abs(Y - .015) / np.maximum(np.hypot(X, Y - .015), 1e-6)) ** .8) * ss(1.09, 1.12, Z) * ss(.19, .16, np.abs(X)) if hole else 0      # drawn in under the plate
    o = lambda X, Y, Z: (lerp(off, .011, ss(.18, .30, np.abs(X))) + .0025 * ss(.33, .39, np.abs(X))) - (.008 if u.f else .011) * pl(X, Y, Z) + g(X, Y, Z) * ss(.62, .5, np.abs(X)); low = max(low, .97); s = u.cloth(int(tris * .72 * LEAN), (-sleeve, -.26, low), (sleeve, .26, 1.56), o, lambda X, Y, Z: np.maximum(1.470 - Z, np.hypot(X, Y - .016) - neck), col, hands=False)
    if hole:      # a corner that stays under the plate's edge is tucked in
        x, y, z = s.p.T; r = np.maximum(np.hypot(x, y - .015), 1e-6); q = ss(.0, .010, 1.330 + .115 * (np.abs(y - .015) / r) ** .8 - z) * ss(1.10, 1.12, z) * ss(.19, .165, np.abs(x)) * .009; s.p[:, 0] -= x / r * q; s.p[:, 1] -= (y - .015) / r * q
        t = s.p[s.f]; z = t[..., 2]; co = np.abs(t[..., 1] - .015) / np.maximum(np.hypot(t[..., 0], t[..., 1] - .015), 1e-6); k = ~((z > hole) & (z < 1.312 + (.022 * (t[..., 1] < 0) if u.f else .019 * (t[..., 1] < 0)) + .115 * co ** .8) & (np.abs(t[..., 0]) < .19)).all(1); u_, inv = np.unique(s.f[k], return_inverse=True); m = len(s.p); s.f = inv.reshape(-1, 3); [setattr(s, q, v[u_]) for q, v in list(vars(s).items()) if isinstance(v, np.ndarray) and len(v) == m and q != 'f']
    return s
class _leg:      # the left half of the body alone: where the thighs touch, each has its own skin
    def __init__(o, f): o.f = f
    def at(o, q): return np.maximum(o.f.at(q), -q[:, 0])
def trousers(u, col='linen', tris=640, seed=0, fold=.005, low=.24, fat=0.0):
    """each leg is made for itself and reaches a little past the middle, so that nothing shows between them in a wide stance"""
    g = folds(seed, fold, (12, 12, 9)); sh = lambda z: ss(.655, .715, z) * ss(1.04, .98, z); f = u.crop((-.08, -.29, low - .06), (.35, .29, 1.12), False); X, Y, Z = f.grid()[1:]      # sh: over the linen shorts
    i0 = int(np.abs(np.asarray(X).ravel()).argmin()); own = np.where(X < 0, f.d[i0:i0 + 1] - X, f.d); t = np.broadcast_to(ss(.895, .845, Z), f.d.shape); f.d = (f.d * (1 - t) + own * t).astype(np.float32)      # beneath the crotch only this leg's own thigh: a sliver of the other one hung between them like a rag when he ran
    d = np.maximum(f.d, -X - .06 * t) - (.010 + .006 * ss(.34, .41, Z) * ss(.68, .62, Z) + .006 * ss(.0, -.05, Y) * ss(.76, .82, Z) * ss(.96, .90, Z) + (.007 if fat < .003 else 0) * ss(.0, -.04, Y) * ss(.785, .82, Z) * ss(.925, .88, Z) + .019 * sh(Z) * (1 - .45 * ss(.86, .92, Z) - .40 * ss(.88, .94, Z) * ss(.0, .06, Y)) + (g(X, Y, Z) * (1 - .6 * sh(Z)) + fold * .8 + fat) * ss(.90, .82, Z) * ss(.40, .46, Z)); f.d = np.maximum(d, np.broadcast_to(np.maximum(low - Z, Z - 1.06), d.shape)).astype(np.float32)
    s = f.mesh(int(tris * .46 * LEAN)); s.relax(1, .3); b = B.field(u.sex, False); m = s.p[s.f].mean(1); s = drop_(s, ~((b.at(m) < -.006) & (m[:, 2] > .885) & (m[:, 0] < .01))); s = u.clear(s, lambda q: .007 + .014 * sh(q[:, 2]) * (1 - .45 * ss(.86, .92, q[:, 2])), False, cap=lambda m: np.minimum(np.abs(m[:, 2] - low), np.abs(m[:, 2] - 1.06)) < .012, f=_leg(b)); paint_(s, col)
    if s.n is None: s.normals()
    i = u.cloth(int(290 * LEAN), (-.195, -.25, .725), (.195, .20, .985), lambda X, Y, Z: .0070 + .0060 * ss(.79, .87, Z) + .0120 * ss(.0, -.03, Y) * ss(.03, .06, np.abs(X)) * ss(.77, .82, Z) * ss(.985, .95, Z) + .0075 * ss(.085, .03, np.abs(X)) * ss(.76, .82, Z) * ss(.93, .88, Z), None, col, hands=False, c=.006)      # an inner piece that goes with the skin itself (weights of both sides): astride, the legs' own skins part in the middle
    if i.n is None: i.normals()
    t = fuse([s, mirror(s), i]); t.sd = np.concatenate([np.repeat([1, -1], len(s.p)), np.zeros(len(i.p), int)]); return t
def cuirass(u, off=.034, top=1.452, side=1.335, low=1.055, keel=.0, n=28, rim=.018, lip=.008, back=0.0, waist=0.0, flat=1.0, tags=(0, 1), topb=None, vee=0.0, bk=.0, rows=(.36, .70)):
    """breast and back in one shell. keel: a ridge down the front, back: down the back; vee: how far its lower edge dips in the middle, before and behind; rows: the rings between its rims, 0 to 1: leather over a round chest wants more than plate"""
    topb = topb or top; co = lambda a: abs(math.cos(math.radians(a))); fr = lambda a: math.cos(math.radians(a)) > 0; T = lambda a: side + ((top if fr(a) else topb) - side) * co(a) ** .8; L_ = lambda a: low - vee * co(a) ** 6; r = lambda a: keel * math.exp(-(((a + 180) % 360 - 180) / 13) ** 2) + back * math.exp(-((a % 360 - 180) / 13) ** 2) + bk * (0 if fr(a) else co(a)); O = lambda a, v: off - .009 * abs(math.sin(math.radians(a))) * ss(.4, 1, v) + r(a) * math.sin(math.pi * min(1, .15 + v * .8)) - waist * (1 - v) ** 2
    row = lambda v, e=0.0, tg=tags[0]: ((lambda a, v=v: L_(a) + (T(a) - L_(a)) * v), (lambda a, v=v, e=e: O(a, v) + e), tg); H = 1.44 - low; q = rim / H
    return u.tube('torso', [row(0, -.012, tags[1]), row(0, lip, tags[1]), row(q, lip * .8, tags[1]), row(q, 0), *(row(v) for v in rows), row(1 - q, 0), row(1 - q, lip * .8, tags[1]), row(1, lip, tags[1]), row(1, -.014, tags[1])], n)
def lames(u, z0, z1, n=3, off=.030, step_=.004, seg=22, tags=(0, 1), part='torso', wav=None, lip=.005, edge=.2):
    """overlapping hoops from z0 (below) to z1 (above), each a skin of its own: [(skin, height)]"""
    o = []; h = (z1 - z0) / n
    for i in range(n): a = z0 + h * i; w = (lambda x, a=a, d=0.0: a + wav(x)) if wav else None; f = (lambda d, a=a: (lambda x: a + d + wav(x)) if wav else a + d); e = off + step_ * (n - i - 1) * 0; o.append((u.tube(part, [(f(0), e - .008, tags[1]), (f(0), e + lip, tags[1]), (f(h * edge), e + lip, tags[1]), (f(h * edge), e + lip * .6, tags[0]), (f(h * .6), e + lip * .2, tags[0]), (f(h * 1.15), e - .006, tags[0])], seg), a + h / 2))
    return o
def belt(u, z=1.02, h=.052, off=.036, n=22, tags=(0, 1), rim=0.0, sag=0.0):
    f = lambda d: (lambda a: z + d - sag * max(0, math.cos(math.radians(a)))); e = off; return u.tube('torso', [(f(-h / 2), e - .014, tags[0]), (f(-h / 2), e + .002, tags[1] if rim else tags[0]), *([(f(-h / 2 + rim), e + .006, tags[1]), (f(-h / 2 + rim), e + .003, tags[0]), (f(h / 2 - rim), e + .003, tags[0]), (f(h / 2 - rim), e + .006, tags[1])] if rim else [(f(-h * .25), e + .008, tags[0]), (f(h * .25), e + .008, tags[0])]), (f(h / 2), e + .002, tags[0]), (f(h / 2), e - .014, tags[0])], n)
def skirt(u, z1=.70, z0=1.03, off=.030, flare=.075, n=30, pleat=.012, np_=9, hem=None, tags=(0, 1), rim=.028, seed=0, rows=4, zig=None, slit=None):
    """a kilt of cloth or leather round the hips; hem(angle): how much longer it is there"""
    hem = hem or (lambda a: 0); pl = lambda a, v: pleat * (.35 + v) * math.cos(math.radians(a) * np_ + seed + .4 * math.sin(math.radians(a) * 3)); z = lambda a, v: z0 + (z1 - hem(a) - z0) * v; o = lambda a, v: off + flare * v ** .8 + pl(a, v); V_ = np.linspace(1, 0, rows + 1); q = rim / (z0 - z1); R_ = [((lambda a: z(a, 1)), (lambda a: o(a, 1) - .012), tags[1]), ((lambda a: z(a, 1)), (lambda a: o(a, 1)), tags[1])] + ([((lambda a: z(a, 1 - q)), (lambda a: o(a, 1 - q) + .001), tags[1]), ((lambda a: z(a, 1 - q)), (lambda a: o(a, 1 - q)), tags[0])] if rim else [])
    R_ += [((lambda a, v=v: z(a, v)), (lambda a, v=v: o(a, v)), tags[0]) for v in V_[1:]]; s = u.tube('torso', R_, n); i = u.tube('torso', [((lambda a, v=v: z(a, v) + .001 * v), (lambda a, v=v: o(a, v) - .013), 9) for v in (.34, .68, 1.0)], n); i.f = i.f[:, ::-1]; i.n = None; return [s, i]
def hang_plate(u, s, a, z=1.02, off=.044, flare=.22, spin=0.0, k=1.0, x0=0.0):
    """a tasset, a leaf, a strap, made hanging from its nought down along -z, laid round the hips"""
    return u.wrap(s, 'torso', z, a, (lambda x, zz: off + flare * np.maximum(0, -zz) ** 1.0 * (.55 + .45 * np.minimum(1, -zz * 4))), spin=spin, k=k, back=False)
def tongue(w, l, tip=.35, top=.8, n=4): return path(sym([(0, -l, 1), (w * .30, -l * (1 - tip * .35)), (w * .5, -l * (1 - tip)), (w * .5 * lerp(1, top, .4), -l * .4), (w * .5 * top, 0, 1)]), n)
def thigh(u, a=58, span=150, z0=.60, z1=.77, off=.024, n=9, tags=(0, 1), rim=.016, dip=.03, lip=.006, ridge=0.0):
    """a plate on the front and outside of the thigh (the left)"""
    off += .013      # the cloth lies up to 34 mm out over the thigh: at .022 the plates sank into it
    A = (a - span / 2, a + span / 2); m = lambda x: 1 - ((x - a) / (span / 2)) ** 2; lo = lambda x: z0 - dip * m(x) + dip; hi = lambda x: z1 + dip * m(x) - dip; r = lambda x: ridge * math.exp(-((x - 12) / 12) ** 2); g = lambda f, d: (lambda x: f(x) + d); ro = lambda e: (lambda x: off + e + r(x)); return u.tube('leg', [(lo, ro(lip), tags[1]), (g(lo, rim), ro(lip), tags[1]), (g(lo, rim), ro(0), tags[0]), (.685, ro(.002), tags[0]), (g(hi, -rim), ro(0), tags[0]), (g(hi, -rim), ro(lip), tags[1]), (hi, ro(lip), tags[1])], n, a=A, thick=.012)
def knee(u, r=.062, out=.048, kind='cup', n=12, tags=(0, 1), k=(1, 1), wing=0.0, tip=.0):
    """the knee's plate (left): a shield bowed out over the joint, its wings round the sides"""
    A = (-72 + 10, 72 + 26); m = lambda x: 1 - np.clip(np.abs(x - 12) / 82, 0, 1) ** 2.0; hz = lambda v: r * 1.16 * (.52 + .48 * m(v)); Z = .520; g = lambda t: (lambda a: Z + t * hz(a) + (tip * m(a) ** 8 * abs(t) ** 3 * np.sign(t))); o = lambda t, e=0.0: (lambda a: .021 + e + (out * .92) * m(a) ** .9 * max(0, 1 - abs(t) ** 2.2) ** .75)
    return u.tube('leg', [(g(-1), o(1, .006), tags[1]), (g(-.80), o(.86, .006), tags[1]), (g(-.80), o(.80), tags[0]), (g(-.30), o(.25), tags[0]), (g(.30), o(.25), tags[0]), (g(.80), o(.80), tags[0]), (g(.80), o(.86, .006), tags[1]), (g(1), o(1, .006), tags[1])], 10 if n > 9 else 8, a=A, thick=.012)
KW = {'LeftUpLeg': .5, 'LeftLeg': .5}
def tass(w, l, tip=.32, top=.84, th=.020, rim=.013, ridge=.006, point=False, tags=(0, 1), end=(.78, .42)):
    """a tasset hanging from its nought: a field and a raised rim, light in faces; paint with mat"""
    pr = [(0, top), (.38, lerp(top, 1, .75)), (1 - tip, 1.0), (1 - tip * .42, end[0] if not point else .58), (1, end[1] if not point else .02)]; ri = rim / l; R_ = []
    for t, q in [(0, pr[0][1])] + pr[1:]: R_.append((t, q))
    P = []
    for i, (t, q) in enumerate(R_): h = w / 2 * q; k = max(h - rim, h * .25); y = -ridge * (1 - (2 * t - 1) ** 2); zi = -l * t + (rim * 1.2 if i == len(R_) - 1 else 0); P.append([(-h, 0, -l * t), (-k, -th * .55 + y * .3, zi), (0, -th * .75 + y, zi), (k, -th * .55 + y * .3, zi), (h, 0, -l * t)])
    P.append([(x * w / 2 * pr[-1][1] * .9, 0, -l * (1 + .004)) for x in (-1, -.5, 0, .5, 1)]); P = np.array(P, float); P[-2, [0, 4], 2] += rim * .8; tg = np.full((len(P) - 1, 4), float(tags[0])); tg[:, 0] = tg[:, 3] = tg[-1] = tags[1]; return net(P, tg, False, th * .5, None, out=(0, -1, 0), back=False)
def shaft(u, z0=.10, z1=.395, off=.020, flare=.012, n=14, tags=(0, 1), peak=.0, rim=.022, swell=.006, cuff=None, lip=.008, side_=0.0):
    """a boot's leg, its rim higher in front by `peak`; cuff: a turned-down edge so many metres deep"""
    P = lambda a: peak * max(0, math.cos(math.radians(a))) ** 3 + side_ * max(0, math.cos(math.radians(a - 90))) ** 3; T = lambda d: (lambda a: z1 + d + P(a)); o = off; q = [(z0, o + .004, tags[0]), (.17, o + .002, tags[0]), (.26, o + swell, tags[0])]
    if cuff: q += [(T(-cuff - .012), o + flare * .6, tags[1]), (T(-cuff), o + flare + .018, tags[1]), (T(-.012), o + flare + .024, tags[1]), (T(0), o + flare + .012, tags[1]), (T(-.02), o + .001, tags[1])]
    else: q += [(T(-rim), o + flare * .8, tags[0]), (T(-rim), o + flare * .8 + lip, tags[1]), (T(0), o + flare + lip, tags[1]), (T(0), o + flare - .004, tags[1]), (T(-.03), o + .000, tags[1])]
    return u.tube('leg', q, n)
def cuff(u, x0=.665, x1=.560, off=.020, flare=.030, n=12, tags=(0, 1), rim=.016, lip=.005, bulge=.006, wave=None, wrist=True):
    """a gauntlet's bell (left), narrow at the wrist x0, wide at x1"""
    w = wave or (lambda a: 0); X = lambda x: (lambda a: x - w(a)); q = [(x0 + .012, off - .006, tags[1]), (x0 + .012, off + .006, tags[1]), (x0 - .004, off + .006, tags[1]), (x0 - .004, off + .001, tags[0])] if wrist else [(x0, off - .004, tags[0])]
    return u.tube('arm', q + [(lerp(x0, x1, .45), off + bulge + flare * .28, tags[0]), (X(x1 + rim), off + flare * .85, tags[0]), (X(x1 + rim), off + flare * .85 + lip, tags[1]), (X(x1), off + flare + lip, tags[1]), (X(x1), off + flare - .005, tags[1]), (X(lerp(x0, x1, .55)), off + .001, tags[1])], min(n, 12))
def handplate(u, s, x=.052, z=.034, k=1.0, spin=0, tip=0):
    """something flat (made for -y, its up toward the wrist) laid on the back of the left hand"""
    h = B.BIG * (.94 if u.f else 1); O = u.J['LeftHand'] + V(x, -.001, z) * h; M = np.stack([V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0)], 1); s = fuse([q if q.n is not None else crisp(q, 30) for q in s]) if isinstance(s, (list, tuple)) else s; s.n if s.n is not None else s.normals(); return at(cull(s), O, M @ R(0, spin, 0) @ R(tip, 0, 0), k)
def handback(u, tags=(0, 1), kn=True, out=.0, tris=0):
    """a plate over the back of the hand and one over the knuckles (left)"""
    h = B.BIG * (.94 if u.f else 1); O = u.J['LeftHand']; o = path(sym([(0, -.052, 1), (.030, -.050), (.046, -.020), (.042, .020), (.030, .048, 1)]), 3) * h; o = np.asarray(o)[:, :2]; P = np.array([np.stack([o[:, 0] * k, np.full(len(o), y * h) + 7.0 * (o[:, 0] * k) ** 2, o[:, 1] * k], 1) for k, y in ((1, .002), (.97, -.012), (.80, -.016), (.002, -.019))]); a = net(P, np.repeat(np.array([[tags[1]], [tags[1]], [tags[0]]], float), len(o), 1), True, None, None, V(0, .06, 0)); a = crisp(a, 20); q = [handplate(u, a, .040, .028)]
    if kn: b = box((.092 * h, .030 * h, .028 * h), 0, cuts=(2, 1, 1)); b.p[:, 1] += 6.0 * b.p[:, 0] ** 2; b.p[:, 2] *= 1 + .3 * np.sign(b.p[:, 1]); b = crisp(b, 30); b = tag_(b, tags[1]); b = at(b, O + V(.095, 0, .018) * h, np.stack([V(0, 1, 0), V(-.35, 0, -.94), V(-.94, 0, .35)], 1)); q.append(b)
    return q
def pauldron(u, prof, c=(.040, .0, -.012), roll=32, d=.38, n=16, sq=(1.0, 1.05), k=1.0, **kw):
    """a dome over the left shoulder joint in the hanging pose: gives (skin, its own middle, its axes); weights PW(d)"""
    s = dome(prof, n, u.A + V(*c) * u.k, roll, sq, k=k * u.k, **kw); return s
def on_dome(u, s, r, h, yaw, up, c=(.040, .0, -.012), roll=32, out=0.0, sq=(1, 1.05), k=1.0, spin=0.0, pitch=0, upv=(0, 0, 1), stiff=False):
    """something flat laid on such a dome (radius r, height h), looking to (yaw: 90 outward, 180 behind; up) in the dome's own leaning axes"""
    M = tiltM(roll, pitch); K_ = u.k; c_ = u.A + V(*c) * K_; rr = np.array([r * sq[0], r * sq[1], h]) * k * K_
    if stiff: p, n = egg(c_, rr, yaw, up, out * K_, M); return seat_(fuse(s) if isinstance(s, (list, tuple)) else s, p, n, M @ np.array(upv, float), spin, K_)
    return onto(s, c_, rr, M @ dir_(yaw, up), out * K_, spin, M @ np.array(upv, float), K_, M)
def seat_(s, p, n, up=(0, 0, 1), spin=0.0, k=1.0):
    """stiff: what was made for -y now looks along n, its up as near `up` as may be"""
    n = unit(n); u_ = np.asarray(up, float); e2 = u_ - n * (u_ @ n); e2 = unit(e2) if np.linalg.norm(e2) > 1e-3 else unit(np.cross(n, V(1, 0, 0))); return at(s, p, np.stack([np.cross(-n, e2), -n, e2], 1) @ R(0, spin, 0), k)
def ring_(prof, n=20, c=(0, 0), tagz=0, a=None):
    """a hoop round an upright line: prof [(half width, half depth, z or f(angle), tag)]"""
    n = max(min(n, 9), int(round(n * .8 * LEAN))); A = np.arange(n) / n * 360; P = []; tg = []
    for q in prof: z = np.array([q[2](x) for x in A], float) if callable(q[2]) else np.full(n, float(q[2])); P.append(np.stack([c[0] + np.sin(np.radians(A)) * q[0], c[1] - np.cos(np.radians(A)) * q[1], z], 1)); tg.append(q[3] if len(q) > 3 else tagz)
    P = np.array(P); return net(P, np.repeat(np.array(tg[:-1], float)[:, None], n, 1), True, None, None, np.array([c[0], c[1], P[..., 2].mean()]))
def gorget(u, h=.05, off=.0, tags=(0, 1), n=18, flare=.006):
    """a collar round the neck: low in front for the chin"""
    a, b = (.118, .098) if not u.f else (.092, .084); a, b = a + off, b + off; f = lambda z, dz: (lambda x: z + dz * (1 - max(0, math.cos(math.radians(x))) ** .7 * .75)); return ring_([(a + .012, b + .014, f(1.452, .02), tags[0]), (a - .002, b, f(1.474, h * .5), tags[0]), (a - .008 + flare, b - .004 + flare, f(1.482, h * .82), tags[1]), (a - .004 + flare, b + flare, f(1.484, h), tags[1]), (a - .014 + flare, b - .010 + flare, f(1.484, h), tags[1]), (a - .020, b - .016, f(1.470, h * .4), tags[1])], n, (0, .018))
# ---------------------------------------------------------------- done
import traceback
def deliver(tier, q, sexes='mf', out=None, how=None, only=None):
    """q: a tier's module with a function for every piece (or one, set_)"""
    global LEAN; LEAN = getattr(q, 'FEW', 1.0)
    r = B.hero('m'); bad = 0
    for sx in sexes:
        u = Suit(sx); n = {}
        for p in ['set_'] if hasattr(q, 'set_') else only or PIECES:
            try: getattr(q, p)(u)
            except Exception: print('FAULT', tier, sx, p); print('\n'.join(traceback.format_exc().splitlines()[-7:])); bad = 1
        for p in PIECES:
            if u.L[p]: s, W = u.done(p, **(how or {})); r.add('%s_%s' % (p, sx), s, W); n[p] = len(s.f)
        print('   %s: %s = %d' % (sx, ' '.join('%s %d' % z for z in n.items()), sum(n.values())))
    d = out or OUT; os.makedirs(d, exist_ok=True); r.save(os.path.join(d, 'warrior_%s.glb' % tier)); return bad
