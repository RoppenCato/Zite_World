"""several scripts of this folder in one Blender (one wait for a place): several.py green_slime:out.glb green_slime:out2.glb:pink ...   a fault in one does not stop the next"""
import os, runpy, sys, time, traceback
here = os.path.dirname(os.path.abspath(__file__)); jobs = sys.argv[sys.argv.index('--') + 1:]; head = sys.argv[:sys.argv.index('--') + 1]; sys.path.insert(0, here)
for j in jobs:
    n, *a = j.split('|'); sys.argv = head + a; t = time.time(); print('==', n, *a)
    try: runpy.run_path(os.path.join(here, n + '.py'), run_name='__main__')
    except BaseException: print('FAULT in', n); print('\n'.join(traceback.format_exc().splitlines()[-9:]))
    print('   %.0f s' % (time.time() - t))
