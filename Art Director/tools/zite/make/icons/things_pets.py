"""Things for the icons: the dawnling's portrait, out of its own maker (make/pets/dawnling.py)."""
from studio import *
@thing(view=(-24, 6), fov=20, brush=0, fin=False, edge=0)
def dawnling_head():
    import importlib.util as iu, sys
    p = os.path.join(os.path.dirname(HERE), 'pets', 'dawnling.py'); q = iu.spec_from_file_location('dawnling', p); m = iu.module_from_spec(q); q.loader.exec_module(m); o = m.build(); m.r.clip('portrait', .04, m.portrait, False); o.p = m.r.posed('portrait', 0); o.n = None; o.normals()
    f = o.f[(o.p[:, 2][o.f] > .86).all(1)]; u, ix = np.unique(f, return_inverse=True); s = Skin(o.p[u], ix.reshape(-1, 3)); s.c, s.a, s.n = o.c[u], o.a[u], o.n[u]; return [Part(s, 'paint', .5)]
