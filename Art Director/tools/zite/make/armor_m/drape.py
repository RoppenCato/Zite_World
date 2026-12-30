"""How a long skirt goes with his legs: its weights, tried out and not guessed. A plain skirt is put on him in some 170 poses of his movements; ten numbers (shares()) say how much hips, thighs and shins each have,
and they are turned until his legs stand out of the cloth as little as may be, without the cloth being stretched much.
    python tools/zite/make/armor_m/drape.py          (plain Python: it reckons only, and needs no place at Blender) writes drape.npz: W [5 bones, rows, columns] over (height Z, angle A: 0 before, 90 his left, 180 behind)
Read by sew.drape(angle, z)."""
import os, sys, time
_H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_H, '..', 'hero')]
try: import bpy
except ImportError:      # nothing here is modelled: what the kit asks of Blender may be missing
    import types
    for _m, _n in (('bpy', ()), ('openvdb', ()), ('mathutils', ('Vector', 'Matrix')), ('mathutils.geometry', ()), ('mathutils.bvhtree', ())):
        q = types.ModuleType(_m); [setattr(q, n, object) for n in _n]; sys.modules[_m] = q
    sys.path.insert(0, os.path.join(_H, '..', '..'))
from zw import *
from rig import *
from man import *
import body as B
BONES = ['Hips', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg']
NA, Z = 32, np.concatenate([[1.0, .955], np.linspace(.91, .08, 12)]); A = np.arange(NA) / NA * TAU
CLIPS = dict(idle=1, walk=1.5, jog=1.5, run=2.5, sprint=2, sit=1.5, sit_ground=.5, cast=1.5, chop=1, leap=1.2, death=.8, hit=.6, attack1=1, heavy=1, ready=1, dodge=.5)
m = B.hero('m'); H = m.head
def poses(n):
    q, h = m._src(n); out = []
    for f in range(len(q)):
        G = dict(zip(PAR, q[f])) if False else {b: q[f][i] for i, b in enumerate(NAMES)}; P = {'Hips': h[f]}
        for b in NAMES:
            if PAR[b]: P[b] = P[PAR[b]] + G[PAR[b]] @ (H[b] - H[PAR[b]])
        out.append((G, P))
    return out
from man import _LN
NAMES = list(_LN)
def caps(G, P):
    """his legs as round posts: (from, to, thick there, thick here)"""
    o = []
    for s, x in (('Left', 1), ('Right', -1)):
        hip, kn, an = P[s + 'UpLeg'], P[s + 'Leg'], P[s + 'Foot']; toe = P[s + 'ToeBase'] + G[s + 'ToeBase'] @ V(0, -.06, 0); o += [(hip + G['Hips'] @ V(x * .01, 0, 0), kn, .108, .080), (kn, an, .080, .058), (an, toe, .062, .050)]
    seat = P['Hips'] + G['Hips'] @ V(0, .02, -.03); o.append((seat + G['Hips'] @ V(.07, 0, 0), seat - G['Hips'] @ V(.07, 0, 0), .115, .115)); return o
def push(x, C_, more=0.0):
    """points out of the posts; gives also how deep they lay"""
    deep = np.zeros(x.shape[:-1])
    for a, b, ra, rb in C_:
        d = b - a; t = np.clip(((x - a) @ d) / (d @ d + 1e-9), 0, 1); n = x - a - t[..., None] * d; l = np.linalg.norm(n, axis=-1) + 1e-9; r = ra + (rb - ra) * t + more; k = np.maximum(0, r - l); deep = np.maximum(deep, k); x = x + n / l[..., None] * k[..., None]
    return x, deep
def rest():
    a = np.interp(Z, [.08, .5, .80, .93, 1.0], [.40, .315, .235, .205, .195]); f = np.interp(Z, [.08, .5, .80, .93, 1.0], [.33, .245, .165, .130, .125]); b = np.interp(Z, [.08, .5, .80, .93, 1.0], [.40, .30, .205, .165, .145]); s, c = np.sin(A), np.cos(A); e = np.where(c > 0, f[:, None], b[:, None]); r = 1 / np.sqrt((s / a[:, None]) ** 2 + (c / e) ** 2); return np.stack([r * s, .012 - r * c, np.broadcast_to(Z[:, None], r.shape)], -1)
X0 = rest(); M = len(Z)
def moved(F, X):
    """where each bone would take the corners: [frames, 5, rows, columns, 3]"""
    return np.array([[(X - H[b]) @ G[b].T + P[b] for b in BONES] for G, P in F])
def shares(q):
    """the weights by a few numbers: how much the thigh has before, beside, behind (f0 f1 f2) and from what height wholly (zt), how sharply left goes over into right before and behind (w0 w2), how much the shin has below the knee before, beside, behind (g0 g1 g2), and from what height (zk)"""
    f0, f1, f2, zt, w0, w2, g0, g1, g2, zk = q; X, ZZ = X0[..., 0] / np.abs(X0[..., 0]).max(1, keepdims=True), X0[..., 2]; co = np.cos(A)[None]; pf, pb = ss(0, 1, co), ss(0, 1, -co); ps = 1 - pf - pb; F = (f0 * pf + f1 * ps + f2 * pb) * ss(.975, zt, ZZ); G = (g0 * pf + g1 * ps + g2 * pb) * ss(zk, .14, ZZ); w = w0 * ss(-.3, .3, co) + w2 * (1 - ss(-.3, .3, co)); L = ss(-1, 1, X / w); R_ = 1 - L; return np.stack([1 - F, F * L * (1 - G), F * R_ * (1 - G), F * L * G, F * R_ * G])
def samples():
    """points on his legs, down to where the hem is: (bone, place at rest, the axis there)"""
    o = []
    for s, x in (('Left', 1), ('Right', -1)):
        for a, b, ra, rb in ((s + 'UpLeg', s + 'Leg', .092, .066), (s + 'Leg', s + 'Foot', .068, .046)):
            for t in ((.25, .5, .75, .98) if 'Up' in a else (.3, .55, .8)):
                for k in range(6): c = H[a] + (H[b] - H[a]) * t; r = ra + (rb - ra) * t; o.append((a, c + V(math.sin(k * TAU / 6) * r, -math.cos(k * TAU / 6) * r + (.012 if 'Up' not in a else 0), 0)))
    return o
SM = samples()
def out_(W, T, Q, fr):
    """how far his legs stand out of the cloth: [frames, samples] metres (nought: inside)"""
    X = np.einsum('brc,fbrcz->frcz', W, T[fr])[:, :, ::2]; f, r, c = X.shape[:3]; i, k = np.meshgrid(np.arange(r - 1), np.arange(c), indexing='ij'); i, k = i.ravel(), k.ravel(); a, d = i * c + k, i * c + (k + 1) % c; F = np.concatenate([np.stack([a, a + c, d + c], 1), np.stack([a, d + c, d], 1), np.stack([np.arange(c) + (r - 1) * c, np.full(c, r * c), (np.arange(c) + 1) % c + (r - 1) * c], 1), np.stack([(np.arange(c) + 1) % c, np.full(c, r * c + 1), np.arange(c)], 1)]); P = np.concatenate([X.reshape(f, -1, 3), X[:, -1].mean(1, keepdims=True) - [0, 0, .25], X[:, 0].mean(1, keepdims=True)], 1); q = Q[fr]; o = np.zeros(q.shape[:2])
    for j in range(f):
        v = P[j][F][None] - q[j][:, None, None]; l = np.linalg.norm(v, axis=-1); n = np.einsum('sti,sti->st', v[:, :, 0], np.cross(v[:, :, 1], v[:, :, 2])); d = l[..., 0] * l[..., 1] * l[..., 2] + (v[:, :, 0] * v[:, :, 1]).sum(-1) * l[..., 2] + (v[:, :, 1] * v[:, :, 2]).sum(-1) * l[..., 0] + (v[:, :, 2] * v[:, :, 0]).sum(-1) * l[..., 1]; w = np.abs(np.arctan2(n, d).sum(1) * 2 / (2 * TAU)); far = np.linalg.norm(P[j][None] - q[j][:, None], axis=-1).min(1); o[j] = np.where(w < .5, far, 0)
    return o
if __name__ == '__main__':
    t0 = time.time(); T, Q, wt, nm = [], [], [], []
    for n, k in CLIPS.items():
        F = poses(n); s = max(1, math.ceil(len(F) / 12)); F = F[::s]; T.append(moved(F, X0)); Q.append(np.array([[(p - H[b]) @ G[b].T + P[b] for b, p in SM] for G, P in F])); wt += [k / len(F)] * len(F); nm += [n] * len(F)
    T, Q, wt, nm = np.concatenate(T), np.concatenate(Q), np.array(wt), np.array(nm); wt /= wt.sum(); fr = np.arange(len(T)); E0 = np.linalg.norm(np.diff(X0, axis=0), axis=-1), np.linalg.norm(np.roll(X0, -1, 1) - X0, axis=-1); print(len(T), 'poses')
    def cost(q, say=False):
        W = shares(q); o = out_(W, T, Q, fr); X = np.einsum('brc,fbrcz->frcz', W, T); s1 = np.linalg.norm(np.diff(X, axis=1), axis=-1) / E0[0] - 1; s2 = np.linalg.norm(np.roll(X, -1, 2) - X, axis=-1) / E0[1] - 1; st = (np.abs(s1).mean((1, 2)) + np.maximum(s2, -.2).clip(-.2, 9).__abs__().mean((1, 2))); hipped = np.linalg.norm(X - T[:, 0], axis=-1).mean((1, 2)); c = (wt * (o.mean(1) * 1000 + 6 * st + 6 * hipped)).sum()
        if say: print('  '.join('%s %.0f%%/%.0f' % (n, 100 * (o[nm == n] > .01).mean(), 1000 * o[nm == n].max()) for n in CLIPS), ' stretch %.2f' % (wt * st).sum())
        return c
    q = np.array([.9, .9, .9, .75, .6, .6, .3, .4, .6, .55]); lo = np.array([.4, .4, .4, .5, .15, .15, 0, 0, 0, .40]); hi = np.array([1, 1, 1, .92, 1.6, 1.6, 1, 1, 1, .62]); step = np.array([.1, .1, .1, .06, .2, .2, .2, .2, .2, .04]); best = cost(q, True); print('start %.2f' % best)
    for rnd_ in range(5):
        for i in range(len(q)):
            for sg in (1, -1):
                while True:
                    z = q.copy(); z[i] = np.clip(z[i] + sg * step[i], lo[i], hi[i])
                    if z[i] == q[i]: break
                    v = cost(z)
                    if v < best - 1e-4: q, best = z, v
                    else: break
        step = step * .6; print('%d: %.2f  %s  (%.0f s)' % (rnd_, best, np.round(q, 2).tolist(), time.time() - t0))
    cost(q, True); W = shares(q); np.savez_compressed(os.path.join(_H, 'drape.npz'), W=W.astype('f4'), Z=Z, A=A); print('%.0f s' % (time.time() - t0))
