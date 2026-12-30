"""What the three mounts share. import sys, os; sys.path.insert(0, folder); from tack import *      (brings zw, rig, four)
    b = Steed(shift=.14, joints={'fUp': (head, tip, r), 'neck1': ...}, h=.., long=.., ...)      a Four with its own joints (legs named without a side: both sides), all moved `shift` back so that the saddle lies .16 behind the nought (the game's BACK)
    b.legs(p, {'fL': dict(x=, y=, z=, q=, r=)})     hooves or paws by their TIP: y back, z up, q the cannon bone folded, r the hoof's own pitch in the world (it rolls over its tip). Call it LAST in a pose: it looks where the shoulder has gone, leans the cannon with the leg, slides the shoulder
    b.go('run', frames, speed, duty, ...) a gallop;  b.pace('walk', frames, speed, duty, ph) walk or trot;  b.hold('run', 8.64)  measures: does the planted foot stand still?
    b.leap('jump')  in place: the game lifts it (7.6 m/s against 17.6: .86 s in the air, 1.6 m high)
    T = tree(body); drape(T, ys, length, off) cloth hanging over the back;  strap(T, points, w) a strap on the skin;  lay(body, star(..), at, out) a sign on the skin (.root: weights W[:, s.root])
    saddle(b, body, W, sy, look) all of the tack that sits on the back -> [(skin, weights)], and the mark `seat` (where the rider's Hips joint is, .10 over the leather)
    trial(b, path)      the same file with a rider in the saddle, for looking at only"""
