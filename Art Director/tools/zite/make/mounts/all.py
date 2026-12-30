"""All three mounts (or those named) in one visit to Blender: python tools/zite/bl.py tools/zite/make/mounts/all.py [moonstag emberlion starwyrm] [out]"""
import os, runpy, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; bad = 0
for n in [a for a in A if a != 'out'] or ['moonstag', 'emberlion', 'starwyrm']:
    t = time.time(); print('=====', n)
    try: runpy.run_path(os.path.join(HERE, n + '.py'), run_name='__main__')
    except Exception: bad = 1; print(''.join(traceback.format_exc().splitlines(True)[-6:])[-1800:])
    print('  (%.0f s)' % (time.time() - t)); sys.stdout.flush()
if bad: print('SOME FAILED')
