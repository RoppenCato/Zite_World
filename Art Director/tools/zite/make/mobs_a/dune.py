"""What the creatures of Goldsands share.  from dune import *   (brings foe, man, many, and out of mobs_b/aid the signs and chained())
    shell(side, L, W, H, ...)         half a beetle's wing case: an egg's quarter with ribs, hinge at the nought, back along +y; its painted seams
    sun(r, thick, n)                  a carved sun disc, axis along x, the same after every n-th part of a turn
    feathers(L, W, rows, cols)        a stretched wing of painted feathers in tiers, root at the nought, out along +x, hanging along +y: [(skin, 0 near the body .. 1 its tip), ...]
    wraps(t, z0, z1, n, ...)          bandages wound round a body: bands that lie on it, crooked, no two alike, light in the gaps
    strip(P, w, col)                  a loose end of cloth along P, its root 0 .. tip 1 in .u"""
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mobs_b'))
from foe import *; from many import *; from man import *; import foe, man
from aid import lay as sign_on, stroke, moon, star, curl, dot, sign, gem_eye, chained, fastest, near as near_ix, aim_face, fan_
from aid import ring as hoop, shine as spark
from foe import near, ring, shine
from mathutils import Vector as Vec
S_ = lambda u, a=0.0: math.sin(TAU * (u + a))
LAPIS, LAP2, LAP0, TURQ, CORAL, SAND, IVORY, IVO2, GLOW = '#2b57d9', '#6fa4ff', '#23309a', '#2fd8cc', '#ff6a4d', '#f6cf86', '#fbeccb', '#e2bf93', '#5ffbe8'
def shell(x, L, W, H, thick=.022, ribs=4, col=LAPIS, lite=LAP2, dark=LAP0, trim='gold', round_=1.0, nu=11, nv=9, down=104, point=.72):
    """x 1 left, -1 right"""
    U = np.linspace(0, 1, nu); T = np.radians(np.linspace(0, down, nv)); f = lambda u: np.clip(1 - np.abs(2 * u ** point - 1) ** 2.5, 0, 1) ** .5 * .94 + .06; net = []
    for u in U:
        r = f(u); row = []
        for i, t in enumerate(T): k = 1 + .030 * math.cos(i / (nv - 1) * ribs * TAU) * ss(0, .15, u) * ss(1, .8, u); row.append((x * (W * r * math.sin(t) * k + .004), L * u + .05 * L * math.sin(t) * u, H * r * (math.cos(t) * k) + H * .05 * math.cos(t) - H * .10 * u))
        net.append(row)
    s = cloth(np.array(net), col, thick); n = len(s.p); m = nu * nv; u = np.tile(np.repeat(U, nv), n // m + 1)[:n]; v = np.tile(np.tile(np.linspace(0, 1, nv), nu), n // m + 1)[:n]; s.gu = u, v
    if x < 0 and s.p[s.f[0]].size: pass
    dye(s, lite, np.exp(-((v - .28) / .20) ** 2) * ss(.02, .25, u) * ss(.75, .4, u) * .75); dye(s, dark, np.maximum(ss(.62, .95, v), ss(.7, 1, u)) * .8); return s
def sun(r=.27, thick=.13, n=8, col='gold', inlay=(LAPIS, CORAL), core='#ff7a3c', tris=0):
    """its axis along x"""
    h = thick / 2; d = turn([(0, -h * .5), (r * .62, -h * .5), (r * .74, -h * .55), (r * .80, -h), (r * .96, -h), (r, -h * .5), (r, h * .5), (r * .96, h), (r * .80, h), (r * .74, h * .55), (r * .62, h * .5), (0, h * .5)], n * 3, col); q = np.hypot(d.p[:, 0], d.p[:, 1]); dye(d, '#d9782e', ss(r * .78, r * .70, q) * .75); d = metal(d, 'gold', (q > r * .77).astype(float)); o = [d]
    for sg in (1, -1):
        for i in range(n):
            a = i / n * TAU; w = TAU / n; P = lambda b, k: (math.cos(b) * r * k, math.sin(b) * r * k); tri = slab([(x_, z_) for x_, z_ in ((P(a - w * .30, .33)), (P(a + w * .30, .33)), (P(a, .74)))], h * .55, .006, 'gold'); tri = metal(tri, 'gold'); o.append(at(tri, (0, 0, sg * h * .55), (90, 0, 0)))
            b = a + w / 2; g = ball((*P(b, .60), sg * h * .52), (r * .072, r * .072, h * .30), inlay[i % 2], 7, 4); g.a[:] = .75; o.append(g)
        c = ball((0, 0, sg * h * .5), (r * .27, r * .27, h * .55), core, n * 2, 6); dye(c, '#ffe27a', ss(r * .18, 0, np.hypot(c.p[:, 0], c.p[:, 1]))); c.a[:] = .22; o.append(c); o.append(at(metal(turn([(r * .26, -.01), (r * .34, -.01), (r * .34, .012), (r * .26, .012), (r * .26, -.01)], n * 2, 'gold'), 'gold'), (0, 0, sg * h * .55)))
    for i in range(n * 2): a = (i + .5) / n / 2 * TAU; o.append(at(metal(box((.035, thick * .8, r * .06), .0), 'gold'), (math.cos(a) * r * 1.01, math.sin(a) * r * 1.01, 0), R(0, 0, 0) @ aim((math.cos(a), math.sin(a), 0), (0, 0, 1))))
    return at(fuse(o), (0, 0, 0), (0, 90, 0))
def feathers(L, W, rows=((9, .34, LAPIS, LAP2), (8, .62, TURQ, '#b8fff0'), (6, 1.0, 'gold', '#fff0b0')), x=1, arm=CORAL, lift=.10, a=1.0, sweep=.35, th=.012):
    """a wing out along +x from the nought, its feathers hanging toward +y; near rows lie on far ones"""
    o = []; top = lambda u: V(u * L, -.10 * W * math.sin(u * math.pi) + sweep * W * u ** 2.2, lift * L * math.sin(u * math.pi * .8))
    for k, (n, ln, c, tp) in enumerate(rows):
        for i in range(n):
            u = (i + .5) / n; l_ = W * ln * (.62 + .50 * math.sin(math.pi * (u ** .8) * .86)); w = L / n * 1.5; f = leaf(l_, w, c, .10, .16, 4, tp, .62, 0, th); an = 180 - lerp(4, 62, u ** 1.5); f = at(f, top(u) + V(0, 0, -.012 * k - .001 * i), R(0, 0, an)); f.a[:] = a; o.append((f, u))
    P = [top(u) for u in np.linspace(0, 1, 7)]; o.append((metal(pipe(P, [W * .07, W * .075, W * .07, W * .06, W * .05, W * .04, W * .02], 6, 9, 'gold'), 'gold'), None)); 
    if x < 0: o = [(mirror(f), u) for f, u in o]
    return o
def strip(P, w, col=IVORY, thick=.010, under=None, seg=6, up=(0, 0, 1), ragged=True):
    w = np.broadcast_to(np.atleast_1d(w), (len(P),)) if np.ndim(w) == 0 or len(np.atleast_1d(w)) == 1 else w; s = lock(P, list(w), [thick] * len(P), up, col, under, seg, .1, 6); A = np.array(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); j = ((s.p[:, None] - A[None]) ** 2).sum(2).argmin(1); s.u = d[j] / d[-1]; return s
def wraps(t, rings_, col=IVORY, col2=IVO2, seed=0, thick=.010, n=20, off=.002, miss=()):
    """rings_: [(centre (x, y), z, h high, tilt (x, y)), ...]"""
    g = rng(seed); o = []
    for i, (c, z, h, tl) in enumerate(rings_):
        if i in miss: continue
        b = band(t, z, h, thick * g.uniform(.7, 1.25), mix(C(col), C(col2), np.array(g.uniform(0, .75))), c, n, tl, off, 1.0, .5); streaks(b, col2, seed + i, 2, 18, .35); o.append(b)
    return o
def inlay_eye(w=.12, col=LAPIS, a=1.0):
    """the painted eye of the old kings, by our own hand: an almond, a brow, a curl"""
    k = w; return fuse([stroke([(-.55 * k, 0), (-.2 * k, .20 * k), (.2 * k, .20 * k), (.62 * k, .02 * k)], [.05 * k, .10 * k, .10 * k, .04 * k], col, a), stroke([(-.55 * k, 0), (-.1 * k, -.17 * k), (.25 * k, -.12 * k), (.95 * k, -.06 * k)], [.05 * k, .08 * k, .09 * k, .05 * k], col, a), stroke([(-.6 * k, .28 * k), (0, .46 * k), (.75 * k, .28 * k)], [.05 * k, .12 * k, .04 * k], col, a)])
# ---------------------------------------------------------------- people of the sand
def D0(side): return V(0, -1, 0) if side == 'Left' else unit(V(-.340, -.940, 0))
def E0_(side): return V(1, 0, 0) if side == 'Left' else unit(V(-.940, .340, 0))
def grip(side, d, e=(0, 0, 1)):
    """how the hand is turned (in the world) for what it holds to point along d, its edge as near e as may be"""
    d0, e0 = D0(side), E0_(side); d = unit(np.asarray(d, float)); e = np.asarray(e, float); e = e - d * (e @ d); e = unit(e) if np.linalg.norm(e) > 1e-4 else unit(np.cross(d, V(0, 1, .1))); return np.stack([d, e, np.cross(d, e)], 1) @ np.stack([d0, e0, np.cross(d0, e0)], 1).T
def skirt(m, z0, z1, r0, r1, a0=-180, a1=180, n=22, k=6, col=CORAL, back=None, thick=.014, fold=.02, folds=9, sq=.82, c=(0, 0), top=None, legs=.8, seed=0, flare=1.3, under='Hips', rear=1.0, rows=None):
    """cloth hanging round the hips from height z0 down to z1, from a0 to a1 degrees (0 the front, 90 his left); its weights: it goes with the thighs"""
    A = np.radians(np.linspace(a0, a1, n)); net = []; g = rng(seed); ph = g.uniform(0, 6)
    for v in (np.linspace(0, 1, k) if rows is None else rows):
        r = lerp(r0, r1, v ** flare); net.append([(c[0] + math.sin(a) * (r + fold * v * math.sin(a * folds + ph)), c[1] - math.cos(a) * (r + fold * v * math.sin(a * folds + ph)) * sq, lerp(z0, z1, v) + .012 * math.sin(a * 3 + ph) * v) for a in A])
    s = cloth(np.array(net), col, thick, back); v = np.clip((z0 - s.p[:, 2]) / max(1e-6, z0 - z1), 0, 1); l = ss(-.09, .09, s.p[:, 0] - c[0]); w = ss(0, 1, v * 1.1) * legs * (1 - (1 - rear) * ss(1.0, 2.2, np.abs(np.arctan2(s.p[:, 0] - c[0], c[1] - s.p[:, 1])))); W = m.share(s, {under: 1 - w, 'LeftUpLeg': w * l, 'RightUpLeg': w * (1 - l)}); s.v = v; s.net = np.array(net); return s, W
def flags(s, W, w=.06, h=.08, cols=('gold', TURQ), row=-1, every=1, off=.006):
    """a hem of little pennants along the net's last row: [(skin, weights)]"""
    N = s.net[row][::every]; o = []
    for i in range(len(N) - 1):
        a, b_ = N[i], N[i + 1]; c = (a + b_) / 2; d = unit(b_ - a); out = unit(np.cross(d, V(0, 0, 1))); out = out if out @ (c * [1, 1, 0]) > 0 else -out; q = np.linalg.norm(b_ - a); P = [a, b_, c - V(0, 0, h)]; P = [p + out * off for p in P] + [p - out * off for p in P]; f = [(0, 2, 1), (3, 4, 5), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]; k = Skin(np.array(P), np.array(f)); n = np.cross(k.p[2] - k.p[0], k.p[1] - k.p[0])
        if n @ out < 0: k.f = k.f[:, ::-1]
        k = paint_(crisp(k, 20), cols[i % len(cols)]); o.append((k, near(W, s, c)[:, None].repeat(len(k.p), 1)))
    return o
def sash(m, z, r, h=.10, col=TURQ, sq=.80, c=(0, 0), tilt=8, n=18, col2=None):
    """a broad cloth wound twice round the waist"""
    o = []
    for i, (dz, k, a) in enumerate(((.0, 1.0, tilt), (.35 * h, .97, -tilt * .8), (-.35 * h, 1.0, tilt * .3))): q = turn([(r * .90, -h * .34), (r * k * 1.05, -h * .26), (r * k * 1.10, 0), (r * k * 1.05, h * .26), (r * .90, h * .34)], n, col if i != 1 or col2 is None else col2, (1, sq)); streaks(q, tone(C(col), .78), i, 2, 16, .4); o.append(at(q, (c[0], c[1], z + dz), (a * .4, a, 0)))
    return fuse(o)
def hanging(m, bones, P, w, col, tip=None, thick=.012, seg=7, up=(0, -1, 0)):
    """an end of cloth on a chain of bones made along P (the bones are made here): (skin, weights)"""
    P = [np.asarray(q, float) for q in P]; n = len(bones); s = lock(P, w, [thick] * len(P), up, col, tip, seg, .12, 6); A = np.array(P); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); d = d / d[-1]; T = np.array([d[int(((A - q) ** 2).sum(1).argmin())] for q in s.p])
    j = ((s.p[:, None] - np.array([spline(A, t) for t in np.linspace(0, 1, 31)])[None]) ** 2).sum(2).argmin(1) / 30; k = j * n - .5; W = {}
    for i, b in enumerate(bones): W[b] = np.clip(1 - np.abs(k - i), 0, 1) + (k < 0) * (i == 0) + (k > n - 1) * (i == n - 1)
    return s, m.share(s, W)
