"""Tier 3: Old Bark. Smith: cut slabs of red bark with cream edges, laced with moss-green cord over good steel. Scribe: Mushroom Felt: raspberry and cream felt cut with shears, and turned mushrooms."""
from bench import *
BK, BK2, CE, MG, MG2 = '#c2432f', '#8a2f3c', '#ffe4b0', '#7ebc3c', '#4f8f34'; RA, RA2, CR = '#e23f7c', '#a82a68', '#fff0d6'
def slab_(o, y, h=.014, seed=0, holes=(), f=13, grid=.062):
    """a slab of bark lying on a side: ribbed skin, a pale cut edge"""
    s = raised(o, y, h, .009, .35, BK, None, holes, grid, relief=lambda x, z, d: .003 * np.sin(x * 190 + 5 * noise(x * 9 + seed, z * 7)) * ss(0, .02, d), ang=26); grain(s, BK, seed, 2, f, .75); dye(s, CE, s.rim * .92); return s
def live(P, amt=.006, seed=0, n=2):
    """an outline as a saw left it by the bark: it wanders"""
    o = path(P, n); g = np.arange(len(o)); d = noise(g * .7 + seed, seed * 3.1) - .5; return o + np.stack([d * 2 * amt, 0 * d], 1)
def lash(z, x0, x1, y, n=3, r=.008, col=MG, dz=None, lean=0.0):
    """cord through a hole at x1, round the back edge x0, and through again: n turns"""
    o = []
    for i in range(n): w = z + (i - (n - 1) / 2) * (dz or r * 1.9); o.append(pipe([(x1, -y * .5, w + lean), (x1 - .006, -y - r * .5, w + lean), (x0 + .012, -y - r * .4, w), (x0 - r * .5, 0, w), (x0 + .012, y + r * .4, w), (x1 - .006, y + r * .5, w + lean), (x1, y * .5, w + lean)], r, 5, 12, col, ends=(None, None)))
    s = fuse(o); s.normals(); dye(s, MG2, ss(.2, -.8, s.n[:, 2]) * .7); return s
def sword():
    """a leaf-shaped blade set in a slab of red bark and tied on"""
    o = path([(.028, .085, 1), (.032, .15), (.074, .32), (.100, .52), (.088, .72), (.045, .90), (-.022, 1.01, 1), (-.036, .86), (-.030, .60), (-.030, .30), (-.030, .085, 1)], 4); b = ground(o, .032, .030, 'bright', dent=.0035, cell=.08); sc = scratch(b, [(.062, .30), (.084, .52), (.074, .72)], 9, .022, 28)
    k = live([(-.030, .115, 1), (.012, .125, 1), (.026, .26), (.030, .46), (.022, .66), (-.012, .80, 1), (-.048, .78), (-.070, .60), (-.066, .40), (-.072, .24), (-.056, .125, 1)], .005, 2, 3); sl = two(slab_(k, .008, .017, 3))
    L = [lash(z, x, .034 + a, .030, 3, .0078, MG, None, .008) for z, x, a in ((.225, -.066, -.004), (.455, -.066, .006), (.675, -.062, .002))]; pg = two(studs([(-.022, z) for z in (.34, .565)], .0115, .024, None, .7, 7, CE))
    g = [at(lathe([(.0, -.100), (.018, -.096), (.026, -.076), (.024, -.03), (.028, 0), (.024, .03), (.026, .076), (.018, .096), (0, .100)], BK, 9, 4, 50), (-.006, 0, .070), (0, 90, 0), (1, 1.15, 1)), whip(-.02, .02, .029, .007, MG, n=9)]; g[1] = at(g[1], (-.006, 0, .070), (0, 90, 0), (1, 1.15, 1))
    return [b, sc, sl, *L, pg, *g, whip(-.095, .050, .0215, .0085, MG, CE, 5), lathe([(0, -.148), (.022, -.142), (.031, -.126), (.026, -.108), (.018, -.095)], BK, 9, 2), banded([(.024, -.110), (.032, -.106), (.032, -.100), (.022, -.094)], [CE], 9), two(smith(.002, .148, .024, .018))], (-.022, 0, 1.01)
