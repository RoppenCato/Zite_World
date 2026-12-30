"""ruins/evernight: five wonders on the violet meadows. By night a violet thing on violet ground is not seen: each has a pale outline or a light of its own. No runes (zw.SIGNS), nothing gory.
Stone, trims, moons and stars as the castle has them (build_e/night.py, imported, never changed)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from emberhall import shut_eye, cells
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build_e')))
from night import moon, star, stars, moonlit, shine, two, collar, gold, shard, cluster, slabstone, Field
BLUE_, PLUM_, PALE_, GOLD1, AMB_, CYAN_, MOON_, INK_ = '#5f6ad0', '#8a5cc0', '#d3d8ff', '#ffc94a', '#ffae38', '#38e0e8', '#e6ecff', '#3a2a7a'
BONE, BONEL, BONED = '#d8ceff', '#fbf4ff', '#8f7ad8'; GRASS = ('#2450a0', '#48b4d8'); NIGHTL = ('#2450a0', '#2f7ec0', '#6fd0e0')
def lit(s, a): s.a = np.minimum(s.a, a); return s
def on_top(T, x, y, far=30):
    h = T.ray_cast(Vector((x, y, far)), Vector((0, 0, -1)))[0]; return None if h is None else np.array(h)
def bloom(k, col='#ffd0f0', tip='#ffffff', n=5, seed=0, a=.18): return two(petals(n, k, k * .62, col, 30, '#ffe08a', tip, .30, 1, .15, seed, a))
def starflower(h, k, seed=0, col='#bfe8ff'): return two(flower(h, bloom(k, col, '#ffffff', 5, seed), .25, 24, seed * 77 % 360, '#3a7ac8', .02 + h * .012, 1, seed))
def grass(P, n, h=.55, seed=0): return two(tufts(P, n, h, .10, GRASS, .5, seed, .3, 2))
def oriented(L, p, d, k=1.0): return [at(q, p, aim(unit(np.asarray(d, float))), k) for q in flat(L)]
# ----------------------------------------------------------------
@make('dragon_skull')
def _():
    """an old dragon's skull whose eyes have opened again as two great night flowers; a sapling grows out of its crown"""
    f = Field((-3.5, -5.6, -.2), (3.5, 4.9, 5.3), .125)
    f.ell((0, 2.2, 2.75), (2.15, 2.10, 1.75), .3); f.chain([(0, 1.0, 2.45), (0, -1.8, 2.05), (0, -4.1, 1.60)], [1.58, 1.02, .72], .45); f.ell((0, -4.30, 1.92), (.68, .58, .42), .30); f.chain([(0, .8, 4.0), (0, -1.6, 3.15), (0, -3.6, 2.35)], [.30, .24, .16], .35)
    for s in (-1, 1):
        f.chain([(s * .75, -1.55, 2.75), (s * 1.70, -.75, 3.45), (s * 2.35, .7, 3.55), (s * 2.25, 2.0, 3.2)], [.24, .44, .46, .3], .28); f.ell((s * 1.75, .75, 1.55), (.72, 1.35, .46), .3); f.ell((s * 1.65, 2.5, 1.15), (.46, .80, 1.0), .3); f.chain([(s * .72, -2.0, 1.55), (s * .66, -4.2, 1.35)], [.34, .30], .25)
    for s in (-1, 1): f.ell((s * 1.80, -.38, 2.52), (1.02, .92, .84), .12, cut=True); f.ell((s * .44, -4.74, 2.12), (.15, .36, .20), .08, cut=True); f.ell((s * 2.35, 2.25, 2.55), (.55, .62, .46), .12, cut=True)
    f.box((0, -2.3, .45), (2.6, 3.1, .62), None, .1, .15, cut=True); f.ell((0, 1.2, .2), (1.35, 2.6, 1.15), .2, cut=True)
    b = blob(f, 3800, BONE); p = b.p; n = b.normals(); dye(b, BONEL, ss(.1, .85, n[:, 2]) * .8); dye(b, BONED, ss(-.1, -.8, n[:, 2]) * .8); q = noise(p[:, 0] * 1.1, p[:, 1] * 1.1, p[:, 2] * 1.1); dye(b, '#a8b4ff', ss(.52, .75, q) * .55)
    for s in (-1, 1): dye(b, '#5a34b8', ss(1.12, .86, np.linalg.norm((p - [s * 1.80, -.38, 2.52]) / [1.02, .92, .84], axis=1)) * .9); dye(b, INK_, ss(1.25, .9, np.linalg.norm((p - [s * .44, -4.74, 2.12]) / [.15, .36, .20], axis=1)) * .85)
    b.a[:] = .72; L = [b]; T = tree_of(b)
    j = Field((-2.6, -5.2, -.9), (2.6, 3.2, 1.6), .125)
    for s in (-1, 1): j.chain([(s * 1.72, 2.5, .75), (s * 1.50, .6, .02), (s * .90, -2.6, -.06), (s * .22, -4.3, .02)], [.36, .42, .40, .40], .2)
    j = blob(j, 700, BONE); dye(j, BONEL, ss(.2, .9, j.normals()[:, 2]) * .7); dye(j, BONED, ss(.1, -.4, j.p[:, 2])); j.a[:] = .74; L.append(j)
    for s in (-1, 1):
        for i, t in enumerate(np.linspace(0, 1, 7)): h = (.95, .62, .78, .55, .66, .50, .42)[i]; x, y = s * lerp(.46, 1.10, t), lerp(-4.45, -.55, t); L.append(shine(horn([(x, y, 1.32), (x * 1.04, y - .05, 1.10 - h * .5), (x * .98, y + .06, 1.10 - h)], .19 - .04 * t, 5, '#fff8ff', 3), .62))
        for i, t in enumerate(np.linspace(.08, .8, 4)): x, y = s * lerp(.46, 1.08, t), lerp(-4.0, -1.1, t); L.append(shine(horn([(x, y, .22), (x * 1.04, y, .75)], .15, 5, '#fff8ff', 2), .62))
        for P, r in (([(s * 2.05, -.35, 3.55), (s * 2.55, .15, 4.05), (s * 2.80, .75, 4.75)], .27), ([(s * 1.95, 1.55, 1.55), (s * 2.60, 2.15, 1.45), (s * 3.05, 2.95, 1.75)], .25), ([(s * 1.75, 2.9, 1.1), (s * 2.25, 3.55, 1.0), (s * 2.5, 4.2, 1.2)], .21)): q = horn(P, r, 6, BONED, 5); e = ss(0, 1, np.linalg.norm(q.p - P[0], axis=1) / np.linalg.norm(np.subtract(P[2], P[0]))); dye(q, BONEL, e); q.a = lerp(.76, .40, e); L.append(q)
        # horns, ringed, their ends like moonlight
        for P, r, m in (([(s * 1.35, 2.9, 3.75), (s * 2.35, 3.9, 4.75), (s * 3.05, 5.2, 5.05), (s * 3.25, 6.3, 6.05)], 0.60, 9), ([(s * 1.95, 1.9, 3.1), (s * 2.75, 2.7, 3.35), (s * 3.15, 3.6, 3.95)], .30, 5)): h = horn(P, r, 8, BONED, m * 2, ridges=m); y = h.p[:, 1]; dye(h, BONEL, ss(P[0][1], P[-1][1], y)); h.a = lerp(.80, .34, ss(P[0][1] + .8, P[-1][1], y)); L.append(h)
        # the eye: a flower, a violet light behind it
        c, d = V(s * 1.62, -.30, 2.55), unit(V(s * .70, -.76, .10)); L.append(glow(ball(tuple(c - d * .30), .62, '#8a3cff', 10, 6), None, .30))
        L += oriented([two(petals(9, 1.02, .52, '#a84cff', 26, '#ffe07a', '#ff9ae8', .30, 1, .16, 3, .22)), two(petals(7, .66, .40, '#ff8ae0', 48, '#ffe07a', '#ffe8ff', .34, 1, .10, 5, .16)), at(ball((0, 0, .20), (.21, .21, .16), '#fff0a8', 9, 5), (0, 0, 0))], c, d); L[-1].a[:] = .04
        g = rng(7 + s)
        for i in range(4): a = i / 3 * 110 - 145; w = V(math.cos(math.radians(a)) * 1.0, 0, math.sin(math.radians(a)) * .9); q = c + d * .10 + np.cross(d, (0, 0, 1)) * w[0] * s + V(0, 0, w[2]); L += oriented([two(leaf(.75, .34, NIGHTL[1], .3, .2, 3, NIGHTL[2], .5))], q, V(s * .4, -.5, -.9) + g.normal(size=3) * .2)
    for y, z, h, r in ((-4.15, 2.22, 1.05, .27), (-3.25, 2.55, .62, .20), (-2.45, 2.85, .50, .18)): q = horn([(0, y, z - .1), (0, y + h * .12, z + h * .55), (0, y + h * .55, z + h)], r, 6, BONED, 5); e = ss(z, z + h, q.p[:, 2]); dye(q, BONEL, e); q.a = lerp(.74, .40, e); L.append(q)
    # what grows on it
    g = rng(11); PT = [q for q in (on_top(T, x, y) for x, y in ((.2, 2.6), (-.7, 2.1), (.8, 1.7), (-.3, 1.2), (.5, .6), (-.9, 3.0), (1.1, 2.7), (.1, 3.4), (.35, -1.2), (-.40, -1.9))) if q is not None]
    L += [grass(np.array(PT[:8]) - [0, 0, .05], 46, .52, 3), grass(np.array(PT[8:]) - [0, 0, .04], 14, .34, 4)]
    for i, q in enumerate(PT): L.append(at(starflower(.42 + .12 * (i % 3), .24, i, ('#bfe8ff', '#ffc8f0', '#fff0b0')[i % 3]), q - [0, 0, .04]))
    t0 = on_top(T, -.1, 2.35); L += [pipe([t0 - [0, 0, .3], t0 + [.10, .05, .55], t0 + [-.05, .10, 1.05]], [.15, .10, .06], 6, 6, '#6a78e0')] + [pipe([t0 + [.07, .06, .55], t0 + [s * .42, .1 * s, .95]], [.06, .035], 5, 3, '#6a78e0') for s in (-1, 1)]
    L.append(lit(crown([(t0[0] - .05, t0[1] + .10, t0[2] + 1.25, .62, .55, .40), (t0[0] + .50, t0[1] + .1, t0[2] + .98, .40, .36, .28), (t0[0] - .52, t0[1] - .1, t0[2] + .96, .42, .38, .28)], ('#4a5cd8', '#5ab8f0', '#c0f4ff'), 130, .34, 5, blossom='#ffd8f4', share=.34), .55))
    # strings of light from the brow, a garden in the open mouth and round it
    for i, (x, y, l) in enumerate(((-2.35, .9, .9), (2.40, .7, 1.2), (-2.0, 1.9, 1.3), (2.15, 2.0, .8))): L += [pipe([(x, y, 3.2), (x * 1.05, y, 3.15 - l)], .016, 3, 2, '#8ab8ff'), at(shine(shard(.34, .09, 4, CYAN_, '#e8ffff', .12, i), .10), (x * 1.05, y, 2.85 - l))]
    M = np.array([(x, y, .0) for x, y in ((0, -2.8), (.35, -1.6), (-.4, -.9), (.1, .3), (-1.9, -3.2), (2.0, -2.2), (-2.4, .4), (2.6, 1.0))]); L.append(grass(M, 60, .60, 6))
    for i, q in enumerate(M): L.append(at(starflower(.45 + .10 * (i % 2), .26, i + 20, ('#ffc8f0', '#bfe8ff', '#fff0b0')[i % 3]), q))
    return done(L, reach=.8)
