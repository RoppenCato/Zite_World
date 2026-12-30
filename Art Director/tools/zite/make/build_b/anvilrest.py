"""Anvilrest, the dwarves' hold in the mountain: battered walls of cut violet stone, copper vaults like barrels, towers that wear helmets, stone faces with forge light in their eyes, blue signs."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stones import *
ANVIL = dict(wall='#ab9aca', stone=('#8575b0', '#9384bb', '#786aa4'), trim='#cdbfe2', roof=('#cf6530', '#dc7840', '#bd5628'), wood='#7d4a44', leaf='#2d6f9e', glass='#ffae48', metal='gold', green=('leafdark', 'leaf', 'leaf2'), bloom=('#ff9ac0', '#ffffff', '#ffd06a'), cloth=('#2458b8', 'gold'), under='#8a7bb0', plinth=('#6d5f9c', '#796ba8', '#625592'))
BLUE, FORGE, SNOW, VERD, DEEP = '#38b4ff', '#ff8424', '#f4f6ff', '#5fbfa6', '#5b4f86'
def shape(s): s = outside(crisp(s, 34)); return s
def cutline(w, h, c=.30): return np.array([(-w / 2, 0), (-w / 2, h - w * c), (-w / 2 + w * c * .8, h), (w / 2 - w * c * .8, h), (w / 2, h - w * c), (w / 2, 0)])
def copper(s, seed=0, verd=.0, z0=0.0, z1=1.0, col=None):
    """copper with a soft gleam, green where the rain runs off (verd: how much, from z1 down to z0)"""
    g = rng(seed); s = metal(crisp(s, 40) if s.n is None else s, 'copper'); s.c = mix(s.c, np.broadcast_to(C(pick(g, ST["roof"], .04, 4) if col is None else col), s.c.shape), .68)
    if verd: n = noise(s.p[:, 0] * 1.1 + seed, s.p[:, 1] * 1.1, s.p[:, 2] * .5); dye(s, VERD, np.clip(ss(z1, z0, s.p[:, 2] + (n - .5) * (z1 - z0)) * verd, 0, 1))
    return s
def vault(w, d, h, over=.5, front=.55, seg=5, p=2.5, n=13, t=.24, eave=.35, ribs=True, seed=0, verd=.8, cols=None, snow=.0, crest=True):
    """a copper vault over walls w by d whose top is at z 0, h high, laid in seg sheets with ribs between. Gives (skin, zf(x) for the gable wall)"""
    W = w / 2 + over; g = rng(seed); a = np.linspace(math.pi, 0, n); pw = 2 / p; X = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** pw; Z = np.abs(np.sin(a)) ** pw; X = np.concatenate([[-1.0], X, [1.0]]); Z = np.concatenate([[-eave / h], Z, [-eave / h]])
    def strip(y0, y1, up, th, c, sd, vd):
        O = np.stack([X * (W + up), Z * (h + up) + np.where(Z < 0, -up * .3, 0)], 1); I = np.stack([X * (W + up - th), Z * (h + up - th) + np.where(Z < 0, -up * .3, 0)], 1); r = np.stack([np.stack([O[:, 0], O[:, 0] * 0 + y0, O[:, 1]], 1), np.stack([O[:, 0], O[:, 0] * 0 + y1, O[:, 1]], 1), np.stack([I[:, 0], I[:, 0] * 0 + y1, I[:, 1]], 1), np.stack([I[:, 0], I[:, 0] * 0 + y0, I[:, 1]], 1)], 1)
        s = outside(crisp(loft(r, 'white', (True, True)), 32)); s = copper(s, sd, vd, -eave, h * .75, c)
        if snow: dye(s, SNOW, ss(.80, .93, s.normals()[:, 2] + (noise(s.p[:, 0] * .9 + sd, s.p[:, 1] * .9, 0 * s.p[:, 2]) - .5) * .4) * snow)
        return s
    y0, y1 = -d / 2 - front, d / 2 + front; L = []; e = (y1 - y0) / seg
    for i in range(seg): L.append(strip(y0 + i * e, y0 + (i + 1) * e, 0, t, pick(g, cols or ST['roof'], .05, 4), seed + i, verd))
    if ribs:
        for i in range(seg + 1): y = y0 + i * e + (.0 if 0 < i < seg else (.12 if i == 0 else -.12)); k = 1.5 if i in (0, seg) else 1; L.append(strip(y - .13 * k, y + .13 * k, .13 * k, .3, '#b85a30', seed + 50 + i, 0))
    if crest:
        for i in range(seg): L.append(crisp(at(slab([(-e * .30, 0), (e * .30, 0), (e * .16, .30), (0, .46), (-e * .16, .30)], .14, .03, C('gold')), (0, y0 + (i + .5) * e, h - .02), (0, 0, 90)), 40)); L[-1] = metal(L[-1], 'gold')
    return fuse(L), lambda x: max(0.0, h * max(0.0, 1 - min(1, abs(x) / W) ** p) ** (1 / p) - t)
def lit(s, a=None): s.a = np.minimum(s.a, .90 if a is None else a); return s
def hewn(w, d, h, z=0.0, taper=.94, col='wall', bev=.10): return lit(crisp(at(box((w, d, h), bev, C(first(col)), (2, 2, 2), top=taper), (0, 0, z + h / 2)), 40))
def zig(w, h, n, t=.10, col=BLUE, a=.10, y=-.03):
    """a band of angles that shines, flat on the wall y = 0: w wide, h high, n teeth, its foot at z 0"""
    x = np.linspace(-w / 2, w / 2, 2 * n + 1); z = np.where(np.arange(2 * n + 1) % 2 == 0, 0, h - t); p = np.concatenate([np.stack([x, x * 0 + y, z], 1), np.stack([x, x * 0 + y, z + t], 1)]); m = len(x); f = []
    for i in range(m - 1): f += [(i, i + 1, i + 1 + m), (i, i + 1 + m, i + m)]
    s = Skin(p, f); s.paint(C(col)); s.n = np.tile(V(0, -1.0, 0), (len(p), 1)); s.a[:] = a; return s
def writ(w, h, seed=0, col=BLUE, a=.08, gap=1.6):
    """a line of signs cut into stone, w wide, h high, middle at x 0, foot at z 0, on the wall y = 0"""
    n = max(1, int(w / (h * gap * .75))); g = rng(seed); return fuse([at(sign(g.randint(10), h, .17, .07, col, a), (((i + .5) / n - .5) * w, -.03, 0)) for i in range(n)])
def dwin(w=.8, h=1.2, glass='warm', seed=0, f=.16, bars=1, sill=True, a=.2, out=.04):
    o = cutline(w, h); L = [frame(o, f, .16, 'trim'), pane(o, glass, -.02 - out, a=a)] + [block((.07, .06, h - .02), (w * ((i + 1) / (bars + 1) - .5), -.04 - out, 0), 'stone') for i in range(bars)] + [block((w, .06, .07), (0, -.04 - out, h * .52), 'stone')]
    if sill: L.append(block((w + f * 2 + .16, .34, .16), (0, -.15, -.16), 'trim'))
    return fuse(L)
def ddoor(w=1.5, h=2.5, col='leaf', step=2, seed=0, f=.34, lamp=True, runes=True):
    """a dwarf's door: heavy boards between two bronze straps, a hewn frame, signs over it"""
    o = cutline(w, h, .26); c = C(first(col)); g = rng(seed); q = pane(o, 'dark', -.01, 1.0); q.c[:] = dusky(c, .7); L = [q, frame(o, f, .30, 'trim', 9)]; m = 4
    for i in range(m): x = (i + .5) / m * w - w / 2; L.append(block((w / m - .04, .10, h - (.02 if 0 < i < m - 1 else w * .22)), (x, -.06, .01), tone(c, g.uniform(.9, 1.1))))
    for z in (h * .14, h * .60): L.append(gilt(crisp(slab([(-w * .46, -.09), (w * .30, -.09), (w * .42, 0), (w * .30, .09), (-w * .46, .09)], .05, .012, C('gold')), 40))); L[-1].p += [0, -.14, z]
    L += [gilt(at(hoop(.13, .05, .05, 10, 'gold', 1), (w * .28, -.18, h * .40), (90, 0, 0)))]
    if runes: L += [block((w + f * 2 + .5, .52, .56), (0, -.22, h + f * .75), 'stone', (1.10, 1)), at(writ(w + f, .42, seed), (0, -.49, h + f * .75 + .07))]
    Q = [at(fuse(L), (0, 0, step * .2))]
    if step: Q.append(at(steps(w + f * 2 + .6, step, seed=seed), (0, .02, 0)))
    if lamp: Q.append(lantern((w / 2 + f + .42, -.44, h * .92 + step * .2), 1.25, .44, FORGE))
    return fuse(Q)
