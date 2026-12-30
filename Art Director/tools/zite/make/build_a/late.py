"""Pieces that stood in the game as grey stand-ins until 2026-12-30, because no list named them: a harp that is a wonder of the wild, the frost giant's gate, a rowing boat, an awning, a stone wall, the way round Lanternroot's stair.
python tools/zite/bl.py tools/zite/make/build_a/late.py [names] [out=folder]"""
import os, sys; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, os.path.join(H_, '..', 'nature'), os.path.join(H_, '..', 'build_b')]
from craft import *
from craft import _nrm
import frostfang as F
IV, IVD, TQ = '#fff2dc', '#d9a58c', '#35d0c8'
def sheet(P, col, out=None, two=False):
    """a skin through a grid of points [rows][columns]; out: a point it must look away from"""
    P = np.asarray(P, float); m, n = P.shape[:2]; f = [t for i in range(m - 1) for j in range(n - 1) for k in (i * n + j,) for t in ((k, k + n, k + n + 1), (k, k + n + 1, k + 1))]; q = P.reshape(-1, 3); f = np.array(f); c = q[f].mean(1); nn = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); d = c - np.asarray(out if out is not None else q.mean(0) + [0, 0, 99], float); f = f if (nn * d).sum() > 0 else f[:, ::-1]
    s = Skin(q.copy(), f); return crisp(s.paint(C(col)), 34)
