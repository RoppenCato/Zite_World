"""04 of the Runed Peak: heavy cloth from the dwarves' looms, all of it in squares: a broad stiff mantle with steel at its corners, a stole with three great runes down the back, a tall square mitre."""
from sew import *
IND, DEEP, COP, CREAM, STEEL, BLUE = '#4552b8', '#2c2f80', '#ef8a3e', '#ffe2ae', 'steel', '#6fd8ff'
HIDES = {'hides_hair': False, 'hides_beard': False}
def key_(N, row, n0, a=COP, b=IND): l = np.zeros((N.m - 1, N.nc), int); return l
def rn(i, h, a=.06): return rune_(i, h, .14, BLUE, a, .014)
def panel(h, ang, z0, z1, w0, w1, out=(.012, .022), col=IND, n=6, rimw=.022, curl=.02):
    """a stiff square panel with a copper border and a cream line within"""
    q = flap(h, ang, z0, z1, (w0, w1), out, n, 7, curl); X = np.array([-1, -1 + rimw * 2 / w1, -1 + rimw * 3 / w1, 0, 1 - rimw * 3 / w1, 1 - rimw * 2 / w1, 1]); L = z0 - z1; T = np.array([0, .5, 1 - rimw * 1.5 / L, 1 - rimw / L, 1]) if n == 5 else np.array([0, .33, .66, 1 - rimw * 1.5 / L, 1 - rimw / L, 1]); T2 = np.linspace(0, 1, 40); w = lerp(w0, w1, T)[:, None]; Z = np.broadcast_to((z0 - L * T)[:, None], (len(T), 7)); r = h.r(np.full(len(T), float(ang)), Z[:, 3]); TH = ang + np.degrees(X[None] * w / 2 / r[:, None]); o = (lerp(out[0], out[1], T) + curl * T ** 4)[:, None]; N = Net(h.pt(TH, Z, o), h.W(TH, Z), False, False, None); lab = np.ones((len(T) - 1, 6), int); lab[:-1, 1:-1] = 2; lab[:-2, 2:-2] = 0; return N, N.skin(col, lab, [col, COP, CREAM], fold=0, hem=.014)
def legs(c):
    s = cone(c, flare(.350), .985, n=40, m=7, k=10, amp=.012, seed=8, rows=[0, .3, .6, .80, .87, .93, 1]); lab = np.zeros((6, 40), int); lab[3] = np.arange(40) % 4 < 2; lab[4] = np.arange(40) % 4 >= 2; lab[5] = 1; o = s.skin(DEEP, lab, [DEEP, COP], hem=.014); h = Hang(c, flare(.350)); L = []
    for a, w0, w1, z1, k in ((0, .20, .30, .20, 4), (180, .24, .34, .20, 1), (90, .20, .30, .24, 6), (270, .20, .30, .24, 0)): N, q = panel(h, a, .90, z1, w0, w1); L += [q, N.on(rn(k, .16), 3, z=.42, out=.004)]
    return [trousers(c, col='#5a3f5e', tris=480, thigh=DEEP), o, L]
def chest(c):
    b = body_(c, .022, 800, col=IND); dye(b, DEEP, ss(.10, .14, np.abs(b.p[:, 0])) * .6); h = Hang(c, [(1.02, .205, .140, .155), (.90, .245, .180, .200), (.72, .280, .220, .245)], .045); t = cone(c, h, 1.02, n=36, m=5, k=9, amp=.006, seed=1, rows=[0, .4, .80, .86, 1]); lab = np.zeros((4, 36), int); lab[2] = 2; lab[3] = 1; tk = t.skin(IND, lab, [IND, COP, CREAM], hem=.014, fold=.3)
    sl = sleeve(c, [(.20, .022, .022), (.34, .026, .032), (.48, .044, .058), (.60, .060, .092), (.665, .068, .110)], n=16, m=8, droop=38, slant=.02, k=4, seed=4, rows=[0, .25, .5, .70, .76, .79, .93, 1]); l = np.zeros((7, 16), int); l[3:] = [[1]] * 4; l[4] = 2; l[5] = np.arange(16) % 2; sl_ = sl.skin(IND, l, [IND, COP, CREAM], lining='#26236a', fold=.3); inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(CREAM)
    be = band(c, .980, 1.055, .034, .018, 28).skin('#7a4636', hem=0); bk = steel_(crisp(box((.115, .030, .100), .012, 'steel'), 30), 'steel'); r1 = at(rn(3, .060), (0, -.020, 0)); st = [strip(c, [(x * .070, -.05, 1.50), (x * .070, -.10, 1.38), (x * .065, -.12, 1.22), (x * .062, -.10, 1.05)], .070, .026, .012, IND, [DEEP, COP], rim=.014) for x in (1, -1)]
    bp = strip(c, [(0, .10, 1.46), (0, .13, 1.32), (0, .11, 1.16), (0, .10, 1.04)], .185, .026, .014, IND, [DEEP, COP], rim=.020, n=3, m=8); rs = [c.lay(rn(0, .130), 'back', (0, 1.165), .044)]; TL, tl = panel(h, 180, 1.0, .53, .17, .23, (.016, .040), col=DEEP, rimw=.018); rs += [tl, TL.on(rn(5, .13), 3, z=.72, out=.006)]; stud = [c.lay(steel_(ball((0, 0, 0), (.018, .012, .018), 'steel', 6, 4), 'steel'), 'front', (x * .070, z), .040) for x in (1, -1) for z in (1.36, 1.24, 1.12)]
    return [worn(c, b), tk, pair(sl_), pair(inner), be, c.lay(fuse([bk, r1]), 'front', (0, 1.018), .062, 'Hips'), st, bp, rs, stud]
