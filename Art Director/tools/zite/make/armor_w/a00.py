"""Tier 0, level 1, of the Wayfarer: rough linen and leather, one iron pauldron, his blanket on his back with the tin cup on it."""
from forge import *
LI, TR, LE, DL, PATCH = '#f0dfba', '#a9834f', '#b56a35', '#74423a', '#4f8fc4'
IRON = ('#3f4580', '#7c88b8', '#b8c4e4', '#eef3ff')
def lea(s, k): dye(s, LE, k); streaks(s, '#d58d4c', 3, 2, 9, .4, .12, .5 * k); streaks(s, DL, 8, 2, 8, .36, .12, .5 * k)
def lin(s, seed=0): return cloth_(s, LI, seed, .35, 8)
def set_(u):
    # legs: loose linen, a patch on one knee
    t = trousers(u, TR, 760, 3, .008, fat=.003); cloth_(t, TR, 3, .5, 7); u.add('legs', t); p = mat(tag_(plate(path([(-.045, -.05, 1), (.05, -.045, 1), (.045, .05, 1), (-.05, .045, 1)], 2), .008, .004, .5, grid=.05), 0), PATCH); u.add('legs', u.wrap(p, 'leg', .535, 12, .031)); p = [mat(tag_(box((.022, .006, .006), .002), 0), LI) for _ in range(4)]; u.add('legs', [u.wrap(at(q, (x, 0, z), (0, a, 0)), 'leg', .535, 12, .038) for q, (x, z, a) in zip(p, ((-.046, 0, 0), (.046, .01, 0), (0, .046, 90), (.01, -.046, 90)))])
    tw = u.tube('leg', [(.40, .010, 0), (.402, .031, 0), (.425, .033, 0), (.427, .010, 0)], 12); u.add('legs', mat(tw, LI), twin=True)
    # boots: soft leather, linen wound round the shin
    u.add('feet', mat(boot(u, 330, 1.0, LE, .15, sole=DL), lea) if 0 else boot(u, 330, 1.0, LE, .15, sole=DL), None, True)
    s = shaft(u, .10, .385, .020, .010, 14, cuff=.055); u.add('feet', mat(s, {0: lea, 1: '#8a4d33'}), None, True)
    for i, z in enumerate((.165, .215, .262)): w = u.tube('leg', [((lambda a, z=z: z - .020 + .010 * math.sin(math.radians(a + i * 40))), .022), ((lambda a, z=z: z - .016 + .010 * math.sin(math.radians(a + i * 40))), .034), ((lambda a, z=z: z + .016 + .010 * math.sin(math.radians(a + i * 40))), .034), ((lambda a, z=z: z + .020 + .010 * math.sin(math.radians(a + i * 40))), .022)], 12); u.add('feet', lin(crisp(w, 50), i), None, True)
    # gloves
    u.add('hands', glove(u, 400, .0065, LE), 'LeftHand', True); c = cuff(u, .668, .575, .020, .014, 12, rim=.02); u.add('hands', mat(c, {0: lea, 1: DL}), 'LeftForeArm', True); w = u.tube('arm', [(.655, .020), (.652, .032), (.628, .033), (.625, .021)], 11); u.add('hands', lin(crisp(w, 50), 4), 'LeftForeArm', True)
    # tunic, leather jerkin laced in front, belt, blanket roll
    t = trunk(u, LI, .395, 900, .90, .020, 2, .005); lin(t, 1); dye(t, tone(C(LI), .8, 1.2, -6), ss(.372, .380, np.abs(t.p[:, 0])) * .8); u.add('chest', t)
    sl = u.tube('arm', [(.405, .012), (.408, .022), (.380, .026), (.372, .012)], 11); u.add('chest', lin(crisp(sl, 50), 5), None, True)
    sk = skirt(u, .715, 1.02, .032, .070, 34, .012, 7, lambda a: .035 * max(0, math.cos(math.radians(a))) * -1 + .02 * math.sin(math.radians(a * 3)), (0, 1), .022, 2, 7); sk = mat(sk, {0: LI, 1: '#d8b67c', 9: '#ebdab5'}, 50); y = sk.p[:, 1].copy(); sk.p[:, 1] += .026 * ss(.01, .08, y) * ss(1.02, .965, sk.p[:, 2]); k = ss(.0, .07, y) * ss(.74, .82, sk.p[:, 2]) * ss(1.005, .955, sk.p[:, 2]); u.add('chest', sk, u.own(sk, np.where(sk.p[:, 0] < 0, -1, 1)) * k + u.skirtw(sk.p) * (1 - k))      # behind it goes with the seat, so that the trousers stay under it when he sits; its top stays with the belt
    j = cuirass(u, .031, 1.450, 1.335, 1.045, 0, 24, .016, .006, waist=.004, rows=(.20, .36, .48, .57, .65, .73, .82)); u.add('chest', mat(j, {0: lea, 1: DL}, 50))
    for i, z in enumerate((1.12, 1.19, 1.26, 1.33)): [u.add('chest', mat(u.wrap(box((.075, .010, .012), .004), 'torso', z, 0, .036 if u.f else .040, spin=q), LI)) for q in (24, -24)]
    u.add('chest', mat(belt(u, 1.022, .050, .040, 20), DL), 'Hips'); bk = tag_(plate(path([(-.034, -.034, 1), (.034, -.034, 1), (.034, .034, 1), (-.034, .034, 1)], 2), .014, .007, .4, [path([(-.016, -.016, 1), (.016, -.016, 1), (.016, .016, 1), (-.016, .016, 1)], 2)], 0), 0); u.add('chest', mat(u.wrap(bk, 'torso', 1.022, 8, .054), IRON), 'Hips')
    po = [mat(tag_(box((.085, .045, .085), .016), 0), lea), mat(tag_(box((.095, .055, .045), .014, at_=(0, -.002, .030)), 0), DL), ball((0, -.032, .012), (.010, .007, .010), 'brass', 7, 5)]; u.add('chest', u.seat(po, 'torso', 1.045, -66, .078), 'Hips')
    # the blanket: a roll across the small of his back, two straps, a tin cup
    z, y = 1.165, .205 - .015 * u.f; T = np.linspace(-1, 1, 11); L = .235; A = np.arange(11) / 11 * TAU; P = [np.stack([A * 0 + x * L, y - .020 * x * x + np.cos(A) * r, z + .010 * math.sin(x * 3) + np.sin(A) * r], 1) for x, r in zip(T, (.066, .072, .071, .066, .072, .073, .072, .066, .071, .072, .066))]; tg = np.repeat(np.array([1, 0, 0, 2, 0, 0, 2, 0, 0, 1], float)[:, None], 11, 1); b = net(np.array(P), tg, True); ro = mat(b, {0: '#3f8f9e', 1: '#f0c860', 2: '#f0c860'}, 60)
    ends = []
    for sg in (1, -1): q = turn([(.066, 0), (.050, .004), (.046, -.004), (.030, .003), (.026, -.004), (.002, .002)], 11, '#f3e2b8'); dye(q, '#3f8f9e', (np.abs(np.hypot(q.p[:, 0], q.p[:, 1]) - .040) < .008).astype(float)); q = at(q, (sg * L, y - .020, z + .010 * math.sin(sg * 3)), (0, 90 * sg, 0)); ends.append(q)
    u.add('chest', [ro, *ends], 'Spine1')
    for x in (.115, -.115): u.add('chest', mat(rod([(x, y - .055, z + .075), (x, y + .030, z + .076), (x, y + .078, z), (x, y + .030, z - .076), (x, y - .055, z - .07)], .013, col=DL, n=5, seg=9, flat=.6), DL), 'Spine1'); u.add('chest', mat(u.wrap(box((.034, .012, .26), .005, cuts=(1, 1, 4)), 'torso', 1.33, 180 - np.sign(x) * 34, .040, spin=np.sign(x) * -8), DL), 'Spine2')
    cu = turned([(.026, 0), (.034, .006), (.033, .058), (.038, .064), (.030, .064), (.028, .010)], IRON, 9); u.add('chest', [at(cu, (-.150, y + .060, z - .155), (12, 10, 0)), rod([(-.150, y + .066, z - .09), (-.146, y + .072, z - .060), (-.140, y + .066, z - .02)], .006, col='rope', n=4, seg=4)], 'Spine1')
    # one iron shoulder; the other has a leather pad
    pr = [(.150, -.028, 1), (.158, -.020, 1), (.152, -.004, 1), (.148, -.004, 0), (.140, .040, 0), (.106, .086, 0), (.055, .112, 0), (.002, .120, 0)]; dr = lambda a, r: .030 * r * math.exp(-((a - 90) / 60) ** 2)
    for lame, (c, d, k, r_) in enumerate((((.040, 0, -.010), .38, 1.0, 34), ((.060, 0, -.058), .66, .90, 24))):
        pd = pauldron(u, pr, c, r_, k=k, drop=dr); u.add('shoulders', mat(pd, {0: IRON, 1: ('#5a6298', '#a9b6dc', '#dfe7fb', '#ffffff')}, 44), PW(d), st=True); pad = pauldron(u, pr, c, r_, k=k * .93, drop=dr, n=14) if lame == 0 else None
        if pad is not None: s = mat(pad, {0: lea, 1: DL}, 50); W = u.W(s, PW(d)); t = mirror(copy(s)); t.w[:] = 0; t.p = u.rest(t.p, W[u.swap]); t.n = None; t.normals(); u.L['shoulders'].append((crisp(t, 50) if 0 else t, W[u.swap]))
    for a in (30, 90, 150): u.add('shoulders', mat(tag_(on_dome(u, ball((0, 0, 0), (.013, .008, .013), 'steel', 6, 4), .150, .120, a, 4, (.040, 0, -.010), 34, .002, stiff=True), 0), ('#5a6298', '#a9b6dc', '#ffffff', '#ffffff')), PW(.38), st=True)
    st = [on_dome(u, rod([(-.03, -.004, .0), (.03, -.004, 0)], .007, col=LI, n=4, seg=2), .150 * .93, .120 * .93, a, 34, (.040, 0, -.010), 34, .002, k=1.0, spin=60) for a in (40, 80, 120, 160)]
    s = fuse(st); W = u.W(s, PW(.38)); t = mirror(s); t.w[:] = 0; t.p = u.rest(t.p, W[u.swap]); u.L['shoulders'].append((t, W[u.swap]))
    # a hood of linen, its tip fallen back, a leather brow band
    op = lambda *q: q; rows = [(1.500, .124, .126, .032, 64), (1.560, .104, .112, .022, 58), (1.620, .108, .118, .014, 54), (1.690, .120, .130, .012, 50), (1.755, .121, .134, .012, 44), (1.805, .104, .120, .014, 34), (1.845, .072, .086, .020, 20), (1.868, .034, .044, .026, 4), (1.874, .003, .004, .030, 0)]
    tg = np.zeros((8, 18)); tg[:, 0] = tg[:, -1] = 1; h = helm(rows, 18, .012, tg, 2); q = h.p; t = ss(.0, .10, q[:, 1]) * ss(1.66, 1.84, q[:, 2]); h.p = q + t[:, None] * V(0, .105, -.030) + (ss(.10, .15, q[:, 1]) * np.exp(-((q[:, 2] - 1.79) / .05) ** 2))[:, None] * V(0, .05, -.02); wobble(h, .006, 9, 3); h.n = None
    HD = '#c98f4c'; h = mat(h, {0: HD, 1: '#e8c888', 2: '#a06a48'}, 60); streaks(h, '#e8b670', 4, 2, 8, .4, .14, .5 * (1 - (h.w == 2))); u.add('head', h, 'Head'); n = ball((0, -.106, 1.522), (.020, .013, .020), 'brass', 8, 5); u.add('head', mat(n, IRON), 'Head')
    cw = ring_([(.100, .106, 1.478, 0), (.128, .134, 1.470, 0), (.140, .144, 1.488, 0), (.134, .138, 1.512, 0), (.118, .122, 1.530, 0), (.100, .108, 1.534, 0)], 20, (0, .026)); wobble(cw, .010, 12, 5); a = np.arctan2(cw.p[:, 0], -cw.p[:, 1]); cw.p[:, 2] -= .020 * np.cos(a) * 0 + .010 * np.sin(a * 3 + 1); cw.n = None; cw = mat(cw, HD, 60); streaks(cw, '#e8b670', 4, 2, 12, .4, .14, .5); u.add('head', cw, 'Head')
