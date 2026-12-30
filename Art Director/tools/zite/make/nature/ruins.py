"""The great rocks among the ruins, cut again in the hand of their lands (2026-12-30): the first ones were bare facets between soft stone. The same places, the same way through, the same size.
    python tools/zite/bl.py tools/zite/make/nature/ruins.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stormcoast as S, goldsands as G, dragonspine as D
from high import *
from grow2 import *
MAKE = {}; G_ = {}
def make(path): return lambda f: MAKE.setdefault(path, f)
def chain_(P, r, ends=(None, 'tip'), col='rope', n=4): return pipe(P, r, n, max(2, len(P)), col, ends=ends)
def pearls(b, places, seed, cols, k=1.0, far=1.0, line='#3f9a88'):
    """strands that hang from a stone's belly, a drop of light at the end of each and small ones on the way: places [(x, y, length)]"""
    hit = onto(b); g = rng(seed); L = []
    for i, (x, y, l) in enumerate(places):
        q = hit((x, y, far), (0, 0, 1))
        if q is None: continue
        p = q[0] + V(0, 0, .15); w = V(g.uniform(-.12, .12), g.uniform(-.1, .1), 0); c = cols[i % len(cols)]; s = pipe([p, p + w - V(0, 0, l * .5), p - V(0, 0, l)], [.055 * k, .035 * k, .03 * k], 4, 4, line, ends=(None, None)); s.w = .5 * ss(p[2], p[2] - l, s.p[:, 2]); L.append(s)
        for t, r in ((1, .24), (.62, .10), (.36, .08)): o = ball(p + w * (1 - t) - V(0, 0, l * t), (r * k, r * k, r * k * 1.25), c, 8 if t == 1 else 5, 6 if t == 1 else 3); dye(o, 'white', ss(.1, .9, (o.p[:, 2] - o.p[:, 2].min()) / np.ptp(o.p[:, 2])) * .5); o.a[:] = .05; o.w[:] = .5 * t; L.append(o)
    return fuse(L)
@make('stormcoast/sea_arch')
def sea_arch():
    """27 m wide, 17 high, a way 12 wide through it. Beds of slate the tide has bitten, a meadow on its back, an eye the wind has bored; from its belly hang the sea's own lamps, and the gulls have the view"""
    b = S.strata([(-9.7, .2, 3.1, 3.0, 11.4, 7), (9.1, 0, 2.7, 2.7, 9.8, 7), (-11.3, -1.7, 1.7, 1.6, 6.0, 4), (-9.3, 2.5, 1.7, 1.7, 7.4, 5), (10.7, 1.3, 1.7, 1.6, 5.4, 4), (9.4, -2.3, 1.5, 1.3, 3.3, 3), (-8.4, -3.2, 1.1, 1.0, 1.9, 2), (11.5, -1.7, 1.1, 1.0, 1.6, 2)], 5200, 801, .16, (0, 5, 0), tall=16, low=-2.4, k=.12, rough=.16, waist=.13,
        extra=[((-7.9, .1, 11.9), (3.1, 2.7, 2.2), (0, -36, 4), 811), ((-4.6, 0, 14.4), (3.5, 2.4, 1.75), (0, -12, -3), 812), ((-.4, -.1, 14.9), (3.3, 2.05, 1.35), (0, 5, 4), 813), ((3.7, 0, 13.7), (3.1, 1.95, 1.45), (0, 20, -4), 814), ((7.2, .1, 11.3), (2.7, 2.3, 1.9), (0, 44, 4), 815), ((-5.4, .3, 16.1), (2.3, 1.7, .8), (0, -8, 10), 816)],
        cut=lambda f: f.limb((-9.0, -6, 9.9), (-8.6, 6, 10.3), 1.15, .95, .25, cut=True))
    g = rng(5); L = [S.topping(b, 12.6, 84, 801, 9, .75, 1.05), S.crust(b, 26, .30, 801, (.2, 3.0), .45, way=(185, 355)), S.crust(b, 12, .30, 802, (.2, 2.6), .45, way=(10, 170))]
    L += S.nests(b, [(-1.2, -.6, 20), (3.4, -.5, -25), (-5.2, -.4, 5)])
    L.append(pearls(b, [(x, y, l) for x, y, l in ((-4.9, -.7, 1.9), (-3.5, .6, 3.0), (-2.2, -.9, 1.5), (-.8, .3, 2.5), (.5, -.8, 3.4), (1.7, .7, 1.7), (3.0, -.5, 2.7), (4.3, .5, 1.6), (5.4, -.4, 2.3))], 4, ('#48f0d8', '#7fd0ff', '#48f0d8', '#c79aff'), 1.15, 6.0))
    hit = onto(b)
    for x, z, r, c in ((-10.6, 2.1, .62, '#ff5a50'), (8.4, 2.9, .55, '#ffc02e'), (-8.0, 4.6, .50, '#ffc02e'), (10.5, 3.6, .48, '#ff7ab8')): q = hit((x, -30, z), (0, 1, 0)); L.append(at(starfish(r, c, int(z * 9)), q[0], aim(q[1])))
    for x, y, r, c, d in ((-6.6, -3.4, .95, '#ff5a94', '#ffd0ec'), (6.5, -2.6, .80, '#8a5cff', '#e4d0ff'), (-6.1, 2.6, .8, '#8a5cff', '#e4d0ff'), (6.2, 2.4, .9, '#ff5a94', '#ffd0ec'), (-7.6, -4.7, .55, '#48c8d8', '#d8fff4')): L.append(at(S.anemone(r, c, d, int(r * 90), 12), (x, y, -.05)))
    L += [skirt(b, 16, 7, .55, S.TUFT, [head('pompom', .13, '#ff8ac0', n=5)], 8, (0, 360), .08)]; return fuse(L + [b]), dict(reach=2.2)
