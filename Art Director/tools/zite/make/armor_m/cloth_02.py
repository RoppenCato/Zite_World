"""02 of the Moonpetal: a night flower hanging head down: great violet petals for a skirt, bell sleeves, crescent moons of silver on the shoulders and at the hat's tip."""
from sew import *
VIO, DEEP, LIL, PALE, NIGHT = '#8a4fe6', '#4a2fa8', '#c49bff', '#f0dcff', '#33307e'
HIDES = {'hides_hair': False, 'hides_beard': False}
def pet(N, ang, row, L, w, a=DEEP, b=VIO, d=LIL, sil=True, **k):
    q = tongue(N, ang, row, L, wid(PETAL, w), m=k.pop('m', 8), rim=.10 if sil else 0, n=5, **k); q.fold = np.broadcast_to(np.array([-.3, .0, .9, .0, -.3])[None], (q.m, 5)).copy(); s = q.skin(b, rimmed(q) if sil else None, [b, PALE] if sil else None, ramp=[(0, a), (.5, b), (1, d)], fold=.6); s[0].k[:] = .35; return s
def legs(c):
    s = cone(c, flare(.345), .985, n=36, m=7, k=9, amp=.016, seed=5, rows=[0, .2, .42, .64, .84, .92, 1]); lab = np.zeros((6, 36), int); lab[5] = 1; o = s.skin(NIGHT, lab, [NIGHT, '#cfdcff'], ramp=[(0, NIGHT), (1, '#4340a8')], hem=.012); b = cone(c, flare(.375), .985, n=24, m=8, k=0, amp=0.0); L = []
    for a in (0, 120, 240): L.append(pet(b, a + 60, .5, .72, .46, '#3b2a98', DEEP, VIO, out=[.018, .026, .030], curl=.05, cup=.022))
    for a in (0, 120, 240): L.append(pet(b, a, .5, .66, .42, DEEP, VIO, LIL, out=[.026, .040, .046], curl=.065, cup=.026))
    return [trousers(c, col=NIGHT, tris=480, thigh='#8a55e0'), o, L]
def chest(c):
    b = body_(c, .020, 800, col=NIGHT); q = b.p; dye(b, DEEP, ss(1.0, 1.4, q[:, 2]) * .7); h = Hang(c, [(1.02, .20, .135, .150), (.90, .245, .175, .195), (.72, .285, .225, .240)], .045); t = cone(c, h, 1.02, n=30, m=4, k=0, amp=0, z1=.72); L = []
    for i, a in enumerate(range(0, 360, 60)): L.append(pet(t, a + 30, 0, .27, .25, DEEP, VIO, LIL, sil=i % 2 == 0, out=.006 + .010 * (i % 2), curl=.05, cup=.018, m=6))
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .028), (.48, .036, .050), (.58, .052, .110), (.64, .080, .175), (.665, .112, .215)], n=18, m=8, droop=45, slant=.05, amp=.014, k=6, seed=3, rows=[0, .2, .42, .62, .78, .90, .95, 1]); lab = np.zeros((7, 18), int); lab[6] = 1; sl_ = sl.skin(VIO, lab, [VIO, PALE], ramp=[(0, DEEP), (.4, VIO), (1, LIL)], lining='#e9a8ff'); inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin('#dfe6ff')
    be = band(c, .985, 1.05, .032, .016, 28).skin('silver'); metal(be[0], 'silver'); mo = moon(.052, .030, .022, .75, math.pi / 2 * 3); mo2 = moon(.098, .046, .020, .72, math.pi * 1.5); st = star(5, .012, .030, .014, 'silver'); glow(mo2, '#eaf2ff', .35); glow(st, '#ffffff', .15)
    col = ruff(c, 1.475, 1.535, (.088, .080), (.105, .098), n=22, m=3, tilt=.028, open_=24).skin(VIO, np.array([[0] * 21, [1] * 21]), [VIO, PALE], lining=LIL)
    return [worn(c, b), L, pair(sl_), pair(inner), be, col, c.lay(mo, 'front', (0, 1.02), .050, 'Hips'), c.lay(mo2, 'back', (0, 1.235), .030, 'Spine1'), c.lay(st, 'back', (0, 1.265), .034, 'Spine1'), strip(c, [(0, -.11, 1.42), (0, -.12, 1.30), (0, -.11, 1.07)], .016, .026, .010, 'silver')]
