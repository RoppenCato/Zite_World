"""Tier 1, level 5, of the Meadowguard: bronze and green leather, sunflowers and leaves. A skirt of leaves, shoulders like sunflowers."""
from forge import *
GL, GD, BR, YE = '#3f9a4a', '#256b45', '#8f5230', '#ffd23f'
BZ = ('#8a4038', '#d8853c', '#f9c06a', '#fff3c8')
def lea(s, k): dye(s, GL, k); streaks(s, '#66bd52', 3, 2, 9, .4, .12, .5 * k); streaks(s, GD, 8, 2, 8, .36, .12, .5 * k)
def leafT(w, l, col=GL, tip='#a8dc4a', th=.016, rib=BZ):
    return [hleaf(w, l, col, tip, th, rib)]
def leafT_(w, l, col=GL, tip='#a8dc4a', th=.016, rib=BZ):
    """a leaf that hangs from its nought: a plate with a midrib"""
    o = path(sym([(0, -l, 1), (w * .22, -l * .80), (w * .47, -l * .52), (w * .46, -l * .26), (w * .22, 0, 1)]), 4); s = plate(o, th, w * .16, .3, grid=.055); paint_(s, col); dye(s, tip, ss(-l * .35, -l, s.p[:, 2]) * .75); dye(s, tone(C(col), .82, 1.1, -10), ss(0, .02, s.p[:, 0]) * .45); r = line([(0, -.01), (0, -l * .5), (0, -l * .93)], w * .10, s.top, 'gold', h=.004); steel_(r, rib) if rib else dye(r, tip); return [s, r]
