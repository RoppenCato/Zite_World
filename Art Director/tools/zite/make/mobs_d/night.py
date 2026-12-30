"""What the creatures of mobs_d share: smoke, stars, the night sky as paint, robes, two hands on one haft, wings with fingers. By Percy, AD's helper for the night and the coast.
    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from night import *
  wisp(P, r, col, tip, a)            a tongue of smoke or flame along P, its tip shining;   s.t how far along each corner lies
  star(r)  stars_on(skin, n, r)      a four-pointed star; many of them strewn on a skin (.root as with fur_on)
  nebula(s, seed, f)                 a skin painted with the night: deep blue, violet, rose, a breath of teal
  fk(p)                              where every bone stands in a pose as it is now: G (turns), P (places)
  haft(m, p, grip, way, ...)         both hands (or the right alone) brought to a sword whose grip and way are given in the world: whole sword blows out of two keys a moment
  grip2(m, p, d)                     the left hand laid on what the right one holds
  glide(u, (t, v), ...)              keys passed through without a stop (a sword's way);   key() of rig.py stops at each
  robe(m, s, ...)                    weights for a long robe: hips above, thighs below, one cloth between the legs
  Wing(rig, ...)                     a dragon's wing on bones: poses 'spread' 'fold' 'up' 'down', mixed"""
from zw import *; from rig import *
from man import Man
def _t(s, n): m = (len(s.p) - 2) // n; t = np.minimum(np.arange(len(s.p)) // n, m - 1) / max(1, m - 1); t[-2] = 0; t[-1] = 1; return t
def wisp(P, r, col='#4a35a8', tip='#b87bff', a=.30, flat=.6, n=6, seg=8, up=(0, 0, 1), body=.30, foot=.62, start=.25):
    T = np.linspace(0, 1, 13); q = np.where(T < body, foot + (1 - foot) * np.sin(T / body * math.pi / 2), np.cos(np.clip((T - body) / (1 - body), 0, 1) * math.pi / 2) ** .85); q[-1] = .03
    s = pipe(P, r * q, n, seg, col, flat, up, ends=('round', 'tip')); s.t = _t(s, n); dye(s, tip, ss(start, 1, s.t)); s.a = 1 - (1 - a) * ss(start + .1, .95, s.t); return s
def star(r=.05, col='#fff6d8', a=.05, k=4, thin=.26, high=.18):
    A = np.arange(2 * k) / (2 * k) * TAU; q = np.where(np.arange(2 * k) % 2 == 0, r, r * thin); p = np.concatenate([[[0, 0, r * high]], np.stack([np.cos(A) * q, np.sin(A) * q, A * 0], 1)]); f = [(0, 1 + i, 1 + (i + 1) % (2 * k)) for i in range(2 * k)]; s = paint_(Skin(p, f), col); s.a[:] = a; return s
def stars_on(s, n, r=.04, col='#fff6d8', a=.05, where=None, seed=0, k=4, out=.15, vary=.5):
    g = rng(seed)
    if s.n is None: s.normals()
    w = np.ones(len(s.p)) if where is None else np.clip(where(s.p, s.n), 0, None)
    if w.sum() <= 0: raise ValueError('no place for stars')
    j = g.choice(len(s.p), min(n * 6, int((w > 0).sum())), False, w / w.sum()); keep = []
    for i in j:
        if all(np.linalg.norm(s.p[i] - s.p[q]) > r * 2.2 for q in keep): keep.append(i)
        if len(keep) >= n: break
    L = [at(star(r * g.uniform(1 - vary, 1 + vary * .6), col, a, k), s.p[i] + s.n[i] * r * out, aim(s.n[i]) @ R(0, 0, g.uniform(0, 90))) for i in keep]; o = fuse(L); o.root = np.repeat(keep, len(L[0].p)); return o