import math, os, sys
from zw import *; from rig import *; from four import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils import Vector as Vec
ROOT = 'C:/dev/Zite World/Art Director/'
SIDE = {'L': 1, 'R': -1}
def deg(a): return math.degrees(a)
# ================================================================ the animal
class Steed(Four):
    def __init__(b, shift=.14, joints=None, tipy=.085, slide=(.22, .12), lean=(1.0, 1.0), **kw):
        super().__init__(**kw); d = V(0, shift, 0); b.tipy, b.slide, b.lean_ = tipy, slide, lean
        for n, (hd, tip, r) in (joints or {}).items():
            for m, k in ([(n + 'L', 1), (n + 'R', -1)] if n + 'L' in b.bones else [(n, 1)]): b.head[m] = np.array(hd, float) * [k, 1, 1]; b.tip[m] = np.array(tip, float) * [k, 1, 1]; b.rad[m] = r
        for n in b.order:
            if n != 'root': b.head[n] = b.head[n] + d; b.tip[n] = b.tip[n] + d
            b.bones[n] = (b.bones[n][0], b.head[n])
        b.J = b.head; b.toe = {l: b.head[l[0] + 'To' + l[1]] for l in LEGS}; b.sh = shift
    big = 1.0
    def grow(b, parts, k, sy=.16, keep=.30):
        """the whole animal k times as large, but as broad as before under the rider (his legs do not grow): called when the body is made and the saddle is not. Whoever has a skin apart from `parts` gives it in there too"""
        def M(q):
            q = np.array(q, float); w = ss(.70, .34, np.abs(q[..., 1] - sy)); o = q * k; o[..., 0] -= np.sign(q[..., 0]) * (k - 1) * np.minimum(np.abs(q[..., 0]), keep) * w; o[..., 1] = (q[..., 1] - .16) * k + .16; return o
        seen = set()
        for s, _ in parts:
            if id(s) not in seen: seen.add(id(s)); s.p = M(s.p)
        for n in b.order:
            if n != 'root': b.head[n] = M(b.head[n]); b.tip[n] = M(b.tip[n]); b.rad[n] = b.rad[n] * k; b.bones[n] = (b.bones[n][0], b.head[n])
        b.toe = {l: b.head[l[0] + 'To' + l[1]] for l in LEGS}; b.tipy *= k; b.sh = (b.sh - .16) * k + .16; b.big = k; return M
    def where(b, p, n):
        """where a joint has gone in this pose"""
        c = []; q = n
        while q: c.append(q); q = b.bones[q][0]
        G, P, par = np.eye(3), np.zeros(3), None
        for q in c[::-1]: P = P + G @ (b.head[q] - (b.head[par] if par else 0) + p.t.get(q, 0)); G = G @ p.R.get(q, np.eye(3)); par = q
        return P
    def legs(b, p, F=None):
        for l in LEGS:
            a, s = l; o = (F or {}).get(l, {}); x, y, z, q, r = (o.get(k, 0.0) for k in 'xyzqr'); i = 0 if a == 'f' else 1; up, lo, ft, to = (a + k + s for k in ('Up', 'Lo', 'Ft', 'To')); fet, wr = b.head[to], b.head[ft]; tip = V(fet[0], fet[1] - b.tipy, 0); E = tip + V(x * SIDE[s], y, z) + rx(r) @ (fet - tip); p.move(up, 0, b.slide[i] * y * o.get('s', 1), 0); Sh = b.where(p, up); a0 = math.atan2(fet[1] - b.head[up][1], b.head[up][2] - fet[2]); a1 = math.atan2(E[1] - Sh[1], max(.1, Sh[2] - E[2])); Q = q + deg(a1 - a0) * b.lean_[i] * o.get('k', 1); p.foot((up, lo, ft), E + rx(Q) @ (wr - fet), Q, 0, 0, (o.get('out', 0) * SIDE[s], 1, 0) if a == 'f' else (o.get('out', .12) * SIDE[s], -1, 0)); p.rot(to, r - Q)
    def feet(b, p, at_=None): b.legs(p, {l: dict(x=q[0] * SIDE[l[1]], y=q[1], z=q[2], q=(*q, 0, 0, 0)[3] * .5) for l, q in (at_ or {}).items()})
    def tail_(b, p, u, yaw=8, up=0, lag=.10, turns=1, pitch=0, base=None):
        """up raises it (in four.py it sinks: a turned sign)"""
        for i in range(b.nt): p.rot('tail%d' % (i + 1), up / max(1, b.nt) + pitch * S(u * turns - lag * i), yaw * S(u * turns - lag * i - .1))
    # ------------------------------------------------ gaits
    def go(b, name, frames, speed, duty=.22, ph=None, lift=(.40, .28), fold=(78, 46), rise=.05, sink=.03, pitch=4, flex=5, reach=(0, 0), over=1.1, neck=(14, 8, -16), nod=5, tail=(20, 10), roll=32, narrow=.0, also=None, jaw=4, ears=35):
        """a gallop: hind feet, push, fore feet, all gathered in the air. The seat stays level: the hips and the spine undo one another"""
        lift = [q * b.big for q in lift]; reach = [q * b.big for q in reach]; rise, sink, narrow = rise * b.big, sink * b.big, narrow * b.big; secs = frames / 30; st = speed * secs * duty; ph = ph or {'hL': .02, 'hR': .11, 'fL': .45, 'fR': .57}
        def f(u, p):
            g = math.cos(TAU * (u - .97)); a = -math.cos(TAU * (u - .36)); F = {}; b.g = g
            p.move('hips', 0, 0, rise * math.cos(TAU * (u - .92)) - sink); p.rot('hips', pitch * a - flex * g); p.rot('spine', flex * g * .95); p.rot('chest', flex * g * .8 - pitch * a * .3); p.rot('neck1', neck[0] + nod * a * -.9 - flex * .5 * g); p.rot('neck2', neck[1] - nod * .5 * a); p.rot('head', neck[2] + nod * 1.1 * a - flex * .3 * g); p.rot('jaw', jaw + 3 * S(u)); b.tail_(p, u, 4, tail[0], .10, 1, tail[1])
            for e in 'LR': p.rot('ear' + e, ears + 6 * S(u))
            for l in LEGS: i = 0 if l[0] == 'f' else 1; o = stride_(u, ph[l], st, duty, lift[i], fold[i], over, roll); o['y'] += reach[i]; o['x'] = -narrow; F[l] = o
            if also: also(u, p, u * secs)
            b.legs(p, F)
        b.clip(name, secs, f, True); b.hold(name, speed)
    def pace(b, name, frames, speed, duty=.62, ph=None, lift=(.16, .13), fold=(42, 26), rise=.012, sway=2.2, neck=(0, 0, 0), nod=3, tail=(0, 8), roll=26, over=.55, reach=(0, 0), beat=2, sink=.015, also=None, jaw=2, narrow=.03):
        lift = [q * b.big for q in lift]; reach = [q * b.big for q in reach]; rise, sink, narrow = rise * b.big, sink * b.big, narrow * b.big; secs = frames / 30; st = speed * secs * duty; ph = ph or {'hL': 0, 'fL': .25, 'hR': .5, 'fR': .75}
        def f(u, p):
            F = {}; p.move('hips', .010 * S(u, .1), 0, rise * S(u * beat, .1) - sink); p.rot('hips', .7 * S(u * beat, .2), sway * S(u), sway * .6 * S(u, .1)); p.rot('spine', 0, -sway * S(u), -sway * .4 * S(u, .1)); p.rot('chest', -.8 * S(u * beat, .3), -sway * .6 * S(u), -sway * .5 * S(u)); p.rot('neck1', neck[0] + nod * S(u * beat, .15), sway * .3 * S(u)); p.rot('neck2', neck[1] - nod * .4 * S(u * beat, .05)); p.rot('head', neck[2] - nod * .5 * S(u * beat, .1), sway * .3 * S(u)); p.rot('jaw', jaw); b.tail_(p, u, tail[1], tail[0])
            for e in 'LR': p.rot('ear' + e, 5 * S(u * beat, .4))
            for l in LEGS: i = 0 if l[0] == 'f' else 1; o = stride_(u, ph[l], st, duty, lift[i], fold[i], over, roll); o['y'] += reach[i]; o['x'] = -narrow; F[l] = o
            if also: also(u, p, u * secs)
            b.legs(p, F)
        b.clip(name, secs, f, True); b.hold(name, speed)
    def hold(b, name, speed):
        """how still the planted feet are when the game moves it at that speed"""
        Q, T = b.clips[name]; n = len(Q); X = {l: [] for l in LEGS}
        for f in range(n):
            G, P = {}, {}
            for i, q in enumerate(b.order): par = b.bones[q][0]; G[q] = Q[f, i] if par is None else G[par] @ Q[f, i]; P[q] = b.head[q] + T[f, i] if par is None else P[par] + G[par] @ (b.head[q] - b.head[par] + T[f, i])
            for l in LEGS: t = l[0] + 'To' + l[1]; tip = V(b.toe[l][0], b.toe[l][1] - b.tipy, 0); X[l].append(P[t] + G[t] @ (tip - b.head[t]))
        o = []
        for l in LEGS:
            q = np.array(X[l]); d = np.roll(q, -1, 0) - q; on = (q[:, 2] < .012) & (np.roll(q[:, 2], -1) < .012); v = d[on, 1] * 30; o.append('%s %.2f..%.2f (%d) low %.3f' % (l, v.min() if len(v) else 0, v.max() if len(v) else 0, on.sum(), q[:, 2].min()))
        print('    %s at %.2f m/s, planted feet go back at: %s' % (name, speed, ' | '.join(o)))
    def leap(b, name='jump', also=None, tuck=(.46, .34), back=.22, pitch=11, neck=(8, 4, -8), tail=20, fold=(88, 58), jaw=4):
        """.9 s in place: a push, all four drawn up, the fore feet reach for the ground, it gives"""
        tuck = [q * b.big for q in tuck]; back *= b.big
        def f(u, p):
            up = key(u, (0, 0), (.16, 1), (.42, .25), (.70, -.75), (.90, -.2), (1, 0)); h = key(u, (0, 0), (.10, 0), (.36, 1), (.56, 1), (.80, .10), (.90, 0), (1, 0)); hh = key(u, (0, 0), (.20, 0), (.46, 1), (.68, .9), (.90, .05), (1, 0)); pu = key(u, (0, .3), (.10, 1), (.30, 0), (1, 0)); la = bump(u, .84, .94, 1.0); fo = key(u, (0, 0), (.30, 0), (.70, 1), (.92, .3), (1, 0)); g = h
            p.move('hips', 0, 0, .05 * h - .05 * la); p.rot('hips', -pitch * up); p.rot('spine', pitch * .55 * up); p.rot('chest', 3 * h + 3 * la); p.rot('neck1', neck[0] * h + 6 * la + pitch * .3 * up); p.rot('neck2', neck[1] * h); p.rot('head', neck[2] * h + pitch * .25 * up); p.rot('jaw', jaw * h); b.tail_(p, u, 3, tail * h)
            for e in 'LR': p.rot('ear' + e, 32 * max(h, hh))
            if also: also(u, p, u * .9)
            b.legs(p, {'fL': dict(y=-.10 * h - .16 * fo, z=tuck[0] * h, q=fold[0] * h, r=62 * h), 'fR': dict(y=-.02 * h - .06 * fo, z=tuck[0] * .92 * h, q=fold[0] * 1.06 * h, r=66 * h), 'hL': dict(y=(back + .10) * pu + back * hh, z=tuck[1] * hh, q=fold[1] * hh, r=34 * pu + 58 * hh), 'hR': dict(y=(back - .02) * pu + back * .7 * hh, z=tuck[1] * 1.08 * hh, q=fold[1] * hh, r=30 * pu + 58 * hh)})
        b.clip(name, .9, f, False)
