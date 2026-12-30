"""The lent movements: python take.py C:/dev/Baldr/library/models/figures/hero.glb man.npz
Keeps of a figure on a man's bones only the movements: how each bone is turned from its rest, in the world (z up, front -y), and where the hips are, 30 poses a second. The movements are Mixamo's (Adobe) and Baldr's own; they may be used (Robin, 2026-12-29)."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def stay(o, name='hit', lag=3):
    """a movement that walks from its place (`hit` went 1.2 m back) keeps only its jerk: where the hips are, less where they were `lag` pictures before"""
    k = 'h_' + name; h = o[k].copy(); was = np.concatenate([np.repeat(h[:1], lag, 0), h[:-lag]]); h[:, :2] = (h - was)[:, :2] + h[0, :2]; h[-1, :2] = h[0, :2]; o[k] = h.astype(o[k].dtype)
import numpy as np
from glb import Glb
N = ['Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head'] + [s + b for s in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def quats(M):
    m = M.reshape(-1, 3, 3); o = np.empty((len(m), 4))
    for i, a in enumerate(m):
        t = np.array([1 + a[0, 0] - a[1, 1] - a[2, 2], 1 - a[0, 0] + a[1, 1] - a[2, 2], 1 - a[0, 0] - a[1, 1] + a[2, 2], 1 + np.trace(a)]); k = t.argmax(); s = 2 * np.sqrt(t[k])
        o[i] = [(t[0] / s, (a[0, 1] + a[1, 0]) / s, (a[0, 2] + a[2, 0]) / s, (a[2, 1] - a[1, 2]) / s), ((a[0, 1] + a[1, 0]) / s, t[1] / s, (a[1, 2] + a[2, 1]) / s, (a[0, 2] - a[2, 0]) / s), ((a[0, 2] + a[2, 0]) / s, (a[1, 2] + a[2, 1]) / s, t[2] / s, (a[1, 0] - a[0, 1]) / s), ((a[2, 1] - a[1, 2]) / s, (a[0, 2] - a[2, 0]) / s, (a[1, 0] - a[0, 1]) / s, t[3] / s)][k]
    return o.reshape(M.shape[:-2] + (4,))
if __name__ == '__main__':
    g = Glb(sys.argv[1]); ix = [g.names.index(n) for n in N]; r = g.rest()[0]; inv = {i: np.linalg.inv(r[i, :3, :3]) for i in ix}; P = r[ix][:, :3, 3] @ C; A = np.array([C.T @ r[i, :3, :3] @ C for i in ix]); o = {'names': np.array(N), 'at': P, 'axes': np.array([C.T @ r[i, :3, :3] for i in ix])}
    for a in g.j['animations']:
        n = a['name']; G = g.clip(n); D = np.stack([C.T @ (G[:, i, :3, :3] @ inv[i]) @ C for i in ix], 1); o['q_' + n] = quats(D).astype('f4'); o['h_' + n] = (G[:, ix[0], :3, 3] @ C).astype('f4')
    stay(o); np.savez_compressed(sys.argv[2], **o); print(len(g.j['animations']), 'movements', os.path.getsize(sys.argv[2]) // 1024, 'KB', np.round(P[:6], 3).tolist())