def chain_on(m, bones, parent, P):
    P = np.array(P, float); n = len(bones); Q = [spline(P, i / n) for i in range(n + 1)]; up = parent
    for i, b in enumerate(bones): m.bone(b, up, Q[i], Q[i + 1], .03); up = b
def dangle(p, bones, u, amp=6, turns=1, lag=.12, fwd=0.0, side=0.0):
    """ends of cloth swing after the body; fwd: thrown back by its going (degrees), side: aside"""
    for i, b in enumerate(bones): p.rot(b, fwd * (1 if i == 0 else .35) + amp * S_(u * turns, -lag * i), 0, side * (1 if i == 0 else .3) + amp * .7 * S_(u * turns, .25 - lag * i))
def upright(p, bone, k=1.0):
    """a hanging thing's bone kept hanging straight, whatever carries it"""
    G, _ = foe.fk(p); par = p.r.bones[bone][0]; p.R[bone] = foe._slerp(np.eye(3), G[par].T, k) @ p.R.get(bone, np.eye(3))
def saber(L=.80, w=.062, curve=.20, hilt='gold', steel='steel', gem_='#ff5a3c', guard=.085, ribbon=None):
    """a broad curved blade, grip at the nought, its edge to +x"""
    r = [(.075, -.50, .44, .0085), (.20, -.46, .50, .0095), (.42, -.46, .62, .0100), (.62, -.40, .86, .0100), (.74, -.10, .95, .0085), (.88, .18, .66, .006), (1.0, .28, .30, .003)]; b_ = blade([(max(.075, z * L), a * w, c * w, t) for z, a, c, t in r], None, .30, steel); b_.p[:, 0] -= curve * L * (np.clip(b_.p[:, 2] / L, 0, 1) ** 2); o = [b_]
    o.append(metal(pipe([(-guard, 0, .035), (-guard * .55, 0, .055), (0, 0, .062), (guard * .55, 0, .055), (guard, 0, .090)], [.012, .016, .021, .016, .012], 6, 8, hilt), hilt)); o.append(pipe([(0, 0, -.075), (0, 0, .055)], [.018, .021], 7, 3, 'darkleather')); o.append(metal(pipe([(0, 0, -.070), (.012, 0, -.105), (.034, 0, -.118)], [.022, .021, .010], 6, 4, hilt), hilt)); g_ = ball((0, -.019, .060), (.014, .010, .014), gem_, 7, 5); g_.a[:] = .3; o.append(g_); return fuse(o)
