"""Tier 5, level 25, of the Sunlion: white and gold, sun discs, lapis. The lion looks out over his brow, its mane falls down his neck; a sun rises on each shoulder."""
from forge import *
WH, GO = ('#a8a2dc', '#efe7ee', '#fffaf0', '#ffffff'), ('#b0562a', '#f2a52c', '#ffd850', '#fff8c8')
LA, LA2, M1, M2 = '#2f57e0', '#1f3aa8', '#f08a2c', '#ffd878'
def ray(L, W, th=.014, **k): return leafp(L, W, th, 'gold', GO, wide=k.pop('wide', .28), **k)
def sun(r, n=12, gem=True, th=.020, long=.62):
    if r < .10: q = fuse([steel_(plate(rays_out(min(n, 8), r * .60, r, a0=math.pi / 2, w=.86, r_mid=r * .84), th * .8, r * .20, .2, grid=0, ang=10), GO), at(turned([(r * long, -.002), (r * .50, th * .9), (r * .22, th * .7)], GO, 8), (0, 0, 0), (90, 0, 0)), at(cut(r * .26, '#4f7bff', 6, .3, (1, .6, 1)), (0, -th * .7, 0))]); return q
    """a sun's disc with rays, its face to -y"""
    o = [steel_(plate(rays_out(n, r * .60, r, a0=math.pi / 2, w=.86, r_mid=r * .84), th * .8, r * .20, .2, grid=0, ang=10), GO), at(turned([(r * long, -.002), (r * long, th * .55), (r * .50, th * .9), (r * .42, th * .62), (r * .30, th * .9), (.002, th * 1.25)], GO, 12 if r > .1 else 9), (0, 0, 0), (90, 0, 0))]
    if gem: o.append(at(cut(r * .24, '#4f7bff', 7, .3, (1, .6, 1)), (0, -th * .9, 0)))
    return fuse(o)
def legs(u):
    t = trousers(u, LA2, 640, 5, .005); cloth_(t, '#2a45b8', 5, .4, 7); u.add('legs', t); u.add('legs', mat(thigh(u, 48, 150, .605, .775, .022, 9, dip=.045, ridge=.006), {0: WH, 1: GO}), None, True); u.add('legs', mat(knee(u, .062, .040), {0: WH, 1: GO}), KW, True); K = u.J['LeftLeg']; u.add('legs', at(sun(.070, 10, True, .020), (K[0], K[1] - .110 + .006 * u.f, .520)), KW, True)
def feet(u):
    b = boot(u, 330, 1.04, 'steel', .15, sole=LA2, ang=42); m = ss(.024, .018, b.p[:, 2]); steel_(b, WH); dye(b, LA2, m); u.add('feet', b, None, True); tc = plate(path(sym([(0, -.075, 1), (.050, -.045), (.060, .02), (.030, .055, 1)]), 4), .014, .012, .3, grid=.05); u.add('feet', onto(steel_(tc, GO), (.106, -.115, .030), (.074, .118, .066), V(0, -.62, .75), .010, up=(0, .8, .5)), 'LeftToeBase', True)
    u.add('feet', mat(shaft(u, .10, .372, .022, .010, 14, rim=.022, peak=.03), {0: WH, 1: GO}), 'LeftLeg', True); g = steel_(plate(path(sym([(0, -.13, 1), (.030, -.06), (.040, .05), (.0, .13, 1)]), 4), .016, .014, .3, grid=.06), GO); u.add('feet', u.wrap(g, 'leg', .235, 0, .036), 'LeftLeg', True)
    u.add('feet', [u.wrap(ray(l, .050), 'leg', .345, a, lambda x, z: .034 + np.maximum(0, z) * .45) for a, l in ((90, .11), (55, .085), (125, .10), (180, .085), (235, .07), (300, .07))], 'LeftLeg', True)
def hands(u):
    u.add('hands', glove(u, 400, .0065, LA), 'LeftHand', True); q = handback(u); u.add('hands', [steel_(q[0], WH), steel_(q[1], GO)], 'LeftHand', True); u.add('hands', mat(cuff(u, .668, .575, .020, .022, 14, rim=.02), {0: WH, 1: GO}), 'LeftForeArm', True); u.add('hands', u.wrap(sun(.052, 10), 'arm', .612, 90, .038), 'LeftForeArm', True); u.add('hands', [u.wrap(ray(.085, .044), 'arm', .585, a, lambda x, z: .042 + np.maximum(0, z) * .40) for a in (30, 90, 150)], 'LeftForeArm', True)
