"""06 of the Golden Oracle: night-black cloth in gold pleats, a broad collar of gold, turquoise and coral, a winged scarab across the back, the tall crown of the seers with its striped cloth behind."""
from sew import *
NGT, INK, GOLD, TUR, COR, BLU = '#40318c', '#2a2160', 'gold', '#1fd0c0', '#ff6a4e', '#2f57e0'
HIDES = {'hides_hair': True, 'hides_beard': False}
def au(s, kind='gold'): s = metal(s, kind) if kind else s; s.k[:] = .6; return s
def gild(part, lab=1, kind='gold'):
    """the cells of that label painted as metal"""
    for q in (part if isinstance(part, list) else [part]): m = (q[0].lab == lab) if hasattr(q[0], 'lab') else np.zeros(len(q[0].p), bool); metal(q[0], kind, mask=m.astype(float)); q[0].k[:] = np.maximum(q[0].k, m * .6)
    return part
def feathers(n, L, W, a0, a1, cols, step=.02, shrink=.35): return at(wing(L, n, W, .014, a0, a1, cols, None, 'gold', shrink, step, .10), (0, 0, 0))
def winged(k=1.0, arc=1.0):
    """the scarab with its wings spread, the sun between its horns"""
    s = [at(beetle(.17, TUR), (0, 0, 0))]; d = au(crisp(at(turn([(.042, 0), (.042, .010), (.030, .016), (0, .016)], 14, COR), (0, 0, .145), (90, 0, 0)), 40), None); s.append(glow(d, COR, .45))
    for x in (1, -1):
        o = []
        for i in range(6): t = i / 5; l = .235 - .085 * t; q = leafp(l, .040, .012, (TUR, BLU, 'gold')[i % 3], None, tip=(TUR, '#5f8cff', '#ffe27a')[i % 3], wide=.72, bend_=-.18, soft=.9, rings=3); o.append(at(q, (.030, -.003 * i, -.045 + .024 * i), (0, 104 - 13 * i - 26 * t * arc * 0, 0)))
        o.append(rod([(.03, -.012, .075), (.12, -.014, .115), (.23, -.010, .095)], [.013, .012, .006], 'gold', 5, 5)); w = fuse(o); s.append(w if x > 0 else mirror(w))
    s = at(fuse(s), (0, 0, 0), (0, 0, 0), k); s.k[:] = .7; return s
def legs(c):
    n = 48; s = cone(c, flare(.335), .985, n=n, m=7, k=n / 4, amp=0.0, rows=[0, .3, .6, .84, .885, .93, 1]); j = np.arange(n) % 4; T = np.linspace(0, 1, 7) ** .7; s.P += s.N * (np.array([.010, .000, -.010, .000])[j][None] * T[:, None])[..., None]; s._n = None; s.fold = np.array([.7, 0, -.9, 0])[j][None] * T[:, None]; lab = np.zeros((6, n), int); lab[:, 0::4] = 1; lab[3] = 2; lab[4] = 1; o = s.skin(NGT, lab, [NGT, GOLD, TUR], ramp=[(0, INK), (1, '#54409c')], hem=.012, fold=.6); gild(o); h = Hang(c, flare(.335)); L = []
    for a, w0, w1, z1 in ((0, .10, .22, .20), (180, .14, .27, .14)):
        N = flap(h, a, .93, z1, (w0, w1), (.012, .026), 10, 7, .02, tip=.03); Z = np.linspace(0, 1, 10); lab = np.zeros((9, 6), int); lab[:, 0] = lab[:, 5] = 1; lab[8] = 1; lab[7] = 2; lab[5] = 1; lab[3] = 3; q = N.skin(BLU, lab, [BLU, GOLD, TUR, COR], fold=0, hem=.012); L.append(gild(q))
        if a == 180: L.append(N.on(winged(.62), 3, row=5.6, out=.016))
        else: e = at(gemcut(.030, TUR, 8, .2, (1, .5, 1.5)), (0, 0, 0)); L.append(N.on(e, 3, row=6.1, out=.006))
    return [trousers(c, col=INK, tris=480), o, L]