def stride_(u, ph, st, duty, lift, fold, over=1.1, roll=30):
    """one foot's round by its tip: y (back), z, the cannon's fold q, the hoof's pitch r. It lands at u = ph, goes back as fast as the ground, and swings on through at both ends as a real leg does"""
    t = (u - ph) % 1.0
    if t < duty: w = t / duty; return dict(y=-st * (.5 - w), z=0.0, q=0.0, r=key(w, (0, 0), (.60, 0), (1, roll)))
    w = (t - duty) / (1 - duty); f = st * (-.5 * (2 * w ** 3 - 3 * w * w + 1) + .5 * (3 * w * w - 2 * w ** 3) - over * (2 * w ** 3 - 3 * w * w + w)); return dict(y=-f, z=lift * math.sin(math.pi * w ** .85) ** 1.15, q=fold * key(w, (0, 0), (.36, 1), (.62, .55), (.90, -.05), (1, 0)), r=key(w, (0, roll), (.28, roll + 34), (.70, 16), (.92, -6), (1, 0)))
# ================================================================ things laid on a skin
def tree(s): return BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
def near(k, p):
    t = KDTree(len(k.p)); [t.insert(Vec(q), i) for i, q in enumerate(k.p)]; t.balance(); return np.array([t.find(Vec(q))[1] for q in p])
