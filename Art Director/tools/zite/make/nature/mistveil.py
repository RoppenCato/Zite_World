"""nature/mistveil: green-gold fog over black water, willow veils like curtains, roots on stilts, small lights in green and violet. python tools/zite/bl.py tools/zite/make/nature/mistveil.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow2 import *
MAKE = {}
GREEN, VIOLET, GOLD = '#66f268', '#a05cff', '#ffc84a'
BARK, BLIGHT, BDARK = '#7b6790', '#cdbb94', '#433a78'; PALE, PLIGHT, PDARK = '#9a8db8', '#e4d9c0', '#54488c'; MOSS = '#82a83e'; TUFT = ('#2c6a56', '#b4cc4e')
STONE, SLIGHT = '#8d93b8', '#dadfb8'
WIL_A = ('#27446e', '#2f7460', '#6fa444', '#b6cc4c', '#eef08c'); WIL_B = ('#2c3c74', '#2b7a74', '#58ae70', '#a4d880', '#e4f6b0'); WIL_C = ('#4a3f7a', '#7c8244', '#b4ac3e', '#e6cc54', '#fff0a0')
def lit_hole(b, c, r, col, a=.10, soft=.5): d = np.linalg.norm((b.p - V(*c)) / V(*r), axis=1); return glow(b, col, a, ss(1.0, soft, d))
# ---------------------------------------------------------------- willows
def willow_a():      # the grandmother: broad, her curtains nearly on the ground, one side drawn open
    P = [(0, 0, 0), (-.40, 0, 1.7), (.05, .1, 3.7), (.55, 0, 5.6), (.40, 0, 7.4)]; w = Wood2(501); w.limb([(0, 0, -.6)] + P, [1.15, .95, .74, .66, .56, .34], n=18); w.roots(7, 1.0, 2.6, 501, 1.1, 15, thick=.46)
    C_ = boughs(w, P, [(.60, 178, 34, 3.7, .36, (2.3, 2.2, 1.35)), (.70, 10, 30, 3.4, .34, (2.3, 2.2, 1.35)), (.74, 92, 34, 2.9, .30, (2.1, 2.0, 1.3)), (.76, 268, 32, 3.0, .30, (2.1, 2.0, 1.3)), (.95, 135, 54, 1.9, .22, (1.9, 1.8, 1.2))], .5, 501) + [(.5, 0, 10.2, 2.7, 2.6, 1.7)]
    return crowned(w, C_, WIL_A, 1150, .46, 501, 950, BARK, BLIGHT, BDARK, MOSS, .5, tops=.10, droop=.7, lit=0, more=lambda b, q: fuse([veil(q, 118, 6.4, 501, ('#2f7460', '#86b048', '#eef08c'), .40, 3, 4, .9, .16, GREEN), fungi(b, 5, .8, 2.6, .34, 501, (GOLD, VIOLET), centre=(-.2, 0), arc=(230, 330))]))
MAKE['willow_a'] = willow_a
def willow_b():      # reaches out over the water to look at herself; a lantern of green light hangs from her
    P = [(0, 0, 0), (.75, 0, 1.3), (2.1, .1, 2.7), (3.5, .05, 4.1), (4.4, 0, 5.8)]; w = Wood2(502); w.limb([(-.35, 0, -.6)] + P, [1.0, .84, .66, .54, .44, .26], n=18); w.roots(6, .86, 2.3, 502, 1.1, 60, thick=.5, at_=(-.1, 0, 0)); w.limb([(.45, 0, .9), (-.5, .15, 1.6), (-1.5, .1, 2.9), (-1.9, 0, 4.4)], [.44, .32, .24, .14], .25, 10)
    C_ = boughs(w, P, [(.62, 165, 62, 2.7, .26, (1.75, 1.65, 1.1)), (.74, 75, 34, 2.5, .24, (1.7, 1.6, 1.05)), (.76, 285, 32, 2.5, .24, (1.7, 1.6, 1.05)), (.90, 5, 20, 2.4, .22, (1.8, 1.7, 1.05))], .5, 502) + [(4.0, 0, 8.4, 2.1, 1.9, 1.35), (-2.0, 0, 5.2, 1.5, 1.4, .95)]
    def more(b, q): p = V(2.75, -.12, 3.05); return fuse([veil(q, 112, 5.2, 502, ('#2b7a74', '#6cb87c', '#e4f6b0'), .38, 3, 4, .3, .16, VIOLET), ribbon([p, p - V(0, 0, .75)], .05, '#6a5a80', '#8a7a90', (0, -1, 0), (0, .4), .4, False), at(lantern(GREEN), p - V(0, 0, .72), (0, 6, 20))])
    return crowned(w, C_, WIL_B, 1100, .44, 502, 950, BARK, BLIGHT, BDARK, MOSS, .5, tops=.10, droop=.7, more=more)
MAKE['willow_b'] = willow_b
def lantern(col, k=1.0):
    """hangs from the nought"""
    c = '#8a6a4a'; b = [turn([(.02, -.02), (.10, -.10), (.15, -.16), (.13, -.18)], 6, c), turn([(.13, -.50), (.15, -.48), (.12, -.44)], 6, c)]; g_ = turn([(.10, -.47), (.125, -.32), (.10, -.17)], 6, col); g_.a[:] = .04; s = at(crisp(fuse(b), 40), k=k); g_ = at(g_, k=k); r = [at(pipe([(math.cos(a) * .135, math.sin(a) * .135, -.17), (math.cos(a) * .135, math.sin(a) * .135, -.48)], .014, 3, 1, c, ends=(None, None)), k=k) for a in np.arange(3) * TAU / 3]; o = fuse([s, g_] + r); o.w[:] = .4; o.k[:] = .4; return o
def willow_c():      # tall and golden, two stems wound together, three rows of curtains; a light lives between the stems
    A = [(-.55, 0, 0), (-.75, -.1, 1.5), (.15, -.35, 3.4), (.75, 0, 5.4), (.35, .1, 8.0), (.1, 0, 10.4)]; B = [(.60, .1, 0), (.80, .15, 1.5), (-.05, .40, 3.4), (-.75, .05, 5.4), (-.55, 0, 7.4), (-1.0, 0, 9.2)]; w = Wood2(503); w.limb([(-.5, 0, -.6)] + A, [.72, .62, .52, .46, .42, .32, .18], n=22); w.limb([(.5, .1, -.6)] + B, [.70, .60, .50, .44, .38, .28, .15], .15, 22); w.roots(7, .82, 2.2, 503, 1.0, 0, thick=.46)
    C_ = boughs(w, A, [(.52, 5, 22, 2.8, .26, (2.0, 1.9, 1.05)), (.62, 285, 26, 2.5, .22, (1.8, 1.7, 1.0)), (.82, 40, 34, 2.0, .18, (1.9, 1.8, 1.1))], .5, 503) + boughs(w, B, [(.55, 180, 22, 2.7, .26, (2.0, 1.9, 1.05)), (.66, 100, 26, 2.4, .22, (1.8, 1.7, 1.0)), (.86, 215, 34, 1.9, .18, (1.9, 1.8, 1.1))], .5, 504) + [(-.2, 0, 11.6, 2.3, 2.2, 1.5)]
    return crowned(w, C_, WIL_C, 1100, .44, 503, 1050, BARK, BLIGHT, BDARK, MOSS, .45, tops=.10, droop=.7, more=lambda b, q: fuse([veil(q, 118, 4.6, 503, ('#7c8244', '#c8bc48', '#fff0a0'), .38, 3, 4, 1.6, .14, GOLD), wisp((.03, 0, 1.75), .24, GREEN, .03, .1), wisp((.12, -.15, 2.45), .12, VIOLET, .03, .1)]))
MAKE['willow_c'] = willow_c
# ---------------------------------------------------------------- the dead ones
def deadtree_a():      # a hand that came up out of the marsh and wants something; a crow on its finger
    w = Wood2(511); P = [(.25, 0, -.6), (.18, 0, .8), (-.10, 0, 2.0), (-.05, 0, 3.0)]; w.limb(P, [.80, .58, .46, .62], n=12); w.roots(6, .66, 1.8, 511, 1.0, 20, thick=.45); T = []
    for F in ([(-.30, 0, 2.5), (-1.55, -.10, 2.85), (-2.30, -.25, 3.75), (-2.15, -.55, 4.75), (-1.75, -.80, 5.05)], [(-.35, .05, 3.0), (-1.05, .15, 4.3), (-1.55, .20, 5.6), (-1.35, -.25, 6.7), (-.95, -.60, 7.0)], [(-.05, .1, 3.1), (-.10, .25, 4.7), (.10, .30, 6.3), (.15, -.15, 7.5), (.40, -.60, 7.7)], [(.25, .1, 3.0), (.90, .15, 4.3), (1.45, .20, 5.6), (1.45, -.25, 6.7), (1.75, -.65, 6.8)], [(.35, 0, 2.7), (1.35, 0, 3.5), (2.25, -.05, 4.4), (2.45, -.40, 5.4), (2.75, -.70, 5.35)]): w.limb(F, [.30, .27, .21, .15, .07], .2, 14); T.append(F); [w.limb([np.array(F[j]) - V(.02, 0, .05), np.array(F[j]) + V(0, 0, .05)], [r, r], .08, 1) for j, r in ((1, .31), (2, .25), (3, .18))]
    w.crook((-1.3, .2, 5.0), 160, 40, 1.3, .13, 3, 1, 3, 30, 0, .4, tipr=.06); w.crook((1.2, .2, 5.0), 40, 50, 1.4, .13, 4, 1, 3, 30, 0, .4, tipr=.06); w.crook((-1.9, -.1, 3.2), 230, 10, 1.1, .12, 5, 1, 3, 30, 0, .4, tipr=.06)
    b = w.skin(1500, PALE, PLIGHT, PDARK, .05, 5, .8, .10, .06, MOSS, .42, .85, 1.2); hit = onto(b); h = hit(V(2.40, -.25, 9), (0, 0, -1)); return hand(fuse([b, drape(b, 24, 1.5, 511, 2.4, 9, .16, lights=.3, light=GREEN), at(crow(1.7), h[0] - V(0, 0, .03), (0, 0, -35)) if h else None, fungi(b, 6, .6, 2.2, .24, 511, (VIOLET, GREEN), arc=(230, 330))]), sun=.22)
MAKE['deadtree_a'] = deadtree_a
def deadtree_b():      # an old woman bent under her own hair, an eye still awake
    w = Wood2(512); P = [(0, 0, -.6), (.05, 0, .7), (-.55, 0, 2.2), (-.45, 0, 4.0), (.55, 0, 5.4), (1.75, 0, 5.75), (2.65, 0, 5.0)]; w.limb(P, [.78, .62, .54, .56, .50, .40, .24], n=22); w.roots(6, .64, 1.8, 512, 1.0, 40, thick=.45)
    w.crook((2.5, 0, 5.1), -8, -34, 1.5, .20, 3, 1, 3, 20, 12, .25); w.crook((.0, 0, 4.9), 120, 58, 2.1, .20, 4, 2, 4, 30, 0, .25); w.crook((.9, 0, 5.6), 60, 66, 1.7, .17, 5, 2, 3, 30, 0, .25); w.crook((-.5, 0, 3.4), 190, 18, 2.2, .22, 6, 2, 4, 34, 8, .22); w.crook((-.35, -.2, 3.0), 292, -6, 2.0, .20, 7, 2, 4, 30, -10, .22)
    w.limb([(-.18, -.95, 3.92), (-.12, -.50, 3.95), (-.05, -.2, 3.95)], [.20, .19, .14], .10, 5, cut=True); b = w.skin(1500, PALE, PLIGHT, PDARK, .05, 5, .8, .14, .08, MOSS, .42, .85, 1.2); dye(b, '#3a2c66', ss(.34, .20, np.linalg.norm((b.p - V(-.08, -.42, 3.95)) / V(1, 1.4, 1), axis=1))); e = ball((-.07, -.40, 3.95), .13, GREEN, 8, 6); e.a[:] = .04; u = ball((-.09, -.525, 3.96), (.035, .02, .075), 'ink', 5, 3)
    return hand(fuse([b, e, u, drape(b, 46, 2.7, 512, 3.0, 9, .17, ('#55765a', '#c8cc6a'), .2, VIOLET, .1), fungi(b, 5, .6, 2.0, .24, 512, (GREEN, VIOLET), centre=(-.2, 0), arc=(200, 330))]), sun=.22)
MAKE['deadtree_b'] = deadtree_b
def deadtree_c():      # broken off by lightning, hollow, brim-full of green light
    w = Wood2(513); P = [(0, 0, -.6), (0, 0, .9), (.22, 0, 2.6), (.05, 0, 4.4), (-.05, 0, 5.6)]; w.limb(P, [1.0, .82, .68, .70, .62], n=14); w.roots(7, .84, 2.0, 513, 1.0, 10, thick=.45); w.limb([(-.36, .1, 5.0), (-.52, .1, 6.2), (-.42, .1, 7.3)], [.30, .20, .05], .12, 6); w.limb([(.34, -.1, 5.0), (.50, -.1, 5.9), (.46, -.1, 6.5)], [.26, .15, .04], .12, 6); w.limb([(.0, .36, 5.1), (.05, .46, 6.0), (0, .44, 6.7)], [.26, .16, .04], .12, 6)
    w.crook((.35, 0, 3.6), 8, 30, 2.6, .27, 3, 2, 4, 30, 0, .25); w.crook((-.3, .1, 3.0), 170, 38, 2.0, .22, 9, 1, 3, 30, 0, .25); w.limb([(0, 0, 3.2), (0, 0, 5.2), (.0, 0, 7.6)], [.40, .46, .60], .08, 8, cut=True); w.limb([(.10, -1.4, 2.0), (.14, -.6, 2.0), (.16, 0, 2.1)], [.34, .34, .3], .06, 5, cut=True); w.limb([(.05, -1.4, 3.3), (.08, -.6, 3.3), (.1, 0, 3.4)], [.20, .20, .3], .06, 5, cut=True); w.limb([(.15, 0, 1.6), (.1, 0, 3.6)], [.38, .40], .05, 4, cut=True)
    b = w.skin(1700, PALE, PLIGHT, PDARK, .05, 5, .6, .10, .08, MOSS, .45, .85, 1.2); c = V(.12, 0, 0); q = b.p; r = np.hypot(q[:, 0] - .12, q[:, 1]); m = ss(.60, .50, r) * (q[:, 2] > 1.2) * (q[:, 2] < 6.4) * ss(.2, -.2, (b.n[:, :2] * unit(q[:, :2] - c[:2] + 1e-9)).sum(1)); glow(b, '#a8f060', .16, m)
    p = w.L[-1]; return hand(fuse([b, wisp((.12, -.1, 2.0), .24, GREEN, .03, .05), wisp((.0, 0, 5.9), .30, GREEN, .03, .3), wisp((.45, .1, 7.0), .13, GOLD, .03, .5), drape(b, 14, 1.4, 513, 3.2, 9, .20, lights=.3, light=GREEN), fungi(b, 9, .6, 4.2, .34, 513, (VIOLET,), centre=(.1, 0), arc=(170, 260)), at(nest(.42), (1.55, .0, 4.62))]), sun=.22)
MAKE['deadtree_c'] = deadtree_c
def nest(r, eggs=3, col='#a98a5c', egg='#bfeee0'):
    g = rng(5); s = turn([(r * .55, -r * .12), (r * .95, r * .12), (r * 1.05, r * .42), (r * .82, r * .46), (r * .55, r * .16), (0, r * .10)], 11, col, bump=lambda A, z: .07 * np.sin(A * 5 + z * 20)); s = crisp(s, 20); streaks(s, '#e8c98a', 3, 2, 16, .45, .1, .8); L = [s]
    for i in range(11): a = i * 33 + g.uniform(-9, 9); p = pol(a, 0, r * .92) + V(0, 0, r * g.uniform(.05, .42)); L.append(ribbon([p, p + pol(a + 78 * (-1) ** i, 14, r * .85)], [r * .10, r * .04], '#7a5a4a', '#dcbc84', pol(a), (0, 0), 0, False))
    for i in range(eggs): L.append(ball(pol(i * 120, 0, r * .26) + V(0, 0, r * .34), (r * .19, r * .19, r * .25), egg, 6, 4)); L[-1].a[:] = .7
    o = fuse(L); o.w[:] = 0; return o
# ---------------------------------------------------------------- the ones on stilts
MAN = ('#22386e', '#1f6c62', '#3f9a50', '#8cc44c', '#d2e672')
def mangrove_a():      # a green house on spider's legs, a light kept in the cage of its roots
    w = Wood2(521); P = [(.1, 0, 2.3), (-.15, 0, 3.4), (.15, 0, 4.6), (.0, 0, 5.8)]; w.limb(P, [.46, .42, .34, .22], n=10); w.stilts(9, (.05, 0, 2.7), .24, 2.35, 521, 8)
    C_ = boughs(w, P, [(.42, 185, 26, 2.3, .22, (1.55, 1.45, .95)), (.52, 5, 24, 2.3, .22, (1.55, 1.45, .95)), (.60, 95, 30, 1.9, .19, (1.45, 1.35, .9)), (.64, 275, 28, 2.0, .19, (1.5, 1.4, .9))], .35, 521) + [(0, 0, 7.0, 1.75, 1.65, 1.15)]
    return crowned(w, C_, MAN, 1050, .42, 521, 1500, BARK, BLIGHT, BDARK, MOSS, .5, vox=.05, gnarl=0, tops=.10, shape='blunt', aspect=.75, more=lambda b, q: fuse([wisp((.1, -.1, 1.15), .20, GREEN, .03, .3), wisp((-.45, .2, .72), .11, VIOLET, .03, .3), drape(b, 14, 1.1, 521, 1.4, 7, .18, lights=.35, light=GREEN), veil(q, 26, 1.7, 521, ('#1f6c62', '#5aa04c', '#d2e672'), .26, 2, 2)]))
MAKE['mangrove_a'] = mangrove_a
def mangrove_b():      # it is walking: two legs of plaited roots, leaning into its stride
    w = Wood2(522); P = [(.55, 0, 3.0), (.35, 0, 3.9), (.95, 0, 5.0), (1.35, 0, 6.2)]; w.limb([(.40, 0, 2.6)] + P, [.50, .48, .40, .32, .2], n=12)
    for x, fx, o in ((-.05, -1.55, 0), (.85, 2.15, 1)):
        for j in range(3): t = j * 2.1 + o; f = V(math.cos(t), math.sin(t), 0); w.limb([(.45 + x * .3, 0, 3.0), V(x + (fx - x) * .30, 0, 2.15) + f * .20, V(x + (fx - x) * .62, 0, 1.2) + f * -.16 + (V(-.25, 0, .1) if o else V(-.2, 0, 0)), V(fx, 0, .22) + f * .30, V(fx, 0, -.7) + f * .75], [.26, .23, .19, .17, .10], .10, 13)
        for j in range(5): a = j * 72 + 20 * o; q = V(fx, 0, .20); w.limb([q, q + pol(a, 0, .55) - V(0, 0, .05), q + pol(a, 0, 1.15) - V(0, 0, .7)], [.15, .12, .07], .08, 6)
    C_ = boughs(w, P, [(.30, 190, 36, 2.4, .22, (1.45, 1.35, .9)), (.55, 95, 30, 2.0, .19, (1.45, 1.35, .9)), (.60, 270, 30, 2.0, .19, (1.45, 1.35, .9)), (.72, 0, 16, 2.0, .19, (1.5, 1.4, .9))], .35, 522) + [(1.2, 0, 7.4, 1.75, 1.6, 1.15), (-.4, 0, 6.7, 1.2, 1.1, .8)]
    return crowned(w, C_, ('#2a3a78', '#2a7266', '#62a04a', '#aec84c', '#e8ee80'), 1050, .42, 522, 1500, BARK, BLIGHT, BDARK, MOSS, .45, vox=.05, gnarl=0, tops=.10, shape='blunt', aspect=.75, more=lambda b, q: fuse([drape(b, 16, 1.2, 522, 1.6, 8, .18, lights=.35, light=VIOLET), veil(q, 30, 1.9, 522, ('#2a7266', '#8ab04a', '#e8ee80'), .26, 2, 2), at(lantern(GOLD, 1.1), (-1.15, -.05, 4.35))]))
MAKE['mangrove_b'] = mangrove_b
# ---------------------------------------------------------------- what stands in the water
def plume(e, a, l, w, cols, k, n=9):
    """a heavy feather of seed, bowing along the way a"""
    T = (np.arange(n) + .5) / n; P = [e, e + pol(a, 50, l * .5), e + pol(a, 22, l)]; q = np.array([along(P, t) for t in T]); sg = np.where(np.arange(n) % 2, 1, -1); x = pol(a + 90); D = np.array([x * s_ * .75 + pol(a, 40 - 60 * t) for s_, t in zip(sg, T)]); s = kites(q, D, [unit(V(0, 0, 1) - pol(a) * .5)] * n, w * (1.15 - .5 * T), l * .52 * (1.1 - .5 * T), np.array([mix(cols[0], cols[1], t) for t in T]), cols[1], .5, .15, 1, .85, k); return s
def reeds_a():      # with plumes that catch the light
    g = rng(531); L = [blades(scatter(8, .36, 531), 20, 1.6, .10, ('#2c6458', '#c2cc58'), .30, 531, .12, 3, .8)]; L[0].p[:, 2] -= .25 * (L[0].p[:, 2] < .01)
    for i, p in enumerate(scatter(5, .30, 532)): a = -30 + g.uniform(-55, 55); e = p + pol(a, 0, .12) + V(0, 0, (1.75, 1.45, 1.6, 1.3, 1.85)[i]); k = g.rand(); L += [ribbon([p - V(0, 0, .3), p + V(0, 0, 1.0), e], .036, '#3c6a56', '#c0b068', pol(a + 90), (0, .85), k, False), plume(e - V(0, 0, .05), a, .62, .17, ('#c86ab8', '#ffeec0'), k)]
    return fuse(L), dict(BLOOM, ao=.3)
MAKE['reeds_a'] = reeds_a
def reeds_b():      # broken over by the wind, small violet lights on their bowed heads
    g = rng(533); L = [blades(scatter(8, .40, 533), 17, 1.55, .11, ('#33527a', '#8cc47a'), .55, 533, .12, 3, .9)]; L[0].p[:, 2] -= .25 * (L[0].p[:, 2] < .01)
    for i, p in enumerate(scatter(5, .32, 534)):
        a = 30 + g.uniform(-60, 60) + 180 * (i % 3 == 2); h = g.uniform(1.5, 1.95); k = g.rand(); d = pol(a); q = [p - V(0, 0, .3), p + d * .03 + V(0, 0, h * .55), p + d * .18 + V(0, 0, h), p + d * .55 + V(0, 0, h * .80)]; L.append(ribbon(q, [.036, .032, .026], '#2f5a66', '#8ab47a', pol(a + 90), (0, .9), k, False, 5))
        for j, u in enumerate((1.0, .92, .84)): s = ball(along(q, u) - V(0, 0, .07 + .03 * j), (.045 - .006 * j,) * 2 + (.075 - .01 * j,), VIOLET if (i + j) % 3 else GREEN, 4, 3); s.a[:] = .08; s.w[:] = .9; s.k[:] = k; L.append(s)
    return fuse(L), BLOOM
MAKE['reeds_b'] = reeds_b
def cattail():
    g = rng(535); L = [blades(scatter(6, .28, 535), 13, 1.5, .095, ('#2c6458', '#a8cc58'), .24, 535, .10, 3, .8)]; L[0].p[:, 2] -= .25 * (L[0].p[:, 2] < .01)
    for i, p in enumerate(scatter(5, .30, 536)):
        a = g.uniform(0, 360); e = p + pol(a, 0, .14) + V(0, 0, (1.72, 1.45, 1.58, 1.28, 1.80)[i]); k = g.rand(); L.append(ribbon([p - V(0, 0, .3), p + V(0, 0, .8), e], .034, '#3c6a56', '#a8b860', pol(a + 90), (0, .8), k, False)); s = pipe([e - V(0, 0, .36), e - V(0, 0, .02)], [.058, .068, .05], 6, 2, '#a8623c', ends=('round', 'tip')); dye(s, '#6a3a5c', ss(e[2] - .1, e[2] - .36, s.p[:, 2]) * .8); dye(s, '#e8a45c', ss(.2, 1, -s.p[:, 0] + p[0]) * .3); s.w[:] = .8; s.k[:] = k; L.append(s)
        if i == 4: L.append(at(dragonfly(1.15), e + V(0, 0, .06), (0, 0, 50))); L[-1].k[:] = k
    return fuse(L), BLOOM
MAKE['cattail_a'] = cattail
def pitcher(h, r, seed, col, lip, inner, bow_=.18, n=8, lid=True):
    """a jug that eats flies: it stands on the nought and leans its mouth to -y"""
    pr = [(.18, -.12), (.22, .02), (.62, .22), (.98, .42), (.90, .62), (.66, .80), (.98, .93), (1.36, .98), (1.30, 1.03), (.86, .99), (.62, .84)]; s = turn([(q * r, z * h) for q, z in pr], n, col); s.f = s.f; k = np.minimum(np.arange(len(s.p)) // n, len(pr) - 1); z = s.p[:, 2] / h; s.c = mix(np.broadcast_to(dusky(C(col), .35), s.p.shape), np.broadcast_to(sunny(C(col), .5), s.p.shape), ss(-.05, .7, z)); m = (k >= 5) & (k <= 6); dye(s, lip, (k == 6) * .6); dye(s, lip, ((k == 7) | (k == 8)) * 1.0); dye(s, inner, (k >= 9) * 1.0); s.a = np.select([k >= 9, (k >= 7), (k >= 2) & (k <= 5)], [.06, .6, .80], 1.0); g = rng(seed); streaks(s, lip, seed, 2, 14 / (r * 6), .34, .10, .5 * 1) if r > .1 else None
    s = bend(s, lambda p: p + np.stack([0 * p[:, 0], -bow_ * h * (np.clip(p[:, 2] / h, 0, 2) ** 2) + .5 * bow_ * h * np.clip(p[:, 2] / h, 0, 2), 0 * p[:, 0]], 1)); s.w = np.clip(s.p[:, 2] / h, 0, 1) * .45; s.k[:] = g.rand(); L = [s]
    if lid: q = leaf(r * 3.1, r * 2.7, lip, .55, .10, 4, sunny(C(lip), .8), .55, .5); q.w[:] = .5; L.append(at(q, (0, -.5 * bow_ * h + r * 1.25, h * .98), R(-42, 0, 0)))
    return fuse(L)
def pitcher_a():
    L = [at(pitcher(1.12, .21, 1, '#6cb83c', '#d83a90', '#8cff5a'), (-.08, .10, 0), (0, 0, -14)), at(pitcher(.80, .165, 2, '#92b83a', '#9a40d0', '#8cff5a'), (.36, -.10, 0), (0, 0, 34)), at(pitcher(.54, .125, 3, '#5cae48', '#d83a90', '#8cff5a', n=7), (-.40, -.22, 0), (0, 0, -42))]
    for i in range(8): a = i * 45 + 12; p = pol(a, 0, .12); L.append(ribbon([p - V(0, 0, .06), p + pol(a, 48, .30), p + pol(a, 16, .62)], [.05, .17, .02], '#2c6a56', '#b0d45a', pol(a + 180, 40), (0, .7), i / 8, True))
    c = pipe([(.62, .30, -.1), (.62, .32, .5), (.52, .22, .74), (.42, .14, .66), (.44, .14, .58)], [.03, .022, .014, .010], 4, 7, '#8cc04c', ends=(None, None)); c.w = np.clip(c.p[:, 2], 0, 1) * .8; L += [c, spark((.45, .14, .52), .05, '#ff9cd8', .05, .8), at(dragonfly(.8, '#ffb84a'), (-.12, -.55, 1.22), (0, 0, 20))]; return fuse(L), dict(sun=.28, ao=.6)
MAKE['pitcher_a'] = pitcher_a
def glowmoss():
    g = rng(541); m = ball((0, 0, -.05), (.50, .46, .13), '#3f7a48', 9, 5, .22, 541); ramp(m, [(-.1, '#2a5a5c'), (.03, '#5a9a44'), (.09, '#a4cc4c')]); m.w[:] = 0; L = [m]
    for i, p in enumerate(scatter(13, .40, 541)):
        z = .08 * math.sqrt(max(0, 1 - (np.hypot(*p[:2]) / .48) ** 2)) - .02; h = g.uniform(.08, .16); a = g.uniform(0, 360); e = p + pol(a, 0, .04) + V(0, 0, z + h); k = g.rand(); s = ball(e, (.026, .026, .036), GREEN if i % 4 else VIOLET, 4, 2); s.a[:] = .05; s.w[:] = .6; s.k[:] = k; L += [ribbon([p + V(0, 0, z), e], .014, '#6aa048', '#d8f08a', pol(a + 90), (0, .6), k, False), s]
    P = np.array([pol(i * 51.4, 0, .40) - V(0, 0, .02) for i in range(7)]); L.append(kites(P, [pol(i * 51.4 + 20, 24) for i in range(7)], [(0, 0, 1)] * 7, .16, .20, '#3f8a4c', '#c0e05a', .5, .1, .3, 0, g.rand(7))); return fuse(L), dict(BLOOM, ao=.3)
MAKE['glowmoss_a'] = glowmoss
def shrooms(L, seed, blades_=6): return fuse([at(cap(h, r, c, st, None, u, n, (lx, ly), seed + i, t, 1.0, .07, droop=dr, seg=3), (x, y, 0)) for i, (x, y, h, r, c, u, lx, ly, t, st, n, dr) in enumerate(L)] + [blades((0, 0, 0), blades_, .24, .05, TUFT, seed=seed, spread=.45)])
MAKE['mushrooms_a'] = lambda: (shrooms([(0, .04, .62, .135, '#8a5ad0', GREEN, .06, .02, 1.35, '#d8d0ea', 7, .20), (-.20, -.02, .46, .115, '#a070e0', GREEN, -.12, 0, 1.35, '#d8d0ea', 7, .20), (.20, -.12, .36, .10, '#7a50c4', GREEN, .14, -.1, 1.35, '#d8d0ea', 6, .20), (-.05, -.25, .22, .075, '#b48af0', GREEN, -.05, -.15, 1.35, '#d8d0ea', 6, .20)], 551), dict(BLOOM, ao=.5))
MAKE['mushrooms_b'] = lambda: (shrooms([(0, .03, .56, .30, '#e8a83c', '#ffd87a', .08, 0, .34, '#e8dcc8', 8, .05), (.10, -.05, .34, .22, '#d88a34', '#ffd87a', .30, -.16, .34, '#e8dcc8', 7, .05), (-.24, -.08, .28, .19, '#f0bc4c', '#ffd87a', -.24, -.05, .34, '#e8dcc8', 7, .05), (.02, -.28, .15, .11, '#f0bc4c', '#ffd87a', 0, -.1, .4, '#e8dcc8', 6, .05)], 556), dict(BLOOM, ao=.5))
def rimpad(r, seed, col='#2f7a5c', rim_='#b8cc54', up=.12, n=11):
    """a giant's lily leaf with its edge turned up, like a dish"""
    g = rng(seed); A = np.arange(n) / n * TAU + g.uniform(0, 6); q = r * g.uniform(.95, 1.04, n); ring = lambda k, z: np.stack([np.cos(A) * q * k, np.sin(A) * q * k, A * 0 + z], 1); p = np.concatenate([[[0, 0, .02]], ring(.55, .03), ring(.95, .035), ring(1.04, .035 + up * r)]); f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(2): f += [t for i in range(n) for t in ((1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n), (1 + j * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n))]
    s = Skin(p, f); s.c = np.array([sunny(C(col), .5)] + [C(col) if i % 2 else sunny(C(col), .35) for i in range(n)] + [C(col)] * n + [C(rim_)] * n); s.n = np.concatenate([np.broadcast_to(V(0, 0, 1), (1 + 2 * n, 3)), unit(ring(1, 1))]); s.w[:] = .06; s.k[:] = g.rand(); return s
