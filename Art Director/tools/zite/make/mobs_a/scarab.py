"""scarab, Goldsands: a beetle of lapis and gold that pushes a carved sun before it, and rolls with it as one ball; its child rides on its back with a sun of its own.   scarab.py out.glb
   scarab.py out.glb khepri     rare_khepri: black gold, no wheel: the sun itself burns between its horns, and wings of painted feathers stand from its shell"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dune import *
OUT = args()[0]; K = 'khepri' in args()
b = Many(h=.40, body=(.46, .62, .34), abdomen=(.70, .74, .56), pairs=3, reach=(.46, .50, .56), knee=.44, fan=(52, 2, -48), lift=3, head=.22, jaw=.08); J = b.J; H, D, A = J['body'], J['head'], J['abdomen']
SH, S2, S0, TR = ('#3a2c78', '#8a78e8', '#1f1850', 'gold') if K else (LAPIS, LAP2, LAP0, 'gold')
RR = .27; DC = V(0, -.735, RR)
if not K: b.bone('disc', 'root', DC)
HG = V(0, .165, .60); b.pair('ely', 'abdomen', HG + V(.05, 0, 0), HG + V(.20, .5, .0), .1); b.pair('wing', 'abdomen', HG + V(.06, .01, -.03), HG + V(.5, .3, 0), .05); b.pair('wtip', 'wing', HG + V(.36, .05, 0), HG + V(.8, .4, .0), .05); b.pair('lid', 'head', D + V(.165, -.12, .10))
if K: b.bone('sun', 'head', D + V(0, -.06, .52))
parts = []
# ---- under the shell: a body of violet with gold plates
f = Field(V(-.5, -.45, .05), V(.5, .95, .85), .016); f.ell(H + V(0, .02, -.02), (.27, .24, .15)); f.ell(A + V(0, .27, -.03), (.325, .37, .22), .06); un = blob(f, 700, '#5b46a8', 1); q = un.p; dye(un, 'gold', ss(.30, .20, q[:, 2]) * .85); dye(un, '#b8642e', ss(.55, .8, np.sin(q[:, 1] * 44)) * ss(.32, .22, q[:, 2]) * .8); w_ = ss(.04, .20, q[:, 1]); parts.append((un, b.share(un, {'body': 1 - w_, 'abdomen': w_})))
# ---- the shield behind the head
f = Field(H + V(-.42, -.30, -.12), H + V(.42, .30, .34), .012); f.ell(H + V(0, .0, .03), (.325, .225, .205)); f.ell(H + V(0, .06, .15), (.20, .12, .07), .05); f.ell(H + V(0, -.02, -.20), (.5, .4, .17), .02, cut=True); f.ell(H + V(0, .245, .06), (.30, .08, .22), .04, cut=True); pr = blob(f, 900, SH, 1); q = pr.p - H; dye(pr, S2, np.exp(-((np.abs(q[:, 0]) - .13) ** 2 / .008 + (q[:, 1] + .03) ** 2 / .012)) * ss(.08, .16, q[:, 2]) * .85); dye(pr, S0, ss(.10, .0, q[:, 2]) * .7); parts.append((pr, 'body'))
rim_ = [H + V(math.cos(a) * .335, math.sin(a) * .215 - .005, .015 + .035 * math.sin(a)) for a in np.linspace(math.radians(-196), math.radians(16), 13)]; parts.append((metal(pipe(rim_, [.016] + [.027] * 11 + [.016], 6, 20, 'gold'), 'gold'), 'body'))
put = lambda s_, *k, **kw: (lambda q: parts.append((q, 'body')) if q is not None else None)(sign_on(pr, s_, *k, **kw))
put(moon(.115, .40, '#ffd24a', 1.0, 16, 90), H + V(0, .02, .22), (0, -.25, 1), up=(0, 1, 0), lift=.010); [put(dot(.020, TURQ, .7), H + V(.20 * x, .05, .15), (.7 * x, .1, 1), up=(0, 1, 0), lift=.010) for x in (1, -1)]
gm = ball(H + V(0, -.005, .222), (.050, .040, .028), '#ff5a3c', 10, 6); gm.a[:] = .28; dye(gm, '#ffd07a', ss(.23, .25, gm.p[:, 2] - H[2])); parts.append((gm, 'body'))
# ---- the head: a gold spade with rays, large eyes with lids
f = Field(D + V(-.32, -.42, -.18), D + V(.32, .14, .28), .0105); f.ell(D + V(0, -.05, .01), (.175, .14, .115)); f.ell(D + V(0, -.17, -.02), (.165, .10, .055), .05); [f.ell(D + V(.155 * x, -.10, .085), (.092, .088, .088), .02) for x in (1, -1)]; hd = blob(f, 700, SH, 1); q = hd.p - D; dye(hd, S2, ss(.08, .15, q[:, 2]) * .5); dye(hd, S0, ss(-.02, -.09, q[:, 2]) * .6); parts.append((hd, 'head'))
sp_ = []; n_ = 25
for i in range(n_): t = i / (n_ - 1) * 2 - 1; a = t * 1.45; k = .5 - .5 * math.cos(i / (n_ - 1) * 5 * TAU); rr = .150 + .050 * (1 - abs(t)) + (.052 - .016 * abs(t)) * k; sp_.append((math.sin(a) * rr * 1.12, math.cos(a) * rr))
o_ = sp_ + [(-.10, -.01), (.10, -.01)]; o_ = o_ if sum(o_[i][0] * o_[(i + 1) % len(o_)][1] - o_[(i + 1) % len(o_)][0] * o_[i][1] for i in range(len(o_))) > 0 else o_[::-1]
cl = metal(slab(o_, .036, .010, 'gold', .012), 'gold'); parts.append((at(cl, D + V(0, -.135, -.002), (90 - 16, 0, 0), 1.12), 'head'))      # lies flat, its rays forward
for x in (1, -1):
    c = D + V(.165 * x, -.120, .100); lk = (.42 * x, -1, .10); l_ = 'lid' + ('L' if x > 0 else 'R'); parts += [(eye(c, .078, lk, '#ffb52e' if not K else '#ff5a3c', '#fff6dc', .40, 1.0, .75, None, 0, True, .78), 'head'), (lids(c, .078, lk, 'gold', .10 if x > 0 else .18, .12, 1.09, roll=-14 * x), l_)]
    t0, t1 = J['jaw' + ('L' if x > 0 else 'R')], b.tip['jaw' + ('L' if x > 0 else 'R')]; parts.append((horn([t0 + V(0, .03, -.01), lerp(t0, t1, .6) + V(.035 * x, 0, -.01), t1 + V(-.02 * x, -.01, 0)], .026, 6, 'cream', 4), 'jaw' + ('L' if x > 0 else 'R')))
    an = [D + V(.09 * x, -.14, .16), D + V(.15 * x, -.20, .27), D + V(.25 * x, -.24, .31)]; parts.append((pipe(an, [.013, .010, .010], 5, 6, 'gold'), 'head')); parts += [(at(leaf(.085, .040, CORAL if not K else '#ffcf4a', .1, .2, 3, None, .5, 0, .008), an[2], R(0, 0, 58 * x + 26 * (i - 1)) @ R(-14, 0, 0)), 'head') for i in range(3)]
# ---- the wing cases
for x, s in ((1, 'L'), (-1, 'R')):
    e = shell(x, .74, .385, .300, .022, 4, SH, S2, S0); u, v = e.gu; E0 = V(0, .150, .485); gold = np.maximum(ss(.085, .055, v), np.maximum(ss(.06, .035, u), ss(.945, .975, v))); dye(e, '#ffc83a', gold); e.p = e.p @ R(-3, 0, 0).T + E0; parts.append((e, 'ely' + s))
    for v_, u0, u1 in ((.30, .10, .90), (.56, .06, .92), (.80, .10, .88)):      # gold wires in the furrows
        uu = np.linspace(u0, u1, 7); i_ = np.arange(len(u)); far_ = np.abs(e.p[:, 0]) + e.p[:, 2]; outer = (i_ < 99) == (far_[:99].mean() > far_[99:198].mean()); W_ = np.array([e.p[int(((u - a) ** 2 * 4 + (v - v_) ** 2 + ~outer * 9).argmin())] for a in uu]); n0 = unit(W_ - (E0 + V(.12 * x, .35, -.05))); parts.append((metal(pipe(W_ + n0 * .006, [.004] + [.0095] * 5 + [.004], 5, 8, 'gold'), 'gold'), 'ely' + s))
    te = e; es = lambda s_, at_, out, **kw: (lambda q: parts.append((q, 'ely' + s)) if q is not None else None)(sign_on(te, s_, at_, out, **{**dict(lift=.007, up=(0, 1, 0)), **kw}))
    dr = lambda w, l_, c, a_: stroke([(0, -l_ / 2), (0, -l_ * .1), (0, l_ / 2)], [w * .2, w, w * .15], c, a_, 6)      # a drop
    for (dy, dx, w, l_, c, a_) in ((.20, .17, .075, .20, TURQ, .55), (.30, .29, .058, .16, CORAL, .75), (.42, .16, .060, .17, CORAL if not K else '#ffcf4a', .75), (.50, .265, .042, .12, TURQ, .55)): es(dr(w, l_, c, a_ if not K else .35), E0 + V(dx * x, dy, .30), (dx * x * 2.6, .15, 1)); es(at(dr(w * 1.5, l_ * 1.28, '#ffc83a', 1.0), (0, 0, 0)), E0 + V(dx * x, dy, .30), (dx * x * 2.6, .15, 1), lift=.0035)
    # the real wings, folded beneath: thin and full of light
    if not K:
        w_ = insect_wing(.60, .30, '#fff0b8', '#ffcf6a', CORAL, '#ffb347', 9, 5, .05, .1, .007, .35, (.3, .7)); w_ = at(w_, (0, 0, 0), R(0, 0, 74)); w_.p = w_.p * [.6, 1, .35]; w_ = w_ if x > 0 else mirror(w_); w_.p += HG + V(.03 * x, .02, -.060); parts.append((w_, 'wing' + s))
    else:
        for ft, u_ in feathers(.92, .52, ((7, .36, LAPIS, LAP2), (7, .64, TURQ, '#b8fff0'), (6, 1.0, 'gold', '#fff0b0')), 1, lift=.10):
            p0 = HG + V(.06, .02, .0); ft = at(ft, p0, R(0, -24, 14)); ft = ft if x > 0 else mirror(ft); k = np.clip((np.abs(ft.p[:, 0]) - .06) / .8, 0, 1) if u_ is None else np.full(len(ft.p), u_); w2 = ss(.30, .60, k); parts.append((ft, b.share(ft, {'wing' + s: 1 - w2, 'wtip' + s: w2})))
# ---- legs: gold at the joints, strong saws before
for i, s in b.FEET:
    L = b.leg(i, s, .058 if i > 1 else .064, SH, 'gold', 1.0, 6, [(.60, 1.05, .70), (.66, .95, .60), (.50, .52, .12)], '#3a2358', .95, 4); x = 1 if s == 'L' else -1; P = b.line(i, s)
    for k, bn in L: dye(k, S2, ss(.3, .9, k.normals()[:, 2]) * .45)
    parts += L; n2 = b.legb(i, s)[1]; d = unit(P[2] - P[1]); od = unit(np.cross(d, V(0, 1, 0)) * x)
    if i != 2: parts += [(horn([lerp(P[1], P[2], t), lerp(P[1], P[2], t) + (V(0, 0, 1) * .3 + V(x, 0, 0)) * .055 + d * .02], .016, 4, 'gold', 2), n2) for t in (.35, .62, .88)]
# ---- the sun: a wheel before it, or fire between its horns
if not K:
    parts.append((at(sun(RR, .135, 8), DC), 'disc'))
    c0 = V(.165, .50, .760); by = [ball((0, .025, .030), (.040, .050, .032), '#1fb8b0', 9, 6), ball((0, -.028, .026), (.028, .024, .022), 'gold', 8, 5)] + [ball((.017 * x, -.044, .038), .0125, 'white', 6, 5) for x in (1, -1)] + [ball((.017 * x, -.0545, .039), .0070, 'ink', 5, 4) for x in (1, -1)] + [pipe([(.03 * x, y, .02), (.055 * x, y * 1.2, .022), (.066 * x, y * 1.3, .0)], .0055, 4, 3, 'ink') for x in (1, -1) for y in (-.01, .03)]; bs = ball((0, -.092, .030), .033, '#ffd24a', 8, 6); bs.a[:] = .2; by = fuse(by + [bs]); parts.append((at(by, c0, R(0, 22, 0) @ R(-4, 0, 16), 1.35), 'elyL'))
else:
    for x in (1, -1): parts.append((metal(horn([D + V(.075 * x, -.05, .10), D + V(.20 * x, -.10, .26), D + V(.245 * x, -.08, .46), D + V(.185 * x, -.04, .64), D + V(.10 * x, -.02, .72)], .050, 8, 'gold', 10, .08, 0), 'gold'), 'head'))
    sc = D + V(0, -.06, .50); so = ball(sc, .125, '#ff9a2c', 14, 10); q = so.p - sc; dye(so, '#fff2a0', ss(.02, .11, -q[:, 1] * .7 + q[:, 2] * .6)); so.a[:] = .05; parts.append((so, 'sun')); parts += [(at(horn([(0, 0, .115), (.012, 0, .150), (.0, 0, .195 if i % 2 else .170)], .026, 5, '#ffb52e', 3), sc, R(0, i / 10 * 360, 0)), 'sun') for i in range(10)]; [setattr(k, 'a', np.full(len(k.p), .12)) for k, n in parts[-10:]]
    parts.append((metal(at(turn([(.150, -.010), (.172, -.010), (.172, .010), (.150, .010), (.150, -.010)], 20, 'gold'), sc, (90, 0, 0)), 'gold'), 'sun'))
b.one(parts, reach=.10)
# ================================================================ movements
B8 = 45.0
def wheel(p, deg, y=0.0, z=0.0, k=1.0):
    if not K: p.move('disc', 0, y, z); p.R['disc'] = rx(deg)      # forward over: its top goes to -y
def hands(p, F, deg=0.0, y=0.0, z=0.0, lift=0.0, on=1.0):
    """the front feet on the wheel's back: as it turns they climb and take hold again; deg how far the round of each is"""
    if K: return F
    for s, x, ph in (('L', 1, 0.0), ('R', -1, .5)):
        t = (deg + ph) % 1.0; th = math.radians(lerp(12, 66, t / .7) if t < .7 else lerp(66, 12, (t - .7) / .3)); r = RR + .012 + (.05 * math.sin((t - .7) / .3 * math.pi) if t > .7 else 0) + lift; F[(1, s)] = lerp(np.asarray(F.get((1, s), (0, 0, 0)), float), DC + V(.052 * x, math.cos(th) * r + y, math.sin(th) * r + z) - b.stand[(1, s)], on)
    return F
