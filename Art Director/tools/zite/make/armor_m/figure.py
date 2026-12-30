"""The hero to try the clothes on: body, a face, plain hair as wide as hair may be (B.HEAD with_hair), and the movements that are hard on a robe.   bl.py figure.py   ->  work/armor_m/man_m.glb, man_f.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sew import *
import heads
for sx in 'mf':
    m = B.hero(sx); s, W = B.flesh(sx); dye(s, '#e8a988', .5); m.add('body', finish(s), W); h = heads.head(sx, 1 if sx == 'm' else 1)
    for k in ('face', 'eyes', 'iris', 'brows'):
        q = h[k]; dye(q, {'face': '#e8a988', 'eyes': 'white', 'iris': '#3f7fd0', 'brows': '#6a3a24'}[k], {'face': .5, 'eyes': 0, 'iris': .6, 'brows': .85}[k]); m.add(k, q, 'Head')
    f = Field(V(-.18, -.20, 1.45), V(.18, .24, 1.90), .0075); f.ell((0, .012, 1.704), (.114, .134, .152)); f.ell((0, .10, 1.58), (.090, .050, .14), .04) if sx == 'f' else f.ell((0, .10, 1.62), (.085, .055, .115), .04); f.ell((0, -.060, 1.60), (.082, .110, .118), .01, cut=True); hr = blob(f, 700, '#8a4a2a' if sx == 'm' else '#c8632e'); m.add('hair', finish(hr, ground=None), 'Head')
    for n in ('idle', 'walk', 'run', 'sprint', 'cast', 'sit', 'death', 'leap', 'chop'): m.lend(n)
    m.save(os.path.join(WORK, 'man_%s.glb' % sx))
