"""The clothes on him and on her.   python tools/zite/make/armor_m/see.py turn 00 out.png [m|f] [clip=idle t=0] [wear=chest,legs] [try]      six sides
   python .../see.py clips 00 out.png [m|f] [only=idle,run,cast,sit,death] [views=back,side] [n=5]      movements, five moments a row
   python .../see.py row 00,01,.. out.png [m|f] [views=eye,front]                                        one picture of each tier, a row for each view"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(AD, 'tools', 'zite'))
import look, tempfile, json
from glb import Glb
A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); sx = 'f' if 'f' in A else 'm'; T = 'try' in A; mode, tiers, out = A[0], A[1].split(','), os.path.abspath(A[2])
P = 'head shoulders chest hands legs feet'.split(); w, h = (int(q) for q in K.get('cell', '300x400').split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells, jobs = [], []
man = os.path.join(AD, 'work', 'armor_m', 'man_%s.glb' % sx).replace('\\', '/'); heads = json.load(open(os.path.join(H, 'heads.json'))) if os.path.exists(os.path.join(H, 'heads.json')) else {}
f = lambda t: os.path.join(AD, 'work/armor_m/try' if T else 'out/game/models/armor', '%s_%s.glb' % (K.get('set', 'magician'), t)).replace('\\', '/')
def job(t, shots): wear = ['%s_%s' % (p, sx) for p in K.get('wear', ','.join(P)).split(',')] + ['body', 'face', 'eyes', 'iris', 'brows'] + ([] if heads.get('magician_' + t, {}).get('hides_hair') and 'head' in K.get('wear', 'head') else ['hair']); jobs.append({'glb': man, 'over': f(t), 'w': w, 'h': h, 'wear': wear, 'drop': [], 'dye': {}, 'far': [], 'hold': {k: [os.path.abspath(v).replace('\\', '/')] for k, v in (q.split(':', 1) for q in K['hold'].split(',')) } if 'hold' in K else {}, 'night': float(K.get('night', 0)), 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots})
def shot(v, clip, t, label, high, mid): q = '%s/%03d.png' % (tmp, len(cells)); cells.append((q, label)); y, p = look.view(v); return {'file': q, 'clip': clip, 't': t, 'yaw': y, 'pitch': p, 'root': True, 'high': high, 'mid': mid}
hi, mi = float(K.get('high', 2.35)), float(K.get('mid', 1.08))
if mode == 'turn':
    for t in tiers: job(t, [shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t + ' ' + v, hi, mi) for v in K.get('views', 'front,three,side,threeback,back,eye').split(',')])
    cols = int(K.get('cols', 3 if len(tiers) == 1 else 6))
elif mode == 'clips':
    g = Glb(man); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; cols = n = int(K.get('n', 6))
    for t in tiers: job(t, [shot(v, c, secs[c] * i / max(1, n - 1) * (1 if c in ('death', 'sit') else .85), '%s %.2f' % (c, secs[c] * i / max(1, n - 1)), hi, mi) for c in K.get('only', 'idle,run,cast,sit,death').split(',') for v in K.get('views', 'back,side').split(',') for i in range(n)])
else:
    V_ = K.get('views', 'eye,front').split(','); cols = int(K.get('cols', len(tiers)))
    for v in V_:
        for t in tiers: job(t, [shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t, hi, mi)])
look.take(jobs); look.lay(cells, cols, out, w, h)
