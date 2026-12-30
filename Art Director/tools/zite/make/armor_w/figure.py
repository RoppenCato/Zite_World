"""The hero to try armour on: body, a face, hair as a plain cap, and some of his movements. bl.py figure.py   ->  work/armor_w/man_m.glb, man_f.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forge import *
import heads
for sx in 'mf':
    m = B.hero(sx); s, W = B.flesh(sx); dye(s, '#e8a988', .5); m.add('body', finish(s), W); h = heads.head(sx, 1)
    for k in ('face', 'eyes', 'iris', 'brows'):
        q = h[k]
        if k == 'face': dye(q, '#e8a988', .5)
        if k == 'iris': dye(q, '#3f7fd0', .6)
        if k == 'brows': dye(q, '#7a4a2a', .8)
        m.add(k, q, 'Head')
    f = Field(V(-.18, -.20, 1.50), V(.18, .24, 1.90), .0075); f.ell((0, .022, 1.712), (.112, .128, .142)); f.ell((0, .10, 1.62), (.085, .055, .115), .04); f.ell((0, -.040, 1.60), (.080, .110, .105), .01, cut=True); hr = blob(f, 700, '#8a5230'); m.add('hair', finish(hr, ground=None), 'Head')
    for n in ('idle', 'run', 'attack1', 'chop', 'cast', 'death', 'block', 'ready_2h', 'swing_2h_a', 'sit'): m.lend(n)
    m.save(os.path.join(WORK, 'man_%s.glb' % sx))