def greatsword():
    """three tongues of bark laid one over the other like shingles, steel between them"""
    st = path([(.045, .17, 1), (.045, .23, 1), (.110, .27), (.125, .42), (.118, .60), (.092, .665, 1), (.122, .72), (.128, .88), (.112, 1.02), (.086, 1.065, 1), (.110, 1.12), (.108, 1.26), (.066, 1.40), (0, 1.49, 1), (-.066, 1.40), (-.108, 1.26), (-.110, 1.12), (-.086, 1.065, 1), (-.112, 1.02), (-.128, .88), (-.122, .72), (-.092, .665, 1), (-.118, .60), (-.125, .42), (-.110, .27), (-.045, .23, 1), (-.045, .17, 1)], 2); b = ground(st, .034, .026, 'bright', grid=0)
    P = []
    for i, (z0, z1, w, y) in enumerate(((.225, .690, .086, .020), (.600, 1.085, .088, .012), (1.00, 1.385, .076, .005))): o = live([(w * .55, z0, 1), (w * .92, z0 + .10), (w, z0 + (z1 - z0) * .55), (w * .72, z1 - .06), (0, z1), (-w * .72, z1 - .06), (-w, z0 + (z1 - z0) * .55), (-w * .92, z0 + .10), (-w * .55, z0, 1)], .004, i + 4); P.append(slab_(o, y, .017, i * 3 + 1, grid=.095))
    lc = []
    for z, w, y in ((.635, .056, .040), (1.045, .052, .032)):
        for i in range(3): x = (i - 1) * w * .85; lc += [line([(x - .019, z - .032), (x + .019, z + .032)], .018, y - .002, MG, taper=(.3, .3), h=.010, seg=2), line([(x + .019, z - .032), (x - .019, z + .032)], .018, y + .002, MG2, taper=(.3, .3), h=.011, seg=2)]
    pg = studs([(x, z) for x in (-.040, .040) for z in (.40,)] + [(0, 1.27)], .014, .037, None, .7, 5, CE); pg.p[pg.p[:, 2] > 1.0, 1] += .015
    f = two(fuse(P), *lc, pg, smith(0, .40, .036, .024)); g = [at(lathe([(.0, -.165), (.024, -.158), (.034, -.13), (.028, -.05), (.036, 0), (.028, .05), (.034, .13), (.024, .158), (0, .165)], BK, 9, 4, 50), (0, 0, .150), (0, 90, 0)), *[at(whip(-.022, .022, .036, .0075, MG, n=8), (x, 0, .150), (0, 90, 0)) for x in (-.088, .088)]]
    return [b, f, *g, whip(-.30, .120, .0245, .0105, MG, CE, 6), lathe([(0, -.400), (.030, -.392), (.042, -.366), (.034, -.334), (.024, -.300)], BK, 10, 2), banded([(.034, -.338), (.042, -.332), (.042, -.322), (.026, -.312)], [CE], 10)], (0, 0, 1.49)
def shield():
    """slabs of bark in three rows, one row over the next, all laced together with moss-green cord"""
    L = []; w = .148; bk = grain(plate(path(sym([(0, -.40), (.20, -.38), (.262, -.30, 1), (.262, .40, 1), (.12, .43), (0, .435)]), 2), .022, .006, .6, grid=0), '#a35a3a', 3); L.append(at(bk, (0, .012, 0)))
    for r, (z0, z1, y, n) in enumerate(((-.500, -.090, .006, 4), (-.215, .195, .018, 4), (.070, .462, .030, 4))):
        for i in range(n):
            x = (i - (n - 1) / 2) * w; a = -.022 * abs(x) / .2 * 2; d = (.012, -.010, .006, -.016)[(i + r) % 4]; h = w * .475; o = live([(h * .60, z0 + d - a), (h * .98, z0 + .09 - a), (h, z1 - .03, 1), (h * .88, z1 + d * .6 + a, 1), (-h * .88, z1 - d * .5 + a, 1), (-h, z1 - .03, 1), (-h * .98, z0 + .09 - a), (-h * .60, z0 + d - a), (0, z0 - .022 + d - a)], .003, r * 5 + i); s = slab_(o + [x, 0], y, .017, r * 7 + i * 3, f=11); s.c = tone(s.c, (.95, 1.04, .98, 1.06)[(i * 3 + r) % 4], 1, (-6, 5, 0, 8)[(i + r * 2) % 4]); L.append(s)
    for z, y in ((-.028, .042), (.258, .054)):
        for i in range(4): x = (i - 1.5) * w; L += [pipe([(x - .040, -y + .010, z - .034), (x - .028, -y - .006, z - .022), (x + .028, -y - .006, z + .028), (x + .040, -y + .014, z + .042)], .0115, 4, 4, MG, ends=('round', 'round')), pipe([(x + .040, -y + .010, z - .034), (x + .028, -y - .012, z - .022), (x - .028, -y - .012, z + .028), (x - .040, -y + .014, z + .042)], .0115, 4, 4, MG, ends=('round', 'round'))]
    L += [cord([(x * 1.0, -.052 + .02 * (abs(x) > .25), .440 - .28 * x * x) for x in np.linspace(-.290, .290, 7)], .0135, MG, MG2, n=5, pitch=5.5), at(lathe([(.060, 0), (.066, .012), (.050, .030), (.030, .034), (0, .036)], CE, 12, 2), (0, -.052, .115), (90, 0, 0)), smith(0, .115, .084, .033)]
    return on_arm(bow_(fuse(L), .34), .085)
