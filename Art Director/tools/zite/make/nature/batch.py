"""Several zones in one seat of Blender:  bl.py batch.py [trial] sunblossom:oak,rock moonwhisper: scene:moonwhisper      zone: alone makes all of it; scene:<zone> sets the judging scene"""
import importlib, os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import args, run
import grow, twin; grow.still = twin.last(grow.still)      # leaves and grass on stones, crystals and ice get a back
a = args(); t = [q for q in a if q == 'trial']
for q in a:
    if ':' not in q: continue
    z, n = q.split(':', 1)
    try:
        if z == 'scene': import scene; scene.build(n, bool(t), scene.SCENES[n])
        else: run(z, importlib.import_module(z).MAKE, [w for w in n.split(',') if w] + t)
    except Exception: traceback.print_exc(file=sys.stdout)
