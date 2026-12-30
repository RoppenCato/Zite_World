"""ancient_dragon: old as the hills, copper and ember red, green with age along the back, the evening sun in its wings; the dark has got in by the wound of a lance. Heavy, slow, grumpy; somebody's lance still stands in its shoulder."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dragon import *
OUT = args()[0]
b = Dragon(h=4.0, long=3.5, wide=.66, neck=(2.05, 1.55), head=1.55, tail=(5.0, 7), leg=.58, thick=1.12, rump=.94, knee=1.05, ear=.5, span=.98, nf=4); J, H, d, h = b.J, b.J['head'], b.hd, b.h; Hv = lambda x, y, z: H + V(x, y, z) * d
SK, TOP, LOW, BEL, EDGE, HORN = '#b2542f', '#3d9a80', '#86241f', '#ffd08a', '#ff9a34', '#ffeccc'
body = b.trunk(2950, SK, vox=.0175, chest=1.12, belly=1.12, rump=1.02, legs=1.32, muscle=1.15, tail=.125, neck=(.165, .132, .112, .098, .090)); low = b.plates(body, BEL, n=20); p, n = body.p, body.normals()
dye(body, LOW, ss(1.5, .5, p[:, 2]) * .7 * (1 - low)); sc = noise(p[:, 0] * 2.2, p[:, 1] * 2.2, p[:, 2] * 2.2); dye(body, '#e8925a', ss(.60, .74, sc) * (1 - low) * .6); dye(body, '#d8401e', ss(.35, -.35, np.abs(n[:, 2]) + low) * ss(.55, .7, noise(p[:, 0] * .9 + 4, p[:, 1] * .9, p[:, 2] * .9)) * .45); st = np.sin(p[:, 1] * 5.2 + 1.6 * np.sin(p[:, 2] * 1.7) + np.abs(p[:, 0]) * 1.8); dye(body, '#6e1f20', ss(.45, .80, st) * ss(-.15, .35, n[:, 2]) * (1 - low) * .80); age = noise(p[:, 0] * 1.7 + 9, p[:, 1] * 1.7, p[:, 2] * 1.7) + .35 * noise(p[:, 0] * 6, p[:, 1] * 6, p[:, 2] * 6); dye(body, TOP, ss(.36, .78, n[:, 2] + .75 * (age - .68)) * (1 - low) * .92); dye(body, '#8fe0bc', ss(.80, 1.0, n[:, 2]) * ss(.72, .9, age) * (1 - low) * .7); W = b.weights(body)
L = [(body, W)]; add = lambda s, w: L.append((s, w))
# the head: a heavy wedge, a hooked beak of a nose, brows like roofs
vx = .030 * d; f = Field(Hv(-.8, -1.35, -.7), Hv(.8, .6, .8), vx); f.ell(Hv(0, -.04, .06), np.array([.34, .40, .30]) * d); f.chain([Hv(0, -.22, .06), Hv(0, -.58, .0), Hv(0, -.98, -.03)], [.27 * d, .215 * d, .19 * d], .08 * d); f.ell(Hv(0, -1.08, -.02), np.array([.17, .13, .15]) * d, .05 * d); f.limb(Hv(0, -1.10, .10), Hv(0, -.78, .20), .06 * d, .05 * d, .07 * d)
for x in (1, -1):
    f.limb(Hv(.14 * x, -.62, .18), Hv(.36 * x, -.14, .30), .080 * d, .10 * d, .05 * d); f.ell(Hv(.29 * x, -.10, -.06), np.array([.15, .24, .18]) * d, .08 * d); f.ell(Hv(.265 * x, -.42, .095), np.array([.085, .125, .085]) * d, .02 * d, cut=True); f.ell(Hv(.11 * x, -1.13, .06), np.array([.055, .055, .05]) * d, .05 * d); f.ell(Hv(.125 * x, -1.185, .055), np.array([.032, .040, .030]) * d, .01 * d, cut=True); f.limb(Hv(.20 * x, -.95, -.13), Hv(.27 * x, -.30, -.17), .055 * d, .07 * d, .05 * d)
f.ell(Hv(0, -.62, -.27), np.array([.21, .55, .10]) * d, .03 * d, cut=True); skull = blob(f, 1050, SK); q = (skull.p - H) / d; nn = skull.normals(); dye(skull, TOP, ss(.2, .9, nn[:, 2]) * .85); dye(skull, BEL, ss(-.08, -.18, q[:, 2]) * ss(-.1, -.3, q[:, 1]) * .85); dye(skull, '#e8481e', np.exp(-((np.abs(q[:, 0]) - .30) ** 2 + (q[:, 1] + .22) ** 2 + (q[:, 2] + .02) ** 2) / .016) * .7); glow(skull, '#ff8a4a', .45, ss(-.17, -.23, q[:, 2]) * ss(.20, .12, np.abs(q[:, 0])) * ss(-.25, -.4, q[:, 1]) * (nn[:, 2] < 0)); add(skull, 'head')
f = Field(Hv(-.7, -1.3, -.85), Hv(.7, .4, .2), vx); f.chain([Hv(0, -.08, -.24), Hv(0, -.45, -.38), Hv(0, -.98, -.33)], [.21 * d, .19 * d, .145 * d], .06 * d); f.ell(Hv(0, -1.03, -.36), np.array([.11, .09, .11]) * d, .04 * d)
for x in (1, -1): f.limb(Hv(.20 * x, -.10, -.18), Hv(.15 * x, -.60, -.33), .11 * d, .10 * d, .05 * d)
f.ell(Hv(0, -.60, -.15), np.array([.24, .60, .15]) * d, .03 * d, cut=True); jaw = blob(f, 460, SK); q = (jaw.p - H) / d; dye(jaw, BEL, ss(-.32, -.46, q[:, 2]) * .85); glow(jaw, '#ff8a4a', .45, ss(-.33, -.27, q[:, 2]) * ss(.18, .12, np.abs(q[:, 0])) * ss(-.15, -.3, q[:, 1])); add(jaw, 'jaw'); tg = lock([Hv(0, -.30, -.26), Hv(0, -.62, -.24), Hv(.01, -.92, -.25)], [.15 * d, .15 * d, .07 * d], [.05 * d, .04 * d, .02 * d], (0, 0, 1), '#ff7a8a', '#ffb0a0', 5); add(tg, 'jaw')
for x in (1, -1):
    for y, l, w in ((-1.03, .24, .13), (-.84, .13, .175), (-.68, .17, .20), (-.52, .10, .225)): add(horn([Hv(x * w, y, -.12), Hv(x * w * 1.05, y - .01, -.12 - l * .6), Hv(x * w * .98, y - .05, -.12 - l)], .040 * d * (1 + l), 5, HORN, 3), 'head')
    for y, l, w in ((-.95, .22, .125), (-.76, .13, .15), (-.60, .11, .17)): add(horn([Hv(x * w, y, -.28), Hv(x * w * 1.12, y - .02, -.28 + l * .6), Hv(x * w * 1.05, y - .03, -.28 + l)], .038 * d * (1 + l), 5, HORN, 3), 'jaw')
    e = eye(Hv(.262 * x, -.415, .095), .088 * d, (x * .92, -.72, .02), 'amber', '#ffe8b0', .46, 2.6, .42, TOP, .34); add(e, 'head')
    # ram's horns, the right one broken off short
    P = [Hv(.20 * x, .02, .26), Hv(.42 * x, .30, .48), Hv(.62 * x, .58, .30), Hv(.66 * x, .52, -.06), Hv(.62 * x, .18, -.18), Hv(.66 * x, -.08, .02)]; P = P if x > 0 else P[:3] + [Hv(.655 * x, .60, .14)]; c = horn(P, .165 * d, 9, HORN, 16 if x > 0 else 9, tip=.05 if x > 0 else .62, ridges=13 if x > 0 else 7, power=.62); t = np.arange(len(c.p)) / len(c.p); dye(c, '#c78a7a', ss(.25, .0, t) * .8); dye(c, '#a36a90', (np.sin(t * 13 * TAU) > .5) * .35); add(c, 'head')
    for i, (y, z, l) in enumerate(((.10, -.05, .42), (.02, -.20, .34), (-.12, -.30, .24))): c = horn([Hv(.30 * x, y, z), Hv(.46 * x, y + l * .45, z - .02), Hv(.56 * x, y + l, z + .06)], .055 * d, 6, HORN, 4); dye(c, SK, ss(.40, .28, np.abs(c.p[:, 0]) / d)); add(c, 'jaw' if i == 2 else 'head')
    # moustaches: two long feelers
    c = wisp([Hv(.16 * x, -1.10, -.06), Hv(.36 * x, -1.16, -.12), Hv(.48 * x, -.98, -.36), Hv(.60 * x, -.92, -.62)], .034 * d, SK, EDGE, .6, 1, 5, 8, foot=.9); add(c, 'head')
    fin = [(.0, 0), (.10, .34), (.30, .50), (.34, .26), (.56, .34), (.48, .10), (.62, -.02), (.36, -.10), (.12, -.12)]; s = slab([(y, z) for y, z in fin], .03, .01, EDGE, 0, True, 1); dye(s, SK, ss(.40, .05, s.p[:, 0])); s = at(s, Hv(.30 * x, .04, .02), R(0, 0, 90 - 28 * x) @ R(0, 0, 0), d * .95); add(s, 'earL' if x > 0 else 'earR')
beard = [wisp([Hv(x, y, -.42), Hv(x * 1.2, y + .05, -.60 - l * .3), Hv(x * .6, y + .20, -.64 - l)], .055 * d, HORN, '#fff6e6', 1, .7, 5, 5, foot=.9) for x, y, l in ((0, -.96, .26), (.07, -.84, .20), (-.07, -.82, .22), (.03, -.68, .16), (-.04, -.62, .10))]; [add(c, 'jaw') for c in beard]
# plates of horn down the back; they grow and shrink again like hills
for i, (c, up_, al, bn, t) in enumerate(b.backline(21)):
    if t < .03: continue
    s = .30 + 1.0 * math.exp(-((t - .30) / .17) ** 2) + .30 * math.exp(-((t - .62) / .2) ** 2); T_ = h * b.th; hgt = np.interp(t, [0, .10, .20, .28, .36, .46, .52, .75, 1], [.02, .085, .110, .14, .185, .185, .13, .055, .01]) * T_; l = .20 * s * h * .62; z = b.onto(body, c, up_, al) + up_ * l * .08; o = slab([(-.42 * l, -.25 * l), (.55 * l, -.25 * l), (.62 * l, .22 * l), (.98 * l, .92 * l), (.30 * l, .72 * l), (-.20 * l, .30 * l)], .055 * h * (.4 + .5 * s) * .45, .02 * h * .3, SK, .012, True, 0); q = o.p[:, 2] / l; dye(o, EDGE, ss(.1, .7, q)); dye(o, '#ffe2b0', ss(.62, .9, q)); add(at(o, z, np.stack([al, np.cross(up_, al), up_], 1)), bn)
b.spade = None; e, dr = b.tailend(body); e = e - dr * .12; s = slab([(-.05, -.06), (.25, -.42), (.62, -.50), (.52, -.20), (1.15, 0), (.52, .20), (.62, .50), (.25, .42), (-.05, .06)], .10, .03, EDGE, .03, True, 0); s = at(s, e - dr * .15, np.stack([dr, np.cross(V(1, 0, 0), dr), V(1, 0, 0)], 1), 1.0); dye(s, SK, ss(.5, .0, (s.p - e) @ dr)); add(s, 'tail7')
# wings: the evening sun
def paint(s):
    u = s.u; dye(s, '#9c2f1c', 1.0); dye(s, '#e0531c', ss(.06, .42, u)); dye(s, '#ff9426', ss(.36, .75, u)); dye(s, '#ffd45e', ss(.72, 1, u) * .95); dye(s, '#8a2a1e', ss(.78, 1, s.rib) * .5); 
    if s.pan == 0: dye(s, '#a83a20', 1.0)
    s.a = 1 - .35 * ss(.4, .9, u) * (1 - s.rib * .5)
tr = lambda i, v: .22 * math.exp(-((v - .42) / .13) ** 2) if i == 2 else .16 * math.exp(-((v - .7) / .1) ** 2) if i == 4 else 0
for s, w in b.membranes(nu=6, nv=4, paint=paint, tear=tr): add(s, w)
for s, w in b.ribs(LOW, .030, '#4fae90', 6, HORN): add(s, w)
for l in LEGS: k = b.paw(l, SK, 1.42, HORN, 180, 3); dye(k, LOW, ss(.3, .0, k.p[:, 2]) * .5); add(k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .05))
# the lance of a knight who came too near, a rag of his colours still on it
q = p - lerp(J['chest'], J['neck1'], .50); c = p[np.argmax(q @ unit(V(-.62, 0, .78)) - 3 * np.abs(q[:, 1]))].copy(); D = unit(V(-.50, -.30, 1)); sp_ = [pipe([c - D * .3, c + D * 1.0, c + D * 2.3], [.062, .062, .055], 7, 3, 'palewood'), metal(turn([(.06, 0), (.11, .02), (.13, .14), (.06, .17)], 8, 'gold'), 'gold')]; sp_[1] = at(sp_[1], c + D * .9, aim(D)); fl = at(banner(.52, .95, 'turquoise', 'gold', 2, .04, 'swallow', n=5, m=5), c + D * 2.05 + V(0, .28, 0), (0, 0, 90)); fl.w[:] = 0; [add(s, 'chest') for s in sp_ + [fl]]
gl = [vein(body, P_, .10, '#8f2cff', .20, 6, .35, i, .02) for i, P_ in enumerate(([c + V(0, .05, -.05), c + V(-.12, -.10, -.45), c + V(-.10, -.30, -.85)], [c + V(0, .0, -.05), c + V(.0, .40, -.35), c + V(.0, .75, -.45)]))]; [add(g_, W[:, g_.root]) for g_ in gl]
b.marks['mouth'] = ('head', tuple(Hv(0, -1.1, -.22)))
b.one(L, reach=.75, sun=.34, low=.36)
if 'still' in args(): b.rest()
else:
    b.rest(5.2); b.stride('walk', 2.3, .62 * h); b.gallop('run', 1.05); b.maul('attack', 1.6); b.rake('attack2', 1.7); b.roar(); b.breathe(); b.breathing(); b.tailsweep(); b.gale(); b.soar('fly', 1.7); b.soar('glide', 3.2, 0); b.wince(); b.die()
b.save(OUT)
