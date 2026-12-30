"""The made sets on him and on her (plain Python).   python tools/zite/make/made_m/see.py turn 04 out.png [m|f] [clip=idle t=0] [wear=chest,legs] [try]      six sides
   python .../see.py clips 04 out.png [m|f] [only=idle,run,cast] [views=back,side] [n=6]      movements, moments in a row
   python .../see.py row 01,02,.. out.png [m|f] [views=eye,front] [cols=6]                    one picture of each tier, a row for each view
   python .../see.py mix head:made_magician_02,chest:warrior_06/head:.. out.png               pieces of several sets, outfits apart by /
   hero: on the finished hero of out/, who has every movement (hair=1..6 beard=1..4); try: the rehearsal's files; label=0: no names"""
import copy as cp, json, os, struct, sys, tempfile
sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(AD, 'tools', 'zite'))
import look
from glb import Glb
A = [q for q in sys.argv[1:] if '=' not in q]; K = dict(q.split('=', 1) for q in sys.argv[1:] if '=' in q); sx = 'f' if 'f' in A else 'm'; TRY, HERO = 'try' in A, 'hero' in A; mode, what, out = A[0], A[1], os.path.abspath(A[2]); P = 'head shoulders chest hands legs feet'.split(); w, h = (int(q) for q in K.get('cell', '300x400').split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells, jobs = [], []
man = os.path.join(AD, *(('out', 'game', 'models', 'hero', 'hero_%s.glb') if HERO else ('work', 'armor_m', 'man_%s.glb'))).replace('\\', '/') % sx; heads = {}
for q in ('armor_w', 'armor_m', 'made_w', 'made_m'):
    p = os.path.join(H, '..', q, 'heads.json'); heads.update(json.load(open(p)) if os.path.exists(p) else {})
def src(n):
    n = 'made_magician_' + n if n[:2].isdigit() else n; t = os.path.join(AD, 'work/made_m/try', n + '.glb'); o = os.path.join(AD, 'out/game/models/armor', n + '.glb'); return (n, (t if (TRY or not os.path.exists(o)) and os.path.exists(t) else o).replace('\\', '/'))
def job(over, head, shots, wear):
    hid = heads.get(head, {}); bare = head and 'head_' + sx in wear; hair = K.get('hair', '2'); hair = str(hid.get('flatter_hair', {}).get(sx, {}).get(hair, hair)) if bare else hair; W = wear + ['body', 'face', 'eyes', 'iris', 'brows'] + ([] if bare and hid.get('hides_hair') else ['hair']) + (['beard_' + K['beard']] if 'beard' in K and not (bare and hid.get('hides_beard')) else [])
    if HERO: N_ = {'face': 'face_1', 'eyes': 'eyes_1', 'iris': 'iris_1', 'brows': 'brows_1', 'hair': 'hair_' + hair}; W = [N_.get(q, q) for q in W] + ([] if {'chest_' + sx, 'legs_' + sx} <= set(W) else ['under'])
    jobs.append({'glb': man, 'over': over, 'w': w, 'h': h, 'wear': W, 'drop': [], 'dye': {'hair_' + hair: 'b4543a' if sx == 'f' else 'c98b4a', 'brows_1': 'a06a3a', 'beard_' + K.get('beard', '0'): 'c98b4a'} if HERO else {}, 'far': [], 'hold': {k: [os.path.abspath(v).replace('\\', '/')] for k, v in (q.split(':', 1) for q in K['hold'].split(','))} if 'hold' in K else {}, 'night': float(K.get('night', 0)), 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots})
hi, mi = float(K.get('high', 2.35)), float(K.get('mid', 1.08))
def shot(v, clip, t, label): q = '%s/%03d.png' % (tmp, len(cells)); cells.append((q, label if K.get('label') != '0' else '')); y, p = look.view(v); return {'file': q, 'clip': clip, 't': t, 'yaw': y, 'pitch': p, 'root': True, 'high': hi, 'mid': mi}
worn = ['%s_%s' % (p, sx) for p in K.get('wear', ','.join(P)).split(',')]; clip, t0 = K.get('clip', 'idle'), float(K.get('t', 0))
if mode == 'turn':
    V = K.get('views', 'front,three,side,threeback,back,eye').split(',')
    for t in what.split(','): n, p = src(t); job(p, n, [shot(v, clip, t0, t + ' ' + v) for v in V], worn)
    cols = int(K.get('cols', 3 if len(what.split(',')) == 1 else len(V)))
elif mode == 'clips':
    g = Glb(man); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; cols = n_ = int(K.get('n', 6))
    for t in what.split(','): n, p = src(t); job(p, n, [shot(v, c, secs[c] * i / max(1, n_ - 1) * (1 if c in ('death', 'sit') else .85), '%s %s %.2f' % (t, c, secs[c] * i / max(1, n_ - 1))) for c in K.get('only', 'idle,run,cast,sit,death').split(',') for v in K.get('views', 'back,side').split(',') for i in range(n_)], worn)
elif mode == 'row':
    T = what.split(','); cols = int(K.get('cols', len(T)))
    for v in K.get('views', 'eye,front').split(','):
        for t in T: n, p = src(t); job(p, n, [shot(v, clip, t0, t)], worn)
else:       # pieces of several sets on one figure: one file is put together from many
    def raw(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
    for no, fit in enumerate(what.split('/')):
        J = None; B_ = b''; fit = dict(q.split(':') for q in fit.split(','))
        for piece, s in fit.items():
            n, p = src(s); j, b = raw(p)
            if J is None: J = {**j, 'meshes': [], 'accessors': [], 'bufferViews': []}; J['nodes'] = cp.deepcopy(j['nodes']); base = [i for i, q in enumerate(J['nodes']) if 'mesh' in q]
            av, aa = len(J['bufferViews']), len(J['accessors']); J['bufferViews'] += [{**v, 'byteOffset': v.get('byteOffset', 0) + len(B_)} for v in j['bufferViews']]; J['accessors'] += [{**q, 'bufferView': q['bufferView'] + av} for q in j['accessors']]
            if aa == 0: J['skins'] = cp.deepcopy(j['skins'])
            m = cp.deepcopy(next(m for m in j['meshes'] if m['name'] == '%s_%s' % (piece, sx)))
            for pr in m['primitives']: pr['indices'] += aa; pr['attributes'] = {k: v + aa for k, v in pr['attributes'].items()}
            J['meshes'].append(m); B_ += b + b'\0' * (-len(b) % 4)
        for k, i in enumerate(base):
            if k < len(J['meshes']): J['nodes'][i]['mesh'] = k; J['nodes'][i]['name'] = J['meshes'][k]['name']
            else: J['nodes'][i].pop('mesh'); J['nodes'][i].pop('skin', None)
        J['buffers'] = [{'byteLength': len(B_)}]; js = json.dumps(J).encode(); js += b' ' * (-len(js) % 4); g_ = '%s/mix%d.glb' % (tmp, no); open(g_, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(B_), 0x004E4942) + B_)
        job(g_, src(fit['head'])[0] if 'head' in fit else None, [shot(v, clip, t0, '%d %s' % (no, v)) for v in K.get('views', 'front,three,side,threeback,back,eye').split(',')], ['%s_%s' % (p, sx) for p in fit])
    cols = int(K.get('cols', 6))
look.take(jobs); look.lay(cells, cols, out, w, h)
