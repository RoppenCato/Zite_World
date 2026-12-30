"""Her figure (Robin, 2026-12-30: fuller seat and bust), laid over what is already modelled: the space round her is bent, and with it goes everything that stands in it, body, linen, shirt and every piece of armour.
Nothing can go through anything it did not go through before: outside the skin each push is the same however far out, so a coat keeps its distance from the shirt and the shirt from her. The same for the four soft bones:
how much of a corner they carry is a matter of where it stands, so cloth goes with what is under it.
    python tools/zite/make/hero/figure.py trial          every file of hers from out/game/models bent into work/figure/ (hero_f.glb, armor/*.glb)
    python tools/zite/make/hero/figure.py out            the same in place. A file says that it is done (asset.extras.figure): it is never bent twice
    python tools/zite/make/hero/figure.py straight f.glb ...   is it done?
**After any of her files is made anew** (export.py, the armour's run.py) run it with `out` again.
Modelling measures in here: x to her left, y back, z up, metres; she stands arms straight out. bend(p) and soft(p) take corners [n, 3]."""
import glob, json, os, struct, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(H)))
from glb import Glb
AD = os.path.normpath(os.path.join(H, '../../../..')); VERSION = 1
BUST, SEAT, HIP, WAIST = .058, .066, .034, .010      # how far out, at the most
TUCK, THIGH = .028, .013      # her skin at the hips, and at the thighs, beneath the cloth
def ss(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bell(v, mid, up, down, e=2.0): d = v - mid; return np.exp(-np.abs(d / np.where(d > 0, up, down)) ** e)      # e over 2: rounder, with a flatter top
def bend(p, cape=None):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; a = np.sqrt(x * x + .010 ** 2); sg = x / a; near = ss(.40, .24, a) * ss(1.50, 1.44, z)      # not the arms, not the throat
    b = bell(a, .076, .073, .066, 2.6) * bell(z, 1.294, .092, .068, 2.6) * ss(.015, -.055, y) * near; dy = -BUST * b; dz = -.007 * b
    dx = .016 * bell(z, 1.300, .070, .055) * ss(.04, .10, a) * ss(.055, -.020, y) * ss(.30, .20, a) * ss(1.42, 1.36, z)
    back = np.interp(z, [.50, .70, .80, .90, .95, 1.05], [.085, .094, .111, .139, .140, .094]); side = np.interp(z, [.50, .70, .80, .90, .95, 1.05], [.180, .190, .209, .204, .192, .116])      # where her skin was
    hangs = lambda out: np.where(z < .912, np.exp(-np.abs((z - .912) / (.098 + .22 * ss(.020, .080, out))) ** 2.6), np.exp(-np.abs((z - .912) / .098) ** 2.6))      # what hangs loose goes on straight down from the seat
    mid = bell(a, .078, .098, .078, 2.5); mid = np.where(a < .078, mid + (1 - mid) * ss(.010, .035, y - back), mid)      # what hangs is drawn straight over the middle
    dy = dy + SEAT * hangs(y - back) * mid * ss(-.030, .080, y) * ss(.40, .25, a); dz = dz + .004 * bell(z, .925, .06, .06) * ss(.02, .10, y) * bell(a, .074, .07, .07)
    hz = lambda out: np.where(z < .890, np.exp(-np.abs((z - .890) / (.140 + .20 * ss(.020, .080, out))) ** 2.3), np.exp(-np.abs((z - .890) / .105) ** 2.3)); dx = dx + HIP * hz(a - side) * ss(.020, .140, a) * ss(1.25, 1.15, z)
    dx = dx - WAIST * bell(z, 1.105, .045, .045) * ss(.010, .090, a); 
    if cape is not None:      # a cape falls from the shoulders over the seat and then straight down
        dy = dy + cape * (np.maximum(dy, SEAT * 1.05 * ss(1.46, .96, z) * ss(-.02, .06, y) * ss(.62, .20, a)) - dy); dx = dx + cape * (np.maximum(dx, .6 * HIP * ss(1.40, .92, z) * ss(.03, .16, a)) - dx)
    return p + np.stack([dx * sg, dy, dz], 1)
# the soft bones: parent, where they turn, where they point, and how much they carry
BONES = {'bustL': ('Spine2', (.060, -.030, 1.325), (.076, -.160, 1.298)), 'bustR': ('Spine2', (-.060, -.030, 1.325), (-.076, -.160, 1.298)), 'seatL': ('Hips', (.070, .030, .955), (.076, .180, .925)), 'seatR': ('Hips', (-.070, .030, .955), (-.076, .180, .925))}
FROM = {'bust': ('Spine2', 'Spine1', 'Spine'), 'seat': ('Hips',)}
def soft(p):
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; near = ss(.30, .20, np.abs(x)); f = ss(-.030, -.085, y) * bell(z, 1.300, .070, .060) * near; b = ss(.035, .105, y) * bell(z, .925, .080, .085) * near * .85
    return {'bustL': f * bell(x, .072, .060, .050), 'bustR': f * bell(-x, .072, .060, .050), 'seatL': b * bell(x, .076, .070, .055), 'seatR': b * bell(-x, .076, .070, .055)}
C_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)      # from modelling to the file: x, z, -y
FINE = .002      # a triangle's edge is halved where the bend would leave its middle farther than this from the straight line
def finer(P, F, A, cape, fine):
    """triangles halved where the space bends most, so that skin and cloth lie as close as before; A: what each corner carries, [arrays]. Both sides of a seam are cut alike"""
    for _ in range(4):
        e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(3, -1).T; a, b = P[u[:, 0]], P[u[:, 1]]; c = A[-1][:, cape].sum(1); ca, cb = c[u[:, 0]], c[u[:, 1]]; cut = np.linalg.norm(bend((a + b) / 2, (ca + cb) / 2) - (bend(a, ca) + bend(b, cb)) / 2, axis=1); m = (a + b) / 2; front = (m[:, 1] < 0) & (m[:, 2] > 1.18); cut = cut > np.where(front, fine * .4, fine); cut &= np.linalg.norm(a - b, axis=1) > np.where(front, .5, 1) * 10 * fine
        if not cut.any(): break
        at = np.full(len(u), -1); at[cut] = len(P) + np.arange(cut.sum()); i, k = u[cut].T; P = np.concatenate([P, (P[i] + P[k]) / 2]); A = [np.concatenate([q, (q[i] + q[k]) / 2]) for q in A]; m = at[inv]; o = []
        for t, c in zip(F, m):
            n = (c >= 0).sum()
            if n == 0: o.append(t); continue
            if n == 3: o += [(t[0], c[0], c[2]), (c[0], t[1], c[1]), (c[2], c[1], t[2]), (c[0], c[1], c[2])]; continue
            r_ = int(np.argmax(c >= 0)) if n == 1 else int((np.argmax(c < 0) + 1) % 3); t, c = np.roll(t, -r_), np.roll(c, -r_)      # the first edge is cut
            o += [(t[0], c[0], t[2]), (c[0], t[1], t[2])] if n == 1 else [(c[0], t[1], c[1]), (t[0], c[0], c[1]), (t[0], c[1], t[2])]
        F = np.array([[int(x) for x in q] for q in o])
    return P, F, A
