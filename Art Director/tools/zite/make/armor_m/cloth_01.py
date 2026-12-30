"""01 of the Sunpetal: a green robe of leaves, a sunflower's petals round the neck, a straw hat with the flower itself."""
from sew import *
GRN, DARK, LIGHT, YEL, ORA, STRAW, HEART = '#4fb648', '#2b8a55', '#a6dd4f', '#ffd23a', '#ff9a2e', '#f4cf66', '#8a4428'
HIDES = {'hides_hair': False, 'hides_beard': False}
def sunflower(r, n=10, tilt=0):
    f = fuse([flower_(r, n, .8, YEL, ORA, HEART, 'amber', layers=2, both=False, cup=16, ns=5, hk=.40)]); f.k[:] = .8; return f
def leafy(N, ang, row, L, w, c0=DARK, c1=GRN, c2=LIGHT, **k): q = tongue(N, ang, row, L, wid(LEAF, w), m=k.pop('m', 7), n=5, **k); q.fold = np.broadcast_to(np.array([-.5, .1, .9, .1, -.5])[None], (q.m, 5)).copy(); return q.skin(c1, ramp=[(0, c0), (.55, c1), (1, c2)], fold=.7)
def legs(c):
    s = cone(c, flare(.36), .985, n=36, m=7, k=8, amp=.018, seed=2, rows=[0, .2, .42, .64, .82, .93, 1], hem=lambda a: .015 * math.sin(rad(a * 4))); lab = np.zeros((6, 36), int); lab[5] = 1; o = s.skin(DARK, lab, [DARK, YEL], ramp=[(0, DARK), (.6, DARK), (1, '#1f7a5e')], hem=.012); base = cone(c, flare(.36), .985, n=24, m=7, k=8, amp=0.0); L = []
    for i, a in enumerate(range(0, 360, 45)): L.append(leafy(base, a + 22, .7 if i % 2 else .9, .62 if i % 2 else .54, .25 if i % 2 else .22, out=[.022, .030, .030], curl=.030, cup=.018, lean=.02 * (-1) ** i))
    return [trousers(c, col='#8a5a3a', tris=480, thigh='#3f9a3a'), o, L]
def chest(c):
    b = body_(c, .020, 800, col=GRN); dye(b, DARK, ss(1.05, 1.25, b.p[:, 2]) * ss(.09, .13, np.abs(b.p[:, 0])) * .5); h = Hang(c, [(1.02, .20, .135, .150), (.90, .245, .175, .195), (.72, .290, .225, .245)], .045); t = cone(c, h, 1.02, n=30, m=4, k=0, amp=0, z1=.74); L = []
    for i, a in enumerate(range(0, 360, 30)): L.append(leafy(t, a, 0, .32 + .03 * (i % 2), .16, GRN if i % 2 else DARK, LIGHT if i % 2 else GRN, YEL if i % 2 else LIGHT, out=.010 * (i % 2) + .002, curl=.035, cup=.014, m=6))
    sl = sleeve(c, [(.20, .022, .022), (.36, .026, .036), (.50, .046, .070), (.62, .056, .125), (.665, .072, .160)], n=16, m=7, droop=42, slant=.045, amp=.008, k=6, seed=2, rows=[0, .2, .42, .62, .80, .91, 1]); sl.X += 0; lab = np.repeat([[0], [0], [0], [0], [0], [1]], 16, 1); sl_ = sl.skin(GRN, lab, [GRN, YEL], ramp=[(0, DARK), (.35, GRN), (1, GRN)], lining=ORA)
    inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin('#fff0b8'); be = band(c, .985, 1.05, .032, .016, 28, lab=1); bl = be.skin('bronze', np.zeros((be.m - 1, 28), int), ['bronze']); metal(bl[0], 'bronze')
    stole = [strip(c, [(x * .085, .05, 1.52), (x * .088, -.04, 1.49), (x * .070, -.10, 1.40), (x * .060, -.12, 1.25), (x * .055, -.11, 1.08)], .042, .028, .008, YEL, [YEL, ORA], rim=.009) for x in (1, -1)]
    return [worn(c, b), L, pair(sl_), pair(inner), bl, stole, c.lay(sunflower(.075), 'front', (0, 1.02), .052, 'Hips'), c.lay(at(glow(leafp(.20, .11, .010, GRN, tip=LIGHT), None, .75), (0, 0, -.10)), 'back', (0, 1.20), .026)]
