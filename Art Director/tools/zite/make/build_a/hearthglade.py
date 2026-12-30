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
    L += [log_((0, -D / 2 - .45, zr - .03), (0, D / 2 + .35, zr - .03), .07, HONEY, 8, 7)]; B = [gore(lambda u, v: np.stack([(np.asarray(u) - .5) * 2 * (np.interp(v, [0, .33, .68, 1], [0, .36, .88, X * .95])), 0 * np.asarray(u) + D / 2 - .05, zr - (zr - .02) * np.asarray(v)], -1), 0, 1, 0, 1, TURQ[1], 0, 4, 5, ref=(0, 0, 1))]; L += B
    for s in (1, -1): L += curtain((s * .06, -D / 2 + .02, zr - .06), (s * .02, -D / 2 + .02, zr - .08), (s * X, -D / 2 + .05, .02), (s * -.1, -D / 2 - .25, .02), TURQ[2 if s > 0 else 1], .56, .34, .42, 2.2, .09, (0, -1, 0), hem=SUNF[0])
    L += [seam(P_, i / 5, 0, 1, .022, CREAM, 7) for P_ in SS for i in range(6)]
    L += put(rug(1.7, 2.4, (CORAL[0], CREAM, SUNF[0])), (0, -.55, 0)) + bedroll(1.8, .85, 'coral', 'cream', (-.45, .55, .02), 6) + put(lantern('globe', .42, SUNF[0]), (0, -1.0, zr - .14)) + [cushion(.5, .26, 'yellow', (.62, .8, .02)), cushion(.42, .24, 'violet', (.72, .25, .02))] + put([box((.5, .36, .34), .03, HONEY, at_=(0, 0, .17)), candle(.16, .035, 'cream', (0, 0, .34))], (.62, -.65, .02), (0, 0, 12))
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
            r = r * (1 - t) + np.interp(vv, X_, [.74, 1.55, 2.55, 2.75]) * t; z = z * (1 - t) + np.interp(vv, X_, [H - .50, H - .74, H - .78, H - .80]) * t + .24 * (1 - e * e) * t; A = np.radians(a0 + e * 360 / n * .62 * (1 - .22 * t)); return np.stack([np.cos(A) * r, np.sin(A) * r, z], -1)
        c = (ROSE[0], '#ff78b4')[i % 2]; s = gore(S, 0, 1, 0, 1, c, 0, 6, 8, .035, back='#ffc4dc', ref=(0, 0, 1)); q = s.p; d = np.hypot(q[:, 0], q[:, 1]); dye(s, '#fff0c0', ss(1.15, .3, d) * .85); dye(s, '#e0489a', ss(1.45, 2.1, d) * .55); L.append(s)
        L.append(pipe(S(np.full(6, .5), np.linspace(.05, .95, 6)) + unit(np.array([math.cos(math.radians(a0)), math.sin(math.radians(a0)), .5])) * .03, [.05, .03], 5, 7, '#ff5fa2'))
    for x in (-.62, .62): L += [board([(x * 1.1, -2.28, -.3), (x * 1.0, -2.2, 1.2), (x * .95, -2.12, 2.02)], .07, .07, 'leafdark', (0, 1, 0), 4, 1, .2), ball((x * .95, -2.12, 2.06), .08, 'yellow', 6, 4)]
    for i in range(6): a = i * 60 + 10; L.append(at(leaf(.95, .42, 'leaf', .75, .25, 5, 'lime', .4, 0, .03), (0, 0, H + .02), aim_flat(a, -4)))
    L += [pipe([(0, 0, H - .1), (.03, 0, H + .22), (.22, -.04, H + .45), (.42, 0, H + .38), (.40, 0, H + .22)], [.10, .08, .06, .045, .03], 7, 9, 'leafdark')] + [at(lantern('drop', .34, '#8ff0c8', seed=2, hang=0), (.40, 0, H + .24))]
    L += put(rug(1.8, 1.8, ('violet', 'lilac', 'cream')), (0, -.2, 0)) + [cushion(.6, .30, 'coral', (.55, .45, .02)), cushion(.5, .26, 'yellow', (-.55, .55, .02)), cushion(.46, .24, 'turquoise', (0, .85, .02))] + put([turn([(.18, 0), (.30, .12), (.26, .30), (.30, .34)], 8, 'copper'), glow(ball((0, 0, .32), (.24, .24, .06), '#a8ff9a', 8, 4), None, .1)], (-.1, .05, .02)) + put(lantern('globe', .36, '#ffd24a'), (0, 0, 1.75))
    L += put(posy(1.1, .5, .40, ('violet', 'white', 'yellow'), 12, 8), (-1.75, -.95, 0)) + put(posy(.8, .45, .34, ('violet', 'white', 'yellow'), 9, 9), (1.65, -1.15, 0)) + put(snail('violet', 1.6), (1.15, -1.75, .02), (0, 0, 30)); B = bent(L, lambda p: p + np.stack([.10 * np.clip(p[:, 2] / H, 0, 2) ** 2, 0 * p[:, 0], 0 * p[:, 0]], 1)); return done(B)
