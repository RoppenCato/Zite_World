"""What the creatures of mobs_a share. import sys, os; sys.path.insert(0, folder); from foe import *   (brings zw, rig)
    tree(s) hit(t, from, way)                     where a ray meets a skin: (point, its normal) or None
    near(W, s, p) stick(W, s, k, p)               the weights of the corner of s nearest p; the same for all of k (what sits on a soft body goes with the place it sits on)
    lids(c, r, look, col)                         the shell of an eyelid, to be given to a bone in the eye's middle: rot(pitch +) shuts it
    mouth(t, c, w, h, curve, ...)                 a mouth painted on a skin: (skin, how much each corner follows the lower lip)
    disc(t, o, d, r, cols)                        a round thing seen under the skin (bubble); under(t, k, o, d, ..) any flat thing laid on the skin as if it lay within
    tween(u, (0, {..}), (.3, {..}), ...)          poses as dicts of numbers, eased from one to the next; what is not named is 0 (or as in base)
    ring(u, a, f, d)                              a quiver that dies away after u = a: f swings a second.. in parts of the clip, d how fast it dies
    Jelly(H, R, ...)                              a soft body on rings of bones: j.D the bending of space, j.pose(p, h=, w=, lean=, z=, ...)"""
import math, os, sys
from zw import *
from rig import *
from mathutils.bvhtree import BVHTree
def tree(s): return BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
def hit(t, o, d):
    h = t.ray_cast(Vector(np.asarray(o, float)), Vector(unit(d)))
    if h[0] is None: return None
    n = np.array(h[1]); return np.array(h[0]), n if n @ np.asarray(d, float) < 0 else -n
def ray(a, z, far=9.0):
    """from a degrees round (0 the front, 90 its left) at height z, straight to the middle: (from, way)"""
    d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); return d * far + V(0, 0, z), -d
def near(W, s, p): return W[:, int(((s.p - np.asarray(p, float)) ** 2).sum(1).argmin())]
def stick(W, s, k, p): return np.repeat(near(W, s, p)[:, None], len(k.p), 1)
def frame_of(d): d = unit(d); x = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < .95 else V(1, 0, 0)); x = x if x[0] > 0 else -x; u = np.cross(x, d); return d, x, u if u[2] > 0 else -u
def lids(c, r, look=(0, -1, 0), col='leaf', down=.30, thick=.10, k=1.09, back=-.55, roll=0, wide=1.35, n=11, m=7):
    d, x, u = frame_of(look); a = math.radians(roll); x, u = x * math.cos(a) + u * math.sin(a), u * math.cos(a) - x * math.sin(a); G = []
    for t in np.linspace(-wide, wide, n):
        for v in np.linspace(0, 1, m): w = lerp(back, math.pi / 2 - .80 + down * 1.3, v); e = unit(unit(d * math.sin(w) + u * math.cos(w)) * math.cos(t) + x * math.sin(t)); G.append(np.asarray(c, float) + e * r * k)
    s = cloth(np.array(G).reshape(n, m, 3), col, r * thick); C0 = s.p.mean(0) - c
    if s.n is None: s.normals()
    return s
def mouth(t, c, w, h, curve=.25, dark='#5a1f56', tongue='#ff7f9c', lip=None, off=.004, n=15, m=8, way=(0, 1, 0), power=.6, back=1.0, up=.0):
    """c the middle of the upper lip (x, z); w wide, h open; curve how far the corners rise (part of w); way: where the ray goes"""
    G, Wj, Cc = [], [], []; D0 = lab(C(dark)); X = np.linspace(-1, 1, n)
    for x in X:
        op = max(0, 1 - x * x) ** power
        for v in np.linspace(0, 1, m):
            q = V(c[0] + x * w / 2, -back * 3, c[1] + curve * w / 2 * x * x - (v - up) * h * op - .0); r = hit(t, q, way); 
            if r is None: r = (V(q[0], 0, q[2]), V(0, -1, 0))
            G.append(r[0] + r[1] * off); Wj.append(v * op); lp = 1 if (v < .02 or v > .98 or abs(x) > .97) else 0; tn = float(ss(.52, .70, v) * ss(.72, .45, abs(x)))
            col = mix(tone(dark, .75), tone(dark, 1.15), np.array(v)); col = mix(col, C(tongue), np.array(tn)) if tongue else col; Cc.append(C(lip) if lip is not None and lp else col)
    s = Skin.of(np.array(G), [(i * m + k, (i + 1) * m + k, (i + 1) * m + k + 1, i * m + k + 1) for i in range(n - 1) for k in range(m - 1)]); nn = s.normals()
    if nn[:, 1].mean() > 0: s.f = s.f[:, ::-1]; s.n = None
    s.c = np.array(Cc); return s, np.array(Wj)
