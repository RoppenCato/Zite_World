"""Fewer triangles where nobody sees it: thin(parts, n) takes n triangles away from [(Skin, weights)] by drawing one corner into its neighbour, always the one that changes shape, colour, light and weights least. Corners keep what they had; hard edges and open rims stay."""
import heapq
import numpy as np
from zw import Skin
unit_ = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def _nodes(p): q = np.round(p * 2e5).astype(np.int64); _, i = np.unique(q, axis=0, return_inverse=True); return i.ravel()
def thin(parts, n, most=.012):
    """gives the parts back, thinned; most: the dearest corner that may go (metres, more or less)"""
    P, F, C, A, Wt, Nn, off, node, nn, W = [], [], [], [], [], [], [0], [], 0, []
    for s, w in parts:
        if s.n is None: s.normals()
        P.append(s.p); F.append(s.f + off[-1]); C.append(s.c); A.append(np.stack([s.a, s.w, s.k], 1)); Nn.append(s.n); i = _nodes(s.p); node.append(i + nn); nn += i.max() + 1; W.append(np.asarray(w, float)); off.append(off[-1] + len(s.p))
    P, F, C, A, Nn, node, W = (np.concatenate(q) for q in (P, F, C, A, Nn, node, [w.T for w in W])); X = np.zeros((nn, 3)); X[node] = P; F = F.copy(); live = node[F]; good = (live[:, 0] != live[:, 1]) & (live[:, 1] != live[:, 2]) & (live[:, 0] != live[:, 2]); alive = good.copy(); at_ = [set() for _ in range(nn)]
    for i in np.where(good)[0]: [at_[k].add(int(i)) for k in live[i]]
    fn = np.cross(X[live[:, 1]] - X[live[:, 0]], X[live[:, 2]] - X[live[:, 0]]); fn = unit_(fn); Q = np.zeros((nn, 4, 4)); cnt = np.zeros(nn); pl = np.c_[fn, -np.einsum('ij,ij->i', fn, X[live[:, 0]])]; K = np.einsum('ij,ik->ijk', pl, pl)
    for k in range(3): np.add.at(Q, live[good, k], K[good]); np.add.at(cnt, live[good, k], 1)
    E = {}
    for i in np.where(good)[0]:
        a, b, c = live[i]
        for u, v in ((a, b), (b, c), (c, a)): E.setdefault((min(u, v), max(u, v)), []).append(int(i))
    rim = np.zeros(nn, bool)
    for (u, v), fs in E.items():
        if len(fs) == 1: rim[u] = rim[v] = True; d = unit_(X[v] - X[u]); m = unit_(np.cross(d, fn[fs[0]])); q = np.r_[m, -m @ X[u]]; k = np.outer(q, q) * 2; Q[u] += k; Q[v] += k
    F = [list(map(int, f)) for f in F]; node = node.tolist(); gone = np.zeros(nn, bool); ver = np.zeros(nn, int)
    def move(u, v):
        """(cost, which corner becomes which) of drawing u into v; None if it may not be"""
        fu = at_[u]; both = [i for i in fu if i in at_[v]]
        if not both or (rim[u] and len(both) != 1) or len(both) > 2: return None
        nu = {node[k] for i in fu for k in F[i]} - {u}; nv = {node[k] for i in at_[v] for k in F[i]} - {v}; opp = {node[k] for i in both for k in F[i]} - {u, v}
        if (nu & nv) != opp or len(nu) < 3: return None
        to = {}
        for i in both: a = next(k for k in F[i] if node[k] == u); b = next(k for k in F[i] if node[k] == v); to.setdefault(a, b)
        worst = 0.0
        for i in fu:
            if i in both: continue
            t = F[i]; a = next(k for k in t if node[k] == u)
            if a not in to: return None
            j = t.index(a); q0, q1, q2 = X[v], X[node[t[(j + 1) % 3]]], X[node[t[(j + 2) % 3]]]; m = np.cross(q1 - q0, q2 - q0); l = np.linalg.norm(m)
            if l < 1e-9: return None
            c = float(m @ fn[i]) / l
            if c < .55: return None
            worst = max(worst, 1 - c)
        h = np.r_[X[v], 1]; e = float(np.sqrt(max(0, h @ (Q[u] / max(1, cnt[u])) @ h))); L = float(np.linalg.norm(X[u] - X[v])); d = max(np.abs(C[a] - C[b]).max() * .55 + np.abs(A[a] - A[b]).max() * .5 + np.abs(Nn[a] - Nn[b]).max() * .10 + np.abs(W[a] - W[b]).sum() * .30 for a, b in to.items()); return e + L * (d + worst * .35), to
    hp = []
    def push(u, v):
        r = move(u, v)
        if r and r[0] < most: heapq.heappush(hp, (r[0], u, v, ver[u], ver[v]))
    for (u, v) in E: push(u, v); push(v, u)
    left = n; worst = 0
    while left > 0 and hp:
        c, u, v, a, b = heapq.heappop(hp)
        if gone[u] or gone[v] or ver[u] != a or ver[v] != b: continue
        r = move(u, v)
        if not r: continue
        to = r[1]; ring = {node[k] for i in at_[u] for k in F[i]} - {u}
        for i in list(at_[u]):
            if i in at_[v]: alive[i] = False; left -= 1; [at_[node[k]].discard(i) for k in F[i]]; continue
            t = F[i]; j = next(j for j in range(3) if node[t[j]] == u); t[j] = to[t[j]]; at_[v].add(i); q = X[[node[k] for k in t]]; fn[i] = unit_(np.cross(q[1] - q[0], q[2] - q[0]))
        at_[u].clear(); gone[u] = True; Q[v] += Q[u]; cnt[v] += cnt[u]; rim[v] |= rim[u]; worst = max(worst, c); ring.discard(v)
        for w in [v, *ring]: ver[w] += 1
        for w in [v, *ring]:
            for x in {node[k] for i in at_[w] for k in F[i]} - {w}: push(w, x); push(x, w)
    F = np.array(F); o = []; fo = np.cumsum([0] + [len(s.f) for s, _ in parts])
    for i, (s, w) in enumerate(parts):
        f = F[fo[i]:fo[i + 1]][alive[fo[i]:fo[i + 1]]] - off[i]; u, inv = np.unique(f, return_inverse=True); q = Skin(s.p[u], inv.reshape(-1, 3)); q.c, q.a, q.w, q.k, q.n = s.c[u], s.a[u], s.w[u], s.k[u], s.n[u]; o.append((q, np.asarray(w)[:, u]))
    return o, n - left, worst
