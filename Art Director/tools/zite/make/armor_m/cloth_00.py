"""00 of the Novice: undyed linen, a rope for a belt, a faded blue hat that will not stand, a patch sewn on by himself."""
from sew import *
LIN, OAT, FADE, DEEP = '#f3e3bd', '#d9b780', '#6f8be0', '#4a5cb8'
HIDES = {'hides_hair': False, 'hides_beard': False}
def patch(w, h, col, thread, seed=0):
    """a patch with great stitches round it"""
    p = plate(shift(path([(-w / 2, -h / 2, 1), (w / 2, -h * .46, 1), (w * .46, h / 2, 1), (-w * .52, h * .47, 1)], 2)), .012, .008, .4, grid=.0, col=col); o = []
    for x0, z0, x1, z1, k in ((-w / 2, -h / 2, w / 2, -h / 2, 3), (-w / 2, h / 2, w / 2, h / 2, 3), (-w / 2, -h / 2, -w / 2, h / 2, 3), (w / 2, -h / 2, w / 2, h / 2, 3)):
        for i in range(k): t = (i + .5) / k; a = V(x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t); d = V(z1 - z0, 0, x1 - x0); d = unit(d) * .020; o.append(at(box((.008, .008, .04), .003, thread), a + V(0, -.006, 0), aim(d, (0, -1, 0))))
    return p, fuse(o)
def sewn(N, q, ang, **k): return [N.on(q[0], ang, fine=1, **k), N.on(q[1], ang, **k)]
def legs(c):
    s = cone(c, flare(.345), .985, n=40, m=8, k=9, amp=.020, seed=1, rows=[0, .16, .34, .52, .70, .86, .90, 1], hem=lambda a: .035 + .018 * math.sin(rad(a * 3 + 40))); lab = np.zeros((7, 40), int); lab[5] = 1; lab[6] = 2; o = s.skin(LIN, lab, [LIN, OAT, LIN], hem=.014)
    return [trousers(c, col='#c9a877', tris=520, thigh=LIN), o, sewn(s, patch(.13, .12, FADE, 'cream'), 205, z=.42, out=.010, turn=8)]
def chest(c):
    b = body_(c, .020, 800, col=LIN); h = Hang(c, [(1.02, .20, .135, .150), (.90, .235, .165, .185), (.72, .285, .215, .235)], .045); t = cone(c, h, 1.02, n=36, m=5, k=9, amp=.014, seed=4, hem=lambda a: .012 * math.sin(rad(a * 4))); lab = np.zeros((4, 36), int); lab[3] = 1
    sl = sleeve(c, [(.20, .022, .022), (.36, .026, .034), (.50, .042, .062), (.62, .050, .110), (.655, .052, .125)], n=14, m=7, droop=40, slant=.03, amp=.006, k=5, seed=2, rows=[0, .2, .42, .62, .82, .90, 1]); sl_ = sl.skin(LIN, np.repeat([[0], [0], [0], [0], [1], [0]], 14, 1), [LIN, OAT], lining='#c9a06a')
    inner = cuff(c, .49, .62, .008, .011, n=10, m=3).skin(OAT)
    r = []; th = np.arange(0, 361, 12)
    for dz, o_ in ((0, .036), (-.022, .038)): R_ = c.torso(th, 1.03) + o_; r.append((rope(np.stack([R_ * np.sin(rad(th)), .012 - R_ * np.cos(rad(th)), 1.03 + dz + .006 * np.sin(rad(th * 2))], 1), .013, 'rope', 6), 'Hips'))
    for a, l, e in ((-28, .30, 3), (-40, .24, -5)): f = flap(h, a, 1.02, 1.02 - l, .03, .022, 5, 3, end=e); P = f.P[:, 1]; k = pipe(P, [.013, .012, .013], 6, 8, 'rope'); w = f.W[:, :, 1]; j = np.clip(np.interp(-k.p[:, 2], -P[:, 2], np.arange(5)), 0, 4); r.append((k, np.stack([np.interp(j, np.arange(5), q) for q in w]))); r.append((ball(P[-1], (.020, .020, .026), 'rope', 7, 5), np.repeat(w[:, -1:], 7 * 4 + 2, 1)))
    P = h.pt(np.array([-34.0]), np.array([1.02]), .035)[0]; r.append((ball(P, (.030, .026, .028), 'rope', 8, 6, .1), 'Hips'))
    nk = strip(c, [(-.075, .06, 1.52), (-.082, -.03, 1.50), (-.03, -.09, 1.44), (0, -.12, 1.36)], .030, .026, .008, OAT); nk2 = strip(c, [(.075, .06, 1.52), (.082, -.03, 1.50), (.03, -.09, 1.44), (0, -.12, 1.36)], .030, .026, .009, OAT)
    return [worn(c, b), t.skin(LIN, lab, [LIN, OAT], hem=.012), pair(sl_), pair(inner), r, nk, nk2]
