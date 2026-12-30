"""What the marsh's creatures share (Percy, AD's helper C): chains posed bone by bone, weights along a chain, legs and arms set by hand on the hero's bones."""
import sys, os
from zw import *
from rig import *; from man import *
S_ = lambda u, a=0.0: math.sin(TAU * (u + a))
def glob(p, b):
    """how a bone is turned in the world, before any foot is set"""
    M = np.eye(3)
    while b is not None: M = p.R.get(b, np.eye(3)) @ M; b = p.r.bones[b][0]
    return M
def place(p, b):
    """where a bone's joint lies in the world, before any foot is set"""
    L = []
    while b is not None: L.append(b); b = p.r.bones[b][0]
    G, P, par = np.eye(3), np.zeros(3), None
    for q in L[::-1]: h = p.r.head[q]; P = P + G @ (h - (p.r.head[par] if par else 0) + p.t.get(q, 0)) if par else h + p.t.get(q, 0); G = G @ p.R.get(q, np.eye(3)); par = q
    return P
def turns(p, names, M):
    """a chain's bones turned so in the WORLD, M a list of 3x3"""
    par = p.r.bones[names[0]][0]; G = glob(p, par) if par else np.eye(3)
    for b, m in zip(names, M): p.R[b] = G.T @ m; G = m
def follow(p, names, C_, side=(1, 0, 0), rest=(1, 0, 0), start=None):
    """a chain laid along the curve C_ (points, dense): each bone's end on the curve. The curve should begin where the chain's first joint is"""
    r = p.r; C_ = np.asarray(C_, float); at_ = place(p, names[0]) if start is None else start; j = 0; M = []; sd = np.asarray(side, float)
    for i, b in enumerate(names):
        a = r.head[b]; t = r.head[names[i + 1]] if i + 1 < len(names) else r.tip[b]; l = np.linalg.norm(t - a); k = j
        while k < len(C_) - 1 and np.linalg.norm(C_[k] - at_) < l: k += 1
        d = C_[k] - at_ if np.linalg.norm(C_[k] - at_) > 1e-4 else C_[-1] - C_[-2]; d = C_[-1] - C_[-2] if k == len(C_) - 1 and np.linalg.norm(C_[k] - at_) < l * .5 else d
        M.append(frame2(d, sd if sd.ndim == 1 else sd[min(i, len(sd) - 1)]) @ frame2(t - a, rest).T); at_ = at_ + unit(d) * l; j = k
    turns(p, names, M); return at_
def curve(P, n=60): return np.array([spline(np.asarray(P, float), t) for t in np.linspace(0, 1, n)])
def chainw(r, names, s, P=None, first=None):
    """weights along a chain by how far along its line a corner lies: neighbours share, smoothly. s: a skin"""
    J = np.array([r.head[b] for b in names] + [r.tip[names[-1]]]); mid = (J[1:] + J[:-1]) / 2; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))]); best = np.full(len(s.p), 9e9); u = np.zeros(len(s.p))
    for i in range(len(names)): d = J[i + 1] - J[i]; t = np.clip(((s.p - J[i]) @ d) / (d @ d), 0, 1); q = np.linalg.norm(s.p - J[i] - t[:, None] * d, axis=1); ok = q < best; best[ok] = q[ok]; u[ok] = L[i] + t[ok] * (L[i + 1] - L[i])
    c = (L[1:] + L[:-1]) / 2; W = np.zeros((len(r.order), len(s.p))); x = np.interp(u, c, np.arange(len(names))); a = np.floor(x).astype(int); f = x - a; f = f * f * (3 - 2 * f); b = np.minimum(a + 1, len(names) - 1); I = np.arange(len(u)); ix = np.array([r.ix(n) for n in names])
    W[ix[a], I] += 1 - f; W[ix[b], I] += f
    if first: k = np.clip(1 - u / max(1e-6, L[1] * .8), 0, 1) * .5; W *= 1 - k; W[r.ix(first)] += k
    return W
