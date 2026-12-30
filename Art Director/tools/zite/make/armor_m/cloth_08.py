"""08 of the White Winter: a coat of ice blue under white fur, a collar of fur like a snowdrift, icicles at every hem, a high fur hat with a crown of ice; a rose sash against the cold."""
from sew import *
ICE, SKY, DEEP, ROSE, FUR, SHD = '#8fd4ff', '#4f9df2', '#3a62c8', '#ff7fb4', '#f4f8ff', '#a9c4f4'
HIDES = {'hides_hair': False, 'hides_beard': False}
def icicle(L, r, seed=0): s = loft(np.array([[(math.cos(a) * r * q, math.sin(a) * r * q, z) for a in np.arange(4) * -TAU / 4] for z, q in ((.010, 1), (-L * .40, .72))]), '#a8ecff', (False, (0, 0, -L))).facet(); s.normals(); s = ice_(s, '#a5e6ff', .35, seed, '#5fa8f8', '#f4feff', z=(-L, .02)); s.k[:] = .8; return s
def fringe(N, row, n, L=.07, r=.012, a0=0, a1=360, out=.004, seed=0): g = rng(seed); return [pin(N, a0 + (a1 - a0) * (i + .5) / n, row, icicle(L * g.uniform(.55, 1.3), r * g.uniform(.8, 1.15), i), out) for i in range(n)]
def fluff(part, n, ln=.055, wd=.042, seed=0, flow=(0, 0, -1), lift=.6): return furry(part, n, ln, wd, FUR, '#ffffff', flow, None, seed, lift, .75)
def furband(N, r0, r1, n, seed=0, ln=.05, wd=.045, th=.018, flow=(0, 0, -1)):
    """a thick band of fur between two rows of a net"""
    rows = np.linspace(r0, r1, 4); o = np.array([.0, th, th, .0]); k = np.arange(N.n, dtype=float); P = np.stack([N._bil(N.P, np.full(N.n, r), k) + unit(N._bil(N.N, np.full(N.n, r), k)) * q for r, q in zip(rows, o)]); W = N.W if isinstance(N.W, str) else np.stack([N._bil(np.moveaxis(N.W, 0, -1), np.full(N.n, r), k).T for r in rows], 1); q = Net(P, W, N.closed, N.up, N.ang); s = q.skin(SHD, fold=0, k=.5); return [s, fluff(s, n, ln, wd, seed, flow)]
def legs(c):
    s = cone(c, flare(.355), .985, n=40, m=8, k=9, amp=.018, seed=12, rows=[0, .17, .34, .50, .66, .80, .90, 1]); o = s.skin(SKY, ramp=[(0, DEEP), (.5, SKY), (1, ICE)], hem=.012); L = [furband(s, 6.1, 7, 52, 3, .072, .078, .026), fringe(s, 7, 13, .062, .012, seed=2)]; h = Hang(c, flare(.355))
    for a, z, r in ((62, .44, .060), (104, .36, .075), (146, .46, .055), (298, .44, .060), (256, .36, .075), (214, .46, .055)): L.append(s.on(snow(r), a, z=z, out=.008))
    return [trousers(c, col=DEEP, tris=480), o, L]
def snow(r, col='#ffffff', a=.25):
    """a snow star of six arms"""
    w = .060; A = [(-w, .11), (-w, .44), (-.21, .66), (-w * .9, .62), (0, 1.0), (w * .9, .62), (.21, .66), (w, .44)]; o = [(r * (x * math.cos(t) + z * math.sin(t)), r * (z * math.cos(t) - x * math.sin(t))) for t in np.arange(6) * -math.pi / 3 for x, z in A]
    s = glow(flat(o, .012, col), col, a); s.k[:] = 1; return s
