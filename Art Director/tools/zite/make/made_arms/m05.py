"""Tier 5: the Caravan. Smith: coral and sand, tin with patterns punched in it, tassels, rings that jingle. Scribe: Palm Silk: sea green and sand, woven palm leaf, wooden beads."""
from bench import *
CO, CO2, SA, TI = '#ff6450', '#c93a50', '#ffdc92', 'tin'; SE, SE2, WO, WD = '#1fb59a', '#0e7f86', '#c98246', '#8f4a34'
def punched(L, r=.007, y=0.0, col='#4a3f8a', n=6):
    """a row of holes punched in tin: dark little rounds with a light lip"""
    A = np.arange(n) / n * TAU; o = []
    for q in L: x, z = q[:2]; yy = float(y(x, z)) if callable(y) else y; p = np.array([(x + math.cos(a) * r, -yy, z + math.sin(a) * r) for a in A]); s = Skin(np.concatenate([p, [(x, -yy, z)]]), [(i, (i + 1) % n, n) for i in range(n)]); o.append(s)
    s = fuse(o); paint_(s, col); s.normals(); return s
def bead(p, r, col, d=(0, 0, 1), k=.85): return at(crisp(turn([(r * .35, -r * k), (r * .85, -r * k * .6), (r, 0), (r * .85, r * k * .6), (r * .35, r * k)], 7, col), 60), p, aim(d))
def sword():
    """a curved blade that widens at its end; a row of punched stars; coral cord, a tassel"""
    o = path([(.026, .085, 1), (.034, .22), (.056, .42), (.086, .62), (.112, .80), (.098, .95), (.010, 1.045, 1), (-.026, .95), (-.024, .82, 1), (.016, .765, 1), (.006, .56), (-.018, .36), (-.030, .20), (-.026, .085, 1)], 4); b = ground(o, .032, .026, 'bright', dent=.0032, cell=.09); sc = scratch(b, [(.045, .40), (.075, .62), (.098, .80)], 9, .022, 26)
    P = [(.036, .87), (.046, .78), (.044, .69), (.036, .60), (.026, .51), (.016, .42), (.008, .33)]; pn = two(punched(P, .0115, lambda x, z: b.top(x, z) + .0022, '#34408f'), punched([(x + .5 * (u - x), z + .5 * (v - z)) for (x, z), (u, v) in zip(P[:-1], P[1:])], .0055, lambda x, z: b.top(x, z) + .0022, '#34408f'))
    g = [beaten(path(sym([(0, .030), (.060, .034), (.120, .058), (.128, .084), (.100, .094), (.050, .104), (0, .118)]), 2), .056, .010, .5, .06, .003, TI, seed=2), *[steel_(ball((x * .126, 0, .076), .021, 'gold', 8, 6), TI) for x in (1, -1)], two(smith(0, .074, .029, .022))]
    pm = [banded([(.016, -.112), (.026, -.106), (.026, -.098), (.018, -.090)], [TI], 9), steel_(ball((-.010, 0, -.130), (.034, .026, .024), 'gold', 9, 6), TI), hoop(.013, .0045, (-.018, 0, -.160), n=9, m=4, kind=TI), tassel((-.018, 0, -.180), .125, .021, CO, SA, 9, tip=SA)]
    return [b, sc, pn, *g, whip(-.095, .040, .0215, .0085, CO, SA, 4), *pm], (.010, 0, 1.045)
def greatsword():
    """a broad caravan knife with five tin rings through its back: they jingle in time with the camels"""
    o = path([(.046, .18, 1), (.048, .28), (.086, .50), (.128, .86), (.168, 1.18), (.170, 1.34), (.120, 1.45), (.050, 1.50, 1), (.010, 1.40), (-.062, 1.335, 1), (-.066, .90), (-.056, .28), (-.046, .18, 1)], 4); H = [circle(.017, 8, (-.036, z))[::-1] for z in (.50, .68, .86, 1.04, 1.22)]; b = ground(o, .040, .030, 'bright', holes=H, dent=.0035, cell=.14); sc = scratch(b, [(.092, .56), (.120, .86), (.152, 1.20)], 11, .026, 26)
    rg = [hoop(.036, .0095, (-.066, 0, z - .012), (90, 0, 24), 12, 4, TI) for z in (.50, .68, .86, 1.04, 1.22)]; top = lambda x, z: b.top(x, z, False) + .0045; st = two(raised(path([(.060, .62, 1), (.086, .92), (.114, 1.20), (.110, 1.30, 1), (.060, 1.20), (.034, .92), (.026, .62, 1)], 3), .0195, .006, .004, .5, CO), punched([(.046, .67), (.053, .76), (.060, .85), (.068, .94), (.076, 1.03), (.084, 1.12), (.092, 1.21)], .0125, .0262, '#fff0d0'), punched([(x + q, z + .045) for x, z in ((.046, .67), (.053, .76), (.060, .85), (.068, .94), (.076, 1.03), (.084, 1.12)) for q in (.014, -.008)], .0052, .0262, '#fff0d0', 5))
    g = [beaten(circle(.106, 20, (0, .150)), .062, .012, .5, .075, .0035, TI, seed=4), two(at(washer(.050, .010, 0, None, 12, col=CO), (0, -.030, .150)), at(smith(0, 0, 0, .032), (0, -.040, .150)), punched([(math.cos(a) * .078, .150 + math.sin(a) * .078) for a in np.arange(10) / 10 * TAU], .0095, .0325, '#4a3f8a'))]
    pm = [banded([(.024, -.318), (.036, -.312), (.036, -.296), (.026, -.288)], [TI], 10), hoop(.036, .010, (0, 0, -.356), n=12, m=5, kind=TI), tassel((-.024, 0, -.398), .17, .026, CO, SA, 9, tip=SA), tassel((.026, 0, -.396), .13, .022, SE, SA, 9)]
    return [b, sc, *rg, st, *g, whip(-.29, .060, .0245, .0110, CO, SA, 5), *pm], (.050, 0, 1.50)