def chest(u):
    t = trunk(u, LA, .620, 1000, .90, .020, 4, .003); cloth_(t, LA, 2, .4, 9); u.add('chest', t); e = u.tube('arm', [(.500, .012, 1), (.496, .028, 1), (.480, .033, 0), (.462, .033, 0), (.446, .028, 1), (.442, .012, 1)], 11); u.add('chest', mat(e, {0: WH, 1: GO}), {'LeftArm': .5, 'LeftForeArm': .5}, True)
    c = cuirass(u, .036, 1.450, 1.335, 1.090, .010, 28, .020, .008, vee=.03); u.add('chest', mat(c, {0: WH, 1: GO}), 'Spine2'); [u.add('chest', mat(l, {0: GO, 1: WH}), 'Spine') for l, z in lames(u, 1.040, 1.100, 1, .032)]
    u.add('chest', u.wrap(sun(.095, 12), 'torso', 1.335, 0, .054), 'Spine2')
    u.add('chest', mat(belt(u, 1.022, .056, .040, 22, rim=.010), {0: LA2, 1: GO}), 'Hips'); u.add('chest', u.wrap(sun(.056, 10, True, .018), 'torso', 1.022, 0, .054), 'Hips')
    sk = skirt(u, .640, 1.02, .034, .100, 34, .013, 10, None, (0, 1), .034, 1, 4); u.add('chest', mat(sk, {0: '#fff3e2', 1: '#ffc63e', 9: '#c9b4e0'}, 50), u.skirtw)
    for a, w, l in ((0, .125, .33), (56, .120, .25), (304, .120, .25), (106, .115, .24), (254, .115, .24)): p = plate(tongue(w, l, .30, .86), .020, .014, .35, grid=.07); steel_(p, WH); dye(p, LA, 1 - p.rim); p2 = p.n.copy(); p2[:, 1] = -np.abs(p2[:, 1]); p.n, s0 = p2, p.n; metal(p, GO, p.rim); p.n = s0; u.add('chest', hang_plate(u, [p, steel_(line([(0, -l * .22), (0, -l * .78)], .016, p.top, h=.005), GO), at(ball((0, 0, 0), (.018, .010, .018), 'gold', 6, 3), (0, -.012, -l * .16))], a, 1.0, .060, .30), u.skirtw)
    u.add('chest', mat(gorget(u, .054, .008), {0: WH, 1: GO}), 'Spine2')
    cp = Cape((.165, .235, .285, .325, .355), lambda X: .300 + .045 * np.abs(np.asarray(X)) ** 2 - .05 * (1 - np.abs(np.asarray(X))), fold=.016, nf=4, lift=.010); s = mat(cp.make(13, 9, .060, .085), {0: '#fff4e6', 1: '#ffbe3a', 2: LA}, 60); dye(s, '#d9ccf2', ss(.9, .35, s.p[:, 2]) * (s.w == 0) * .6); u.add('chest', s, u.capew); u.add('chest', cp.put(sun(.165, 12, True, .016, .60), 0, .40, .014), u.capew); u.add('chest', [cp.put(steel_(plate(shift(circle(.016, 8), (0, 0)), .012, .006, .3, grid=0), GO), X, v, .012) for X, v in ((-.55, .62), (.55, .62), (-.28, .78), (.28, .78), (0, .84))], u.capew)
    for x in (1, -1): u.add('chest', at(sun(.040, 9), (x * .088, -.078 + .012 * u.f, 1.462), (-30, 0, x * 20)), 'Spine2')
def shoulders(u):
    A, k = u.A, u.k; c0, rl = (.044, 0, -.004), 34; dr = lambda a, r: .035 * r * math.exp(-((a - 90) / 55) ** 2)
    pr = [(.150, -.026, 1), (.160, -.018, 1), (.156, .004, 1), (.150, .004, 0), (.140, .046, 0), (.108, .092, 0), (.056, .118, 0), (.002, .126, 0)]; u.add('shoulders', mat(pauldron(u, pr, c0, rl, drop=dr), {0: WH, 1: GO}, 44), PW(.38), st=True, twin=True)
    for i, (z, r, d) in enumerate(((-.056, .150, .56), (-.100, .138, .72))): p2 = [(r * .97, -.026, 1), (r, -.020, 1), (r * .985, -.002, 1), (r * .96, -.002, 0), (r * .86, .050, 0)]; u.add('shoulders', mat(pauldron(u, p2, (c0[0] + .014 * (i + 1), 0, c0[2] + z), rl + 7 * (i + 1), drop=dr), {0: (LA2, LA, '#7f9dff', '#dfe8ff'), 1: GO}, 44), PW(d), st=True, twin=True)
    # the sun rising behind the shoulder: its rays stand in a half ring, seen from before and behind
    C0 = A + V(.080, .012, .070) * k
    for i in range(8): a = lerp(-48, 118, i / 7); L_ = (.190 if i % 2 == 0 else .140) * k; d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); u.add('shoulders', seat_(leafp(L_, .058 * k, .020, 'gold', GO, wide=.30), C0 + d * .075 * k, (0, -1, 0), d), PW(.38), st=True, twin=True)
    u.add('shoulders', at(steel_(plate(circle(.112, 18), .030, .020, .4, [circle(.052, 12)], 0), GO), C0, (0, 0, 0), k), PW(.38), st=True, twin=True); u.add('shoulders', at(ball((0, 0, 0), (.056, .026, .056), LA, 9, 6), C0, (0, 0, 0), k), PW(.38), st=True, twin=True)
