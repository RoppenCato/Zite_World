"""11 of the Astral Choir: cloth like polished night, its folds edged in violet light; a constellation burns on the back, pages of a book of stars float round the shoulders, three rings of light stand behind a deep hood."""
from sew import *
OB, OB2, VIO, LIT, HOT, PAGE = '#2a1c66', '#170f42', '#7a45ee', '#b565ff', '#ff7ae6', '#f2e4ff'
HIDES = {'hides_hair': True, 'hides_beard': False}
def gl(s, a=.08): glow(s, None, a); s.k[:] = 1; return s
def lum(part, lab=1, a=.18):
    """the cells of that label shine"""
    for q in (part if isinstance(part, list) else [part]):
        if hasattr(q[0], 'lab'): m = q[0].lab == lab; q[0].a = np.where(m, a, q[0].a); q[0].k = np.where(m, 1, q[0].k)
    return part
def st4(r, col='#ffffff', a=.05, n=4, r0=.24): s = flat(rays_out(n, r * r0, r, w=1.0), .010); s = paint_(s, col); return gl(s, a)
def paint_(s, col): dye(s, col, 1.0); return s
def stars_(P, r=.022): return fuse([at(st4(r * q), (x, 0, z)) for x, z, q in P])
def lines_(P, L, w=.007): return fuse([gl(line([P[i][:2], P[j][:2]], w, 0, LIT, .1, h=.004), .1) for i, j in L])
def constel(P, L, r=.026, w=.008): return fuse([lines_(P, L, w), stars_(P, r)])
def sheen_(s, seed=0): p = s.p; w = noise(p[:, 0] * 5 + seed, p[:, 1] * 5, p[:, 2] * 3); dye(s, '#5a3ad0', ss(.56, .74, w) * .55); return s
def page(w, h, i=0, bow_k=.6):
    """a leaf of the book of stars, bent a little, its writing alight on both sides"""
    U = np.linspace(-1, 1, 5); V_ = np.linspace(0, 1, 4); P = np.array([[(u * w / 2, bow_k * w * (u * u - .4) * .4 + .02 * math.sin(v * 3 + i), (v - .5) * h) for u in U] for v in V_]); n = V(0, 1, 0); f = quad_(P - n * .003); b = quad_(P + n * .003, True); s = fuse([f, b]); ramp(s, [(-h / 2, '#caa4ff'), (h / 2, PAGE)]); s.a[:] = .55; s.k[:] = 1; o = [s]
    for y, tw in ((-.014, 0), (.014, 180)):
        o.append(at(rune_(i, h * .44, .20, VIO, .1, .004), (0, y, h * .10), (0, 0, tw))); o += [at(gl(flat([(-w * k / 2, -h * .018), (w * k / 2, -h * .018), (w * k / 2, h * .018), (-w * k / 2, h * .018)], .004, VIO), .1), (0, y, z * h), (0, 0, tw)) for z, k in ((-.30, .60), (-.38, .44))]
    return fuse(o)
def quad_(P, back=False):
    m, n = P.shape[:2]; i, k = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); f = np.concatenate([np.stack([a, a + 1, a + n + 1], 1), np.stack([a, a + n + 1, a + n], 1)]); s = Skin(P.reshape(-1, 3), f[:, ::-1] if back else f); s.normals(); return dye(s, PAGE, 1.0)
def legs(c):
    tail = lambda a: -.055 * ss(-.4, -1, math.cos(rad(a))); s = cone(c, flare(.350), .985, n=42, m=8, k=10, amp=.018, seed=15, hem=tail, rows=[0, .2, .4, .6, .76, .88, .945, 1]); lab = np.zeros((7, 42), int); lab[6] = 1; o = s.skin(OB, lab, [OB, VIO], ramp=[(0, OB2), (.6, OB), (1, '#4526b0')], hem=.012, fold=.4); lum(o, 1, .30); sheen_(o[0][0] if isinstance(o, list) else o[0]); h = Hang(c, flare(.350)); L = []
    for a, w0, w1, z1 in ((0, .09, .20, .20), (180, .13, .26, .12)): N = refl(flap(h, a, .93, z1, (w0, w1), (.012, .024), 8, 5, .02, tip=.06)); q = N.skin(OB2, rimmed(N), [OB2, LIT], fold=0, hem=.012); lum(q, 1, .15); L.append(q); r = .034 if a else .026; P = [(0, .19, 1.3), (.045, .10, .8), (-.03, .03, 1.0), (.03, -.06, .8), (-.035, -.13, .9), (.02, -.20, 1.2)]; k = 1.0 if a else .78; P = [(x * k, z * k, q_) for x, z, q_ in P]; L.append(N.on(constel(P, [(i, i + 1) for i in range(5)], r), 2, z=.52, out=.008))
    for i, a in enumerate((60, 95, 130, 230, 265, 300)): L.append(s.on(st4((.034, .024, .040)[i % 3]), a, z=(.34, .52, .40, .30, .50, .38)[i], out=.008))
    return [trousers(c, col=OB2, tris=480), o, L]
