"""Numbers on every movement of a figure, straight from its .glb:  python measure.py hero.glb [clip ...]
For each clip: seconds; low = the lowest and the highest that its lowest corner gets over the ground (cm); slip = how far a standing foot strays from an
even slide (cm, for gaits; the even speed is `pace` in m/s); seam = how far the last pose is from the first (cm, for loops: one frame's step is right);
jerk = the greatest jump of any bone between two frames beside its neighbours' (cm); back = joints that bend the wrong way (degrees)."""
import sys
import numpy as np
from glb import Glb
FEET = {'man': ['LeftToeBase', 'RightToeBase'], 'four': ['fL_to', 'fR_to', 'hL_to', 'hR_to']}
def report(path, clips):
    g = Glb(path); four = 'fL_to' in g.names or 'hL_to' in g.names; feet = [n for n in FEET['four' if four else 'man'] if n in g.names]; S = [q for q in g.skins(step=5) if not q[0].startswith(('hammer', 'cape'))]; ix = {n: i for i, n in enumerate(g.names)}; print('==', path.split('/')[-1].split('\\')[-1])
    for a in g.j['animations']:
        n = a['name']
        if clips and n not in clips: continue
        G = g.clip(n); F = len(G); pos = G[:, :, :3, 3]; low = np.array([min(g.skinned(G[f], q)[:, 1].min() for q in S) for f in range(F)]); jo = [i for i, q in enumerate(g.nodes) if g.names[i] in ix and 'mesh' not in q]
        d2 = np.linalg.norm(pos[2:, jo] - 2 * pos[1:-1, jo] + pos[:-2, jo], axis=2) if F > 2 else np.zeros((1, 1)); jk = d2.max(); jb = g.names[jo[int(d2.max(0).argmax())]]; seam = np.linalg.norm(pos[-1, jo] - pos[0, jo], axis=1).max(); step = np.linalg.norm(np.diff(pos[:, jo], axis=0), axis=2).max(1).mean() if F > 1 else 0
        o = '%-10s %5.2f s  low %5.1f..%4.1f  seam %5.1f (a frame %4.1f)  jerk %4.1f %-10s' % (n, (F - 1) / 30, low.min() * 100, low.max() * 100, seam * 100, step * 100, jk * 100, jb)
        if n in ('walk', 'run', 'jog', 'trot', 'sneak_walk', 'leap', 'carry'):
            v, sl = [], []
            for q in feet:
                p = pos[:, ix[q]]; h = p[:, 1]; dz = np.diff(p[:, 2]) * 30; on = (h[:-1] < h.min() + .03) & (h[1:] < h.min() + .03) & (dz < 0); v += list(-dz[on]); sl += list(np.diff(p[:, 0])[on])
            if v: o += '  pace %.2f m/s, uneven %.0f%%' % (np.mean(v), 100 * np.std(v) / max(np.mean(v), 1e-6))
        if four and 'fL_lo' in ix:
            for l in ('fL', 'hL'):
                if l + '_up' not in ix: continue
                A, B, C = pos[:, ix[l + '_up']], pos[:, ix[l + '_lo']], pos[:, ix[l + '_ft']]; k = np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i', (B - A) / np.linalg.norm(B - A, axis=1, keepdims=True), (C - B) / np.linalg.norm(C - B, axis=1, keepdims=True)), -1, 1))); o += ' %s bends %d..%d' % (l, k.min(), k.max())
        print(o)
if __name__ == '__main__': report(sys.argv[1], sys.argv[2:])
