"""The ruins of Dragonspine: the troll king's gate and throne of rock and skulls, the vault the dwarves lost to the pink crystal, the storm bird's nest and its needles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from copperdig import *
BONE, BONE2 = '#f3e6cf', '#d9c3b4'
def skull(k=1.0, seed=0, tusks=1.0, horns=0.0, eyes=None, jaw=True, col=BONE, teeth=5):
    """the skull of a great beast or troll, about two wide, its middle at the nought, looking to -y: heavy brow, dark sockets, tusks up from the jaw; eyes: a colour that shines in them"""
    c = C(col); d = tone(c, .86); g = rng(seed); L = [shape(ball((0, .18, .30), (.98, 1.05, .80), c, 11, 8, .05, seed)), shape(at(box((1.18, .95, .70), .16, c, (1, 1, 1), top=.9), (0, -.62, -.28))), shape(ball((0, -.62, .16), (.40, .40, .34), c, 8, 6))]
    for sg in (1, -1):
        s = ball((sg * .44, -.74, .16), (.27, .16, .24), '#3a2650', 8, 6); L += [s, shape(at(box((.72, .34, .22), .07, tone(c, 1.03)), (sg * .46, -.80, .44), (0, sg * -14, sg * 10))), shape(ball((sg * .72, -.55, -.20), (.26, .34, .20), c, 7, 5))]
        if eyes: e = ball((sg * .44, -.87, .15), (.12, .08, .12), eyes, 6, 4); e.a[:] = .04; L.append(e)
        if tusks: L.append(horn([(sg * .52, -.95, -.74), (sg * .74, -1.22, -.52), (sg * .84, -1.28, -.02), (sg * .72, -1.14, .42 * tusks)], .16, 6, sunny(c, .7)))
        if horns: L.append(horn([(sg * .75, .1, .70), (sg * 1.25, .0, .95), (sg * 1.62, -.25, 1.35), (sg * 1.55, -.55, 1.35 + .5 * horns)], .26, 7, '#8a7896', ridges=5))
    L.append(crisp(slab([(-.12, -.16), (.12, -.16), (0, .16)], .1, .01, C('#3a2650')), 40)); L[-1].p += [0, -1.08, -.16]
    for i in range(teeth): x = (i / (teeth - 1) - .5) * .92; L.append(block((.15, .16, .24), (x, -1.02 + .15 * abs(x) * 2, -.82), sunny(c, .5), (1.2, 1)))
    if jaw: L += [shape(at(box((1.24, .92, .30), .10, d), (0, -.58, -1.02)))] + [shape(at(box((.24, .8, .62), .08, d), (sg * .62, -.05, -.72))) for sg in (1, -1)] + [block((.14, .14, .20), ((i / 3 - .5) * .72, -.94, -.90), sunny(c, .5), (.7, .7)) for i in range(4)]
    return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def bone(a, b, r=.12, seed=0, col=None):
    """a long bone with its two knuckles at each end"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); x = unit(np.cross(d, (.3, .2, .93))); c = C(col or (BONE, BONE2)[seed % 2]); m = (a + b) / 2 + x * np.linalg.norm(b - a) * .05
    return fuse([crisp(pipe([a, m, b], [r, r * .78, r], 5, 2, c), 50)] + [crisp(ball(q + x * s * r * .8, r * 1.15, c, 5, 3), 60) for q in (a, b) for s in (1, -1)])