def refl(N, rim=.10): P = N.P.copy(); P[:, 1] = N.P[:, 1] + (N.P[:, 0] - N.P[:, 1]) * (1 - rim * 2); P[:, 3] = N.P[:, 3] + (N.P[:, 4] - N.P[:, 3]) * (1 - rim * 2); N.P = P; N._n = None; return N
def chest(c):
    b = body_(c, .021, 740, col=OB); sheen_(b, 2); h = Hang(c, [(1.03, .20, .137, .152), (.90, .238, .172, .190), (.68, .285, .225, .240)], .045); t = cone(c, h, 1.02, n=32, m=5, k=8, amp=.010, seed=3, rows=[0, .4, .75, .90, 1], hem=lambda a: .05 * abs(math.sin(rad(a * 3)))); lab = np.zeros((4, 32), int); lab[3] = 1; tk = lum(t.skin(OB2, lab, [OB2, LIT], ramp=[(0, OB), (1, OB2)], hem=.012), 1, .15)
    sl = sleeve(c, [(.20, .022, .022), (.34, .024, .028), (.48, .038, .066), (.58, .054, .150), (.655, .078, .245)], n=18, m=9, droop=48, slant=.08, k=6, amp=.010, seed=4, rows=[0, .2, .4, .56, .70, .80, .90, .95, 1], sharp=2.0); l = np.zeros((8, 18), int); l[7] = 1; sl_ = lum(sl.skin(OB, l, [OB, LIT], ramp=[(0, OB2), (.6, OB), (1, '#4526b0')], lining='#a04dff'), 1, .15); ss_ = [sl.on(st4(q), k, row=r, out=.006) for k, r, q in ((1, 5.8, .034), (17, 4.6, .026), (0, 3.4, .022))]; inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(VIO)
    be = band(c, .985, 1.050, .032, .016, 28).skin(VIO); be = (be[0], be[1]); dye(be[0], LIT, .3); eye = fuse([steel_(halo(.030, .046, .014, 18), 'silver'), gl(ball((0, -.002, 0), (.026, .014, .026), HOT, 8, 6), .1)]); bk = halo(.088, .104, .010, 30); gl(paint_(bk, LIT), .1); P = [(0, .070, 1.5), (.062, .028, 1.0), (.040, -.050, 1.1), (-.040, -.050, 1.1), (-.062, .028, 1.0), (0, -.005, 1.7)]; cs = constel(P, [(0, 5), (1, 5), (2, 5), (3, 5), (4, 5)], .024)
    st = [lum(strip(c, [(x * .030, y0, 1.46), (x * .085, y0 * 1.0, 1.30), (x * .055, y0, 1.08)], .016, .025, .006, LIT), 0, .15) for x in (1, -1) for y0 in (-.11,)]; [gl(z[0], .15) for z in st]; co = ruff(c, 1.475, 1.530, (.092, .084), (.112, .106), n=22, m=3, tilt=.028, open_=22).skin(OB, np.array([[0] * 21, [1] * 21]), [OB, LIT], lining=VIO); lum(co, 1, .15)
    return [worn(c, b), tk, pair(sl_), [pair(z) for z in ss_], pair(inner), be, c.lay(eye, 'front', (0, 1.018), .052, 'Hips'), c.lay(fuse([bk, cs]), 'back', (0, 1.230), .030), st, co]