def shoulders(c):
    y = yoke(c, -4, 28, -20, 58, (.036, .055), (.046, .070), n=32, m=5); L = []
    for i, a in enumerate((90, 270, 45, 135, 225, 315, 180, 0)): L.append(pet(y, a, .3 if i < 2 else .1, .25 if i < 2 else (.27 if i == 6 else .22), .22, DEEP, VIO, LIL, sil=True, out=[.004 + .010 * (i < 2) + .006 * (i > 5)] * 2, curl=.045, cup=.018, m=6))
    base = y.skin(DEEP, ramp=[(0, NIGHT), (1, DEEP)], hem=.008); mo = moon(.120, .052, .030, .62, math.pi * 1.5, 'silver'); dye(mo, '#ffffff', ss(.02, .10, mo.p[:, 2]) * .5); mo = fuse([mo, at(shard(.075, .018, 5, '#d9b8ff', 3, .2), (0, 0, .015))]); mo = at(mo, (.255, .030, 1.668), R(-6, 0, 0) @ R(0, 16, 0)); W = {'LeftShoulder': .62, 'LeftArm': .38}
    return [base, L, pair((mo, c.m.share(mo, W)))]
def hands(c):
    g = glove(c, .007, 280, NIGHT); q = cuff(c, .555, .70, .020, .022, n=14, m=3).skin(DEEP); b = cuff(c, .71, .56, .020, .026, n=16, m=4); L = [pet(b, a, 0, .15, .12, DEEP, VIO, LIL, sil=False, out=.003 + .004 * (i % 2), curl=.010, cup=.008, m=5) for i, a in enumerate((0, 90, 180, 270))]; ri = cuff(c, .690, .718, .020, .018, n=14, m=2).skin('silver', hem=.010); [metal(z[0], 'silver') for z in ri]
    return [pair(g), pair(q), [pair(z) for z in L], [pair(z) for z in ri]]
def feet(c):
    b = boots(c, .39, .020, 720, toe=.050, up=.085, col=DEEP, sole=NIGHT, top=(.022, 'silver'), wide=.004, slant=.03); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; O = c.J[sd + 'ToeBase']; L.append((glow(gemcut(.018, LIL, 6, .3), None, .3).move(None, O + V(x * .012, -.170, .078)), sd + 'ToeBase')); f = c.J[sd + 'Foot']; L.append((at(moon(.030, .015, .012, .7, math.pi * 1.5), (f[0] + x * .058, .010, .20), (0, 0, 90)), sd + 'Leg'))
    return [b, L]
def head(c):
    h = hat([(1.755, .137, .154, 0, .024), (1.782, .139, .156, 0, .024), (1.80, .136, .152, 0, .024), (1.87, .111, .125, 0, .032, 14), (1.95, .073, .083, 0, .046, 20), (2.03, .044, .050, 0, .072, 30), (2.09, .024, .027, 0, .112, 48), (2.115, .012, .013, 0, .150, 70)], n=20, tilt=10); lab = np.zeros((7, 20), int); lab[0] = 1; hs = h.skin(DEEP, lab, [DEEP, 'silver'], ramp=[(0, DEEP), (.5, VIO), (1, LIL)]); a, b = brim((.112, .132), (.215, .240), 1.765, n=30, m=3, tilt=10, droop=lambda a, t: t * .012, thick=.010); L = []
    for i in range(6): L.append(pet(a, i * 60 + 30, .0, .195, .235, DEEP, VIO, LIL, out=[.006 + .005 * (i % 2)] * 2, curl=-.045, cup=.016, m=6))
    mo = at(moon(.062, .026, .016, .70, math.pi * 1.5), (0, .188, 2.055), R(0, 0, 0)); glow(mo, '#f2f6ff', .3); ch = pipe([(0, .152, 2.115), (0, .180, 2.118), (0, .188, 2.092)], .006, 4, 5, 'silver'); return [hs, a.skin(DEEP), b.skin(NIGHT), L, (fuse([mo, ch]), 'Head'), (at(moon(.040, .020, .014, .7, math.pi * 1.5), (0, -.135, 1.815), R(8, 0, 0)), 'Head')]