def coals(r, z=0.0, seed=0, n=9, h=.2):
    """embers that shine, in a bowl r wide"""
    g = rng(seed); L = [crisp(turn([(r, 0), (r * .7, h * .55), (0, h * .8)], 9, C('#c93a12')), 30)]
    for i in range(n): a = g.uniform(0, TAU); q = r * .78 * math.sqrt(g.rand()); L.append(crisp(ball((q * math.cos(a), q * math.sin(a), h * .6), r * g.uniform(.17, .27), pick(g, ('#ff7a1a', '#ffae2e', '#e84a14')), 5, 3, .25, i), 20))
    s = fuse(L); s.a[:] = .14; s.p[:, 2] += z; return s
def face(k=1.0, eyes=FORGE, beard=7, long=1.5, merry=False, helm=True, col='#b4a4d0', hair='#d9cdea', seed=0, side=0.0, crown_=False, mid=0.0):
    """a dwarf's face hewn in stone, two units broad, its middle between the eyes at the nought, on the wall y = 0 looking to -y. beard: how many locks, long: their length; side: only locks farther out than this (then a door may stand between them)"""
    c, h = C(col), C(hair); d = tone(c, .82); L = [shape(at(box((1.72, 1.0, 1.55), .24, c, (2, 1, 2), top=.92), (0, .12, -.10)))]
    for sg in (1, -1):
        L += [block((.58, .12, .36), (sg * .42, -.40, -.09), DEEP, a=1), at(crisp(box((.92, .44, .27), .07, tone(c, 1.05)), 40), (sg * .43, -.50, .33), (0, sg * (13 if merry else -13), 0)), shape(ball((sg * .62, -.40, -.27), (.36, .22, .25), tone(c, 1.04), 8, 6))]
        e = crisp(slab([(-.21, 0), (-.10, .10), (.10, .10), (.21, 0), (.10, -.09), (-.10, -.09)], .06, .01, C(eyes)), 40); e.a[:] = .06; L.append(at(e, (sg * .42, -.47, .09)))
        y = .34 if merry else -.10; L.append(shape(pipe([(sg * .05, -.80, -.46), (sg * .42, -.86, -.62), (sg * .86, -.66, -.62), (sg * 1.16, -.42, -.62 + y)], [.12, .21, .16, .03], 6, 6, h)))
        L.append(shape(ball((sg * .94, .02, -.05), (.17, .22, .32), c, 7, 5)))
    L += [block((.50, .56, .66), (0, -.62, -.34), c, (.46, .40)), shape(ball((0, -.86, -.26), (.27, .22, .20), tone(c, 1.03), 8, 6))]
    for i in range(beard):
        x = (i + .5) / beard * 2 - 1; 
        if abs(x) < side and not mid: continue
        l = long * (1 - .38 * abs(x)) if not side else (mid * (1 + .8 * abs(x)) if abs(x) < side else long * (.86 + .14 * abs(x))); g = rng(seed + i); L.append(shape(pipe([(x * .84, -.50 + .16 * abs(x), -.55), (x * .92, -.72 + .2 * abs(x), -.62 - l * .35), (x * .90, -.62 + .2 * abs(x), -.62 - l * .72), (x * .84 + .05 * g.uniform(-1, 1), -.50 + .2 * abs(x), -.62 - l)], [1.05 / beard, 1.28 / beard, 1.02 / beard, .02], 5, 6, tone(h, g.uniform(.93, 1.06)))))
        if (i % 2 == 0 if not side else abs(x) >= side): L.append(gilt(at(turn([(1.16 / beard, 0), (1.34 / beard, .06), (1.34 / beard, .14), (1.12 / beard, .20)], 7), (x * .91, -.65 + .2 * abs(x), -.66 - l * .66))))
    if helm:
        L += [crisp(box((2.02, 1.24, .34), .06, C('#d9824a'), at_=(0, .06, .62)), 34), block((.24, .30, .74), (0, -.62, .02), '#d9824a', (1.25, 1))]; L[-2:] = [copper(q, 3 + i) for i, q in enumerate(L[-2:])]
        L += [at(writ(1.75, .27, seed + 3), (0, -.565, .49))]; q = turn([(1.0, .74), (.97, 1.0), (.82, 1.34), (.52, 1.62), (0, 1.76)], 14, sq=(1, .62)); q.p[:, 1] += .06; L += [copper(q, 5), copper(crisp(sweep([(0, -.60, .78), (0, -.52, 1.28), (0, -.22, 1.66), (0, .14, 1.80), (0, .5, 1.6)], .20, .20, (0, -.5, 1)), 40), 6, col='#f0a050')]
    if crown_:
        for i in range(5): x = (i - 2) * .47; L.append(block((.34, 1.1, .46 + .16 * (2 - abs(i - 2))), (x, .05, .44), tone(c, 1.0 - .05 * (i % 2)), (.9, .95)))
        L += [crisp(box((2.24, 1.2, .36), .05, tone(c, 1.06), at_=(0, .06, .61)), 34), at(writ(1.9, .28, seed + 3), (0, -.55, .47))]
    return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def buttress(w, d, h, z=0.0, seed=0):
    """a pier against the wall y = 0 in two steps, a slope on each"""
    g = rng(seed); return fuse([block((w, d, h * .55 + 1.5), (0, -d / 2 + .1, z - 1.5), pick(g, ST['stone'])), block((w * 1.02, d * 1.02, .22), (0, -d / 2 + .1, z + h * .55), 'trim', (.96, .7)), block((w * .8, d * .62, h * .42), (0, -d * .31 + .1, z + h * .55), pick(g, ST['stone'])), block((w * .84, d * .66, .26), (0, -d * .31 + .1, z + h * .97), 'trim', (.9, .4))])
