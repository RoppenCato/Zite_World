"""11 of the Star Thread: smooth night-blue felt falling like water from the shoulder to the ground, with constellations sewn on in thick gold thread and sequins, rose within; sleeves to the knee, and a long nightcap whose end falls over the shoulder."""
from bench import *
NIGHT, DEEP, DUSK, GOLD, SILV, ROSE, ROSED = '#2f43ad', '#1c2468', '#5b63d6', '#ffd470', '#f3f4ff', '#ff8fa8', '#c94f86'
HIDES = {'hides_hair': False, 'hides_beard': False, 'flatter_hair': {'m': {'6': 2}, 'f': {'4': 3, '5': 6}}}
def sequin(r=.022, col=SILV): s = crisp(at(turn([(r, 0), (r * .80, .008), (0, .009)], 6, col), (0, 0, 0), (90, 0, 0)), 34); s.k[:] = .6; return s
def star(r=.045, col=GOLD):
    """a star of four long stitches crossed by four short ones, and a sequin at its heart"""
    o = []
    for i in range(4): u = V(math.sin(math.pi / 4 * i), 0, math.cos(math.pi / 4 * i)); k = r if i % 2 == 0 else r * .58; o.append(almonds([-u * k], [u * k], [(0, -1, 0)], .016 if i % 2 == 0 else .012, .010 + .002 * i, col, e=(.15, .15), fine=False, k=.3, out=.002))
    return fuse([*o, at(sequin(r * .34), (0, -.012, 0))])
def figure(N, P, lines, big=(), r=.017, col=GOLD, w=.015):
    """a constellation on a net: P: (column's angle, height) of its stars; lines: which are joined with thread; big: which are great stars"""
    L = []; ks = [(a(N, q), z) for q, z in P]
    def row_(k, z): col_ = N.P[:, int(round(k)) % N.n, 2]; return float(np.interp(-z, -col_, np.arange(N.m)))
    ps = [(k, row_(k, z)) for k, z in ks]
    for i, j in lines: A_, B_ = ps[i], ps[j]; L.append(running(along(N, [A_, B_], 14), .046, .020, w, .008, col, i, out=.004))
    for i, (q, z) in enumerate(P): L.append(put(N, star(.048) if i in big else sequin(r), q, z=z))
    return L
def legs(c):
    pr = [(.045, .372, .300, .400), (.20, .345, .276, .352), (.45, .290, .222, .262), (.70, .268, .196, .226), (.86, .240, .168, .196), (.95, .212, .148, .162), (1.0, .192, .134, .142)]; n = 40; s = cone(c, pr, .985, n=n, k=5, amp=.010, seed=2, rows=[0, .12, .28, .45, .65, .82, .92, 1]); lab = np.zeros((7, n), int); lab[6] = 1; o = s.skin(NIGHT, lab, [NIGHT, DEEP], ramp=[(0, DEEP), (.55, NIGHT), (1, DUSK)], hem=.016, lining=ROSE, fold=.45); L = [cord(around(s, 6.05), .018, .010, GOLD, n, out=.004)]
    L += figure(s, [(-26, .60), (-10, .50), (6, .56), (20, .44), (14, .30), (32, .27)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)], (2, 4)); L += figure(s, [(80, .60), (95, .46), (78, .33), (112, .32)], [(0, 1), (1, 2), (1, 3)], (1,)); L += figure(s, [(262, .60), (280, .48), (258, .36), (290, .28)], [(0, 1), (1, 2), (2, 3)], (1,)); hp = trousers(c, out=.024, tris=300, col=NIGHT, z0=.72, z1=1.0)[0]; hp = (hp, c.wear(c.on(hp.p, 0.0, 3)))      # no coat hangs over these hips: a layer that goes exactly with the body, so that a raised thigh lifts blue cloth through the skirt and not his linen
    return [trousers(c, col=DEEP, tris=360, thigh=NIGHT), hp, o, L, mark(s, 45, .20, .07, thread=ROSE)]
