"""Does bare skin look out of the shoes?   python -B tools/zite/make/armor_m/soles.py [magician|warrior] [00,01,..] [try] [clips=run,sprint] [n=6] [piece=feet|chest]
From the middle of every triangle of the finished hero's feet (below the knee's hose, z .33) a ray goes outward: where it meets no shoe within 30 cm the skin is bare. Said for him and her, for each movement: how many triangles are bare
at the worst moment, how thin the shoe is over the sole there, and where the bare ones lie at rest (the ankle's rim aside). piece=chest does the same for trunk and upper arms under a robe worn without a mantle (the armpits aside, whose creases face each other)."""
import os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); AD = os.path.abspath(os.path.join(H, '..', '..', '..', '..')); sys.path.insert(0, os.path.join(AD, 'tools', 'zite'))
from glb import Glb
K = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); A = [a for a in sys.argv[1:] if '=' not in a]; T = 'try' in A; A = [a for a in A if a != 'try']; who = next((a for a in A if a.isalpha()), 'magician'); tiers = next((a for a in A if a[0].isdigit()), ','.join('%02d' % i for i in range(13))).split(',')
def tris(g, name):
    q = next(m for m in g.j['meshes'] if m['name'] == name); return np.concatenate([g.acc(p['indices']).reshape(-1, 3).astype(int) for p in q['primitives']])
def first(O, D, P, F, far):
    """how far each ray goes before it meets the shoe (inf: it does not)"""
    a, e1, e2 = P[F[:, 0]], P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]; h = np.cross(D[:, None], e2[None]); det = (h * e1).sum(-1); iv = 1 / np.where(np.abs(det) < 1e-12, 1e-12, det); s = O[:, None] - a; u = (s * h).sum(-1) * iv; q = np.cross(s, np.broadcast_to(e1, s.shape)); v = (D[:, None] * q).sum(-1) * iv; t = (q * e2).sum(-1) * iv
    return np.where((u > -.001) & (v > -.001) & (u + v < 1.001) & (t > 0) & (t < far), t, np.inf).min(1)
piece = K.get('piece', 'feet')
for x in 'mf':
    g = Glb(os.path.join(AD, 'out/game/models/hero/hero_%s.glb' % x)); sk = g.skins(['body'])[0]; F = tris(g, 'body'); R = sk[1]; F = F[((R[F][:, :, 1] < .33) if piece == 'feet' else (R[F][:, :, 1] < np.where(np.abs(R[F][:, :, 0]) > .14, 1.60, 1.46)) & (R[F][:, :, 1] > 1.00) & (np.abs(R[F][:, :, 0]) < .46)).all(1)]; cl = K.get('clips', 'run,sprint').split(','); n = int(K.get('n', 6)); G = {'rest': g.rest()}
    for c in cl: q = g.clip(c); G[c] = q[np.linspace(0, len(q) - 1, n).astype(int)]
    for t in tiers:
        p = os.path.join(AD, 'work/armor_m/try' if T else 'out/game/models/armor', '%s_%s.glb' % (who, t))
        if not os.path.exists(p): continue
        a = Glb(p)
        if not any(m['name'] == piece + '_' + x for m in a.j['meshes']): continue
        s = a.skins([piece + '_' + x])[0]; f = tris(a, piece + '_' + x); to = np.array([g.names.index(q) if q in g.names else 0 for q in a.names]); say = []
        for c, Q in G.items():
            worst, thin, spots = 0, 9, None
            for M in Q:
                b = g.skinned(M, sk); w = a.skinned(M[to], s); m = b[F].mean(1); d = np.cross(b[F[:, 1]] - b[F[:, 0]], b[F[:, 2]] - b[F[:, 0]]); ln = np.linalg.norm(d, axis=1); d = d / (ln[:, None] + 1e-12); r = first(m, d, w, f, .30); r[ln < 1e-9] = 1; rest = R[F].mean(1); bare = np.isinf(r) & (True if piece == 'feet' else ~((rest[:, 1] < 1.405) & (np.abs(rest[:, 0]) > .13))); sole = rest[:, 1] < .012
                if bare.sum() > worst: worst, spots = int(bare.sum()), rest[bare]
                thin = min(thin, r[sole].min()) if sole.any() else thin
            say.append('%s %d bare, sole %.3f%s' % (c, worst, thin, '' if spots is None else ' at ' + ' '.join('(%.2f %.2f %.2f)' % tuple(np.array([q[0], -q[2], q[1]])) for q in spots[:int(K.get('say', 4))])))
        print(t, x, '; '.join(say), flush=True)