# ---------------------------------------------------------------- the hold
def hold_gate():
    """the king's gate: a face as high as a house looks out of the mountain, its beard parts round two doors of bronze"""
    look(**ANVIL); F = -4.2; L = []; w, h, d = 5.6, 8.1, 8.0
    m = wallarch(16.4, 14.6, d, w, h, 'flat', ST['wall'], n=7); m.p[:, 1] += F; m.p[:, 0] *= 1 - .010 * np.clip(m.p[:, 2], 0, 99) * (np.abs(m.p[:, 0]) > 4); L.append(lit(m)); L += [block((5.4, d, 2.1), (sx * 5.5, F + d / 2, -2.0), 'plinth') for sx in (1, -1)] + [block((6.0, d, 1.9), (0, F + d / 2, -1.92), 'stone')]
    g = rng(3)
    for sx in (1, -1):
        for i in range(8): L.append(block((1.5 if i % 2 else 1.1, .55, 1.04), (sx * (7.6 - (.75 if i % 2 else .55) - i * .075), F - .12, i * 1.07), pick(g, ST['stone']), (.98, .9), wob=.03, seed=i + sx * 9))
        P = lambda z: V(sx * 6.7, F - .1, z); L += [block((2.5, 1.5, 10.6), (sx * 7.05, F - .10, -1.4), 'stone', (.86, .74)), block((2.75, 1.6, .5), (sx * 7.05, F - .08, 9.0), 'trim'), at(zig(1.5, .9, 2, .14), (sx * 7.05, F - .75, 6.9)), at(writ(1.4, .62, 5 + sx), (sx * 7.05, F - .80, 5.6))]
        L += [copper(crisp(turn([(1.45, 9.4), (1.5, 9.7), (1.25, 10.6), (.55, 11.3), (.0, 11.6)], 12), 40), 4 + sx, .5, 9.3, 10.6), gilt(at(finial(1.0, .16), (0, 0, 11.4)))]; 
        for q in L[-2:]: q.p += [sx * 7.05, F + .25, 0]
    L += [at(frame(archline(w, h, 7, 'flat'), .62, .5, 'trim', 13), (0, F, 0))]
    y = .9; o = archline(w, h, 7, 'flat'); q = pane(o, 'dark', 0, 1.0); q.c[:] = C('#3a2a55'); L.append(at(q, (0, y, 0)))      # the leaves of the door, five metres in
    for sx in (1, -1):
        for i in range(3): x = sx * (.48 + i * .92); L.append(block((.86, .22, h - .15 - (.5 if i == 2 else .12)), (x, y - .12, .05), pick(g, ('#2d6f9e', '#28638f', '#347aa8'), .04)))
        for z in (1.2, 3.8, 6.2): L.append(copper(crisp(box((2.66, .16, .42), .04, at_=(sx * 1.40, y - .28, z)), 40), int(z), col='#e39a55'))
        for z in (1.2, 3.8, 6.2):
            for x in (.45, 1.4, 2.35): L.append(gilt(crisp(ball((sx * x, y - .38, z), (.13, .08, .13), n=6, m=4), 50)))
        r = crisp(slab([(0, -.95), (.62, -.70), (.95, 0), (.62, .70), (0, .95)], .24, .05, C('gold')), 40); r.p[:, 0] *= 1; r = gilt(r); r = r if sx > 0 else mirror(r); L.append(at(r, (sx * .03, y - .36, 4.95)))
    q = hammers(1.75); q.c[:] = C(DEEP); L += [at(q, (0, y - .56, 4.95)), block((.07, .1, 7.6), (0, y - .25, .1), '#7fd4ff', a=.1)]
    L += [at(face(4.15, beard=10, long=1.55, side=.62, helm=False, crown_=True, seed=4, mid=.16), (0, F + .75, 12.35))]
    for sx in (1, -1): L += [at(lantern((0, 0, 0), 2.4, 0, FORGE), (sx * 5.35, F - 1.35, 4.9)), bar((sx * 5.35, F + .1, 5.0), (sx * 5.35, F - 1.5, 5.1), .16, .2, 'wood')]
    for x, y_, z, q, s_ in ((-7.0, -.4, 13.2, (4.6, 4.6, 3.4), 1), (7.2, -.2, 13.0, (4.4, 4.6, 3.0), 2), (-4.6, 1.2, 14.2, (5.0, 4.4, 4.4), 3), (4.4, 1.4, 14.2, (5.2, 4.4, 3.7), 4), (0, 1.9, 14.0, (6.4, 4.2, 5.2), 5), (-8.3, .8, 5.0, (3.2, 5.0, 7.4), 6), (8.3, .8, 4.4, (3.2, 5.0, 7.0), 7)): L.append(crag(q, s_, (x, y_, z), 300, 0, snow=1, sink=.1))
    return L, None
def hold_wall():
    """eight metres: a leaning face, a pier in the middle with a tall copper leaf on it, a flame in it, a band of blue angles, square teeth with copper caps. Ends flush at 4"""
    look(**ANVIL); g = rng(2); o = lambda y0, y1: [(-4.01, y0), (4.01, y0), (4.01, y1), (-4.01, y1)]; L = [lit(crisp(ringed([(-1.5, o(-1.45, 1.4)), (0, o(-1.40, 1.4)), (4.7, o(-1.12, 1.4)), (5.15, o(-1.12, 1.4))]), 30))]; L[0].paint(C(ST['wall'])); lit(L[0])
    for i in range(7): L.append(block((1.12, .42, .95 + .12 * (i % 2)), (-3.44 + i * 1.147, -1.42, 0), pick(g, ST['plinth']), (.97, .7), wob=.03, seed=i))
    L += [at(buttress(1.5, 1.0, 4.4, seed=3), (0, -1.12, 0)), block((8.02, 3.1, .34), (0, .02, 4.80), 'trim'), block((8.02, .52, .55), (0, -1.12, 5.14), 'stone'), at(zig(3.0, .62, 5), (-2.35, -1.17, 3.75), (3.4, 0, 0)), at(zig(3.0, .62, 5), (2.35, -1.17, 3.75), (3.4, 0, 0))]
    leaf = lambda k: [(-.52 * k, 1.05), (-.34 * k, 1.62), (0, 1.05 + .98 * k), (.34 * k, 1.62), (.52 * k, 1.05), (.36 * k, .45), (0, 1.05 - .98 * k), (-.36 * k, .45)][::-1]; L += [at(gilt(crisp(slab(leaf(1.14), .10, .02, C('#f0b85a')), 40)), (0, -2.14, .30)), at(copper(crisp(slab(leaf(1.0), .16, .04, C('#d9824a')), 40), 2), (0, -2.19, .30)), at(sign(8, 1.0, .15, .08, BLUE, .08), (0, -2.30, .82))]
    for x in (-3.0, -1.0, 1.0, 3.0): L += [block((1.12, .60, .78), (x, -1.12, 5.62), 'stone', (.96, .9)), copper(block((1.24, .74, .22), (x, -1.12, 6.36), 'roof', (.75, .6)), int(x) + 5)]
    for sx in (1, -1): L.append(at(dwin(.5, 1.0, seed=2, bars=0, sill=False), (sx * 2.35, -1.29, 2.0), (3.4, 0, 0)))
    return L, None
