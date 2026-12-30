"""Tier 9, level 45, of the Rimelord: clear blue ice in silver filigree. Ice grows from the shoulders and like wings out of the back; a crown of icicles."""
from forge import *
SI, IC, IH, DB, PK = ('#5a66c0', '#a9b8f0', '#eaf2ff', '#ffffff'), '#6fd0ff', '#f2fdff', '#3454b8', '#ffa8e4'
def ic(s, seed=0, a=.62, z=None, k=None):
    o = s.c.copy(), s.a.copy(); ice_(s, IC, a, seed, '#3c78ea', IH, z)
    if k is not None: s.c = mix(o[0], s.c, k); s.a = np.where(k > .5, s.a, o[1])
    return s
def ict(seed=0): return lambda s, k: ic(s, seed, .70, None, k)
def spk(L, r, n=6, seed=0, tip=.55, a=.5): g = crystal(L, r, min(n, 5), IC, tip, seed); g.a[:] = a; t = np.clip(g.p[:, 2] / L, 0, 1); dye(g, '#4a86f2', ss(.45, 0, t) * .55); dye(g, '#ffffff', ss(.55, 1, t) * .7); return g
def grow(p, d, L, r, seed=0, n=6): return at(spk(L, r, n, seed), p, aim(d))
def fil(P, w=.010, h=.005): return steel_(line(P, w, 0, 'silver', 1.0, (1, 1), h), SI)
def flake(r, th=.014, n=6):
    """a flower of frost"""
    o = []; X = lambda a, d, q=0.0: V(math.sin(a) * d + math.cos(a) * q, math.cos(a) * d - math.sin(a) * q)
    for i in range(n):
        a = i / n * TAU; o.append(roof(X(a, 0), X(a, r), r * .13, th)); o += [roof(X(a, r * q), X(a, r * (q + l * .75), s * r * l), r * .10, th * .8) for q, l in ((.40, .34), (.66, .24)) for s in (1, -1)]
    s = fuse(o); s.a[:] = .35; return s
def legs(u):
    t = trousers(u, DB, 640, 5, .005); cloth_(t, '#3f62c8', 5, .5, 7); u.add('legs', t); s = thigh(u, 48, 150, .600, .775, .022, 9, dip=.045, ridge=.012); u.add('legs', mat(s, {0: ict(3), 1: SI}, 24), None, True); u.add('legs', mat(knee(u, .062, .040, n=8), {0: SI, 1: SI}, 30), KW, True); K = u.J['LeftLeg']; u.add('legs', [grow((K[0] + x, K[1] - .098 + .006 * u.f, .520 + z), (x * 6, -1, zz), l, r, i) for i, (x, z, zz, l, r) in enumerate(((0, .0, 1.1, .105, .026), (.022, -.012, .5, .070, .018), (-.022, -.014, .5, .065, .017)))], KW, True)
def feet(u):
    b = boot(u, 300, 1.0, 'steel', .15, sole=DB, ang=30); b = faced(b) if 0 else b; ic(b, 5, .72); dye(b, DB, ss(.022, .014, b.p[:, 2])); u.add('feet', b, None, True); tc = plate(path(sym([(0, -.090, 1), (.030, -.05), (.055, .02), (.020, .05), (0, .075, 1)]), 4), .014, .012, .3, grid=.05); u.add('feet', onto(steel_(tc, SI), (.106, -.115, .030), (.072, .118, .064), V(0, -.62, .75), .010, up=(0, .8, .5)), 'LeftToeBase', True)
    u.add('feet', mat(shaft(u, .10, .360, .020, .008, 10, rim=.018), {0: ict(8), 1: SI}, 24), 'LeftLeg', True)
    for i, (a, l) in enumerate(((0, .20), (55, .15), (110, .18), (170, .13), (230, .13), (300, .15))): u.add('feet', u.wrap(at(spk(l, .034, 5, i), (0, 0, 0), (0, 0, 0), (1, .55, 1)), 'leg', .270, a, lambda x, z: .034 + np.maximum(0, z) * .28), 'LeftLeg', True)
    u.add('feet', u.wrap(fil([(0, -.12), (.012, -.06), (-.012, 0), (0, .06)], .014, .008), 'leg', .235, 0, .034), 'LeftLeg', True)
