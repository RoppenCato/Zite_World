"""06 of the Carpet Weaver: cut out of a carpet, stiff and straight: crimson with indigo and gold in woven rows, a slab of carpet over the shoulders, fringes on every hem, a low round hat with a tassel."""
from bench import *
CRIM, DCRIM, IND, GOLD, CREAM, TEAL = '#cc2b3f', '#8f1f45', '#33449f', '#ffc04a', '#ffedcc', '#36a6a0'
HIDES = {'hides_hair': False, 'hides_beard': False, 'flatter_hair': {'m': {'6': 2}, 'f': {'4': 3, '5': 6}}}
COLS = [CRIM, IND, GOLD, CREAM, DCRIM, TEAL]
def carpet(N, rows, hem=None, **k): return N.skin(CRIM, weave(N, rows, 'cigwdt'), COLS, fold=0, hem=hem, **k)
BOX = [(.14, .275, .225, .285), (.30, .268, .215, .262), (.52, .244, .184, .204), (.72, .220, .156, .176), (.88, .205, .145, .165), (1.0, .185, .125, .125)]
STEP = ['iggiii', 'gccgii', 'iggiii']      # gold steps on indigo, a crimson heart
def legs(c):
    n = 48; s = cone(c, BOX, .985, n=n, amp=0, rows=[0, .45, .68, .70, .75, .80, .85, .90, .92, 1]); o = carpet(s, ['d', 'd', 'g', 'i', *STEP, 'g', 'c'], .016); f = fringe(s, 9, 50, .085, .028, CREAM, [CREAM, CREAM, GOLD], seed=1, off=.05, h=.011); return [trousers(c, col=DCRIM, tris=240, thigh=DCRIM), o, f, mark(s, 25, .33, .07)]
def chest(c):
    b = bust(c, .024, 360, DCRIM); n = 42; T = [(1.34, .1, .1, .1), (1.16, .215, .160, .170), (.90, .262, .200, .215), (.50, .292, .240, .266)]; t = tent(c, T, n=n, amp=0, rows=[0, .20, .23, .40, .454, .508, .562, .616, .67, .70, .725, .77, .815, .86, .905, .93, 1]); lab = weave(t, ['i', 'g', *'ccccccc', 'g', 'i', *STEP, 'g', 'c'], 'cigwdt')
    for k0 in (-4, 17):      # the medallion before and behind is woven in: it bends with the cloth
        for r, w in enumerate(('..gggg..', '.giiiig.', 'giwccwig', '.giiiig.', '..gggg..')): lab[3 + r, [(k0 + k) % n for k in range(8)]] = ['cigwdt'.index(q if q != '.' else 'c') for q in w]
    L = [t.skin(CRIM, lab, COLS, fold=0, hem=.016), fringe(t, 16, 48, .080, .028, CREAM, [CREAM, CREAM, GOLD], seed=4, off=.05, h=.011)]
    be = band(c, 1.045, 1.100, .040, .014, 26, m=1, hang=t.h); L += [be.skin(GOLD, fold=0), plait(around(be, 2.0), .060, .056, .014, GOLD, col2='#ffd97a')]; L.append(c.lay(fuse([at(tassel(.19, .028, GOLD, IND), (.02, -.010, 0), (0, -5, 0)), at(tassel(.15, .026, GOLD, IND), (-.03, -.010, 0), (0, 7, 0)), ball((0, -.010, 0), (.036, .024, .032), GOLD, 8, 5)]), 'front', (.158, 1.070), .078, 'Hips'))
    sl = sleeve(c, [(.20, .024, .024), (.34, .034, .040), (.50, .050, .072), (.640, .060, .100)], n=18, droop=40, slant=.02, rows=[0, .35, .62, .65, .73, .81, .89, .92, 1]); s_ = carpet(sl, ['c', 'c', 'g', *STEP, 'g', 'c'], .014); f = fringe(sl, 8, 24, .055, .026, CREAM, [CREAM, CREAM, GOLD], seed=2, off=.05); inner = cuff(c, .49, .63, .008, .011, n=10, m=3).skin(IND); return [b, L, pair(s_), pair(f), pair(inner), markbody(c, 'front', (.075, 1.38), .034)]