def hold_tower():
    """eight-sided and leaning in, its head a dwarf's helmet of copper, two lit slits for eyes, a nose guard, a crest"""
    look(**ANVIL); L = [lit(shape(turn([(3.45, -2.0), (3.35, .1), (3.05, 3), (2.75, 8.4)], 8, C(ST['wall'])))), shape(turn([(3.5, -2.0), (3.5, .55), (3.2, .9)], 8, C(ST['plinth'][0]))), shape(turn([(2.7, 7.6), (3.05, 8.2), (3.3, 8.4), (3.3, 9.0), (2.9, 9.0)], 8, C(ST['trim'])))]; g = rng(4)
    for i in range(8):
        a = i * 45 + 22.5
        for j in range(6): r = np.interp(1.0 + j * 1.15, [0, 3, 8.4], [3.40, 3.10, 2.80]); L.append(at(block(((.95, .6)[j % 2], .5, 1.0), (0, -r + .16, 1.0 + j * 1.15), pick(g, ST['stone']), (.97, .9), wob=.02, seed=j + i * 7), (0, 0, 0), (0, 0, a)))
        if i % 2 == 0: L.append(at(dwin(.62, 1.35, seed=i, bars=0), (0, -2.76, 3.5) if 0 else (0, 0, 0))); L[-1] = at(at(L[-1], (0, -2.80, 4.9), (4, 0, 0)), (0, 0, 0), (0, 0, i * 45 + 22.5 * 0))
    L.append(shape(turn([(2.85, 9.0), (2.80, 10.3)], 8, C(DEEP))))
    H = [(3.22, 10.05), (3.34, 10.2), (3.30, 10.75), (3.10, 11.4), (2.55, 12.3), (1.55, 13.0), (0, 13.35)]; q = turn(H, 16); L += [copper(q, 3, .45, 9.9, 11.4), copper(ring(3.2, 10.42, .42, .16, 16), 7, col='#f0a050')]; L += [gilt(crisp(at(ball((0, -3.42, 10.44), (.12, .08, .12), n=6, m=4), (0, 0, 0), (0, 0, i * 30 + 15)), 50)) for i in range(12)]
    cr = [(0, -3.3, 10.6), (0, -3.10, 11.6), (0, -2.40, 12.65), (0, -1.2, 13.35), (0, 0, 13.55), (0, 1.2, 13.35), (0, 2.4, 12.65), (0, 3.1, 11.6)]; L += [copper(sweep(cr, .5, .42, [(0, p[1], p[2] - 9.5) for p in cr]), 8, col='#f0a050'), copper(block((.62, .34, 1.75), (0, -3.22, 8.75), 'roof', (1.35, 1)), 9, col='#e38a4c')]
    for sg in (1, -1): e = crisp(slab([(-.80, -.22), (.62, -.40), (.80, .14), (-.62, .36)], .1, .02, C(FORGE)), 40); e.a[:] = .06; e = e if sg > 0 else mirror(e); L += [at(e, (sg * 1.20, -3.02, 9.62), (0, 0, sg * 22)), copper(at(block((1.1, .30, 1.3), (0, -3.02, 9.0), 'roof', (.8, 1)), (0, 0, 0), (0, 0, sg * 68)), 10, .6, 9, 10.4)]
    L += [at(flag_post(), (0, 0, 13.4))] if 0 else []
    return L, None
def mug(k=1.0):
    """a chimney like a mug of beer: staves, hoops, a handle, and foam that runs over"""
    L = [crisp(turn([(.50, 0), (.60, .5), (.62, 1.1), (.60, 1.35)], 10, C('#a8623e')), 40)]; g = rng(3)
    for z in (.22, 1.02): L.append(copper(crisp(turn([(np.interp(z, [0, .5, 1.1], [.52, .62, .64]), z - .08), (np.interp(z, [0, .5, 1.1], [.56, .66, .68]), z), (np.interp(z, [0, .5, 1.1], [.52, .62, .64]), z + .1)], 12), 40), 2, col='#f0a050'))
    L.append(pipe([(.58, 0, 1.15), (1.02, 0, 1.12), (1.08, 0, .62), (.60, 0, .38)], [.10, .11, .10, .09], 6, 8, '#a8623e'))
    for i in range(7): a = i / 7 * TAU; L.append(ball((.42 * math.cos(a), .42 * math.sin(a), 1.42 + .05 * (i % 2)), g.uniform(.26, .34), '#fff8ea', 8, 5))
    L += [ball((.05, 0, 1.58), .40, '#fff8ea', 9, 6), ball((-.50, -.36, 1.12), (.17, .15, .30), '#fff8ea', 7, 5)]; return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def stack(w, h, seed=0):
    """a square chimney of cut stone with a copper hood that glows"""
    g = rng(seed); L = [block((w, w, h), (0, 0, 0), pick(g, ST['stone']), (.88, .88)), block((w * 1.12, w * 1.12, .22), (0, 0, h - .1), 'trim')]; L += [block((.12, .12, .4), (sx * w * .4, sy * w * .4, h + .1), 'stone') for sx in (1, -1) for sy in (1, -1)]; L += [copper(block((w * 1.2, w * 1.2, .34), (0, 0, h + .45), 'roof', (.35, .35)), seed), block((w * .62, w * .62, .16), (0, 0, h + .1), FORGE, a=.10)]; return fuse(L)
