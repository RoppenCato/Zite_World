"""the bare bodies, and a try of what armour makers do: a tunic and boots inflated from the body, weighed like it"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import body as B; from zw import *; from rig import *; from man import *
for sex in 'mf':
    m = B.hero(sex); s, W = B.flesh(sex); s = finish(s); m.add('body', s, W)
    tun = B.shell(sex, .012, 1500, lambda X, Y, Z: np.minimum(np.minimum(Z - .86, 1.49 - Z), .34 - np.abs(X)), 'turquoise'); m.add('tunic', finish(tun), B.wear(m, tun))
    boot = B.shell(sex, .012, 900, lambda X, Y, Z: .34 - Z, 'leather'); m.add('boots', finish(boot), B.wear(m, boot))
    w = m.hold(blade([(.07, -.028, .028, .010), (.60, -.028, .028, .010), (.75, 0, .001, .002)]), 'Right'); m.add('sw', finish(fuse([w, m.hold(pipe([(0, 0, -.10), (0, 0, .09)], .016, 7, 4, 'leather'), 'Right')]), ground=None), 'RightHand')
    for n in ('idle', 'run', 'attack1', 'sit', 'chop'): m.lend(n)
    m.save('work/hero/body_%s.glb' % sex)
B.measures()
