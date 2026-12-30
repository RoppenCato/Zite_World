"""python tools/zite/make/folk2/touch.py [try] id,id|all      does anything he carries or wears go through his head, does his hat go through his shoulders? in every movement of the finished file, ten times a second
The head is an egg (work/folk2/heads/<id>.json, written when he is saved, drawn in to four fifths); what hangs on another bone than the head and the neck may not come into it more than it does when he stands."""
import json, os, struct, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); a = [q for q in sys.argv[1:] if q != 'try']; D = os.path.join(AD, 'work/folk2/try' if 'try' in sys.argv else 'out/game/models/folk')
ALL = 'lantern_m lantern_f tree_speaker dwarf_m dwarf_f dwarf_smith dwarf_lady desert_f desert_trader desert_guard marsh_m marsh_f marsh_elder north_m north_f north_chief elder_f sailor_m sailor_f lightkeeper lastlight_m lastlight_f ghost'.split()
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
def load(f):
    b = open(f, 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; g = json.loads(b[20:20 + n]); B = b[20 + n + 8:]
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; t = np.dtype(CT[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride') or t.itemsize * k
        q = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o)[:st * (a['count'] - 1) + t.itemsize * k], (a['count'] * 1, t.itemsize * k), (st, 1)) if st != t.itemsize * k else np.frombuffer(B, 'u1', a['count'] * k * t.itemsize, o).reshape(a['count'], -1)
        q = np.frombuffer(q.tobytes(), t).reshape(-1, k).astype(float); return q / np.iinfo(t).max if a.get('normalized') else q
    return g, acc
def rot(q): x, y, z, w = np.moveaxis(q / np.linalg.norm(q, axis=-1, keepdims=True), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))
def slerp(ts, Q, t):
    i = np.clip(np.searchsorted(ts, t) - 1, 0, max(0, len(ts) - 2)); j = min(i + 1, len(ts) - 1); u = 0 if ts[j] == ts[i] else np.clip((t - ts[i]) / (ts[j] - ts[i]), 0, 1); a, b = Q[i], Q[j]; b = b if Q.shape[1] != 4 or a @ b >= 0 else -b; return a * (1 - u) + b * u
