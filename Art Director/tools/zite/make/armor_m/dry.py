"""A rehearsal of the tiers in plain Python, one at a time and at low priority: finds the faults in a cloth_XX.py without holding a place at Blender. The clothes come out nearly as they will be (triangles cut a little otherwise, no soft dark in the folds).
    python tools/zite/make/armor_m/dry.py 03,04 [m|f] [only=chest]          writes work/armor_m/try/ like run.py .. try"""
import os, sys, types, ctypes, math
if os.name == 'nt': ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
import numpy as np
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(_H, '..', '..'))
_cross = np.cross
def cross_(a, b, *q, **k): a, b = np.asarray(a, float), np.asarray(b, float); return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0] if a.shape[-1] == 2 and b.shape[-1] == 2 and not q and not k else _cross(a, b, *q, **k)
np.cross = cross_
class Matrix:
    @staticmethod
    def Rotation(t, n, ax): c, s = math.cos(t), math.sin(t); return np.array({'X': [[1, 0, 0], [0, c, -s], [0, s, c]], 'Y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'Z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)
class Vector(tuple):
    def __new__(cls, q): return tuple.__new__(cls, [float(x) for x in q])
def _a(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
def _ears(P, L):
    """triangles of the ring L of points P, ear by ear"""
    L = list(L); T = []
    while len(L) > 3:
        n = len(L); best = None
        for i in range(n):
            a, b, c = L[i - 1], L[i], L[(i + 1) % n]; k = _a(P[a], P[b], P[c])
            if k <= 1e-14: continue
            if any(q not in (a, b, c) and P[q] != P[a] and P[q] != P[b] and P[q] != P[c] and _a(P[a], P[b], P[q]) >= 0 and _a(P[b], P[c], P[q]) >= 0 and _a(P[c], P[a], P[q]) >= 0 for q in L): continue
            l = max((P[a][0] - P[c][0]) ** 2 + (P[a][1] - P[c][1]) ** 2, 1e-12); w = k / l
            if best is None or w > best[0]: best = (w, i, (a, b, c))
        if best is None: L.pop(0); continue
        T.append(best[2]); L.pop(best[1])
    T.append(tuple(L)); return T
def tessellate_polygon(loops):
    P = [tuple(q[:2]) for l in loops for q in l]; n = len(P); s = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); return _ears(P, range(n) if s > 0 else range(n - 1, -1, -1))
def delaunay_2d_cdt(V_, E, F, mode, eps, *_):
    P = [tuple(q[:2]) for q in V_]; nx = {}; [nx.setdefault(a, b) for a, b in E]; seen = set(); loops = []
    for a in nx:
        if a in seen: continue
        l = [a]; seen.add(a)
        while nx.get(l[-1]) not in seen and nx.get(l[-1]) is not None: l.append(nx[l[-1]]); seen.add(l[-1])
        loops.append(l)
    ar = lambda l: sum(P[l[i - 1]][0] * P[l[i]][1] - P[l[i]][0] * P[l[i - 1]][1] for i in range(len(l))) / 2; loops = [l if ar(l) > 0 else l[::-1] for l in loops if len(l) > 2]; loops.sort(key=lambda l: -ar(l))
    def inside(q, l): c = False; [c := (not c) if (P[l[i]][1] > q[1]) != (P[l[i - 1]][1] > q[1]) and q[0] < (P[l[i - 1]][0] - P[l[i]][0]) * (q[1] - P[l[i]][1]) / (P[l[i - 1]][1] - P[l[i]][1]) + P[l[i]][0] else c for i in range(len(l))]; return c
    kids = {i: [] for i in range(len(loops))}
    for i in range(1, len(loops)):
        up = [j for j in range(i) if inside(P[loops[i][0]], loops[j])]
        if up: kids[up[-1]].append(i)
    T = []
    for i, R in enumerate(loops):      # every ring filled down to the rings right inside it; what is a hole the caller throws out
        for j_ in kids[i]:
            h = loops[j_][::-1]; d = min(((P[a][0] - P[b][0]) ** 2 + (P[a][1] - P[b][1]) ** 2, x, y) for x, a in enumerate(R) for y, b in enumerate(h)); x, y = d[1:]; R = R[:x + 1] + h[y:] + h[:y + 1] + R[x:]
        T += _ears(P, R)
    hold = {frozenset(e) for e in E}
    for _ in range(4):  # better shaped triangles
        M = {}; ch = 0
        for k, t in enumerate(T):
            for e in range(3): M.setdefault(frozenset((t[e], t[(e + 1) % 3])), []).append(k)
        used = set()
        for e, ks in M.items():
            if len(ks) != 2 or e in hold or used & set(ks): continue
            a, b = tuple(e); c = next(x for x in T[ks[0]] if x not in e) if len(set(T[ks[0]]) - e) else None; d = next((x for x in T[ks[1]] if x not in e), None)
            if c is None or d is None or c == d: continue
            if _a(P[a], P[b], P[c]) < 0: a, b = b, a
            if _a(P[a], P[d], P[c]) <= 1e-12 or _a(P[d], P[b], P[c]) <= 1e-12: continue
            f = lambda p, q, r: (lambda u, v: math.atan2(abs(u[0] * v[1] - u[1] * v[0]), u[0] * v[0] + u[1] * v[1]))((q[0] - p[0], q[1] - p[1]), (r[0] - p[0], r[1] - p[1]))
            if f(P[c], P[a], P[b]) + f(P[d], P[a], P[b]) > math.pi + 1e-6: T[ks[0]] = (a, d, c); T[ks[1]] = (d, b, c); used |= set(ks); ch = 1
        if not ch: break
    return [Vector(q) for q in P], [], T, [], [], []
class BVHTree:
    @staticmethod
    def FromPolygons(*a): return BVHTree()
    def ray_cast(s, *a): return None, None, None, None
for m, kw in (('bpy', {}), ('openvdb', {}), ('mathutils', dict(Vector=Vector, Matrix=Matrix)), ('mathutils.geometry', dict(tessellate_polygon=tessellate_polygon, delaunay_2d_cdt=delaunay_2d_cdt)), ('mathutils.bvhtree', dict(BVHTree=BVHTree))): q = types.ModuleType(m); q.__dict__.update(kw); sys.modules[m] = q
import kit
def nets(d, lo, h, iso=0.0):
    """the skin of a field as quads, cell by cell"""
    v = d - iso; I = v < 0; n = np.array(d.shape); S = np.zeros(n - 1, int); O = np.zeros((*(n - 1), 3)); C_ = np.zeros(n - 1); X = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; at_ = lambda A, q: A[q[0]:n[0] - 1 + q[0], q[1]:n[1] - 1 + q[1], q[2]:n[2] - 1 + q[2]]
    for a in X:
        for e in range(3):
            if a[e]: continue
            b = list(a); b[e] = 1; va, vb = at_(v, a), at_(v, b); m = (va < 0) != (vb < 0); t = np.where(m, va / np.where(m, va - vb, 1), 0)
            for k in range(3): O[..., k] += m * (a[k] + (t if k == e else 0))
            C_ += m
    act = C_ > 0; S[act] = np.arange(act.sum()); p = (np.argwhere(act) + O[act] / C_[act][:, None]) * h + lo; Q = []
    for e in range(3):
        u, w = [k for k in range(3) if k != e]; sl0 = [slice(1, -1)] * 3; sl0[e] = slice(0, -1); sl1 = [slice(1, -1)] * 3; sl1[e] = slice(1, None); A, B_ = I[tuple(sl0)], I[tuple(sl1)]; g = np.argwhere(A != B_); g[:, u] += 1; g[:, w] += 1; ff = A[A != B_]; du, dw = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]; q = np.stack([S[tuple(g.T)], S[tuple((g - du).T)], S[tuple((g - du - dw).T)], S[tuple((g - dw).T)]], 1); fl = ff ^ (e == 1); Q.append(np.where(fl[:, None], q, q[:, ::-1]))
    return p, np.concatenate(Q)
