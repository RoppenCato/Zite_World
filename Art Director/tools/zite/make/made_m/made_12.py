"""12 of the Zite Loom: a coat with long tails, sewn of the cloth of all the eleven others, patch by patch, with gold thread; pincushions on the shoulders, a measuring tape about the neck, a reel of gold thread for a hat with the great needle through it, and one chip of Zite for a button."""
from bench import *
from made_11 import star, netput
VIO, DVIO, LILAC, GOLD, GOLDD, CREAM, WOOD, INK = '#5a3fb8', '#35247c', '#8c76e0', '#ffc94f', '#d98a2c', '#fff0d2', '#c98548', '#3a2f78'
HIDES = {'hides_hair': False, 'hides_beard': False, 'flatter_hair': {'m': {'6': 2}, 'f': {'4': 3, '5': 6}}}
CLOTH = ['#f2bd55', '#ff9636', '#d8305f', '#a98ad6', '#25bda2', '#cc2b3f', '#e0a83f', '#ffffff', '#74d6d2', '#fff1d2', '#2f43ad']; PAL = CLOTH + [CREAM, '#2f4aa8', '#ffdf8e', '#1d9c98', '#dc3350']      # 0-10 the eleven; then what is woven into them
def quilt(m, n, w=4, h=2, seed=0, keep=()):
    """labels of a net of m by n: patches w columns by h rows, no two alike beside each other, some of them striped, some chequered"""
    g = rng(seed); L = np.zeros((m, n), int); last = {}; bag = []
    for i in range(0, m, h):
        prev = -1
        for q, j in enumerate(range(0, n, w)):
            ban = {prev, *(last.get(j + d, -1) for d in (-w, 0, w))}; pick = [x for x in bag if x not in ban]
            if not pick: bag += list(g.permutation(11)); pick = [x for x in bag if x not in ban]
            x = pick[0]; bag.remove(x); prev = x; last[j] = x; b = L[i:i + h, j:j + w]; b[:] = x; r, k = np.indices(b.shape)
            if x == 9: b[k % 2 == 1] = 12
            if x == 6: b[(r + k) % 2 == 1] = 13
            if x == 5: b[(r + k) % 2 == 1] = 2 if 0 else 5
            if x == 3: b[r % 2 == 1] = 11
            if x == 1: b[r % 2 == 1] = 0
    return L
def seams(N, rows, cols, r0, r1, k0=0, k1=None, seed=0, e=2):
    """gold thread: a cord along every row of patches, stitches across the upright seams"""
    L = [cord(around(N, r, k0, k1), .015, .008, GOLD, 18, out=.003) for r in rows]; return L + [cross(down(N, k, r0, r1), .046, .105, .016, .009, GOLD, i, .25 if i % 2 else -.25, out=.003) for i, k in enumerate(cols)]
def zite(L=.085, r=.026):
    """a chip of Zite, violet at the root and turquoise at the tip, held by gold thread"""
    R_ = [(-.42, .55), (-.18, 1.0), (.22, .86), (.50, .10)]; t = np.arange(6) / 6 * TAU + .3; G = np.array([np.stack([np.cos(t) * r * k + .004 * z, np.sin(t) * r * k * .8 - .012, np.full(6, z * L)], 1) for z, k in R_]); s = loft(G, '#7a4be8', (True, True)); s.normals(); m = s.p.mean(0); s.f = s.f[:, ::-1] if ((s.p - m) * s.n).sum() < 0 else s.f; s.n = None; s = crisp(s, 20); dye(s, '#58f0e0', ss(-.15 * L, .35 * L, s.p[:, 2])); s.a[:] = .5; s.k[:] = .2; w = [cord(flatway([(-r * 1.15, z1), (0, (z1 + z2) / 2), (r * 1.15, z2)]), .011, .006, GOLD, 4, out=r * .95) for z1, z2 in ((.012, -.024), (-.026, .012))]; return fuse([s, *w])
def pin_(p, d, col, L=.05): d = unit(np.array(d, float)); p = np.array(p, float); return fuse([pipe([p, p + d * L], .0050, 3, 1, 'steel', ends=(None, None)), ball(tuple(p + d * L), (.018, .018, .018), col, 5, 3)])
def legs(c):
    pr = [(.09, .335, .265, .335), (.30, .300, .232, .282), (.52, .258, .190, .216), (.72, .220, .155, .180), (.86, .195, .135, .160), (1.0, .185, .125, .125)]; n = 44; s = cone(c, pr, .985, n=n, k=9, amp=.012, seed=8, rows=[0, .35, .70, .82, .88, 1]); lab = np.full((5, n), 0); lab[4] = 1; o = s.skin(CREAM, lab, [CREAM, VIO], hem=.014, fold=.6, ramp=[(0, '#e8c79a'), (.4, CREAM), (1, CREAM)]); return [trousers(c, col=VIO, tris=400, thigh=VIO), o, cord(around(s, 3.0), .018, .010, GOLD, n, out=.004), running(around(s, 2.8), .046, .030, .015, .008, GOLD, 2, out=.004), running(down(s, a(s, 0), .3, 2.6), .05, .03, .014, .008, VIO, 3, out=.004), mark(s, -14, .47, .07, thread=VIO)]