def set_(u):
    t = trousers(u, GD, 640, 5, .005); cloth_(t, '#2f7a4c', 5, .45, 7); u.add('legs', t)
    k = knee(u, .064, .050); u.add('legs', mat(k, {0: BZ, 1: BZ}), KW, True); f = flower_(.052, 8, petal=YE, tip='orange', both=False, ns=0, cup=16); K = u.J['LeftLeg']; u.add('legs', at(f, (K[0] + .002, K[1] - .124 + .006 * u.f, .518), (0, 0, 0)), KW, True, k=.8)
    u.add('legs', mat(u.wrap(fuse(leafT(.105, .15, GL)), 'leg', .80, 35, .024), None or {}), None, True) if 0 else None
    u.add('legs', u.wrap(leafT(.150, .20, GL), 'leg', .765, 70, .022), None, True)
    # boots: brown, a bronze leaf up the shin, a cuff of leaves
    u.add('feet', boot(u, 330, 1.05, BR, .15, sole=GD), None, True); u.add('feet', mat(shaft(u, .10, .375, .020, .008, 14, rim=.02), {0: lambda s, k: (dye(s, BR, k), streaks(s, '#c07a44', 3, 2, 9, .4, .12, .5 * k)), 1: BZ}), None, True)
    g = plate(path(sym([(0, -.12, 1), (.040, -.07), (.060, .03), (.044, .11), (0, .19, 1)]), 4), .016, .014, .3, grid=.05); g = [steel_(g, BZ), steel_(line([(0, -.10), (0, .16)], .014, g.top, h=.006), 'gold')]; u.add('feet', u.wrap(g, 'leg', .245, 0, .036), 'LeftLeg', True)
    lf = [u.wrap(leafp(.105, .075, .012, GL, None, tip='#a8dc4a', curl=.15), 'leg', .335, a, lambda x, z: .034 + np.maximum(0, z) * .30) for a in (52, 105, 158, 210, 262, 308)]; u.add('feet', lf, 'LeftLeg', True)
    tc = plate(path(sym([(0, -.075, 1), (.045, -.04), (.055, .02), (.030, .06, 1)]), 4), .014, .012, .3, grid=.05); u.add('feet', onto(steel_(tc, BZ), (.106, -.115, .030), (.074, .118, .066), V(0, -.55, .8), .010, up=(0, .8, .5)), 'LeftToeBase', True)
    # hands
    u.add('hands', glove(u, 400, .0065, GL), 'LeftHand', True); u.add('hands', [steel_(q, BZ) for q in handback(u)], 'LeftHand', True); u.add('hands', mat(cuff(u, .668, .575, .020, .020, 12), {0: BZ, 1: 'gold'}), 'LeftForeArm', True)
    u.add('hands', [u.wrap(leafp(.080, .066, .010, GL, None, tip='#a8dc4a'), 'arm', .592, a, lambda x, z: .042 + np.maximum(0, z) * .35) for a in (20, 90, 160, 232, 308)], 'LeftForeArm', True)
    # chest
    t = trunk(u, GL, .395, 900, .90, .020, 4, .003); lea(t, 1.0); dye(t, GD, ss(.365, .372, np.abs(t.p[:, 0]))); u.add('chest', t)
    c = cuirass(u, .036, 1.450, 1.335, 1.075, .010, 28, .018, .008, vee=.030); u.add('chest', mat(c, {0: BZ, 1: 'gold'}), 'Spine2' if 0 else {'Spine2': lambda p: ss(1.06, 1.22, p[:, 2]), 'Spine1': lambda p: 1 - ss(1.06, 1.22, p[:, 2])})
    fb = flower_(.135, 12, petal=YE, tip='orange', both=False, ns=9, cup=8, hk=.44, thick=.014); u.add('chest', u.wrap(fb, 'torso', 1.295, 180, .062), 'Spine2', k=.85); ff = flower_(.070, 10, petal=YE, tip='orange', both=False, ns=5, cup=10); u.add('chest', u.wrap(ff, 'torso', 1.350, 0, .062), 'Spine2', k=.85)
    lv = [u.wrap(leafp(.165, .080, .014, GL, None, tip='#a8dc4a', bend_=.12 * np.sign(a)), 'torso', 1.295, 180, .050, spin=a) for a in (62, -62, 118, -118)]; u.add('chest', lv, 'Spine2'); u.add('chest', [u.wrap(leafp(.13, .060, .012, GL, None, tip='#a8dc4a', bend_=.15 * np.sign(a)), 'torso', 1.350, 0, .050, spin=a) for a in (75, -75)], 'Spine2')
    u.add('chest', mat(belt(u, 1.025, .056, .040, 22), {0: BR}), 'Hips'); b = flower_(.042, 8, petal='gold', tip='gold', heart=BR, both=False, ns=0); u.add('chest', u.wrap(b, 'torso', 1.025, 0, .056), 'Hips', k=.9)
    for ring, (z, w, l, off, col, tip, n, a0) in enumerate(((1.005, .150, .290, .040, GD, '#5cb84a', 9, 20), (1.010, .165, .235, .054, GL, '#a8dc4a', 9, 0))): [u.add('chest', hang_plate(u, leafT(w, l * (1.0 + .05 * math.sin(i * 2.3)), col, tip, rib='#3f9a3a' if ring == 0 else '#d2f07c'), a0 + i * 40, z, off, .26, spin=4 * math.sin(i * 1.7)), u.skirtw) for i in range(n)]
    g = gorget(u, .042, .006); u.add('chest', mat(g, {0: GL, 1: BZ}), 'Spine2')
    # shoulders: a bronze boss with petals round it, leaves beneath
    c0, rl = (.046, .0, -.004), 40; pr = [(.118, .010, 0), (.120, .030, 0), (.108, .060, 0), (.078, .092, 0), (.040, .110, 0), (.002, .116, 0)]; u.add('shoulders', mat(pauldron(u, pr, c0, rl, n=14), {0: BZ}, 50), PW(.38), st=True, twin=True)
    s = [on_dome(u, ball((0, 0, 0), (.012, .008, .012), 'gold', 6, 4), .118, .116, a, 34, c0, rl, .002, stiff=True) for a in range(0, 360, 60)]; u.add('shoulders', [steel_(q, 'gold') for q in s], PW(.38), st=True, twin=True)
    M = tiltM(rl); Pt = lambda n, L, W, el, r, h, col, tip, a0=0, th=.014, curl=.10: [seat_(leafp(L, W, th, col, None, tip=tip, wide=.5, curl=-curl, soft=1), u.A + (V(*c0) + M @ V(math.sin(a) * r, -math.cos(a) * r, h)) * u.k, M @ (V(math.sin(a), -math.cos(a), 0) * math.sin(math.radians(el)) + V(0, 0, math.cos(math.radians(el)))), M @ (V(math.sin(a), -math.cos(a), 0) * math.cos(math.radians(el)) - V(0, 0, math.sin(math.radians(el)))), 0, u.k) for a in (np.arange(n) / n * TAU + a0)]
    u.add('shoulders', Pt(9, .118, .074, 28, .098, .022, YE, 'orange'), PW(.38), st=True, twin=True, k=.85); u.add('shoulders', Pt(7, .150, .100, 48, .085, .004, GL, '#a8dc4a', .2), PW(.50), st=True, twin=True)
    # an open bronze helm: ribs like a bud's leaves, leaves for wings, a sunflower over his left ear
    rows = [(lambda a: 1.556 - .030 * max(0, -math.cos(math.radians(a))) ** 2, .112, .134, .022, 78), (1.585, .107, .124, .017, 72), (1.650, .114, .130, .013, 66), (1.705, .118, .134, .011, 56), (1.728, .119, .136, .010, 0), (1.746, .119, .136, .010, 0), (1.795, .106, .122, .012, 0), (1.835, .074, .088, .014, 0), (1.856, .034, .042, .015, 0), (1.862, .003, .004, .015, 0)]
    tg = np.zeros((9, 20)); tg[4] = 1; tg[0] = 1; h = helm(rows, 20, .010, tg, 2); u.add('head', [mat(q, {0: BZ, 1: 'gold'}, 44) for q in nape(u, wav=lambda a: .012 * abs(math.sin(math.radians(a * 2.45))))], 'Head'); u.add('head', mat(h, {0: BZ, 1: 'gold', 2: GD}, 44), 'Head')
    cr = [at(leafp(l, .062, .014, GL, None, tip='#a8dc4a', curl=c), (0, y, z), (a, 0, 0)) for y, z, l, a, c in ((-.070, 1.830, .10, -30, -.3), (.0, 1.856, .13, -48, -.3), (.075, 1.835, .15, -84, -.25), (.120, 1.775, .15, -122, -.2))]; u.add('head', [at(q, (0, 0, 0)) for q in cr], 'Head')
    # the cap is a seed that sprouts: two great leaves and a young one out of its top (no wings at the temples: Percy, AD)
    w = [at(leafp(.240, .125, .020, c, None, tip='#a8dc4a', wide=.50, bend_=.16 * sg), (sg * .006, .012, 1.885), (-8, a * sg, 0)) for sg, a, c in ((1, 40, GL), (-1, 52, '#5cb84a'))] + [at(leafp(.120, .060, .014, '#a8dc4a', None, tip='#d6f08a', wide=.5), (0, .012, 1.885), (-14, -6, 0)), paint_(pipe([(0, .006, 1.845), (0, .010, 1.870), (0, .012, 1.900)], [.024, .015, .013], 5, 3), GD)]
    u.add('head', w, 'Head'); f = flower_(.062, 10, petal=YE, tip='orange', both=False, ns=5, cup=12); u.add('head', at(f, (.128, -.040, 1.725), (0, 0, 72)), 'Head', k=.85); b = steel_(ball((-.122, -.030, 1.722), (.012, .024, .024), 'gold', 8, 6), 'gold'); u.add('head', b, 'Head')