def hands(u):
    u.add('hands', glove(u, 400, .0065, DB), 'LeftHand', True); q = handback(u); u.add('hands', [ic(q[0], 2, .6), steel_(q[1], SI)], 'LeftHand', True); h = B.BIG * (.94 if u.f else 1); O = u.J['LeftHand']; [u.add('hands', grow(O + V(.095, y, .014) * h, (.8, 0, .6), .055, .013, i, 5), 'LeftHand', True) for i, y in enumerate((-.030, 0, .030))]
    u.add('hands', mat(cuff(u, .668, .575, .020, .018, 10, rim=.016), {0: ict(4), 1: SI}, 24), 'LeftForeArm', True); [u.add('hands', u.wrap(at(spk(l, .028, 5, i), (0, 0, 0), (0, 0, 0), (1, .55, 1)), 'arm', .600, a, lambda x, z: .036 + np.maximum(0, z) * .30), 'LeftForeArm', True) for i, (a, l) in enumerate(((90, .155), (45, .10), (135, .115), (180, .075)))]
def chest(u):
    t = trunk(u, DB, .620, 1000, .90, .020, 4, .003); cloth_(t, '#3f62c8', 2, .5, 9); u.add('chest', t); e = u.tube('arm', [(.500, .012, 1), (.496, .028, 1), (.480, .033, 0), (.462, .033, 0), (.446, .028, 1), (.442, .012, 1)], 9); u.add('chest', mat(e, {0: ict(7), 1: SI}, 24), {'LeftArm': .5, 'LeftForeArm': .5}, True)
    c = cuirass(u, .036, 1.450, 1.335, 1.075, .018, 18, .018, .008, vee=.03, back=.012); u.add('chest', mat(c, {0: ict(1), 1: SI}, 16), 'Spine2'); [u.add('chest', mat(l, {0: SI, 1: SI}, 24), 'Spine') for l, z in lames(u, 1.040, 1.090, 1, .032, seg=20)]
    [u.add('chest', u.wrap(fil(P, .013, .006), 'torso', 1.330, 0, .050 + .006), 'Spine2') for P in (((.0, -.10), (.045, -.05), (.085, .01), (.070, .06), (.042, .045), (.052, .022)), ((0, -.10), (-.045, -.05), (-.085, .01), (-.070, .06), (-.042, .045), (-.052, .022)))]; u.add('chest', u.wrap(at(cut(.034, PK, 8, .2, (1, .6, 1.4)), (0, 0, 0)), 'torso', 1.335, 0, .064), 'Spine2'); u.add('chest', u.wrap(gemstone(0, 0, .022, PK, 0, SI, .2), 'torso', 1.335, 0, .056), 'Spine2') if 0 else None
    u.add('chest', mat(belt(u, 1.022, .046, .040, 20), {0: SI}), 'Hips'); u.add('chest', u.wrap([flake(.052, .014), at(cut(.018, PK, 7, .2), (0, -.012, 0))], 'torso', 1.022, 0, .058), 'Hips')
    sk = skirt(u, .700, 1.02, .032, .075, 30, .008, 11, lambda a: .035 * abs(math.sin(math.radians(a * 5.5))), (0, 0), 0, 1, 2); s = mat(sk, {0: '#d6e6ff', 9: '#6a86d8'}, 50); dye(s, '#8fb4f8', ss(1.0, .75, s.p[:, 2]) * .5); u.add('chest', s, u.skirtw)
    for i, (a, w, l) in enumerate(((0, .11, .30), (42, .11, .25), (84, .11, .27), (126, .105, .24), (234, .105, .24), (276, .11, .27), (318, .11, .25))): p = plate(path(sym([(0, -l, 1), (w * .34, -l * .74), (w * .5, -l * .40, 1), (w * .36, 0, 1)]), 2), .034, w * .46, .15, grid=0, ang=10); ic(p, i, .62, (-l, 0)); q = fuse([p, steel_(crisp(turn([(.020, -.01), (.024, .0), (.020, .012), (.004, .016)], 7, 'steel'), 40), SI)]); u.add('chest', hang_plate(u, p, a, 1.0, .052, .30), u.skirtw)
    cp = Cape((.165, .220, .260, .295, .325), lambda X: .330 + .07 * np.abs(np.sin(np.asarray(X) * 7.0)) + .05 * np.abs(np.asarray(X)), fold=.014, nf=3, lift=.010); s = mat(cp.make(17, 9, .05, .055, .010, (0, 1, 2)), {0: '#a9c8ff', 1: '#ffffff', 2: DB}, 60); dye(s, '#5f86ee', ss(.75, 1.35, s.p[:, 2]) * (s.w == 0) * .85); dye(s, '#eef6ff', ss(.75, .40, s.p[:, 2]) * (s.w == 0) * .6); s.a = np.where(s.w == 1, .75, 1.0); u.add('chest', s, u.capew); u.add('chest', cp.put(flake(.125, .014), 0, .50, .014), u.capew); [u.add('chest', cp.put(flake(r, .010), X, v, .012), u.capew) for X, v, r in ((-.55, .70, .045), (.52, .62, .055), (.30, .84, .040))]
    # wings of ice from between his shoulders
    for i, (a, L_, r, z) in enumerate(((64, .40, .040, 1.340), (42, .46, .044, 1.365), (86, .32, .036, 1.310), (108, .24, .030, 1.280))): t = math.radians(a); [u.add('chest', (lambda q: q if sg > 0 else mirror(q))(grow((.045, .180 + .004 * i, z), (math.sin(t), .42, math.cos(t)), L_, r, 20 + i, 5)), 'Spine2') for sg in (1, -1)]
    u.add('chest', u.wrap([steel_(plate(path(sym([(0, -.11, 1), (.050, -.03), (.075, .045), (.030, .06), (0, .085, 1)]), 4), .030, .018, .3, grid=.06), SI), at(cut(.026, PK, 8, .2, (1, .6, 1.3)), (0, -.020, .010))], 'torso', 1.335, 180, .080), 'Spine2')
    u.add('chest', mat(gorget(u, .054, .008, n=14), {0: ict(3), 1: SI}, 24), 'Spine2')