def lily_a(): return fuse([at(rimpad(.52, 1), (-.22, .14, 0)), at(rimpad(.36, 2, '#3c8a58'), (.50, .30, .01)), at(rimpad(.28, 3, '#3a7a68'), (.40, -.36, 0)), at(pad(.18, 4, '#3c8a58', '#b8cc54'), (-.28, -.52, .0)), at(waterlily(.30, '#ffe88a', '#fff6c8', 4, .42, .08), (.02, -.20, .04)), at(waterlily(.15, '#fff0b0', '#fff6c8', 5, .42, .08), (-.62, -.30, .02))]), dict(ao=.4, low=.1, sun=.25, edge=.15)
MAKE['lily_a'] = lily_a
def lily_b():      # somebody sits here
    b = turn([(.02, -.05), (.07, .03), (.085, .12), (.05, .22), (0, .28)], 6, '#c07af0'); b.a = 1 - .7 * ss(.02, .22, b.p[:, 2]); b.w[:] = .2; return fuse([at(rimpad(.46, 5, '#3a7a6c', '#a8c860'), (.16, .10, 0)), at(pad(.30, 6, '#3c8a58', '#b8cc54'), (-.45, .20, .01)), at(pad(.24, 7, '#2f7a5c', '#a8c860'), (-.20, -.42, 0)), at(frog(1.05), (.14, .10, .04), (0, 0, -25)), at(b, (-.36, .22, .05)), at(waterlily(.19, '#d89cff', '#fff0b0', 6, .42, .08), (.48, -.34, .02))]), dict(ao=.4, low=.1, sun=.25, edge=.15)
