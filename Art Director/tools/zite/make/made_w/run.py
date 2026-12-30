"""LIMIT=900 python tools/zite/bl.py tools/zite/make/made_w/run.py 01,02 [m|f|mf] [try] [only=head,chest]      each tier is a file m01.py .. m12.py with a function for every piece. try: into work/made_w/try"""
import os, sys, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import *
import importlib
A = args(); sx = next((a for a in A[1:] if a in ('m', 'f', 'mf')), 'mf'); bad = 0
for t in A[0].split(','):
    try: q = importlib.import_module('m' + t); bad |= deliver(t, q, sx, os.path.join(WORK, 'try') if 'try' in A or sx != 'mf' else None, next((a[5:].split(',') for a in A if a.startswith('only=')), None))
    except Exception: print('FAULT', t); print('\n'.join(traceback.format_exc().splitlines()[-9:])); bad = 1
sys.exit(bad)