def medal(r):
    """a lozenge woven into the middle of a carpet: one within the other, all of steps"""
    st = lambda k, y, col: at(flat([(q[0] * k, q[1] * k) for q in ((0, 1.25), (.28, 1.0), (.28, .72), (.56, .72), (.56, .40), (.86, .40), (.86, 0), (.86, -.40), (.56, -.40), (.56, -.72), (.28, -.72), (.28, -1.0), (0, -1.25), (-.28, -1.0), (-.28, -.72), (-.56, -.72), (-.56, -.40), (-.86, -.40), (-.86, 0), (-.86, .40), (-.56, .40), (-.56, .72), (-.28, .72), (-.28, 1.0))][::-1], .008, col), (0, y, 0)); return fuse([st(r, -.004, GOLD), st(r * .78, -.008, IND), st(r * .46, -.012, CREAM), st(r * .24, -.016, CRIM)])
def shoulders(c):
    n = 48; y = yoke(c, -26, 18, -32, 60, (.044, .078), (.052, .092), n=n, p=5.0, rows=[0, .24, .27, .60, .625, .69, .755, .82, .845, 1], hem=lambda q: 0); s = carpet(y, ['i', 'g', 'c', 'g', *STEP, 'g', 'c'], .018); f = fringe(y, 9, 46, .090, .030, CREAM, [CREAM, CREAM, GOLD], seed=5, off=.08, h=.012); L = [y.on(medal(.062), q, row=2.42, out=.008) for q in (90, 270)]
    P = np.array([(r * s_, .020 - (r - .006) * k, z - .030 * k - .010 * abs(s_)) for r, z in ((.120, 1.528),) for s_, k in (rad_(q) for q in np.linspace(0, 360, 21))]); g = unit(P - P.mean(0) + V(0, 0, .05)); co = [pipe(P, .024, 6, 20, GOLD, ends=(None, None)), rope(Way(P + g * .012, g), .066, .040, .022, GOLD, col2=CRIM, fine=False)]; return [s, f, L, (fuse(co), 'Spine2'), y.on(needle(.085), 180, row=2.5, out=.008)]
def hands(c):
    g = glove(c, .009, 300, IND); q = cuff(c, .550, .705, .022, .030, n=20, m=5, rows=[0, .14, .82, 1]); s = carpet(q, ['g', 'c', 'g'], .012); return [pair(g), [pair(z) for z in s], pair(q.on(needle(.050), 180, row=1.5, out=.004))]
def feet(c):
    b = boots(c, .34, .024, 640, toe=.070, up=.085, col=CRIM, sole=IND, top=(.0, GOLD)); L = []
    for sd in ('Left', 'Right'):
        x = 1 if sd == 'Left' else -1; O = c.J[sd + 'ToeBase']; N = shaft(c, sd, [.230, .240, .262, .345, .378, .381], [.0, .018, .020, .026, .028, .0], 14); L += [carpet(N, ['g', 'g', 'i', 'g', 'g']), N.on(needle(.045), 90 * x, row=2.5, out=.006)]; L.append((at(pompom(.036, GOLD, 16, 2), (O[0] + x * .012, O[1] - .192, .125)), sd + 'ToeBase')); L.append((at(at(button(.028, GOLD, CRIM), (0, 0, 0)), (O[0] + x * .010, O[1] - .030, .108), R(-62, 0, 0)), sd + 'ToeBase'))
    return [b, L]
def head(c):
    n = 30; h = hat([(1.744, .120, .140), (1.748, .134, .154), (1.768, .138, .158), (1.800, .141, .161), (1.832, .143, .163), (1.864, .144, .164), (1.882, .144, .164), (1.925, .142, .161), (1.936, .134, .152), (1.940, .090, .102), (1.942, .006, .006)], n=n, tilt=8); s = h.skin(CRIM, weave(h, ['g', 'g', *STEP, 'g', 'c', 'c', 'c', 'c'], 'cigwdt'), COLS, fold=0); w = [cord(along(h, [(a(h, q), 8.1), (a(h, q), 9.7)]), .016, .008, GOLD) for q in range(0, 360, 45)]
    k = (at(bead_(.026, GOLD, 8, 5, (1, 1, .7)), (0, .014, 1.946)), 'Head'); P = [V(0, .014, 1.954), V(-.070, .080, 1.976), V(-.140, .130, 1.940), V(-.175, .148, 1.865)]; st = (pipe(P, .0085, 5, 9, GOLD, ends=(None, None)), 'Head'); ta = (at(tassel(.215, .038, GOLD, IND, 7), (-.177, .150, 1.875), (4, 6, 0)), 'Head'); return [s, w, k, st, ta, h.on(needle(.055), 40, row=6.5, out=.006)]
