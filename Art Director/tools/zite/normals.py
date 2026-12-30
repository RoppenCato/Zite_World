"""no corner without a way it looks. A normal of no length is no number to the shader, and with the glow one such corner can make a whole picture black.
Such a corner takes the way of its faces; if they have none either, that of the nearest good corner.
    python tools/zite/normals.py            says which files have such corners
    python tools/zite/normals.py mend       mends them in the file itself; nothing else changes in it
glb.py calls mend() for every file it writes."""
import glob, json, os, struct, sys
import numpy as np
W = {5120: ('i1', 127.), 5122: ('<i2', 32767.), 5126: ('<f4', 1.)}; I = {5121: 'u1', 5123: '<u2', 5125: '<u4'}
def mend(path, write=True):
    b = bytearray(open(path, 'rb').read()); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o0 = 28 + n; A, V = j.get('accessors', []), j.get('bufferViews', []); many, seen = 0, set()
    def at(i, w, k):
        a = A[i]; v = V[a['bufferView']]; z = np.dtype(w).itemsize; st = v.get('byteStride') or z * k; o = o0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.ndarray((a['count'], k), w, b, o, (st, z))
    for me in j.get('meshes', []):
        for q in me['primitives']:
            t = q['attributes']; i = t.get('NORMAL')
            if i is None or i in seen or A[i]['componentType'] not in W: continue
            seen.add(i); w, one = W[A[i]['componentType']]; N = at(i, w, 3); F = N.astype(float) / one; L = np.linalg.norm(F, axis=1); bad = ~(L > .5)
            if not bad.any(): continue
            many += int(bad.sum())
            if not write: continue
            P = at(t['POSITION'], '<f4', 3).astype(float); f = at(q['indices'], I[A[q['indices']]['componentType']], 1).reshape(-1, 3).astype(int); f = f[bad[f].any(1)]; c = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); S = np.zeros_like(P)
            for k in range(3): np.add.at(S, f[:, k], c)
            good = np.flatnonzero(~bad)
            for v in np.flatnonzero(bad):
                s = S[v]; l = np.linalg.norm(s)
                if not l > 1e-14: s = F[good[np.argmin(((P[good] - P[v]) ** 2).sum(1))]] if len(good) else np.array([0, 1., 0]); l = np.linalg.norm(s)
                F[v] = s / l
            N[bad] = np.round(F[bad] * one) if one > 1 else F[bad]
    if many and write: open(path, 'wb').write(b)
    return many
if __name__ == '__main__':
    M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out', 'game', 'models'); go = sys.argv[1:] == ['mend']; c = 0
    for f in sorted(glob.glob(M + '/**/*.glb', recursive=True)):
        k = mend(f, go)
        if k: c += 1; print('%6d corners %s %s' % (k, 'mended' if go else 'without a way', os.path.relpath(f, M).replace('\\', '/')))
    print(c, 'files')
