"""mount_moonstag, from the stables in Aurenhal (level 20, 8.64 m/s): a tall white stag, night with its stars over his croup, the crescent moon between his antlers.
    python tools/zite/bl.py tools/zite/make/mounts/moonstag.py [out]        trial in work/mounts; with `out` also delivered"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tack import *
WH, LI, VI, NI, ME = '#e0dafb', '#b7a5fa', '#8558e6', '#3a2f9e', '#58ccff'
b = Steed(shift=.12, h=1.42, long=1.20, wide=.19, neck=(.34, .70), head=.44, tail=(.44, 3), leg=.62, hoof=True, ear=.2, joints={
    'hips': ((0, .46, 1.22), (0, .66, 1.18), .20), 'spine': ((0, .24, 1.24), (0, -.10, 1.23), .21), 'chest': ((0, -.10, 1.23), (0, -.54, 1.18), .215), 'neck1': ((0, -.54, 1.27), (0, -.76, 1.60), .15), 'neck2': ((0, -.76, 1.60), (0, -.91, 1.95), .105), 'head': ((0, -.91, 1.95), (0, -1.28, 1.80), .11), 'jaw': ((0, -.95, 1.86), (0, -1.22, 1.72), .05),
    'tail1': ((0, .77, 1.27), (0, .86, 1.19), .05), 'tail2': ((0, .86, 1.19), (0, .92, 1.05), .05), 'tail3': ((0, .92, 1.05), (0, .94, .86), .05), 'ear': ((.085, -.86, 2.06), (.24, -.82, 2.12), .03),
    'fUp': ((.165, -.46, 1.02), (.18, -.34, .80), .085), 'fLo': ((.18, -.34, .80), (.18, -.425, .46), .048), 'fFt': ((.18, -.425, .46), (.18, -.405, .115), .034), 'fTo': ((.18, -.405, .115), (.18, -.49, .03), .04),
    'hUp': ((.15, .50, 1.08), (.19, .35, .80), .115), 'hLo': ((.19, .35, .80), (.18, .660, .535), .055), 'hFt': ((.18, .660, .535), (.18, .625, .115), .036), 'hTo': ((.18, .625, .115), (.18, .54, .03), .04)})
J = b.J; Y = V(0, b.sh, 0); g = rng(4)
b.bone('moon', 'head', J['head'] + V(0, .02, .52)); b.pair('bell', 'chest', J['chest'] + V(.105, -.50, -.10), J['chest'] + V(.105, -.50, -.22), .03); b.bone('bellM', 'chest', J['chest'] + V(0, -.53, -.14), J['chest'] + V(0, -.53, -.26), .03)
# ---------------------------------------------------------------- the body: a deep chest, a drawn-up belly, a neck like a swan's, legs of one clean line
f = Field((-.36, -1.10 + .12, .02), (.36, 1.02 + .12, 2.10), .0165); e = lambda c, r, k=.08, R_=None: f.ell(V(*c) + Y, r, k, R_)
e((0, -.26, 1.115), (.225, .42, .315)); e((0, -.50, 1.06), (.180, .20, .275)); e((0, .14, 1.185), (.205, .40, .235), .10); e((0, .47, 1.185), (.205, .28, .240), .10); e((0, -.34, 1.34), (.075, .26, .115), .10)
f.chain([V(0, -.42, 1.20) + Y, V(0, -.62, 1.42) + Y, V(0, -.78, 1.68) + Y, V(0, -.88, 1.90) + Y, V(0, -.94, 1.98) + Y], [.225, .165, .115, .092, .088], .10)
for x in (1, -1):
    P = lambda n: J[n + ('L' if x > 0 else 'R')]
    e((.150 * x, -.44, 1.08), (.075, .145, .235), .06, R(-14, 0, 0)); f.chain([P('fUp') + V(0, 0, -.02), P('fLo') + V(0, .02, .03), lerp(P('fLo'), P('fFt'), .30), lerp(P('fLo'), P('fFt'), .80), P('fFt'), lerp(P('fFt'), P('fTo'), .25), lerp(P('fFt'), P('fTo'), .80), P('fTo') + V(0, 0, .005), P('fTo') + V(0, -.045, -.055)], [.095, .078, .060, .040, .046, .032, .029, .042, .036], .05)
    e((.135 * x, .46, 1.04), (.090, .185, .215), .07, R(14, 0, 0)); f.chain([P('hUp') + V(0, .02, -.05), lerp(P('hUp'), P('hLo'), .7) + V(0, .05, 0), P('hLo') + V(0, .06, -.06), lerp(P('hLo'), P('hFt'), .55) + V(0, .02, 0), P('hFt') + V(0, .012, .0), lerp(P('hFt'), P('hTo'), .22), lerp(P('hFt'), P('hTo'), .80), P('hTo') + V(0, 0, .005), P('hTo') + V(0, -.045, -.055)], [.135, .125, .092, .054, .048, .036, .031, .043, .036], .05)
body = blob(f, 3300, WH, 1); p = body.p - Y; n = body.normals()
nz = fbm(p[:, 0] * 2.4 + 5, p[:, 1] * 2.2, p[:, 2] * 2.2, 3) - .5; low = ss(.92, .30, p[:, 2]); under = ss(.0, -.75, n[:, 2]) * ss(.6, .8, p[:, 2])
dye(body, LI, under * .75); dye(body, LI, ss(1.02, .72, p[:, 2]) * .85); dye(body, VI, ss(.80, .42, p[:, 2]) * .95); dye(body, NI, ss(.40, .12, p[:, 2]) * .85)
night = ss(-.02, .42, p[:, 1] + nz * .55 - .16 * ss(1.15, .85, p[:, 2])) * ss(.52, .80, p[:, 2]); dye(body, VI, ss(.02, .55, night)); dye(body, NI, ss(.45, .98, night) * .95); dye(body, '#d06be0', np.exp(-((night - .34) / .13) ** 2) * .45)      # the night runs out into the white through violet and a breath of rose
dye(body, LI, ss(1.40, 1.52, p[:, 2]) * ss(-.35, -.55, p[:, 1]) * ss(.2, .8, n[:, 1]) * .8)
W = b.smooth(body, b.weigh(body, but=('earL', 'earR', 'jaw', 'head', 'bellL', 'bellR', 'bellM', 'moon', 'tail1', 'tail2', 'tail3')), 4)
parts = [(body, W)]
# ---------------------------------------------------------------- the head, made level about its joint, then set nose down
d = .44; q_ = lambda x, y, z: V(x, y, z) * d; f = Field(V(-.55, -1.25, -.6) * d, V(.55, .40, .60) * d, .0085)
f.ell(q_(0, -.10, .00), q_(.225, .28, .235)); f.ell(q_(0, -.24, .10), q_(.150, .22, .13), .06 * d); [f.ell(q_(.095 * x, -.22, -.09), q_(.115, .22, .175), .08 * d) for x in (1, -1)]; f.chain([q_(0, -.26, .03), q_(0, -.55, -.035), q_(0, -.84, -.075), q_(0, -.97, -.090)], np.array([.180, .125, .098, .088]) * d, .09 * d); f.chain([q_(0, -.24, -.16), q_(0, -.55, -.155), q_(0, -.86, -.155)], np.array([.11, .075, .062]) * d, .05 * d)
[f.ell(q_(.185 * x, -.325, .055), q_(.075, .085, .075), .04 * d, cut=True) for x in (1, -1)]; [f.limb(q_(.045 * x, -.36, .20), q_(.185 * x, -.30, .165), .045 * d, .040 * d, .04 * d) for x in (1, -1)]; [f.chain([q_(.04 * x, -1.04, -.150), q_(.085 * x, -.86, -.148), q_(.12 * x, -.66, -.115)], [.011 * d] * 3, .02 * d, cut=True) for x in (1, -1)]; [f.ell(q_(.052 * x, -1.035, -.055), q_(.020, .035, .028), .015 * d, cut=True) for x in (1, -1)]
head = blob(f, 900, WH); q = head.p / d; dye(head, LI, ss(-.03, -.20, q[:, 2]) * ss(.0, -.2, q[:, 1]) * .8); dye(head, VI, ss(-.66, -.95, q[:, 1]) * .95); dye(head, NI, ss(-.93, -1.03, q[:, 1]) * .85); dye(head, VI, ss(.055, .015, np.abs(q[:, 0])) * ss(-.9, -.5, q[:, 1]) * ss(.12, -.10, q[:, 1] * 0 - q[:, 2]) * .55); dye(head, VI, np.exp(-((np.abs(q[:, 0]) - .19) ** 2 + (q[:, 1] + .33) ** 2 + (q[:, 2] - .05) ** 2) / .012) * .6); jw = ss(-.125, -.165, q[:, 2]) * ss(-.30, -.50, q[:, 1])
HD = [(head, b.share(head, {'head': 1 - jw, 'jaw': jw}))]
HD += [(slim(eye(q_(.140 * x, -.315, .060), .094 * d, (x * 1.0, -.62, .02), '#7440ff', '#efe6ff', .46, 1.0, .55, LI, .12, size=1.15), q_(.140 * x, -.315, .060), (x * 1.0, -.62, .02)), 'head') for x in (1, -1)]; HD += [(pipe([q_(.10 * x, -.425, .02), q_(.175 * x, -.375, -.015), q_(.215 * x, -.27, .015)], [.008 * d, .018 * d, .006 * d], 5, 5, NI, ends=('tip', 'tip')), 'head') for x in (1, -1)]
ea = leaf(.56 * d, .27 * d, WH, -.06, .60, 6, VI, .40, 0, .035 * d); E = at(ea, q_(.17, .02, .155), R(0, 0, 0) @ R(0, -22, 0) @ R(0, 0, 108) @ R(28, 0, 0)); dye(E, '#f59ad8', ss(-.1, .5, E.normals() @ V(.2, -1, .1)) * .75); HD += [(E, 'earL'), (mirror(E), 'earR')]
# the antlers: a great open lyre, so that one sees through it; the tines' tips burn
def antler():
    L = []; B = q_(.115, -.02, .20); Q = lambda *a: B + V(*a); main = [Q(0, 0, -.03), Q(.13, .06, .10), Q(.31, .13, .27), Q(.45, .12, .49), Q(.47, .0, .72), Q(.36, -.12, .92)]; L.append(pipe(main, [.047, .042, .038, .034, .026, .008], 6, 11, WH, ends=('round', 'tip')))
    for P, r in (([Q(.03, .02, .02), Q(.07, -.12, .07), Q(.11, -.23, .18), Q(.12, -.26, .31)], .031), ([Q(.23, .10, .19), Q(.30, -.03, .29), Q(.30, -.12, .42), Q(.26, -.15, .54)], .029), ([Q(.45, .12, .48), Q(.58, .13, .60), Q(.64, .07, .76)], .028), ([Q(.37, .13, .36), Q(.33, .24, .50), Q(.34, .27, .66)], .026), ([Q(.47, .02, .70), Q(.55, .04, .82), Q(.56, -.01, .95)], .023)): L.append(pipe(P, [r, r * .85, r * .55, .004][:max(3, len(P))] if len(P) == 4 else [r, r * .7, .004], 5, 6, WH, ends=('flat', 'tip')))
    for s in L:
        t = np.clip(np.linalg.norm(s.p - B, axis=1) / 1.02, 0, 1); paint_(s, '#d9ccff'); streaks(s, VI, 3, 2, 14, .45, .1, .35); dye(s, VI, ss(.35, .0, t) * .55)
        last = s.p[-1]; dd = np.linalg.norm(s.p - last, axis=1); u = ss(.27, .06, dd); dye(s, '#62dcff', u); dye(s, '#dcfaff', ss(.08, .0, dd)); s.a = np.minimum(s.a, 1 - .75 * u)
    return fuse(L)
an = antler(); HD += [(an, 'head'), (mirror(an), 'head')]
HD += [(o, 'head') for o in (lay(head, star(.034, 4, .30, '#ffe9a0', .15), q_(0, -.40, .2), (0, -.30, 1), (0, .8, .3), lift=.005), )if o is not None]
# locks on the brow
HD.append((fur_on(head, 12, .14, .055, (0, -.75, .45), WH, LI, lambda P_, N_: ss(.17, .22, P_[:, 2] / d) * ss(.11, .06, np.abs(P_[:, 0] / d)) * ss(-.30, -.12, P_[:, 1] / d), 5, .7, 2), 'head'))
TH = 21; M = R(TH, 0, 0)
for s, w in HD: s2 = at(s, J['head'], M); parts.append((s2, w))
# the moon itself, thick in the middle, a little star caught in its bow
MC = J['head'] + M @ V(0, .02, .20 * d) + V(0, .03, .40); b.head['moon'] = MC; b.tip['moon'] = MC + V(0, 0, .01); b.bones['moon'] = ('head', MC); t = np.linspace(-2.25, 2.25, 17); r_ = .165; tl = math.radians(28); C_ = np.stack([-np.cos(t) * r_, np.zeros(17), np.sin(t) * r_], 1) @ ry(-62).T
ms = pipe(C_, .046 * np.cos(t / 2.25 * 1.52) ** .62 + .002, 7, 16, '#ffd566', flat=.8, up=(0, 1, 0), ends=('tip', 'tip')); dye(ms, '#ffb9d8', ss(.02, .17, ms.p[:, 2]) * .5); ms.a[:] = .40; parts.append((at(ms, MC), 'moon'));
def star3(r, col, thick=.30, n=4, inner=.34): t = np.arange(2 * n) / (2 * n) * TAU + math.pi / 2; k = np.where(np.arange(2 * n) % 2 == 0, r, r * inner); o = np.stack([np.cos(t) * k, np.zeros(2 * n), np.sin(t) * k], 1); m = 2 * n; return crisp(paint_(Skin(np.concatenate([o, [[0, -r * thick, 0], [0, r * thick, 0]]]), [(m, i, (i + 1) % m) for i in range(m)] + [(m + 1, (i + 1) % m, i) for i in range(m)]), col), 20)
s = star3(.066, '#ffe9a8'); s.a[:] = .25; parts.append((at(s, MC + V(.012, 0, .035)), 'moon'))
# ---------------------------------------------------------------- the beard of white locks at throat and breast, the plume of the tail
Yp = lambda P_: P_[:, 1] - b.sh
throat = fur_on(body, 78, lambda P_: .19 + .07 * ss(1.65, 1.2, P_[:, 2]), .088, lambda P_, N_: np.stack([N_[:, 0] * .15, .10 + 0 * P_[:, 0], np.full(len(P_), -1.0)], 1), '#dcd5fb', '#f6f2ff', lambda P_, N_: ss(.25, -.35, N_[:, 1] + .35 * np.abs(N_[:, 0])) * ss(.17, .11, np.abs(P_[:, 0])) * ss(1.06, 1.16, P_[:, 2]) * ss(1.80, 1.68, P_[:, 2]) * ss(-.40, -.52, Yp(P_)), 3, .26, 2); parts.append((throat, W[:, throat.root]))
crest = fur_on(body, 26, .17, .075, (0, .9, -.2), LI, WH, lambda P_, N_: ss(.045, .02, np.abs(P_[:, 0])) * ss(1.42, 1.5, P_[:, 2]) * ss(0, .4, N_[:, 1]), 6, .5, 2); parts.append((crest, W[:, crest.root]))
TN = ['tail1', 'tail2', 'tail3']; T = [J[t] + V(0, -.03 if i == 0 else 0, 0) for i, t in enumerate(TN)] + [b.tip['tail3']]; core = pipe(T, [.035, .055, .060, .020], 7, 8, VI, ends=('round', 'tip')); u = np.clip((T[0][2] - core.p[:, 2]) / (T[0][2] - T[-1][2]), 0, 1); dye(core, WH, ss(.35, .8, u)); core.n = None; tf = fur_on(core, 46, lambda P_: .20 + .12 * ss(1.2, .95, P_[:, 2]), .075, lambda P_, N_: N_ * [.35, .35, .1] + V(0, .28, -.95), None, '#ffffff', None, 5, .30, 2); tu = u[tf.root]; dye(tf, ME, ss(.75, 1.0, tu) * .35); wt = b.weigh(core, ['hips'] + TN, .02); parts += [(core, wt), (tf, wt[:, tf.root])]
# ---------------------------------------------------------------- hooves: cloven, of moonlit glass
for l in LEGS:
    t = b.toe[l] * [1, 1, 0]
    for x in (1, -1): h = turn([(.034, 0), (.037, .012), (.031, .045), (.026, .072), (.012, .084)], 9, ME, (.78, 1.55)); h.p[:, 1] -= .30 * (.075 - h.p[:, 2]) - .006; dye(h, '#c9f4ff', ss(.02, .0, h.p[:, 2]) * .6); dye(h, VI, ss(.045, .085, h.p[:, 2])); h.a = .30 + .6 * ss(.03, .085, h.p[:, 2]); h = at(h, t + V(.0265 * x, -.040, 0), (0, 0, -5 * x)); parts.append((h, l[0] + 'To' + l[1]))
# ---------------------------------------------------------------- stars in the coat: thick on the croup, a few wandering forward
stars = []
for x in (1, -1):
    for i in range(130):
        y = g.uniform(.02, .80) if i % 5 else g.uniform(-.45, .1); z = g.uniform(.80, 1.40); r = g.choice([.017, .022, .030, .046], p=[.35, .33, .20, .12])
        if any(math.hypot(y - a, z - c) < .062 + (r + e_) * .8 for a, c, e_, s_ in stars if s_ == x) or y < .42 or (y < .5 and z > .92) or len([1 for q in stars if q[3] == x]) > 26: continue
        o = lay(body, star(r, 4, .30, '#fff6d8' if r > .025 else '#cfe8ff', .03, g.uniform(-15, 15)), (.17 * x, y + b.sh, z), (x, .35 * ss(.5, .8, y), .15), lift=.007, quiet=True)
        if o is not None: stars.append((y, z, r, x)); parts.append((o, W[:, o.root]))
for y, z, r in ((.62, 0, .040), (.72, 0, .028), (.55, .06, .02), (.52, -.07, .024), (.68, -.09, .02), (.67, .09, .018)): o = lay(body, star(r, 4, .30, '#fff6d8', .03, 10), (z, y + b.sh, 1.4), (0, .25, 1), (0, 1, 0), lift=.007, quiet=True); parts.append((o, W[:, o.root])) if o is not None else None
# ---------------------------------------------------------------- the saddle: silver and moonlit blue; bells
def sign(): return [(moon(.070, .50, '#4040b4', .9, 10, 20), (.235, -.33)), (star(.030, 4, .3, '#4040b4', .9), (.25, -.315))]
look = dict(seat='#4f78e0', dark='#2c3a98', trim='silver', blanket='#8fb8ff', inner='#8fb8ff', edge='#e4ecff', line='#4a58c8', under='#5a49b8', sign=sign, jewel=lambda: [at(moon3(), (0, 0, .04))])
def moon3(): t = np.linspace(-2.1, 2.1, 9); c = np.stack([np.sin(t) * .050, np.zeros(9), -np.cos(t) * .050], 1); s = pipe(c, .017 * np.cos(t / 2.1 * 1.5) ** .6 + .002, 6, 9, '#ffd566', ends=('tip', 'tip')); s.a[:] = .4; return s
sd, blanket = saddle(b, body, W, .14, look, hem=lambda y: .50 - .07 * ss(.20, .50, y), cloth_=(.33, .36, .5), pad=.026); parts += sd
tr = tree(body); Bp = lambda P_: [V(*q) + Y for q in P_]
br = strap(tr, Bp([(.24, -.10, 1.16), (.235, -.36, 1.12), (.17, -.60, 1.12), (0, -.74, 1.10), (-.17, -.60, 1.12), (-.235, -.36, 1.12), (-.24, -.10, 1.16)]), .055, .016, .005, look['dark'], 26); dye(br, 'silver', 0); parts.append((br, b.smooth(br, W[:, near(body, br.p)], 4)))
for k in (5, 7, 19, 21): h = ball(br.path[k] + br.nor[k] * .016, .017, 'silver', 6, 4); h.normals(); metal(h, 'silver'); parts.append((h, W[:, np.repeat(near(body, br.path[k][None]), len(h.p))]))
for k, bn, r in ((13, 'bellM', .050), (10, 'bellL', .040), (16, 'bellR', .040)):
    at_ = br.path[k] + br.nor[k] * .022; bn = bn if bn == 'bellM' else ('bellL' if at_[0] > 0 else 'bellR'); b.head[bn] = at_; b.tip[bn] = at_ + V(0, 0, -.1); b.bones[bn] = ('chest', at_); parts.append((at(bell(r, 'silver'), at_), bn))
hw = sd[0][1]
for j, row in ((0, 0), (12, 0), (0, 2), (12, 2), (0, 4), (12, 4), (0, 6), (12, 6), (0, 8), (12, 8)): i = row * 13 + j; o = at(bell(.032, 'silver', small=True), blanket.p[i] + V(0, 0, .012)); parts.append((o, np.repeat(hw[:, i:i + 1], len(o.p), 1)))
tally(parts); b.one(parts, reach=.17, rays=14, low=.36)
# ---------------------------------------------------------------- movements
def chime(p, u, s, k=1.0, f=2): [p.rot(n, 14 * k * S(u * f, .1 + o), 0, 9 * k * S(u * f, .35 + o)) for n, o in (('bellL', 0), ('bellM', .12), ('bellR', .24))]; p.rot('moon', 0, 5 * S(u, .1), 4 * S(u))
def idle(u, p):
    k = S(u * 2); look_ = key(u, (0, 0), (.10, 0), (.20, 1), (.38, 1), (.48, 0), (1, 0)); bow = bump(u, .52, .66, .84); paw = bump(u, .60, .68, .80); strike = S((u - .60) * 11) * paw
    p.move('hips', .012 * S(u), 0, -.010 - .006 * k); p.rot('hips', .3 * k, 0, .8 * S(u)); p.rot('chest', -1.0 * S(u * 2, .05)); p.rot('neck1', 1.5 * S(u * 2, .1) + 9 * bow - 3 * look_, 13 * look_, 0); p.rot('neck2', -1.2 * S(u * 2, .15) + 7 * bow - 4 * look_, 15 * look_); p.rot('head', 1.2 * S(u * 2, .2) + 12 * bow + 3 * look_, 14 * look_, -7 * look_); p.rot('jaw', 1.5 + 1.5 * k); b.tail_(p, u, 6 + 16 * bump(u, .84, .90, .97) + 10 * bump(u, .05, .10, .18), 4, .10, 3)
    p.rot('earL', 8 * k + 34 * bump(u, .40, .43, .48) - 14 * look_, 0); p.rot('earR', 34 * bump(u, .12, .15, .20) + 26 * bump(u, .90, .93, .98), 0); chime(p, u, 0, .35 + .5 * paw, 5); b.legs(p, {'fL': dict(y=-.13 * paw - .09 * strike, z=.17 * paw + .05 * strike, q=52 * paw, r=34 * paw)})
b.clip('idle', 4.5, idle, True)
b.pace('walk', 30, 1.8, .62, neck=(4, 2, -3), tail=(2, 9), also=lambda u, p, s: chime(p, u, s, .8))
b.pace('step', 24, .15, .60, lift=(.15, .11), fold=(48, 30), sway=1.2, neck=(4, 2, -3), nod=2, tail=(2, 7), roll=12, also=lambda u, p, s: chime(p, u, s, .8))      # it turns where it stands
b.go('run_slow', 21, 5.4, .30, lift=(.32, .22), fold=(66, 38), rise=.045, sink=.035, pitch=4, flex=4, neck=(12, 5, -10), also=lambda u, p, s: chime(p, u, s, 1.2, 1))
b.go('run', 18, 8.64, .215, lift=(.42, .30), fold=(82, 48), rise=.055, sink=.055, pitch=4.5, flex=6, neck=(24, 8, -20), nod=5, tail=(38, 10), also=lambda u, p, s: chime(p, u, s, 1.5, 1))
b.leap('jump', also=lambda u, p, s: chime(p, u, s, 1.2, 2), neck=(12, 4, -12), tail=40)
def greet(u, p):
    """he rises on his hind legs, strikes the air with the fore hooves, comes down and lifts his head"""
    g_ = key(u, (0, 0), (.12, -.14), (.40, 1), (.58, .96), (.78, 0), (1, 0)); la = bump(u, .74, .82, .96); A = 38 * g_; p.move('hips', 0, .10 * max(g_, 0) + .06 * min(g_, 0), -.10 * max(g_, 0) + .05 * min(g_, 0) - .04 * la); p.rot('hips', -A); p.rot('chest', -5 * g_ + 4 * la); p.rot('neck1', 12 * g_ + 8 * la); p.rot('neck2', 8 * g_); p.rot('head', 14 * g_ - 10 * bump(u, .80, .92, 1.0)); p.rot('jaw', 14 * bump(u, .30, .45, .70)); b.tail_(p, u, 6, 26 * g_, .1, 2); chime(p, u, 0, 1.6, 3); [p.rot(n, 24 * g_) for n in ('bellL', 'bellM', 'bellR')]; c = max(g_, 0)
    Sh = b.where(p, 'chest') - b.J['chest']; w1, w2 = S(u * 3.1, .1), S(u * 3.1, .55); b.legs(p, {'fL': dict(y=(-.34 - .10 * w1) * c + Sh[1] * .8 * c, z=(.62 + .13 * w1) * c, q=(62 - 22 * w1) * c, r=52 * c, s=.3, k=.2), 'fR': dict(y=(-.22 - .10 * w2) * c + Sh[1] * .8 * c, z=(.56 + .13 * w2) * c, q=(74 - 22 * w2) * c, r=62 * c, s=.3, k=.2), 'hL': dict(y=-.06 * c, s=0), 'hR': dict(y=.10 * c, s=0)})
b.clip('cast', 1.2, greet, False)
deliver(b, 'mount_moonstag')
