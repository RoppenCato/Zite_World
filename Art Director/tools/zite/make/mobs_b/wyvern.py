"""Dragons on two legs: the wings are their arms. What young_wyvern and vyrathax share.
    b = Wyvern(J, tail, leg, wing, nf)     J: hips spine chest neck1 neck2 neck3 head (places); tail: its joints and its end; leg: th sh ft to tip of the left one; wing: S E W F1.. (M1..) of the left one, spread flat
    b.sheets(paint) b.ribs(...) the wings' skin and bones;  b.feet(p, {'L': (x, y, z, pitch)}) where the balls of the feet are, from where they stand;  b.wings(p, pose or {pose: share}, flap=, sweep=, tip=)
    The wings on bones (Wing) and the net of their skin are taken from mobs_d (night.py, dragon.py) and cut to two legs."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from many import where, reach_to; from aid import *
from mathutils.bvhtree import BVHTree
S_ = lambda u, a=0: math.sin(TAU * (u + a))
def _fr(d, n): d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)
def _mid(A, B, t): U, _, V_ = np.linalg.svd(A * (1 - t) + B * t); return U @ V_
class Wing:
    def __init__(s, r, on, pts, n=4, rad=.1):
        s.r, s.on, s.n = r, on, n; s.pts = {k: np.asarray(v, float) for k, v in pts.items()}; q = s.pts; s.B = [('wing', on, q['S'], q['E']), ('fore', 'wing', q['E'], q['W'])]
        for i in range(1, n + 1): F_ = q['F%d' % i]; m = q.setdefault('M%d' % i, lerp(q['W'], F_, .5)); s.B += [('fin%d' % i, 'fore', q['W'], m), ('tin%d' % i, 'fin%d' % i, m, F_)]
        for b, par, a, t in s.B: r.pair(b, par, a, t, rad)
        s.rest = {b: _fr(t - a, (0, 0, 1)) for b, _, a, t in s.B}; s.poses = {}
    def set(s, name, **d):
        """a pose of the left wing: bone=((way), (up of the skin)); a finger that is missing lies between its neighbours; an outer half goes on as the inner"""
        o = {b: _fr(*d[b]) for b, *_ in s.B if b in d}; f = [i for i in range(1, s.n + 1) if 'fin%d' % i in o]
        for i in range(1, s.n + 1):
            if 'fin%d' % i not in o: a = max(q for q in f if q < i); c = min(q for q in f if q > i); o['fin%d' % i] = _mid(o['fin%d' % a], o['fin%d' % c], (i - a) / (c - a))
            if 'tin%d' % i not in o: o['tin%d' % i] = o['fin%d' % i]
        s.poses[name] = o; return s
    def pose(s, p, name, flap=0, sweep=0, tip=0, only=None):
        mix_ = {name: 1.0} if isinstance(name, str) else name
        for x in (1, -1):
            if only and x != only: continue
            Q = 'L' if x > 0 else 'R'; X = np.diag([x, 1, 1]).astype(float); par = {s.on: np.eye(3)}; M = {}
            for nm, k in mix_.items():
                for b in s.poses[nm]: M[b] = M.get(b, 0) + s.poses[nm][b] * k
            for b, pr, *_ in s.B: U, _, V_ = np.linalg.svd(M[b]); q = ry(-flap * (1 if b == 'wing' else 1 + tip * .35 if b == 'fore' else 1 + tip)) @ rz(-sweep) @ (U @ V_) @ s.rest[b].T; par[b] = X @ q @ X if x < 0 else q; p.R[b + Q] = par[pr].T @ par[b]
class Wyvern(Rig):
    def __init__(b, J, tail, leg, wing, nf=3, r=.12, k=1.0):
        """k: its size against the young one, for all that is said in metres in the movements"""
        J = {n: np.asarray(v, float) for n, v in J.items()}; b.J, b.k, b.nf = J, k, nf; T = [np.asarray(t, float) for t in tail]; b.nt = len(T) - 1; N = ['hips', 'spine', 'chest', 'neck1', 'neck2', 'neck3', 'head']; B = {'root': (None, (0, 0, 0))}
        for i, n in enumerate(N): B[n] = (N[i - 1] if i else 'root', J[n], J[N[i + 1]] if i < 6 else J['head'] + V(0, -.3 * k, 0), r * (1.5 if i < 3 else .8))
        super().__init__(B); b.T = T
        for i in range(b.nt): b.bone('tail%d' % (i + 1), 'hips' if i == 0 else 'tail%d' % i, T[i], T[i + 1], r * (1 - .75 * i / b.nt))
        L = [np.asarray(q, float) for q in leg]; b.L = L
        for n, par, i in (('th', 'hips', 0), ('sh', 'th', 1), ('ft', 'sh', 2), ('to', 'ft', 3)): b.pair(n, par, L[i], L[i + 1], r * (1.0, .5, .38, .42)[i])
        b.w = Wing(b, 'chest', wing, nf, r * .3); b.wb = [n + s for s in 'LR' for n, *_ in b.w.B]
    def limb_(b, W):
        """weights of a thing of the left side for its twin on the right"""
        X = np.zeros_like(W)
        for i, n in enumerate(b.order): X[b.ix(n[:-1] + 'R') if n.endswith('L') and n[:-1] + 'R' in b.bones else i] += W[i]
        return X
    def both_(b, parts, s, W): W = b.share(s, W) if isinstance(W, dict) else b.solid(s, W) if isinstance(W, str) else W; parts += [(s, W), (mirror(s), b.limb_(W))]
    # ------------------------------------------------ the wings
    def fpt(b, i, t): q = b.w.pts; W, M, F_ = q['W'], q['M%d' % i], q['F%d' % i]; return lerp(W, M, t * 2) if t < .5 else lerp(M, F_, t * 2 - 1)
    def _fw(b, i, t): k = float(ss(.40, .60, t)); return {'fin%dL' % i: 1 - k, 'tin%dL' % i: k}
    def sheets(b, bk, size, nu=6, nv=4, scallop=.16, sag=.035, paint=None, tear=None, col='teal'):
        """the skin of both wings: bk where it grows from the body behind; size: about the length of the arm; paint(s): s.u 0 at the wrist .. 1 at the hem, s.v across, s.rib how near a finger, s.pan which panel (nf the one by the body, 0 the one before the elbow)"""
        O = []; n = b.nf; P = b.w.pts
        def sheet(net, wts, pan):
            net = np.array(net); m, k = net.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing='ij'); a = (i * k + j).ravel(); s = Skin(net.reshape(-1, 3), np.concatenate([np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)])); s = paint_(s, col)
            if s.normals()[:, 2].mean() < 0: s.f = s.f[:, ::-1]; s.n = None; s.normals()
            U, V_ = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, k), indexing='ij'); s.u, s.v = U.ravel(), V_.ravel(); s.rib = np.abs(s.v - .5) * 2; s.pan = pan; W = np.zeros((len(b.order), len(s.p)))
            for q, d in enumerate(wts):
                for nm, w in d.items(): W[b.ix(nm), q] += w
            if paint: paint(s)
            W = W / W.sum(0); O.append((s, W)); O.append((mirror(s), b.limb_(W)))
        def mixd(*ds):
            o = {}
            for d, w in ds:
                for k_, x in d.items(): o[k_] = o.get(k_, 0) + x * w
            return o
        for i in range(1, n):
            net, wt = [], []
            for u in np.linspace(.04, 1, nu):
                r = []
                for v in np.linspace(0, 1, nv + 1): sc = 1 - scallop * math.sin(math.pi * v) * u ** 1.5 - (tear(i, v) * u ** 2 if tear else 0); q = lerp(b.fpt(i, u * sc), b.fpt(i + 1, u * sc), v); r.append(q - V(0, 0, sag * size * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * .8 + .1)))); wt.append(mixd((b._fw(i, u), 1 - v), (b._fw(i + 1, u), v)))
                net.append(r)
            sheet(net, wt, i)
        S0, E, W = P['S'], P['E'], P['W']; net, wt = [], []; nv2 = nv * 2 + 1
        for u in np.linspace(0, 1, nu):
            r = []
            for v in np.linspace(0, 1, nv2 + 1):
                arm = lerp(S0, E, v * 2) if v < .5 else lerp(E, W, v * 2 - 1); trail = lerp(bk, b.fpt(n, 1), v); sc = 1 - scallop * 1.25 * math.sin(math.pi * v) * u ** 1.5 - (tear(n, v) * u ** 2 if tear else 0); uu = u * sc; q = lerp(arm, trail, uu) + v * (b.fpt(n, uu) - lerp(W, b.fpt(n, 1), uu)); r.append(q - V(0, 0, sag * 1.4 * size * math.sin(math.pi * v) * math.sin(math.pi * min(1, u * .8 + .1)))); k = float(ss(.40, .60, v)); e = float(ss(0, .55, uu)); body = (1 - v) ** 1.25 * e; fin = v * e; arm_ = max(0, 1 - body - fin)
                wt.append(mixd(({'wingL': 1 - k, 'foreL': k}, arm_), ({'chest' if u < .4 else 'spine': 1}, body * .6 + 1e-6), ({'hips': 1}, body * .4 * u), (b._fw(n, uu), fin)))
            net.append(r)
        sheet(net, wt, n); net, wt = [], []
        for v in np.linspace(0, 1, 5):
            a = lerp(S0 + V(0, -.05, .02) * size, W, v); c = lerp(S0, E, v * 2) if v < .5 else lerp(E, W, v * 2 - 1); r = [lerp(c, a + V(0, .05, -.01) * size * math.sin(math.pi * v), u) for u in (0, .5, 1)]; k = float(ss(.35, .65, v)); wt += [{'wingL': 1 - k, 'foreL': k}] * 3; net.append(r)
        sheet(net, wt, 0); return O
    def ribs(b, col, r=.05, tip=None, n=7, claw='bone', claws=1, seg=9):
        """arm, fingers, the thumb's claws, both sides; r: a finger's thickness at the wrist"""
        P = b.w.pts; O = []; d = unit(P['W'] - P['E']); arm = pipe([lerp(P['S'], P['E'], -.12), lerp(P['S'], P['E'], .45) + V(0, 0, r * .4), P['E']], [r * 2.9, r * 2.6, r * 1.7], n + 2, 5, col); b.both_(O, arm, 'wingL'); b.both_(O, pipe([P['E'], lerp(P['E'], P['W'], .35), P['W']], [r * 1.75, r * 1.9, r * 1.25], n + 1, 5, col), 'foreL'); b.both_(O, ball(P['E'], r * 1.95, col, 8, 6), {'wingL': .5, 'foreL': .5}); b.both_(O, ball(P['W'], r * 1.6, col, 8, 6), 'foreL')
        for i in range(1, b.nf + 1):
            T = np.linspace(0, 1.03, 8); e = b.fpt(i, 1) - b.fpt(i, .9); f = pipe([b.fpt(i, min(t, 1)) + e * max(0, t - 1) * 10 for t in T], [r * q for q in (1.0, .88, .78, .72, .66, .5, .36, .16)], n, seg, col, ends=('round', 'tip')); q = P['F%d' % i] - P['W']; t = np.clip(((f.p - P['W']) @ q) / (q @ q), 0, 1)
            if tip: dye(f, tip, ss(.35, 1, t))
            k = ss(.42, .58, t); b.both_(O, f, {'fin%dL' % i: 1 - k, 'tin%dL' % i: k})
        for j in range(claws): c = P['W'] - d * r * 1.2 * j; o = unit(V(.3 - .5 * j, -1, .25)); b.both_(O, horn([c, c + o * r * 2.6 + V(0, 0, r * .8), c + o * r * 5.0 - V(0, 0, r * 1.2)], r * 1.15, 7, claw, 6), 'foreL')
        return O
    def poses(b, **more):
        s = b.w; F_ = lambda q: {'fin%d' % s.n: q}; s.set('spread', **{q: (s.rest[q][:, 0], s.rest[q][:, 1]) for q in s.rest})
        s.set('fold', wing=((.26, .70, .46), (1, -.25, .1)), fore=((.10, -.82, .42), (1, .10, .1)), fin1=((.10, .94, -.26), (1, -.1, .1)), **F_(((.02, .82, -.55), (1, 0, .05))))
        s.set('half', wing=((.70, .30, .66), (-.50, -.30, .80)), fore=((.62, -.36, .72), (-.55, -.25, .80)), fin1=((.70, .50, .42), (-.50, -.10, .85)), **F_(((.10, .92, -.30), (-.1, .30, .95))))
        s.set('mantle', wing=((.72, .20, .68), (-.55, -.62, .60)), fore=((.70, .10, .82), (-.55, -.72, .55)), fin1=((.72, .30, .72), (-.45, -.80, .40)), **F_(((.22, .60, -.80), (.30, -.80, .55))))
        s.set('down', wing=((.86, .10, -.34), (.38, .05, .92)), fore=((.88, -.28, -.40), (.42, .0, .90)), fin1=((.90, .10, -.52), (.50, .05, .85)), **F_(((.12, .90, -.36), (.05, .35, .92))))
        s.set('tuck', wing=((.62, .30, .52), (-.4, .1, .9)), fore=((.70, -.50, .22), (-.2, .1, 1)), fin1=((.55, .84, -.05), (0, .1, 1)), **F_(((-.10, .98, -.2), (.1, .1, 1))))
        for n, d in more.items(): s.set(n, **d)
    # ------------------------------------------------ how it is moved
    def wings(b, p, name, **k): b.w.pose(p, {q: v for q, v in name.items() if v > 1e-4} if isinstance(name, dict) else name, **k)
    def feet(b, p, at_=None, flat=1.0):
        for s in 'LR': x, y, z, pi = {**{'L': (0, 0, 0, 0), 'R': (0, 0, 0, 0)}, **(at_ or {})}[s]; ball_, ank = b.head['to' + s], b.head['ft' + s]; p.foot(('th' + s, 'sh' + s, 'ft' + s), ball_ + V(x, y, z) + rx(pi) @ (ank - ball_), pi); p.rot('to' + s, -pi * flat if pi > 0 else 0)
    def necks(b, p, a1=0, a2=0, a3=0, hd=0, yaw=0, roll=0): p.rot('neck1', a1, yaw * .25); p.rot('neck2', a2, yaw * .25); p.rot('neck3', a3, yaw * .2); p.rot('head', hd, yaw * .3, roll)
    def tails(b, p, u, yaw=8, up=0, lag=.10, side=0, pitch=0):
        """up: raised, degrees over the whole of it"""
        for i in range(b.nt): p.rot('tail%d' % (i + 1), -up / b.nt * (1.5 if i < 2 else .8) + pitch * S_(u, -.12 * i), side / b.nt + yaw * (.5 + .7 * i / b.nt) * S_(u, -lag * i))
    def gait(b, name, secs, stride, duty, lift, bob, also, heel=30, toe=-15, wide=0.0):
        def f(u, p):
            F_ = {}
            for s, ph in (('L', 0), ('R', .5)): fw, up_, pi = step(u, ph, stride, lift, duty, heel, toe); F_[s] = (-wide if s == 'L' else wide, -fw, up_, pi)
            p.move('hips', 0, 0, bob * math.cos(2 * TAU * (u - duty * .5)) * -1); also(u, p, u * secs); b.feet(p, F_)
        b.clip(name, secs, f)