@make('bigtent')
def _():
    n = 20; H = 4.75; z1 = 1.85; L = []; cols = (VIO[0], '#ffe9c4'); ph = -math.pi / 2 - math.pi / n; k = .62; drop = lambda v: (1 - k) * v + k * (1 - (1 - np.minimum(v, 1.0)) ** 2)
    def plan(u, m=1.0): a = np.asarray(u, float) * TAU + ph; x, y = np.cos(a), np.sin(a); q = (np.abs(x) ** 2.7 + np.abs(y) ** 2.7) ** (-1 / 2.7); return x * q * 3.6 * m, y * q * 2.75 * m, a
    def S(u, v):
        v = np.asarray(v, float); x, y, a = plan(u, 1.10); xr = np.clip(np.cos(a) * 2.4, -1.75, 1.75); zr = H - .42 * (1 - (xr / 1.75) ** 2); d = (np.asarray(u, float) * n - .5 + n / 2) % n - n / 2; g = np.exp(-(d / 2.1) ** 4) * np.clip(v, 0, 2) ** 2.2; return np.stack([xr + (x - xr) * v, y * v - .75 * g, zr - (zr - z1 + .16) * drop(v) + .75 * g], -1)
    def W(u, v): v = np.asarray(v, float); x, y, a = plan(u, 1.0 + .06 * v); return np.stack([x, y, z1 + .04 - (z1 + .14) * v], -1)
    for i in range(n): L.append(gore(S, i / n, (i + 1) / n, .02, 1, cols[i % 2], .07, 3, 6, hem=.08, trim=SUNF[0], back='#d9c0ff')); L.append(seam(S, i / n, col=SUNF[0], r=.03)); L += [gore(W, i / n, (i + 1) / n, 0, 1, cols[(i + 1) % 2], .04, 2, 3, ref=(0, 0, .5), back='#d9c0ff')] if i not in (0, 1, 2, n - 1, n - 2) else []
    T = np.linspace(0, 1, n * 2 + 1); L += tongues(S(T, T * 0 + 1.0), .30, (SUNF[0], VIO[1])); L.append(pipe([(-1.75, 0, H + .02), (0, 0, H - .40), (1.75, 0, H + .02)], .05, 5, 8, 'rope'))
    for x in (-1.75, 1.75): L += [post(H + .55, .085, HONEY, 7, 1, .3, 'onion')]; L[-1] = at(L[-1], (x, 0, 0)); L += [lock([(x + math.cos(a) * .05, math.sin(a) * .05, H + .10), (x + math.cos(a) * .5, math.sin(a) * .42, H - .55)], [.12, .22], [.03, .03], (math.cos(a), math.sin(a), .6), SUNF[0], None, 2) for a in np.arange(6) * TAU / 6 + .3]
    for u, s in ((-1.9, -1), (2.9, 1)): e = edge(S, u / n, .98); L += [board([(e[0], e[1], -.3), (e[0], e[1], e[2] + .16)], .11, .11, HONEY, (0, 1, 0), 2, 3, .2), ball((e[0], e[1], e[2] + .22), .10, SUNF[0], 7, 5)] + guy((e[0], e[1], e[2]), (e[0] + s * .95, e[1] - .5, 0)) + put(lantern('house', .46, seed=2), (e[0], e[1] - .16, e[2] - .10))
    a, b = edge(W, 3 / n, 0), edge(W, -2 / n, 0)
    for q, s in ((a, 1), (b, -1)): L += curtain((q[0], q[1], 1.95), (s * .1, q[1] - .75, 2.45), (q[0] * 1.03, q[1], .02), (s * .3, q[1] - .3, .02), VIO[1], .55, .20, .32, 2.5, .09, hem=SUNF[0], back='#d9c0ff')
    L += [q for d in (110, 145, -110, -145, 180) for q in guy(edge(S, (d + 180 / n) / 360, .97), tuple(np.array(plan((d + 180 / n) / 360, 1.32)[:2] + (0,), float)))]
    L += put(rug(4.6, 3.4, (CORAL[0], CREAM, TURQ[0])), (0, -.7, 0)) + put([box((2.4, .95, .10), .03, HONEY, at_=(0, 0, .80))] + [bx((.10, .80, .78), (x, 0, .39), DARK) for x in (-.9, .9)] + [at(turn([(.10, 0), (.17, .10), (.15, .10)], 8, c), (x, y, .85)) for x, y, c in ((-.7, -.15, 'coral'), (.1, .2, 'turquoise'), (.75, -.1, 'yellow'))] + [ball((-.15, -.15, .93), (.17, .17, .09), '#e8a35a', 8, 5)] + [candle(.22, .04, 'cream', (.42, .1, .85))], (.5, .7, .02), (0, 0, -4)) + [cushion(.6, .34, 'coral', (-1.5, .1, .02)), cushion(.55, .3, 'yellow', (-1.75, -.7, .02)), cushion(.55, .3, 'turquoise', (1.95, -.6, .02))]
    L += put(lantern('globe', .62, SUNF[0], hang=.5), (0, -.6, H - .75)) + put(lantern('globe', .42, '#ff8fc0', hang=.5), (-1.55, -.35, 3.1)) + put(lantern('globe', .42, '#5fe6dc', hang=.5), (1.55, -.35, 3.1)) + put(posy(1.4, .55, .42, FL, 14, 4), (-2.7, -2.85, 0)) + put(posy(1.2, .5, .38, FL, 12, 5), (2.95, -2.65, 0))
    return done({'bigtent': L, 'cloth': [pennon((-1.75, 0, H + .75), 1.25, .50, 'coral', (-1, -.25, 0), 1, SUNF[0]), pennon((1.75, 0, H + .75), 1.25, .50, 'turquoise', (-1, -.1, 0), 2, SUNF[0])]})
