"""Tier 0, level 1: rough wood and iron, linen, leather. Plain and honest: nothing shines."""
from arms import *
IR = dict(face='#6d79a4', rim='#cfdbf4')
def rust(s, seed=0, k=.7): return spots(s, '#b8603f', seed, 17, .30, .07, k)
def linen(z0, z1, r, turns=4, seed=0): return grip(z0, z1, r, 'linen', '#c9a57c', turns, 8, .05, .16)
def binding(P, r=.011, col='rope'): return rope(P, r, col, 5)
def lash(z, r, h, n=4, col='rope'): return fuse([collar(z + (i - (n - 1) / 2) * h / n, r, h / n * 1.05, n=8, fat=.42 + .1 * (i % 2), col=col if i % 2 else '#c99f63') for i in range(n)])
def sword():
    o = path([(.055, .075, 1), (.061, .30), (.066, .56, 1), (.050, .583, 1), (.066, .612, 1), (.064, .76), (.050, .85), (.004, .94, 1), (-.052, .80), (-.060, .55), (-.055, .30), (-.055, .075, 1)])
    b = rust(steel_(plate(o, .034, .024), 'iron', **IR), 3, .55); f = two(line([(0, .10), (.002, .35), (.003, .62)], .020, b.top, '#5d678f', h=-.002))
    g = wood_(plate(path([(-.150, .035), (-.155, .075), (-.05, .092), (.05, .090), (.150, .100), (.160, .058), (.05, .046), (-.05, .048)]), .062, .014, .5, ang=30), 'darkwood', 2)
    caps = [steel_(at(box((.034, .072, .066), .010, 'steel'), (x, 0, z), (0, a, 0)), 'iron') for x, z, a in ((-.128, .062, -4), (.130, .073, 6))]
    return [b, f, crisp(g, 40), *caps, linen(-.088, .055, .026), wood_(knob(-.118, .040, col='wood', k=(1, .85, .85), rough=.08), 'wood', 4), collar(-.088, .024, .016, 'iron')], (.004, 0, .94)
def axe():
    h = haft(-.30, .60, [.026, .024, .023, .025, .028], 'wood', 8, (-.02, 0), seed=3, knots=3)
    o = path([(-.055, .455, 1), (-.055, .565, 1), (.03, .560), (.10, .590), (.175, .655, 1), (.198, .56), (.200, .47), (.176, .335, 1), (.11, .395), (.04, .455)]); b = rust(steel_(plate(o, .062, .055, .06), 'iron', **IR), 5, .5); w = taper_y(b, .19, .2)
    return [h, w, on(h, lash(.51, .031, .085, 4), lash(-.27, .026, .05, 3, 'leather'), linen(-.10, .10, .027, 5)), wood_(plate(sym([(.018, .55, 1), (.014, .625, 1)]), .02, .004, .5), 'palewood')], (.19, 0, .52)
def taper_y(s, x1, k): t = np.clip(s.p[:, 0] / x1, 0, 1); s.p[:, 1] *= lerp(1, k, t); return s
def mace():
    P = [(0, 0, -.27), (0, 0, .10), (-.004, 0, .34), (.004, 0, .62), (0, 0, .74)]; h = wood_(pipe(P, [.026, .024, .034, .078, .062], 9, 12, 'wood', ends=('round', 'round'), bump=lambda t, a: .16 * (noise(np.cos(a) * 1.2 + 4, np.sin(a) * 1.2, t * 5) - .5) * 2), 'wood', 6, 13)
    b = [at(collar(0, .066, .040, 'iron', 10, fat=.22), (0, 0, .70), (4, 5, 0)), at(collar(0, .061, .036, 'iron', 10, fat=.24), (0, 0, .515), (-5, 0, 0))]; g = rng(2); n = []
    for i in range(11): a = i * 2.4; z = .545 + .013 * i; r = .070; n.append(spike([(math.cos(a) * r * .8, math.sin(a) * r * .8, z), (math.cos(a) * (r + .048), math.sin(a) * (r + .048), z + g.uniform(-.01, .012))], .017, 'iron', n=5, seg=2))
    return [h, *[rust(q, 1, .4) for q in b], *n, linen(-.12, .12, .028, 6), lash(-.245, .027, .04, 2, 'leather')], (0, 0, .76)
