"""Tier 1: the Millwright. Smith: honey leather, cream, cornflower blue, and cogs: the tools of the mill. Scribe: wheat, straw, cream and poppy red."""
from bench import *
HO, CR, BL, PO, WH, WO = '#e39a3c', '#fff0cc', '#4a80ea', '#ea3f3a', '#f7c945', '#c9813f'; IR = 'tin'
def cog(n, r0, r1, c=(0, 0), w=.56, a0=0.0):
    """a cogwheel's outline: n square teeth"""
    o = []
    for i in range(n):
        a = a0 + i / n * TAU; h = math.pi / n * w
        for q, r in ((-h * 1.15, r0), (-h * .85, r1), (h * .85, r1), (h * 1.15, r0)): o.append((c[0] + math.cos(a + q) * r, c[1] + math.sin(a + q) * r))
    return np.array(o)
def ear(p, L=.10, r=.016, d=(0, 0, 1), col=WH):
    """an ear of wheat, cut and dried: fat grains in rows"""
    s = turn([(r * .35, 0)] + [(r * k * math.sin(math.pi * (.16 + .74 * t)), L * t) for i in range(6) for t, k in (((i + .1) / 6, .72), ((i + .55) / 6, 1.12))] + [(0, L * 1.04)], 6, col, bump=lambda a, z: .10 * np.cos(a * 3)); q = np.hypot(s.p[:, 0], s.p[:, 1]) / r; dye(s, '#c8741f', ss(.85, .5, q) * .7); dye(s, '#fff0a0', ss(.4, 1, s.p[:, 2] / L) * .35); return at(s, p, aim(d))
def straw(z0, z1, r, tie=PO): return [whip(z0, z1, r, .0105, WH, '#e8a838', 2, tilt=.25)]
def sword():
    """a great dough cutter: a broad honest blade with a hole to hang it on its nail"""
    o = path([(.030, .085, 1), (.030, .135, 1), (.090, .165, 1), (.108, .45), (.116, .78), (.104, .905, 1), (.020, .955), (-.050, .985, 1), (-.052, .165, 1), (-.030, .135, 1), (-.030, .085, 1)], 4); hl = circle(.020, 10, (-.005, .885))[::-1]
    b = ground(o, .036, .026, 'bright', holes=[hl], dent=.0045, cell=.085); sc = scratch(b, [(.080, .20), (.094, .50), (.102, .85)], 11, .024, 25); rg = two(at(washer(.031, .005, 0, 'brass', 12, r0=.020), (-.005, -.015, .885)))
    st = two(raised(np.array([(-.044, .20), (-.014, .20), (-.014, .74), (-.044, .74)]), .0165, .006, .004, .5, BL)); rv = two(studs([(-.029, z) for z in (.24, .40, .55, .70)], .0095, .022, 'brass'))
    g = [grain(plate(cog(10, .050, .070, (0, .085)), .062, .010, .55, grid=0), HO, 3), two(washer(.034, .010, .030, 'brass', 12, z=.085)), two(at(smith(0, 0, 0, .023), (0, -.040, .085)))]
    return [b, sc, rg, st, rv, *g, *scales(-.115, .050, .050, .040, CR, 'bright', 'brass', 2, 3, 'beak'), whip(-.125, -.095, (.062, .046), .0075, BL, n=8, k=4), cord([(.012, 0, -.112), (.034, 0, -.150), (.012, 0, -.188), (-.014, 0, -.165), (.0, 0, -.118)], .0075, BL, n=5, seg=12)], (-.04, 0, .985)
def greatsword():
    """a sail of the mill: a ladder of ash wood and canvas, its outer lath a ground blade"""
    o = np.array([(.040, .26), (.140, .285), (.185, .34), (.190, 1.33), (.150, 1.43), (.040, 1.45)]); H = [np.array([(.050, z), (.118, z), (.118, z + .145), (.050, z + .145)])[::-1] for z in np.arange(6) * .175 + .355]
    b = ground(o, .038, .030, 'bright', holes=H, grid=.0, much=.6); sc = scratch(b, [(.176, .40), (.178, 1.28)], 13, .026, 22); cv = []
    for i, h in enumerate(H[:4]): q = inset(h[::-1], -.006); c = plate(q, .014, .006, .6, grid=0); paint_(c, (CR, BL)[i % 2]); cv += [c]
    stock = grain(crisp(box((.074, .062, 1.30), .014, WO, (1, 1, 5), top=.72), 30), HO, 2, 2, 12); stock = at(stock, (.0, 0, .86)); ba = [whip(z - .022, z + .022, (.074 * k, .064 * k), .0075, BL, n=8, k=5, c=(.0, 0)) for z, k in ((.34, .97), (.78, .88), (1.22, .80))]; tp = at(lathe([(.020, 0), (.028, .010), (.028, .022), (.010, .040), (0, .044)], WO, 8), (0, 0, 1.505))
    rv = two(studs([(.028, z) for z in (.44, .62, .97, 1.14, 1.40)], .011, .024, 'brass'))
    g = [grain(plate(cog(12, .088, .118, (0, .170), a0=.26), .072, .012, .55, grid=0), HO, 3), two(washer(.060, .010, .034, CR, 14, z=.170, col=CR)), two(at(smith(0, 0, 0, .030), (0, -.044, .170)))]
    return [b, sc, *cv, stock, *ba, tp, rv, *g, whip(-.30, .075, .0235, .0095, HO, BL, 6), banded([(.020, -.375), (.036, -.365), (.040, -.345), (.034, -.322), (.026, -.300)], [WO, WO, BL, WO], 10)], (.10, 0, 1.44)
