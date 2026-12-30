"""The crystals at the top of the Dawn Stair (Robin, 2026-12-30: the little dragon; the place is Roland, GD's page additions.md, part 6): the great one that opens like a flower, three small ones that want fire, frost and thunder, and an egg shell.
    python tools/zite/bl.py tools/zite/make/nature/dawn_stair.py [names] [trial]
Each has two meshes in one file, `dead` and `lit`: the game shows the one or the other. The great one stands on bones: movements `closed` (goes round), `open` (once, 4.5 s), `opened` (goes round); marks `heart` (where something small falls out) and `light`."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goldsands as G
from high import *
from grow2 import *
from rig import Rig, S, key, bump
LIT = ('#7a34d0', '#f04aa8', '#ff9440', '#ffc75a', '#a8f0ff'); DEAD = ('#4a3f7c', '#6f5f9c', '#8f7fb0', '#a99cc4', '#bdb4d2')
FIRE, FROST, THUNDER = (('#9a1638', '#e83a2a', '#ff7a22', '#ffc23e'), ('#4a2c4c', '#6e4256', '#8a5a62', '#a27a76')), (('#2a50d0', '#2f9cf0', '#62d8ff', '#c4f6ff'), ('#4c5684', '#6a769c', '#8b98b4', '#a8b4c8')), (('#4a22c0', '#8a44f8', '#c878ff', '#ffe070'), ('#443c6c', '#5f5686', '#7c72a0', '#948aae'))
def tint(s, u, cols, seed=0, a=(1, 1), odd=.05):
    """flat faces, each its own tone, coloured along u (0 foot .. 1 tip)"""
    k = s.f.ravel(); u = np.asarray(u)[k]; s.facet(); n = len(s.f); g = rng(seed); uu = np.repeat(np.clip(u.reshape(-1, 3).mean(1) + g.normal(0, .07, n), 0, 1), 3); uu = .5 * uu + .5 * np.clip(u, 0, 1); L_ = np.array([lab(C(c)) for c in cols]); q = np.stack([np.interp(uu, np.linspace(0, 1, len(cols)), L_[:, i]) for i in range(3)], 1); q[:, 0] += np.repeat(g.uniform(-odd, odd, n), 3); s.c = unlab(q); s.a = lerp(a[0], a[1], uu); s.n = None; s.normals(); return s
def shard(P, r, n=6, seed=0, twist=0, base=.62):
    """a long crystal along the points P: flat sides, a skew tip"""
    P = [np.asarray(p, float) for p in P]; s = pipe(P, [r * base, r, r * .92, r * .62, .001], n, 5, '#ffffff', ends=('flat', 'tip'), twist=twist, bump=lambda t, a: .07 * np.sin(a * 2 + seed)); d = P[-1] - P[0]; s.u = np.clip((s.p - P[0]) @ d / (d @ d), 0, 1); return s
def kid(s): o = copy(s); o.u = s.u.copy(); return o
def two(shape, seed, lit, dead, al, ad=(1, .95)): return tint(kid(shape), shape.u, lit, seed, al), tint(kid(shape), shape.u, dead, seed, ad, .035)
# ---------------------------------------------------------------- the feet they stand on
def foot(r, h, seed, tris, sign=None):
    """a low round of the desert's stone, worn by feet, with a ring of turquoise let in and the sign of what it wants"""
    b = hewn([((0, 0, h * .30), (r, r * .97, h * .62), (0, 0, 10), seed), ((r * .30, r * .55, h * .1), (r * .62, r * .5, h * .5), (3, 2, 30), seed + 1), ((-r * .55, -r * .30, h * .05), (r * .60, r * .55, h * .5), (-2, 3, -20), seed + 2), ((r * .5, -r * .4, .0), (r * .55, r * .55, h * .46), (2, -3, 14), seed + 3)], tris, G.LAY[3], .09 * r / 1.0, .05, .04, G.SLIT, None, .5, 30, None, seed, 8, -.3, (.82, .98)); b.normals(); dye(b, G.LAY[1], ss(h * .30, -.1, b.p[:, 2]) * .55); dye(b, G.SLIT, ss(.6, 1, b.n[:, 2]) * .45); return b