def shoulders(c):
    y = yoke(c, -8, 30, -14, 58, (.036, .055), (.046, .070), n=36, m=5); base = y.skin(DARK, ramp=[(0, DARK), (1, GRN)], hem=.010); L = []
    for j, (n, ln, w, o, cu, a, b) in enumerate(((16, .275, .115, .012, .050, ORA, YEL), (16, .215, .100, .024, .075, YEL, '#ffe98a'))):
        for i in range(n): q = tongue(y, (i + .5 * j) / n * 360, .15, ln * (1 + .06 * math.sin(i * 2.6)), wid(PETAL, w), out=[o, o + .012, o + .02], m=5, n=3, curl=cu, cup=.012).skin(a, ramp=[(0, ORA), (.35, a if j else YEL), (1, b)], fold=.5, k=.85); q[0].a[:] = .8; L.append(q)
    r = pipe([(.108 * math.sin(a), .018 - .098 * math.cos(a), 1.510 - .026 * math.cos(a) - .010 * abs(math.sin(a))) for a in np.linspace(.25, TAU - .25, 11)], [.012, .020, .022, .022, .022, .012], 6, 16, HEART); dots = [ball((.108 * math.sin(a), .018 - .098 * math.cos(a), 1.530 - .026 * math.cos(a) - .010 * abs(math.sin(a))), .011, 'amber', 5, 4) for a in np.linspace(.5, TAU - .5, 12)]
    return [base, L, (fuse([r, *dots]), 'Spine2')]
def hands(c):
    g = glove(c, .007, 280, '#c98a4e'); q = cuff(c, .555, .70, .020, .024, n=14, m=3).skin(DARK); s = cuff(c, .60, .69, .020, .020, n=14, m=2); L = [leafy(cuff(c, .70, .56, .024, .024, n=14, m=4), k, 0, .15, .075, DARK, GRN, LIGHT, out=.004, curl=.008, cup=.006, m=5) for k in (0, 60, 120, 180, 240, 300)]; ri = cuff(c, .690, .715, .022, .020, n=14, m=2).skin('bronze', hem=.010); [metal(z[0], 'bronze') for z in ri]
    return [pair(g), pair(q), [pair(z) for z in L], [pair(z) for z in ri]]
def feet(c):
    b = boots(c, .385, .020, 720, toe=.035, up=.045, col='#b56a34', sole='#6a3a3c', top=(.035, 'bronze'), wide=.008); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']
        for a in (0, 72, 144, 216, 288): q = at(leafp(.15, .085, .012, GRN, tip=LIGHT, curl=.35), (f[0] * .97 + .070 * math.sin(rad(a)), .018 - .076 * math.cos(rad(a)), .385), R(0, 0, a) @ R(158, 0, 0)); L.append((q, sd + 'Leg'))
        O = c.J[sd + 'ToeBase']; L.append((steel_(ball(O + V(x * .012, -.150, .040), (.016, .016, .016), 'bronze', 6, 5), 'bronze'), sd + 'ToeBase'))
    return [b, L]
def head(c):
    a, b = brim((.112, .132), (.300, .325), 1.768, n=32, m=6, tilt=9, droop=lambda a, t: t * t * (.040 + .016 * math.sin(rad(a * 2 + 30)) + .010 * math.sin(rad(a * 5))) - .012 * math.sin(t * math.pi), thick=.014)
    def straw(q):
        s = q[0]; r = np.hypot(s.p[:, 0], s.p[:, 1] - .012); dye(s, '#d79a3c', ss(.2, .8, np.sin(r / .026 * TAU / 1.0)) * .55); s.k[:] = .6; return q
    h = hat([(1.755, .137, .153, 0, .023), (1.79, .140, .156, 0, .023), (1.80, .139, .155, 0, .023), (1.86, .130, .145, 0, .021), (1.905, .103, .114, 0, .016), (1.925, .050, .056), (1.928, .004, .004)], n=22, tilt=9); hs = h.skin(STRAW, np.repeat([[1], [1], [0], [0], [0], [0]], 22, 1), [STRAW, GRN], fold=0); hs[0].k[:] = .6; z = hs[0].p[:, 2]; dye(hs[0], '#d79a3c', ss(.3, .8, np.sin(z / .024 * TAU)) * .45 * (z > 1.80)); F_ = at(sunflower(.105, 11), (-.088, .178, 1.795), R(0, 0, 151) @ R(-22, 0, 0)); lv = [at(leafp(.13, .065, .010, DARK, tip=GRN, curl=.2), (-.088, .173, 1.79), R(0, 0, 151) @ R(0, q, 0) @ R(-12, 0, 0)) for q in (100, 160, 245)]
    ear = [at(leafp(.12, .030, .010, ORA, tip=YEL), (.092, .155, 1.80), R(0, 0, 205) @ R(0, q, 0) @ R(-30, 0, 0)) for q in (-20, 12, 40)]
    return [straw(a.skin(STRAW, fold=0)), straw(b.skin('#d9a045', fold=0)), hs, (fuse([F_, *lv, *ear]), 'Head')]