@make('goldsands/rock_gate')
def rock_gate():
    """27 m wide, 17 high, ten metres clear beneath. The wind cut it out of the red beds; people hung bells in it to hear when it comes back, and laid the sun into its keystone, so that the caravans find it at night"""
    B = [((-9.5, .2, .8), (3.9, 3.6, 3.4), (0, 4, 12), 821, .12), ((-9.0, .1, 5.0), (3.2, 2.9, 2.7), (0, 6, -8), 822, .08), ((-8.3, .1, 8.9), (3.0, 2.75, 2.5), (0, 10, 6), 823), ((-6.5, .1, 12.0), (2.9, 2.5, 2.3), (0, -34, 4), 824), ((-3.3, 0, 14.0), (2.9, 2.35, 1.9), (0, -16, -6), 825), ((.2, 0, 14.75), (2.7, 2.35, 1.95), (0, 0, 3), 826), ((3.6, .1, 13.9), (2.8, 2.4, 1.95), (0, 18, 6), 827), ((6.5, .1, 11.6), (2.8, 2.55, 2.3), (0, 40, -4), 828), ((8.1, 0, 8.4), (2.9, 2.7, 2.4), (0, -8, 8), 829), ((8.9, 0, 4.7), (3.2, 2.9, 2.5), (0, -6, -10), 830, .06), ((9.6, .1, .6), (4.1, 3.6, 3.2), (0, -4, 14), 831, .12),
        ((-11.6, -2.0, 1.0), (1.8, 1.7, 3.4), (0, 7, 20), 832, .28), ((11.5, 2.1, 1.0), (1.9, 1.8, 3.4), (0, -8, -14), 833, .28), ((-8.6, 2.8, 2.4), (1.7, 1.5, 5.2), (4, 3, 10), 834, .3), ((8.3, -2.7, 2.0), (1.6, 1.4, 4.7), (-4, -3, -8), 835, .3), ((-7.4, -3.2, -.1), (1.2, 1.0, 1.6), (0, 8, 40), 836, .2), ((11.9, -2.3, -.2), (1.3, 1.2, 1.5), (0, -9, 30), 837, .2)]
    b = hewn(B, 4300, G.LAY[2], .16, .13, .14, G.SLIT, None, .5, 30, None, 821, 9, -2.4, (.82, .98)); G.strata(b, 5, .55, step=1.45); b.normals(); dye(b, G.SLIT, ss(.5, 1, b.n[:, 2]) * .6); dye(b, '#ffc070', ss(1.5, 6, b.p[:, 2]) * .34); dye(b, '#a8487a', ss(.0, -.95, b.n[:, 2]) * .28 + ss(1.4, -1.8, b.p[:, 2]) * .36)
    L = [b] + G.stack([(16.2, 1.2, 1.75, 1.55, (3.2, .2), G.LAY[4], 841, (0, 6, 12), .10), (17.15, .9, 1.2, 1.1, (3.4, .2), G.LAY[2], 842, (0, -5, 40), .12), (15.9, 1.0, 1.3, 1.2, (-2.4, -.2), G.LAY[3], 843, (0, -8, -14), .10)], 520, .12)
    hit = onto(b)
    for y in (-1, 1):      # the sun in the keystone, on both sides: gold, and a light in its middle
        q = hit((.2, y * 30, 14.55), (0, -y, 0)); M = facing(V(0, y, 0)); p = q[0] + V(0, y * .10, 0); L += [at(G.sunny_(1.45, .24), p, M), at(glow(at(turn([(.60, -.02), (.56, .12), (.32, .20), (0, .22)], 14, '#ffb52e'), (0, 0, 0), (90, 0, 0)), None, .05), p + V(0, y * .10, 0), M)]
    for P in ([(-9.8, 1.0), (-9.3, 2.0), (-9.7, 3.1), (-8.8, 4.3), (-9.1, 5.4), (-8.3, 6.6)], [(-9.3, 2.0), (-8.3, 2.6), (-7.9, 3.4)], [(8.9, 5.8), (8.3, 7.0), (8.8, 8.0), (7.9, 9.4), (7.4, 10.6)], [(8.3, 7.0), (7.3, 7.6)]): L.append(crack(b, P, .15, G.TURQ, .22, .04))      # turquoise runs in it like water
    for i, (x, y, l, r) in enumerate(((-3.6, -.5, .9, .48), (-2.1, .5, 1.3, .62), (-.5, -.4, .9, .52), (1.0, .5, 1.5, .70), (2.5, -.5, 1.0, .54), (3.9, .4, .6, .44))):      # the bells
        q = hit((x, y, 6), (0, 0, 1)); p = q[0]; L += [pipe([p + V(0, 0, .3), p - V(0, 0, l)], .05, 4, 1, 'rope', ends=(None, None))]; e = turn([(0, r * 1.62), (r * .26, r * 1.56), (r * .56, r * 1.25), (r * .68, r * .60), (r * 1.02, 0), (r * .84, .04), (r * .55, r * .7), (0, r * 1.1)], 10, '#ffc23a'); dye(e, '#fff0b0', ss(r * .9, r * 1.5, e.p[:, 2]) * .7); dye(e, '#e8803a', ss(r * .35, 0, e.p[:, 2]) * .6); e = crisp(e, 40); e.a[:] = .55
        o = glow(ball((0, 0, -.05), r * .24, '#7ff4e4', 6, 4), None, .04); c = ('#e0507a', '#3a62e0', '#2fc4b0')[i % 3]; w = at(fuse([e, o, pipe([(0, 0, r), (0, 0, -.1)], .03, 3, 1, 'rope'), slab([(-.17, -1.5), (0, -1.28), (.17, -1.5), (.15, -.32), (-.15, -.32)], .03, .006, c)]), p - V(0, 0, l + r * 1.55)); w.w[:] = .35; L.append(w)
    q = hit((-8.4, -30, .9), (0, 1, 0)); L += [G.drift([(-6.6, -3.6, -.1, 3.4, 1.6, .85, 12), (-10.8, 3.6, -.1, 3.6, 1.7, 1.0, -8), (7.2, 3.4, -.1, 3.2, 1.5, .9, 10), (10.4, -3.8, -.1, 3.3, 1.5, .8, -14)], 420, .22), G.grass(b, 12, 9, G.DF(), 8, (0, 360), .55), at(G.lizard(3.6), S.on_(b, 11.9, -2.3, .02)[0], (0, 0, 40))]
    return fuse(L), dict(reach=2.2)
