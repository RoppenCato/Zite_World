"""What stands under the roofs of the tailor and the scribe (Robin's additions, 2, 2026-12-30), a dressmaker's figure, and the sunken chest.
python tools/zite/bl.py tools/zite/make/build_a/stalls.py [names] [out=folder]      The sizes are those of the game's stand-ins (tools/places/trades.py), which these replace: loom 1.6 wide, his side is the front; the scribe sits behind his desk (+y here)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from props import coin, book, paper
CLOTH = ('#ff7a6a', '#ffcf4a', '#1fb6b4', '#fff2dc', '#8f5fe0', '#4a80e0', '#f470b0', '#8fc83e', '#c43a48'); RED = '#9a4f3a'; INK = '#2e3566'
def ball_(p, r, col, w=9, h=6): return ball(p, (r, r, r) if np.isscalar(r) else r, col, w, h)
def turned(a, b, r, col=HONEY, n=8, seg=9, k=.16):
    """a turned rod from a to b: rings and swellings"""
    a, b = np.asarray(a, float), np.asarray(b, float); T = np.linspace(0, 1, seg); return pipe([lerp(a, b, t) for t in T], [r * (1 + k * math.sin(i * 2.6)) for i in range(seg)], n, seg - 1, col)
def yarn(p, r, col, seed=0, n=6):
    """a ball of wool, its thread laid round it"""
    b = ball_((0, 0, 0), r, dusky(C(col), .25), 8, 6); L = [b]; g = rng(seed)
    for i in range(n): a, e = g.uniform(0, 360), g.uniform(20, 90); L.append(at(pipe([(math.cos(t) * r * .985, math.sin(t) * r * .985, 0) for t in np.linspace(0, TAU, 10)], r * .12, 3, 9, tone(C(col), g.uniform(.92, 1.12))), (0, 0, 0), (e, 0, a)))
    return put(L, p)
def hang(w, h, p, cols, tilt=0, seed=0, n=9, m=6, wave=.02, fringe=None, back=None):
    """a woven cloth hanging from p (the middle of its upper edge), its stripes across: cols from above"""
    N = np.array([[V(x * w, -wave * math.sin(x * 14 + seed) * v - tilt * v, -h * v) for v in np.linspace(0, 1, m * 2 + 1)] for x in np.linspace(-.5, .5, n)]); s = cloth(N, cols[0], .014, back); v = -s.p[:, 2] / h; k = np.clip((v * len(cols)).astype(int), 0, len(cols) - 1); s.c = np.array([C(c) for c in cols])[k]; L = [s]
    if fringe: L += [pipe([(x * w, -wave * math.sin(x * 14 + seed) - tilt, -h), (x * w * 1.01, -wave * math.sin(x * 14 + seed) - tilt - .01, -h - .07)], [.011, .015], 4, 1, fringe) for x in np.linspace(-.47, .47, 12)]
    return put(L, p)
# ---------------------------------------------------------------- the loom
@make('loom_a')
def _():
    """an upright loom with half a cloth on it: the Zite over hills, as far as she has got; the shuttle rests where she stopped"""
    L = []; W = .74
    for x in (-W, W):
        s = 1 if x > 0 else -1; L += [board([(x, .32, -.12), (x, .30, 1.0), (x, .26, 1.92)], .13, .10, HONEY, (0, 1, 0), 3, s + 3), board([(x, -.36, -.12), (x, -.34, .94)], .12, .10, HONEY, (0, 1, 0), 2, s + 5), board([(x, -.56, .06), (x, .52, .06)], .13, .11, RED, (0, 0, 1), 2, s + 7), board([(x, -.38, .74), (x, .34, .78)], .10, .08, RED, (0, 0, 1), 2, s + 9)] + curl((x, .22, 1.90), (0, -1, .15), .10, .085, HONEY, 1.1, (1, 0, 0)) if False else [board([(x, .32, -.12), (x, .30, 1.0), (x, .26, 1.92)], .13, .10, HONEY, (0, 1, 0), 3, s + 3), board([(x, -.36, -.12), (x, -.34, .94)], .12, .10, HONEY, (0, 1, 0), 2, s + 5), board([(x, -.56, .06), (x, .52, .06)], .13, .11, RED, (0, 0, 1), 2, s + 7), board([(x, -.38, .74), (x, .34, .78)], .10, .08, RED, (0, 0, 1), 2, s + 9)]
        L += [ball_((x, .25, 1.985), .075, RED), metal(crisp(turn([(.05, 1.915), (.062, 1.93), (.05, 1.945)], 10, 'gold'), 40), 'gold')]; L[-1] = at(L[-1], (x, .25, 0)); L += [metal(ball_((x + s * .058, y, z), .022, 'gold', 6, 4), 'gold') for y, z in ((.31, .77), (-.35, .74), (.32, .06), (-.36, .06))]
    L += [turned((-W - .10, .30, 1.68), (W + .10, .30, 1.68), .070, RED, 9, 5, .0), turned((-W - .10, -.34, .84), (W + .10, -.34, .84), .080, RED, 9, 5, .0), turned((-W, -.26, .42), (W, -.26, .42), .055, HONEY, 7, 5, .1), board([(-W, .33, 1.30), (W, .33, 1.30)], .08, .05, HONEY, (0, 0, 1), 1, 2)]
    L += [at(pipe([(math.cos(a) * .075, math.sin(a) * .075, 0) for a in np.linspace(0, TAU, 9)], .016, 4, 8, HONEY), (sx * (W + .12), y, z), (0, 90, 0)) for sx in (1,) for y, z in ((.30, 1.68), (-.34, .84))] + [pipe([(W + .12, y - .10, z), (W + .12, y + .10, z)], .016, 4, 1, HONEY) for y, z in ((.30, 1.68), (-.34, .84))]
    a, b = V(0, .22, 1.70), V(0, -.40, .90); d = b - a; nrm = unit(np.cross(V(1, 0, 0), d)); nrm = nrm if nrm[1] < 0 else -nrm
    for k in range(26): x = -.60 + k * .048; L.append(pipe([a + V(x, 0, 0), a + d * .5 + V(x, 0, 0), b + V(x, 0, 0)], .0062, 3, 1, '#fff6e2' if k % 2 else '#ffe6b8', ends=(None, None)))
    # the picture, from below upwards: grass, hills, sky, half of the crystal: only where it is woven already
    nx, nz = 40, 26; q_ = lambda i, j: b + V(-.61 + i * 1.22 / nx, 0, 0) - d * (.62 * j / nz) + nrm * (.012 + .003 * ((i + j) % 2)); P, F, K = [], [], []; edge = [nz - 1 - int(1.5 + 1.4 * math.sin(i * .55) + .8 * math.sin(i * 1.7)) for i in range(nx)]
    def pic(u, t):
        q = abs(u + .10) / .15 + abs(t - .86) / .34
        if abs(u) > .56: return '#c43a48' if abs(u) < .585 else '#ffcf4a'
        if t < .13: return '#1f5a7a' if int(u * 33 + 100) % 4 else '#8ae0f0'
        if t < .27 + .07 * math.sin(u * 9 + 3): return '#2f8a6a'
        if t < .43 + .09 * math.sin(u * 7 + 1): return '#6cc04a'
        if q < 1: return '#c8fff8' if u + .10 < -.03 and q < .75 else '#35d8e0' if u + .10 < .05 else '#6a5ae8'
        if math.hypot(u - .36, (t - .72) * .62) < .075: return '#fff6d8'
        return ('#ffb45a', '#ff9a6a', '#ff86a0', '#c884ea', '#9a7af0')[min(4, int((t - .40) / .6 * 5))]
    for i in range(nx):
        for j in range(edge[i]): k = len(P); P += [q_(i, j), q_(i + 1, j), q_(i + 1, j + 1), q_(i, j + 1)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; c = tone(C(pic(-.61 + (i + .5) * 1.22 / nx, (j + .5) / nz)), .96 + .08 * ((i + j) % 2)); K += [c] * 4
    w = Skin(np.array(P), np.array(F)); w.c = np.array(K); w.n = np.tile(nrm, (len(P), 1)); w2 = Skin(np.array(P) - nrm * .010, np.array(F)[:, ::-1]); w2.c = np.array(K) * .8; w2.n = np.tile(-nrm, (len(P), 1)); L += [w, w2]
    e = b - d * .62; L += [turned(e + V(-.70, 0, .04) + nrm * .01, e + V(.70, 0, .04) + nrm * .01, .020, HONEY, 6, 3, 0), board([a + d * .30 + V(-.70, 0, 0) + nrm * .02, a + d * .30 + V(.70, 0, 0) + nrm * .02], .075, .045, RED, (0, 0, 1), 1, 4)]
    sh = ball((0, 0, 0), (.15, .040, .036), '#ffc83a', 10, 6); L += put([sh, ball_((0, -.022, .010), (.055, .030, .026), '#1fb6b4', 7, 5)], e + V(.33, -.06, .055), (0, -6, 8)); L.append(pipe([e + V(.20, -.05, .06), e + V(.05, -.07, .015), e + V(-.16, -.02, .0)], .008, 4, 6, '#1fb6b4'))
    L += hang(1.18, .34, (0, -.43, .80), ('#1f5a7a', '#ffcf4a', '#c43a48', '#ffcf4a', '#1f5a7a'), .03, 1, 9, 5, .016, '#fff0d0')
    L += [board([(x, -.52, .13), (x, .10, .20)], .15, .035, HONEY, (1, 0, 0), 1, int(x * 9) + 8) for x in (-.19, .19)] + yarn((.50, -.58, .105), .105, '#ff7a6a', 1) + yarn((.32, -.70, .08), .08, '#1fb6b4', 2) + yarn((.58, -.76, .07), .07, '#ffcf4a', 3) + [pipe([(.50, -.66, .03), (.38, -.86, .012), (.12, -.80, .012), (.05, -.62, .012)], .010, 4, 9, '#ff7a6a')]
    L += put([turn([(.035, 0), (.045, .02), (.018, .04), (.018, .13), (.045, .15), (.035, .17)], 8, HONEY), turn([(.03, .035), (.05, .06), (.05, .11), (.03, .14)], 8, '#8f5fe0')], (-.58, -.36, .915)) + put([turn([(.035, 0), (.045, .02), (.018, .04), (.018, .13), (.045, .15), (.035, .17)], 8, HONEY), turn([(.03, .035), (.05, .06), (.05, .11), (.03, .14)], 8, '#ffcf4a')], (-.46, -.35, .915))
    return done(L, reach=.25)
# ---------------------------------------------------------------- bolts of cloth
def bolt(col, L_=.50, r=.115, seed=0, pat=None):
    """a roll of cloth along x, its end hanging a little"""
    s = pipe([(-L_ / 2, 0, 0), (0, 0, 0), (L_ / 2, 0, 0)], r, 13, 8, col, ends=('flat', 'flat')); a = np.arctan2(s.p[:, 1], s.p[:, 2]); q = np.hypot(s.p[:, 1], s.p[:, 2]) / r
    if pat == 'stripe': dye(s, '#fff2dc', (np.sin(s.p[:, 0] * 50) > .2) * (q > .8) * (np.abs(s.p[:, 0]) < L_ * .48))
    if pat == 'band': dye(s, '#ffcf4a', (np.abs(np.abs(s.p[:, 0]) - L_ * .36) < .035) * (q > .8))
    ends = [];
    for x in (-L_ / 2, L_ / 2): sg = 1 if x > 0 else -1; ends += [pipe([(x + sg * .004, math.cos(t) * r * k * (1 - t / 40), math.sin(t) * r * k * (1 - t / 40)) for t in np.linspace(0, TAU, 9)], .008, 3, 8, dusky(C(col), .5)) for k in ((.62,) if sg < 0 else ())] + [pipe([(x, 0, 0), (x + sg * .035, 0, 0)], .024, 6, 1, HONEY)]
    return [s] + ends
@make('cloth_rolls')
def _():
    """bolts of cloth on three boards, one hangs out to be felt; a basket of wool and the great scissors on top"""
    L = []; g = rng(3)
    for x in (-.64, .64): L += [board([(x, .17, -.12), (x, .17, 1.72)], .09, .08, HONEY, (0, 1, 0), 2, int(x * 9) + 9), board([(x, -.17, -.12), (x, -.17, 1.50)], .09, .08, HONEY, (0, 1, 0), 2, int(x * 9) + 11), ball_((x, .17, 1.76), .060, RED, 8, 6), ball_((x, -.17, 1.54), .055, RED, 8, 6)] + [board([(x, -.20, z), (x, .20, z)], .06, .05, RED, (0, 0, 1), 1, 5) for z in (.26, .80, 1.34)]
    for z in (.31, .85, 1.39): L.append(board([(-.70, 0, z), (0, 0, z - .012), (.70, 0, z)], .44, .05, HONEY, (0, 0, 1), 3, int(z * 10)))
    P = ((.0, 'stripe'), (1, None), (2, 'band'), (3, None), (4, 'band'), (5, None), (6, 'stripe'), (7, None), (8, 'band')); k = 0
    for r, z in enumerate((.335, .875, 1.415)):      # rolls lie with their ends to the front, some along the board
        n = (4, 3, 2)[r]
        for i in range(n):
            q = P[k % 9]; c = CLOTH[(k * 4 + 2) % 9]; k += 1; x = (-.46 + i * .30) if r == 0 else (-.40 + i * .30) if r == 1 else (-.36 + i * .27); L += put(bolt(c, .46, .128, k, q[1]), (x, -.02 + g.uniform(-.03, .03), z + .128), (0, 0, 90 + g.uniform(-5, 5)))
        if r < 2: L += [put(bolt(CLOTH[(k * 5 + 1) % 9], .46, .110, k, 'stripe' if r else 'band'), ((-.31 + i * .30), -.01, z + .335), (0, 0, 90 + g.uniform(-6, 6))) for i in range(3 - r)]
    L = flat(L); L += hang(.30, .56, (.44, -.235, 1.105), ('#f470b0', '#fff2dc', '#f470b0', '#f470b0', '#ffcf4a', '#f470b0'), .035, 2, 7, 6, .018, '#fff2dc') + put(bolt('#f470b0', .34, .10, 2), (.44, -.12, .985), (0, 0, 4))
    # great scissors on the top board, a pincushion
    for s, a in ((1, 14), (-1, -14)): L += put([metal(crisp(slab(np.array([(-.018, 0), (.022, 0), (.016, .22), (.0, .30), (-.012, .22)]), .014, .004, 'steel'), 40), 'steel'), at(pipe([(math.cos(t) * .046, 0, math.sin(t) * .060 - .10) for t in np.linspace(0, TAU, 11)], .015, 5, 10, '#c43a48'), (0, 0, 0)), pipe([(0, 0, -.045), (0, 0, .02)], .016, 5, 1, '#c43a48')], (.34 + s * .015, -.02 - s * .008, 1.432), (0, 0, 0)) if False else put([metal(crisp(slab(np.array([(-.018, 0), (.022, 0), (.016, .22), (.0, .30), (-.012, .22)]), .014, .004, 'steel'), 40), 'steel'), pipe([(math.cos(t) * .046, 0, math.sin(t) * .060 - .10) for t in np.linspace(0, TAU, 11)], .015, 5, 10, '#c43a48'), pipe([(0, 0, -.045), (0, 0, .02)], .016, 5, 1, '#c43a48')], (.40, -.02, 1.432), R(0, 0, 70) @ R(90, a, 0))
    # a basket of wool before it
    bk = turn([(.12, .0), (.19, .06), (.215, .20), (.225, .22), (.20, .225), (.17, .16)], 18, 'straw', bump=lambda A, z: .05 * np.sin(A * 9 + np.round(z * 28) * math.pi)); dye(bk, dusky(C('straw'), .6), ss(.05, .0, bk.p[:, 2]) * .5); L += put([bk, pipe([(-.21, 0, .20), (-.17, 0, .38), (0, 0, .46), (.17, 0, .38), (.21, 0, .20)], .018, 6, 14, HONEY)] + yarn((-.08, -.05, .24), .095, '#8f5fe0', 4) + yarn((.09, -.02, .235), .090, '#8fc83e', 5) + yarn((.0, .09, .25), .085, '#ffcf4a', 6) + yarn((.02, -.09, .29), .070, '#ff7a6a', 7), (-.36, -.50, 0), (0, 0, 24)); return done(L, reach=.22)
# ---------------------------------------------------------------- the dressmaker's figure
@make('dress_form_a')
def _():
    """a dressmaker's figure on a turned foot: a robe half made upon it, one sleeve pinned on, the other still to come"""
    prof = [(.0, 1.02), (.150, 1.02), (.176, 1.05), (.182, 1.12), (.150, 1.24), (.142, 1.30), (.172, 1.42), (.186, 1.52), (.176, 1.60), (.120, 1.66), (.062, 1.69), (.052, 1.75), (.060, 1.77), (.0, 1.78)]; b = turn(prof, 18, '#f0d8b4', (1.12, .80)); L = [b, turn([(.0, 1.76), (.058, 1.765), (.066, 1.785), (.040, 1.80), (.026, 1.83), (.040, 1.86), (.0, 1.90)], 12, RED)]
    rob = turn([(.40, .30), (.405, .33), (.33, .60), (.25, .86), (.200, 1.02), (.196, 1.10), (.160, 1.24), (.154, 1.30), (.186, 1.42), (.202, 1.52), (.190, 1.585), (.150, 1.625)], 30, '#4a62d8', (1.10, .84), bump=lambda A, z: .055 * np.sin(A * 9) * ss(1.05, .4, z)); p = rob.p; dye(rob, '#6f8af4', ss(1.0, 1.6, p[:, 2]) * .5); dye(rob, '#2f3a9a', (np.sin(np.arctan2(p[:, 1] / .84, p[:, 0] / 1.10) * 9) < -.4) * ss(1.05, .7, p[:, 2]) * .5); L.append(rob)
    # the hem still held by white tacking stitches, the front seam open below, a panel of other cloth let in
    ell = lambda a, z, k=1.0: (lambda r: V(math.cos(a) * r * 1.10 * k, math.sin(a) * r * .84 * k, z))(np.interp(z, [.33, .60, .86, 1.02, 1.10, 1.24, 1.30, 1.42, 1.52, 1.585], [.405, .33, .25, .200, .196, .160, .154, .186, .202, .190]) * (1 + .055 * math.sin(a * 9) * float(ss(1.05, .4, z))))
    L += [pipe([ell(a, .40, 1.03), ell(a + .075, .40, 1.03)], .008, 3, 1, '#ffffff') for a in np.linspace(0, TAU, 32, endpoint=False)]
    for a, c in ((-1.57 - .24, '#ffcf4a'), (-1.57 + .24, '#ffcf4a')): L.append(pipe([ell(a * (1) , z, 1.035) for z in np.linspace(.36, 1.56, 12)], .017, 5, 12, c, flat=.5))
    pn = np.array([[ell(-1.57 + u * .22, z, 1.018) for z in np.linspace(.36, 1.55, 11)] for u in np.linspace(-1, 1, 7)]); q = cloth(pn, '#fff2dc', .010); dye(q, '#ff9ac0', (np.sin(q.p[:, 2] * 42) > .55) * .9); L += [q] + [metal(ball_(ell(-1.57, z, 1.05), .017, 'gold', 7, 5), 'gold') for z in (1.02, 1.14, 1.26, 1.38, 1.50)]
    L.append(pipe([ell(a, 1.10, 1.05) for a in np.linspace(0, TAU, 26)], .026, 6, 26, '#c43a48', flat=.6)); L += [pipe([ell(-.6, 1.10, 1.08), ell(-.6, 1.10, 1.08) + V(.03, -.03, -.14), ell(-.6, 1.10, 1.08) + V(.02, -.035, -.30)], [.02, .016, .022], 5, 5, '#c43a48', flat=.5), pipe([ell(-.6, 1.10, 1.08), ell(-.6, 1.10, 1.08) + V(.07, -.02, -.10), ell(-.6, 1.10, 1.08) + V(.09, -.03, -.22)], [.02, .016, .022], 5, 5, '#c43a48', flat=.5)]
    sl = pipe([(.185, 0, 1.56), (.30, -.01, 1.44), (.37, -.05, 1.28), (.40, -.10, 1.10)], [.085, .095, .105, .135], 12, 10, '#4a62d8', ends=(None, 'flat')); dye(sl, '#2f3a9a', ss(1.115, 1.09, sl.p[:, 2]) * .8); L += [sl, pipe([(.40 + math.cos(t) * .137, -.10 + math.sin(t) * .125, 1.115 + math.cos(t) * .035) for t in np.linspace(0, TAU, 15)], .017, 5, 14, '#ffcf4a')] + [pipe([V(.19, 0, 1.56) + V(math.sin(t) * .03, math.cos(t) * .095, math.sin(t) * .085), V(.19, 0, 1.56) + V(math.sin(t) * .03 + .03, math.cos(t) * .11, math.sin(t) * .10 + .02)], .006, 3, 1, '#ffffff') for t in np.linspace(0, TAU, 9, endpoint=False)]
    c0 = turn([(.0, 0), (.080, 0), (.086, .012), (.0, .016)], 14, '#ffcf4a'); L += [at(c0, (-.200, 0, 1.55), (0, -78, 0))]      # the shoulder without a sleeve shows the pinned seam
    L += [pipe([V(-.195, 0, 1.55) + V(-.012, math.cos(t) * .10, math.sin(t) * .10), V(-.195, 0, 1.55) + V(-.05, math.cos(t) * .125, math.sin(t) * .125)], .0045, 3, 1, 'steel') for t in np.linspace(.3, TAU + .3, 7, endpoint=False)] + [ball_(V(-.195, 0, 1.55) + V(-.055, math.cos(t) * .128, math.sin(t) * .128), .014, CLOTH[i % 5], 6, 4) for i, t in enumerate(np.linspace(.3, TAU + .3, 7, endpoint=False))]
    # the tape about the neck, the foot
    tp = pipe([(-.10, -.165, 1.18), (-.105, -.175, 1.36), (-.10, -.14, 1.56), (-.055, -.02, 1.70), (0, .055, 1.71), (.055, -.02, 1.70), (.10, -.14, 1.56), (.11, -.18, 1.40), (.10, -.175, 1.02), (.105, -.20, .86)], .022, 4, 34, '#fff6c8', flat=.22, up=(0, -1, .2)); L += [tp]; L += [turned((0, 0, .10), (0, 0, .50), .036, RED, 8, 7, .25), turn([(.0, .10), (.075, .10), (.085, .13), (.045, .17), (.0, .17)], 10, RED)] + [pipe([(math.cos(a) * .04, math.sin(a) * .04, .15), (math.cos(a) * .18, math.sin(a) * .18, .13), (math.cos(a) * .29, math.sin(a) * .29, .035), (math.cos(a) * .34, math.sin(a) * .34, .03)], [.030, .034, .028, .034], 7, 8, RED) for a in np.radians((-90, 30, 150))]
    return done(L, reach=.22)