def tube(P, r, n=12, seg=30, col='stone', bump=None, ends=('round', 'round'), up=(0, 0, 1), flat=None): return pipe(P, r, n, seg, col, flat, up, 0, ends, bump)
def weed(a, l, w, col='leafdark', tip='leaf2', sway=.3, seed=0, d=(0, 0, -1), up=(0, -1, 0), n=6):
    """a hanging strand of water weed, thick and wavy"""
    g = rng(seed); d = unit(d); s = unit(np.cross(d, up)); P = [np.asarray(a, float) + d * l * t + s * l * .08 * math.sin(t * 7 + seed) * t ** .5 + np.asarray(up, float) * l * .05 * math.sin(t * 5 + seed * 2) for t in np.linspace(0, 1, 6)]
    return lock(P, [w * .5, w, w * 1.1, w * .9, w * .6, w * .08], [w * .22] * 5 + [w * .05], up, col, tip, n, .3, 4)
def arms_(p, side, at_, elbow=(0, 1, -.2), pitch=0, yaw=0, roll=0, M=None):
    """a man's hand brought to a place in the world (metres), the elbow pointing that way; the hand's own turn in the world by pitch yaw roll from the arm held straight out"""
    k = p.foot((side + 'Arm', side + 'ForeArm', side + 'Hand'), at_, pitch, yaw, roll, elbow)
    if M is not None: q = p.ik[-1]; p.ik[-1] = (q[0], q[1], M, q[3])
def legs_(p, side, at_, pitch=0, yaw=0, knee=(0, -1, 0)): p.foot((side + 'UpLeg', side + 'Leg', side + 'Foot'), at_, pitch, yaw, 0, knee)
# ---------------------------------------------------------------- the hero's movements cut, mixed and timed anew
import man as _man
UPPER = ['Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [s + b for s in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand')]
_IX = {n: i for i, n in enumerate(_man._LN)}
def at_time(m, src, t, loop=False, mirror=False):
    """the hero's pose at a moment of his movement: (how each bone is turned in the world, his hips)"""
    q, h = m._src(src, mirror); n = len(q); x = t * 30; x = x % n if loop else min(max(x, 0), n - 1); i = int(x); w = x - i; j = (i + 1) % n if loop else min(i + 1, n - 1); return _orth(q[i] * (1 - w) + q[j] * w), h[i] * (1 - w) + h[j] * w
def _orth(D): U, _, V_ = np.linalg.svd(D); return U @ V_
orth = _orth
def blend(A, B, k): return (A[0].copy(), A[1].copy()) if k <= 0 else B if k >= 1 else (_orth(A[0] * (1 - k) + B[0] * k), A[1] * (1 - k) + B[1] * k)
def above(A, B, bones=UPPER, k=1.0):
    """A's hips and legs, B's trunk and arms (turned as they are in the world)"""
    D = A[0].copy()
    for n in bones: i = _IX[n]; D[i] = _orth(D[i] * (1 - k) + B[0][i] * k)
    return D, A[1]
def carry(p, m, side, src='ready', t=0.0, k=1.0):
    """an arm held as in another movement (against the breast), whatever the rest does"""
    D, _ = at_time(m, src, t); P_ = _man.PAR
    for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand'): n = side + b; L = D[_IX[P_[n]]].T @ D[_IX[n]]; p.R[n] = L if k >= 1 else _orth(p.R[n] * (1 - k) + L * k)
def strike(m, name, src, lands, hit, secs, end=None, mirror=False, **kw):
    """a blow of the hero's timed anew: it lands at `lands` s in the source, at the part `hit` of the new clip, which is `secs` long"""
    q, h = m._src(src); n = (len(q) - 1) / 30; end = end or n; nat = {**m.nature, **kw}
    def f(u, p): t = np.interp(u, [0, hit * .62, hit, 1], [0, lands * .55, lands, end]); D, h_ = at_time(m, src, t, False, mirror); m.lay(p, D, h_, u=u, s=u * secs, **nat)
    m.clip(name, secs, f, False); print('    %s lands at %.2f s' % (name, hit * secs))
