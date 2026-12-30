"""Nine small roofs on the squares, a town's own way each: under them the game sets a tailor's loom or a scribe's desk (town/<hub>/booth.glb).
LIMIT=900 python tools/zite/bl.py tools/zite/make/build_a/booths.py [names] [out=folder]      names: millbrook lanternroot anvilrest aurenhal saffra stiltmere emberhall gullsrest lastlight
Each 3.6 wide, 2.8 deep, open to the front (-y here, +z in the game) and at its sides, a low wall or a cloth behind; its posts near x 1.62, y 1.18, half a metre into the ground;
nothing under the front edge lower than 2.3 m but the lantern at (1.25, -.95), whose light is about 2.25 high. No two have the same outline from afar."""
import os, sys; _H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _H); sys.path.append(os.path.join(os.path.dirname(_H), 'build_b'))
from craft import *
from craft import _nrm
LX, LY = 1.25, -.95; FOUR = [(x, y) for y in (-1, 1) for x in (1, -1)]
def hung(kind, top, h, col, z=2.50, **k): return [at(lantern(kind, h, col, hang=top - z, **k), (LX, LY, top))]
def weave(S, nx, nz, col, seed=0, ref=(0, 9, 1.5), th=.03, back=None, var=.05):
    """a cloth of coloured squares on the surface S(u, v) with two sides: col(i, j) says which; ref: a point behind it"""
    g = rng(seed); i, j = (q.ravel() for q in np.meshgrid(np.arange(nx), np.arange(nz), indexing='ij')); n = len(i); U = np.stack([i, i + 1, i + 1, i], 1).ravel() / nx; W = np.stack([j, j, j + 1, j + 1], 1).ravel() / nz; P = S(U, W); N = _nrm(S, U, W, ref); K = np.repeat(np.array([tone(C(col(a, b)), g.uniform(1 - var, 1 + var), 1, g.uniform(-4, 4)) for a, b in zip(i, j)]), 4, 0); F0 = (np.arange(n)[:, None, None] * 4 + np.array([(0, 1, 2), (0, 2, 3)])[None]).reshape(-1, 3); o = []
    for d in (1, -1):
        p = P + N * th / 2 * d; T = p[F0]; f = F0.copy(); bad = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * N[F0[:, 0]]).sum(1) * d < 0; f[bad] = f[bad][:, ::-1]; s = Skin(p, f); s.c = K.copy() if d > 0 or back is None else np.tile(C(back), (len(p), 1)); o.append(crisp(s, 60))
    return o
def sheet(P, col, nu=14, nv=4, th=.03, back=None, fold=.04, folds=5, hem=None, hem_=.10):
    """a cloth hanging in soft folds from (x0, z0) to (x1, z1) on the plane y: P = (x0, x1, y, top, foot)"""
    x0, x1, y, zt, zf = P; U, W = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); k = .35 + .65 * W; q = np.stack([lerp(x0, x1, U), y + fold * k * np.sin(U * folds * TAU), lerp(zt, zf, W) - .02 * np.cos(U * folds * TAU) * W], -1); s = cloth(q, col, th, back or col); wv = np.concatenate([np.sin(U.ravel() * folds * TAU)] * 2); dye(s, dusky(s.c, .5), ss(.1, 1, wv) * .45); s.w[:] = 0
    if hem: dye(s, hem, ss(1 - hem_ - .02, 1 - hem_ + .02, np.concatenate([W.ravel()] * 2)))
    return s
def still_(L):
    for q in flat(L): q.w = q.w * 0
    return L
# ----------------------------------------------------------------
@make('millbrook/booth')
def _():
    """a cottage's roof without the cottage: green shingles, a gutter in which flowers grow, a dovecote on the ridge"""
    BLUE_, FL = '#3f9ad8', ('pink', 'yellow', 'white', 'coral'); g = Gable(3.20, 1.18, 3.78, 2.70, over=.34, eave=.34, k=.55, sweep=.26); A = roof(g, ('#79c24c', '#5fae4a', '#9ad25a'), 3, .42, .06, 'soft', HONEY, ('#ff8a62', '#ff7a5a'), .12, .09, odd_col='#ffd060', vw=.17)
    A += [board([(-1.80, y, 2.53), (1.80, y, 2.53)], .12, .13, CREAM, seed=3) for y in (-1.18, 1.18)] + [board([(x, -1.42, 2.62), (x, 1.42, 2.62)], .10, .10, HONEY, seed=5) for x in (-1.62, -.54, .54, 1.62)] + [board([(s * 1.62, -1.18, 2.64), (s * 1.62, 0, 3.60)], .09, .10, HONEY, (0, 1, 1), seed=7) for s in (1, -1)] + [board([(s * 1.62, 1.18, 2.64), (s * 1.62, 0, 3.60)], .09, .10, HONEY, (0, 1, 1), seed=8) for s in (1, -1)]
    for x in (-.87, .87): q = put(flowerbox(1.72, FL, int(x * 10) + 20, BLUE_, 13), (x, -1.60, 2.49), (0, x * -2.5, 0)); A += q[:1] + q[3:]
    A += [box((.13, .33, .29), .025, CREAM, at_=(x, -1.60, 2.49 + abs(x) * .04)) for x in (-1.72, 0, 1.72)]
    b = [box((.40, .36, .40), .03, CREAM, at_=(0, 0, .20)), plate(arch(.15, .15, 10, 'ring'), '#5a3a5a', (0, 0, .15), -.186), rim(arch(.15, .15, 10, 'ring'), .035, .03, HONEY, -.18), bx((.04, .14, .03), (0, -.24, .09), HONEY)]; b[2].p[:, 2] += .15
    b += [at(box((.34, .56, .05), .015, ('#ff7a5a', '#ff9468')[s > 0]), (s * .125, 0, .465), (0, s * 40, 0)) for s in (1, -1)]; A += put(b, (-.78, 0, 3.80), (0, 3, 8)) + [at(bird('#5fb8ff', '#ff8a6a', 1.3), (.62, 0, 3.80), (0, 0, 38))]
    A = crook(A, 2.6, 3.8, 4.2, (.05, 0), .10, 0, 1.0, .03, 2)
    L = [post(2.56, .072, BLUE_, 8, i, .55, 'flat') for i in range(4)]; L = [at(q, (x * 1.62, y * 1.18, 0)) for q, (x, y) in zip(L, FOUR)] + [turn([(.10, z - .035), (.105, z), (.10, z + .035)], 8, CREAM) for z in ()]
    L += palings(-1.53, 1.53, .205, -.04, lambda x: .98 + .05 * math.cos(x * 2.0), 1.18, CREAM, .055, 4) + [board([(-1.60, 1.18, 1.06), (0, 1.18, 1.10), (1.60, 1.18, 1.06)], .16, .07, HONEY, seed=4)] + [at(plate(heart_(.115), '#ff7a7a', y=y), (x, 0, .60), (0, 0, a)) for x in (-1.02, 0, 1.02) for y, a in ((1.128, 0),)] + [at(plate(heart_(.115), '#ff7a7a'), (x, 1.232, .60), (0, 0, 180)) for x in (-1.02, 0, 1.02)]
    L += climber([(-1.68, 1.20, 0), (-1.72, 1.10, .8), (-1.66, 1.22, 1.6), (-1.72, .95, 2.42)], (-1, 0, .1), .42, 44, 3, ('rose', 'white'), 14, size=.21, r=.085, stem_=.026) + put(posy(.80, .50, .30, FL, 9, 7, lv=26, m=2, lf=1.25), (-1.74, -1.02, -.03), (0, 0, 82))
    return done(L + A + hung('house', 2.62, .42, '#ffb53a'), reach=.45)