def chest(c):
    b = body_(c, .024, 800, col=SKY); dye(b, DEEP, ss(.09, .14, np.abs(b.p[:, 0])) * .55); h = Hang(c, [(1.03, .205, .140, .155), (.90, .250, .185, .200), (.70, .300, .240, .250)], .045); t = cone(c, h, 1.02, n=34, m=5, k=8, amp=.014, seed=3, rows=[0, .4, .72, .86, 1], hem=lambda a: .02 * math.cos(rad(a))); tk = [t.skin(SKY, ramp=[(0, SKY), (1, ICE)], hem=.012), furband(t, 3.0, 4, 46, 5, .066, .072, .024), fringe(t, 4, 10, .05, .010, seed=4)]
    sl = sleeve(c, [(.20, .024, .024), (.34, .030, .034), (.48, .048, .064), (.60, .062, .115), (.655, .070, .140)], n=16, m=7, droop=42, slant=.03, k=5, amp=.006, seed=4, rows=[0, .22, .44, .64, .80, .90, 1]); sl_ = sl.skin(SKY, ramp=[(0, DEEP), (.4, SKY), (1, ICE)], lining=ROSE); cu = furband(sl, 4.6, 6, 26, 6, .062, .070, .022, (1, 0, -.4)); inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin('#ffd6e8')
    be = band(c, .970, 1.065, .034, .018, 30, m=2, bulge=.15).skin(ROSE); dye(be[0], '#c94a9a', ss(.4, .9, noise(be[0].p[:, 0] * 6, be[0].p[:, 1] * 6, be[0].p[:, 2] * 60)) * .5); bu = c.lay(at(snow(.052, '#ffffff', .15), (0, 0, 0)), 'front', (0, 1.018), .060, 'Hips'); fr = strip(c, [(0, -.10, 1.44), (0, -.13, 1.30), (0, -.115, 1.16), (0, -.105, 1.07)], .060, .030, .014, FUR, k=.6); fz = fluff(fr, 18, .055, .060, 7)
    k = cape(c, 1.46, .34, .36, .78, 15, 9, .06, 5, .024, 6, skirt=h, out=.050, clear=.075, rows=[0, .12, .25, .4, .55, .70, .82, .90, 1]); ks = k.skin('#f1f6ff', ramp=[(0, '#ffffff'), (.5, '#dcebff'), (1, ICE)], hem=.012, k=.5); hem_ = furband(k, 7.0, 8, 40, 8, .078, .080, .026); big = k.on(snow(.155, '#8fe4ff', .15), 7, z=1.10, out=.014, fine=1); sm = [k.on(snow(r, '#8fe4ff', .2), u, z=z, out=.014) for r, u, z in ((.060, 4.2, .74), (.075, 9.4, .66), (.045, 7.6, .88))]; return [worn(c, b), tk, pair(sl_), pair(cu), pair(inner), be, bu, fr, fz, ks, hem_, big, sm]
def shoulders(c):
    y = yoke(c, 4, 31, -4, 60, (.040, .060), (.050, .078), n=30, m=5); s = y.skin(SHD, fold=0, k=.5); f = furry(s, 120, .125, .100, FUR, '#ffffff', lambda p, n: unit((p - [0, .015, 1.62]) * [1, 1, .55]) - [0, 0, .25], None, 4, .75, .75)
    ro = pipe([(.128 * math.sin(a), .030 - .118 * math.cos(a), 1.530 - .034 * math.cos(a) - .012 * abs(math.sin(a))) for a in np.linspace(.30, TAU - .30, 11)], [.024, .046, .052, .058, .052, .046, .024], 7, 20, SHD); rs = (ro, 'Spine2'); rf = furry(rs, 52, .100, .090, FUR, '#ffffff', lambda p, n: unit((p - [0, .03, 1.46]) * [1, 1, .9]), None, 6, .7, .75); ic = [pin(y, i * 20, 3.85, icicle(.085 * (1 + .4 * math.sin(i * 2.3)), .013, i), .012) for i in range(18)]
    cr = [pair_(c, at(iceshard(.17 - .035 * i, .026, i), (.235 + .022 * i, .030 + .050 * (i - 1), 1.60), R(8 * (i - 1), 24 + 10 * i, 0))) for i in range(3)]; br = [pin(y, a, 2.2, at(gemcut(.024, '#7fe0ff', 8, .2), (0, -.05, 0)), .0) for a in (0,)]; return [s, f, rs, rf, ic, cr, br]