# ---------------------------------------------------------------- the scribe
def roll(L_=.30, r=.052, col='#fff0cf', rib=None, seed=0, knob=False):
    """a rolled sheet along x"""
    s = pipe([(-L_ / 2, 0, 0), (L_ / 2, 0, 0)], r, 9, 3, col, ends=('flat', 'flat')); q = np.hypot(s.p[:, 1], s.p[:, 2]); e = np.abs(s.p[:, 0]) > L_ * .49; dye(s, '#e0b878', e * ss(r * .9, r * .2, q) * .9); L = [s]
    if rib: L += [pipe([(0, math.cos(t) * r * 1.06, math.sin(t) * r * 1.06) for t in np.linspace(0, TAU, 9)], .013, 4, 8, rib), ball_((0, -r * .2, r * 1.15), (.026, .018, .014), rib, 6, 4)]
    if knob: L += [ball_((x * (L_ / 2 + .012), 0, 0), .028, RED, 7, 5) for x in (1, -1)]
    return L
def quill(p, r, k=1.0, col='#fff8ec', tip='#7ab8ff'):
    """a feather to write with, its nib at the nought"""
    q = [(0, 0, 0), (.02, 0, .12), (.05, 0, .24), (.11, 0, .36)]; N = np.array([[V(*lerp(np.array(q[1]), np.array(q[3]), t)) + V(u * .034 * math.sin(math.pi * min(1, t * .8 + .18)) * (1 + .1 * math.sin(t * 20)), .010 * abs(u), -.02 * abs(u)) + V(.02 * math.sin(math.pi * t) * -1, 0, 0) for t in np.linspace(0, 1, 7)] for u in (-1, 0, 1)]); s = cloth(N, col, .006); dye(s, tip, ss(.26, .36, s.p[:, 2])); return put([s, pipe(q, [.006, .007, .006, .003], 4, 6, '#ffe0a0')], p, r, k)