@make('dragonspine/storm_spike')
def storm_spike():
    """a needle of violet stone, 18 high, that the lightning has twisted; a bolt is frozen in it from top to foot, and a band of copper winds up to a crystal that hangs in the air above"""
    g = rng(4); B = [((.1, 0, .4), (1.75, 1.6, 2.4), (0, 3, 10), 851, .14), ((.25, .05, 3.6), (1.38, 1.28, 2.1), (3, 5, 36), 852, .12), ((.05, -.05, 6.7), (1.10, 1.02, 2.0), (-3, -5, 62), 853, .12), ((-.25, 0, 9.6), (.84, .78, 1.9), (2, -5, 88), 854, .14), ((-.28, .05, 12.2), (.60, .56, 1.7), (-2, 5, 112), 855, .18), ((.02, .05, 14.5), (.40, .38, 1.6), (2, 9, 134), 856, .45), ((-1.5, -.8, .1), (.85, .8, 1.9), (4, 9, 20), 857, .35), ((1.6, .7, -.1), (.9, .8, 1.6), (-4, -9, -30), 858, .35), ((.9, -1.4, -.3), (.7, .65, 1.2), (9, -4, 50), 859, .4)]
    b, sn = D.mount(860, B, 1500, (7, .42, .16, 170, .62, 1.0), .11, [(-1.6, '#4d4192'), (1.5, '#6f60ae'), (6, '#8a7ac2'), (11, '#a18fd0'), (16, '#d6c2ee')], -1.4, .08); hit = onto(b); L = [b, sn]; tip = V(.18, .05, 17.2)
    for a, sd in ((-90, 1), (60, 2), (170, 3)):      # the bolt: from side to side, broad at a bend
        h = rng(sd); P = []; z = 15.2 - sd * .8; t = a; k = 1
        while z > .9: P.append((V(0, 0, z) + pol(t, 0, 9), -pol(t))); z -= h.uniform(.75, 1.35); t += k * h.uniform(9, 24) * (1 + .05 * z); k = -k
        Q = [q for q in (hit(*p) for p in P) if q is not None]; J = [Q[0]]
        for u, v in zip(Q[:-1], Q[1:]): m = (u[0] + v[0]) / 2; n = unit(u[1] + v[1]); w = hit(m + n * 3, -n); J += [w] if w is not None else []; J.append(v)
        p = np.array([q[0] + q[1] * .05 for q in J]); n = np.array([q[1] for q in J]); X = unit(np.cross(unit(np.gradient(p, axis=0)), n)); m = len(p); ww = np.interp(np.arange(m) / (m - 1), [0, .1, .6, 1], [.04, .09, .13, .03])[:, None] * h.uniform(.75, 1.3, (m, 1)); s = Skin(np.stack([p - X * ww, p + n * .05, p + X * ww], 1).reshape(-1, 3), [f for i in range(m - 1) for j in (0, 1) for o in (i * 3 + j,) for f in ((o, o + 1, o + 4), (o, o + 4, o + 3))]); s.n = np.repeat(n, 3, 0); paint_(s, '#2f8cff'); s.c[1::3] = C('#9fe4ff'); s.a[:] = .22; L.append(s)
    T = np.linspace(0, 1, 46); P = []
    for t in T: a = 200 + t * 940; z = 1.2 + 14.4 * t; q = hit(V(0, 0, z) + pol(a, 0, 9), -pol(a)); P.append((q[0] + q[1] * .10) if q is not None else V(0, 0, z) + pol(a, 0, .3))
    P = [np.mean(P[max(0, i - 1):i + 2], 0) + pol(200 + t * 940, 0, .06) for i, t in enumerate(T)] + [tip + V(.62, 0, -.7), tip + V(.75, .1, .35), tip + V(.25, .1, 1.35)]; c = pipe(P, [.23] * 30 + list(np.linspace(.23, .13, 16)) + [.12, .10, .03], 5, 48, '#e8843e', ends=('tip', 'tip')); c = crisp(c, 45); metal(c, 'copper'); dye(c, '#ffd0a0', ss(9, 17, c.p[:, 2]) * .4); dye(c, '#4fc0a0', ss(4.5, .5, c.p[:, 2]) * .5); c.a = lerp(1.0, .55, ss(8, 17, c.p[:, 2])); L.append(c)
    L.append(cluster([(2.6, .44, (tip[0], tip[1]), 0, 0, '#5fc8ff')], 5, .10, 0) if 0 else at(glow(gem(1.9, .42, 6, '#5fd0ff', .40, .72, seed=5, a=.12, foot=.4), None, .10), tip + V(0, 0, -.35)))
    L += [at(gem(h, r, 5, c_, .4, seed=i, a=.18, foot=.4), pol(a, 0, d) + V(0, 0, -.25), aim(unit(pol(a) * .42 + V(0, 0, 1)))) for i, (a, d, h, r, c_) in enumerate(((-118, 1.75, 1.9, .30, D.BL2), (-98, 2.05, 1.2, .21, D.VI), (-140, 2.0, 1.0, .18, D.BL), (20, 1.9, 1.7, .28, D.VI), (45, 2.2, 1.0, .19, D.BL2), (135, 1.8, 1.4, .24, D.BL)))]
    return fuse(L), dict(reach=1.2)
