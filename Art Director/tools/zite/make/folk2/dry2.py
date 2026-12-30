"""A rehearsal in plain Python, without Blender (as ../folk/dry.py). python tools/zite/make/folk2/dry2.py id,id      writes work/folk2/try/<id>.glb
    python tools/zite/make/folk2/dry2.py things      the animals and things of gear2 alone, into work/folk2/things"""
import os, sys, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, '..', 'folk'); sys.path[:0] = [H, F, os.path.join(H, '..', 'armor_m'), os.path.join(H, '..', 'hero'), os.path.join(H, '..', 'weapons'), os.path.join(H, '..', '..')]
sys.dont_write_bytecode = True
sp = importlib.util.spec_from_file_location('dry_m', os.path.join(H, '..', 'armor_m', 'dry.py')); d = importlib.util.module_from_spec(sp); sp.loader.exec_module(d)
def things(only=None):
    import gear2 as G, numpy as np
    from zw import still, fuse, at, finish
    L = dict(goose=lambda: G.goose(), gull=G.gull, bat=lambda: at(G.bat(), (0, 0, .2)), mole=G.mole, salamander=lambda: at(G.salamander(), (0, 0, .13)), fennec=G.fennec, hare=G.hare, crab=G.crab, puffin=G.puffin, camel=lambda: at(G.camel_toy(), (0, 0, .24)), nest=G.nest, star=lambda: at(G.star(), (0, 0, .04)), moon=lambda: at(G.moon(), (0, 0, .05)), painted=lambda: at(G.painted(), (0, 0, .06)), lozenge=lambda: at(G.lozenge(.04, .06, 'red'), (0, 0, .08)), lamplet=lambda: at(G.lamplet(), (0, 0, .08)), sunring=lambda: at(G.sunring(c=(0, 0, 0)), (0, 0, .12)), candle=G.candle, tress=lambda: G.tress([(0, 0, .4), (.02, -.02, .2), (0, 0, .06)], [.02, .034, .03, .012], '#c86a3a', (.35, .7), 1.0, tip='orange'), leafslab=lambda: at(G.leafslab(.17, .1, 'leaf'), (0, 0, .18)), antennae=lambda: at(G.antennae(), (0, 0, -1.85)))
    out = os.path.join(G.WORK2, 'things'); os.makedirs(out, exist_ok=True)
    for n, f in L.items():
        if only and n not in only.split(','): continue
        s = f(); s.normals() if s.n is None else 0; finish(s, ao=.5, reach=.05, ground=None, rays=8); still(os.path.join(out, n + '.glb'), {n: s}); print(n, len(s.f))
if __name__ == '__main__':
    if sys.argv[1] == 'things': things(*sys.argv[2:])
    else:
        import gear2 as G; K = os.path.join(G.WORK2, 'parts_dry'); os.makedirs(K, exist_ok=True); st = G.FK._store
        def store(key, make):      # heads: Blender's if it has made them, otherwise ones made here (kept apart: never delivered)
            if os.path.exists(os.path.join(G.FK.KEEP, key + '.npz')): return st(key, make)
            k, d = G.FK.KEEP, G.FK.DRY; G.FK.KEEP, G.FK.DRY = K, False
            try: return st(key, make)
            finally: G.FK.KEEP, G.FK.DRY = k, d
        if 'plain' not in sys.argv: G.FK._store = store
        import run2; run2.go(sys.argv[1], 'try')
