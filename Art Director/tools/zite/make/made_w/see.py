"""Pictures of the MADE sets on the hero: armor_w/see.py with other file names (a tier written w04 is the FOUND set 04). Plain Python, not Blender:
    python see.py row 00,01,02 out.png [m|f] [views=back,three] [clip=idle] [t=0] [cell=300x460] [hold=1] [try=1] [skin=ff00ff: the body in a loud colour, to find holes] [under=1: the linen too, which the game shows only where chest or legs are bare] [mix=...]      tiers side by side, a row for each view
    python see.py moves 04 out.png [m|f] [clips=run,attack1,chop,cast,death] [n=6] [views=back,side]                       one tier in movements
    python see.py big 00,01,02 folder/b [m|f] [views=back,threeback,three,side]                                            a large sheet for each tier, all drawn in one go: folder/b00.png ...
    python see.py poses 03,04 out.png [m|f] [clips=ready_1h,ready_2h,run,leap_air,sit] [views=front]                       tiers one under the other, each in many stances
    python see.py mix out.png m "head=05,shoulders=04,chest=02,hands=00,legs=11,feet=01" ...                              pieces of many tiers on one body, one figure for each set given"""
import json, os, struct, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../..'))
import look
from glb import Glb
AD = os.path.normpath(os.path.join(HERE, '../../../..')).replace('\\', '/'); WORK = AD + '/work/made_w'; OUT = AD + '/out/game/models/armor'
P = 'head shoulders chest hands legs feet'.split(); HEADS = json.load(open(HERE + '/heads.json')) if os.path.exists(HERE + '/heads.json') else {}
HEADW = json.load(open(HERE + '/../armor_w/heads.json'))
def merge(want, out):
    """meshes of many files in one (they have the same bones in the same order): want {mesh name: file}"""
    J = None; B = b''
    for nm, f in want.items():
        g = Glb(f); j = g.j
        if J is None: J = json.loads(json.dumps(j)); B = bytes(g.bin); J['nodes'] = [q for q in J['nodes']]; drop = [i for i, q in enumerate(J['nodes']) if 'mesh' in q and q['name'] not in [n for n, k in want.items() if k == f]]; [(J['nodes'][i].pop('mesh'), J['nodes'][i].pop('skin', None), J['nodes'][i].update(name='gone%d' % i)) for i in drop]; first = f; continue
        if f == first: continue
        i = next(i for i, q in enumerate(j['nodes']) if q.get('name') == nm); q = dict(j['nodes'][i]); m = json.loads(json.dumps(j['meshes'][q['mesh']])); av, bv = {}, {}
        def ac(k):
            if k not in av: a = dict(j['accessors'][k]); v = dict(j['bufferViews'][a['bufferView']]); bv.setdefault(a['bufferView'], len(J['bufferViews'])); (J['bufferViews'].append({**v, 'byteOffset': v.get('byteOffset', 0) + len(B)}) if bv[a['bufferView']] == len(J['bufferViews']) else None); a['bufferView'] = bv[a['bufferView']]; av[k] = len(J['accessors']); J['accessors'].append(a)
            return av[k]
        for p in m['primitives']: p['attributes'] = {k: ac(v) for k, v in p['attributes'].items()}; p['indices'] = ac(p['indices'])
        B += bytes(g.bin) + b'\0' * (-len(g.bin) % 4); J['meshes'].append(m); q['mesh'] = len(J['meshes']) - 1; q['skin'] = 0; J['nodes'].append(q); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
    J['buffers'] = [{'byteLength': len(B)}]; t = json.dumps(J).encode(); t += b' ' * (-len(t) % 4); B += b'\0' * (-len(B) % 4); open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x004E4942) + B)
