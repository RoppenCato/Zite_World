"""Makes people: python tools/zite/bl.py tools/zite/make/folk/run.py first all|id,id [try]        try: into work/folk/try"""
import os, sys, time, traceback, importlib
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
def go(mod, ids, where=None):
    M = importlib.import_module(mod); import folk; d = os.path.join(folk.WORKF, 'try') if where == 'try' else None; L = list(M.WHO) if ids == 'all' else ids.split(','); bad = 0
    for i in L:
        t = time.time()
        try: M.WHO[i]().save(d); print('     %.0f s' % (time.time() - t), flush=True)
        except Exception: bad = 1; print('FAULT in', i); print('\n'.join(traceback.format_exc().splitlines()[-9:]), flush=True)
    return bad
if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; sys.exit(go(*a))
