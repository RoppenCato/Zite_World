"""Tier 4, level 20, of the Dragonspine: dwarf steel, square and heavy, blue signs of our own alphabet, few and large (what is mirrored to the other side takes only signs that are the same in a mirror: 1 star, 3 leaf, 4 drop, 5 sun, 9 seed); copper edges; the mountains' own ridge down the back."""
from forge import *
FEW = 0.86      # round things and cloth with fewer faces: this tier has many small ones
ST, CO = ('#39427c', '#7084b8', '#b4c5ea', '#ffffff'), ('#8a3a48', '#dd7450', '#ffb088', '#fff0dc')
DS = ('#2c3168', '#4d5c96', '#8b9cd0', '#dfe8ff'); RED, ML = '#8c3b3a', '#39427e'
def P_(s, k=ST, ang=30): return mat(tag_(s, 0) if s.w is None else s, {None: k} if 0 else k, ang)
def quad(w, h, th=.03, bev=.014, top=1.0, c=.22, holes=()):
    """a square plate with its corners cut"""
    k = c * min(w, h); H = [(w / 2 * 1 - k, -h / 2, 1), (w / 2, -h / 2 + k, 1), (w / 2 * top, h / 2 - k, 1), (w / 2 * top - k, h / 2, 1)]; o = path(H + [(-x, z, q) for x, z, q in H[::-1]], 2); return plate(o, th, bev, .35, grid=.07)
def edged(s, k=ST, t=CO): steel_(s, k); m = s.rim if hasattr(s, 'rim') else 0; n = s.n.copy(); s.n[:, 1] = -np.abs(n[:, 1]); metal(s, t, m); s.n = n; return s
def ru(i, h, y, a=.06): return cull(rune2(i, h, 0, 0, y, '#66d0ff', .19, a))
def mail(s, k): dye(s, ML, k); q = s.p; dye(s, '#6f80c8', ss(.1, .6, np.sin(q[:, 2] * 210) * np.sin((q[:, 0] + q[:, 1]) * 170)) * .7 * k)
def legs(u):
    t = trousers(u, RED, 620, 5, .004); cloth_(t, '#6a3040', 5, .4, 7); u.add('legs', t); u.add('legs', u.wrap(edged(quad(.175, .165, .026, .016)), 'leg', .690, 38, .016), None, True); k = knee(u, .066, .052, n=8); u.add('legs', mat(k, {0: ST, 1: CO}, 20), KW, True); K = u.J['LeftLeg']; b = box((.100, .040, .080), .012, top=.8); u.add('legs', at(steel_(crisp(b, 30), CO), (K[0], K[1] - .108 + .006 * u.f, .522)), KW, True)
def feet(u):
    def sq(f): f.box((.106, -.130, .044), (.074, .112, .052), None, .022, .014)
    b = boot(u, 340, .8, 'steel', .15, more=sq, sole=RED, ang=36); m = ss(.024, .018, b.p[:, 2]); steel_(b, ST); dye(b, RED, m); u.add('feet', b, None, True); u.add('feet', mat(shaft(u, .10, .36, .022, .004, 12, rim=.02), {0: ML, 1: CO}), 'LeftLeg', True)
    u.add('feet', u.wrap(edged(quad(.145, .225, .026, .016, 1.12)), 'leg', .270, 0, .040), 'LeftLeg', True); u.add('feet', u.wrap(ru(4, .150, .055), 'leg', .272, 0, 0), 'LeftLeg', True); [u.add('feet', u.wrap(edged(quad(.120, .205, .022, .014, 1.1)), 'leg', .270, a, .034), 'LeftLeg', True) for a in (112, 180, 248)]
    t = edged(quad(.125, .085, .024, .014)); u.add('feet', at(t, (.107, -.180, .088), (-70, 0, 0)), 'LeftToeBase', True)