def skull_gate():
    """Gorrok's gate: two piers of rock, a tusk as long as a tree on each side, a horned skull over the way, smaller ones on stakes"""
    look(**MINE); L = [crag((4.0, 4.4, 8.4), 21, (-6.1, .3, 0), 460, 8, snow=.8), crag((4.0, 4.2, 7.8), 22, (6.1, .3, 0), 460, -12, snow=.8), crag((3.2, 2.6, 3.0), 23, (-7.0, -1.1, 0), 200, 30), crag((3.0, 2.4, 2.6), 24, (7.0, -1.0, 0), 200, 60)]
    for sg in (1, -1): L += [horn([(sg * 5.2, -.9, 2.2), (sg * 6.6, -1.5, 5.6), (sg * 5.6, -1.4, 9.6), (sg * 2.6, -1.0, 11.6)], .85, 9, BONE, ridges=0), horn([(sg * 6.6, -1.2, 5.8), (sg * 8.0, -1.9, 8.0), (sg * 7.8, -1.9, 10.4)], .42, 7, BONE2), at(crisp(hoop(1.0, .18, .34, 9, '#a8683e', 1), 40), (sg * 5.86, -1.2, 3.4), aim((sg * .36, -.16, 1))), at(crisp(hoop(.86, .16, .22, 9, '#d8553a', 1), 40), (sg * 6.25, -1.38, 4.9), aim((sg * .18, -.1, 1)))]
    L += [pole((-6.6, .2, 7.7), (6.6, .2, 8.0), .46, 3, n=8), pole((-6.4, 1.0, 7.3), (6.5, .8, 7.5), .32, 4, n=7)] + [at(crisp(hoop(.56, .12, .5, 9, '#e8cf9a', 1), 40), (x, .2, 7.85), (0, 90, 0)) for x in (-5.2, -1.9, 1.9, 5.2)]
    L += [at(skull(1.75, 3, 1.2, 1.5, '#ff5a2a'), (0, -.9, 8.9), (12, 0, 0)), at(skull(.62, 4, .8, 0, None), (-3.4, -.35, 7.2), (6, 0, 8)), at(skull(.62, 5, .8, 0, None), (3.4, -.35, 7.3), (6, 0, -10))]
    for i, (x, y, h) in enumerate(((-4.0, -1.9, 2.6), (4.1, -2.0, 2.3), (-7.9, -1.7, 3.3), (7.9, -1.6, 3.1))): L += [pole((x, y, -.6), (x + .1, y, h), .10, i + 20), at(skull(.42, i + 7, .8, 0, '#ff8a3a' if i < 2 else None, False), (x + .1, y, h + .28), (4, 0, (i - 1.5) * 14))]
    L += [bone((-3.9, -1.6, .15), (-2.9, -1.9, .1), .11, 3), bone((3.4, -1.7, .12), (4.4, -1.3, .2), .11, 4)]; c = []
    for i, (x, l) in enumerate(((-4.3, 2.3), (-2.5, 1.7), (2.4, 1.9), (4.4, 2.2))): r_, q = drape(.8, l, i, ('#c8432e', '#7a3f8e')[i % 2], '#f0b04a', 'swallow', rod=False, n=5, m=6); c.append(at(q, (x, -.42, 7.55)))
    return L, c
def gorrok_throne():
    """a seat of slabs, a back of rock grown through with tusks, a great skull over his head, skulls for armrests. He keeps a cushion on it"""
    look(**MINE); L = [crag((9.4, 7.2, 1.9), 31, (0, .4, 0), 420, 0, sink=.35), crag((5.8, 2.6, 7.6), 32, (0, 3.0, .6), 520, 4, veins=.6, snow=.6), crag((3.0, 2.8, 5.4), 33, (-3.3, 2.7, .4), 300, 20, snow=.7), crag((3.0, 2.6, 4.8), 34, (3.4, 2.8, .4), 300, -30, snow=.7), block((3.6, 3.0, 1.35), (0, .6, .9), 'stone', (.96, .94), wob=.08, seed=2), block((4.0, 3.3, .34), (0, .5, 2.2), '#a394c8', wob=.05, seed=3)]
    L += [block((1.0, 2.8, 1.3), (sg * 2.35, .6, 1.4), 'stone', (.92, .95), wob=.06, seed=4 + sg) for sg in (1, -1)] + [at(skull(.62, 5 + sg, 1.0, 0, '#ff7a2a'), (sg * 2.35, -.75, 3.05), (0, 0, sg * 6)) for sg in (1, -1)]
    L += [at(skull(1.5, 9, 1.3, 1.7, '#ff5a2a'), (0, 2.05, 7.9), (14, 0, 0))]
    for sg in (1, -1):
        for i, (x, h, k) in enumerate(((1.6, 6.8, .34), (2.7, 6.0, .30), (3.9, 4.8, .28))): L.append(horn([(sg * x, 2.0 + .1 * i, 1.8), (sg * (x + .8), 1.5, h * .55 + .6), (sg * (x + .75), 1.5, h), (sg * (x + .1), 1.3, h + 1.2)], k, 7, (BONE, BONE2)[i % 2]))
    cu = crisp(box((2.5, 1.9, .42), .18, '#d8553a', (2, 2, 1)), 60); cu.p[:, 2] += .12 * np.cos(cu.p[:, 0] * 1.1) * np.cos(cu.p[:, 1] * 1.4); L += [at(cu, (0, .2, 2.74))] + [gilt(ball((sx * 1.2, .2 + sy * .9, 2.72), .13, n=6, m=4)) for sx in (1, -1) for sy in (1, -1)]
    g = rng(5); L += [bone((x, y, z), (x + g.uniform(-.8, .8), y + g.uniform(-.5, .5), z + .1), .10, i) for i, (x, y, z) in enumerate(((-3.2, -2.2, .85), (2.9, -2.4, .7), (-1.6, -2.7, .75), (3.9, -.9, .9)))] + [at(skull(.40, 14, .7, 0, None), (-2.4, -2.3, 1.1), (10, 0, -20)), at(skull(.34, 15, .7, 0, None, False), (3.3, -2.0, 1.0), (-8, 0, 30))]
    for sg in (1, -1): L += [pole((sg * 4.5, -1.6, .2), (sg * 4.55, -1.6, 2.9), .13, 5 + sg), crisp(at(turn([(.2, 0), (.52, .4), (.44, .42), (0, .3)], 8, C('#6a5a98')), (sg * 4.55, -1.6, 2.8)), 40), coals(.42, 3.1, 5 + sg, 6, .25), at(flame(.75, .34, 6 + sg), (0, 0, 3.2))]; L[-1].p += [sg * 4.55, -1.6, 0]; L[-2].p += [sg * 4.55, -1.6, 0]
    return L, None