# ---------------------------------------------------------------- the wonder
@make('props/wonder_harp')
def _():
    """Someone very large left it here and means to come back. Ivory and gold, strings of light, a blossoming vine up its pillar. In the plane x-z; 4.4 high, stands on a stone of its own"""
    L = [rock((3.5, 1.9, .95), 5, '#c3b6e2', 260, 11, .08, None, 0, .45, light='#fff0e4')]; foot, sho, top = V(-1.12, 0, .30), V(1.32, 0, 3.05), V(-1.22, 0, 3.86)
    box_ = pipe([foot + V(-.10, 0, -.12), foot + V(.30, 0, .30), V(.36, 0, 1.52), V(1.02, 0, 2.50), sho + V(.04, 0, .06)], [.30, .34, .27, .20, .15], 8, 9, IV, flat=.82, up=(0, 1, 0)); dye(box_, IVD, ss(.6, -.9, box_.normals()[:, 2]) * .45); L.append(box_)
    for y in (-1, 1): L.append(metal(pipe([foot + V(.22, y * .245, .34), V(.30, y * .222, 1.62), V(.96, y * .16, 2.60)], [.035, .035, .028], 5, 9, 'gold'), 'gold'))      # a gold line along each edge of the body
    for i, (t, r) in enumerate(((.24, .115), (.46, .095), (.66, .075))):      # its mouths, lit from within
        c = lerp(V(-.80, 0, .50), V(1.05, 0, 2.62), t) + V(.03, 0, -.02); col = ('#5ff0ff', '#9a8cff', '#ff9ad8')[i]
        for y in (-1, 1): d = y * (.285 - .055 * i); L += [glow(ball(c + V(0, d, 0), (r, .035, r), col, 9, 4), None, .06), metal(pipe([c + V(math.cos(b) * r, d * 1.03, math.sin(b) * r) for b in np.linspace(0, TAU, 10)], .030, 3, 9, 'gold', ends=(None, None)), 'gold')]
    pl = pipe([foot + V(-.06, 0, -.15), V(-1.34, 0, 1.3), V(-1.38, 0, 2.6), top], [.225, .175, .16, .17], 8, 15, IV, bump=lambda t, a: .15 * np.cos(a * 3 + t * 22)); L.append(pl); L += [metal(at(turn([(.17, -.06), (.245, -.045), (.255, 0), (.245, .045), (.17, .06)], 10, 'gold'), p), 'gold') for p in ((-1.20, 0, .52), (-1.375, 0, 2.95))]
    nk = spl([top + V(-.10, 0, -.10), V(-1.02, 0, 4.16), V(-.42, 0, 3.94), V(.18, 0, 3.36), V(.80, 0, 3.10), sho + V(.10, 0, .02)], 12); n_ = pipe(nk, list(np.interp(np.linspace(0, 1, len(nk)), [0, .2, .5, 1], [.20, .23, .17, .17])), 8, len(nk) - 1, IV, flat=.7, up=(0, 1, 0)); dye(n_, IVD, ss(.5, -.9, n_.normals()[:, 2]) * .4); L.append(n_)
    a = np.linspace(.25, -TAU * 1.15, 20); r = np.linspace(.60, .13, 20); c = V(-1.62, 0, 4.36); hd = pipe([c + V(math.cos(b) * k, 0, math.sin(b) * k) for b, k in zip(a, r)], list(np.linspace(.18, .075, 20)), 7, 19, IV, flat=.9, up=(0, 1, 0)); L += [hd, metal(ball(c, .13, 'gold', 8, 5), 'gold')]      # the head rolls up like a fern
    L.append(metal(pipe([p + V(0, 0, .175) for p in nk[2:]], .034, 5, len(nk) - 3, 'gold'), 'gold')); L.append(at(gem(.55, .13, 5, '#7fe6ff', a=.12, seed=3), (-1.40, 0, 5.12)))
    bx0, bx1 = V(-.66, 0, .92), V(1.10, 0, 2.80); N = 9
    for i in range(N):
        t = (i + .5) / N; lo = lerp(bx0, bx1, t); x = lerp(-.98, 1.04, t); j = int(np.argmin(np.abs(np.array(nk)[:, 0] - x))); hi = V(x, 0, nk[j][2] - .10); c = mix(C('#58f0ff'), C('#c79aff'), t); s = pipe([lo, hi], .021, 4, 1, c, ends=(None, None)); s.a[:] = .06; L += [s, metal(ball(hi + V(0, -.13, .05), .042, 'gold', 5, 3), 'gold')]
    P = [V(-1.24 + .26 * math.cos(b), -.26 * math.sin(b) * 1.0, .25 + 2.5 * k) for k, b in ((k, 1.2 + k * 11) for k in np.linspace(0, 1, 15))]; L += vine(P, V(-1.3, 0, 0), 26, 9, ('#ff8fc0', '#ffd0e4', '#7fe6ff'), 4)
    L += put(posy(.9, .5, .3, ('#ff8fc0', '#fff4d8', '#7fe6ff'), 7, 3), (.55, -.52, .30)) + put(posy(.6, .4, .24, ('#ffd24a', '#ff8fc0'), 5, 6), (-1.55, -.35, .18)) + [at(bird('#35c4e0', '#ffe0b0', 1.7), (.62, 0, 3.30), (0, 0, 20))]
    for q in L[1:]:
        if len(q.p) and q.a.min() > .95: q.a[:] = .66 if q.c.min(1).mean() > .55 else .80      # it stands in seven lands, in some of them at night: ivory and gold keep some light of their own
    return done(L, reach=.8, low=.2)
def vine(P, c, n, nb, cols, seed=0, size=.20, r=.10):
    """a stem wound round an upright, leaves and blossoms standing off it"""
    g = rng(seed); P = np.asarray(P, float); L = [pipe(P, [.032, .014], 5, len(P) * 2, '#6f9a4a', ends=(None, 'tip'))]
    for k, fl in ((n, 0), (nb, 1)):
        q = np.array([spline(P, u) for u in g.uniform(.02, 1, k)]); N = unit((q - c) * [1, 1, 0]); up = V(0, 0, 1)
        if fl: L.append(blooms(q + N * .07, r, cols, seed, N + [0, 0, .25], .2))
        else: S_ = np.cross(N, up); L.append(leaves(q + N * .02, unit(S_ * g.choice([-1, 1], k)[:, None] + N * .5 + up * g.uniform(-.5, .3, k)[:, None]), unit(N + up * .4), size * .62, size * g.uniform(.8, 1.25, k), np.array([C(('leafdark', 'leaf', 'leaf2')[z]) for z in g.choice(3, k)]), sway=.2, seed=seed))
    return L
