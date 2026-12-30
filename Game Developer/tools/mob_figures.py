"""What the creatures' models measure, written into game/data/mob_figures.json: how tall each stands, and at what speed the feet of each movement hold still. To be run after every drop of creatures. Owner: Curt.
  python tools/mob_figures.py                      all of game/models/mobs and bosses, into the table
  python tools/mob_figures.py "some/where/*.glb"   only shown: height, breadth, paces, the length of each movement
A foot stands while the skin is within a finger of the ground; how fast it slides back then is the pace of the movement. Measured so it says what Percy, AD measured (wolf .87, 2.06, 5.11), to within a tenth."""
import struct, json, sys, glob, os
import numpy as np
TYPES = {5120: 'i1', 5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}
WIDE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
GOES = ['walk', 'trot', 'run', 'rush', 'charge', 'flee', 'swim', 'float_go']

class Glb:
    def __init__(g, f):
        b = open(f, 'rb').read()
        n = struct.unpack('<I', b[12:16])[0]
        g.j = json.loads(b[20:20 + n])
        g.bin = b[20 + n + 8:]
        g.nodes = g.j['nodes']
        g.up = {c: i for i, q in enumerate(g.nodes) for c in q.get('children', [])}
    def read(g, i):
        a = g.j['accessors'][i]; v = g.j['bufferViews'][a['bufferView']]; w = WIDE[a['type']]
        t = np.dtype('<' + TYPES[a['componentType']]); off = v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride', 0)
        if step and step != t.itemsize * w:
            return np.stack([np.frombuffer(g.bin, t, w, off + k * step) for k in range(a['count'])]).astype(float)
        d = np.frombuffer(g.bin, t, a['count'] * w, off).reshape(-1, w).astype(float)
        return d / np.iinfo(t).max if a.get('normalized') else d
    def tracks(g, a):
        out = {}
        for c in a['channels']:
            s = a['samplers'][c['sampler']]
            if c['target']['path'] != 'weights': out[(c['target']['node'], c['target']['path'])] = (g.read(s['input'])[:, 0], g.read(s['output']))
        return out
    def pose(g, T, t):
        """The place of every node at the time t."""
        L = []
        for i, q in enumerate(g.nodes):
            v = {'translation': np.array(q.get('translation', [0, 0, 0.])), 'rotation': np.array(q.get('rotation', [0, 0, 0, 1.])), 'scale': np.array(q.get('scale', [1, 1, 1.]))}
            for p in v:
                if (i, p) in T:
                    x, y = T[(i, p)]
                    k = min(max(np.searchsorted(x, t) - 1, 0), len(x) - 1); n = min(k + 1, len(x) - 1)
                    u = 0 if n == k else min(max((t - x[k]) / (x[n] - x[k]), 0), 1)
                    b = y[n] if p != 'rotation' or y[k] @ y[n] >= 0 else -y[n]
                    v[p] = y[k] * (1 - u) + b * u
            x, y, z, w = v['rotation'] / np.linalg.norm(v['rotation'])
            m = np.eye(4)
            m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * v['scale']
            m[:3, 3] = v['translation']
            if 'matrix' in q and not any((i, p) in T for p in v): m = np.array(q['matrix']).reshape(4, 4).T
            L.append(m)
        W = [None] * len(L)
        def of(i):
            if W[i] is None: W[i] = of(g.up[i]) @ L[i] if i in g.up else L[i]
            return W[i]
        return np.array([of(i)[:3, 3] for i in range(len(L))]), [of(i) for i in range(len(L))]
    def tall(g, T):
        """Highest and lowest point of the skin as it stands."""
        _, W = g.pose(T, 0.3)
        lo, hi, broad = 9e9, -9e9, 0
        for i, q in enumerate(g.nodes):
            if 'mesh' not in q: continue
            for p in g.j['meshes'][q['mesh']]['primitives']:
                v = g.read(p['attributes']['POSITION']); v = np.c_[v, np.ones(len(v))]
                if 'skin' in q and 'JOINTS_0' in p['attributes']:
                    s = g.j['skins'][q['skin']]; I = g.read(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
                    M = np.array([W[b] @ I[k] for k, b in enumerate(s['joints'])])
                    J = g.j['accessors'][p['attributes']['JOINTS_0']]
                    jn = g.read(p['attributes']['JOINTS_0']).astype(int); w = g.read(p['attributes']['WEIGHTS_0']); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
                    v = np.einsum('nk,nkij,nj->ni', w, M[jn], v)
                else: v = v @ W[i].T
                lo = min(lo, v[:, 1].min()); hi = max(hi, v[:, 1].max()); broad = max(broad, np.ptp(v[:, 0]), np.ptp(v[:, 2]))
        return lo, hi, broad

def pace(g, T, long):
    """The skin's own lowest points: how fast they slide back while they touch the ground."""
    N = max(24, int(long * 60)); dt = long / N; W = [g.pose(T, long * k / N)[1] for k in range(N)]; P = []
    for i, q in enumerate(g.nodes):
        if 'mesh' not in q or 'skin' not in q: continue
        s = g.j['skins'][q['skin']]; I = g.read(s['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        for p in g.j['meshes'][q['mesh']]['primitives']:
            if 'JOINTS_0' not in p['attributes']: continue
            v = g.read(p['attributes']['POSITION']); e = max(1, len(v) // 6000); v = np.c_[v, np.ones(len(v))][::e]
            jn = g.read(p['attributes']['JOINTS_0']).astype(int)[::e]; w = g.read(p['attributes']['WEIGHTS_0'])[::e]; w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
            P.append(np.stack([np.einsum('nk,nkij,nj->ni', w, np.array([W[k][b] @ I[n] for n, b in enumerate(s['joints'])])[jn], v)[:, 1:3] for k in range(N)]))
    if not P: return 0.0
    P = np.concatenate(P, 1); y = P[:, :, 0]; z = P[:, :, 1]; tall = np.percentile(y, 99.5)
    v = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) / (2 * dt)
    on = y < max(0.02, 0.02 * tall); on &= y > -0.1 * tall
    move = np.ptp(z, axis=0) > 0.04 * tall; on &= move[None, :]
    back = -v[on]; back = back[back > 0.02]
    return float(np.median(back)) if len(back) > 20 else 0.0

def measure(f):
    g = Glb(f); A = {a['name']: a for a in g.j.get('animations', [])}
    span = {n: round(max(g.j['accessors'][s['input']]['max'][0] for s in a['samplers']), 2) for n, a in A.items()}
    feet = {n: round(pace(g, g.tracks(A[n]), span[n]), 2) for n in GOES if n in A}
    lo, hi, broad = g.tall(g.tracks(A['idle']) if 'idle' in A else {})
    return {'tall': round(hi, 2), 'low': round(lo, 2), 'broad': round(broad, 2), 'feet': {n: v for n, v in feet.items() if v > 0.15}, 'span': span}

if __name__ == '__main__':
    if sys.argv[1:]:
        for f in sorted(sum([glob.glob(a) for a in sys.argv[1:]], [])): print(os.path.basename(f)[:-4], json.dumps(measure(f)))
        sys.exit()
    game = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'game'); rows = {}
    his = os.path.join(game, 'models', 'mobs', 'paces.json')      # what Percy, AD built each walk and run for goes before what is measured
    his = json.load(open(his, encoding='utf8')) if os.path.exists(his) else {}
    for d in ['mobs', 'bosses']:
        for f in sorted(glob.glob(os.path.join(game, 'models', d, '*.glb'))):
            q = measure(f); k = os.path.basename(f)[:-4]; a = his.get(k)
            if isinstance(a, list): q['feet'].update({n: v for n, v in zip(('walk', 'run'), a) if n in q['span']})
            rows[k] = {n: q[n] for n in ('tall', 'broad', 'feet')}
    with open(os.path.join(game, 'data', 'mob_figures.json'), 'w', encoding='utf8', newline='\n') as o:
        o.write('{\n\t"_": "Made by tools/mob_figures.py from the models: do not write here. tall, broad: metres; feet: the speed in m/s at which the feet of a movement hold still (walk and run: models/mobs/paces.json, by Percy, AD, where he gives it).",\n' + ',\n'.join('\t"%s": %s' % (k, json.dumps(v)) for k, v in rows.items()) + '\n}\n')
    print('%d creatures measured' % len(rows))