def carve(b, L, col, a, r_=.03):
    """lines of light let into the stone: L [[(x, y) ..] ..] seen from before; they lie on what is there"""
    hit = onto(b); o = []
    for P in L:
        q = [hit((x, y, 9), (0, 0, -1)) for x, y in P]; q = [p[0] + V(0, 0, .012) for p in q if p is not None]
        if len(q) > 1: o.append(pipe(q, r_, 4, len(q) * 2, col, ends=('round', 'round'), flat=.55))
    for s in o: s.a[:] = a
    return o
def sign(kind, y, k):
    if kind == 'fire': return [[(x * k, y + z * k) for x, z in P] for P in ([(-.5, -.5), (-.62, -.05), (-.32, .30), (-.28, .75), (.12, .35), (.20, 1.0), (.58, .30), (.60, -.15), (.42, -.5), (0, -.65), (-.5, -.5)], [(-.12, -.42), (-.16, -.12), (.08, .12), (.20, -.15), (.10, -.42)])]
    if kind == 'frost': return [[(math.sin(a) * t * k, y + .05 * k + math.cos(a) * t * k) for t in (-.8, 0, .8)] for a in np.radians((0, 60, 120))] + [[(math.sin(a) * .42 * k + math.sin(a + s_ * .85) * .32 * k, y + .05 * k + math.cos(a) * .42 * k + math.cos(a + s_ * .85) * .32 * k), (math.sin(a) * .42 * k, y + .05 * k + math.cos(a) * .42 * k)] for a in np.radians(range(0, 360, 60)) for s_ in (1, -1)]
    return [[(x * k, y + z * k) for x, z in ((.30, .95), (-.42, .02), (.06, .02), (-.28, -.85), (.46, .22), (.0, .22), (.30, .95))]]
def ringp(r, n=40, wob=0): return [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, TAU, n)]
def small(kind, shapes, cols, seed, al):
    """(the lit one, the dead one)"""
    b = foot(1.12, .52, seed, 620); d = crisp(turn([(.36, -.16), (.40, -.02), (.37, .05), (.31, .05), (.29, .025), (0, .025)], 18, G.LAY[0]), 34); dye(d, G.LAY[3], ss(.03, .05, d.p[:, 2]) * .9); M = R(58, 0, 0); fr = [onto(b)((x, -4, z), (0, 1, 0)) for x in (-.3, 0, .3) for z in (.10, .28, .42)]; q0 = V(0, min(q[0][1] + .16 * (i % 3) for i, q in enumerate(fr) if q is not None) - .02, .40); b = fuse([b, at(d, q0, M)]); lit, dead = [copy(b)], [copy(b)]
    for P in sign(kind, 0, .27):
        for L, c, a in ((lit, cols[0][3], .10), (dead, '#5a2f52', 1)): t = pipe([V(x, y, .040) for x, y in P], .024, 4, len(P) * 2, c, ends=('round', 'round')); t.a[:] = a; L.append(at(t, q0, M))
    lit += carve(b, [ringp(.64)], cols[0][2], .25, .030); dead += carve(b, [ringp(.64)], '#8a5a68', 1, .030)
    for i, s in enumerate(shapes): q, d = two(s, seed + i, cols[0], cols[1], al); lit.append(q); dead.append(d)
    g = rng(seed)
    for i in range(6): a = g.uniform(0, TAU); q, d = two(shard([V(math.cos(a), math.sin(a), 0) * .74 + V(0, 0, .30), V(math.cos(a), math.sin(a), 0) * .86 + V(0, 0, .30 + g.uniform(.16, .36))], g.uniform(.05, .09), 5, i), i, cols[0], cols[1], al); lit.append(q); dead.append(d)
    return dict(lit=fuse(lit), dead=fuse(dead))
def fire():
    L = []; g = rng(3)      # a flame that stood still
    for i, (a, r0, h, r, sw) in enumerate(((0, .0, 1.86, .27, .52), (75, .26, 1.22, .18, -.46), (150, .30, .94, .16, .42), (215, .28, 1.36, .18, -.44), (285, .32, .84, .15, .40), (335, .34, 1.05, .15, -.38))):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); t = V(-d[1], d[0], 0); p = d * r0 + V(0, 0, .34); L.append(shard([p, p + d * .26 * (i > 0) + t * sw * .5 + V(0, 0, h * .34), p + d * .20 * (i > 0) - t * sw * .32 + V(0, 0, h * .68), p + d * .16 * (i > 0) + t * sw * .55 + V(0, 0, h)], r, 6, i))
    return small('fire', L, FIRE, 11, (.62, .32))