def spl(P, n):
    from zw import spline
    P = np.asarray(P, float); return [np.asarray(spline(P, i / (n - 1)), float) for i in range(n)]
# ---------------------------------------------------------------- the frost giant's gate
@make('ruins/frostfang/ice_arch')
def _():
    """18 m wide, 11 high, a way 7.6 wide through it. The ice grew here by itself; a giant laid the seven blocks across, and hung a star of frost in the middle one so that he finds home in a blizzard. Two bowls of cold fire before it"""
    L = []; ICE4 = ('#6fd2ff', '#4aa8f6', '#9fe6ff', '#5c8cf4')
    for s in (-1, 1):      # yaw 0 leans to his left (+x)
        w = 180 if s > 0 else 0; o = 0 if s > 0 else 180
        L.append(F.shards([(9.4, 1.55, (s * 5.75, .15), w, 9, ICE4[0], 6), (7.4, 1.15, (s * 6.9, .75), o, 6, ICE4[1], 6), (6.0, .95, (s * 6.2, -1.05), w + s * 40, 7, ICE4[3], 5), (4.4, .80, (s * 7.9, -.2), o, 20, ICE4[2], 5), (3.2, .62, (s * 7.1, 1.75), 90, 20, ICE4[1], 5), (2.6, .50, (s * 8.6, .8), o + s * 20, 30, ICE4[0], 5), (1.9, .42, (s * 5.3, -1.75), 270, 24, ICE4[2], 5)], 7 + s, .40, 1.4))
    A = np.radians(np.linspace(168, 12, 8)); blocks = []; g = rng(4)
    for i in range(7):      # the seven blocks, each hewn a little otherwise
        a = (A[i] + A[i + 1]) / 2; R0, R1 = 1.0, (2.0, 1.75, 1.9, 2.35, 1.8, 1.95, 1.85)[i] + 1.0; c = lambda b, r: (math.cos(b) * (4.0 + r - 1), 6.55 + math.sin(b) * (1.55 + (r - 1) * .98)); e = .018; o = [c(A[i] - e, R0), c(A[i] - e, R1), c(a, R1 + .16), c(A[i + 1] + e, R1), c(A[i + 1] + e, R0), c(a, R0 - .02)]; th = (1.7, 1.95, 1.75, 2.3, 1.8, 2.0, 1.7)[i]
        b = slab(np.array(o)[::-1] if np.cross(np.array(o[1]) - o[0], np.array(o[2]) - o[0]) > 0 else np.array(o), th, .16, '#8fd8ff', detail=1); b.p[:, 1] += g.uniform(-.12, .12); b = wobble(b, .05, .9, i); b.n = None; b = crisp(b, 28); F.icy(b, 5.6, 9.8, .52, i * 3.1, .16); blocks.append(b)
    L += blocks; L += put(F_star(1.05), (0, -1.26, 8.62)) + put(F_star(1.05), (0, 1.26, 8.62), (0, 0, 180)); br = fuse(blocks); L.append(F.frost(br, 26, .85, .34, 3, .55, 7.6, 620))
    g = rng(9)
    for i, x in enumerate(np.linspace(-3.7, 3.7, 19)):
        for y in ((-.45, .5) if i % 2 else (.05,)): zt = 6.62 + 1.52 * math.sqrt(max(0, 1 - (x / 4.02) ** 2)); L.append(F.icicle((x + g.uniform(-.1, .1), y, zt), g.uniform(.5, 1.0) * (.55 + abs(x) / 3.4), seed=i))
    for s in (-1, 1):      # his lights
        c = V(s * 7.35, -2.15, 0); P = turn([(.86, -1.5), (.80, .12), (.58, .30), (.46, 1.0), (.50, 1.75), (.66, 2.0), (.66, 2.16)], 7, '#5560b8', bump=lambda a, z: .05 * np.cos(a * 3 + z * 3)); ramp(P, [(-.4, '#3c3f9c'), (1.0, '#5a68c4'), (2.1, '#9aa8ee')]); L.append(at(crisp(P, 30), c)); L.append(at(crisp(F.icy(turn([(.30, 2.10), (.92, 2.42), (1.16, 2.92), (1.02, 2.94), (.80, 2.62), (0, 2.52)], 9, '#8fd8ff'), 2.0, 3.0, .5, s), 30), c))
        for k in range(5): b = k / 5 * TAU + .4; q = .42 if k else 0; L.append(at(flame(1.75 if k == 0 else 1.05, .40 if k == 0 else .26, k, ('#2a5cf4', '#38c8ff', '#d8fbff')), c + V(math.cos(b) * q, math.sin(b) * q, 2.52)))
        L += [at(rune((3, 1, 7)[k] + (s > 0), .62, .15, '#8af0ff', .10), c + R(0, 0, a) @ V(0, -.53, .82), (0, 0, a)) for k, a in enumerate((-30, 30, 90 * s))]; L.append(F.frost(at(P, c), 8, .34, .12, 4, .5, .1, 90))
    L.append(F.heap([(s * x, y, -.10, r, r * .8, h, t) for s in (-1, 1) for x, y, r, h, t in ((5.6, -1.4, 1.5, .55, 10), (7.4, -1.7, 1.6, .5, -20), (8.6, .2, 1.3, .6, 30), (6.6, 1.7, 1.7, .55, 0))], 420)); return done(L, reach=1.2, low=.3)