def life(turns=1, k=1.0, open_=0.0, fly=0.0, lid=0.0):
    def f(u, p, s=0):
        for x, sd in ((1, 'L'), (-1, 'R')):
            p.rot('lid' + sd, lid + (66 * (bump(u, .20, .225, .26) + bump(u, .66, .685, .72)) if turns == 1 else 0)); o = open_(u) if callable(open_) else open_; fl = fly(u) if callable(fly) else fly
            if K: p.rot('wing' + sd, 0, x * (6 * S_(u * turns, .1) * k - 26 * o), -x * (10 * S_(u * turns) * k + 26 * o)); p.rot('wtip' + sd, 0, x * (8 * S_(u * turns, -.08) * k - 16 * o), -x * (14 * S_(u * turns, -.12) * k + 10 * o)); p.rot('ely' + sd, 10 * o, x * 14 * o, x * (6 + 20 * o))
            else: p.rot('ely' + sd, 26 * o, x * 24 * o, x * 46 * o); p.rot('wing' + sd, 6 * o, -x * 66 * o, -x * (14 * o + 24 * fl * S_(u * 24 + .13 * x)))
        if K: p.rot('sun', 0, 0, 36 * u * turns)
    return f
L_ = life()
def idle(u, p, s):
    L_(u, p, s); g = key(u, (0, 0), (.36, 0), (.44, 1), (.70, 1), (.80, 0), (1, 0)); p.rot('head', -5 * g, 0, 11 * g); r = 9 * bump(u, .50, .56, .62) - 9 * bump(u, .60, .66, .74); wheel(p, r)
    if K: p.rot('head', -4)
