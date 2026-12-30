"""Makes the second half of the townspeople: python tools/zite/bl.py tools/zite/make/folk2/run2.py all|id,id [try]        try: into work/folk2/try"""
import os, sys, time, traceback
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'folk')]
def go(ids, where=None):
    import second as M, gear2 as G; d = os.path.join(G.WORK2, 'try') if where == 'try' else None; bad = 0
    for i in (list(M.WHO) if ids == 'all' else ids.split(',')):
        t = time.time()
        try: M.WHO[i]().save(d); print('     %.0f s' % (time.time() - t), flush=True)
        except Exception: bad = 1; print('FAULT in', i); print('\n'.join(traceback.format_exc().splitlines()[-9:]), flush=True)
    return bad
if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; sys.exit(go(*a))
