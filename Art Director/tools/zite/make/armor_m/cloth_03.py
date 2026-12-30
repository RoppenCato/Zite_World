"""03 of the Fae Circle: a cloak of living leaves, a bodice of bark with teal sap in its cracks, a crown of antlers on which mushrooms grow; the fairy ring glows on the back."""
from sew import *
BARK, BLIGHT, MOSS, LEAFG, DEEP, TIP, SAPD = '#7d4f78', '#c78a68', '#7fbf3e', '#3fa65a', '#1f7f72', '#b6ec5e', '#1fc7b0'
HIDES = {'hides_hair': False, 'hides_beard': False}
def leafs(N, ang, row, L, w, c0=DEEP, c1=LEAFG, c2=TIP, m=5, **k): q = tongue(N, ang, row, L, wid(LEAF, w), m=m, n=3, **k); q.fold = np.broadcast_to(np.array([-.45, .8, -.1])[None], (q.m, 3)).copy(); return q.skin(c1, ramp=[(0, c0), (.5, c1), (1, c2)], fold=.8)
def sap(P, w=.016, y=0.0): s = line(P, w, y, SAP, .1, (1, 1), .006); s.k[:] = 1; return s
def shroom(h, r, col=SAP):
    s = turn([(r * .20, 0), (r * .16, h * .55), (r * .92, h * .56), (r, h * .64), (r * .82, h * .84), (r * .42, h * .97), (0, h)], 8, 'cream'); s.normals(); z, q = s.p[:, 2], np.hypot(s.p[:, 0], s.p[:, 1]); cap = (z > h * .60) | (q > r * .55); dye(s, '#c8fff0', ss(.3, .55, z / h) * .7); dye(s, col, cap * 1.0); dye(s, '#b9fff0', cap * ss(.8, 1, z / h) * .6); s.a = np.where(cap, .30, .75); o = [s]
    for a, t in ((.4, .62), (2.5, .60), (4.6, .55)): o.append(ball((math.cos(a) * r * t, math.sin(a) * r * t, h * .90), r * .17, 'white', 5, 3))
    s = fuse(o); s.k[:] = .9; s.w[:] = 0; return s
def bark(s, seed=0): dye(s, BLIGHT, ss(.52, .70, noise(s.p[:, 0] * 34 + seed, s.p[:, 1] * 34, s.p[:, 2] * 7)) * .7); dye(s, '#4b2f68', ss(.54, .74, noise(s.p[:, 0] * 40 + 9 + seed, s.p[:, 1] * 40, s.p[:, 2] * 6 + 5)) * .7); return s
def legs(c):
    s = cone(c, flare(.345), .985, n=36, m=7, k=9, amp=.018, seed=7, hem=lambda a: .035 * abs(math.sin(rad(a * 4.5)))); o = s.skin(DEEP, ramp=[(0, '#2a4f7a'), (.6, DEEP), (1, '#28b79c')], hem=.010); b = cone(c, flare(.345), .985, n=24, m=8, k=0, amp=0); L = []
    for j, (z, ln, w, n, cs) in enumerate(((.44, .30, .15, 11, ('#1c6f73', DEEP, '#38c49c')), (.63, .30, .15, 10, (DEEP, '#2f9a62', '#72cf58')), (.82, .30, .15, 9, ('#2f8f57', LEAFG, TIP)))):
        for i in range(n): L.append(leafs(b, (i + .5 * (j % 2)) / n * 360 + 7 * math.sin(i * 3 + j), (.985 - z) / .865 * 7, ln * (1 + .16 * math.sin(i * 2.4 + j)), w, *cs, out=[.008 + .008 * j, .022 + .010 * j], curl=.045, cup=.012, lean=.03 * math.sin(i * 5.1)))
    return [trousers(c, col='#4b3a5e', tris=480, thigh='#3aa05a'), o, L]
