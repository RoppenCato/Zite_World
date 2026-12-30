"""Tier 6, level 30, of the Buried King: black and gold, scarabs, turquoise. The striped head cloth of a king, wings at his temples, a great winged scarab on his back."""
from forge import *
FEW = 0.90      # round things and cloth with fewer faces: this tier has many small ones
BL, GO, TQ = ('#1c1748', '#3a3070', '#7668bc', '#dcd0ff'), ('#a4502e', '#f0a02c', '#ffd850', '#fff6c0'), '#25d3c4'
BK, LN = '#2b2458', '#f6e6c2'; TQM = ('#0f5a7a', '#25c8c0', '#8dfff0', '#ffffff')
def bands(seq): return {i: {'g': GO, 'b': BL, 't': TQM, 'l': LN}[c] for i, c in enumerate(seq)}
def scr(L, **k): return cull(scarab(L, gold=GO, **k))
def wing2(L, n=6, W=.06, a0=0, a1=62, th=.014, cols=('gold', TQ, BK)):
    """a wing out to +x, three colours in bands: each feather gold at its root, turquoise, black at the tip"""
    o = []
    for i in range(n):
        t = i / (n - 1); a = lerp(a0, a1, t); l = L * (1 - .52 * t); q = leafp(l, W * (1 - .2 * t), th, 'gold', None, tip='gold', wide=.72, bend_=-.10, soft=1); z = q.p[:, 2] / l; q.c = np.broadcast_to(C('#ffc93a'), q.p.shape).copy(); dye(q, TQ, ss(.30, .34, z)); dye(q, BK, ss(.66, .70, z)); dye(q, '#fff0b0', (q.n[:, 0] < 0) * .25); o.append(at(q, (.012 * i, -.004 * i, .028 * i), (0, 90 - a, 0)))
    o.append(rod([(-.01, -.006, -.02), (L * .16, -.012, .03 * n * .5), (L * .10, -.014, .034 * n)], [.016, .014, .010], GO, 6, 5, .7)); return fuse(o)
def legs(u):
    t = trousers(u, BK, 640, 5, .004); cloth_(t, '#3a2f78', 5, .35, 7); u.add('legs', t)
    s = u.tube('leg', [(.590, .012, 0), (.590, .026, 0), (.612, .027, 0), (.612, .024, 1), (.640, .024, 1), (.640, .027, 0), (.655, .027, 0), (.655, .012, 0)], 14); u.add('legs', mat(s, bands('gt')), None, True); u.add('legs', mat(knee(u, .062, .044), {0: BL, 1: GO}), KW, True); K = u.J['LeftLeg']; u.add('legs', at(scr(.105), (K[0], K[1] - .112 + .006 * u.f, .515)), KW, True)
def feet(u):
    b = boot(u, 330, 1.0, 'steel', .15, sole='#1f1a44', ang=44, more=lambda f: f.chain([(.106, -.20, .035), (.108, -.262, .050), (.110, -.285, .085)], [.040, .024, .012], .03)); steel_(b, BL); metal(b, GO, ss(-.205, -.215, b.p[:, 1])); u.add('feet', b, None, True)
    q = [(.10, .024, 1), (.150, .023, 1), (.150, .026, 0), (.170, .026, 0), (.170, .023, 2), (.200, .023, 2), (.200, .027, 0), (.220, .028, 0), (.220, .025, 1), (.300, .028, 1), (.300, .032, 0), (.318, .032, 0), (.318, .029, 2), (.350, .030, 2), (.350, .035, 0), (.385, .038, 0), (.385, .020, 0)]; u.add('feet', mat(u.tube('leg', q, 11), bands('gbt'), 50), 'LeftLeg', True); g = steel_(plate(path(sym([(0, -.12, 1), (.028, -.06), (.038, .04), (.022, .13), (0, .175, 1)]), 4), .018, .014, .3, grid=.06), GO); u.add('feet', u.wrap(g, 'leg', .235, 0, .036), 'LeftLeg', True)
def hands(u):
    u.add('hands', glove(u, 400, .0065, BK), 'LeftHand', True); q = handback(u); u.add('hands', [steel_(q[0], BL), steel_(q[1], GO)], 'LeftHand', True); u.add('hands', handplate(u, scr(.075), .040, .044), 'LeftHand', True)
    q = [(.682, .012, 0), (.682, .028, 0), (.668, .028, 0), (.668, .025, 2), (.652, .026, 2), (.652, .030, 0), (.640, .031, 0), (.640, .028, 1), (.606, .033, 1), (.606, .038, 0), (.594, .039, 0), (.594, .036, 2), (.576, .040, 2), (.576, .046, 0), (.556, .050, 0), (.556, .040, 0), (.61, .020, 0)]; u.add('hands', mat(u.tube('arm', q, 11), bands('gbt'), 50), 'LeftForeArm', True)
