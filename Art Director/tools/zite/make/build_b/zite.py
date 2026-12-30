"""The Zite, the wonder of the world: 150 m, nought at its lower tip. A lily of crystals grown from one root; its spire is broken off and hangs above, and in the wound shines what is left of the heart.
Meshes: crystal, heart (the core, and cracks of light down the root), ring_a (a band of signs about the spire, nought in its middle at 106 m), ring_b (a circle of gold signs lying aslant, nought at 30 m), shards (nought at 0): turn each round its own upright axis.
    bl.py zite.py out.glb        (a needle in a crown and a crystal riven in two were tried as well: this outline was the strongest, from afar and from beneath)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gems import *
from mathutils.bvhtree import BVHTree
H = 150.0; STOPS = [(0, '#4413b4'), (.16, '#6a24e6'), (.36, '#7a4dff'), (.52, '#4668f6'), (.70, '#1f90e6'), (.86, '#0fb6cc'), (1, '#28e8c0')]
def tilt(F, p, d, z0=0.0): M = aim(d); return [(q - [0, 0, z0]) @ M.T + np.asarray(p, float) for q in F]
def out(a, k): t, k = math.radians(a), math.radians(k); return V(math.cos(t) * math.sin(k), math.sin(t) * math.sin(k), math.cos(k))
def rings(ra, za, rb, zb, tb=16):
    g = rng(8); A = [hoop(ra, .8, 1.3, 84, '#1fe6d2', .05, 5.2), hoop(ra, .8, 1.3, 84, '#1fe6d2', .05, -5.2), hoop(ra + 3, .6, .6, 72, '#38a8ff', .1, 0)]; n = 20
    for i in range(n): A.append(at(at(sign(i * 7 % 10, 6.8, .15, .12, '#2ff2da', .04), (0, 0, -3.4)), R(0, 0, i / n * 360) @ V(0, -ra, 0), (0, 0, i / n * 360)))
    for i in range(6): q = facets(needle(21, 2.6, 5, .4, .4, seed=i), glass([(0, '#7a35f0'), (.5, '#3a7cf5'), (1, '#20dcd0')], 21, seed=i), .35, .35, .15); A.append(at(q, R(0, 0, i * 60 + 9) @ V(0, -ra, 0) - V(0, 0, 10.5)))
    B = [hoop(rb, 1.5, 1.5, 96, '#ffb52a', .04), hoop(rb - 10.5, 1.0, 1.2, 84, '#ff9a3a', .06)]; n = 24
    for i in range(n): B.append(at(at(at(sign((i * 3 + 1) % 10, 6.6, .16, .12, '#ffc53d', .03), (0, 0, -3.3)), (0, 0, 0), (90, 0, 0)), R(0, 0, i / n * 360) @ V(0, -rb + 5.3, 0), (0, 0, i / n * 360)))
    for i in range(4): B.append(hoop(rb + 5, 1.2, 1.1, 14, '#ff8e4a', .08, 0, (i * 90 + 10, i * 90 + 66)))
    for i in range(8): a = i * 45 + 22.5; q = facets(needle(11, 1.9, 4, .45, .45, seed=i + 40), glass([(0, '#ff8a3a'), (1, '#ffd24a')], 11, seed=i), .25, .25, .1); B.append(at(at(q, (0, 0, -5.5)), R(0, 0, a) @ V(0, -rb - 1, 0)))
    return (fuse(A), (0, 0, za)), (at(fuse(B), (0, 0, 0), (tb, 0, 0)), (0, 0, zb))
def skin_(F, seed, hot=(0, 0, 66), a=.62, sub=1, edge=1.0, hk=.62, hotr=24): z = np.concatenate(F)[:, 2]; return facets(F, glass(STOPS, H, seed=seed * 3.1, hot=hot, hotr=hotr, hk=hk), min(edge, np.ptp(z) * .012 + .22), a, .34, seed=seed, sub=sub)
def shards():
    g = rng(3); L = []
    for i in range(26):
        a = i * 137.5 + g.uniform(-20, 20); near = i % 3 == 0; z = g.uniform(54, 74) if near else lerp(26, 146, (i + .5) / 26) + g.uniform(-6, 6); r = g.uniform(24, 32) if near else g.uniform(22, 30) if z > 118 else g.uniform(46, 62); h = 9 * g.choice([.5, .8, 1.2, 2.0], p=[.3, .3, .25, .15]) * g.uniform(.8, 1.25); F = needle(h, h * g.uniform(.16, .27), g.randint(4, 7), .35, .4, seed=30 + i, skew=.22, cuts=1); t = math.radians(a)
        q = facets(F, glass(STOPS, H, z0=-(z - h / 2), seed=i, var=.2), h * .045, .52, .25, seed=i); L.append(at(at(q, (0, 0, -h / 2)), (math.cos(t) * r, math.sin(t) * r, z), (g.uniform(-28, 28), g.uniform(-28, 28), a)))
    return fuse(L)
def main():
    g = rng(6); L = []; k = 0
    # the root: a stout crystal, broken off aslant
    root = needle(112, 14.5, 7, .4, .50, .62, 9, cuts=2); root = cutout(planes_of(root) + [(unit((.25, .1, 1)), 55), (unit((-.5, .35, 1)), 57), (unit((.1, -.55, 1)), 56)], 600); L.append(skin_(root, 1, sub=2))
    # the spire, torn from it, hanging above the light
    sp = needle(93, 17, 7, .52, .26, .36, 23, skew=.14, cuts=3); L.append(skin_(tilt(sp, (0, 0, 57), out(40, 1.6)), 2, sub=2, edge=1.2))
    for i, (a, h, r) in enumerate(((20, 44, 4.4), (150, 56, 5.0), (265, 36, 4.0))): L.append(skin_(tilt(needle(h, r, 6, .4, .4, .5, 90 + i), out(a, 90) * 15.5 + V(0, 0, 80 + i * 5), out(a, 7), h * .3), 40 + i))
    # the lily's leaves
    for j, (m, h, tl, r) in enumerate(((5, 88, 15, 8.0), (6, 66, 29, 6.6), (7, 44, 46, 5.0))):
        for i in range(m): a = (i + j * .5) / m * 360 + g.uniform(-10, 10); hh = h * g.uniform(.84, 1.14); k += 1; L.append(skin_(tilt(needle(hh, r * g.uniform(.85, 1.15), 6, .36, .55, .60, 50 + j * 10 + i), out(a, 90) * 3 + V(0, 0, 15 + j * 7), out(a, tl + g.uniform(-4, 4))), 3 + k, sub=2 if j == 0 else 1))
    crys = fuse(L); T = BVHTree.FromPolygons(crys.p.tolist(), crys.f.tolist())
    # the heart, and the cracks of light that run down from it
    core = facets(needle(44, 12.5, 8, .42, .42, .5, 3, cuts=3), glass([(0, '#ff9a4a'), (.5, '#ffd75a'), (1, '#ff9ad0')], 44, seed=3, var=.10), .5, .03, .0, seed=3, sub=2); Q = [at(core, (0, 0, 44))]
    for i in range(6): a = i * 60 + 20; Q.append(at(facets(needle(20, 2.8, 5, .4, .4, seed=60 + i), glass([(0, '#ff8a4a'), (1, '#ffd24a')], 20, seed=i, var=.1), .3, .03, 0.0), out(a, 90) * 5 + V(0, 0, 58), aim(out(a, 52))))
    for i in range(9):
        a = i * 40 + g.uniform(-10, 10); z = g.uniform(50, 60); P = []; zz = g.uniform(7, 24); st = 1
        while z > zz:      # down the root in a zigzag
            t = math.radians(a); d = V(math.cos(t), math.sin(t), 0); h = T.ray_cast(Vector(d * 60 + V(0, 0, z)), Vector(-d))
            if h[0] is None: break
            P.append(np.array(h[0]) + d * .12); z -= g.uniform(3.2, 6.5); a += st * g.uniform(5, 13); st = -st
        for u, v in zip(P[:-1], P[1:]):
            if np.linalg.norm(u - v) < 11: Q.append(lick(u, v, .95 if i % 3 == 0 else .6))
    ra, rb = rings(35, 106, 38, 30); S = {'crystal': crys, 'heart': fuse(Q), 'ring_a': ra, 'ring_b': rb, 'shards': shards()}
    still(args()[0], S); print('  ', {k: len((s[0] if isinstance(s, tuple) else s).f) for k, s in S.items()})
def lick(a, b, r):
    """a splinter of light lying in a crack from a to b"""
    s = pipe([a, b], [r, r * .8], 4, 1, '#ffb63c', ends=('tip', 'tip')); s = s.facet(); s.normals(); s.a = np.full(len(s.p), .03); return s
main()
