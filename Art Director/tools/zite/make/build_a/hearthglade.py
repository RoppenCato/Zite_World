"""Hearthglade: the first place a player sees. A woodland camp of foresters and herb women: colourful tents, a great fire, tree houses, lanterns."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from craft import _nrm
FL = ('pink', 'yellow', 'white', 'violet')
def bell(r0, h, wall, n, cols, open_=(), hem=.16, tip=(0, 0), k=.75, sag=.07, flare=1.08, back=None, porch=None, valance=None, seams='cream'):
    """a round tent: a hollow cone over a low wall. open_: which strips of the wall are left out; porch: (lift, reach): the front eaves drawn out and up on poles"""
    C_ = Cone(r0, wall, h, eave=.30, k=k, tip=tip, ph=-math.pi / 2 - math.pi / n); S0 = C_.S(); L = []
    def S(u, v):
        p = S0(u, v)
        if porch: d = (np.asarray(u, float) * n - .5 + n / 2) % n - n / 2; g = np.exp(-(d / 1.15) ** 4) * np.clip(np.asarray(v, float), 0, 2) ** 2.2; p = p + np.stack([0 * g, -porch[1] * g, porch[0] * g], -1)
        return p
    for i in range(n): L.append(gore(S, i / n, (i + 1) / n, .03, 1, cols[i % len(cols)], sag, 3, 6, hem=hem * .6, trim=SUNF[0], back=back))
    if seams: L += [seam(S, i / n, col=seams) for i in range(n)]
    W = lambda u, v: np.stack([np.cos(np.asarray(u) * TAU + C_.ph) * r0 * (1 + (flare - 1) * np.asarray(v)), np.sin(np.asarray(u) * TAU + C_.ph) * r0 * (1 + (flare - 1) * np.asarray(v)), wall + .02 - (wall + .12) * np.asarray(v)], -1)
    for i in range(n):
        if i not in open_: L.append(gore(W, i / n, (i + 1) / n, 0, 1, cols[(i + 1) % len(cols)], .04, 2, 3, ref=(0, 0, .5), back=back))
    T = np.linspace(0, 1, n * 2 + 1); L += tongues(S(T, T * 0 + 1.0), .24, valance or (cols[0], SUNF[0])); return L, S, W
def patch(S, u, v, w, h, col, off=.04, ref=None):
    """a patch sewn on a cloth surface"""
    a, b = np.array([u]), np.array([v]); p = S(a, b)[0]; N = _nrm(S, a, b, ref)[0]; return at(crisp(slab(rrect(w, h, .07), .03, .008, col), 40), p + N * off, aim(S(a, b - .02)[0] - p, N))
def edge(S, u, v=1.0): return S(np.array([float(u)]), np.array([float(v)]))[0]
@make('tent_a')
def _():
    n = 12; L, S, W = bell(1.72, 3.05, 1.0, n, (CORAL[0], CREAM), (0, 1, n - 1), tip=(.12, .05), porch=(.92, .55), back='#ffd9b8')
    L += [post(3.25, .06, HONEY, 6, 1, .3, 'ball')]
    for u, s in ((-.75, -1), (1.75, 1)): e = edge(S, u / n, .98); L += [board([(e[0], e[1], -.3), (e[0], e[1], e[2] + .12)], .085, .085, HONEY, (0, 1, 0), 2, 3, .2), ball((e[0], e[1], e[2] + .16), .07, SUNF[0], 6, 4)] + guy((e[0], e[1], e[2]), (e[0] + s * .75, e[1] - .55, 0)); w = W(np.array([(u + (.35 if s < 0 else .65 - .0)) / n]), np.array([0.0]))[0]
    a, b = edge(W, 2 / n, 0), edge(W, -1 / n, 0)
    for q, s in ((a, 1), (b, -1)): L += curtain((q[0], q[1], 1.42), (s * .03, q[1] - .62, 1.78), (q[0] * 1.02, q[1], .02), (s * .05, q[1] - .4, .02), (CORAL[1], CREAM)[s < 0], .55, .20, .34, 2, .08, (0, -1, 0), hem=SUNF[0], back='#ffd9b8')
    L += [q for d in (150, -150, 95, -95) for q in guy(edge(S, (d + 180 / n) / 360, .97), (math.sin(math.radians(d)) * 2.5, -math.cos(math.radians(d)) * 2.5, 0))]
    L += put(rug(1.9, 1.9, (VIO[0], SUNF[0], CREAM)), (0, -.75, 0)) + bedroll(1.75, .8, 'turquoise', 'cream', (.45, .55, .02), 70) + [cushion(.5, .28, 'violet', (-.75, .25, .02)), cushion(.42, .24, 'rose', (-.85, -.35, .02))] + put(lantern('house', .44), (0, -.55, 2.12))
    L += put(posy(.9, .45, .34, FL, 9, 3), (1.45, -1.45, 0)) + put(posy(.7, .4, .28, FL, 7, 4), (-1.55, -1.35, 0)); return done({'tent_a': L, 'cloth': [pennon((.10, .04, 3.32), 1.0, .42, 'turquoise', (1, .2, 0), 1)]})
@make('tent_b')
def _():
    L = []; zr = 2.55; D = 3.4; X = 1.75; SS = []
    for s in (-1, 1):      # a ridge tent, its cloth hanging in a bow from the ridge pole
        P = Prof(D, [(0, zr), (.42 * s, zr - .82), (.98 * s, .85), (X * s, .02)], .15, .10, 0, True); S0 = P.S(); S = lambda u, v, S0=S0: S0(u, v)[..., [1, 0, 2]]; SS.append(S); m = 5; cols = (TURQ[0], TURQ[1], TURQ[0], TURQ[2], TURQ[0])
        L += [gore(S, i / m, (i + 1) / m, 0, 1, cols[i], .05, 3, 6, hem=.10, trim=SUNF[0]) for i in range(m)]
        for u, v, c in ((.32, .55, 'coral'), (.66, .36, 'yellow'), (.80, .74, 'violet')): L.append(patch(S, u, v, .5, .44, c, .05))
    for y in (-D / 2 - .06, D / 2 + .06): L += [log_((-1.62 * k, y - .04 * k, -.35), (.42 * k, y + .04 * k, 3.05), .062, HONEY, 3 + k, 7) for k in (1, -1)] + [pipe([(-.12, y - .10, zr), (.12, y - .10, zr + .08), (.12, y + .10, zr), (-.12, y + .10, zr + .08), (-.12, y - .10, zr)], .035, 5, 8, 'rope', ends=(None, None))]
    L += [log_((0, -D / 2 - .45, zr - .03), (0, D / 2 + .35, zr - .03), .07, HONEY, 8, 7)]; B = [gore(lambda u, v: np.stack([(np.asarray(u) - .5) * 2 * (np.interp(v, [0, .33, .68, 1], [0, .42, .98, X])), 0 * np.asarray(u) + D / 2 - .05, zr - (zr - .02) * np.asarray(v)], -1), 0, 1, 0, 1, TURQ[1], 0, 4, 5, ref=(0, 0, 1))]; L += B
    for s in (1, -1): L += curtain((s * .06, -D / 2 + .02, zr - .06), (s * .02, -D / 2 + .02, zr - .08), (s * X, -D / 2 + .05, .02), (s * -.1, -D / 2 - .25, .02), TURQ[2 if s > 0 else 1], .56, .34, .42, 2.2, .09, (0, -1, 0), hem=SUNF[0])
    L += [seam(P_, i / 5, 0, 1, .022, CREAM, 7) for P_ in SS for i in range(6)]
    L += put(rug(1.7, 2.4, (CORAL[0], CREAM, SUNF[0])), (0, -.55, 0)) + bedroll(1.8, .85, 'coral', 'cream', (-.45, .55, .02), 6) + put(lantern('globe', .42, SUNF[0]), (0, -1.0, zr - .05)) + [cushion(.5, .26, 'yellow', (.62, .8, .02)), cushion(.42, .24, 'violet', (.72, .25, .02))] + put([box((.5, .36, .34), .03, HONEY, at_=(0, 0, .17)), candle(.16, .035, 'cream', (0, 0, .34))], (.62, -.65, .02), (0, 0, 12))
    L += put(posy(1.0, .45, .36, FL, 10, 6), (-1.75, -1.55, 0)) + put(owl(k=.62), (0, -D / 2 - .25, zr + .05)); return done(L)
@make('tent_c')
def _():
    """a tent like a flower turned upside down"""
    L = []; n = 7; H = 2.95; g = rng(2)
    prof = lambda v: np.interp(v, [0, .10, .30, .55, .80, 1.0, 1.1], [.10, .34, .78, 1.32, 1.62, 1.98, 2.18]); zz = lambda v: np.interp(v, [0, .10, .30, .55, .80, 1.0, 1.1], [H, H - .10, H - .55, H - 1.30, H - 2.05, .40, .20])
    for i in range(n):
        a0 = -90 + 360 / n * i; up = i == 0
        def S(u, v, a0=a0, i=i, up=up):
            u, v = np.asarray(u, float), np.asarray(v, float); e = 2 * u - 1; w = np.clip(1.06 - np.abs(e) ** 3 * .20 * ss(.5, 1, v), 0, 2); vv = v * w; r = prof(vv) * (1 + .06 * (i % 2)) + .10 * (1 - e * e) * ss(.15, .7, v) + .16 * ss(.86, 1.05, vv); z = zz(vv) + .16 * ss(.88, 1.05, vv); t = ss(.28, 1.0, vv) * up; X_ = [.28, .6, 1.0, 1.1]
            r = r * (1 - t) + np.interp(vv, X_, [.74, 1.55, 2.55, 2.75]) * t; z = z * (1 - t) + np.interp(vv, X_, [H - .50, H - .82, H - .92, H - .86]) * t; A = np.radians(a0 + e * 360 / n * .62 * (1 - .22 * t)); return np.stack([np.cos(A) * r, np.sin(A) * r, z], -1)
        c = (ROSE[0], '#ff78b4')[i % 2]; s = gore(S, 0, 1, 0, 1, c, 0, 6, 8, .035, back='#ffc4dc', ref=(0, 0, 1)); q = s.p; d = np.hypot(q[:, 0], q[:, 1]); dye(s, '#fff0c0', ss(1.15, .3, d) * .85); dye(s, '#e0489a', ss(1.45, 2.1, d) * .55); L.append(s)
        L.append(pipe(S(np.full(6, .5), np.linspace(.05, .95, 6)) + unit(np.array([math.cos(math.radians(a0)), math.sin(math.radians(a0)), .5])) * .03, [.05, .03], 5, 7, '#ff5fa2'))
    for x in (-.62, .62): L += [board([(x * 1.1, -2.28, -.3), (x * 1.0, -2.2, 1.2), (x * .95, -2.12, 2.02)], .07, .07, 'leafdark', (0, 1, 0), 4, 1, .2), ball((x * .95, -2.12, 2.06), .08, 'yellow', 6, 4)]
    for i in range(6): a = i * 60 + 10; L.append(at(leaf(.95, .42, 'leaf', .75, .25, 5, 'lime', .4, 0, .03), (0, 0, H + .02), aim_flat(a, -4)))
    L += [pipe([(0, 0, H - .1), (.03, 0, H + .22), (.22, -.04, H + .45), (.42, 0, H + .38), (.40, 0, H + .22)], [.10, .08, .06, .045, .03], 7, 9, 'leafdark')] + [at(lantern('drop', .34, '#8ff0c8', seed=2, hang=0), (.40, 0, H + .24))]
    L += put(rug(1.8, 1.8, ('violet', 'lilac', 'cream')), (0, -.2, 0)) + [cushion(.6, .30, 'coral', (.55, .45, .02)), cushion(.5, .26, 'yellow', (-.55, .55, .02)), cushion(.46, .24, 'turquoise', (0, .85, .02))] + put([turn([(.18, 0), (.30, .12), (.26, .30), (.30, .34)], 8, 'copper'), glow(ball((0, 0, .32), (.24, .24, .06), '#a8ff9a', 8, 4), None, .1)], (-.1, .05, .02)) + put(lantern('globe', .36, '#ffd24a'), (0, 0, 1.75))
    L += put(posy(1.1, .5, .40, ('violet', 'white', 'yellow'), 12, 8), (-1.75, -.95, 0)) + put(posy(.8, .45, .34, ('violet', 'white', 'yellow'), 9, 9), (1.65, -1.15, 0)) + put(snail('violet', 1.6), (1.15, -1.75, .02), (0, 0, 30)); B = bent(L, lambda p: p + np.stack([.10 * np.clip(p[:, 2] / H, 0, 2) ** 2, 0 * p[:, 0], 0 * p[:, 0]], 1)); return done(B)
if __name__ == '__main__': run('town/hearthglade')