def shield():
    """the tea tray: eight-sided tin with a rolled edge, a star punched in it, a coral quilt behind, tassels"""
    c8 = lambda w, h, k: np.array([(w - k, -h), (w, -h + k), (w, h - k), (w - k, h), (-w + k, h), (-w, h - k), (-w, -h + k), (-w + k, -h)]); O = c8(.315, .405, .150)
    q = quilted(inset(O, .010), (.17, .21), .010, .018, .020, CO, CO2, step=2, edge=.02); q.p[:, 1] += .006; b = beaten(inset(O, .052), .030, .010, .5, .10, .005, TI, '#9fa9de', seed=6, much=.35); b = at(b, (0, -.026, 0)); e = roll(O, .021, TI, 7, 8, True, y=.012); f = lambda *_: .0425
    ro = []; W = lambda r, n, a0=0: [(math.cos(a0 + i / n * TAU) * r, math.sin(a0 + i / n * TAU) * r * 1.12) for i in range(n)]
    ro += [raised(np.array([(math.cos(a + d) * r, math.sin(a + d) * r * 1.12) for a in np.arange(8) / 8 * TAU for d, r in ((-TAU / 16, .080), (0, .200))]), .0410, .008, .006, .4, CO), punched(W(.236, 16, TAU / 32), .0115, f), punched(W(.150, 8, TAU / 16), .0135, f), punched([(x * .225, z * .300) for x in (1, -1) for z in (1, -1)] + [(0, .322), (0, -.322)], .017, f), at(washer(.074, .018, 0, TI, 16, dome=.022), (0, -.042, 0)), smith(0, 0, .080, .036)]
    hn = [rod([(x * .318, -.010, -.085), (x * .372, -.022, -.070), (x * .384, -.024, 0), (x * .372, -.022, .070), (x * .318, -.010, .085)], .0155, 'brass', 7, 10) for x in (1, -1)]; hp = [steel_(crisp(at(box((.050, .022, .062), .010, 'gold'), (x * .305, -.028, z)), 30), 'brass') for x in (1, -1) for z in (-.085, .085)]
    ts = [tassel((x, -.014, z - .020), .15, .027, cl, SA, 9, tip=SA) for x, z, cl in ((-.165, -.405, CO), (0, -.405, SE), (.165, -.405, CO))]; st = seam(closed_(inset(O, .030)), .027, 34, .010, SA, h=.005)
    return on_arm(bow_(fuse([q, b, e, *ro, *hn, *hp, *ts, st]), .20), .085)
def staff():
    """a fan plaited of palm leaf, bound in sea-green silk, wooden beads on its strings"""
    p = pole(-.95, .80, .025, WO, 9, 1, (-.62, .46), SE, 7); z0, z1 = .800, 1.270; hw = lambda z: np.interp((np.asarray(z) - z0) / (z1 - z0), [0, .08, .22, .42, .60, .78, .90, 1.0], [.050, .115, .180, .218, .214, .168, .105, .020]); m = mat(hw, z0, z1, 10, 4, .0065, (SA, SA, SE, SA, '#f2b95e'), WO, .009, .007, over=-.01)
    Z = np.linspace(z0, z1, 12); O = [(float(hw(z)), z) for z in Z] + [(0, z1 + .014)] + [(-float(hw(z)), z) for z in Z[::-1]]; m2 = twin(mat(hw, z0, z1, 10, 4, .0065, (SA, SA, SE, SA, '#f2b95e'), WO, .009, .007, over=-.01, up=False)); bk = paint_(plate(inset(np.array(O), .012), .008, .003, .6, grid=0), '#c98a44'); e = roll(O, .0140, None, 4, 24, False, SE); e2 = seam(np.array(O), .0125, 12, .011, SA, h=.004, gap=.5); s = [m, m2, bk, e, two(e2)]
    ri = [crisp(pipe([(0, y, .74), (0, y * 1.0, .95), (0, y * .8, 1.29)], [.017, .014, .008], 6, 5, WO), 50) for y in (-.012, .012)]; hd = [whip(.752, .822, (.092, .056), .0117, SE, SA, 4, n=8, k=3), lathe([(.012, 1.278), (.022, 1.286), (.024, 1.300), (.012, 1.318), (0, 1.322)], WD, 8, 2)]
    bs = []
    for x in (1, -1):
        bs.append(cord([(x * .040, -.018, .785), (x * .088, -.022, .765), (x * .104, -.022, .70), (x * .104, -.022, .575)], .0055, SA, WO, n=4, pitch=14)); bs += [bead((x * .104, -.022, z), r, c) for z, r, c in ((.680, .028, SA), (.622, .031, CO if x > 0 else SE))]
    return [p, *s, *ri, *hd, *bs, bow_knot((0, .790), .14, SE, SE2, .034, tails=False), whip(-.15, .17, .0255, .0160, SA, SE, 3), at(quill(0, 0, 0, .023), (0, -.029, .290)), banded([(.018, -.985), (.031, -.975), (.033, -.925), (.026, -.915)], [SE], 9)], (0, 0, 1.03)
