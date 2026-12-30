"""Several creatures in one Blender, so that one place in the studio's queue serves them all; a fault in one is printed and the next begins:
    python tools/zite/bl.py tools/zite/make/mobs_d/run.py morvane=work/mobs_d/morvane.glb "ancient_dragon=work/mobs_d/ad.glb,still" ..."""
import os, sys, time, traceback; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
J = sys.argv[sys.argv.index('--') + 1:]; K = sys.argv[:sys.argv.index('--') + 1]; bad = 0
for j in J:
    n, a = j.split('=', 1); t = time.time(); sys.argv = K + a.split(','); f = os.path.join(D, n + '.py')
    try: exec(compile(open(f, encoding='utf8').read(), f, 'exec'), {'__name__': '__main__', '__file__': f}); print('OK   %s (%.0f s)' % (n, time.time() - t), flush=True)
    except Exception: bad += 1; print('BAD  %s (%.0f s)\n%s' % (n, time.time() - t, traceback.format_exc()[-1800:].replace('Traceback', 'Trace')), flush=True)
