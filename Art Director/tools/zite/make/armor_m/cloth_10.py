"""10 of the Tempest: a captain of storms: navy cloth, brass and coral, a torn cape with lightning in it, a high-cocked hat with a storm cloud that will not leave it."""
from sew import *
NAV, INK, SEA, BRA, COR, FOAM = '#33509f', '#1f2c6e', '#2fb3a8', 'brass', '#ff705c', '#e9f6ff'
HIDES = {'hides_hair': False, 'hides_beard': False}
def br(s): s = metal(s, 'brass'); s.k[:] = .6; return s
def gild(part, lab=1):
    for q in (part if isinstance(part, list) else [part]): m = (q[0].lab == lab) if hasattr(q[0], 'lab') else np.zeros(len(q[0].p), bool); metal(q[0], 'brass', mask=m.astype(float)); q[0].k[:] = np.maximum(q[0].k, m * .6)
    return part
def flash(P, w=.024, col='#fff08a'):
    """lightning lying flat: jagged, sharp, bright"""
    s = line(P, w, 0, col, .06, (.6, 1), .008, smooth=False); s.k[:] = 1; return s
def zig(L, seed=0, n=6, amp=.032): g = rng(seed); return [((1 if i % 2 else -1) * amp * g.uniform(.6, 1.2) * (0 if i in (0,) else 1), L / 2 - L * i / n) for i in range(n + 1)]
def tree_(L, seed=0, w=.026):
    P = zig(L, seed); o = [flash(P, w)]
    for i, k in ((2, 1), (3, -1), (4, 1)): x, z = P[i]; o.append(flash([(x, z), (x + k * .055, z - .040), (x + k * .050, z - .075), (x + k * .100, z - .125)], w * .55))
    return fuse(o)
def branchcoral(h, r, seed=0):
    g = rng(seed); o = []
    def go(a, d, l, w, k):
        b = a + d * l; o.append(pipe([a, (a + b) / 2 + V(*g.uniform(-.1, .1, 3)) * l, b], [w, w * .85, w * .9], 5, 3, COR, ends=(None, 'round')))
        if k: [go(b, unit(d + V(q * .75, g.uniform(-.3, .3), .15)), l * .68, w * .74, k - 1) for q in (1, -1)]
    go(V(0, 0, 0), V(0, 0, 1.0), h * .42, r, 2); s = fuse(o); ramp(s, [(0, '#e0436a'), (h, '#ffb088')]); s.k[:] = .6; return s
def cloud(p, k, seed=0):
    g = rng(seed); f = Field(V(-.24, -.18, -.10), V(.24, .18, .24), .012)
    for x, y, z, r in ((0, 0, .055, .085), (.090, .010, .025, .066), (-.095, .0, .030, .070), (.150, .0, .005, .042), (-.150, .01, .008, .046), (.045, -.055, .015, .058), (-.045, .060, .020, .062), (-.040, -.050, .070, .056), (.050, .045, .085, .056)): f.ell((x, y, z), (r, r, r), .008)
    f.halve(2, -.035, 1); s = blob(f, 420, '#8fa4e8'); s.normals(); dye(s, '#f4f8ff', ss(.0, .8, s.n[:, 2])); dye(s, '#4a4fa8', ss(-.1, -.8, s.n[:, 2])); s.k[:] = .4; return at(s, p, (0, 0, 0), k)
def legs(c):
    s = cone(c, flare(.350), .985, n=40, m=8, k=9, amp=.022, seed=14, rows=[0, .2, .42, .62, .78, .85, .91, 1], hem=lambda a: .022 * math.sin(rad(a * 6)) + .02 * math.sin(rad(a * 2 + 30))); lab = np.zeros((7, 40), int); lab[4] = 1; lab[6] = 2; o = gild(s.skin(NAV, lab, [NAV, BRA, SEA], ramp=[(0, INK), (.6, NAV), (1, '#3f78c8')], hem=.012)); w = []
    for i in range(12): N = tongue(s, i * 30 + 15, 5.9, .085, [.10, .115, .07, .01], out=.006, m=4, n=3, lean=.03); w.append(N.skin(FOAM, ramp=[(0, SEA), (1, FOAM)], fold=.6))
    L = [s.on(tree_(.36, 3, .026), a, z=.50, out=.008) for a in (150, 215)] + [s.on(flash(zig(.26, 8, 5), .020), a, z=.50, out=.008) for a in (40, 290)]; return [trousers(c, col=INK, tris=480, thigh=NAV), o, w, L]