def vault_gate():
    """the lost vault: a portal of the dwarves, square and deep, its signs half gone out. The face over it is split, and pink crystal grows out of the crack, down the piers and over the stair"""
    look(**ANVIL); g = rng(6); L = []; F = -2.8; d = 5.6
    for sx in (1, -1):
        L += [lit(block((6.6, d, 15.8), (sx * 7.65, 0, -2.0), 'wall', (.90, .94))), block((7.0, d + .4, 2.6), (sx * 7.65, 0, -2.0), 'plinth', (.98, .98)), block((6.3, d + .3, .7), (sx * 7.5, 0, 13.6), 'trim')]
        for i in range(10): L.append(block((1.7 if i % 2 else 1.25, .6, 1.24), (sx * (4.45 + (.85 if i % 2 else .62) + i * .022), F + .06 + i * .015, .7 + i * 1.28), pick(g, ST['stone']), (.98, .9), wob=.05, seed=i + sx * 9))
        dead = lambda i: ('#5f5590', .95) if g.rand() < .45 else (BLUE, .08)
        for i in range(6): c, a = dead(i); L.append(at(sign(i * 3 + sx, 1.05, .17, .10, c, a), (sx * 8.6, F - .02 + i * .025 + .03, 2.0 + i * 1.75)))
        L += [at(zig(3.2, .9, 3, .16, '#5f5590', .95) if sx > 0 else zig(3.2, .9, 3, .16), (sx * 8.4, F + .20, 12.4)), lit(block((3.4, 4.2, 5.2), (sx * 10.2, -.3, -2.0), 'stone', (.9, .9))), block((3.4, 4.2, .5), (sx * 10.2, -.3, 3.1), 'trim', (.92, .92))]
        L += [at(face(1.6, beard=6, long=1.45, seed=6 + sx, eyes='#4a4080' if sx > 0 else BLUE, helm=True), (sx * 10.1, -1.95, 5.6))]
    L += [lit(block((15.4, d * .96, 2.9), (0, 0, 11.4), 'wall')), block((9.0, d + .5, .7), (0, 0, 11.1), 'stone', (1.02, 1)), block((14.4, d + .7, .8), (0, 0, 14.0), 'trim'), shape(at(slab([(-7.0, 0), (7.0, 0), (5.4, 2.1), (2.6, 3.6), (0, 4.1), (-2.6, 3.6), (-5.4, 2.1)], d * .9, .15, C(ST['wall'])), (0, 0, 14.7))), at(writ(7.2, .95, 9, '#5f5590', .95), (0, F - .02, 12.0))]
    for i in range(3): x = (-2.7, .4, 2.6)[i]; L.append(at(sign(i * 4 + 1, .95, .17, .10, BLUE, .08), (x, F - .08, 12.0)))
    f = face(2.05, beard=7, long=.9, seed=3, helm=False, crown_=True, eyes='#ff7ad8'); l = f.p[:, 0] > .12; f.p[l] += [.42, .12, -.35]; L.append(at(f, (0, F + .5, 16.1), (0, 0, 0)))
    cr = [(.35, F - .3, 17.0, 5, 3.4, .55, 20), (.3, F - .6, 15.0, 4, 2.2, .40, 60), (5.2, F - .2, 11.6, 4, 2.6, .42, 40), (-4.6, F - .1, 13.9, 4, 2.6, .44, 20), (4.9, F - .2, 7.2, 4, 2.0, .34, 65), (6.3, F - .7, 0, 6, 4.4, .70, 26), (-5.6, F - .6, 0, 5, 3.0, .52, 28), (11.4, F + .2, 3.3, 4, 2.6, .44, 25), (-10.9, F - .9, .1, 4, 2.2, .4, 25), (7.6, 1.0, 14.2, 5, 4.2, .66, 22), (-8.0, .8, 14.1, 4, 2.6, .46, 24)]
    for i, (x, y, z, n, h, r, t) in enumerate(cr): c = cluster(n, h, r, (0, 0, 0), 'pink' if i % 4 != 3 else 'violet', 60 + i, 30, r * 1.3, sub=0); L.append(at(c, (x, y, z), (t if t > 35 else t * .4, 0, 0)))
    for q in ([(.4, F - .12, 13.9), (.9, F - .16, 12.9), (.5, F - .16, 12.1), (1.2, F - .14, 11.3)], [(5.0, F - .14, 11.0), (5.6, F - .2, 9.6), (5.1, F - .2, 8.4), (5.5, F - .2, 6.6)], [(-4.9, F - .14, 9.8), (-5.5, F - .2, 8.2), (-5.0, F - .2, 6.4)]): s = sweep(q, .16, .08, (0, -1, 0), col='#ff6ad0'); s.a[:] = .06; L.append(s)
    L += [crag((3.4, 2.8, 1.8), 41, (-3.9, F - 1.0, 0) if 0 else (-9.0, F - 1.3, 0), 180, 10), crag((2.6, 2.2, 1.4), 42, (9.6, F - 1.6, 0), 160, 50), block((1.8, 1.0, .9), (-6.6, F - 1.6, -.1), pick(g, ST['stone']), rz=24, wob=.08, seed=3), block((8.6, 5.4, .3), (0, 0, -.3), 'stone')]
    return L, None