def spun(p, deg, up=0.0):
    """the whole figure, feet and all, turned about where it stands (degrees, to its left) and lifted"""
    from rig import rz as _rz
    M = _rz(deg); h = p.r.head['Hips']; c = h + p.t.get('Hips', 0); p.t['Hips'] = M @ c + V(0, 0, up) - h; p.R['Hips'] = M @ p.R.get('Hips', np.eye(3)); p.ik = [(a, M @ b + V(0, 0, up), M @ F, M @ k) for a, b, F, k in p.ik]
def raised(m, dz):
    """soles: every joint lifted by dz before anything is made on them; what the foot's own space below is, is sole"""
    for d in (m.J, m.head, m.tip): [d.__setitem__(k, np.asarray(v, float) + V(0, 0, dz)) for k, v in d.items()]
    m.bones = {k: (a, None if h is None else np.asarray(h, float) + V(0, 0, dz)) for k, (a, h) in m.bones.items()}
class Bow:
    """a bow in the left hand with its string, its limbs that bend and an arrow; line: its shape [(x, z)] from the middle up; the bones bowA bowB nock arrow are made here"""
    def __init__(b, m, line, rad, st, arrow_, quiver=None, string='#ffd0f4'):
        b.m, b.st = m, st; b.h = line[-1][1]; b.bo = m.hold(ball((0, 0, 0), .001), 'Left').p.mean(0); b.X, b.Y, b.Z = V(1, 0, 0), V(0, 0, 1), V(0, -1, 0); P = b.P = lambda x, z, y=0: b.bo + b.X * x + b.Z * z + b.Y * y; h = b.h
        m.bone('bowA', 'LeftHand', P(.0, .10), P(-.05, h * .85), .02); m.bone('bowB', 'LeftHand', P(.0, -.10), P(-.05, -h * .85), .02); m.bone('nock', 'LeftHand', P(st, 0), P(st + .05, 0), .01); m.bone('arrow', 'LeftHand', P(st, 0, .018), P(st + .66, 0, .018), .01); b.line, b.rad, b.arr, b.string = line, rad, arrow_, string
        b.A0 = P(st, 0, .018); b.pinch = m.J['RightHand'] + V(-.098, -.020, -.030) * m.S * m.big; b.quiver = quiver
    def make(b):
        """its skins, when every bone is there"""
        m, line, rad, st, P, h = b.m, b.line, b.rad, b.st, b.P, b.h; full = [(x, z) for x, z in line[::-1]] + [(x, -z) for x, z in line[1:]]; b.wood = pipe([P(x, z) for x, z in full], rad[::-1] + rad[1:], 7, len(full) * 3, 'wood', flat=.72, up=(0, 0, 1)); b.zb = (b.wood.p - b.bo) @ b.Z; b.parts = [(b.wood, b.limbs(b.wood))]
        for e, bn in ((h, 'bowA'), (-h, 'bowB')): s = pipe([P(st, e), P(st, 0)], .0065, 4, 8, b.string, ends=(None, None)); s.a[:] = .10; t = np.abs((s.p - b.bo) @ b.Z) / h; b.parts.append((s, m.share(s, {bn: t, 'nock': 1 - t})))
        ar = at(b.arr, b.A0, aim(b.X, b.Y)); b.parts.append((ar, 'arrow')); return b.parts
    def limbs(b, k): z = (k.p - b.bo) @ b.Z; a = ss(.05, .20, z); c = ss(-.05, -.20, z); return b.m.share(k, {'LeftHand': 1 - a - c, 'bowA': a, 'bowB': c})
    def __call__(b, p, d=0.0, a=0.0, grab=0.0, point=(0, 0, -1)):
        """d 0..1 how far the string goes with the right hand; a 1: the arrow lies on the string; grab 1: it hangs in the right hand; pointing so in the world; else it is in the quiver"""
        m = b.m; G, P = foe.fk(p); L, Rr = G['LeftHand'], G['RightHand']; H0, HR = m.head['LeftHand'], m.head['RightHand']; e1 = L.T @ (P['RightHand'] + Rr @ (b.pinch - HR) - P['LeftHand']) + H0; n = lerp(m.head['nock'], e1, d); [q.pop(k, None) for q in (p.R, p.t) for k in ('nock', 'arrow', 'bowA', 'bowB')]; p.t['nock'] = n - m.head['nock']; bn = 11 * min(1, np.linalg.norm(n - m.head['nock']) / .35); p.turn('bowA', (0, 0, 1), -bn); p.turn('bowB', (0, 0, 1), bn); d0 = V(1, 0, 0); on = n + V(0, 0, .018); dr = unit(b.P(.02, .012, .026) - on)
        if a <= 0 and grab <= 0: O_, D_, bone = b.quiver; M = L.T @ G[bone]; p.R['arrow'] = M @ least(d0, D_); p.t['arrow'] = L.T @ (P[bone] + G[bone] @ (O_ - m.head[bone]) - P['LeftHand']) + H0 - b.A0; return
        w = float(np.clip(a, 0, 1)); Mh = least(d0, unit(lerp(unit(L.T @ V(*point)), dr, w))); p.R['arrow'] = least(d0, dr) if w >= 1 else Mh; p.t['arrow'] = lerp(e1, on, w) - b.A0
    def shot(b, p, s, t_grab, t_nock, t_rel):
        d = float(ss(t_nock - .02, t_nock + .05, np.array(s))) if s < t_rel else 0.0
        if s >= t_rel: b(p); r = s - t_rel; p.t['nock'] = V(-.05 * math.exp(-r * 14) * math.cos(r * 70), 0, 0)
        elif s < t_grab: b(p)
        else: b(p, d, float(ss(t_nock - .10, t_nock, np.array(s))), 1.0)