def nebula(s, seed=0, f=2.0, cols=('#1c1a5e', '#4b2fa8', '#c04fd0', '#2f9fd8'), mask=1.0, a=None, hot=.62):
    p = s.p * f; x, y, z = p.T; w = fbm(x + seed * 3.1, y + 5, z, 2); n = fbm(x + w * 1.7 + seed, y + w * 1.1, z - w, 3); m = fbm(x * .8 - 7 + seed * 2, y + w, z * .8 + 11, 2); m_ = np.broadcast_to(np.asarray(mask, float), (len(s.p),))
    dye(s, cols[0], m_); dye(s, cols[1], ss(.38, .60, n) * m_); dye(s, cols[2], ss(hot - .08, hot + .12, n) * .85 * m_); dye(s, cols[3], ss(.56, .72, m) * .55 * m_)
    if a is not None: s.a = np.minimum(s.a, 1 - m_ * (1 - a) * (.35 + .65 * ss(.4, .7, n)))
    return s
def glide(u, *k):
    t = [q[0] for q in k]; v = [np.asarray(q[1], float) for q in k]
    if u <= t[0]: return v[0]
    if u >= t[-1]: return v[-1]
    i = max(j for j in range(len(t)) if t[j] <= u); d = lambda j: np.zeros_like(v[0]) if j in (0, len(t) - 1) else (v[j + 1] - v[j - 1]) / (t[j + 1] - t[j - 1]); h = t[i + 1] - t[i]; x = (u - t[i]) / h; return (2 * x ** 3 - 3 * x ** 2 + 1) * v[i] + (x ** 3 - 2 * x ** 2 + x) * h * d(i) + (-2 * x ** 3 + 3 * x ** 2) * v[i + 1] + (x ** 3 - x ** 2) * h * d(i + 1)
def fk(p):
    r = p.r; G, P = {}, {}
    for b in r.order: par, h = r.bones[b][0], r.head[b]; m = p.R.get(b, np.eye(3)); t = p.t.get(b, 0); G[b] = m if par is None else G[par] @ m; P[b] = h + t if par is None else P[par] + G[par] @ (h - r.head[par] + t)
    return G, P
_AR, _AL = unit(V(-.340, -.940, 0)), V(0, -1, 0)
def _arm(m, p, x, at_, way, pole, G, P, roll=0.0):
    s = 'Left' if x > 0 else 'Right'; h = m.S * m.big; a0 = _AL if x > 0 else _AR; g0 = V(.092 * x, -.016, -.033) * h; way = unit(way); f = unit(np.asarray(at_, float) - P[s + 'Arm']); e = f - way * (f @ way); e = unit(e) if np.linalg.norm(e) > .05 else unit(np.cross(way, (0, 0, 1))); e = about(way, roll) @ e
    M = frame2(way, e) @ frame2(a0, V(x, 0, 0)).T; p.ik.append(((s + 'Arm', s + 'ForeArm', s + 'Hand'), np.asarray(at_, float) - M @ g0, M, np.asarray(pole, float))); return M
def haft(m, p, grip, way, d=.26, two=True, pole=(-.7, .5, -.8), poleL=(.7, .4, -.8), roll=0.0, space='Spine2'):
    """grip and way in metres of a man of 1.8 (times S), seen from the place between the shoulders, turned with that bone (space=None: with the world); d: how far below the right hand the left one holds"""
    G, P = fk(p); M = G[space] if space else np.eye(3); o = (P['LeftArm'] + P['RightArm']) / 2; g = o + M @ (np.asarray(grip, float) * m.S); w = unit(M @ np.asarray(way, float)); _arm(m, p, -1, g, w, M @ np.asarray(pole, float), G, P, roll)
    if two: _arm(m, p, 1, g - w * d * m.S * m.big, w, M @ np.asarray(poleL, float), G, P)
    return g, w
def reach(m, p, x, at_, palm=(0, 0, -1), fingers=(0, -1, 0), pole=None, space='Spine2'):
    """an open hand brought to a place (as in haft): x 1 left, -1 right; which way palm and fingers look"""
    s = 'Left' if x > 0 else 'Right'; G, P = fk(p); M = G[space] if space else np.eye(3); o = (P['LeftArm'] + P['RightArm']) / 2; w = o + M @ (np.asarray(at_, float) * m.S); F = frame2(M @ np.asarray(fingers, float), M @ np.asarray(palm, float)) @ frame2(V(x, 0, 0), V(0, 0, -1)).T; p.ik.append(((s + 'Arm', s + 'ForeArm', s + 'Hand'), w, F, M @ np.asarray(pole if pole is not None else (.7 * x, .4, -.8), float)))