@make('scribe_desk')
def _():
    """the scribe's desk: they sit behind it (+y); a slope with the open leaf, ink and quill, a lamp, and rolls to buy in front"""
    L = []
    for x in (-.70, .70):
        L += [box((.34, .60, .66), .03, RED, (1, 1, 1), at_=(x, 0, .41), belly=.02), box((.38, .64, .07), .02, HONEY, at_=(x, 0, .055)), box((.30, .52, .20), .02, RED, at_=(x, 0, -.06))]
        for k in range(3): L += [box((.26, .03, .165), .012, HONEY, at_=(x, -.305, .20 + k * .205)), metal(ball_((x, -.335, .20 + k * .205), .024, 'gold', 7, 5), 'gold')]
    tp = box((1.90, .80, .075), .024, HONEY, (4, 1, 1), at_=(0, 0, .8125)); streaks(tp, sunny(C(HONEY)), 2, 0, 7, .4, .1, .5); L += [tp, box((1.80, .74, .04), .01, RED, at_=(0, 0, .755)), box((1.10, .035, .42), .012, '#b8663f', at_=(0, -.22, .53))]
    # carved in the front: a roll with a star
    L += [metal(at(crisp(slab(np.array([(math.cos(a) * (.115 if i % 2 == 0 else .05), math.sin(a) * (.115 if i % 2 == 0 else .05)) for i, a in enumerate(np.arange(16) / 16 * TAU + math.pi / 2)]), .03, .008, 'gold'), 40), (0, -.25, .54)), 'gold')] + [pipe([(-.44, -.245, z), (.44, -.245, z)], .014, 5, 2, HONEY) for z in (.38, .70)]
    # the slope and the leaf being written: he reads it from +y
    sl = box((.66, .46, .05), .014, RED); L.append(at(sl, (.04, .14, .905), (13, 0, 0))); X, Y = np.meshgrid(np.linspace(-.27, .27, 7), np.linspace(-.19, .19, 7), indexing='ij'); lf = cloth(np.stack([X, Y, .030 + .012 * np.cos(X * 9) + .05 * np.clip(-Y - .13, 0, 1)], -1), '#fff4d8', .006); O = [lf] + [bx((.40 - .10 * (i % 3), .012, .004), (.03 * (i % 2), .12 - i * .045, .046), INK) for i in range(5)] + [at(turn([(.040, 0), (.040, .012), (0, .016)], 8, '#c43a48'), (.18, -.14, .045))]; L += put(O, (.04, .14, .905), (13, 0, 0)); L += quill((.20, .16, .965), (18, 26, 30), 1.25)
    ik = turn([(.0, 0), (.060, 0), (.066, .02), (.060, .06), (.030, .075), (.036, .095), (.022, .09), (.0, .07)], 10, '#3a56c8'); L += put([ik, metal(crisp(turn([(.034, .080), (.042, .090), (.034, .100)], 10, 'gold'), 40), 'gold')], (.48, .16, .85)) + quill((.485, .16, .90), (-10, 20, -30), 1.0, '#ff9ac0', '#c43a48')
    # the lamp: a brass foot, a shade of paper with light in it
    br = lambda P, n=12: metal(crisp(turn(P, n, 'gold'), 40), 'gold'); L += put([br([(.0, 0), (.105, 0), (.110, .015), (.05, .035), (.020, .06), (.030, .10), (.016, .13), (.016, .30), (.045, .32), (.0, .33)]), glow(turn([(.045, .315), (.095, .36), (.105, .42), (.085, .48), (.050, .51)], 12, '#ffd890'), None, .32), turn([(.215, .37), (.205, .385), (.135, .50), (.060, .575), (.040, .60), (.0, .605)], 16, '#1fa89e', bump=lambda A, z: .03 * np.cos(A * 8)), br([(.030, .600), (.040, .615), (.012, .64), (.020, .665), (.0, .69)], 8), glow(turn([(.200, .372), (.130, .485), (.055, .56)], 16, '#ffe0a0'), None, .55)], (-.64, .10, .85))
    # rolls to buy, their ribbons in the colours of what is in them; a tray keeps them from rolling off
    g = rng(5); cs = ('#f0482a', '#ffc02a', '#ff4a8a', '#4ab83a', '#5a7ad8', '#28b8e0'); L += [board([(-.40, -.37, .865), (.62, -.37, .865)], .045, .025, RED, (0, 0, 1), 1, 3)]
    for i, c in enumerate(cs): L += put(roll(.27, .048, '#fff0cf' if i % 2 else '#ffe6b8', c, i), (-.32 + i * .165, -.23, .900), (0, 0, 90 + g.uniform(-9, 9)))
    L += put(roll(.27, .048, '#fff0cf', cs[2]), (-.235, -.22, .982), (0, 0, 84)) + put(roll(.27, .048, '#ffe6b8', cs[0]), (.10, -.235, .982), (0, 0, 97)); L += put(book(.20, .27, .065, '#8f5fe0'), (.62, -.10, .852), R(0, 0, 30) @ R(0, 90, 0)) + put(book(.18, .24, .055, '#1fa89e'), (.61, -.10, .918), R(0, 0, 12) @ R(0, 90, 0)); L += put([turn([(.0, 0), (.035, 0), (.030, .05), (.0, .055)], 8, '#fff6e2'), glow(ball_((0, 0, .075), (.012, .012, .024), '#ffc84a', 6, 5), None, .05)], (.80, .24, .85)); return done(L, reach=.22)
