"""Tier 3, of the Old Bark: slabs of red bark with cream sawn edges, laced in rows with moss-green cord; broad square boards on the shoulders, a turned wooden pot with pegs for a helm, a slice of the old trunk with all its years on the back, shoes woven of bast."""
from cuts import *
RB, RD, RL, MO, MD, CR, GR, GD = '#c8432e', '#6e2140', '#ef7a45', '#97cf3e', '#4f8f3a', '#ffe7bd', '#7d4568', '#4a2748'
K3 = (RB, RD); K4 = ('#d9573a', '#7a2a44'); ALT = (K3, K4, ('#b53a34', '#5e1f42'))
def rings_(r=.15, n=14):
    """a slice of the trunk"""
    a = np.arange(n) / n * TAU; w = 1 + .05 * np.cos(a * 3 + 1) + .03 * np.cos(a * 5); R_ = [(1.0, 0, RD), (1.0, .020, RB), (.90, .030, RB), (.88, .026, CR), (.70, .030, '#f0b070'), (.68, .030, CR), (.50, .032, CR), (.48, .032, '#e89a5c'), (.30, .034, CR), (.28, .034, '#e89a5c'), (.12, .035, '#d9713f'), (.004, .036, '#d9713f')]
    G = np.array([np.stack([np.cos(a) * r * q * (w if q > .1 else 1), a * 0 - y, np.sin(a) * r * q * (w if q > .1 else 1)], 1) for q, y, _ in R_]); s = loft(G, 'stone', (False, False)); s = crisp(s, 40); q = np.hypot(s.p[:, 0], s.p[:, 2]) / r / np.interp(np.arctan2(s.p[:, 2], s.p[:, 0]) % TAU, np.append(a, TAU), np.append(w, w[0])); k = np.array([z[0] for z in R_][::-1]); L = np.array([lab(C(z[2])) for z in R_][::-1]); s.c = unlab(np.stack([np.interp(q, k, L[:, i]) for i in range(3)], 1)); m = np.abs(s.n[:, 1]) < .5; dye(s, RD, m * .5)
    if (s.n[:, 1] * (np.hypot(s.n[:, 0], s.n[:, 2]) < .4)).sum() > 0: s.f = s.f[:, ::-1]; s.n = -s.n
    return s
def head(u):
    c = bowl([(1.560, .118, .138, .014), (1.640, .122, .144, .013), (1.722, .127, .150, .012), (1.800, .131, .154, .012), (1.868, .134, .157, .012), (1.876, .126, .148, .012), (1.884, .060, .072, .012), (1.886, .004, .004, .012)], pw=2.2); hi = .505
    n = 14; g = reg(0, 360, hi, .80)      # staves above, slabs on the cheeks and the nape below
    E = np.linspace(0, 360, n + 1); u.add('head', ribs(c, E, np.linspace(hi - .02, .775, 3), 'a', .008, K3, 2, closed=False, pick=lambda i: ALT[i % 3]), 'Head'); u.add('head', hide(c, reg(0, 360, .775, 1), 14, 3, '#f0b070', 2), 'Head'); u.add('head', pipe_(c, ring(.782, 24), .012, CR, n=18, closed=True), 'Head')
    E = np.linspace(58, 302, 11); u.add('head', ribs(c, E, np.linspace(.0, hi, 3), 'a', .008, K3, 2, closed=False, pick=lambda i: ALT[(i + 1) % 3], back=RD), 'Head'); u.add('head', pipe_(c, np.concatenate([upright(58, hi, 0, 3), ring(0, 14, 58, 302)[1:], upright(302, 0, hi, 3)[1:]]), .010, CR, n=22), 'Head')
    u.add('head', [cord(c, ring(v, 24), .015, MO, .008, MD, 1.35) for v in (hi - .015, hi + .045)], 'Head')
    for a in np.arange(8) * 45 + 22.5: p, _, n_, *_ = c.fr(a, .69); u.add('head', crisp(pipe([p - n_ * .01, p + n_ * .026], [.0135, .0115], 6, 1, CR, ends=('flat', 'flat')), 40), 'Head')
    k = crisp(turn([(.030, 1.880), (.026, 1.892), (.046, 1.904), (.044, 1.920), (.0, 1.928)], 9, RL), 40); wood_(k, RL, 3); k.p[:, 1] += .012; u.add('head', k, 'Head'); u.add('head', put(c, mark(1.2), 0, .60, .012, lx=None), 'Head')