def frost():
    L = [shard([V(0, 0, .30), V(0, 0, 1.1), V(.02, 0, 2.05)], .26, 6, 1, base=.8)]      # an ice flower: six blades round a needle, three small ones across each
    for i in range(6):
        a = math.radians(i * 60 + 30); d = V(math.cos(a), math.sin(a), 0); k = 1 if i % 2 else .78; L.append(shard([d * .16 + V(0, 0, .34), d * .52 * k + V(0, 0, .34 + .52 * k), d * .86 * k + V(0, 0, .34 + 1.02 * k)], .15 * k, 4, i, base=.5))
        for s_ in (1, -1): t = V(-d[1], d[0], 0) * s_; m = d * .50 * k + V(0, 0, .34 + .50 * k); L.append(shard([m, m + (d * .20 + t * .22 + V(0, 0, .20)) * k], .055 * k, 4, i))
    return small('frost', L, FROST, 21, (.66, .34))
def thunder():
    L = []      # a bolt that struck and stayed; pieces of it still hang in the air
    for i, (a, b, r) in enumerate((((-.10, .22), (.30, 1.16), .20), ((-.34, .92), (.30, 1.74), .175), ((-.26, 1.50), (.22, 2.36), .135))): a, b = V(a[0], .03 * i, a[1]), V(b[0], -.03 * i, b[1]); d = b - a; L.append(shard([a, a + d * .4, b], r, 5, i, base=.22))
    for i, (p, h, r) in enumerate(((V(.55, .10, .98), .34, .085), (V(-.52, -.12, 1.26), .28, .07), (V(.40, -.18, 1.70), .22, .055), (V(-.36, .20, 1.86), .18, .05), (V(-.50, .16, .62), .24, .07))): L += [shard([p, p + V(.04, 0, h)], r, 5, i, base=.8), shard([p, p - V(.03, 0, h * .6)], r * .8, 5, i, base=.98)]
    for i, a in enumerate((40, 160, 280)): d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); L.append(shard([d * .24 + V(0, 0, .32), d * .50 + V(0, 0, .80)], .11, 5, i))
    for s in L: s.u = np.clip((s.p[:, 2] - .3) / 1.8, 0, 1)
    return small('thunder', L, THUNDER, 31, (.62, .32))
# ---------------------------------------------------------------- the great one
def petal(h, wide, belly, tipr, n=6, m=4, z0=.7, r0=.62, thick=.10, lean=0):
    """one leaf of the bud, standing on +x: a net bent round the middle, with a keel; s.u along it"""
    T = np.linspace(0, 1, n); N = []
    for t in T:
        R_ = r0 + (belly - r0) * math.sin(math.pi * min(1, t * 1.05) ** .72) ** .9 * (1 - t * .35) if t < 1 else tipr; R_ = max(R_, tipr); z = z0 + h * t; w = wide * min(1, (1 - t) * 2.3 + .02) ** .8 * (1 + .55 * t); row = []
        for v in np.linspace(-1, 1, m): a = v * w; row.append(V(R_ * math.cos(a) + .13 * belly * (1 - abs(v)) * math.sin(math.pi * min(1, t + .12)), R_ * math.sin(a) * 1.05, z - .20 * abs(v) ** 2 * h * .12 * (1 - t)))
        N.append(row)
    s = cloth(np.array(N), '#ffffff', thick); q = np.repeat(T, m); s.u = np.concatenate([q, q]); return s