# ----------------------------------------------------------------
@make('lanternroot/booth')
def _():
    """the cap of a great mushroom on four roots that came up to carry it; it shines beneath, and little ones have settled on the roots"""
    LEAF_, BK = ('#1f7a8c', 'teal', '#6fe8b0'), '#8a62a4'; f = Field(V(-2.3, -1.75, -.72), V(2.3, 1.75, 3.15), .058)
    for x, y in FOUR: f.chain([V(x * 1.80, y * 1.30, -.55), V(x * 1.68, y * 1.20, .20), V(x * 1.58, y * 1.12, 1.15), V(x * 1.50, y * 1.06, 2.0), V(x * 1.02, y * .70, 2.62), V(0, 0, 2.84)], [.20, .175, .112, .100, .13, .46], .10); f.limb(V(x * 1.66, y * 1.18, .26), V(x * 2.02, y * 1.02, -.12), .085, .05, .08); f.limb(V(x * 1.62, y * 1.16, .22), V(x * 1.40, y * 1.46, -.12), .08, .05, .08)
    r = blob(f, 1240, BK); q = noise(np.arctan2(r.p[:, 1] - np.sign(r.p[:, 1]) * 1.12, r.p[:, 0] - np.sign(r.p[:, 0]) * 1.58) * 1.6, r.p[:, 2] * .5, 3.0); dye(r, '#b58ac8', ss(.52, .8, q) * .7); dye(r, '#5c4486', ss(.45, .2, q) * .7); dye(r, '#58a86a', ss(.42, .0, r.p[:, 2]) * .75); dye(r, '#f0a0dc', ss(2.45, 2.80, r.p[:, 2]) * .85); L = [r]
    c = cap_(2.22, 1.42, '#9458dc', '#ff9fd8', 28, .26, 3, '#fff0c8', 12, .50, .022, 28, (.42, .05), .115); s = c[0]; h = s.p[:, 2]; dye(s, '#c868d4', ss(.42, -.05, h) * ss(-.40, -.2, h) * .65); dye(s, '#7a48c8', ss(.9, 1.5, h) * .5); L += [at(q, (0, 0, 2.70), (0, 0, 0), (1, .75, 1)) for q in c]
    for k, (z, a, ph) in enumerate(((.22, .07, 0), (.48, .09, 2.1), (.76, .08, 4.0), (1.02, .06, 1.0))): X = np.linspace(-1.58, 1.58, 7); L.append(pipe([(x, 1.14 + .07 * math.sin(x * 3.4 + ph + k), z + a * math.sin(x * 2.6 + ph)) for x in X], [.050, .062, .055, .062, .048], 6, 10, (BK, '#74528e')[k % 2]))
    L += [at(leaf(l, l * .50, ('#1f7a8c', '#2f9a98')[i % 2], .16, .10, 6, '#7ff0c0', .55, .3), (x, 1.21 + .05 * (i % 2), -.03), aim_flat(180 + a, 80 - 4 * (i % 3))) for i, (x, l, a) in enumerate(((-1.20, .98, 26), (-.78, 1.14, 12), (-.30, 1.0, -10), (.16, 1.16, 6), (.62, 1.0, -8), (1.08, 1.08, -20)))]
    L += [pipe([(x, 1.14, -.3), (x + .05, 1.16, .5), (x - .03, 1.13, 1.12 + .1 * (i % 2))], [.062, .055, .035], 6, 4, '#74528e') for i, x in enumerate((-1.0, -.38, .30, .95))]
    L += [at(mushroom(h_, r_, c_, 'cream', 'white', 8, seed=i, a=.45), p) for i, (h_, r_, c_, p) in enumerate(((.40, .20, '#3fd8c8', (-.70, 1.13, 1.02)), (.27, .14, '#3fd8c8', (-.48, 1.12, 1.03)), (.34, .17, '#ff8a5a', (.66, 1.14, 1.0)), (.36, .18, '#3fd8c8', (-1.98, -.98, 0))))]
    L += [at(shelf(r_, '#ff9ad8', .6, seed=i, n=7), p, (0, 0, a)) for i, (r_, p, a) in enumerate(((.24, (-1.66, -1.14, 1.30), -40), (.17, (-1.62, -1.10, 1.58), -20), (.22, (1.68, 1.06, 1.42), 100)))] + [fern_((1.72, 1.32, 0), .55, 6, 2, LEAF_[1:]), fern_((-1.30, 1.36, 0), .50, 6, 3, LEAF_[1:]), fern_((1.95, -.95, 0), .34, 5, 4, LEAF_[1:])]
    L += [at(snail('#ffb53a', 2.1), (-1.02, -.78, 3.33), aim(unit((-.42, -.50, .9))) @ R(0, 0, 30))]
    for x, l in ((-1.05, .62), (-.45, .42), (.15, .70), (.80, .46)): P = [(x, 1.24, 2.42), (x + .03, 1.27, 2.42 - l * .5), (x, 1.25, 2.42 - l)]; L += [pipe(P, .012, 3, 3, '#2f8a7a', ends=(None, None)), blooms([P[1], P[2]], .075, ('#8ff0ff', '#ff9fd8'), int(x * 9) + 20, (0, -1, -.4), a=.5), leaves(np.array([(x, 1.25, 2.42 - l * t) for t in (.2, .4, .6, .8)]), np.array([(s, -.2, -.5) for s in (1, -1, 1, -1)]), (0, -1, .3), .07, .16, C('#3fae8a'), sway=.2, seed=3)]
    return done(L + hung('globe', 2.78, .46, '#ffb53a'), reach=.45)