def vault_pillar():
    """a square pillar of the dwarves, open in the middle like a cage; in it a crystal that beats like a heart"""
    look(**ANVIL); L = [lit(block((3.8, 3.8, 1.9), (0, 0, -1.0), 'plinth', (.98, .98))), block((3.5, 3.5, .6), (0, 0, .9), 'trim', (.94, .94)), lit(block((2.9, 2.9, 2.3), (0, 0, 1.4), 'wall', (.96, .96))), block((3.2, 3.2, .5), (0, 0, 3.7), 'stone'), block((3.2, 3.2, .5), (0, 0, 8.1), 'stone'), lit(block((2.8, 2.8, 3.6), (0, 0, 8.6), 'wall', (.96, .96))), block((3.0, 3.0, .7), (0, 0, 12.0), 'stone', (1.24, 1.24)), block((3.8, 3.8, 1.3), (0, 0, 12.7), 'trim')]
    for sx in (1, -1):
        for sy in (1, -1): L += [lit(block((.72, .72, 4.0), (sx * 1.14, sy * 1.14, 4.15), 'wall')), block((.80, .80, .5), (sx * 1.14, sy * 1.14, 5.9), 'stone')]
    for q in range(4): L += [at(at(fuse([at(writ(1.9, .7, 3 + q), (0, -1.42, 2.1)), at(zig(2.5, .7, 3, .12), (0, -1.40, 9.2)), at(sign(q * 2 + 1, 1.0, .17, .08, BLUE, .08), (0, -1.36, 10.5))]), (0, 0, 0)), (0, 0, 0), (0, 0, q * 90))]
    S = [(0, '#8a1fd0'), (.4, '#ff4fc4'), (.75, '#ff9ae0'), (1, '#ffe2f8')]; L += [at(facets(needle(4.4, .95, 7, .40, .42, seed=4), glass(S, 4.4, var=.10), .06, .06, .03, sub=0, inner=False), (0, 0, 3.95))] + [at(cluster(4, 1.3, .2, (0, 0, 0), 'pink', 8 + i, 45, .3), (x, y, z), (rx, 0, rz)) for i, (x, y, z, rx, rz) in enumerate(((.9, -1.3, 4.1, 20, 20), (-1.2, .9, 4.1, 0, 0), (-1.35, -1.35, 1.4, 25, -30)))]; return L, None