def cast(t, o, d, far=3.0):
    h = t.ray_cast(Vec(np.asarray(o, float)), Vec(unit(d)), far)
    if h[0] is None: return None
    n = np.array(h[1]); return np.array(h[0]), n if n @ np.asarray(d, float) < 0 else -n
def drape(t, ys, length, off=.015, m=8, hang=.0, swell=0.0):
    """cloth over the back: for each y a profile that follows the skin from the spine down and hangs straight from the widest place; length: metres from the spine down (a number or a function of y). -> net [len(ys), 2 m + 1, 3], and v (0 spine .. 1 hem) for each point"""
    net, vs = [], []
    for y in ys:
        L = length(y) if callable(length) else length; z0 = cast(t, (0, y, 3), (0, 0, -1))[0][2]; c = V(0, y, z0 - .30); Pf = []
        for a in np.linspace(0, 115, 40): d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); h = cast(t, c + d * 1.4, -d); q = h[0] + unit(h[1] * [1, 0, 1]) * off if h is not None and h[0][0] > -.05 else (Pf[-1] if Pf else V(0, y, z0 + off)); Pf.append(V(q[0], y, q[2]))
        Pf = np.array(Pf); i = int(Pf[:, 0].argmax()); Pf = np.concatenate([Pf[:i + 1], Pf[i] + np.array([[.012 * k * (1 + hang), 0, -.05 * k] for k in range(1, 16)])]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pf, axis=0), axis=1))]); v = np.linspace(0, 1, m + 1); R_ = np.stack([np.interp(v * L, s, Pf[:, k]) for k in range(3)], 1); R_[:, 0] += swell * np.sin(v * math.pi); R_[0, 0] = 0; net.append(np.concatenate([(R_ * [-1, 1, 1])[::-1], R_[1:]])); vs.append(np.concatenate([v[::-1], v[1:]]))
    return np.array(net), np.array(vs)
def sheet(net, vs, ys, col, thick=.014, back=None):
    """a drape as cloth; .u 0..1 along the back, .v 0 spine .. 1 hem, .hem metres from the nearest edge"""
    net = np.asarray(net)[:, ::-1]; s = cloth(net, col, thick, back); m, n = net.shape[:2];      # so that `col` lies outward
    u = np.repeat(np.linspace(0, 1, m), n); L = np.linalg.norm(np.diff(net, axis=1), axis=2).sum(1) / 2; s.u = np.tile(u, 2); s.v = np.tile(vs.ravel(), 2); s.hem = np.minimum(np.minimum(s.u, 1 - s.u) * abs(ys[-1] - ys[0]), (1 - s.v) * np.tile(np.repeat(L, n), 2)); s.front = np.arange(len(s.p)) < m * n; return s
def strap(t, P, w, thick=.018, off=.006, col='leather', n=24, sides=4, body=None):
    """a strap lying on the skin along P (each point is brought to the nearest place on it)"""
    P = np.asarray(P, float); Q, N = [], []
    for u in np.linspace(0, 1, n + 1): q = spline(P, u) if len(P) > 2 else lerp(P[0], P[1], u); h = t.find_nearest(Vec(q)); a, m = np.array(h[0]), np.array(h[1]); m = m if m @ (q - a) >= 0 or np.linalg.norm(q - a) < .012 else -m; Q.append(a); N.append(m)
    N = np.array(N); [N.__setitem__(slice(1, -1), unit(N[:-2] + 2 * N[1:-1] + N[2:])) for _ in range(3)]; Q = np.array(Q) + N * off; D = unit(np.gradient(Q, axis=0)); X = unit(np.cross(D, N)); w = np.interp(np.linspace(0, 1, n + 1), np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)); r = [np.stack([Q[i] - X[i] * w[i] / 2 - N[i] * .02, Q[i] - X[i] * w[i] / 2 + N[i] * thick * .7, Q[i] + N[i] * thick, Q[i] + X[i] * w[i] / 2 + N[i] * thick * .7, Q[i] + X[i] * w[i] / 2 - N[i] * .02]) for i in range(n + 1)]; s = loft(np.array(r), col); s = crisp(s, 40); s.path = Q; s.nor = N; s.dir = D; return s