def grip2(m, p, d=.26, pole=(.7, .4, -.8)):
    G, P = fk(p); h = m.S * m.big; w = G['RightHand'] @ _AR; g = P['RightHand'] + G['RightHand'] @ (V(-.092, -.016, -.033) * h); _arm(m, p, 1, g - w * d * h, w, G['Spine2'] @ np.asarray(pole, float), G, P)
def robe(m, s, top=None, k=(.62, .30), mid=.10, tau=None, keep=('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'LeftShoulder', 'RightShoulder', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm')):
    """above `top` as clothes; below it the hips let go and the thighs lead, the left one to the left, the right one to the right, softly between"""
    S_ = m.S; top = m.J['Hips'][2] if top is None else top; W = m.weigh(s.p, [b for b in keep], tau or .03 * S_); z = s.p[:, 2]; t = ss(top + .02 * S_, top - .30 * S_, z); lo = ss(m.J['LeftLeg'][2] + .16 * S_, m.J['LeftLeg'][2] - .14 * S_, z); l = ss(-mid * S_, mid * S_, s.p[:, 0]); D = np.zeros_like(W); up_, sh = k
    for sd, w in (('Left', l), ('Right', 1 - l)): D[m.ix(sd + 'Leg')] += w * lo * sh; D[m.ix(sd + 'UpLeg')] += w * (up_ + sh * (1 - lo) * .5)
    D[m.ix('Hips')] += 1 - D.sum(0); W = W * (1 - t) + D * t; return m.smooth(s, W, 3)
# ---------------------------------------------------------------- wings
def _fr(d, n): d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)
def _mid(A, B, t): U, _, V_ = np.linalg.svd(A * (1 - t) + B * t); return U @ V_
class Wing:
    """both wings of a dragon on the bone `on`. pts: the left wing's joints as it is modelled, spread flat: S shoulder, E elbow, W wrist, and the fingers' ends F1.. (from the front to the back); each finger may have a middle joint. Bones: wingL (arm), foreL, finL1..n (and tinL1.. their outer halves).
    pose(p, name or {name: share}, flap=deg, sweep=deg, side=0)      way and up of every bone in the space of `on`"""
    def __init__(s, r, on, pts, n=4, rad=.1, two=True):
        s.r, s.on, s.n, s.two = r, on, n, two; s.pts = pts; S0, E, W = (np.asarray(pts[q], float) for q in 'SEW'); s.B = [('wing', on, S0, E), ('fore', 'wing', E, W)]
        for i in range(1, n + 1):
            F = np.asarray(pts['F%d' % i], float); m = np.asarray(pts.get('M%d' % i, lerp(W, F, .5)), float)
            if two: s.B += [('fin%d' % i, 'fore', W, m), ('tin%d' % i, 'fin%d' % i, m, F)]
            else: s.B.append(('fin%d' % i, 'fore', W, F))
        for b, par, a, t in s.B: r.pair(b, par, a, t, rad)
        s.rest = {b: _fr(t - a, (0, 0, 1)) for b, _, a, t in s.B}; s.poses = {}
    def set(s, name, **d):
        """a pose of the left wing: bone=((way), (up of the skin)); a finger that is missing lies between its neighbours or, for tin, along its fin"""
        o = {}
        for b, *_ in s.B:
            if b in d: o[b] = _fr(*d[b])
        f = [i for i in range(1, s.n + 1) if 'fin%d' % i in o]
        for i in range(1, s.n + 1):
            if 'fin%d' % i not in o: a = max([q for q in f if q < i]); c = min([q for q in f if q > i]); o['fin%d' % i] = _mid(o['fin%d' % a], o['fin%d' % c], (i - a) / (c - a))
            if s.two and 'tin%d' % i not in o: o['tin%d' % i] = o['fin%d' % i]
        s.poses[name] = o; return s
    def pose(s, p, name, flap=0, sweep=0, tip=0, only=None, extra=None):
        mix_ = {name: 1.0} if isinstance(name, str) else name
        for x in (1, -1):
            if only and x != only: continue
            Q = 'L' if x > 0 else 'R'; X = np.diag([x, 1, 1]).astype(float); par = {s.on: np.eye(3)}; tot = 0; M = {}
            for nm, k in mix_.items(): 
                for b in s.poses[nm]: M[b] = M.get(b, 0) + s.poses[nm][b] * k
            for b, pr, *_ in s.B:
                U, _, V_ = np.linalg.svd(M[b]); T = U @ V_; q = ry(-flap * (1 if b == 'wing' else 1 + tip * .35 if b == 'fore' else 1 + tip)) @ rz(-sweep) @ T @ s.rest[b].T
                par[b] = X @ q @ X if x < 0 else q; p._put(b + Q, par[pr].T @ par[b])
