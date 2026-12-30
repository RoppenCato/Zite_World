"""meadow_wolf: broad of head and heavy of ruff, russet with a plum saddle and a cream face; a clover flower has caught in its ruff.   meadow_wolf.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foe import *; from four import *
OUT = args()[0]
b = Four(h=.86, long=.86, wide=.165, neck=(.24, .18), head=.38, tail=(.56, 4), leg=.58, thick=1.20, ear=.13); J = b.J; H, d = J['head'], b.hd
RU, CR, DK, PL = '#b98f60', '#ffeccb', '#4c3d63', '#73607f'
b.pair('lid', 'head', H + V(.19, -.40, .10) * d); b.bone('tongue', 'jaw', H + V(0, -.62, -.20) * d); b.noskin |= {'lidL', 'lidR', 'tongue'}
# ---- the body
body = b.flesh(2300, RU, chest=1.10, belly=.90, rump=.98, neck=1.22, legs=1.15, muscle=1.1); p = body.p; n = body.normals()
dye(body, CR, ss(.10, -.50, n[:, 2]) * ss(.22, .42, p[:, 2]) * .95); dye(body, CR, ss(-.48, -.66, p[:, 1]) * ss(.74, .60, p[:, 2]) * ss(.34, .46, p[:, 2])); dye(body, CR, ss(-.10, -.45, n[:, 1]) * ss(.45, .0, n[:, 2]) * ss(-.40, -.52, p[:, 1])); dye(body, CR, ss(.30, .08, p[:, 2]) * .80); dye(body, PL, ss(.35, .85, n[:, 2]) * ss(.60, .72, p[:, 2]) * ss(-.52, -.36, p[:, 1]) * .85); spots(body, '#dcae68', 4, 7, .38, .10, ss(.35, .5, p[:, 2]) * ss(.72, .6, p[:, 2]) * .6)
# ---- the head: a broad skull, a square muzzle, a heavy brow
f = Field(H - V(.85, 1.25, .75) * d, H + V(.85, .62, .75) * d, .024 * d); f.ell(H + V(0, -.12, .04) * d, V(.45, .42, .37) * d); [f.ell(H + V(.25 * x, -.16, -.10) * d, V(.24, .28, .24) * d, .10 * d) for x in (1, -1)]
f.chain([H + V(0, -.34, -.02) * d, H + V(0, -.66, -.075) * d, H + V(0, -.88, -.085) * d], [.27 * d, .205 * d, .185 * d], .12 * d); f.ell(H + V(0, -.90, -.05) * d, V(.185, .13, .125) * d, .05 * d); f.chain([H + V(0, -.30, -.25) * d, H + V(0, -.60, -.29) * d, H + V(0, -.82, -.285) * d], [.19 * d, .145 * d, .115 * d], .05 * d)
[f.limb(H + V(.07 * x, -.50, .20) * d, H + V(.33 * x, -.33, .27) * d, .060 * d, .070 * d, .05 * d) for x in (1, -1)]; [f.ell(H + V(.225 * x, -.50, .075) * d, V(.11, .09, .10) * d, .03 * d, cut=True) for x in (1, -1)]; f.ell(H + V(0, -.86, -.220) * d, V(.50, .42, .026) * d, 0, cut=True)
head = blob(f, 1600, RU); q = (head.p - H) / d; ax = np.abs(q[:, 0]); dye(head, CR, np.maximum(ss(-.02, -.12, q[:, 2] - .10 * ss(-.45, -.8, q[:, 1])), ss(.28, .40, ax) * ss(.16, -.02, q[:, 2]))); dye(head, CR, np.exp(-(((ax - .17) / .07) ** 2 + ((q[:, 2] - .30) / .05) ** 2)) * (q[:, 1] < -.2) * .9); dye(head, PL, ss(.11, .0, ax) * ss(-.12, .06, q[:, 2]) * ss(-.9, -.55, q[:, 1]) * .75); dye(head, PL, ss(.28, .40, q[:, 2]) * ss(-.30, .0, q[:, 1]) * .6)
dye(head, '#7a2450', ss(.034, .024, np.abs(q[:, 2] + .220)) * ss(-.42, -.50, q[:, 1]) * ss(.0, .5, np.abs(head.normals()[:, 2]))); jw = ss(-.210, -.230, q[:, 2]) * ss(-.28, -.48, q[:, 1]); th = tree(head)
nose = at(ball((0, 0, 0), (.135 * d, .080 * d, .092 * d), '#3a2358', 10, 7), H + V(0, -1.03, .030) * d); ng = ball(H + V(-.045, -1.095, .085) * d, .028 * d, 'white', 6, 4); ng.a[:] = .3
face = []
for x in (1, -1):
    look = unit((x * .50, -1, .06)); P, _ = hit(th, H + V(.225 * x, -.50, .080) * d + look * 2, -look); c = P - look * .020; face += [(eye(c, .150 * d, look, 'amber', '#fff4d8', .46, 1, .5, None, 0, True, .80), 'head'), (lids(c, .150 * d, look, PL, .10, .16, roll=17 * x), 'lid' + ('L' if x > 0 else 'R'))]; s_ = 'lid' + ('L' if x > 0 else 'R'); b.head[s_] = b.bones[s_][1] if 0 else c; b.bones[s_] = ('head', c)
fang = lambda x, y, z0, z1, r, bn: face.append((horn([H + V(x, y, z0) * d, H + V(x * 1.02, y - .015, lerp(z0, z1, .55)) * d, H + V(x * .98, y - .005, z1) * d], r * d, 6, 'cream', 4), bn))
for x in (1, -1): fang(.125 * x, -.94, -.16, -.37, .042, 'head'); fang(.155 * x, -.78, -.17, -.29, .030, 'head'); fang(.155 * x, -.64, -.17, -.28, .028, 'head'); fang(.088 * x, -.86, -.28, -.13, .030, 'jaw')
tg = lock([H + V(0, -.45, -.235) * d, H + V(0, -.72, -.225) * d, H + V(0, -.84, -.24) * d], [.10 * d, .11 * d, .070 * d], [.022 * d] * 3, (0, 0, 1), '#ff7f9c', None, 5, .1, 6); face.append((tg, 'tongue'))
# ---- ears, small and wide apart; one with a notch
def ear(x, notch):
    o = [(-.13, 0), (.13, 0), (.15, .12), (.10, .27), (.0, .40), (-.10, .28), (-.15, .12)]; o = [(-.13, 0), (.13, 0), (.15, .12), (.12, .20), (.05, .22), (.09, .28), (.0, .40), (-.10, .28), (-.15, .12)] if notch else o; s = slab(np.array(o) * d, .055 * d, .018 * d, PL, .0, True, 1); s.p[:, 1] += .9 * s.p[:, 0] ** 2 / d; nn = s.normals(); dye(s, CR, ss(-.3, -.8, nn[:, 1]) * ss(.10, .05, np.abs(s.p[:, 0]) / d) * .8); s = crisp(s, 50); return at(s, H + V(.29 * x, .0, .29) * d, R(-8, 26 * x, 16 * x), 1.12)
# ---- fur: a ruff like a lion cub's, a crest along the back, breeches, cheeks
fl = lambda P_, N_: np.stack([N_[:, 0] * .35, np.full(len(P_), .80), np.full(len(P_), -.50)], 1)
ruff = lambda P_: ss(-.24, -.42, P_[:, 1]) * ss(-.86, -.70, P_[:, 1])
fur = fur_on(body, 150, lambda P_: .10 + .125 * ruff(P_), lambda P_: .070 + .036 * ruff(P_), fl, None, None, lambda P_, N_: ss(.40, .52, P_[:, 2]) * (.05 + 1.5 * ruff(P_) + .50 * ss(.80, .87, P_[:, 2])) + .9 * ss(.20, .32, P_[:, 1]) * ss(.42, .50, P_[:, 2]) * ss(.2, .6, N_[:, 1]), 3, .55, 2)
ck = fur_on(head, 24, .125, .078, lambda P_, N_: np.stack([np.sign(P_[:, 0]) * .75, np.full(len(P_), .75), np.full(len(P_), -.45)], 1), None, '#fff6dc', lambda P_, N_: ss(.28, .36, np.abs(P_[:, 0] - H[0]) / d) * ss(-.38, -.25, (P_[:, 1] - H[1]) / d) * ss(.16, .05, (P_[:, 2] - H[2]) / d), 7, .40, 2)
W = b.smooth(body, b.weigh(body, but=('earL', 'earR', 'jaw', 'head', 'lidL', 'lidR') + tuple('tail%d' % i for i in (1, 2, 3, 4))), 3)
# ---- the tail, a brush carried low, dark at its end
T = [J['tail%d' % i] for i in (1, 2, 3, 4)] + [b.tip['tail4']]; core = pipe(T, [.050, .086, .112, .098, .03], 9, 9, RU, ends=('round', 'tip')); u = (core.p[:, 1] - T[0][1]) / (T[-1][1] - T[0][1]); dye(core, PL, ss(.55, .78, u)); dye(core, CR, ss(.0, -.7, core.normals()[:, 2]) * ss(.8, .5, u) * .7); core.n = None; tf = fur_on(core, 34, .17, .085, (0, .9, -.42), None, None, lambda P_, N_: ss(.05, .3, (P_[:, 1] - T[0][1])), 5, .45, 2); wt = b.weigh(core, ['hips'] + ['tail%d' % i for i in (1, 2, 3, 4)])
# ---- the clover in the ruff
ro = V(.20, -.46, .90); i = int(((body.p - ro) ** 2).sum(1).argmin()); clo = [ball((0, 0, .055), (.036, .036, .034), 'pink', 9, 6, .10)] + [at(leaf(.055, .042, 'leaf', .15, .3, 3, 'lime', .55, 0, .004), (0, 0, .018), aim_flat(k * 120 + 20, 14)) for k in range(3)] + [pipe([(0, 0, -.06), (0, 0, .05)], .006, 5, 2, 'leafdark')]; clo = at(fuse(clo), body.p[i] + body.n[i] * .055 if body.n is not None else body.p[i], aim(unit(V(.8, -.35, .55))), 1.45)
parts = [(body, W), (fur, W[:, fur.root]), (core, wt), (tf, wt[:, tf.root]), (head, b.share(head, {'head': 1 - jw, 'jaw': jw})), (ck, 'head'), (nose, 'head'), (ng, 'head'), *face, (ear(1, False), 'earL'), (ear(-1, True), 'earR'), (clo, np.repeat(W[:, [i]], len(clo.p), 1))]
for l in LEGS: k = b.paw(l, CR, 1.22, '#5a3a66'); parts.append((k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .02)))
b.one(parts, reach=.12, ao=.7, low=.35)
# ================================================================ movements
def lid(p, k, x=0): p.rot('lidL', k); p.rot('lidR', k)
blink = lambda u, *t: sum(62 * bump(u, q - .02, q, q + .03) for q in t)
def idl(u, p, s): lid(p, blink(u, .18, .22, .71)); p.rot('jaw', 6 + 5 * S(u * 6) * (.5 + .5 * S(u))); p.rot('tongue', 3 * S(u * 6)); p.rot('head', 0, 10 * key(u, (0, 0), (.36, 0), (.44, 1), (.62, 1), (.70, 0), (1, 0)), 7 * key(u, (0, 0), (.36, 0), (.44, 1), (.62, 1), (.70, 0), (1, 0)))
b.idle(also=idl); b.walk(secs=.93, stride=.50, low=.02, head=6); b.trot(secs=.60); b.run(secs=.47, stride=.72, low=.03, lift=.17, also=lambda u, p, s: lid(p, 8))
b.bite(secs=.87, also=lambda u, p, s: lid(p, 18 * bump(u, 0, .3, .6))); b.claw('attack2', .93, also=lambda u, p, s: lid(p, 16 * bump(u, 0, .4, .8))); b.pounce('leap', .90, high=.62); b.call('cast', 1.6, also=lambda u, p, s: lid(p, 60 * key(u, (0, 0), (.25, .1), (.45, 1), (.78, 1), (1, 0)))); b.flinch(also=lambda u, p, s: lid(p, 55 * bump(u, 0, .2, .9))); 
def dead(u, p, s): a = key(u, (0, 0), (.25, .25), (.55, 1), (1, 1)); lid(p, 70 * key(u, (0, 0), (.1, .6), (.3, .2), (.6, 1), (1, 1))); p.rot('spine', 0, -6 * a); p.rot('chest', 0, -8 * a); p.rot('neck1', 0, -16 * a); p.rot('neck2', 0, -9 * a); p.rot('head', 0, -10 * a)
b.fall(also=dead); lay(b, 'death', 'hips', .06); part(b, 'windup', 'leap', 0, .23); part(b, 'leap', 'leap', .27, .93, True)
b.save(OUT)