# flat signs, facing -y about the nought
def flat_(p, f, col, a): s = Skin(np.array(p, float), np.array(f)); s = paint_(s, col); s.a[:] = a; return s
def star(r=.05, n=4, inner=.32, col='white', a=.08, turn_=0.0): t = np.arange(2 * n) / (2 * n) * TAU + math.pi / 2 + math.radians(turn_); k = np.where(np.arange(2 * n) % 2 == 0, r, r * inner); return flat_([(0, 0, 0)] + [(math.cos(q) * j, 0, math.sin(q) * j) for q, j in zip(t, k)], [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)], col, a)
def dot(r=.03, col='cyan', a=.12, n=7): t = np.arange(n) / n * TAU; return flat_([(0, 0, 0)] + [(math.cos(q) * r, 0, math.sin(q) * r) for q in t], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], col, a)
def stroke(P, w, col='cyan', a=.15, n=None):
    P = np.asarray(P, float); n = n or max(4, len(P) * 3); T = np.linspace(0, 1, n + 1); Q = np.array([spline(P, t) for t in T]) if len(P) > 2 else P[0] + (P[1] - P[0]) * T[:, None]; w = np.interp(T, np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)); D = unit(np.gradient(Q, axis=0)); N = np.stack([-D[:, 1], D[:, 0]], 1); p, f = [], []
    for i in range(n + 1): a_, c_ = Q[i] - N[i] * w[i] / 2, Q[i] + N[i] * w[i] / 2; p += [(a_[0], 0, a_[1]), (c_[0], 0, c_[1])]
    for i in range(n): k = i * 2; f += [(k, k + 2, k + 3), (k, k + 3, k + 1)]
    return flat_(p, f, col, a)
def moon(r=.1, fat=.42, col='cyan', a=.12, n=12, turn_=0.0): t = np.linspace(-2.15, 2.15, n + 1); c = np.stack([np.cos(t), np.sin(t)], 1) * r * .82; w = fat * r * 1.15 * np.cos(t / 2.15 * math.pi / 2) ** .75; q = math.radians(turn_); M = np.array([[math.cos(q), -math.sin(q)], [math.sin(q), math.cos(q)]]); return stroke(c @ M.T, w, col, a, n)
def aim_face(d, up=(0, 0, 1)): y = -unit(d); x = np.cross(y, np.asarray(up, float)); x = unit(x) if np.linalg.norm(x) > 1e-3 else unit(np.cross(y, (0, 1, 0))); return np.stack([x, y, np.cross(x, y)], 1)
def lay(k, shape, at_, out=(0, 0, 1), up=(0, 0, 1), lift=.008, size=1.0, roll=0.0, far=.6, quiet=False):
    """a flat sign laid on the skin, each corner on it; None where it would fall over an edge"""
    if not hasattr(k, 'tree') or k.tree[1] != len(k.f): k.tree = (tree(k), len(k.f))
    t = k.tree[0]; d = unit(out); M = aim_face(d, up) @ R(0, roll, 0); s = copy(shape); q = np.asarray(at_, float) + (s.p * [1, 0, 1] * size) @ M.T; o = np.zeros_like(q); n_ = np.zeros_like(q); Z = Vec(-d)
    for i, z in enumerate(q):
        h = t.ray_cast(Vec(z + d * far), Z)
        if h[0] is None or (np.array(h[0]) - z) @ d < -far * .8: h = t.find_nearest(Vec(z))
        nn = np.array(h[1]); nn = nn if nn @ d > 0 else -nn; o[i] = np.array(h[0]) + nn * lift; n_[i] = nn
    s.p = o; e = s.p[s.f[0]]; s.n = unit(n_); s.f = s.f if np.cross(e[1] - e[0], e[2] - e[0]) @ d > 0 else s.f[:, ::-1]; s.root = near(k, s.p)
    if np.ptp(s.p, 0).max() > 1.8 * np.ptp(shape.p, 0).max() * size:
        if not quiet: print('    a sign fell over an edge and is left out', np.round(at_, 2))
        return None
    return s
def veins(k, starts, col='yellow', a=.05, w=.014, n=5, step=.05, way=(0, 0, -1), turn_=55, seed=0, lift=.004, fork=.4):
    """glowing cracks: jagged lines wandering over a skin from each start; -> skins with .root"""
    g = rng(seed); t = tree(k); L = []
    def line(p, d, n, w):
        Q, N = [], []
        for i in range(n + 1):
            h = t.find_nearest(Vec(np.asarray(p, float))); q, m = np.array(h[0]), np.array(h[1]); Q.append(q); N.append(m); d = unit(d - m * (d @ m)); r_ = about(m, g.uniform(-turn_, turn_)) @ d; p = q + r_ * step * g.uniform(.6, 1.3); d = unit(d * .6 + r_ * .4)
            if n > 2 and 0 < i < n and g.rand() < fork: line(q, about(m, 60 * (1 if g.rand() < .5 else -1)) @ d, n - 2, w * .7)
        Q, N = np.array(Q), np.array(N); D = unit(np.gradient(Q, axis=0)); X = unit(np.cross(D, N)); ww = w * np.linspace(1, .25, n + 1)[:, None] * (1 + .5 * (np.arange(n + 1) % 2))[:, None]; P = np.stack([Q - X * ww / 2, Q + X * ww / 2], 1).reshape(-1, 3) + np.repeat(N, 2, 0) * lift; f = []
        for i in range(n): j = i * 2; f += [(j, j + 1, j + 3), (j, j + 3, j + 2)]
        s = paint_(Skin(P, f), col); s.a[:] = a; s.n = np.repeat(N, 2, 0); s.root = near(k, s.p); L.append(s)
    for p in starts: line(p, np.asarray(way, float) + g.normal(0, .35, 3), n, w)
    return L