def shoulders(c):
    y = yoke(c, -10, 25, -18, 60, (.038, .060), (.048, .078), n=40, m=7, p=6.0, rows=[0, .35, .66, .72, .76, .93, 1], hem=lambda a: 0); lab = np.zeros((6, 40), int); lab[2] = 1; lab[3] = 2; lab[4] = np.arange(40) % 4 < 2; lab[5] = 1; b = y.skin(IND, lab, [IND, COP, CREAM], hem=.016, fold=0)
    p = crisp(box((.165, .175, .060), .018, 'steel', top=.84), 30); p.p[:, 2] -= .9 * (p.p[:, 0] ** 2 + p.p[:, 1] ** 2) * 1.4; p.n = None; p = steel_(crisp(p, 30), 'steel'); e = crisp(box((.190, .200, .026), .010, COP, at_=(0, 0, -.034)), 30); e.p[:, 2] -= .9 * (e.p[:, 0] ** 2 + e.p[:, 1] ** 2) * 1.4; e.n = None; metal(crisp(e, 30), 'copper'); e = metal(crisp(e, 30), 'copper'); r = at(rn(7, .110), (0, 0, .034), R(0, 0, 180) @ R(-90, 0, 0)); pl = at(fuse([p, e, r]), (.245, .020, 1.614), (0, 10, 0)); st = at(steel_(ball((0, 0, 0), (.02, .02, .014), 'steel', 6, 4), 'steel'), (0, 0, 0)); return [b, pair((pl, c.m.share(pl, {'LeftShoulder': .60, 'LeftArm': .40}))), y.on(rn(4, .105), 180, z=1.335, out=.006), ruffsq(c)]
def ruffsq(c): q = ruff(c, 1.475, 1.535, (.100, .092), (.118, .112), n=24, m=3, tilt=.030, open_=20); return q.skin(IND, np.array([[0] * 23, [1] * 23]), [IND, COP], lining=DEEP)
def hands(c):
    g = glove(c, .010, 300, '#7a4636'); q = cuff(c, .548, .705, .020, .036, n=16, m=5, rows=[0, .15, .72, .84, 1]); l = np.zeros((4, 16), int); l[0] = 1; l[2] = 2; l[3] = 1; s = q.skin(IND, l, [IND, COP, CREAM], hem=.014, fold=0); k = at(steel_(crisp(box((.062, .070, .022), .008, 'steel', top=.8), 30), 'steel'), c.J['LeftHand'] + V(.062, -.002, .044), (0, 8, 0)); r = q.on(rn(6, .070), 180, row=1.55, out=.004); return [pair(g), [pair(z) for z in s], pair((k, 'LeftHand')), pair(r)]
def feet(c):
    b = boots(c, .39, .024, 700, col='#7a4636', sole='#33264e', top=(.045, COP), wide=.012); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; O = c.J[sd + 'ToeBase']; t = crisp(box((.172, .110, .108), .026, 'steel', top=.74), 30); L.append((at(steel_(t, 'steel'), (O[0] + x * .012, O[1] - .108, .036), (0, 0, x * 6)), sd + 'ToeBase')); f = c.J[sd + 'Leg']
        for z in (.17, .26): L.append((metal(crisp(at(turn([(.074, -.014), (.084, -.008), (.084, .008), (.074, .014)], 10, 'copper', (1, 1.12)), (f[0] * .965, .020, z)), 40), 'copper'), sd + 'Leg'))
    return [b, L]
def head(c):
    n = 24; h = hat([(1.755, .120, .140), (1.800, .123, .143), (1.812, .122, .142), (1.900, .118, .134, 0, .016), (1.985, .126, .138, 0, .022), (2.000, .128, .140, 0, .022), (2.045, .132, .142, 0, .024), (2.050, .120, .130, 0, .024), (2.030, .02, .02, 0, .024)], n=n, tilt=7)
    P = []; R_ = [(1.755, .120, .140, .012), (1.800, .124, .144, .012), (1.814, .122, .142, .012), (1.900, .113, .128, .016), (1.985, .122, .132, .022), (2.000, .124, .134, .022), (2.050, .130, .138, .024), (2.050, .112, .120, .024), (2.052, .002, .118, .024)]
    for i, (z, a, b, y) in enumerate(R_): P.append(ring_(a, b, z, n, (0, y), 7, 2.0 + 2.2 * ss(1.80, 1.87, z)))
    for i, g in ((4, .115), (5, .120), (6, .125), (7, .125), (8, .125)): P[i][:, 2] += g * np.maximum(0, 1 - np.abs(P[i][:, 0]) / .125)      # a gable: the peak of a mountain
    N = Net(np.array(P), 'Head', True, True, np.arange(n) / n * 360); lab = np.zeros((8, n), int); lab[0] = 1; lab[1] = 2; lab[4] = 2; lab[5] = np.arange(n) % 4 < 2; lab[6] = 1; s = N.skin(IND, lab, [IND, COP, CREAM], fold=0); L = [N.on(rn(8, .135), 0, row=3.42, out=.006), N.on(rn(1, .150), 180, row=3.42, out=.006)]
    for x in (1, -1):
        P = [V(x * .055, .160, 1.775), V(x * .060, .182, 1.70), V(x * .064, .188, 1.60), V(x * .070, .196, 1.500)]; q = lock(P, [.034, .036, .040, .044], [.008] * 4, (0, 1, 0), IND, None, 5, 0, 4); dye(q, COP, ss(1.535, 1.525, q.p[:, 2])); L.append((q, 'Head')); L.append((at(rn(3 + (x > 0), .055), (x * .067, .205, 1.590), (0, 0, 180)), 'Head'))
    return [s, L]