# ----------------------------------------------------------------
@make('anvilrest/booth')
def _():
    """cut stone and a vault of copper, a lamp on a chain: dwarves build a stall for a thousand years"""
    import anvilrest as A
    A.look(**A.ANVIL); L = []; FORGE = '#ff8424'
    for x, y in FOUR: L += [A.block((.50, .50, 1.0), (x * 1.62, y * 1.18, -.55), 'plinth', (.90, .90)), A.block((.33, .33, 1.92), (x * 1.62, y * 1.18, .43), 'stone', (.90, .90)), A.block((.48, .48, .17), (x * 1.62, y * 1.18, 2.33), 'trim')]
    L += [A.block((.34, 3.10, .22), (x * 1.62, 0, 2.49), 'stone') for x in (1, -1)] + [A.block((3.10, .30, .22), (0, y * 1.18, 2.49), 'wall') for y in (1, -1)]
    v, zf = A.vault(3.34, 2.36, 1.06, .20, .32, 3, 2.3, 15, .16, .10, True, 4, .7); L.append(at(v, (0, 0, 2.70)))
    for a, y in ((0, -1.30), (180, 1.30)): L.append(at(A.gablewall(3.20, zf, .22, 'wall', .02, 5), (0, y, 2.70), (0, 0, a)))
    L.append(at(A.face(.36, merry=True, beard=5, long=.62, seed=3), (0, -1.33, 3.16)))
    for a, y in ((180, 1.30),): e = [A.gilt(at(hoop_(.27, .20, .10, 10), (0, -.05, .42), (90, 0, 0))), glow(at(gem_(.21), (0, -.03, .42), (90, 0, 0)), None, .34)]; L += put(e, (0, y, 2.72), (0, 0, a))
    L += [at(A.zig(.95, .20, 4, .055), (x, -1.305, 2.80)) for x in (.98, -.98)]
    L += [at(A.zig(.20, .15, 1, .05), (x * 1.62, -1.180 - .165 + .0055 * i - .004, 1.20 + i * .13)) for x in (1, -1) for i in range(3)]
    L += [A.block((2.95, .30, 1.30), (0, 1.20, -.30), 'under'), A.block((3.02, .46, .14), (0, 1.20, .98), 'trim')]
    for a, y in ((0, 1.05), (180, 1.35)): L += put([laid(2.95, .98, .62, .33, A.ANVIL['stone'], 5 + a, .06)], (0, y, 0), (0, 0, a))
    top = 3.30; n = 6; z = np.linspace(top - .05, 2.62, n); L += [metal(at(link_(.052, .015), (LX, LY, q), (0, 0, 90 * (i % 2))), 'iron') for i, q in enumerate(z)] + [A.lantern((LX, LY, 2.54), .92, 0, FORGE)]
    L += [at(mug_('#ff9a4a'), (-.92, 1.14, 1.12))]
    return done(L, reach=.45)
def hoop_(r, r1, d, n):
    """a ring lying flat: outer radius r, inner r1, d thick"""
    from stiltmere import hoop
    return hoop([(r1, 0), (r, 0), (r, d * .7), (r - .03, d), (r1, d)], n, 'gold')
def link_(r, t):
    A = np.arange(8) / 8 * TAU; P = np.array([(math.cos(a) * r, 0, math.sin(a) * r * 1.6) for a in A]); q = [np.array([p * (1 + e / r) + V(0, y, 0) for e, y in ((t, 0), (0, t), (-t, 0), (0, -t))]) for p in P]; q.append(q[0]); s = loft(np.array(q), 'darksteel', (False, False)); s.f = s.f if (s.normals() * (s.p - np.repeat(np.array(list(P) + [P[0]]), 4, 0)[:len(s.p)])).sum() > 0 else s.f[:, ::-1]; s.n = None; return crisp(s, 40)
def gem_(r):
    s = crisp(turn([(r, -.02), (r, .03), (r * .62, .10), (0, .10)], 8, '#ff9a3a'), 25); dye(s, '#ffd88a', s.p[:, 2] > .06); return s