def arrow(L=.66, col=CORAL, shaft='#8a5a3a', head='gold'):
    """an arrow, its nock at the nought, along z"""
    o = [pipe([(0, 0, 0), (0, 0, L - .06)], .0075, 5, 2, shaft), metal(horn([(0, 0, L - .075), (0, 0, L - .04), (0, 0, L)], .022, 5, head, 2), head)]
    for i in range(3): a = i / 3 * TAU; o.append(at(slab([(0, .02), (.032, .0), (.032, .10), (0, .15)], .005, .001, col), (0, 0, 0), (90, 0, math.degrees(a))))
    return fuse(o)
def lie(d, n):
    """a leaf or feather (made along -y, its face up) laid along d with its face to n"""
    d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d)); return np.stack([np.cross(-d, n), -d, n], 1)
# ---------------------------------------------------------------- the wrapped dead
def winding(t, c, d, h, thick=.012, col=IVORY, col2=IVO2, tilt=0.0, roll=0.0, n=14, off=.002, seed=0, rmax=.4, grow=1.0):
    """one turn of bandage round the axis d through c, laid on the skin (tree t) and slanted by tilt degrees (towards roll)"""
    d = unit(d); _, x, y = foe.frame_of(d); A = np.arange(n) / n * TAU; M = np.stack([x, y, np.cross(x, y)], 1); sg = 1 if M[:, 2] @ d > 0 else -1; T_ = math.tan(math.radians(tilt)); R0 = []
    up_ = [T_ * math.cos(a - math.radians(roll)) for a in A]
    for a, k in zip(A, up_):
        w = unit(x * math.cos(a) + y * math.sin(a) + d * k); best = 0
        for e in (-.5, 0, .5):
            q = t.ray_cast(Vec(np.asarray(c, float) + d * h * e), Vec(w)); best = max(best, q[3] if q[0] is not None and q[3] < rmax else 0)
        R0.append(best)
    R0 = np.array(R0); m_ = np.median(R0[R0 > 0]) if (R0 > 0).any() else .05; R0 = np.where(R0 <= 0, m_, np.minimum(R0, m_ * 1.7)); R0 = np.maximum(R0, (np.roll(R0, 1) + np.roll(R0, -1)) / 2); rows = []
    for e, o in ((-.5, -thick * .5), (-.40, thick), (.40, thick * .7), (.5, -thick * .5)): rows.append(np.array([np.asarray(c, float) + unit(x * math.cos(a) + y * math.sin(a) + d * k) * (r_ * grow + off + o) + d * h * e for a, k, r_ in zip(A, up_, R0)]))
    s = loft(np.array(rows if sg > 0 else rows[::-1]), mix(C(col), C(col2), np.array(rng(seed).uniform(0, .8))), (False, False)); streaks(s, col2, seed, 2, 16, .35); return s