def log_(a, b, r, seed=0, col='#8d6a62'):
    """a whole trunk with broken ends and stumps of branches"""
    g = rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); m = (a + b) / 2 + g.uniform(-1, 1, 3) * .3; s = crisp(pipe([a, m, b], [r * 1.15, r, r * .72], 6, 2, pick(g, (col, '#7a5a58', '#a07a6a')), ends=('flat', 'tip')), 50); L = [s]; d = unit(b - a)
    for i in range(1): t = g.uniform(.25, .8); p = a + (b - a) * t; v = unit(np.cross(d, g.normal(size=3))) ; v[2] = abs(v[2]); L.append(horn([p, p + v * r * 1.8 + d * .2, p + v * r * 3.4 + d * .6], r * .42, 4, pick(g, (col, '#a07a6a')), seg=3))
    return fuse(L)
def plume(l, w, seed=0, col='#6a5af0', tip='#c8f0ff'):
    """a storm bird's feather, as long as a man, the light still in its tip"""
    n = 7; T = np.linspace(0, 1, n); W = np.sin(np.clip(T * 1.15, 0, 1) * math.pi) ** .6 * w / 2 + .01; z = .16 * l * T * T; p = np.concatenate([[(-q, -l * t, k + q * .35), (0, -l * t, k), (q, -l * t, k + q * .35)] for q, t, k in zip(W, T, z)]); f = [t for i in range(n - 1) for a in (i * 3,) for t in ((a, a + 3, a + 4), (a, a + 4, a + 1), (a + 1, a + 4, a + 5), (a + 1, a + 5, a + 2))]; s = Skin(np.array(p), f); s.f = s.f if s.normals()[:, 2].mean() > 0 else s.f[:, ::-1]; s.n = None; t = np.repeat(T, 3); s.c = mix(np.broadcast_to(C(col), s.p.shape), np.broadcast_to(C(tip), s.p.shape), ss(.55, 1, t)); s.a = np.where(t > .8, .25, 1.0); b = copy(s); b.f = b.f[:, ::-1]; b.p = b.p - [0, 0, .02]; b.n = None
    return fuse([s, b, pipe([(0, .25 * l * .3, 0), (0, -l * .5, .05 * l), (0, -l * .92, .14 * l)], [.03, .025, .01], 4, 4, '#f4ecff')])