def staff():
    """a mushroom turned on the lathe, dots of cream let in, with a collar of felt cut with shears"""
    p = pole(-.95, .74, .025, CR, 9, 1, (-.62, -.56, .44), RA, 7); z = .74
    st = banded([(.028, z), (.050, z + .015), (.050, z + .035), (.034, z + .050), (.042, z + .10), (.050, z + .15), (.044, z + .200)], [RA, RA, RA2, CR, CR, CR], 12, 50); H = z + .175
    un = banded([(.042, H + .004), (.105, H - .004), (.158, H - .012), (.176, H + .002)], ['#ffd9b8', '#ffc6a8', CR], 18, 30); pr = [(.176, H), (.192, H + .012), (.190, H + .030), (.180, H + .036), (.176, H + .070), (.150, H + .116), (.146, H + .118), (.140, H + .126), (.098, H + .158), (.050, H + .172), (.030, H + .174), (.026, H + .192), (0, H + .204)]
    cp = banded(pr, [CR, CR, RA2, RA, RA, RA2, RA2, RA, RA, RA, CR, CR], 18, 30); dt = []
    for i, (a, t) in enumerate([(-90, .5), (-52, .75), (-128, .72), (-18, .45), (-160, .42), (20, .78), (55, .5), (95, .7), (130, .45), (165, .76), (-72, 1.35), (30, 1.35), (140, 1.35)]):
        r, zz, nr, nz = np.interp(t, [.4, .8, 1.35], [.177, .162, .120]), H + np.interp(t, [.4, .8, 1.35], [.055, .098, .142]), np.interp(t, [.4, .8, 1.35], [.97, .85, .60]), np.interp(t, [.4, .8, 1.35], [.2, .52, .80]); q = math.radians(a); d = V(math.cos(q) * nr, math.sin(q) * nr, nz); dt.append(at(crisp(turn([(.024 - .003 * (i % 3), -.004), (.022 - .003 * (i % 3), .006), (0, .009)], 9, CR), 40), (math.cos(q) * r, math.sin(q) * r, zz), aim(d)))
    n = 12; A = np.arange(n * 2) / (n * 2) * TAU; col = loft(np.array([np.stack([np.cos(A) * r * (1 if j < 2 else np.where(np.arange(n * 2) % 2, 1.12, .90)), np.sin(A) * r * (1 if j < 2 else np.where(np.arange(n * 2) % 2, 1.12, .90)), zz + 0 * A + (0 if j < 2 else np.where(np.arange(n * 2) % 2, -.012, .012))], 1) for j, (r, zz) in enumerate(((.036, .800), (.060, .795), (.098, .755)))][::-1]), RA, (False, False)); dye(col, '#ff86b0', ss(.06, .10, np.hypot(col.p[:, 0], col.p[:, 1])) * .6)
    a = np.arange(10) / 10 * TAU; sm = stitch3(np.stack([np.cos(a) * .052, np.sin(a) * .052, 0 * a + .802], 1), np.stack([np.cos(a) * .080, np.sin(a) * .080, 0 * a + .781], 1), np.stack([np.cos(a) * .4, np.sin(a) * .4, 0 * a + 1], 1), .009, .005, CR)
    return [p, st, un, cp, *dt, col, sm, whip(-.15, .17, .0255, .0105, RA, CR, 5), at(quill(0, 0, 0, .023), (0, -.029, .275)), banded([(.018, -.985), (.031, -.975), (.033, -.925), (.026, -.915)], [RA], 9)], (0, 0, H + .10)