ROOM = .004      # and this much is left between them and her skin
UNDER = .015      # trousers beneath a skirt or a coat are drawn in by this much, so that they stay beneath it when she moves
def hits(P, D, V, T, lo, hi):
    """for each corner P the nearest place along D, between lo and hi, where the surface (V, T) lies; inf where there is none"""
    a, e1, e2 = V[T[:, 0]], V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; mid = V[T].mean(1); rad = np.linalg.norm(V[T] - mid[:, None], axis=2).max(1); o = np.full(len(P), np.inf)
    for i in range(len(P)):
        q = np.linalg.norm(mid - P[i], axis=1) < rad + hi + .005; A, E, G = a[q], e1[q], e2[q]; h = np.cross(np.broadcast_to(D[i], G.shape), G); det = (E * h).sum(1); ok = np.abs(det) > 1e-12; det = np.where(ok, det, 1); s_ = P[i] - A; u = (s_ * h).sum(1) / det; c = np.cross(s_, E); v = (c * D[i]).sum(1) / det; t = (G * c).sum(1) / det
        ok &= (u > -1e-4) & (v > -1e-4) & (u + v < 1.0002) & (t > lo) & (t < hi)
        if ok.any(): o[i] = t[ok].min()
    return o
def covered(P, N, F, V, T):
    """0 to 1: does the cloth (V, T) hang over the corners P of the trousers, at most 8 cm out? Their neighbours are drawn along a little"""
    d = N * [1, 1, .3]; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o = np.zeros(len(P)); up = P[:, 2] > .50; o[up] = hits(P[up], d[up], V, T, -.006, .08) < 1
    _, w = np.unique(np.round(P, 5), axis=0, return_inverse=True); w = w.ravel(); f = w[F]; n = w.max() + 1; k = np.zeros(n); np.maximum.at(k, w, o); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]])
    for _ in range(3): m = np.bincount(e[:, 0], k[e[:, 1]], n) / np.maximum(np.bincount(e[:, 0], minlength=n), 1); k = .5 * k + .5 * m
    return k[w]