# ----------------------------------------------------------------
def bat(k=1.0, seed=0, peep=False, belly='#ffb84a'):
    """a bat asleep, hanging from the nought: wrapped in its wings like a bud, its belly a lantern; peep: one eye open"""
    b = turn([(.03, -.10), (.13, -.18), (.20, -.38), (.17, -.60), (.08, -.70), (0, -.71)], 10, belly); b.a[:] = .12; dye(b, '#fff0b0', ss(-.65, -.35, b.p[:, 2]) * ss(-.2, -.4, b.p[:, 2])); L = [b]
    for s in (-1, 1):
        A = np.radians(np.linspace(-58, 100, 6)); rows = []
        for z, r in ((-.05, .05), (-.16, .19), (-.38, .27), (-.60, .22), (-.76, .10)): rows.append(np.stack([s * np.cos(A) * r, np.sin(A) * r * (1 + .06 * np.cos(np.arange(6) * math.pi)), 0 * A + z - .06 * np.cos(np.arange(6) * math.pi) * (z < -.7)], 1))
        w = cloth(np.array(rows), '#7a4cc8', .025, '#b48af0'); dye(w, '#c8a0ff', ss(-.12, -.0, w.p[:, 2] + .05)); dye(w, PALE_, ss(-.10, -.20, w.p[:, 1]) * ss(.12, .02, np.abs(w.p[:, 0])) * .9); w.a[:] = .66; L.append(w)
        L += [pipe([(s * .06, 0, -.12), (s * .06, .0, .02), (s * .06, -.05, .05)], .022, 4, 4, '#ffe0a0'), at(two(leaf(.24, .17, '#7a4cc8', .1, .5, 3, '#ff9ad8', .4)), (s * .09, .0, -.90), aim_flat(s * 62, -52))]
        L.append(ball((s * .062, -.135, -.80), (.035, .02, .035), '#fff6c0', 6, 4) if peep and s > 0 else pipe([(s * .03, -.135, -.80), (s * .065, -.142, -.825), (s * .10, -.115, -.80)], .011, 3, 3, INK_))
        if peep and s > 0: L[-1].a[:] = .05; L.append(ball((s * .062, -.155, -.80), (.014, .01, .024), INK_, 5, 3))
    h = ball((0, -.02, -.80), (.145, .13, .125), '#9a6ce0', 9, 6); dye(h, '#ffd8f0', ss(-.05, -.12, h.p[:, 1]) * ss(-.78, -.86, h.p[:, 2])); h.a[:] = .70; L += [h, ball((0, -.155, -.845), .022, '#ff7ab8', 5, 3)]; return put(L, (0, 0, 0), (0, 0, seed * 37 % 30 - 15), k)
