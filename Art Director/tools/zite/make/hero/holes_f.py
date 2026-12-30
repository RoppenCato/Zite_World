"""Does anything come through her clothes since her figure was bent? Her skin is drawn in a loud colour under every suit, before and after, and the loud points are counted (no pictures are kept but the worst).
    python holes_f.py moves [suits]            the new against the old, in many movements
    python holes_f.py soft 8,14,20 [suits]     the soft bones thrown so many degrees, against the same at rest"""
import os, sys, tempfile, glob, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(H)))
import look, figure, numpy as np
from PIL import Image
AD = os.path.normpath(os.path.join(H, '../../../..')).replace('\\', '/'); OLD, NEW = AD + '/work/figure_old', AD + '/work/figure'; w, h = 260, 380
P = ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet'); a = sys.argv[1:]; suits = (a[-1].split(',') if len(a) > (2 if a[0] == 'soft' else 1) else ['shirt'] + sorted(os.path.basename(f)[:-4] for f in glob.glob(NEW + '/armor/*.glb')))
MOVES = [('idle', 1), ('run', .15), ('run', .4), ('ready_1h', .3), ('ready_staff', .3), ('swing_2h_a', .4), ('cast', .5), ('sit_ground', 1.5), ('ride_run', .2), ('sneak_walk', .3), ('leap_air', .2), ('pickup', .5)]; VIEWS = ('back', 'side', 'three', 'threeback')
def loud(f):      # each picture is taken twice, her skin once violet and once green: only what changes its colour is skin
    A, B = (np.asarray(Image.open(q).convert('RGB')).astype(int) for q in (f, f[:-4] + '_g.png')); return int((((A[..., 0] - B[..., 0]) > 60) & ((B[..., 1] - A[..., 1]) > 60)).sum())
def jobs(root, hero, shots, tag, tmp):
    o, F = [], {}
    for s in suits:
        S = []
        for c, t in shots:
            for v in VIEWS: f = '%s/%s_%s_%s_%.3f_%s.png' % (tmp, tag, s, c, t, v); y, p = look.view(v); S.append({'file': f, 'clip': c, 't': t, 'yaw': y, 'pitch': p, 'high': 2.0, 'mid': .95, 'root': True}); F[s, c, round(t, 3), v] = f
        wear = ['body', 'face_1', 'eyes_1', 'iris_1', 'brows_1'] + (['shirt', 'legs_f', 'feet_f'] if s == 'shirt' else [p + '_f' for p in P])
        for dye, end in (('ff00ff', '.png'), ('00ff00', '_g.png')): o.append({'glb': hero, 'w': w, 'h': h, 'wear': wear, 'drop': [], 'over': '%s/armor/%s.glb' % (root, 'warrior_00' if s == 'shirt' else s), 'dye': {'body': dye}, 'far': [], 'hold': {}, 'night': 0.0, 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': [{**q, 'file': q['file'][:-4] + end} for q in S]})
    return o, F
def compare(F0, F1, name):
    D = sorted(((loud(F1[k]) - loud(F0[q]), k, q) for k, q in ((k, k if k in F0 else (k[0], 'soft', 0.0, k[3])) for k in F1)), key=lambda x: -x[0]); by = {}
    for d, k, q in D: by[k[0]] = max(by.get(k[0], -9999), d)
    print(name, '| of %d pictures more loud points by over 25 in %d, over 60 in %d' % (len(D), sum(d > 25 for d, *_ in D), sum(d > 60 for d, *_ in D))); print('  worst:', ', '.join('%s %d' % x for x in sorted(by.items(), key=lambda x: -x[1])[:12]))
    im = Image.new('RGB', (8 * (w + 2), 3 * (h + 2)))
    for i, (d, k, q) in enumerate(D[:12]): im.paste(Image.open(F0[q]), (i % 4 * 2 * (w + 2), i // 4 * (h + 2))); im.paste(Image.open(F1[k]), ((i % 4 * 2 + 1) * (w + 2), i // 4 * (h + 2))); print('   ', d, k)
    im.save('%s/work/percy/holes_%s.png' % (AD, name))
tmp = tempfile.mkdtemp().replace('\\', '/')
if a[0] == 'moves': j0, F0 = jobs(OLD, OLD + '/hero_f.glb', MOVES, 'old', tmp); j1, F1 = jobs(NEW, NEW + '/hero_f.glb', MOVES, 'new', tmp); [look.take(q) for i in range(0, len(j0), 4) for q in [j0[i:i + 4] + j1[i:i + 4]]]; compare(F0, F1, 'moves')
else:
    for g in a[1].split(','):
        hero = '%s/soft_%s.glb' % (NEW, g); figure.dress(OLD + '/hero_f.glb', hero, None, clip=float(g)); T = [('soft', k / 30) for k in range(7)]; j, F = jobs(NEW, hero, T, 's' + g, tmp); [look.take(j[i:i + 8]) for i in range(0, len(j), 8)]; compare({k: v for k, v in F.items() if k[2] == 0}, {k: v for k, v in F.items() if k[2] > 0}, 'soft_' + g)
import shutil; shutil.rmtree(tmp)
