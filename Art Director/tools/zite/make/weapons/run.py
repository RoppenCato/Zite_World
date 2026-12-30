"""python tools/zite/bl.py tools/zite/make/weapons/run.py 00,01,02 [sword,axe] [try]      each tier is a file t00.py .. t12.py with a function for every kind; it gives (skin, tip). try: into work/weapons/try"""
import os, sys, traceback, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arms import *
import importlib
A = args(); KINDS = 'sword axe mace greatsword greataxe greatmace shield staff wand orb'.split(); bad = 0
kinds = next((a.split(',') for a in A[1:] if a != 'try'), KINDS); out = os.path.join(OUT, '..', '..', '..', '..', 'work', 'weapons', 'try') if 'try' in A else None
for t in A[0].split(','):
    m = importlib.import_module('t' + t)
    for k in kinds:
        if not hasattr(m, k): print('  .. no', k, t); continue
        try: s, tip = getattr(m, k)(); deliver(k, t, s, tip, out)
        except Exception: print('FAULT', k, t); print('\n'.join(traceback.format_exc().splitlines()[-7:])); bad = 1
sys.exit(bad)
