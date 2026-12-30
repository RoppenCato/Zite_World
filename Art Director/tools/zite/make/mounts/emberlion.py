"""mount_emberlion, from the stables in Aurenhal (level 40, 10.8 m/s): a great lion, red gold, his mane a fire in three rings, embers in the cracks of his paws.
    python tools/zite/bl.py tools/zite/make/mounts/emberlion.py [out]        trial in work/mounts; with `out` also delivered"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tack import *
GO, LG, RE, DR, CR = '#ffa332', '#ffc75e', '#d9502c', '#8f2440', '#ffe6b0'
b = Steed(shift=.12, tipy=.165, slide=(.26, .14), h=1.36, long=1.30, wide=.205, neck=(.36, .30), head=.64, tail=(.8, 5), leg=.60, ear=.14, joints={
    'hips': ((0, .50, 1.12), (0, .70, 1.08), .20), 'spine': ((0, .26, 1.16), (0, -.12, 1.16), .22), 'chest': ((0, -.12, 1.16), (0, -.58, 1.12), .24), 'neck1': ((0, -.58, 1.22), (0, -.78, 1.42), .18), 'neck2': ((0, -.78, 1.42), (0, -.93, 1.55), .15), 'head': ((0, -.93, 1.56), (0, -1.52, 1.45), .17), 'jaw': ((0, -1.06, 1.42), (0, -1.42, 1.33), .06),
    'tail1': ((0, .80, 1.12), (0, 1.00, .98), .05), 'tail2': ((0, 1.00, .98), (0, 1.18, .82), .045), 'tail3': ((0, 1.18, .82), (0, 1.38, .74), .04), 'tail4': ((0, 1.38, .74), (0, 1.58, .78), .04), 'tail5': ((0, 1.58, .78), (0, 1.76, .92), .05), 'ear': ((.16, -.90, 1.78), (.23, -.88, 1.92), .04),
    'fUp': ((.18, -.46, .98), (.21, -.33, .73), .115), 'fLo': ((.21, -.33, .73), (.205, -.43, .30), .072), 'fFt': ((.205, -.43, .30), (.205, -.45, .085), .056), 'fTo': ((.205, -.45, .085), (.205, -.58, .035), .06),
    'hUp': ((.155, .52, 1.00), (.215, .29, .70), .135), 'hLo': ((.215, .29, .70), (.20, .65, .37), .066), 'hFt': ((.20, .65, .37), (.20, .555, .085), .050), 'hTo': ((.20, .555, .085), (.20, .43, .035), .058)})
J = b.J; Y = V(0, b.sh, 0); g = rng(7); H = J['head']
b.bone('maneT', 'neck2', V(0, -.80, 1.66) + Y, V(0, -.62, 1.95) + Y, .1); b.pair('maneS', 'neck2', V(.20, -.80, 1.46) + Y, V(.50, -.58, 1.46) + Y, .1); b.pair('maneB', 'neck1', V(.13, -.80, 1.20) + Y, V(.26, -.76, .86) + Y, .1)
# ---------------------------------------------------------------- the body: a cat's: long, heavy in front, the shoulder blades over the back, a hollow flank
f = Field((-.40, -1.12 + .12, .02), (.40, .98 + .12, 1.80), .0170); e = lambda c, r, k=.08, R_=None: f.ell(V(*c) + Y, r, k, R_)
e((0, -.30, 1.04), (.250, .46, .335)); e((0, -.56, 1.00), (.220, .23, .290)); e((0, .16, 1.08), (.215, .44, .250), .10); e((0, .52, 1.075), (.215, .30, .255), .10); e((0, -.34, 1.30), (.12, .26, .085), .10)
f.chain([V(0, -.48, 1.16) + Y, V(0, -.70, 1.32) + Y, V(0, -.86, 1.47) + Y, V(0, -.98, 1.53) + Y], [.250, .220, .190, .165], .10)
for x in (1, -1):
    P = lambda n: J[n + ('L' if x > 0 else 'R')]
    e((.170 * x, -.44, 1.05), (.105, .185, .255), .06, R(-12, 0, 0)); f.chain([P('fUp') + V(0, 0, -.02), P('fLo') + V(0, .02, .02), lerp(P('fLo'), P('fFt'), .28) + V(0, .012, 0), lerp(P('fLo'), P('fFt'), .8), P('fFt'), lerp(P('fFt'), P('fTo'), .7)], [.150, .125, .112, .084, .082, .078], .05)
    e((.140 * x, .48, .98), (.105, .215, .245), .07, R(12, 0, 0)); f.chain([P('hUp') + V(0, .02, -.04), lerp(P('hUp'), P('hLo'), .6) + V(0, .04, 0), P('hLo') + V(0, .05, -.03), lerp(P('hLo'), P('hFt'), .5) + V(0, .03, 0), P('hFt') + V(0, .015, 0), lerp(P('hFt'), P('hTo'), .4), lerp(P('hFt'), P('hTo'), .8)], [.170, .158, .128, .090, .072, .066, .066], .05)
body = blob(f, 2350, GO, 1); p = body.p - Y; n = body.normals()
dye(body, RE, ss(1.20, 1.40, p[:, 2]) * ss(.0, .7, n[:, 2]) * .85); dye(body, DR, ss(.10, .03, np.abs(p[:, 0])) * ss(1.24, 1.32, p[:, 2]) * ss(-.3, 0, p[:, 1]) * .7); dye(body, LG, ss(1.12, .92, p[:, 2]) * ss(.60, .75, p[:, 2]) * .75); dye(body, CR, ss(-.05, -.7, n[:, 2]) * ss(.60, .74, p[:, 2]) * .9); dye(body, RE, ss(.66, .36, p[:, 2]) * .80); dye(body, DR, ss(.40, .10, p[:, 2]) * .90); spots(body, RE, 3, 4.5, .35, .12, ss(.8, .9, p[:, 2]) * ss(.0, .3, p[:, 1]) * .35)
SK = ('earL', 'earR', 'jaw', 'head', 'maneT', 'maneSL', 'maneSR', 'maneBL', 'maneBR') + tuple('tail%d' % i for i in range(1, 6))
W = b.smooth(body, b.weigh(body, but=SK), 4); parts = [(body, W)]
# ---------------------------------------------------------------- the head: broad and flat above, a deep square muzzle, a chin; noble, not cross
d = .64; q_ = lambda x, y, z: V(x, y, z) * d; f = Field(V(-.6, -1.2, -.65) * d, V(.6, .45, .6) * d, .0105)
f.ell(q_(0, -.14, .04), q_(.325, .34, .285)); f.ell(q_(0, .08, .0), q_(.29, .28, .29), .1 * d); [f.ell(q_(.19 * x, -.26, -.09), q_(.145, .23, .17), .08 * d) for x in (1, -1)]
f.chain([q_(0, -.30, .10), q_(0, -.52, .055), q_(0, -.76, .005)], np.array([.17, .135, .125]) * d, .08 * d, flat=.82); f.ell(q_(0, -.70, -.055), q_(.185, .195, .135), .07 * d); [f.ell(q_(.085 * x, -.77, -.085), q_(.110, .125, .095), .04 * d) for x in (1, -1)]
f.chain([q_(0, -.26, -.24), q_(0, -.55, -.26), q_(0, -.76, -.245)], np.array([.17, .125, .098]) * d, .05 * d); [f.limb(q_(.05 * x, -.44, .215), q_(.25 * x, -.33, .225), .062 * d, .060 * d, .05 * d) for x in (1, -1)]
[f.ell(q_(.205 * x, -.435, .085), q_(.090, .085, .078), .045 * d, cut=True) for x in (1, -1)]; [f.chain([q_(.012 * x, -.96, -.100), q_(.07 * x, -.92, -.165), q_(.16 * x, -.76, -.185), q_(.225 * x, -.55, -.150)], [.014 * d] * 4, .02 * d, cut=True) for x in (1, -1)]
head = blob(f, 780, GO); q = head.p / d; mu = ss(-.56, -.70, q[:, 1]) * ss(.03, -.03, q[:, 2]); dye(head, LG, ss(.10, .02, np.abs(q[:, 0])) * ss(-.86, -.3, q[:, 1]) * ss(0, .1, q[:, 2]) * .8); dye(head, RE, ss(.18, .30, q[:, 2]) * ss(-.40, -.2, q[:, 1]) * .8); dye(head, CR, np.maximum(mu, ss(-.16, -.24, q[:, 2]) * ss(-.35, -.5, q[:, 1]))); dye(head, CR, np.exp(-((np.abs(q[:, 0]) - .20) ** 2 + (q[:, 1] + .40) ** 2 + (q[:, 2] - .20) ** 2) / .004) * .8); dye(head, RE, ss(.24, .34, np.abs(q[:, 0])) * ss(-.42, -.2, q[:, 1]) * .55)
for x in (1, -1): dye(head, DR, np.exp(-(((q[:, 0] - (.13 + .06 * ss(-.45, -.7, q[:, 1])) * x) / .028) ** 2 + ((q[:, 2] - .02) / .07) ** 2)) * ss(-.42, -.50, q[:, 1]) * ss(-.72, -.6, q[:, 1]) * .8)      # the dark line from the eye down beside the nose
HD = mouth(b, head, d, ([-.92, -.76, -.55, -.35], [-.180, -.187, -.160, -.150]), (-.30, -.44), (-.55, -.115, -.245), '#6a1238', DR)
no = at(ball((0, 0, 0), q_(.105, .070, .068), '#7a2348', 10, 6), q_(0, -.895, .045)); no.p[:, 2] -= .035 * d * ss(0, .1 * d, np.abs(no.p[:, 0])); HD.append((no, 'head'))
HD += [(slim(eye(q_(.172 * x, -.405, .088), .082 * d, (x * .60, -1, .02), '#ffd23f', '#fff3cc', .36, 1.0, .35, RE, .10, size=1.05), q_(.172 * x, -.405, .088), (x * .60, -1, .02)), 'head') for x in (1, -1)]; HD += [(pipe([q_(.075 * x, -.505, .045), q_(.17 * x, -.488, .015), q_(.275 * x, -.40, .055), q_(.31 * x, -.34, .10)], [.006 * d, .016 * d, .014 * d, .004 * d], 5, 6, DR, ends=('tip', 'tip')), 'head') for x in (1, -1)]
HD += [(horn([q_(.100 * x, -.870, -.13), q_(.102 * x, -.878, -.185), q_(.096 * x, -.87, -.225)], .020 * d, 6, '#fff6e0', 4), 'head') for x in (1, -1)]
E = ball((0, 0, 0), q_(.125, .055, .135), RE, 11, 8); E.p[:, 1] += .050 * d * ss(.10 * d, .0, np.hypot(E.p[:, 0], E.p[:, 2])) * (E.p[:, 1] < 0) * 1.5; dye(E, CR, ss(.095, .05, np.hypot(E.p[:, 0], E.p[:, 2]) / d) * (E.p[:, 1] < .02 * d) * .9); E.n = None; E = at(E, q_(.265, .00, .285), R(-10, 28, 22)); HD += [(E, 'earL'), (mirror(E), 'earR')]
br = pipe([q_(-.23, -.36, .315), q_(-.12, -.45, .325), q_(0, -.49, .275), q_(.12, -.45, .325), q_(.23, -.36, .315)], [.022 * d, .034 * d, .046 * d, .034 * d, .022 * d], 6, 10, 'gold'); br.normals(); HD.append((metal(br, 'gold'), 'head'))
def ruby(r, a=.18, col='#ff2f58'): s = ball((0, 0, 0), (r, r * .55, r * 1.25), col, 6, 4); s = crisp(s, 12); s.normals(); dye(s, '#ffd0c8', ss(.45, .9, s.n[:, 2] - .3 * s.n[:, 0]) * .9); dye(s, '#8a1048', ss(-.2, -.9, s.n[:, 2]) * .7); s.a[:] = a; return s
rb = ruby(.055 * d / .56, .75, '#d8143c'); HD.append((at(rb, q_(0, -.500, .268), (-52, 0, 0)), 'head')); st = pipe([q_(0, -.52, .24) + V(math.cos(t) * .044, -math.sin(t) * .040, math.sin(t) * .050 + .012) for t in np.linspace(0, TAU, 9)], .010, 5, 9, 'gold', ends=(None, None)); st.normals(); HD.append((metal(st, 'gold'), 'head'))
to = at(ball((0, 0, 0), q_(.080, .20, .024), '#ff6f86', 8, 5), q_(0, -.62, -.192)); HD.append((to, 'jaw'))
# ---------------------------------------------------------------- fire: tongues of flame, broad at the root, a turn in the middle, a sharp tip that licks up
def flame(P, w, th, cols, up, al=(.62, .30, .10), seg=4):
    """cols root, middle, tip"""
    P = np.asarray(P, float); T = np.linspace(0, 1, seg + 1); Q = np.array([spline(P, t) for t in T]); D = unit(np.gradient(Q, axis=0)); up = np.asarray(up, float); X = unit(np.cross(D, up)); U = np.cross(X, D); pr = np.interp(T, [0, .28, .6, .85, 1], [.62, 1.0, .74, .36, 0]); r = [np.stack([Q[i] - X[i] * w * pr[i] / 2, Q[i] + U[i] * th * pr[i], Q[i] + X[i] * w * pr[i] / 2, Q[i] - U[i] * th * .5 * pr[i]]) for i in range(seg)]; s = loft(np.array(r), cols[0], (False, Q[-1])); t = np.append(np.repeat(T[:-1], 4), 1.0); L = np.array([lab(C(c)) for c in cols]); s.c = unlab(np.stack([np.interp(t, [0, .45, 1], L[:, i]) for i in range(3)], 1)); mid = np.append(np.tile([0, 1, 0, 0], seg), 0); s.c = mix(s.c, sunny(s.c, 1.0), mid * .8); s.a = np.interp(t, [0, .45, 1], al) - .10 * mid * (1 - t); s.a = np.clip(s.a, .05, 1); s.t = t; s.f = s.f if s.normals()[1::4] @ U.mean(0) @ np.ones(len(s.n[1::4])) > 0 else s.f[:, ::-1]; s.n = None; return crisp(s, 70) if False else s
YE, OR, RU, MA = '#ffa820', '#ff6c0c', '#e63410', '#b41434'
tr = tree(body); ax = lambda t: spline([V(0, -.36, 1.08) + Y, V(0, -.64, 1.27) + Y, V(0, -.86, 1.47) + Y, V(0, -.97, 1.55) + Y], t)
def root(t, a):
    """a place on the neck: t 0 the shoulders .. 1 behind the ears, a degrees round (0 the crest, 180 the throat)"""
    c = ax(t); D = unit(ax(min(1, t + .05)) - ax(max(0, t - .05))); U = unit(V(0, 0, 1) - D * D[2]); X = np.cross(D, U); X = X if X[0] > 0 else -X; o = U * math.cos(math.radians(a)) + X * math.sin(math.radians(a)); h = tr.ray_cast(Vec(c), Vec(o)); return (np.array(h[0]) if h[0] is not None else c + o * .2), o
M_BONE = lambda a: 'maneT' if abs(a) < 38 else ('maneBL' if a > 0 else 'maneBR') if abs(a) > 112 else ('maneSL' if a > 0 else 'maneSR')
RING = [  # t, how many, length, width, back, up, colours root middle tip
    (.24, 12, .33, .200, .95, .10, (RU, MA, '#8f1768'), (.85, .65, .35)), (.42, 14, .42, .205, .85, .20, (RU, RU, MA), (.75, .55, .35)), (.60, 14, .45, .195, .70, .28, (OR, RU, MA), (.65, .50, .30)), (.78, 14, .41, .175, .48, .30, (YE, OR, RU), (.60, .48, .30)), (.97, 12, .28, .135, .16, .22, ('#ffc83e', YE, OR), (.70, .55, .32)), (.36, 3, .40, .215, .80, .20, (RU, RU, MA), (.75, .55, .35))]      # the last: three more on the breast, where one would see through
for k, (t0, m, ln, wd, back, up_, cols, al) in enumerate(RING):
    for i in range(m):
        a = (i + .5 * (k % 2) + g.uniform(-.18, .18)) / m * 360 - 180 if k < 5 else 180 + (i - 1) * 26 - (360 if i > 1 else 0); low = abs(a) > 118; t = t0 + g.uniform(-.04, .04); P0, o = root(t, a); l = ln * g.uniform(.82, 1.18) * (1.12 if low else .86 if abs(a) < 35 else 1.0); w = wd * g.uniform(.85, 1.15); s_ = g.choice([-1, 1]); sd = unit(np.cross(o, V(0, 1, 0)))
        dr = unit(o * .75 + V(0, back, up_ + .25 * (not low) - (.30 if low else 0))); P1 = P0 - o * .05; P2 = P0 + dr * l * .42 + sd * s_ * .055; P3 = P0 + dr * l * .78 - sd * s_ * .045 + V(0, .02, .02); P4 = P0 + dr * l * 1.08 + sd * s_ * .045 + V(0, .05, .13 if not low else .03)
        s = flame([P1, P2, P3, P4], w, w * .34, cols, o + V(0, -.35, .1), al); q = W[:, near(body, P0[None])[0]][:, None]; bn = M_BONE(a); u = ss(.10, .85, s.t) * .85; ws = q * (1 - u) + b.solid(s, bn) * u; parts.append((s, ws))
# the crown of the mane: a ring of long tongues that stands up round the rider's shoulders, so that it is seen from behind too (Robin, 2026-12-30: "cooler at 40")
for k, (t0, m, ln, wd, cols, al) in enumerate([(.34, 16, .74, .23, (RU, OR, '#ffd23c'), (.50, .22, .06)), (.52, 14, .60, .20, (OR, YE, '#fff08a'), (.40, .18, .05))]):
    for i in range(m):
        a = -128 + 256 * (i + g.uniform(.2, .8)) / m; P0, o = root(t0 + g.uniform(-.03, .03), a); l = ln * g.uniform(.80, 1.20) * (1.0 + .18 * math.cos(math.radians(a))); s_ = g.choice([-1, 1]); sd = unit(np.cross(o, V(0, 1, 0))); dr = unit(o + V(0, .22, .16))
        s = flame([P0 - o * .05, P0 + dr * l * .42 + sd * s_ * .06, P0 + dr * l * .78 - sd * s_ * .05 + V(0, .05, .02), P0 + dr * l * 1.08 + sd * s_ * .05 + V(0, .13, .08)], wd * g.uniform(.85, 1.15), .060, cols, o + V(0, .9, .1), al); q = W[:, near(body, P0[None])[0]][:, None]; u = ss(.10, .85, s.t) * .85; parts.append((s, q * (1 - u) + b.solid(s, M_BONE(a)) * u))
# a small fire on the chin and one between the ears
for x, l, dx in ((0, .20, 0), (.045, .15, .05), (-.045, .15, -.05)): s = flame([q_(x * 1.2, -.70, -.29), q_(x * 1.4, -.70, -.40), q_(x * 1.4, -.66, -.52), q_(x * 1.4, -.58, -.60)], .085, .03, (OR, RU, MA), (0, -1, .1), (.5, .35, .2), 4); HD.append((s, 'jaw'))
for x, l, y_, w_ in ((.01, .26, 0, .15), (.13, .16, .03, .12), (-.12, .22, -.02, .13), (.05, .20, .14, .14), (-.08, .24, .16, .15)): s = flame([q_(x, -.15 + y_, .24), q_(x * 1.3, -.05 + y_, .37), q_(x * 1.9 + .02, .14 + y_, .43 + l * .35), q_(x * 2.1, .22 + y_, .47 + l)], w_ * d, .040, ('#ffc83e', YE, OR), (0, -.8, .6), (.70, .55, .32), 4); HD.append((s, 'head'))
for s, w in HD: parts.append((at(s, H, R(9, 0, 0)), w))
# ---------------------------------------------------------------- the tail, its end a torch
TN = ['tail%d' % i for i in range(1, 6)]; T = [J[t] + V(0, -.05 if i == 0 else 0, .0) for i, t in enumerate(TN)] + [b.tip['tail5']]; core = pipe(T, [.062, .050, .044, .040, .040, .025], 8, 14, GO, ends=('round', 'tip')); u = (core.p[:, 1] - T[0][1]) / (T[-1][1] - T[0][1]); dye(core, RE, ss(.3, .8, u)); wt = b.weigh(core, ['hips'] + TN, .03); parts.append((core, wt))
for i in range(20):
    a = i * 2.4; o = V(math.cos(a), 0, math.sin(a)); r0 = spline(T[3:], .20 + .75 * i / 20); dr = unit(o * (.75 - .40 * i / 20) + V(0, .85, .55)); l = .60 * g.uniform(.8, 1.2) * (.72 + .5 * i / 20); s = flame([r0, r0 + dr * l * .4, r0 + dr * l * .72 + V(0, 0, .03), r0 + dr * l + V(0, .03, .14)], .165, .055, [(YE, OR, RU), (OR, YE, '#fff08a'), (OR, RU, MA)][i % 3], o, [(.40, .25, .15), (.35, .15, .05), (.5, .35, .2)][i % 3], 4); parts.append((s, 'tail5' if i > 6 else 'tail4'))
for i in range(9):      # and a line of small ones along it
    u = .10 + .60 * i / 9; r0 = spline(T, u); l = .15 + .05 * (i % 2); s = flame([r0, r0 + V(0, .3 * l, .55 * l), r0 + V(.02 * (-1) ** i, .7 * l, .85 * l), r0 + V(0, 1.15 * l, 1.3 * l)], .085, .030, (RU, OR, YE), (0, -.6, 1), (.5, .3, .12), 3); parts.append((s, wt[:, near(core, r0[None])[0]][:, None] @ np.ones((1, len(s.p)))))
# flames that lick at the elbows and hocks
for l in LEGS:
    x = SIDE[l[1]]; c = J[('fLo' if l[0] == 'f' else 'hFt') + l[1]]
    for j in range(3): r0 = c + V(.035 * x * (j - 1), .045 if l[0] == 'f' else .025, .04 - .07 * j); L_ = 1.5 - .25 * j; s = flame([r0 + V(0, -.04, 0), r0 + V(0, .09, .01) * L_, r0 + V(.02 * x * (j - 1), .17, .06) * L_, r0 + V(0, .24, .16) * L_], .105, .036, (RU, OR, '#ffe05a'), (x * .6, .2, 1), (.5, .22, .06), 4); parts.append((s, W[:, np.repeat(near(body, r0[None]), len(s.p))]))
# ---------------------------------------------------------------- paws with embers in their cracks
for l in LEGS:
    k = b.paw(l, DR, 1.62, None, 230, 4); cl = [horn([c_ + V(0, -.055, .018), c_ + V(0, -.100, .012), c_ + V(0, -.135, -.022)], .021, 5, '#ffe6b4', 3) for c_ in [b.toe[l] * [1, 1, 0] + V(u_ * .172, -.154 + .048 * abs(u_), .052) for u_ in (-.5, -.167, .167, .5)]]; parts += [(q, l[0] + 'To' + l[1]) for q in cl]; wk = b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .02); parts.append((k, wk)); c = b.toe[l]; x = SIDE[l[1]]; pw = k
    for v in veins(k, [c + V(.05 * x, -.03, .03), c + V(-.04 * x, -.05, .03), c + V(.085 * x, .02, .0)], '#ffb52e', .22, .024, 4, .052, (0, -.8, -.3), 50, 11 + LEGS.index(l), .005, .5): parts.append((v, wk[:, v.root]))
    lo = c + (V(0, 0, .22) if l[0] == 'f' else V(0, .05, .20))
    for v in veins(body, [lo + V(.08 * x, -.02, .05), lo + V(.03 * x, -.09, -.02), lo + V(.07 * x, .06, 0)], '#ff9a24', .25, .022, 5, .060, (0, 0, 1), 45, 21 + LEGS.index(l), .005, .5): parts.append((v, W[:, v.root]))
# he grows here: the saddle and all after it are made at the rider's own size
M = b.grow(parts, 1.22); Y = V(0, b.sh, 0)
# ---------------------------------------------------------------- the saddle: gold and ruby on wine-dark cloth
def sign(): return [(stroke([(-.036, -.033), (-.033, .013), (0, .066), (.013, .02), (.036, .03), (.040, -.02), (0, -.046), (-.036, -.033)], .011, '#ffd45a', .30, 18), (.26, -.25)), (dot(.015, '#ff4a5e', .3), (.26, -.258))]
look = dict(seat='#c2283f', dark='#6b1a4a', trim='gold', blanket='#6a1f63', inner='#8a2368', edge='#d9860f', line='#ffdf86', under='#511a55', sign=sign, jewel=lambda: [at(ruby(.050), (0, -.012, .05))])
sd, blanket = saddle(b, body, W, .14, look, kw=1.0, hem=lambda y: .54 - .06 * ss(.25, .52, y), cloth_=(.28, .40, .5), flap=.38, pad=.026); parts += sd
Bp = lambda P_: [V(*q) + Y for q in P_]
pass
hem_ = blanket.p; hw = sd[0][1]
for j, row in ((0, 1), (12, 1), (0, 3), (12, 3), (0, 5), (12, 5), (0, 7), (12, 7)): i = row * 13 + j; o = gem(.085, .020, 5, '#ff4a4a', seed=i, a=.2); o = at(o, blanket.p[i] + V(0, 0, .012), (180, 0, 0)); parts.append((o, np.repeat(hw[:, i:i + 1], len(o.p), 1)))
# armour over his haunches, for whoever rides behind him: scales of gold on a wine-dark cloth, a sun of rubies on it
tr = tree(body); ys = np.linspace(.60, 1.08, 8); hem = lambda y: .50 - .05 * math.cos((y - .60) / .48 * TAU * 2) - .20 * ss(.90, 1.08, y); net, vs = drape(tr, ys, hem, .024, 6); s = sheet(net, vs, ys, look['blanket'], .020, look['under']); dye(s, look['inner'], ss(.10, .12, s.hem) * s.front); dye(s, look['edge'], ss(.050, .040, s.hem)); dye(s, look['line'], ss(.055, .060, s.hem) * ss(.082, .076, s.hem) * s.front); wh = b.smooth(s, W[:, near(body, s.p)], 6); parts.append((s, wh)); crup = s
for r_, (y, n_) in enumerate([(.70, 5), (.82, 5), (.94, 5), (1.04, 3)]):
    for i in range(n_):
        a = (i - (n_ - 1) / 2) * 26; h = cast(tree(crup), V(0, y, 1.05) + V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))) * 1.2, V(-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))))
        if h is None: continue
        q = turn([(.02, 0), (1.0, .10), (.86, .34), (0, .52)], 6, 'gold'); q.p = q.p * V(.068, .085, .050); q.normals(); metal(q, 'gold'); zz = h[1]; yy = unit(V(0, 1, -.1) - zz * (V(0, 1, -.1) @ zz)); o = at(q, h[0] - zz * .004, np.stack([np.cross(yy, zz), yy, zz], 1)); parts.append((o, np.repeat(wh[:, near(crup, h[0][None])], len(o.p), 1)))
for x in (1, -1):
    h = cast(tree(crup), V(1.2 * x, .84, 1.12), V(-x, 0, 0))
    if h is not None: sg = lay(crup, star(.120, 8, .52, '#ffd45a', .25), h[0], (x, 0, .1), lift=.010, quiet=True); parts += [(sg, wh[:, sg.root])] if sg is not None else []; o = at(ruby(.050), h[0] + h[1] * .012, aim_face(h[1])); parts.append((o, np.repeat(wh[:, near(crup, h[0][None])], len(o.p), 1)))
tally(parts); b.one(parts, reach=.17, rays=14, low=.32)
# ---------------------------------------------------------------- movements
MN = [('maneT', 0), ('maneSL', .22), ('maneSR', .55), ('maneBL', .38), ('maneBR', .75)]
def burn(p, s, k=1.0, wind=0.0, f=1.0):
    """the mane burns: each part of it leans to and fro in its own time; wind: laid back (degrees)"""
    for n, o in MN: q = 1 if n.endswith('L') else -1 if n.endswith('R') else 0; a, c = S(s * f, o), S(s * f * 2, o * 1.7); p.rot(n, (6 * a + 3 * c) * k - (wind if n == 'maneT' else 0) * .7, (-(4 * a + 3 * c) * k + wind * .55) * (q or .6 * k), 4 * k * c)
def idle(u, p):
    k = S(u * 2); lk = key(u, (0, 0), (.08, 0), (.18, 1), (.36, 1), (.46, 0), (1, 0)); sh = bump(u, .56, .66, .82); shk = S((u - .56) * 13) * sh; p.move('hips', .017 * S(u), 0, -.012 - .007 * k); p.rot('hips', .3 * k, 0, 1.0 * S(u)); p.rot('chest', -1.4 * S(u * 2, .05), 0, .5 * S(u, .1)); p.rot('neck1', 2 * S(u * 2, .1) - 4 * lk + 8 * sh, 10 * lk + 4 * shk); p.rot('neck2', -1.5 * S(u * 2, .16) - 4 * lk, 12 * lk + 6 * shk); p.rot('head', 1.5 * S(u * 2, .2) + 5 * lk - 4 * sh, 12 * lk + 6 * shk, -6 * lk + 16 * shk); p.rot('jaw', 3 + 2.5 * k + 5 * sh); burn(p, u, 1.15 + 1.4 * sh, 0, 3)
    p.wave(['tail%d' % i for i in range(1, 6)], u, 9, .11, 'yaw', 1.12, 2); p.rot('tail4', -8 - 10 * bump(u, .8, .88, .97)); p.rot('tail5', -10 - 14 * bump(u, .8, .88, .97)); p.rot('earL', 26 * bump(u, .10, .13, .18)); p.rot('earR', 26 * bump(u, .47, .50, .55)); b.legs(p, {'fR': dict(y=-.05 * sh)})
b.clip('idle', 4.0, idle, True)
def swagger(u, p, s): burn(p, u, 1.0, 4, 2); p.wave(['tail2', 'tail3', 'tail4', 'tail5'], u, 7, .12, 'yaw', 1.15); p.rot('tail5', -12); [p.move('fUp' + e, 0, 0, .018 * S(u * 1, o)) for e, o in (('L', .70), ('R', .20))]
b.pace('walk', 31, 1.8, .62, lift=(.15, .12), fold=(34, 22), sway=3.2, neck=(8, 2, -9), nod=2.5, tail=(0, 5), over=.45, narrow=.045, rise=.014, also=swagger)
b.pace('step', 26, .15, .60, lift=(.13, .10), fold=(36, 24), sway=1.8, neck=(8, 2, -9), nod=2, tail=(0, 5), roll=10, narrow=.045, rise=.010, also=swagger)      # it turns where it stands
b.go('run_slow', 20, 5.4, .30, lift=(.26, .20), fold=(56, 34), rise=.045, sink=.05, pitch=5, flex=9, neck=(16, 2, -14), tail=(0, 9), narrow=.04, also=lambda u, p, s: burn(p, u, 1.4, 14, 2))
b.go('run', 19, 10.8, .200, lift=(.32, .26), fold=(70, 42), rise=.06, sink=.085, pitch=6, flex=13, reach=(-.03, -.04), neck=(22, 4, -20), nod=5, tail=(-4, 9), narrow=.05, jaw=8, also=lambda u, p, s: burn(p, u, 1.6, 26, 2))
b.leap('jump', tuck=(.36, .30), fold=(70, 48), pitch=12, neck=(12, 2, -12), tail=26, jaw=10, also=lambda u, p, s: burn(p, u, 1.6, 20, 2))
def greet(u, p):
    """he sinks, swells, and roars with the whole mane up in flame"""
    g_ = key(u, (0, 0), (.20, 1), (.34, 0), (1, 0)); r = key(u, (0, 0), (.22, 0), (.42, 1), (.74, .92), (1, 0)); t = S(u * 14) * r; p.move('hips', 0, .05 * g_ - .05 * r, -.09 * g_ - .055 * r); p.rot('hips', 5 * g_ - 4 * r); p.rot('chest', 7 * g_ - 6 * r); p.rot('neck1', 16 * g_ - 16 * r); p.rot('neck2', 8 * g_ - 8 * r); p.rot('head', -10 * g_ - 2 * r + .8 * t, 1.5 * t, 0); p.rot('jaw', 6 * g_ + 30 * r + 1.5 * t); burn(p, u, 1 + 2.2 * r, -30 * r + 14 * g_, 6); b.tail_(p, u, 8, 34 * r, .1, 2); p.rot('tail5', -20 * r); [p.rot('ear' + e, 34 * r) for e in 'LR']; b.legs(p, {'fL': dict(y=-.17 * r, z=.12 * bump(u, .22, .33, .43), q=20 * bump(u, .22, .33, .43)), 'fR': dict(y=.03 * r)})
b.clip('cast', 1.2, greet, False)
deliver(b, 'mount_emberlion', 17000)