def chest(c):
    b = body_(c, .022, 740, col=NAV); dye(b, INK, ss(.09, .14, np.abs(b.p[:, 0])) * .6); h = Hang(c, [(1.03, .205, .140, .155), (.90, .250, .185, .198), (.68, .300, .245, .250)], .045); t = cone(c, h, 1.02, n=36, m=6, k=7, amp=.014, seed=3, rows=[0, .35, .70, .84, .92, 1], hem=lambda a: .10 * ss(.55, 1, math.cos(rad(a)))); lab = np.zeros((5, 36), int); lab[4] = 1; lab[2] = 0; tk = gild(t.skin(NAV, lab, [NAV, BRA], ramp=[(0, INK), (1, NAV)], hem=.012, lining=COR))
    fa = [strip(c, [(x * .030, -.10, 1.44), (x * .070, -.12, 1.32), (x * .080, -.115, 1.18), (x * .070, -.10, 1.06)], .055, .026, .012, COR, [COR, BRA], rim=.010) for x in (1, -1)]; bt = [c.lay(br(ball((0, 0, 0), (.015, .010, .015), 'brass', 7, 5)), 'front', (x * .075, z), .042) for x in (1, -1) for z in (1.36, 1.26, 1.16)]
    sl = sleeve(c, [(.20, .022, .022), (.34, .026, .032), (.48, .044, .060), (.60, .062, .115), (.655, .078, .150)], n=16, m=8, droop=42, slant=.03, k=5, amp=.006, seed=4, rows=[0, .2, .42, .60, .72, .77, .93, 1]); l = np.zeros((7, 16), int); l[4] = 1; l[5] = 2; l[6] = 1; sl_ = gild(sl.skin(NAV, l, [NAV, BRA, COR], ramp=[(0, INK), (1, NAV)], lining=SEA)); inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(FOAM)
    be = gild(band(c, .975, 1.055, .034, .018, 30, m=2).skin(COR, np.array([[1] * 30, [1] * 30] + [[0] * 30] * 1 + [[1] * 30] * 2)[:5], [COR, BRA])); bk = br(crisp(at(turn([(.046, 0), (.052, .010), (.040, .018), (.030, .012)], 14, 'brass'), (0, 0, 0), (90, 0, 0)), 40)); bl = flash([(.010, .035), (-.012, .004), (.010, .000), (-.008, -.035)], .016)
    hm = lambda u: .055 * math.sin(u * 11) + .05 * math.sin(u * 5 + 1) - .02; k = cape(c, 1.46, .28, .36, .86, 17, 10, .055, 5, .034, 9, skirt=h, out=.050, clear=.050, hem=hm); lab = np.zeros((9, 16), int); lab[:, 0] = lab[:, 15] = 1; ks = gild(k.skin(NAV, lab, [NAV, BRA], ramp=[(0, INK), (.55, NAV), (.85, '#3f8fc8'), (1, SEA)], lining='#2a3a8c')); li = [k.on(tree_(.62, 5, .040), 8.6, z=1.02, out=.008), k.on(flash(zig(.40, 9, 6, .030), .026), 3.8, z=.80, out=.008), k.on(flash(zig(.34, 4, 5, .030), .024), 12.4, z=.86, out=.008)]
    co = ruff(c, 1.475, 1.555, (.092, .084), (.128, .122), n=24, m=4, tilt=.030, open_=30); l = np.zeros((3, 23), int); l[2] = 1; cs = gild(co.skin(NAV, l, [NAV, BRA], lining=COR)); return [worn(c, b), tk, fa, bt, pair(sl_), pair(inner), be, c.lay(fuse([bk, at(bl, (0, -.014, 0))]), 'front', (0, 1.015), .054, 'Hips'), ks, li, cs]
def shoulders(c):
    y = yoke(c, 6, 32, 0, 60, (.036, .050), (.046, .062), n=32, m=5, rows=[0, .4, .72, .84, 1]); l = np.zeros((4, 32), int); l[2] = 2; l[3] = 1; b = gild(y.skin(NAV, l, [NAV, BRA, COR], ramp=[(0, INK), (1, NAV)], hem=.012)); d = br(crisp(turn([(.105, -.010), (.112, .004), (.100, .022), (.066, .044), (.0, .054)], 14, 'brass', (1, .95)), 40)); o = [d]
    for i in range(12): a = i / 12 * TAU; o.append(br(at(pipe([(0, 0, 0), (0, -.010, -.034), (0, -.004, -.070)], [.016, .017, .011], 4, 2, 'brass', ends=(None, 'round')), (.100 * math.sin(a), -.096 * math.cos(a), -.004), (0, 0, math.degrees(a)))))
    o = [at(fuse(o), (.232, .018, 1.555), (0, 18, 0))]; co = at(branchcoral(.17, .017, 2), (.215, .040, 1.585), R(-14, 24, 0)); p = fuse([*o, co]); q = fuse([mirror(o[0]), mirror(at(branchcoral(.12, .015, 5), (.225, .030, 1.590), R(-8, 30, 0)))]); S1 = {'LeftShoulder': .62, 'LeftArm': .38}; S2 = {'RightShoulder': .62, 'RightArm': .38}; an = y.on(at(br(crisp(plate(rays_out(8, .020, .052, w=.8, r_mid=.036), .014, .010, .2, grid=0), 20)), (0, 0, 0)), 180, row=1.8, out=.004); return [b, (p, c.m.share(p, S1)), (q, c.m.share(q, S2)), an]