def shoulders(u):
    # three wide boards, one under the other, each hung from the one above by cords
    A, k = u.A, u.k
    for i, (c, roll, w, h, d) in enumerate((((.058, 0, .046), 24, .285, .170, .34), ((.122, 0, -.030), 60, .275, .130, .56), ((.146, 0, -.124), 84, .255, .125, .76))):
        M = R(0, 0, 90) @ R(-(90 - roll) * 1.0, 0, 0); b = board(w, h, ALT[i], CR, 20 + i, 6, .020, .007, .03, .10, back=RD); u.add('shoulders', at(b, A + V(*c) * k, M, k), PW(d), True, True)
        if i < 2: 
            for y in (-.085, 0, .085): p = A + V(*c) * k + M @ V(y, -.022, -h * .44) * k; u.add('shoulders', padlets(np.array([p]), np.array([M @ V(0, -1, 0)]), np.array([M @ V(0, .10, 1)]), .020, .078, .012, MO), PW((.34 + .56) / 2 if i == 0 else .66), True, True)
        if i == 0: u.add('shoulders', at(at(cord(FL, np.array([(-.125, .052), (0, .056), (.125, .052)]), .012, MO, .014, MD), (0, 0, 0)), A + V(*c) * k, M, k), PW(d), True, True); u.add('shoulders', at(at(mark(1.5), (.0, -.028, .0)), A + V(*c) * k, M, k), PW(d), True, True)
    s = dom(u, [(.125, -.075), (.130, -.030), (.108, .022), (.060, .045), (.004, .050)], (.030, 0, -.010), 30); u.add('shoulders', hide(s, reg(0, 360, 0, 1), 11, 4, GR, 3), PW(.38), True, True)
def chest(u):
    under(u, GR); sleeve(u, (GR, GD), (.345, .395, .450, .505), .012, .016, 9, 2)
    sh = bod(u, 'torso', lambda a, v: .030 + .008 * ss(1.15, 1.0, v)); u.add('chest', sheet(sh, reg(0, 360, .985, topline()), 18, 4, GD, out=-.006), u.coatw); fix = lambda a, v: u.stiffw(sh.P(a, v))
    for (n, v, h, a0) in ((8, 1.318, .170, 0), (9, 1.165, .165, 20)): boards(u, sh, n, v, h, .95, a0=a0, a1=a0 + 360, seed=int(v * 100), w=fix, out=.002, alt=ALT, edge=CR, nx=4, bev=.10); 
    u.add('chest', points(sh, 1.240, 0, 360, 16, MO, .062, .017, .020, 2), u.coatw); u.add('chest', points(sh, 1.080, 0, 360, 9, MO, .055, .015, .016, 2, True), u.coatw); u.add('chest', cord(sh, ring(1.092, 30), .013, MO, .018, MD, 1.4), u.coatw); u.add('chest', [cord(sh, np.array([(x, 1.392), (x * .96, 1.43), (x * .92, 1.462)]), .015, MO, .008, MD) for x in (26, -26, 154, 206)], 'Spine2')
    b = bod(u, 'torso', .046); u.add('chest', [cord(b, ring(z, 30), .019, MO, .006, MD, 1.35) for z in (1.004, 1.038)], 'Hips'); u.add('chest', put(b, fuse([at(crisp(turn([(.046, 0), (.046, .012), (.030, .020), (.0, .016)], 9, CR), 40), (0, 0, 0), (90, 0, 0)), at(poly(circle(.026, 8), RL, 0, .004), (0, -.018, 0))]), 0, 1.020, .024, stiff=True), 'Hips')
    for x, l in ((.016, .15), (-.02, .19)): p, e1, n_, e2, *_ = b.fr(6, 1.0); q = p + n_ * .035 + e1 * x; u.add('chest', cord(Sheet(lambda a, v, q=q, x=x: np.stack([q[0] + a + x * 2 * v, q[1] - .02 * v * 4, q[2] - v * 1.0], -1), lambda a, v: np.stack([a, a * 0 + 9, v * 0 + .9], -1), .003, .004), np.array([(0, 0), (0, l)]), .011, MO, 0, MD), u.stiffw(p - V(0, 0, .10)))
    s2 = skirt(u, .74, 1.02, .032, .050, 24, .006, 7, None, (0, 1), .02, 1, 2); u.add('chest', mat(s2, {0: GR, 1: MD, 9: GD}, 50), u.skirtw)
    L = [(a, at(board(.150 if i % 2 else .165, .290 if i % 2 else .250, ALT[i % 3], CR, 60 + i, 4, .018, .006, .06, .10, back=RD), (0, 0, -.145 if i % 2 else -.125))) for i, a in enumerate(np.arange(8) * 45)]; skirtboards(u, L, 1.0, .054, .22, 2, 3); u.add('chest', points(bod(u, 'torso', lambda a, v: .088), .955, 0, 360, 16, MO, .060, .015, .0, 6), u.skirtw)
    u.add('chest', put(sh, rings_(.165), 180, 1.255, .030, stiff=True), 'Spine2'); [u.add('chest', put(sh, at(roof((x * .115, z * .115), (x * .175, z * .175), .020, .012, MO), (0, -.026, 0)), 180, 1.255, .030, stiff=True), 'Spine2') for x in (.707, -.707) for z in (.707, -.707)]; u.add('chest', put(sh, mark(1.6), 14, 1.33, .022, lx=None), 'Spine2'); collar_(u, .048, (GR, GD), 14, .010, 1, .012, None, MO)