def mug_(col): s = turn([(.066, 0), (.075, .02), (.075, .16), (.060, .16), (.060, .12), (0, .12)], 8, col); dye(s, '#fff4dc', (s.p[:, 2] > .15) * 1.0); return fuse([s, pipe([(.07, 0, .13), (.13, 0, .12), (.13, 0, .05), (.07, 0, .04)], .014, 5, 6, col)])
# ----------------------------------------------------------------
@make('aurenhal/booth')
def _():
    """white and gold; a turquoise tent that rises to a point, with a ribbon at its tip"""
    WH, TQ, GO = '#fff8ea', '#22b8b6', 'gold'; gl = lambda s: metal(s, 'gold'); c = Cone(1.62, 2.70, 4.22, .28, .62, sq=3.6, sy=.765); S = c.S(); n = 16; L = []; o = .5 / n
    L += still_([gore(S, i / n + o, (i + 1) / n + o, 0, 1, (TQ, WH)[i % 2], .05, 2, 5, back=('#148a92', '#d8e8ee')[i % 2]) for i in range(n)]); U = np.linspace(0, 1, n * 2 + 1) + o; Q = S(U, U * 0 + 1.0); m = (Q[1:] + Q[:-1]) / 2; L += still_(tongues(Q, .20, (WH, WH, TQ, TQ), unit(m - [0, 0, 2.6]) * [.05, .05, 0])) + [gl(pipe(Q, .026, 4, 32, GO, ends=(None, None)))]
    for x, y in FOUR: p = turn([(.14, -.5), (.14, .16), (.105, .22), (.075, .34), (.068, 1.4), (.075, 2.22), (.115, 2.32), (.115, 2.40), (.06, 2.46), (.06, 2.74)], 8, WH); L += [at(crisp(p, 40), (x * 1.62, y * 1.18, 0)), at(gl(ball((0, 0, 2.84), .115, GO, 8, 6)), (x * 1.62, y * 1.18, 0)), at(gl(turn([(.085, .33), (.10, .36), (.085, .39)], 8, GO)), (x * 1.62, y * 1.18, 0))]
    L += [bx((3.3, .09, .11), (0, y * 1.18, 2.47), WH) for y in (1, -1)] + [bx((.09, 2.4, .11), (x * 1.62, 0, 2.47), WH) for x in (1, -1)] + [gl(bx((3.3, .02, .035), (0, -1.235, 2.47), GO))]
    L += [gl(crisp(turn([(.11, 4.06), (.05, 4.20), (.13, 4.32), (.13, 4.38), (.04, 4.50), (.055, 4.56), (0, 4.98)], 8, GO), 40)), turn([(.0, 2.86), (.07, 2.92), (.07, 2.98), (.04, 3.04), (.04, 4.1)], 7, WH)]; P = [(0, 0, 4.70), (.30, .05, 4.80), (.62, -.05, 4.72), (.98, .04, 4.80), (1.28, 0, 4.72)]; s = lock(P, [.20, .19, .17, .15, .02], [.03] * 5, (0, -1, 0), '#ff7fb0', '#ffc0d8', 8, .2, 4); L.append(s)
    L += [bx((3.1, .16, .10), (0, 1.18, .95), WH), bx((3.1, .18, .12), (0, 1.18, .08), WH)] + [at(crisp(turn([(.035, .14), (.075, .34), (.035, .62), (.05, .90)], 6, WH), 45), (x, 1.18, 0)) for x in np.linspace(-1.32, 1.32, 9)]
    w = sheet((-1.52, 1.52, 1.24, 2.44, 1.02), '#dff6f2', 20, 4, .03, '#c4e6ea', .035, 5, TQ, .14); L += [w] + [at(star4(.30, '#ffc53d'), (0, y, 1.84), (0, 0, a)) for y, a in ((1.185, 0), (1.295, 180))] + [at(star4(.13, '#ffc53d'), (x, 1.180, 1.90), (0, 0, 0)) for x in (-.80, .80)]; [glow(q, None, .72) for q in L[-4:]]
    g = rng(4)
    for x, y, l, m in ((-1.74, -1.32, .74, 20), (-1.42, -1.44, .36, 9), (1.76, -1.32, .44, 11), (1.76, 1.30, .66, 14), (-1.76, 1.30, .50, 12)):
        t = np.linspace(0, 1, m); w_ = .13 * (1 - t) ** .7 + .02; q = np.stack([x + g.uniform(-1, 1, m) * w_, y + g.uniform(-1, 1, m) * w_, 2.52 - l * t], 1); L += [blooms(q, .10 - .055 * t, ('#a87af0', '#c8a0ff', '#8a5ae0', '#e0c8ff'), 5 + m, q - np.array([x * .8, y * .8, 9]) * [1, 1, 0] - [0, 0, 2.2], .1), leaves(q[:5] + [0, 0, .06], q[:5] * [.3, .3, 0] + g.uniform(-.5, .5, (5, 3)) - [0, 0, .3], (x, y, 1.5), .13, .24, C('#4fb070'), sway=.1)]
    return done(L + hung('house', 2.72, .42, '#ffc04a'), reach=.45)
def star4(r, col, k=.36, n=4, d=.0): a = np.arange(2 * n) / (2 * n) * TAU + math.pi / 2; return plate(np.stack([np.cos(a), np.sin(a)], 1) * np.where(np.arange(2 * n) % 2 == 0, r, r * k)[:, None], col, y=d)
# ----------------------------------------------------------------
@make('saffra/booth')
def _():
    """a striped sail slung between two high poles and two low ones, a carpet for a back wall, tassels wherever there was room"""
    import saffra as F
    F.look(**F.SAFF); OR, CR, LAP, PL, SAF, GO = '#ff8a3c', '#fff0d6', '#2456c8', '#a83a78', '#ffb02e', 'gold'; gl = lambda s: metal(s, 'gold'); H = {(1, -1): 2.74, (-1, -1): 3.95, (1, 1): 3.72, (-1, 1): 2.72}; X, Y = 1.92, 1.42
    def S(u, v):
        u, v = np.asarray(u, float), np.asarray(v, float); pu, pv = np.sin(u * math.pi), np.sin(v * math.pi); x = (2 * u - 1) * (X - .20 * pv); y = (2 * v - 1) * (Y - .16 * pu); z = H[1, -1] * u * (1 - v) + H[-1, -1] * (1 - u) * (1 - v) + H[1, 1] * u * v + H[-1, 1] * (1 - u) * v; return np.stack([x, y, z - .10 * (pu * (1 - pv) + pv * (1 - pu))], -1)
    n = 9; L = still_([gore(S, i / n, (i + 1) / n, 0, 1, (OR, CR)[i % 2], .0, 2, 9, back=('#d8622e', '#f0d8b8')[i % 2]) for i in range(n)]); T = np.linspace(0, 1, 2 * n + 1)
    for v in (0, 1): L += still_(tongues(S(T, T * 0 + v), .20, (LAP, LAP, SAF, SAF)[::1], (0, (2 * v - 1) * .03, 0))) + [gl(pipe(S(T, T * 0 + v), .022, 4, 18, GO, ends=(None, None)))]
    for u in (0, 1): L.append(pipe(S(T * 0 + u, T), .022, 4, 12, LAP, ends=(None, None)))
    for (x, y), z in H.items(): a, b = V(x * 1.60, y * 1.16, -.55), V(x * (X + .04), y * (Y + .03), z + .10); m = (a + b) / 2 + V(-x * .05, 0, .1); L += [pipe([a, m, b], [.085, .068, .058], 7, 5, '#b06a3a'), gl(at(turn([(.06, -.04), (.095, .04), (.06, .13), (.03, .16), (.045, .20), (0, .40)], 7, GO), b)), turn([(.0, 0)], 3) if 0 else at(crisp(turn([(.15, -.1), (.14, .10), (.09, .16)], 7, LAP), 40), (a[0] + x * .04, a[1] + y * .03, 0))]
    for (x, y), z in H.items(): p = V(x * (X - .06), y * (Y + .06), z - .06); L += [pipe([p, p - [0, 0, .12]], .012, 3, 1, GO, ends=(None, None)), gl(ball(p - [0, 0, .15], .05, GO, 6, 4)), at(crisp(turn([(.055, -.30), (.05, -.12), (.02, 0)], 7, PL), 40), p - [0, 0, .17])]
    pal = (PL, LAP, SAF, OR, CR, '#1fc0b6'); nx, nz = 21, 15
    def pick_(i, j):
        a, b = abs(i - 10), abs(j - 7); d = a + b
        if a == 10 or b == 7: return PL
        if a == 9 or b == 6: return SAF
        if a == 8 or b == 5: return LAP if (a + b) % 2 else CR
        return (OR, OR, OR, CR, LAP, '#1fc0b6')[d] if d < 6 else SAF if d > 9 else PL
    R_ = lambda u, v: np.stack([(np.asarray(u) - .5) * 2.72, 1.24 + .035 * np.sin(np.asarray(u) * 15) * (.3 + np.asarray(v)), 2.28 - 1.90 * np.asarray(v)], -1); L += weave(R_, nx, nz, pick_, 3, th=.035, var=.03) + [pipe([(-1.98, 1.34, 2.36), (-1.36, 1.245, 2.31), (1.36, 1.245, 2.31), (1.98, 1.34, 2.36)], .045, 6, 6, '#b06a3a')] + [bx((.16, .10, .10), (x, 1.24, 2.31), PL) for x in (-1.2, -.6, 0, .6, 1.2)] + [bx((.05, .02, .11), (x, 1.24 + .045 * math.sin((x / 2.72 + .5) * 15), .33), CR) for x in np.linspace(-1.30, 1.30, 14)]
    zl = float(S(np.array([(LX + X) / 2 / X]), np.array([.17]))[0, 2]); L += [pipe([(LX, LY, zl), (LX, LY, 2.58)], .012, 4, 1, GO, ends=(None, None)), F.glow_lamp((LX, LY, 2.60), .86)]
    return done(L, reach=.45)