def storm_nest():
    """a rim of whole trees woven round, bones and blue feathers in it, crystals the lightning left; open in front. Someone's wheel, a dwarf's helmet and a whole washing line went into it too"""
    look(**MINE); g = rng(8); L = []; a0, a1 = math.radians(24), math.radians(336)      # from the front (-y) round, the mouth 7 wide
    P = lambda a, r, z: np.array([r * math.sin(a), -r * math.cos(a), z])
    for j, (r, z, th, n) in enumerate(((9.6, .30, .62, 11), (10.2, .85, .56, 11), (9.2, 1.05, .50, 11), (9.8, 1.6, .50, 11), (10.2, 2.1, .44, 10))):
        for i in range(n): t = (i + .5 + g.uniform(-.2, .2)) / n; a = a0 + .10 + (a1 - a0 - .20) * t; e = (.27 + g.uniform(0, .05)) * (1 if i % 2 else -1); L.append(log_(P(a - e, r + g.uniform(-.4, .4), z + g.uniform(-.2, .3)), P(a + e, r + g.uniform(-.4, .4), z + g.uniform(-.1, .5)), th * g.uniform(.7, 1), i + j * 20))
    for i in range(15): a = a0 + .15 + (a1 - a0 - .3) * (i + .5) / 15; r = 9.9; L.append(log_(P(a, r - .7, .6), P(a + g.uniform(-.18, .18), r + g.uniform(.6, 1.5), g.uniform(3.2, 4.3)), .22, i + 200, '#a08078'))
    for i in range(12): a = g.uniform(a0 + .2, a1 - .2); L.append(bone(P(a - .12, 9.0 + g.uniform(-.2, .8), 2.0 + g.uniform(0, .6)), P(a + .12, 9.4 + g.uniform(-.3, .8), 2.5 + g.uniform(0, .6)), .16, i))
    for i in range(9): a = a0 + .3 + (a1 - a0 - .6) * (i + g.uniform(.2, .8)) / 9; L.append(at(plume(g.uniform(2.0, 2.8), .62, i, ('#5a4af0', '#3f7af8', '#7a4ae8')[i % 3]), P(a, 9.2, 2.6), R(0, 0, math.degrees(a) + g.uniform(-40, 40)) @ R(-g.uniform(15, 50), 0, 0)))
    for i in range(5): a = a0 + .25 + (a1 - a0 - .5) * i / 4; L.append(cluster(4, g.uniform(1.6, 2.4), .3, P(a, 10.2, 1.7), 'blue' if i % 2 else 'violet', i + 80, 34, .4))
    wh = fuse([at(crisp(hoop(.95, .14, .16, 14, '#a8683e', 1), 40), (0, 0, 0), (90, 0, 0)), at(crisp(hoop(.22, .3, .22, 8, '#7a4a3a', 1), 40), (0, 0, 0), (90, 0, 0))] + [bar((.16 * math.cos(q), 0, .16 * math.sin(q)), (.9 * math.cos(q), 0, .9 * math.sin(q)), .09, .09, 'wood') for q in np.arange(8) * TAU / 8]); L.append(at(wh, P(2.0, 8.75, 2.5), (-24, 12, math.degrees(2.0) + 180)))
    he = [copper(turn([(.62, 0), (.60, .3), (.42, .62), (0, .78)], 12), 3), copper(crisp(hoop(.62, .1, .16, 12, '#f0a050', 1), 40), 4, col='#f0a050')]; L.append(at(fuse(he), P(4.0, 8.9, 2.75), (14, -10, 0), 1.3)); a = 3.05; A, B = P(a - .22, 8.6, 3.5), P(a + .24, 8.7, 3.6); L += [pole(P(a - .22, 8.8, 1.5), A + [0, 0, .1], .07, 3), pole(P(a + .24, 8.9, 1.5), B + [0, 0, .1], .07, 4), rope([A, (A + B) / 2 - [0, 0, .25], B], .025)]; c = []
    for i, (t, w, h, k) in enumerate(((.18, .55, .8, '#ff8a8a'), (.38, .42, .6, '#fff4e2'), (.58, .62, .75, '#ffc84a'), (.80, .4, .62, '#8fd0ff'))):
        p = A + (B - A) * t - [0, 0, .25 * 4 * t * (1 - t)]; x = unit((B - A) * [1, 1, 0]); U, W = np.meshgrid(np.linspace(-.5, .5, 5), np.linspace(0, 1, 5), indexing='ij'); q = p + x * (U * w)[..., None] - np.array([0, 0, 1.0]) * (W * h)[..., None] + np.cross(x, (0, 0, 1)) * (.06 * np.sin(U * 9 + i) * W)[..., None]; s = cloth(q, k, .015); z = -s.p[:, 2]; s.w = np.clip((z - z.min()) / h, 0, 1); s.k[:] = i * .23; c.append(s)
    for i, (a, h, lean_) in enumerate(((1.25, 7.6, .9), (2.15, 9.0, 1.6), (3.75, 8.6, 1.5), (4.75, 7.2, .8))):      # ribs of something great, seen from afar, with rags of a sail in the wind
        r = 9.9; q = [P(a, r + .2, .2), P(a, r + 1.3, h * .38), P(a, r + 1.0, h * .72), P(a, r - lean_, h)]; L.append(horn(q, .52, 7, BONE if i % 2 else BONE2, ridges=0)); L += [at(crisp(hoop(.56 - .06 * j, .16, .26, 8, '#d8553a' if j else '#a8683e', 1), 40), q[1] * (1 - j * .55) + q[2] * j * .55, aim(q[2] - q[1])) for j in (0, 1)]
        t = np.array([math.cos(a), math.sin(a), 0]) * (1 if i < 2 else -1); g2 = rng(i + 70); U = np.linspace(0, 1, 6); rag = [g2.uniform(.45, 1) for _ in U]
        for j in range(5): net = np.array([[(q[2] * (1 - v * .55) + q[1] * v * .55) + t * u * (3.6 - .8 * v) * (1, .55, .92, .40, .70)[int(round(v * 4))] + [0, 0, .5 * u * (1 - v) - .5 * u * u] for u in (U[j], U[j + 1])] for v in np.linspace(0, 1, 5)]); s = cloth(net, ('#7a4ae8', '#ff7a4a', '#7a4ae8', '#5a3ac0', '#ff7a4a')[(i + j) % 5], .03); w = np.array([[u ** 1.2 for u in (U[j], U[j + 1])] for v in range(5)]).ravel(); s.w = np.concatenate([w, w]); s.k[:] = i * .3; c.append(s)
    return L, c