def dwarf_house_a():
    look(**ANVIL); w, d, h = 8.2, 7.2, 4.0; F = -d / 2; L = [footing(w, d, .7, 1.6, seed=1, size=1.4), hewn(w, d, h, taper=.95), quoins(w * .985, d * .985, h - .5, .5, sh=.88, size=.95, seed=2, out=.06)]; r, zf = vault(w * .95, d * .95, 3.1, .55, .55, 4, 2.5, seed=1, eave=.35); L.append(at(r, (0, 0, h)))
    for q in (0, 180): L += [at(at(gablewall(w * .95, zf, .3, 'wall', n=9), (0, F * .955, h - .02)), (0, 0, 0), (0, 0, q)), at(at(zig(w * .74, .5, 7), (0, F * .955 - .02, h + .05)), (0, 0, 0), (0, 0, q)), at(at(gilt(at(hoop(.52, .16, .14, 8, 'gold', 1), (0, 0, 0), (90, 0, 0))), (0, F * .955 - .05, h + 1.45)), (0, 0, 0), (0, 0, q)), at(at(glow(shape(at(turn([(.45, 0), (0, .06)], 8, C(FORGE)), (0, 0, 0), (90, 0, 0))), FORGE, .12), (0, F * .955 - .03, h + 1.45)), (0, 0, 0), (0, 0, q))]
    L += [at(ddoor(1.5, 2.45, seed=1), (0, F + .06, 0)), at(stack(1.0, 2.0, 3), (2.2, 1.4, h + 1.35))]; L += [at(dwin(.95, 1.3, seed=i), (x, F + .02, 1.35)) for i, x in enumerate((-2.65, 2.75))]
    for sx in (1, -1): L += [at(at(dwin(.95, 1.3, seed=5), (dx, 0, 1.35)), (sx * (w / 2 - .04), 0, 0), (0, 0, sx * 90)) for dx in (-1.6, 1.6)] + [at(buttress(.9, .7, 3.4, seed=6), (sx * (w / 2 - .06), 0, 0), (0, 0, sx * 90))]
    L += [at(dwin(.95, 1.3, seed=8), (1.6, -F - .02, 1.35), (0, 0, 180)), at(shape(turn([(.42, 0), (.52, .4), (.44, .85), (.36, .85), (.34, .7), (0, .7)], 9, C('#a8623e'))), (-3.75, F - .75, 0)), at(gilt(hoop(.49, .05, .1, 9, 'gold', 1)), (-3.75, F - .75, .25)), at(gilt(hoop(.47, .05, .1, 9, 'gold', 1)), (-3.75, F - .75, .66))]; return L, None
def dwarf_house_b():
    """higher and narrower, an upper floor that stands out on stone brackets, a stair of teeth on its gables, and a mug for a chimney"""
    look(**ANVIL); w, d, h, z1 = 7.6, 7.0, 5.0, 2.95; F = -d / 2; L = [footing(w, d, .7, 1.6, seed=3, size=1.4), hewn(w, d, z1 + .1, taper=.97), hewn(w + .55, d + .5, h - z1 - .1 + 0, z1 + .1, .985, 'trim'), quoins(w * .99, d * .99, z1 - .5, .5, sh=.8, size=.9, seed=2, out=.06), band(w + .4, d + .36, z1 + .08, .30, .16)]
    r, zf = vault(w + .3, d + .3, 3.0, .5, .5, 4, 2.0, seed=4, eave=.3); L.append(at(r, (0, 0, h))); f2 = F - .25
    for q in (0, 180): L += [at(at(gablewall(w + .3, zf, .3, 'trim', n=9), (0, f2 + .04, h - .02)), (0, 0, 0), (0, 0, q)), at(at(dwin(1.0, 1.25, seed=3), (0, f2 + .02, h + .55)), (0, 0, 0), (0, 0, q))]
    for i in range(6): x = (i / 5 - .5) * (w - .4); L.append(block((.36, .55, .5), (x, F - .1, z1 - .45), 'stone', (1, 1.6)))
    L += [at(zig(w + .1, .46, 9), (0, f2 - .02, z1 + .32)), at(ddoor(1.5, 2.3, '#b8453c', seed=2, runes=False), (-1.6, F + .04, 0)), at(dwin(1.5, 1.2, seed=2, bars=2), (1.7, F + .02, 1.25))] + [at(dwin(.85, 1.1, seed=i), (x, f2 + .01, z1 + .92)) for i, x in enumerate((-2.5, 0, 2.5))]
    for sx in (1, -1): L += [at(at(dwin(.85, 1.1, seed=6), (dx, 0, z1 + .92)), (sx * (w / 2 + .25), 0, 0), (0, 0, sx * 90)) for dx in (-1.8, 1.8)] + [at(at(dwin(.9, 1.1, seed=7), (0, 0, 1.2)), (sx * (w / 2 - .02), 0, 0), (0, 0, sx * 90))]
    L += [at(dwin(.9, 1.1, seed=9), (0, -F + 0, 1.2), (0, 0, 180)), at(mug(1.45), (2.0, 1.4, h + 2.35)), block((1.5, 1.5, 1.95), (2.0, 1.4, h + .5), 'stone', (.95, .95))]; return L, None