def head(u):
    lo = 1.565; rows = [(lo, .106, .126, .018, 78), (1.610, .112, .131, .015, 74), (1.665, .118, .137, .012, 70), (1.712, .121, .141, .010, 60), (1.740, .122, .142, .010, 10), (1.795, .110, .128, .012, 0), (1.838, .078, .092, .014, 0), (1.862, .034, .042, .015, 0), (1.867, .003, .004, .015, 0)]; tg = np.zeros((8, 20)) + 0; tg[0] = 1; h = helm(rows, 20, .010, tg, 2); u.add('head', mat(h, {0: GO, 1: WH, 2: LA2}, 44), 'Head')
    # the lion's face on his brow
    f = Field(V(-.14, -.27, 1.69), V(.14, .03, 1.93), .0062); f.ell((0, -.090, 1.800), (.100, .084, .074)); f.ell((0, -.172, 1.774), (.054, .050, .040), .022); f.ell((0, -.168, 1.808), (.034, .052, .024), .018); [f.ell((x * .054, -.146, 1.834), (.036, .032, .016), .012, R(0, x * 20, 0)) for x in (1, -1)]; [f.ell((x * .028, -.204, 1.768), (.028, .024, .024), .008) for x in (1, -1)]; [f.ell((x * .052, -.172, 1.812), (.019, .022, .013), .004, cut=True) for x in (1, -1)]
    s = crisp(blob(f, 380, 'gold'), 60); steel_(s, GO); dye(s, '#fff3d0', ss(-.19, -.21, s.p[:, 1]) * ss(1.80, 1.785, s.p[:, 2]) * .8); u.add('head', s, 'Head'); n = ball((0, -.220, 1.797), (.027, .014, .016), '#7a3048', 7, 5); e = [glow(ball((x * .052, -.158, 1.812), (.016, .012, .011), '#7fd0ff', 6, 4), '#8fe0ff', .1) for x in (1, -1)]; u.add('head', [n, *e], 'Head')
    for x in (1, -1): u.add('head', spike([(x * .030, -.200, 1.752), (x * .032, -.210, 1.728), (x * .028, -.206, 1.705)], .011, WH, n=5, seg=3), 'Head'); ea = at(ball((0, 0, 0), (.042, .020, .038), 'gold', 8, 5), (x * .086, -.030, 1.862), (0, x * 32, 0)); steel_(ea, GO); dye(ea, '#b5502c', (ea.p[:, 1] < -.040).astype(float) * .8); u.add('head', ea, 'Head')
    halo = [seat_(leafp((.135 if i % 2 else .160), .085, .024, ('#ffc24a', '#ff9a30')[i % 2], None, tip=M2, wide=.42, curl=-.10, rings=3, soft=1), (math.sin(t) * .100, .000 + .012 * (i % 2), 1.790 + math.cos(t) * .070), (0, -1, .1), (math.sin(t), .50, math.cos(t) * .85)) for i, t in enumerate(np.radians(np.linspace(-122, 122, 13)))]; u.add('head', halo, 'Head', k=.7)
    # the mane: three wreaths of locks, the last falls on his neck
    g = rng(5); c, r = V(0, .010, 1.705), V(.112, .132, .150)
    for w, (n, up_, a0, a1, L_, W_, out_, dn, col) in enumerate(((9, 24, -128, 128, .21, .115, .62, .85, '#ffa83a'), (9, -4, -116, 116, .22, .115, .52, 1.10, M1), (7, -28, -80, 80, .22, .110, .34, 1.35, '#d9662c'))):
        for i in range(n):
            a = 180 + lerp(a0, a1, i / (n - 1)) + g.uniform(-4, 4); p, nn = egg(c, r, a, up_ + g.uniform(-5, 5), -.012); d = unit(nn * out_ + V(0, .25, -dn)); l = L_ * g.uniform(.85, 1.15)
            if abs(math.sin(math.radians(a))) > .55 and w == 2: l *= .55
            u.add('head', seat_(leafp(l, W_, .026, col, None, tip=M2 if w < 1 else '#ffb04a', wide=.45, curl=-.16, rings=3, soft=1), p, unit(np.cross(np.cross(d, nn), d)), d), 'Head', k=.7)