def _mesh(s, tris, iso=0.0, keep=None):
    p, q = nets(s.d, s.lo, s.vox, iso); n = len(q) * 2
    if tris and n > tris:
        h = s.vox * math.sqrt(n / tris) * .97; hi = s.lo + (np.array(s.n) - 1) * s.vox; m = np.maximum(((hi - s.lo) / h).astype(int) + 2, 3); G = np.stack(np.meshgrid(*[s.lo[i] + np.arange(m[i]) * h for i in range(3)], indexing='ij'), -1).reshape(-1, 3); o = ((G < s.lo) | (G > hi)).any(1); d = np.concatenate([s.at(G[i:i + 200000]) for i in range(0, len(G), 200000)]); d[o] = np.maximum(d[o], h * .3); p, q = nets(d.reshape(m), s.lo, h, iso)
    return kit.Skin.of(p, [tuple(f) for f in q.tolist()])
kit.Field.mesh = _mesh; kit.Skin.thin = lambda s, tris, keep=None: s
import zw
zw.rays_ = lambda s, reach, n=18, ground=None, seed=0: np.zeros(len(s.p))
if __name__ == '__main__':
    a = sys.argv[1:]; a += [] if any(x in ('m', 'f', 'mf') for x in a) else ['m']; sys.argv = [sys.argv[0], '--', *a, 'try']; exec(compile(open(os.path.join(_H, 'run.py'), encoding='utf8').read(), 'run.py', 'exec'), {'__name__': '__main__', '__file__': os.path.join(_H, 'run.py')})
