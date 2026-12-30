"""Tier 9: the Long Winter. Smith: bright steel, ice blue and white quilting, felt, bobbles, steamed wood: snowshoe, sledge, snow knife. Scribe: Glacier Wool: pale turquoise and white cables, silver clasps."""
from bench import *
IB, IB2, SN, WO, ST, RE = '#5fb4f6', '#2c6cd0', '#fbf8ff', '#e0a05c', 'bright', '#f0506a'; TU, TU2, SI = '#7fe3dc', '#2fa3b8', 'silver'
def roll_q(L, r, n=8, m=5, col=IB, pin=SN):
    """a quilted roll lying along x, L long: fat rings with white cord between"""
    P = [(r * .55, -L / 2)]; cl = []
    for i in range(m): z = -L / 2 + L * i / m; d = L / m; P += [(r * .84, z + d * .10), (r * 1.06, z + d * .35), (r * 1.06, z + d * .65), (r * .84, z + d * .90)] ; cl += [col, col, col, col] if i == 0 else [pin, col, col, col]
    P += [(r * .55, L / 2)]; cl += [col]; return at(banded(P, cl, n, 70), (0, 0, 0), (0, 90, 0))
def sword():
    """a snow knife: a broad wedge of bright steel with three hollows, a quilted roll for a guard, a bobble on its end"""
    o = path([(.034, .100, 1), (.040, .130, 1), (.108, .165, 1), (.082, .50), (.056, .80), (.034, .965), (.0, 1.005), (-.034, .965), (-.056, .80), (-.082, .50), (-.108, .165, 1), (-.040, .130, 1), (-.034, .100, 1)], 4); b = ground(o, .040, .024, 'bright', '#7aa2ee', dent=.0032, cell=.08, rim='#f4fbff'); sc = [scratch(b, [(s * .088, .24), (s * .070, .50), (s * .048, .78)], 8, .020, 28 * s) for s in (1, -1)]
    f = two(*[raised(path([(x0 + .011, .205, 1), (x1 + .007, z1 - .05), (x1, z1, 1), (x1 - .007, z1 - .05), (x0 - .011, .205, 1)], 2), .0190, .0045, .004, .5, c) for x0, x1, z1, c in ((-.044, -.022, .58, IB), (0, 0, .82, IB2), (.044, .022, .58, IB))], smith(0, .160, .0195, .022))
    g = [at(roll_q(.255, .034, 9, 5), (0, 0, .075)), *[steel_(crisp(at(turn([(.018, 0), (.026, .004), (.026, .014), (.014, .022)], 9, 'gold'), (s * .124, 0, .075), (0, 90 * s, 0)), 40), ST) for s in (1, -1)]]
    return [b, *sc, f, *g, whip(-.100, .045, .0215, .0085, SN, IB, 3), banded([(.018, -.116), (.027, -.110), (.027, -.100), (.020, -.094)], [ST], 9), pom((0, 0, -.148), .038, RE, 10, 7, 4)], (0, 0, 1.005)
