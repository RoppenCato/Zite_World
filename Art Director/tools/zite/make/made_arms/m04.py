"""Tier 4: the Dwarf Forge. Smith: dark blue hide, copper beaten in dents, orange thread; square, stepped, heavy. Scribe: Mountain Wool: heather violet, cream, mustard; the spinner's tools."""
from bench import *
DB, DB2, OT, CO = '#2a49a8', '#4a74dc', '#ff8a2c', 'copper'; HE, HE2, CR, MU = '#9a62d6', '#c79af2', '#fff2da', '#f4b22e'; WO = '#b8683c'
def cuts(b, x0, x1, z0, z1, n, col='#eaf3ff', w=.004):
    """the crossing cuts of a file on a face"""
    Z = np.linspace(z0, z1, n); A = np.stack([np.full(n, x0), Z], 1); B = np.stack([np.full(n, x1), Z + (x1 - x0) * .75], 1); return two(flats(A, B, w, b.top, .0014, col), flats(np.stack([A[:, 0], B[:, 1]], 1), np.stack([B[:, 0], A[:, 1]], 1), w, b.top, .0010, '#33479c'))
def sword():
    """forged from a great file: its back in three steps, a copper shoe on every step, the file's cuts left in the face"""
    o = np.concatenate([path([(.036, .085, 1), (.036, .135, 1), (.080, .165, 1), (.092, .45), (.090, .78), (.062, .94), (.012, 1.00, 1)], 4, False), [(.004, .80), (-.030, .80), (-.030, .52), (-.062, .52), (-.062, .165), (-.036, .135), (-.036, .085)]]); b = ground(o, .044, .026, 'steel', '#5067b8', dent=.003, cell=.09); sc = scratch(b, [(.066, .22), (.080, .5), (.074, .80)], 9, .024, 28)
    f = cuts(b, .004, .046, .19, .74, 10); sh = []
    for x0, x1, z0, z1 in ((-.068, -.018, .335, .528), (-.037, .010, .625, .808), (-.068, -.018, .160, .215)): q = beaten(np.array([(x1, z0), (x1, z1), (x0, z1), (x0, z0)]), .064, .010, .6, .10, .003, CO, seed=3); sh += [q, two(studs([((x0 + x1) / 2, z) for z in ((z0 + .035, z1 - .035) if z1 - z0 > .1 else ((z0 + z1) / 2,))], .0105, .031, 'steel', n=5))]
    g = [steel_(crisp(at(box((.215, .062, .046), .012, 'gold', belly=.05), (.004, 0, .072)), 30), CO), *[steel_(crisp(at(box((.034, .078, .066), .010, 'gold'), (x, 0, .072)), 30), 'steel') for x in (-.108, .116)], two(smith(.004, .072, .034, .021))]
    pm = [steel_(crisp(at(box((.118, .058, .060), .010, 'steel'), (0, 0, -.142)), 30), 'steel'), steel_(crisp(at(box((.040, .066, .068), .008, 'gold'), (0, 0, -.142)), 30), CO), steel_(crisp(at(box((.024, .064, .066), .008, 'gold'), (.052, 0, -.142)), 30), CO)]
    return [b, sc, f, *sh, *g, whip(-.112, .050, .0225, .0095, DB, OT, 4), *pm], (.012, 0, 1.0)
