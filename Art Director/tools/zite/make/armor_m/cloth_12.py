"""12 of the Fallen Star: white gold above that sinks into a deep violet sky at the hem, stars and all; wings of starlight that float free of the shoulders, a crown of rays, a halo of shards."""
from sew import *
WG, CREAM, GOLD, VIO, NIGHT, STARL, ROSE, LAV = '#fff0cc', '#ffe0a0', 'gold', '#6f3fe6', '#2c1588', '#fff3b8', '#ff9be8', '#c49cff'
HIDES = {'hides_hair': False, 'hides_beard': False}
PALEG = ('#d9914e', '#f4c56a', '#ffe7a8', '#fffbe4')      # white gold that stays warm in the shade
def au(s): s = metal(s, PALEG); s.k[:] = .8; return s
def lum(s, a=.08): glow(s, None, a); s.k[:] = 1; return s
def gild(part, lab=1):
    for q in (part if isinstance(part, list) else [part]): m = (q[0].lab == lab) if hasattr(q[0], 'lab') else np.zeros(len(q[0].p), bool); metal(q[0], PALEG, mask=m.astype(float)); q[0].k[:] = np.maximum(q[0].k, m * .8)
    return part
def sky(s, z1, z0, seed=0):
    """cream above, dusk rose, then the night sky with its bright cloud: z1 where it begins, z0 where it is all night"""
    p = s.p; w = noise(p[:, 0] * 7 + seed, p[:, 1] * 7, p[:, 2] * 5); t = np.clip((z1 - p[:, 2]) / (z1 - z0) + (w - .5) * .35, 0, 1); m = getattr(s, 'lab', np.zeros(len(p))) == 0; dye(s, ROSE, ss(.10, .32, t) * .8 * m); dye(s, VIO, ss(.28, .55, t) * m); dye(s, NIGHT, ss(.55, .88, t) * m); v = noise(p[:, 0] * 9 + 4 + seed, p[:, 1] * 9, p[:, 2] * 8 + p[:, 0] * 6); q = ss(.55, .75, v) * ss(.45, .75, t) * m; dye(s, '#a46bff', q * .85); dye(s, ROSE, ss(.72, .86, v) * ss(.5, .8, t) * m * .7); s.k = np.maximum(s.k, (1 - ss(.3, .6, t)) * .5); s.a = np.minimum(s.a, 1 - .30 * q); return s
def first(part): return part[0][0] if isinstance(part, list) else part[0]
def st4(r, col='#fffbe0', n=4, r0=.22): s = flat(rays_out(n, r * r0, r, w=1.0), .010); dye(s, col, 1.0); return lum(s, .04)
def st8(r, col=STARL):
    """a great star: four long rays, four short"""
    a = np.arange(16) / 16 * TAU + math.pi / 2; q = np.where(np.arange(16) % 4 == 0, r, np.where(np.arange(16) % 2 == 0, r * .55, r * .22)); s = plate(np.stack([np.cos(a) * q, np.sin(a) * q], 1), .016, r * .18, .05, grid=0, ang=8); dye(s, col, 1.0); d = np.hypot(s.p[:, 0], s.p[:, 2]); dye(s, '#ffc04a', ss(r * .35, r, d) * .8); s = lum(s, .1); return s
def splint(L, w, seed=0, foot='#8a55ff'):
    """a shard of starlight: a long cut stone, violet at its foot, white gold at its tip"""
    g = rng(int(seed * 10)); s = crisp(loft(np.array([[(w / 2 * q, 0, L * t), (0, w * .24 * q, L * t), (-w / 2 * q, 0, L * t), (0, -w * .24 * q, L * t)] for t, q in ((.16, .62), (.36, 1.0), (.62, .72))]), STARL, ((0, 0, 0), (0, 0, L))), 10); s.normals(); n = s.n; v = noise(np.round(n[:, 0] * 4) * 1.7 + seed, np.round(n[:, 1] * 5) * 1.3, np.round(n[:, 2] * 4)); ramp(s, [(0, foot), (L * .34, ROSE), (L * .58, '#ffc75e'), (L, '#fffbe4')]); dye(s, '#ffffff', ss(.45, .75, v) * .55); s.a = .55 - .4 * ss(.3, 1, s.p[:, 2] / L); s.k[:] = 1; return s
