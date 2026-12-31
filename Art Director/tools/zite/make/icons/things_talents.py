"""Things for the icons of Robin's new talents (2026-12-31): the warrior in his whirl, a wild phoenix. See studio.py."""
from studio import *
from things_arms import *
from things_fig import fig, held
@thing(view=(-14, 38), fin=False)
def fig_storm():
    """a great axe coming round at whoever looks, seen from above"""
    return fig('z:swing_2h_a', .43, hold=held(headsman_axe, 1.35, .12), helm='horned', cape=(.45, .55, .10))
@thing(view=(-64, 10), fin=False)
def bird_fire():
    """a wild phoenix stooping: its head low before it (-y), wings thrown up, its tail streaming behind"""
    f = Field((-.4, -1.0, -.6), (.4, .9, .6), .014); f.ell((0, 0, 0), (.17, .34, .18), 0, R(-14, 0, 0)); f.chain([(0, -.22, -.02), (0, -.44, .02), (0, -.60, -.06)], [.14, .085, .075], .06); f.ell((0, -.66, -.09), (.085, .11, .085), .03); f.limb((0, .22, .06), (0, .50, .16), .10, .04, .06)
    b = blob(f, 2600, '#ff7a1a', 1); ramp(b, [(-.75, '#ffe27a'), (-.35, '#ff9a22'), (.45, '#f0340c')], axis=1); L = [glow(b, None, .35)]
    L.append(glow(horn([(0, -.73, -.09), (0, -.83, -.12), (0, -.88, -.20)], .045, 8, '#fff0b0', 9), None, .3)); L += [ball((.070 * x, -.70, -.065), (.018, .026, .026), '#2a0408', 10, 7) for x in (1, -1)]
    for i, (y, z, a) in enumerate(((-.62, .02, .30), (-.58, .02, .24), (-.54, .01, .19))): L.append(glow(lock([(0, y, z - .02), (0, y + a * .4, z + a * .55), (0, y + a * 1.3, z + a * .75)], [.05, .06, .008], [.03, .03, .006], (1, 0, 0), '#ff5a12', '#ffe27a', 6), None, .3))
    for x in (1, -1):      # the wings: an arm up and out, feathers fanned from its tip to the back
        A = np.array([(.12 * x, -.10, .08), (.34 * x, -.20, .34), (.50 * x, -.10, .62), (.58 * x, .02, .74)]); L.append(glow(pipe(A, [.085, .070, .050, .030], 8, 12, '#ff6a14'), None, .35))
        for i in range(11):
            u = i / 10; o = spline(A, .10 + .88 * u); d = unit(V(x * (.10 + .55 * u), .95 - .55 * u, .05 + 1.0 * u)); l = .42 + .50 * math.sin(.5 + u * 1.9); w = .085 + .02 * u; L.append(glow(lock([o, o + d * l * .45 + V(0, 0, .02), o + d * l * .8 + V(0, .03, .01), o + d * l + V(0, .08, .02)], [w * .6, w, w * .8, .01], [.03, .022, .016, .006], (x, -.35, .1), '#f03a0a' if i % 2 else '#ff6a14', '#ffd86a', 7), None, .28))
        for i in range(7): u = i / 6; o = spline(A, .08 + .75 * u) + V(.02 * x, -.03, .0); d = unit(V(x * (.10 + .5 * u), .85 - .5 * u, .1 + .8 * u)); L.append(glow(lock([o, o + d * .16, o + d * .30], [.07, .085, .01], [.035, .03, .006], (x, -.35, .1), '#ffb02a', '#fff2b0', 5), None, .22))
    for i in range(7):      # the tail: long ribbons
        k = (i - 3) / 3; l = 1.05 - .25 * abs(k); L.append(glow(lock([(k * .05, .42, .14), (k * .20, .42 + l * .35, .20 + .05 * (i % 2)), (k * .36, .42 + l * .7, .12 + .10 * (i % 3) / 2), (k * .44, .42 + l, .24 - .08 * (i % 2))], [.05, .085, .09, .012], [.03, .024, .018, .006], (.2, 0, 1), '#f0340c' if i % 2 else '#ff7a1a', '#ffe88a', 9), None, .26))
    return L