def greatsword():
    """a joiner's chisel for giants: it widens to a slanting edge; copper beaten round its neck, a hide sleeve sewn with orange thread"""
    o = np.array([(.052, .18), (.052, .30), (.076, .34), (.118, 1.18), (.128, 1.31), (-.118, 1.475), (-.108, 1.18), (-.076, .34), (-.052, .30), (-.052, .18)]); hl = np.array([(-.030, 1.10), (.030, 1.10), (.030, 1.17), (-.030, 1.17)])[::-1]; b = ground(o, .052, .024, 'steel', '#5067b8', holes=[hl], dent=.0038, cell=.13); bv = two(flats([(-.106, 1.415)], [(.112, 1.268)], .060, b.top, .002, '#e4eeff')); sc = scratch(b, [(-.100, 1.395), (.106, 1.258)], 9, .052, 78, .005, '#ffffff', .0034)
    fr = two(raised(inset(hl[::-1], -.020), .022, .009, .006, .5, CO, CO, [hl])); cp = beaten(np.array([(.084, .36), (.100, .74), (0, .82), (-.100, .74), (-.084, .36)]), .076, .014, .55, .085, .005, CO, seed=5); rv = two(studs([(.066, .40), (-.066, .40), (.078, .71), (-.078, .71), (0, .775)], .014, .036, 'steel', n=5), smith(0, .57, .037, .034))
    g = [steel_(crisp(at(box((.40, .070, .056), .014, 'gold', (3, 1, 1), belly=.08), (0, 0, .160)), 30), CO), *[steel_(crisp(at(box((.052, .094, .094), .014, 'steel'), (x, 0, .160)), 30), 'steel') for x in (-.196, .196)], *[steel_(crisp(at(box((.020, .080, .074), .006, 'steel'), (x, 0, .160)), 30), 'steel') for x in (-.100, .100)]]
    sl = [paint_(crisp(loft(np.array([np.concatenate([oval(w, d, 10, 4), np.full((10, 1), z)], 1) for z, w, d in ((.195, .140, .078), (.205, .152, .084), (.330, .166, .080), (.345, .154, .070))])), 50), DB), two(seam([(-.07, .322), (.07, .322)], .040, 6, .008, OT), seam([(-.066, .216), (.066, .216)], .042, 6, .008, OT))]
    return [b, bv, sc, fr, cp, rv, *g, *sl, whip(-.30, .125, .0250, .0110, DB, OT, 5), steel_(crisp(at(box((.074, .074, .078), .016, 'steel'), (0, 0, -.345)), 30), 'steel'), banded([(.030, -.312), (.040, -.306), (.040, -.290), (.028, -.282)], [CO], 10), two(studs([(0, -.345)], .018, .036, CO))], (-.10, 0, 1.46)
def shield():
    """the bottom of the great kitchen pan, its handle still on; a rim of dark blue hide sewn round it"""
    R0 = .375; b = beaten(circle(R0, 30), .046, .020, .5, .115, .0085, CO, seed=2, much=.4, shine=.45)
    A = np.linspace(0, TAU, 31); hd = pipe(np.stack([np.cos(A) * R0, A * 0, np.sin(A) * R0], 1), .034, 7, 30, DB, .8, (0, 1, 0), ends=(None, None)); hd.n = None; hd = crisp(hd, 70); hd.normals(); dye(hd, DB2, ss(.2, 1, -hd.n[:, 1]) * .5); st = seam(ringp(R0 - .012, 30), .031, 26, .010, OT, cross=.040, h=.006)
    hb = path([(.040, .270, 1), (.048, .36), (.026, .46), (.030, .565), (.052, .60), (.050, .655), (.018, .685), (-.018, .685), (-.050, .655), (-.052, .60), (-.030, .565), (-.026, .46), (-.048, .36), (-.040, .270, 1)], 3); hl = circle(.024, 10, (0, .632))[::-1]; h = steel_(plate(hb, .034, .012, .45, [hl], grid=0), 'black'); h = at(h, (0, -.030, 0)); rv = studs([(0, .30), (-.022, .345), (.022, .345)], .016, .044, 'brass')
    ri = [steel_(raised(circle(.172, 22), .023, .010, .006, .5, CO, None, [circle(.148, 22)[::-1]]), 'brass'), at(washer(.070, .024, 0, 'steel', 14, dome=.012), (0, -.022, 0)), smith(0, 0, .054, .042)]; pa = patch(shift(path([(-.062, -.05, 1), (.058, -.055, 1), (.064, .05, 1), (-.055, .058, 1)], 1), (.205, -.165), -24), .020, 'brass', n=8, kind='brass', rivets='steel', h=.009)
    return on_arm(at(bow_(fuse([b, hd, st, h, rv, *ri, *pa]), .26), (0, 0, -.06)), .085)
