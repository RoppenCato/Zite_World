"""try_hair.py m|f out.glb hairs faces beards"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hair import *; from under import under; import time
a = args(); sex, out = a[0], a[1]; m = hero(sex); s, W = flesh(sex); m.add('body', finish(s), W); u, W = under(m); m.add('under', u, W); print('under', len(u.f))
for i in [int(x) for x in (a[3] if len(a) > 3 else '1')]:
    h = head(sex, i)
    for k in ('face', 'eyes', 'iris', 'brows'): m.add('%s_%d' % (k, i), h[k], 'Head')
for i in [int(x) for x in a[2] if x != '0']: t = time.time(); s, W = hair(m, i); m.add('hair_%d' % i, s, W); print('hair', i, len(s.f), '%.0f s' % (time.time() - t))
for i in [int(x) for x in (a[4] if len(a) > 4 else '')]: s, W = beard(m, i); m.add('beard_%d' % i, s, W); print('beard', i, len(s.f))
m.lend('idle'); m.save(out)
