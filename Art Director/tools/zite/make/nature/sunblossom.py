"""nature/sunblossom: golden morning, fresh greens, meadows in pink, white and yellow. python tools/zite/bl.py tools/zite/make/nature/sunblossom.py [names or their beginnings] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
MAKE = {}
OAK = ('#2f3f8c', '#1f7f5a', '#4db847', '#86d24c', '#b8e65a')
def oak_a():      # stout, leaning left and back again, one great bough reaching low over the ground
    P = [(0, 0, 0), (-.25, .05, 1.2), (-.45, .1, 2.5), (-.1, 0, 3.8), (.2, -.1, 5.2)]
    B = [(.52, 8, 14, 3.9, .32, (2.1, 2.0, 1.35)), (.62, 150, 28, 2.9, .27, (2.1, 2.0, 1.45)), (.70, 265, 26, 2.8, .24, (2.0, 1.9, 1.4)), (.72, 78, 30, 2.9, .24, (2.1, 1.9, 1.4)), (.88, 205, 52, 2.4, .2, (1.7, 1.6, 1.25)), (.92, 330, 50, 2.3, .2, (1.9, 1.7, 1.3))]
    return tree(3, P, [.66, .54, .50, .44, .28], B, OAK, 1150, .72, 'bark', 6, 1.7, 1000, [(.1, 0, 7.8, 2.5, 2.4, 2.0)], tops=.10)
MAKE['oak_a'] = oak_a
def oak_b():      # forks low into two, wide as a roof; a swing's worth of bough on each side
    P = [(0, 0, 0), (.15, 0, .9), (.75, .1, 2.2), (1.35, .2, 3.6), (1.5, .1, 5.0)]
    B = [(.24, 176, 46, 4.6, .46, (2.2, 2.0, 1.5)), (.62, 20, 22, 3.0, .27, (2.0, 1.9, 1.35)), (.66, 285, 25, 3.0, .24, (2.1, 1.9, 1.4)), (.70, 95, 28, 2.8, .23, (2.0, 1.8, 1.4)), (.95, 60, 60, 1.6, .18, (2.2, 2.1, 1.7))]
    return tree(21, P, [.74, .60, .42, .36, .24], B, ('#33408f', '#237a50', '#5cba42', '#98d64c', '#cce85e'), 1150, .72, 'bark', 7, 2.0, 1100, [(-3.9, -1.2, 4.9, 1.9, 1.8, 1.25), (-1.7, 1.2, 6.2, 2.2, 2.0, 1.5), (-1.0, -1.0, 6.7, 1.9, 1.8, 1.4)], tops=.10)
MAKE['oak_b'] = oak_b
def oak_c():      # tall and old, twisted; in its hollow two eyes
    P = [(0, 0, 0), (.30, 0, 1.6), (.10, .15, 3.4), (-.35, .1, 5.2), (-.1, 0, 7.2)]
    B = [(.50, 200, 20, 3.2, .28, (1.9, 1.8, 1.2)), (.62, 340, 30, 3.4, .27, (2.1, 2.0, 1.4)), (.66, 100, 26, 2.6, .24, (1.8, 1.7, 1.2)), (.84, 250, 34, 2.7, .22, (1.9, 1.8, 1.3)), (.86, 30, 40, 2.5, .22, (1.9, 1.8, 1.4)), (.95, 160, 48, 2.0, .2, (1.9, 1.7, 1.4))]
    def more(b, C_):
        p, n = onto(b)((.1, -9, 2.55), (0, 1, 0)); M = facing(n, (.12, 0, 1)); h = at(ball((0, 0, 0), (.24, .10, .34), '#3a2458', 10, 7), p, M); r = at(pipe([(math.cos(a) * .27, -.02, math.sin(a) * .37) for a in np.linspace(0, TAU, 9)], .075, 5, 12, 'bark', ends=(None, None)), p, M); e = [at(glow(ball((x, -.10, .05), (.062, .03, .072), 'amber', 7, 5), 'yellow', .12), p, M) for x in (-.09, .09)] + [at(ball((x, -.13, .05), (.022, .012, .045), 'ink', 5, 4), p, M) for x in (-.085, .085)]; return fuse([h, dye(r, sunny(C('bark')), .5)] + e)
    return tree(35, P, [.72, .56, .50, .40, .26], B, ('#2b3a86', '#17705c', '#36a552', '#74cc56', '#b0e464'), 1150, .70, 'bark', 6, 1.9, 1100, [(-.1, 0, 9.5, 2.3, 2.2, 1.8), (.9, .5, 8.3, 1.7, 1.7, 1.3)], twist=1.1, gnarl=.15, tops=.10, more=more)
MAKE['oak_c'] = oak_c
PINK = ('#6a3fa0', '#b8409c', '#f060a8', '#ff96c6', '#ffc8dc')
def blossom_a():      # leans far out and catches itself, crown swept to one side
    P = [(0, 0, 0), (.35, 0, .9), (.95, .05, 1.9), (1.2, 0, 3.0), (1.0, 0, 3.9)]
    B = [(.55, 195, 32, 2.5, .2, (1.35, 1.3, .85)), (.66, 5, 18, 2.2, .2, (1.5, 1.4, .95)), (.72, 100, 28, 1.7, .16, (1.3, 1.2, .85)), (.76, 268, 26, 1.8, .16, (1.35, 1.2, .85)), (.95, 150, 55, 1.4, .14, (1.4, 1.3, 1.0))]
    return tree(5, P, [.40, .31, .27, .23, .15], B, PINK, 1150, .46, 'barkviolet', 5, 1.2, 800, [(1.3, .1, 5.5, 1.6, 1.5, 1.15)], tops=.16, shape='round', aspect=.8)
MAKE['blossom_a'] = blossom_a
def blossom_b():      # a flat umbrella of three shelves
    P = [(0, 0, 0), (-.2, 0, 1.1), (.15, .05, 2.3), (.55, 0, 3.5), (.4, 0, 4.7)]
    B = [(.48, 170, 16, 2.5, .2, (1.6, 1.4, .62)), (.60, 350, 14, 2.0, .18, (1.6, 1.4, .60)), (.62, 80, 18, 1.7, .15, (1.3, 1.2, .55)), (.66, 260, 16, 1.9, .16, (1.45, 1.25, .58)), (.92, 200, 30, 1.6, .14, (1.6, 1.4, .60))]
    return tree(15, P, [.38, .29, .26, .20, .13], B, ('#7243a4', '#c9509c', '#ff7aa8', '#ffa8b8', '#ffd8c8'), 1150, .44, 'barkviolet', 5, 1.2, 800, [(.95, .2, 5.75, 1.7, 1.55, .75), (-.1, -.2, 6.5, 1.1, 1.05, .6)], tops=.16, shape='round', aspect=.8)
MAKE['blossom_b'] = blossom_b
def blossom_c():      # two stems grown round one another, crown a heart
    P = [(-.15, 0, 0), (.25, -.15, 1.0), (-.15, -.1, 2.0), (-.65, 0, 3.0), (-1.0, 0, 4.1)]
    B = [(.02, 60, 80, 0.4, .2, None), (.70, 185, 30, 1.6, .16, (1.3, 1.2, .95)), (.80, 280, 34, 1.5, .15, (1.25, 1.1, .9)), (.85, 90, 40, 1.4, .14, (1.2, 1.1, .85))]
    w = [(1.35, .1, 5.0, 1.55, 1.4, 1.35), (-1.15, .1, 5.1, 1.55, 1.4, 1.35), (.1, .1, 4.4, 1.3, 1.2, .95), (1.9, -.3, 4.0, 1.1, 1.0, .8), (1.0, .9, 4.0, 1.1, 1.0, .8)]
    s = Wood(25); s.limb([(P[0][0], 0, -.5)] + P, [.30, .30, .22, .20, .17, .11], n=20); s.limb([(.2, .05, -.4), (.2, .1, .1), (-.18, .14, 1.0), (.25, .08, 2.0), (.8, .1, 3.0), (1.2, .1, 4.1)], [.28, .26, .20, .18, .15, .10], .08, 20); s.roots(6, .36, 1.15, 25)
    C_ = list(w)
    for t, yaw, up, l, r, pf in B[1:]: b = bow(along(P, t), yaw, up, l); s.limb(b, [r, r * .7, r * .5, r * .3], .1, 7); C_.append((*(b[-1] + [0, 0, .2]), *pf))
    for yaw in (350, 280): b = bow((.7, .1, 2.9), yaw, 34, 1.5); s.limb(b, [.14, .1, .07, .04], .1, 7)
    return fuse([s.skin(850, 'barkviolet', moss='#79ad45', mossy=.36, gnarl=0), cloud(C_, ('#5f3fa4', '#a848ac', '#e86ac0', '#ffa0d8', '#ffd4ec'), 1150, .45, 25, tops=.16, shape='round', aspect=.8)])
MAKE['blossom_c'] = blossom_c
def marks(b, n, z0, z1, seed, w=.22, reach=1.5):      # a birch's dark strokes
    hit = onto(b); g = rng(seed); L = []
    for i in range(n):
        a = i * 137.5 + g.uniform(-20, 20); z = lerp(z0, z1, (i + .5) / n) + g.uniform(-.1, .1); c = b.p[np.abs(b.p[:, 2] - z) < .3].mean(0); q = hit(V(c[0], c[1], z) + pol(a, 0, reach), -pol(a))
        if q is None: continue
        x = unit(np.cross(q[1], (0, 0, 1))); l = w * g.uniform(.6, 1.3); L.append(kites([q[0] + q[1] * .012 - x * l / 2], [x + [0, 0, g.uniform(-.15, .15)]], [q[1]], l * .34, l, '#6a4a7c', '#4b3c74', .5, 0, 0))
    return fuse(L)
BIRCH = ('#2f5a90', '#2f9068', '#62c254', '#a0dc5a', '#d2ee78')
def strands(C_, n, l, cols, seed, w=.30):      # twigs that hang from the clouds, each a string of leaves
    L = []; g = rng(seed)
    for p, d in on_puffs(C_, n, seed, -.75, -.05, .92):
        k = g.rand(); m = 5; h = l * g.uniform(.6, 1.2); q = p + np.arange(m)[:, None] / m * V(d[0] * .25, d[1] * .25, -1) * h; D = np.array([V(math.cos(j * 2.5 + k * 9) * .55, math.sin(j * 2.5 + k * 9) * .55, -1) for j in range(m)]); L.append(kites(q, D, unit(V(d[0], d[1], .45)) , w * .62, w * 1.25, np.array([mix(cols[1], cols[2], j / m) for j in range(m)]), cols[3], .5, .1, .9, k=k))
    return fuse(L)
def birch_a():      # slim, bowing, its twigs hanging
    P = [(0, 0, 0), (.12, 0, 1.6), (-.1, .05, 3.4), (.15, 0, 5.2), (.7, -.05, 7.0)]
    B = [(.48, 190, 34, 1.7, .10, (1.15, 1.05, .95)), (.60, 20, 32, 1.7, .10, (1.2, 1.1, 1.0)), (.68, 280, 40, 1.5, .09, (1.1, 1.0, .9)), (.78, 110, 42, 1.4, .08, (1.1, 1.0, .95)), (.88, 220, 45, 1.2, .07, (1.0, 1.0, .85))]
    return tree(41, P, [.27, .20, .17, .13, .07], B, BIRCH, 900, .52, 'birch', 5, .8, 620, [(.8, 0, 7.7, 1.25, 1.2, 1.3)], tops=.1, dark=dusky(C('birch'), .5), light='white', moss='#8fb84a', more=lambda b, C_: fuse([marks(b, 20, .5, 6.0, 41, .36), strands(C_, 22, 1.2, BIRCH, 4)]), shape='blunt', vox=.05, kbark=.5)
MAKE['birch_a'] = birch_a
def birch_b():      # three sisters out of one foot
    w = Wood(43); C_ = []; S = [([(-.15, 0, 0), (-.5, .05, 1.6), (-1.1, .1, 3.4), (-1.35, .1, 5.4)], .19), ([(.1, .05, 0), (.25, .15, 2.0), (.15, .3, 4.4), (.35, .35, 7.0)], .23), ([(.15, -.15, 0), (.7, -.35, 1.5), (1.25, -.55, 3.0), (1.35, -.7, 4.4)], .17)]; g = rng(43)
    for i, (P, r) in enumerate(S):
        w.limb([(P[0][0], P[0][1], -.5)] + P, [r, r, r * .78, r * .62, r * .34], .1, 14)
        for j, t in enumerate((.62, .80)): a = (170, 90, -40)[i] + j * 170 + g.uniform(-30, 30); q = bow(along(P, t), a, 38, 1.2); w.limb(q, [r * .4, r * .3, r * .2, r * .13], .06, 5); C_.append((*q[-1], .95, .9, .85))
        C_.append((P[-1][0], P[-1][1], P[-1][2] + .35, 1.2, 1.1, 1.25))
    w.roots(6, .32, .8, 43); b = w.skin(700, 'birch', 'white', dusky(C('birch'), .5), .05, moss='#8fb84a', mossy=.36, gnarl=0, k=.5); s = fuse([b, cloud(C_, ('#33609a', '#369a66', '#74cc54', '#b0e45e', '#deee7c'), 950, .50, 43, tops=.1), marks(b, 20, .5, 4.4, 44, .28), strands(C_, 18, 1.1, BIRCH, 5)]); s.hand = dict(sun=.24); return s
MAKE['birch_b'] = birch_b
def poplar_a():      # a green flame
    P = [(0, 0, 0), (.1, 0, 2.5), (-.1, 0, 6), (.05, 0, 11)]; C_ = [(.42 * math.cos(i * 2.2), .42 * math.sin(i * 2.2), 2.7 + i * 1.32, 1.42 * k, 1.38 * k, 1.75 * (.6 + .4 * k)) for i, k in enumerate((.72, .98, 1.08, 1.02, .88, .70, .48))] + [(.05, 0, 12.0, .36, .36, 1.1)]
    return tree(51, P, [.36, .28, .20, .06], [], ('#2f4a92', '#1f8464', '#40b454', '#84d254', '#bce664'), 1500, .62, 'bark', 6, 1.0, 560, C_, droop=-1.1, out=.35, aspect=.52, tops=.1, heart=.84, sides=7, shape='kite')
MAKE['poplar_a'] = poplar_a
def poplar_b():      # leaning with the wind, two tongues of flame
    P = [(0, 0, 0), (.25, 0, 2.5), (.5, 0, 6), (1.2, 0, 10.5)]; C_ = [(.25 + i * .13 + .36 * math.cos(i * 2.6 + 1), .36 * math.sin(i * 2.6 + 1), 2.3 + i * 1.32, 1.42 * k, 1.36 * k, 1.6 * (.6 + .4 * k)) for i, k in enumerate((.66, .94, 1.06, 1.0, .84, .68, .5))] + [(1.35, 0, 11.7, .38, .38, 1.15), (-.72, .15, 6.6, .66, .66, 1.4), (-.92, .15, 8.0, .36, .36, 1.05)]
    return tree(53, P, [.36, .28, .20, .06], [(.4, 165, 62, 2.2, .10, None)], ('#2f4a92', '#27906a', '#52be50', '#98da52', '#cbea66'), 1550, .62, 'bark', 6, 1.0, 560, C_, droop=-1.1, out=.35, aspect=.52, tops=.1, heart=.84, sides=7, shape='kite')
MAKE['poplar_b'] = poplar_b
def apple(r=.13, col='red', seed=0): s = ball((0, 0, 0), (r, r, r * .92), col, 6, 4); dye(s, 'amber', ss(.2, 1, s.p[:, 0] / r) * .55); s.w[:] = .6; l = kites([(0, 0, r * .8)], [(.8, .2, .7)], [(-.4, 0, 1)], r * .8, r * 1.5, 'leafdark', 'leaf2'); return fuse([s, l])
APPLE = ('#36449a', '#27885a', '#4cba4c', '#90d654', '#c6e86a')
def fallen(r): s = apple(r); s.w[:] = 0; return s      # lies still
def appletree_a():
    P = [(0, 0, 0), (-.28, 0, .7), (.12, .05, 1.35), (.1, 0, 2.1)]; B = [(.62, 185, 26, 1.7, .17, (1.25, 1.15, .85)), (.70, 350, 24, 1.6, .16, (1.25, 1.15, .85)), (.74, 80, 30, 1.3, .13, (1.1, 1.0, .8)), (.78, 268, 28, 1.4, .13, (1.15, 1.05, .8))]
    return tree(61, P, [.32, .26, .24, .16], B, APPLE, 800, .46, 'bark', 5, .9, 700, [(.05, 0, 3.75, 1.4, 1.3, 1.0)], tops=.1, more=lambda b, C_: fuse([at(apple(.155, c), p) for (p, d), c in zip(on_puffs(C_, 17, 5, -.75, .55, 1.0), ['red', '#f0502c', 'red'] * 6)] + [at(fallen(.14), (x, y, .08), (r, 0, 0)) for x, y, r in ((.9, -.8, 40), (1.1, -.5, 90), (-.7, -1.0, 0))]))
MAKE['appletree_a'] = appletree_a
def appletree_b():      # bent by its load, propped by a forked stick
    P = [(0, 0, 0), (.3, 0, .8), (.85, 0, 1.4), (1.0, 0, 2.2)]; B = [(.52, 180, 40, 1.6, .16, (1.15, 1.1, .85)), (.80, 358, 8, 1.7, .16, (1.2, 1.1, .75)), (.84, 95, 28, 1.3, .13, (1.1, 1.0, .75)), (.86, 262, 26, 1.4, .13, (1.1, 1.0, .75))]
    pr = [(3.0, -.25, -.4), (2.75, -.1, 1.0), (2.5, .0, 2.15)]
    return tree(63, P, [.30, .25, .23, .15], B, ('#36449a', '#2f8a50', '#62be48', '#a4da50', '#d6ec6c'), 800, .46, 'bark', 5, .9, 700, [(.95, 0, 3.7, 1.35, 1.25, .95)], tops=.1, more=lambda b, C_: fuse([at(apple(.155, c), p) for (p, d), c in zip(on_puffs(C_, 16, 8, -.75, .5, 1.0), ['#f0502c', 'red', 'amber'] * 6)] + [pipe(pr, [.06, .055, .05], 5, 3, 'palewood'), pipe([(2.56, -.02, 1.95), (2.35, .1, 2.35)], [.045, .035], 5, 1, 'palewood')] + [at(fallen(.14), (x, y, .08), (r, 0, 0)) for x, y, r in ((2.1, -.7, 40), (2.4, -.9, 90))]))
MAKE['appletree_b'] = appletree_b
# ---------------------------------------------------------------- bushes
BUSH = ('#32408e', '#22805a', '#46b44a', '#84d050', '#b6e45e')
MAKE['bush_a'] = lambda: bush([(-.15, 0, .55, .78, .72, .66), (.62, -.1, .38, .56, .55, .50), (-.75, .15, .32, .46, .46, .42), (.1, -.52, .30, .46, .42, .38)], BUSH, 200, .32, 71)
MAKE['bush_b'] = lambda: bush([(0, 0, .85, .55, .52, .78), (.45, .1, .55, .45, .42, .58), (-.42, -.1, .50, .45, .44, .52), (.05, -.38, .36, .42, .36, .40)], ('#2f4a92', '#1f8a68', '#3cb464', '#7ed470', '#b8ec84'), 210, .36, 72, droop=-.7, shape='blunt', aspect=.5)
MAKE['bush_c'] = lambda: bush([(-.75, 0, .38, .60, .54, .46), (.02, .08, .50, .66, .58, .56), (.78, -.02, .36, .60, .52, .44), (.3, -.42, .26, .48, .36, .32), (-.4, -.40, .24, .44, .34, .30)], ('#3a4490', '#3a8a48', '#6cba42', '#a8d84e', '#d6ea66'), 190, .30, 73, heads=[head('star', .075, 'cream', 'amber', 1, n=5)], nh=14)
MAKE['flowerbush_a'] = lambda: bush([(-.1, 0, .62, .74, .70, .66), (.58, -.05, .42, .54, .52, .48), (-.66, .1, .38, .50, .48, .44), (.05, -.5, .34, .46, .40, .38)], BUSH, 150, .335, 74, heads=[head('rose', .17, c, 'amber', i) for i, c in enumerate(('pink', '#ffb0d4', 'rose'))], nh=13)
MAKE['flowerbush_b'] = lambda: bush([(0, .05, .70, .60, .58, .66), (.5, -.1, .46, .50, .48, .50), (-.5, -.05, .50, .52, .50, .52), (0, -.45, .34, .44, .38, .38)], ('#2f4a92', '#1f8464', '#48b45c', '#8cd466', '#b8e880'), 150, .335, 75, heads=[head('star', .19, c, 'yellow', i, n=6) for i, c in enumerate(('white', '#fff0b0', '#ffe27a'))], nh=17)
def berry(r, col, seed=0): L = [ball(V(math.cos(i * 2.1), math.sin(i * 2.1), .35 * (i % 2)) * r * .9, r * 1.2, col, 5, 2) for i in range(3)]; s = fuse(L); s.w[:] = .5; return s
MAKE['berrybush_a'] = lambda: bush([(-.05, 0, .60, .70, .66, .62), (.55, .1, .44, .52, .50, .50), (-.58, .05, .40, .50, .46, .44), (.12, -.46, .30, .46, .38, .36)], ('#3a3c92', '#2c7a5e', '#4aa850', '#86c850', '#b4e066'), 160, .33, 76, heads=[berry(.062, 'red'), berry(.058, '#e02c58')], nh=14, low=-.3)
# ---------------------------------------------------------------- flowers, grass
FLOWERS = 'daisy poppy bluebell buttercup tulip clover sunflower lily'.split()
def daisy(): return fuse([patch([head('star', .155, 'white', 'amber', 1, n=6), head('star', .14, '#ffe4f0', 'amber', 2, n=6), head('star', .15, 'white', 'amber', 3, n=6)], 10, (.28, .52), .42, 81), blades((0, 0, -.05), 9, .30, .05, seed=81, spread=.55)])
MAKE['daisy_a'] = daisy
MAKE['poppy_a'] = lambda: fuse([patch([head('cup', .17, 'red', 'ink', 1, n=5), head('cup', .15, '#ff5a34', 'ink', 2, n=5), head('cup', .16, 'red', 'ink', 3, n=4)], 7, (.32, .60), .42, 82), blades((0, 0, 0), 14, .32, .055, ('leafdark', '#8ccf5a'), seed=82, spread=.55)])
def bluebell():
    g = rng(83); L = []; H = [head('bell', .070, c) for c in ('#5a7cff', '#7a78ff', '#8a6cf4')]
    for i, p in enumerate(scatter(4, .34, 83)):
        a = g.uniform(0, 360); h = g.uniform(.42, .60); k = g.rand(); d = pol(a); q = [p - V(0, 0, .1), p + d * .02 + V(0, 0, h * .6), p + d * .13 + V(0, 0, h), p + d * .30 + V(0, 0, h * .93)]; L.append(ribbon(q, [.035, .03, .02], 'leafdark', '#6a8ae0', pol(a + 90), (0, .9), k, False))
        for j, u in enumerate((.98, .80, .63, .47)): z = along(q, u); L.append(at(H[(i + j) % 3], z + d * (.02 if j % 2 else -.0) + pol(a + 90, 0, .05 * (1 if j % 2 else -1)), R(0, 0, a) @ R(0, -24, 0) @ R(22 * (1 if j % 2 else -1), 0, 0), (1.0, 1.12, 1.2, 1.1)[j])); L[-1].k[:] = k; L[-1].w[:] = .9
    return fuse(L + [blades((0, 0, 0), 11, .34, .07, ('#1f7a5c', '#6cc46a'), seed=83, spread=.5, lean=.7)])
MAKE['bluebell_a'] = bluebell
MAKE['buttercup_a'] = lambda: fuse([patch([head('cup', .115, 'yellow', 'orange', 1), head('cup', .105, '#ffe45a', 'orange', 2)], 11, (.22, .46), .45, 84), blades((0, 0, 0), 12, .28, .05, seed=84, spread=.6)])
MAKE['tulip_a'] = lambda: fuse([patch([head('tulip', .088, c, 'yellow', i) for i, c in enumerate(('red', 'yellow', 'rose', 'orange', '#ff5a9a'))], 7, (.36, .58), .38, 85, tilt=10, lean=.10, w=.035)] + [ribbon([p, p + pol(a, 60, .2), p + pol(a, 48, .40)], [.03, .11, .02], '#23805c', '#7cc46c', pol(a + 180, 30), (0, .7), .1 * i, True) for i, (p, a) in enumerate(zip(scatter(11, .38, 85), np.arange(11) * 97.0))])
def clover():
    g = rng(86); L = []
    for i, p in enumerate(scatter(15, .48, 86)):
        h = g.uniform(.08, .20); a = g.uniform(0, 360); k = g.rand(); D = np.array([pol(a + j * 120, -8) for j in range(3)]); t = D + V(0, 0, 0); q = kites(np.repeat([p + V(0, 0, h)], 3, 0), D, unit(V(0, 0, 1) - D * .2), .17, .165, '#a8e070', '#2f9a50', .62, .08, .7, k=k, blunt=.55); L.append(q)
    L.append(patch([head('pompom', .078, c, n=5) for c in ('#ff9ad0', '#fff0f6', 'pink')], 6, (.20, .31), .40, 87, tilt=12)); return fuse(L)
MAKE['clover_a'] = clover
def sunflower():
    L = []; g = rng(88)
    for i, (p, h, a, r) in enumerate((((0, 0, 0), 1.72, 265, .30), ((.34, .14, 0), 1.36, 300, .25), ((-.30, .10, 0), 1.12, 225, .22))):
        p = V(*p); d = pol(a); e = p + d * .16 + V(0, 0, h); k = g.rand(); L.append(pipe([p - V(0, 0, .2), p - d * .05 + V(0, 0, h * .5), e - d * .03 + V(0, 0, .02), e], [.038, .032, .028, .026], 4, 5, 'leafdark', ends=(None, None))); s = L[-1]; s.c = mix(np.broadcast_to(C('leafdark'), s.p.shape), np.broadcast_to(C('leaf2'), s.p.shape), s.p[:, 2] / h); s.w = np.clip(s.p[:, 2] / h, 0, 1) ** 1.5 * .7; s.k[:] = k
        m = 11; D = np.array([pol(j / m * 360 + g.uniform(-6, 6), 12 + 14 * (j % 2)) for j in range(m)]); up = V(0, 0, 1); H = fuse([kites(D * r * .30, D, unit(up - D * .3), r * .52, r * g.uniform(.85, 1.08, m), 'amber', '#ffe24a', .5, .1), button(r * .48, r * .16, '#8a4636', '#5a2f4c', 8), button(r * .20, r * .20, '#b8683a', 'amber', 5, z=r * .07)]); H.w[:] = .7; H.k[:] = k; L.append(at(H, e, R(0, 0, a) @ R(0, 58, 0)))
        for j, z in enumerate((.24, .44, .62)): b = a + 100 + j * 150; q = p + V(0, 0, h * z) - d * .04; L.append(ribbon([q, q + pol(b, 28, .16), q + pol(b, 6, .36), q + pol(b, -14, .50)], [.03, .24, .20, .02], '#2a8a56', 'leaf2', V(0, 0, 1), (.2, .8), k)); 
    return fuse(L)
MAKE['sunflower_a'] = sunflower
def fern(n, l, w, seed, cols=('#1f7a5c', 'leaf', 'lime'), up=(58, 76), arch=(.55, .75), k=6, curls=2, a=1.0, curlcol='lime', ca=1.0):
    g = rng(seed); L = [frond(l * g.uniform(.8, 1.1) * (1 if i < n - 2 else .75), w, k, cols, g.uniform(*arch) * (1 if i < n - 2 else .6), g.uniform(*up), i * (360 / (n - 2)) + g.uniform(-14, 14), g.rand(), seed + i, a) for i in range(n)]
    for i in range(curls):      # a young frond, still rolled
        b = g.uniform(0, 360); T = np.linspace(0, 1, 9); h = l * g.uniform(.55, .75); q = [V(0, 0, h * t / .55) if t < .55 else V(0, 0, h) + V(.07 - .07 * math.cos((t - .55) * 14) * (1.25 - t), 0, .075 * math.sin((t - .55) * 14) * (1.25 - t)) for t in T]; s = pipe(q, [.022, .016, .012], 3, 9, curlcol, ends=(None, None)); s.w = np.clip(s.p[:, 2] / l, 0, 1) * .8; s.a = 1 - (1 - ca) * ss(h * .6, h, s.p[:, 2]); L.append(at(s, pol(b, 0, .05), (0, 0, b)))
    return at(fuse(L), (0, 0, -.08))
MAKE['fern_a'] = lambda: fern(9, 1.0, .44, 91, k=6, curls=0)
MAKE['fern_b'] = lambda: fern(7, 1.05, .34, 92, ('#23705e', '#46b060', '#b4e060'), (74, 88), (.55, .75), 6, 0)
def tallgrass():
    g = rng(93); L = [blades((0, 0, -.08), 24, .88, .075, ('#2f8f57', '#aee060'), .42, 93, .42, 3, .7)]
    for i, p in enumerate(scatter(8, .32, 94)): a = g.uniform(0, 360); h = g.uniform(.68, .92); k = g.rand(); e = p + pol(a, 0, .22) + V(0, 0, h); L += [ribbon([p - V(0, 0, .08), p + pol(a, 0, .04) + V(0, 0, h * .6), e], [.02, .016], 'leafdark', '#e8d060', pol(a + 90), (0, 1), k, False), kites([e - V(0, 0, .05), e - V(0, 0, .02)], [pol(a, 40), pol(a + 25, 55)], [pol(a + 180, 40)] * 2, .05, .19, '#c8a848', '#ffe890', .4, .3, 1, k=k)]
    return fuse(L)
MAKE['tallgrass_a'] = tallgrass
MAKE['mushrooms_a'] = lambda: fuse([cap(.40, .22, 'red', dots='white', seed=1, lean=(.05, -.05)), at(cap(.27, .15, '#f0503a', dots='white', seed=2, lean=(.12, 0), ndots=3), (.27, .08, 0)), at(cap(.17, .10, 'coral', seed=3, lean=(-.1, -.1), dots='white', ndots=2), (-.20, -.14, 0)), blades((0, 0, 0), 5, .16, .045, seed=3, spread=.4)])
MAKE['mushrooms_b'] = lambda: fuse([cap(.42, .13, 'amber', '#fff0d0', seed=4, lean=(.08, .02), tall=.95), at(cap(.33, .11, 'orange', '#fff0d0', seed=5, lean=(-.14, 0), tall=.95), (-.15, .06, 0)), at(cap(.24, .09, 'amber', '#fff0d0', seed=6, lean=(.1, -.16), tall=.95), (.12, -.15, 0)), at(cap(.16, .07, '#ffcf6a', '#fff0d0', seed=7, lean=(-.1, -.1), tall=.95), (-.16, -.16, 0)), blades((0, 0, 0), 6, .20, .045, seed=4, spread=.45)])
def reeds(n, h, seed, cols, heads_=3, kind='cattail', w=.06, r=.34):
    g = rng(seed); L = [blades(scatter(7, r, seed), n, h, w, cols, .26, seed, .12, 3, .8)]; L[0].p[:, 2] -= .25 * (L[0].p[:, 2] < .01)
    for i, p in enumerate(scatter(heads_, r * .8, seed + 1)):
        a = g.uniform(0, 360); e = p + pol(a, 0, .12) + V(0, 0, h * g.uniform(.85, 1.08)); k = g.rand(); L.append(ribbon([p - V(0, 0, .3), p + V(0, 0, h * .5), e], .028, 'leafdark', 'leaf2', pol(a + 90), (0, .8), k, False))
        if kind == 'cattail': s = pipe([e - V(0, 0, .26), e - V(0, 0, .02)], [.042, .046, .038], 5, 2, '#9a5a3c', ends=(None, 'tip')); s.w[:] = .8; s.k[:] = k; L.append(s)
        else: D = np.array([pol(a + j * 50 - 50, 50 - abs(j - 1) * 12) for j in range(3)] + [pol(a, -8)]); L.append(kites(np.repeat([e - V(0, 0, .05)], 4, 0), D, -D + [0, 0, 1.2], .10, [.30, .36, .30, .24], '#d8a0c0', '#fff0e0', .45, .2, 1, k=k))
    return fuse(L)
MAKE['reeds_a'] = lambda: reeds(20, 1.5, 95, ('#23805c', '#a4d458'), 4)
MAKE['reeds_b'] = lambda: reeds(22, 1.35, 96, ('#2f8f57', '#cfe070'), 4, 'plume', .055, .40)
MAKE['lily_a'] = lambda: fuse([at(pad(.42, 1, 'leafdark', 'leaf2'), (-.28, .05, 0)), at(pad(.34, 2, 'leafdark', 'leaf'), (.42, .30, .01)), at(pad(.24, 3, '#3a9a50', 'lime'), (.38, -.36, 0)), at(waterlily(.25, 'pink', seed=1), (.05, -.12, .03))])
MAKE['lily_b'] = lambda: fuse([at(pad(.38, 4, 'leafdark', 'leaf2'), (.30, .12, 0)), at(pad(.30, 5, 'leafdark', 'leaf'), (-.38, .26, .01)), at(pad(.30, 6, '#3a9a50', 'leaf2'), (-.15, -.38, 0)), at(pad(.17, 7, '#3a9a50', 'lime'), (.38, -.42, 0)), at(waterlily(.19, 'white', seed=2), (-.36, .24, .05)), at(waterlily(.12, '#ffd0e8', seed=3), (.18, -.10, .02))])
# ---------------------------------------------------------------- stones and what lies about
STONE, MOSS = '#b4aacb', '#7fb544'
TUFT = ('leafdark', '#8ed455')
def stones(L, seed=0, col=STONE, moss=MOSS, soft=.07, **kw):      # [((w, d, h), (x, y), turn, triangles, how much moss)]
    o = []
    for i, (z, p, r, t, m) in enumerate(L): o.append(tones(at(rock(z, seed + i, tone(C(col), 1, 1, 0), t, 10, soft, moss, m, .25, edge=31, **kw), (*p, 0), r if isinstance(r, tuple) else (0, 0, r)), seed + i, .06))
    return fuse(o)
def rock_a(): b = stones([((1.5, 1.2, 1.15), (0, 0), (8, -10, 0), 420, .42), ((.7, .6, .5), (.82, -.35), 40, 160, .5)], 101); return fuse([b, skirt(b, 6, 1, .26, TUFT, [head('star', .10, 'white', 'amber', 1, n=6), head('star', .09, 'pink', 'yellow', 2, n=6)], 5, (180, 400))])
MAKE['rock_a'] = rock_a
def rock_b(): b = stones([((.95, .8, 1.75), (-.15, .05), (6, 12, 10), 380, .35), ((.85, .75, 1.0), (.55, -.10), (0, -14, 60), 260, .45), ((.5, .5, .4), (.1, -.72), 20, 120, .6)], 104); return fuse([b, skirt(b, 6, 2, .30, TUFT, arc=(150, 380))])
MAKE['rock_b'] = rock_b
def rock_c():      # flat, and a snail has got to the top
    b = stones([((1.9, 1.35, .85), (0, 0), (0, 7, 0), 460, .36), ((.6, .5, .45), (-.95, -.45), 70, 140, .5)], 107); p, n = onto(b)((.05, -.12, 9), (0, 0, -1)); return fuse([b, at(snail(1.05), p, aim(n) @ R(0, 0, 150)), skirt(b, 6, 3, .26, TUFT, [head('cup', .09, 'yellow', 'orange', 1)], 4, (200, 420))])
MAKE['rock_c'] = rock_c
def rock_d(): b = stones([((.75, .65, .62), (0, 0), 10, 240, .4), ((.55, .5, .42), (.55, .12), 50, 170, .5), ((.38, .34, .28), (.22, -.45), 80, 110, .6), ((.3, .3, .22), (-.48, -.25), 0, 90, .4)], 110); return fuse([b, skirt(b, 4, 4, .22, TUFT, arc=(160, 390))])
MAKE['rock_d'] = rock_d
def boulder_a():      # a sleeper under a blanket of moss, a bird on top
    b = stones([((3.3, 2.7, 3.2), (0, 0), (0, -9, 0), 640, .52), ((1.5, 1.2, 1.1), (1.75, -.6), 30, 260, .5), ((.8, .7, .5), (-1.5, -1.0), 70, 100, .6)], 114); hit = onto(b); p, n = hit((-.25, -.1, 9), (0, 0, -1)); T = []
    for i, (x, y) in enumerate(((.55, .1), (-.7, .3), (.1, .55), (.35, -.45))): q = hit((x, y, 9), (0, 0, -1)); T.append(blades(q[0], 5, .30, .055, TUFT, .5, 40 + i, .25))
    return fuse([b, at(bird(1.5, '#4f9cff'), p, (0, 0, 25)), T, skirt(b, 9, 5, .36, TUFT, [head('star', .12, 'white', 'amber', 1, n=6), head('cup', .11, 'pink', 'yellow', 2)], 6, (170, 400))])
MAKE['boulder_a'] = boulder_a
def boulder_b():      # split by a young tree that grows out of it
    b = stones([((1.9, 2.3, 2.9), (-.85, 0), (0, -11, 0), 460, .42), ((1.7, 2.1, 2.2), (.95, .1), (0, 13, 20), 380, .42), ((.9, .8, .6), (.3, -1.45), 70, 140, .6)], 119); w = Wood(9); w.limb([(.02, 0, .3), (.05, -.05, 1.6), (.25, -.05, 2.5), (.15, 0, 3.2)], [.15, .12, .09, .05], n=8); w.limb([(.06, -.1, 1.6), (.10, -.65, 1.35), (.16, -1.05, .7), (.12, -1.25, -.2)], [.08, .07, .06, .04], .08, 7); w.limb([(.2, -.05, 2.4), (.65, -.1, 2.9), (.85, -.1, 3.15)], [.06, .045, .03], .05, 4); t = w.skin(260, 'bark', gnarl=0, vox=.045); c = cloud([(.12, 0, 3.45, .62, .58, .46), (.90, -.1, 3.3, .42, .40, .32), (-.35, .1, 3.2, .38, .36, .28)], BUSH, 130, .32, 9, sides=6)
    return fuse([b, t, c, skirt(b, 9, 6, .36, TUFT, [head('star', .12, '#ffe27a', 'orange', 1, n=6)], 5, (170, 400))])
MAKE['boulder_b'] = boulder_b
def turf(s, z0, n, seed, w=.34, l=.55, cols=('#2f8f57', '#6cc84c', '#a8e05c')):      # grass that hangs over the edge of whatever is green on top
    if s.n is None: s.normals()
    g = rng(seed); hit = onto(s); lo, hi = s.p.min(0), s.p.max(0); P, D, N = [], [], []; t = 0
    while len(P) < n and t < n * 40:
        t += 1; a = g.uniform(0, 360); c = V(g.uniform(lo[0], hi[0]), g.uniform(lo[1], hi[1]), 0); q = hit(V(c[0], c[1], hi[2] + 1), (0, 0, -1))
        if q is None or q[0][2] < z0 or q[1][2] < .55: continue
        e = hit(q[0] + pol(a, 0, .28) + V(0, 0, .5), (0, 0, -1))
        if e is not None and e[0][2] > q[0][2] - .7: continue
        if any(np.linalg.norm(q[0] - z) < w * .8 for z in P): continue
        P.append(q[0] + pol(a, 0, .05) + V(0, 0, .05)); D.append(pol(a, -38)); N.append(unit(pol(a, 40)))
    if not P: return None
    m = len(P); s1 = kites(P, D, N, w * g.uniform(.8, 1.3, m), l * g.uniform(.7, 1.3, m), cols[1], cols[0], .4, .1, .35, 0, g.rand(m), .5); s1.c = np.repeat(np.array([mix(cols[1], cols[2], v) for v in g.rand(m)]), 5, 0); dye(s1, cols[0], np.tile([0, .1, .6, .6, .1], m)); return s1
def cliff(seed, B, tris, extra=None, z0=2.0):
    b = hewn(B, tris, STONE, .115, .06, .10, None, MOSS, .50, 30, [(-1.6, '#6f66a4'), (.8, '#958bbf'), (2.6, '#b9aecb'), (3.4, '#a69cc6'), (4.6, '#c9bccf'), (6.2, '#d6c8cc')], seed, 9, -1.6, (.76, .97)); return fuse([b, turf(b, z0, 46, seed), skirt(b, 9, seed, .42, TUFT, [head('star', .13, 'white', 'amber', 1, n=6)], 4, (190, 350)), extra(b) if extra else None])
def cliff_a():      # columns that step down to the right, a ledge with flowers
    B = [((-2.6, .35, 1.2), (1.05, 1.6, 3.9), (4, 8, 12), 1, .15), ((-1.3, .05, 1.9), (.95, 1.55, 4.4), (-3, -7, -16), 2, .18), ((.15, .55, 1.4), (1.0, 1.5, 4.3), (5, 5, 20), 3, .12), ((1.35, .75, .5), (.95, 1.3, 3.9), (0, -6, 8), 10, .10), ((2.65, .35, 1.5), (1.05, 1.6, 4.3), (-3, 9, -12), 4, .16), ((-.35, -1.1, .2), (.85, .8, 2.4), (-5, 7, 25), 5, .15), ((1.5, -1.05, -.1), (1.05, .9, 2.5), (-4, -9, -14), 8, .10), ((-2.2, -1.35, -.5), (.9, .7, 1.7), (-6, -8, 10), 6, .10), ((2.95, -1.3, -.7), (.7, .7, 1.4), (0, 8, 25), 7), ((-1.9, .3, 5.75), (.75, .95, .5), (6, 14, 30), 9)]
    def ex(b):
        hit = onto(b); L = []
        for i, (x, y) in enumerate(((.5, -1.2), (1.0, -1.3), (1.6, -1.6), (2.0, -1.5), (-1.4, -1.5), (-1.7, -1.4))): q = hit((x, y, 4.2), (0, 0, -1)); L += [blades(q[0], 4, .34, .06, TUFT, .5, i, .2), at(head(('star', 'cup')[i % 2], .13, ('pink', '#ffe27a', 'white')[i % 3], 'amber', i, n=6 if i % 2 == 0 else 5), q[0] + [0, 0, .2], (25, 0, 0))] if q is not None else []
        return L
    return cliff(131, B, 1850, ex)
MAKE['cliff_a'] = cliff_a
def cliff_b():      # an overhanging brow, a cleft with ivy, a great slab leaning before it
    B = [((-2.35, .25, 1.5), (1.1, 1.75, 4.0), (3, -9, -12), 11, .16), ((-1.1, .35, 2.3), (.75, 1.5, 4.0), (3, 6, 14), 18, .14), ((-.15, .75, 1.0), (.8, 1.2, 3.5), (0, 0, 10), 12), ((1.55, .20, 1.9), (1.6, 1.8, 4.3), (-3, 5, 8), 13, .10), ((1.2, -.75, 4.7), (1.5, 1.35, .95), (0, 4, 8), 14), ((2.9, .1, 1.4), (.75, 1.65, 3.7), (0, 9, -12), 15, .14), ((-1.7, -1.55, .5), (.95, .55, 2.6), (-17, 8, -10), 16), ((1.9, -1.6, -.45), (1.2, .7, 1.3), (0, -6, 6), 17)]
    def ex(b):
        hit = onto(b); L = []; g = rng(3)
        for i in range(5):      # ivy in the cleft
            x = -.75 + i * .24; k = g.rand(); m = 7; q = [hit((x + .10 * math.sin(j * 1.3 + i), -9, 5.0 - i % 2 * .5 - j * .42), (0, 1, 0)) for j in range(m)]; q = [z for z in q if z is not None]
            if q: L.append(kites([z[0] + z[1] * .05 for z in q], [V(.5 * (-1) ** j, 0, -.8) for j in range(len(q))], [unit(z[1] + [0, 0, .3]) for z in q], .34, .42, '#1f7a5c', '#7ccf58', .45, .15, .5, .3, k, .3))
        return L
    return cliff(137, B, 1850, ex)
MAKE['cliff_b'] = cliff_b
def log_a():      # hollow, moss on its back, a family of mushrooms; something looks out
    w = Wood(141); a = (-1.95, .12, .42); w.limb([a, (-.7, -.05, .44), (.6, .05, .40), (1.95, -.08, .36)], [.46, .44, .41, .36], n=10); w.limb([(.5, .1, .6), (.75, .45, 1.0), (.8, .6, 1.25)], [.16, .12, .10], .1, 5); w.limb([(-1.2, -.2, .3), (-1.45, -.75, .12), (-1.5, -1.05, -.2)], [.14, .10, .06], .1, 5); w.limb([(-2.6, .16, .42), (-1.1, .02, .44)], [.33, .30], .02, 6, cut=True); b = w.skin(620, 'bark', gnarl=0, moss=MOSS, mossy=.75, vox=.045); dye(b, '#4a2c5c', ss(.37, .30, np.hypot(b.p[:, 1] - .1, b.p[:, 2] - .43)) * ss(-.9, -1.1, b.p[:, 0])); dye(b, 'palewood', ss(-1.90, -1.98, b.p[:, 0]) * ss(.30, .36, np.hypot(b.p[:, 1] - .12, b.p[:, 2] - .42)) * .9); hit = onto(b); M = []
    for i, (x, y, h, r) in enumerate(((-.35, -.1, .30, .16), (-.12, .1, .22, .12), (-.55, .08, .18, .10))): q = hit((x, y, 5), (0, 0, -1)); M.append(at(cap(h, r, ('red', '#f0503a', 'coral')[i], dots='white', seed=i, ndots=3), q[0]))
    e = at(ends_of(0, .335, 3, n=9), (1.95 + .10, -.08, .36), aim((1, -.06, -.04))); e2 = at(ends_of(0, .095, 4, n=7), (.803, .605, 1.315), aim((.15, .4, .9))); y = [glow(ball((-1.32, .06 + s_, .50), (.02, .042, .05), 'yellow', 6, 4), 'yellow', .1) for s_ in (-.08, .08)]; s = fuse([b, e, e2, M, y]); return fuse([s, skirt(b, 7, 7, .30, TUFT, arc=(185, 355)), at(fern(6, .62, .30, 5, k=5, curls=0), (.9, -.42, 0))])
MAKE['log_a'] = log_a
def stump_a():
    w = Wood(145); w.limb([(0, 0, -.1), (0, 0, .2), (.02, 0, 1.1)], [.48, .44, .42], n=6); w.roots(7, .50, .75, 145, h=.45, down=.35, thick=.42); b = w.skin(420, 'bark', gnarl=.08, moss=MOSS, mossy=.45, vox=.035)
    b.p[:, 2] = np.where(b.p[:, 2] > .55, .55 + (b.p[:, 2] - .55) * .02 + .10 * b.p[:, 0] * 1, b.p[:, 2]); b.normals(); b = crisp(b, 50); t = at(ends_of(0, .40, 5, n=11), (0, 0, .585), (0, -5.7, 0)); return fuse([b, t, at(cap(.24, .13, 'red', dots='white', seed=2, ndots=3), (-.46, -.36, .02)), at(cap(.16, .09, 'coral', seed=3), (-.30, -.52, 0)), at(butterfly(.9, '#ff8fc0', 'yellow'), (.12, -.1, .60), (0, 0, 40)), skirt(b, 5, 8, .24, TUFT, arc=(170, 370))])
MAKE['stump_a'] = stump_a
OLD = '#a9a3cc'
def standing(B, tris, seed, col=OLD, moss=MOSS, much=.40, vox=.07, low=-.9, **kw): return hewn(B, tris, col, vox, .05, .05, None, moss, much, 32, None, seed, 8, low, (.80, .98), **kw)
def standing_a():      # tall, leaning like one who listens
    b = standing([((.10, 0, 1.25), (.62, .36, 3.25), (4, 7, 8), 21, .30), ((-.72, -.12, .1), (.38, .32, .75), (0, -8, 30), 22)], 640, 151); r = signs(b, [(.08, 1.20), (.31, 2.40)], (9, 0), (.95, .88)); return fuse([b, r, skirt(b, 7, 9, .32, TUFT, [head('star', .11, 'white', 'amber', 1, n=6)], 4, (180, 380))])
MAKE['standing_stone_a'] = standing_a
def hoop(s, cx, cz, r, wide, col='cyan', a=.10, n=18, off=.03):      # a ring of light lying on a stone's face
    hit = onto(s); A = np.arange(n) / n * TAU; R_ = []
    for k in (r, r + wide):
        q = [hit((cx + math.cos(t) * k, -30, cz + math.sin(t) * k), (0, 1, 0)) for t in A]; R_.append([z[0] + z[1] * off if z is not None else None for z in q])
    good = [i for i in range(n) if R_[0][i] is not None and R_[1][i] is not None]; y0 = np.median([R_[0][i][1] for i in good]); R_ = [[z if z is not None and abs(z[1] - y0) < .35 else V(cx + math.cos(t) * k, y0, cz + math.sin(t) * k) for z, t in zip(q, A)] for q, k in zip(R_, (r, r + wide))]; h = loft(np.array(R_), col, (None, None)); return glow(h, col, a)
def standing_b():      # broad, with a hole one looks through
    cx, cz = -.05, 2.2; b = standing([((0, 0, .85), (1.15, .32, 2.65), (0, -4, -4), 23, .16), ((1.05, -.2, .0), (.42, .35, .62), (0, 10, -30), 24)], 900, 152, cut=lambda f: f.limb((cx, -2, cz), (cx, 2, cz), .52, .52, .04, cut=True)); r = signs(b, [(-.05, .98)], (7,), .92); return fuse([b, hoop(b, cx, cz, .60, .10), r, skirt(b, 7, 10, .32, TUFT, [head('cup', .11, 'pink', 'yellow', 1)], 4, (180, 380))])
def standing_c():      # broken; its head lies at its foot and still shines
    b = standing([((0, 0, .70), (.72, .42, 2.40), (-3, -6, 0), 25, .22), ((1.15, -.45, .16), (.55, .42, .45), (0, 24, 24), 26), ((-.75, .2, .1), (.35, .4, .6), (0, 0, 40), 27)], 640, 153); r = signs(b, [(-.10, 1.30)], (5,), .90); hit = onto(b); q = hit((1.2, -9, .32), (0, 1, 0)); r2 = at(at(rune(6, .46, .15, 'cyan', .08, .02), (0, 0, -.23)), q[0], facing(q[1])) if q is not None else None; return fuse([b, r, r2, skirt(b, 7, 11, .32, TUFT, [head('star', .11, '#ffe27a', 'orange', 1, n=6)], 4, (180, 380))])
MAKE['standing_stone_c'] = standing_c
def gate(sd=41, turn_=(0, -4, 6), ta=.16):
    b = standing([((-1.75, 0, 1.15), (.72, .55, 3.6), (0, 4, 6), 31, .20), ((1.75, .05, 1.1), (.68, .60, 3.6), turn_, sd, ta), ((.05, 0, 4.75), (2.75, .62, .50), (0, 2, 2), 33), ((-2.7, -.3, .1), (.4, .4, .7), (0, 0, 30), 34)], 1150, 155, vox=.085); r = signs(b, [(.05, 4.76), (-1.74, 2.5), (1.74, 2.5)], (1, 0, 5), (.78, .88, .88)); hit = onto(b); L = []; g = rng(4)
    for i, x in enumerate((-2.1, -1.4, -.5, 1.2, 1.9, 2.3)):      # ivy and a few flowers hang from the lintel
        q = hit((x, -.28, 9), (0, 0, -1)); m = (5, 4, 3, 4, 6, 4)[i]; k = g.rand()
        if q is None: continue
        p = q[0]; y = min(z[0][1] for z in [hit((x, -9, 4.75), (0, 1, 0)), hit((x, -9, 4.6), (0, 1, 0))] if z is not None) - .06; pts = [V(x + .07 * math.sin(j * 2 + i), y, p[2] + .02 - j * .27) for j in range(m)]; L.append(kites(pts, [V(.45 * (-1) ** j, -.15, -.8) for j in range(m)], [(0, -1, .5)] * m, .28, .36, '#1f7a5c', '#86d45a', .45, .15, .7, .3, k, .3)); L.append(at(head('star', .11, ('white', 'pink')[i % 2], 'amber', i, n=6), pts[1] + V(.05, -.08, 0), (70, 0, 0)))
    return fuse([b, r, L, turf(b, 4.6, 16, 5, .30, .42), skirt(b, 10, 12, .36, TUFT, [head('star', .12, 'white', 'amber', 1, n=6)], 5, (180, 360))])
MAKE['standing_stone_b'] = standing_b
MAKE['stone_gate_a'] = gate
def comb(cx, cz, w, h, t, r=.30, seed=0, full=.45, drips=4, rot_=0):      # a slab of honeycomb standing along x: cells on its front, some brimming
    g = rng(seed); L = []; dx, dz = r * 1.5, r * math.sqrt(3); A = np.arange(6) / 6 * TAU; o = np.stack([np.cos(A), np.sin(A)], 1); cells = []
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, z = i * dx, j * dz + (i % 2) * dz / 2; e = (abs(x) / (w / 2)) ** 2.4 + (abs(z) / (h / 2)) ** 2.4
            if e < 1 + .12 * math.sin(i * 1.7 + j + seed): cells.append((x, z, e))
    wax, deep, hon = C('#ffb83c'), C('#c8622c'), C('#ffd23a')
    for sd in (-1, 1):
        for x, z, e in cells:
            y = sd * t / 2 * (1 - .28 * min(1, e)); c = V(cx + x, y, cz + z); P = lambda k, d: np.stack([c[0] + o[:, 0] * r * k, np.full(6, y + d * -sd), c[2] + o[:, 1] * r * k], 1); f = g.rand() < full; wv = tone(wax, g.uniform(.92, 1.06), 1, g.uniform(-8, 8))
            if f: s = loft([P(1.0, 0), P(.80, -.03), P(.70, .02)], wv, (None, tuple(c + [0, sd * .10, 0]))); s.c = np.array([dusky(wv, .3)] * 6 + [sunny(wv, .5)] * 6 + [hon] * 6 + [sunny(hon, 1)]); s.a = np.array([1.0] * 12 + [.35] * 6 + [.22])
            else: s = loft([P(1.0, 0), P(.80, -.03), P(.62, .20)], wv, (None, True)); s.c = np.array([dusky(wv, .3)] * 6 + [sunny(wv, .5)] * 6 + [deep] * 6 + [dusky(deep, .5)]); s.a = np.array([1.0] * 12 + [.75] * 7)
            e = s.p[s.f]; s.f = s.f if np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])[:, 1].sum() * sd > 0 else s.f[:, ::-1]      # its cells look outwards
            L.append(s)
    b = loft([np.stack([cx + np.cos(q) * w / 2 * k * np.abs(np.cos(q)) ** -.0, 0 * q + y, cz + np.sin(q) * h / 2 * k], 1) for q in [np.arange(14) / 14 * TAU] for y, k in ((-t * .30, .99), (0, 1.09), (t * .30, .99))], dusky(wax, .15), (None, None)); e = b.p[b.f]; b.f = b.f if (np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]) * (e.mean(1) - V(cx, 0, cz))).sum() > 0 else b.f[:, ::-1]; L.append(b); lowest = {}
    for x, z, e in cells: lowest[round(x, 3)] = min(lowest.get(round(x, 3), 9), z)
    for i in range(drips): x = sorted(lowest)[int((i + .5) / drips * len(lowest))]; z = lowest[x] - r * .5 + (0 if i % 2 else r); l = g.uniform(.35, .8); s = pipe([(cx + x, -t * .42, cz + z), (cx + x, -t * .50, cz + z - l * .55), (cx + x, -t * .50, cz + z - l)], [.10, .055, .10], 5, 4, hon, ends=('round', 'round')); glow(s, None, .30); L.append(s)
    return fuse(L)
def comb_a(): s = at(comb(0, 0, 1.9, 2.1, .62, .27, 161, .5, 3), (0, 0, .95), (0, -8, 0)); p = ball((.15, -.45, -.08), (.95, .62, .15), '#ffc83a', 11, 4, .14, 2); glow(p, 'yellow', .4); return fuse([s, p])
MAKE['comb_a'] = comb_a
def comb_b(): L = [at(comb(0, 0, 2.6, 5.0, .85, .36, 162, .42, 4), (0, .2, 2.35), (0, 4, 4)), at(comb(0, 0, 2.0, 3.3, .75, .36, 163, .5, 3), (-1.75, -.35, 1.4), (0, -11, 24)), at(comb(0, 0, 1.8, 2.3, .7, .36, 164, .55, 2), (1.75, -.55, .95), (0, 13, -22))]; p = ball((.1, -.9, -.10), (2.3, 1.15, .20), '#ffc83a', 14, 4, .14, 3); glow(p, 'yellow', .4); return fuse(L + [p])
MAKE['comb_b'] = comb_b
for q in list(MAKE):
    if q[:-2] in FLOWERS: MAKE[q] = (lambda f: lambda: (f(), BLOOM))(MAKE[q])
if __name__ == '__main__': run('sunblossom', MAKE)