SKIN = []
HERO = os.path.join(AD, 'out', 'game', 'models', 'hero', 'hero_f.glb')
def skin():
    """her skin as it is now, bent, from hero_f.glb"""
    if not SKIN: g = Glb(HERO); assert g.j['asset'].get('extras', {}).get('figure'), 'hero_f.glb first'; p = next(g.j['meshes'][q['mesh']]['primitives'][0] for q in g.j['nodes'] if q.get('name') == 'body' and 'mesh' in q); SKIN.extend([g.acc(p['attributes']['POSITION']) @ C_, g.acc(p['indices']).astype(int).reshape(-1, 3)])
    return SKIN
TAUT = {'warrior_00.glb'}      # suits laced in front: their laces go straight across the middle, not down into it
def laces(P, F):
    """the small pieces that lie across the middle of her chest: for each corner how far out its lace reaches, or 0"""
    _, w = np.unique(np.round(P, 5), axis=0, return_inverse=True); w = w.ravel(); f = w[F]; lab = np.arange(w.max() + 1)
    while True:
        m = lab[f].min(1); new = lab.copy(); np.minimum.at(new, f.ravel(), np.repeat(m, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    o = np.zeros(len(P)); l = lab[w]
    for k in np.unique(l):
        q = l == k; a, b = P[q].min(0), P[q].max(0)
        if a[0] < -.015 and b[0] > .015 and max(-a[0], b[0]) < .05 and b[1] < -.05 and a[2] > 1.08 and b[2] < 1.40: o[q] = max(-a[0], b[0])
    return o
def quat(R):
    """[n, 3, 3] to [n, 4], x y z w"""
    o = np.empty((len(R), 4)); K = np.empty((len(R), 4, 4)); a, b, c, d, e, f, g_, h, i = (R[:, k // 3, k % 3] for k in range(9))
    K[:, 0] = np.stack([a - e - i, b + d, c + g_, h - f], 1); K[:, 1] = np.stack([b + d, e - a - i, f + h, c - g_], 1); K[:, 2] = np.stack([c + g_, f + h, i - a - e, d - b], 1); K[:, 3] = np.stack([h - f, c - g_, d - b, a + e + i], 1); return np.linalg.eigh(K)[1][:, :, -1]
def arms(g, push):
    """her hands keep their distance from the wider hips: each upper arm is turned out just as much as the hip under the hand went out, in every movement. Gives the most it turns, in degrees"""
    j = g.j; N = {q.get('name', '').replace('mixamorig:', ''): i for i, q in enumerate(j['nodes'])}; W0 = g.rest()[0]; hips = N['Hips']; most = 0; mesh = next(q for q in g.skins(['body']))
    for a in j['animations']:
        long = max((q['input'] for q in a['samplers']), key=lambda i: j['accessors'][i]['count']); ts = g.acc(long)[:, 0]; T = [np.array([q.get(k, d) for q in g.nodes], float)[None].repeat(len(ts), 0) for k, d in (('translation', [0, 0, 0]), ('rotation', [0, 0, 0, 1]), ('scale', [1, 1, 1]))]
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; x, y = g.acc(q['input'])[:, 0], g.acc(q['output']).copy(); k = ('translation', 'rotation', 'scale').index(c['target']['path'])
            if k == 1:
                for n in range(1, len(y)): y[n] *= 1 if y[n] @ y[n - 1] >= 0 else -1
            o = np.stack([np.interp(ts, x, y[:, n]) for n in range(y.shape[1])], 1); T[k][:, c['target']['node']] = o / np.linalg.norm(o, axis=1, keepdims=True) if k == 1 else o
        G = g.world(*T); H = G[:, hips] @ np.linalg.inv(W0[hips])
        for sd in ('Left', 'Right'):
            A, D = N[sd + 'Arm'], N[sd + 'Hand']; _, P, J, w, IB, JN = mesh; own = np.where(J == D, w, 0).sum(1) > .6; p0 = P[own].mean(0); fist = (G[:, D] @ np.linalg.inv(W0[D]) @ np.append(p0, 1))[:, :3]; at = np.linalg.solve(H, np.append(fist, np.ones((len(fist), 1)), 1)[..., None])[:, :3, 0]
            m = at @ C_; pu = (bend(m) - m)[:, 0] * ss(.36, .20, np.abs(m[:, 1])) * ss(1.20, 1.05, m[:, 2]); pu = np.where(np.sign(pu) == np.sign(m[:, 0]), pu, 0); go = np.einsum('nij,nj->ni', H[:, :3, :3], np.stack([pu, 0 * pu, 0 * pu], 1))
            v = fist - G[:, A, :3, 3]; u = v + go; v, u = v / np.linalg.norm(v, axis=1, keepdims=True), u / np.linalg.norm(u, axis=1, keepdims=True); ax = np.cross(v, u); co = (v * u).sum(1); X = np.zeros((len(v), 3, 3)); X[:, 0, 1], X[:, 0, 2], X[:, 1, 0], X[:, 1, 2], X[:, 2, 0], X[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]
            deg = np.degrees(np.arccos(np.clip(co, -1, 1))).max()
            if deg < .15: continue
            most = max(most, deg); R = np.eye(3) + X + X @ X / (1 + co)[:, None, None]; L = np.linalg.inv(G[:, g.par[A], :3, :3]) @ R @ G[:, A, :3, :3]; q = quat(L)
            for n in range(1, len(q)): q[n] *= 1 if q[n] @ q[n - 1] >= 0 else -1
            c = next((c for c in a['channels'] if c['target'] == {'node': A, 'path': 'rotation'}), None)
            if c is None: a['samplers'].append({}); c = {'sampler': len(a['samplers']) - 1, 'target': {'node': A, 'path': 'rotation'}}; a['channels'].append(c)
            a['samplers'][c['sampler']] = {'input': long, 'output': push(q.astype('<f4'), 'VEC4', 5126), 'interpolation': 'LINEAR'}
    return most
def dress(src, dst, only=None, clip=False):
    g = Glb(src); j = g.j; done = j['asset'].get('extras', {}).get('figure')
    if done: return False
    B = bytearray(g.bin); B += b'\0' * (-len(B) % 4); names = [q.get('name', '').replace('mixamorig:', '') for q in j['nodes']]; sk = j['skins'][0]; J = list(sk['joints']); jn = [names[i] for i in J]; whole = g.rest()[0]
    def push(arr, ty, ct): 
        while len(B) % 4: B.append(0)
        j['bufferViews'].append({'buffer': 0, 'byteOffset': len(B), 'byteLength': arr.nbytes}); B.extend(arr.tobytes()); j['accessors'].append({'bufferView': len(j['bufferViews']) - 1, 'componentType': ct, 'count': len(arr), 'type': ty}); return len(j['accessors']) - 1
    if j.get('animations'): print('  arms turned out %.1f degrees at the most' % arms(g, push))
    ib = g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4); new = {}
    for n, (par, a, b) in BONES.items():
        pi = names.index(par); a, b = C_ @ np.array(bend(np.array([a], float))[0]), C_ @ np.array(bend(np.array([b], float))[0]); y = (b - a) / np.linalg.norm(b - a); x = np.array([1., 0, 0]); x = x - y * (x @ y); x /= np.linalg.norm(x); A = np.stack([x, y, np.cross(x, y)], 1); W = np.eye(4); W[:3, :3] = A; W[:3, 3] = a; L = np.linalg.inv(whole[pi]) @ W; R = L[:3, :3]
        w = np.sqrt(max(0, 1 + np.trace(R))) / 2; q = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (4 * w); j['nodes'].append({'name': n, 'translation': L[:3, 3].tolist(), 'rotation': [*q.tolist(), float(w)]}); k = len(j['nodes']) - 1; j['nodes'][pi].setdefault('children', []).append(k); new[n] = len(J); J.append(k); ib = np.concatenate([ib, np.linalg.inv(W).T[None]])
    sk['joints'] = J; sk['inverseBindMatrices'] = push(ib.astype('<f4').reshape(-1, 16), 'MAT4', 5126); trunk = {k: [jn.index(q) for q in v if q in jn] for k, v in FROM.items()}; far = 0
    over = next((j['meshes'][q['mesh']]['primitives'] for q in j['nodes'] if 'mesh' in q and only and q['name'] == 'chest_f'), []); V = np.concatenate([g.acc(p['attributes']['POSITION']) @ C_ for p in over]) if over else None; at = np.cumsum([0] + [j['accessors'][p['attributes']['POSITION']]['count'] for p in over]); T = np.concatenate([g.acc(p['indices']).astype(int).reshape(-1, 3) + i for p, i in zip(over, at)]) if over else None      # as it was before it is bent
    tri = [0, 0]; cape = [i for i, q in enumerate(jn) if q.startswith('cape')]
    for q in j['nodes']:
        if 'mesh' not in q or 'skin' not in q or only and not q['name'].endswith(only): continue
        for pr in j['meshes'][q['mesh']]['primitives']:
            A = pr['attributes']; assert set(A) <= {'POSITION', 'NORMAL', 'COLOR_0', 'JOINTS_0', 'WEIGHTS_0'}, set(A)
            # the skin goes a little less far than the cloth over it, so that they keep apart in the folds
            P = g.acc(A['POSITION']) @ C_; N = g.acc(A['NORMAL']) @ C_; f = g.acc(pr['indices']).astype(int).reshape(-1, 3); jo, w = g.acc(A['JOINTS_0']).astype(int), g.acc(A['WEIGHTS_0']); K = g.acc(A['COLOR_0']); W = np.zeros((len(P), len(J))); np.add.at(W, (np.arange(len(P))[:, None], jo), w); tri[0] += len(f)
            P, f, (N, K, W) = finer(P, f, [N, K, W], cape, FINE if only else FINE / 2); c = W[:, cape].sum(1); tri[1] += len(f); k = {'body': .93, 'under': .965}.get(q['name'], 1.0); Q = P + k * (bend(P, c) - P); la = laces(P, f) if os.path.basename(src) in TAUT and q['name'] == 'chest_f' else np.zeros(len(P)); ti = la > 0; h = .0015; D = np.stack([(bend(P + np.eye(3)[i] * h, c) - bend(P - np.eye(3)[i] * h, c)) / (2 * h) for i in range(3)], 2)      # D[n, out, in]
            M = np.linalg.solve(D.transpose(0, 2, 1), N[..., None])[..., 0]; M /= np.maximum(np.linalg.norm(M, axis=1, keepdims=True), 1e-9); assert (np.linalg.det(D) > .2).all(), 'the space folds'; far = max(far, np.abs(Q - P).max()); S = soft(P)
            if ti.any(): e = P[ti].copy(); e[:, 0] = np.where(e[:, 0] < 0, -1, 1) * la[ti]; e = bend(e) - e; e[:, 0] *= np.abs(P[ti, 0]) / la[ti]; Q[ti] = P[ti] + e; M[ti] = N[ti]; print('  %d corners of laces drawn straight' % ti.sum())
            for k in ('bust', 'seat'):
                t = W[:, trunk[k]].sum(1); l, r = S[k + 'L'], S[k + 'R']; W[:, new[k + 'L']] = t * l; W[:, new[k + 'R']] = t * r; W[:, trunk[k]] *= np.maximum(1 - l - r, 0)[:, None]
            
            if q['name'] == 'legs_f' and over:
                u = covered(P, N, f, V, T); d = u * (.008 * ss(.52, .66, P[:, 2]) + (UNDER - .008) * ss(.72, .82, P[:, 2])); m = d > .0005; gap = np.full(len(P), 9.0); gap[m] = hits(Q[m], -M[m], *skin(), 0, .03); d = np.minimum(d, np.maximum(gap - ROOM, 0)); Q = Q - M * d[:, None];      # no farther in than her skin allows
                print('  %d of %d corners of the trousers lie under something' % ((u > .5).sum(), len(u)))
            if q['name'] == 'body': Q = Q - M * ((TUCK * ss(.70, .80, P[:, 2]) * ss(1.17, 1.07, P[:, 2]) + THIGH * ss(.50, .60, P[:, 2]) * ss(.80, .70, P[:, 2]) + .008 * ss(.40, .50, P[:, 2]) * ss(.60, .50, P[:, 2])) * ss(.34, .26, np.abs(P[:, 0])))[:, None]      # hips and belly are always under cloth: drawn in, so that nothing shows when she sits; the thighs a little, for the tights
            o = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .01] = 0; w /= w.sum(1, keepdims=True); Q = (Q @ C_.T).astype('<f4'); A['POSITION'] = push(Q, 'VEC3', 5126); j['accessors'][A['POSITION']].update(min=[float(x) for x in Q.min(0)], max=[float(x) for x in Q.max(0)]); A['NORMAL'] = push((M @ C_.T).astype('<f4'), 'VEC3', 5126)
            A['COLOR_0'] = push(np.round(np.clip(K, 0, 1) * 65535).astype('<u2'), 'VEC4', 5123); j['accessors'][A['COLOR_0']]['normalized'] = True; A['JOINTS_0'] = push(np.where(w > 0, o, 0).astype('u1'), 'VEC4', 5121); A['WEIGHTS_0'] = push(w.astype('<f4'), 'VEC4', 5126); pr['indices'] = push(f.astype('<u2' if len(P) < 65536 else '<u4').reshape(-1, 1), 'SCALAR', 5123 if len(P) < 65536 else 5125)
    if clip:      # a movement only for looking: the four thrown up and down, to and fro
        n = 9; t = push((np.arange(n) / 30).astype('<f4').reshape(-1, 1), 'SCALAR', 5126); j['accessors'][t].update(min=[0.0], max=[(n - 1) / 30]); base = next(q for q in j['animations'] if q['name'] == 'idle'); c = json.loads(json.dumps(base)); c['name'] = 'soft'
        for bn in BONES:
            r0 = np.array(j['nodes'][names.index('Hips') if 0 else [q.get('name') for q in j['nodes']].index(bn)]['rotation']); K = []
            for ang, ax in ((0, 0), (clip, 0), (-clip, 0), (clip, 2), (-clip, 2), (clip * .7, 0), (-clip * .7, 0), (0, 0), (0, 0)): s, c0 = np.sin(np.radians(ang) / 2), np.cos(np.radians(ang) / 2); d = np.zeros(3); d[ax] = s; K.append(np.array([*(r0[3] * d + c0 * r0[:3] + np.cross(r0[:3], d)), r0[3] * c0 - r0[:3] @ d]))
            c['samplers'].append({'input': t, 'output': push(np.array(K, '<f4'), 'VEC4', 5126), 'interpolation': 'LINEAR'}); c['channels'].append({'sampler': len(c['samplers']) - 1, 'target': {'node': [q.get('name') for q in j['nodes']].index(bn), 'path': 'rotation'}})
        j['animations'].append(c)
    B = tidy(j, B); j['asset'].setdefault('extras', {})['figure'] = VERSION; B += b'\0' * (-len(B) % 4); j['buffers'][0]['byteLength'] = len(B); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(B)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print('  %-22s %6d triangles, %d before' % (os.path.basename(dst), tri[1], tri[0])); return far
def tidy(j, B):
    """only what is still used stays in the file"""
    use = {}; U = lambda i: use.setdefault(i, len(use))
    for m in j['meshes']:
        for p in m['primitives']: p['attributes'] = {k: U(v) for k, v in p['attributes'].items()}; p['indices'] = U(p['indices'])
    for k in j['skins']: k['inverseBindMatrices'] = U(k['inverseBindMatrices'])
    for c in j.get('animations', []):
        for q in c['samplers']: q['input'], q['output'] = U(q['input']), U(q['output'])
    views = {}; V = lambda i: views.setdefault(i, len(views)); acc = [j['accessors'][i] for i in use]
    for a in acc: a['bufferView'] = V(a['bufferView'])
    o = bytearray(); bv = []
    for i in views: v = dict(j['bufferViews'][i]); at = v.get('byteOffset', 0); o += b'\0' * (-len(o) % 4); v['byteOffset'] = len(o); o += B[at:at + v['byteLength']]; bv.append(v)
    j['accessors'], j['bufferViews'] = acc, bv; return o
def files():
    M = os.path.join(AD, 'out', 'game', 'models'); return [(os.path.join(M, 'hero', 'hero_f.glb'), None)] + [(f, '_f') for f in sorted(glob.glob(os.path.join(M, 'armor', '*.glb')))]
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'straight':
        for f in a[1:]: print(f, Glb(f).j['asset'].get('extras', {}).get('figure', 'not bent'))
        sys.exit()
    T = os.path.join(AD, 'work', 'figure'); n = 0
    for f, only in files():
        dst = f if a[0] == 'out' else os.path.join(T, os.path.basename(f) if only is None else os.path.join('armor', os.path.basename(f))); r = dress(f, dst, only, clip=float(a[1]) if len(a) > 1 and only is None and a[0] == 'trial' else False); n += r is not False
        if r is False or only is None: print(os.path.basename(f), 'already bent' if r is False else 'bent, at most %.3f m' % r)
    print(n, 'files bent')