def chest(c):
    b = body_(c, .021, 620, col=NGT); h = Hang(c, [(1.03, .20, .137, .152), (.90, .235, .170, .190), (.72, .275, .215, .235)], .045); n = 40; t = cone(c, h, 1.02, n=n, m=4, k=0, amp=0, rows=[0, .5, .84, 1]); j = np.arange(n) % 4; T = np.array([0, .6, 1, 1.0]); t.P += t.N * (np.array([.007, 0, -.007, 0])[j][None] * T[:, None])[..., None]; t._n = None; t.fold = np.array([.7, 0, -.9, 0])[j][None] * T[:, None]; lab = np.zeros((3, n), int); lab[:, 0::4] = 1; lab[2] = 1; tk = gild(t.skin(NGT, lab, [NGT, GOLD], hem=.012)); st = [gild(strip(c, [(x * .035, y0, 1.38), (x * .040, y1, 1.24), (x * .045, y2, 1.08)], .022, .028, .008, GOLD, [GOLD, GOLD]), 0) for x in (1, -1) for y0, y1, y2 in ((-.11, -.12, -.10), (.12, .12, .10))]
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .030), (.48, .040, .062), (.60, .058, .130), (.665, .080, .185)], n=15, m=9, droop=45, slant=.05, k=6, amp=0, seed=4, rows=[0, .22, .42, .47, .62, .80, .86, .93, 1]); l = np.zeros((8, 15), int); l[2] = 1; l[5] = 2; l[6] = 0; l[7] = 1; sl_ = gild(sl.skin(NGT, l, [NGT, GOLD, TUR], ramp=[(0, INK), (1, '#54409c')], lining='#ffb63c')); inner = gild(cuff(c, .49, .62, .008, .011, n=10, m=5).skin(GOLD, np.array([[1] * 10, [0] * 10, [1] * 10, [0] * 10]), [INK, GOLD]))
    be = band(c, .965, 1.065, .034, .018, 30, m=3); l = np.zeros((be.m - 1, 30), int); l[:] = 1; l[3] = np.arange(30) % 3; bl = gild(be.skin(GOLD, l, [TUR, GOLD, COR])); return [worn(c, b), tk, st, pair(sl_), pair(inner), bl, c.lay(winged(.92), 'back', (0, 1.205), .046), c.lay(beetle(.13, TUR), 'front', (0, 1.015), .056, 'Hips'), ruffo(c)]
def ruffo(c): q = ruff(c, 1.475, 1.530, (.090, .082), (.098, .092), n=22, m=3, tilt=.028, open_=16); return gild(q.skin(GOLD, np.array([[0] * 21, [1] * 21]), [TUR, GOLD], lining=INK))
def shoulders(c):
    y = yoke(c, -10, 27, -14, 60, (.036, .050), (.046, .066), n=40, m=9, rows=[0, .10, .28, .34, .54, .60, .80, .88, 1], p=2.4); l = np.zeros((8, 40), int); l[:] = 1; l[1] = np.where(np.arange(40) % 2, 2, 5); l[3] = np.where(np.arange(40) % 4 < 2, 3, 4); l[5] = np.where(np.arange(40) % 2, 2, 5); b = gild(y.skin(GOLD, l, ['black' if 0 else INK, GOLD, TUR, COR, '#ffd9b0', BLU], fold=0, hem=.014)); L = []
    for i in range(20): q = tongue(y, i * 18 + 9, 7.7, .062, [.026, .034, .030, .006], out=.004, m=4, n=3, cup=.010); L.append(keep(q.skin((TUR, COR)[i % 2], fold=.9), .7))
    for x in (1,):
        o = []
        for i in range(5): t = i / 4; l_ = .30 - .11 * t; o.append(at(leafp(l_, .060, .016, ('gold', TUR, 'gold', BLU, 'gold')[i], 'gold' if i % 2 == 0 else None, tip='#7ff0ff', wide=.70, bend_=.20, soft=.9), (.010 * i, .020 * (i - 2), .012 * i), R(-6 + 8 * i, 0, 0) @ R(0, 70 - 15 * i, 0)))
        d = au(ball((0, 0, .010), (.060, .066, .046), 'gold', 10, 6)); e = glow(gemcut(.030, TUR, 8, .2), None, .2).move(None, (.0, -.050, .038)); w = at(fuse([*o, d, e]), (.212, .022, 1.540)); w.k[:] = .6; L.append(pair((w, c.m.share(w, {'LeftShoulder': .64, 'LeftArm': .36}))))
    return [b, L]
def hands(c):
    g = glove(c, .007, 230, INK); q = cuff(c, .552, .712, .020, .032, n=16, m=8, rows=[0, .12, .30, .38, .60, .68, .88, 1]); l = np.array([1, 2, 1, 0, 1, 3, 1])[:, None] * np.ones((1, 16), int); s = gild(q.skin(GOLD, l, [INK, GOLD, TUR, COR], hem=.012, fold=0)); k = at(gemcut(.024, TUR, 8, .2, (1, .6, 1.4)), c.J['LeftHand'] + V(.060, -.004, .040), R(0, 0, -90) @ R(-90, 0, 0)); k.k[:] = .6; return [pair(g), [pair(z) for z in s], pair((k, 'LeftHand'))]