@make('scroll_rack')
def _():
    """a rack of lozenges full of rolls; on top a small globe of light, books and a cat's cushion"""
    L = [box((1.38, .44, .12), .02, RED, at_=(0, 0, .05)), box((1.30, .40, .25), .02, RED, at_=(0, 0, -.06)), box((1.42, .46, .075), .02, HONEY, at_=(0, 0, 1.645)), box((1.24, .03, 1.52), .008, '#7a3a34', at_=(0, .185, .86))] + [board([(x, 0, .08), (x, 0, 1.62)], .42, .07, HONEY, (1, 0, 0), 2, int(x * 7) + 9) for x in (-.65, .65)]
    k = 0; W, z0, h = .615, .115, .497; g = rng(8); C6 = ('#f0482a', '#ffc02a', '#ff4a8a', '#4ab83a', '#5a7ad8', '#28b8e0', '#8f5fe0')
    for i in range(3):
        for s in (1, -1): L.append(board([(-W, .001 * s, z0 + h * i + (0 if s > 0 else h)), (W, .001 * s, z0 + h * i + (h if s > 0 else 0))], .36, .030, HONEY, (0, 0, 1), 1, i * 2 + s, bev=.1))
    cell = [(sx * .38, z0 + h * i + h * .5) for i in range(3) for sx in (-1, 1)] + [(0, z0 + h * i + d * h) for i in range(3) for d in (.24, .76)]
    for x, z in cell:      # each corner holds a small heap
        side = abs(x) > .2; low = -.055 if side else (-.115 if (z - z0) % h > h * .5 else -.075)
        for dx, dz in (((-.115, .0), (.0, .0), (.115, .0), (-.055, .095), (.060, .095)) if side else ((-.10, .0), (.10, .0), (.0, .085)) if (z - z0) % h < h * .5 else ((.0, .0), (-.06, .085), (.065, .085))):
            sx = np.sign(x) if side else 0; q = (x + sx * .10 + dx * (.8 if side else 1), -.03 + g.uniform(-.035, .02), z + low + dz + (0 if side else .0)); k += 1
            if g.random() < .08: continue
            L += put(roll(.32, .046, ('#fff0cf', '#ffe6b8', '#f8dca8')[k % 3], C6[k % 7] if k % 2 else None, k, k % 5 == 0), q, (0, 0, 90 + g.uniform(-4, 4)))
    L += put([metal(crisp(turn([(.0, 0), (.085, 0), (.075, .02), (.03, .04), (.05, .07), (.0, .07)], 10, 'gold'), 40), 'gold'), glow(ball_((0, 0, .165), .108, '#7fe8e0', 12, 9), None, .45), metal(pipe([(math.cos(t) * .118, 0, .165 + math.sin(t) * .118) for t in np.linspace(0, TAU, 15)], .010, 4, 14, 'gold'), 'gold')], (-.44, -.02, 1.68)) + put(book(.24, .32, .07, '#4a62d8'), (.16, -.14, 1.685), R(0, 0, 16) @ R(0, 90, 0)) + put(book(.21, .28, .06, '#c43a48'), (.18, -.12, 1.757), R(0, 0, -10) @ R(0, 90, 0)) + put(roll(.34, .05, '#fff0cf', '#ffc02a', 1, True), (.30, .0, 1.868), (0, 0, 24)); return done(L, reach=.2)