MAKE['lily_b'] = lily_b
MAKE['fern_a'] = lambda: (fern(8, 1.15, .46, 561, ('#2a6260', '#7ca844', '#eee886'), (60, 78), (.55, .75), 6, 2, curlcol='#c8d85a', ca=.4), BLOOM)
# ---------------------------------------------------------------- stones, wood
def rk(L, seed): return stones(L, seed, STONE, MOSS, SLIGHT)
def small(x, y, h, r, i): return at(cap(h, r, ('#8a5ad0', '#e8a83c')[i % 2], '#d8d0ea', None, (GREEN, '#ffd87a')[i % 2], 6, (.1 * (-1) ** i, -.1), i, (1.1, .4)[i % 2], 1, .08, droop=.15), (x, y, 0))
def rock_a(): b = rk([((1.5, 1.2, 1.2), (0, 0), (6, -14, 0), 420, .62), ((.7, .6, .5), (.82, -.38), 40, 160, .6)], 571); return fuse([b, runes(b, [(-.18, .46)], .46, GREEN, .10, .16, seed=2), small(-.62, -.62, .30, .10, 0), small(-.80, -.50, .20, .075, 2), skirt(b, 7, 1, .32, TUFT), drape(b, 5, .3, 5, .3, 9, .14, down=.1)])
MAKE['rock_a'] = rock_a
def rock_b():      # two that lean their heads together, a light between them
    b = rk([((.8, .75, 1.9), (-.52, 0), (0, 15, 10), 330, .5), ((.75, .7, 1.6), (.52, .05), (0, -17, -20), 300, .55), ((.5, .45, .35), (.35, -.75), 20, 110, .6)], 574); return fuse([b, wisp((.0, -.10, .34), .14, VIOLET, .03, .2), skirt(b, 6, 2, .32, TUFT), small(-.72, -.55, .24, .11, 1)])