def compose(m, name, secs, f, loop=False, **kw):
    """a clip of poses of one's own: f(u, s) gives (D, h) or (D, h, more settings)"""
    nat = {**m.nature, **kw}
    def g(u, p): r = f(u, u * secs); m.lay(p, r[0], r[1], u=u, s=u * secs, **{**nat, **(r[2] if len(r) > 2 else {})})
    m.clip(name, secs, g, loop)
def over(p, names, z=.05, n=2):
    """a tail kept off the ground: each joint that would go under is lifted, by turning the bone before it"""
    r = p.r
    for _ in range(n):
        for i, b in enumerate(names):
            a = place(p, b); G = glob(p, b); t = a + G @ (r.tip[b] - r.head[b]); lim = z + r.rad[b] * .6
            if t[2] < lim: l = np.linalg.norm(t - a); s1 = np.clip((lim - a[2]) / l, -1, .9); d = t - a; hz = math.hypot(d[0], d[1]); d2 = V(d[0] / max(hz, 1e-6) * math.sqrt(1 - s1 * s1), d[1] / max(hz, 1e-6) * math.sqrt(1 - s1 * s1), s1); M = least(d, d2); par = r.bones[b][0]; p.R[b] = glob(p, par).T @ M @ G
_HELD = {'Left': V(0, -1, 0), 'Right': unit(V(-.340, -.940, 0))}      # where a held pole points when the arms stand straight out
def point(p, side, to, k=1.0):
    """the hand turned until what it holds points `to` (in the world), or k of the way"""
    b = side + 'Hand'; G = glob(p, b); par = p.r.bones[b][0]; M = least(G @ _HELD[side], to); M = _man._part(M, k) if k < 1 else M; p.R[b] = glob(p, par).T @ M @ G
def grip(p, side, at_, to, palm=(0, 0, -1), elbow=(0, 1, -.3), names=None):
    """a hand brought to a place holding its pole along `to`, the palm looking `palm`"""
    M = frame2(unit(to), np.asarray(palm, float)) @ frame2(_HELD[side], (0, 0, -1)).T; p.foot(names or (side + 'Arm', side + 'ForeArm', side + 'Hand'), at_, 0, 0, 0, elbow); q = p.ik[-1]; p.ik[-1] = (q[0], q[1], M, q[3])
def reach(p, side, at_, fingers, palm=(0, 0, -1), elbow=(0, 1, -.3), names=None):
    """a hand brought to a place, its fingers pointing and its palm looking so"""
    x = 1 if side == 'Left' else -1; M = frame2(unit(fingers), np.asarray(palm, float)) @ frame2(V(x, 0, 0), (0, 0, -1)).T; p.foot(names or (side + 'Arm', side + 'ForeArm', side + 'Hand'), at_, 0, 0, 0, elbow); q = p.ik[-1]; p.ik[-1] = (q[0], q[1], M, q[3])
def lie(p, names, to, k=1.0, fan=0.0):
    """a tail or neck laid down along `to`, each bone turned k of the way; fan: each one so many degrees further round"""
    for i, b in enumerate(names): G = glob(p, b); d = G @ (p.r.tip[b] - p.r.head[b]); M = least(d, rz(fan * i) @ np.asarray(to, float)); M = _man._part(M, k) if k < 1 else M; p.R[b] = glob(p, p.r.bones[b][0]).T @ M @ G
# ---------------------------------------------------------------- bones without flesh
BONE = '#f4e2b4'
def longbone(a, b, r, col=BONE, tris=130, knob=1.55):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); s = unit(np.cross(d, (.2, 1, .3))); L = np.linalg.norm(b - a); f = Field(np.minimum(a, b) - r * 2.6, np.maximum(a, b) + r * 2.6, r * .52); f.chain([a, lerp(a, b, .5) + s * L * .025, b], [r * .95, r * .72, r * .9], r * .5)
    for e, k in ((a, 1), (b, -1)):
        for q in (1, -1): f.ell(e + s * q * r * .75 + d * k * r * .1, (r * knob * .82,) * 3, r * .5)
    return blob(f, tris, col)
