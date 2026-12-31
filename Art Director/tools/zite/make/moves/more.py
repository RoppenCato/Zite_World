"""The movements the 44 lent ones lack, made again:   python tools/zite/make/moves/more.py                         writes tools/zite/lend/more.npz (what man.py lends beside man.npz)
    python tools/zite/make/moves/more.py try work/moves/t.glb [only=a,b]    puts them on the test figure (work/moves/dummy.glb, from dummy.py; on=hero.glb: on another) to be looked at with look.py;   
    python tools/zite/make/moves/more.py check work/moves/t.glb             feet that slide, what is under the ground, loops that jump
fights.py holds the hero's stands, blows and spells, two.py those with a great weapon in each hand, folk.py what people do and the foes' great ones, hand.py how they are written. No Blender needed, half a minute.
In the file: q_<name> [poses, 22, 4] each bone's turn in the world against its rest (xyzw, z up, front -y), h_<name> the hips' place, 30 a second, a loop without its closing pose; loops: the names that go round; hits: when a blow lands or a thing is let go, in seconds ('name seconds')."""
from hand import *
import fights
import folk
import two
sys.path.insert(0, ZITE)
def quats(M):
    m = M.reshape(-1, 3, 3); return np.array([quat(a) for a in m]).reshape(M.shape[:-2] + (4,))
def build(only=None):
    b = Bones(); p = Hero(b, easy=True); [write(p, n) for n in BOOK if not only or n in only]; return b
def check(b, path=None):
    """what is under the ground, which standing foot slides (cm between two poses, the ball of it), which loop jumps"""
    P0 = b.P0; par = {'LeftToeBase': ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'LeftToeBase'], 'RightToeBase': ['RightUpLeg', 'RightLeg', 'RightFoot', 'RightToeBase']}; g = Glb(path); S = g.skins(['body'], 3)
    for n, fr in b.done.items():
        o = ''; G = g.clip(n); low = np.array([min(g.skinned(G[f], q)[:, 1].min() for q in S) for f in range(len(G))])
        if low.min() < -.012: o += '   under the ground by %.0f cm at %.2f' % (-low.min() * 100, low.argmin() / 30)
        for e, C in par.items():
            q = []
            for T, P in fr:
                p, last = P['Hips'], 'Hips'
                for c in C: p = p + T[last] @ (P0[c] - P0[last]); last = c
                q.append(p)
            q = np.array(q); on = (q[:-1, 1] < .035) & (q[1:, 1] < .035); d = np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1) * 100 * on
            if len(d) and d.max() > 1.2 and n not in ('charge_run', 'spin_loop', 'bladestorm_loop'): o += '   %s slides %.1f (%.0f in all) at %.2f' % (e[:-7], d.max(), d.sum(), d.argmax() / 30)
        D_, h = D_of(fr)
        if BOOK[n]['loop']: a = np.degrees(np.arccos(np.clip((np.einsum('fbij,fbij->fb', D_, np.roll(D_, -1, 0)) - 1) / 2, -1, 1))).max(1); o += '   seam %.1f (else at most %.1f)' % (a[-1], a[:-1].max())
        if o: print('%-14s' % n, o)
if __name__ == '__main__':
    A = sys.argv[1:]; only = next((a[5:].split(',') for a in A if a.startswith('only=')), None); b = build(only); OUT = os.path.join(ZITE, 'lend', 'more.npz')
    if A and A[0] == 'try':
        f = Figure(next((a[3:] for a in A if a.startswith('on=')), os.path.join(ZITE, '..', '..', 'work', 'moves', 'dummy.glb'))); f.clips = {}
        for n, fr in b.done.items(): f.now = []; f.put(n, fr, BONES)
        f.save(A[1])
    elif A and A[0] == 'check': check(b, A[1])
    elif not A:
        o = {'loops': np.array([n for n in b.done if BOOK[n]['loop']]), 'hits': np.array(['%s %.2f' % (n, BOOK[n]['hit']) for n in b.done if BOOK[n]['hit'] is not None])}
        for n, fr in b.done.items(): D_, h = D_of(fr); o['q_' + n] = quats(D_).astype('f4'); o['h_' + n] = h.astype('f4')
        np.savez_compressed(OUT, **o); print(len(b.done), 'movements', os.path.getsize(OUT) // 1024, 'KB')