def tail_idle(F, p, u): return hands(p, F, .30)
def go(name, secs, stride, turns8, **kw):
    """as b.gait, the wheel rolling as far as the feet push"""
    duty = kw.pop('duty'); lift = kw.pop('lift'); low = kw.pop('low', 0); lean = kw.pop('lean', 0); sway = kw.pop('sway', 4)
    def f(u, p):
        k = b.h; F = {}
        for i, s in b.FEET: ph = (.5 if (i + (s == 'R')) % 2 else 0) + .05 * (3 - i); y, z, _ = step(u, ph % 1.0, stride, lift * k, duty); F[(i, s)] = V(0, -y, z)
        p.move('body', .02 * k * S_(u), 0, k * (.05 * S_(u * 2, .1) - low)); p.rot('body', lean + 1.5 * S_(u * 2, .3), sway * S_(u, .05), sway * .8 * S_(u, .2)); p.rot('abdomen', 2.5 * S_(u * 2, .15) - lean * .4, -sway * 1.3 * S_(u, -.08)); p.rot('head', -lean * .6, -sway * .7 * S_(u, .05)); life(2 if K else 1.001, 1.1 if K else 1)(u, p); wheel(p, B8 * turns8 * u); b.feet(p, hands(p, F, u))
    b.clip(name, secs, f, True); print('    %s: %.2f m/s keeps the feet still' % (name, stride / (duty * secs)))
