"""The example of a four-legged foe: meadow_wolf."""
from zw import *; from rig import *; from four import *
OUT = args()[0]
b = Four(h=.86, long=.84, wide=.135, neck=(.24, .24), head=.34, tail=(.62, 4), leg=.62, thick=1.08, ear=.17); J = b.J; H, d = J['head'], b.hd
RU, CR, DK = '#d9713a', '#ffe9c4', '#7a3550'
body = b.flesh(2300, RU, chest=1.1, belly=.86, rump=.95, neck=1.05, legs=.95); p = body.p; n = body.normals()
dye(body, CR, ss(.05, -.55, n[:, 2]) * ss(.25, .45, p[:, 2]) * .95); dye(body, CR, ss(-.45, -.62, p[:, 1]) * ss(.62, .50, p[:, 2]) * ss(.38, .5, p[:, 2])); dye(body, DK, ss(.30, .10, p[:, 2]) * .85); dye(body, '#a8455a', ss(.80, .90, p[:, 2]) * ss(-.5, -.2, p[:, 1]) * .55)
f = b.snout(wide=1.02, nose=.50); [f.ell(H + V(.15 * x, -.40, .085) * d, V(.085, .07, .075) * d, .03 * d, cut=True) for x in (1, -1)]; f.limb(H + V(-.16, -.95, -.23) * d, H + V(-.10, -.45, -.20) * d, .018 * d, .018 * d, .03 * d, cut=True); f.limb(H + V(.16, -.95, -.23) * d, H + V(.10, -.45, -.20) * d, .018 * d, .018 * d, .03 * d, cut=True); f.limb(H + V(0, -1.05, -.225) * d, H + V(0, -.4, -.215) * d, .02 * d, .02 * d, .02 * d, cut=True)
head = blob(f, 1000, RU); q = (head.p - H) / d; dye(head, CR, np.maximum(ss(-.10, -.20, q[:, 2]), ss(.13, .22, np.abs(q[:, 0])) * ss(.12, -.02, q[:, 2]))); dye(head, DK, ss(.05, .0, np.abs(q[:, 0])) * ss(-.95, -.5, q[:, 1]) * .5); jw = ss(-.205, -.245, q[:, 2]) * ss(-.22, -.42, q[:, 1])
nose = at(ball((0, 0, 0), (.105 * d, .08 * d, .075 * d), 'ink', 8, 6), H + V(0, -1.17, -.09) * d); eyes = [eye(H + V(.150 * x, -.375, .075) * d, .066 * d, (x * .55, -1, .05), 'amber', 'cream', .42, 1.35, .45, DK, .24) for x in (1, -1)]
teeth = [horn([H + V(x, y, -.19) * d, H + V(x, y - .01, -.28) * d, H + V(x * .98, y - .02, -.35) * d], .030 * d, 5, 'cream', 3) for x, y in ((.105, -.93), (-.105, -.93))]; low = [horn([H + V(x, y, -.27) * d, H + V(x, y, -.17) * d], .022 * d, 5, 'cream', 3) for x, y in ((.085, -.86), (-.085, -.86))]
e = leaf(.62 * d, .42 * d, RU, -.10, .55, 5, DK, .36, 0, .05 * d); e = at(e, (0, 0, 0), R(-78, 0, 0)); E_ = at(e, J['earL'] + V(-.03 * d, .02 * d, -.05 * d), R(0, 18, 24)); dye(E_, CR, ss(-.02, .02, (E_.normals() @ V(.3, -1, 0))) * .4)
# the ruff and the back: broad locks
fl = lambda P_, N_: np.stack([N_[:, 0] * .25, np.full(len(P_), .85), np.full(len(P_), -.45)], 1)
fur = fur_on(body, 120, lambda P_: .10 + .10 * ss(-.15, -.45, P_[:, 1]), .078, fl, None, None, lambda P_, N_: ss(.42, .55, P_[:, 2]) * (.10 + 1.0 * ss(-.20, -.42, P_[:, 1]) * ss(-.80, -.62, P_[:, 1]) + .45 * ss(.82, .9, P_[:, 2])), 3, .42, 2)
W = b.smooth(body, b.weigh(body, but=('earL', 'earR', 'jaw', 'head') + tuple('tail%d' % i for i in (1, 2, 3, 4))), 3)
# the tail: a brush of locks round a core
T = [J['tail%d' % i] for i in (1, 2, 3, 4)] + [b.tip['tail4']]; core = pipe(T, [.040, .072, .098, .090, .03], 9, 9, RU, ends=('round', 'tip')); u = (core.p[:, 1] - T[0][1]) / (T[-1][1] - T[0][1]); dye(core, CR, ss(.70, .82, u)); core.n = None; tf = fur_on(core, 34, .16, .075, (0, .9, -.42), None, None, lambda P_, N_: ss(.05, .3, (P_[:, 1] - T[0][1])), 5, .45, 2); wt = b.weigh(core, ['hips'] + ['tail%d' % i for i in (1, 2, 3, 4)])
parts = [(body, W), (fur, W[:, fur.root]), (core, wt), (tf, wt[:, tf.root]), (head, b.share(head, {'head': 1 - jw, 'jaw': jw})), (nose, 'head'), *[(k, 'head') for k in eyes + teeth], *[(k, 'jaw') for k in low], (E_, 'earL'), (mirror(E_), 'earR')]
for l in LEGS: k = b.paw(l, DK, 1.12, 'cream'); parts.append((k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .02)))
b.one(parts, reach=.12)
b.idle(); b.walk(secs=.95); b.trot(); b.run(secs=.48); b.bite(); b.claw('attack2', .93); b.pounce('leap'); b.call('cast'); b.flinch(); b.fall()
b.save(OUT)