# ---------------------------------------------------------------- cloth that is torn, books
def hollow(s, k=.45):
    """takes the lids out of a turned ring (turn() shuts what does not end at the middle)"""
    r = np.linalg.norm(s.p[:, :2], axis=1); s.f = s.f[(r[s.f] > k * r.max()).all(1)]; s.n = None; return s
def gown(rows, n=30, folds=9, deep=.10, col='#3b3aa6', lining='#7a3cc0', hem=.0, jag=.0, seed=0, thick=.012, open_=None, turn_=0.0, sub=2):
    """a skirt, a sleeve, a cape: rows [(z, half width x, half depth y, centre x, centre y)] from the top down; folds grow toward the hem (deep: part of the radius); hem: how unevenly long; jag: how deep it is torn (metres);
    open_=(from, to) degrees left open (0 is its left, 90 behind, -90 the front). s.v: 0 top .. 1 hem, s.ang the angle, s.inner the lining"""
    g = rng(seed); A = np.arange(n) / n * TAU if open_ is None else np.radians(np.linspace(open_[1], open_[0] + 360, n)); R_ = np.array(rows, float); m = (len(R_) - 1) * sub + 1; T = np.linspace(0, 1, m); Q = np.stack([np.interp(T, np.linspace(0, 1, len(R_)), R_[:, i]) for i in range(5)], 1)
    low = hem * (noise(np.cos(A) * 1.6 + seed, np.sin(A) * 1.6, 3.3) - .5) * 2 + jag * np.where(np.arange(n) % 2 == 0, g.uniform(.35, 1, n), -g.uniform(.1, .7, n)) * (.4 + 1.2 * noise(np.cos(A) * 2.3 + seed + 9, np.sin(A) * 2.3, 1.1)); net = []
    for t, (z, rx_, ry_, cx, cy) in zip(T, Q): k = 1 + deep * t ** .8 * (np.sin(A * folds + seed + 1.2 * np.sin(A * 2 + seed)) + .35 * np.sin(A * folds * 2.3 + seed * 2)); net.append(np.stack([np.cos(A + turn_) * rx_ * k + cx, np.sin(A + turn_) * ry_ * k + cy, z - low * max(0, (t - .55) / .45) ** 1.5], 1))
    P = np.array(net); c = open_ is None; ou = loft(P, col, (False, False), c); cen = np.stack([Q[:, 3], Q[:, 4]], 1)[:, None]; I = P.copy(); d = I[..., :2] - cen; I[..., :2] -= d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-6) * thick; inn = loft(I, lining, (False, False), c); inn.f = inn.f[:, ::-1]
    if (ou.normals()[:, :2] * (ou.p[:, :2] - np.repeat(cen[:, 0], n, 0))).sum() < 0: ou.f = ou.f[:, ::-1]; ou.n = None; inn.f = inn.f[:, ::-1]
    v = np.repeat(T, n); s = fuse([ou, inn]); s.n = None; s.normals(); s.v = np.tile(v, 2); s.ang = np.tile(np.tile(np.degrees(A), m), 2); s.inner = np.arange(len(s.p)) >= len(ou.p); return s