MAKE['rock_b'] = rock_b
def rock_c():      # flat, and a frog keeps court on it
    b = rk([((2.0, 1.5, .85), (0, 0), (0, 6, 0), 440, .66), ((.6, .5, .42), (-1.0, -.42), 60, 130, .6)], 577); p, n = onto(b)((.12, -.18, 9), (0, 0, -1)); return fuse([b, at(frog(1.45, '#8fd048'), p - V(0, 0, .02), (0, 0, -20)), skirt(b, 6, 3, .28, TUFT), small(.85, -.72, .24, .085, 0)])
MAKE['rock_c'] = rock_c
def boulder_a():      # a stone that sleeps: brows, a nose, two shut eyes, moss for hair
    f = Field((-2.1, -2.0, -.9), (2.1, 1.8, 3.2), .075); f.ell((0, .05, 1.0), (1.60, 1.35, 1.62), 0); f.ell((-1.15, -.1, .25), (.75, .8, .75), .2); f.ell((1.2, .1, .3), (.70, .8, .8), .2); f.limb((-.95, -.95, 1.72), (-.12, -1.30, 1.55), .24, .26, .15); f.limb((.95, -.95, 1.78), (.12, -1.30, 1.55), .24, .26, .15); f.limb((0, -1.18, 1.50), (.03, -1.62, .92), .16, .34, .12); f.ell((-.62, -1.10, .86), (.42, .26, .30), .15); f.ell((.66, -1.08, .86), (.42, .26, .30), .15); f.limb((-.62, -1.35, .30), (.62, -1.35, .32), .16, .16, .15); f.limb((-.55, -1.70, .50), (.55, -1.72, .52), .055, .055, .05, cut=True); f.halve(2, -.8, 1)
    f.push(lambda X, Y, Z: .05 * (fbm(X * 1.4, Y * 1.4, Z * 1.4) - .5) * 2); b = crisp(paint_(f.mesh(1050), STONE), 40); up = b.n[:, 2]; dye(b, SLIGHT, ss(.3, .9, up) * .6); q = noise(b.p[:, 0] * 1.4, b.p[:, 1] * 1.4, b.p[:, 2]); dye(b, MOSS, np.clip(ss(.4, .7, up + (q - .5) * .8 - .02) * ss(1.5, 1.85, b.p[:, 2]) + ss(.5, .75, q) * ss(.9, .0, b.p[:, 2]) * .8, 0, 1)); hit = onto(b); L = [b]
    for x in (-1, 1): Q = [hit((x * u, -9, 1.20 - .10 * math.sin(math.pi * (u - .28) / .55)), (0, 1, 0)) for u in np.linspace(.28, .83, 6)]; L.append(pipe([q[0] + q[1] * .015 for q in Q], [.015, .035, .04, .035, .012], 4, 6, '#3f3a78', ends=(None, None)))
    g = rng(3)
    for i in range(12): a = g.uniform(0, 360); r = g.uniform(.1, 1.0); q = hit(pol(a, 0, r) + V(0, .1, 9), (0, 0, -1)); L.append(blades(q[0], 4, .46, .08, TUFT, .9, 40 + i, .25)) if q is not None else None
    q = hit((.35, .1, 9), (0, 0, -1)); L += [at(cap(.42, .16, '#8a5ad0', '#d8d0ea', None, GREEN, 7, (.1, -.1), 3, 1.1, 1, .08, droop=.15), q[0]), at(cap(.28, .11, '#8a5ad0', '#d8d0ea', None, GREEN, 6, (.2, .1), 4, 1.1, 1, .08, droop=.15), q[0] + V(.22, .05, -.04)), small(-1.75, -.95, .40, .14, 0), small(-1.95, -.7, .26, .10, 2), skirt(b, 8, 5, .38, TUFT)]; return fuse(L)