def slim(s, c, look, cut=.12):
    """an eye without the back of it, that lies in the head"""
    q = (s.p[s.f].mean(1) - np.asarray(c, float)); q = q @ unit(look) / np.linalg.norm(q, axis=1); f = s.f[q > cut]; u, inv = np.unique(f, return_inverse=True); o = Skin(s.p[u], inv.reshape(-1, 3)); o.c, o.a, o.w, o.k = s.c[u], s.a[u], s.w[u], s.k[u]; o.n = None if s.n is None else s.n[u]; o.eye = True; return o
def mouth(b, s, d, line, hinge, mid, inner='#5e1238', lip=None):
    """a head that can open: the skin is cut along the lips (line: their y's rising and their z's, in head units d), the lower part goes with the jaw (from hinge[0], where it turns, to hinge[1], where it goes wholly), a dark roof and floor inside (mid: y, z of the roof, z of the floor). -> [(skin, weights)]"""
    if s.n is None: s.normals()
    q = s.p / d; g = q[:, 2] - np.interp(q[:, 1], *line); g = np.where(np.abs(g) < 1e-6, 1e-6, g); P, N, Cc, A, Gv = list(s.p), list(s.n), list(s.c), list(s.a), list(g); F, new = [], {}
    def mid_(i, j):
        k = (min(i, j), max(i, j))
        if k not in new: t = g[i] / (g[i] - g[j]); new[k] = len(P); P.append(lerp(s.p[i], s.p[j], t)); N.append(unit(lerp(s.n[i], s.n[j], t))); Cc.append(lerp(s.c[i], s.c[j], t)); A.append(lerp(s.a[i], s.a[j], t)); Gv.append(0.0)
        return new[k]
    up, lo = [], []
    for f in s.f:
        u = g[f] > 0
        if q[f, 1].min() > hinge[0] or u.all() or not u.any(): (up if u.sum() > 1 else lo).append(tuple(f)); continue
        k = int(np.argmax(u if u.sum() == 1 else ~u)); a, m, e = f[k], f[(k + 1) % 3], f[(k + 2) % 3]; x, y = mid_(a, m), mid_(a, e); one, two = (up, lo) if g[a] > 0 else (lo, up); one.append((a, x, y)); two += [(x, m, e), (x, e, y)]
    P, N, Cc, A = np.array(P), np.array(N), np.array(Cc), np.array(A); rim = np.array(sorted(new.values(), key=lambda i: math.atan2(P[i, 0], mid[0] * d - P[i, 1])))
    if lip is not None: Cc[rim] = mix(Cc[rim], np.broadcast_to(C(lip), (len(rim), 3)), .5)
    def part(fs): fs = np.array(fs); u, inv = np.unique(fs, return_inverse=True); o = Skin(P[u], inv.reshape(-1, 3)); o.n, o.c, o.a = N[u], Cc[u], A[u]; return o
    def bag(z, down): m = len(rim); f = [(m, i, (i + 1) % m) for i in range(m)]; o = Skin.of(np.vstack([P[rim], [(0, mid[0] * d, z * d)]]), f); nn = o.normals()[-1][2]; o.f = o.f[:, ::-1] if (nn > 0) == down else o.f; o.n = None; o.normals(); paint_(o, inner); return o
    wt = lambda o: b.share(o, (lambda h: {'head': 1 - h, 'jaw': h})(ss(hinge[0], hinge[1], o.p[:, 1] / d))); U, L = part(up), part(lo); B1, B2 = bag(mid[1], True), bag(mid[2], False); return [(U, 'head'), (L, wt(L)), (B1, 'head'), (B2, wt(B2))]
def bell(r=.045, kind='silver', a=1.0, small=False):
    """a round bell, its loop at the nought, hanging down"""
    if small: s = turn([(1.0, -2.0), (1.10, -1.75), (.72, -.9), (.12, -.1)], 6, 'silver'); s.p = s.p * r; s.normals(); return metal(s, kind)
    s = turn([(.10, -2.1), (.95, -2.0), (1.12, -1.75), (.86, -1.25), (.70, -.75), (.42, -.35), (.12, -.25)], 9, 'silver'); s.p = s.p * r; s.normals(); metal(s, kind); c = ball((0, 0, -2.15 * r), r * .36, 'gold', 6, 4); l = pipe([(0, 0, -.35 * r), (0, 0, .12 * r)], r * .16, 5, 1, 'silver'); return fuse([s, metal(c, 'gold'), metal(l, kind)])