def lamps_under(r, z, angs, seed=0, kinds=('globe', 'house'), cols=('#ffb53a', '#ff8fc0', '#5fe6dc', '#ffe27a'), h=.40, c=(0, 0)): return [at(lantern(kinds[i % len(kinds)], h, cols[(i + seed) % len(cols)], hang=.15 + .12 * (i % 3)), (math.cos(math.radians(a)) * r + c[0], math.sin(math.radians(a)) * r + c[1], z)) for i, a in enumerate(angs)]
def ringrail(r, z, a0, a1, h=.95, seed=0, c=(0, 0), kind='x', gap=1.1): T = np.radians(np.linspace(a0, a1, max(5, int(abs(a1 - a0) / 18)))); return rail(np.stack([np.cos(T) * r + c[0], np.sin(T) * r + c[1], T * 0 + z], 1), h, HONEY, gap, seed, .045, kind)
@make('treehouse_a')
def _():
    P = [(0, 0, 0), (.15, .1, 3), (-.1, .15, 6.5), (.25, 0, 9.5), (.1, .1, 11.4)]; zf = 5.0; puffs = canopy(7.0, 5.0, 'round', 4, 7, z=8.9); L = [tree_(P, [.95, .74, .62, .46, .26], puffs, ('leafdark', 'leaf', 'leaf2'), 960, .78, 3, 'bark', 5)]; r = 2.65
    L += floor_(r, zf, seed=2); L += [board([(math.cos(a) * .55, math.sin(a) * .55, 3.1), (math.cos(a) * 1.4, math.sin(a) * 1.4, 3.9), (math.cos(a) * 2.35, math.sin(a) * 2.35, zf - .16)], .17, .17, HONEY, (-math.sin(a), math.cos(a), 0), 4, i, 0) for i, a in enumerate(np.arange(7) / 7 * TAU + .2)]
    rw = 1.52; H = [round_wall(rw, zf - .05, zf + 2.15, '#ffe9c4', 14, .07, 2)]; H += round_(door(1.05, 1.95, 'coral', HONEY, seed=1, planks=3), -90, rw + .02, zf); H += [q for a in (-22, 60, 160, 205) for q in round_(window(.66, .85, 'round', HONEY, None, FL if a in (-22, 205) else None, seed=a), a, rw * 1.04, zf + .72)]; H += hat(rw, zf + 2.1, zf + 4.7, TURQ, .62, .62, (.25, -.10), tile=.46, shape='leaf', seed=3, ball_=None, wave=(5, .07))
    H += [board([(math.cos(a) * rw * 1.03, math.sin(a) * rw * 1.03, zf), (math.cos(a) * rw * 1.09, math.sin(a) * rw * 1.09, zf + 1.1), (math.cos(a) * rw * 1.02, math.sin(a) * rw * 1.02, zf + 2.15)], .13, .10, HONEY, (math.cos(a), math.sin(a), 0), 2, 1, 0) for a in np.radians([-128, -52, 20, 110, 180])]; L += H
    a0, a1 = -188, -32; L += spiral(zf, r - .05, r + .95, a0, a1, seed=4); L += ringrail(r - .10, zf, -14, 312, seed=5); L += lamps_under(r - .02, zf - .28, (-120, -80, -48, 30, 100, 170), 1) + put(posy(.8, .32, .26, FL, 9, 3), (1.0, -r + .22, zf), (0, 0, 20)) + put(lantern('house', .46), (.62, -rw - .30, zf + 2.0))
    L += [mushroom(.42, .20, 'coral', seed=2)]; L[-1] = at(L[-1], (1.25, -.75, -.02)); L += put(owl('#b07ad8', .8), (-1.35, -2.35, zf + 1.0), (0, 0, -20)); q = put([ringed([(0, rrect(.42, .36, .04)), (.42, rrect(.42, .36, .04))], 'yellow')] + eyebrow(.7, .34, CORAL, 1, (0, .16, .42), .26, 2) + put(eyebrow(.7, .34, CORAL, 2, (0, 0, 0), .26, 2), (0, .16, .42), (0, 0, 180)) + [plate(arch(.15, .15, 8, 'ring'), 'ink', (0, -.185, .14))], (2.3, .95, 9.2), (0, 0, 20)); L += q + [pipe([(2.25, .95, 9.6), (2.2, .95, 11.0)], .02, 4, 1, 'rope')]
    return done(L, reach=1.3)
@make('treehouse_b')
def _():
    P = [(0, 0, 0), (-.25, .2, 2.6), (.1, .5, 5.2), (.75, .95, 7.6), (.4, 1.1, 10.2)]; zf = 5.0; c = (-.15, -.25); pf = [(q[0] + .4, q[1] + .6, *q[2:]) for q in canopy(6.8, 5.2, 'layers', 6, 4, z=8.7)]; L = [tree_(P, [.98, .76, .66, .5, .28], pf, ('#c65a9c', 'pink', '#ffd0e2'), 1150, .62, 7, 'barkviolet', 6)]; L += [branch((0, .2, 3.6), (-1, -.3, .8), 3.2, .32, 'barkviolet', .5, 3, 7, 0)]
    r = 2.55; L += floor_(r, zf, seed=3, c=c, col='#c98a52'); L += [board([(c[0] + math.cos(a) * .45, .2 + math.sin(a) * .45, 3.0), (c[0] + math.cos(a) * 1.4, c[1] + math.sin(a) * 1.4, 3.85), (c[0] + math.cos(a) * 2.25, c[1] + math.sin(a) * 2.25, zf - .16)], .17, .17, HONEY, (-math.sin(a), math.cos(a), 0), 4, i, 0) for i, a in enumerate(np.arange(6) / 6 * TAU + .5)]
    h = (-.45, .10); B = turn([(.95, zf + .02), (1.42, zf + .25), (1.62, zf + .85), (1.58, zf + 1.6), (1.40, zf + 2.15)], 14, '#e6a558'); streaks(B, '#ffd08a', 2, 2, 4, .4, .1, .6); streaks(B, '#b86c3a', 5, 2, 4, .3, .1, .5); H = [at(B, (h[0], h[1], 0))]      # an acorn one can live in
    H += round_(door(1.0, 1.95, 'violet', HONEY, seed=4, planks=3), -80, 1.60, zf + .02, h) + [q for a in (-10, 95, 190, -150) for q in round_(window(.62, .62, 'ring', HONEY, seed=a), a, 1.60, zf + .95, h)]
    cap = Prof(1, [(0, 0), (1, 1)]); g = Cone(1.45, zf + 2.2, zf + 3.85, .32, -.55, (.0, .0), h); S = g.S(); H += [deck(S, 16, 5, .16, v=(.04, 1)), shingle(S, 6, g.per(.40), ('#f0a03c', '#d9822e', '#ffba55'), 3, .09, 'soft', closed=True, odd=.05), pipe([(h[0], h[1], zf + 3.6), (h[0] + .05, h[1], zf + 4.1), (h[0] + .32, h[1] - .05, zf + 4.45)], [.20, .12, .13], 7, 5, HONEY)]
    T = np.linspace(0, 1, 25); H.append(pipe(S(T, T * 0 + .99) - [0, 0, .06], .11, 6, 24, '#c8702a', ends=(None, None))); L += H
    L += spiral(zf, r - .05, r + .95, 12, -136, seed=6, c=c); L += ringrail(r - .10, zf, 32, 206, seed=7, c=c) + ringrail(r - .10, zf, -118, 10, seed=8, c=c); L += lamps_under(r - .02, zf - .28, (-100, -60, -25, 60, 130, 200), 2, ('bell', 'globe'), ('#ffb53a', '#8ff0c8', '#ff8fc0'), .44, c) + put(cat('violet', 'cream', 1.0, look=-30), (-1.75, -1.55, zf + .02), (0, 0, 20)) + put(posy(.9, .34, .28, ('yellow', 'white', 'coral'), 9, 3), (.75, -2.35, zf), (0, 0, 22))
    L += put([turn([(.16, 0), (.20, .26), (.17, .26), (.14, .05)], 8, HONEY), pipe([(0, 0, .24), (0, 0, 3.6)], .02, 4, 2, 'rope')], (2.35, .95, 1.1)) + [board([(1.9, .6, zf + .0), (2.45, .97, zf - .25)], .10, .10, HONEY, (0, 0, 1), 1)]; return done(L, reach=1.3)