def legs(c):
    tail = lambda a: -.080 * ss(-.35, -1, math.cos(rad(a))) + .030 * ss(.2, 1, math.cos(rad(a))); P = flare(.355); P[0] = (.12, .355, .240, .390); s = cone(c, P, .985, n=40, m=8, k=10, amp=.020, seed=16, hem=tail, rows=[0, .18, .36, .54, .70, .84, .95, 1]); lab = np.zeros((7, 40), int); lab[6] = 1; o = gild(s.skin(WG, lab, [WG, GOLD], hem=.012, k=.3)); sky(first(o), .86, .34, 2); h = Hang(c, P); L = []
    for a, w0, w1, z1 in ((0, .09, .20, .18), (180, .14, .30, .10), (118, .10, .22, .22), (242, .10, .22, .22)): N = refl(flap(h, a, .93, z1, (w0, w1 * .8, w1), (.012, .026), 8, 5, .03, tip=.07)); q = gild(N.skin(WG, rimmed(N), [WG, GOLD], fold=.2, hem=.012, k=.3)); sky(first(q), .80, .28, 5 + a * .01); L.append(q); L.append(N.on(st8(.070 if a == 180 else .046), 2, z=.44 if a == 180 else .46, out=.010)); L += [N.on(st4(r), k, z=z, out=.008) for r, k, z in ((.024, 1.4, .30), (.018, 2.7, .36), (.016, 1.6, .56))]
    g = rng(4); L += [s.on(st4(g.uniform(.014, .030)), 360 * (i + .5) / 13 + 8, z=g.uniform(.22, .52), out=.008) for i in range(13)]; return [trousers(c, col='#5b3a9e', tris=480, thigh=WG), o, L]
def refl(N, rim=.10): P = N.P.copy(); P[:, 1] = N.P[:, 1] + (N.P[:, 0] - N.P[:, 1]) * (1 - rim * 2); P[:, 3] = N.P[:, 3] + (N.P[:, 4] - N.P[:, 3]) * (1 - rim * 2); N.P = P; N._n = None; return N
def chest(c):
    b = body_(c, .021, 620, col=WG); b.k[:] = .4; dye(b, '#ffcf8a', ss(1.25, 1.06, b.p[:, 2]) * .5); h = Hang(c, [(1.03, .20, .137, .152), (.90, .238, .172, .190), (.68, .285, .225, .240)], .045); t = cone(c, h, 1.02, n=32, m=5, k=8, amp=.010, seed=3, rows=[0, .4, .75, .90, 1], hem=lambda a: .07 * abs(math.cos(rad(a * 2)))); lab = np.zeros((4, 32), int); lab[3] = 1; tk = gild(t.skin(WG, lab, [WG, GOLD], ramp=[(0, WG), (1, CREAM)], hem=.012, k=.4))
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .028), (.48, .040, .068), (.58, .058, .155), (.655, .084, .260)], n=16, m=9, droop=48, slant=.09, k=6, amp=.010, seed=4, rows=[0, .2, .4, .56, .70, .80, .90, .95, 1], sharp=2.0); l = np.zeros((8, 16), int); l[7] = 1; sl_ = gild(sl.skin(WG, l, [WG, GOLD], lining='#6a3df0', k=.3)); q = first(sl_); x, z = q.p[:, 0], q.p[:, 2]; t_ = np.clip((x - .40) / .22 + (1.40 - z) * 1.2 - .1, 0, 1); m = q.lab == 0; dye(q, ROSE, ss(.15, .45, t_) * .8 * m); dye(q, VIO, ss(.42, .72, t_) * m); dye(q, NIGHT, ss(.72, 1.0, t_) * m * .9); s4 = [sl.on(st4(r_), k, row=r, out=.006) for k, r, r_ in ((1, 6.0, .030), (15, 5.0, .022), (0, 6.6, .018), (2, 4.6, .016))]; inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(WG)
    be = band(c, .980, 1.055, .032, .018, 28, m=2, bulge=.1).skin(VIO); bg = [band(c, z0, z0 + .014, .042, .010, 28).skin(GOLD) for z0 in (.976, 1.046)]; [au(z[0]) for z in bg]; je = [c.lay(fuse([au(halo(.040, .056, .014, 20)), st8(.052)]), 'front', (0, 1.018), .056, 'Hips'), c.lay(fuse([au(halo(.092, .110, .012, 30)), st8(.150)]), 'back', (0, 1.225), .032)]
    st = [strip(c, [(x * .030, y0, 1.46), (x * .090, y0, 1.30), (x * .055, y0, 1.08)], .018, .026, .008, GOLD) for x in (1, -1) for y0 in (-.11,)]; [au(z[0]) for z in st]; co = gild(ruff(c, 1.475, 1.535, (.092, .084), (.116, .110), n=22, m=3, tilt=.028, open_=22).skin(WG, np.array([[0] * 21, [1] * 21]), [WG, GOLD], lining=VIO, k=.4))
    k = cape(c, 1.46, .40, .20, .66, 15, 10, .04, 5, .026, 6, skirt=h, out=.045, clear=.050, rows=[0, .1, .22, .36, .5, .64, .78, .90, .95, 1], hem=lambda u: .11 * abs(u) - .03); lab = np.zeros((9, 14), int); lab[8] = 1; lab[:, 0] = lab[:, 13] = 1; ks = gild(k.skin(WG, lab, [WG, GOLD], hem=.010, lining='#5a30d8', k=.4)); sky(first(ks), 1.02, .54, 9); g = rng(8); ks_ = [k.on(st4(g.uniform(.018, .034)), 1.6 + 11 * (i + .5) / 8, z=.52 + .28 * ((i * 5) % 8) / 8, out=.008) for i in range(8)]; big = k.on(fuse([au(halo(.092, .110, .012, 30)), st8(.160)]), 7, z=1.17, out=.014)
    return [worn(c, b), tk, pair(sl_), [pair(z) for z in s4], pair(inner), be, bg, je[0], st, co, ks, ks_, big]