def shield():
    """the mill's face wheel: boards, twelve wooden cogs on pegs, an iron tyre"""
    R0 = .315; L = staves(circle(R0, 26), 6, .040, ('#ffd07a', '#f4b457'), .006, .008, False, 3); L.append(at(paint_(turn([(R0 - .01, 0), (R0 - .01, .012)], 20, '#9a5a34'), '#9a5a34'), (0, .022, 0), (90, 0, 0))); L += [at(grain(crisp(box((.082, .058, .120), .012, WO, top=.80), 30), HO, i), (math.cos(a) * (R0 + .050), -.004, math.sin(a) * (R0 + .050)), (0, 90 - math.degrees(a), 0)) for i, a in enumerate(np.arange(12) / 12 * TAU + TAU / 24)]
    ty = steel_(raised(circle(R0 + .012, 26), -.004, .040, .008, .6, 'steel', None, [circle(R0 - .040, 26)[::-1]], ang=30), 'tin'); a = np.arange(12) / 12 * TAU + TAU / 24; pg = studs(np.stack([np.cos(a) * (R0 - .014), np.sin(a) * (R0 - .014)], 1), .015, .036, None, .7, 5, WO)
    arm = [raised(shift(path([(.030, .035, 1), (.042, .27, 1), (-.042, .27, 1), (-.030, .035, 1)], 1), (0, 0), 90 * i + 45), .018, .024, .008, .6, BL, ang=30) for i in range(4)]; hub = [at(lathe([(.118, .010), (.122, .030), (.104, .052), (.070, .060), (.066, .082), (.050, .092)], WO, 16, 2, 30), (0, 0, 0), (90, 0, 0)), at(washer(.050, .010, 0, 'brass', 12), (0, -.090, 0)), smith(0, 0, .100, .036)]
    n1 = studs([(math.cos(t) * r, math.sin(t) * r) for t in np.arange(4) / 4 * TAU + TAU / 8 for r in (.15, .23)], .013, .040, 'brass')
    return on_arm(bow_(fuse([*L, ty, pg, *arm, *hub, n1]), .22), .080)
def staff():
    """a little water wheel in a fork of ash wood; wheat tied under it with a red ribbon"""
    p = pole(-.95, .74, .025, HO, 9, 1, (-.60, .46), CR, 7); c = .985; R0 = .165; L = []
    for y in (.034, -.034): L.append(at(grain(raised(circle(R0, 16), -.010, .020, .005, .7, WO, None, [circle(R0 - .036, 16)[::-1]], ang=30) if y > 0 else plate(circle(R0, 16), .018, .005, .6, [circle(R0 - .036, 16)[::-1]], grid=0), WH, 2), (0, y, c)))
    for i in range(8): L.append(at(grain(crisp(box((.032, .100, .092), .007, '#ffe2a0', top=1.12), 30), '#ffe2a0', i, f=9), R(0, 45 * i, 0) @ V(0, 0, R0 + .012) + V(0, 0, c), (0, 45 * i, 0)))
    for i in range(4): L.append(at(grain(crisp(box((.026, .030, .27), .006, WO), 30), WO, i), (0, 0, c), (0, 45 * i + 22.5, 0)))
    ax = [at(lathe([(.040, -.062), (.044, -.050), (.044, .050), (.040, .062)], HO, 10, 1), (0, 0, c), (90, 0, 0)), *[at(banded([(.026, 0), (.026, .014), (.014, .022)], [PO], 8), (0, s * .060, c), (90 if s < 0 else -90, 0, 0)) for s in (1, -1)]]
    fk = [grain(crisp(pipe([(0, s * .010, .70), (0, s * .055, .775), (0, s * .072, .88), (0, s * .072, c + .03)], [.024, .021, .019, .020], 6, 7, HO, 1), 60), HO, 4) for s in (1, -1)]
    we = [q for x, l in ((-56, .18), (56, .18)) for q in (rod([(0, -.012, .72), (math.sin(math.radians(x)) * .10, -.016, .72 + math.cos(math.radians(x)) * .10)], [.006, .005], None, 4, 2, col=WH), ear((math.sin(math.radians(x)) * .09, -.016, .72 + math.cos(math.radians(x)) * .09), l * .72, .023, (math.sin(math.radians(x)), 0, math.cos(math.radians(x)))))]
    return [p, *L, *ax, *fk, *we, whip(.675, .735, .029, .0100, PO, n=8), bow_knot((0, .700), .15, PO, None, .036), *straw(-.15, .17, .0255), at(quill(0, 0, 0, .023), (0, -.029, .285)), banded([(.018, -.985), (.030, -.975), (.032, -.925), (.026, -.915)], [WO], 9)], (0, 0, c)
