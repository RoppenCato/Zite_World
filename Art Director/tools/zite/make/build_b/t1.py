import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
done('t/win', [win(.9, 1.6, flowers=30, shutters='#3f8fe0'), block((4, .3, 4), (0, .15, -1), 'wall')])
done('t/door', [door(), block((5, .3, 4), (0, .15, 0), 'wall')])
r, z = gable(8, 8, 5); done('t/gable', [at(r, (0, 0, 5)), body(8, 8, 5), at(gablewall(8, z), (0, -4, 5)), at(at(gablewall(8, z), (0, -4, 5)), (0, 0, 0), (0, 0, 180)), footing(8, 8), quoins(8, 8, 4.4, .6)])
for k in ('bell', 'onion', 'hat', 'tulip', 'dome'): done('t/roof_' + k, [at(bell(3, 6, k), (0, 0, 2)), shaft(2.4, 2.3, 2.1)])
done('t/roof_sq', [at(bell(3, 5, 'bell', sides=4), (0, 0, 2)), body(4, 4, 2.1)])
done('t/balcony', [at(balcony(), (0, 0, 2)), block((5, .3, 5), (0, .15, 0), 'wall')])
s, w = arcade(3, 2.2, 3.2); done('t/arcade', [s])
p, c = flag(); p2, c2 = drape(1.4, 4, emblem=-1); done('t/flag', [p, at(p2, (-2, 0, 5)), at(zite_mark(2), (3, 0, 0))], [c, at(c2, (-2, 0, 5)), at(awning(3, 1.4), (0, 0, 4.5))])
done('t/tower', [shaft(2.2, 1.9, 14), gallery(2, 14.2), at(bell(2.6, 7), (0, 0, 17)), shaft(1.7, 1.7, 3, 14, down=0), ring(2.05, 7)] + [round_win(2.12, 4 + i * 3, i * 40) for i in range(3)])
done('t/hang', [hang((0, 0, 3)), at(chimney(), (2, 0, 0)), at(lantern(), (-1, 0, 2)), at(dormer(), (4, 0, 0)), at(steps(2, 4), (-4, 0, 0))])