def hands(u):
    u.add('hands', glove(u, 400, .0065, RED), 'LeftHand', True); h = B.BIG * (.94 if u.f else 1); u.add('hands', [handplate(u, edged(quad(.106 * h, .105 * h, .022, .012)), .042, .037), handplate(u, ru(1, .078 * h, .012), .042, .037)], 'LeftHand', True); q = handback(u); u.add('hands', steel_(q[1], CO), 'LeftHand', True)
    u.add('hands', mat(cuff(u, .668, .575, .020, .014, 12, rim=.018), {0: ML, 1: CO}), 'LeftForeArm', True); [u.add('hands', u.wrap(at(mat(tass(.088, .100, .24, .92, .026, .013, .002, end=(.97, .72)), {0: ST, 1: CO}, 34), (0, 0, .05)), 'arm', .610, a, lambda x, z: .038 + z * .18), 'LeftForeArm', True) for a in (0, 90, 180, 270)]
def chest(u):
    t = trunk(u, ML, .620, 1000, .90, .020, 4, .0); mail(t, 1.0); u.add('chest', t); u.add('chest', u.wrap(edged(quad(.10, .085, .020, .012)), 'arm', .420, 100, .022), 'LeftArm', True)
    c = cuirass(u, .040, 1.450, 1.335, 1.090, .0, 26, .020, .008); u.add('chest', mat(c, {0: ST, 1: CO}), 'Spine2'); [u.add('chest', mat(l, {0: DS, 1: ST}), 'Spine') for l, z in lames(u, 1.040, 1.100, 1, .034, seg=20)]
    u.add('chest', u.wrap(edged(quad(.200, .165, .034, .018, 1.1)), 'torso', 1.330, 0, .052), 'Spine2'); u.add('chest', u.wrap(ru(8, .128, .020), 'torso', 1.328, 0, .052), 'Spine2')
    # the back: a great plate, the moon and the sun on it, the ridge of the mountains down its middle
    u.add('chest', u.wrap(edged(quad(.300, .300, .036, .020, 1.12)), 'torso', 1.290, 180, .054), 'Spine2'); [u.add('chest', u.wrap(ru(i, .160, .020), 'torso', 1.292, 180 + a, .054), 'Spine2') for i, a in ((0, -31), (5, 35))]
    for z, s, b_ in ((1.420, .070, 'Spine2'), (1.345, .088, 'Spine2'), (1.262, .082, 'Spine2'), (1.185, .070, 'Spine2'), (1.115, .056, 'Spine1')): f = box((.040, s, .070), .010, top=.55); f.p[:, 1] += (f.p[:, 2] > 0) * .012; u.add('chest', at(steel_(crisp(f, 25), CO), u.surf('torso', z, 180, .066) + V(0, s * .30, 0), (-14, 0, 0)), b_)
    u.add('chest', mat(belt(u, 1.022, .062, .042, 20, rim=0), {0: RED}), 'Hips'); u.add('chest', u.wrap(edged(quad(.120, .092, .028, .016)), 'torso', 1.022, 0, .056), 'Hips'); u.add('chest', u.wrap(ru(1, .070, .016), 'torso', 1.022, 0, .056), 'Hips')
    sk = skirt(u, .735, 1.02, .032, .062, 26, .004, 9, None, (0, 1), .022, 2, 3); u.add('chest', mat(sk, {0: mail, 1: CO, 9: '#2a2f62'}, 50), u.skirtw)
    for i, a in enumerate((0, 45, 90, 135, 225, 270, 315, 180)): w, l = (.125, .250) if a == 0 else (.165, .240) if a == 180 else (.150, .215); p = mat(tass(w, l, .22, .88, .026, .017, .003, end=(.97, .74)), {0: ST, 1: CO}, 34);  u.add('chest', hang_plate(u, [p], a, 1.005, .066 if a == 180 else .050, .27), lambda p, a=a: u.skirtw(np.column_stack([np.full(len(p), .3 * math.sin(math.radians(a))), p[:, 1:]])))      # a panel of steel stays one stiff piece, also between the two thighs
    g = gorget(u, .060, .010, n=16); u.add('chest', mat(g, {0: ST, 1: CO}), 'Spine2')
