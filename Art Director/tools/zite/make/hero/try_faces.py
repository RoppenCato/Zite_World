"""faces to look at: try_faces.py m|f out.glb [numbers]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heads import *
a = args(); sex, out = a[0], a[1]; N = [int(x) for x in (a[2] if len(a) > 2 else '1234')]; m = hero(sex); s, W = flesh(sex); m.add('body', finish(s), W)
for i in N:
    h = head(sex, i); print(i, {k: len(h[k].f) for k in ('face', 'eyes', 'iris', 'brows')})
    for k in ('face', 'eyes', 'iris', 'brows'): m.add('%s_%d' % (k, i), h[k], 'Head')
m.lend('idle'); m.save(out)