def wound(m, t, A, B, hs, n=12, tilt=12, seed=0, bones=None, tau=.02, gap=.12, thick=.012, miss=(), grow=1.0, col=IVORY, col2=IVO2):
    """a limb wound from A to B with bandages about hs high, now and then a gap where the light within shows: [(skin, weights)]"""
    g = rng(seed); L = float(np.linalg.norm(np.asarray(B, float) - A)); z = 0; o = []; i = 0
    while z < L - hs * .3:
        h = hs * g.uniform(.8, 1.25); c = lerp(np.asarray(A, float), np.asarray(B, float), min(1, (z + h / 2) / L))
        if i not in miss: k = winding(t, c, np.asarray(B, float) - A, h, thick * g.uniform(.8, 1.3), col, col2, tilt * g.uniform(.5, 1.3) * (-1) ** i, g.uniform(0, 360), n, .002, seed * 17 + i, .4, grow); o.append((k, m.weigh(k.p, bones, tau) if not isinstance(bones, str) else bones))
        z += h * (1 + g.uniform(-.06, gap * 2)); i += 1
    return o
def striped(f, bands, thick=.02, back=None, e=.0012, more=()):
    """a net of cloth with stripes that have sharp edges: f(v) gives the row at v; bands: [(v where it begins, colour), ...], the last begins at 1 and is None; more: extra rows between. .v is where each corner lies"""
    B = [v for v, _ in bands]; R_ = sorted([v + (e if i == 0 else -e) for a, z in zip(B, B[1:]) for i, v in enumerate((a, z))] + [v for v in more if min(abs(v - b) for b in B) > .01]); net = np.array([f(min(1, max(0, v))) for v in R_], float); s = cloth(net, bands[0][1], thick, back); j = np.array([int(((net - q) ** 2).sum(2).min(1).argmin()) for q in s.p]); s.v = np.array(R_)[j]
    c = np.array([C([k for b, k in bands if k is not None and b <= v + 1e-6][-1]) for v in s.v]); keep = s.c.copy(); s.c = c if back is None else np.where((np.abs(keep - C(back)).sum(1) < 1e-3)[:, None], keep, c); s.net = net; return s