@make('great_sword')
def _():
    """a giant's sword, its guard a gold moon; under the guard a row of bats sleeps, each belly a lantern, one of them with an eye open"""
    c = 10.65; o = [(-.80, -1.3), (.80, -1.3), (.84, 1.1), (.72, 1.35), (.86, 1.62), (.95, 5.2), (.88, 5.45), (.97, 5.7), (1.02, 9.0), (-1.02, 9.0), (-.96, 4.0), (-.84, 3.72), (-.94, 3.4), (-.84, .6)]
    b = crisp(slab(o, .52, .23, '#8f9cf4'), 25); x, z = np.abs(b.p[:, 0]), b.p[:, 2]; dye(b, '#f2f6ff', ss(.70, .92, x)); dye(b, PLUM_, ss(2.6, -.2, z) * .55); b.a = np.where(x > .74, .42, .74); L = [b]
    for s in (-1, 1):      # both faces: a groove of light, our signs in it
        q = plate(np.array([(-.17, 1.7), (.17, 1.7), (.21, 8.0), (0, 8.5), (-.21, 8.0)]), '#4a48c0', y=-.268); q.a[:] = .7; M = [q] + [at(rune(i, .72, .16, '#a8fff8', .06), (0, -.29, z)) for i, z in ((9, 2.1), (6, 3.3), (3, 4.5), (1, 5.7), (0, 6.9))] + [strip3([(e * .20, 1.7), (e * .24, 8.0), (0, 8.55)], .05, -.275, PALE_) for e in (-1, 1)]; L += M if s < 0 else put(M, (0, 0, 0), (0, 0, 180))
    g = moon(2.25, .22, GOLD1, .40, 236, 90, .42); L += [at(gold(g), (0, 0, c)), at(shine(star(.42, .5, '#fff0a8', .1), .08), (0, -.40, 8.95)), at(shine(star(.42, .5, '#fff0a8', .1), .08), (0, .40, 8.95))] + [shine(ball((s * 2.02, 0, c + 1.02), .17, '#fff4c0', 7, 5), .08) for s in (-1, 1)]
    T = np.linspace(0, 1, 15); h = turn([(.30, 9.2)] + [(.27 + .035 * (i % 2), z) for i, z in enumerate(np.linspace(9.35, 11.7, 14))] + [(.34, 11.85), (.34, 12.0), (.12, 12.1)], 9, '#8a4cd8'); i = np.arange(len(h.p)) // 9; dye(h, GOLD1, (i % 2 == 1) * 1.0); h.a[:] = .72; L += [crisp(h, 50), at(gold(hoop_(.62, .11, 14)), (0, 0, 12.55)), at(shine(star(.50, .5, '#c8fff8', .1), .07), (0, 0, 12.55), (0, 0, 0))]
    for i, (x, k, p) in enumerate(((-1.98, 1.20, 0), (-1.40, 1.62, 0), (1.42, 1.50, 1), (1.98, 1.12, 0))): L += put(bat(k, i, bool(p), (AMB_, '#ff9a5a', '#ffb84a', '#ffd06a')[i]), (x, 0, c - math.sqrt(2.25 ** 2 - x * x) + .02))
    L = put(L, (0, 0, 0), (4, 8, 0))
    # the earth it broke
    g_ = rng(4)
    for i, a in enumerate((10, 62, 118, 170, 228, 290, 335)): t = math.radians(a); w = 1.3 + .5 * (i % 3) * .6; s = slabstone(w, w * .75, .7, i, False, ('#6a74d8', '#7c6cd4')[i % 2]); s.a[:] = .80; L.append(at(s, (math.cos(t) * 1.45, math.sin(t) * 1.15, .30 + .22 * (i % 2)), (math.sin(t) * 34, -math.cos(t) * 34 * -1, a)))
    q = hoop_(1.05, .10, 16); q = at(q, (0, 0, .10), (90, 0, 0)); L.append(shine(paint_(q, CYAN_), .10)); L.append(cluster((1.9, -1.1, -.1), (.35, -.3, 1), .42, 3, 4, 0, .30, 0)); L.append(cluster((-1.9, .9, -.1), (-.4, .3, 1), .34, 5, 3, 1, .30, 0))
    P = np.array([(math.cos(a) * 2.2, math.sin(a) * 1.9, 0) for a in np.arange(9) / 9 * TAU]); L.append(grass(P, 40, .6, 5)); L += [at(starflower(.5, .24, i, ('#ffc8f0', '#bfe8ff')[i % 2]), P[i] * [.95, 1.05, 1]) for i in (0, 2, 3, 5, 7, 8)]
    return done(L, reach=.7)