def shoulders(c):
    y = yoke(c, -4, 30, -8, 60, (.036, .050), (.046, .066), n=36, m=6, rows=[0, .3, .6, .82, .92, 1], hem=lambda a: 8 * abs(math.cos(rad(a * 2)))); l = np.zeros((5, 36), int); l[4] = 1; b = gild(y.skin(WG, l, [WG, GOLD], ramp=[(0, WG), (1, CREAM)], hem=.012, k=.4)); L = []
    for i in range(5): t = i / 4; L.append(at(splint(.40 - .20 * t, .070 - .012 * t, 3 + i), (.235 + .050 * t, .120 - .030 * t, 1.600 - .035 * i), R(-14, 0, 0) @ R(0, 22 + 17 * i, 0)))
    w = fuse(L); d = au(crisp(turn([(.088, -.008), (.094, .004), (.080, .026), (.044, .044), (0, .050)], 14, 'gold', (1, 1.0)), 40)); d = at(d, (.218, .018, 1.552), (0, 16, 0)); e = at(st8(.062), (.222, -.075, 1.575), R(-20, 0, 0)); e2 = at(st8(.062), (.222, .108, 1.575), R(20, 0, 180)); p = fuse([d, e, e2]); return [b, pair((p, c.m.share(p, {'LeftShoulder': .62, 'LeftArm': .38}))), pair((w, c.m.share(w, {'Spine2': .55, 'LeftShoulder': .45})))]
def hands(c):
    g = glove(c, .007, 250, '#6a3fd8'); q = cuff(c, .552, .705, .020, .030, n=14, m=5, rows=[0, .12, .5, .86, 1]); l = np.array([1, 0, 0, 1])[:, None] * np.ones((1, 14), int); s = gild(q.skin(WG, l, [WG, GOLD], hem=.012, k=.4)); f = [pin(q, k, 1.6, at(splint(.150 - .02 * abs(k - 7), .036, k), (0, 0, 0), R(24, 0, 0) @ R(0, -90, 0)), .010) for k in (5.6, 7, 8.4)]; return [pair(g), [pair(z) for z in s], [pair(z) for z in f], pair((at(st8(.040), c.J['LeftHand'] + V(.062, -.004, .040), R(0, 0, -90) @ R(-90, 0, 0)), 'LeftHand'))]
def feet(c):
    b = boots(c, .39, .020, 570, toe=.045, up=.050, col=WG, sole=VIO, top=(.022, GOLD), slant=.03); gild(b, 2); q = first(b); q.k[:] = .4; m = q.lab == 0; dye(q, ROSE, ss(.22, .12, q.p[:, 2]) * .7 * m); dye(q, VIO, ss(.13, .03, q.p[:, 2]) * m); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']; L.append((at(st8(.056), (f[0] * .965, -.070, .25), R(4, 0, 0)), sd + 'Leg'))
        for i in range(3): L.append((at(splint(.150 - .025 * i, .034, 8 + i), (f[0] + x * .074, .020 + .034 * i, .15 + .012 * i), R(-22 - 10 * i, x * 22, 0)), sd + 'Leg'))
    return [b, L]
def head(c):
    n = 28; bd = Net(np.array([ring_(a, b, z, n, (0, .012), 10) for z, a, b in ((1.752, .121, .142), (1.754, .130, .151), (1.772, .134, .155), (1.790, .130, .151), (1.790, .119, .140))]), 'Head', True, True, np.arange(n) / n * 360); s = bd.skin(GOLD, fold=0); au(s[0]); L = []
    for i, a in enumerate(range(0, 360, 30)): k = max(0, math.cos(rad(a))); l = .11 + .13 * k ** 2; p = ring_(.130, .151, 1.780, 1, (0, .012), 10, 2.0, np.array([float(a)]))[0]; q = au(crisp(leafp(l, .046, .014, 'gold', 'whitegold', wide=.18), 20)) if i % 2 == 0 else splint(l * .85, .032, i); L.append(at(q, p, R(0, 0, a) @ R(9, 0, 0)))
    L.append(at(st8(.075), (0, -.166, 1.835), R(-10, 0, 0))); L.append(au(at(halo(.196, .208, .012, 34), (0, .215, 1.850), R(-6, 0, 0))))
    for i in range(13): a = -120 + 20 * i; k = 1 - .45 * abs(a) / 120; r = .225; L.append(at(splint(.215 * k * (1 if i % 2 == 0 else .72), .044 * (.6 + .4 * k), 20 + i), (r * math.sin(rad(a)), .218, 1.850 + r * math.cos(rad(a))), R(-6, 0, 0) @ R(0, a, 0)))
    return [s, (fuse(L), 'Head')]