def feet(c):
    b = boots(c, .39, .020, 560, toe=.030, up=.030, col=INK, sole=GOLD, top=(.026, GOLD), wide=.006); gild(b, 2); gild(b, 1); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']
        for z_, col in ((.12, None), (.19, TUR), (.26, None)): q = crisp(at(turn([(.074, -.014), (.087, 0), (.074, .014)], 9, col or 'gold', (1, 1.15)), (f[0] * lerp(.93, .97, (z_ - .13) / .16), .016 + .012 * (z_ - .13) / .16, z_), (8, 0, 0)), 40); L.append((au(q, None if col else 'gold'), sd + 'Leg'))
        s = at(leafp(.20, .085, .022, 'gold', 'gold', wide=.6), (f[0] * .95, -.052, .20), R(4, 0, 0)); s.k[:] = .6; L.append((s, sd + 'Leg')); O = c.J[sd + 'ToeBase']; L.append((au(at(turn([(.050, 0), (.058, .008), (.050, .016)], 9, 'gold', (1, .8)), (O[0] + x * .012, O[1] - .035, .042), (70, 0, 0))), sd + 'ToeBase'))
    return [b, L]
def head(c):
    n = 22; rg = [(1.735, .112, .132, .012, 9), (1.775, .124, .145, .012, 9), (1.782, .122, .143, .012, 9), (1.815, .122, .142, .016, 11), (1.822, .120, .140, .016, 11), (1.930, .124, .140, .052, 18), (2.030, .134, .148, .092, 23), (2.042, .136, .150, .098, 23), (2.075, .140, .154, .112, 24), (2.086, .142, .156, .116, 24), (2.098, .118, .130, .118, 24), (2.128, .002, .002, .124, 24)]
    h = Net(np.array([ring_(a, b, z, n, (0, y), t) for z, a, b, y, t in rg]), 'Head', True, True, np.arange(n) / n * 360); l = np.zeros((11, n), int); l[0] = 1; l[1] = 1; l[2] = np.where(np.arange(n) % 2, 2, 3); l[3] = 1; l[6] = 1; l[7] = np.where(np.arange(n) % 2, 2, 3); l[8] = 1; l[9] = 1; l[10] = 0; s = gild(h.skin(NGT, l, [NGT, GOLD, TUR, COR], fold=0)); L = [s, h.on(at(winged(.56), (0, 0, 0)), 180, row=5.4, out=.016), h.on(at(beetle(.105, TUR), (0, 0, 0)), 0, row=5.1, out=.012)]
    ur = au(pipe([(0, -.142, 1.80), (0, -.185, 1.815), (0, -.170, 1.862), (0, -.200, 1.895), (0, -.225, 1.885)], [.016, .020, .017, .015, .006], 6, 10, 'gold')); L.append((ur, 'Head'))
    U = np.linspace(-1, 1, 13); Zs = np.array([1.79, 1.72, 1.65, 1.58, 1.52, 1.47, 1.42, 1.405]); hw = np.array([.128, .150, .168, .172, .165, .145, .110, .108]); yb = np.array([.150, .168, .176, .182, .190, .200, .215, .216]); yf = np.array([-.020, .0, .012, .022, .045, .085, .15, .155]); P = np.stack([-U[None] * hw[:, None], yb[:, None] + (yf - yb)[:, None] * np.abs(U[None]) ** 3.0, np.repeat(Zs[:, None], 13, 1)], -1); p = P.reshape(-1, 3); t = ss(1.42, 1.62, p[:, 2]); W = c.m.share(Skin(p, [[0, 0, 0]]), {'Head': t, 'Neck': (1 - t) * .3, 'Spine2': (1 - t) * .7}); N = Net(P, W, False, False, None); N.fold = np.tile(np.where(np.arange(13) % 2, .5, -.5), (8, 1)); l = np.tile(np.where(np.arange(12) % 2, 1, 0), (7, 1)); l[6] = 1; v = gild(N.skin(NGT, l, ['#3a4fd0', GOLD], fold=.3, hem=.008)); L.append(v)
    for x in (1, -1): q = lock([V(x * .118, -.055, 1.745), V(x * .138, -.075, 1.66), V(x * .140, -.110, 1.56), V(x * .128, -.150, 1.46)], [.020, .034, .034, .030], [.010] * 4, (0, -1, 0), NGT, None, 9, .1, 6); z = q.p[:, 2]; metal(q, 'gold', mask=(np.sin(z / .034 * TAU) > .1).astype(float)); q.k[:] = .4; t = ss(1.44, 1.62, z); L.append((q, c.m.share(q, {'Head': t, 'Spine2': 1 - t})))
    return L