def lay_on(t, k, o, d, off=.004, turn_=0.0, lift=1.0):
    """k is made lying flat facing -y about its nought (x, z as seen, y its thickness): laid on the skin where the ray from o along d meets it, each corner on the skin"""
    r = hit(t, o, d); P, N = r; d_, x, u = frame_of(N); a = math.radians(turn_); x, u = x * math.cos(a) + u * math.sin(a), u * math.cos(a) - x * math.sin(a); q = copy(k); L = float(np.abs(k.p[:, [0, 2]]).max()) * 2 + .05; out = []
    for p in k.p: h = hit(t, P + x * p[0] + u * p[2] + N * L, -N); b, bn = h if h is not None and np.linalg.norm(h[0] - P) < L * 1.6 else (P + x * p[0] + u * p[2], N); out.append(b + bn * (off - p[1] * lift))
    q.p = np.array(out); q.n = None
    if np.linalg.det(np.stack([x, -N, u], 1)) < 0: q.f = q.f[:, ::-1]      # the frame may be a mirrored one
    return q, P
def bubble(t, o, d, r, gel, light='#f4ffe0', off=.003):
    """a bubble in the jelly: a paler heart, a light ring, a glint"""
    A = np.arange(12) / 12 * TAU; P = [(0, -.012 * 0, 0)]; Cc = [mix(gel, light, np.array(.30))]; F = []
    for k, c in ((.55, mix(gel, light, np.array(.16))), (.80, mix(gel, light, np.array(.75))), (1.0, mix(gel, light, np.array(.05)))): P += [(math.cos(a) * r * k, 0, math.sin(a) * r * k) for a in A]; Cc += [c] * 12
    for i in range(12): j = (i + 1) % 12; F.append((0, 1 + i, 1 + j)); F += [(1 + q * 12 + i, 1 + (q + 1) * 12 + i, 1 + (q + 1) * 12 + j, 1 + q * 12 + j) for q in (0, 1)]
    s = Skin.of(np.array(P), F); s.c = np.array(Cc); s, at_ = lay_on(t, s, o, d, off); n = s.normals(); h = hit(t, o, d)
    if n[0] @ h[1] < 0: s.f = s.f[:, ::-1]; s.n = None
    _, x, u = frame_of(h[1]); g = ball(at_ + h[1] * (off + r * .06) - x * r * .36 + u * r * .38, r * .22, 'white', 6, 4); g.a[:] = .15; s.a[:] = .8; return fuse([s, g]), at_
def shine(t, o, d, w, h, turn_=0, bend_=.35, off=.004, col='#fbfff0', a=.12, n=11):
    """the window of light on a wet skin: a bent bean, bright"""
    P = []; 
    for i in range(n): x = -math.cos(i / (n - 1) * math.pi); e = min(1, h / w * .9); q = max(0, (abs(x) - (1 - e)) / e); k = math.sqrt(max(0, 1 - q * q)); c = -bend_ * h * x * x * 2; P += [(x * w / 2, 0, c + h / 2 * k), (x * w / 2, 0, c), (x * w / 2, 0, c - h / 2 * k)]
    s = Skin.of(np.array(P), [(i * 3 + q, i * 3 + 3 + q, i * 3 + 4 + q, i * 3 + 1 + q) for i in range(n - 1) for q in (0, 1)]); s, at_ = lay_on(t, s, o, d, off, turn_); r = hit(t, o, d); nn = s.normals()
    if nn.mean(0) @ r[1] < 0: s.f = s.f[:, ::-1]; s.n = None
    paint_(s, col); s.a[:] = a; return s, at_
def tween(u, *k, base=None):
    names_ = set(q for _, z in k for q in z); o = {}
    for n in names_: d = (base or {}).get(n, 0.0); o[n] = key(u, *[(t, z.get(n, d)) for t, z in k])
    return o
