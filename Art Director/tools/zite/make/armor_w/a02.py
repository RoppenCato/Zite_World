"""Tier 2, level 10, of the Moonwarden: silvered steel, violet petals, crescent moons. A cape cut like petals, moons on the shoulders and on the brow."""
from forge import *
VI, LI, DV, CR = '#7a4be0', '#c9a4ff', '#4b36a8', '#fff3c4'
SV = ('#4d56b4', '#97a8e8', '#d8e2ff', '#ffffff')
SL = ('#7a6cc8', '#c3b4f4', '#efe6ff', '#ffffff')
def pet(L, W, th=.014, c=VI, t=LI, **k): return leafp(L, W, th, c, None, tip=t, **k)
def mo(r, w, th, op=.55, a0=-math.pi / 2, **k): return moon(r, w, th, op, a0, face='#8f9ee8', **k)
def st4(r, th=.018, a=.15): return star(4, r * .32, r, th, col=CR, a=a)
def legs(u):
    t = trousers(u, DV, 640, 5, .005); cloth_(t, DV, 5, .4, 7); u.add('legs', t); u.add('legs', mat(thigh(u, 48, 150, .605, .775, .022, 9, dip=.04), {0: SV, 1: SL}), None, True)
    u.add('legs', mat(knee(u, .062, .050), {0: SV, 1: SL}), KW, True); K = u.J['LeftLeg']; u.add('legs', at(mo(.052, .022, .016, .62), (K[0], K[1] - .126 + .006 * u.f, .522)), KW, True)
def feet(u):
    b = boot(u, 330, 1.02, 'steel', .15, sole=DV, ang=44); s = b.p[:, 2] < .02; steel_(b, SV); dye(b, DV, s.astype(float)); u.add('feet', b, None, True); u.add('feet', mat(shaft(u, .10, .375, .020, .006, 14, rim=.02), {0: SV, 1: SL}), 'LeftLeg', True)
    u.add('feet', [u.wrap(pet(.125, .082, curl=-.10), 'leg', .318, a, lambda x, z: .032 + np.maximum(0, z) * .34) for a in (0, 60, 120, 180, 240, 300)], 'LeftLeg', True)
    g = plate(path(sym([(0, -.10, 1), (.040, -.05), (.046, .02), (.0, .09, 1)]), 4), .014, .014, .3, grid=.05); u.add('feet', u.wrap(steel_(g, SL), 'leg', .225, 0, .034), 'LeftLeg', True)
def hands(u):
    u.add('hands', glove(u, 400, .0065, DV), 'LeftHand', True); u.add('hands', [steel_(q, SV) for q in handback(u)], 'LeftHand', True); u.add('hands', mat(cuff(u, .668, .580, .020, .018, 12), {0: SV, 1: SL}), 'LeftForeArm', True); u.add('hands', [u.wrap(pet(.095, .066), 'arm', .600, a, lambda x, z: .040 + np.maximum(0, z) * .42) for a in (18, 90, 162, 234, 306)], 'LeftForeArm', True)
def chest(u):
    t = trunk(u, DV, .620, 1000, .90, .020, 4, .003); cloth_(t, DV, 2, .45, 9); u.add('chest', t); e = u.tube('arm', [(.500, .012, 1), (.496, .030, 1), (.480, .034, 0), (.462, .034, 0), (.446, .030, 1), (.442, .012, 1)], 11); u.add('chest', mat(e, {0: SV, 1: SL}), {'LeftArm': .5, 'LeftForeArm': .5}, True)
    c = cuirass(u, .036, 1.450, 1.335, 1.095, .012, 28, .018, .008, vee=.020); u.add('chest', mat(c, {0: SV, 1: SL}), 'Spine2')
    for i, (l, z) in enumerate(lames(u, 1.045, 1.105, 1, .032)): u.add('chest', mat(l, {0: SV, 1: SL}), 'Spine')
    u.add('chest', u.wrap(mo(.078, .032, .020, .60), 'torso', 1.335, 0, .058), 'Spine2'); u.add('chest', u.wrap(st4(.034), 'torso', 1.350, 0, .058), 'Spine2')
    u.add('chest', mat(belt(u, 1.022, .046, .040, 22), {0: SL}), 'Hips'); u.add('chest', u.wrap(gemstone(0, 0, .030, '#d9b8ff', 0, SV, .22), 'torso', 1.022, 0, .052), 'Hips')
    for z, w, l, off, c, tp, n, a0 in ((1.000, .165, .330, .036, DV, '#8f66ea', 8, 22.5), (1.010, .150, .250, .054, VI, LI, 8, 0)): [u.add('chest', hang_plate(u, at(pet(l * (1 + .05 * math.sin(i * 2.1)), w, .016, c, tp, wide=.55), (0, 0, 0), (0, 180, 0)), a0 + i * 45, z, off, .28), u.skirtw) for i in range(n)]
    u.add('chest', mat(gorget(u, .050, .006), {0: SV, 1: SL}), 'Spine2')
    z1 = lambda X: .360 + .135 * np.abs(np.sin((np.asarray(X) * 1.5 + .5) * math.pi)) ** .0 * 0 + .15 * (1 - np.abs(np.cos((np.asarray(X) * 1.5) * math.pi)) ** .55); cp = Cape((.165, .225, .270, .300, .325), z1, fold=.014, nf=3, seed=0, lift=.010); s = cp.make(19, 10, .045, .05); s = mat(s, {0: VI, 1: '#e2d4ff', 2: '#3c2a8c'}, 60); ramp_ = ss(.95, .45, s.p[:, 2]) * (s.w == 0); dye(s, '#4d2fb8', ramp_ * .75); u.add('chest', s, u.capew)
    u.add('chest', cp.put(mo(.125, .054, .018, .55, -2.3), 0, .40, .014), u.capew); u.add('chest', cp.put(st4(.050, .016, .1), .10, .36, .014), u.capew); u.add('chest', cp.put(st4(.028, .014, .1), -.62, .62, .012), u.capew); u.add('chest', cp.put(st4(.034, .014, .1), .60, .70, .012), u.capew)
    for x in (1, -1): u.add('chest', at(mo(.034, .015, .014, .6), (x * .085, -.075 + .012 * u.f, 1.462), (-30, 0, x * 20)), 'Spine2')