def greatsword():
    """a sledge runner ground to an edge: it curls over at the end; a painted rail behind it on four turned posts"""
    P = [(.070, .22), (.074, .55), (.078, .90), (.076, 1.18), (.050, 1.36), (-.020, 1.455), (-.092, 1.425), (-.112, 1.350), (-.078, 1.305), (-.044, 1.335)]; o = ribbon(P, [.034, .034, .035, .036, .036, .034, .028, .022, .018, .012], [.036, .036, .038, .040, .040, .034, .026, .020, .016, .012], 5, True); b = ground(o, .042, .024, 'bright', '#7aa2ee', grid=0, rim='#f4fbff', ang=22); sc = scratch(b, [(.092, .32), (.100, .80), (.098, 1.15)], 7, .020, 26)
    rl = grain(crisp(pipe([(-.062, 0, .20), (-.064, 0, .60), (-.062, 0, 1.00), (-.040, 0, 1.225), (.030, 0, 1.300)], [.026, .024, .023, .021, .015], 7, 8, IB, .9, (0, 1, 0)), 60), IB, 3, 2, 14, .45); ps = [at(banded([(.012, 0), (.018, .008), (.012, .020), (.018, .046), (.018, .058), (.012, .084), (.018, .096), (.012, .106)], [SN, SN, SN, RE, SN, SN, SN], 6, 50), (-.056, 0, z), (0, 90, 0)) for z in (.36, .60, .84, 1.06)]
    wr = [whip(z - .022, z + .022, (.058, .056), .0095, SN, RE, 3, n=7, k=2.6, c=(-.063, 0)) for z in (.36, .60, .84, 1.06)]; rv = two(studs([(.066, z) for z in (.36, .60, .84, 1.06)], .013, .020, IB2 if 0 else 'brass'))
    g = [at(roll_q(.350, .046, 9, 6), (0, 0, .160)), *[steel_(crisp(at(turn([(.024, 0), (.036, .005), (.036, .018), (.018, .030)], 9, 'gold'), (s * .172, 0, .160), (0, 90 * s, 0)), 40), ST) for s in (1, -1)], two(smith(0, .160, .046, .026))]; nb = steel_(crisp(at(box((.180, .040, .040), .010, 'steel'), (.004, 0, .222)), 30), ST)
    return [b, sc, rl, *ps, *wr, rv, *g, nb, whip(-.30, .110, .0245, .0112, SN, IB, 3), banded([(.022, -.322), (.034, -.316), (.034, -.302), (.024, -.296)], [ST], 10), pom((0, 0, -.368), .052, RE, 11, 8, 3)], (-.03, 0, 1.475)
def shield():
    """a snowshoe: ash wood steamed round, a net of white cord over ice-blue quilting, a cross-bar of bright steel"""
    P = [(0, -.600, 1), (.030, -.560), (.055, -.440), (.140, -.260), (.255, -.020), (.285, .180), (.225, .355), (.110, .435), (0, .455)]; o = path(sym(P), 4); inn = path(sym([(0, -.400, 1), (.10, -.250), (.225, -.020), (.255, .180), (.200, .330), (.100, .403), (0, .420)]), 3); q = quilted(inn, (.150, .185), .020, .016, .016, IB, WO, '#a9dcff', IB2, 2, (0, .02), .03)
    e = [grain(pipe([(p[0], -.012, p[1]) for p in closed_(o)[::1]], .0285, 6, 36, WO, .95, (0, 1, 0), ends=('round', 'round')), WO, 2, 2, 8)]; tl = grain(crisp(pipe([(0, -.012, -.52), (0, -.012, -.655)], [.034, .024], 7, 3, WO, .8, (0, 1, 0)), 60), WO, 3); tw = [whip(-.560, -.500, (.100, .060), .0100, SN, RE, 3, n=9, k=3, c=(0, -.012))]
    nt = []; A, B = arms._seg([inset(inn, -.012)])
    for s in (1, -1):
        for d in np.arange(-3, 4) * .155 + .02:
            T = np.linspace(-.7, .7, 141); Q = np.stack([T, d + s * T * 1.15], 1); k = arms._in(Q, A, B)
            if k.sum() < 12: continue
            Q = Q[k][[0, -1]]; nt.append(line([Q[0], Q[1]], .020, .044 + (.004 if s > 0 else 0), SN, taper=(0, 0), h=.009, seg=5))
    br = [grain(crisp(at(box((w * 2, .034, .052), .010, WO, (3, 1, 1)), (0, -.040, z)), 30), WO, 4, 0, 10) for z, w in ((.245, .262), (-.165, .175))]; bw = [at(whip(-.024, .024, (.070, .062), .0095, SN, RE, 3, n=8, k=4), (x, -.030, z), (0, 90, 0)) for x, z in ((.240, .245), (-.240, .245), (.155, -.165), (-.155, -.165))]
    bs = [at(banded([(.092, 0), (.094, .014), (.076, .028), (.044, .042), (0, .048)], [ST, ST, ST, ST], 18, 30), (0, -.052, .055), (90, 0, 0)), studs([(math.cos(a) * .070, .055 + math.sin(a) * .070) for a in np.arange(6) / 6 * TAU], .0105, .078, 'brass', n=5), smith(0, .055, .099, .034)]; pm = [pom((x, -.060, -.250), .036, c, 9, 6, 3) for x, c in ((-.030, RE), (.034, SN))]
    return on_arm(at(bow_(fuse([q, *e, tl, *tw, *nt, *br, *bw, *bs, *pm]), .26), (0, 0, .06)), .085)