def own(name, secs, f, loop=False):
    def g(u, p): F, c = f(u, p); b.feet(p, F, c)
    b.clip(name, secs, g, loop)
own('idle', 3.4, lambda u, p: (p.move('body', 0, 0, .014 * S_(u)), p.rot('body', 1.5 * S_(u, .1), 2 * S_(u, .3)), p.rot('abdomen', 2.5 * S_(u, .2)), [p.rot('jaw' + s, 7 * S_(u * 3)) for s in 'LR'], idle(u, p, 0), (hands(p, {(3, 'R'): V(-.03, 0, .10) * (bump(u, .62, .66, .70) + bump(u, .70, .74, .80))}, .30 + .10 * S_(u * 2) * bump(u, .5, .6, .74)), 0))[-1], True)
c8 = TAU * RR / 8; go('walk', .80, 2 * c8 * .58, 2, duty=.58, lift=.24, sway=4); go('run', .34, 5 * c8 * .46, 5, duty=.46, lift=.32, low=.05, lean=4, sway=5)
def shove(u, p):      # sinks back behind the wheel, then thrusts it out before it, and it rolls home
    g = key(u, (0, 0), (.28, 1), (.40, .9), (.47, 0), (1, 0)); t = key(u, (0, 0), (.38, 0), (.47, 1), (.58, .95), (.92, 0), (1, 0)); life(2, 1.2, lambda v: .25 * t, 0, 14 * g)(u, p); p.move('body', 0, .10 * g - (.20 if not K else .42) * t, -.03 * g + .02 * t); p.rot('body', 9 * g - (14 if not K else -6) * t); p.rot('abdomen', -6 * g + 8 * t); p.rot('head', -8 * g + (16 if not K else 34) * t - (0 if not K else 22) * g); [p.rot('jaw' + s, -30 * t) for s in 'LR']; y = .06 * g - .52 * t; wheel(p, -y / RR * 57.3, y); F = {(2, s): V(0, -.10 * t, .05 * bump(u, .40, .45, .50)) for s in 'LR'}; return (hands(p, F, .30 + .35 * t, .06 * g - .30 * t, 0, 0) if not K else {**F, **{(1, s): V(0, .04 * g - .34 * t, .20 * bump(u, .30, .40, .47)) for s in 'LR'}}), 0
