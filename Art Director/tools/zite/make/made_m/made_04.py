"""04 of the Mountain Wool: knitted from the hat to the shoes: cream and heather violet, thick cables, a great shawl with a fringe pinned with a wooden peg, a hat with a mustard bobble."""
from bench import *
HEA, DEEP, PALE, CREAM, MUS, WOOD = '#b985d8', '#8f5cbb', '#dcbcf2', '#fff1d4', '#f5b32c', '#b9743f'
HIDES = {'hides_hair': False, 'hides_beard': False, 'flatter_hair': {'m': {'6': 2}, 'f': {'4': 3, '5': 6}}}
def legs(c):
    pr = [(.19, .315, .265, .325), (.30, .295, .235, .275), (.52, .262, .195, .212), (.72, .222, .158, .178), (.86, .195, .135, .160), (1.0, .185, .125, .125)]; n = 40; rows = [0, .25, .50, .565, .615, .665, .715, .765, .89, 1]
    s = cone(c, pr, .985, n=n, k=8, amp=.008, seed=8, rows=rows); lab = weave(s, ['aaaa', 'aaaa', 'aaaa', 'cccc', 'bccc', 'cbcb', 'ccbc', 'cccc', 'aaaa', 'cccc'][1:], 'abc'); ribbed(s, .007, 1, 8); ribbed(s, .004, 2, 0, 3, .5); o = s.skin(DEEP, lab, [DEEP, MUS, CREAM], hem=.016, fold=.7)
    L = [running(around(s, 3.05, 0, 40), .034, .026, .014, .007, HEA, 2, out=.004)]
    for i in range(10): L.append(pin(s, i * 36 + 18, 7.5, bead_(.025, MUS, 6, 4), .012))
    for ang in (0, 60, 120, 180, 240, 300): L.append(rope(down(s, a(s, ang), .6, 2.0), .062, .050, .018, PALE, fine=False))
    return [trousers(c, col=DEEP, tris=400, thigh=DEEP), o, L, mark(s, 30, .26)]
def chest(c):
    b = bust(c, .022, 380, CREAM); n = 40; T = [(1.34, .1, .1, .1), (1.05, .185, .13, .13), (.96, .205, .145, .16), (.70, .275, .215, .240)]; rows = [0, .10, .30, .48, .64, .86, .925, 1]; t = tent(c, T, k=8, amp=.006, n=n, rows=rows); lab = np.zeros((7, n), int); lab[6] = lab[5] = 1; ribbed(t, .007, 1, 6); ribbed(t, .003, 2, 1, 6, .45); o = t.skin(CREAM, lab, [CREAM, HEA], hem=.016, fold=.6); L = []
    for ang, w in ((0, .080), (38, .055), (322, .055), (180, .085), (142, .055), (218, .055)): L += [(plait if ang in (0, 180) else rope)(down(t, a(t, ang), .15, 4.95), w, .050 if w > .06 else .050, .020 if w > .06 else .016, HEA, out=.001, fine=False)]
    be = band(c, 1.000, 1.045, .034, .014, 24, m=1, hang=t.h); bs = be.skin(MUS, fold=0); br = plait(around(be, 2.0), .060, .048, .014, MUS, col2='#ffd268'); ta = []
    for x, q in ((.020, .20), (.070, .26)): ta += [c.lay(fuse([tent2([(0, 0), (.006, -q * .5), (0, -q)], .018, .010, MUS, smooth=2), at(pompom(.034, MUS, 14, 3), (0, -.012, -q - .015))]), 'front', (x + .07, 1.02), .080, 'Hips')]
    sl = sleeve(c, [(.20, .022, .022), (.32, .034, .038), (.46, .050, .066), (.555, .054, .076), (.590, .030, .034), (.600, .030, .032), (.665, .042, .046)], n=16, droop=38, k=4, amp=.004, seed=4, rows=[0, .22, .48, .72, .82, .86, 1]); l = np.zeros((6, 16), int); l[4:] = 1; ribbed(sl, .007, 1, 5); s_ = sl.skin(CREAM, l, [CREAM, HEA], hem=.012, lining=DEEP, fold=.6); ca = rope(down(sl, 7, .5, 3.9), .054, .050, .016, HEA, fine=False); inner = cuff(c, .49, .63, .008, .011, n=10, m=3).skin(CREAM)
    return [b, o, L, bs, br, ta, pair(s_), pair(ca), pair(inner), mark(t, 335, .80, thread='#8f5cbb')]