def ring(u, a=0.0, f=3.0, d=6.0): return 0.0 if u < a else math.exp(-(u - a) * d) * math.sin(TAU * f * (u - a))
def polar(M): U, _, Vt = np.linalg.svd(M); return U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt
def coronet(r, h, n=7, low=.38, flare=1.18, thick=.12, col='gold', seed=0, seg=6, foot=.0, curl=1.0):
    """a crown: a band with n points, standing at z 0, r wide at its foot; low: how high the band is between the points; flare: how much wider its points stand"""
    g = rng(seed); m = n * seg; k = np.arange(m) % seg / seg; hh = g.uniform(.88, 1.10, n); q = 1 - np.abs(k * 2 - 1); q = q ** 1.6; top = h * (low + (hh[np.arange(m) // seg] - low) * q); A = (np.arange(m) / m) * TAU - math.pi / 2 - .5 / n * TAU; t = r * thick; rows = []
    for u, o in ((0, 0), (.0, 1), (.5, 1), (1, 1), (1, 0), (.5, 0)): z = -foot + (top + foot) * u; rr = r * (1 + (flare - 1) * np.clip(z / h, 0, 1.2) ** curl) + (0 if o else -t) + t * .35 * (u == 0) * o; rows.append(np.stack([np.cos(A) * rr, np.sin(A) * rr, z], 1))
    P = np.concatenate(rows); F = [(a * m + i, a * m + (i + 1) % m, ((a + 1) % 6) * m + (i + 1) % m, ((a + 1) % 6) * m + i) for a in range(6) for i in range(m)]; s = paint_(Skin.of(P, F), col); s.points = [np.array([math.cos(-math.pi / 2 + i / n * TAU) * r * flare, math.sin(-math.pi / 2 + i / n * TAU) * r * flare, h * hh[i]]) for i in range(n)]; return s
class Jelly(Rig):
    """bones: root; g00..g25 three rings (foot, belly, shoulder) of n; top. Riders (eyes, mouth, leaf, what swims within) go where space goes: j.rider(name, at, parent space the root's)"""
    def __init__(j, H, R_, n=6, lv=(.06, .36, .68), rad=(.80, .72, .50)):
        super().__init__({'root': (None, (0, 0, 0))}); j.H, j.Rr, j.n, j.lv = H, R_, n, lv; j.ride = []
        for l in range(3):
            for i in range(n): a = -math.pi / 2 + i / n * TAU; j.rider('g%d%d' % (l, i), (math.cos(a) * R_ * rad[l], math.sin(a) * R_ * rad[l], lv[l] * H))
        j.rider('top', (0, 0, .97 * H))
    def rider(j, name, at_, turns=True): j.bone(name, 'root', at_); j.ride.append((name, turns))
    def skin(j, p):
        p = p.p if isinstance(p, Skin) else np.atleast_2d(np.asarray(p, float)); n = j.n; W = np.zeros((len(j.order), len(p))); t = p[:, 2] / j.H; x = (np.arctan2(p[:, 1], p[:, 0]) + math.pi / 2) / TAU * n; x = x % n; i = np.floor(x).astype(int) % n; f = ss(0, 1, x - np.floor(x)); L = np.array([*j.lv, .97]); q = np.arange(len(p)); lo = np.clip(np.searchsorted(L, t) - 1, 0, 2); g = np.clip((t - L[lo]) / (L[lo + 1] - L[lo]), 0, 1); g = g * g * (3 - 2 * g)
        for l, k in ((lo, 1 - g), (lo + 1, g)):
            m = l < 3; ix0 = np.array([j.ix('g%d%d' % (a, b)) for a in range(3) for b in range(n)]).reshape(3, n); W[ix0[l[m], i[m]], q[m]] += (k * (1 - f))[m]; W[ix0[l[m], (i[m] + 1) % n], q[m]] += (k * f)[m]; W[j.ix('top'), q[~m]] += k[~m]
        return W
    def D(j, P, h=1.0, w=None, lx=0.0, ly=0.0, x=0.0, y=0.0, z=0.0, twist=0.0, tilt=0.0, roll=0.0, yaw=0.0, bulge=0.0, punch=0.0, split=0.0, pinch=0.0, rip=0.0, ph=0.0, lob=0.0, low=0.0):
        """h how high against rest (the volume stays: it grows broad as it sinks) w: broad, if said; lx ly: its top thrown aside (part of its height); z off the ground; tilt roll yaw: turned whole about its middle (degrees); bulge: the belly out; punch: the front thrown out at the face's height; split: two halves drawn apart (part of R), pinch: thin between them; rip: a wave running up it; lob: lobes at its foot"""
        P = np.asarray(P, float); H, R_ = j.H, j.Rr; t = P[..., 2] / H; w = h ** -.5 if w is None else w; X, Y = P[..., 0], P[..., 1]; r = np.hypot(X, Y); a = np.arctan2(Y, X)
        k = 1 + (w - 1) * np.interp(t, [0, .3, 1], [1.12, 1.0, .75]) + bulge * np.exp(-((t - .34) / .26) ** 2) + rip * np.sin(TAU * (ph - t * 1.1)) + lob * np.cos(3 * a + ph * TAU) * np.clip(1 - t * 1.6, 0, 1) + low * np.exp(-(t / .2) ** 2)
        X, Y, Z = X * k, Y * k, P[..., 2] * h * (1 + rip * .5 * np.sin(TAU * (ph - t * 1.1 + .25)))
        if split or pinch: s = np.tanh(X / (.30 * R_)); X = X + s * split * R_; Z = Z * (1 - pinch * np.exp(-(X / (.42 * R_)) ** 2))
        Y = Y - punch * R_ * np.exp(-((t - .45) / .30) ** 2) * ss(.3, -.7, P[..., 1] / R_)
        if twist: q = np.radians(twist) * t; X, Y = X * np.cos(q) - Y * np.sin(q), X * np.sin(q) + Y * np.cos(q)
        b = np.clip(t, 0, 1.3) ** 1.5; X = X + lx * H * b; Y = Y + ly * H * b; o = np.stack([X, Y, Z], -1)
        if tilt or roll or yaw: M = ypr(tilt, yaw, roll); m = np.array([0, 0, H * h * .42]); o = (o - m) @ M.T + m
        return o + np.array([x, y, z])
    def pose(j, p, only=None, **q):
        e = .012 * j.H; E = np.eye(3) * e; N = [(b, tr) for b, tr in j.ride if only is None or b in only]; A = np.array([j.head[b] for b, _ in N]); o = j.D(A, **q); J = np.stack([(j.D(A + E[i], **q) - j.D(A - E[i], **q)) / (2 * e) for i in range(3)], -1)
        for i, (b, tr) in enumerate(N):
            p.move(b, *(o[i] - A[i]))
            if tr: p._put(b, polar(J[i]))
def drop(H, R_, tris, col, lobes=6, seed=0, tipx=.03, tipy=.10, tip=1.0, vox=None, foot=.10, more=None):
    """a drop of jelly that stands: a broad foot that flows out in lobes, a round body, a tip that leans"""
    f = Field((-R_ * 1.45, -R_ * 1.45, -.06 * H), (R_ * 1.45, R_ * 1.45, H * 1.25), vox or H * .021); f.ell((0, 0, .30 * H), (R_ * .97, R_ * .97, .40 * H)); f.ell((0, .01 * H, .56 * H), (R_ * .74, R_ * .74, .34 * H), .16 * H)
    if tip: f.chain([(0, .02 * H, .76 * H), (tipx * H * .5, tipy * H * .45, .93 * H), (tipx * H, tipy * H, 1.03 * H)], [R_ * .40, R_ * .20 * tip, R_ * .07 * tip], .10 * H)
    f.push(lambda X, Y, Z: ss(.30 * H, .0, Z) * R_ * foot * (.55 + .75 * np.sin(np.arctan2(Y, X) * lobes + seed) + .35 * np.sin(np.arctan2(Y, X) * (lobes // 2) + seed * 2)))
    if more: more(f)
    f.halve(2, 0.0, 1); return blob(f, tris, col, 1)
def jelly_paint(s, H, R_, deep, mid, light, core, hc=.34, wc=.20, a=.42, seed=0, foot=.8):
    """seen as if one saw into it: a heart that glows, deep colour round it, thin and light at the foot's edge and at the tip"""
    z = s.p[:, 2] / H; r = np.hypot(s.p[:, 0], s.p[:, 1]) / R_; n = s.normals(); q = fbm(s.p[:, 0] / H * 2.2 + seed, s.p[:, 1] / H * 2.2, z * 2.2, 2) - .5; an = np.arctan2(s.p[:, 1], s.p[:, 0])
    paint_(s, mid); dye(s, deep, np.clip(ss(.40, .74, z + q * .35) * ss(1.02, .80, z) * .9 + ss(.16, .06, z) * .35, 0, 1)); dye(s, light, np.maximum(ss(.88, 1.04, z), ss(.74, 1.08, r) * ss(.24, .02, z) * foot)); g = np.exp(-((z - hc - q * .16) / wc) ** 2) * (.70 + .30 * np.cos(an * 2 + 1.2)); dye(s, core, np.clip(g * 1.05, 0, 1)); s.a = 1 - np.clip(g, 0, 1) * (1 - a) - .16 * ss(.88, 1.04, z); return s
def settle(r, name, root=None, q=.02, at_=0.0, only=None):
    """like ground(), but the lowest q part of the corners (tips of fur, an ear) may sink in: the weight lies on the ground, not a hair"""
    Q, T = r.clips[name]; root = root or r.order[0]; n = len(Q)
    for f in range(n):
        if only and not only(f / max(1, n - 1)): continue
        z = np.quantile(r.posed(name, f)[:, 2], q); T[f, r.ix(root), 2] += at_ - z
def insect_wing(L, W, col='#dff6ff', tipc='#ffd6f2', root='amber', vein='#8a5fb8', nu=11, nv=6, bow=.10, cut=.16, r=.010, a=.62, veins=(.2, .5, .8)):
    """a wing standing out along +x from the nought, W deep (its fore edge to -y), face up: a rounded paddle with three veins. Colour in the sheet, veins as thin ribs"""
    U = np.linspace(0, 1, nu); net, Cc = [], []; fore = lambda u: -W * .34 * math.sin(min(1, u * 1.35 + .10) * math.pi / 2) * (1 - ss(.80, 1.0, u) * .75) * (.25 + .75 * ss(0, .3, u)); hind = lambda u: W * .66 * (ss(0, .55, u) ** .8 * .92 + .06) * math.sqrt(max(.0, 1 - max(0, (u - .62) / .38) ** 2.2)) * (1 - cut * math.exp(-((u - .42) / .07) ** 2)) + .004
    at_ = lambda u, v: V(u * L, lerp(fore(u), hind(u), v), bow * L * (math.sin(u * math.pi * .55) * .5 - u * u * .45) - .10 * W * (v - .2) ** 2)
    for u in U: net.append([at_(u, v) for v in np.linspace(0, 1, nv)])
    s = cloth(np.array(net), col, r * .7, col); u = np.tile(np.repeat(U, nv), 2); v = np.tile(np.linspace(0, 1, nv), nu * 2); dye(s, tipc, ss(.45, 1, u) * .8); dye(s, root, ss(.32, .02, u) * .75); dye(s, 'white', np.exp(-((v - .42) / .16) ** 2) * ss(.2, .5, u) * .5); s.a[:] = a; o = [s]
    for i, q in enumerate(veins): e = (.94, .97, .78)[i % 3]; o.append(pipe([at_(.02, .4) + V(0, 0, r * .3)] + [at_(e * t, lerp(.4, q, ss(0, .6, t))) + V(0, 0, r * .3) for t in (.3, .6, 1)], [r * 1.5, r * 1.1, r * .9, r * .5], 4, 7, vein, ends=(None, 'tip')))
    o.append(pipe([at_(t, .0) for t in (.0, .25, .5, .75, .97)], [r * 2.0, r * 1.7, r * 1.4, r * 1.1, r * .7], 5, 10, vein, ends=('round', 'round'))); return fuse(o)
# ================================================================ arms that go where one wants, at once (not only when the pose is solved)
def fk(p):
    r = p.r; G, P = {}, {}
    for b in r.order: par, h = r.bones[b][0], r.head[b]; m = p.R.get(b, np.eye(3)); t = p.t.get(b, 0); G[b] = m if par is None else G[par] @ m; P[b] = h + t if par is None else P[par] + G[par] @ (h - r.head[par] + t)
    return G, P
def world(p, b, M): G, _ = fk(p); par = p.r.bones[b][0]; p.R[b] = (G[par].T if par else np.eye(3)) @ M
def reach(p, chain, to, M=None, pole=(0, 0, -1), k=1.0):
    """the two-boned limb's end brought to a place in the world, k of the way (1 wholly), its hand turned M in the world"""
    r = p.r; up_, lo, ft = chain; G, P = fk(p); a = P[up_]; own = P[ft]; to = own + (np.asarray(to, float) - own) * k; l1, l2 = np.linalg.norm(r.head[lo] - r.head[up_]), np.linalg.norm(r.head[ft] - r.head[lo]); d = to - a; L = np.linalg.norm(d); q = min(max(L, abs(l1 - l2) + .02 * l1), (l1 + l2) * .995); n = unit(d); x = (l1 * l1 - l2 * l2 + q * q) / (2 * q); h = math.sqrt(max(1e-10, l1 * l1 - x * x)); ow = P[lo] - a; ow = ow - n * (ow @ n); pl = np.asarray(pole, float); pl = unit(pl - n * (pl @ n)) * k + (unit(ow) * (1 - k) if np.linalg.norm(ow) > 1e-5 else 0); o = unit(pl); K = a + n * x + o * h; E = a + n * q
    g1 = least(G[up_] @ (r.head[lo] - r.head[up_]), K - a) @ G[up_]; p.R[up_] = G[r.bones[up_][0]].T @ g1; g2 = least(g1 @ (r.head[ft] - r.head[lo]), E - K) @ g1; mid = r.bones[lo][0]; p.R[lo] = g1.T @ g2
    if M is not None: H = _slerp(g2 @ p.R.get(ft, np.eye(3)), np.asarray(M, float), k); p.R[ft] = g2.T @ H
def _slerp(A, B, k): D = A.T @ B; s = np.array([D[2, 1] - D[1, 2], D[0, 2] - D[2, 0], D[1, 0] - D[0, 1]]); n = np.linalg.norm(s); a = math.degrees(math.atan2(n / 2, (np.trace(D) - 1) / 2)); return A if n < 1e-6 else A @ about(s, a * k)
RA, LA = ('RightArm', 'RightForeArm', 'RightHand'), ('LeftArm', 'LeftForeArm', 'LeftHand')
def patch(t, o, d, w, h, col, thread='cream', turn_=0, off=.004, seed=0, st=3, thick=.004):
    """a patch sewn on: a crooked square lying on the skin with a few large stitches"""
    g = rng(seed); n = 4; X, Z = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n), indexing='ij'); j = g.uniform(-.07, .07, 4); P = np.stack([(X + j[0] * Z * 2) * w, X * 0, (Z + j[1] * X * 2) * h], -1).reshape(-1, 3); s = Skin.of(P, [(i * n + k, (i + 1) * n + k, (i + 1) * n + k + 1, i * n + k + 1) for i in range(n - 1) for k in range(n - 1)]); s, c = lay_on(t, s, o, d, off + thick, turn_); r = hit(t, o, d); nn = s.normals()
    if nn.mean(0) @ r[1] < 0: s.f = s.f[:, ::-1]; s.n = None
    paint_(s, col); L = [s]
    for (ax, sg) in ((0, 1), (0, -1), (1, 1), (1, -1)):
        for i in range(st):
            u = ((i + .5) / st - .5) * .86; a = V(sg * .42 * w, 0, u * h) if ax == 0 else V(u * w, 0, sg * .42 * h); e = V(sg * .60 * w, 0, u * h) if ax == 0 else V(u * w, 0, sg * .60 * h); q = Skin(np.array([a, e]), np.array([[0, 1, 1]])); q, _ = lay_on(t, q, o, d, off + thick * 2, turn_); L.append(pipe([q.p[0], q.p[1]], min(w, h) * .055, 4, 1, thread, ends=('flat', 'flat')))
    return fuse(L), c
def band(t, z, h, thick, col, c=(0, 0), n=22, tilt=(0, 0), off=.004, far=1.0, round_=.3):
    """a belt that lies on a skin at height z: h high; tilt: how much it slopes (x, y)"""
    A = np.arange(n) / n * TAU; R0 = []
    for a in A:
        d = V(math.cos(a), math.sin(a), 0); zz = z + tilt[0] * d[0] + tilt[1] * d[1]; q = [hit(t, V(c[0], c[1], zz + e * h) + d * far, -d) for e in (-.5, 0, .5)]; R0.append(max([float((k[0][:2] - np.array(c)) @ d[:2]) for k in q if k is not None] or [0]))
    R0 = np.array(R0); R0 = np.maximum(R0, (np.roll(R0, 1) + np.roll(R0, -1)) / 2); rows = []
    for e, o in ((-.5, -thick * .6), (-.5 + round_ * .4, thick), (.5 - round_ * .4, thick), (.5, -thick * .6)): rr = R0 + off + o; zz = z + e * h + tilt[0] * np.cos(A) + tilt[1] * np.sin(A); rows.append(np.stack([c[0] + np.cos(A) * rr, c[1] + np.sin(A) * rr, zz], 1))
    return loft(np.array(rows), col, (False, False))
def when(r, name, bone, at_=None):
    """when a blow lands: the moment the bone's point goes fastest, and when it is farthest forward (seconds)"""
    Q, T = r.clips[name]; at_ = r.tip[bone] if at_ is None else np.asarray(at_, float); o = []
    for f in range(len(Q)):
        G, P = {}, {}
        for i, b in enumerate(r.order): par = r.bones[b][0]; G[b] = Q[f, i] if par is None else G[par] @ Q[f, i]; P[b] = r.head[b] + T[f, i] if par is None else P[par] + G[par] @ (r.head[b] - r.head[par] + T[f, i])
        o.append(P[bone] + G[bone] @ (at_ - r.head[bone]))
    o = np.array(o); v = np.linalg.norm(np.diff(o, axis=0), axis=1) * 30; print('    %s: %s fastest %.1f m/s at %.2f s, farthest forward %.2f m at %.2f s, lowest %.2f at %.2f s' % (name, bone, v.max(), (v.argmax() + .5) / 30, -o[:, 1].min(), o[:, 1].argmin() / 30, o[:, 2].min(), o[:, 2].argmin() / 30)); return o
def follow(W, s, k):
    """k goes with the skin s beneath it, corner by corner: the weights of the nearest corner"""
    return W[:, np.array([int(((s.p - q) ** 2).sum(1).argmin()) for q in k.p])]
def place(p, b, to, M=None, k=1.0):
    """a loose thing's bone set at a place in the world"""
    r = p.r; G, P = fk(p); par = r.bones[b][0]; rest = r.head[b] - r.head[par]; own = G[par].T @ (np.asarray(to, float) - P[par]) - rest; p.t[b] = lerp(p.t.get(b, np.zeros(3)), own, k)
    if M is not None: p.R[b] = G[par].T @ M
def lay(r, name, root, soft=.02, t0=.45, t1=.7, at_=0.0):
    """the fallen body is let down (or lifted) until all but the soft part of it lies on the ground; the correction comes in between t0 and t1, so it starts as it stood"""
    Q, T = r.clips[name]; n = len(Q)
    for f in range(n):
        k = float(ss(t0, t1, f / (n - 1)))
        if k: T[f, r.ix(root), 2] += (at_ - np.quantile(r.posed(name, f)[:, 2], soft)) * k
def not_under(r, name, root='root', soft=.03, deep=.0):
    """where a pose sinks into the ground, the whole is lifted out of it"""
    Q, T = r.clips[name]
    for f in range(len(Q)): T[f, r.ix(root), 2] += max(0.0, -deep - float(np.quantile(r.posed(name, f)[:, 2], soft)))
def part(r, new, old, t0, t1, air=False):
    """a movement cut out of another (seconds). The game plays a leap in two: `windup`, which it holds, then the leap itself from the moment it leaves the ground. air: the game lifts it, so what the clip lifts it is taken away again"""
    Q, T = r.clips[old]; a, z = int(round(t0 * 30)), min(len(Q), int(round(t1 * 30)) + 1); r.clips[new] = (Q[a:z].copy(), T[a:z].copy())
    if air:
        T = r.clips[new][1]
        for f in range(len(T)): T[f, 0, 2] -= max(0.0, float(r.posed(new, f)[:, 2].min()))
    print('  %-10s %.2f s, cut out of %s' % (new, (z - a - 1) / 30, old))