def chest(c):
    b = bust(c, .022, 380, CREAM); T = [(1.34, .1, .1, .1), (1.10, .190, .140, .145), (.98, .200, .145, .160), (.72, .268, .212, .235), (.45, .312, .258, .300), (.16, .348, .290, .365)]; n = 41; hem = lambda q: .30 * ss(100, 16, min(q % 360, 360 - q % 360)); t = tent(c, T, n=n, k=5, amp=.010, seed=4, a0=15, a1=345, rows=[0, .11, .22, .33, .44, .55, .66, .77, .88, 1], hem=lambda q: hem(q)); L = [t.skin(VIO, quilt(9, 40, 5, 2, 5), PAL, hem=.016, fold=.5)]; L += seams(t, (2, 4, 6, 8), (5, 10, 15, 20, 25, 30, 35), .2, 8.7); L += [cord(along(t, [(k, .1), (k, 8.95)], 30), .030, .014, GOLD, 18, out=.002) for k in (0, n - 1)] + [cord(around(t, 8.9, 0, n - 1), .024, .012, GOLD, 26, out=.003)]
    L.append(c.lay(zite(.100, .032), 'front', (0, 1.115), .062, 'Spine1')); L += [c.lay(cord(flatway([(-.075, .0), (0, .012 * s_), (.075, 0)], smooth=2), .016, .008, GOLD), 'front', (0, 1.115 + .012 * s_), .052, 'Spine1') for s_ in (1, -1)]
    tp = []
    for k, r1 in ((2.4, 4.7), (n - 3.4, 3.6)): w = along(t, [(k, .05), (k, r1)], 20); tp += [cord(w, .058, .010, '#fff6c8', 14, out=.014), cross(w, .036, .030, .009, .004, INK, 0, .0, out=.022)]
    sl = sleeve(c, [(.20, .022, .022), (.34, .028, .032), (.48, .038, .060), (.565, .048, .090), (.580, .056, .100), (.668, .072, .134)], n=20, droop=38, slant=.03, rows=[0, .22, .44, .60, .77, .80, .94, 1]); l = np.zeros((7, 20), int); l[:4] = quilt(4, 20, 4, 2, 9); l[4:] = 16; l[6] = 17; s_ = sl.skin(VIO, l, PAL + [VIO, GOLD], hem=.012, fold=.6); e = seams(sl, (2, 4), (0, 4, 8, 12, 16), .3, 3.8); inner = cuff(c, .49, .63, .008, .011, n=10, m=3).skin(CREAM); return [b, L, tp, pair(s_), [pair(x) for x in e], pair(inner), mark(t, 120, .60, .08, thread=GOLD)]
def shoulders(c):
    n = 40; y = yoke(c, -2, 14, 0, 60, (.034, .052), (.044, .068), n=n, rows=[0, .30, .60, .88, 1], p=2.6); lab = quilt(4, n, 4, 2, 12); lab[3] = 16; s = y.skin(VIO, lab, PAL + [VIO], hem=.014, fold=.4); L = [cord(around(y, r), .016, .009, GOLD, 26, out=.004) for r in (2, 3)] + [cross(down(y, k, .2, 2.9), .05, .034, .013, .008, GOLD, k, .25, out=.003) for k in (0, 8, 32)]
    pc = []; O = c.J['LeftArm']; o = O + V(-.005, .004, .094 if c.he else .078); q = ball((0, 0, 0), (.088, .098, .058), '#d8305f', 12, 6); th = np.arctan2(q.p[:, 1], q.p[:, 0]); q.p *= (1 - .06 * (np.cos(th * 6) > .9) * (np.abs(q.p[:, 2]) < .054))[:, None]; dye(q, '#8f1f55', ss(.4, .95, np.cos(th * 6)) * .7); q.n = None; pc.append(at(q, tuple(o), (0, 14, 0)))
    for i, (x, y_, cl) in enumerate(((0, 0, GOLD), (.045, .035, '#58d8d0'), (.040, -.045, '#ffffff'), (-.035, -.040, '#58d8d0'), (-.030, .050, '#ffffff'), (.062, -.005, '#ff9636'))): z = .058 * math.sqrt(max(0, 1 - (x / .088) ** 2 - (y_ / .098) ** 2)); d = unit(np.array([x * 6, y_ * 6, .7])); pc.append(pin_(o + V(x, y_, z - .008 - x * .25), d, cl, .042 + .008 * (i % 2)))
    pw = c.solid(sum(len(z.p) for z in pc), 'LeftArm') * .5 + c.solid(sum(len(z.p) for z in pc), 'LeftShoulder') * .5; pc = pair((fuse(pc), pw))
    co = ruff(c, 1.478, 1.600, (.122, .118), (.176, .172), n=33, m=5, tilt=.022, open_=40, high=lambda q: .030 * ss(110, 180, min(q, 360 - q)) + .014); l = np.zeros((4, 32), int); l[3] = 1; cs = co.skin(VIO, l, [VIO, GOLD], hem=.014, lining=LILAC, fold=.3); r = running(around(co, 2.5, 0, 32), .044, .030, .014, .008, GOLD, 3, out=.003)
    tp = []
    for x in (1, -1): w = onbody(c, [(x * .075, .075, 1.50), (x * .100, .0, 1.51), (x * .100, -.085, 1.45), (x * .085, -.125, 1.33)], .072, 16); tp += [cord(w, .058, .010, '#fff6c8', 12, out=.0), cross(w, .036, .030, .009, .004, INK, 0, .0, out=.008)]
    return [s, L, pc, cs, r, tp, y.on(needle(.070, GOLD), 180, row=1.0, out=.010)]