def great():
    B = {'root': (None, (0, 0, 0))}; O_, I_ = 6, 5
    for i in range(O_): a = math.radians(i * 60 + 15); d = V(math.cos(a), math.sin(a), 0); B['o%d' % i] = ('root', tuple(d * .70 + V(0, 0, 1.0)), tuple(d * 1.5 + V(0, 0, 3.2)), .3); B['p%d' % i] = ('o%d' % i, tuple(d * 1.45 + V(0, 0, 3.3)), tuple(d * .3 + V(0, 0, 6.6)), .3)
    for i in range(I_): a = math.radians(i * 72 + 40); d = V(math.cos(a), math.sin(a), 0); B['i%d' % i] = ('root', tuple(d * .45 + V(0, 0, 1.2)), tuple(d * .7 + V(0, 0, 4.8)), .2)
    B['star'] = ('root', (0, 0, 1.6), (0, 0, 3.0), .2); r = Rig(B); lit, dead = [], []
    def put(s, w, seed, cl, cd, al, ad=(1, .92)): q, d = two(s, seed, cl, cd, al, ad); lit.append((q, w)); dead.append((d, w))
    b = foot(3.0, 1.15, 41, 1500); hit = onto(b); lit.append((copy(b), 'root')); dead.append((copy(b), 'root')); tq = [ringp(2.35, 64)] + [[(math.cos(a + e) * q, math.sin(a + e) * q) for q, e in ((1.45, 0), (1.75, .06), (2.05, -.05), (2.30, 0))] for a in np.radians(range(15, 375, 30))]
    for s in carve(b, tq, '#ffe08a', .14, .060): lit.append((s, 'root'))
    for s in carve(b, tq, '#9a5a6c', 1, .060): dead.append((s, 'root'))
    base = petal(5.8, .62, 1.75, .16); ix = lambda s, k: r.share(s, k)
    for i in range(O_):
        a = i * 60 + 15; s = copy(base); s.u = base.u.copy(); s.p = s.p @ R(0, 0, a).T; k = ss(.36, .58, s.u); kk = np.repeat(k, 1); w = (s, k); L_ = [('o%d' % i, 1 - k), ('p%d' % i, k)]; f = s.f.ravel(); W = r.share(s, dict(L_))[:, f]; put(s, W, 50 + i, LIT[:4], DEAD[:4], (.72, .45))
    base = petal(4.4, .74, 1.05, .10, 5, 4, .9, .42, .08)
    for i in range(I_): s = copy(base); s.u = base.u.copy(); s.p = s.p @ R(0, 0, i * 72 + 40).T; put(s, 'i%d' % i, 70 + i, LIT[1:], DEAD[1:], (.62, .34))
    g = rng(8)      # stamens of light about a heart, and the crystals that broke out round the foot
    for i in range(7): a = i / 7 * TAU; d = V(math.cos(a), math.sin(a), 0); put(shard([d * .10 + V(0, 0, 1.2), d * .20 + V(0, 0, 2.0), d * .34 + V(0, 0, 2.7 + .3 * (i % 2))], .07, 4, i), 'star', 90 + i, LIT[2:4], DEAD[2:], (.35, .08), (1, .9))
    for i in range(15):
        a = g.uniform(0, TAU); q = g.uniform(1.55, 2.7); h = hit((math.cos(a) * q, math.sin(a) * q, 9), (0, 0, -1)); d = V(math.cos(a), math.sin(a), 0); l = g.uniform(.35, 1.25) * (1.25 - .28 * (q - 1.5)); p = h[0] - V(0, 0, .12); put(shard([p, p + d * l * .22 + V(0, 0, l * .55), p + d * l * .42 + V(0, 0, l)], .10 + .09 * l, 5 if i % 2 else 6, i), 'root', 110 + i, LIT[:4] if i % 3 else LIT[1:], DEAD[:4], (.60, .22))
    r.one(lit, 'lit', reach=1.5, **HOW); r.one(dead, 'dead', reach=1.5, **HOW); r.marks['heart'] = ('root', (0, 0, 3.4)); r.marks['light'] = ('star', (0, 0, 2.4))
    ax = lambda a: V(-math.sin(a), math.cos(a), 0)
    def pose(p, u, o, i_, star, sway):
        """o, i_: how far the outer and the inner leaves are open (0 .. 1), each a function of its number"""
        for n in range(O_): a = math.radians(n * 60 + 15); q = o(n); p.turn('o%d' % n, ax(a), 43 * q + sway * S(u, n * .17)); p.turn('p%d' % n, ax(a), 24 * max(q, 0) ** 1.5 + sway * .7 * S(u, n * .17 + .2))
        for n in range(I_): a = math.radians(n * 72 + 40); p.turn('i%d' % n, ax(a), 27 * i_(n) + sway * .6 * S(u, n * .21 + .1))
        p.move('star', 0, 0, star)
    r.clip('closed', 4.0, lambda u, p: pose(p, u, lambda n: 0, lambda n: 0, 0, .5))
    ease = lambda t: (lambda q: 1 - (1 - q) ** 3 * math.cos(q * 5.2))(float(np.clip(t, 0, 1)))      # past it and back
    def op(u, p):
        sh = bump(u, 0, .16, .30); pose(p, u, lambda n: -.05 * bump(u, .02, .14, .24) + ease((u - .20 - .035 * n) / .45) * (u > .20 + .035 * n), lambda n: ease((u - .46 - .03 * n) / .40) * (u > .46 + .03 * n), .30 * ss(.5, .95, u), .5 + 1.2 * sh * S(u * 14))
    r.clip('open', 4.5, op, False)
    def on(u, p): pose(p, u, lambda n: 1, lambda n: 1, .30 + .08 * S(u) * 1, .5 + 1.0); p.rot('star', 0, 360 * u)
    r.clip('opened', 8.0, on); return r