def greatsword():
    o = path([(.085, .20, 1), (.080, .60), (.088, 1.05), (.092, 1.27, 1), (.020, 1.40, 1), (-.078, 1.33, 1), (-.082, 1.0, 1), (-.064, .975, 1), (-.080, .945, 1), (-.076, .55), (-.085, .20, 1)])
    b = rust(steel_(plate(o, .046, .032, grid=.06), 'iron', **IR), 8, .55); seam = [two(gemless) for gemless in [line([(-.03, .26), (-.03, .60), (-.022, .90)], .022, b.top, '#5d678f', h=-.002), line([(.030, .26), (.03, .60), (.03, 1.12)], .022, b.top, '#5d678f', h=-.002)]]
    g = wood_(plate(path([(-.215, .125), (-.215, .185), (-.08, .200), (.08, .205), (.205, .235), (.225, .175), (.08, .140), (-.08, .135)]), .078, .016, .5, ang=30), 'darkwood', 3); caps = [steel_(at(box((.042, .090, .082), .012, 'steel'), (x, 0, z), (0, a, 0)), 'iron') for x, z, a in ((-.185, .158, -4), (.186, .198, 10))]
    r = [grip(.05, .175, .029, 'leather', None, 3), linen(-.30, .06, .028, 9)]; bind = lash(.235, .055, .07, 3); bind.p = bind.p * [1.5, .62, 1]
    return [b, *seam, crisp(g, 40), *caps, *r, bind, knob(-.335, .050, 'iron', (1, .9, .9)), collar(-.30, .028, .022, 'iron')], (.02, 0, 1.40)
def greataxe():
    h = haft(-.44, .98, [.028, .027, .026, .027, .030], 'wood', 8, (.025, 0), seed=5, knots=5)
    o = path([(-.10, .78, 1), (-.115, .90, 1), (.02, .905), (.13, .960), (.245, 1.065, 1), (.285, .90), (.275, .72), (.215, .575, 1), (.13, .690), (.03, .770)]); b = taper_y(rust(steel_(plate(o, .080, .075, .05, grid=.06), 'iron', **IR), 11, .5), .27, .25); n = steel_(plate(circle(.022, 8, (.035, .84)), .096, .008, .3, grid=0), 'dark')
    s = wood_(at(box((.06, .05, .15), .012, 'darkwood'), (-.03, 0, .955), (0, -8, 0)), 'darkwood')
    return [h, b, n, crisp(s, 40), on(h, lash(.84, .036, .15, 5), linen(-.09, .10, .029, 5), linen(-.40, -.20, .029, 5), collar(-.43, .028, .04, 'iron'))], (.28, 0, .85)
def greatmace():
    h = haft(-.44, .92, [.027, .025, .025, .028, .030], 'wood', 8, (-.02, 0), seed=9, knots=4)
    st = rock((.36, .25, .27), 5, 'stone', 700, 9, .12, None, .3, .5, edge=40); st = at(st, (.012, 0, .86), (0, 6, 0)); L = []
    ell = lambda t, a: V(.012 + math.cos(t) * math.cos(a) * .180, math.cos(t) * math.sin(a) * .137, .862 + math.sin(t) * .146)
    for a in (.75, 2.35): L.append(rope([ell(t, a) for t in np.linspace(0, TAU, 15)], .017))
    L.append(rope([ell(.05 * math.sin(3 * t), t) * [1, 1.02, 1] for t in np.linspace(0, TAU, 15)], .016))
    moss = spots(st, 'moss', 4, 5, .34, .08, ss(.2, .8, st.n[:, 2])); w = at(plank((-.13, 0, .70), (.13, 0, .70), .12, .03, 'darkwood', (0, 0, 1), 3), (0, 0, 0))
    return [h, moss, *L, on(h, lash(.655, .034, .07, 3), linen(-.09, .10, .030, 5), linen(-.40, -.20, .030, 5), collar(-.43, .030, .035, 'iron'))], (0, 0, 1.0)