def shoulders(c):
    n = 40; pt = lambda q: -40 * max(0, -math.cos(rad(q))) ** 5 - 16 * max(0, math.cos(rad(q))) ** 8; rows = [0, .22, .40, .50, .60, .74, .86, 1]
    y = yoke(c, -16, 20, -26, 60, (.040, .064), (.050, .082), n=n, m=8, rows=rows, hem=pt); lab = np.zeros((7, n), int); lab[2] = 1; lab[3] = 2; lab[4] = 0; lab[6] = 1; b = y.skin(HEA, lab, [HEA, CREAM, MUS], hem=.016, fold=.3); f = fringe(y, 7, 46, .125, .030, CREAM, [CREAM, CREAM, MUS], seed=3, off=.12, h=.013); v = [plait(around(y, 5.0), .046, .062, .010, CREAM)]
    co = []
    for r, z, w in ((.120, 1.500, .050),): P = np.array([(r * s, .022 - (r - .006) * k, z - .036 * k - .010 * abs(s)) for s, k in (rad_(q) for q in np.linspace(0, 360, 21))]); g = unit(P - P.mean(0) + V(0, 0, .05)); co += [pipe(P, w * .70, 6, 20, dusky(C(CREAM), .3), ends=(None, None)), rope(Way(P + g * w * .42, g), w * 2.1, .056, w * .55, CREAM, fine=False)]
    p = fuse([toggle(.15, .015, WOOD, DEEP, .001), at(bead_(.026, MUS), (.085, -.008, 0))]); return [b, f, v, (fuse(co), 'Spine2'), pin(y, 14, 3.6, p, .016, turn=24, level=False), y.on(needle(.080), 180, row=5.9, out=.006)]
def hands(c):
    g = glove(c, .013, 280, MUS); q = cuff(c, .545, .70, .020, .030, n=20, m=5, rows=[0, .14, .50, .86, 1]); l = np.zeros((4, 20), int); l[1:3] = 1; ribbed(q, .005); s = q.skin(MUS, l, [MUS, CREAM], hem=.010, fold=.8); O = c.J['LeftHand']; v = plait(Way([O + V(.02 + .1 * t, 0, .044 - .004 * t) for t in np.linspace(0, 1, 5)], np.tile([0, 0, 1.0], (5, 1)), 'LeftHand'), .064, .032, .010, CREAM, out=.004); return [pair(g), [pair(z) for z in s], pair(v), pair(q.on(needle(.05), 180, row=2, out=.004))]
def feet(c):
    b = boots(c, .30, .024, 600, col=WOOD, sole='#7a4636'); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; f = c.J[sd + 'Leg']; O = c.J[sd + 'ToeBase']; n = 14; P = [ring_(.074 + .014 * q + .006 * k, .080 + .014 * q + .006 * k, z, n, (f[0] * lerp(.93, .985, (z - .15) / .25), .016 + .012 * (z - .15) / .25), 0) for z, q, k in ((.140, 0, 0), (.160, 1.1, 0), (.300, 1.3, 0), (.345, 1.0, 1), (.350, 2.0, 1), (.402, 2.2, 1), (.404, .4, 1))]; N = Net(np.array(P), sd + 'Leg', True, True, np.arange(n) * 360 / n); ribbed(N, .005, 1, 0, 7); l = np.zeros((6, n), int); l[3:] = 1; L.append(N.skin(HEA, l, [HEA, CREAM], fold=.8))
        for q in (1, -1): L.append((at(tent2([(-.036, .012 * q), (.036, -.012 * q)], .016, .010, MUS), (O[0] + x * .006, O[1] + .030, .110), R(-50, 0, 0)), sd + 'Foot'))
        L.append((at(needle(.046), (f[0] + x * .100, .02, .26), (0, 0, x * 90)), sd + 'Leg'))
    return [b, L]
def head(c):
    n = 28; h = hat([(1.755, .128, .148), (1.80, .136, .156, 0, .014), (1.850, .137, .156, 0, .016), (1.885, .133, .152, 0, .018), (1.930, .118, .134, 0, .022), (1.970, .088, .100, 0, .026), (1.996, .046, .052, 0, .030), (2.002, .006, .006, 0, .030)], n=n, tilt=9); lab = np.zeros((7, n), int); lab[2] = 1; ribbed(h, .006, 1, 1, 6); s = h.skin(HEA, lab, [HEA, CREAM], fold=.7)
    q = Net(np.array([ring_(u, v, z, n, (0, .012), 9) for z, u, v in ((1.752, .118, .138), (1.735, .138, .158), (1.748, .154, .174), (1.790, .160, .180), (1.826, .153, .173), (1.830, .130, .150))]), 'Head', True, True, np.arange(n) / n * 360); ribbed(q, .008, 1, 1, 5); r = q.skin(CREAM, fold=.9); v = plait(around(h, 2.5), .040, .046, .009, MUS); cb = [rope(along(h, [(a(h, g), 3.2), (a(h, g), 5.4)]), .050, .036, .012, PALE, fine=False) for g in (0, 60, 120, 180, 240, 300)]; return [s, r, v, cb, (at(pompom(.098, MUS, 50, 1), (0, .036, 2.068)), 'Head'), q.on(needle(.070), 180, row=3, out=.008), q.on(needle(.055), 40, row=3, out=.008)]