def great_forge():
    """open to the front: a furnace with a face, its mouth full of coals, its breath up a great chimney; bellows, a trough, hammers on the wall"""
    look(**ANVIL); w, d, h = 9.0, 7.6, 6.4; g = rng(5); L = []
    L += [block((9.4, 8.4, 1.62), (0, 0, -1.5), 'plinth'), block((9.2, .95, h + 1.4), (0, 3.6, -1.4), 'wall'), ]; lit(L[-1])
    for sx in (1, -1): L += [lit(block((.9, 7.8, 5.2), (sx * 4.1, 0, 0), 'wall')), at(quoins(.9, 7.8, 5.0, .1, sh=.85, size=.7, seed=4 + sx, corners='ab'), (sx * 4.1, 0, 0)), at(zig(6.4, .6, 9), (sx * 4.57, 0, 4.2), (0, 0, sx * 90)), at(buttress(1.0, .55, 4.0, seed=3), (sx * 4.5, 1.0, 0), (0, 0, sx * 90))]
    for x in (-1.5, 1.5): L += [shape(at(turn([(.62, 0), (.62, .4), (.46, .6), (.40, 3.9), (.62, 4.5), (.66, 4.9)], 8, C(ST['trim'])), (x, -3.4, .1))), at(writ(.5, .5, int(x + 3)), (x, -3.83, 2.2))]
    r, zf = vault(8.9, 7.8, 3.0, .5, .55, 5, 2.4, seed=7, eave=.3, t=.28); L += [at(r, (0, 0, 5.15)), block((9.0, .7, .55), (0, -3.5, 4.75), 'wood'), at(gablewall(8.9, zf, .4, 'wall', n=9), (0, 3.95, 5.1), (0, 0, 180))]
    L += [at(writ(6.2, .66, 21, FORGE, .08), (0, -3.87, 4.70)), at(face(.62, beard=0, helm=True, seed=2, merry=True), (0, -3.72, 5.95))]
    B = [shape(turn([(1.75, 0), (1.75, .5), (1.55, .7), (1.6, 2.6), (1.35, 3.6), (.95, 4.6)], 10, C('#a8788f'))), at(shape(turn([(1.72, 2.55), (1.85, 2.75), (1.72, 2.95)], 10, C('#d9824a'))), (0, 0, 0))]; B[1] = copper(B[1], 2)
    c = np.array(archline(1.7, 1.25, 5, 'flat')); mo = pane(c, '#ff7a1a', -.02, .06); mo.c = mix(np.broadcast_to(C('#ffd24a'), mo.p.shape), np.broadcast_to(C('#ff5a14'), mo.p.shape), ss(0, 1.1, mo.p[:, 2])); B += [at(fuse([mo, frame(c, .26, .22, '#c79ab0', 9)] + [block((.13, .12, .34), (x, -.10, .92 - abs(x) * .22), '#f6e6da', (.5, .8)) for x in (-.45, -.15, .15, .45)]), (0, -1.63, .72))]
    for sg in (1, -1): e = crisp(slab([(-.24, -.08), (.22, -.14), (.24, .12), (-.20, .10)], .1, .02, C('#ffc23a')), 40); e.a[:] = .05; e = e if sg > 0 else mirror(e); B += [at(e, (sg * .55, -1.55, 2.42), (0, 0, sg * 20)), at(block((.72, .3, .2), (0, 0, 0), '#8d6480'), (sg * .55, -1.62, 2.72), (0, -sg * 14, sg * 20))]
    B += [shape(ball((0, -1.72, 2.20), (.24, .24, .20), '#b98a9f', 8, 5)), at(coals(.75, 0, 4, 8, .3), (0, -1.75, .52))]; L.append(at(fuse(B), (-2.0, 1.85, .1), (0, 0, 14)))
    L += [shape(at(turn([(.98, 4.4), (.92, 8.5), (.82, 11.0), (1.05, 11.25), (1.05, 11.7), (.7, 11.7), (.7, 11.0)], 8, C(ST['stone'][1])), (-2.0, 2.0, 0))), at(copper(ring(.95, 9.3, .3, .12, 8), 4), (-2.0, 2.0, 0)), at(coals(.7, 11.2, 2, 6, .2), (-2.0, 2.0, 0))]
    be = crisp(slab([(-.12, 0), (.12, 0), (.62, .9), (.62, 1.7), (.3, 2.05), (-.3, 2.05), (-.62, 1.7), (-.62, .9)], .5, .05, C('#9a4a3c')), 40); L += [at(be, (1.7, 2.6, 1.0), (68, 0, 78)), block((1.2, .8, .85), (2.3, 2.6, .1), 'wood'), block((5.0, 1.2, .55), (.8, 1.0, .1), 'stone', (.97, .9)), block((4.6, .8, .06), (.8, 1.0, .62), '#4fc0e8', a=.55)]
    for i, x in enumerate((1.2, 2.0, 2.8, 3.4)): L += [bar((x, 3.02, 2.6), (x, 3.02, 3.9), .09, .09, 'wood'), metal(block((.46, .24, .26), (x, 3.0, 3.8), '#8f9ac0'), 'steel')]
    L += [block((3.2, .14, .16), (2.3, 3.05, 3.45), 'wood')]; return L, None
def hall():
    """the long hall: one great copper vault, piers along its sides, a laughing face over the doors"""
    look(**ANVIL); w, d, h = 17.6, 11.6, 6.6; F = -d / 2; g = rng(6); L = [footing(w, d, .9, 1.8, seed=5, size=1.8), hewn(w, d, h, taper=.965, bev=.14), quoins(w * .985, d * .985, h - .8, .8, sh=.95, size=1.1, seed=3, out=.08)]
    r, zf = vault(d * .965, w * .965, 4.6, .75, .7, 7, 2.3, seed=5, eave=.45, t=.3, n=15); L.append(at(r, (0, 0, h), (0, 0, 90)))
    for q in (90, -90): L += [at(at(gablewall(d * .965, zf, .4, 'wall', n=11), (0, -w * .482, h - .02)), (0, 0, 0), (0, 0, q)), at(at(zig(d * .72, .6, 8, .13), (0, -w * .482 - .03, h + .1)), (0, 0, 0), (0, 0, q))] + [at(at(dwin(.9, 2.0 + .5 * (i == 1), seed=i), (x, -w * .482 - .02, h + 1.0)), (0, 0, 0), (0, 0, q)) for i, x in enumerate((-1.6, 0, 1.6))]
    for x in (-7.2, -4.35, 4.35, 7.2): L += [at(buttress(1.1, .85, 5.6, seed=int(x + 9)), (x, F + .1, 0)), at(buttress(1.1, .85, 5.6, seed=int(x + 19)), (x, -F - .1, 0), (0, 0, 180))]
    L += [at(buttress(1.1, .85, 5.6, seed=33), (0, -F - .1, 0), (0, 0, 180))]
    for x in (-5.8, 5.8): L += [at(dwin(1.3, 2.9, seed=3, bars=1), (x, F + .06, 2.0)), at(dwin(1.3, 2.9, seed=3, bars=1), (x, -F - .06, 2.0), (0, 0, 180))]
    for x in (-2.2, 2.2): L.append(at(dwin(1.3, 2.9, seed=4, bars=1), (x, -F - .06, 2.0), (0, 0, 180)))
    pf = F - .55; L += [block((6.9, 1.2, 7.7), (0, F + .05, -.3), 'stone', (.93, .9)), shape(at(slab([(-3.6, 0), (3.6, 0), (3.6, .7), (2.0, 2.0), (0, 2.5), (-2.0, 2.0), (-3.6, .7)], 1.5, .1, C(ST['trim'])), (0, F + .1, 7.0)))]
    L += [at(ddoor(2.6, 3.4, '#b8453c', step=3, seed=5, lamp=False, f=.42), (0, pf - .02, 0)), block((.07, .12, 3.3), (0, pf - .20, .62), DEEP), at(face(1.02, merry=True, beard=0, long=.7, seed=8), (0, pf + .12, 6.55))]
    L += [lantern((sx * 2.2, F - .62 - .12, 3.45), 1.8, .3, FORGE) for sx in (1, -1)]
    L += [at(stack(1.2, 2.6, 4), (-5.6, 2.2, h + 3.1)), at(stack(1.2, 2.2, 5), (5.9, 2.2, h + 3.1))]; return L, None