# ================================================================ the saddle
def saddle(b, body, W, sy, look, zt=None, flap=.40, cloth_=(.36, .46, .56), pad=.02, kw=1.0, stir=.60, bone='spine', girth=True, hem=None, ny=9):
    """look: seat, dark (leather), trim (a metal's name), blanket, edge, inner (cloth), sign (fn -> flat skins for the cloth's corner), jewel; sy: its middle; cloth_: how far the cloth goes before and behind it, and how long it hangs"""
    t = tree(body); o = []; T3 = ['hips', 'spine', 'chest']; z0 = cast(t, (0, sy, 3), (0, 0, -1))[0][2]; O = V(0, sy, z0); Wc = lambda s: b.smooth(s, W[:, near(body, s.p)], 6)
    def only(s): w = Wc(s); k = np.zeros_like(w); [k.__setitem__(b.ix(n), w[b.ix(n)] + 1e-4) for n in T3]; [k.__setitem__(b.ix('chest'), k[b.ix('chest')] + w[b.ix(n)]) for n in ('fUpL', 'fUpR')]; [k.__setitem__(b.ix('hips'), k[b.ix('hips')] + w[b.ix(n)]) for n in ('hUpL', 'hUpR')]; return k / k.sum(0)
    ys = np.linspace(sy - cloth_[0], sy + cloth_[1], ny); net, vs = drape(t, ys, hem or cloth_[2], pad, 6); s = sheet(net, vs, ys, look['blanket'], .018, look.get('under')); dye(s, look.get('inner', look['blanket']), ss(.13, .15, s.hem) * s.front); dye(s, look['edge'], ss(.055, .045, s.hem)); dye(s, look['line'], ss(.062, .068, s.hem) * ss(.092, .086, s.hem) * s.front) if 'line' in look else None; blanket = s; o.append((s, only(s)))
    if look.get('sign'):
        for x in (1, -1):
            for sg, (dy, dz) in look['sign'](): q = lay(s, sg, (.3 * x, sy + dy, z0 + dz), (x, 0, .10), lift=.010); o.append((q, o[0][1][:, q.root])) if q is not None else None
    ys = np.linspace(sy - .25, sy + .17, 7); fl = lambda y: flap * (1 - .30 * abs((y - sy + .04) / .21) ** 3); net, vs = drape(t, ys, fl, pad + .028, 6, swell=.012); s = sheet(net, vs, ys, look['seat'], .030, look['dark']); dye(s, look['dark'], ss(.030, .022, s.hem) * .9); s = crisp(s, 50); o.append((s, bone))
    # the seat: pommel, dip, cantle
    f = Field(O + V(-.32, -.42, -.16), O + V(.32, .46, .34), .012); f.ell(O + V(0, .0, .035), V(.165 * kw, .28, .062)); f.chain([O + V(-.145 * kw, -.20, -.015), O + V(-.085 * kw, -.245, .10), O + V(0, -.265, .150), O + V(.085 * kw, -.245, .10), O + V(.145 * kw, -.20, -.015)], [.040, .042, .050, .042, .040], .045); f.chain([O + V(-.205 * kw, .17, -.02), O + V(-.155 * kw, .255, .11), O + V(0, .305, .185), O + V(.155 * kw, .255, .11), O + V(.205 * kw, .17, -.02)], [.038, .040, .044, .040, .038], .045); f.ell(O + V(0, .255, .075), V(.16 * kw, .055, .105), .04); st = blob(f, 470, look['seat'], 1); q = st.p - O; dye(st, look['dark'], np.maximum(ss(.09, .14, np.abs(q[:, 1] - .02) - .10) * 0, ss(.215, .245, q[:, 1])) * .75); dye(st, look['dark'], ss(-.225, -.255, q[:, 1]) * .75); o.append((st, bone))
    rim = [pipe([O + V(-.215 * kw, .175, -.02), O + V(-.165 * kw, .268, .135), O + V(0, .322, .222), O + V(.165 * kw, .268, .135), O + V(.215 * kw, .175, -.02)], [.016, .022, .026, .022, .016], 6, 10, 'gold'), pipe([O + V(-.155 * kw, -.205, -.01), O + V(-.092 * kw, -.258, .125), O + V(0, -.285, .190), O + V(.092 * kw, -.258, .125), O + V(.155 * kw, -.205, -.01)], [.014, .020, .026, .020, .014], 6, 10, 'gold')]
    for q in rim: q.normals(); metal(q, look['trim']); o.append((q, bone))
    if look.get('jewel') is not None: o += [(at(k, O + V(0, -.300, .205)), bone) for k in look['jewel']()]
    if stir:
        for x in (1, -1):
            net_t = drape(t, [sy - .11], flap + .02, pad + .062, 3)[0][0]; q = net_t[-1] * [x, 1, 1]; e = V(.300 * x, sy + .02 - .235, z0 + .197 - .705 - .014);      # under the ball of his foot, as `ride_idle` sits
            l = pipe([q + V(-.004 * x, 0, .10), q, e + V(0, 0, .14)], .020, 5, 4, look['dark'], .4, (1, 0, 0), ends=('flat', 'flat')); bow = pipe([e + V(0, -.070, .012), e + V(0, -.066, .085), e + V(0, 0, .150), e + V(0, .066, .085), e + V(0, .070, .012)], .0135, 6, 8, 'gold'); foot = box((.105, .165, .022), .008, 'gold', at_=e); bow.normals(); foot = crisp(foot, 30); metal(bow, look['trim']); metal(foot, look['trim']); o += [(k, bone) for k in (l, bow, foot)]
    if girth:
        for y in (sy - .13, ):
            c = V(0, y, z0 - .30); P = []
            for a in np.linspace(78, 282, 15): d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); h = cast(t, c + d * 1.4, -d); P.append(h[0]) if h is not None else None
            g = strap(t, P, .085, .020, .004, look['dark'], 22); o.append((g, only(g)))
    top = z0 + .035 + .062; b.marks['seat'] = (bone, (0, sy + .02, top + .10)); print('    the leather at %.2f m, the seat mark at %.2f m, %.2f behind the nought' % (top, top + .10, sy + .02)); b.O = O; return o, blanket