@make('bower')
def _():
    """woven of living branches: ribs that rise from the ground, twist and meet, grown over with leaves and blossom; a mossy seat within"""
    L = []; g = rng(5); rx, ry, H = 2.3, 1.85, 3.3; dome = lambda a, t: np.array([math.cos(a) * rx * math.cos(t * 1.42) ** .75, math.sin(a) * ry * math.cos(t * 1.42) ** .75 + .1, H * math.sin(t * 1.42) ** .9])
    n = 15
    for i in range(n):
        a = math.radians(-90 + 34 + (360 - 68) * i / (n - 1))
        for tw in ((.55, -.55) if i % 2 == 0 else (.18,)): L.append(pipe([dome(a, 0) - [0, 0, .5]] + [dome(a + tw * t, t) + g.normal(0, .03, 3) for t in (0, .25, .5, .75, 1.0)], [.10, .085, .07, .05, .035], 6, 9, ('barkviolet', 'bark', '#9a6a4c')[i % 3], ends=(None, 'tip')))
    for t in (.16, .34, .54): L.append(pipe([dome(math.radians(-90 + 34 + (292) * q), t) * [1.02, 1.02, 1] + V(0, 0, .07 * math.sin(q * 40)) for q in np.linspace(0, 1, 12)], .05, 5, 22, '#9a6a4c'))
    for s in (1, -1): L.append(pipe([(s * 1.38, -1.62, -.5), (s * 1.42, -1.68, .7), (s * 1.25, -1.66, 1.6), (s * .75, -1.55, 2.35), (s * -.1, -1.42, 2.72), (s * -.75, -1.25, 2.95)], [.16, .14, .12, .10, .07, .03], 7, 14, 'barkviolet', twist=120)); L += [pipe([(s * 1.42, -1.7, .5), (s * 1.75, -1.95, .85), (s * 1.62, -2.1, 1.15), (s * 1.45, -1.98, 1.1)], [.05, .04, .03, .02], 5, 8, 'barkviolet')]
    S = lambda u, v: np.array([dome(math.radians(-90 + 30 + 300 * a), 1 - b * .92) * [1.06, 1.06, 1.04] for a, b in zip(np.ravel(u), np.ravel(v))]); L += [turf(S, 680, ('leafdark', 'leaf', 'lime'), .46, 3, .08, .62, v=(0, .88), sway=.4, spread=.7, ref=(0, 0, 1), vpow=.62), turf(S, 120, ('#c65a9c', 'pink', '#ffd0e2'), .34, 6, .16, .8, v=(0, .5), sway=.4, spread=1.0, ref=(0, 0, 1), vpow=.7)]
    q = rng(8); a, b = q.uniform(0, 1, 46), q.uniform(0, .9, 46); P = S(a, b); L.append(blooms(P + unit(P - [0, 0, 1]) * .16, .17, ('pink', 'white', 'rose'), 3, unit(P - [0, 0, .8]), .3))
    L += [at(lantern(k, h, c, hang=l), p) for k, h, c, l, p in (('bell', .52, '#ffb53a', .35, (0, -.3, 2.95)), ('bell', .40, '#ff8fc0', .25, (-.75, -.1, 2.7)), ('bell', .40, '#8ff0c8', .3, (.8, .1, 2.65)))]
    o = lambda k, d=0: oval(3.3 * k, 1.15 * k, 16, 2.6, 0, (0, .85 + d)); m = ringed([(-.4, o(1.0)), (.30, o(1.02)), (.46, o(.96)), (.50, o(.7))], 'moss'); m.p[:, 1] -= .35 * (np.abs(m.p[:, 0]) / 1.5) ** 2; L += [wobble(m, .04, 1.5, 3), cushion(.5, .28, 'coral', (-.8, .55, .46)), cushion(.46, .26, 'violet', (.75, .55, .46)), cushion(.42, .24, 'yellow', (.15, .8, .47))]
    L += put(posy(1.0, .5, .42, ('pink', 'white', 'violet'), 12, 2), (-1.95, -1.55, 0)) + put(posy(.9, .5, .36, ('pink', 'white', 'violet'), 10, 3), (1.95, -1.6, 0)) + put(bird(k=1.1), (.15, -1.46, 2.86), (0, 0, 30)); return done(L, reach=.9)