def bridge():
    """twenty-four metres of road over a gorge on one great bow; four posts with lights"""
    look(**ANVIL); L = [block((4.9, 24.0, .5), (0, 0, -.5), 'stone')]; g = rng(8); n = 14; y = np.linspace(-12, 12, n + 1); a = lambda t: -8.6 + 7.4 * math.sqrt(max(0, 1 - (t / 9.6) ** 2)) if abs(t) < 9.6 else -9.0
    for sx in (1, -1):          # the spandrel walls: straight above, the bow beneath
        o = [(-12, -9.0), (-9.6, -9.0)] + [(9.6 * math.cos(q), -9.0 + 7.7 * math.sin(q)) for q in np.linspace(math.pi, 0, 13)[1:-1]] + [(9.6, -9.0), (12, -9.0), (12, -.4), (-12, -.4)]; P = []; F_ = []
        T = [(p, (p[0], -.4)) for p in o[:-2]]; q = np.array([[(sx * 2.2, u[0], u[1]), (sx * 2.2, v[0], v[1])] for u, v in T]); s = Skin(q.reshape(-1, 3), [f for i in range(len(T) - 1) for f in (((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1)) if sx > 0 else ((2 * i, 2 * i + 3, 2 * i + 2), (2 * i, 2 * i + 1, 2 * i + 3)))]); s.paint(C(ST['wall'])); s.n = np.tile(V(sx, 0, 0), (len(s.p), 1)); lit(s); L.append(s)
        A = np.array([(sx * 2.28, 9.6 * math.cos(q), -9.0 + 7.7 * math.sin(q)) for q in np.linspace(math.pi, 0, 15)]); st = sweep(A, .8, .5, (sx, 0, 0), col='stone', mid=0); st.p[:, 0] += sx * .0; i = np.round(np.arctan2(st.p[:, 2] + 9, st.p[:, 1]) / math.pi * 14); dye(st, C(ST['stone'][2]), (i % 2 == 0) * .8); L.append(st)
    q = np.array([[(x, 9.6 * math.cos(t), -9.0 + 7.7 * math.sin(t)) for x in (-2.2, 2.2)] for t in np.linspace(math.pi, 0, 15)]); s = Skin(q.reshape(-1, 3), [f for i in range(14) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]); s.paint(C(ST['under'])); s.n = None; v = s.normals(); s.f = s.f[:, ::-1] if v[14, 2] > 0 else s.f; s.n = None; L.append(crisp(s, 40))
    for sy in (1, -1): L += [block((4.9, 2.6, 8.7), (0, sy * 10.72, -9.0), 'stone', (.94, .98))]
    for sx in (1, -1):
        L += [block((.42, 24.0, .82), (sx * 2.15, 0, -.02), 'wall'), block((.60, 24.0, .24), (sx * 2.15, 0, .80), 'trim')]
        for yy in (-12 + .45, -4.0, 4.0, 12 - .45): L += [block((.86, .86, 1.75), (sx * 2.22, yy, -.5), 'stone', (.9, .9)), copper(block((1.0, 1.0, .3), (sx * 2.22, yy, 1.25), 'roof', (.7, .7)), 3)]
        for yy in (-4.0, 4.0): L += [at(facets(needle(1.15, .27, 6, .42, .4, seed=3), glass([(0, '#1f7ff0'), (.6, '#4fc8ff'), (1, '#d8f6ff')], 1.15, var=.08), .02, .1, .04, sub=0, inner=False), (sx * 2.22, yy, 1.5))]
        for yy in (-8.0, 0, 8.0): L.append(at(zig(5.4 if yy == 0 else 4.6, .4, 7 if yy == 0 else 6, .10), (sx * 2.38, yy, .15), (0, 0, sx * 90)))
    for i in range(9): L.append(block((4.0, 24 / 9 - .06, .05), (0, -12 + (i + .5) * 24 / 9, -.035), pick(g, ST['stone'], .03), (1, 1)))
    return L, None
def stairs():
    """five wide, three up in fifteen steps, cheeks in two blocks with balls of stone on them"""
    look(**ANVIL); L = [at(steps(4.4, 15, .2, .4, seed=3, down=1.0), (0, 3.0, 0))]
    for sx in (1, -1): L += [block((.8, 3.2, 3.0), (sx * 2.45, -1.55, -1.0), 'stone', (.94, .98)), block((.92, 3.35, .24), (sx * 2.45, -1.55, 1.96), 'trim'), block((.8, 3.1, 4.65), (sx * 2.45, 1.5, -1.0), 'stone', (.94, .98)), block((.92, 3.2, .24), (sx * 2.45, 1.5, 3.62), 'trim'), shape(ball((sx * 2.45, -2.5, 2.52), .40, C(ST['trim']), 9, 6)), at(zig(2.6, .55, 4), (sx * 2.86, 1.5, 2.6), (0, 0, sx * 90)), at(zig(2.6, .55, 4), (sx * 2.86, -1.55, 1.0), (0, 0, sx * 90)), at(writ(.5, .5, 3 + sx), (sx * 2.45, -3.16, .9))]
    return L, None
def hammers(k=1.0):
    """two hammers crossed, in gold, a little over one high, their middle at the nought, facing -y"""
    one = lambda q: at(fuse([gilt(crisp(slab([(-.25, .30), (.25, .30), (.25, .52), (-.25, .52)], .05, .01, C('gold')), 40)), gilt(crisp(slab([(-.045, -.52), (.045, -.52), (.045, .32), (-.045, .32)], .04, .01, C('gold')), 40))]), (0, 0, 0), (0, q, 0)); return at(fuse([one(42), at(one(-42), (0, -.03, 0))]), (0, 0, 0), (0, 0, 0), k)
def flame(h, r, seed=0):
    """tongues of fire that shine"""
    g = rng(seed); L = []
    for i in range(5): a = i / 5 * TAU + g.uniform(-.3, .3); q = r * (.55 if i else 0); k = h * (g.uniform(.45, .75) if i else 1.0); L.append(turn([(r * .30 * (1.4 if i == 0 else 1), 0), (r * .42 * (1.4 if i == 0 else 1), k * .25), (r * .20, k * .65), (0, k)], 5, C('white'))); s = L[-1]; t = s.p[:, 2] / k; s.c = mix(mix('#ffdf5a', '#ff8a1e', np.clip(t * 1.6, 0, 1)), np.broadcast_to(C('#f0451a'), s.p.shape), ss(.6, 1, t)); s.p[:, 0] += q * math.cos(a) + .10 * h * np.sin(t * 5 + i) * t; s.p[:, 1] += q * math.sin(a)
    s = fuse(L); s.a[:] = .06; return s
def brazier():
    look(**ANVIL); L = [shape(turn([(.72, -.4), (.72, .22), (.40, .42), (.30, .95), (.46, 1.20), (.86, 1.42), (.90, 1.62), (.76, 1.62), (.6, 1.46), (0, 1.44)], 8, C(ST['stone'][1])))]
    L += [copper(shape(turn([(.86, 1.40), (.97, 1.48), (.97, 1.64), (.86, 1.70)], 8)), 3, col='#f0a050'), coals(.70, 1.46, 3, 10, .3), at(flame(.42, .5, 2), (0, 0, 1.58))] + [at(sign(i * 3 + 1, .36, .17, .06, BLUE, .08), (.36 * math.sin(i * TAU / 4 + TAU / 8) * 1.0, -.36 * math.cos(i * TAU / 4 + TAU / 8), .50), (0, 0, i * 90 + 45)) for i in range(4)]; return L, None
def banner():
    """a mast with an arm to one side, a long blue cloth with a golden hammer"""
    look(**ANVIL); L = [shape(turn([(.34, -.6), (.34, .30), (.18, .45), (.10, .6), (.09, 5.0), (.13, 5.05), (.13, 5.2), (0, 5.4)], 8, C(ST['wood']))), bar((-.1, 0, 4.9), (1.52, 0, 4.9), .10, .10, 'wood'), gilt(shape(ball((1.54, 0, 4.9), .10, n=6, m=4)))]; r, c = drape(1.22, 3.5, 3, '#2458b8', 'gold', 'point', rod=False)
    H = hammers(); H.p += [.82, -.09, 3.25]
    c = fuse([at(c, (.82, 0, 4.86))]); return L + [H], [c]