def chest(c):
    b = body_(c, .022, 950, col=BARK); bark(b); h = Hang(c, [(1.02, .20, .135, .150), (.90, .245, .175, .195), (.70, .290, .230, .245)], .045); t = cone(c, h, 1.02, n=30, m=4, k=0, amp=0, z1=.70); L = []
    for i in range(12): q = tongue(t, i * 30 + 10, 0, .27 + .07 * math.sin(i * 2.7) ** 2, [.12, .13, .11, .075, .02], out=.004 + .010 * (i % 2), curl=.030, m=6, n=3, lean=.03 * math.sin(i * 4)); L.append((bark(q.skin(BARK, fold=.6)[0], i), q.skin(BARK)[1]))
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .030), (.48, .040, .060), (.60, .056, .120), (.655, .075, .160)], n=16, m=7, droop=42, slant=.04, amp=.008, k=6, seed=4); sl_ = sl.skin(DEEP, ramp=[(0, '#2a4f7a'), (.5, DEEP), (1, LEAFG)], lining='#8ff0c8'); fr = [leafs(sl, i * 2 + 1, 4.4, .16 * (1.2 if i in (0, 7, 1) else .9), .085, DEEP, LEAFG, TIP, out=.006, curl=.02, cup=.006, m=4) for i in range(8)]; inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(BARK)
    be = band(c, .985, 1.05, .034, .018, 28); bl = be.skin(BLIGHT); bark(bl[0], 3); kn = [c.lay(sap([(0, .11), (.02, .05), (-.015, .0), (.012, -.06), (0, -.12)]), 'front', (0, 1.22), .024), c.lay(sap([(.0, .06), (.03, .0), (.02, -.08)]), 'front', (.07, 1.30), .024), c.lay(sap([(-.0, .06), (-.03, .0), (-.01, -.07)]), 'front', (-.08, 1.20), .024), c.lay(glow(gemcut(.026, SAPD, 8, .2, (1, .5, 1.2)), None, .2), 'front', (0, 1.02), .056, 'Hips')]
    k = cape(c, 1.46, .56, .34, .72, 13, 9, .055, 4, .016, 3, skirt=h, out=.050, clear=.075); ks = k.skin(DEEP, ramp=[(0, '#2a4f7a'), (1, DEEP)]); LV = []
    for j, (r, n) in enumerate(((6.1, 7), (4.7, 6), (3.3, 6), (1.9, 5), (.5, 4))):
        for i in range(n): u = (i + .5) / n * 12; LV.append(leafs(k, u, r, .235, .175 if j < 3 else .16, *[('#1a6a78', DEEP, '#2fbf9a'), (DEEP, '#2a9a6a', '#58cf6a'), (DEEP, LEAFG, '#8fdc55'), ('#2f8f57', LEAFG, TIP), ('#2f8f57', '#66c04a', '#d8f56a')][j], out=[.006, .022], curl=.035, cup=.010, lean=.02 * math.sin(i * 3 + j), m=4))
    ri = fuse([halo(.092, .108, .014, 26), *[at(rune_((0, 3, 4, 8, 9)[i], .060, .15, SAP), (math.sin(i * TAU / 5) * .052, 0, math.cos(i * TAU / 5) * .052)) for i in range(5)]]); glow(ri, SAP, .1); ri.k[:] = 1
    return [worn(c, b), L, pair(sl_), pair(fr), pair(inner), bl, kn, ks, LV, k.on(ri, 6, z=1.16, out=0.054)]
def shoulders(c):
    y = yoke(c, -2, 30, -10, 58, (.036, .050), (.046, .066), n=30, m=5); base = y.skin(MOSS, ramp=[(0, '#4f9a3c'), (1, MOSS)], hem=.012); f = furry(base[0] if isinstance(base, list) else base, 90, .05, .045, MOSS, TIP, lambda p, n: unit(p - [0, .015, 1.6]) * [1, 1, .4] - [0, 0, .5], None, 2, .6); L = []
    for i in range(12): L.append(leafs(y, i * 30 + 15, 2.0, .20, .135, DEEP, LEAFG, TIP, out=[.008, .016], curl=.03, cup=.010))
    def plate_(x): s = at(leafp(.25, .19, .035, BARK, tip=BLIGHT, curl=.35, wide=.45), (x * .150, .015, 1.552), R(0, 0, x * 90) @ R(76, 0, 0)); s.a[:] = 1; return bark(s, 4)
    W = lambda q: c.m.share(q, {'LeftShoulder': .62, 'LeftArm': .38}); a = plate_(1); sp = at(sap([(0, .20), (.012, .13), (-.012, .07), (0, .01)], .015, .030), (.150, .015, 1.552), R(0, 0, 90) @ R(76, 0, 0)); M = [at(shroom(h, r), (x, yy, z), (0, t, 0)) for h, r, x, yy, z, t in ((.15, .062, .215, .035, 1.545, 12), (.10, .044, .275, -.010, 1.535, 28), (.075, .034, .180, -.035, 1.550, -6))]
    L.append(pair((a, W(a)))); L.append((fuse(M), W(fuse(M)))); br = mirror(fuse([horn([(.17, .03, 1.54), (.235, .05, 1.62), (.300, .06, 1.66)], .022, 6, BARK), horn([(.225, .045, 1.61), (.235, .03, 1.68)], .013, 5, BARK), at(leafp(.09, .05, .010, LEAFG, tip=TIP), (.295, .06, 1.655), (0, 40, 0))])); bark(br, 7); L.append((br, twin((mirror(br), W(br)))[1])); return [base, f, L]