@make('stormcoast/wreck_ribs')
def wreck_ribs():
    """the ribs of a ship that ran ashore before anybody was born, 21 m long; one walks through between them. The gilded seahorse at the bow has kept its eyes, somebody hangs up a lantern every evening, and the children have strung their flags"""
    g = rng(11); L = []; Y = np.linspace(8.0, -8.0, 9); wid = lambda y: 1 - .34 * (abs(y) / 8) ** 2.4; top = lambda k, sg: 7.0 - abs(Y[k]) * .20 - (2.3 if (k * 2 + (sg > 0)) % 7 == 3 else 0) - (1.1 if (k + (sg > 0)) % 4 == 2 else 0)
    prof = [(.0, -.7, .30), (.12, .15, 2.4), (.34, 1.7, 3.85), (.55, 3.4, 4.30), (.78, 5.2, 3.85), (1.0, 7.0, 2.75)]; xz = lambda z: np.interp(z, [p[1] for p in prof], [p[2] for p in prof])
    def wood(s, seed, lo=-.5, hi=6.5):
        ramp(s, [(lo, '#3f6f86'), (1.0, '#7d7f9c'), (3.0, '#b49aa4'), (hi, '#f6e2c8')]); streaks(s, '#6a5478', seed, 2, 2.6, .42, .12, .45); streaks(s, '#fff2dc', seed + 3, 2, 3.1, .36, .1, .40); s.normals(); dye(s, S.ALGA, ss(1.9, .1, s.p[:, 2]) * ss(.42, .66, noise(s.p[:, 0] * 1.4 + seed, s.p[:, 1] * 1.4, s.p[:, 2])) * .85); return s
    tips = {}
    for k, y in enumerate(Y):
        for sg in (1, -1):
            h = top(k, sg); q = wid(y); zs = np.linspace(-.7, h, 9); lean = .35 * math.sin(k * 2.1 + sg); P = [(sg * xz(z) * q, y + lean * (max(z, 0) / 7) ** 2, z) for z in zs]; broke = h < 5.3; r = np.interp(zs, [-.7, 2, h * .8, h], [.52, .47, .36, .30 if broke else .16]); s = pipe(P, list(r), 7, 9, 'white', flat=.72, up=(0, 1, 0), ends=(None, 'flat' if broke else 'round'))
            if broke: m = s.p[:, 2] > h - .3; s.p[m, 2] += g.uniform(-.35, .55, m.sum())
            L.append(crisp(wood(s, k * 5 + sg), 44)); tips[(k, sg)] = V(*P[-1])
            for z in (1.5, 3.0): L.append(crisp(metal(at(turn([(.15, -.02), (.13, .07), (0, .10)], 6, '#4fc0a0'), (sg * (xz(z) * q + .30), y + lean * (z / 7) ** 2, z), aim((sg, 0, 0))), 'verdigris'), 40)) if z < h else None
    kl = pipe([(0, 9.8, .9), (0, 9.0, -.3), (0, 5, -.5), (0, -4, -.5), (0, -8.6, .3), (0, -10.2, 2.4), (0, -10.7, 4.6)], [.34, .46, .52, .52, .50, .44, .36], 7, 14, 'white', flat=.75, up=(1, 0, 0)); L.append(crisp(wood(kl, 40), 44))
    def strake(sg, z, y0, y1, seed, col, w=.34):      # a plank along the ribs, its ends broken
        h = rng(seed); n = max(3, int(abs(y1 - y0) / 1.0)); T = np.linspace(y0, y1, n + 1); P = [(sg * (xz(z) * wid(y) + .40), y, z + .10 * math.sin(y * .5 + seed)) for y in T]; s = pipe(P, [w * .75] + [w] * (n - 1) + [w * .6], 4, n, 'white', flat=.26, up=(sg, 0, 0), ends=('flat', 'flat')); e = np.abs(s.p[:, 1] - np.clip(s.p[:, 1], min(y0, y1) + .25, max(y0, y1) - .25)) > 0; s.p[e, 1] += h.uniform(-.45, .45, e.sum()); wood(s, seed); dye(s, col, .55 * ss(.30, .55, noise(s.p[:, 1] * .9 + seed, s.p[:, 2] * 1.6, sg))); return crisp(s, 40)
    for i, (sg, z, a, b_, c) in enumerate(((1, .75, 7.0, -3.4, '#5a4a8c'), (1, 1.45, 4.4, -6.6, '#3a9aa0'), (1, 2.15, 6.9, 1.4, '#3a9aa0'), (1, 2.85, 1.1, -3.3, '#d86a5a'), (-1, .75, 5.0, -6.8, '#5a4a8c'), (-1, 1.45, 7.6, 2.2, '#3a9aa0'), (-1, 2.15, 3.2, -4.4, '#3a9aa0'), (-1, 1.45, -1.0, -6.4, '#3a9aa0'), (-1, 2.85, 6.2, 3.0, '#d86a5a'))): L.append(strake(sg, z, a, b_, i + 5, c))
    # the seahorse: neck, head, snout, a crest of fins
    au = lambda s: (metal(crisp(s, 40), 'gold'), dye(s, '#3fae9c', ss(.52, .74, noise(s.p[:, 0] * 2.2, s.p[:, 1] * 2.2, s.p[:, 2] * 2.2 + 3)) * .75))[1]
    N = [(0, -10.5, 4.0), (0, -11.3, 5.4), (0, -11.35, 7.0), (0, -10.75, 8.3), (0, -11.0, 9.35), (0, -11.75, 9.65)]; L.append(au(pipe(N, [.40, .56, .58, .46, .46, .36], 9, 17, 'gold', bump=lambda t, a: .05 * np.cos(t * 60)))); L.append(au(pipe([(0, -11.6, 9.6), (0, -12.35, 9.25), (0, -13.05, 8.85), (0, -13.25, 8.80)], [.34, .22, .19, .27], 8, 7, 'gold')))
    Nk = np.array([spline(np.array(N, float), t) for t in np.linspace(0, 1, 60)]); Nr = np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, 6), [.40, .56, .58, .46, .46, .36]); Nd = unit(np.gradient(Nk, axis=0))
    for i, (t, l) in enumerate(((.05, .7), (.17, .95), (.30, 1.15), (.43, 1.2), (.56, 1.15), (.69, 1.1), (.81, 1.15), (.92, 1.0))):      # the crest: fins rooted in the back of the neck, like a comb
        j = int(t * 59); d = Nd[j]; o = unit(np.cross(d, (1, 0, 0))); o = o if o[1] > 0 or t > .8 else -o; f = slab([(-.55, -.25), (.10, -.25), (.50, l * .45), (.62, l), (.10, l * .72), (-.42, l * .30)], .15, .035, 'gold'); f.p = f.p @ np.stack([d, unit(np.cross(o, d)), o], 0) if 0 else np.stack([Nk[j] + d * q[0] + o * (Nr[j] * .82 + q[2]) + V(1, 0, 0) * q[1] for q in f.p]); f.n = None; f.normals(); L.append(au(f))
    for sg in (1, -1): e = ball((sg * .36, -11.55, 9.78), (.13, .19, .19), '#5ff8e4', 8, 6); e.a[:] = .03; L += [e, at(au(turn([(.26, -.02), (.30, .05), (.20, .09)], 9, 'gold')), (sg * .33, -11.55, 9.78), aim((sg, 0, 0))), au(pipe([V(sg * .56, -11.32 + math.cos(a) * r, 6.6 + math.sin(a) * r) for a, r in zip(np.linspace(0, 9.6, 16), np.linspace(.46, .07, 16))], .06, 4, 15, 'gold'))]
    # mast, yard and what is left of the sail
    m0, m1 = V(-.5, 2.6, -.5), V(-1.5, 4.6, 10.6); mast = pipe([m0, (m0 + m1) / 2 + V(-.1, 0, 0), m1], [.36, .31, .20], 8, 8, 'white', ends=(None, 'flat')); L.append(crisp(wood(mast, 50, hi=9), 40)); u = lambda t: m0 + (m1 - m0) * t; c = u(.86); d = unit(V(1, .12, .26)); L.append(crisp(wood(pipe([c - d * 3.4, c, c + d * 3.9], [.10, .19, .09], 6, 6, 'white'), 51, hi=9), 40))
    nx, nz = 10, 6; A = np.linspace(-3.0, 3.3, nx); ln = np.array([1.2, 2.5, 1.7, 3.1, 3.5, 2.6, 3.7, 2.0, 2.9, 1.0]); P = np.array([[c + d * a + V(.0, -.25 - .75 * math.sin(t * 2.2) * (.6 + .4 * math.sin(a * 1.1 + 1)), -.12 - l * t) for a, l in zip(A, ln)] for t in np.linspace(0, 1, nz)]).reshape(-1, 3); s = Skin(P, [f for i in range(nz - 1) for j in range(nx - 1) for o in (i * nx + j,) for f in ((o, o + nx, o + nx + 1), (o, o + nx + 1, o + 1))]); s.normals(); t = np.repeat(np.linspace(0, 1, nz), nx); x = np.tile(A, nz); s.c = np.where((np.floor((x + 9) / 1.4).astype(int) % 2 == 0)[:, None], C('#f4e8d8'), C('#58b8b4')); dye(s, '#8a7ab0', ss(.5, 1, t) * .35); s.w = t * .7; s.a[:] = .85; L.append(s)
    # flags from rib to rib, a lantern, what grows
    a, b_ = tips[(2, 1)] - V(0, 0, .3), tips[(6, 1)] - V(0, 0, .5); Q = [a + (b_ - a) * t - V(0, 0, 1.1 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 17)]; L.append(pipe(Q, .03, 3, 16, 'rope', ends=(None, None)))
    for i in range(1, 16): p = Q[i]; q = Skin([p + V(0, .24, 0), p - V(0, .24, 0), p + V(.10, 0, -.62)], [(0, 1, 2)]); paint_(q, ('#ff7a6a', '#ffd25a', '#58c8d0', '#c79aff')[i % 4]); q.n = np.tile(V(1, 0, .2), (3, 1)); q.w = np.array([0, 0, .8]); q.a[:] = .7; L.append(q)
    for (k, sg, z, c_, r) in ((5, 1, 4.6, '#ffb84a', .34), (3, -1, 4.2, '#ffb84a', .28), (7, 1, 3.6, '#5ff0e0', .22)): p = V(sg * (xz(z) * wid(Y[k]) - .75), Y[k], z); L += [pipe([p + V(sg * .7, 0, .75), p + V(0, 0, .75), p + V(0, 0, .4)], .035, 4, 3, 'rope'), glow(ball(p, (r * .8, r * .8, r), c_, 8, 6), None, .03), crisp(metal(turn([(0, r * 1.5), (r * .5, r * 1.25), (r * .95, r * .85), (r * .8, r * .8)], 7, 'gold'), 'brass'), 40).__class__ and at(crisp(metal(turn([(0, r * 1.5), (r * .5, r * 1.25), (r * .95, r * .85), (r * .8, r * .8)], 7, 'gold'), 'brass'), 40), p)]
    for k, sg, z, l in ((1, 1, 3.3, 1.9), (3, 1, 3.0, 1.5), (4, -1, 3.5, 2.2), (6, -1, 2.8, 1.6), (6, 1, 3.4, 1.7), (2, -1, 3.0, 1.4)):
        for j in range(4): p = V(sg * (xz(z) * wid(Y[k]) + .1), Y[k] + (j - 1.5) * .22, z - .1 * j); e = p + V(sg * .12, g.uniform(-.1, .1), -l * g.uniform(.6, 1.1)); w = ribbon([p, (p + e) / 2 + V(sg * .22, 0, 0), e], [.10, .17, .03], '#1f6f6a', '#7fd08a', (sg, 0, 0), (0, .5), g.rand(), True); L.append(w)
    L += [at(S.anemone(r, c, d_, int(r * 90), 12), (x, y, -.04)) for x, y, r, c, d_ in ((3.6, -6.9, .7, '#ff5a94', '#ffd0ec'), (-3.9, 6.6, .62, '#8a5cff', '#e4d0ff'), (4.7, 3.6, .55, '#48c8d8', '#d8fff4'))] + [at(starfish(.36, '#ff8a4a', 3), (4.55, .1, 2.2), aim((1, 0, .1))), at(S.crab(2.2, '#ff6a3a'), (1.9, -3.6, 0), (0, 0, 50)), at(S.gull(2.3), tips[(0, -1)] - V(0, 0, .02), (0, 0, 30)), at(S.gull(2.1), V(*(c + d * 2.4)) + V(0, 0, .14), (0, 0, -40))]
    return fuse([z for z in L if z is not None]), dict(reach=1.6)