own('attack', .87, shove)
def toss(u, p):      # the spade under the wheel, up with it, and down
    g = key(u, (0, 0), (.16, -.25), (.42, 1), (.50, 1), (.58, 0), (1, 0)); t = key(u, (0, 0), (.50, 0), (.58, 1), (.70, .8), (1, 0)); m_ = max(g, 0); life(2, 1.2, lambda v: .5 * m_, 0, -8 * m_)(u, p); p.move('body', 0, .10 * m_ - .16 * t, .15 * m_ - .06 * t); p.rot('body', -34 * g + 10 * t); p.rot('abdomen', 20 * m_ - 5 * t); p.rot('head', -16 * g + (12 if not K else 30) * t); y = .20 * m_ - .16 * t; z = .56 * m_; wheel(p, -y / RR * 57.3 - 30 * m_, y, z); F = {(2, s): V(0, -.05 * m_, .04 * m_) for s in 'LR'}; return (hands(p, F, .22, y, z) if not K else {**F, **{(1, s): V(.06 * x, -.16 - .1 * t, .46 + .06 * S_(u * 6 + .2 * x)) * m_ for s, x in (('L', 1), ('R', -1))}}), 0
own('attack2', 1.13, toss)
def cast(u, p):      # opens its shell to the sun, wings of light
    g = key(u, (0, 0), (.26, 1), (.80, 1), (1, 0)); life(4, 1.4, lambda v: g, lambda v: g, -6 * g)(u, p); p.move('body', 0, .03 * g, .10 * g); p.rot('body', -20 * g + 1.5 * S_(u * 8) * g); p.rot('head', -14 * g); p.rot('abdomen', 10 * g); wheel(p, 0, -.03 * g); F = {(1, s): (V(.12 * x, -.10, .52 + .06 * S_(u * 4 + .3 * x)) if K else V(.10 * x, -.02, .42 + .06 * S_(u * 4 + .3 * x))) * g for s, x in (('L', 1), ('R', -1))}; return (hands(p, F, .30, 0, 0, 0, 1 - g) if not K else F), 0
