"""09 of the Rime Queen: a robe that pales from deep blue into frost, a high fan of clear ice behind the head, silver filigree, a crown of ice; the hem trails like a frozen fall."""
from sew import *
DEEP, BLU, ICE, FROST, SIL, PINK = '#2f4fc4', '#4f9ff5', '#a4e6ff', '#eefaff', 'silver', '#ffa9d8'
HIDES = {'hides_hair': False, 'hides_beard': False}
def ag(s): s = metal(crisp(s, 50), 'silver'); s.k[:] = .3; return s
def ice(L, r, seed=0, col='#79d8ff', a=.42, n=5, foot=.06): g = gem(L, r, n, col, .42, .80, seed=seed, a=a, foot=foot); g.k[:] = .8; return g
def spire(L, w, seed=0, a=.45, col='#79d8ff', th=.34, lean=0.0):
    """a flat splinter of clear ice, a ridge down its middle"""
    g = rng(seed); s = crisp(loft(np.array([[(w / 2 * q, 0, L * t), (w * .06, th * w * q, L * t), (-w / 2 * q, 0, L * t), (-w * .05, -th * w * q, L * t)] for t, q in ((-.06, .55), (.30, 1.0), (.62, .72 + g.uniform(-.08, .08)))]), col, (True, (lean * L + g.uniform(-.1, .1) * w, 0, L))), 12); s = ice_(s, col, a, seed, '#3f74ea', '#f6feff', z=(-.05 * L, L)); s.k[:] = .85; return s
def filig(k=1.0):
    """a frost flower of silver wire"""
    o = [curl((x * .052, z), .034, 1.3, a0 if x > 0 else 180 - a0, x * w, .0075, [(0, z0)], n=12) for x in (1, -1) for z, a0, w, z0 in ((.055, 200, -1, -.02), (-.020, 160, 1, -.10))]; o.append(rod([(0, 0, -.13), (0, 0, .10)], [.006, .010], 'silver', 5, 4)); o.append(at(gemcut(.026, '#8fe6ff', 6, .15, (1, .5, 1.5)), (0, -.006, .125))); s = at(fuse(o), (0, 0, 0), (0, 0, 0), k); s.k[:] = .4; return s
def legs(c):
    tail = lambda a: -.075 * ss(-.35, -1, math.cos(rad(a))) + .035 * ss(.2, 1, math.cos(rad(a))); P = flare(.350); P[0] = (.12, .350, .235, .385); s = cone(c, P, .985, n=40, m=8, k=9, amp=.020, seed=13, hem=tail, rows=[0, .2, .4, .56, .70, .82, .93, 1]); lab = np.zeros((7, 40), int); o = s.skin(BLU, lab, [BLU], ramp=[(0, DEEP), (.4, BLU), (.8, ICE), (1, FROST)], hem=.012); L = []
    h = Hang(c, P)
    for i, a in enumerate((180, 128, 232, 76, 284, 28, 332)): w = (.24, .20, .20, .18, .18, .15, .15)[i]; z1 = (.10, .24, .24, .34, .34, .40, .40)[i]; N = refl(flap(h, a, .93, z1, wid([.35, .7, .95, 1, .9, .62, .10], w), (.010, .024), 8, 5, .04, cup=.012, tip=.0)); N.fold = np.tile(np.array([-.2, .1, .9, .1, -.2]), (8, 1)); lab = rimmed(N); L.append(N.skin(ICE, lab, [ICE, FROST], ramp=[(0, DEEP), (.45, '#62b4ff'), (1, '#d8f6ff')], fold=.6, k=.3))
    L.append(s.on(filig(1.35), 180, z=.46, out=.030)); L += [pin(s, a, 6.7, spire(.17 * q, .050, i), .012, up=(0, 0, 1)) for i, (a, q) in enumerate(((105, .9), (128, 1.1), (150, 1.35), (165, .9), (195, .95), (212, 1.3), (232, 1.1), (255, .9)))]; return [trousers(c, col=DEEP, tris=480), o, L]