@make('fireplace')
def _():
    L = []; g = rng(3); n = 13
    for i in range(n): a = i / n * TAU; L.append(at(rock((g.uniform(.55, .72), .46, g.uniform(.42, .60)), i + 2, ('stone', 'violetstone', 'warmstone')[i % 3], 70, 7, .08, moss='moss' if i % 4 == 1 else None, sink=.3, vox=.06), (math.cos(a) * 1.20, math.sin(a) * 1.20, 0), (0, 0, math.degrees(a) + 90)))
    L += [crisp(turn([(1.15, -.2), (1.12, .05), (.6, .13), (0, .15)], 12, '#5b3a55'), 60), glow(turn([(.72, .10), (.55, .17), (.25, .20), (0, .21)], 11, '#ff7a2a', bump=lambda A, z: .14 * np.sin(A * 5)), None, .05)]
    for i in range(7): a = i / 7 * TAU + .2; L.append(log_((math.cos(a) * .92, math.sin(a) * .92, .10), (math.cos(a + .25) * .10, math.sin(a + .25) * .10, .85 + .12 * (i % 3)), .105, 'bark', i, 7, 'palewood', seg=2))
    L += [log_((-.95, -.35, .20), (.55, -.75, .22), .11, '#9a6a4c', 11, 7, seg=2)]; L += put(fire(.70, 1.75, 4, 11), (0, 0, .28)); L += [glow(gem(.07, .05, 4, '#ffc23a', seed=i), None, .02) for i in range(0)]
    for s in (1, -1): L += [log_((s * 1.55, .15, -.45), (s * 1.45, .10, 2.05), .075, HONEY, 5 + s, 7), log_((s * 1.45, .10, 1.95), (s * 1.62, .06, 2.38), .05, HONEY, 6, 6, seg=1), log_((s * 1.45, .10, 1.95), (s * 1.26, .12, 2.36), .05, HONEY, 7, 6, seg=1)]
    L += [log_((-1.85, .08, 2.12), (1.85, .10, 2.10), .055, '#9a6a4c', 9, 7), pipe([(1.80, .10, 2.10), (2.0, .10, 2.10), (2.02, .10, 1.86), (2.15, .10, 1.84)], .035, 5, 6, HONEY)]
    k = lambda: [metal(turn([(.0, 0), (.20, .02), (.30, .16), (.29, .32), (.22, .40), (.25, .44), (.20, .44), (.18, .36)], 10), 'copper'), pipe([(-.24, 0, .42), (-.2, 0, .66), (0, 0, .76), (.2, 0, .66), (.24, 0, .42)], .018, 4, 8, 'darksteel'), glow(ball((0, 0, .38), (.19, .19, .05), '#ffd88a', 7, 4), None, .5)]
    L += put(k(), (.62, .09, 1.26)) + [ball((-.42, .09, 2.11), (.30, .15, .15), '#c8733a', 9, 6), horn([(-.12, .09, 2.11), (.06, .09, 2.13)], .045, 5, 'bone', 2), horn([(-.72, .09, 2.11), (-.86, .09, 2.12)], .05, 5, 'bone', 2)]
    return done(L, reach=.7)
@make('rope_bridge')
def _():
    """8 m along x between two landings; its ends lie at 0, the middle hangs .45 lower"""
    L = []; g = rng(2); Z = lambda x: -.45 * (1 - (x / 4) ** 2); n = 21
    for i in range(n): x = -3.9 + 7.8 * i / (n - 1); t = math.degrees(math.atan(.9 * x / 16)); L.append(bx((.31, 1.5 * g.uniform(.95, 1.06), .07), (x, g.uniform(-.03, .03), Z(x) - .035), tone(C((HONEY, '#c07c42', '#e0a45c')[i % 3]), g.uniform(.93, 1.07)), (g.uniform(-2, 2), -t, g.uniform(-2, 2))))
    X = np.linspace(-4, 4, 9)
    for s in (1, -1):
        L += [pipe([(x, s * .62, Z(x) - .10) for x in X], .035, 4, 10, 'rope', ends=(None, None)), pipe([(x, s * .80, Z(x) * 1.25 + 1.02) for x in X], .04, 5, 10, 'rope', ends=(None, None)), pipe([(x, s * .77, Z(x) * 1.1 + .52) for x in X], .025, 4, 10, 'rope', ends=(None, None))]
        L += [pipe([(x, s * .80, Z(x) * 1.25 + 1.02), (x, s * .66, Z(x) - .08)], .02, 4, 1, 'rope', ends=(None, None)) for x in np.linspace(-3.2, 3.2, 7)]
        for e in (1, -1): L += [log_((e * 4.0, s * .82, -1.2), (e * 4.02, s * .84, 1.30), .095, HONEY, 3 + s + e, 7, seg=2), pipe([(e * 4.0 + math.cos(a) * .115, s * .83 + math.sin(a) * .115, 1.0 + .012 * a) for a in np.arange(0, 13, .8)], .024, 4, 16, 'rope'), at(lantern('ball', .30, ('#ffb53a', '#ff8fc0')[s > 0], hang=.06), (e * 3.86, s * .72, 1.22))]
        L += tongues([(x, s * .81, Z(x) * 1.25 + 1.0) for x in np.linspace(-2.4, 2.4, 13)], .22, ('coral', 'yellow', 'turquoise', 'pink'), pointed=True)
    L += [bx((.34, 1.9, .16), (e * 4.0, 0, -.09), '#b06c3c') for e in (1, -1)]; L.append(mouse(k=1.1)); L[-1] = at(L[-1], (1.1, .55, Z(1.1)), (0, 0, 70)); return done(L, ground=None, reach=.5)