MAKE['boulder_a'] = boulder_a
def log_a():      # half sunk, hollow; it is lit inside
    w = Wood2(581); w.limb([(-2.1, .1, .62), (-.8, -.06, .50), (.6, .05, .34), (2.1, -.08, .10)], [.56, .53, .48, .40], n=10); w.crook((.3, 0, .7), 70, 64, 1.5, .17, 3, 1, 3, 30, 0, .3); w.limb([(-1.3, -.2, .5), (-1.55, -.75, .25), (-1.6, -1.05, -.2)], [.16, .12, .07], .1, 5); w.limb([(-2.9, .12, .66), (-1.0, 0, .54)], [.41, .36], .02, 6, cut=True); b = w.skin(640, PALE, PLIGHT, PDARK, .048, gnarl=0, moss=MOSS, mossy=.9); glow(b, GREEN, .16, ss(.46, .36, np.hypot(b.p[:, 1] - .1, b.p[:, 2] - .60)) * ss(-.8, -1.2, b.p[:, 0])); hit = onto(b); M = [at(cap(h, r, ('#8a5ad0', '#a070e0')[i % 2], '#d8d0ea', None, GREEN, 7, (.06 * i, -.1), i, 1.1, 1, .08, droop=.15), hit((x, y, 5), (0, 0, -1))[0]) for i, (x, y, h, r) in enumerate(((-.55, -.05, .40, .14), (-.28, .10, .28, .10), (-.80, .08, .22, .085)))]
    return fuse([b, wisp((-1.85, .05, .62), .17, GREEN, .03, .2), M, fungi(b, 6, .25, .7, .22, 581, (GOLD,), centre=(.2, 0), arc=(255, 285)), drape(b, 7, .4, 9, .5, 3, .16, down=.2), skirt(b, 7, 7, .34, TUFT, arc=(185, 355))])