def hoop_(r, th, n=16, sq=1.0):
    """a ring standing up, seen from -y"""
    A = np.arange(n + 1) / n * TAU; return pipe(np.stack([np.cos(A) * r, 0 * A, np.sin(A) * r * sq], 1), th, 5, n, GOLD1, ends=(None, None))
def strip3(P, w, y, col, a=.60):
    P = np.asarray(P, float); d = unit(np.gradient(P, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; q = np.concatenate([P - n, P + n]); m = len(P); s = Skin(np.stack([q[:, 0], 0 * q[:, 0] + y, q[:, 1]], 1), [t for i in range(m - 1) for t in ((i, i + 1, m + i + 1), (i, m + i + 1, m + i))]); X = s.p[s.f]; f = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 1] > 0; s.f = np.where(f[:, None], s.f[:, ::-1], s.f); s.n = np.tile(V(0, -1.0, 0), (len(q), 1)); paint_(s, col); s.a[:] = a; return s
# ----------------------------------------------------------------
def phase(r, p, y=0.0):
    """the moon at p (0 new, .5 full, 1 new again) as a disc set in stone, facing -y"""
    n = 11; t = np.linspace(-1, 1, n); w = np.sqrt(np.clip(1 - t * t, 0, 1)); k = math.cos(p * TAU); lo, hi = (k * w, w) if p <= .5 else (-w, -k * w)
    A = np.arange(18) / 18 * TAU; d = plate(np.stack([np.cos(A), np.sin(A)], 1) * r, '#3436a0', y=y); d.a[:] = .7; L = [d, at(hoop_(r * 1.04, r * .10, 18), (0, y, 0))]; L[-1] = shine(paint_(L[-1], PALE_), .50)
    if .03 < p < .97: q = np.stack([np.concatenate([lo, hi]) * r * .92, np.full(2 * n, y - .03), np.concatenate([t, t]) * r * .92], 1); s = Skin(q, [z for i in range(n - 1) for z in ((i, n + i, n + i + 1), (i, n + i + 1, i + 1))]); s.n = np.tile(V(0, -1.0, 0), (2 * n, 1)); paint_(s, '#fff2c8'); s.a[:] = .06; L.append(s)
    return L
def sleeping_moon(r):
    """the full moon, asleep: a round face to -y"""
    b = ball((0, 0, 0), (r, r * .42, r), '#ffeec0', 22, 14); b.a[:] = .30; dye(b, '#ffffff', ss(.2, .9, b.p[:, 2] / r) * .6); dye(b, '#ffc8a8', ss(-.3, -1, b.p[:, 2] / r) * .5); T = tree_of(b); hit = lambda x, z: np.array(T.ray_cast(Vector((x, -9, z)), Vector((0, 1, 0)))[0])
    for s in (-1, 1): dye(b, '#ff9ab8', ss(.26, .10, np.linalg.norm(b.p[:, [0, 2]] / r - [s * .52, -.20], axis=1)) * ss(0, -.1, b.p[:, 1]) * .8)
    L = [b] + [q for s in (-1, 1) for q in shut_eye(T, s * r * .38, r * .12, r * .20, '#6a4ab8', r * .035)] + [pipe([hit(x * r, z * r) - [0, .01, 0] for x, z in ((-.20, -.34), (-.09, -.41), (.09, -.41), (.20, -.34))], r * .026, 4, 6, '#6a4ab8')] + [ball(tuple(hit(0, -.10 * r)), (r * .085, r * .07, r * .075), '#ffe0b0', 7, 5)]; L[-1].a[:] = .30; return L
@make('moon_gate')
def _():
    """a great crescent planted with its horns down; round it the moon waxes and wanes, and at the top the full one sleeps"""
    n = 49; TH = np.radians(np.linspace(-134, 134, n)); L = []; W = ss(math.radians(92), math.radians(134), np.abs(TH)); so = np.stack([8.0 * np.sin(TH), 8.75 + 8.0 * np.cos(TH)], 1); si = np.stack([6.35 * np.sin(TH), 7.75 + 6.35 * np.cos(TH)], 1); mid = so * .5 + si * .5; so, si = lerp(so, mid, W[:, None] * .62), lerp(si, mid, W[:, None] * .62); D = lerp(1.35, .62, W)
    u = np.clip((np.abs(np.degrees(TH)) - 116) / 18, 0, 1)[:, None]; sg = np.sign(TH)[:, None]; k_ = int(np.argmin(np.abs(np.degrees(TH) - 116))); e = (so[k_], si[k_]); m0 = (e[0] + e[1]) / 2; h0 = (e[0] - e[1]) / 2; M_ = np.concatenate([sg * lerp(m0[0], 6.05, u), lerp(m0[1], 2.55, u)], 1); H_ = np.concatenate([sg * lerp(h0[0], .46, u), lerp(h0[1], 0, u)], 1); far = u > 0; so, si = np.where(far, M_ + H_, so), np.where(far, M_ - H_, si); mid = (so + si) / 2
    P = lambda k, y: np.stack([lerp(si, so, k)[:, 0], y, lerp(si, so, k)[:, 1]], 1); prof = [(0, -.72), (.10, -1), (.90, -1), (1, -.72), (1, .72), (.90, 1), (.10, 1), (0, .72)]; b = loft(np.stack([P(k, D * y) for k, y in prof], 1), BLUE_, (True, True)); b = fix(b, np.concatenate([np.repeat(np.stack([mid[:, 0], 0 * D, mid[:, 1]], 1), 8, 0)])); b = crisp(b, 30); moonlit(b, 2, 17, '#4a3aa4', '#4c54c0', '#8a98ff'); L.append(b)
    for k, w in ((.02, .30), (.98, .34)):      # its pale edges, before and behind
        for y in (-1, 1): q = P(k, D * y); L.append(shine(paint_(pipe(q + [0, y * .02, 0], np.interp(np.arange(n), [0, n // 2, n - 1], [.10, w * .62, .10]), 5, n - 1, PALE_, ends=('tip', 'tip')), PALE_), .56))
    g = rng(5)
    for y in (-1, 1):      # hewn stones where the smooth has gone
        for i in (5, 10, 14, 20, 27, 33, 37, 41): a, c = i, i + 1; k0, k1 = ((.16, .5), (.52, .84))[g.randint(2)]; F = lambda k, j, o: V(lerp(si, so, k)[j][0], (D[j] + o) * y, lerp(si, so, k)[j][1]); q = np.array([[F(k0, a, .10), F(k1, a, .10), F(k1, c, .10), F(k0, c, .10)], [F(k0, a, -.1), F(k1, a, -.1), F(k1, c, -.1), F(k0, c, -.1)]]); s = loft(q, pick_(g, ('#7680ec', '#8f6ed6', '#8a94f2')), (True, True)); s = fix(s, s.p * 0 + s.p.mean(0)); s.a[:] = .84; L.append(crisp(s, 20))
    PH = []      # the moon's month
    for i, t in enumerate((-112, -88, -64, -38, 38, 64, 88, 112)): j = (t + 134) / 268 * (n - 1); m = np.array([np.interp(j, np.arange(n), mid[:, e]) for e in (0, 1)]); d = float(np.interp(j, np.arange(n), D)); r = (.40, .52, .62, .74, .74, .62, .52, .40)[i]; p = (0, .13, .25, .38, .62, .75, .87, 1)[i]; PH += [(m, d, r, p)]
    for m, d, r, p in PH: L += put(phase(r, p), (m[0], -d - .06, m[1])) + put(put(phase(r, 1 - p), (0, 0, 0), (0, 0, 180)), (m[0], d + .06, m[1]))
    F = sleeping_moon(1.62); L += put(F, (0, -1.32, 15.45)) + put(F, (0, 1.32, 15.45), (0, 0, 180)) + [at(gold(hoop_(1.72, .15, 26)), (0, y * 1.36, 15.45)) for y in (-1, 1)]
    for i, (t, l) in enumerate(((-46, 1.7), (-31, 3.1), (-15, 1.9), (2, 3.6), (17, 2.2), (32, 3.3), (47, 1.5))):      # stars on threads, well above a man
        j = (t + 134) / 268 * (n - 1); x, z = (float(np.interp(j, np.arange(n), si[:, e])) for e in (0, 1)); L += [pipe([(x, 0, z + .1), (x, 0, z - l)], .022, 3, 1, '#a8b4ff', ends=(None, None)), at(star(.40 if i % 2 else .30, .4, ('#ffe08a', '#c8fff8', '#ffc8f0')[i % 3], .08), (x, 0, z - l - .3), (0, 0, i * 50 - 90)), shine(ball((x, 0, z - l * .5), .075, '#ffffff', 5, 4), .1)]
    for s in (-1, 1):      # the plinths: way between them 9
        for w, d, z0, z1, c in ((3.0, 3.1, -1.5, .55, '#6a4cae'), (2.6, 2.7, .55, 2.0, '#5a64cc'), (2.1, 2.1, 2.0, 2.75, '#6a74d8')): q = crisp(ringed([(z0, rrect(w, d, .18)), (z1 - .10, rrect(w, d, .18)), (z1, rrect(w - .2, d - .2, .18))], c), 35); q.a[:] = .80; L.append(at(q, (s * 6.05, 0, 0)))
        for w, d, z in ((3.0, 3.1, .55), (2.6, 2.7, 2.0), (2.1, 2.1, 2.75)): q = crisp(ringed([(z - .13, rrect(w + .16, d + .16, .2)), (z + .03, rrect(w + .16, d + .16, .2)), (z + .08, rrect(w - .1, d - .1, .2))], PALE_), 35); q.a[:] = .62; L.append(at(q, (s * 6.05, 0, 0)))
        L += [at(rune(k, .95, .15, '#ffe08a', .08), (s * 6.05, -1.37, .82)) for k in ((0,) if s < 0 else (1,))] + put([rune(0 if s < 0 else 1, .95, .15, '#ffe08a', .08)], (s * 6.05, 1.37, .82), (0, 0, 180)); L.append(cluster((s * 7.35, -.9 * s, .0), (s * .6, -.3 * s, 1), .62, 4 + s, 5, 0 if s < 0 else 1, .30, 0)); L.append(grass(np.array([(s * (4.7 + .5 * i), y, 0) for i in range(6) for y in (-1.8, 1.8)]), 26, .55, 8 + s))
    return done(L, reach=1.2)
def pick_(g, c): return c[g.randint(len(c))]
def fix(s, mid):
    """turned so that it looks away from the points mid (one for each corner, or for the first of them)"""
    m = np.broadcast_to(np.asarray(mid, float), (len(mid), 3)); X = s.p[s.f]; n = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); c = X.mean(1); q = s.p.copy(); q[:len(m)] = m[:len(q)]; q[len(m):] = s.p.mean(0); o = q[np.minimum(s.f[:, 0], len(q) - 1)]; k = ((c - o) * n).sum()
    if k < 0: s.f = s.f[:, ::-1]
    s.n = None; return s
# ----------------------------------------------------------------
def even(n): i = np.arange(n) + .5; z = 1 - 2 * i / n; a = i * 2.39996; k = np.sqrt(1 - z * z); return np.stack([np.cos(a) * k, np.sin(a) * k, z], 1)
def band(r, w, th, n=48, col='#cfd6ff', a=.58):
    """a flat hoop lying about the nought: w broad (up), th thick"""
    A = np.arange(n) / n * TAU; R_ = lambda q, z: np.stack([np.cos(A) * q, np.sin(A) * q, 0 * A + z], 1); s = loft(np.array([R_(r - th / 2, -w / 2), R_(r + th / 2, -w / 2), R_(r + th / 2, w / 2), R_(r - th / 2, w / 2), R_(r - th / 2, -w / 2)]), col, (False, False)); X = s.p[s.f]; m = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); c = X.mean(1); o = c * [1, 1, 0]; o = unit(o) * r
    if ((c - o) * m).sum() < 0: s.f = s.f[:, ::-1]
    s.n = None; s = crisp(s, 30); s.a[:] = a; return s
def world(kind, r=.62):
    """a little world to ride on a ring; its pole up"""
    g = rng(kind + 3); c = ('#3ab49a', '#f0b45a', '#e8f2ff', '#2a9ae0', '#8a5ce0')[kind]; b = ball((0, 0, 0), r, c, 14, 10); q = noise(b.p[:, 0] * 2.6 + kind * 5, b.p[:, 1] * 2.6, b.p[:, 2] * 2.6); dye(b, ('#7ae08a', '#ffdc9a', '#8ab8ff', '#7af0e0', '#c89aff')[kind], ss(.48, .60, q)); b.a[:] = .45; L = [b]
    on_ = lambda a, e, L_, k=1.0: oriented(L_, V(math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))) * r * .97, V(math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))), k)
    house = lambda wall, roof: [crisp(box((.20, .18, .16), .01, wall, at_=(0, 0, .08)), 40), crisp(turn([(.17, .15), (0, .34)], 4, roof), 20)] + [glow(plate(np.array([(-.035, 0), (.035, 0), (.035, .07), (0, .10), (-.035, .07)]), '#fff0a0', (0, -.095, .04)), None, .04), at(glow(plate(np.array([(-.035, 0), (.035, 0), (.035, .07), (0, .10), (-.035, .07)]), '#fff0a0', (0, -.095, .04)), None, .04), (0, 0, 0), (0, 0, 180))]
    tree = lambda col, h=.30: [crisp(turn([(.10, .05), (.0, h)], 5, col), 20), crisp(turn([(.08, h * .5), (0, h * 1.3)], 5, sunny(C(col), .6)), 20)]
    puff = lambda col, k: [turn([(.022, -.02), (.018, .06)], 4, '#c89a6a'), ball((0, 0, .06 + .10 * k), (.12 * k, .12 * k, .11 * k), col, 7, 5)]
    if kind == 0: L += on_(0, 90, house('#fff0d8', '#ff7ab8')) + [q for a, e in ((20, 40), (110, 35), (200, 50), (290, 30), (60, 5), (170, -5), (250, 10), (330, -10)) for q in on_(a, e, puff(('#5ae08a', '#a8f08a', '#ff9ad0', '#48c8a0')[(a // 10) % 4], .8 + (a % 3) * .25))]
    if kind == 1: L += [z for a, e, k in ((30, 60, 1.0), (150, 40, .8), (270, 35, 1.2)) for z in on_(a, e, [crisp(turn([(.20, 0), (0, .30)], 4, '#fff0c8'), 20)], k)] + [at(band(r * 1.55, .02, r * .42, 24, '#ffe8b8', .30), (0, 0, 0), (18, 10, 0))]
    if kind == 2: L += on_(80, 75, house('#c8584a', '#ffffff')) + [q for a, e in ((0, 40), (130, 45), (220, 35), (300, 55), (40, -5), (180, 0)) for q in on_(a, e, tree('#5ad0d8'))]
    if kind == 3: L += on_(0, 80, [crisp(at(turn([(.05, 0), (.13, .08), (.12, .10), (0, .09)], 8, '#ff8a4a'), (0, 0, 0), (0, 0, 0), (1.5, .8, 1)), 40), pipe([(0, 0, .08), (0, 0, .42)], .012, 4, 1, '#fff0c8'), two(paint_(cloth(np.array([[(0, 0, .14), (0, 0, .40)], [(.10, .03, .14), (.02, .01, .40)], [(.20, .0, .14), (.03, 0, .38)]]), '#fff6e0', .01), '#fff6e0'))]) + on_(200, 20, [horn([(0, 0, -.05), (0, 0, .16)], .06, 6, '#5a8af0', 2)] + [two(at(leaf(.20, .12, '#5a8af0', -.3, .2, 3, '#b8e0ff'), (0, 0, .15), aim_flat(s * 80, 35))) for s in (-1, 1)])
    if kind == 4: L += [z for i, (a, e) in enumerate(((0, 85), (80, 45), (200, 40), (310, 50), (140, -10))) for z in on_(a, e, [shard(.42 - .04 * i, .085, 5, *(('#38e0e8', '#e8ffff') if i % 2 == 0 else ('#ff6ab8', '#ffe8f4')), .16, i)])] + [at(moon(.24, .3, '#ffe08a', .08, 280, 20), (r * 1.25, 0, r * .75))]
    for q in L: q.a = np.minimum(q.a, .50)
    return L
@make('armillary')
def _():
    """silver rings about a star that went out, but not quite; on every ring rides a little world, a light in its window. Its nought is its middle"""
    L = [glow(ball((0, 0, 0), 1.10, '#ffc878', 14, 9), None, .08)]; g = rng(3)
    for i, d in enumerate(even(30)):      # the crust, in odd pieces, light in the cracks
        d = unit(np.asarray(d, float) + g.normal(0, .10, 3)); m = 4 + i % 3; A = (np.arange(m) + g.uniform(-.28, .28, m)) / m * TAU + g.uniform(0, 6); q = np.stack([np.cos(A) * g.uniform(.8, 1.25), np.sin(A)], 1) * g.uniform(.26, .54) * g.uniform(.85, 1.15, m)[:, None]; h = 1.18 + g.uniform(0, .20); c = ('#4a48b8', '#6a52c4', '#5a64d0', '#8478dc')[g.randint(4)]
        s = loft(np.array([np.column_stack([q * .8, 0 * A - .24]), np.column_stack([q, 0 * A - .04]), np.column_stack([q * .66, 0 * A + g.uniform(.02, .12)])]), c, (True, True)); s = crisp(s, 25); dye(s, '#ff9a5a', ss(-.12, -.22, s.p[:, 2])); s.a = np.where(s.p[:, 2] < -.12, .25, .74); L += oriented([s], d * h, unit(d + g.normal(0, .12, 3)))
    RINGS = ((5.22, (90, 0, 0), .42, .16, PALE_), (4.58, (24, 18, 0), .30, .14, '#c0ccff'), (3.94, (-38, -16, 0), .30, .14, PALE_), (3.30, (62, 40, 0), .26, .12, '#c0ccff'), (2.66, (-70, 28, 0), .24, .12, PALE_)); M = [R(*q[1]) for q in RINGS]; A = np.arange(180) / 180 * TAU; Q = [np.stack([np.cos(A) * r, np.sin(A) * r, 0 * A], 1) @ m.T for (r, *_), m in zip(RINGS, M)]
    done_ = []
    for i, ((r, e, w, th, col), m) in enumerate(zip(RINGS, M)):
        q = [band(r, w, th, 54 - 4 * i, col, .52)] + [gold(band(r, w * .28, th * 1.35, 54 - 4 * i, GOLD1, .55))]
        if i in (0, 1): k = 14 - 2 * i; q += [at(at(rune((j * 3 + i) % 10, w * 1.25, .17, '#ffe89a', .06), (0, -r - th * .72, -w * .62)), (0, 0, 0), (0, 0, j / k * 360 + 9)) for j in range(k)] if i == 0 else []
        q += [shine(at(ball((0, 0, 0), .10, '#fff8e0', 6, 4), (math.cos(a) * r, math.sin(a) * r, w * .5 + .05)), .06) for a in np.arange(8) / 8 * TAU + i]; L += [at(z, (0, 0, 0), m) for z in q]
        far = np.min([np.min(np.linalg.norm(Q[i][:, None] - Q[j][None], axis=2), 1) for j in range(len(Q)) if j != i] + ([np.min(np.linalg.norm(Q[i][:, None] - np.array(done_)[None], axis=2), 1) * .45] if done_ else []), 0); b = int(np.argmax(far)); p = Q[i][b]; done_.append(p); print('   world', i, 'clear by', round(float(far[b]), 2)); L += put(world(i, (.70, .60, .60, .50, .46)[i]), tuple(p), (g.uniform(-14, 14), g.uniform(-14, 14), g.uniform(0, 360)))
    ax = pipe([(0, 0, -5.75), (0, 0, -1.1)], .07, 6, 1, PALE_); L += [shine(q, .5) for q in (ax, pipe([(0, 0, 1.1), (0, 0, 5.75)], .07, 6, 1, PALE_))] + [at(star(.42, .4, '#ffe08a', .08), (0, 0, 5.8)), at(moon(.36, .3, '#ffe08a', .08, 290, 90), (0, 0, -5.75))]
    return done(L, ground=None, reach=.8)
# ----------------------------------------------------------------
@make('safe_light')
def _():
    """a night-light as a child has: a small star asleep in the moon, under a quilt, on a pillar with a step to sit on"""
    L = []
    for z0, z1, r, c in ((-.6, .20, .80, '#6a4cae'), (.20, .42, .58, '#5a64cc')): A = np.arange(6) / 6 * TAU + TAU / 12; o = np.stack([np.cos(A), np.sin(A)], 1); q = crisp(ringed([(z0, o * r), (z1 - .05, o * r), (z1, o * (r - .05))], c), 35); q.a[:] = .80; L.append(q); q = crisp(ringed([(z1 - .07, o * (r + .035)), (z1 + .01, o * (r + .035)), (z1 + .035, o * (r - .05))], PALE_), 35); q.a[:] = .50; L.append(q)
    L.append(shine(at(band(.60, .03, .05, 6, CYAN_), (0, 0, .235), (0, 0, 30)), .08))
    s = turn([(.40, .42), (.27, .62), (.20, 1.1), (.175, 1.6), (.21, 1.98), (.36, 2.12), (.40, 2.20), (0, 2.22)], 12, BLUE_, bump=lambda A, z: .07 * np.cos(A * 6 + z * 1.6) * ss(.5, .7, z) * ss(2.1, 1.9, z)); moonlit(s, .3, 2.2, '#5a44b0', None, '#aab4ff'); dye(s, PALE_, ss(2.15, 2.2, s.p[:, 2])); L += [crisp(s, 45)] + [at(band(r, .07, .06, 14, PALE_, .45), (0, 0, z)) for r, z in ((.225, 1.0), (.205, 1.72), (.40, 2.17))]
    L += [at(at(rune(k, .30, .16, '#a8fff4', .05), (0, -.214, 1.18)), (0, 0, 0), (0, 0, a)) for k, a in ((0, 0), (1, 120), (3, 240))]
    c = V(0, 0, 2.93); m = moon(.74, .42, '#ffe8a8', .16, 226, 90, .40); L += [at(m, c)] + [shine(ball((s * .70 * math.cos(math.radians(23)), 0, 2.93 + .74 * math.sin(math.radians(23)) + .02), .055, '#fff8d8', 6, 4), .05) for s in (-1, 1)]
    A = np.arange(40) / 40 * TAU; k = .33 + .27 * ((1 + np.cos(5 * (A - math.pi / 2))) / 2) ** 1.25; o = np.stack([np.cos(A) * k, np.sin(A) * k], 1); b = slab(o, .24, .07, '#b8fff4', .10); dye(b, '#6ae0f0', ss(.15, .0, np.abs(b.p[:, 1])) * .8); b.a[:] = .12; T = tree_of(b); hit = lambda x, z: np.array(T.ray_cast(Vector((x, -9, z)), Vector((0, 1, 0)))[0]); F = []
    for e in (-1, 1): F += shut_eye(T, e * .120, .135, .058, '#2a4a9c', .013, False); ch = ball(tuple(hit(e * .20, .055)), (.042, .012, .030), '#ff9ac0', 6, 4); ch.a[:] = .3; F.append(ch)
    F.append(pipe([hit(x, z) - [0, .004, 0] for x, z in ((-.05, .035), (0, .012), (.05, .035))], .010, 4, 4, '#2a4a9c')); z0 = 2.93 + .27; L += put([b] + F + put(F, (0, 0, 0), (0, 0, 180)), (0, 0, z0), (0, 8, 0))
    # the quilt, tucked over its lower half and hanging over the moon's edge, before and behind
    def S(x, z): x, z = np.asarray(x, float), np.asarray(z, float); t = (z / .92 - .5) * 2; d = .30 - .10 * t ** 2 + .02 * np.sin(x * 14); return np.stack([x * (1 + .05 * np.abs(t)), t * .36 + 0 * x, 2.93 - .07 - .26 * np.abs(t) ** 2.2 + .04 * np.cos(x * 9) * np.abs(t) + .06 * np.exp(-(x / .30) ** 2) * (1 - np.abs(t))], -1)
    q = cells(1.02, .92, 6, 8, ('#ff7ab8', '#ffd25a', '#8a6cff', '#7af0e0', '#fff0f8', '#ff9a6a'), 4, gap=0, S=S); X = q.p[q.f]; 
    if np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2].mean() < 0: q.f = q.f[:, ::-1]
    q.n = None; q.normals(); q.a[:] = .55; L.append(two(q)); H = [S(np.linspace(-.51, .51, 9), np.full(9, z)) for z in (.0, .92)]; L += [shine(pipe(h, .028, 5, 8, '#fff6e8'), .5) for h in H]
    P = np.array([(math.cos(a) * .95, math.sin(a) * .95, 0) for a in np.arange(7) / 7 * TAU + .4]); L.append(grass(P, 16, .34, 5)); L += [at(starflower(.34, .15, i, ('#fff0b0', '#bfe8ff', '#ffc8f0')[i % 3]), P[i]) for i in (0, 1, 3, 4, 6)]
    return done(L, reach=.3)
if __name__ == '__main__': run('ruins/evernight')