@make('lantern_string')
def _():
    L = []; cols = ('#ffb53a', '#ff8fc0', '#5fe6dc', '#ffe27a')
    for s in (1, -1): L += [pipe([(s * 4.0, 0, -.6), (s * 3.95, .02, 1.2), (s * 4.08, 0, 2.5), (s * 3.98, 0, 3.25)], [.09, .075, .06, .045], 5, 5, HONEY, ends=(None, 'round')), pipe([(s * 4.05, 0, 2.5), (s * 4.25, .02, 2.75), (s * 4.36, 0, 3.0)], [.04, .02], 4, 3, HONEY, ends=(None, 'tip')), blooms([(s * 4.0, -.10, .1), (s * 4.1, -.05, .25), (s * 3.9, -.1, .32)], .11, FL, 2, (0, -1, .4))]
    P = lambda t: np.array([-3.98 + 7.96 * t, 0, 3.12 - .85 * 4 * t * (1 - t)]); L.append(pipe([P(t) for t in np.linspace(0, 1, 7)], .022, 3, 10, 'rope', ends=(None, None)))
    for i in range(7): t = (i + .5) / 7; L.append(at(lantern('ball', (.40, .32, .36)[i % 3], cols[i % 4], hang=.05), P(t), (0, 0, i * 37)))
    return done(L, reach=.4, rays=10)
def bundle(p, l=.45, col='leaf', tip=None, seed=0, n=9, r=.05):
    """herbs tied and hung head down"""
    g = rng(seed); p = np.asarray(p, float); D = unit(np.stack([g.normal(0, .20, n), g.normal(0, .20, n), -np.ones(n)], 1)); s = leaves(np.tile(p, (n, 1)), D, unit(D * [1, 1, 0] + [0, -.6, .3]), .13, l * g.uniform(.8, 1.15, n), C(col), tip or col, sway=.25, seed=seed); o = [s, pipe([p + [0, 0, .10], p - [0, 0, .05]], [r * .5, r], 5, 1, 'rope')]
    if tip: o.append(leaves(p + D * l * .62, D, unit(D * [1, 1, 0] + [0, -.6, .3]), .10, l * .5, C(tip), sunny(C(tip), .6), sway=.3, seed=seed + 1))
    return o
@make('herb_rack')
def _():
    L = [log_((s * .92, 0, -.4), (s * .88, .04, 1.92), .06, HONEY, 3 + s, 7) for s in (1, -1)] + [log_((-1.12, 0, z), (1.12, .02, z + .03), .045, '#9a6a4c', int(z * 9), 6) for z in (1.80, 1.12)]
    K = [('leaf', 'violet'), ('leafdark', 'pink'), ('leaf2', 'yellow'), ('leaf', 'red'), ('teal', 'lilac'), ('leaf', 'white')]
    for i in range(6): a, b = K[i]; L += bundle((-.75 + i * .30, -.03, 1.74), (.46, .40, .50)[i % 3], a, b, i, 9)
    L += bundle((-.6, -.02, 1.06), .36, 'leaf2', 'orange', 9, 7) + bundle((.62, -.02, 1.06), .38, 'leafdark', 'violet', 10, 7) + [pipe([(-.30 + .06 * i, -.05 - .03 * (i % 2), 1.06 - .05 * i), (-.30 + .06 * i, -.07, .92 - .05 * i)], [.035, .01], 5, 2, 'red') for i in range(0)]
    L += [bx((1.7, .42, .06), (0, -.02, .50), HONEY)] + [bx((.08, .34, .06), (x, -.02, .45), DARK) for x in (-.8, .8)] + put([turn([(.09, 0), (.16, .08), (.17, .17), (.14, .17)], 8, 'coral'), glow(ball((0, 0, .15), (.13, .13, .04), 'lime', 7, 3), None, .35)], (-.52, -.03, .53)) + put([turn([(.07, 0), (.11, .06), (.11, .20), (.06, .26), (.07, .30)], 8, 'turquoise')], (-.12, .0, .53)) + put([lantern('jar', .26, '#a8ff9a', hang=0)], (.18, -.02, .79)) + put([turn([(.13, 0), (.19, .14), (.16, .14)], 8, 'rope'), blooms([(math.cos(a) * .08, math.sin(a) * .08, .16) for a in range(5)], .08, ('violet', 'yellow'), 2)], (.58, -.02, .53)); return done(L, reach=.4)
@make('log_bench')
def _():
    b = log_((-1.0, 0, .30), (1.0, .02, .32), .27, 'bark', 4, 12, 'palewood', seg=5); b.p[:, 2] = np.minimum(b.p[:, 2], .46 + .008 * np.sin(b.p[:, 0] * 9)); up = b.p[:, 2] > .445; b.n = None; b = crisp(b, 40); dye(b, '#f0c078', (b.p[:, 2] > .444) * 1.0); streaks(b, '#c98a48', 3, 0, 9, .35, .1, .5 * (b.p[:, 2] > .444)); L = [b] + [log_((x, -.02, -.35), (x * 1.02, .02, .22), .20, '#7a5548', int(x * 5) + 9, 8, seg=1) for x in (-.68, .66)]
    L += [log_((-.92, .24, .30), (-1.0, .40, .98), .05, HONEY, 2, 6), log_((.92, .24, .30), (.98, .42, .96), .05, HONEY, 3, 6), board([(-1.08, .36, .86), (0, .40, .94), (1.06, .38, .84)], .06, .22, HONEY, (0, 0, 1), 4, 3)] + [moss(lambda u, v: np.stack([-1 + .7 * np.asarray(u), -.05 - .24 * np.asarray(v), .44 - .22 * np.asarray(v) ** 2], -1), 26, 2, size=.2)] + [at(mushroom(.24, .11, 'red', seed=3), (1.12, -.12, 0)), at(mushroom(.15, .075, 'coral', seed=4), (1.24, .02, 0)), at(snail('turquoise', 1.0), (-.72, -.02, .47), (0, 0, 60))]; return done(L, reach=.4)