def hands(c):
    g = glove(c, .007, 280, '#4f8f4a'); q = cuff(c, .555, .705, .020, .032, n=14, m=5, hem=lambda p: .020 * math.cos(rad(p * 3))); s = q.skin(BARK, hem=.012); [bark(z[0], 2) for z in s]; L = [leafs(q, k, 3.2, .085, .06, DEEP, LEAFG, TIP, out=.004, curl=.02, m=4) for k in range(0, 14, 3)]; sp = q.on(sap([(0, .06), (.01, .02), (-.01, -.02), (0, -.06)], .014), 180, row=2, out=.002); return [pair(g), [pair(z) for z in s], pair(L), pair(sp)]
def feet(c):
    b = boots(c, .385, .022, 720, toe=.045, up=.060, col=BARK, sole='#3a2a5a', top=(.03, MOSS), wide=.010); bark(b[0], 6); z = b[0].p[:, 2]; f = furry(b, 70, .05, .045, MOSS, TIP, (0, 0, -1), lambda p, n: ss(.34, .37, p[:, 2]) * (np.hypot(n[:, 0], n[:, 1]) > .5), 5, .7); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; O = c.J[sd + 'Leg']; q = at(sap([(0, .10), (.014, .04), (-.012, -.02), (.0, -.09)], .015), (O[0] * .97 + x * .078, .012, .20), (0, 0, x * 90)); L.append((q, sd + 'Leg'))
    return [b, f, L]
def head(c):
    P = lambda a, r, z: (r * .92 * math.sin(a), .012 - r * 1.08 * math.cos(a), z); rg = [pipe([P(a + f, .134 + .006 * math.sin(a * 3 + f), 1.778 + .024 * math.cos(a) + .012 * math.sin(a * 4 + f * 3)) for a in np.linspace(0, TAU, 15)], .015, 5, 20, BARK, ends=(None, None)) for f in (0, 1.1)]; rg = [bark(q, i) for i, q in enumerate(rg)]
    def antler(x, k=1.0):
        B_ = [V(.108, .015, 1.80), V(.185, .020, 1.875), V(.235, .050, 1.985), V(.225, .085, 2.10), V(.175, .100, 2.20)]; o = [pipe(B_, [.024, .022, .019, .015, .006], 6, 9, BARK, ends=('round', 'tip'))]
        for a, b_, d, r in ((V(.190, .022, 1.88), V(.225, -.045, 1.925), V(.235, -.085, 1.995), .015), (V(.236, .052, 1.99), V(.300, .040, 2.045), V(.325, .040, 2.125), .015), (V(.225, .085, 2.09), V(.262, .110, 2.150), V(.268, .118, 2.215), .012)): o.append(horn([a, b_, d], r, 6, BARK, 5))
        s = fuse(o); s.normals(); bark(s, x + 3); z = s.p[:, 2]; dye(s, '#f3e2c0', ss(1.95, 2.18, z) * .75); s.p = (s.p - B_[0]) * k + B_[0]; return s if x > 0 else mirror(s)
    M = [at(shroom(h, r), p, (t, u, 0)) for h, r, p, t, u in ((.115, .052, (-.060, -.112, 1.785), 10, -8), (.080, .036, (-.108, -.075, 1.785), 6, -20), (.10, .050, (.050, .165, 1.755), -14, 8), (.075, .034, (.100, .125, 1.76), -10, 24), (.055, .026, (.005, .172, 1.752), -20, -6))]; lv = [at(leafp(.10, .055, .010, LEAFG, tip=TIP, curl=.3), P(a, .140, 1.785 + .02 * math.cos(a)), R(0, 0, math.degrees(a)) @ R(t, 0, 0) @ R(0, u, 0)) for a, t, u in ((.5, 50, 60), (1.9, 60, 30), (2.7, 40, -50), (3.5, 50, 60), (4.4, 60, -30), (5.3, 40, 40))]; dr = [glow(ball((x, y, z), .010, SAP, 5, 4), SAP, .1) for x, y, z in ((.325, .040, 2.13), (-.318, .040, 2.10))]; return [(fuse([*rg, antler(1), antler(-1, .97), *M, *lv, *dr]), 'Head')]