# ---------------------------------------------------------------- the signs, hanging from a beam at the nought
def chains(y=0): return [q for x in (-.2, .2) for q in [metal(pipe([(x + math.cos(t) * .018 * (i % 2 == 0), math.cos(t) * .018 * (i % 2), -.022 - i * .034 + math.sin(t) * .024) for t in np.linspace(0, TAU, 7)], .006, 3, 6, 'steel'), 'dark') for i in range(5)]]
@make('sign_tailor')
def _():
    """a spool as large as a bucket, its needle through it"""
    g = turn([(.10, -.60), (.155, -.575), (.170, -.42), (.155, -.27), (.10, -.245)], 18, '#ff6a5a', bump=lambda A, z: .0 * A); th = [pipe([(math.cos(t) * .170 * (1 - .10 * abs((z + .42) / .17) ** 2.5), math.sin(t) * .170 * (1 - .10 * abs((z + .42) / .17) ** 2.5), z + .012 * math.sin(t)) for t in np.linspace(0, TAU, 17)], .0155, 4, 16, ('#ff7a6a', '#ff9a86', '#f0584e')[i % 3]) for i, z in enumerate(np.linspace(-.585, -.258, 11))]
    en = lambda z: [crisp(turn([(.0, z - .045), (.235, z - .045), (.255, z - .02), (.255, z + .02), (.235, z + .045), (.0, z + .045)], 20, HONEY), 40), turn([(.0, z + .046), (.09, z + .05), (.10, z + .046)], 12, RED)]
    L = [g] + th + en(-.655) + en(-.195) + chains() + [metal(ball_((0, 0, -.76), (.06, .06, .05), 'gold', 8, 6), 'gold')]; a, b = V(-.33, -.215, -.70), V(.34, -.215, -.14); d = b - a; nd = pipe([a, a + d * .3, a + d * .86, a + d * .97, b], [.004, .017, .022, .024, .010], 8, 8, 'steel'); L += [metal(nd, 'steel'), ball(a + d * .93 + V(0, -.018, 0), (.010, .010, .034), INK, 6, 4)]; L[-1] = at(ball((0, 0, 0), (.009, .008, .036), INK, 6, 4), a + d * .92 + V(0, -.020, 0), (0, 50, 0)); L.append(pipe([a + d * .92 + V(0, -.03, 0), V(.40, -.22, -.30), V(.38, -.20, -.50), V(.22, -.16, -.46), V(.12, -.155, -.40)], .013, 5, 18, '#ff7a6a')); return done(L, reach=.12)