def main(a):
    A = [q for q in a if '=' not in q or ' ' in q or q.count('=') > 1]; K = dict(q.split('=', 1) for q in a if q not in A); sx = 'f' if 'f' in A else 'm'; A = [q for q in A if q not in ('m', 'f')]; w, h = (int(q) for q in K.get('cell', '300x460').split('x')); tmp = tempfile.mkdtemp().replace('\\', '/'); cells = []; jobs = []; man = '%s/out/game/models/hero/hero_%s.glb' % (AD, sx); face, hair = K.get('face', '1'), K.get('hair', '1')
    def file(t): 
        if t[0] == 'w': return '%s/warrior_%s.glb' % (OUT, t[1:])
        p = '%s/try/made_warrior_%s.glb' % (WORK, t); q = '%s/made_warrior_%s.glb' % (OUT, t); return p if K.get('try') and os.path.exists(p) else q
    def job(over, wear, shots, t='00'):
        hold = {}
        if K.get('hold'): W = AD + '/out/game/models/weapons/'; hold = {s: [W + '%s_%s.glb' % (k, t.lstrip('w'))] for s, k in (('R', K.get('right', 'sword')), ('arm', K.get('left', 'shield'))) if os.path.exists(W + '%s_%s.glb' % (k, t.lstrip('w')))}
        return {'glb': man, 'w': w, 'h': h, 'wear': wear, 'drop': [], 'over': over, 'dye': {'hair_' + hair: 'c98b4a' if sx == 'm' else 'b4543a', 'brows_' + face: 'a06a3a', **({'body': K['skin']} if K.get('skin') else {})}, 'far': [], 'hold': hold, 'night': float(K.get('night', 0)), 'clear': False, 'air': False, 'post': False, 'lift': False, 'shots': shots}
    def shot(v, clip, t, label, high, mid): f = '%s/%04d.png' % (tmp, len(cells)); y, p = look.view(v); return f, {'file': f, 'clip': clip, 't': t, 'yaw': y, 'pitch': p, 'high': high, 'mid': mid, 'root': True}, label
    def skin(t): return ['body'] + (['under'] if K.get('under') else []) + ['%s_%s' % (q, face) for q in ('face', 'eyes', 'iris', 'brows')] + ([] if (HEADW if t[0] == 'w' else HEADS).get(('' if t[0] == 'w' else 'made_') + 'warrior_' + t.lstrip('w'), {}).get('hides_hair') else ['hair_' + hair])
    pieces = K.get('pieces', ','.join(P)).split(','); high, mid = float(K.get('high', 2.35)), float(K.get('mid', .98))
    if A[0] == 'row':
        T = A[1].split(','); Vs = K.get('views', 'back,three').split(','); S = {t: [] for t in T}
        for v in Vs:
            for t in T: f, s, l = shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t, high, mid); cells.append((f, l)); S[t].append(s)
        jobs = [job(file(t), skin(t) + ['%s_%s' % (p, sx) for p in pieces], S[t], t) for t in T]; cols = len(T)
    elif A[0] == 'moves':
        t = A[1]; n = int(K.get('n', 6)); g = Glb(man); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; S = []
        for c in K.get('clips', 'run,attack1,chop,cast,death').split(','):
            for v in K.get('views', 'back').split(','):
                for i in range(n): x = secs[c] * i / max(1, n - (0 if c in ('run', 'idle') else 1)); f, s, l = shot(v, c, x, '%s %.2f' % (c, x), high, mid); cells.append((f, l)); S.append(s)
        jobs = [job(file(t), skin(t) + ['%s_%s' % (p, sx) for p in pieces], S, t)]; cols = n
    elif A[0] == 'poses':
        T = A[1].split(','); g = Glb(man); secs = {q['name']: max(g.j['accessors'][s['input']]['max'][0] for s in q['samplers']) for q in g.j['animations']}; C = [q.split('@') for q in K.get('clips', 'ready_1h,ready_2h,run,run@.6,leap_air,sit@.9').split(',')]; Vs = K.get('views', 'front').split(','); cols = len(C) * len(Vs)
        for t in T:
            S = []
            for c in C:
                for v in Vs: f, s, l = shot(v, c[0], secs[c[0]] * float(c[1] if len(c) > 1 else .25), '%s %s' % (t, c[0]), high, mid); cells.append((f, l)); S.append(s)
            jobs.append(job(file(t), skin(t) + ['%s_%s' % (p, sx) for p in pieces], S, t))
    elif A[0] == 'big':
        S = {}; Vs = K.get('views', 'back,threeback,three,side').split(','); T = A[1].split(',')
        for t in T:
            S[t] = []
            for v in Vs: f, s, l = shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), t, high, mid); cells.append((f, l)); S[t].append(s)
        look.take([job(file(t), skin(t) + ['%s_%s' % (p, sx) for p in pieces], S[t], t) for t in T]); m = len(Vs)
        for i, t in enumerate(T): look.lay(cells[i * m:i * m + m], m, '%s%s.png' % (A[2], t), w, h)
        return
    elif A[0] == 'mix':
        sets = [dict(z.split('=') for z in q.split(',')) for q in a if q.count('=') > 1]; Vs = K.get('views', 'back,three').split(','); S = [[] for _ in sets]
        for v in Vs:
            for i, q in enumerate(sets): f, s, l = shot(v, K.get('clip', 'idle'), float(K.get('t', 0)), ' '.join(q.values()), high, mid); cells.append((f, l)); S[i].append(s)
        for i, q in enumerate(sets): d = '%s/mix%d.glb' % (tmp, i); merge({'%s_%s' % (p, sx): file(t) for p, t in q.items()}, d); jobs.append(job(d, skin(q.get('head', '02')) + ['%s_%s' % (p, sx) for p in q], S[i], '02'))
        A = [A[0], A[1]]; cols = len(sets)
    look.take(jobs); look.lay(cells, int(K.get('cols', cols)), A[-1], w, h)
if __name__ == '__main__': main(sys.argv[1:])