@make('gate')
def _():
    """the camp's gate: two trees grown into one arch. Way through 3.7 wide, 3.5 high"""
    L = []; puffs = [(-1.9, 0, 4.5, .95, .8, .62), (0, .1, 4.95, 1.25, .8, .62), (1.8, 0, 4.45, .95, .8, .6), (2.6, .1, 3.9, .6, .55, .45), (-2.65, 0, 3.95, .62, .55, .45), (.9, -.1, 4.95, .8, .7, .55)]
    for s in (1, -1): L += [trunk([(s * 2.25, 0, 0), (s * 2.12, .02, 1.6), (s * 2.2, 0, 2.8), (s * 1.5, 0, 3.95), (s * .2, 0, 4.42), (s * -.8, .05, 4.5)], [.30, .24, .22, .19, .13, .06], 9, 'bark', 4 + s, seg=16, flare=1.9), branch((s * 2.2, 0, 2.7), (s, .1, .9), 1.5, .13, 'bark', .3, 3)]
    L.append(crown(puffs, ('leafdark', 'leaf', 'leaf2'), 470, .50, 4, round_=False, sides=7)); L.append(blooms(np.array([(q[0] + math.cos(i * 2.4) * q[3] * .8, q[1] - q[4] * .85, q[2] + math.sin(i * 2.4) * q[5] * .7) for i, q in enumerate(puffs * 4)]), .16, FL, 3, (0, -1, .3)))
    o = np.array([(-1.25, .02), (-1.0, -.10), (1.0, -.06), (1.28, .06), (1.18, .50), (.95, .62), (-.98, .58), (-1.2, .46)]); flame_ = plate(np.array([(0, 0), (.13, .06), (.16, .18), (.09, .30), (.06, .22), (.0, .44), (-.08, .26), (-.12, .30), (-.16, .16), (-.12, .05)]), '#ff8a3a', (0, 0, .06)); f2 = plate(np.array([(0, .02), (.07, .07), (.05, .16), (0, .26), (-.06, .15), (-.07, .07)]), '#ffe27a', (0, -.006, .06)); L += put(sign(o, HONEY, .10, [glow(flame_, None, .35), glow(f2, None, .2)] + [plate(np.array([(0, 0), (.20, .05), (.34, .16), (.20, .17), (.06, .12)]) * [sd, 1], 'leaf', (sd * .30, 0, .16)) for sd in (1, -1)] + [plate(np.array([(0, 0), (.20, .05), (.34, .16), (.20, .17), (.06, .12)]) * [sd, .9], 'leaf2', (sd * .62, 0, .14)) for sd in (1, -1)], None, None, 2), (0, -.12, 3.50), (0, 0, 0)); L += [pipe([(x, -.10, 4.08), (x, -.05, 4.42)], .025, 4, 1, 'rope') for x in (-.9, .9)]
    L += [at(lantern(k, .48, c, hang=.25), (x, -.22, 3.72)) for x, k, c in ((-1.62, 'house', '#ffb53a'), (1.62, 'house', '#ffb53a'))] + [at(lantern('globe', .34, c, hang=.2), (x, -.1, 4.0 - .3 * abs(x) + .25)) for x, c in ((-2.75, '#ff8fc0'), (2.8, '#5fe6dc'))] + put(posy(1.3, .6, .50, FL, 14, 3), (-2.35, -.35, 0)) + put(posy(1.2, .6, .46, FL, 13, 4), (2.4, -.35, 0)) + [at(mushroom(.36, .17, 'red', seed=3), (1.80, -.45, 0)), at(squirrel(), (-1.05, -.05, 4.14), (0, 0, -30))]; return done(L, reach=.9)
def squirrel(col='#e07a3a', k=1.0): return at(fuse([pipe([(0, .03, 0), (0, .02, .12), (0, -.04, .24)], [.08, .10, .06], 7, 4, col), ball((0, -.07, .32), (.075, .085, .07), col, 7, 5), pipe([(0, .10, .03), (0, .22, .12), (0, .20, .34), (0, .28, .46), (0, .36, .40)], [.05, .10, .12, .09, .03], 7, 8, tone(C(col), .92, 1.1)), ball((0, -.08, .13), (.055, .05, .08), 'cream', 6, 4), ball((0, -.14, .20), (.035, .035, .05), '#a8683a', 6, 4)] + [horn([(x, -.05, .37), (x * 1.3, -.04, .47)], .025, 4, col, 2) for x in (-.04, .04)] + [ball((x, -.13, .34), .014, 'ink', 5, 3) for x in (-.045, .045)] + [pipe([(x, -.03, .22), (x * .5, -.13, .20)], .022, 4, 2, col) for x in (-.06, .06)]), (0, 0, 0), (0, 0, 0), k)
@make('palisade')
def _():
    L = []; g = rng(6); n = 9
    for i in range(n): x = -1.78 + 3.56 * i / (n - 1); h = 1.75 + .35 * math.sin(i * 1.9) + g.uniform(-.08, .12); r = .215; c = (HONEY, '#c07c42', '#dd9c55', '#b06c3c')[i % 4]; s = pipe([(x, 0, -.9), (x + g.uniform(-.03, .03), g.uniform(-.04, .04), h * .6), (x + g.uniform(-.05, .05), g.uniform(-.05, .05), h)], [r, r * .96, r * .9], 7, 3, c, ends=(None, 'tip')); s.p[-1, 2] += .14; streaks(s, sunny(C(c)), i, 2, 6, .4, .1, .6); streaks(s, dusky(C(c), .7), i + 5, 2, 6, .3, .1, .5); dye(s, 'palewood', ss(h - .02, h + .06, s.p[:, 2]) * .8); L.append(crisp(s, 45))
    L += [pipe([(-2.0, -.20, z), (0, -.24, z + .03), (2.0, -.20, z)], .045, 5, 6, 'rope') for z in (.55, 1.28)]
    L += climber([(1.6, -.22, 0), (1.3, -.26, .7), (.8, -.27, 1.2), (.1, -.25, 1.45)], (0, -1, .1), .55, 44, 4, ('pink', 'white'), 14, size=.22) + put(posy(1.1, .45, .36, FL, 10, 5), (-1.2, -.30, 0)); 
    q = put([ringed([(0, rrect(.30, .26, .04)), (.34, rrect(.30, .26, .04))], 'turquoise')] + [bx((.24, .40, .04), (s * .10, 0, .40), 'coral', (0, s * 38, 0)) for s in (1, -1)] + [plate(arch(.12, .12, 8, 'ring'), 'ink', (0, -.137, .14)), pipe([(0, -.12, .10), (0, -.22, .10)], .014, 4, 1, 'palewood')], (-.85, -.05, 1.86)); L += q + [at(bird(k=.9), (.95, 0, 2.18), (0, 0, 25))]; return done(L, reach=.5)