@make('sign_scribe')
def _():
    """a sheet between two rods, a line written on it, and the quill that wrote it"""
    X, Z = np.meshgrid(np.linspace(-.23, .23, 7), np.linspace(-.24, -.66, 9), indexing='ij'); s = cloth(np.stack([X + .006 * np.sin(Z * 40), -.03 * np.sin((Z + .24) / -.42 * math.pi) - .02, Z], -1), '#fff0cf', .016); dye(s, '#f0cf90', ss(.17, .23, np.abs(s.p[:, 0])) * .6); L = [s] + chains()
    for z in (-.20, -.70): L += [pipe([(-.25, 0, z), (.25, 0, z)], .060, 11, 4, '#ffe6b8', ends=('flat', 'flat')), pipe([(-.31, 0, z), (.31, 0, z)], .024, 8, 1, RED)] + [metal(ball_((x * .325, 0, z), .040, 'gold', 9, 6), 'gold') for x in (1, -1)]
    f = lambda x, z: V(x, -.03 * math.sin((z + .24) / -.42 * math.pi) - .036, z); L += [pipe([f(x, z + .012 * math.sin(x * 46 + i)) for x in np.linspace(-.17, .17 - .10 * (i == 3), 12)], .010, 4, 11, INK) for i, z in enumerate((-.33, -.41, -.49, -.57))] + quill((.05, -.075, -.585), (6, 12, 0), 1.55, '#ffffff', '#5a8aff') + [at(turn([(.050, 0), (.050, .016), (0, .022)], 10, '#c43a48'), (-.13, -.048, -.61), (90, 0, 0))]; return done(L, reach=.12)