def mask_grid(MC, W, H_, dep=.125, nose=.050, u=(-1, 1), v=(.95, -.425), n=(19, 17), thick=.016, col='gold', brow=0.0, jawline=.40):
    """the golden face of the old kings: (skin, where(u, v, out)); u across -1..1, v 1 the brow .. -1 the chin; sizes as the sand spirit's (.185 wide)"""
    k = W / .185
    def face(u, v, d=0.0):
        w = W * (1 - jawline * max(0, -v) ** 2.0 - .10 * max(0, v) ** 2); a = u * 1.05; g_ = lambda x, c, s_: math.exp(-((x - c) / s_) ** 2); de = dep * k * (1 - .10 * abs(v) ** 2)
        h = nose * g_(u, 0, .13) * ss(.34, -.02, v) * ss(-.24, -.10, v) + .012 * g_(u, 0, .10) * ss(.5, .3, v) * ss(-.0, .2, v)
        h += (.018 + brow) * g_(abs(u), .42, .22) * g_(v, .40 - .10 * (abs(u) - .4) + 4 * brow * (abs(u) - .4), .09) - .022 * g_(abs(u), .40, .20) * g_(v, .19, .11) + .014 * g_(abs(u), .52, .22) * g_(v, -.12, .20)
        h += .020 * g_(u, 0, .20) * g_(v, -.375, .045) + .022 * g_(u, 0, .16) * g_(v, -.50, .05) + .020 * g_(u, 0, .22) * g_(v, -.82, .16); return MC + V(math.sin(a) * w * 1.12, -math.cos(a) * de - h * k - d, v * H_)
    s = cloth(np.array([[face(a, b) for a in np.linspace(*u, n[0])] for b in np.linspace(*v, n[1])]), col, thick); return s, face
def spot(m, name, parent, at_):
    """a bone that carries nothing: where the game lets an effect begin. It looks for hand_r hand_l tip mouth chest (mob_fig.gd)"""
    at_ = np.asarray(at_, float); m.bone(name, parent, at_, at_ + V(0, 0, .04), .001)
    if hasattr(m, 'noskin'): m.noskin.add(name)
