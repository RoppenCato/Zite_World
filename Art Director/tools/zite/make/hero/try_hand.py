import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body as B; from zw import *; from rig import *; from man import *
m = B.hero('m'); s, W = B.flesh('m'); O = m.J['LeftHand']; k = (s.p[:, 0] > .55); f = s.f[k[s.f].all(1)]; o = Skin(s.p, f); o.c = s.c; o = weld(o); o = Skin(o.p, o.f) if 0 else o; finish(o, ground=None); o.p = (o.p - O) * 5 + [0, 0, 1]; o.n = None; still('work/hero/hand.glb', o)