own('cast', 1.6, cast)
def hit_(u, p): g = key(u, (0, 0), (.20, 1), (.5, .4), (1, 0)); life(2, 1.2, lambda v: .35 * g, 0, 40 * g)(u, p); p.move('body', .05 * g, .12 * g, -.05 * g); p.rot('body', -10 * g, 8 * g, 8 * g); p.rot('head', 16 * g, -10 * g); wheel(p, -14 * g, .06 * g); return hands(p, {(2, 'R'): V(0, 0, .12) * g}, .30, .06 * g), 0
own('hit', .50, hit_)
CB = V(0, .04, .47)      # the ball's middle: its sun; the beetle lies round it
def balled(p, k, spin, z=0.0, y=0.0):
    """k 0 the beetle as it stands .. 1 curled round its sun, back outward; spin degrees over"""
    M = rx(spin); o = CB + V(0, y, z) + M @ V(0, -.03, .20) - b.head['body']; p.move('body', *lerp(V(0, 0, 0), o, k)); p.R['body'] = M @ rx(-6 * k) @ p.R.get('body', np.eye(3)); p.rot('abdomen', -66 * k); p.move('abdomen', 0, -.06 * k, -.03 * k); p.rot('head', 62 * k); [p.rot('jaw' + s, -10 * k) for s in 'LR']
    if not K: c = CB + V(0, y, z) + M @ V(0, .02, -.02); p.move('disc', *lerp(V(0, 0, 0), c - DC, k)); p.R['disc'] = rx(spin)
    if K: p.rot('sun', 40 * k); p.move('sun', 0, -.02 * k, -.14 * k); [(p.rot('wing' + s, 0, x * 74 * k, -x * 34 * k), p.rot('wtip' + s, 0, x * 26 * k, -x * 34 * k)) for s, x in (('L', 1), ('R', -1))]
def wind(u, p):      # hops up behind its wheel, takes it to its belly, and is a ball that rocks back to go
    k = key(u, (0, 0), (.16, -.12), (.52, 1), (1, 1)); q = max(k, 0); hop = bump(u, .16, .36, .54); life(1.001, 1 - q, 0, 0, 60 * q)(u, p); r = key(u, (0, 0), (.55, 0), (.92, 1), (1, 1)); balled(p, q, -34 * r, .22 * hop, .10 * r)
    if k < 0: p.move('body', 0, 0, .3 * k)
    return hands(p, {s: V(0, 0, .22 * hop) for s in b.FEET}, .3, 0, 0, 0, 1 - q), q