def scallop(R_, n, m, dome, c0, c1, bands, lobes=9, open_=1.30):
    """half a scallop, its hinge at the nought, lying open side up and reaching to -y: round lobes, ribs that begin at the hinge, bands of growth. Gives the shell and the line of its lip"""
    A = np.linspace(-open_, open_, n); V_ = np.linspace(.05, 1, m); ph = (A / open_ + 1) / 2 * lobes; lobe = np.abs(np.sin(ph * math.pi)) ** .55; N = np.zeros((m, n, 3))
    for i, v in enumerate(V_): q = R_ * v * (1 + .085 * (lobe - .6) * v ** 3) * (1 - .10 * (np.abs(A) / open_) ** 3); N[i] = np.stack([np.sin(A) * q * (1.02 - .12 * (np.abs(A) / open_) ** 4), -np.cos(A) * q, -dome * R_ * (1 - (2 * v ** .8 - 1) ** 2) * np.cos(A * .6) - .055 * R_ * (lobe - .6) * v ** 1.2], 1)
    s = cloth(N, c0, .05 * R_, c1); q = m * n; v = np.tile(np.repeat(V_, n), 2)[:len(s.p)]; l = np.tile(lobe, m * 2)[:len(s.p)]; s.normals(); inner = np.arange(len(s.p)) < q
    if s.n[inner][:, 2].mean() < 0: inner = ~inner
    o = np.array([C(c) for c in bands]); k = v * (len(o) - 1); i0 = np.minimum(k.astype(int), len(o) - 2); fr = ss(.25, .75, k - i0)[:, None]; out = o[i0] * (1 - fr) + o[i0 + 1] * fr; pe = pearly(copy(s), '#ffeaf2', .62, .62); s.c = np.where(inner[:, None], pe.c, out); s.a = np.where(inner, .70, .92); dye(s, '#ffffff', inner * ss(.55, 1, l) * .35); dye(s, '#d85aa8', inner * ss(.35, .05, l) * .45 * ss(.1, .4, v)); dye(s, '#7a4ac0', ~inner * ss(.4, .05, l) * .4); dye(s, '#ff8ac4', inner * ss(.55, .10, v) * .7)
    return s, N[-1]