def book(w=.26, h=.36, col='plum', trim='gold', page='#fff0cf', open_=26, seed=0, ink='#8a4dff', a=.55):
    """an open book lying at the nought, its back down, the pages up (+z), its foot to -y: (left half, right half), each turning about the y axis at x 0"""
    o = []
    for x in (1, -1):
        c = box((w, h, .022), .006, col, at_=(w / 2 + .012, 0, 0)); e = [box((.05, .05, .030), .008, trim, at_=(w - .010, y * (h / 2 - .020), 0)) for y in (1, -1)]; X = np.linspace(0, 1, 6); prof = .050 * (1 - (1 - np.minimum(X * 3.2, 1)) ** 2) * (1 - .35 * X) + .012; net = np.array([[(.006 + w * .93 * u, v * h * .46, z) for v in (-1, 1)] for u, z in zip(X, prof)]); pg = cloth(net, page, .004); sk = fuse([box((w * .90, h * .90, .020), .004, tone(C(page), .9, 1, 0), at_=(w * .47, 0, .018)), pg]); sk.a[:] = a
        for j in range(4): k = box((w * (.62 - .16 * ((j + seed) % 3 == 0)), .016, .004), .001, ink, at_=(w * .46, h * (.26 - .16 * j), .058)); k.p[:, 2] = np.interp(k.p[:, 0] / w, X * .93, prof) + .004; k.n = None; glow(k, ink, .2); e.append(k)
        s = fuse([c, *e, sk]); s = at(s, (0, 0, 0), (0, -open_, 0)); o.append(s if x > 0 else at(mirror(s), (0, 0, 0)))
    return o
# ---------------------------------------------------------------- whole poses in words
_K0 = dict(hip=(0, 0, 0), pel=(0, 0, 0), sp=(0, 0, 0), hd=(0, 0, 0), L=(0, 0, 0, 0, 0), R=(0, 0, 0, 0, 0), cape=0.0, fire=0.0)
def pose(m, p, d, u=0.0, s=0.0, **how):
    """one whole pose, no lent movement in it, lengths in metres of a man of 1.8:
    hip (x, y, z) the hips moved;  pel, sp, hd (pitch, yaw, roll) of hips, back, head;  L, R (x, y, z, pitch, yaw) each foot from where it stands at rest (x toward its left);  grip, way: the sword (haft), `one`: by the right hand alone;
    lh, rh (x, y, z) with lp, rp (palm) and lf, rf (fingers): an open hand (reach);  also: whatever else (u, p, s, d)"""
    d = {**_K0, **d}; S_ = m.S; p.move('Hips', *(np.asarray(d['hip'], float) * S_)); p.rot('Hips', *np.asarray(d['pel'], float)); q = np.asarray(d['sp'], float) / 3; [p.rot(b, *q) for b in ('Spine', 'Spine1', 'Spine2')]; h = np.asarray(d['hd'], float); p.rot('Neck', *(h * .4)); p.rot('Head', *(h * .6))
    for x, sd, k in ((1, 'Left', 'L'), (-1, 'Right', 'R')): a = np.asarray(d[k], float); J = m.J[sd + 'Foot']; y = math.radians(a[4]); p.foot((sd + 'UpLeg', sd + 'Leg', sd + 'Foot'), J + a[:3] * S_ + V(0, 0, 0 if a[3] <= 0 else math.sin(math.radians(a[3])) * .10 * S_), a[3], a[4], 0, V(math.sin(y) + .10 * x, -1, 0)); p.rot(sd + 'ToeBase', -max(0, a[3]) * .8)
    if 'grip' in d: haft(m, p, d['grip'], d['way'], how.get('d', .26), 'lh' not in d and not d.get('one', 0) > .5, d.get('pole', (-.7, .5, -.8)), d.get('poleL', (.7, .4, -.8)), float(d.get('roll', 0.0)))
    for x, k in ((1, 'l'), (-1, 'r')):
        if k + 'h' in d: reach(m, p, x, d[k + 'h'], d.get(k + 'p', (0, 0, -1)), d.get(k + 'f', (.2 * x, -1, 0)), d.get(k + 'e'))
    if how.get('also'): how['also'](u, p, s, d)