def iceshard(L, r, seed=0): g = gem(L, r, 5, '#8fe2ff', .45, .8, seed=seed, a=.45, foot=.05); g.k[:] = .8; return g
def pair_(c, s): return pair((s, c.m.share(s, {'LeftShoulder': .62, 'LeftArm': .38})))
def hands(c):
    g = glove(c, .010, 280, '#ffe3f0'); dye(g[0], ROSE, .55); q = cuff(c, .552, .705, .020, .026, n=14, m=5); s = q.skin(SKY); f = furband(q, .4, 3.6, 22, 5, .052, .062, .014, (-1, 0, 0)); return [pair(g), pair(s), pair(f), pair(q.on(snow(.032, '#ffffff', .15), 180, row=3.6, out=.020))]
def feet(c):
    b = boots(c, .37, .024, 660, toe=.012, up=.020, col=DEEP, sole='#2a2f78', wide=.010); z = b[0].p[:, 2]; f = furry(b, 40, .070, .070, FUR, '#ffffff', (0, 0, -1), lambda p, n: ss(.325, .345, p[:, 2]) * (np.hypot(n[:, 0], n[:, 1]) > .4), 5, .8, .75); L = []
    for sd in ('Left', 'Right'):
        f_ = c.J[sd + 'Leg']; L.append((at(snow(.034, '#bff0ff', .15), (f_[0] * .96, -.068, .22), R(4, 0, 0)), sd + 'Leg'))
        for z_ in (.14, .21, .28): t = (z_ - .13) / .16; L.append((at(turn([(.074, -.010), (.084, 0), (.074, .010)], 9, ROSE, (1, 1.12)), (f_[0] * lerp(.93, .97, t), .016 + .012 * t, z_)), sd + 'Leg'))
    return [b, f, L]
def head(c):
    n = 24; h = hat([(1.745, .122, .142), (1.80, .134, .154, 0, .014), (1.87, .140, .158, 0, .018), (1.95, .128, .144, 0, .026), (2.010, .096, .108, 0, .034), (2.040, .050, .056, 0, .038), (2.048, .005, .005, 0, .038)], n=n, tilt=9); h.fold = np.tile(np.where(np.arange(n) % 4 < 2, .5, -.6), (7, 1)); s = h.skin(SKY, ramp=[(0, DEEP), (.5, SKY), (1, ICE)], fold=.5); bd = Net(np.array([ring_(a, b, z, n, (0, .012), 9) for z, a, b in ((1.738, .124, .144), (1.742, .168, .190), (1.790, .184, .206), (1.838, .172, .194), (1.850, .134, .154))]), 'Head', True, True, np.arange(n) / n * 360); bs = bd.skin(SHD, fold=0, k=.5); f = furry(bs, 74, .085, .084, FUR, '#ffffff', lambda p, m_: unit((p - [0, .012, 1.76]) * [1, 1, 1.4]) + [0, 0, .3], None, 7, .55, .75); L = []
    for i in range(11): a = (i - 5) * 30 + 180; k = 1.0 - .10 * abs(i - 5) * 1.0; q = at(iceshard(.215 * k + .02, .024, i), ring_(.158, .176, 1.835, 1, (0, .012), 9, 2.0, np.array([float(a)]))[0], R(0, 0, a) @ R(16, 0, 0)); L.append(q)
    fl = []
    for x in (1, -1): e = lock([V(x * .128, .050, 1.755), V(x * .142, .060, 1.67), V(x * .132, .070, 1.585)], [.030, .048, .034], [.018, .024, .016], (x, 0, 0), SHD, None, 5, .1, 7); fl.append((e, 'Head')); fl.append(furry((e, 'Head'), 14, .060, .062, FUR, '#ffffff', (0, 0, -1), None, 3, .5, .75))
    L += [at(snow(.050, '#ffffff', .1), (0, -.212, 1.800), R(-10, 0, 0)), at(iceshard(.10, .028, 4), (0, .038, 2.035))]; return [s, bs, f, (fuse(L), 'Head'), fl]
