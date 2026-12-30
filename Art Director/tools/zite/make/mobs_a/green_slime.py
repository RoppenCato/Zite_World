"""green_slime, and rare_dewdrop with `pink`: a glossy drop with a leaf on its head, a daisy it has swallowed, and a little drop in its belly that comes out when it falls.   green_slime.py out.glb [pink]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from foe import *
OUT = args()[0]; PINK = 'pink' in args(); H, RR = .76, .50
if PINK: DEEP, MID, LIGHT, CORE, LID, IRIS = '#d23a96', '#ff7dbb', '#ffd6ea', '#fff0b8', '#ef5aa8', '#38a8c8'
else: DEEP, MID, LIGHT, CORE, LID, IRIS = '#12946e', '#46cc58', '#d8fa8c', '#eaff70', '#37b556', '#8a4fd8'
j = Jelly(H, RR)
body = drop(H, RR, 4600, MID, 7, 1.0, .10, .16, .80, foot=.13); jelly_paint(body, H, RR, DEEP, MID, LIGHT, CORE, .31, .15, .48)
t = tree(body); front = lambda x, z: hit(t, (x, -3, z), (0, 1, 0))
# the face
EY = {}
for q, x, z, r in (('L', .155, .455, .092), ('R', -.150, .440, .082)):
    P, N = front(x, z); look = unit(N * .45 + V(0, -1, .10)); c = P - N * r * .42; j.rider('eye' + q, c); j.bone('lid' + q, 'eye' + q, c); EY[q] = (c, r, look, x)
P, N = front(0, .33); j.rider('lip', P); jw = P + V(0, 0, -.05); SL = float(front(0, .355)[0][1] - front(0, .25)[0][1]) / .105; j.bone('jaw', 'lip', jw)
B_ = V(.075, .122, H * 1.02); j.rider('leaf', B_); j.bone('leafa', 'leaf', B_ + V(0, 0, .04)); j.bone('leafb', 'leaf', B_ + V(0, 0, .04)); j.bone('drop', 'root', (0, 0, .16)); j.bone('dropt', 'drop', (0, 0, .24)); j.noskin |= set(j.order)
W = j.smooth(body, j.skin(body), 2)
parts = [(body, W)]
for q, (c, r, look, x) in EY.items(): parts += [(eye(c, r, look, IRIS, 'white', .52, 1, .8, None, 0, True, .80), 'eye' + q), (lids(c, r, look, LID, .16, .13, roll=13 * (1 if x > 0 else -1)), 'lid' + q)]
m, wj = mouth(t, (.0, .355), .21, .105, .34, lip=DEEP, dark='#5c1a58', off=.005); Wm = near(W, body, P); L_ = j.solid(m, 'lip') * (1 - wj) + j.solid(m, 'jaw') * wj; parts.append((m, L_))
for x, s_, dz in ((-.052, 1.0, 0), (.046, .72, 0)): q, N = front(x, .355 + .34 * .105 * (x / .105) ** 2 - .004); parts.append((horn([q + N * .002 + V(0, 0, .006), q + N * .014 + V(0, 0, -.022 * s_), q + N * .012 + V(0, 0, -.046 * s_)], .017 * s_, 6, 'cream', 4), 'lip'))
if 1:      # rosy cheeks
    for x in (.235, -.235):
        q, N = front(x, .335); k = ss(.055, .02, np.linalg.norm(body.p - q, axis=1)); dye(body, '#ffb35a' if not PINK else '#ff4f8f', k * .55)
# what swims in it: bubbles, a daisy
g = rng(4); GEL = mix(MID, CORE, np.array(.35))
for a, z, r in ((62, .30, .046), (100, .52, .030), (128, .24, .056), (150, .46, .036), (182, .30, .050), (205, .56, .028), (232, .36, .044), (262, .20, .040), (285, .50, .034), (330, .16, .034), (26, .17, .030), (300, .30, .026)):
    d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); b, at_ = bubble(t, d * 2 + V(0, 0, z), -d, r, GEL, '#ffffff' if PINK else '#f2ffd0'); parts.append((b, stick(W, body, b, at_)))
def flat(k, thin=.35): k = at(k, (0, 0, 0), (90, 0, 0)); k.p[:, 1] *= thin; return k
def within(k, x, z, turn_, way, tint=.30, off=.006):
    d = R(0, 0, way) @ V(0, -1, 0); k.c = mix(k.c, np.broadcast_to(C(GEL), k.c.shape), np.full(len(k.p), tint)); s, at_ = lay_on(t, k, d * 2 + V(0, 0, z), -d, off, turn_); parts.append((s, stick(W, body, s, at_)))
daisy = petals(7, .074, .050, '#ffffff', 8, 'amber', None, .32, 1, .1, 3, .62, 0); within(flat(daisy, .25), 0, .32, 20, 118, .10)
stem_ = paint_(slab([(-.006, -.10), (.006, -.10), (.007, 0), (-.007, 0)], .006, .002), 'leafdark'); stem_.p[:, 0] += .10 * (stem_.p[:, 2] / .10) ** 2 * .3; within(stem_, 0, .27, 20, 118, .35, .003)
bee = None
# light on wet skin
for a, z, w, h, tr, b in ((-24, .63, .20, .058, 22, .12), (-46, .545, .042, .040, 30, 0), (140, .59, .16, .046, -20, .12), (158, .53, .034, .034, 0, 0)): s, at_ = shine(t, *ray(a, z), w, h, tr, b); parts.append((s, stick(W, body, s, at_)))
# the leaves on its head; the dew's crown
st = pipe([B_ + V(-.004, -.008, -.05), B_ + V(0, 0, .02), B_ + V(.004, .006, .062)], [.017, .012, .010], 6, 5, 'leafdark'); parts.append((st, 'leaf'))
lf = lambda L, w, c, tp: leaf(L, w, c, .22, .30, 6, tp, .45, 0, .008)
A, B = ('leaf2', 'leaf') if not PINK else ('#8fe0c0', '#4fc4a8'); parts += [(at(lf(.215, .135, A, 'lime'), B_ + V(0, 0, .055), R(0, 0, -52) @ R(-34, 0, 0)), 'leafa'), (at(lf(.145, .092, B, A), B_ + V(0, 0, .055), R(0, 0, 122) @ R(-42, 0, 0)), 'leafb')]
if PINK:
    zc = .635; O = [hit(t, *ray(a, zc)) for a in range(0, 360, 30)]; c0 = np.mean([q[0] for q in O if q], 0); rc = float(np.mean([np.linalg.norm((q[0] - c0)[:2]) for q in O if q])); cr = coronet(rc * 1.02, .15, 8, .34, 1.30, .14, '#7fe0ff', 3); q = cr.p[:, 2]; ramp(cr, [(-.01, '#3fb4ea'), (.05, '#7fe4ff'), (.15, '#e8ffff')]); cr.a = 1 - .45 * ss(.03, .14, q); cr.n = None; M_ = R(-5, 7, 11); cr = crisp(cr, 40); top = [cr]
    for i, p_ in enumerate(coronet(rc * 1.02, .15, 8, .34, 1.30, .14, 'sky', 3).points): d = ball((0, 0, 0), (.027, .027, .031) if i % 2 == 0 else (.020, .020, .023), '#b8f4ff', 9, 7); d.a[:] = .5; dye(d, '#4fbcf0', ss(.0, -.02, d.p[:, 2]) * .7); gl = ball((-.008, -.018, .012), .008, 'white', 5, 4); gl.a[:] = .1; top += [at(d, p_ + V(0, 0, .012)), at(gl, p_ + V(0, 0, .012))]
    cr = at(fuse(top), c0 + V(0, 0, -.012), M_); parts.append((cr, stick(W, body, cr, c0 + V(rc * .2, 0, .06))))
# the little drop within
sm = drop(.20, .105, 420, MID, 5, 2, 0.0, .02, 1.0, .20 * .05); jelly_paint(sm, .20, .105, DEEP, MID, LIGHT, CORE, .3, .3); sm.p[:, 2] += .06; ts = tree(sm); wd = j.share(sm, {'drop': ss(.24, .14, sm.p[:, 2]), 'dropt': 1 - ss(.24, .14, sm.p[:, 2])}); parts.append((sm, wd))
for x in (.034, -.034): q, N = hit(ts, (x, -1, .165), (0, 1, 0)); parts.append((eye(q - N * .010, .024, (x * 2, -1, .1), IRIS, 'white', .55, 1, .8, None, 0, True, .8), 'drop'))
ss_, _ = shine(ts, (-.03, -1, .225), (0, 1, 0), .05, .018, 20, off=.003); parts.append((ss_, 'dropt'))
j.one(parts, reach=.06, ground=None, ao=.35, sun=.30, low=.22, edge=.35, brush=.35)
# ================================================================ movements
DP = .0
def face(p, u, lid=0.0, jaw=0.0, blink=(), look=0.0, up=0.0, sad=0.0):
    """jaw 0 shut to a thin smile .. 1 wide"""
    k = lid + sum(58 * bump(u, b - .025, b, b + .035) for b in blink)
    for q in 'LR': p.rot('lid' + q, k - up, 0, sad * (1 if q == 'L' else -1))
    a = .092 - .092 * jaw / .8; p.move('jaw', 0, a * SL, a)
def leafy(p, u, a=1.0, turns=1, o=0.0): p.rot('leafa', 8 * a * S(u * turns + o), 5 * a * S(u * turns + o + .2)); p.rot('leafb', 9 * a * S(u * turns + o + .3), 0); 
def inside(p, z=-.0): p.move('drop', 0, .03, z)
def whole(name, secs, f, loop=True):
    def g(u, p):
        q = f(u, p); z = q.pop('drop', None); j.pose(p, **q)
        if z is None: d = j.D(np.array([[0, .02, .16]]), **q)[0] - np.array([0, 0, .16]); k = q.get('h', 1); p.move('drop', d[0], d[1], d[2] - .03 - max(0, .60 - k) * .40 + max(0, k - 1) * .1)
    j.clip(name, secs, g, loop)
def idle(u, p): face(p, u, 3 * S(u * 2), .10 + .10 * S(u, .2), (.22, .27, .74)); leafy(p, u, 1, 2); b = S(u * 2); return dict(h=1 + .045 * b, lx=.025 * S(u), ly=.018 * S(u, .25), rip=.012, ph=u * 2, twist=4 * S(u, .1))
def hop(u, secs, high, lean, jaw):
    """gathers, springs, stretches, lands flat, quivers: one round of the loop"""
    g = tween(u, (0, dict(h=.70, z=0)), (.10, dict(h=.64)), (.24, dict(h=1.22, ly=-lean)), (.36, dict(h=1.12, z=high * .92, ly=-lean * .4)), (.46, dict(h=1.02, z=high, ly=lean * .2)), (.58, dict(h=1.10, z=high * .70, ly=lean * .6)), (.70, dict(h=1.10, z=0, ly=lean * .5)), (.80, dict(h=.66)), (.90, dict(h=.86)), (1, dict(h=.70)), base=dict(h=1)); return g
def walk(u, p): face(p, u, 0, .15 + .25 * bump(u, .2, .45, .8), (.80,)); q = hop(u, .8, .16, .10, 0); leafy(p, u, 0); v = key(u, (0, -6), (.26, 26), (.46, -10), (.68, -34), (.82, 30), (1, -6)); p.rot('leafa', -v); p.rot('leafb', v); return q
def run(u, p): face(p, u, 6, .35 + .35 * bump(u, .2, .45, .8)); q = hop(u, .57, .26, .20, 0); q['tilt'] = key(u, (0, 0), (.24, 10), (.46, 2), (.66, -10), (.8, 0), (1, 0)); v = key(u, (0, -6), (.26, 34), (.46, -10), (.68, -44), (.82, 34), (1, -6)); p.rot('leafa', -v); p.rot('leafb', v); return q
def attack(u, p):      # rears back, snaps forward with a wide mouth: lands at .46
    face(p, u, key(u, (0, 0), (.25, 14), (.46, -8), (1, 0)), key(u, (0, .1), (.22, .2), (.40, 1.5), (.47, 1.3), (.54, .0), (1, .1))); q = tween(u, (0, dict(h=1)), (.26, dict(h=.80, ly=.30, y=.06)), (.38, dict(h=1.12, ly=.10, punch=.1)), (.46, dict(h=.92, ly=-.46, y=-.30, punch=.48)), (.56, dict(h=.78, ly=-.30, y=-.26, punch=.1)), (.74, dict(h=1.10, y=-.05)), (.86, dict(h=.95)), (1, dict(h=1)), base=dict(h=1)); v = key(u, (0, 0), (.26, 20), (.42, -40), (.56, 40), (.75, -14), (1, 0)); p.rot('leafa', -v); p.rot('leafb', v); return q
def attack2(u, p):      # up, and down flat upon you: lands at .56
    face(p, u, key(u, (0, 0), (.18, 16), (.4, -8), (.56, 26), (.7, 20), (1, 0)), key(u, (0, .1), (.35, .9), (.52, 1.2), (.6, .0), (1, .1))); q = tween(u, (0, dict(h=1)), (.18, dict(h=.58)), (.28, dict(h=1.30, z=.10, y=-.05)), (.42, dict(h=.96, z=.62, y=-.22, tilt=-12)), (.50, dict(h=1.10, z=.34, y=-.30, tilt=8)), (.56, dict(h=.40, z=0, y=-.34)), (.64, dict(h=.46, y=-.32, low=.12)), (.76, dict(h=1.16, y=-.12)), (.88, dict(h=.93)), (1, dict(h=1)), base=dict(h=1)); v = key(u, (0, 0), (.18, 16), (.42, -30), (.52, -60), (.60, 34), (.78, -14), (1, 0)); p.rot('leafa', -v); p.rot('leafb', v); return q
def cast(u, p):      # it swells, bubbles, and blows
    g = key(u, (0, 0), (.15, .6), (.62, 1), (.70, 0), (1, 0)); face(p, u, 12 * g, key(u, (0, .1), (.55, .0), (.66, 1.4), (.80, 1.1), (1, .1))); leafy(p, u, 1 + 2 * g, 6); q = tween(u, (0, dict(h=1)), (.55, dict(h=1.16, bulge=.22, ly=.10)), (.62, dict(h=.98, bulge=.28, ly=.16)), (.69, dict(h=1.02, ly=-.24, punch=.22)), (.84, dict(h=.92, ly=-.05)), (1, dict(h=1)), base=dict(h=1)); q['rip'] = .05 * g; q['ph'] = u * 5; q['twist'] = 10 * g * S(u * 5); return q
def hurt(u, p): face(p, u, 40 * key(u, (0, 0), (.15, 1), (.6, .7), (1, 0)), key(u, (0, .1), (.15, .8), (1, .1))); v = 40 * ring(u, 0, 2.2, 4); p.rot('leafa', v); p.rot('leafb', -v); q = tween(u, (0, dict(h=1)), (.16, dict(h=.80, ly=.32, punch=-.34, y=.10)), (.42, dict(h=1.12, ly=-.10, y=.05)), (.66, dict(h=.94, ly=.05)), (1, dict(h=1)), base=dict(h=1)); q['lx'] = .10 * ring(u, .05, 2, 4); return q
def puddle(u, p, a, b, c):
    """how the eyes and the leaf end in the puddle, between a and b"""
    for q, x in (('L', 1), ('R', -1)): k = key(u, (a, 0), (b, 1), (1, 1)); p.move('eye' + q, x * .06 * k, -.10 * k, .015 * k); p.rot('eye' + q, -52 * k, 0, 14 * x * k)
    k = key(u, (a, 0), (b, 1), (1, 1)); p.move('leaf', .05 * k, .06 * k, .02 * k); p.rot('leaf', 0, 60 * k, 66 * k); p.rot('leafa', 20 * k); p.rot('leafb', 30 * k)
def death(u, p):
    face(p, u, key(u, (0, 0), (.12, 34), (.4, 10), (.62, 14), (.80, 60), (1, 60)), key(u, (0, .1), (.14, 1.1), (.5, .7), (.7, .0), (1, .0))); puddle(u, p, .42, .78, 1); return tween(u, (0, dict(h=1, w=1)), (.12, dict(h=.80, w=1.06, ly=.24)), (.30, dict(h=1.20, w=.88, ly=-.04, lx=.06)), (.44, dict(h=.72, w=1.16, lx=-.05)), (.62, dict(h=.26, w=1.42, lob=.05)), (.72, dict(h=.32, w=1.36, lob=.06)), (.84, dict(h=.19, w=1.50, lob=.08)), (1, dict(h=.18, w=1.52, lob=.08)), base=dict(h=1, w=1))
def split(u, p):      # as it falls it squeezes a little drop out of its head, which hops twice and looks at you
    face(p, u, key(u, (0, 0), (.10, 40), (.30, 46), (.46, 20), (.70, 60), (1, 60)), key(u, (0, .1), (.10, .4), (.26, 0), (.34, 1.2), (.60, .0), (1, .0))); puddle(u, p, .46, .72, 1); q = tween(u, (0, dict(h=1, w=1)), (.10, dict(h=.72, w=1.16)), (.20, dict(h=.80, w=1.10, bulge=.12)), (.30, dict(h=1.34, w=.82)), (.38, dict(h=.80, w=1.12, split=.10, pinch=.10)), (.58, dict(h=.28, w=1.40, lob=.05)), (.70, dict(h=.19, w=1.50, lob=.08)), (1, dict(h=.18, w=1.52, lob=.08)), base=dict(h=1, w=1)); q['lx'] = .03 * S(u * 14) * bump(u, .02, .2, .32)
    y = key(u, (.24, 0), (.52, -.66), (.56, -.66), (.72, -1.0), (1, -1.0)); z = np.interp(u, [0, .24, .30, .36, .42, .48, .53, .57, .62, .67, .72, .76, 1], [0, .10, .66, .92, .82, .44, -.06, -.06, .16, .16, -.06, -.06, -.06]); p.move('drop', -.42 * key(u, (.24, 0), (.7, 1), (1, 1)), y, z); p.rot('drop', 0, 14 * key(u, (.74, 0), (.82, 1), (.90, -1), (1, 0))); p.move('dropt', 0, 0, -.045 * (bump(u, .51, .545, .59) + bump(u, .71, .745, .79)) + .05 * bump(u, .26, .32, .42)); q['drop'] = 1; return q
whole('idle', 3.0, idle); whole('walk', .90, walk); whole('run', .60, run); whole('attack', .87, attack, False); whole('attack2', 1.20, attack2, False); whole('cast', 1.30, cast, False); whole('hit', .50, hurt, False); whole('death', 1.40, death, False); whole('split', 1.90, split, False)
j.save(OUT)