def shoulders(c):
    y = yoke(c, -6, 30, -26, 60, (.036, .052), (.046, .068), n=36, m=6, rows=[0, .3, .6, .82, .92, 1], hem=lambda a: 7 * abs(math.cos(rad(a * 3)))); l = np.zeros((5, 36), int); l[4] = 1; b = lum(y.skin(OB, l, [OB, LIT], ramp=[(0, OB2), (.6, OB), (1, '#4a2abc')], hem=.012), 1, .15); L = [y.on(st4(q), a, row=2.6, out=.006) for a, q in ((150, .026), (210, .026), (180, .040), (120, .020), (240, .020), (30, .020), (330, .020))]
    ed = []
    for i in range(3): q = leafp(.29 - .055 * i, .085 - .008 * i, .022, OB, tip=VIO, wide=.30, curl=.0); dye(q, LIT, ss(.55, .95, np.abs(q.p[:, 0]) / .040) * .8); ed.append(at(q, (.185 + .028 * i, .030 + .010 * i, 1.540 - .006 * i), R(-10, 0, 0) @ R(0, 12 + 25 * i, 0))); 
    g = gl(at(gemcut(.026, HOT, 8, .1), (.205, -.045, 1.580)), .1); p = fuse([*ed, g]); p = (p, c.m.share(p, {'LeftShoulder': .62, 'LeftArm': .38}))
    F = [at(page(.150, .200, 1), (.40, .220, 1.70), R(10, 0, 0) @ R(0, 16, -28)), at(page(.135, .180, 4), (-.42, .200, 1.62), R(8, 0, 0) @ R(0, -14, 30)), at(page(.120, .160, 7), (.52, .100, 1.92), R(0, 24, -50)), at(page(.115, .155, 2), (-.50, .130, 1.90), R(0, -20, 48))]; return [b, L, pair(p), (fuse(F), 'Spine2')]
def hands(c):
    g = glove(c, .007, 250, OB2); q = cuff(c, .552, .705, .020, .030, n=14, m=5, rows=[0, .10, .5, .88, 1]); l = np.array([1, 0, 0, 1])[:, None] * np.ones((1, 14), int); s = lum(q.skin(OB, l, [OB, LIT], hem=.012), 1, .15); return [pair(g), [pair(z) for z in s], pair(q.on(st4(.040), 180, row=2, out=.004)), pair((gl(at(ball((0, 0, 0), (.020, .020, .012), HOT, 8, 6), c.J['LeftHand'] + V(.062, -.004, .042)), .1), 'LeftHand'))]
def feet(c):
    b = boots(c, .39, .020, 700, toe=.045, up=.045, col=OB, sole=VIO, top=(.018, LIT), slant=.03); lum(b, 2, .15); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']; L.append((at(st4(.044), (f[0] * .965, -.068, .24), R(4, 0, 0)), sd + 'Leg')); L += [(gl(paint_(at(turn([(.076, -.007), (.087, 0), (.076, .007)], 9, LIT, (1, 1.15)), (f[0] * lerp(.93, .97, (z_ - .13) / .16), .016 + .012 * (z_ - .13) / .16, z_), (8, 0, 0)), LIT), .15), sd + 'Leg') for z_ in (.14, .33)]
        for i in (0, 1): L.append((at(leafp(.13 - .03 * i, .040, .010, VIO, tip=LIT, wide=.3), (f[0] + x * .070, .045 + .03 * i, .17 + .02 * i), R(-30, x * 20, 0)), sd + 'Leg'))
    return [b, L]
def head(c):
    R_ = [(1.485, .110, .100, .024, 36), (1.52, .112, .110, .024, 40), (1.57, .124, .136, .018, 44), (1.63, .137, .162, .012, 42), (1.69, .144, .184, .006, 37), (1.74, .144, .196, .000, 30), (1.785, .138, .200, -.002, 19), (1.825, .128, .196, .002, 8), (1.880, .108, .180, .018, 1), (1.930, .078, .150, .046, 1), (1.968, .046, .108, .088, 1), (1.995, .012, .050, .145, 0)]
    h = hood(c, R_, n=24); h.fold = np.array([[.6 * math.sin(k * 1.05 + i * .3) for k in range(24)] for i in range(12)]); s = h.skin(OB, ramp=[(0, OB2), (.5, OB), (1, '#5a35d8')], lining='#8f3df0', fold=.4); sheen_(s[0][0] if isinstance(s, list) else s[0], 5); e = edge_(h, .013, LIT); gl(e[0], .15); L = []
    for r, w, t, col in ((.205, .014, 0, LIT), (.265, .010, 18, HOT), (.320, .008, -14, LIT)): L.append(at(gl(paint_(halo(r - w, r, .012, 32), col), .08), (0, .230 + .012 * (r - .2) * 10, 1.840), R(-6 + t * .5, 0, t)))
    for i in range(8): a = i * 45 + 22; r = .265; L.append(at(st4(.036 if i % 2 else .024), (r * math.sin(rad(a)), .238, 1.84 + r * math.cos(rad(a))), R(-4, 0, 180)))
    L.append(at(st4(.046), (0, -.214, 1.850), R(-20, 0, 0))); L += [h.on(st4(q), a, z=z, out=.006) for a, z, q in ((180, 1.72, .032), (150, 1.80, .022), (212, 1.66, .020))]; return [s, e, (fuse([q for q in L if not isinstance(q, tuple)]), 'Head'), [q for q in L if isinstance(q, tuple)]]
