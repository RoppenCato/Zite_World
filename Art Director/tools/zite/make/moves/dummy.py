"""The figure the movements are tried on: python tools/zite/bl.py tools/zite/make/moves/dummy.py out.glb [goblin]
A plain man (right limbs coral, left ones blue, a nose), and beside him as meshes of their own all he may hold (look.py ... wear=body,sword,shield):
sword shield | great club (two hands) | staff | wand orb | hammer broom spoon flask (the weapons lie as man.hold lays them; the shield on the back of the left hand, the orb in its palm)
With `goblin` the same movements lent to a goblin's bones, by man.py, out of lend/more.npz: every name of it."""
from zw import *; from rig import *; from man import *
import man
A = args(); OUT = A[0]; other = len(A) > 1
m = Man(S=.70, leg=.74, torso=.92, arm=1.12, shoulder=1.0, neck=.45, head=1.7, thick=1.22, hand=1.45) if other else Man(head=1.2, hand=1.2, thick=1.05)
if len(A) > 1 and A[1] == 'troll': m = Man(S=1.7, leg=.70, torso=1.05, arm=1.30, shoulder=1.35, hip=1.3, neck=.6, head=.9, thick=1.35, hand=1.4)
J, S = m.J, m.S; H = J['Head']; hs = S * m.hs
body = m.flesh(2600, 'skin'); x = body.p[:, 0]; z = body.p[:, 2]; hip = J['Hips'][2]
dye(body, 'cream', 1.0); ar = ss(.17 * S, .22 * S, np.abs(x)) * (z > J['LeftHand'][2] - .2 * S); lg = ss(hip - .06 * S, hip - .12 * S, z)
for sg, c in ((1, 'blue'), (-1, 'coral')): dye(body, c, np.maximum(ar, lg) * (x * sg > 0))
f = Field(H - .35 * hs, H + .45 * hs, .011 * hs); f.ell(H + V(0, -.012, .115) * hs, np.array([.088, .104, .125]) * hs); f.ell(H + V(0, -.125, .095) * hs, np.array([.020, .040, .024]) * hs, .015 * hs); head = blob(f, 700, 'skin')
dye(head, 'darkwood', ss(.02, .05, head.p[:, 1] - H[1]) + ss(.19, .21, (head.p[:, 2] - H[2]) / hs)); eyes = [ball(H + V(.036 * k, -.105, .135) * hs, .016 * hs, 'ink') for k in (1, -1)]
P = [(body, m.wear(body)), (head, 'Head'), *[(e, 'Head') for e in eyes]]
for s, c in (('Left', 'blue'), ('Right', 'coral')):
    P.append((m.hand(s, c), s + 'Hand')); F_ = m.foot(s, c, 1.05); P.append((F_, m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .012 * S)))
belt = at(turn([(.155, -.03), (.165, 0), (.155, .03)], 16, 'violet', (1, .80)), J['Hips'] + V(0, 0, .06) * S, (0, 0, 0), S * m.thick); P.append((belt, 'Hips'))
m.one(P)
def give(name, parts, side='Right', at_=None): o = fuse(parts); o = at_(o) if at_ else m.hold(o, side); m.add(name, finish(o, ground=None), side + 'Hand')
grip = lambda a, b, r=.017, c='leather': pipe([(0, 0, a), (0, 0, b)], r, 7, 3, c)
give('sword', [blade([(.10, -.036, .036, .010), (.55, -.032, .032, .009), (.76, -.024, .024, .008), (.88, 0, .001, .003)]), grip(-.09, .08), box((.20, .035, .03), .008, 'gold', at_=(0, 0, .09)), ball((0, 0, -.11), .026, 'gold', 8, 6)])
give('great', [blade([(.12, -.050, .050, .014), (.75, -.046, .046, .012), (1.12, -.040, .040, .010), (1.30, 0, .001, .003)]), grip(-.36, .10, .019), box((.32, .045, .04), .010, 'gold', at_=(0, 0, .11)), ball((0, 0, -.39), .034, 'gold', 8, 6)])
give('club', [pipe([(0, 0, -.42), (0, 0, .10), (.01, 0, .55), (0, 0, .82)], [.024, .028, .070, .095], 8, 6, 'wood')])
give('staff', [pipe([(0, 0, -.98), (0, 0, .30), (.01, 0, .62)], [.018, .020, .024], 7, 6, 'wood'), gem(.20, .06, 6, 'cyan').move(np.eye(3), (0, 0, .66)), pipe([(.0, 0, .60), (.08, 0, .68), (.06, 0, .80)], [.018, .016, .006], 6, 4, 'wood'), pipe([(.0, 0, .60), (-.08, 0, .68), (-.06, 0, .80)], [.018, .016, .006], 6, 4, 'wood')])
give('wand', [pipe([(0, 0, -.10), (0, 0, .30)], [.016, .008], 7, 4, 'wood'), ball((0, 0, .32), .022, 'pink', 8, 6)])
give('hammer', [pipe([(0, 0, -.12), (0, 0, .28)], .015, 7, 4, 'wood'), box((.20, .07, .07), .012, 'steel', at_=(.01, 0, .30))])
give('broom', [pipe([(0, 0, .30), (0, 0, -1.00)], .015, 7, 4, 'wood'), box((.30, .07, .20), .02, 'straw', at_=(0, 0, -1.08))])
give('spoon', [pipe([(0, 0, .16), (0, 0, -.42)], .014, 7, 4, 'wood'), ball((0, 0, -.44), .035, 'wood', 8, 6)])
give('flask', [ball((0, 0, 0), .058, 'red', 10, 8), pipe([(0, 0, .04), (0, 0, .12)], [.022, .020], 7, 3, 'glass' if 'glass' in PAL else 'cream')])
O = J['LeftHand']; h = S * m.big
give('shield', [turn([(.001, .055), (.10, .045), (.26, .0), (.30, -.02), (.28, -.035), (.001, -.005)], 18, 'turquoise'), ball((0, 0, .05), .05, 'gold', 8, 6), box((.06, .5, .03), .008, 'gold', at_=(0, 0, .03))], 'Left', lambda o: at(o, O + V(.05, 0, .055) * h, (0, 0, 0), S))
give('orb', [ball((0, 0, 0), .085, 'cyan', 14, 10)], 'Left', lambda o: at(o, O + V(.075, -.005, -.125) * h, (0, 0, 0), h))
if other:
    n = 0
    for k in m.has():
        if man._M and 'q_' + k in man._M: m.lend(k, crouch=.05, wide=.03, lean={'Spine1': 10, 'Neck': -8}, out=5); n += 1
    print(n, 'lent')
else: m.lend('ready')
m.save(OUT)