def F_star(r):
    """six arms of frost that shine, on the block's face"""
    L = []
    for i in range(6):
        b = i / 6 * TAU + math.pi / 6; d = V(math.cos(b), 0, math.sin(b)); e = V(-d[2], 0, d[0]); L.append(pipe([(0, 0, 0), d * r], [.10, .05], 4, 1, '#d8fbff', ends=(None, 'tip')))
        for k in (.42, .70): L += [pipe([d * r * k, d * r * (k + .24) + e * s * r * .24], [.065, .035], 4, 1, '#9af0ff', ends=(None, 'tip')) for s in (-1, 1)]
    L.append(ball((0, -.03, 0), (.20, .10, .20), '#ffffff', 8, 5))
    for s in L: s.a[:] = .08
    return L
# ---------------------------------------------------------------- the rowing boat
@make('props/rowboat')
def _():
    """4.3 m, its bow to the front, floating with the water at 0: lapped planks, a turquoise top one, two oars, a lamp on the stem"""
    T = np.linspace(-1, 1, 13); u = T - .12; b = np.where(u < 0, .84 * np.clip(1 - np.abs(u / 1.12) ** 2.3, 0, 1) ** .75, .84 - .27 * (np.maximum(u, 0) / .88) ** 2) + .015; g = .46 + .42 * np.maximum(0, -T) ** 2.3 + .15 * np.maximum(0, T) ** 2; k = -.24 + .50 * np.maximum(0, -T) ** 5 + .10 * np.maximum(0, T) ** 3; Y = T * 2.08; L = []
    S = lambda q, d=0.0: np.stack([b * (1 - (1 - q) ** 2.3) + d * (.35 + .65 * q), Y, k + (g - k) * q ** 1.6 - d * (1 - q) * .8], 1); Q = (0, .30, .55, .78, 1.0); mid = V(0, 0, .55)
    cs = ('#a5603c', '#b87044', '#c67f4c', TQ)
    for j in range(4):
        s = sheet([S(Q[j], .0), S(Q[j], .034 if j else .0), S((Q[j] + Q[j + 1]) / 2, .022), S(Q[j + 1] + (.01 if j < 3 else 0), .004)], cs[j], mid); q = noise(s.p[:, 1] * 1.6 + j * 9, s.p[:, 2] * 14, j * 3.0); dye(s, sunny(C(cs[j]), 1), ss(.55, .8, q) * .5); dye(s, dusky(C(cs[j]), .6), ss(.42, .2, q) * .4); L.append(both(s))
    i_ = sheet([S(q, -.045) + [0, 0, .03] for q in (0, .35, .7, 1.0)], '#e0a566', mid); i_.f = i_.f[:, ::-1]; i_.n = None; L.append(both(crisp(i_, 34)))
    for sd in (-1, 1): e = S(1.0); e[:, 0] *= sd; L.append(board(e + [0, 0, .02], .12, .075, '#ffe2ae', (0, 0, 1), 12, 2, 0))
    o = [(x * sd, z) for sd, q in ((1, np.linspace(0, 1, 6)), (-1, np.linspace(1, 0, 6))) for x, z in zip(b[-1] * (1 - (1 - q) ** 2.3), k[-1] + (g[-1] - k[-1]) * q ** 1.6)]; o = [p for i, p in enumerate(o) if i != 11 and i != 6 or i == 6]; L.append(at(slab(np.array(o), .07, .012, '#c67f4c'), (0, 2.08, 0))); L.append(at(slab(star_(.15), .035, .01, 'sunflower' if 0 else '#ffc53d'), (0, 2.13, .34)))
    st = pipe([(0, -1.86, -.02), (0, -2.08, .34), (0, -2.15, .82), (0, -2.10, 1.18), (0, -1.90, 1.34), (0, -1.76, 1.24)], [.05, .06, .062, .052, .042, .03], 6, 11, '#ffe2ae'); L += [st] + put(lantern('house', .30, '#ffb53a', 'gold', .16, hang=.05), (0, -1.76, 1.20))
    w = lambda y: float(np.interp(y, Y, b)); L += [board([(-w(y) * .93, y, .33), (w(y) * .93, y, .33)], .27, .05, '#d89a5a', (0, 0, 1), 2, i, .1) for i, y in enumerate((-1.02, .02, 1.08))] + [board([(x, -1.40 + abs(x) * 1.0, .13), (x, 1.96 - abs(x) * .9, .13)], .21, .04, ('#c98a52', '#b87848', '#d59a5e')[i % 3], (0, 0, 1), 2, i, .1) for i, x in enumerate((-.46, -.23, 0, .23, .46))]
    for sd, x0, x1, y0, y1 in ((1, .30, .26, 1.45, -.85), (-1, -.36, -.12, 1.55, -.78)): d = unit(V(x1 - x0, y1 - y0, 0)); a = math.degrees(math.atan2(d[1], d[0])); L += [pipe([(x0, y0, .41), (x1, y1, .40)], [.030, .026], 6, 1, '#ffe2ae'), at(slab(np.array([(-.05, -.04), (.42, -.095), (.55, -.05), (.55, .05), (.42, .095), (-.05, .04)]), .03, .008, 'coral'), (x1, y1, .40), (90, 0, 0) if 0 else (0, 0, 0))]; q = L[-1]; q.p = np.stack([q.p[:, 0] - x1, q.p[:, 1] - y1, q.p[:, 2] - .40], 1)[:, [0, 2, 1]] * [1, -1, 1] @ np.asarray(R(0, 0, a)).T + [x1, y1, .40]; q.n = None; L[-1] = crisp(q, 35)
    for i in range(3): L.append(at(pipe([(math.cos(t) * (.21 - .035 * i), math.sin(t) * (.21 - .035 * i), .08 + .05 * i) for t in np.linspace(0, TAU, 11)], .030, 4, 12, 'rope', ends=(None, None)), (.02, 1.55, .10)))
    return done(L, ground=None, reach=.4)
