"""07 of the Mistweaver: a deep hood and a cloak of rags that end in mist, great shells on the shoulders, ribs of bone down the back, small wisps that go along."""
from sew import *
BOG, DARK, MIST, GLOWG, BONE, REED, PINK = '#3f8f74', '#23566a', '#c8f5cf', WISP, '#f6e3ba', '#b9b04e', '#ffab95'
HIDES = {'hides_hair': True, 'hides_beard': False}
def rag(N, ang, row, L, w, cs, lit=0.0, seed=0, m=7, **k):
    """a torn strip; lit: how much its end shines, like mist with a light in it"""
    g = rng(seed); W = [w * q * g.uniform(.85, 1.15) for q in (.8, 1, .95, 1.05, .8, .62, .05)]; q = tongue(N, ang, row, L, W, m=m, n=3, **k); q.fold = np.broadcast_to(np.array([-.5, .7, -.3])[None], (m, 3)).copy(); s = q.skin(cs[1], ramp=[(0, cs[0]), (.55, cs[1]), (1, cs[2])], fold=.8)
    if lit: t = (s[0].src // 3) / (m - 1); s[0].a = 1 - lit * ss(.45, 1, t); s[0].k = ss(.4, .9, t) * .8
    return s
def wisp(r=.026): o = ball((0, 0, 0), r, GLOWG, 7, 5); glow(o, '#d8ffb8', .02); t = [horn([(r * .3 * math.cos(a), r * .3 * math.sin(a), r * .4), (r * .9 * math.cos(a), r * .9 * math.sin(a), r * 1.5), (r * .3 * math.cos(a + .8), r * .3 * math.sin(a + .8), r * 2.8)], r * .60, 4, GLOWG, 3) for a in (0, 3.0)]; [glow(q, GLOWG, .15) for q in t]; s = fuse([o, *t]); s.k[:] = 1; return s
def legs(c):
    s = cone(c, flare(.335), .985, n=36, m=7, k=10, amp=.018, seed=11, hem=lambda a: .05 * abs(math.sin(rad(a * 5))) + .03 * math.sin(rad(a * 3 + 50))); o = s.skin(DARK, ramp=[(0, '#26406e'), (.6, DARK), (1, '#2f8a86')]); b = cone(c, flare(.335), .985, n=24, m=8, k=0, amp=0); L = []
    for j, (z, ln, w, n, cs, lit) in enumerate(((.56, .42, .135, 12, (DARK, BOG, MIST), .55), (.80, .44, .125, 11, ('#26566e', BOG, '#8ed8a4'), .25))):
        for i in range(n): L.append(rag(b, (i + .5 * j) / n * 360 + 5 * math.sin(i * 7), (.985 - z) / .865 * 7, ln * (1 + .24 * math.sin(i * 2.9 + j)), w, cs, lit, i + 20 * j, out=[.008 + .010 * j, .020 + .012 * j], curl=.05, cup=.012, lean=.05 * math.sin(i * 4.1)))
    return [trousers(c, col='#2c4a5e', tris=480), o, L]
def chest(c):
    b = body_(c, .022, 850, col=BOG); streaks(b, DARK, 3, 2, 12, .45, .15, .6); h = Hang(c, [(1.03, .20, .137, .152), (.90, .240, .175, .192), (.70, .285, .228, .242)], .045); t = cone(c, h, 1.02, n=30, m=4, k=8, amp=.012, z1=.76, seed=2); L = [t.skin(DARK, ramp=[(0, DARK), (1, BOG)])] + [rag(t, i * 36 + 12, 0, .30 + .08 * math.sin(i * 3.3), .12, (BOG, '#5fb488', MIST), .3, i, out=[.004, .016], curl=.03, cup=.01) for i in range(10)]
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .030), (.48, .040, .064), (.60, .056, .120), (.655, .070, .160)], n=16, m=7, droop=45, slant=.04, k=6, amp=.012, seed=4); sl_ = sl.skin(BOG, ramp=[(0, DARK), (.6, BOG), (1, '#7cc99a')], lining='#17405a'); fr = [rag(sl, i * 2, 4.8, .19 if i in (0, 1, 7) else .12, .085, (BOG, '#7cc99a', MIST), .5, i, m=5 if 0 else 7, out=.005, curl=.02) for i in range(8)]; inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(REED)
    be = band(c, .985, 1.05, .034, .018, 28).skin('greenbronze'if 0 else '#6f9a5a'); metal(be[0], 'greenbronze'); sh = c.lay(at(shell(.105, .028, 62, 8), (0, 0, -.055)), 'front', (0, 1.02), .052, 'Hips')
    k = cape(c, 1.46, .44, .34, .72, 13, 9, .055, 5, .022, 8, skirt=h, out=.050, clear=.065, hem=lambda u: .06 * math.sin(u * 9)); ks = k.skin(BOG, ramp=[(0, DARK), (.5, BOG), (1, '#9be2b0')]); LV = [rag(k, 12 * (i + .5) / 7, 5.6, .40 * (1 + .25 * math.sin(i * 2.3)), .13, (BOG, '#8edcaa', '#e6ffd8'), .65, i + 5, out=[.004, .012], curl=.04, lean=.04 * math.sin(i * 5)) for i in range(7)] + [rag(k, 12 * (i + .5) / 6, 2.6, .34 * (1 + .2 * math.sin(i * 3.1)), .13, (DARK, '#54ab86', '#a8ecb8'), .35, i + 15, out=[.010, .022], curl=.04, lean=.03 * math.sin(i * 7)) for i in range(6)]
    ribs = []
    for i in range(4): z = 1.36 - i * .080; w = .115 - .012 * i; ribs += [au_(horn([(x * .006, -.004, 0), (x * w * .6, -.022, .018), (x * w, -.010, -.022)], .015, 6, BONE, 6)) for x in (1, -1)]; ribs[-2:] = [k.on(q, 6, z=z, out=.022) for q in ribs[-2:]]
    sp = [k.on(au_(crisp(ball((0, 0, 0), (.020, .018, .026), BONE, 6, 4), 40)), 6, z=1.36 - i * .080, out=.024) for i in range(5)]
    return [worn(c, b), L, pair(sl_), pair(fr), pair(inner), be, sh, ks, LV, ribs, sp]