# ---------------------------------------------------------------- the sunken chest
def weed(p, h, seed=0, col='#3fae5a', n=3, w=.045):
    g = rng(seed); L = []
    for i in range(n):
        a = i * 2.4 + seed; hh = h * g.uniform(.6, 1.05); q = V(*p) + V(math.cos(a) * .05, math.sin(a) * .05, 0); d = V(math.cos(a), math.sin(a), 0); sd = V(-math.sin(a), math.cos(a), 0); N = np.array([[q + d * (.10 * t + .05 * math.sin(t * 6 + i)) + V(0, 0, hh * t) + sd * u * w * math.sin(math.pi * min(1, .15 + t * .9)) * (1 + .15 * math.sin(t * 15)) for t in np.linspace(0, 1, 7)] for u in (-1, 0, 1)]); s = cloth(N, col, .006); z = (s.p[:, 2] - p[2]) / hh; dye(s, ('#b8e85a', '#5ad8a0', '#e8a04a')[i % 3], ss(.5, 1.0, z) * .8); s.w = np.clip(z, 0, 1) ** 1.5; L.append(s)
    return L
@make('chest_sunken')
def _():
    """long under water: the wood gone blue-green, verdigris on the bands, shells, a starfish, weed; within there is still gold, and it lights the lid. Two meshes as the other chest: `body` and `lid`, the lid's nought at its hinge."""
    W, D, H = 1.0, .62, .46; WOOD = '#3f7f8a'; g = rng(11); vg = lambda s: metal(crisp(s, 40), 'verdigris'); B = []
    for i in range(3):      # staves, a little apart, one broken
        z = .035 + i * .145; b = box((W, D, .138), .018, tone(C(WOOD), (.96, 1.06, .92)[i], 1, (-6, 4, 10)[i]), (5, 1, 1), at_=(0, 0, z + .069)); streaks(b, '#7ac0b0', 2 + i, 0, 6, .4, .1, .5); streaks(b, '#24506a', 6 + i, 0, 6, .4, .1, .5); dye(b, '#6fae5a', ss(.4, 1.0, b.normals()[:, 2]) * .5); B.append(b)
    B += [vg(box((.10, D + .05, H - .02), .015, 'gold', at_=(x, 0, H / 2 - .005))) for x in (-W * .34, W * .34)] + [vg(box((W + .05, .055, .065), .014, 'gold', at_=(0, sy * (D / 2 - .005), H - .002))) for sy in (1, -1)] + [vg(box((.055, D - .05, .062), .014, 'gold', at_=(sx * (W / 2 - .005), 0, H - .003))) for sx in (1, -1)] + [vg(ball_((sx * (W / 2 + .01), sy * (D / 2 + .01), .05), .062, 'gold', 7, 5)) for sx in (1, -1) for sy in (1, -1)]
    lk = slab(np.array([(-.10, -.11), (.10, -.11), (.12, .06), (.0, .13), (-.12, .06)]), .055, .012, 'gold'); B += [vg(at(lk, (0, -D / 2 - .028, H - .11))), at(glow(ball_((0, 0, 0), (.045, .022, .050), '#5affe0', 9, 6), None, .12), (0, -D / 2 - .060, H - .10))]
    heap_ = crisp(ringed([(H + .012, rrect(W - .07, D - .07, .03, 5, 4)), (H + .055, rrect(W - .26, D - .20, .03, 5, 4)), (H + .10, rrect(W - .62, D - .40, .02, 5, 4))], '#ffc22e'), 60); B += [glow(heap_, None, .75)] + [glow(coin((x, y, H + .035 + .085 * max(0, 1 - (x / .46) ** 2 - (y / .27) ** 2) + g.uniform(0, .02)), .060, g.uniform(-34, 34) - y * 60, g.uniform(-28, 28) + x * 30), ('#ffd650', '#ffc232', '#ffe27a')[i % 3], .50) for i, (x, y) in enumerate(zip(g.uniform(-.41, .41, 34), g.uniform(-.24, .24, 34)))] + [at(gem(.17, .06, 6, c, .5, seed=i, a=.3), (x, y, H + .06), (rx, ry, 0)) for i, (c, x, y, rx, ry) in enumerate((('rose', -.28, -.10, 30, -20), ('cyan', .13, -.14, 24, 18), ('violet', .33, .06, -20, 26), ('lime', -.05, .12, -28, -10)))] + [glow(ball_((x, y, z_), .038, '#fff6ff', 8, 6), None, .8) for x, y, z_ in ((-.12, -.17, H + .085), (-.04, -.19, H + .08), (.26, -.17, H + .075))]
    y0 = D / 2; n = 7; A = np.linspace(0, math.pi, n + 1); K = []; rz = .30
    for i in range(n):      # the lid's staves
        a0, a1 = A[i] + .018, A[i + 1] - .018; q = [(math.cos(a) * D / 2 * k, math.sin(a) * rz * k) for a, k in ((a0, 1), (a1, 1), (a1, .86), (a0, .86))]; s = loft(np.array([[(x, -y0 + y, z) for y, z in q] for x in np.linspace(-W / 2, W / 2, 6)]), tone(C(WOOD), (.94, 1.06, 1.0)[i % 3], 1, (-6, 6, 0)[i % 3]), (True, True)); s = crisp(s, 30); c = s.p[s.f].mean(1) - s.p.mean(0)
        if (c * np.cross(s.p[s.f[:, 1]] - s.p[s.f[:, 0]], s.p[s.f[:, 2]] - s.p[s.f[:, 0]])).sum() < 0: s.f = s.f[:, ::-1]; s.n = None; s = crisp(s, 30)
        streaks(s, '#7ac0b0', 20 + i, 0, 6, .4, .1, .5); dye(s, '#6fae5a', ss(.5, 1.0, s.n[:, 2]) * .55); K.append(s)
    for x in (-W / 2 + .035, W / 2 - .035): o = np.array([(-y0 + math.cos(a) * D / 2 * .90, math.sin(a) * rz * .90) for a in A]); e = slab(o, .05, .008, tone(C(WOOD), .86)); e = Skin(np.stack([e.p[:, 1] + x, e.p[:, 0], e.p[:, 2]], 1), e.f[:, ::-1]); e.paint(tone(C(WOOD), .86)); K.append(crisp(e, 40))
    for x, w in ((-W * .34, .10), (W * .34, .10)): r_ = pipe([(x, -y0 + math.cos(a) * (D / 2 + .008), math.sin(a) * (rz + .008)) for a in np.linspace(.0, math.pi, 15)], .055, 6, 15, 'gold', flat=.42, up=(1, 0, 0)); K.append(vg(r_) if 0 else metal(r_, 'verdigris'))
    K += [vg(box((W + .04, .045, .055), .012, 'gold', at_=(0, -D - .005, .028))), vg(box((.13, .05, .16), .015, 'gold', at_=(0, -D - .025, -.01)))]
    def barn(p, r, d, k=0): s = crisp(turn([(r, 0), (r * .82, r * .62), (r * .42, r * .98), (r * .28, r * .7)], 8, '#f0ead8', bump=lambda A, z: .10 * np.sin(A * 4)), 50); return at(s, p, aim(d))
    star = lambda p, r, d, c, a=0: at(crisp(slab(np.array([(math.cos(t) * (r if i % 2 == 0 else r * .42), math.sin(t) * (r if i % 2 == 0 else r * .42)) for i, t in enumerate(np.arange(10) / 10 * TAU + a)]), .05, .018, c), 70), p, d)
    K += [barn((-.16, -y0 - .13, rz * .90), .060, (0, -.4, 1)), barn((-.07, -y0 - .09, rz * .955), .045, (0, -.3, 1)), barn((-.20, -y0 - .04, rz * .985), .038, (0, 0, 1)), barn((.44, -y0 - .24, rz * .60), .050, (0, -1, .7))] + weed((.10, -y0 + .02, rz * .96), .42, 3, '#2f9a6a', 4) + weed((-.42, -y0 - .10, rz * .90), .28, 5, '#58b04a', 3)
    # weed hanging over the front of the lid
    for i, (x, l, c) in enumerate(((.16, .30, '#3fae5a'), (.22, .20, '#8ac83a'), (-.24, .24, '#2f9a6a'))): N = np.array([[V(x + u * .030 * (1 - .4 * t) + .02 * math.sin(t * 7 + i), -y0 - math.sin(min(t * 2.2, 1.0) * 1.45) * (D / 2 + .030) - .012, math.cos(min(t * 2.2, 1.0) * 1.45) * (rz + .030) - max(0, t - .45) * l * 1.6) for t in np.linspace(0, 1, 10)] for u in (-1, 0, 1)]); K.append(cloth(N, c, .008))
    B += [barn((-.42, -D / 2 - .01, .20), .058, (0, -1, .1)), barn((-.47, -D / 2 - .01, .30), .040, (0, -1, .1)), barn((-.36, -D / 2 - .01, .12), .042, (0, -1, .1)), barn((W / 2 + .005, -.12, .22), .055, (1, 0, .1)), barn((W / 2 + .005, -.02, .30), .038, (1, 0, .1)), star((.40, -D / 2 - .035, .17), .125, (8, 14, 0), '#ff7a5a', .4)] + weed((-.56, -.30, -.02), .62, 1, '#3fae5a', 4, .055) + weed((.58, .16, -.02), .74, 2, '#2f9a6a', 4, .055) + weed((.42, -.44, -.02), .34, 7, '#8ac83a', 3)
    m = turn([(.78, -.10), (.74, .015), (.52, .055), (.0, .06)], 16, '#e8d2a0', (1, .74), bump=lambda A, z: .07 * np.sin(A * 3 + 1) + .04 * np.sin(A * 7)); B.append(m); B += put([crisp(ball((0, 0, 0), (.09, .07, .05), '#ffb8a0', 8, 5), 60)], (-.30, -.52, .05), (0, 0, 30)) + [coin((-.10, -.47, .065), .055, 12, 8), coin((.03, -.52, .055), .055, -10, 14)]
    z = H + .02; B = put(B[:-0 or None], (0, 0, 0)); b, l = done(B, reach=.2), done(K, ground=None, reach=.2); return {'body': b, 'lid': (l, (0, y0, z))}
if 'try' in args():      # with its lid up, only to be looked at
    @make('chest_open')
    def _(): q = JOBS[__name__]['chest_sunken'](); l, o = q['lid']; return fuse([q['body'], at(l, o, (-104, 0, 0))])
if __name__ == '__main__': run('props')