def wand():
    """a ladle of coconut on a turned handle; one green drop lies in it, put there with care"""
    h = lathe([(0, -.140), (.014, -.134), (.022, -.116), (.017, -.098), (.022, -.080), (.0235, -.02), (.019, .045), (.0145, .09), (.0125, .20), (.0125, .322)], WO, 10, 1, 45); c = V(0, -.004, .372); r = .066; pr = [(0, .000), (r * .52, .009), (r * .84, .032), (r, .062), (r * .96, .068), (r * .78, .040), (r * .46, .021), (0, .013)]; bw = crisp(turn(pr, 16, WD), 46); q = np.arange(len(bw.p)); bw = at(bw, (0, .030, 0), (90, 0, 0)); bw = at(bw, c); d = np.hypot(bw.p[:, 0], bw.p[:, 2] - c[2]); inn = (bw.n[:, 1] < -.05).astype(float); dye(bw, '#ffcf86', inn); streaks(bw, '#d8894e', 3, 0, 26, .4, .1, .6 * 1); dye(bw, '#ffd894', inn * .7); bw.a[:] = 1 - .3 * inn
    dr = at(orbstone(.034, '#25c9a2', .45, '#d8fff0', '#0f7f86', 10, 7, .8, 3), c + V(0, .004, -.004), (0, 0, 0), (1, .62, 1)); dr.a[:] = np.minimum(dr.a, .55); rm = hoop(r * .985, .0062, c + V(0, -.036, 0), n=18, m=5, col=SE)
    tn = [whip(.272, .300, .0135, .0050, SE, n=8), *[bead((0, 0, z), .0205, cl, k=.6) for z, cl in ((.105, SE), (.130, SA), (.155, CO), (.180, SE))]]
    return [h, bw, dr, rm, *tn, whip(-.072, .040, .0215, .0080, SA, SE, 3), at(quill(0, 0, 0, .0140), (0, -.0205, .072)), cord([(0, 0, -.134), (.018, 0, -.155), (0, 0, -.184), (-.018, 0, -.155), (0, 0, -.134)], .0052, SE, SE2, n=5, seg=10)], tuple(c)
def orb():
    """a ball carved within a ball: palm wood outside, sea green turning loose inside"""
    c = V(0, 0, .172); R0 = .118; L = []; g_ = (1 + math.sqrt(5)) / 2; Q = [unit(V(*q)) for a in (1, -1) for b in (g_, -g_) for q in ((0, a, b), (a, b, 0), (b, 0, a))]; hf = .5 * math.acos(float(np.sort([Q[0] @ q for q in Q])[-2]))
    for i, d in enumerate(Q): M = aim(d); T = np.linspace(0, TAU, 13); r = R0 * math.sin(hf); k = R0 * math.cos(hf); P = np.stack([np.cos(T) * r, np.sin(T) * r, T * 0 + k], 1) @ M.T; s = pipe(P, .0088, 5, 12, WO, ends=(None, None)); s.normals(); u = unit(s.p); dye(s, '#f2b56c', ss(.2, .9, (s.n * u).sum(1)) * .75); dye(s, WD, ss(.2, -.7, (s.n * u).sum(1)) * .7); L.append(s)
    T = np.linspace(.1, math.pi - .1, 9)[::-1]; inn = at(gored([(math.sin(t) * .082, math.cos(t) * .082) for t in T], [SE, SA, SE2], 18, 1, 80, step=1), (0, 0, 0), (22, 14, 0)); L.append(inn); L = [at(fuse(L), c, R(0, 0, 45) if 0 else (14, 0, 24))]
    ft = basket([(.052, .004), (.070, .018), (.068, .038), (.054, .056)], 14, 4, .004, (SA, SE), WO, .005, .006); cap = turn([(.050, .008), (.050, .050)], 12, WD)
    return [*L, ft, cap, hoop(.055, .0085, (0, 0, .058), (0, 0, 0), 14, 5, col=SE), at(quill(0, 0, 0, .017), (0, -.077, .030)), *[bead((math.cos(a) * .072, math.sin(a) * .072, .058), .013, CO) for a in np.radians([-50, -130, 50, 130])]], tuple(c)
