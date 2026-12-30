"""LIMIT=600 python tools/zite/bl.py tools/zite/make/made_arms/run.py 01,02 [sword,staff] [try]      the made weapons, tier by tier (m01.py .. m12.py); try: into work/made_arms/try"""
import os, sys, traceback, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import *
A = args(); KINDS = 'sword greatsword shield staff wand orb'.split(); bad = 0
kinds = next((a.split(',') for a in A[1:] if a != 'try'), KINDS); out = os.path.join(HERE, '..', '..', '..', '..', 'work', 'made_arms', 'try') if 'try' in A else None
for t in A[0].split(','):
    m = importlib.import_module('m%02d' % int(t))
    for k in kinds:
        try: s, tip = getattr(m, k)(); give(k, int(t), s, tip, out)
        except Exception: print('FAULT', k, t); print('\n'.join(traceback.format_exc().splitlines()[-7:])); bad = 1
sys.exit(bad)