def chest(c):
    b = bust(c, .024, 420, NIGHT, z0=.98); h = Hang(c, [(1.03, .205, .140, .155), (.90, .235, .172, .188), (.70, .275, .212, .228)], .04)
    be = band(c, .985, 1.050, .034, .014, 30, m=1, hang=h); L = [be.skin(ROSE, fold=0), cord(around(be, .05), .016, .010, GOLD, 30, out=.002), cord(around(be, .95), .016, .010, GOLD, 30, out=.002)]; L.append(c.lay(fuse([sequin(.052, GOLD), at(star(.040, SILV), (0, -.016, 0))]), 'front', (0, 1.017), .062, 'Hips'))
    fr = figure_body(c, [(-.085, 1.33), (-.03, 1.26), (.045, 1.29), (.09, 1.20), (.03, 1.12), (-.055, 1.14)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 1)], (2, 4))
    sl = sleeve(c, [(.20, .022, .022), (.34, .026, .030), (.48, .034, .110), (.640, .050, .300)], n=20, droop=34, slant=.05, rows=[0, .34, .58, .80, .93, 1]); l = np.zeros((5, 20), int); l[4] = 1; s_ = sl.skin(NIGHT, l, [NIGHT, DEEP], ramp=[(0, DEEP), (.4, NIGHT), (1, DUSK)], hem=.012, lining=ROSE, fold=.5); inner = cuff(c, .47, .66, .008, .012, n=12, m=3).skin(ROSE); e = cord(around(sl, 4.05), .016, .009, GOLD, 20, out=.004)
    hk = Hang(c, [(.045, .380, .300, .455), (.20, .360, .280, .400), (.45, .295, .228, .285), (.70, .275, .212, .235), (.90, .245, .182, .225), (1.03, .215, .150, .190)], .045); k = cape(c, 1.46, .20, .36, .96, 17, 10, .16, 3, .012, 4, skirt=hk, out=.050, clear=.060); lk = np.zeros((9, 16), int); lk[8] = 1; ks = k.skin(NIGHT, lk, [NIGHT, DEEP], ramp=[(0, DEEP), (.4, NIGHT), (1, DUSK)], hem=.014, lining=ROSE, fold=.5); q = lambda P, li, big: capefig(k, P, li, big)
    st = q([(-.42, 1.18), (-.22, 1.27), (.04, 1.16), (.10, .98), (.36, .92), (.44, .74), (.14, .70)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)], (1, 3, 5)) + q([(-.50, .84), (-.34, .72), (-.46, .56), (-.18, .50), (.02, .40), (.30, .46)], [(0, 1), (1, 2), (1, 3), (3, 4), (4, 5)], (1, 4)) + q([(.60, .54), (.50, .34), (-.56, .32), (-.30, .28)], [(0, 1), (2, 3)], ()); ek = cord(along(k, [(0, 8.05), (16, 8.05)], 18), .018, .010, GOLD, 17, out=.004)
    return [b, L, fr, pair(s_), pair(inner), pair(e), ks, st, ek, k.on(needle(.075, ROSE), 8, z=1.36, out=.012), markbody(c, 'front', (.10, 1.385), .034, thread=ROSE)]
def capefig(k, P, lines, big):
    """on the mantle: across -1 to 1, and the height"""
    mid = (k.n - 1) / 2; z = k.P[:, int(mid), 2]; ps = [(mid + x * mid, float(np.interp(-h, -z, np.arange(k.m)))) for x, h in P]; L = [running(along(k, [ps[i], ps[j]], 12), .048, .022, .017, .009, GOLD, i, out=.005) for i, j in lines]
    for i, (c_, r_) in enumerate(ps): L.append(netput(k, star(.056) if i in big else sequin(.020), c_, r_, .006))
    return L
def netput(N, s, col, row, out=.006):
    """a flat thing on a net where column and row are known"""
    w = along(N, [(col, max(0, row - .05)), (col, min(N.m - 1, row + .05))], 3); p, n, d, W = w.at(np.array([w.L / 2])); p, n, d = p[0], n[0], d[0]; z = -d; z = unit(z - n * (z @ n)); x = np.cross(n, z) * -1; M = np.stack([x, -n, z], 1); M[:, 0] *= np.sign(np.linalg.det(M)) or 1; s = copy(s); s.p = s.p @ M.T + p + n * out; s.n = None; s.normals(); return (s, np.repeat(W[:, :1], len(s.p), 1) if not isinstance(W, str) else W)
def figure_body(c, P, lines, big):
    L = [running(onbody(c, [(P[i][0], -.12, P[i][1]), (P[j][0], -.12, P[j][1])], .034), .040, .018, .014, .008, GOLD, i, out=.001) for i, j in lines]; return L + [c.lay(star(.044) if i in big else sequin(.016), 'front', p, .036) for i, p in enumerate(P)]