def refl(N, rim=.12): P = N.P.copy(); P[:, 1] = N.P[:, 1] + (N.P[:, 0] - N.P[:, 1]) * (1 - rim * 2); P[:, 3] = N.P[:, 3] + (N.P[:, 4] - N.P[:, 3]) * (1 - rim * 2); N.P = P; N._n = None; return N
def chest(c):
    b = body_(c, .021, 900, col=BLU); q = b.p; dye(b, DEEP, ss(1.32, 1.02, q[:, 2]) * .9); dye(b, ICE, ss(1.30, 1.46, q[:, 2]) * .8); h = Hang(c, [(1.03, .20, .137, .152), (.90, .235, .170, .188), (.70, .275, .215, .235)], .045); t = cone(c, h, 1.02, n=32, m=4, k=0, amp=0, z1=.72); L = []
    for i in range(10): L.append(pin(t, i * 36 + 18, .1, at(spire(.25 + .05 * (i % 2), .115, i, .55), (0, -.010, 0), R(180, 0, 0)), .004))
    ba = t.skin(DEEP, ramp=[(0, DEEP), (1, BLU)], hem=.010); sl = sleeve(c, [(.20, .022, .022), (.34, .024, .028), (.48, .038, .060), (.58, .056, .135), (.65, .078, .220)], n=18, m=8, droop=48, slant=.09, k=6, amp=.012, seed=4, rows=[0, .2, .4, .58, .74, .88, .95, 1], sharp=2.0); l = np.zeros((7, 18), int); l[6] = 1; sl_ = sl.skin(BLU, l, [BLU, '#ffffff'], ramp=[(0, ICE), (.25, BLU), (.6, '#7cc8ff'), (1, FROST)], lining='#5b7df0', k=.2); fr = [pin(sl, k, 6.9, at(ice(.075 * q, .012, k), (0, 0, 0), R(180, 0, 0)), .0) for k, q in ((0, 1.2), (1, .9), (17, 1.0), (2, .7), (16, .7))]; inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin('#dff2ff')
    be = band(c, .985, 1.050, .032, .016, 28).skin('silver'); be = (ag(be[0]), be[1]) if len(crisp(be[0], 50).p) == len(be[0].p) else be; metal(be[0], 'silver'); je = [c.lay(filig(.95), 'back', (0, 1.225), .030), c.lay(filig(.62), 'front', (0, 1.30), .030), c.lay(at(gemcut(.036, PINK, 8, .15, (1, .5, 1.2)), (0, 0, 0)), 'front', (0, 1.018), .056, 'Hips')]
    st = [strip(c, [(x * .02, y0, 1.46), (x * .070, y0, 1.32), (x * .045, y0, 1.10)], .014, .024, .008, SIL, k=.3) for x in (1, -1) for y0 in (-.11, .12)]; [metal(z[0], 'silver') for z in st]; return [worn(c, b), ba, L, pair(sl_), pair(fr), pair(inner), be, je, st]
def shoulders(c):
    y = yoke(c, 0, 29, -6, 60, (.036, .050), (.046, .064), n=32, m=5); b = y.skin(ICE, np.array([[0] * 32] * 3 + [[1] * 32]), [ICE, SIL], ramp=[(0, BLU), (1, ICE)], hem=.010); L = []; metal(b[0][0], 'silver', mask=(b[0][0].lab == 1).astype(float))
    # the fan behind the head: far out from the hair (over y .19 where it stands higher than 1.46)
    for i in range(9):
        t = (i - 4) / 4; a = t * 68; l = .47 - .15 * abs(t) ** 1.4 + .035 * (i % 2); s = spire(l, .092 - .012 * abs(t), 20 + i, .42); s = at(s, (0, 0, 0), R(-20, 0, 0) @ R(0, 0, 0)); s = at(s, (math.sin(rad(a)) * .100, .196 - .075 * abs(t) ** 2, 1.440 + .040 * math.cos(rad(a)) - .015 * abs(t)), R(0, a, 0)); L.append(s)
    fr = [rod([(math.sin(rad(a)) * r, .200 - .075 * abs(a / 68) ** 2 - .004, 1.440 + math.cos(rad(a)) * r) for a in np.linspace(-74, 74, 9)], .011, 'silver', 5, 14) for r in (.115,)]; [z.k.__setitem__(slice(None), .3) for z in fr]; L += fr
    cl = [at(spire(.20 - .03 * i, .062, 40 + i, .45), (.195 + .035 * i, .025 + .035 * (i - 1), 1.565 - .010 * i), R(12 * (i - 1), 30 + 17 * i, 0)) for i in range(3)]; ca = ag(at(ball((0, 0, 0), (.074, .078, .040), 'silver', 10, 6), (.222, .020, 1.552), (0, 12, 0))); g = at(gemcut(.026, PINK, 8, .15), (.222, -.052, 1.572)); p = fuse([*cl, ca, g]); return [b, (fuse(L), 'Spine2'), pair((p, c.m.share(p, {'LeftShoulder': .62, 'LeftArm': .38}))), [y.on(filig(.62), a, row=1.6, out=.004) for a in (0,)]]