def hands(c):
    g = glove(c, .008, 250, '#3b2f6b'); q = cuff(c, .548, .705, .020, .044, n=16, m=6, rows=[0, .14, .56, .66, .88, 1], bow=.2); l = np.array([1, 0, 2, 0, 1])[:, None] * np.ones((1, 16), int); s = gild(q.skin(NAV, l, [NAV, BRA, COR], hem=.014)); f = q.on(flash([(.012, .045), (-.014, .006), (.012, .0), (-.010, -.045)], .017), 180, row=2.0, out=.004); return [pair(g), [pair(z) for z in s], pair(f)]
def feet(c):
    b = boots(c, .40, .022, 700, toe=.012, up=.010, col='#3b2f6b', sole=INK, top=(.055, COR), wide=.018); L = [];
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']; O = c.J[sd + 'ToeBase']; bu = br(crisp(plate([(-.036, -.028), (.036, -.028), (.036, .028), (-.036, .028)], .014, .008, .3, holes=[[(-.018, -.012), (-.018, .012), (.018, .012), (.018, -.012)]], grid=0), 20)); L.append((at(bu, (O[0] + x * .006, O[1] + .020, .098), R(-52, 0, 0)), sd + 'Foot')); L.append((br(crisp(at(turn([(.082, -.010), (.092, 0), (.082, .010)], 11, 'brass', (1, 1.1)), (f[0] * .97, .022, .335)), 40)), sd + 'Leg'))
    return [b, L]
def head(c):
    # a hat cocked up on both sides, its beak before and its tail behind
    n = 32; th = np.arange(n) / n * 360; cr = hat([(1.755, .120, .140), (1.82, .122, .140), (1.875, .108, .124, 0, .016), (1.900, .070, .082, 0, .018), (1.905, .006, .006, 0, .018)], n=n, tilt=8); T = np.linspace(0, 1, 6); P = []
    for t in T: s_, co = np.abs(np.sin(rad(th))), np.cos(rad(th)); r0 = ring_(.118, .138, 1.768, n, (0, .012), 8); r1 = ring_(.182, .330, 1.768, n, (0, .020), 6); q = lerp(r0, r1, t); q[:, 2] += (.185 * t ** 1.35) * s_ ** 1.6 + .030 * t * np.maximum(0, -co) - .012 * t * np.maximum(0, co); q[:, 0] *= 1 - .20 * t * t * s_; P.append(q)
    up_ = Net(np.array(P), 'Head', True, False, th); up_.up = up_.N[..., 2].mean() < 0; up_._n = None; lab = np.zeros((5, n), int); lab[4] = 1; us = gild(up_.skin(INK, lab, [INK, BRA])); lo = Net(np.array([p - unit(up_.N[i]) * .012 * (1 - i / 6) for i, p in enumerate(P)]), 'Head', True, not up_.up, th); los = gild(lo.skin(NAV, lab, [NAV, BRA])); cs = cr.skin(NAV, np.array([[1] * n, [0] * n, [0] * n, [0] * n]), [NAV, COR], ramp=[(0, NAV), (1, NAV)])
    an = br(crisp(plate(rays_out(8, .026, .070, w=.8, r_mid=.048), .016, .012, .2, grid=0), 20)); L = [at(fuse([an, at(gemcut(.024, COR, 8, .3, (1, .5, 1)), (0, -.008, 0))]), (-.168, -.035, 1.885), R(0, 0, -78) @ R(-14, 0, 0))]
    cl = cloud((.055, .120, 2.045), 1.05, 3); bo = [bolt((.065, .130, 2.010), (.040, .185, 1.800), .011, .035, 4, 5, '#fff08a', .05), bolt((.115, .090, 2.015), (.168, .080, 1.905), .008, .024, 3, 8, '#fff08a', .05)]; [z.k.__setitem__(slice(None), 1) for z in bo]
    fe = lock([V(-.130, .040, 1.86), V(-.165, .120, 1.955), V(-.150, .235, 1.965), V(-.110, .320, 1.890)], [.016, .052, .056, .008], [.008, .012, .010, .004], (0, 0, 1), COR, '#ffd0b0', 9, .3, 5); fe.k[:] = .5; return [cs, us, los, (fuse([*L, cl, *bo, fe]), 'Head')]