own('windup', .90, wind); own('roll', .333, lambda u, p: (life(1.001, 0, 0, 0, 60)(u, p), balled(p, 1, 360 * u), ({}, 1))[-1], True)
def dizzy(u, p): p.move('body', .03 * S_(u), 0, -.05); p.rot('body', 4 * S_(u, .25), 10 * S_(u), 7 * S_(u, .25)); p.rot('head', 8 + 8 * S_(u, .4), 14 * S_(u, .1), 12 * S_(u, .3)); life(2, .5, .12, 0, 34)(u, p); wheel(p, 0, 0, 0); (p.rot('disc', 0, 0, 0) if not K else None); return hands(p, {}, .3), 0
own('dazed', 2.0, dizzy, True)
def dead(u, p):
    a = key(u, (0, 0), (.14, 0), (.42, 1), (.50, .93), (.58, 1), (1, 1)); g = bump(u, 0, .12, .34); life(1.001, .5 * (1 - a), lambda v: .30 * a, 0, 62 * a)(u, p); p.move('body', .40 * a, .06 * g, .22 * g + .34 * bump(u, .14, .28, .42)); p.rot('body', -14 * g); p.R['body'] = ry(172 * a) @ p.R['body']; p.rot('head', 16 * a); p.rot('abdomen', -6 * a)
    if not K: r = key(u, (0, 0), (.2, 0), (.62, 1), (1, 1)); fall = key(u, (0, 0), (.50, 0), (.78, 1), (.84, .94), (.90, 1), (1, 1)); wheel(p, 90 * r, -.42 * r, 0); p.R['disc'] = ry(84 * fall) @ p.R['disc']; p.t['disc'] = p.t.get('disc', V(0, 0, 0)) + V(.05 * fall, 0, -(RR - .075) * fall)
    c = key(u, (0, 0), (.18, 0), (.42, .5), (.70, .9), (.76, .78), (.82, .96), (1, 1)); return hands(p, {l: V(0, 0, .15) * g for l in b.FEET}, .3, 0, 0, 0, max(0, 1 - 5 * u)), c
def sets(u, p):      # Khepri does not fall: he bows, his wings sink, and the sun rolls out from between his horns
    a = key(u, (0, 0), (.12, -.2), (.46, 1), (.52, .92), (.60, 1), (1, 1)); g = bump(u, 0, .12, .34); w = key(u, (0, 0), (.30, .2), (.75, 1), (1, 1)); r = key(u, (0, 0), (.46, 0), (.60, .45), (.95, 1), (1, 1)); life(1.001, .4 * (1 - w), 0, 0, 62 * max(a, 0))(u, p); p.move('body', 0, .05 * g, -.215 * a); p.rot('body', -12 * g + 7 * a, 0, 5 * a); p.rot('head', -18 * g + 38 * max(a, 0)); p.rot('abdomen', -5 * a); [(p.rot('wing' + s, 0, x * 40 * w, -x * 38 * w), p.rot('wtip' + s, 0, x * 16 * w, -x * 22 * w)) for s, x in (('L', 1), ('R', -1))]
    G, P = foe.fk(p); c0 = P['sun']; dr = key(u, (.44, 0), (.56, 1), (1, 1)); to = V(.10 * r, min(c0[1], -.62) - .10 - .62 * r, .175 + .05 * bump(u, .56, .62, .68)); foe.place(p, 'sun', lerp(c0, to, dr), rx(300 * r) @ G['sun'] if u > .44 else None)
    c = key(u, (0, 0), (.4, 0), (.8, .35), (1, .35)); return {l: b.out[l] * .16 * max(a, 0) for l in b.FEET}, 0
if K: own('death', 1.9, sets)
else: own('death', 1.6, dead); foe.lay(b, 'death', 'body', .06, .30, .45)
if K: b.marks['seat'] = ('sun', D + V(0, -.06, .50)); b.marks.pop('seat')
b.save(OUT)
