"""The five of ruins/evernight on the violet meadow by night, the hero among them: the castle's sky and meadow (build_e/scene_e.py, only imported), written to work/build_a/scene_<name>.glb
    python tools/zite/bl.py tools/zite/make/build_a/scene_night.py evernight [from=work/build_a/t]
then look.py one <that> <png> night=1 air=1 w=1600 h=900 <the view it prints>"""
import os, sys
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(H_, '..', 'build_e'))); sys.path.insert(0, H_)
import scene as mine, scene_e as E
from zw import args, still as write
import numpy as np
AD = E.AD; src = next((q[5:] for q in args() if q.startswith('from=')), None)
def load(f):
    n = f.replace('\\', '/').split('/models/')[-1]; t = '%s/%s/%s' % (AD, src, n.replace('ruins/evernight', 'evernight')) if src else ''
    return mine.load(t if src and os.path.exists(t) else f)
E.load = load; E.still = lambda p, s: write(AD + '/work/build_a/' + p.split('/')[-1], s)
N, V_, X = 'nature/evernight/', 'ruins/evernight/', 'hero/'
way = lambda x, y: np.asarray(x, float) - 2.6 * np.sin((np.asarray(y, float) + 6) * .09)
E.SCENES['evernight'] = dict(files=[], mid=(0, 0), view=(-4, -4, 25, 6.0, 50), way=way, wide=2.2, moon=(-24, 24, 8), r=170,
    things=[(V_ + 'moon_gate', 1.0, 13, 0, 1), (V_ + 'armillary', 15.5, 21, 20, 1, 12.5), (V_ + 'dragon_skull', 10.2, -2.0, -34, 1), (V_ + 'great_sword', -11.6, 3.5, 18, 1), (V_ + 'great_sword', -20, 17, -40, .75), (V_ + 'safe_light', -4.4, -7.5, 14, 1), (X + 'hero_m', -.6, -8.6, 200, 1), (X + 'hero_f', -5.9, -6.6, 60, 1),
            (N + 'moonwood_a', -27, 9, 0, 1), (N + 'moonwood_b', 28, 6, 0, 1), (N + 'moonwood_c', 24, 32, 0, 1.2), (N + 'moonwood_a', -16, 36, 90, 1.2), (N + 'shard_b', 17.5, -6, 20, .7), (N + 'ruin_column_a', -10, 24, 0, 1)],
    drifts=[([N + 'violetgrass_a', N + 'starflower_a'], 150, 0, -2, 40, 24), ([N + 'nightrose_a', N + 'glowbush_a'], 26, 0, 4, 44, 26)])
E.SCENES['evernight_far'] = dict(E.SCENES['evernight'], view=(-4, -5, 40, 8.0, 50))
if __name__ == '__main__':
    for n in args():
        if '=' not in n: E.build(n, E.SCENES[n], False)