def staff():
    """a skein winder: two bars on a post, and a skein of glacier wool drawn crosswise between them"""
    p = pole(-.95, .74, .025, SN, 9, 1, (-.62, -.56, .46), TU2, 7); z0, z1, w = .820, 1.210, .185; po = lathe([(.026, .735), (.036, .750), (.024, .775), (.024, .800), (.034, z0), (.022, z0 + .05), (.026, (z0 + z1) / 2), (.022, z1 - .05), (.034, z1), (.024, z1 + .040), (.030, z1 + .058), (.022, z1 + .080), (0, z1 + .088)], '#e8d0b0', 9, 2, 50); L = []
    for z, s in ((z0, 1), (z1, -1)):
        L.append(grain(crisp(pipe([(-w - .012, 0, z - s * .028), (-w * .8, 0, z - s * .006), (0, 0, z + s * .004), (w * .8, 0, z - s * .006), (w + .012, 0, z - s * .028)], [.016, .0185, .024, .0185, .016], 8, 12, '#e8d0b0', .9, (0, 1, 0)), 60), '#e8d0b0', 4, 0, 14)); L += [at(banded([(.017, -.014), (.022, -.010), (.022, .010), (.016, .018), (0, .022)], [SI], 9, 40), (x * (w + .010), 0, z - s * .026), (0, 90 * x, 0)) for x in (1, -1)]
    k = w * .82; sk = []
    for i, (a, b, y) in enumerate((((-k, z0), (k, z1), .030), ((k, z0), (-k, z1), .044), ((-k, z0), (-k, z1), .0), ((k, z0), (k, z1), .0))):
        for s in ((1, -1) if i < 2 else (1,)):
            for j in ((-1, 0, 1) if i < 2 else (-1, 1)): c = (TU, SN, TU)[j + 1] if i < 2 else (SN, TU)[(j + 1) // 2]; dx = j * .0215; sk.append(crisp(pipe([(a[0] + dx, 0 + s * .016, a[1] - .020), (a[0] + dx, -s * .020, a[1] + .012), ((a[0] + b[0]) / 2 + dx, -s * (y if i < 2 else .012), (a[1] + b[1]) / 2 + dx), (b[0] + dx, -s * .020, b[1] - .012), (b[0] + dx, s * .016, b[1] + .020)], .0135, 5, 7, c, ends=(None, None)), 70))
    tie = whip((z0 + z1) / 2 - .028, (z0 + z1) / 2 + .028, (.112, .140), .0125, RE, n=8, k=2.4); cl = two(at(washer(.026, .012, 0, SI, 12), (0, -.052, (z0 + z1) / 2))) if 0 else None
    return [p, po, *L, *sk, tie, whip(-.15, .17, .0255, .0160, TU, SN, 2), at(quill(0, 0, 0, .023, 'silver'), (0, -.029, .290)), banded([(.018, -.985), (.031, -.975), (.033, -.925), (.026, -.915)], [SI], 9)], (0, 0, (z0 + z1) / 2)
def wand():
    """a tuning fork of silver in a knitted grip; it hums, and one feels it in the teeth"""
    q = [(-.040, 0, .455), (-.040, 0, .36), (-.040, 0, .285), (-.028, 0, .238), (0, 0, .220), (.028, 0, .238), (.040, 0, .285), (.040, 0, .36), (.040, 0, .455)]; f = steel_(crisp(pipe(q, .0145, 4, 24, 'steel', None, (0, 1, 0), twist=0, ends=('flat', 'flat')), 30), SI); f = f; st = banded([(.012, .110), (.012, .190), (.020, .198), (.024, .212), (.018, .226), (.012, .232)], [SI], 9, 40)
    cl = [banded([(.019, .078), (.028, .084), (.028, .100), (.020, .108), (.015, .118)], [SI], 10, 40), banded([(.016, -.112), (.027, -.106), (.027, -.094), (.020, -.088)], [SI], 10, 40), pom((0, 0, -.138), .029, TU, 9, 6, 3)]; co = turn([(.021, -.092), (.0225, -.04), (.022, .03), (.020, .082)], 10, SN); cb = [cable([(math.cos(a) * .0205, math.sin(a) * .0205, -.088), (math.cos(a) * .0215, math.sin(a) * .0215, .0), (math.cos(a) * .0195, math.sin(a) * .0195, .080)], .0070, TU, n=4, turns=4, up=(math.cos(a), math.sin(a), 0)) for a in np.arange(4) / 4 * TAU + .78]
    wr = [at(whip(-.012, .012, (.036, .036), .0060, RE, n=8, k=4), (x * .040, 0, .300)) for x in (1, -1)]; b = two(at(quill(0, 0, 0, .0145, 'gold'), (0, -.0225, .212))); return [f, st, *cl, co, *cb, *wr, b, *[whip(z - .004, z + .004, .0185, .0045, TU2, n=4, c=(x * .040, 0)) for x in (1, -1) for z in ()]], (0, 0, .44)
def orb():
    """a humming top, turned and painted, its whipping cord still round it, asleep in a silver stand"""
    c = V(0, 0, .172); t = banded([(0, .050), (.010, .060), (.016, .076), (.046, .098), (.072, .116)], [SI, SI, SI, TU2], 24, 30); t = [t, gored([(.072, .116), (.090, .1315), (.107, .149)], [RE, SN], 24, 1, 40, step=1), banded([(.107, .149), (.118, .170), (.115, .188), (.098, .204)], [TU, SI, TU], 24, 30), gored([(.098, .204), (.080, .2135), (.060, .2225)], [TU2, SN], 24, 1, 40, step=1), banded([(.060, .2225), (.034, .230), (.020, .238), (.016, .262), (.020, .270), (.020, .288), (.012, .298), (0, .301)], [TU, TU, SI, SI, SI, SI, SI], 16, 30)]
    co = whip(.236, .262, .0185, .0062, RE, n=9); tl = cord([(.020, -.004, .250), (.060, -.030, .246), (.112, -.052, .212), (.130, -.060, .160), (.128, -.066, .112)], .0052, RE, '#a82a58', n=5, pitch=9); tg = at(lathe([(0, -.020), (.0085, -.016), (.0085, .016), (0, .020)], WO, 7), (.128, -.066, .106), (0, 70, 20))
    st = [hoop(.060, .0090, (0, 0, .096), (0, 0, 0), 16, 5, kind=SI), hoop(.052, .0080, (0, 0, .012), (0, 0, 0), 16, 5, kind=SI)] + [rod([(math.cos(a) * .060, math.sin(a) * .060, .096), (math.cos(a) * .072, math.sin(a) * .072, .060), (math.cos(a) * .054, math.sin(a) * .054, .030), (math.cos(a) * .066, math.sin(a) * .066, .004)], [.007, .0085, .0075, .009], SI, 6, 7) for a in np.arange(3) / 3 * TAU + .52] + [banded([(.012, .012), (.018, .018), (.018, .040), (.010, .048), (0, .050)], [SI], 9), hoop(.030, .006, (0, 0, .014), (0, 0, 0), 10, 4, kind=SI)] + [rod([(math.cos(a) * .012, math.sin(a) * .012, .016), (math.cos(a) * .052, math.sin(a) * .052, .012)], .006, SI, 5, 2) for a in np.arange(3) / 3 * TAU + .52]
    return [*t, co, tl, tg, *st, at(quill(0, 0, 0, .018, 'gold'), (0, -.0610, .094), (0, 0, 0))], tuple(c)
