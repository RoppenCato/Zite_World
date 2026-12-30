"""underclothes: linen shorts, and for her a band about the breast"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import *
def under(m):
    sex = m.sex; J = m.J; hem = .725 if sex == 'm' else .775; top = 1.040 if sex == 'm' else 1.020
    keep = lambda X, Y, Z: np.minimum(np.minimum(Z - hem - .010 * np.sin(np.arctan2(Y, np.abs(X) - .1) * 3), top - Z + .10 * Y), np.minimum(.30 - np.abs(X), np.abs(X) - .013 * ss(.875, .800, Z) + 2.0 * ss(.862, .885, Z) + .0005))
    def out(X, Y, Z): a = np.arctan2(Y - .01, np.abs(X) - .10); return .0085 + .0060 * ss(.90, hem, Z) + .0045 * np.sin(a * 7) * ss(.93, .80, Z) * ss(hem - .01, hem + .05, Z) + .0015 * ss(.03, .012, np.abs(Z - top + .030 - .10 * Y))
    s = B_shell(sex, out, 760 if sex == 'm' else 680, keep); q = s.p; band = ss(.034, .028, np.abs(top - q[:, 2] + .10 * q[:, 1]) ); streaks(s, '#d9bf94', 3, 2, 60, .40, .1, .35); dye(s, '#5f8fa0' if sex == 'm' else '#b8607c', band * .95); dye(s, '#fff6df', ss(hem + .020, hem + .012, q[:, 2]) * .7); P = [s]; W = [wear(m, s)]
    # the cord's bow
    y = float(q[(np.abs(q[:, 0]) < .03) & (np.abs(q[:, 2] - top + .03) < .02), 1].min()) - .004; k = V(0, y, top - .032)
    for x, dz in ((1, -.052), (-1, -.064)): P.append(pipe([k, k + V(x * .012, -.006, -.020), k + V(x * .018, -.001, dz)], .0042, 5, 4, 'cream')); W.append(m.share(P[-1], {'Hips': .7, 'Spine': .3}))
    P.append(ball(k, .0075, 'cream', 7, 5)); W.append(m.share(P[-1], {'Hips': .7, 'Spine': .3}))
    if sex == 'f':
        lo, hi = 1.222, 1.392; keep = lambda X, Y, Z: np.minimum(np.minimum(Z - lo - .05 * ss(.0, .08, Y), hi - .030 * ss(.02, .10, Y) - .018 * np.exp(-(X / .030) ** 2) - Z), np.where(np.abs(X) > .150, .168 - np.abs(X), 1))
        b = B_shell(sex, lambda X, Y, Z: .0075 + .003 * np.sin(Z * 240 + X * 14), 480, keep); streaks(b, '#d9bf94', 5, 0, 70, .4, .1, .3); q = b.p; dye(b, '#b8607c', np.maximum(ss(lo + .016, lo + .010, q[:, 2] - .05 * ss(.0, .08, q[:, 1])), 0) * .95); P.append(b); W.append(wear(m, b))
        for x in (1, -1):
            f = field(sex, False); g_ = lambda p: unit(np.array([f.at((p + e)[None])[0] - f.at((p - e)[None])[0] for e in np.eye(3) * .008])); K_ = [V(x * .088, -.088, 1.360), V(x * .086, -.082, 1.420), V(x * .082, -.050, 1.505), V(x * .080, .000, 1.556), V(x * .080, .050, 1.556), V(x * .084, .092, 1.480), V(x * .088, .086, 1.350)]; a = []
            for u in np.linspace(0, 1, 16):
                p = spline(K_, u)
                for _ in range(6): p = p + g_(p) * (.0100 - f.at(p[None])[0])
                a.append(p)
            st = lock(a, [.0140] * 5, [.0045] * 5, g_, 'linen', None, 15, .1, 4); P.append(st); W.append(wear(m, st))
    o = fuse(P); finish(o, ao=.7, reach=.06, ground=None); return o, np.concatenate(W, 1)
B_shell = shell