def chest(u):
    t = trunk(u, BK, .395, 900, .90, .020, 4, .002); cloth_(t, '#352a70', 2, .35, 9); u.add('chest', t); ar = u.tube('arm', [(.405, .012, 0), (.405, .026, 0), (.392, .027, 0), (.392, .024, 1), (.374, .024, 1), (.374, .027, 0), (.360, .027, 0), (.360, .012, 0)], 12); u.add('chest', mat(ar, bands('gt')), 'LeftArm', True)
    c = cuirass(u, .034, 1.450, 1.335, 1.060, .006, 28, .020, .008, vee=.03); u.add('chest', mat(c, {0: BL, 1: GO}), {'Spine2': lambda p: ss(1.06, 1.22, p[:, 2]), 'Spine1': lambda p: 1 - ss(1.06, 1.22, p[:, 2])})
    for z in (1.115, 1.165, 1.215): u.add('chest', mat(u.tube('torso', [(z - .008, .030), (z - .006, .041), (z + .006, .041), (z + .008, .030)], 26), GO), 'Spine1')
    u.add('chest', u.wrap(scr(.135), 'torso', 1.325, 0, .050), 'Spine2')
    # the winged scarab on his back
    u.add('chest', u.wrap(scr(.235), 'torso', 1.325, 180, .062), 'Spine2'); w = wing2(.330 - .03 * u.f, 5, .070, 6, 78); w = at(w, (.050, 0, -.045)); [u.add('chest', u.wrap(q, 'torso', 1.300, 180, lambda x, z: .052 + .55 * np.maximum(0, np.abs(x) - .11)), 'Spine2') for q in (w, mirror(w))]
    # belt, linen kilt, the long striped cloths before and behind
    u.add('chest', mat(u.tube('torso', [(.992, .028, 0), (.992, .044, 0), (1.004, .046, 0), (1.004, .043, 1), (1.036, .043, 1), (1.036, .046, 0), (1.050, .044, 0), (1.050, .028, 0)], 22), bands('gt')), 'Hips'); u.add('chest', u.wrap(scr(.095), 'torso', 1.018, 0, .056), 'Hips')
    sk = skirt(u, .660, 1.01, .032, .085, 32, .010, 14, None, (0, 1), .026, 1, 3); u.add('chest', mat(sk, {0: LN, 1: '#ffc63e', 9: '#c8a6a0'}, 40), u.skirtw)
    for a, w, l in ((0, .130, .440), (180, .185, .560)):
        z = [0, .05, .065, .13, .145, .19, .205, .29, .305, .35, .365, .45, .465, .51, .525, 1]; z = [q * 1.0 for q in np.interp(np.linspace(0, 1, 13), [0, 1], [0, l])]; P = np.array([[(x * w * (.42 + .10 * v / l), 0, -v - (.030 if j == 12 else 0) * (1 - abs(x) * 2)) for x in (-1, -.5, 0, .5, 1)] for j, v in enumerate(z)]); tg = np.array([0, 1, 1, 0, 2, 0, 1, 1, 0, 2, 0, 0], float); s = net(P, np.repeat(tg[:, None], 4, 1), False, .012, 1, out=(0, -1, 0)); u.add('chest', hang_plate(u, mat(s, bands('gbt'), 40), a, 1.0, .064, .21), lambda p: u.skirtw(p, much=.75))
    for a in (62, 118, 242, 298): p = steel_(plate(tongue(.075, .230, .25, .9), .018, .012, .35, grid=0), GO); u.add('chest', hang_plate(u, [p, at(cut(.018, TQ, 7, .3, (1, .6, 1.4)), (0, -.010, -.165))], a, 1.0, .058, .27), u.skirtw)
    a, b = ((.118, .098) if not u.f else (.094, .084)); f = lambda z, dz: (lambda x: z + dz * (1 - max(0, math.cos(math.radians(x))) ** .7 * .75)); g = ring_([(a + .022, b + .026, f(1.448, .015), 0), (a + .016, b + .020, f(1.460, .020), 0), (a + .014, b + .018, f(1.460, .020), 2), (a + .006, b + .010, f(1.470, .025), 2), (a + .008, b + .012, f(1.470, .025), 0), (a + .002, b + .004, f(1.478, .035), 0), (a, b + .002, f(1.478, .035), 1), (a, b, f(1.484, .046), 1), (a + .004, b + .004, f(1.484, .046), 0), (a + .002, b + .002, f(1.486, .054), 0), (a - .012, b - .012, f(1.480, .050), 0)], 20, (0, .018)); u.add('chest', mat(g, bands('gbt'), 50), 'Spine2')