def shoulders(u):
    A, k = u.A, u.k; c0, rl = (.042, 0, -.008), 34; dr = lambda a, r: r * (.035 * math.exp(-((a - 90) / 50) ** 2)); pr = [(.152, -.026, 1), (.162, -.018, 1), (.157, .000, 1), (.150, .000, 0), (.128, .060, 0), (.078, .108, 0), (.002, .128, 0)]; s = pauldron(u, pr, c0, rl, n=9, drop=dr); u.add('shoulders', mat(s, {0: ict(2), 1: SI}, 16), PW(.38), st=True, twin=True)
    s = pauldron(u, [(.140, -.026, 1), (.150, -.018, 1), (.146, .000, 1), (.140, .000, 0), (.118, .060, 0)], (.062, 0, -.062), rl + 9, n=9, drop=dr); u.add('shoulders', mat(s, {0: ict(6), 1: SI}, 16), PW(.62), st=True, twin=True)
    for i, (x, y, a, b, l, r) in enumerate(((.070, -.040, 14, -12, .200, .036), (.100, .020, 32, 6, .300, .044), (.122, .070, 50, 28, .220, .038), (.130, -.030, 62, -14, .165, .032), (.060, .060, 6, 30, .150, .030))): u.add('shoulders', grow(A + V(x, y, .075 - .02 * (a > 40)) * k, (math.sin(math.radians(a)), math.sin(math.radians(b)), math.cos(math.radians(a))), l * k, r * k, 40 + i, 6), PW(.38), st=True, twin=True)
    for P, a, e in ((((-.06, .035), (-.02, -.02), (.03, -.03), (.055, .005), (.030, .025)), 88, 28), (((-.055, .025), (-.01, -.02), (.04, -.015), (.045, .02)), 172, 30), (((.055, .025), (.01, -.02), (-.04, -.015), (-.045, .02)), 8, 30)): u.add('shoulders', on_dome(u, fil(P, .013, .007), .152, .128, a, e, c0, rl, .004), PW(.38), st=True, twin=True)
def head(u):
    f = lambda d: (lambda a: 1.748 - .010 * math.cos(math.radians(a)) + d); b = ring_([(.120, .140, f(-.018), 1), (.129, .149, f(-.016), 1), (.131, .151, f(-.004), 1), (.128, .148, f(.014), 1), (.119, .139, f(.016), 1)], 22, (0, .010)); u.add('head', mat(b, {1: SI}), 'Head')
    for i in range(11):
        a = i / 11 * 360; m = (.5 + .5 * math.cos(math.radians(a * 1))); l = (.125 + .11 * m ** 2 + (.05 if i % 2 == 0 else -.02) + .05 * math.exp(-((a - 180) / 30) ** 2)); q = math.radians(a); p = V(math.sin(q) * .124, .010 - math.cos(q) * .144, 1.752); u.add('head', at(spk(l, .023 + .006 * m, 5, 60 + i), p, aim((math.sin(q) * .22, -math.cos(q) * .22, 1)), (1, .75, 1)), 'Head')
    u.add('head', at(cut(.024, PK, 8, .15, (1, .6, 1.5)), (0, -.152, 1.750)), 'Head'); [u.add('head', rod([(x * .020, -.158, 1.735), (x * .055, -.150, 1.722), (x * .088, -.122, 1.742), (x * .070, -.140, 1.760)], .006, SI, n=5, seg=8), 'Head') for x in (1, -1)]
    [u.add('head', at(spk(l, r, 5, 80 + i), (x * .126, y, 1.742), aim((x * .10, .02, -1))), 'Head') for x in (1, -1) for i, (y, l, r) in enumerate(((.010, .110, .015), (.045, .070, .012)))]