@make('totem')
def _():
    """bear, fox and owl, one on the other's shoulders"""
    L = []; body = lambda r0, r1, z0, z1, c, n=10: turn([(r0 * .94, z0), (r0 * 1.06, lerp(z0, z1, .2)), (r0 * 1.06, lerp(z0, z1, .55)), (r1 * 1.02, lerp(z0, z1, .88)), (r1 * .9, z1)], n, c)
    ey = lambda x, y, z, r, c, a=.12: [ball((s * x, y, z), (r * 1.25, r * .7, r * 1.3), 'cream', 8, 5) for s in (1, -1)] + [glow(ball((s * x * .97, y - r * .45, z), (r * .72, r * .5, r * .82), c, 7, 4), c, a) for s in (1, -1)]
    b = body(.46, .42, -.8, 1.02, '#b06a3c'); L += [b, ball((0, -.36, .50), (.24, .20, .17), '#e8b070', 9, 6), ball((0, -.55, .57), (.09, .06, .06), 'ink', 6, 4)] + ey(.19, -.40, .74, .085, 'amber') + [ball((s * .38, 0, .98), (.15, .10, .16), '#b06a3c', 8, 5) for s in (1, -1)] + [ball((s * .38, -.06, .98), (.09, .06, .10), 'coral', 7, 4) for s in (1, -1)] + [pipe([(s * .47, -.05, .55), (s * .52, -.28, .30), (s * .26, -.48, .20)], [.12, .11, .10], 7, 4, '#9a5634') for s in (1, -1)]
    f = body(.38, .34, 1.02, 1.86, 'orange'); L += [f, horn([(0, -.24, 1.36), (0, -.46, 1.30), (0, -.60, 1.32)], .17, 7, 'cream', 4), ball((0, -.60, 1.33), .045, 'ink', 5, 4)] + ey(.16, -.32, 1.56, .075, 'lime') + [horn([(s * .26, 0, 1.74), (s * .34, -.02, 2.12)], .13, 5, 'orange', 3) for s in (1, -1)] + [lock([(s * .34, .05, 1.2), (s * .62, .12, 1.25), (s * .66, .10, 1.62)], [.10, .13, .02], [.08, .10, .02], (0, -1, 0), 'orange', 'cream', 5) for s in (1,)]
    o = body(.32, .27, 1.86, 2.66, 'violet'); L += [o, ball((0, -.20, 2.08), (.20, .16, .20), 'lilac', 8, 5), horn([(0, -.27, 2.36), (0, -.42, 2.26)], .055, 5, 'amber', 2)] + ey(.13, -.24, 2.46, .10, 'cyan', .08) + [horn([(s * .18, 0, 2.58), (s * .30, -.02, 2.92)], .09, 5, 'violet', 3) for s in (1, -1)] + [lock([(s * .28, 0, 2.42), (s * .62, .05, 2.60), (s * 1.0, .12, 2.52), (s * 1.18, .14, 2.36)], [.10, .26, .20, .03], [.06, .07, .05, .02], (0, -.4, 1), '#7a48d0', 'turquoise', 7) for s in (1, -1)]
    L += [pipe([(math.cos(a) * r, math.sin(a) * r, z) for a in np.linspace(0, TAU, 11)], .04, 5, 12, c) for r, z, c in ((.42, 1.03, 'turquoise'), (.35, 1.87, 'coral'))] + [glow(at(rune(3, .20, .16, 'yellow'), (0, -.505, .02), (0, 0, 0)), None, .15)] + put(posy(1.0, .8, .28, FL, 10, 3), (0, -.10, -.02)); return done(L, reach=.5)
@make('banner')
def _():
    """a long camp banner on a bent pole; its cloth is the mesh `cloth`"""
    L = [pipe([(0, 0, -.7), (.04, 0, 1.8), (-.02, 0, 3.6), (.06, 0, 4.25)], [.085, .07, .055, .045], 7, 8, HONEY, ends=(None, 'round')), ball((.06, 0, 4.36), .11, SUNF[0], 8, 6), log_((-.05, -.02, 3.92), (1.02, -.03, 3.98), .04, '#9a6a4c', 3, 6)] + [at(leaf(.42, .20, 'leaf', .2, .2, 3, 'lime', .4, 0, .02), (.06, 0, 4.28), aim_flat(a, 18)) for a in (30, 150, 270)] + [pipe([(x, -.03, 3.98), (x, -.03, 3.88)], .02, 4, 1, 'rope') for x in (.2, .55, .9)] + [at(lantern('globe', .34, '#ffb53a'), (-.16, -.02, 3.62))] + [pipe([(0, 0, 3.55), (-.18, 0, 3.66)], .025, 4, 1, HONEY)] + put(posy(.7, .5, .30, FL, 8, 3), (0, -.05, 0))
    c = banner(.92, 2.35, TURQ[1], SUNF[0], 2, .05, 'swallow', n=7, m=9); f = plate(np.array([(0, 0), (.13, .06), (.16, .18), (.09, .30), (.06, .22), (.0, .44), (-.08, .26), (-.12, .30), (-.16, .16), (-.12, .05)]) * 1.25, '#ff8a3a'); lv = [plate(np.array([(0, 0), (.16, .02), (.30, .14), (.16, .15), (.04, .10)]) * [s, 1] * 1.1, 'cream', (0, 0, -.12)) for s in (1, -1)]; E = put([f] + lv, (0, -.085, -1.25)); E2 = put(E, (0, 0, 0), (0, 0, 180)); 
    for q in E + E2: q.w[:] = .20
    return done({'banner': L, 'cloth': put([c] + E + E2, (.55, -.03, 3.88))}, reach=.5)
if __name__ == '__main__': run('town/hearthglade')