def star_(r, k=.45): return np.array([(math.sin(i * math.pi / 5) * r * (1 if i % 2 == 0 else k), math.cos(i * math.pi / 5) * r * (1 if i % 2 == 0 else k)) for i in range(10)])
# ---------------------------------------------------------------- the awning
@make('props/awning')
def _():
    """a striped roof for a smith's yard, 3 wide and 1.8 deep: its upper edge at the nought, on four posts of its own that go 2.8 down, since no wall stands behind it"""
    import city; c = city.awning(3.1, 1.86, .62, ('#ff7a5a', '#fff0d2'), .0, 7, 1); L = []
    for x in (-1, 1):
        for y, z in ((.0, .04), (-1.80, -.60)): L += [post_(x * 1.44, y, z, x)]
        L += [board([(x * 1.44, .06, -.03), (x * 1.44, -1.92, -.70)], .09, .08, HONEY, (0, 0, 1), 3, 2, .1), pipe([(x * 1.44, -.0, -.75), (x * 1.44, -.28, -.42), (x * 1.44, -.62, -.30)], [.035, .04, .03], 5, 5, DARK), pipe([(x * 1.44, -1.8, -1.22), (x * 1.18, -1.8, -.86), (x * .86, -1.8, -.72)], [.035, .04, .03], 5, 5, DARK)]
    L += [board([(-1.68, y, z), (0, y, z - .02), (1.68, y, z)], .10, .09, HONEY, (0, 0, 1), 4, i, .12) for i, (y, z) in enumerate(((.0, -.05), (-1.80, -.70)))] + put(lantern('house', .36, '#ffb53a', 'gold', .16, hang=.10), (1.02, -1.80, -.76)) + [metal(at(turn([(.10, 0), (.12, .02), (.07, .10), (0, .12)], 7, 'gold'), (x * 1.44, y, z)), 'gold') for x in (-1, 1) for y, z in ((.0, .07), (-1.80, -.56))]
    for x, r in ((-.5, .10), (-.2, .13)): L += [pipe([(x, -1.8, -.74), (x, -1.8, -1.0)], .008, 3, 1, 'rope', ends=(None, None)), metal(at(horseshoe(r), (x, -1.8, -1.0 - r)), 'steel')]
    return done({'body': L, 'cloth': [c]}, ground=None, reach=.4)