def shoulders(u):
    c0, rl = (.042, 0, -.012), 33; dr = lambda a, r: .035 * r * math.exp(-((a - 90) / 60) ** 2)
    pr = [(.158, -.034, 0), (.172, -.028, 0), (.168, -.012, 0), (.163, -.010, 1), (.158, .010, 1), (.160, .012, 0), (.154, .026, 0), (.150, .028, 2), (.138, .052, 2), (.139, .055, 0), (.128, .070, 0), (.124, .072, 1), (.092, .100, 1), (.050, .118, 1), (.002, .124, 1)]; u.add('shoulders', mat(pauldron(u, pr, c0, rl, n=13, drop=dr), bands('gbt'), 50), PW(.38), st=True, twin=True)
    M = tiltM(rl); u.add('shoulders', on_dome(u, scr(.165), .150, .122, 95, 62, c0, rl, .012, upv=(-1, 0, 0), stiff=True), PW(.38), st=True, twin=True)
    for i in range(5): a = lerp(5, 175, i / 4); o = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); s = steel_(hleaf(.052, .092, 'gold', 'gold', .014, None, ((0, .5), (.45, 1), (.75, .8), (1, .05))), GO); dye(s, TQ, ss(-.045, -.055, s.p[:, 2])); u.add('shoulders', seat_(s, u.A + (V(*c0) + M @ (o * .160 + V(0, 0, -.026 - .035 * math.exp(-((a - 90) / 60) ** 2)))) * u.k, M @ o, M @ V(0, 0, 1) + o * .1, 0, u.k), PW(.50), st=True, twin=True)
def head(u):
    # the head cloth: it stands out beside the ears, stripes of black and gold run round it
    A = [(1.545, .112, .118, .030, 74), (1.575, .150, .118, .034, 70), (1.615, .166, .122, .030, 70), (1.660, .158, .130, .022, 68), (1.710, .138, .138, .014, 62), (1.742, .126, .143, .010, 12), (1.790, .112, .130, .012, 0), (1.832, .080, .095, .014, 0), (1.856, .036, .044, .015, 0), (1.862, .003, .004, .015, 0)]; n = 20; tg = np.zeros((9, n))
    for j in range(n): tg[:, j] = 0 if (j // 1) % 2 else 1
    tg[4] = 0; tg[:4, 0] = tg[:4, -1] = 0; h = helm(A, n, .012, tg, 1); u.add('head', mat(h, bands('gb'), 50), 'Head')
    b = ring_([(.122, .140, 1.728, 0), (.131, .150, 1.730, 0), (.131, .150, 1.748, 0), (.129, .148, 1.750, 2), (.126, .145, 1.764, 2), (.127, .146, 1.766, 0), (.122, .141, 1.776, 0), (.112, .130, 1.776, 0)], 22, (0, .010)); u.add('head', mat(b, bands('gbt'), 50), 'Head')
    q = ring_([(.050, .034, 1.448, 0), (.056, .038, 1.455, 0), (.056, .038, 1.475, 1), (.060, .040, 1.500, 1), (.062, .042, 1.500, 0), (.064, .044, 1.520, 0), (.066, .046, 1.545, 1), (.070, .050, 1.580, 1)], 9, (0, .150)); q.p[:, 1] -= (q.p[:, 2] - 1.45) * .15; q = mat(q, bands('gb'), 50); u.add('head', [q, steel_(ball((0, .150, 1.450), (.046, .032, .018), 'gold', 9, 5), GO)], 'Head')
    u.add('head', at(scr(.125, a=.2), (0, -.165, 1.800), (12, 0, 0)), 'Head'); u.add('head', glow(at(ball((0, 0, 0), (.026, .012, .026), TQ, 9, 6), (0, -.182, 1.872)), TQ, .15), 'Head')
    # a beetle's two feelers, each with a fan of five at its end
    w = [pipe([(.040, -.150, 1.780), (.078, -.176, 1.862), (.140, -.160, 1.928), (.205, -.120, 1.948)], [.013, .012, .011, .013], 5, 6, 'gold')]; steel_(w[0], GO)
    for a in (4, 30, 56, 82, 108): q = leafp(.135, .046, .014, TQ, None, tip=BK, wide=.70, soft=1); dye(q, '#ffc93a', ss(.030, .018, q.p[:, 2])); w.append(at(q, (.205, -.118, 1.948), (0, a, 0)))
    u.add('head', fuse(w), 'Head', True)