MAKE['log_a'] = log_a
def stump_a():      # a witch has sat here
    w = Wood2(585); w.limb([(0, 0, -.1), (0, 0, .3), (.03, 0, 1.3)], [.66, .58, .54], n=6); w.roots(7, .66, 1.1, 585, h=.6, down=.4, thick=.42); b = w.skin(480, PALE, PLIGHT, PDARK, .045, gnarl=.10, moss=MOSS, mossy=.6); b.p[:, 2] = np.where(b.p[:, 2] > .70, .70 + (b.p[:, 2] - .70) * .02 + .08 * b.p[:, 0], b.p[:, 2]); b.normals(); b = crisp(b, 50); t = at(ends_of(0, .51, 5, '#d8c4a4', '#8a7098', 11), (0, 0, .735), (0, -4.6, 0)); c = [at(candle(h, r, f), (x, y, .74 + .08 * x)) for x, y, h, r, f in ((-.18, .12, .30, .062, GOLD), (.08, .24, .20, .055, GOLD), (.24, -.02, .13, .06, GOLD))]; k = ball((-.02, -.20, .84), (.115, .13, .11), 'bone', 8, 5); kj = ball((-.02, -.29, .78), (.07, .07, .05), 'bone', 6, 4); ey = [ball((-.02 + x, -.315, .845), (.032, .02, .036), '#c07aff', 5, 3) for x in (-.045, .045)]; [glow(e, VIOLET, .06) for e in ey]
    s = fuse([b, t, c, k, kj, ey, small(-.72, -.42, .28, .10, 0), small(-.55, -.62, .18, .07, 2), skirt(b, 6, 8, .28, TUFT)]); return s
MAKE['stump_a'] = stump_a
def mound_a():      # a troll's front door
    f = Field((-2.7, -2.4, -.9), (2.7, 2.4, 2.5), .09); f.ell((0, .25, .05), (2.35, 1.95, 1.95), 0); f.ell((-1.35, -.2, .0), (1.1, 1.2, .95), .3); f.ell((1.4, .1, -.1), (1.1, 1.2, 1.05), .3); f.limb((0, -2.6, .45), (0, -1.0, .55), .52, .50, .08, cut=True); f.halve(2, -.6, 1); f.push(lambda X, Y, Z: .09 * (fbm(X, Y, Z) - .5) * 2); b = crisp(paint_(f.mesh(640), '#5c9a48'), 60); z = b.p[:, 2]; b.c = mix('#3a6a5c', '#8ab444', ss(-.2, 1.5, z)); dye(b, '#c8d85a', ss(.55, 1, b.n[:, 2]) * ss(.9, 1.7, z) * .7); hole = ss(.70, .50, np.hypot(b.p[:, 0], b.p[:, 2] - .5)) * ss(-1.75, -1.35, b.p[:, 1]) * (b.p[:, 1] < -.5); dye(b, '#3a2f6a', hole); glow(b, '#7ac850', .35, hole * ss(-1.6, -.9, b.p[:, 1]))
    st = [brick((-.72, -1.72, .42), (.46, .50, 1.5), (0, 4, 8), 1, STONE, SLIGHT, MOSS, .5), brick((.74, -1.70, .40), (.44, .52, 1.45), (0, -5, -8), 2, STONE, SLIGHT, MOSS, .5), brick((.02, -1.74, 1.30), (2.1, .62, .42), (4, 3, 0), 3, STONE, SLIGHT, MOSS, .75), rock((.8, .7, .5), 4, STONE, 110, 8, .08, MOSS, .6)]; st[3] = at(st[3], (1.55, -1.75, -.05)); hit = onto(fuse([b] + st[:3])); T = []; g = rng(8)
    for i in range(17): a = g.uniform(0, 360); r = 2.0 * math.sqrt(g.uniform(.0, .85)); q = hit(pol(a, 0, r) + V(0, .25, 9), (0, 0, -1)); T.append(blades(q[0], 4, .40, .08, TUFT, .7, i, .25)) if q is not None else None
    sk = at(fuse([ball((0, 0, .20), (.21, .24, .20), 'bone', 8, 5), ball((0, -.17, .08), (.13, .12, .09), 'bone', 6, 4)] + [ball((x, -.215, .20), (.06, .035, .065), '#4a3a78', 5, 3) for x in (-.085, .085)] + [horn([(x * .17, 0, .30), (x * .38, .02, .36), (x * .46, -.04, .58)], .06, 5, 'bone', 5) for x in (1, -1)]), (.02, -1.72, 1.46), (0, 4, 6), 1.25); return fuse([b, st, T, sk, wisp((0, -1.35, .55), .15, GREEN, .03, .2), drape(fuse(st[2:3]), 5, .5, 3, .8, 3, .13, down=.3), skirt(b, 9, 5, .36, TUFT)])
