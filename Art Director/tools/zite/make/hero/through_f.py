"""Does cloth come through cloth, or skin through cloth, on her? On the processor alone, so also while somebody plays.
    LIMIT=1800 python tools/zite/bl.py tools/zite/make/hero/through_f.py armor_folder hero_f.glb all|warrior_00,made_magician_03
A line a suit. trousers: square centimetres of legs_f that lie just outside chest_f, in each movement; skin: points of her skin between knee and chest that are seen from eight sides (a point is .36 square cm).
Trousers are counted too much on long robes, whose skirts lie close upon each other: compare with the last version, and look (see_cpu.py)."""
import glob, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(H)))
import numpy as np
from glb import Glb
from zw import args
from mathutils import Vector
from mathutils.bvhtree import BVHTree
AD = os.path.normpath(os.path.join(H, '../../../..')); full = lambda p: p if os.path.isabs(p) else os.path.join(AD, p)
MOVES = [('idle', 0), ('run', 4), ('run', 10), ('walk', 8), ('swing_2h_a', 12), ('ready_1h', 5), ('ride_run', 5), ('sneak', 5)]
def bone(n): return n.replace('mixamorig:', '')
def mesh(g, name, G, nm):
    """corners and faces of one mesh in the pose G"""
    q = next((q for q in g.nodes if q.get('name') == name and 'mesh' in q), None)
    if q is None: return None
    sk = g.j['skins'][q['skin']]; ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = G[[nm[bone(g.nodes[i].get('name', ''))] for i in sk['joints']]] @ ib; P_, F_, at = [], [], 0
    for p in g.j['meshes'][q['mesh']]['primitives']: b = p['attributes']; P = g.acc(b['POSITION']); X = np.einsum('nk,nkij->nij', g.acc(b['WEIGHTS_0']), M[g.acc(b['JOINTS_0']).astype(int)]); P_.append(np.einsum('nij,nj->ni', X[:, :3, :3], P) + X[:, :3, 3]); F_.append(g.acc(p['indices']).astype(int).reshape(-1, 3) + at); at += len(P)
    return np.concatenate(P_), np.concatenate(F_)
def trousers(L, C):
    P, F = L; T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(n, axis=1); n /= np.maximum(ar, 1e-12)[:, None]; tree = BVHTree.FromPolygons(C[0].tolist(), C[1].tolist()); area = 0
    for t, m, s in zip(T, n, ar):
        for w in ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            p, m_ = Vector(np.dot(w, t)), Vector(m); hit = tree.ray_cast(p, -m_, .012)
            if hit[0] is not None and hit[1].dot(m_) >= .5 and tree.ray_cast(p + m_ * .0005, m_, .12)[0] is None: area += s / 8 * 1e4
    return area
def bare(b, ms, hip, low, st=.006):
    P = [b] + ms; at = np.cumsum([0] + [len(m[0]) for m in P]); t = BVHTree.FromPolygons(np.concatenate([m[0] for m in P]).tolist(), np.concatenate([m[1] + i for m, i in zip(P, at)]).tolist()); nb = len(b[1]); n = 0
    for yaw in range(0, 360, 45):
        y, p = math.radians(yaw), math.radians(10); dr = np.array([math.sin(y) * math.cos(p), math.sin(p), math.cos(y) * math.cos(p)]); u = np.array([math.cos(y), 0, -math.sin(y)]); w = np.cross(dr, u)
        for i in np.arange(-.34, .34, st):
            for j in np.arange(-.42, .22, st):
                q = t.ray_cast(Vector(hip + u * i + w * j + dr * 2), Vector(-dr)); n += q[2] is not None and q[2] < nb and .42 < low[q[2]][1] < 1.25 and abs(low[q[2]][0]) < .32
    return n
folder, hero, S = args()[:3]; hero = Glb(full(hero)); nm = {bone(q.get('name', '')): i for i, q in enumerate(hero.nodes)}; CL = {c: hero.clip(c) for c in {m[0] for m in MOVES}}
rest = hero.acc(next(hero.j['meshes'][q['mesh']]['primitives'][0] for q in hero.nodes if q.get('name') == 'body')['attributes']['POSITION']); sums = np.zeros(2); print('%-18s %s' % ('', ' '.join('%s:%d' % m for m in MOVES)))
for s in sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(full(folder), '*.glb')) if 'hero' not in f) if S == 'all' else S.split(','):
    g = Glb(os.path.join(full(folder), s + '.glb')); a, k = [], []
    for c, t in MOVES:
        G = CL[c][min(t, len(CL[c]) - 1)]; ms = {p: mesh(g, p + '_f', G, nm) for p in ('legs', 'chest', 'feet', 'hands')}; b = mesh(hero, 'body', G, nm); a.append(trousers(ms['legs'], ms['chest']) if ms['legs'] and ms['chest'] else 0); k.append(bare(b, [m for m in ms.values() if m], G[nm['Hips'], :3, 3], rest[b[1]].mean(1)))
    sums += sum(a), sum(k); print('%-18s trousers %s = %5.0f   skin %s = %4d' % (s, ' '.join('%5.1f' % x for x in a), sum(a), ' '.join('%3d' % x for x in k), sum(k)), flush=True)
print('together: trousers %.0f, skin %.0f' % tuple(sums))