def shoulders(c):
    y = yoke(c, -16, 27, -30, 60, (.036, .056), (.048, .078), n=36, m=6, k=9, amp=.012, seed=3, rows=[0, .25, .5, .75, .88, 1], hem=lambda a: 4 * math.sin(rad(a * 5))); lab = np.zeros((5, 36), int); lab[4] = 1
    roll = pipe([(0.105 * math.sin(a), .020 - .105 * math.cos(a) + .010, 1.500 + .030 * -math.cos(a) - .012 * abs(math.sin(a))) for a in np.linspace(.35, TAU - .35, 9)], [.012, .026, .034, .036, .040, .036, .034, .026, .012], 7, 18, FADE, flat=.8); dye(roll, DEEP, ss(1.50, 1.47, roll.p[:, 2]) * .5)
    return [y.skin(FADE, lab, [FADE, OAT], hem=.012), (roll, 'Spine2'), sewn(y, patch(.10, .09, LIN, OAT), 150, z=1.33, out=.010, turn=-12)]
def hands(c):
    g = glove(c, .007, 260, '#d9b780', cut_=.080); o = [g]
    for x0, x1, r0, r1 in ((.555, .62, .020, .017), (.605, .67, .018, .015), (.655, .735, .016, .013)): o.append(cuff(c, x0, x1, r0, r1, n=12, m=2).skin(LIN if x0 != .605 else '#e6cd9c', hem=.008))
    return [pair(q) for q in o]
def feet(c):
    b = boots(c, .385, .020, 760, toe=.018, up=.015, col='leather', sole='#5a3a44', top=(.05, '#c98a4e'), wide=.006); o = [b]
    for x in (1, -1): f = c.J['LeftLeg'] if x > 0 else c.J['RightLeg']; P = [(f[0] * .98 + .072 * math.sin(a), .018 - .078 * math.cos(a), .335 - .012 * math.cos(a)) for a in np.linspace(0, TAU, 12)]; o.append((pipe(P, .009, 5, 14, 'rope', ends=(None, None)), 'LeftLeg' if x > 0 else 'RightLeg'))
    return o
def head(c):
    a, b = brim((.112, .132), (.255, .285), 1.762, n=30, m=5, tilt=11, droop=lambda a, t: t * t * (.050 + .030 * math.sin(rad(a * 2 + 60)) + .022 * math.sin(rad(a * 3))), thick=.012); fo = 0
    h = hat([(1.755, .137, .153, 0, .023), (1.80, .139, .155, 0, .023), (1.865, .122, .136, .0, .031, 14), (1.925, .092, .102, -.006, .051, 28), (1.965, .062, .066, -.018, .088, 52), (1.968, .046, .048, -.036, .130, 85), (1.930, .032, .034, -.054, .162, 125)], n=20, tilt=11, tip=(-.068, .182, 1.868)); sk = h.skin(FADE, np.repeat([[1], [0], [0], [0], [0], [0], [0]], 20, 1), [FADE, 'rope']); s = sk[0]; wobble(s, .007, 14, 2); s.normals(); streaks(s, DEEP, 3, 2, 14, .4, .1, .5)
    return [a.skin(FADE), b.skin(DEEP), sk, sewn(h, patch(.075, .07, LIN, OAT), 168, row=2.4, out=.008, turn=10), (ball((-.068, .182, 1.864), .016, 'rope', 7, 5), 'Head')]
