"""The movements the 44 lent ones lack, made again:   python tools/zite/make/moves/more.py                         writes tools/zite/lend/more.npz (what man.py lends beside man.npz)
    python tools/zite/make/moves/more.py try work/moves/t.glb [only=a,b]    puts them on the test figure (work/moves/dummy.glb, from dummy.py) to be looked at with look.py;   check: feet, ground, seams
fights.py holds the hero's stands, blows and spells, folk.py what people do and the foes' great ones, hand.py how they are written. No Blender needed, half a minute.
In the file: q_<name> [poses, 22, 4] each bone's turn in the world against its rest (xyzw, z up, front -y), h_<name> the hips' place, 30 a second, a loop without its closing pose; loops: the names that go round; hits: when a blow lands or a thing is let go, in seconds ('name seconds')."""
from hand import *
import fights
try: import folk
except ImportError: folk = None
sys.path.insert(0, ZITE)
def quats(M):
    m = M.reshape(-1, 3, 3); return np.array([quat(a) for a in m]).reshape(M.shape[:-2] + (4,))
def build(only=None):
    b = Bones(); p = Hero(b, easy=True); [write(p, n) for n in BOOK if not only or n in only]; return b
if __name__ == '__main__':
    A = sys.argv[1:]; only = next((a[5:].split(',') for a in A if a.startswith('only=')), None); b = build(only); OUT = os.path.join(ZITE, 'lend', 'more.npz')
    if A and A[0] == 'try':
        f = Figure(os.path.join(ZITE, '..', '..', 'work', 'moves', 'dummy.glb')); f.clips = {}
        for n, fr in b.done.items(): f.now = []; f.put(n, fr, BONES)
        f.save(A[1])
    elif not A or A[0] != 'check':
        o = {'loops': np.array([n for n in b.done if BOOK[n]['loop']]), 'hits': np.array(['%s %.2f' % (n, BOOK[n]['hit']) for n in b.done if BOOK[n]['hit'] is not None])}
        for n, fr in b.done.items(): D_, h = D_of(fr); o['q_' + n] = quats(D_).astype('f4'); o['h_' + n] = h.astype('f4')
        np.savez_compressed(OUT, **o); print(len(b.done), 'movements', os.path.getsize(OUT) // 1024, 'KB')