def storm_spike():
    """a needle of dark rock, copper run through it from foot to tip, where the lightning sits"""
    look(**MINE); L = []; g = rng(4); n = 7; A = np.arange(n) / n * TAU; R_ = [(1.95, -1.5), (1.72, .3), (1.40, 3.2), (1.16, 6.4), (.86, 10.0), (.56, 13.4), (.26, 16.2)]; rings = []
    for i, (r, z) in enumerate(R_): k = 1 + g.uniform(-.16, .16, n); rings.append(np.stack([np.cos(A + i * .13) * r * k + .35 * math.sin(z * .22), np.sin(A + i * .13) * r * k + .25 * math.cos(z * .3) - .25, np.full(n, z) + g.uniform(-.3, .3, n) * (i > 0)], 1))
    s = crisp(loft(np.array(rings), C('#6f61a0'), (True, True)), 20); dye(s, '#a596cc', ss(.1, .9, s.normals()[:, 0] * -.5 + s.n[:, 2] * .8 + .2)); L.append(s); tipc = rings[-1].mean(0)
    for j in range(4):
        a = j / 4 * TAU + .4; P = []
        for i, (r, z) in enumerate(R_): t = a + .5 * math.sin(i * 1.7 + j); c = rings[i].mean(0); P.append(c + V(math.cos(t), math.sin(t), 0) * r * 1.0 + [0, 0, 0])
        q = pipe(P, [.20, .20, .17, .15, .13, .11, .08], 5, 14, '#ff9040'); q = metal(crisp(q, 50), 'copper'); q.c = mix(q.c, np.broadcast_to(C('#ff9a4a'), q.p.shape), ss(6, 15, q.p[:, 2])); q.a = lerp(1.0, .15, ss(5, 14, q.p[:, 2])); L.append(q)
    L += [crag((3.0, 2.8, 1.9), 51, (.9, .7, -.2), 300, 10), crag((2.2, 2.0, 1.3), 52, (-1.0, .9, -.2), 200, 40), crag((1.8, 1.6, 2.6), 53, (.6, -1.0, -.3), 160, 0)]
    L += [at(facets(needle(3.0, .46, 6, .62, .35, seed=6), glass([(0, '#2f6ff0'), (.4, '#5fd0ff'), (1, '#ffffff')], 3.0, var=.08), .03, .05, .02, sub=0, inner=False), tipc + [0, 0, -1.1]), at(crisp(hoop(.62, .12, .16, 9, '#e8843e', 1), 40), tipc + [0, 0, -.5]), cluster(4, 1.5, .24, (-1.5, -.9, 0), 'blue', 5, 30, .4), cluster(3, 1.1, .2, (1.4, .8, 0), 'violet', 6, 30, .3)]; return L, None
ALL = {k: v for k, v in list(globals().items()) if k in 'skull_gate gorrok_throne vault_gate vault_pillar storm_nest storm_spike'.split()}
def make(n): s, c = ALL[n](); done('ruins/dragonspine/' + n, s, c)
if __name__ == '__main__': [make(n) for n in ALL]
