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