MAKE['mound_a'] = mound_a
# ---------------------------------------------------------------- the drowned graves
def slabbed(o, thick, seed, bevel=.05, detail=1, lean=(0, 0, 0), z=0.0, much=.45, bulge=.03, col=None):
    """a headstone cut from an outline (x, z), old and mossy"""
    s = slab(o, thick, bevel, col or STONE, bulge, True, detail); s = wobble(s, .018, 2.2, seed); s = crisp(at(s, (0, 0, z), lean), 38); up = s.n[:, 2]; dye(s, SLIGHT, ss(.3, .9, up) * .7); dye(s, tone(C(STONE), .86, 1.1, -10), ss(.55, .75, noise(s.p[:, 0] * 2.3 + seed, s.p[:, 1] * 2, s.p[:, 2] * 2.3)) * .6); q = noise(s.p[:, 0] * 2.4 + seed, s.p[:, 1] * 2.4, s.p[:, 2] * 1.8); dye(s, MOSS, np.clip(ss(.42, .70, up + (q - .5) * .9 + much - .5) + ss(.45, .7, q) * ss(.55, .0, s.p[:, 2]), 0, 1)); return s
def arc_(cx, cz, r, a0, a1, n): return [(cx + math.cos(math.radians(a)) * r, cz + math.sin(math.radians(a)) * r) for a in np.linspace(a0, a1, n)]
def grave_a(): b = slabbed([(-.42, -.6), (.42, -.6), (.44, .72)] + arc_(0, .72, .44, 12, 168, 7) + [(-.44, .72)], .22, 591, lean=(-9, 5, 6)); return fuse([b, runes(b, [(-.02, .80)], .38, GREEN, .08, .15, seed=3), rock_step((0, -.12, 0), 5), small(.48, -.36, .24, .085, 0), skirt(b, 6, 1, .30, TUFT, [head('star', .10, '#e8d8ff', 'amber', 1, n=5)], 3, (180, 380))])
def rock_step(p, seed): return at(rock((1.15, .62, .26), seed, STONE, 110, 7, .06, MOSS, .5, .4, light=SLIGHT), p)
MAKE['grave_a'] = grave_a
def grave_b():      # a wheel and four arms, a wreath hung on it
    A = []; r0, r1 = .20, .36
    b = slabbed([(-.17, -.6), (.17, -.6), (.13, .56), (.42, .60), (.42, .86), (.13, .88), (.15, 1.20), (-.15, 1.20), (-.13, .88), (-.42, .86), (-.42, .60), (-.13, .56)], .20, 593, .035, 1, (5, -7, -8)); t = np.arange(12) / 12 * TAU; ring = lambda r, y: np.stack([np.cos(t) * r, t * 0 + y, .73 + np.sin(t) * r], 1); w = loft([ring(.27, -.07), ring(.36, -.07), ring(.36, .07), ring(.27, .07), ring(.27, -.07)], STONE, (None, None)); w = crisp(at(w, (0, 0, 0), (5, -7, -8)), 35); dye(w, MOSS, ss(.2, .8, w.n[:, 2]) * .8); c = at(ball((0, -.12, .73), (.085, .05, .085), VIOLET, 6, 4), (0, 0, 0), (5, -7, -8)); c.a[:] = .08; L = [b, w, c, rock_step((0, -.05, 0), 6)]; g = rng(4)
    for i in range(13): a = i / 13 * TAU; p = at(Skin(np.array([[math.cos(a) * .24 - .02, -.17, .52 + math.sin(a) * .22]]), np.zeros((0, 3), int)), (0, 0, 0), (5, -7, -8)).p[0]; L.append(kites([p], [V(-math.sin(a) + .5 * math.cos(a) * (-1) ** i, -.25, math.cos(a) + .5 * math.sin(a) * (-1) ** i)], [(0, -1, .4)], .13, .19, '#2f7a56', '#a8cc58', .5, .15, .1)); L += [at(head('star', .075, ('#f0dcff', '#ffe08a')[i % 2], 'amber', i, n=5), p + V(0, -.04, 0), (80, 0, 0))] if i % 4 == 1 else []
    return fuse(L + [skirt(b, 5, 2, .30, TUFT)])
MAKE['grave_b'] = grave_b
def grave_c():      # broken; its head has slipped down and leans on its own foot
    lo = slabbed([(-.45, -.6), (.45, -.6), (.44, .34), (.18, .52), (.02, .42), (-.20, .62), (-.44, .56)], .24, 595, lean=(-6, -4, 4)); hi = slabbed([(-.44, -.05), (-.20, .03), (.02, -.17), (.18, -.07), (.44, -.24), (.45, .06), (.30, .34), (0, .44), (-.30, .36), (-.45, .10)], .22, 596); hi = at(hi, (.30, -.46, .26), (-38, 24, 10)); b = fuse([lo, hi]); r = crack(lo, [(-.26, .02), (-.12, .18), (-.20, .32), (-.02, .44)], .045, GREEN, .08); return fuse([b, r, small(-.55, -.32, .30, .11, 0), small(-.72, -.20, .20, .08, 2), rock_step((-.1, .05, 0), 7), at(frog(.8, '#a8c84a'), (-.12, .0, .53), (0, 0, 30)), skirt(b, 6, 3, .30, TUFT)])
MAKE['grave_c'] = grave_c
def grave_d():      # an obelisk no higher than a child, a lamp somebody still fills
    b = fuse([brick((0, 0, -.05), (.86, .80, .56), (0, 4, 8), 1, STONE, SLIGHT, MOSS, .55), brick((.02, 0, .68), (.46, .44, 1.02), (3, 7, 8), 2, STONE, SLIGHT, MOSS, .4, top=.68)]); t = loft(np.array([[(x * .165, y * .16, 0) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))]]) if 0 else np.array([[(x * k, y * k, z) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for k, z in ((.155, -.02), (.19, .05), (.02, .24))]), STONE); t = crisp(at(t, (.08, -.03, 1.17), (3, 7, 8)), 30); dye(t, MOSS, .5); h = pipe([(.30, .0, .16), (.62, -.05, .30), (.60, -.05, 1.10), (.46, -.06, 1.26), (.30, -.08, 1.20)], [.032, .03, .028, .022], 5, 9, '#7a6a98', ends=(None, 'round')); return fuse([b, t, runes(b, [(.03, .74)], .32, VIOLET, .08, .16, seed=8), h, at(lantern(GOLD, .85), (.31, -.08, 1.20), (0, 0, 20)), at(candle(.16, .045, GOLD), (-.26, -.24, .22)), skirt(b, 6, 4, .28, TUFT)])