def shoulders(u):
    A = u.A; k = u.k
    def blk(w, d, h, b, top=.82): s = box((w, d, h), b, 'steel', (1, 1, 1), top=top); return crisp(s, 25)
    # three square plates one under the other, their edges copper: two boxes in one, the lower a little wider
    for i, (c, roll, w, d_, h, d) in enumerate((((.088, 0, .058), 17, .235, .255, .105, .38), ((.128, 0, -.018), 32, .205, .235, .080, .52), ((.150, 0, -.082), 44, .180, .210, .070, .70))):
        M = tiltM(roll); top = blk(w, d_, h, .026, .74); rimb = blk(w * 1.07, d_ * 1.06, .030, 0, .98); s = [steel_(top, ST), at(steel_(rimb, CO), (0, 0, -h * .5 + .006))]; u.add('shoulders', at(fuse(s), A + V(*c) * k, M, k), PW(d), st=True, twin=True)
        if i == 0:
            for n, p, a, yaw in ((1, (0, d_ * .465, -.002), .088, 180), (4, (0, -d_ * .465, -.002), .084, 0), (5, (w * .455, 0, -.002), .084, 90)): r = at(cull(rune(n, a, .19, '#66d0ff', .06, .012)), (0, 0, -a / 2)); r = at(r, (0, 0, 0), (0, 0, yaw)); r.p[:, :2] *= 1; tiltin = {180: (-12, 0, 0), 0: (12, 0, 0), 90: (0, -14, 0)}[yaw]; u.add('shoulders', at(at(r, p, tiltin), A + V(*c) * k, M, k), PW(d), st=True, twin=True)
            for x, y, s_ in ((-.02, .0, 1.0), (.050, .0, .8)): f = box((.052 * s_, .075, .075 * s_), .010, top=.5); u.add('shoulders', at(at(steel_(crisp(f, 25), CO), (x, y, h * .5 + .018)), A + V(*c) * k, M, k), PW(d), st=True, twin=True)
def head(u):
    rows = [(1.560, .108, .126, .016, 66), (1.600, .112, .131, .014, 62), (1.655, .117, .136, .012, 58), (1.700, .120, .139, .011, 54), (1.702, .126, .146, .011, 0), (1.744, .126, .146, .011, 0), (1.744, .119, .139, .011, 0), (1.800, .106, .124, .012, 0), (1.838, .080, .096, .013, 0), (1.852, .040, .050, .013, 0), (1.854, .003, .004, .013, 0)]; tg = np.zeros((10, 20)); tg[4] = tg[3] = tg[5] = 1; tg[0] = 1; h = helm(rows, 20, .012, tg, 2, pow_=2.7); u.add('head', mat(h, {0: ST, 1: CO, 2: RED}, 34), 'Head')
    n = edged(quad(.092, .086, .034, .014)); u.add('head', at(n, (0, -.150, 1.728), (-4, 0, 0)), 'Head'); u.add('head', at(glow(box((.050, .024, .046), .009), '#ffe08a', .05), (0, -.166, 1.728), (-4, 0, 0)), 'Head')      # a miner's lamp on the brow (no nose guard and no horns: Percy, AD)
    for x in (1, -1): c = edged(quad(.082, .125, .018, .012, 1.05)); u.add('head', at(c, (x * .104, -.052, 1.596), R(0, 0, x * 62) @ R(4, 0, 0)), 'Head')
    nb = edged(quad(.150, .110, .022, .014, 1.1)); u.add('head', at(nb, (0, .152, 1.612), R(0, 0, 180) @ R(8, 0, 0)), 'Head'); u.add('head', at(ru(1, .092, .011), (0, .152, 1.612), R(0, 0, 180) @ R(8, 0, 0)), 'Head')
    for i, (y, z, s, a) in enumerate(((-.115, 1.800, .78, 38), (-.055, 1.852, 1.0, 16), (.012, 1.866, 1.12, -3), (.078, 1.842, 1.0, -26), (.122, 1.788, .82, -52))): f = box((.044, .070, .078 * s), .010, top=.58); u.add('head', at(steel_(crisp(f, 25), CO), (0, y, z), (a * -1, 0, 0)), 'Head')
    for x in (1, -1): u.add('head', at(steel_(crisp(turn([(.058, -.014), (.064, .0), (.058, .014), (.040, .018), (.003, .019)], 10, 'steel'), 40), CO), (x * .120, .008, 1.712), (0, 90 * x, 0)), 'Head'); u.add('head', at(gemstone(0, 0, .028, '#66d0ff', .0, CO, .12), (x * .137, .008, 1.712), (0, 0, 90 * x)), 'Head')      # round ear plates, a cut stone in each