def au_(s, k=.7): s.k[:] = k; return s
def shoulders(c):
    y = yoke(c, -8, 28, -12, 58, (.036, .052), (.046, .070), n=32, m=5, hem=lambda a: 5 * math.sin(rad(a * 6))); b = y.skin(DARK, ramp=[(0, '#26406e'), (1, DARK)]); L = [rag(y, i * 30 + 8, 2.6, .20 + .05 * math.sin(i * 4), .115, (DARK, BOG, '#8ed8a4'), .2, i, out=[.006, .014], curl=.02, cup=.008) for i in range(12)]
    s1 = at(shell(.175, .034, 64, 9), (0, 0, 0)); s2 = at(shell(.125, .028, 60, 7, ('#e8fff0', '#7fd8b0')), (0, 0, 0)); a = au_(at(s1, (.165, .040, 1.545), R(4, 0, 0) @ R(0, 38, 0), 1.15), .6); sp = [au_(horn([(.20, -.03 + .04 * i, 1.56), (.290 - .03 * i, -.035 + .055 * i, 1.665 + .02 * i), (.330 - .05 * i, -.03 + .06 * i, 1.765 + .03 * i)], .015, 6, BONE, 5)) for i in range(3)]; q = fuse([a, *sp]); W = c.m.share(q, {'LeftShoulder': .62, 'LeftArm': .38})
    w1 = at(wisp(.030), (.345, .110, 1.690)); w2 = at(wisp(.022), (-.300, .150, 1.760)); w3 = at(wisp(.018), (-.390, .040, 1.640)); return [b, L, pair((q, W)), (w1, 'Spine2'), (fuse([w2, w3]), 'Spine2')]