MAKE['grave_d'] = grave_d
def tomb_a():      # a small house for one, sunk on its left knee; its door stands ajar and it is not dark inside
    M = R(-3, -8, 0); L = []; B = lambda c, z, r=(0, 0, 0), s=0, m=.4, **kw: L.append(brick(c, z, r, s, STONE, SLIGHT, MOSS, m, **kw)); g = rng(6)
    for x in (-1, 1):
        for i in range(3): B((x * .98, .28, .22 + i * .52), (.36, 2.0, .50), (0, 0, 0), 10 + i + x, .35)
        B((x * .72, -.86, .78), (.34, .34, 1.52), (0, 0, 0), 20 + x, .3); B((x * .72, -.86, 1.58), (.46, .46, .16), (0, 0, 3 * x), 22 + x, .3)
    B((0, 1.2, .74), (1.8, .3, 1.55), s=30); B((0, 0, -.32), (2.7, 3.0, .60), s=31, m=.7); B((0, -1.62, -.40), (1.7, .55, .60), s=32, m=.7); B((0, -.86, 1.80), (2.20, .52, .28), s=33, m=.5)
    b1 = slab([(-1.22, 0), (1.22, 0), (0, .74)], .50, .05, STONE, .02, True, 1); b1 = crisp(at(b1, (0, -.80, 1.93)), 35); dye(b1, SLIGHT, ss(.2, .8, b1.n[:, 2]) * .6); L.append(b1); sun_ = at(turn([(.15, 0), (.15, .05), (0, .08)], 8, VIOLET), (0, -1.06, 2.17), (90, 0, 0)); sun_.a[:] = .08; L.append(sun_)
    for sd in (-1, 1):
        for i in range(3): p = V(sd * (.66), -.55 + i * .74 + .1, 2.32); L.append(brick(p, (1.62, .76, .20), (2 * (i - 1), sd * 31, 0), 40 + i * 2 + sd, STONE, SLIGHT, MOSS, .82, bevel=.05, wob=.03))
    dk = box((1.62, .1, 1.62), .01, '#2f2a62', at_=(0, -.18, .78)); glow(dk, GREEN, .10, ss(1.0, .2, np.hypot(dk.p[:, 0], dk.p[:, 2] - .7))); fl = kites([(0, -.30, .02)], [(0, -1, 0)], [(0, 0, 1)], 1.1, 1.5, GREEN, '#5a8a5a', .6, 0, 0); fl.a[:] = .5; dr = brick((.34, -.92, .74), (.92, .14, 1.42), (0, 0, 52), 50, tone(C(STONE), .9), SLIGHT, MOSS, .3, bevel=.03, wob=.02); L += [dk, dr, wisp((-.18, -.72, .85), .17, GREEN, .03, .2)]
    s = at(fuse(L), (0, 0, -.10), M); hit = onto(s); v = drape(s, 9, .8, 6, 1.3, 9, .18, down=.2, where=lambda p: p[:, 1] < -.6); T = [blades(hit((x, y, 9), (0, 0, -1))[0], 4, .34, .07, TUFT, .7, i, .18) for i, (x, y) in enumerate(((-.7, .2), (.2, .6), (-.3, -.3), (.8, .1), (-.9, .9)))]; return fuse([s, v, T, ivy(s, [(1.05, .2), (1.0, .9), (.85, 1.5), (1.1, 1.9)], 5, .28), skirt(s, 10, 6, .38, TUFT)])
MAKE['tomb_a'] = tomb_a
def ruin_arch_a():      # the window of a drowned church; what is left of the glass still shines
    L = []; col = STONE; k = dict(col=col, light=SLIGHT, moss=MOSS)
    for sd, n in ((-1, 5), (1, 4)):
        for i in range(n): z = -.30 + i * .62; L.append(brick((sd * 1.62 + .02 * (-1) ** i, 0, z), (.72 - .02 * i, .80, .61), (0, 0, 4 * (-1) ** i), 100 + i * 3 + sd, much=.4, **k)); L.append(brick((sd * 1.18, -.02, z), (.22, .44, .60), (0, 0, 3), 130 + i + sd * 9, much=.2, **k)) if i < 4 else None
        L.append(brick((sd * 1.66, -.05, -.62), (1.12, 1.15, .62), (0, 0, 5 * sd), 150 + sd, much=.6, **k)); L.append(brick((sd * 1.60, 0, 2.45), (.95, .95, .24), (0, 0, 2 * sd), 152 + sd, much=.5, **k))
    L.append(vault(2.5, 2.56, .62, .76, 12, col, 161, .85, (7, 8), SLIGHT, MOSS, .5)); L.append(brick((2.6, -.6, .05), (.85, .7, .6), (14, 22, 30), 170, much=.7, **k)); L.append(brick((2.0, -1.15, -.08), (.6, .55, .5), (0, -14, 60), 171, much=.7, **k)); b = fuse(L); g = rng(3); T = []
    for x in (-.62, 0, .62): top = 2.5 + (1.75, 2.55, 1.3)[int((x + .62) / .62 + .5)] * (.45 if x > .3 else 1); T.append(pipe([(x, 0, -.4), (x, 0, top * .6), (x, 0, top)], [.075, .06, .055], 5, 3, dusky(C(STONE), .2), ends=(None, 'round')))
    P = [((-.32, 0, .75), (.26, .72)), ((-.31, 0, 2.2), (.25, .62)), ((.31, 0, 1.4), (.24, .60)), ((-.92, 0, 1.4), (.18, .75)), ((-.30, 0, 3.6), (.20, .52))]      # panes
    for i, (c, (a, h)) in enumerate(P): o = [(-a, -h), (a, -h * g.uniform(.6, 1)), (a, h * g.uniform(.2, .8)), (a * .2, h), (-a, h * g.uniform(.4, .9))]; s = slab(o, .035, .006, (GREEN, GOLD, VIOLET, '#6fe0d0', VIOLET)[i]); s.a[:] = .22; T.append(at(s, c))
    s = at(fuse([b] + T), (0, 0, -.12), (0, 5, 0)); hit = onto(s); return fuse([s, drape(s, 14, 1.5, 7, 2.2, 9, .20, lights=.3, light=GREEN, down=.0), ivy(s, [(-1.75, .1), (-1.6, 1.0), (-1.8, 1.9), (-1.6, 2.9), (-1.3, 3.8)], 5, .36), skirt(s, 9, 6, .40, TUFT), at(crow(1.5), hit((-1.0, 0, 9), (0, 0, -1))[0], (0, 0, 40))])
MAKE['ruin_arch_a'] = ruin_arch_a
def ruin_column_a():
    c = column(3.2, .52, 181, STONE, SLIGHT, 8, 4, .7, 0, .86, .12, MOSS, .45, True, True); c = at(c, (0, 0, -.05), (4, 9, 0)); r = fuse([brick((-.95, -.55, .0), (.7, .6, .55), (12, 10, 20), 5, STONE, SLIGHT, MOSS, .7), at(column(.8, .38, 184, STONE, SLIGHT, 8, 1, 0, .4, .95, 0, MOSS, .5, False), (1.15, -.45, .22), (0, 84, 24))]); b = fuse([c, r]); P = [(.45 * math.sin(t * 5.2) * (1 - t * .15) + .5 * t, .1 + t * 3.2) for t in np.linspace(0, 1, 9)]; hit = onto(b); L = []; g = rng(2)
    for i in range(24): t = i / 23; a = 200 + t * 560; z = .15 + t * 3.2; q = hit(V(.52 * z / 3.4, 0, z) + pol(a, 0, 4), -pol(a)); L.append(kites([q[0] + q[1] * .05], [V(*(np.cross(q[1], (0, 0, 1)) * (-1) ** i * .8)) + V(0, 0, .5 - (i % 3) * .4)], [unit(q[1] + [0, 0, .3])], .30, .36, '#1f6a5c', '#8ccf58', .45, .15, .3, .1, .3, .3)) if q is not None and np.hypot(*(q[0] - V(.52 * z / 3.4, 0, z))[:2]) < .8 else None
    return fuse([b, L, wisp((.62, 0, 4.32), .20, GREEN, .03, .4), drape(b, 7, .9, 3, 2.9, 9, .18, down=.0), skirt(b, 8, 3, .36, TUFT)])
MAKE['ruin_column_a'] = ruin_column_a
if __name__ == '__main__': run2('mistveil', MAKE)
