"""forest_sprite, Moonwhisper Woods: a glowing little body of petals with leaf wings; it blows dandelions. 0.7 m, floats 0.35 m over the ground."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from many import where; from aid import *
OUT = args()[0]
C0 = V(0, 0, .655); HD = V(0, -.004, .800)      # the waist, the neck's top
SKN, PNK, MAG, VIO, LEAF, GLW, DEEP = '#7cf0c8', '#ff8fd6', '#ee4fb4', '#7d47e0', '#1fae98', '#6ffff0', '#4a2a96'
B = {'root': (None, (0, 0, 0)), 'body': ('root', C0, C0 + V(0, 0, .06), .05), 'chest': ('body', C0 + V(0, 0, .055), HD - V(0, 0, .02), .045), 'head': ('chest', HD, HD + V(0, 0, .17), .09), 'curl': ('head', HD + V(0, -.05, .215), HD + V(0, -.12, .30), .02)}
r = Rig(B); r.pair('ear', 'head', HD + V(.105, .01, .095), HD + V(.22, .05, .13), .02); r.pair('arm', 'chest', HD + V(.052, 0, -.045), HD + V(.110, -.01, -.115), .016); r.pair('fore', 'arm', HD + V(.110, -.01, -.115), HD + V(.150, -.075, -.150), .014); r.bone('wand', 'foreR', HD + V(-.158, -.090, -.153), HD + V(-.16, -.11, .1), .01)
r.pair('leg', 'body', C0 + V(.030, 0, -.04), C0 + V(.040, .010, -.17), .018); r.pair('shin', 'leg', C0 + V(.040, .010, -.17), C0 + V(.044, .035, -.30), .014)
r.pair('wa', 'chest', HD + V(.022, .050, -.050), HD + V(.30, .15, .16), .02); r.pair('wa2', 'wa', HD + V(.20, .11, .085), HD + V(.40, .18, .235), .02); r.pair('wb', 'chest', HD + V(.020, .050, -.085), HD + V(.24, .13, -.24), .02); N = 6; PA = [(i + .5) / N * 360 for i in range(N)]
for i, a in enumerate(PA): d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); r.bone('pet%d' % i, 'body', C0 + d * .045 + V(0, 0, -.005), C0 + d * .17 + V(0, 0, -.16), .03)
for i, (x, y, z) in enumerate(((0, .10, .20), (.08, .06, .22), (-.08, .06, .22))): r.bone('hair%d' % i, 'head', HD + V(x * .8, y * .7, z * .85), HD + V(x * 2.0, y * 2.4, z * 1.5), .03)
J = r.head
def lap(L, W, col, tip, bend_=.2, fold=.2, wide=.55, n=5, a=1.0, thick=.004): s = leaf(L, W, col, bend_, fold, n, tip, wide, 0, thick); s.a[:] = a; return s
def set_(s, p, d, face):
    """a leaf (lying along -y, face up) so that it points along d with its face to `face`"""
    y = -unit(d); z = np.asarray(face, float); z = unit(z - y * (z @ y)); return at(s, p, np.stack([np.cross(y, z), y, z], 1))
parts = []
# head: a drop with cheeks, a small chin
f = Field(HD - .20, HD + .34, .0068); f.ell(HD + V(0, .004, .105), (.122, .112, .108)); f.ell(HD + V(0, -.028, .055), (.092, .080, .058), .04); f.ell(HD + V(0, -.052, .018), (.036, .036, .026), .04); [f.ell(HD + V(.062 * x, -.060, .058), (.040, .036, .034), .03) for x in (1, -1)]; f.ell(HD + V(0, -.112, .066), (.012, .014, .010), .012); [f.ell(HD + V(.052 * x, -.108, .098), (.034, .026, .040), .015, cut=True) for x in (1, -1)]
hd = blob(f, 760, SKN); q = hd.p - HD; dye(hd, PNK, np.exp(-((np.abs(q[:, 0]) - .078) ** 2 + (q[:, 1] + .075) ** 2 + (q[:, 2] - .048) ** 2) / .00055) * .9); dye(hd, '#5ee6d0', ss(.02, .10, q[:, 1]) * .8); hd.a = 1 - .36 * ss(.05, -.05, q[:, 1]); parts.append((hd, 'head'))
eyes = [eye(HD + V(.052 * x, -.080, .100), .040, (x * .30, -1, .0), '#7a35e8', '#3a1a78', .50, 1.0, .75, None, size=1.12) for x in (1, -1)]; eyes = [at(at(e, -(HD + V(.052 * x, -.080, .100))), HD + V(.052 * x, -.080, .100), (0, 0, 0), (.92, 1, 1.22)) for e, x in zip(eyes, (1, -1))]; parts += [(e, 'head') for e in eyes]
parts += [(pipe([HD + V(.022 * x, -.121, .152), HD + V(.052 * x, -.116, .163), HD + V(.090 * x, -.090, .160)], [.004, .0085, .003], 5, 4, VIO), 'head') for x in (1, -1)]
m_ = pipe([HD + V(-.026, -.109, .042), HD + V(-.004, -.117, .033), HD + V(.030, -.108, .046)], [.002, .0062, .002], 5, 5, MAG); parts += [(m_, 'head'), (horn([HD + V(.013, -.113, .038), HD + V(.014, -.117, .022)], .005, 4, 'white', 3), 'head')]
for s, x in (('L', 1), ('R', -1)): e = set_(lap(.17, .066, SKN, PNK, -.12, .45, .35, 4), J['earL'] - V(.02, 0, 0), (1, .35, .42), (.1, -1, .2)); parts.append((e if x > 0 else mirror(e), 'ear' + s))
# hair: a tulip's petals, thrown back and curling out
K_ = [(0, .30, .19, 62, 10, 'hair0'), (52, .28, .16, 58, 6, 'hair1'), (-52, .28, .16, 58, 4, 'hair2'), (28, .33, .16, 80, 8, 'hair1'), (-26, .35, .16, 78, 9, 'hair2'), (95, .19, .13, 40, 0, 'head'), (-95, .20, .13, 38, 0, 'head')]
for a, L, W_, up_, t_, bn in K_:
    d = R(0, 0, -a) @ V(0, math.cos(math.radians(up_)), math.sin(math.radians(up_))); n_ = R(0, 0, -a) @ V(0, math.sin(math.radians(up_)), -math.cos(math.radians(up_))); s = lap(L, W_, VIO, '#ff7ad0', .30, .25, .45, 6, 1.0, .006); s = set_(s, HD + R(0, 0, -a) @ V(0, .030, .150), d, n_ * 1.0); parts.append((s, bn))
capb = ball(HD + V(0, .022, .125), (.128, .112, .112), DEEP, 14, 9); capb.normals(); keep = ((capb.p - HD) @ V(0, -1, .10) < .052); capb.f = capb.f[keep[capb.f].all(1)]; dye(capb, VIO, ss(.10, .24, capb.p[:, 2] - HD[2])); parts.append((capb, 'head'))
fr = [set_(lap(.12, .072, VIO, '#ff9ade', .35, .3, .45, 4, 1.0, .005), HD + V(.02 * k_, -.030, .222), (k_ * .75, -1, -.28), (k_ * .2, -.4, 1)) for k_ in (1.4, .45, -.5, -1.4)]; parts += [(s, 'head') for s in fr]
st = pipe([J['curl'] - V(0, 0, .02), J['curl'] + V(0, -.035, .07), J['curl'] + V(0, -.095, .10), J['curl'] + V(0, -.130, .065)], [.010, .007, .006, .005], 6, 8, LEAF); lamp = shine(J['curl'] + V(0, -.132, .045), .024, '#fff3a0', .02, 9, 7); parts += [(st, 'curl'), (lamp, 'curl')]
# the body: a bud, a collar of leaves, a skirt of petals in two rows
f = Field(C0 - .14, C0 + .22, .006); f.chain([C0 + V(0, 0, -.045), C0 + V(0, 0, .0), C0 + V(0, 0, .07), HD + V(0, .0, -.03)], [.050, .040, .050, .028], .03); f.limb(HD + V(0, 0, -.05), HD + V(0, 0, .03), .020, .020, .01); bd = blob(f, 380, MAG); z = bd.p[:, 2]; dye(bd, SKN, ss(HD[2] - .055, HD[2] - .035, z)); dye(bd, PNK, ss(C0[2] + .01, C0[2] + .08, z) * ss(HD[2] - .03, HD[2] - .06, z) * .8); parts.append((bd, None))
for i in range(7): a = i / 7 * 360 + 10; d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); parts.append((set_(lap(.085, .046, LEAF, '#8ff0c0', .3, .3, .45, 3), HD + d * .020 + V(0, 0, -.032), d + V(0, 0, -.55), d * .6 + V(0, 0, 1)), 'chest'))
for i, a in enumerate(PA):
    d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); s = lap(.255, .175, MAG, '#ffc0ee', -.16, .22, .62, 6, 1.0, .005); u = np.clip(-s.p[:, 1] / .255, 0, 1); dye(s, DEEP, ss(.35, .0, u) * .6); s = set_(s, J['pet%d' % i] - d * .012, d * .62 + V(0, 0, -1), d + V(0, 0, .62)); parts.append((s, 'pet%d' % i))
    a2 = a + 30; d = V(math.sin(math.radians(a2)), -math.cos(math.radians(a2)), 0); s = lap(.205, .13, '#ffe07a', '#ff8fd0', -.10, .2, .55, 4, .30); s = set_(s, C0 + d * .025 + V(0, 0, -.02), d * .42 + V(0, 0, -1), d + V(0, 0, .42)); w = r.share(s, {'body': .3, 'pet%d' % i: .35, 'pet%d' % ((i + 1) % N): .35}); parts.append((s, w))
# arms, hands, legs with leaf shoes
for s, x in (('L', 1), ('R', -1)):
    k = [1, 1, 1] if x > 0 else [-1, 1, 1]; A, E, H_ = J['arm' + s], J['fore' + s], r.tip['fore' + s]; a1 = pipe([A, E], [.015, .0125], 7, 3, SKN); a2 = pipe([E, H_], [.0125, .011], 7, 3, SKN); hn = [ball(H_ + V(.006 * x, -.010, -.002), (.018, .020, .016), SKN, 7, 5)] + [horn([H_ + V(.006 * x + .010 * j, -.018, 0), H_ + V(.008 * x + .016 * j, -.040, -.004), H_ + V(.006 * x + .014 * j, -.055, -.014)], .0072, 5, SKN, 3, tip=.4) for j in (-1, 0, 1)]
    for q in [a1, a2] + hn: q.a[:] = .68
    parts += [(a1, 'arm' + s), (fuse([a2, *hn]), 'fore' + s), (set_(lap(.070, .058, LEAF, '#8ff0c0', .3, .35, .5, 3), A - V(.012 * x, 0, -.012), (x, 0, -.55), (x * .5, 0, 1)), 'arm' + s)]
    L1, L2, L3 = J['leg' + s], J['shin' + s], r.tip['shin' + s]; g1 = pipe([L1, L2], [.020, .015], 7, 3, SKN); g2 = pipe([L2, L3], [.015, .012], 7, 3, SKN); g1.a[:] = g2.a[:] = .68; sh = pipe([L3 + V(0, .012, .030), L3 + V(0, .004, -.004), L3 + V(0, -.050, -.022), L3 + V(0, -.092, .008), L3 + V(0, -.086, .034)], [.016, .021, .017, .009, .003], 7, 9, LEAF, ends=('flat', 'round')); parts += [(g1, 'leg' + s), (g2, 'shin' + s), (sh, 'shin' + s), (shine(L3 + V(0, -.084, .042), .009, '#fff3a0', .05, 6, 4), 'shin' + s)]
# the wings: leaves with veins of light
def wing(L, W, seed, m=9, c=6):
    g = rng(seed); T = np.linspace(0, 1, m + 1); U = np.linspace(-1, 1, c + 1); P, Cc, Al = [], [], []
    for i, t in enumerate(T):
        w = W / 2 * (math.sin(min(1, t / .42) * math.pi / 2) ** .8 if t < .42 else max(0, math.cos((t - .42) / .58 * math.pi / 2)) ** .7) * (1 + .10 * (i % 2) * (0 < t < 1)); w = max(w, W * .05 if t < .5 else 0)
        for u in U: P.append((u * w, -L * (t - .06 * abs(u) * math.sin(t * math.pi)), L * (.10 * math.sin(t * math.pi) - .10 * t * t) + abs(u) * w * .16)); v = max(math.exp(-(u / .10) ** 2), .9 * math.exp(-(((t * 5 - abs(u) * 1.6) % 1 - .5) / .16) ** 2) * (1 - t) ** .3 * (abs(u) < .95)); e = abs(u) > .95 or t > .97; Cc.append(mix(mix(C('#128f8f'), C('#4ce0a8'), np.array(t)), C(GLW if not e else '#ffb0ec'), np.array(max(v, .8 * e)))); Al.append(1 - .88 * max(v, .75 * e) - .1)
    F = []; n = c + 1
    for i in range(m):
        for j in range(c): a = i * n + j; F += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
    s = Skin(np.array(P), np.array(F)); s.c = np.array(Cc); s.a = np.array(Al); return s
wa = set_(wing(.50, .25, 1), J['waL'], r.tip['wa2L'] - J['waL'], (.35, -1, -.25)); wb = set_(wing(.33, .19, 2, 7, 4), J['wbL'], r.tip['wbL'] - J['wbL'], (.25, -1, .3))
def two(s, side): u = np.linalg.norm(s.p - J['wa' + side], axis=1); t = ss(.16, .34, u); return r.share(s, {'wa' + side: 1 - t, 'wa2' + side: t})
parts += [(wa, two(wa, 'L')), (mirror(wa), two(mirror(wa), 'R')), (wb, 'wbL'), (mirror(wb), 'wbR')]
# the dandelion, taller than her arm
G0 = J['wand']; top = G0 + V(.0, -.045, .235); stm = pipe([G0 + V(0, .02, -.13), G0, G0 + V(.006, -.018, .12), top], [.0055, .0065, .006, .005], 6, 8, '#7fd86a'); pd = on_ball(46, 3); hrt = ball(top, .014, '#ffd070', 7, 5); hrt.a[:] = .4; L_ = []
for i, d in enumerate(pd): k = .058 * (1 + .12 * math.sin(i * 7.3)); sd = unit(np.cross(d, (.3, .5, .8))); u2 = np.cross(d, sd); e = top + d * k; o = Skin(np.array([top + d * .010 - sd * .0012, top + d * .010 + sd * .0012, e, e + d * .014 + sd * .016, e + d * .014 - sd * .008 + u2 * .014, e + d * .014 - sd * .008 - u2 * .014]), np.array([(0, 1, 2), (2, 3, 4), (2, 4, 5), (2, 5, 3)])); L_.append(paint_(o, '#fffbe8'))
puff = fuse(L_); puff.a[:] = .18; puff.n = unit(puff.p - top); parts += [(fuse([stm, hrt, puff]), 'wand')]
r.one(parts, reach=.05, ground=None, low=.25, ao=.6, rays=12); 
# ------------------------------------------------------------ movements: everything hangs from the wings
def flaps(u, p, n, k=1.0, base=0.0):
    for s in 'LR':
        a = S(u * n); p.lift('wa' + s, base + 24 * k * a); p.swing('wa' + s, 16 * k * S(u * n, .25)); p.lift('wa2' + s, 14 * k * S(u * n, -.14)); p.lift('wb' + s, base * .6 + 18 * k * S(u * n, -.10)); p.swing('wb' + s, 10 * k * S(u * n, .2))
def skirt(u, p, open_=0.0, n=2, k=1.0, pull=0.0):
    for i, a in enumerate(PA): an = math.radians(a); d = V(math.sin(an), -math.cos(an), 0); ax = np.cross(V(0, 0, -1), d); p.turn('pet%d' % i, ax, open_ + 5 * k * S(u * n, i / N) + pull * (d @ V(0, 1, 0)))
def hang(u, p, n=1, k=1.0, back=0.0):
    p.rot('legL', -10 - back + 6 * k * S(u * n)); p.rot('legR', 4 - back + 6 * k * S(u * n, .45)); p.rot('shinL', 26 + 8 * k * S(u * n, -.1)); p.rot('shinR', 14 + 8 * k * S(u * n, .35)); p.rot('curl', 9 * k * S(u * n * 2, .1), 9 * k * S(u * n, .3)); p.lift('earL', 7 * S(u * n, .2)); p.lift('earR', 7 * S(u * n, .3))
    for i in range(3): p.rot('hair%d' % i, 5 * k * S(u * n * 2, -.1 * i))
def arms(p, a=(0, 0, 0), b=(0, 0, 0), wand=0.0, roll=26):
    """each arm (up, forward, elbow) in degrees: a its left, b its right, which holds the flower; wand, roll: how the flower leans forward and out, against her chest"""
    for s, q in (('L', a), ('R', b)): p.lift('arm' + s, q[0]); p.swing('arm' + s, q[1]); p.rot('fore' + s, -q[2])
    G, _ = where(r, p, ['root', 'body', 'chest', 'armR', 'foreR']); p.R['wand'] = G['foreR'].T @ G['chest'] @ ypr(wand, 0, roll)
fl = lambda u, p: None
def idle(u, p): p.move('body', .02 * S(u, .1), .01 * S(u, .3), .030 * S(u * 2)); p.rot('body', 2 * S(u * 2, .2), 7 * S(u, .15), 4 * S(u, .35)); p.rot('chest', 2 * S(u * 2, .1)); g = bump(u, .55, .64, .84); p.rot('head', 3 * S(u * 2, -.1) + 7 * g, 8 * S(u, .1) - 16 * g, 6 * S(u, .3) + 5 * g); flaps(u, p, 14); skirt(u, p, 3 * S(u * 2, .4)); hang(u, p); arms(p, (6 * S(u, .1), 8, 10 + 8 * S(u)), (18 - 6 * g + 3 * S(u, .4), -12 + 30 * g, 2 + 30 * g), 4 * S(u * 2) + 8 * g, 30 - 34 * g)
r.clip('idle', 3.2, idle)
def walk(u, p): p.move('body', 0, 0, .022 * S(u * 2)); p.rot('body', 13 + 2 * S(u * 2), 0, 4 * S(u)); p.rot('head', -9, 4 * S(u, .2)); flaps(u, p, 5, 1.05); skirt(u, p, 0, 2, 1, 9); hang(u, p, 1, 1.2, -14); arms(p, (0, -14 + 6 * S(u), 8), (0, 8, 14), 6)
r.clip('walk', 1.0, walk)
def run(u, p): p.move('body', 0, 0, .028 * S(u)); p.rot('body', 44 + 3 * S(u, .2), 0, 5 * S(u, .1)); p.rot('chest', 6); p.rot('head', -34, 0, 3 * S(u)); flaps(u, p, 4, 1.35); skirt(u, p, -6, 2, 1.2, 20); hang(u, p, 1, 1.4, -34); arms(p, (-12, -58, 4), (4, 22, 4), 44, 14); [p.rot('hair%d' % i, 14 + 5 * S(u, i * .2)) for i in range(3)]
r.clip('run', .67, run)
def attack(u, p):      # the flower swung over and down: a spark flies off it at .46
    g = key(u, (0, 0), (.28, 1), (.36, .95), (.46, -.75), (.60, -.55), (1, 0)); m = max(g, 0); n_ = max(-g, 0); p.move('body', 0, .05 * m - .13 * n_, .06 * m - .03 * n_); p.rot('body', -14 * m + 26 * n_, 24 * g, 0); p.rot('chest', -4 * m + 6 * n_, 10 * g); p.rot('head', 8 * m - 20 * n_, -26 * g); flaps(u, p, 5, 1.1); skirt(u, p, 16 * m - 4 * n_); hang(u, p, 1, 1, 14 * n_); arms(p, (10 * m, -20 * m, 6), (74 * m - 6 * n_, -26 * m + 62 * n_, 30 * m), -46 * m + 96 * n_, 26 - 40 * n_)
r.clip('attack', .87, attack, False)
def attack2(u, p):      # a whirl: the skirt opens like a wheel and strikes at .50
    t = key(u, (0, 0), (.22, -.10), (.72, 2.0), (1, 2.0)); g = bump(u, .22, .50, .84); w = bump(u, .02, .20, .36); p.rot('body', 6 * w, 360 * t); p.move('body', 0, -.10 * g, -.05 * w + .10 * g); p.rot('head', 8 * w - 6 * g); flaps(u, p, 6, .7, 12 * g); skirt(u, p, 52 * g - 12 * w); hang(u, p, 1, 1); p.rot('legL', -26 * g); p.rot('legR', -10 * g); arms(p, (46 * g - 10 * w, 10 * g, 0), (46 * g - 10 * w, 10 * g, 4), 20 * w)
r.clip('attack2', 1.0, attack2, False)
def cast(u, p):
    g = key(u, (0, 0), (.24, 1), (.82, 1), (1, 0)); q = S(u * 4) * g; p.move('body', .02 * S(u * 2) * g, 0, .09 * g + .02 * q); p.rot('body', -8 * g, 8 * S(u * 2) * g); p.rot('head', -12 * g, 0, 4 * S(u * 4) * g); flaps(u, p, 8, 1.15); skirt(u, p, 18 * g, 4, 1.4); hang(u, p, 2); arms(p, (92 * g + 8 * q, 34 * g, 8 * g), (100 * g - 8 * q, 14 * g, 8 * g), -8 * g + 14 * S(u * 4, .25) * g, 26 - 20 * g + 16 * S(u * 4) * g)
r.clip('cast', 1.6, cast, False)
def pollen(u, p):      # draws a great breath with the flower before her mouth, and blows: .70
    g = key(u, (0, 0), (.30, .7), (.62, 1), (.70, 0), (1, 0)); b = key(u, (0, 0), (.60, 0), (.70, 1), (.86, .8), (1, 0)); t = S(u * 16) * bump(u, .3, .55, .66); a = key(u, (0, 0), (.24, 1), (.84, 1), (1, 0)); p.move('body', .006 * t, .10 * g - .14 * b, .07 * g - .02 * b); p.rot('body', -24 * g + 20 * b); p.rot('chest', -8 * g + 8 * b); p.rot('head', -10 * g + 2 * b, 0, 3 * t); flaps(u, p, 7, 1 + .5 * b, 16 * g - 20 * b); skirt(u, p, -10 * g + 44 * b); hang(u, p, 1, 1, 18 * b - 8 * g); arms(p, (70 * b + 20 * g, -20 * g - 20 * b, 10), (26 * a, 46 * a, 30 * a), (26 + 22 * b) * a, 26 - 62 * a)
r.clip('pollen', 1.5, pollen, False)
def hit(u, p): g = key(u, (0, 0), (.2, 1), (.5, .5), (1, 0)); p.move('body', .03 * g, .14 * g, -.03 * g); p.rot('body', -28 * g, 14 * g, 14 * g); p.rot('head', 22 * g, -12 * g, -10 * g); flaps(u, p, 3, 1, 30 * g); skirt(u, p, 14 * g); hang(u, p, 1, 1, 26 * g); arms(p, (40 * g, 30 * g, 0), (34 * g, 34 * g, 0), -20 * g)
r.clip('hit', .47, hit, False)
def death(u, p):      # the light goes out of the wings; she comes down turning, like a leaf
    a = key(u, (0, 0), (.12, -.10), (.60, 1), (.66, .97), (.72, 1), (1, 1)); g = bump(u, 0, .10, .3); w = 1 - ss(.3, .62, np.array(u)); sw = math.sin(u * TAU * 1.6) * ss(0, .15, np.array(u)) * (1 - ss(.45, .62, np.array(u))); p.move('body', .16 * sw, .06 * a, -.53 * max(a, 0) + .06 * g); p.rot('body', -86 * max(a, 0) + 12 * sw, 150 * max(a, 0), 20 * sw); p.rot('chest', -4 * a); p.rot('head', 16 * g + 4 * a, 22 * a, 10 * a); k = float(w)
    for s in 'LR': p.lift('wa' + s, -10 * a + 20 * S(u * 7) * k); p.swing('wa' + s, 27 * a); p.lift('wa2' + s, -6 * a); p.swing('wa2' + s, 8 * a); p.lift('wb' + s, 10 * a); p.swing('wb' + s, 30 * a)
    skirt(u, p, 24 * a, 2, k); hang(u, p, 1, k, 0); p.rot('legL', 14 * a); p.rot('shinL', -8 * a); arms(p, (34 * a, -26 * a, 0), (52 * a, -14 * a, -12 * a), 0, 26 + 50 * a)
r.clip('death', 1.7, death, False); r.ground('death', 'body', .004, only=lambda u: u > .60)
beats(r, attack=.40, attack2=.50, pollen=1.05); r.save(OUT)