def statue():
    """a dwarf of stone on a block, both hands on his hammer. There is a bird's nest in his helmet's crest"""
    look(**ANVIL); L = [block((4.0, 3.6, 1.7), (0, 0, -1.0), 'plinth', (.96, .96)), block((3.4, 3.0, .5), (0, 0, .7), 'stone', (.96, .96)), at(writ(2.7, .44, 7), (0, -1.76, .15))]; c = C('#c2b6d6'); o = lambda rx, ry, z, y=0: [(rx * math.cos(a), y + ry * math.sin(a), z) for a in np.arange(12) / 12 * TAU]
    B = [shape(loft(np.array([o(.92, .66, 1.9), o(1.10, .78, 2.5), o(1.14, .80, 3.1), o(1.24, .74, 3.8), o(.95, .58, 4.25)]), c, (True, True))), copper(shape(loft(np.array([o(1.16, .84, 2.55), o(1.20, .88, 2.65), o(1.18, .86, 2.95)]), c, (False, False))), 4)]
    for sg in (1, -1): B += [shape(pipe([(sg * .52, 0, 2.1), (sg * .58, -.05, 1.6), (sg * .60, -.02, 1.2)], [.42, .40, .38], 8, 4, c)), shape(at(box((.72, 1.15, .42), .12, c), (sg * .62, -.22, 1.40))), shape(ball((sg * 1.16, 0, 3.85), (.50, .50, .42), tone(c, 1.05), 9, 6)), shape(pipe([(sg * 1.22, 0, 3.7), (sg * 1.38, -.42, 3.0), (sg * .30, -1.02, 2.95)], [.32, .30, .24], 8, 6, c)), shape(ball((sg * .16, -1.10, 2.92), (.27, .24, .24), tone(c, 1.05), 8, 5))]
    B += [at(face(.66, beard=7, long=1.85, seed=5, eyes='#8fe0ff'), (0, -.12, 4.78)), shape(pipe([(0, -1.18, 1.5), (0, -1.12, 3.1)], [.12, .12], 7, 2, '#8f7f9f')), shape(at(box((1.35, .72, .74), .10, C(ST['stone'][2])), (0, -1.15, 1.56))), at(writ(.8, .3, 4), (0, -1.53, 1.42))]
    B += [crisp(at(turn([(.20, 0), (.34, .12), (.30, .18), (.10, .10), (0, .09)], 9, C('#a07048')), (.0, .0, 5.92)), 40), ball((.06, 0, 6.06), .09, '#7fd0ff', 6, 4)] ; L += B; return L, None
def lamp():
    """three metres of cut stone, an arm of copper, a lantern full of forge light"""
    look(**ANVIL); L = [block((.52, .52, .95), (0, 0, -.5), 'plinth', (.94, .94)), block((.34, .34, 2.3), (0, 0, .42), 'stone', (.80, .80)), copper(block((.44, .44, .3), (0, 0, 2.70), 'roof', (.35, .35)), 2), copper(sweep([(0, -.08, 2.50), (0, -.30, 2.86), (0, -.50, 2.94)], .09, .09, (1, 0, 0)), 3), at(writ(.2, .34, 3), (0, -.165, 1.4)), lantern((0, -.5, 2.90), 1.35, 0, FORGE)]; return L, None
def anvil():
    look(**ANVIL); o = [(-.34, .62), (-.20, .55), (-.14, .40), (-.24, .30), (.24, .30), (.14, .40), (.18, .56), (.30, .60), (.52, .80), (.30, .84), (-.34, .84)]; q = slab(o, .26, .02, C('#56608e')); L = [shape(turn([(.34, 0), (.30, .12), (.30, .34)], 9, C(ST['wood']))), gilt(hoop(.31, .03, .06, 9, 'gold', 1)), metal(crisp(q, 40), 'dark')]; L[1].p[:, 2] += .2; L[-1] = L[-1]; L += [metal(block((.22, .11, .11), (-.12, -.02, .84), '#8f9ac0'), 'steel'), bar((-.1, -.02, .89), (.02, .30, .87), .04, .04, 'wood'), block((.16, .07, .05), (.14, .0, .84), '#ff7a1a', a=.06)]; return L, None
def great_bell():
    """a bell of bronze as high as a man between two piers under a copper beam; the hammer that strikes it is a ram's head"""
    look(**ANVIL); L = []
    for sg in (1, -1): L += [block((1.15, 1.5, 1.5), (sg * 1.95, 0, -1.0), 'plinth', (.94, .94)), block((.85, 1.05, 4.6), (sg * 1.95, 0, .5), 'stone', (.86, .86)), at(writ(.5, .5, 5 + sg), (sg * 1.95, -.53, 1.5)), at(zig(.6, .5, 2, .08), (sg * 1.95, -.50, 2.6)), block((1.05, 1.2, .25), (sg * 1.95, 0, 5.0), 'trim')]
    q = np.array([(-2.6, 0), (2.6, 0), (2.45, .35), (1.2, .72), (0, .86), (-1.2, .72), (-2.45, .35)]); L += [copper(shape(at(slab(q, 1.35, .06, C('#d9824a')), (0, 0, 5.22))), 3, .4, 5.2, 5.6), block((3.4, .5, .4), (0, 0, 4.7), 'wood')]
    b = [(1.18, 0), (1.24, .10), (1.04, .42), (.84, 1.0), (.74, 1.62), (.52, 1.95), (0, 2.04)]; B = [metal(shape(turn(b, 16)), 'gold'), metal(shape(turn([(1.10, .06), (.9, .5), (.6, 1.6), (0, 1.8)], 12)), 'gold'), metal(shape(at(ball((0, 0, 0), .2, n=7, m=5), (0, 0, .02))), 'steel'), gilt(at(hoop(.22, .09, .1, 10, 'gold', 1), (0, 0, 2.2), (90, 0, 0)))]; B[1].f = B[1].f[:, ::-1]; B[1].n = -B[1].n; B += [at(sign(i * 3, .42, .16, .05, BLUE, .08), (math.sin(i * TAU / 8) * .90, -math.cos(i * TAU / 8) * .90, .72), (-14, 0, i * 45)) for i in range(8)]
    L.append(at(fuse(B), (0, 0, 2.35))); L += [bar((0, 1.25, 3.0), (0, 2.2, 3.05), .22, .22, 'wood'), shape(ball((0, 1.22, 3.0), .24, '#d8cee6', 8, 5))][:0]; return L, None
ALL = {k: v for k, v in list(globals().items()) if k in 'hold_gate hold_wall hold_tower dwarf_house_a dwarf_house_b great_forge hall bridge stairs brazier banner statue lamp anvil great_bell'.split()}
def make(n): s, c = ALL[n](); done('town/anvilrest/' + n, s, c)
if __name__ == '__main__': [make(n) for n in ALL]