# ----------------------------------------------------------------
@make('stiltmere/booth')
def _():
    """two leaves of the great water lily on crooked canes, a mat of reed behind, floats and shells on a line; someone small is always there already"""
    import stiltmere as M
    CANE, PLUM, ROPE = M.POSTC, M.PLUM, M.ROPE; L = []
    for i, (x, y) in enumerate(FOUR): k = (1, -1, -1, 1)[i]; L += [pipe([(x * 1.70, y * 1.24, -.55), (x * 1.60 + .05 * k, y * 1.17, .8), (x * 1.66 - .06 * k, y * 1.20, 1.8), (x * 1.56, y * 1.10, 2.78)], [.105, .085, .076, .066], 7, 9, CANE), at(crisp(turn([(.13, -.1), (.145, .08), (.10, .18)], 7, M.AMB[1]), 45), (x * 1.655, y * 1.21, 0))]
    L += [pipe([(-1.86, y * 1.17, 2.50), (0, y * 1.19, 2.56 + .03 * y), (1.86, y * 1.17, 2.50)], .052, 6, 6, '#c08a62') for y in (1, -1)] + [pipe([(x * 1.62, -1.45, 2.60), (x * 1.62, 1.45, 2.60)], .05, 6, 3, '#c08a62') for x in (1, -1)] + [at(crisp(turn([(.088, -.09), (.10, 0), (.088, .09)], 7, ROPE), 40), (x * 1.60, y * 1.15, 2.53)) for x, y in FOUR]
    a = put([M.lily(2.20, .46, 3, up=.09, wave=.045, notch=-2.0, n=36, k=11)], (0, 0, 2.66), (0, -4, 0), (1, .80, 1)); L += a
    L += [pipe([(-.18, .12, 3.02), (-.42, .20, 3.28), (-.62, .16, 3.62)], [.10, .07, .05], 6, 5, '#5fae4a')] + put([M.lily(1.12, .30, 8, up=.12, wave=.07, notch=.4, n=22, k=8)], (-.62, .14, 3.56), (6, -11, 40), (1, .9, 1)) + [pipe([(-.62, .14, 3.8), (-.60, .14, 4.02)], .045, 5, 2, '#5fae4a'), at(M.lotus(.40, a=.62, seed=2), (-.60, .14, 3.98), (8, -8, 0))]
    L += [at(M.frog('#ffb53a', 1.0, '#fff4c0'), (.86, -.62, 3.02), (6, 4, 18))]
    X = np.linspace(-1.52, 1.52, 11); zz = lambda x: 2.52 - .07 * (1 - (x / 1.52) ** 2); L.append(pipe([(x, -1.27, zz(x)) for x in X[::2]], .014, 4, 8, ROPE, ends=(None, None)))
    for i, x in enumerate(X[1:-2]):
        if i % 3 == 0: L.append(M.glass((x, -1.27, zz(x) - .065), .062, ('#3fd0b0', '#ff8a5a', '#8a6ae0')[i // 3]))
        else: L.append(shell_(.105, ('#ffd0b0', '#ffb0c8', '#fff0dc')[i % 3], (x, -1.27, zz(x) - .01), i * 9 - 30))
    mat = lambda u, v: np.stack([(np.asarray(u) - .5) * 2.92, 1.18 + .05 * np.sin(np.asarray(u) * math.pi), 2.42 - 1.96 * np.asarray(v) + .02 * np.sin(np.asarray(u) * 21)], -1); L += weave(mat, 20, 7, lambda i, j: PLUM[2] if j in (1, 5) else ('#e2ae52', '#d09a48', '#ecc468', '#d8a850', '#b8b058')[(i * 3 + i // 4) % 5], 5, th=.05, var=.02)
    L += still_([M.fringe(lambda u, v: mat(u, v), 26, 4, .30, .12, v=1.0, ref=(0, 9, 1))]) if 0 else [leaves(np.array([(x, y_, .62) for x in np.linspace(-1.42, 1.42, 17)]), np.array([(.16 * math.sin(i * 2.3), .05, -1) for i in range(17)]), (0, s, .1), .15, .36, np.array([C(('#e2ae52', '#c98e3e', '#f0c870')[i % 3]) for i in range(17)]), sway=.1, seed=5) for y_, s in ((1.18, -1), (1.24, 1))]
    L += M.reeds([(-1.86, 1.34, 0)], 7, .95, 3, .16, 2) + [at(mushroom(.24, .13, '#ff7fc0', 'cream', 'white', 8, seed=1, a=.6), (1.86, 1.05, 0))]
    return done(L + [pipe([(LX, LY, 2.80), (LX, LY, 2.55)], .012, 3, 1, PLUM[1], ends=(None, None)), M.paper(.48, '#ffa726', (LX, LY, 2.56), 'round', 0, .08, 9, .26)], reach=.45)
def shell_(r, col, p, a=0):
    """a fan of a shell, hanging by its hinge"""
    t = np.linspace(-1.0, 1.0, 5); o = [(-.018, 0)] + [(math.sin(q) * r, -r * .35 - math.cos(q) * r * .75) for q in t] + [(.018, 0)]; s = crisp(slab(np.array(o), .03, .008, col, .02), 40); dye(s, '#ffffff', ss(-r * .7, -r * 1.05, s.p[:, 2]) * .6); return at(s, p, (0, 0, a))
# ----------------------------------------------------------------
@make('emberhall/booth')
def _():
    """crossed beams that end in beasts' heads, a patched quilt over them, and the snow has made itself comfortable on top"""
    import emberhall as E
    BL, RD, GO, SN = E.BLUE[0], E.RED[0], E.GOLD_[0], E.SNOW; L = []
    def S(sg):
        def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); return np.stack([sg * 1.92 * v ** .96, (u - .5) * (3.0 + .10 * v), 3.72 - 1.42 * (.42 * v + .58 * v ** 2.2) - .05 * np.cos(np.clip(u - .5, -.5, .5) * math.pi)], -1)
        return f
    for sg in (1, -1): L += weave(S(sg), 7, 6, lambda i, j: E.QUILT[(i * 2 + j * 3 + (i * j) % 4) % 7], 4 + sg, (0, 0, .5), .05, '#a8323e', .04)
    for sg in (1, -1): q = np.linspace(0, 1, 7); L += [pipe(S(sg)(q * 0 + u, q), .045, 5, 8, RD, ends=(None, 'round')) for u in (0, 1)] + [pipe(S(sg)(q, q * 0 + 1), .045, 5, 6, RD, ends=(None, None))]
    L.append(drift(S, SN, E.SNOWB))
    for y in (-1.34, 1.30):
        for sg in (1, -1):
            yy = y + sg * .07; P = [(sg * 1.80, yy, -.55), (sg * 1.70, yy, .9), (sg * 1.52, yy, 1.95), (sg * .98, yy, 2.86), (sg * .0, yy, 3.66), (-sg * .48, yy, 4.10)]; L += [board(P, [.17, .16, .15, .15, .14, .12], .13, BL, (0, 1, 0), 12, 3, .2, True, 0), board([(sg * 1.80, yy, -.5), (sg * 1.755, yy, .44)], .24, .19, RD, (0, 1, 0), 1, 4, .2, True, 0), metal(board([(sg * 1.757, yy, .43), (sg * 1.750, yy, .52)], .27, .22, GO, (0, 1, 0), 1, 5, .15, True, 0), 'gold')]
            if y < 0: L += put(head2(BL, RD, GO), (-sg * .46, yy, 4.08), (0, 0, 0) if sg > 0 else (0, 0, 0), 1.0) if sg > 0 else put([mirror(q) for q in head2(BL, RD, GO)], (-sg * .46, yy, 4.08))
            else: L.append(curl((-sg * .46, yy, 4.08), (-sg * .8, 0, .7), .15, .07, BL))
            L.append(E.heap((sg * 1.80, y, 0), .36, .17, sg + int(y * 3)))
        L.append(board([(-1.50, y, 2.44), (1.50, y, 2.44)], .13, .17, RD, (0, 0, 1), 1, 6))
    L += [bx((.13, .02, .13), (x, -1.44, 2.44), GO, (0, 45, 0)) for x in np.linspace(-1.05, 1.05, 6)]
    d = [at(plate(arch(.52, .52, 12, 'ring'), '#fff0d0', (0, 0, -.26)), (0, .012, 0), (0, 0, 180))] + E.flat_flower((0, 0), .0001, BL, GO, 6, 0)[:0] + [at(crisp(turn([(.33, 0), (.33, .05), (.27, .08), (0, .08)], 12, RD), 40), (0, 0, 0), (90, 0, 0)), at(crisp(turn([(.26, .06), (.26, .09), (0, .09)], 12, '#fff0d0'), 40), (0, 0, 0), (90, 0, 0))] + E.flat_flower((0, 0), .20, BL, GO, 6, -.10); L += put(d, (0, -1.42, 3.02))
    L += palings(-1.56, 1.56, .39, -.10, 1.02, 1.18, BL, .09, 5) + [board([(-1.66, 1.18, 1.08), (1.66, 1.18, 1.08)], .20, .10, RD, seed=3), ball((-.45, 1.18, 1.14), (1.0, .13, .09), SN, 10, 4), ball((.95, 1.18, 1.13), (.50, .12, .07), SN, 9, 4)] + put(E.folk(1.5, .84, 1), (0, 1.13, .08)) + put(E.folk(1.5, .84, 2), (0, 1.23, .08), (0, 0, 180))
    L += E.ice([S(sg)(np.array([u]), np.array([1.0]))[0] - [0, 0, .04] for sg in (1, -1) for u in (.12, .3, .42, .7, .86)], 3, .24, .035) + [at(bird('#ff4a3a', '#ffc04a', .9), (-.86, -1.38, 2.52), (0, 0, 25))]
    return done(L + hung('house', 2.95, .44, '#ff8a2a', core='#ffe08a', a=.28), reach=.45)
def drift(S, col, low, nu=16, nv=12):
    """one thick cover of snow over a ridge, its edge lying on both slopes S(1), S(-1)"""
    U = np.linspace(.012, .988, nu - 1); U = np.concatenate([U[:1], U, U[-1:]]); K = np.linspace(-1, 1, nv + 1); R_ = []; hs = []
    for i, u in enumerate(U):
        q = []
        for k in K:
            sg = 1 if k >= 0 else -1; vm = .47 + .13 * math.sin(u * 8 + sg * 1.3) + .07 * math.sin(u * 19 + sg * 3); a, b = np.array([u]), np.array([abs(k) * vm]); p = S(sg)(a, b)[0]; t = min(1, abs(k) * 2.2); n = unit(_nrm(S(sg), a, np.maximum(b, .02), (0, 0, .5))[0] * t + V(0, 0, 1 - t)); h = 0 if i in (0, nu) else .30 * (1 - abs(k) ** 4) ** .55 * (1 - abs(2 * u - 1) ** 9) ** .4 * (.85 + .15 * math.sin(u * 11 + k * 3)); q.append(p + n * (h + .022)); hs.append(h)
        R_.append(q)
    s = loft(np.array(R_), col, (False, False), False); s.f = s.f if s.normals()[:, 2].sum() > 0 else s.f[:, ::-1]; s.n = None; dye(s, low, ss(.17, 0, np.array(hs)) * .7); return crisp(s, 75)
def head2(c, c2, g):
    """a carved beast, its neck coming from below right, its nose to -x"""
    f = Field(V(-.62, -.22, -.30), V(.34, .22, .50), .022); f.chain([V(.22, 0, -.20), V(.06, 0, .02), V(-.06, 0, .16)], [.095, .11, .115], .03); f.limb(V(-.08, 0, .17), V(-.38, 0, .10), .115, .070, .04); f.ell(V(-.40, 0, .105), V(.075, .075, .060), .03); h = blob(f, 300, c); dye(h, c2, ss(-.33, -.40, h.p[:, 0]) * .9); dye(h, '#fff0d0', ss(.10, .04, h.p[:, 2]) * ss(-.02, -.08, h.p[:, 0]) * .8); L = [h]
    for y in (1, -1): L += [horn([(.0, y * .06, .24), (.10, y * .13, .38), (.24, y * .15, .40), (.30, y * .14, .30)], .045, 5, g, 5), ball((-.15, y * .095, .215), (.036, .024, .034), '#fff6e0', 6, 4), ball((-.165, y * .114, .213), (.018, .012, .022), 'ink', 5, 3), ball((-.445, y * .035, .135), (.016, .014, .014), 'ink', 4, 3)]
    return L + [at(metal(turn([(.125, -.03), (.142, 0), (.125, .03)], 8, 'gold'), 'gold'), (.13, 0, -.07), (0, -36, 0))]
# ----------------------------------------------------------------
@make('gullsrest/booth')
def _():
    """a boat turned over on four posts: it leaks no more than it did at sea"""
    import sea as W
    W.look(**dict(trim='#fff6e8', roof=('#2b4a92',), wood='#a8683e', metal='gold')); NAVY, WHI, YEL, RED_, SKY = '#2b4a92', '#fff4e2', '#ffc534', '#f0563a', '#8fc4f0'; L = []
    B = lambda t: 1.62 * np.maximum(1 - np.abs(t) ** 3.2, 0) ** .72 + .035; z0 = lambda t: 2.66 - .27 * np.abs(t) ** 2.2; z1 = lambda t: 3.98 - .42 * np.abs(t) ** 3
    def H(t, q, o=0.0):
        """the hull: t from stern to bow, q from the one rim (-1) over the keel (0) to the other (1), o outward"""
        t, q = np.asarray(t, float), np.asarray(q, float); a = (1 - np.abs(q)) * math.pi / 2; h = np.sin(a) ** .92; p = np.stack([t * 2.38 * (1 - .15 * np.abs(t) ** 4 * h ** 1.5), np.sign(q) * B(t) * np.maximum(np.cos(a), 0) ** .78, z0(t) + (z1(t) - z0(t)) * h], -1); m = np.stack([0 * t, p[..., 1] / 1.6, .25 + h * .9], -1); return p + unit(m) * np.asarray(o)[..., None]
    T = np.linspace(-1, 1, 15); E_ = (1, .80, .62, .44, .24, 0); col = (WHI, '#3a62b4', NAVY, '#3a62b4', NAVY)
    for sg in (-1, 1):
        for r_, (qa, qb) in enumerate(zip(E_[:-1], E_[1:])): R_ = [H(T, T * 0 + sg * q_, T * 0 + o_) for q_, o_ in ((qa, -.03), (qa, .05), (qb, .005))]; P = np.array(R_); s = loft(P, col[r_], (False, False), False); N = s.normals(); s.f = s.f if (N * (s.p - [0, 0, 3.0]) * [0, 1, 1]).sum() > 0 else s.f[:, ::-1]; s.n = None; L.append(crisp(s, 30))
        L.append(board(H(T[::2], T[::2] * 0 + sg, T[::2] * 0 + .03), .15, .13, WHI, (0, 0, 1), 14, 2, .2, True, 0))
    G_ = np.array([H(T[::2] * .985, T[::2] * 0 + q_, T[::2] * 0 - .07) for q_ in np.linspace(-1, 1, 9)]); s = loft(G_, '#d9a866', (False, False), False); s.f = s.f if (s.normals() * (s.p - [0, 0, 2.6]) * [0, 1, 1]).sum() < 0 else s.f[:, ::-1]; s.n = None; L.append(crisp(s, 40)); q_ = np.linspace(-.97, .97, 9)
    L += [pipe(H(q_ * 0 + t, q_, q_ * 0 - .08), .045, 5, 10, '#b87a48', ends=(None, None)) for t in (-.66, -.33, 0, .33, .66)] + [bx((.30, 2 * B(t) - .22, .06), (2.3 * t, 0, 2.98), '#e8c080') for t in (-.45, .45)]
    k_ = np.linspace(-1, 1, 11); L += [board(H(k_, k_ * 0, k_ * 0 + .06), .12, .15, RED_, (0, 0, 1), 14, 2, .15, True, 0)] + [board(np.concatenate([H(np.full(4, sg * 1.0), np.array([0, .35, .7, 1.0])) * [1, 0, 1] + [[-sg * .03, 0, .05], [sg * .03, 0, 0], [sg * .03, 0, 0], [sg * .03, 0, 0]], [H(sg * 1.0, 1.0) * [1, 0, 1] + [sg * .10, 0, -.10]]]), .12, .15, RED_, (sg, 0, .01), 8, 3, .15, True, 0) for sg in (1, -1)]
    for i, (x, y) in enumerate(FOUR): L += [pipe([(x * 1.64, y * 1.20, -.55), (x * 1.62, y * 1.18, 1.0), (x * 1.61, y * 1.16, 2.62)], [.105, .092, .085], 8, 5, WHI), turn([(.115, 0), (.115, .30), (.098, .31)], 8, SKY)]; L[-1] = at(crisp(L[-1], 40), (x * 1.64, y * 1.20, 0)); L += [at(turn([(.098, z - .03), (.112, z), (.098, z + .03)], 7, '#e8cf9a'), (x * 1.61, y * 1.165, 0)) for z in (2.18, 2.24, 2.30)]
    L += [board([(-1.90, y * 1.16, 2.56), (1.90, y * 1.16, 2.56)], .13, .14, SKY, seed=4) for y in (1, -1)]
    L += [at(W.gull(1.05, sleepy=True), (.55, 0, 4.09), (0, 0, 32)), at(W.buoy_ring(.27), (-1.62, -1.33, 1.42), (0, 0, 0))]
    t_ = np.linspace(-.66, .66, 12); P = H(t_, t_ * 0 - 1, t_ * 0 + .06) + [0, 0, -.05] - np.stack([0 * t_, 0 * t_, .02 * (np.arange(12) % 2)], 1); L.append(pipe(P, .013, 4, 10, '#e8cf9a', ends=(None, None))); L += still_(tongues(P, .24, (YEL, WHI, RED_, SKY, WHI), (0, -.02, 0), .018, True))
    sl = lambda u, v: np.stack([(np.asarray(u) - .5) * 3.0 * (1 - .05 * np.sin(np.asarray(v) * math.pi)), 1.22 + .10 * np.sin(np.asarray(u) * math.pi) * np.sin(np.asarray(v) * math.pi), 2.42 - 1.98 * np.asarray(v) + .07 * np.sin(np.asarray(u) * math.pi) * (np.asarray(v) * 2 - 1) * -1], -1); L += weave(sl, 8, 9, lambda i, j: SKY if j in (2, 6) else WHI, 2, th=.035, var=.0) + [pipe([sl(np.array([u]), np.array([v]))[0], (sg * 1.61, 1.17, z)], .014, 4, 1, '#e8cf9a', ends=(None, None)) for u, sg in ((0, -1), (1, 1)) for v, z in ((0, 2.46), (.5, 1.42), (1, .40))]
    p = [bx((.56, .05, .40), (0, 0, 0), YEL)] + [ball((x * .22, -.03, z * .14), .024, '#c98a3a', 5, 3) for x in (1, -1) for z in (1, -1)]; a, e = H(-.42, -.52, .05), H(-.42, -.40, .05) - H(-.42, -.64, .05); L += put(p, tuple(a), (-math.degrees(math.atan2(e[1], e[2])), 0, 0)); L += [at(W.lantern((0, 0, 0), .92, 0, '#ffb648'), (LX, LY, 2.62)), pipe([(LX, LY, 3.05), (LX, LY, 2.60)], .014, 4, 1, 'gold', ends=(None, None))]
    return done(L, reach=.45)
# ----------------------------------------------------------------
@make('lastlight/booth')
def _():
    """night-blue canvas with the stars sewn on that went out up there, slung between crossed poles; a splinter of the shard for a lamp, and the moth that loves it"""
    import lastlight as N
    N.look(**N.LAST); IND, VIO, LIL, GOLDL, LW = N.IND, N.VIO, N.LIL, N.GOLDL, N.LW; L = []; X = 1.98; rz = lambda x: 3.06 + .80 * (np.abs(x) / X) ** 2.1
    def S(sg):
        def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); x = (u - .5) * 2 * X; d = 1 - (1 - np.minimum(v, 1)) ** 1.55; return np.stack([x * (1 + .02 * v), sg * 1.56 * v, rz(x) - (rz(x) - 2.58) * d], -1)
        return f
    n = 9; T = np.linspace(0, 1, 2 * n + 1)
    for sg in (-1, 1): L += still_([gore(S(sg), i / n, (i + 1) / n, 0, 1, (IND, VIO)[i % 2], .035, 2, 5, back=('#2e2a78', '#5a42b4')[i % 2]) for i in range(n)]) + still_(tongues(S(sg)(T, T * 0 + 1), .20, (IND, IND, VIO, VIO), (0, sg * .03, 0))) + [metal(pipe(S(sg)(T, T * 0 + 1), .020, 4, 18, 'gold', ends=(None, None)), 'gold')]
    L.append(pipe([(x, 0, rz(x) + .02) for x in np.linspace(-X - .06, X + .06, 9)], .065, 6, 12, LW[0]))
    st = [(-1, .22, .30, .17), (-1, .50, .52, .22), (-1, .76, .32, .15), (-1, .13, .74, .12), (-1, .36, .80, .13), (-1, .66, .78, .14), (-1, .90, .66, .13), (1, .25, .35, .17), (1, .55, .60, .20), (1, .80, .40, .15)]
    L += [glow(N.on_(N.star8(r * (1.0), GOLDL, y=0, k=.42, n=4), S(sg)(np.array([u]), np.array([v]))[0], _nrm(S(sg), np.array([u]), np.array([v]))[0]), None, .42) for sg, u, v, r in st]
    for x, y in FOUR: L += [pipe([(x * 1.66, y * 1.22, -.55), (x * 1.61, y * 1.17, 1.1), (x * 1.64, y * 1.19, 2.50)], [.10, .080, .070], 7, 5, LW[(x + y) % 3]), at(crisp(turn([(.17, -.1), (.13, .12), (0, .15)], 7, '#8a86b4'), 40), (x * 1.655, y * 1.21, 0)), pipe([(x * 1.66, y * 1.30, 2.40), (x * 1.86, y * .30, 3.62), (x * 1.96, -y * .34, 4.42)], [.062, .055, .045], 6, 4, LW[1]), metal(ball((x * 1.96, -y * .35, 4.46), .075, 'gold', 7, 5), 'gold')]
    L += [at(crisp(turn([(.15, -.10), (.17, 0), (.15, .10)], 8, 'rope'), 40), (x * 1.90, 0, 3.92), (0, 0, 0)) for x in (1, -1)] + [board([(-1.80, y * 1.18, 2.50), (1.80, y * 1.18, 2.50)], .10, .10, LW[2], seed=3) for y in (1, -1)]
    P = sagline((-1.92, 0, 4.20), (1.92, 0, 4.20), .52, 9); L.append(pipe(P, .016, 4, 10, 'rope', ends=(None, None))); L += [N.lant(tuple(P[0] + (P[-1] - P[0]) * t - V(0, 0, .52 * 4 * t * (1 - t))), .50, c) for t, c in ((.17, '#ffd06a'), (.39, '#ff9fc8'), (.61, '#8ff0e8'), (.83, '#ffd06a'))]
    w = sheet((-1.54, 1.54, 1.20, 2.46, .34), '#4a3fa8', 20, 5, .03, '#3a3088', .04, 5, LIL, .09); L += [w] + [glow(at(star4(r, GOLDL, .40), (x, y, z), (0, 0, a)), None, .55) for x, z, r in ((0, 1.62, .30), (-.78, 1.90, .16), (.72, 1.30, .17), (-.60, 1.05, .13), (.84, 2.02, .13)) for y, a in ((1.135, 0), (1.265, 180))]
    sh = [at(gem(.50, .125, 6, '#4fd8e8', a=.22, seed=4, core=.2), (0, 0, 0), (180, 0, 0)), metal(crisp(turn([(.125, -.13), (.135, -.10), (.08, .0), (.02, .06)], 6, 'gold'), 40), 'gold')]; L += [pipe([(LX, LY, 2.95), (LX, LY, 2.60)], .014, 4, 1, 'gold', ends=(None, None))] + put(sh, (LX, LY, 2.50)) + [at(N.moth(.95, 27), tuple(S(-1)(np.array([.775]), np.array([.62]))[0] + [0, 0, .05]), (0, 0, 24))]
    return done(L, reach=.45)
if __name__ == '__main__':
    a = args(); build('__main__', 'town', [q + '/booth' for q in a if '=' not in q], next((q[4:] for q in a if q.startswith('out=')), None))