def staff():
    """a spinner's distaff: a cone of combed heather wool tied on with mustard ribbon, bobbles hanging from it"""
    p = pole(-.95, .74, .025, WO, 9, 1, (-.62, .46), MU, 7); z = .80; H = .50; pr = [(.030, z)]; m = 8; rr = lambda t: .046 + .128 * math.sin(math.pi * min(1, t * .78 + .10)) ** .8 * (1 - .52 * t)
    for i in range(m): t = (i + .5) / m; pr += [(rr(i / m) * .94, z + H * i / m + .002), (rr(t) * 1.10, z + H * t)]
    pr += [(.030, z + H - .004), (.024, z + H)]; w = turn(pr, 14, HE, bump=lambda a, zz: .05 * np.cos(a * 3 + zz * 26)); w.normals(); q = np.arange(len(w.p)) // 14 % 2; dye(w, HE2, (q == 1) * (.35 + .5 * noise(w.p[:, 0] * 26, w.p[:, 1] * 26, w.p[:, 2] * 40)) * .9); dye(w, '#6a3aa8', (q == 0) * .6); dye(w, CR, ss(.62, .8, noise(w.p[:, 0] * 14 + 5, w.p[:, 1] * 14, w.p[:, 2] * 18)) * .5 * (q == 1))
    rb = []
    for s in (1, -1): T = np.linspace(.03, .93, 15); P = [(math.cos(s * t * 8.6 - 1.57) * (rr(t) * 1.10 + .008), math.sin(s * t * 8.6 - 1.57) * (rr(t) * 1.10 + .008), z + H * t) for t in T]; k = crisp(pipe(P, .0175, 4, 22, MU, .45, (0, 0, 1), ends=(None, None)), 40); rb.append(k)
    tp = lathe([(.030, z + H - .012), (.050, z + H), (.050, z + H + .014), (.022, z + H + .028), (.030, z + H + .052), (.024, z + H + .074), (0, z + H + .084)], WO, 10, 3); ft = banded([(.024, .735), (.052, .750), (.086, .775), (.088, .795), (.060, .806)], [WO, MU, WO, WO], 14); bb = []
    for x, l, c in ((-1, .16, CR), (1, .20, MU)): bb += [cord([(x * .060, -.030, .790), (x * .092, -.040, .770), (x * .096, -.040, .77 - l * .5), (x * .096, -.040, .78 - l)], .0062, CR, HE, n=5, pitch=7), pom((x * .096, -.040, .765 - l), .042, c, 9, 6, 2 + x)]
    return [p, w, *rb, tp, ft, bow_knot((0, .800), .17, MU, None, .092), *bb, whip(-.15, .17, .0255, .0105, HE, CR, 4), at(quill(0, 0, 0, .023), (0, -.029, .275)), banded([(.018, -.985), (.031, -.975), (.033, -.925), (.026, -.915)], [MU], 9)], (0, 0, z + H * .5)