def post_(x, y, z, s): return board([(x, y, -2.85), (x + .02 * s, y, (z - 2.85) / 2), (x, y, z)], .13, .13, HONEY, (0, 1, 0), 3, int(abs(x * 7 + y * 3)), .15)
def horseshoe(r): return pipe([(math.sin(a) * r, 0, -math.cos(a) * r) for a in np.linspace(-2.5, 2.5, 9)], [r * .16, r * .2, r * .24, r * .26, r * .28, r * .26, r * .24, r * .2, r * .16], 5, 8, 'steel')
# ---------------------------------------------------------------- the stone wall
@make('props/stone_wall')
def _():
    """3 m of dry stone, joins along x: stones of three colours, caps set on edge, moss, daisies at its foot, a snail"""
    g = rng(12); L = []; z = -.35; cs = ('#d8cbe4', '#f0dcc8', '#b8aed8', '#e6d4d0')
    for r, h in enumerate((.36, .30, .26, .24, .21)):
        n = (4, 5, 4, 6, 5)[r]; w = g.uniform(.8, 1.2, n); w = w / w.sum() * 3.0; x = -1.5; d = .46 - .045 * r
        for i in range(n): s = box((w[i] - .03, d + g.uniform(-.03, .05), h - .02), .05, cs[g.randint(4)], (1, 1, 1), at_=(x + w[i] / 2, g.uniform(-.015, .015), z + h / 2)); L.append(crisp(wobble(s, .022, 2.4, r * 9 + i), 36)); x += w[i]
        z += h
    n = 11; X = np.linspace(-1.37, 1.37, n)
    for i, x in enumerate(X): s = box((.22, .40, g.uniform(.20, .27)), .045, cs[(i * 3) % 4], (1, 1, 1)); L.append(crisp(wobble(at(s, (x, 0, z + .09), (0, 14 + g.uniform(-6, 6), g.uniform(-5, 5))), .02, 3, i), 36))
    L += [at(ball((0, 0, 0), (r, .16, .05), c, 7, 3, .2, i), (x, y, zz)) for i, (x, y, zz, r, c) in enumerate(((-1.05, 0, z + .20, .26, '#8cc84a'), (.95, .03, z + .20, .30, '#79b844'), (-.35, -.19, .52, .20, '#8cc84a')))] + put(posy(.7, .25, .28, ('#fff6e0', '#ff9ac8'), 6, 2), (-.9, -.36, 0)) + put(posy(.5, .25, .22, ('#ffd24a',), 4, 5), (1.0, -.34, 0)) + [at(snail('coral', 1.5), (.34, -.02, z + .22), (0, 0, 70))]; return done(L, reach=.35)