def ribs(m, c, w, d, h, n=5, r=.016, col=BONE, broken=(), back=.0, bones=('Spine1', 'Spine2'), lean=.25, tris_n=6):
    """a cage of ribs about c (its middle), half as wide as w, half as deep as d, h high; [(skin, bone)]; broken: (row, side) that end early"""
    o = []
    for i in range(n):
        t = i / (n - 1); z = c[2] + h * (.5 - t); k = math.sin(math.pi * (.30 + .52 * t)) ** .8
        for x in (1, -1):
            A = np.linspace(80, -72 if i < n - 1 else -20, 7); A = A[:4] if (i, x) in broken else A; P = [V(x * w * k * math.cos(math.radians(a)), c[1] + d * k * -math.sin(math.radians(a)) * -1, z - h * lean * (80 - a) / 152) for a in A]; o.append((pipe(P, [r * 1.1, r * 1.25, r * 1.1, r * .9], tris_n, 9, col), bones[1] if t < .55 else bones[0]))
    P = [V(0, c[1] - d * .92, c[2] + h * (.5 - lean * .9)), V(0, c[1] - d * 1.0, c[2] + h * (.12 - lean)), V(0, c[1] - d * .9, c[2] - h * (.18 + lean * .8))]; o.append((pipe(P, [r * 1.8, r * 1.5, r * .9], 6, 5, col, .6, (0, -1, 0)), bones[1])); return o
def backbone(m, r=.030, col=BONE, top='Head', n=9, y=.03, bulge=0.0):
    """vertebrae from hips to skull: [(skin, bone)]"""
    J = m.J; C_ = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head']; P = np.array([J[b] for b in C_]) + V(0, y * m.S, 0); P[3] = P[3] + V(0, bulge, 0); P[2] = P[2] + V(0, bulge * .6, 0); o = []
    for i in range(n): t = (i + .3) / n; x = np.interp(t, [0, 1], [0, 4.9]); a = int(x); q = lerp(P[a], P[min(a + 1, 5)], x - a); k = 1.15 - .45 * t; o.append((fuse([ball(q, (r * k, r * k * .95, r * .62), col, 7, 5), horn([q + V(0, r * .5, 0), q + V(0, r * 1.7 * k, -r * .5)], r * .45, 4, col, 2)]), C_[a]))
    return o
def setw(p, b, pos, M=None):
    """a bone put at a place in the world, turned so"""
    par = p.r.bones[b][0]; G = glob(p, par); P = place(p, par); p.t[b] = G.T @ (np.asarray(pos, float) - P) - (p.r.head[b] - p.r.head[par])
    if M is not None: p.R[b] = G.T @ M
def skirtw(m, s, top, long=.36, much=.8, side=.06):
    """cloth that hangs from the hips and goes with the thighs"""
    z = ss(.03, long, top - s.p[:, 2]) * much; k = ss(-side, side, s.p[:, 0]); return m.share(s, {'Hips': 1 - z, 'LeftUpLeg': z * k, 'RightUpLeg': z * (1 - k)})
def tilt(p, b, M):
    """a bone (and what hangs on it) turned by M about the WORLD's axes"""
    p.R[b] = glob(p, p.r.bones[b][0]).T @ M @ glob(p, b)
def whole(r):
    """before saving: a bone that moves in any clip gets a track in all of them, a hair (.06 degrees, .2 mm) off its rest. Godot throws away tracks that lie at rest, and the bone would stay where the clip before left it: a mouth open, a hat in the air"""
    E, h = np.eye(3), ry(.06)
    for i, b in enumerate(r.order):
        turned = any(np.abs(Q[:, i] - E).max() > 2e-5 for Q, _ in r.clips.values()); moved = any(np.abs(T[:, i]).max() > 2e-5 for _, T in r.clips.values())
        for Q, T in r.clips.values():
            if turned and np.abs(Q[:, i] - E).max() <= 1e-3: Q[:, i] = h
            if moved and np.abs(T[:, i]).max() <= 1e-4: T[:, i, 2] = 2e-4