# ================================================================ a man to try it with
def man_(path=ROOT + 'work/mounts/rider.npz', pose='sit'):
    """a plain man sitting astride, his Hips joint at the nought: made once, then kept"""
    from man import Man, names
    has = 'ride_idle' in names(); path = path.replace('.npz', '_lent.npz') if has else path
    if not os.path.exists(path):
        m = Man(); g = m.flesh(2600, 'turquoise', chest=1.0, muscle=1.05); z = g.p[:, 2]; dye(g, 'darkleather', ss(.98, .96, z)); dye(g, 'gold', ss(.945, .955, z) * ss(1.0, .99, z)); H = m.J['Head']; hd = ball(H + V(0, -.02, .12), (.095, .115, .135), 'skin', 12, 8); hair = ball(H + V(0, .015, .16), (.108, .118, .120), 'orange', 12, 8); P = [(g, m.wear(g)), (hd, 'Head'), (hair, 'Head')]
        for s in ('Left', 'Right'): q = m.foot(s, 'wood', toes=1); P += [(m.hand(s), s + 'Hand'), (q, m.weigh(q.p, [s + 'Foot', s + 'ToeBase'], .02))]
        m.one(P, ground=None)
        if has: m.clip('ride', 1, lambda u, p: m.stand(p, 'ride_idle'))
        else:
            def f(u, p):
                m.stand(p, 'sit'); h = m.J['Hips'] + p.t['Hips']
                for s, x in (('Left', 1), ('Right', -1)): p.foot((s + 'UpLeg', s + 'Leg', s + 'Foot'), h + V(.375 * x, -.13, -.70), -4, 8 * x, 0, (.75 * x, -1, .25))
            m.clip('ride', 1, f)
        Q, T = m.clips['ride']; k = m.parts[0][1]; np.savez(path, p=m.posed('ride', 0) - m.head['Hips'] - T[0, m.ix('Hips')], f=k.f, c=k.c, a=k.a)
    z = np.load(path); s = Skin(z['p'], z['f']); s.c, s.a = z['c'], z['a']; return s
def tally(parts, n=14):
    d = {}
    for k, w in parts: q = len(k.f); d.setdefault((w if isinstance(w, str) else '~', q), []).append(q)
    print('   ', ' '.join('%s %dx%d' % (a, len(v), c) for (a, c), v in sorted(d.items(), key=lambda z: -sum(z[1]))[:n]), '| all', sum(len(k.f) for k, _ in parts))
def trial(b, path):
    bone, at_ = b.marks['seat']; r = man_(); r.p = r.p + np.asarray(at_, float); r.n = None; b.parts.append(('rider', r, b.solid(r, bone))); b.save(path); b.parts.pop()
def deliver(b, name, max_=13000):
    n = sum(len(k.f) for _, k, _ in b.parts); print('  %s: %d triangles%s' % (name, n, '   TOO MANY' if n > max_ else '')); b.save(ROOT + 'work/mounts/%s.glb' % name); trial(b, ROOT + 'work/mounts/%s_ridden.glb' % name)
    if 'out' in args(): os.makedirs(ROOT + 'out/game/models/mounts', exist_ok=True); b.save(ROOT + 'out/game/models/mounts/%s.glb' % name)