# ---------------------------------------------------------------- Lanternroot: round the trunk from the winding stair's last tread to its landing
@make('town/lanternroot/stair_walk')
def _():
    """twelve treads, all level at the nought, from in front round his left side to the back; the rail stands on the outside. Mushrooms, as the stair's"""
    A = [math.radians(-90 - 8 + 14.5 * k) for k in range(12)]; L = []; BK = tone(C('barkviolet'), 1.1) if 0 else '#8a5a9a'
    for i, a in enumerate(A):
        k = np.radians(np.linspace(-9.2, 9.2, 4)); w = 1.70 + .03 * math.sin(i * 2.1); out = np.stack([np.cos(k), np.sin(k)], 1) * w; o = np.concatenate([out, [(.26, .15), (.26, -.15)]]); lo = np.concatenate([out * .92, [(.24, .09), (.24, -.09)]]); z = -.012 * (i % 2); c = ('#5fe6dc', '#4fc8e0', '#7ff0d0')[i % 3]; s = ringed([(z - .24, lo * .8), (z - .09, o), (z, o * .985)], c, (True, True)); q = s.p[:, 2]; dye(s, 'cream', ss(z - .08, z - .2, q) * .8); r_ = np.hypot(s.p[:, 0], s.p[:, 1]); s.a = np.where((r_ > 1.4) & (q < z - .02), .40, .85); s.n = None; L.append(at(crisp(s, 40), (0, 0, 0), (0, 0, math.degrees(a))))
    f = lambda a, r, z: (math.cos(a) * r, math.sin(a) * r, z); T = np.linspace(A[0], A[-1], 14); L.append(pipe([f(a, 1.66, .95 + .03 * math.sin(i * 1.7)) for i, a in enumerate(T)], .048, 6, 24, BK, bump=lambda t, a: .15 * np.sin(t * 60))); L.append(pipe([f(a, 1.66, .50 + .03 * math.sin(i * 2.3)) for i, a in enumerate(T)], .026, 4, 16, BK)); L += [pipe([f(a, 1.64, -.12), f(a, 1.67, .5), f(a, 1.66, 1.02)], [.045, .036, .04], 5, 2, BK) for a in T[::2]]
    L += [at(mushroom(.24, .13, c, 'cream', 'white', 9, seed=i, a=.35), f(a, 1.66, .98)) for i, (a, c) in enumerate(((T[2], '#ff8fc0'), (T[8], '#5fe6dc')))]; T2 = T[4:7]; L += put(lantern('globe', .26, '#ffb53a', 'gold', .16, hang=.08), f(T[5], 1.70, .92)); L += [pipe([f(a, .30, -.75), f(a, .85, -.42), f(a, 1.45, -.14)], [.07, .06, .04], 5, 4, BK) for a in A[1::3]]; return done(L, ground=None, reach=.4)
if __name__ == '__main__': run('')