# ---- finished movements timed anew. The game lands every blow at .45 of its clip; `cast` goes round until it is let go, `cast_go` lets go
def _mo(C, x):
    """the pose at the frame x (it may lie between two)"""
    Q, T = C; x = float(np.clip(x, 0, len(Q) - 1)); i = min(int(x), len(Q) - 2); w = x - i; return _orth(Q[i] * (1 - w) + Q[i + 1] * w), T[i] * (1 - w) + T[i + 1] * w
def _mix(A, B, k): return (_orth(A[0] * (1 - k) + B[0] * k), A[1] * (1 - k) + B[1] * k)
def retime(r, name, pts, secs, to=None, soft=0):
    """pts: (part of the new clip, part of the old), straight between; the same new part twice is a cut, gone over in `soft` frames. to: another name, the old clip stays"""
    C = r.clips[name]; m = len(C[0]) - 1; n = max(2, int(round(secs * 30))); X = np.arange(n + 1) / n; a, b = np.array(pts, float).T; cut = [i for i in range(len(a) - 1) if a[i + 1] - a[i] < 1e-9]; out = []
    for x in X:
        i = int(np.clip(np.searchsorted(a, x, 'right') - 1, 0, len(a) - 2)); d = a[i + 1] - a[i]; y = b[i] + (b[i + 1] - b[i]) * (x - a[i]) / d if d > 1e-9 else b[i + 1]; P = _mo(C, y * m)
        for c in cut:
            q = (x - a[c]) * n / max(soft, 1)
            if soft and 0 <= q < 1: g = (b[c] - b[c - 1]) / (a[c] - a[c - 1]); P = _mix(_mo(C, (b[c] + g * (x - a[c])) * m), P, float(ss(0, 1, q)))
        out.append(P)
    r.clips[to or name] = (np.stack([o[0] for o in out]), np.stack([o[1] for o in out])); return r
def at45(r, name, was, secs=None, to=None):
    """the blow that fell at the part `was` of its clip falls at .45: the way there keeps its pace, what comes after is stretched (or, when it fell early, the way there is)"""
    T_ = (len(r.clips[name][0]) - 1) / 30; secs = secs or max(was * T_ / .45, (1 - was) * T_ / .55); retime(r, name, [(0, 0), (.45, was), (1, 1)], secs, to); print('    %s lands at %.2f of %.2f s' % (to or name, .45 * secs, secs))
def around(r, name, a, b, secs, to, join=.25):
    """the piece a to b of a clip made to go round: over its last quarter it passes into what came before a"""
    C = r.clips[name]; m = len(C[0]) - 1; n = max(2, int(round(secs * 30))); L = b - a; out = []
    for i in range(n): x = i / n; P = _mo(C, (a + L * x) * m); k = float(ss(1 - join, 1, x)); out.append(_mix(P, _mo(C, (a + L * (x - 1)) * m), k) if k > 0 else P)
    r.clips[to] = (np.stack([o[0] for o in out]), np.stack([o[1] for o in out])); print('    %s goes round in %.2f s' % (to, n / 30))
def sway(f, at_, by, k=1.0, bones=('Spine1', 'Spine2', 'Head')):
    """a moment of a movement held and alive: for casts that go round"""
    def g(u, p, s): p.rot(bones[0], 2.5 * k * S_(u * 2), 5 * k * S_(u), 4 * k * S_(u, .25)); p.rot(bones[1], 2 * k * S_(u * 2, .1), 0, 3 * k * S_(u, .3)); p.rot(bones[2], 3 * k * S_(u * 2, .2), 0, -5 * k * S_(u, .3)); f(at_ + by * S_(u, .1), p, s)
    return g
