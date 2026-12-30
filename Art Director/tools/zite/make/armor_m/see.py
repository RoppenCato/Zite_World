"""The clothes on him and on her.   python tools/zite/make/armor_m/see.py turn 00 out.png [m|f] [clip=idle t=0] [wear=chest,legs] [try]      six sides
   python .../see.py clips 00 out.png [m|f] [only=idle,run,cast,sit,death] [views=back,side] [n=5]      movements, five moments a row
   python .../see.py row 00,01,.. out.png [m|f] [views=eye,front]                                        one picture of each tier, a row for each view
   the word hero: on the finished hero of out/, who has every movement (hair=1..6); try: the rehearsal's files
   python .../see.py mix head:magician_02,chest:warrior_06,.. out.png     pieces of several sets"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(AD, 'tools', 'zite'))
import look, tempfile, json
from glb import Glb
A = [a for a in sys.argv[1:] if '=' not in a]; K = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); sx = 'f' if 'f' in A else 'm'; T = 'try' in A; mode, tiers, out = A[0], A[1].split(','), os.path.abspath(A[2])
P = 'head shoulders chest hands legs feet'.split(); w, h = (int(q) for q in K.get('cell', '300x400').split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells, jobs = [], []
HERO = 'hero' in A; man = os.path.join(AD, *(('out', 'game', 'models', 'hero', 'hero_%s.glb') if HERO else ('work', 'armor_m', 'man_%s.glb'))).replace('\\', '/') % sx; heads = json.load(open(os.path.join(H, 'heads.json'))) if os.path.exists(os.path.join(H, 'heads.json')) else {}
f = lambda t: os.path.join(AD, 'work/armor_m/try' if T else 'out/game/models/armor', '%s_%s.glb' % (K.get('set', 'magician'), t)).replace('\\', '/')
def job(t, shots): wear = ['%s_%s' % (p, sx) for p in K.get('wear', ','.join(P)).split(',')] + ['body', 'face', 'eyes', 'iris', 'brows'] + ([] if heads.get('magician_' + t, {}).get('hides_hair') and 'head' in K.get('wear', 'head') else ['hair']); jobs.append({'glb': man, 'over': f(t), 'w': w, 'h': h, 'wear': wear, 'drop': [], 'dye': {}, 'far': [], 'hold': {k: [os.path.abspath(v).replace('\\', '/')] for k, v in (q.split(':', 1) for q in K['hold'].split(',')) } if 'hold' in K else {}, 'night': float(K.get('night', 0)), 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots})
def shot(v, clip, t, label, high, mid): q = '%s/%03d.png' % (tmp, len(cells)); cells.append((q, label)); y, p = look.view(v); return {'file': q, 'clip': clip, 't': t, 'yaw': y, 'pitch': p, 'root': True, 'high': high, 'mid': mid}
hi, mi = float(K.get('high', 2.35)), float(K.get('mid', 1.08))
if mode == 'turn':
    for t in tiers: job(t, [shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t + ' ' + v, hi, mi) for v in K.get('views', 'front,three,side,threeback,back,eye').split(',')])
    cols = int(K.get('cols', 3 if len(tiers) == 1 else 6))
elif mode == 'mix':     # pieces of several sets on one figure: mix head=magician_09,shoulders=warrior_04,.. (what is left out is not worn); several outfits apart by /
    import struct, copy as cp
    def raw(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
    for no, fit in enumerate(A[1].split('/')):
        J = None; B_ = b''; fit = dict(q.split(':') for q in fit.split(','))
        for piece, src in fit.items():
            q = os.path.join(AD, 'out/game/models/armor', src + '.glb'); q = q if os.path.exists(q) and not (T and src.startswith('mag')) else os.path.join(AD, 'work', 'armor_m' if src.startswith('mag') else 'armor_w', 'try', src + '.glb'); j, b = raw(q); nm = '%s_%s' % (piece, sx)
            if J is None: J = {**j, 'meshes': [], 'accessors': [], 'bufferViews': []}; J['nodes'] = cp.deepcopy(j['nodes']); base = [i for i, n in enumerate(J['nodes']) if 'mesh' in n]; tmpl = cp.deepcopy(J['nodes'][base[0]]); a0 = 0
            av, aa = len(J['bufferViews']), len(J['accessors']); J['bufferViews'] += [{**v, 'byteOffset': v.get('byteOffset', 0) + len(B_)} for v in j['bufferViews']]; J['accessors'] += [{**a, 'bufferView': a['bufferView'] + av} for a in j['accessors']]
            if aa == 0: J['skins'] = cp.deepcopy(j['skins'])
            m = cp.deepcopy(next(m for m in j['meshes'] if m['name'] == nm))
            for pr in m['primitives']: pr['indices'] += aa; pr['attributes'] = {k: v + aa for k, v in pr['attributes'].items()}
            J['meshes'].append(m); B_ += b + b'\0' * (-len(b) % 4)
        for k, i in enumerate(base):
            if k < len(J['meshes']): J['nodes'][i]['mesh'] = k; J['nodes'][i]['name'] = J['meshes'][k]['name']
            else: J['nodes'][i].pop('mesh'); J['nodes'][i].pop('skin', None)
        J['buffers'] = [{'byteLength': len(B_)}]; js = json.dumps(J).encode(); js += b' ' * (-len(js) % 4); g_ = '%s/mix%d.glb' % (tmp, no); open(g_, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(B_), 0x004E4942) + B_)
        hid = heads.get(fit.get('head', ''), {}).get('hides_hair'); wp = os.path.join(H, '..', 'armor_w', 'heads.json'); hid = hid or (json.load(open(wp)).get(fit.get('head', ''), {}).get('hides_hair') if os.path.exists(wp) else False)
        t = '%d' % no; job('00', [shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t + ' ' + v, hi, mi) for v in K.get('views', 'front,three,side,threeback,back,eye').split(',')]); jobs[-1]['over'] = g_.replace('\\', '/'); jobs[-1]['wear'] = ['%s_%s' % (p, sx) for p in fit] + ['body', 'face', 'eyes', 'iris', 'brows'] + ([] if hid else ['hair'])
    cols = int(K.get('cols', 6))
elif mode == 'clips':
    g = Glb(man); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; cols = n = int(K.get('n', 6))
    for t in tiers: job(t, [shot(v, c, secs[c] * i / max(1, n - 1) * (1 if c in ('death', 'sit') else .85), '%s %.2f' % (c, secs[c] * i / max(1, n - 1)), hi, mi) for c in K.get('only', 'idle,run,cast,sit,death').split(',') for v in K.get('views', 'back,side').split(',') for i in range(n)])
else:
    V_ = K.get('views', 'eye,front').split(','); cols = int(K.get('cols', len(tiers)))
    for v in V_:
        for t in tiers: job(t, [shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t, hi, mi)])
if HERO:     # the finished hero of out/ (all his movements) and not the trial figure
    N_ = {'face': 'face_1', 'eyes': 'eyes_1', 'iris': 'iris_1', 'brows': 'brows_1', 'hair': 'hair_' + K.get('hair', '2')}
    for j in jobs: j['dye'] = {'hair_' + K.get('hair', '2'): 'b4543a' if sx == 'f' else 'c98b4a', 'brows_1': 'a06a3a'}
    for j in jobs: j['wear'] = [N_.get(q, q) for q in j['wear']] + ([] if {'chest_' + sx, 'legs_' + sx} <= set(j['wear']) else ['under'])
look.take(jobs); look.lay(cells, cols, out, w, h)