def shoulders(c):
    n = 40; y = yoke(c, 0, 26, -6, 60, (.036, .056), (.048, .074), n=n, rows=[0, .45, .86, 1], p=2.2); lab = np.zeros((3, n), int); lab[2] = 1; s = y.skin(ROSE, np.where(lab, 1, 0), [ROSE, ROSED], ramp=[(0, ROSED), (.5, ROSE), (1, '#ffa9b4')], hem=.014, fold=.5); L = [cord(around(y, 2.02), .018, .010, GOLD, n, out=.004)]; L += [y.on(star(.036, SILV), q, row=1.35, out=.006, fine=0) for q in (28, 90, 152, 208, 270, 332)]
    P = np.array([(r * s_, .022 - (r - .006) * k, z - .030 * k - .010 * abs(s_)) for r, z in ((.120, 1.515),) for s_, k in (rad_(q) for q in np.linspace(0, 360, 25))]); co = pipe(P, .030, 7, 24, NIGHT, ends=(None, None)); return [s, L, (co, 'Spine2'), y.on(needle(.060, SILV), 180, row=1.35, out=.008), c.lay(fuse([sequin(.036, GOLD), at(sequin(.018, SILV), (0, -.010, 0))]), 'front', (0, 1.425), .066)]
def hands(c):
    g = glove(c, .009, 320, ROSE); q = cuff(c, .555, .690, .016, .020, n=16, m=3); s = q.skin(ROSED, fold=0); e = [cord(around(q, r), .016, .008, GOLD, 16, out=.002) for r in (.25, 1.75)]; O = c.J['LeftHand']; d = (at(star(.032), O + V(.064, 0, .046), R(-90, 0, 0)), 'LeftHand'); return [pair(g), pair(s), [pair(x) for x in e], pair(d), pair(q.on(needle(.040, SILV), 180, row=1.0, out=.008))]
def feet(c):
    b = boots(c, .32, .022, 620, toe=.045, up=.055, col=NIGHT, sole=ROSED, top=(.0, ROSE)); L = []
    for sd in ('Left', 'Right'): x = 1 if sd == 'Left' else -1; O = c.J[sd + 'ToeBase']; N = shaft(c, sd, [.30, .315, .37, .385, .388], [.0, .022, .026, .028, .0], 14); L += [N.skin(ROSE, fold=0), N.on(needle(.040, GOLD), 90 * x, row=1.6, out=.004)]; L.append((at(star(.030), (O[0] + x * .008, O[1] - .020, .098), R(-62, 0, 0)), sd + 'ToeBase'))
    return [b, L]
def head(c):
    n = 24; ph = np.arange(n) / n * TAU
    S_ = [((0, -.004, 1.752), .130, .150, 0), ((0, .004, 1.800), .134, .153, 0), ((0, .016, 1.850), .131, .148, 6), ((-.004, .034, 1.905), .117, .130, 16), ((-.014, .062, 1.955), .098, .106, 32), ((-.034, .104, 1.990), .080, .086, 60), ((-.064, .152, 1.990), .065, .070, 95), ((-.094, .194, 1.950), .054, .057, 128), ((-.118, .222, 1.880), .046, .048, 155), ((-.132, .236, 1.790), .038, .040, 170), ((-.138, .240, 1.690), .030, .032, 178), ((-.138, .240, 1.590), .021, .022, 180), ((-.136, .240, 1.520), .009, .010, 180)]
    G = []
    for (x, y_, z), rx, ry, lean in S_: t = rad(lean); G.append(np.stack([x + np.sin(ph) * rx, y_ - np.cos(ph) * ry * np.cos(t), z + np.cos(ph) * ry * np.sin(t)], 1))
    N = Net(np.array(G), 'Head', True, True); N.ang = np.arange(n) / n * 360; m = np.array([q[0] for q in S_])[:, None]; N.up = N.up if ((N.P - m) * N.N).sum() > 0 else not N.up; N._n = None; s = N.skin(NIGHT, ramp=[(0, DEEP), (.4, NIGHT), (1, DUSK)], fold=0)
    P = np.array([ring_(.139, .160, 1.768, 1, (0, -.002), 9, 2.0, np.array([q]))[0] for q in np.linspace(180, 540, 25)]); L = [(pipe(P, .026, 7, 24, ROSE, ends=(None, None)), 'Head'), cord(around(N, 1.05), .016, .009, GOLD, n, out=.004)]; L += [N.on(star(.044), 0, row=1.9, out=.006, fine=0)] + [N.on(star(.034) if i % 2 else sequin(.018), q, row=r, out=.006, fine=0) for i, (q, r) in enumerate(((48, 2.3), (100, 2.4), (145, 2.1), (215, 2.0), (262, 2.5), (312, 2.4), (90, 4.6), (270, 5.2), (180, 7.6)))]
    L.append((at(tassel(.150, .036, GOLD, ROSE, 7), (-.136, .240, 1.525)), 'Head')); return [s, L, N.on(needle(.055, SILV), 22, row=1.6, out=.006)]