def shoulders(u):
    c0, rl = (.040, 0, -.008), 34; pr = [(.146, -.022, 1), (.156, -.016, 1), (.152, .000, 1), (.146, .000, 0), (.138, .042, 0), (.106, .088, 0), (.056, .114, 0), (.002, .122, 0)]; dr = lambda a, r: .040 * r * math.exp(-((a - 90) / 50) ** 2); u.add('shoulders', mat(pauldron(u, pr, c0, rl, drop=dr), {0: SV, 1: SL}, 44), PW(.38), st=True, twin=True)
    M = tiltM(rl)
    for n, L_, W_, el, r, h, c, tp, d in ((6, .165, .105, 150, .128, -.004, VI, LI, .55), (5, .185, .105, 158, .108, -.040, DV, '#8f66ea', .72)):
        for i in range(n): a = math.radians(-15 + 210 * i / (n - 1)); o = V(math.sin(a), -math.cos(a), 0); u.add('shoulders', seat_(pet(L_, W_, .014, c, tp, wide=.5), u.A + (V(*c0) + M @ (o * r + V(0, 0, h))) * u.k, M @ (o * math.sin(math.radians(el - 90)) * 0 + o * math.cos(math.radians(180 - el)) + V(0, 0, math.sin(math.radians(180 - el)))), M @ (o * math.sin(math.radians(180 - el)) - V(0, 0, math.cos(math.radians(180 - el)))), 0, u.k), PW(d), st=True, twin=True)
    m = at(mo(.128, .054, .026, .50, -math.pi / 2 - .50), u.A + V(.112, .010, .108) * u.k, (0, 0, 0), u.k); u.add('shoulders', m, PW(.38), st=True, twin=True); u.add('shoulders', at(st4(.034, .02, .1), u.A + V(.128, .010, .135) * u.k), PW(.38), st=True, twin=True)
def head(u):
    f = lambda d: (lambda a: 1.752 - .012 * math.cos(math.radians(a)) + d); b = ring_([(.121, .141, f(-.014), 1), (.128, .149, f(-.013), 1), (.129, .150, f(-.006), 0), (.127, .148, f(.010), 0), (.124, .144, f(.012), 1), (.117, .137, f(.012), 1)], 22, (0, .010)); u.add('head', mat(b, {0: SV, 1: SL}), 'Head')
    u.add('head', at(mo(.128, .056, .024, .50), (0, -.150, 1.868), (8, 0, 0)), 'Head'); u.add('head', at(gemstone(0, 0, .022, '#d9b8ff', 0, SV, .2), (0, -.158, 1.752)), 'Head'); u.add('head', at(st4(.038, .02, .08), (0, -.150, 1.892)), 'Head')
    for x in (1, -1):
        for a, l, y in ((20, .15, -.030), (55, .15, .010), (92, .12, .045)): u.add('head', at(pet(l, .066, .014), (x * .126, y, 1.752), R(0, 0, x * 80) @ R(-a, 0, 0)), 'Head')
        u.add('head', at(cut(.016, '#d9b8ff', 7, .2), (x * .134, .008, 1.750)), 'Head')
    u.add('head', at(st4(.030, .018, .1), (0, .158, 1.762)), 'Head'); u.add('head', at(shard(.06, .012, 5, LI, 2, .25), (0, .158, 1.712)), 'Head')