def hands(c):
    g = glove(c, .008, 280, '#3a6a66'); L = []
    for x0, x1, r0, r1, col in ((.552, .625, .020, .022, BOG), (.60, .675, .019, .022, '#8fcf9a'), (.655, .720, .018, .018, BOG)): L.append(cuff(c, x0, x1, r0, r1, n=12, m=2).skin(col, hem=.010))
    q = cuff(c, .56, .70, .020, .024, n=12, m=4); L.append(q.on(au_(at(shell(.055, .016, 58, 6), (0, 0, -.03))), 180, row=1.6, out=.004)); return [pair(g), [pair(z) for z in L]]
def feet(c):
    b = boots(c, .385, .020, 700, toe=.040, up=.050, col='#3a6a66', sole='#2a3a5a', top=(.03, REED), wide=.008); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']
        for j, z in enumerate((.14, .20, .26, .32)): t = (z - .13) / .2; L.append((pipe([(f[0] * lerp(.93, .97, t) + .073 * math.sin(a), .016 + .008 * t - .082 * math.cos(a), z + .018 * math.sin(a + j * 2.2)) for a in np.linspace(0, TAU, 9)], .010, 4, 9, (BOG, '#8fcf9a')[j % 2], flat=.6, ends=(None, None)), sd + 'Leg'))
        L.append((au_(at(shell(.060, .018, 58, 6), (f[0] * .97, -.070, .27), R(-6, 0, 0))), sd + 'Leg'))
    return [b, L]
def head(c):
    R_ = [(1.485, .110, .100, .024, 34), (1.52, .112, .108, .024, 38), (1.57, .124, .134, .020, 42), (1.63, .136, .160, .014, 40), (1.69, .143, .182, .008, 37), (1.74, .143, .194, .002, 30), (1.785, .136, .196, .002, 19), (1.825, .126, .190, .010, 8), (1.870, .106, .172, .028, 1), (1.910, .078, .140, .055, 1), (1.940, .040, .092, .092, 1), (1.950, .010, .040, .135, 0)]
    h = hood(c, R_, n=24, tilt=0); h.P[..., 2] += .020 * ss(-.05, -.20, h.P[..., 1]) - .0; g = rng(3); h.fold = np.array([[math.sin(k * 1.35 + i * .35) for k in range(24)] for i in range(12)]); h.P += h.N * (h.fold * .005)[..., None]; h._n = None; s = h.skin(BOG, ramp=[(0, DARK), (.45, BOG), (1, '#66bf95')], lining='#16324e', fold=.6); e = edge_(h, .017, '#8fdca8'); L = [rag(h, 23 * f, r, ln, .10, ('#66bf95', '#a6e8b8', '#eaffdc'), .5, i, out=[.004, .012], curl=.05, lean=.02 * math.sin(i * 3), m=7) for i, (f, r, ln) in enumerate(())]
    T = []
    for i, (x, y, z, l, a) in enumerate(((0, .150, 1.945, .34, 0), (.035, .150, 1.915, .26, 9), (-.04, .160, 1.90, .30, -10), (.085, .150, 1.84, .24, 16), (-.085, .150, 1.83, .27, -18))): d = lock([V(x, y - .02, z), V(x + a * .001, y + .055, z - l * .22), V(x + a * .0025, y + .060, z - l * .62), V(x + a * .004, y + .075, z - l)], [.030, .040, .034, .004], [.010, .010, .008, .003], (0, 1, .2), '#8fdca8', '#eaffdc', 6, .2, 5); t = np.clip((z - d.p[:, 2]) / l, 0, 1); d.a = 1 - .6 * ss(.4, 1, t); d.k[:] = .4 + .5 * t; T.append(d)
    B_ = [au_(horn([(x * .100, -.090, 1.815), (x * .165, -.110, 1.885), (x * .185, -.075, 1.975), (x * .160, -.045, 2.035)], .021, 7, BONE, 8, ridges=5)) for x in (1, -1)]; sh = au_(at(shell(.052, .016, 58, 6), (0, -.195, 1.835), R(-22, 0, 0))); w = at(wisp(.020), (.215, .060, 1.930)); return [s, e, (fuse([*T, *B_, sh, w]), 'Head')]