def go(id_):
    g, acc = load(os.path.join(D, id_ + '.glb')); N = g['nodes']; par = {c: i for i, d in enumerate(N) for c in d.get('children', [])}; sk = g['skins'][0]; jo = sk['joints']; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); name = [N[j].get('name', '') for j in jo]
    P, W = [], []
    for d in N:
        if 'mesh' not in d or 'skin' not in d: continue
        for pr in g['meshes'][d['mesh']]['primitives']:
            A = pr['attributes']; p = acc(A['POSITION']); w = np.zeros((len(p), len(jo)))
            for s in range(2):
                if 'JOINTS_%d' % s in A: J, V = acc(A['JOINTS_%d' % s]).astype(int), acc(A['WEIGHTS_%d' % s]); np.add.at(w, (np.arange(len(p))[:, None], J), V)
            F = acc(pr['indices']).astype(int).reshape(-1, 3); B3 = np.array([[1, 1, 1], [4, 1, 1], [1, 4, 1], [1, 1, 4], [1, 1, 0], [0, 1, 1], [1, 0, 1]], float); B3 /= B3.sum(1, keepdims=True); big = np.linalg.norm(p[F] - p[F[:, [1, 2, 0]]], axis=2).max(1) > .05; F = F[big]      # large faces are felt in their middle too
            P += [p, np.einsum('kb,fbj->fkj', B3, p[F]).reshape(-1, 3)]; W += [w, np.einsum('kb,fbj->fkj', B3, w[F]).reshape(-1, w.shape[1])]
    P, W = np.concatenate(P), np.concatenate(W); h = json.load(open(os.path.join(AD, 'work/folk2/heads', id_ + '.json'))); up = lambda q: np.array([q[0], q[2], -q[1]]); C, r = up(h['at']), np.array([h['r'][0], h['r'][2], h['r'][1]])
    hi = next(i for i, n in enumerate(name) if n.split(':')[-1] == 'Head'); ni = [i for i, n in enumerate(name) if n.split(':')[-1] in ('Head', 'Neck')]; on = W[:, ni].sum(1); things = np.where(on < .05)[0]; hats = np.where(W[:, hi] > .95)[0]; Ph = np.c_[P, np.ones(len(P))]
    def pose(an, t):
        L = {}
        for c in an['channels'] if an else []: s = an['samplers'][c['sampler']]; L.setdefault(c['target']['node'], {})[c['target']['path']] = slerp(acc_(s['input'])[:, 0], acc_(s['output']), t)
        M = {}
        def w(i):
            if i in M: return M[i]
            d, l = N[i], L.get(i, {}); m = np.eye(4); m[:3, :3] = rot(np.asarray(l.get('rotation', d.get('rotation', [0, 0, 0, 1])), float)) * np.asarray(l.get('scale', d.get('scale', [1, 1, 1])), float); m[:3, 3] = l.get('translation', d.get('translation', [0, 0, 0])); M[i] = (w(par[i]) if i in par else np.eye(4)) @ m; return M[i]
        return np.array([w(j) for j in jo])
    mem = {}; acc_ = lambda i: mem.setdefault(i, acc(i)); Xs = {i: k for k, i in enumerate(jo)}
    def look(M):
        T = M @ IB; q = np.einsum('nj,jab,nb->na', W, T, Ph)[:, :3]; inv = np.linalg.inv(T[hi]); e = (np.c_[q[things], np.ones(len(things))] @ inv.T)[:, :3]; inside = np.linalg.norm((e - C) / (r * .8), axis=1) < 1
        o = np.zeros(len(P), bool); o[things[inside]] = True; s = np.zeros(len(P), bool)
        for a, b in (('LeftShoulder', 'LeftArm'), ('LeftArm', 'LeftForeArm'), ('RightShoulder', 'RightArm'), ('RightArm', 'RightForeArm')):
            A, B_ = (M[next(i for i, n in enumerate(name) if n.split(':')[-1] == x)][:3, 3] for x in (a, b)); u = B_ - A; k = np.clip(((q[hats] - A) @ u) / (u @ u), 0, 1); s[hats[np.linalg.norm(q[hats] - A - k[:, None] * u, axis=1) < .048 * h['arm']]] = True
        return o, s
    o0 = s0 = None; out = []
    for an in sorted(g['animations'], key=lambda q: q['name'] != 'idle'):
        T = max(acc_(s['input'])[-1, 0] for s in an['samplers']); w1 = w2 = (0, 0, '')
        for t in np.arange(0, T, .1 if T < 7 else .2):
            o, s = look(pose(an, t))
            if o0 is None: o0, s0 = o, s
            for k, (a_, a0) in enumerate(((o, o0), (s, s0))):
                b = a_ & ~a0; n = int(b.sum())
                if n > (w1, w2)[k][0]: bone = name[int(W[b].sum(0).argmax())].split(':')[-1]; v = (n, round(float(t), 1), bone); w1, w2 = (v, w2) if k == 0 else (w1, v)
        if w1[0] > 3: out.append('%s: %d points of %s in the head at %.1f s' % (an['name'], *(w1[0], w1[2], w1[1])))
        if w2[0] > 60: out.append('%s: %d points of the hat or hair in an arm at %.1f s' % (an['name'], w2[0], w2[1]))
    print('%-14s %s' % (id_, 'clean' if not out else '; '.join(out)), '' if not o0.any() else '(standing: %d points within the egg)' % o0.sum(), flush=True)
for i in (ALL if a[0] == 'all' else a[0].split(',')):
    try: go(i)
    except Exception as x: print(i, 'FAULT', type(x).__name__, x)