def shell():
    """what is left of an egg of crystal: the lower half with a broken rim, a cap, some crumbs; gold within, still warm"""
    n = 14; g = rng(5); L = []; rim = .30 + np.where(np.arange(n) % 2 == 0, 1, -1) * g.uniform(.02, .06, n); rows = []
    prof = [(.05, .01), (.15, .035), (.225, .11), (.25, .20)]
    def ring_(rr, zz): A = np.arange(n) / n * TAU; return np.stack([np.cos(A) * rr, np.sin(A) * rr, np.broadcast_to(zz, (n,))], 1)
    o = loft(np.array([ring_(a, z) for a, z in prof] + [ring_(.243, rim)]), '#ffffff', (True, False)); o.u = np.clip(o.p[:, 2] / .36, 0, 1); o = tint(o, o.u, LIT[:4], 3, (.85, .55)); i_ = loft(np.array([ring_(.232, rim - .004)] + [ring_(a * .92, z + .014) for a, z in prof[::-1]]), '#ffffff', (False, True)); i_.u = 1 - np.clip(i_.p[:, 2] / .36, 0, 1); i_ = tint(i_, i_.u, ('#ffb04e', '#ffd97a', '#fff2b8'), 4, (.55, .12)); L += [o, i_]
    c = loft(np.array([ring_(.200, .02 + .5 * (rim - .30)), ring_(.170, .10), ring_(.085, .165), ring_(.002, .185)]), '#ffffff', (False, False)); c.u = np.clip(1 - c.p[:, 2] / .19, 0, 1) * .8 + .2; c2 = copy(c); c2.f = c2.f[:, ::-1]; c2.p = c2.p * .955; c2.u = c.u; L += [at(q, (.36, -.20, .125), (128, 0, 40)) for q in (tint(c, c.u, LIT[1:], 6, (.75, .55)), tint(c2, c2.u, ('#ffd97a', '#ffb04e'), 7, (.2, .5)))]
    for k in range(7): a = g.uniform(0, TAU); q = g.uniform(.32, .52); e = g.uniform(.03, .065); s = turn([(e, 0), (e * .7, e * .30), (.0002, e * .42)], 4, '#ffffff'); s.u = np.clip(g.uniform(0, 1) + s.p[:, 2] * 3, 0, 1); L.append(at(tint(s, s.u, LIT[:4], k, (.7, .5)), (math.cos(a) * q, math.sin(a) * q, .004), (g.uniform(-14, 14), g.uniform(-14, 14), g.uniform(0, 360))))
    return fuse(L)
HOW = dict(ao=.62, ground=0.0, sun=.36, low=.42, edge=.45, brush=.35)
if __name__ == '__main__':
    import traceback; a = args(); to = AD + ('/work/ruins/' if 'trial' in a else '/out/game/models/ruins/') + 'goldsands/dawn_'; os.makedirs(os.path.dirname(to), exist_ok=True); a = [q for q in a if q != 'trial']
    for n, f in dict(great=great, fire=fire, frost=frost, thunder=thunder, shell=shell).items():
        if a and n not in a: continue
        try:
            q = f()
            if n == 'great': q.save(to + 'great.glb')
            elif isinstance(q, dict): still(to + n + '.glb', {k: finish(s, reach=.6, **HOW) for k, s in q.items()})
            else: still(to + n + '.glb', finish(q, reach=.2, **{**HOW, 'ground': None}))
        except Exception: print('BROKEN', n, ''.join(traceback.format_exc().splitlines(True)[-6:])[-1500:])