def wand():
    """a honey dipper turned from pear wood, and still some honey on it"""
    h = lathe([(.0, -.140), (.014, -.134), (.019, -.118), (.012, -.102), (.017, -.092), (.021, -.060), (.023, -.02), (.020, .035), (.0155, .075), (.022, .088), (.022, .098), (.013, .110), (.011, .20), (.012, .262)], HO, 10, 1, 50); pr = [(.012, .255)]
    for i in range(7): t = (i + .5) / 7; r = .050 * math.sin(math.pi * (.16 + .74 * t)) ** .7; pr += [(r * .66, .262 + .158 * i / 7), (r, .262 + .158 * (i + .22) / 7), (r, .262 + .158 * (i + .72) / 7)]
    pr += [(.016, .424), (0, .432)]; hd = lathe(pr, HO, 14, 3, 40); hy = turn([(.026, .268), (.043, .290), (.041, .34), (.034, .372), (.02, .39)], 12, '#ffb01e', bump=lambda a, z: .10 * np.cos(a * 3 + z * 30)); hy.a[:] = .62; hy.k[:] = .8; dye(hy, '#ffe070', ss(.2, 1, noise(hy.p[:, 0] * 50, hy.p[:, 1] * 50, hy.p[:, 2] * 30)) * .7)
    dr = [pipe([(math.cos(a) * .040, math.sin(a) * .040, .300), (math.cos(a) * .046, math.sin(a) * .046, .300 - l * .5), (math.cos(a) * .043, math.sin(a) * .043, .300 - l)], [.007, .005, .0095], 6, 4, '#ffb01e') for a, l in ((-1.2, .080), (-2.3, .050), (.8, .062))]
    for q in dr: q.a[:] = .62; q.k[:] = .8
    return [h, hd, hy, *dr, whip(-.050, .030, .0225, .0080, WH, '#e8a838', 2, tilt=.2), bow_knot((0, .160), .105, PO, None, .012), whip(.150, .172, .0118, .0055, PO, n=6), at(quill(0, 0, 0, .0135), (0, -.0205, .058))], (0, 0, .43)
def orb():
    """a harvest ball of plaited straw with a red ribbon round it"""
    c = V(0, 0, .165); T = np.linspace(.30, math.pi - .30, 11)[::-1]; pr = [(math.sin(t) * .108, c[2] + math.cos(t) * .108) for t in T]; b = basket(pr, 18, 9, .0045, (WH, '#efae3a'), '#d98a32', .005, .007); k = ball(c, .102, '#c9742c', 12, 8)
    rb = [crisp(gored([(.116, c[2] - .017), (.121, c[2] - .012), (.121, c[2] + .012), (.116, c[2] + .017)], [PO], 18), 30), bow_knot((0, c[2]), .125, PO, None, .118), seam([(math.cos(a) * .0, 0) for a in (0, 1)], 0, 1) if 0 else None]
    e = [ear((math.sin(math.radians(x)) * .016, 0, c[2] + .088), .120 - abs(x) * .0008, .0145, (math.sin(math.radians(x)), .1 * (-1) ** i, math.cos(math.radians(x)))) for i, x in enumerate((-46, -16, 16, 46))]
    ft = lathe([(.044, .0), (.064, .004), (.066, .016), (.040, .028), (.034, .042), (.058, .062), (.062, .072), (.040, .080)], WO, 14, 1, 34)
    return [k, b, *rb, *e, whip(c[2] + .096, c[2] + .116, .024, .0060, PO), ft, at(quill(0, 0, 0, .017), (0, -.050, .036), (-20, 0, 0))], tuple(c)