@make('stormcoast/siren_shell')
def siren_shell():
    """a shell as high as two men, open like a chair, and the pearl in it hums; it lies on a cushion that breathes light. Somebody left her harp, and a starfish has fallen asleep on the rim"""
    B = ('#7a3aa8', '#ff7ab4', '#ffb07a', '#ff7ab4', '#b45ae0', '#ffc09a', '#fff0dc'); L = []
    lo, lipl = scallop(2.95, 55, 7, .10, 'white', 'white', B); hi, lipu = scallop(3.85, 55, 8, .13, 'white', 'white', B); up = lambda p: p @ R(-79, 0, 0).T
    lo = at(lo, (0, 1.30, .42)); lipl = lipl + V(0, 1.30, .42); hi = at(hi, (0, 1.36, .55), R(-79, 0, 0)); lipu = up(lipu) + V(0, 1.36, .55); 
    for P in (lipl, lipu): s = pipe(P + V(0, 0, .02), .085, 4, 54, '#fff2de', ends=('round', 'round')); s.a[:] = .62; L.append(s)
    L += [lo, hi]; A = np.linspace(-1.22, 1.22, 49); rad = lambda k, w: np.stack([np.sin(A) * k * (1 + w * np.cos(A * 15)), 1.30 - np.cos(A) * k * (1 + w * np.cos(A * 15)), A * 0], 1)
    N = np.stack([rad(.55, 0) + V(0, 0, .66), rad(1.3, .01) + V(0, 0, .80), rad(1.95, .03) + V(0, 0, .72), rad(2.32, .07) + V(0, 0, .46) + np.stack([A * 0, A * 0, .17 * np.sin(A * 15)], 1)]); c = cloth(N, '#6a4af0', .05, '#3a2aa0'); c.normals(); i = (np.arange(len(c.p)) // 49) % 4; c.c = np.array([C(q) for q in ('#8a5cff', '#5a6cff', '#2fb8f0', '#7ffbe8')])[i]; c.a = np.array([.75, .6, .4, .18])[i]; L.append(c)      # the cushion, blue and violet like the great clams', its frill alight
    L += [glow(ball(tuple(p + V(0, 0, .05)), (.075, .075, .05), ('#a8fff0', '#ffb0e4')[j % 2], 6, 4), None, .05) for k in (1.62, 2.05) for j, p in enumerate((np.stack([np.sin(A) * k, 1.30 - np.cos(A) * k, A * 0 + (.77 if k < 2 else .66)], 1))[3:-3:6])]
    p = ball((0, -.15, 1.40), .78, '#ffffff', 16, 11); d = unit(p.p - V(0, -.15, 1.40)); p.c = mix(np.broadcast_to(C('#a890ff'), p.p.shape), np.broadcast_to(C('#fff6fc'), p.p.shape), ss(-.8, .5, d[:, 2])); dye(p, '#8ff4ea', ss(.25, .95, d @ unit(V(.8, -.5, -.3))) * .55); dye(p, '#ffb4dc', ss(.35, .95, d @ unit(V(-.8, -.5, .1))) * .55); p.a[:] = .42; L.append(p)
    k = turn([(1.02, .62), (.98, .82), (.80, .92), (.55, .80)], 14, '#ff9ccc'); k = at(k, (0, -.15, .10)); k.a[:] = .45; L.append(k)
    h = pipe([(0, 0, 0), (.62, 0, .12), (.80, 0, .55), (.72, 0, 1.05), (.92, 0, 1.55), (.62, 0, 1.78), (.38, 0, 1.52), (.06, 0, 1.40), (-.16, 0, 1.55)], [.11, .10, .08, .075, .075, .07, .065, .07, .03], 7, 22, 'gold'); h2 = pipe([(-.16, 0, 1.55), (-.12, 0, .8), (0, 0, 0)], [.05, .065, .10], 7, 7, 'gold'); H = [metal(crisp(z, 45), 'gold') for z in (h, h2)] + [metal(ball((.92, 0, 1.55), .12, 'gold', 7, 5), 'gold')]
    for j in range(6): x = .02 + j * .105; z = pipe([(x, 0, .06 + x * .12), (x + .02, 0, 1.40 + .03 * j)], .011, 3, 1, '#b8fff4', ends=(None, None)); z.a[:] = .15; H.append(z)
    L.append(at(fuse(H), (1.60, -1.62, .02), (-13, -9, 24), 1.12)); hit = onto(fuse([lo, hi])); q = hit((-1.35, -9, .52), (0, 1, 0)); L += [at(starfish(.44, '#ffa03a', 3), (-1.72, -.98, .82), (28, -20, 20))]
    for x, y, r, c, d_ in ((-2.6, -.6, .62, '#ff5a94', '#ffd0ec'), (2.75, .3, .55, '#48c8d8', '#d8fff4'), (-2.5, 1.5, .5, '#8a5cff', '#e4d0ff')): L.append(at(S.anemone(r, c, d_, int(r * 90), 12), (x, y, -.04)))
    g = rng(6); L += [glow(ball((x, y, r * .8), r, '#fff0fa', 8, 6), None, .35) for x, y, r in ((-.55, -2.05, .13), (-.25, -2.25, .09), (.35, -2.15, .15), (-1.05, -2.0, .08))] + [at(S.st([((.8, .55, .35), (0, 0), 20, 110, .4), ((.4, .35, .3), (.7, -.25), 50, 70, .4)], 865), (0, 1.75, -.02))]
    return fuse(L), dict(reach=.5)
if __name__ == '__main__':
    import traceback; a = args(); to = AD + ('/work/ruins/' if 'trial' in a else '/out/game/models/ruins/')
    for n, f in MAKE.items():
        if [q for q in a if q != 'trial'] and not any(q in n for q in a if q != 'trial'): continue
        os.makedirs(os.path.dirname(to + n), exist_ok=True)
        try: q = f(); s, kw = q if isinstance(q, tuple) else (q, {}); still(to + n + '.glb', finish(s, **kw)); sys.stdout.flush()
        except Exception: print('BROKEN', n, ''.join(traceback.format_exc().splitlines(True)[-5:])[-1500:])
