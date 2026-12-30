"""The example of growing things: sunblossom oak, blossom tree, poplar, daisies, crystal, mushroom."""
from zw import *
O = args()[0]
def tree(name, w, h, th, kind, cols, seed, r=.45, n=1300, size=.62, bark='bark', blossom=None, share=0, lean=.3, **kw):
    g = rng(seed); top = V(g.uniform(-1, 1) * lean, g.uniform(-1, 1) * lean, th); t = trunk([(0, 0, 0), top * .35 + V(g.uniform(-.2, .2), g.uniform(-.2, .2), 0), top * .7, top + V(0, 0, h * .25)], [r, r * .72, r * .60, r * .40], 11, bark, seed); C_ = canopy(w, h, kind, seed, z=th - h * .08); C_ = [(q[0] + top[0], q[1] + top[1], *q[2:]) for q in C_]
    br = [branch(top * .82, (q[0] - top[0], q[1] - top[1], (q[2] - th * .82)), np.linalg.norm(np.array(q[:3]) - top * .82) * .75, r * .30, bark, .1, seed + i) for i, q in enumerate(C_[1:6])]
    still(O + '/%s.glb' % name, finish(fuse([t, br, crown(C_, cols, n, size, seed, blossom=blossom, share=share, **kw)])))
tree('oak', 7.5, 5.4, 4.0, 'round', ('leafdark', 'leaf', 'leaf2'), 3)
tree('blossom', 5.6, 3.8, 3.0, 'dome', ('#c65a9c', 'pink', '#ffd0e2'), 5, r=.30, n=1200, size=.42, bark='barkviolet')
tree('poplar', 3.0, 10.5, 2.2, 'tall', ('#2c8a66', 'leaf', 'lime'), 7, r=.30, n=1200, size=.55, bark='birch', lean=.1)
tree('moontree', 7.5, 6.0, 5.0, 'layers', ('#1f6a8c', 'teal', '#7ff0d8'), 9, r=.42, n=1200, size=.6, bark='barkviolet')
g = rng(4); L = []
for i in range(9): c, tp = (('white', 'cream'), ('#ffd8ea', 'white'))[i % 2]; L.append(at(flower(g.uniform(.32, .55), petals(8, .085, .055, c, 12, 'amber', None, .42, seed=i), seed=i, yaw=g.uniform(0, 360)), (g.normal() * .28, g.normal() * .28, 0)))
still(O + '/daisy.glb', finish(fuse(L + [tufts((0, 0, 0), 14, .26, .035, seed=3, spread=.4)])))
still(O + '/tulip.glb', finish(fuse([at(flower(g.uniform(.35, .5), petals(6, .12, .085, c, 66, 'yellow', sunny(C(c)), .30, seed=i), .1, 10, seed=i, yaw=i * 77), (g.normal() * .22, g.normal() * .22, 0)) for i, c in enumerate(('red', 'yellow', 'rose', 'red', 'orange', 'rose'))])))
still(O + '/crystal.glb', finish(fuse([crystals(7, 2.6, .42, 'pink', .55, 3, cols=['pink', 'magenta', 'violet']), rock((1.6, 1.4, .6), 5, 'violetstone', 400, moss='moss')])))
still(O + '/shroom.glb', finish(fuse([mushroom(.5, .32), at(mushroom(.34, .2, seed=3), (.3, .1, 0)), at(mushroom(.25, .15, 'coral', seed=4), (-.25, -.15, 0))])))