def shield():
    """five painted planks cut to a point below, a rim of iron, a sun painted on by hand; no round shield, no boss: those look Viking"""
    L = []; W = .315; low = lambda x: .04 - .50 * max(0., 1 - (abs(x) / W) ** 2) ** .56; high = lambda x: .345 + .045 * abs(x / W) ** 2; xs = np.linspace(-W + .012, W - .012, 6); cols = ['#c98a4e', '#d9a566', '#b97440', '#dba86a', '#c58548']
    for i in range(5):
        X = np.linspace(xs[i] + .0015, xs[i + 1] - .0015, 4); o = [(x, low(x)) for x in X] + [(x, high(x)) for x in X[::-1]]; L.append(crisp(wood_(plate(o, .034, .008, .6, grid=.11), cols[i], i, 11), 30))
    X = W * np.sin(np.linspace(-1, 1, 15) * math.pi / 2); edge = [(x, 0, low(x)) for x in X] + [(x, 0, high(x)) for x in X[::-1][1:-1]]; edge.append(edge[0]); rim = steel_(pipe(edge, .022, 6, 34, 'steel', ends=(None, None)), 'iron')
    sun = at(paint_(plate(rays_out(9, .098, .172, w=.62), .012, .006, .4, grid=0), '#ffcf4a'), (.0, -.020, .085), (0, 7, 0)); face = at(paint_(plate(circle(.080, 14), .012, .006, .4, grid=0), '#fff0b8'), (0, -.027, .085)); smile = [at(ball((0, 0, 0), (.011, .006, .016), '#7a4326', 6, 4), (x, -.036, .100)) for x in (-.030, .030)] + [pipe([(-.034, -.036, .066), (0, -.037, .048), (.034, -.036, .066)], .006, 4, 4, '#7a4326')]
    patch = at(paint_(plate(path([(-.07, -.045), (-.06, .05), (.06, .055), (.07, -.05)]), .012, .008, .5), 'leather'), (.10, -.020, -.215), (0, 14, 0)); st = nails([(.10 + x, -.215 + z, -.03) for x, z in ((-.052, -.03), (-.04, .04), (.05, .035), (.05, -.04))], .008, 'bronze'); nl = nails([(x, z, -.028) for x in (-.21, -.085, .085, .21) for z in (.305,)], .011); back = [plank((-.26, .043, z), (.26, .043, z), .07, .024, 'darkwood', (0, 1, 0), 5) for z in (.19, -.04)]
    s = fuse([*L, rust(rim, 3, .3), sun, face, *smile, nl, patch, st, *back]); s.p[:, 1] += .35 * (s.p[:, 0] ** 2 + s.p[:, 2] ** 2) - .03
    return on_arm(s)
def staff():
    P = [(0, 0, -.95), (.012, 0, -.40), (-.012, .005, .10), (.012, 0, .52), (-.005, 0, .80), (.070, 0, .99), (.045, 0, 1.13), (-.075, 0, 1.10)]; h = wood_(pipe(P, [.021, .023, .023, .026, .032, .034, .030, .020], 8, 32, 'wood', ends=('round', 'round'), bump=lambda t, a: .14 * (noise(np.cos(a) + 2, np.sin(a), t * 16) - .5) * 2), 'wood', 3, 12)
    tw = [wood_(horn([(-.004, 0, .72), (-.07, 0, .80), (-.095, 0, .90)], .022, 6, 'wood', 5, .3), 'wood', 4), leafp(.10, .06, .010, 'leaf', bend_=.2)]; tw[1] = at(tw[1], (-.092, 0, .885), (0, -25, 0)); st = at(rock((.085, .075, .105), 7, 'stone', 160, 8, .1), (-.002, 0, .985)); c = [rope([(-.055, 0, 1.10), (-.030, -.01, 1.06), (-.002, 0, 1.03)], .009), rope([(math.cos(a) * .045, math.sin(a) * .040, .985) for a in np.linspace(0, TAU, 8)], .010), rope([(-.002, .042, .985), (-.002, .02, 1.035), (-.002, -.02, 1.035), (-.002, -.042, .985)], .010)]
    rag = cloth(np.array([[(.028 + .02 * math.sin(v * 3 + u), .0 + (u - .5) * .07, .60 - v * .22 - .02 * u) for u in np.linspace(0, 1, 4)] for v in np.linspace(0, 1, 5)]), 'linen', .010)
    return [h, *tw, st, *c, rag, linen(-.14, .16, .0265, 8), lash(.61, .027, .07, 3, 'leather'), collar(-.93, .022, .06, 'iron')], (0, 0, .985)
