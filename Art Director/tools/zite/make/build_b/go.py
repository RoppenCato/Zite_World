"""Builds many things in one go, one fault does not stop the rest.  bl.py go.py <out folder> module[:name,name ..] ...      modules: land aur_houses aur_great aur_small ..."""
import os, sys, time, traceback, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import args
def run(mod, names=None):
    m = importlib.import_module(mod); bad = []
    for n in names or m.ALL:
        t = time.time()
        try: m.make(n); print('      %.1f s' % (time.time() - t))
        except Exception: bad.append(n); print('FAULT in', n); print('\n'.join(traceback.format_exc().splitlines()[-7:]))
        sys.stdout.flush()
    print('== %s: %d made, faults: %s' % (mod, len(names or m.ALL) - len(bad), ' '.join(bad) or 'none'))
if __name__ == '__main__':
    for a in args()[1:]: q = a.split(':'); run(q[0], q[1].split(',') if len(q) > 1 else None)