def hands(c):
    g = glove(c, .007, 280, '#d6f1ff'); g[0].k[:] = .3; q = cuff(c, .552, .705, .020, .026, n=14, m=4); s = q.skin(BLU, ramp=[(0, ICE), (1, BLU)]); r = cuff(c, .690, .715, .022, .022, n=14, m=2).skin(SIL, hem=.010); [metal(z[0], 'silver') for z in r]; L = [pin(q, k, 2.2, at(spire(.105 - .012 * abs(k - 7), .036, k, .45), (0, 0, 0), R(28, 0, 0) @ R(0, -90, 0)), .004) for k in (5, 7, 9)]; return [pair(g), pair(s), [pair(z) for z in r], [pair(z) for z in L]]
def feet(c):
    b = boots(c, .39, .020, 700, toe=.045, up=.040, col=ICE, sole=DEEP, top=(.022, SIL), slant=.03); z = b[0].p; dye(b[0], BLU, ss(.10, .30, z[:, 2]) * .8 * (b[0].lab == 0)); metal(b[0], 'silver', mask=(b[0].lab == 2).astype(float)); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']; L.append((at(spire(.17, .055, 3, .5), (f[0] * .97, -.066, .24), R(10, 0, 0)), sd + 'Leg')); O = c.J[sd + 'Foot']; L += [(at(spire(.11, .036, 5 + i, .45), (O[0] + x * .048, .030 + .025 * i, .17 + .04 * i), R(-24, x * 28, 0)), sd + 'Leg') for i in range(2)]; T = c.J[sd + 'ToeBase']; L.append((at(gemcut(.018, PINK, 6, .15), (T[0] + x * .012, T[1] - .085, .075)), sd + 'ToeBase'))
    return [b, L]
def head(c):
    n = 28; bd = Net(np.array([ring_(a, b, z, n, (0, .012), 10) for z, a, b in ((1.752, .121, .142), (1.754, .130, .151), (1.776, .133, .154), (1.798, .130, .151), (1.798, .119, .140))]), 'Head', True, True, np.arange(n) / n * 360); s = bd.skin(SIL, fold=0); metal(s[0], 'silver'); s[0].k[:] = .3; L = []
    for i, a in enumerate(range(0, 360, 24)): f = abs(((a + 180) % 360) - 180) / 180; k = 1.0 * (1 - f) ** 1.1 if 0 else None; l = (.235 if a == 0 else .10 + .10 * max(0, math.cos(rad(a))) ** 2 + .12 * max(0, -math.cos(rad(a))) ** 1.5) * (1 if i % 2 == 0 else .72); p = ring_(.129, .150, 1.782, 1, (0, .012), 10, 2.0, np.array([float(a)]))[0]; L.append(at(spire(l, .056 if i % 2 == 0 else .042, i, .42), p, R(0, 0, a) @ R(12, 0, 0)))
    g = at(gemcut(.026, PINK, 8, .12, (1, .6, 1.3)), (0, -.150, 1.800), R(-4, 0, 0)); d = [at(shard(.060, .011, 5, '#8fe2ff', i, .25), (x * .128, -.030, 1.715)) for i, x in enumerate((1, -1))]; ch = [rod([(x * .131, -.030, 1.765), (x * .130, -.030, 1.745)], .005, 'silver', 4, 2) for x in (1, -1)]; return [s, (fuse([*L, g, *d, *ch]), 'Head')]