def hands(u):
    u.add('hands', glove(u, 380, .0065, GR), 'LeftHand', True); a = bod(u, 'arm', lambda t, x: .024 + .016 * np.clip((.67 - x) / .11, 0, 1)); u.add('hands', sheet(a, reg(0, 360, .675, .562), 10, 1, GD, out=-.006), 'LeftForeArm', True)
    boards(u, a, 6, .617, .125, .93, seed=30, w=lambda a, v: 'LeftForeArm', piece='hands', alt=ALT, edge=CR, nx=3, th=.010, ridge=.004, skip=()); q = u.L['hands'][2:]; [u.L['hands'].append((mirror(s), W[u.swap])) for s, W in q if s.p[:, 0].mean() > 0]; u.add('hands', [cord(a, ring(x, 20), .013, MO, .012, MD, 1.7) for x in (.640, .592)], 'LeftForeArm', True)
    u.add('hands', [handplate(u, board(.080, .075, K4, CR, 5, 3, .010, .004), .044, .036), handplate(u, at(mark(.9), (0, -.013, 0)), .044, .036)], 'LeftHand', True)
def legs(u):
    breeches(u, GR); k = bod(u, 'leg', lambda a, z: .022 + .026 * np.exp(-((z - .52) / .07) ** 2 - ((np.asarray(a) - 12) / 60) ** 2)); s = board(.135, .155, K4, CR, 8, 4, .014, .005, .05); u.add('legs', put(k, s, 10, .525, .004), KW, True); u.add('legs', [cord(k, np.stack([np.linspace(60, 330, 11), np.full(11, z)], 1), .010, MO, .002, MD) for z in (.560, .490)], KW, True)
def feet(u):
    u.add('feet', boot(u, 340, 1.06, '#f0c078', .15, sole=RD), None, True); s = shaftS(u, .392, .026, .012); u.add('feet', sheet(s, reg(0, 360, .10, .392), 12, 3, GD), 'LeftLeg', True)
    for i, a in enumerate((0, 72, 144, 216, 288)): w = .098 if i else .115; u.add('feet', put(s, board(w, .225, ALT[i % 3], CR, 50 + i, 3, .013, .005, .05), a, .275 + .01 * (i == 0), .002, cullit=False), 'LeftLeg', True)
    u.add('feet', [cord(s, ring(z, 20), .014, MO, .016, MD, 1.8) for z in (.215, .325)], 'LeftLeg', True)
    f = bod(u, 'leg', .02); [on_toe(u, at(cord(FL, np.array([(-.062, 0), (0, .006), (.062, 0)]), .013, '#d98a4a', 0, '#f7d59a', 1.4), (0, 0, z)), out=.004) for z in (-.055, -.022, .011, .044)]