def act(m, name, secs, keys, loop=False, stop=(), **how):
    """a movement out of whole poses: keys [(u, {what changes})], passed through without a stop; a foot that goes from one place to another is lifted on its way;  stop: names that rest at each key"""
    K, last = [], {}
    for u, d in keys: last = {**last, **d}; K.append((u, last))
    names_ = set().union(*[k[1].keys() for k in K]); F = {n: [(u, {**_K0, **K[0][1], **d}.get(n)) for u, d in K] for n in names_ if n != 'one'}; F = {n: [(u, v if v is not None else next(x for _, x in L if x is not None)) for u, v in L] for n, L in F.items()}
    def f(u, p):
        d = {}
        for n, L in F.items(): 
            v = key(u, *[(a, np.asarray(b, float)) for a, b in L]) if n in ('L', 'R') + tuple(stop) else glide(u, *L)
            if n in ('L', 'R'):
                v = np.array(v, float)
                for (a, x), (b, y) in zip(L, L[1:]):
                    g = np.linalg.norm(np.asarray(y, float)[:2] - np.asarray(x, float)[:2])
                    if a < u < b and g > .04 and max(x[2], y[2]) < .02: t = (u - a) / (b - a); v[2] += min(.16, g * .28) * math.sin(math.pi * t); v[3] += 24 * math.sin(math.pi * t) * min(1, g * 2) * (1 - t)
            d[n] = v
        one = [q[1].get('one', 0) for q in K if q[0] <= u]; d['one'] = one[-1] if one else 0; pose(m, p, d, u, u * secs, **how)
    m.clip(name, secs, f, loop)
def limb(a, b, prof, n=10, col='steel', sq=(1, 1), up=(0, 0, 1), bump=None):
    """something turned round the line from a to b: prof [(radius, part of the way)]"""
    a, b = np.asarray(a, float), np.asarray(b, float); l = np.linalg.norm(b - a); return at(turn([(r, t * l) for r, t in prof], n, col, sq, bump), a, aim(b - a, up))
def chain_w(m, s, names, zs, axis=2):
    """weights down a chain (a cape): names of bones, zs the heights at which each one takes over"""
    z = s.p[:, axis]; W = np.zeros((len(m.order), len(z))); rest = np.ones(len(z)); dz = abs(zs[0] - zs[-1]) / max(1, len(zs) - 1) * .6
    for n, z0 in reversed(list(zip(names, zs))): t = ss(z0 + dz, z0 - dz, z) if n != names[0] else np.ones(len(z)); W[m.ix(n)] = rest * t; rest = rest * (1 - t)
    return W
def vein(s, pts, w=.03, col='#c06bff', a=.08, seg=10, jag=.35, seed=0, lift=.006, ends=(.15, .0), smooth=False):
    """a crack, a scar, a line of light that runs over a skin: through the places pts (brought onto the skin), w wide in its middle, jagged; .root for its weights"""
    from mathutils.bvhtree import BVHTree
    t = getattr(s, '_tree', None)
    if t is None: t = s._tree = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
    g = rng(seed); P = np.asarray(pts, float); T = np.linspace(0, 1, seg + 1); Q = np.array([spline(P, u) for u in T]) if len(P) > 2 else P[0] + (P[-1] - P[0]) * T[:, None]; l = np.linalg.norm(np.diff(Q, axis=0), axis=1).mean(); D = unit(np.gradient(Q, axis=0)); p, n, root = [], [], []
    for i, q in enumerate(Q):
        loc, no, fi, _ = t.find_nearest(Vector(q)); no = np.array(no); side = unit(np.cross(D[i], no)); loc = np.array(loc)
        if jag and 0 < i < seg: loc, no, fi, _ = t.find_nearest(Vector(loc + side * (l * jag * (1 if i % 2 else -1) * g.uniform(.4, 1)))); loc, no = np.array(loc), np.array(no)
        k = np.interp(T[i], (0, .35, .65, 1), (ends[0], 1, .9, ends[1])) * g.uniform(.75, 1.2); p += [loc + no * lift - side * w * k * .5, loc + no * lift * 1.6, loc + no * lift + side * w * k * .5]; n += [no] * 3; root += [s.f[fi][0]] * 3
    f = []
    for i in range(seg): z = i * 3; f += [(z, z + 1, z + 4), (z, z + 4, z + 3), (z + 1, z + 2, z + 5), (z + 1, z + 5, z + 4)]
    o = paint_(Skin(np.array(p), f), col); e = o.p[o.f[0]]; o.f = o.f if np.cross(e[1] - e[0], e[2] - e[0]) @ n[0] > 0 else o.f[:, ::-1]; o.n = np.array(n); o.a[:] = a; o.root = np.array(root); return o
