"""Her figure in clothes, before and after (she is never shown without):  python see_f.py out.png warrior_00,made_magician_05,shirt [views=back,side,three,front] [clip=idle] [t=0] [new=work/figure] [old=out/game/models] [loud=1: her skin in a loud colour, to find holes] [both=0] [cell=300x460]"""
import os, sys, tempfile; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(H)))
import look, json
AD = os.path.normpath(os.path.join(H, '../../../..')).replace('\\', '/'); a = sys.argv[1:]; K = dict(q.split('=', 1) for q in a if '=' in q); A = [q for q in a if '=' not in q]; w, h = (int(x) for x in K.get('cell', '300x460').split('x')); Vs = K.get('views', 'back,side,three,front').split(',')
HD = {}; [HD.update(json.load(open('%s/tools/zite/make/%s/heads.json' % (AD, k)))) for k in ('armor_w', 'armor_m', 'made_w', 'made_m')]; tmp = tempfile.mkdtemp().replace('\\', '/'); cells, jobs = [], []
for s in A[1].split(','):
    for new in ((0, 1) if K.get('both', '1') == '1' else (1,)):
        root = K.get('new', 'work/figure') if new else K.get('old', 'out/game/models'); hero = '%s/%s/%shero_f.glb' % (AD, root, '' if 'figure' in root else 'hero/'); over = '%s/%s/armor/%s.glb' % (AD, root, s); shots = []; bare = s == 'shirt'
        if bare: over = '%s/%s/armor/warrior_00.glb' % (AD, root)
        wear = ['body', 'face_1', 'eyes_1', 'iris_1', 'brows_1'] + ([] if K.get('head', '1') == '1' and not bare and HD.get(s, {}).get('hides_hair') else ['hair_1']) + (['shirt', 'legs_f', 'feet_f'] if bare else [p + '_f' for p in ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet')])
        if K.get('head') == '0': wear = [q for q in wear if q != 'head_f']
        for t in K.get('t', '0').split('/'):
            for v in Vs: f = '%s/%04d.png' % (tmp, len(cells)); y, p = look.view(v); shots.append({'file': f, 'clip': K.get('clip', 'idle'), 't': float(t), 'yaw': y, 'pitch': p, 'high': float(K.get('high', 2.2)), 'mid': float(K.get('mid', .95)), 'root': True}); cells.append((f, '%s %s' % (s, ('before', 'after')[new]) if v == Vs[0] else ''))
        jobs.append({'glb': hero, 'w': w, 'h': h, 'wear': wear, 'drop': [], 'over': over, 'dye': {'hair_1': 'b4543a', 'brows_1': 'a06a3a', **({'body': 'ff00ff'} if K.get('loud') else {})}, 'far': [], 'hold': {}, 'night': 0.0, 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots})
look.take(jobs); look.lay(cells, len(Vs) * (2 if K.get('both', '1') == '1' else int(K.get('across', 1))), A[0], w, h)
