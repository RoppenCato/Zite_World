"""Rime: a castle of ice and pearl, beautiful and sad. Everything here was a fountain once, in the moment the cold came: basins, curtains of water, jets that never fell. Violet light lives inside; in the court they still dance."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from craft import _nrm
from stiltmere import hoop, lock, twice
from mistveil import spandrel
from emberhall import shut_eye, turn_to
from zw import spline
PEARL, PINK, LILAC, ICE, DEEP, VIO, GL_, SIL = '#d6e9ff', '#ffc2e2', '#a8bcff', '#a0e2ff', '#4a8af0', '#a05cf6', '#d8a8ff', '#c8d4f0'
def pearl(s, seed=0, k=1.0):
    """frosted glass: pale blue, a breath of rose here and there, deeper blue in what looks down"""
    p = s.p; n = s.normals(); q = noise(p[:, 0] * .35 + seed, p[:, 1] * .35, p[:, 2] * .28); paint_(s, PEARL); dye(s, PINK, ss(.56, .74, q) * .85 * k); dye(s, ICE, ss(.56, .32, q) * .85 * k); dye(s, LILAC, ss(.1, -.8, n[:, 2]) * .9); s.a[:] = .84; s.n = None; return s
def icy(s, a=.62, lo=DEEP, hi='#eafaff', z0=None, z1=None):
    """ice: deep below, bright above, some light of its own"""
    z = s.p[:, 2]; z0, z1 = z.min() if z0 is None else z0, z.max() if z1 is None else z1; t = ss(z0, z1, z); paint_(s, ICE); dye(s, lo, (1 - t) * .75); dye(s, hi, ss(.55, 1, t) * .9); s.a[:] = a; return s
def drops(c, r, z, l, n, seed=0, a=.66, sy=1.0, arc=(0, TAU), side=None, r2=None):
    """a curtain of water that froze as it fell: from a lip of radius r at height z, down l, its hem in points"""
    g = rng(seed); full = abs(arc[1] - arc[0] - TAU) < 1e-6; m = 2 * int(n * 1.5); A = np.linspace(arc[0], arc[1], m + (0 if full else 1), endpoint=not full); k = len(A); q = np.where(np.arange(k) % 2 == 0, np.where(g.rand(k) < .4, g.uniform(.85, 1.35, k), g.uniform(.35, .70, k)), g.uniform(.14, .26, k)); r2 = r if r2 is None else r2; R_ = lambda f, t: np.stack([c[0] + np.cos(A) * f, c[1] + np.sin(A) * f * sy, z - l * t], 1); P = np.stack([R_(r * .94, 0 * q - .02), R_(r + .06 * np.cos(np.arange(k) * math.pi), 0 * q + .04), R_(lerp(r, r2, .4) - .05 + .10 * np.cos(np.arange(k) * math.pi), q * .45), R_(r2 - .10 + 0 * q, q)]); s = loft(P, ICE, (False, False), full); s = turn_to(s, np.tile(np.stack([np.cos(A), np.sin(A), 0 * A], 1), (4, 1))[:len(s.p)]); t = np.repeat([0, .1, .5, 1.0], k); paint_(s, '#e4f8ff'); dye(s, ICE, ss(.05, .5, t)); dye(s, DEEP, ss(.55, 1.0, t) * .55); s.a[:] = a; s.n = None; return crisp(s, 60)
def jet(p, h, r, n=7, seed=0, th=.16, a=.55, core=True, spin=0.0, sy=1.0, kw=2):
    """water that leapt and stopped: arcs that rise, open and hang; one straight in the middle"""
    g = rng(seed); p = np.asarray(p, float); L = []
    for i in range(n): b = i / n * TAU + spin + g.uniform(-.12, .12); c, d = math.cos(b), math.sin(b) * sy; k, e = r * g.uniform(.82, 1.12), h * g.uniform(.72, .95); s = pipe([p, p + [c * k * .22, d * k * .22, e * .62], p + [c * k * .62, d * k * .62, e], p + [c * k * .95, d * k * .95, e * .80], p + [c * k * 1.05, d * k * 1.05, e * .48]], [th * 1.05, th * .9, th * .66, th * .45, th * .10], 4, 6, ICE, ends=(None, 'tip')); z = (s.p[:, 2] - p[2]) / h; q = np.minimum(np.arange(len(s.p)) // 4, 6) / 6.; paint_(s, ICE); dye(s, GL_, ss(.35, 0, q) * .8); dye(s, '#f2fcff', ss(.5, 1, z)); s.a[:] = a; L.append(s)
    if core: s = horn([p - [0, 0, .2], p + [0, 0, h * .5], p + [0, 0, h * 1.12]], th * 1.7, 6, ICE, 4); icy(s, a, VIO); L.append(crisp(s, 30))
    return L
def basin(c, r, z, seed=0, n=16, lobes=8, col=None, deep=.42, sy=1.0): s = turn([(r * .22, -r * deep), (r * .74, -r * deep * .48), (r, 0), (r * .97, r * .07), (r * .80, -.02 * r), (0, -.04 * r)], n, PEARL, bump=lambda A, q: .06 * np.cos(A * lobes) * ss(-r * deep, 0, q)); s = pearl(s, seed); i = np.arange(len(s.p)) // n; dye(s, ICE, (i >= 4) * .9); s.a[:] = np.where(i >= 4, .55, .84); return at(crisp(s, 50), (c[0], c[1], z), (0, 0, 0), (1, sy, 1))
def shaft(P, n=14, flutes=7, twist=.35, seed=0, seg=None, glow_z=()):
    """a slender fluted trunk through (height, radius), its flutes winding up"""
    P = np.asarray(P, float); m = seg or max(6, int((P[-1, 0] - P[0, 0]) / 1.4)); Z = np.linspace(P[0, 0], P[-1, 0], m + 1); R_ = np.interp(Z, P[:, 0], P[:, 1]); s = turn(list(zip(R_, Z)), n * 2, PEARL, bump=lambda A, z: .085 * np.cos(A * flutes + z * twist)); s = pearl(s, seed); q = np.cos(np.arctan2(s.p[:, 1], s.p[:, 0]) * flutes + s.p[:, 2] * twist); dye(s, '#8a6af0', ss(-.3, -1, q) * .55); s.n = None; return s
def slit(w=.7, h=2.6, seed=0, frame=True, bars=True):
    """a tall window with violet light, a pointed head"""
    o = arch(w, h, 7, 'point'); L = [pane(o, -.05, '#f4d0ff', '#8a3af0', .30, (0, h * .4))]; L += [pearl(rim(o, w * .22, .22, PEARL, 0), seed)] if frame else []; L += [bx((.06, .05, h * .9), (0, -.10, h * .45), PEARL)] if bars else []; return L
def flake(r, a=.3, col='#d8a8ff', y=-.06, th=.10):
    """a star of frost that glows, facing -y"""
    L = []
    for i in range(6): b = i / 6 * TAU + math.pi / 6; d = V(math.cos(b), 0, math.sin(b)); e = V(-d[2], 0, d[0]); L += [pipe([(0, y, 0), d * r + [0, y, 0]], [th * r * .85, th * r * .55], 3, 1, col, ends=(None, 'tip'))] + [pipe([d * r * k + [0, y, 0], d * r * (k + .22) + e * s * r * .24 + [0, y, 0]], [th * r * .6, th * r * .4], 3, 1, col, ends=(None, 'tip')) for k in (.38, .66) for s in (-1, 1)]
    for s in L: s.a[:] = a
    return L
def ftower(c, r, h, seed=0, tiers=((.45, 1.9), (.74, 1.55), (1.0, 1.3)), jh=6.0, wins=(), foot=1.7, n=14, jets=7, detail=1):
    """a tower that is a frozen fountain: r at its waist, h to its last basin, then its jet"""
    L = [at(shaft([(-1.5, r * foot * 1.15), (.4, r * foot), (h * .10, r * 1.18), (h * .45, r * .92), (h * .9, r * .60), (h, r * .72)], n // 2 + 2, 6, 2.6 / h, seed, 9 if detail else 6), (c[0], c[1], 0))]
    for i, (t, k) in enumerate(tiers): q = r * k; L += [basin(c, q, h * t, seed + i, 14 if detail else 8, 7), drops(c, q * 1.0, h * t + .02 * q, q * (1.05 + .25 * ((i + seed) % 2)), 9 if detail else 6, seed + i)]
    L += jet((c[0], c[1], h - .1), jh * (1 if detail else .55), r * 1.55, jets, seed, .16 * r ** .6, .55, bool(detail)); L += [] if detail else spire((c[0], c[1], h - .1), r * .52, jh * 1.15, seed)
    for a, z, w, l in wins: L += round_(slit(w, l, seed), a, np.interp(z, [0, h * .10, h * .45, h * .9], [r * foot, r * 1.18, r * .92, r * .60]) + .12, z, c)
    return L
def frostfoot(c, r, seed=0, n=18, h=.8): s = turn([(r * 1.35, -.3), (r * 1.2, h * .28), (r * 1.02, h * .8), (r * .9, h)], n, PEARL, bump=lambda A, z: .10 * np.cos(A * 7 + seed) * ss(h, 0, z)); return at(pearl(s, seed), (c[0], c[1], 0))
# ----------------------------------------------------------------
def spire(p, r, h, seed=0, n=6):
    """a sharp point of cut glass, a light deep inside it, small points about its foot"""
    L = []
    for i in range(4): a = i / 3 * TAU + seed; k = 1 if i == 0 else .46; o = V(0, 0, 0) if i == 0 else V(math.cos(a), math.sin(a), 0) * r * .85; t = V(0, 0, h * k) + o * (1.0 if i == 0 else 1.5); q = np.arange(n) / n * TAU + seed * .7 + i; R_ = lambda c, f: np.stack([c[0] + np.cos(q) * f, c[1] + np.sin(q) * f, 0 * q + c[2]], 1); s = loft(np.array([R_(o, r * k * .72), R_(lerp(o, t, .30), r * k), R_(t, .02)]), ICE, (False, True)); z = s.p[:, 2] / (h * k); paint_(s, ICE); dye(s, '#ffc4e6', ss(.35, 0, z) * .9); dye(s, '#f2fcff', ss(.4, 1, z)); s.a[:] = lerp(.34, .72, np.clip(z, 0, 1)); L.append(crisp(s, 15))
    return [at(q, p) for q in L]
@make('tower')
def _():
    c = (0, 0); L = ftower(c, 2.75, 19.5, 3, ((.34, 1.72), (.68, 1.32), (1.0, 1.02)), 8.6, [(a, z, .85, 3.0) for a, z in ((-90, 2.2), (-20, 3.6), (60, 2.4), (150, 3.8), (-125, 9.2), (-50, 10.0), (30, 9.0), (110, 10.2), (-90, 15.2), (0, 15.6), (90, 15.2), (180, 15.6))], 1.55, 18, 10); L += jet((0, 0, 6.6), 3.0, 4.9, 10, 5, .15, .55, False) + jet((0, 0, 13.2), 2.6, 3.9, 9, 8, .13, .55, False, .3)
    L += spire((0, 0, 19.3), 1.25, 8.4, 2) + [frostfoot(c, 4.3, 2, 22, 1.1)] + [q for i, a in enumerate((20, 75, 140, 205, 260, 320)) for q in shard((math.cos(math.radians(a)) * 4.7, math.sin(math.radians(a)) * 4.7), 1.5 + .7 * (i % 3), i, a)]; return done(L, reach=1.6)
def shard(p, h, seed=0, a=0, col=ICE, w=None):
    """a few points of ice out of the ground, leaning outward"""
    g = rng(seed); o = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); L = []
    for i in range(3): k = h * (1, .62, .45)[i]; b = V(p[0], p[1], 0) + V(-o[1], o[0], 0) * (0, .5, -.45)[i] * h * .45; r = (w or h * .16) * (1, .8, .7)[i]; t = b + o * k * .28 + V(0, 0, k) + V(-o[1], o[0], 0) * (0, .25, -.25)[i] * k; q = np.arange(5) / 5 * TAU + g.uniform(0, 1); R_ = lambda c, f: np.stack([c[0] + np.cos(q) * f, c[1] + np.sin(q) * f, 0 * q + c[2]], 1); s = ringed([(-.4, R_(b, r)[:, :2]), (k * .68, R_(lerp(b, t, .68), r * .78)[:, :2])], ICE, (False, False)); s = loft(np.array([R_(b - [0, 0, .4], r), R_(lerp(b, t, .66), r * .82), R_(t, .02)]), ICE, (False, True)); L.append(crisp(icy(s, .60, VIO if i else DEEP), 20))
    return L
@make('wall')
def _():
    """12 m of a wave that froze as it broke; it joins its like at both ends"""
    X = np.linspace(-6.02, 6.02, 25); w = lambda x: np.cos(x / 12.04 * TAU * 2); L = []
    pr = [(1.75, -2.0), (1.55, .2), (1.35, 3.5), (1.20, 6.5), (1.10, 8.4), (.75, 9.5), (.05, 10.1), (-.85, 10.25), (-1.65, 9.75), (-1.95, 8.95), (-1.62, 8.55), (-1.30, 8.95), (-1.05, 8.70), (-.95, 7.2), (-1.15, 4.0), (-1.45, .6), (-1.75, -2.0)]; up = np.array([ss(5, 10, z) for _, z in pr]); q = np.array([[(x, y * (1 + .05 * w(x) * (1 - u)), z + .42 * w(x) * u) for (y, z), u in zip(pr, up)] for x in X]); s = loft(q, PEARL, (True, True)); s = turn_to(s, s.p * [0, 1, 0] + [0, 0, .001]); s = pearl(s, 3, .8); z = s.p[:, 2]; m = len(pr); j = np.arange(len(s.p)) % m; lip = (j >= 4) & (j <= 11) & (np.arange(len(s.p)) < m * 25); dye(s, ICE, ss(7.6, 9.4, z) * .85); dye(s, '#f4fcff', ss(9.8, 10.5, z)); s.a[:] = np.where(lip, .70, .84); flute = np.cos(s.p[:, 0] / 12.04 * TAU * 12); dye(s, '#9a7af4', ss(.2, -1, flute) * ss(8.6, 7, z) * .30); L.append(crisp(s, 60)); g = rng(4)
    a = np.linspace(-6.0, 6.0, 33); k = np.where(np.arange(33) % 2 == 0, g.uniform(.8, 2.0, 33), .30); k[-1] = k[0]; zt = 8.95 + .42 * w(a); P = np.stack([np.stack([a, 0 * a - 1.88, zt + .1], 1), np.stack([a, 0 * a - 1.80, zt - k * .4], 1), np.stack([a, 0 * a - 1.70, zt - k], 1)]); d = loft(P, ICE, (False, False), False); d = turn_to(d, np.tile([0., -1, 0], (len(d.p), 1))); dd = twice_(d); L += [icy(x, .62) for x in dd]
    for x in (-4.5, -1.5, 1.5, 4.5): L += put(slit(1.15, 4.2, int(x + 9)), (x, -1.42, 1.5), (4.5, 0, 0)) + [q for q in on('b', slit(1.15, 4.2, 3), -x, 1.5, 1.55, 4.5)]
    for i, x in enumerate((-6.0, -3.0, 0, 3.0)): L += [at(shaft([(-1.5, .62), (.4, .52), (7.6, .30), (8.2, .38)], 5, 5, .5, i, 5), (x, -1.38, 0)), ball((x, -1.42, 8.42), .40, PINK, 9, 6)] + [at(shaft([(-1.5, .62), (.4, .52), (7.6, .30), (8.2, .38)], 5, 5, .5, i, 4), (x, 1.42, 0))]
    return done(L, reach=1.0)
def twice_(s): return twice([s])
@make('gate')
def _():
    """two swans whose brows touch over the way; their necks make a heart"""
    L = []
    for s in (-1, 1):
        c = (s * 5.9, 0); L += ftower(c, 1.95, 10.4, 4 + s, ((.62, 1.45), (1.0, 1.35)), .01, [(-90, 1.8, .8, 2.8), (90, 1.8, .8, 2.8), (-90, 7.2, .65, 1.8), (90, 7.2, .65, 1.8)], 1.42, 16, 0)[:-1] + [frostfoot(c, 2.6, s, 18, .9)]
        body = Field((2.0, -2.2, 9.8), (9.4, 2.2, 18.6), .16); body.ell((6.45, 0, 11.7), (1.85, 1.25, 1.15), .3); body.chain([(5.3, 0, 11.9), (4.55, 0, 12.9), (5.15, 0, 14.5), (5.0, 0, 16.2)], [.85, .52, .42, .36], .3); body.chain([(7.6, 0, 11.9), (8.7, 0, 12.6)], [.8, .15], .3); b = blob(body, 900, PEARL); b = pearl(b, s); b.p[:, 0] *= s; b.f = b.f if s > 0 else b.f[:, ::-1]; b.n = None; L.append(b)
        n = pipe([(s * 5.0, 0, 16.0), (s * 4.2, 0, 17.6), (s * 2.6, 0, 18.1), (s * 1.25, 0, 17.3), (s * .55, 0, 16.2)], [.40, .36, .33, .32, .36], 9, 14, PEARL); L += [pearl(n, 3), pearl(at(ball((0, 0, 0), (.50, .40, .66), PEARL, 10, 7), (s * .50, 0, 15.85), (0, s * 14, 0)), 4), horn([(s * .42, 0, 15.35), (s * .30, 0, 14.75), (s * .34, 0, 14.25)], .26, 7, '#ffb0d8', 4)] + [pipe([(s * .55 + s * .16 * t, y * .40, 15.92 - .10 * (1 - t * t)) for t in (-1, 0, 1)], .045, 4, 4, '#5a3a9a') for y in (-1, 1)] + [glow(ball((s * .60, y * .40, 15.45 - .0), (.07, .05, .13), ICE, 6, 5), None, .4) for y in (-1, 1)]
        for y in (-1, 1):
            for i, (a, l) in enumerate(((18, 4.4), (34, 5.0), (50, 5.2), (66, 4.6), (82, 3.6))): q = leaf(l, 1.15, PEARL, -.18, .12, 5, ICE, .60, 0, .10); q = pearl(q, i, .6); dye(q, '#d4f4ff', ss(l * .4, l, -q.p[:, 1])); q.a[:] = np.where(-q.p[:, 1] > l * .5, .72, 1.0); L.append(at(q, (s * (6.0 + .28 * i), y * (1.0 + .05 * i), 11.7 + .10 * i), R(0, 0, s * (90 + 8 * y * s)) @ R(-a, 0, 0) @ R(0, y * s * 62, 0)))
    o = arch(6.4, 9.0, 12, 'point', 4.0); w = rim(o, .75, 1.6, PEARL, .8, 0, .12, .8); L += [crisp(pearl(w, 5), 40)]; oi = o[2:]; P = np.stack([oi[:, 0], 0 * oi[:, 0], oi[:, 1]], 1); g = rng(4); k = np.where(np.arange(len(P)) % 2 == 0, g.uniform(.8, 1.6, len(P)), .25) * ss(3.4, 1.8, np.abs(P[:, 0])); T = np.linspace(-2.4, 2.4, 17); zt = np.interp(T, oi[::-1, 0], oi[::-1, 1]); k = np.where(np.arange(17) % 2 == 0, g.uniform(.7, 1.7, 17), .2); Q = np.stack([np.stack([T, 0 * T, zt + .15], 1), np.stack([T, 0 * T - .08, zt - k * .4], 1), np.stack([T, 0 * T, zt - k], 1)]); d = loft(Q, ICE, (False, False), False); L += [icy(x, .55) for x in twice_(d)]
    L += [crisp(pearl(box((7.6, 2.2, 1.1), .2, PEARL, at_=(0, 0, 10.35)), 6), 40)] + put(flake(1.05, .28), (0, -1.05, 10.3)) + put(flake(1.05, .28), (0, 1.05, 10.3), (0, 0, 180)) + [z for x in (-2.9, -1.5, 1.5, 2.9) for z in jet((x, 0, 10.8), 1.7, .8, 5, int(x * 3), .07, .55)]; return done(L, reach=1.3)
@make('keep')
def _():
    """the heart of Rime: one great fountain, seven small about it, a rose of frost over the door"""
    L = []; o = rrect(27, 21, 2.6, 5, 4); s = ringed([(-2.0, o * 1.03), (.55, o), (.95, o * .985), (1.0, o * .96)], PEARL); L.append(crisp(pearl(s, 2), 35)); S = ringed([(-.5, rrect(6.6, 2.6, .3)), (.30, rrect(6.6, 2.6, .3))], PEARL); L += [bx((6.8 - .5 * i, 3.4 - .8 * i, .34), (0, -10.6 - .2 * (2 - i) + .4 * i, .17 + .33 * i), (LILAC, PEARL, PINK)[i]) for i in range(3)]
    # the body: folds of frozen water between pearl ribs
    n = 48; A = np.arange(n) / n * TAU
    def ring(w, d, z, f, p=3.6): q = (np.abs(np.cos(A)) ** p + np.abs(np.sin(A)) ** p) ** (-1 / p); k = 1 + f * np.cos(A * 16); return np.stack([np.cos(A) * q * w * k, np.sin(A) * q * d * k, 0 * A + z], 1)
    b = loft(np.array([ring(11.3, 7.9, .8, .012), ring(10.6, 7.3, 7, .016), ring(10.2, 6.9, 12.6, .018), ring(10.9, 7.6, 13.6, .02), ring(10.9, 7.6, 14.1, .02), ring(9.8, 6.6, 14.5, .01)]), PEARL, (False, True)); b = pearl(b, 1); dye(b, '#8a6af0', ss(.2, -1, np.cos(np.arctan2(b.p[:, 1] / 7.6, b.p[:, 0] / 11.0) * 16)) * .30); L.append(crisp(b, 50)); q_ = lambda a: (abs(math.cos(a)) ** 3.6 + abs(math.sin(a)) ** 3.6) ** (-1 / 3.6)
    g = rng(6); m = 64; B = np.arange(m) / m * TAU; k = np.where(np.arange(m) % 2 == 0, g.uniform(1.0, 3.2, m), .5); e = np.array([q_(a) for a in B]); P = np.stack([np.stack([np.cos(B) * e * 11.0 * f, np.sin(B) * e * 7.7 * f, 14.17 - k * t], 1) for f, t in ((.985, 0), (1.04, .05), (1.025, .5), (1.0, 1.0))]); d = loft(P, ICE, (False, False)); d = turn_to(d, np.tile(np.stack([np.cos(B), np.sin(B), 0 * B], 1), (4, 1))); L.append(crisp(icy(d, .64), 60))
    c2 = loft(np.array([ring(6.6, 5.0, 14.2, .02, 2.6), ring(5.9, 4.5, 17, .025, 2.6), ring(5.4, 4.1, 20.4, .03, 2.6), ring(6.4, 4.9, 21.6, .03, 2.6), ring(6.4, 4.9, 22.0, .03, 2.6), ring(4.6, 3.5, 22.3, .01, 2.6)])[:, ::2], PEARL, (False, True)); L += [at(crisp(pearl(c2, 7), 50), (0, 1, 0)), at(drops((0, 0), 6.4, 21.9, 2.6, 16, 9, .64, .76), (0, 1, 0))]
    L += ftower((0, 1.0), 2.1, 28.0 - 0, 5, ((.90, 1.75), (1.0, 1.25)), 6.6, [(-90, 23.0, .8, 1.7)], 1.2, 16, 9)[1:] + [at(shaft([(21.8, 2.9), (24, 2.1), (27, 1.75), (28, 1.9)], 8, 6, .3, 4, 5), (0, 1, 0))]; L += jet((0, 1, 22.1), 3.6, 5.6, 8, 4, .17, .55, False, .2) + spire((0, 1, 27.9), .95, 6.2, 1)
    for i, (x, y, h, r) in enumerate(((-11, -7, 14.6, 1.75), (11, -7, 14.6, 1.75), (-11, 7, 17.2, 1.75), (11, 7, 17.2, 1.75), (-5.4, -4.9, 19.4, 1.15), (5.4, -4.9, 19.4, 1.15))): L += ftower((x, y), r, h, i + 1, ((.60, 1.45), (1.0, 1.35)) if i < 4 else ((.86, 1.4), (1.0, 1.25)), 4.6, [(-90, h * .30, .7, 2.6), (-90, h * .72, .6, 1.8)] if i < 2 else [(90 if i < 4 else -90, h * .80, .55, 1.6)], 1.45 if i < 4 else 1.0, 8, 4, 0)
    # the door, the rose, the tall windows
    y = -7.72; o = arch(4.0, 7.2, 12, 'point', 2.8); L += put([pane(o, -.40, '#f8dcff', '#6a2ae0', .30, (0, 2.6)), crisp(pearl(rim(o, .75, .75, PEARL, 0), 3), 40)] + [pipe([(s * x, -.46, 0), (s * x, -.46, z)], .08, 4, 1, LILAC) for s in (-1, 1) for x, z in ((.0, 7.0), (.95, 5.9))][1:] + [glow(ball((s * .28, -.52, 2.6), .16, '#ffb0e0', 7, 5), None, .4) for s in (-1, 1)], (0, y, 1.0)) + put(flake(1.75, .26, '#e4b8ff', -.10) + [crisp(pearl(hoop_f(2.0, .32), 5), 40)], (0, y + .28, 11.0)) + [q for x in (-8.0, -5.2, 5.2, 8.0) for q in put(slit(1.3, 6.4, 3), (x, y + .04, 2.6))]
    L += [q for x in (-5, 0, 5) for q in on('b', slit(1.2, 6.0, 3, True, False), x, 2.6, 7.62)] + [q for f in 'lr' for x in (-2.6, 2.6) for q in on(f, slit(1.2, 6.0, 3, True, False), x, 2.6, 11.05)] + put(slit(1.7, 4.0, 3), (0, -3.98, 15.6)) + [q for s in (-1, 1) for q in jet((s * 4.6, -9.3, 1.0), 2.6, 1.2, 6, 3, .09)] + [basin((s * 4.6, -9.3), 1.1, 1.55, 3, 12, 6) for s in (-1, 1)]; return done(L, reach=2.2)
def hoop_f(r, w, n=20): A = np.arange(n) / n * TAU; q = np.stack([np.stack([np.cos(A) * f, 0 * A + y, np.sin(A) * f], 1) for f, y in ((r - w / 2, .1), (r - w / 2, -.22), (r + w / 2, -.22), (r + w / 2, .1))]); s = loft(q, PEARL, (False, False)); return turn_to(s, s.p * 0 + [0, -1, 0])
@make('throne')
def _():
    """an empty throne before a fountain that froze as it bowed; on the seat somebody left a rose"""
    L = [crisp(pearl(turn([(5.35, -.6), (5.2, .22), (5.05, .30), (0, .30)], 30, PEARL, bump=lambda A, z: .012 * np.cos(A * 15)), 2), 35), crisp(pearl(turn([(4.25, .28), (4.2, .58), (4.08, .65), (0, .65)], 26, PEARL), 5), 35)]; r = hoop([(4.55, .305), (4.75, .33), (4.95, .305)], 30, VIO); r.a[:] = .30; L.append(r)
    for k, a in enumerate(range(-84, 85, 14)): t = math.radians(a); l = 8.1 * (1 - abs(a) / 170) * (1 if k % 2 == 0 else .82); P = [(math.sin(t) * .9, 1.5, .6), (math.sin(t) * 2.4, 1.75, .6 + l * .55), (math.sin(t) * 3.6, 1.35, .6 + l * .92), (math.sin(t) * 4.4, .55, .6 + l * .95), (math.sin(t) * 4.75, .10, .6 + l * .78)]; s = pipe(P, [.42, .40, .30, .18, .03], 6, 12, ICE, .55, (0, 1, 0), ends=(None, 'tip')); q = np.minimum(np.arange(len(s.p)) // 6, 12) / 12.; paint_(s, (ICE, GL_, '#ffc0ec')[k % 3]); dye(s, VIO, ss(.45, 0, q) * .85); dye(s, '#f6fdff', ss(.6, 1, q) * .8); s.a[:] = .50; L.append(s)
    L += [glow(ball((x, .8, z), r_, ('#ffc0ec', ICE, GL_)[i % 3], 7, 5), None, .4) for i, (x, z, r_) in enumerate(((-3.0, 5.6, .16), (2.7, 6.2, .13), (-1.4, 7.4, .12), (1.3, 7.7, .15), (3.7, 4.5, .11), (-3.9, 3.9, .12)))]
    # a seat like an open shell
    n = 11; A = np.linspace(-1.35, 1.35, n); rows = []
    for t in (0, .35, .7, 1.0): rows.append(np.stack([np.sin(A) * lerp(.55, 1.75, t) * (1 + .05 * np.cos(np.arange(n) * math.pi)), 1.15 + .10 * t - .55 * np.abs(np.sin(A)) ** 2 * t, 1.5 + np.cos(A * .92) * lerp(.0, 3.6, t) * (1 + .03 * np.cos(np.arange(n) * math.pi)) + .2 * t], 1))
    g = np.array(rows); bk = g + [0, .28, 0]; q = np.concatenate([g, bk[:, ::-1]], 1); mid = (g[-1] + bk[-1]) / 2 + (g[-1] - g[-2]) * .06; q = np.concatenate([q, np.concatenate([mid, mid[::-1]])[None]]); s = loft(q, PEARL, (True, False)); s = turn_to(s, np.where((np.arange(len(s.p)) % (2 * n) < n)[:, None], [0, -1, .1], [0, 1, 0])); s = pearl(s, 6); f = (np.arange(len(s.p)) % (2 * n)); dye(s, '#c89af8', ((f < n) & (f % 2 == 1)) * .6); L.append(crisp(s, 50)); L += [crisp(pearl(box((1.9, 1.7, .95), .16, PEARL, at_=(0, .45, 1.08)), 3), 40), cushion(1.55, .34, '#8a4ae8', (0, .35, 1.50))] + [pearl(pipe([(s_ * 1.02, 1.1, 1.75), (s_ * 1.12, .2, 2.15), (s_ * 1.10, -.45, 2.05), (s_ * 1.06, -.62, 1.70), (s_ * 1.04, -.40, 1.60)], [.20, .19, .18, .14, .08], 8, 10, PEARL), 2) for s_ in (-1, 1)] + [ball((s_ * 1.10, -.45, 2.28), .17, PINK, 8, 6) for s_ in (-1, 1)]
    L += [pipe([(-.35, .05, 1.86), (.05, .15, 1.90), (.42, .02, 1.88)], .02, 4, 3, '#5a9a8a'), at(petals(7, .17, .15, '#ff5a9a', 62, '#ff9ac8', '#ffd0e8', .2, 2, .1, 3), (.46, .02, 1.90), (50, 0, 60)), at(leaf(.16, .09, '#5a9a8a', .2), (.05, .15, 1.91), aim_flat(30, 10))] + [q for s_ in (-1, 1) for i, a in enumerate((-60, 5, 40)) for q in shard((s_ * 4.55 * math.cos(math.radians(a)), 4.55 * math.sin(math.radians(a))), 1.4 - .3 * i, i + 3 * (s_ > 0), a if s_ > 0 else 180 - a)]; return done(L, reach=1.0)
@make('arch')
def _():
    """two jets that meet over the way, a moon hung where they touch"""
    L = []
    for s in (-1, 1):
        c = (s * 3.3, 0); L += [at(shaft([(-1.5, 1.05), (.35, .92), (1.0, .66), (5.6, .52), (6.4, .60)], 6, 5, .5, s, 7), (c[0], 0, 0)), basin(c, 1.05, 6.6, s, 12, 6), drops(c, 1.05, 6.62, 1.2, 8, s + 3), frostfoot(c, .95, s, 14, .6)] + [q for z in (2.6,) for f, y in (('f', .62), ('b', .62)) for q in on(f, slit(.5, 1.9, 2, True, False), c[0] * (1 if f == 'f' else -1), z, y)]; P = [(s * 3.3, 0, 6.5), (s * 3.0, 0, 8.4), (s * 1.9, 0, 9.7), (s * .55, 0, 10.0), (-s * .7, 0, 9.3)]; t = pipe(P, [.44, .38, .30, .20, .04], 8, 14, ICE, ends=(None, 'tip'), bump=lambda t_, A: .08 * np.cos(A * 4 + t_ * 9)); L.append(icy(t, .60, VIO)); t = pipe([(s * 3.3, .1, 6.5), (s * 3.7, .1, 8.2), (s * 4.0, .1, 8.9), (s * 4.35, .1, 8.3)], [.26, .2, .13, .02], 6, 9, ICE); L.append(icy(t, .60, VIO))
        for y in (-1, 1): t = pipe([(s * 3.2, 0, 6.5), (s * 2.9, y * .5, 7.9), (s * 2.3, y * .95, 8.4), (s * 1.9, y * 1.15, 7.8)], [.20, .16, .10, .02], 5, 8, ICE); L.append(icy(t, .58, VIO))
    g = rng(3); X = np.linspace(-2.4, 2.4, 13); zt = np.interp(np.abs(X), [.0, .55, 1.9, 3.0], [9.75, 9.85, 9.5, 8.3]); L += [icy(horn([(x, 0, z), (x, 0, z - l)], .10, 4, ICE, 2), .55) for x, z, l in zip(X, zt, g.uniform(.5, 1.3, 13)) if abs(x) > .5]
    m = [(math.cos(a) * .95, math.sin(a) * .95) for a in np.linspace(.75, TAU - .75, 14)] + [(math.cos(a) * .72 + .42, math.sin(a) * .72) for a in np.linspace(TAU - 1.15, 1.15, 12)]; k = slab(np.array(m), .30, .06, PEARL); L += [at(glow(pearl(k, 3), None, .55), (0, 0, 8.55), (0, 20, 0)), pipe([(0, 0, 9.8), (0, 0, 9.35)], .03, 4, 1, SIL), glow(ball((.30, 0, 8.45), (.16, .16, .24), '#f0c0ff', 8, 6), None, .28)]; return done(L, reach=.9)
@make('stairs')
def _():
    """5 wide, 4 up over 8 deep, a gentle way (27 degrees); its rails are waves"""
    L = []; n = 20
    for i in range(n): z = .2 * (i + 1); y0 = -4 + 8 * i / n; s = bx((4.3, 4.06 - y0, .205), (0, (y0 + 4.04) / 2, z - .1), (PEARL, '#efe2ff', PINK)[i % 3]); L.append(s)
    L += [bx((4.6, 8.0, 1.5), (0, .02, -.74), LILAC)]; r = [glow(bx((4.3, .05, .05), (0, -4 + 8 * i / n, .2 * (i + 1) - .035), VIO), None, .35) for i in range(0, n, 2)]; L += r
    for s in (-1, 1): Y = np.linspace(-4.3, 4.05, 17); h = (Y + 4) / 8 * 4 + .85 + .22 * np.sin(Y * 2.2); h[0] = .65; q = np.array([[(s * 2.62, y, -1.4), (s * 2.55, y, z - .15), (s * 2.40, y, z), (s * 2.24, y, z - .15), (s * 2.16, y, -1.4)] for y, z in zip(Y, h)]); w = loft(q, PEARL, (True, True)); w = turn_to(w, (w.p - [s * 2.4, 0, 0]) * [1, 0, 0] + [0, 0, .02]); L += [crisp(pearl(w, s + 3), 50), pearl(pipe([(s * 2.4, -4.1, .55), (s * 2.4, -4.75, .95), (s * 2.4, -4.95, 1.45), (s * 2.4, -4.6, 1.80), (s * 2.4, -4.25, 1.60), (s * 2.4, -4.35, 1.30)], [.30, .28, .25, .21, .17, .10], 8, 14, PEARL), 2), ball((s * 2.4, -4.5, 1.42), .16, VIO, 7, 5)]; L[-1].a[:] = .4; L += [icy(horn([(s * 2.40, y, h_ - .1), (s * 2.42, y - .1, h_ + k)], .13, 5, ICE, 3), .60, VIO) for y, h_, k in zip(Y[2::2], h[2::2], (.7, .5, .8, .5, .7, .5, .9, .6))]
    return done(L, reach=.7)
@make('column')
def _():
    L = [shaft([(-.6, 1.0), (.25, .92), (.7, .62), (4.5, .52), (7.6, .60), (8.2, .85)], 7, 6, .75, 3, 12), basin((0, 0), 1.0, 8.55, 2, 14, 7), drops((0, 0), 1.0, 8.58, 1.5, 9, 4), frostfoot((0, 0), .85, 3, 16, .5)] + jet((0, 0, 8.4), .95, 1.0, 7, 4, .07)
    for z in (2.0, 5.6): L.append(crisp(pearl(hoop([(.62, z - .16), (.76, z), (.62, z + .16)], 14, PEARL), 4), 40))
    v = [pipe([(math.cos(a + z * .125 * 1.0 * -1 + .26) * .56, math.sin(a - z * .125 + .26) * .56, z) for z in np.linspace(.9, 7.6, 12)], .045, 4, 14, VIO, ends=(None, None)) for a in np.arange(3) / 3 * TAU]
    for s in v: s.a[:] = .35
    return done(L + v, reach=.7)
@make('lamp')
def _():
    """a snowdrop as tall as a door; the light sits in its bell at (0, -.5, 3.0)"""
    P = [(0, 0, -.5), (.05, .10, .9), (-.05, .28, 2.1), (0, .15, 3.05), (0, -.22, 3.52), (0, -.48, 3.38)]; s = pipe(P, [.12, .10, .08, .065, .05, .035], 7, 14, PEARL); s = pearl(s, 3); dye(s, '#8ae0c8', ss(2.4, .2, s.p[:, 2]) * .6); L = [s, ball((0, -.49, 3.33), (.09, .09, .11), '#8ae0c8', 7, 5)]
    for i in range(3): a = i / 3 * TAU + .5; q = leaf(.62, .40, '#9adcff', .28, .35, 5, '#e8f8ff', .55, 0, .02); q.a[:] = .72; L += twice([at(q, (0, -.49, 3.30), aim_flat(math.degrees(a), -52))])
    b = turn([(.10, 3.28), (.19, 3.10), (.21, 2.95), (.17, 2.86), (0, 2.88)], 9, '#4ac0ff'); b.a[:] = .24; L += [b, glow(ball((0, -.0, 2.78), (.05, .05, .08), '#c8f4ff', 6, 4), None, .3)]; L[-2] = at(L[-2], (0, -.49, 0)); L[-1] = at(L[-1], (0, -.49, 0))
    for a, l in ((20, 1.5), (150, 1.2), (265, .9)): q = leaf(l, .20, '#8ae0d8', .22, .3, 6, '#e8fbff', .35, 0, .02); q.a[:] = .80; L += twice([at(q, (0, 0, .02), aim_flat(a, 66))])
    return done(L + [frostfoot((0, 0), .26, 2, 10, .22)], reach=.4)
@make('statue')
def _():
    """two who danced when the cold came; between them something is still warm"""
    L = [crisp(pearl(ringed([(-.6, rrect(2.5, 2.5, .3, 2, 2)), (.25, rrect(2.4, 2.4, .3, 2, 2)), (.32, rrect(2.1, 2.1, .3, 2, 2)), (.95, rrect(2.0, 2.0, .3, 2, 2)), (1.05, rrect(2.25, 2.25, .3, 2, 2)), (1.18, rrect(2.2, 2.2, .3, 2, 2))], PEARL), 2), 35)] + [q for f in 'frbl' for q in on(f, flake(.30, .30, '#d8a8ff', -.02, .13), 0, .64, 1.02)]; z0 = 1.18
    # she: a gown that swung out and froze, bent back over his arm
    n = 26; A = np.arange(n) / n * TAU; T = np.linspace(0, 1, 9); rows = []
    for t in T: r = lerp(.17, 1.12, t ** 1.25); fo = .16 * t * np.cos(A * 7 + t * 2.6) + .10 * t * np.cos(A * 3 + 1.0 + t * 1.5); cx, cy = .40 - .02 * t + .20 * t * t, .02 + .10 * t; zz = 2.95 - z0; z = z0 + zz * (1 - t) + .34 * t ** 3 * (np.cos(A - .35) + 1) * .9 + .06 * t * np.cos(A * 7 + t * 2.6 + 1); rows.append(np.stack([cx + np.cos(A) * r * (1 + fo) * (1 + .25 * t * (np.cos(A - .35) > 0) * np.cos(A - .35)), cy + np.sin(A) * r * (1 + fo) * .95, z], 1))
    g = loft(np.array(rows)[::-1], ICE, (False, True)); g = turn_to(g, g.p - [.45, 0, 2.0]); t = ss(z0, 2.95, g.p[:, 2]); paint_(g, '#86ccff'); fo = np.tile(np.cos(A * 7), 9); dye(g, GL_, np.concatenate([np.cos(A * 7 + q * 2.6) for q in T[::-1]] + [np.zeros(len(g.p) - 9 * n)]) * .5 * .8 * (1 - t) if 1 else 0); dye(g, '#f4fcff', ss(.55, 1, t) * .7); dye(g, DEEP, ss(.25, 0, t) * .35); g.a[:] = .52; L += [crisp(q, 70) for q in twice([g])]
    f = Field((-1.6, -1.1, 1.0), (1.9, 1.1, 6.2), .062)
    f.chain([(.40, .02, 2.85), (.42, 0, 3.10), (.52, -.02, 3.45), (.66, -.02, 3.72)], [.17, .15, .20, .17], .08); f.chain([(.70, -.02, 3.80), (.80, -.02, 4.00)], [.075, .07], .06); f.ell((.90, -.03, 4.16), (.145, .15, .19), .03); f.chain([(.80, -.03, 4.20), (.735, -.03, 4.185)], [.035, .018], .03); f.ell((.80, -.03, 4.08), (.07, .09, .07), .05)      # she
    f.chain([(.60, -.18, 3.74), (.30, -.42, 4.10), (-.05, -.55, 4.55)], [.075, .06, .05], .04); f.chain([(.66, .16, 3.74), (1.10, .30, 3.72), (1.52, .42, 4.02), (1.72, .46, 4.30)], [.075, .06, .05, .035], .04)
    f.ell((.98, -.02, 4.25), (.16, .17, .17), .05); f.ell((1.14, 0, 4.30), (.10, .10, .10), .04)
    f.chain([(-.72, .12, z0), (-.66, .10, 1.75), (-.48, .08, 2.45)], [.10, .12, .15], .05); f.chain([(-.10, -.22, z0), (-.22, -.14, 1.80), (-.36, -.02, 2.45)], [.10, .12, .15], .05); f.ell((-.78, .02, z0 + .05), (.12, .20, .08), .04); f.ell((-.08, -.32, z0 + .05), (.12, .20, .08), .04)      # he
    f.chain([(-.42, .03, 2.45), (-.40, .02, 2.95), (-.30, 0, 3.45), (-.24, 0, 3.75)], [.20, .20, .27, .20], .08); f.chain([(-.22, 0, 3.85), (-.12, 0, 4.05)], [.09, .085], .05); f.ell((-.04, -.02, 4.28), (.155, .165, .205), .03); f.chain([(.08, -.02, 4.27), (.16, -.02, 4.24)], [.04, .02], .03); f.ell((.05, -.02, 4.13), (.08, .10, .07), .05); f.ell((-.11, 0, 4.36), (.17, .18, .17), .05)
    f.chain([(-.26, -.26, 3.70), (-.30, -.52, 4.10), (-.06, -.56, 4.58)], [.10, .08, .06], .04); f.chain([(-.22, .24, 3.66), (.10, .42, 3.40), (.50, .28, 3.30), (.62, .16, 3.35)], [.10, .085, .07, .06], .04)
    b = blob(f, 2700, ICE); p = b.p; h = b.normals(); paint_(b, '#8fd6ff'); dye(b, '#f0fbff', ss(.2, .9, h[:, 2]) * .6); dye(b, DEEP, ss(.0, -.9, h[:, 2]) * .55); dye(b, '#8ab4ff', ss(.15, -.1, p[:, 0]) * ss(3.9, 3.7, p[:, 2]) * .55); w = np.exp(-(np.linalg.norm(p - [.12, 0, 3.42], axis=1) / .42) ** 2); dye(b, '#e07aff', w * .9); b.a[:] = .54 - .25 * w; L.append(b)
    L += [glow(ball((.14, .0, 3.44), (.12, .12, .14), '#ffc8f4', 8, 6), None, .15)] + jet((-.05, -.55, 4.55), 1.25, 1.15, 8, 4, .065, .55, True, .2)
    for P, w_ in (([(-.46, .20, 2.95), (-.78, .42, 2.45), (-1.00, .52, 1.95), (-1.35, .60, 1.72)], (.20, .34, .42, .06)), ([(-.50, -.06, 2.95), (-.82, -.02, 2.40), (-1.10, -.06, 1.90), (-1.50, -.02, 1.80)], (.20, .34, .40, .06)), ([(1.06, .02, 4.36), (1.32, .06, 4.30), (1.50, .10, 3.95), (1.80, .10, 3.85)], (.14, .20, .16, .02)), ([(1.02, -.10, 4.26), (1.24, -.10, 4.02), (1.36, -.06, 3.70), (1.60, -.04, 3.50)], (.12, .16, .13, .02))): z = lock(P, w_, (.05, .06, .05, .02), (-.6, -.5, .6), ICE, None, 8); L += [icy(z, .72, '#8ab4ff')]
    return done(L, reach=.6)
if __name__ == '__main__': run('town/rime')