def wand():
    """a drop spindle: a whorl with a ring of inlay, the first cop of heather yarn wound on it, a hook at its end"""
    sh = lathe([(0, -.140), (.012, -.134), (.021, -.115), (.016, -.095), (.022, -.075), (.0235, -.02), (.020, .05), (.015, .11), (.013, .26), (.011, .37), (.014, .378), (.014, .390), (.006, .400)], WO, 10, 1, 45); wh = banded([(.018, .118), (.052, .122), (.078, .130), (.084, .142), (.078, .153), (.062, .157), (.044, .159), (.018, .164)], [WO, WO, MU, MU, WO, CR, WO], 18, 30)
    pr = [(.020, .160)]; m = 9
    for i in range(m): t = (i + .5) / m; r = .046 * math.sin(math.pi * (.30 + .62 * t)) ** .8 + .004; pr += [(r * .90, .162 + .168 * i / m), (r * 1.08, .162 + .168 * t)]
    pr += [(.014, .332)]; y = turn(pr, 12, HE); q = np.arange(len(y.p)) // 12 % 2; y.p[:, 2] += .22 * y.p[:, 0]; y.n = None; y.normals(); dye(y, HE2, (q == 1) * .55); dye(y, '#6a3aa8', (q == 0) * .55)
    hk = rod([(0, 0, .392), (0, 0, .418), (.012, 0, .436), (.026, 0, .428), (.026, 0, .412)], .0050, 'brass', 5, 9); th = cord([(.030, -.020, .270), (.022, -.016, .330), (.012, -.008, .385), (.020, -.002, .432), (.050, 0, .40), (.066, .0, .34), (.060, .0, .27), (.072, .0, .215)], .0048, HE2, HE, n=5, pitch=9, seg=16)
    return [sh, wh, y, hk, th, pom((.074, 0, .195), .019, MU, 8, 6, 3), whip(-.065, .045, .0215, .0080, CR, HE, 3), at(quill(0, 0, 0, .0140), (0, -.0195, .078)), studs([], .01) if 0 else None, *[at(washer(.0075, .003, 0, None, 6, col=CR), (math.cos(a) * .070, math.sin(a) * .070, .1555), (-90, 0, 0)) for a in np.arange(7) / 7 * TAU]], (0, 0, .39)
def orb():
    """a ball of yarn, wound the way one winds it, two needles stuck through"""
    c = V(0, 0, .150); L = [ball(c, .104, '#7a48b8', 14, 10)]; g = rng(5)
    for k, (ax, col, n) in enumerate((((.9, .1, .5), HE, 5), ((-.5, -.35, .85), HE2, 4), ((.15, .95, .35), HE, 4), ((-.8, .5, .2), CR, 2), ((.35, -.7, .75), HE, 3))):
        M = aim(unit(V(*ax)))
        for i in range(n): d = (i - (n - 1) / 2) * .0175; r = math.sqrt(.113 ** 2 - d * d) + .002 * (k % 3); A = np.linspace(0, TAU, 19); P = np.stack([np.cos(A) * r, np.sin(A) * r, A * 0 + d], 1) @ M.T + c; s = pipe(P, .0092, 4, 18, col, ends=(None, None)); s.normals(); dye(s, sunny(C(col), 1), ss(.3, 1, (s.n * unit(s.p - c)).sum(1)) * .35); L.append(s)
    nd = []
    for a, b, cl in (((-.135, -.03, .035), (.120, .02, .300), MU), ((.150, .025, .055), (-.105, -.02, .315), '#e2528e')): a, b = V(*a), V(*b); d = unit(b - a); nd += [pipe([a, b - d * .02, b], [.0068, .0068, .0068], 6, 3, WO, ends=('tip', None)), at(banded([(.0068, 0), (.016, .002), (.021, .014), (.016, .028), (0, .033)], [cl], 9, 60), b - d * .006, aim(d))]
    tl = cord([(.085, -.055, .080), (.098, -.075, .050), (.085, -.092, .030), (.050, -.100, .034), (.020, -.095, .044)], .0080, HE, '#6a3aa8', n=5, pitch=7); lb = [raised(path([(-.024, -.030, 1), (.024, -.030, 1), (.024, .024, 1), (0, .040, 1), (-.024, .024, 1)], 1), 0, .003, .002, .5, CR), at(quill(0, -.004, .003, .015), (0, 0, 0))]
    return [*L, *nd, tl, at(fuse(lb), c + V(.012, -.121, -.040), (-20, 0, 8)), cord([c + V(.012, -.120, .002), c + V(.03, -.122, .030), c + V(.02, -.112, .05)], .004, CR, MU, n=4)], tuple(c)