def wand():
    P = [(0, 0, -.12), (.004, 0, .02), (-.010, 0, .17), (.014, 0, .30), (.004, 0, .40)]; h = wood_(pipe(P, [.018, .017, .015, .013, .010], 8, 18, 'palewood', ends=('round', 'round'), bump=lambda t, a: .28 * abs(math.sin(t * 17)) ** 6 + .1 * (noise(np.cos(a), np.sin(a), t * 9) - .5) * 2), 'wood', 7, 22)
    tw = [wood_(horn([(.010, 0, .24), (.045, 0, .285), (.050, 0, .335)], .011, 6, 'wood', 5, .3), 'wood', 4), wood_(horn([(-.004, 0, .15), (-.034, 0, .18)], .010, 6, 'wood', 3, .5), 'wood', 4)]; lf = [at(leafp(.085, .05, .009, 'leaf', bend_=.25), (.050, 0, .33), (0, 28, 0)), at(leafp(.06, .038, .009, 'leaf2'), (.050, 0, .328), (0, -42, 0)), at(leafp(.075, .045, .009, 'leaf2', bend_=-.2), (.004, 0, .395), (0, -8, 0))]
    return [h, *tw, *lf, linen(-.075, .055, .0235, 6), lash(.075, .017, .03, 2, 'leather'), knob(-.125, .025, col='darkwood', rough=.1)], (.004, 0, .47)
def orb():
    c = V(0, 0, .155); b = at(orbstone(.108, '#a9c6d8', 1.0, '#f4fbff', '#7f8fc4', 16, 11, .8, 3), c); bub = [ball(c + unit(d) * .100, r, '#ffffff', 6, 4) for d, r in (((-.5, -.8, .6), .022), ((-.35, -.9, .25), .010))]; N = []
    for i in range(6): a = i / 6 * TAU; N.append(rope([c + rot_(a, t) * .113 for t in np.linspace(-1.45, .30, 6)], .0075)); N.append(rope([c + rot_(a + (t - .3) * .6 * (1 if 0 else 1), t) * .113 for t in np.linspace(.30, 1.2, 4)], .0075))
    for t, r in ((.30, .0095), (-.45, .008)): N.append(rope([c + rot_(a, t) * .114 for a in np.linspace(0, TAU, 13)], r))
    k = [lash_ring(c + V(0, 0, .110), .030, .012), rope([c + V(0, 0, .11), c + V(.05, 0, .155), c + V(.11, 0, .13), c + V(.13, .01, .08)], .009)]; foot = wood_(crisp(turn([(.050, 0), (.066, .008), (.062, .030), (.074, .050), (.060, .058)], 10, 'wood', bump=lambda A, z: .06 * np.sin(A * 3)), 40), 'wood', 2)
    return [b, *bub, *N, *k, foot, collar(.018, .058, .014, col='leather', fat=.2)], tuple(c)
def rot_(a, t): return V(math.cos(a) * math.cos(t), math.sin(a) * math.cos(t), math.sin(t))
def lash_ring(c, r, w): return rope([c + V(math.cos(a) * r, math.sin(a) * r, 0) for a in np.linspace(0, TAU, 8)], w)