def hands(c):
    g = glove(c, .009, 300, CREAM); q = cuff(c, .560, .690, .016, .020, n=20, m=5, rows=[0, .15, .5, .85, 1]); l = np.zeros((4, 20), int); l[1:3] = quilt(2, 20, 4, 2, 21); l[0] = l[3] = 16; s = q.skin(VIO, l, PAL + [GOLD], hem=.008, fold=0); O = c.J['LeftHand']; d = (at(button(.024, GOLD, VIO), O + V(.064, 0, .046), R(-90, 0, 0)), 'LeftHand'); return [pair(g), [pair(z) for z in s], pair(d), pair(q.on(needle(.045, VIO), 180, row=2.0, out=.006))]
def feet(c):
    b = boots(c, .30, .022, 600, toe=.030, up=.035, col=VIO, sole=GOLDD, top=(.0, GOLD)); L = []
    for i, sd in enumerate(('Left', 'Right')):
        x = 1 if sd == 'Left' else -1; O = c.J[sd + 'ToeBase']; N = shaft(c, sd, [.16, .175, .27, .365, .392, .395], [.0, .014, .016, .018, .022, .0], 16); l = np.zeros((5, 16), int); l[1:3] = quilt(2, 16, 4, 1, 30 + i); l[0] = l[3:] = 16; L += [N.skin(VIO, l, PAL + [GOLD], fold=0), cord(around(N, 2), .012, .007, GOLD, 16, out=.002)]; L.append((at(patch(.070, .060, CLOTH[4 if i else 8], GOLD, i, L=.022, wd=.009), (O[0] + x * .010, O[1] - .040, .094), R(-66, 0, 0)), sd + 'ToeBase')); L.append(N.on(needle(.040, GOLD), 90 * x, row=2.5, out=.006))
    return [b, L]
def head(c):
    n = 25; q = [(1.752, .130, .150), (1.756, .166, .186), (1.782, .170, .190), (1.790, .160, .180), (1.794, .128, .147)]; k = 9; T = np.linspace(0, 1, k); body = [(1.798 + .150 * t, .134 - .016 * math.sin(math.pi * t) + (.010 if i % 2 else 0), .153 - .016 * math.sin(math.pi * t) + (.010 if i % 2 else 0)) for i, t in enumerate(T)]; top = [(1.952, .122, .140), (1.956, .150, .170), (1.978, .152, .172), (1.988, .140, .160), (1.990, .034, .034), (1.984, .006, .006)]; h = hat(q + body + top, n=n, tilt=10); m = h.m - 1; l = np.zeros((m, n), int); l[4:13] = 1; l[5:13:2] = 2; l[[1, 15]] = 3; s = h.skin(WOOD, l, [WOOD, GOLD, '#f2ab3a', '#e2a05c'], fold=0)
    L = [cord(along(h, [(j, 5.0 + i * 2.2), (j + 10, 7.0 + i * 2.2)], 16), .012, .006, '#fff0b0', 10, out=.004) for i, j in enumerate((2, 12, 18))]
    A_, B_ = V(-.235, -.165, 1.865), V(.225, .150, 2.105); d = unit(B_ - A_); nd = pipe([A_, A_ + d * .10, B_ - d * .12, B_ - d * .02, B_], [.003, .013, .017, .020, .008], 6, 8, 'steel'); nd.k[:] = .3; e1 = almonds([B_ - d * .105], [B_ - d * .035], [(0, -1, .1)], .016, .004, INK, None, (.6, .6), k=1, out=.019); e2 = almonds([B_ - d * .105], [B_ - d * .035], [(0, 1, -.1)], .016, .004, INK, None, (.6, .6), k=1, out=.019); E = B_ - d * .07; P = [E, E + V(.030, .030, .012), E + V(.060, .055, -.06), E + V(.030, .070, -.20), E + V(.0, .078, -.34), E + V(.030, .080, -.47)]; th = pipe(np.array([spline(np.array(P), t) for t in np.linspace(0, 1, 12)]), .0095, 5, 11, GOLD); L += [(fuse([nd, e1, e2, th]), 'Head')]
    L += [h.on(at(patch(.085, .075, CLOTH[2], CREAM, 4, L=.026, wd=.010), (0, 0, 0), (0, 12, 0)), -28, row=8.5, out=.010), h.on(at(button(.030, VIO, GOLD), (0, 0, 0)), 34, row=8.5, out=.012)]; return [s, L, h.on(needle(.050, VIO), 150, row=8.5, out=.012)]