def wand():
    """a dyer's round brush, its hair still raspberry"""
    h = lathe([(0, -.142), (.012, -.138), (.019, -.120), (.021, -.07), (.023, -.01), (.019, .06), (.015, .125), (.017, .175), (.021, .200)], RA, 10, 2, 50); r1 = banded([(.0215, -.118), (.0245, -.112), (.0245, -.100), (.0220, -.094)], [CR], 10); fe = banded([(.0205, .190), (.0265, .196), (.0265, .212), (.0235, .216), (.0235, .230), (.0290, .234), (.0310, .250), (.0300, .262)], ['tin'], 12, 30); nb = 12
    hr = turn([(.029, .256), (.040, .290), (.044, .325), (.038, .365), (.024, .405), (.009, .440), (.002, .456)], nb, CR, bump=lambda a, z: .09 * np.cos(a * nb / 2)); z = hr.p[:, 2]; k = np.arange(len(hr.p)) % nb % 2; hr.p[:, 0] += .10 * (z - .256) ** 2 * 8 * .5; hr.n = None; hr = crisp(hr, 48); z = hr.p[:, 2]; ramp(hr, [(.256, '#f3cfa0'), (.310, CR), (.335, '#ff8fb8'), (.365, RA), (.456, RA2)]); dye(hr, '#c23a72', ss(.95, .86, np.hypot(hr.p[:, 0] - .4 * (z - .256) ** 2, hr.p[:, 1]) / np.interp(z, [.256, .29, .325, .365, .405, .44, .456], [.029, .040, .044, .038, .024, .009, .003])) * .5)
    fl = [at(crisp(turn([(.0085, 0), (.0075, .004), (0, .0055)], 8, CR), 40), (math.cos(a) * rr, math.sin(a) * rr, zz), aim((math.cos(a), math.sin(a), 0))) for a, zz, rr in ((-1.57, .150, .0150), (.4, .165, .0155), (2.6, .145, .0150))]
    return [h, r1, fe, hr, *fl, whip(-.060, .045, .0215, .0078, CR, RA2, 4), whip(.262, .280, .031, .0055, MG, n=8), at(quill(0, 0, 0, .0135), (0, -.0205, .078)), cord([(0, 0, -.135), (.016, 0, -.158), (0, 0, -.186), (-.016, 0, -.158), (0, 0, -.135)], .005, MG, MG2, n=5, seg=10)], (.016, 0, .45)
def orb():
    """a ball of felt: six gores sewn with great stitches, round dots sewn on, on a cushion ring"""
    c = V(0, 0, .172); T = np.linspace(.06, math.pi - .06, 11)[::-1]; n = 24; g = gored([(math.sin(t) * .112, math.cos(t) * .112) for t in T], [RA, CR], n, 4, 70, bump=lambda a, z: .05 * np.abs(np.sin(a * 3)) ** .5 - .025); L = [g]
    for k in range(6):
        a = k / 6 * TAU; th = np.linspace(.42, math.pi - .42, 7); P = np.stack([np.sin(th) * math.cos(a), np.sin(th) * math.sin(a), np.cos(th)], 1); s = V(-math.sin(a), math.cos(a), 0); L.append(stitch3(P * .1115 - s * .015 + V(0, 0, .004), P * .1115 + s * .015 - V(0, 0, .004), P, .008, .0055, MG))
        b = a + TAU / 12; cl = CR if k % 2 == 0 else RA
        for t, r in ((1.18, .030), (1.95, .022)): d = V(math.sin(t) * math.cos(b), math.sin(t) * math.sin(b), math.cos(t)); dq = at(crisp(turn([(r, -.004), (r * .92, .005), (0, .009)], 10, cl), 40), d * .1125, aim(d)); L.append(dq); q = [(math.cos(w) * r * .72, math.sin(w) * r * .72) for w in np.arange(4) / 4 * TAU]; M = aim(d); A = np.array([M @ V(x * .8, y * .8, 0) for x, y in q]) + d * .119; B = np.array([M @ V(x * 1.35, y * 1.35, 0) for x, y in q]) + d * .115; L.append(stitch3(A, B, np.tile(d, (4, 1)), .006, .004, MG))
    L += [at(q, (0, 0, s * .111), (0 if s > 0 else 180, 0, 0)) for s in (1, -1) for q in (crisp(turn([(.026, -.004), (.024, .006), (.010, .010), (0, .009)], 10, MG), 40),)]; L = [at(fuse(L), c, (0, 0, 14))]
    A = np.linspace(0, TAU, 17); r = pipe(np.stack([np.cos(A) * .060, np.sin(A) * .060, A * 0 + .036], 1), .030, 7, 16, MG, ends=(None, None)); r.n = None; r = crisp(r, 60); a = np.arange(9) / 9 * TAU; st = stitch3(np.stack([np.cos(a - .1) * .083, np.sin(a - .1) * .083, 0 * a + .022], 1), np.stack([np.cos(a + .1) * .083, np.sin(a + .1) * .083, 0 * a + .052], 1), np.stack([np.cos(a), np.sin(a), 0 * a], 1), .008, .005, CR)
    return [*L, r, st, turn([(.055, .006), (.055, .030)], 12, RA2), at(quill(0, 0, 0, .017), (0, -.088, .036))], tuple(c)
