"""town/evernight: what stands about the castle: abbey, observatory, throne, bridge, arch, lamp, fence, brazier, banner, window wall, floating ruins.   python tools/zite/bl.py tools/zite/make/build_e/grounds.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night import *
from castle import phases, ledge, portal
import evernight as EV
T = 'town/evernight/'; MAKE = {}
FLAME = (('#7a3cff', '#c89aff'), ('#c04aff', '#f2c8ff'))
def fire_(h, r, seed=0, cols=FLAME, n=5, a=.10):
    """a flame of the night: tongues of violet round a pale heart, standing at the nought"""
    g = rng(seed); L = [shard(h * .62, r * .42, 5, '#f0d8ff', '#ffffff', .03, seed, .05, .62, .5)]
    for i in range(n): t = i / n * TAU + g.uniform(-.2, .2); w = V(math.cos(t), math.sin(t), 0); k = g.uniform(.62, 1.0) if i else 1.08; q = pipe([w * r * .25, w * r * .72 + V(0, 0, h * .26 * k), w * r * .42 + V(0, 0, h * .62 * k), w * r * .12 + V(-w[1] * r * .2, w[0] * r * .2, h * k)], [r * .26, r * .44, r * .26, .01], 4, 4, cols[i % 2][0], ends=('tip', 'tip')); q.c = mix(np.broadcast_to(C(cols[i % 2][1]), q.p.shape), np.broadcast_to(C(cols[i % 2][0]), q.p.shape), ss(0, h * .7, q.p[:, 2])); L.append(shine(q, a))
    return fuse(L)
def slabbed_(o, thick, z0, z1, seed=0, detail=0): s = crisp(slab(o, thick, .06, C(BLUE), 0, True, detail), 35); return moonlit(s, z0, z1, seed=seed)
def ragged(x0, x1, z, seed, step=.9, drop=.9):
    """the upper edge of a wall that has broken: its courses in steps, from x1 to x0"""
    g = rng(seed); P = []; x = x1; h = z + g.uniform(-.3, .3)
    while x > x0 + .05: w = min(step * g.uniform(.7, 1.3), x - x0); w = x - x0 if x - x0 - w < .35 else w; P += [(x, h), (x - w, h)]; x -= w; h = z + g.uniform(-drop, drop * .6)
    return P
def pillar(h, r=.42, broken=True, seed=0, n=10, ring=True):
    """a pillar with a pale foot, a lit seam, and a cup of light where it broke or a head where it did not"""
    P = [(r * 1.7, -.3), (r * 1.7, .28), (r * 1.25, .42), (r, .62), (r * .88, h - .5)]; L = [crisp(moonlit(turn(P + ([(r * .88, h)] if broken else [(r * 1.15, h - .3), (r * 1.6, h - .08), (r * 1.6, h)]), n, C(BLUE)), 0, h, lo='#8f86ea', seed=seed), 38)]
    if broken: s = L[0]; up = s.p[:, 2] > h - .05; a = np.arctan2(s.p[:, 1], s.p[:, 0]); s.p[:, 2] += up * (.35 * np.sin(a + seed) + .15 * np.sin(a * 3))
    if ring: L.append(shine(collar(r * .90, h * .62, .10, .02, n, CYAN if seed % 2 else ROSE), .25)); L.append(gold(collar(r * .92, h * .62 + .22, .14, .07, n, GOLD)))
    return fuse(L)
def roses(P, n, size=.34, spread=.24, seed=0, share=.34, N=(0, -1, 0)): return two(vine(P, n, size, spread, seed, share=share, bloom=(ROSE, '#ff9ac8', '#ffe6f2'), N=N))
def dots(P, N, r, col, a=.08): return stars(P, N, r, col, a, 1, 4, .38, .02)
def floorstars(P, links, r=.30, w=.07, z=.02, col='#ffe9a8', a=.12):
    """a picture of stars laid in a floor: points (x, y), lines between them"""
    P = np.asarray(P, float); L = [stars(np.concatenate([P, np.full((len(P), 1), z)], 1), [(0, 0, 1)] * len(P), r, (col, '#ffffff', '#a8f4ff'), a, 3, 5, .45, .01)]
    for i, j in links: a_, b_ = P[i], P[j]; d = unit(b_ - a_); n = V(-d[1], d[0]) * w / 2; p0, p1 = a_ + d * r * 1.1, b_ - d * r * 1.1; q = np.array([p0 - n, p1 - n, p1 + n, p0 + n]); s = Skin(np.concatenate([q, np.full((4, 1), z)], 1), [(0, 1, 2), (0, 2, 3)]); s.n = np.tile(V(0, 0, 1.0), (4, 1)); s.paint(C('#8fdcff')); L.append(shine(s, .30))
    return fuse(L)
def flags_(ring_, z, cols, seed=0, gap=.05):
    """a floor of cut stones: polygons [(x, y) ..], each drawn in by its joint"""
    g = rng(seed); P, F, K = [], [], []
    for q in ring_:
        q = np.asarray(q, float); m = q.mean(0); d = q - m; l = np.linalg.norm(d, axis=1)[:, None]; q = m + d * (1 - gap * 1.4 / np.maximum(l, .1)); k = len(P); c = pick(g, cols, .06); P += [(x, y, z) for x, y in q]; K += [c] * len(q); F += [(k, k + i, k + i + 1) for i in range(1, len(q) - 1)]
    s = Skin(np.array(P), F); X = s.p[s.f]; m = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 2] < 0; s.f = np.where(m[:, None], s.f[:, ::-1], s.f); s.c = np.array(K); s.n = np.tile(V(0, 0, 1.0), (len(P), 1)); return shine(s, .84)
def wedges(r0, r1, n, a0=0, sub=2): return [[(math.cos(t) * r0, math.sin(t) * r0) for t in np.linspace(i / n, (i + 1) / n, sub) * TAU + a0] + [(math.cos(t) * r1, math.sin(t) * r1) for t in np.linspace((i + 1) / n, i / n, sub) * TAU + a0] for i in range(n)]
# ---------------------------------------------------------------- the small things
def lamp():
    """a staff that bends over into a moon; in the moon hangs a flame"""
    A = np.radians(np.linspace(-62, 238, 13)); c = V(0, -.30, 3.12); r = .52; hook = [c + V(0, -math.cos(a) * r, math.sin(a) * r) for a in A]; q = [V(0, .10, -.5), V(0, .10, .9), V(0, .13, 2.0), V(0, .20, 2.62)]; L = [crisp(turn([(.24, -.5), (.24, .16), (.13, .30), (.085, .52)], 6, C(FOOT[1])), 40)]; L[0].p[:, 1] += .10; L[0].a[:] = .8
    s = pipe(q + hook[::-1][1:10], [.075, .065, .06, .07, .085, .095, .10, .095, .08, .06, .04, .02, .012], 5, 15, '#7a68e0', ends=(None, 'tip')); dye(s, PALE, ss(.5, 3.6, s.p[:, 2]) * .7); s.a[:] = .72; L += [s, gold(collar(.10, 1.5, .14, .05, 6, GOLD, (0, .115)))]
    p = V(0, -.44, 3.10); L += [at(fire_(.50, .20, 3, n=4), p - V(0, 0, .14)), at(gold(turn([(0, -.18), (.13, -.12), (.17, 0), (.14, .02)], 6, GOLD)), p - V(0, 0, .06)), gold(pipe([p + V(0, 0, .50), p + V(0, .02, .36)], .012, 3, 1, GOLD, ends=(None, None)))]
    L.append(at(star(.13), (0, .20, 2.64), (0, 0, 90))); return T + 'lamp', L
MAKE['lamp'] = lamp
def fence():
    """four metres, half a post at either end so that lengths join; spears with stars for heads, a moon asleep in the middle"""
    L = []; iron = '#6a5cd4'
    for sx in (-1, 1): L += [shine(block((.13, .24, 1.85), (sx * 1.935, 0, 0), '#8a80ec'), .76), shine(block((.17, .34, .5), (sx * 1.915, 0, -.2), FOOT[1], (1, .8)), .80), shine(block((.17, .34, .12), (sx * 1.915, 0, 1.85), 'trim'), .76)]
    f = lambda x: 1.52 + .22 * math.cos(x * math.pi / 1.85)
    for z in (0, 1): P = [(x, 0, .34 if z == 0 else f(x) - .22) for x in np.linspace(-1.9, 1.9, 2 if z == 0 else 7)]; L.append(shine(sweep(P, .06, .07, (0, 0, 1), iron), .74))
    for x in (-1.5, -1.12, -.74, .74, 1.12, 1.5): L += [shine(bar((x, 0, .1), (x, 0, f(x)), .05, .05, iron), .74), at(star(.13, .3, GOLD, .14), (x, 0, f(x) + .10))]
    m = sleepy(.46, 80, .12, '#ffe9a8'); L += [at(m, (0, 0, .92)), shine(bar((0, 0, .1), (0, 0, .50), .05, .05, iron), .74), shine(bar((-.36, 0, .36), (-.36, 0, .72), .05, .05, iron), .74), shine(bar((.36, 0, .36), (.36, 0, .74), .05, .05, iron), .74)]
    return T + 'fence', L
MAKE['fence'] = fence
def brazier():
    """a cup of night-blue stone like an opened flower, violet fire in it"""
    L = [crisp(turn([(.62, -.4), (.62, .14), (.40, .26), (.20, .44), (.17, .72), (.30, .86)], 8, C('#7a68e0')), 38), gold(collar(.18, .58, .12, .06, 8, GOLD))]; dye(L[0], FOOT[1], ss(.3, .1, L[0].p[:, 2])); L[0].a[:] = .78
    for i in range(6): a = i * 60.0; d = pol(a); x = pol(a + 90); o = [d * .20 + V(0, 0, .80) - x * .16, d * .20 + V(0, 0, .80) + x * .16, d * .74 + V(0, 0, 1.16) + x * .36, d * .92 + V(0, 0, 1.66), d * .74 + V(0, 0, 1.16) - x * .36]; q = Skin(np.array(o), [(0, 1, 2), (0, 2, 4), (4, 2, 3)]); q.c = np.array([C('#5a48c8'), C('#5a48c8'), C('#8a7cf0'), C(GOLD), C('#8a7cf0')]); q.normals(); q.f = q.f if (q.n[2] @ (d - V(0, 0, .8))) > 0 else q.f[:, ::-1]; q.normals(); q.a[:] = [.8, .8, .74, .4, .74]; b = twin.twin(q, .012); L.append(b)
    L += [shine(at(ball((0, 0, 0), (.62, .62, .12), '#8a3cff', 8, 3), (0, 0, 1.08)), .25), at(fire_(1.15, .46, 5, n=6), (0, 0, 1.06))]; return T + 'brazier', L
MAKE['brazier'] = brazier
def banner_():
    """a tall pole with a star on it; from its arm hangs a strip of night sky with a gold hem, our spiral on it"""
    pole = pipe([(0, 0, -.6), (0, 0, 7.0)], [.085, .055], 6, 1, '#8a7cf0', ends=(None, 'flat')); pole.a[:] = .74; L = [pole, gold(turn([(.17, -.6), (.17, .22), (.09, .34)], 6, GOLD)), gold(ball((0, 0, 7.02), .12, GOLD, 6, 4)), at(star(.34, .3, '#ffe08a', .10), (0, 0, 7.42)), gold(bar((-.22, 0, 6.55), (2.04, 0, 6.62), .07, .07)), gold(ball((2.04, 0, 6.62), .10, GOLD, 5, 3))]
    w, h = 1.72, 5.1; r, c = flagcloth(w, h, 3, 2, '#3a2cc0', '#ffc24a'); up = c.p[:, 2]; m = len(c.p); sky = ss(-h * .1, -h, up); base = np.linalg.norm(c.c - C('#3a2cc0'), axis=1) < .25; c.c = np.where(base[:, None], mix(np.broadcast_to(C('#3a34d8'), c.p.shape), np.broadcast_to(C('#d03a9c'), c.p.shape), sky), c.c); g = rng(4); P = [(g.uniform(-.62, .62), -.16, -h * g.uniform(.05, .92)) for _ in range(11)]; P = [p for p in P if not (abs(p[0]) < .55 and -h * .42 - .7 < p[2] < -h * .42 + .5)]; e = stars(P, [(0, -1, 0)] * len(P), .10, '#ffffff', .06, 2, 4, .38, .0); e.w = np.clip(-e.p[:, 2] / h, 0, 1); e.k[:] = c.k[0]
    return T + 'banner', L, [at(fuse([c, two(e)]), (1.06, 0, 6.52))]
MAKE['banner'] = banner_
# ---------------------------------------------------------------- the throne
def dais():
    """three round steps with light in their joints; on the top the sky is laid in stone: a sun of dark and pale flags, the constellations we know from the shore, in lights"""
    L = []
    for k, (r, z) in enumerate(((12, .3), (11, .6), (10, .9))):
        s = crisp(turn([(r - .10, -.8 if k == 0 else z - .36), (r - .10, z - .12), (r, z - .10), (r, z), (r - 1.5, z)], 44, C(('#7a6ae0', '#8274e8', '#8a7ef0')[k])), 30); s.a[:] = .80; L.append(s); L.append(shine(collar(r - .07, z - .20, .10, .0, 44, SEAM), .30)); L.append(shine(hoop(r - .10, .22, .04, 44, PALE, 1, z + .005), .72))
    z = .905; L += [flags_(wedges(6.9, 9.8, 24, 0, 3), z, ('#6a5cd8', '#5a50c8', '#7a62d4')), flags_(wedges(4.9, 6.8, 16, .1, 3), z, ('#4a44b8', '#5850c4')), flags_(wedges(.0001, 4.8, 12, 0, 3), z, ('#38349c', '#433cac'))]
    base = turn([(9.95, z - .06), (0, z - .02)], 44, C(SEAM)); L.append(shine(base, .45))
    for i in range(12): a = i * 30; o = pol(a, 0, 1); L.append(floorstars([(o * 7.35)[:2], (o * (9.3 if i % 3 == 0 else 8.6))[:2]], [(0, 1)], .34 if i % 3 == 0 else .22, .08, z + .02))
    P = [(-3.4, -1.4), (-2.3, .3), (-.9, 1.0), (.5, .4), (1.7, 1.3), (3.1, .7), (2.6, -1.2), (.9, -1.6), (-.4, 3.3), (1.2, 3.5), (-1.2, -3.2), (-2.7, 2.6)]; L.append(floorstars(P, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 3), (2, 8), (8, 9), (0, 10), (1, 11)], .34, .08, z + .025))
    return T + 'throne_dais', L
MAKE['throne_dais'] = dais
def throne():
    """a full moon stands behind the seat with her eyes shut; about her a crown of crystal in three colours; two small dragons asleep are its arms"""
    L = [box((5.0, 4.0, .55), .10, C(FOOT[0]), at_=(0, 0, .125)), box((4.2, 3.4, .42), .10, C('#8a78e8'), at_=(0, .1, .60))]; [shine(q, .80) for q in L]; L.append(shine(block((5.04, 4.04, .07), (0, 0, .36), SEAM), .30))
    s = box((2.5, 2.1, 1.15), .12, C('#5a48c8'), at_=(0, .25, 1.36)); L += [shine(s, .78), shine(box((2.2, 1.9, .26), .12, C('#d23a8c'), (2, 2, 1), at_=(0, .12, 2.02), belly=.05), .66), gold(block((2.6, .12, .16), (0, -.84, 1.72)))]
    o = [(-1.35, 0), (1.35, 0), (1.55, 1.9), (1.35, 3.6), (.75, 4.6), (0, 5.2), (-.75, 4.6), (-1.35, 3.6), (-1.55, 1.9)]; b = crisp(slab(o, .42, .08, C('#5040b8')), 35); b.a[:] = .78; L.append(at(b, (0, 1.15, 1.9), (-5, 0, 0))); L.append(at(gold(frame([(x * .97, z * .97) for x, z in o[1:] + o[:1]][::-1], .16, .14, GOLD)), (0, .90, 1.95), (-5, 0, 0)))
    b = slab([(x * .74, .35 + z * .74) for x, z in o], .16, .05, C('#d23a8c'), .10, True, 1); b = crisp(b, 50); L.append(at(shine(b, .66), (0, .92, 1.95), (-5, 0, 0)))
    for i, (x, z) in enumerate(((0, 1.2), (-.45, 1.9), (.45, 1.9), (0, 2.6), (-.4, 3.3), (.4, 3.3))): L.append(at(gold(ball((0, 0, 0), .09, GOLD, 6, 3)), (x, .72 + z * .087, 2.1 + z)))
    # the moon, and her crown
    m = ball((0, 0, 0), (1.62, .28, 1.62), '#fff0c0', 26, 8); q = noise(m.p[:, 0] * 1.4, 3, m.p[:, 2] * 1.4); dye(m, '#ffc878', ss(.5, .75, q) * .55); L.append(at(shine(m, .16), (0, 1.40, 7.05))); L.append(at(gold(hoop(1.80, .22, .34, 30, GOLD, 1)), (0, 1.40, 7.05), (90, 0, 0)))
    for sx in (-1, 1): L += [at(strip([(sx * .60 + math.cos(t) * .27, .10 - math.sin(t) * .17) for t in np.linspace(.1, math.pi - .1, 7)], .085, -.05, '#7a3f9c', .9), (0, 1.08, 7.05)), at(strip([(sx * (.60 + dx), -.07 + abs(dx) * .22), (sx * (.60 + dx * 1.35), -.20 + abs(dx) * .20)], .055, -.05, '#7a3f9c', .9), (0, 1.08, 7.05)) ] if 0 else [at(strip([(sx * .60 + math.cos(t) * .27, .10 - math.sin(t) * .17) for t in np.linspace(.1, math.pi - .1, 7)], .085, -.05, '#7a3f9c', .9), (0, 1.08, 7.05)), at(disc(.17, '#ff9ab0', .4, 9), (sx * .92, 1.13, 6.72))]
    L.append(at(strip([(math.cos(t) * .30, -.40 - math.sin(t) * .15) for t in np.linspace(.25, math.pi - .25, 6)], .075, -.05, '#7a3f9c', .9), (0, 1.06, 7.05)))
    for i, a in enumerate(range(-112, 113, 16)): k = 1 - abs(a) / 150; c = CRYS[(0, 2, 1)[i % 3]]; h = 1.5 + 2.1 * k + .5 * (i % 2); d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); L.append(at(shard(h, .36 + .10 * k, 6, c[0], c[1], .34, i, .3, .40, .55), V(0, 1.55, 6.55) + d * 1.95, aim(d + V(0, .06, 0))))
    # the arms
    for sx in (-1, 1):
        L.append(shine(box((.62, 1.9, 1.35), .10, C('#6a58d8'), at_=(sx * 1.55, .2, 1.46)), .78)); P = [(sx * 1.62, 1.1, 2.12), (sx * 1.75, .9, 2.28), (sx * 1.35, .55, 2.40), (sx * 1.72, .15, 2.44), (sx * 1.50, -.28, 2.40), (sx * 1.56, -.56, 2.34)]
        L.append(sleeper(P, [.03, .10, .19, .23, .19, .14], 4 + sx, seg=16, sides=6, k=.50, plates=8, head_yaw=sx * 14, col=('#2fbccc' if sx < 0 else '#c060d8'), light=('#a4f8ee' if sx < 0 else '#ffc8f4')))
    return T + 'throne', L
MAKE['throne'] = throne
# ---------------------------------------------------------------- ways
def bridge():
    """twenty-four metres of loose stones that hold each other in the air, light in every joint; crystals hang beneath; the rail is a row of small arches, a lit star over each pier"""
    L = []; g = rng(3); n = 12; d = 24 / n
    for i in range(n):
        y = -12 + d * (i + .5); w = 6.0; hh = g.uniform(.75, 1.25); s = box((w, d - .10, hh), .10, C(pick(g, ('#7a6ee4', '#8a74e0', '#6e74ea'))), (3, 1, 1)); s.p[:, 2] -= hh / 2; low = s.p[:, 2] < -hh * .5; s.p[low, 0] *= .84; s = crisp(s, 35); dye(s, '#5a48b8', ss(-.1, -1, s.p[:, 2]) * .7); dye(s, '#a8a2ff', ss(.7, .95, s.n[:, 2]) * .55); s.a[:] = .82; s.p[:, 1] += y; L.append(s)
    L.append(shine(block((5.5, 23.9, .30), (0, 0, -.42), SEAM), .34)); L.append(flags_([[(x0 + .02, y0), (x1, y0), (x1, y1), (x0 + .02, y1)] for i in range(n) for y0, y1 in [(-12 + d * i + .1, -12 + d * (i + 1) - .1)] for x0, x1 in ([(-2.4, -.9), (-.9, 1.1), (1.1, 2.4)] if i % 2 else [(-2.4, -1.1), (-1.1, .8), (.8, 2.4)])], .012, ('#a7a0f8', '#948cf0', '#b4a4f4', '#9a9cf8'), 5, .07))
    for i in range(9): x, y = g.uniform(-1.9, 1.9), -11 + i * 2.75; h = g.uniform(1.6, 3.4) * (1 - .3 * abs(y) / 12); s = at(slabstone(g.uniform(1.8, 2.8), g.uniform(1.6, 2.4), h, i, True, '#7468dc'), (x, y, -1.05 - g.uniform(0, .5)), (g.uniform(-8, 8), g.uniform(-8, 8), g.uniform(0, 360))); L.append(s)
    for i, (x, y, k) in enumerate(((-1.6, -7.4, 1.0), (1.4, -2.0, 1.25), (-1.0, 3.6, 1.1), (1.7, 8.4, .9))): L.append(cluster((x, y, -1.6), (x * .12, .1, -1), .85 * k, 60 + i, 4, i % 3, rubble=0))
    for sx in (-1, 1):
        X = sx * 2.80
        for i in range(6): y = -12 + 4.8 * i; y0 = min(max(y, -11.78), 11.78); L += [shine(block((.44, .44, 1.30), (X, y0, 0), '#8f86f0'), .76), shine(block((.60, .60, .14), (X, y0, 1.30), 'trim'), .74), gold(ball((X, y0, 1.52), .13, GOLD, 6, 4)), at(star(.30, .3, '#fff0b8', .08), (X, y0, 2.02), (0, 0, 90)) if i in (0, 5) else at(shard(.72, .17, 5, AMBER, '#fff0c0', .12, i, .05), (X, y0, 1.56))]
        for i in range(5):
            y0 = -12 + 4.8 * i + (.44 if i == 0 else .22); y1 = -12 + 4.8 * (i + 1) - (.44 if i == 4 else .22); L += [shine(block((.30, y1 - y0, .14), (X, (y0 + y1) / 2, 1.00), 'trim'), .74), shine(block((.34, y1 - y0, .16), (X, (y0 + y1) / 2, 0), '#8f86f0'), .76)]; m = 4; w = (y1 - y0) / m
            for j in range(m): o = archline(w - .16, .78, 3, 'point'); q = [(-w / 2, 0)] + [tuple(p) for p in o] + [(w / 2, 0), (w / 2, .86), (-w / 2, .86)]; s = slab(q[::-1], .14, .02, C('#a098f6')); L.append(at(shine(crisp(s, 35), .76), (X, y0 + w * (j + .5), .15), (0, 0, 90)))
    return T + 'bridge', L
MAKE['bridge'] = bridge
def arch_():
    """five metres wide between two slender pillars; where it broke, the stones go on rising toward the stars; a lamp in the shape of a star hangs in the opening, roses climb one side"""
    L = []; g = rng(8); W, H = 5.0, 8.2; z1 = H - 2.5 * 1.45
    for sx in (-1, 1): L += [at(fuse([crisp(moonlit(turn([(.78, -1.5), (.78, .1), (.60, .30), (.50, 1.0), (.46, z1 - .7), (.70, z1 - .2), (.74, z1)], 10, C(BLUE)), 0, 8, lo='#8f86ea', seed=sx + 3), 38), foot_round(.72, .55, 5 + sx, l=.75, down=.4), collar(.50, 1.2, .22, .10, 10), gold(collar(.47, z1 - .9, .16, .08, 10, GOLD))]), (sx * 3.25, 0, 0))]
    c = np.array([-W / 2, z1]); n = 8; R0 = 2.5 * 1.55; P = archline(W + .75, H + .45 - z1 + .0, 9, 'point')[1:-1] + [0, z1]; m = len(P)
    T_ = np.linspace(0, 1, 2 * n + 1); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); l /= l[-1]; at_l = lambda t: np.array([np.interp(t, l, P[:, 0]), np.interp(t, l, P[:, 1])])
    for i in range(2 * n):
        t0, t1 = T_[i], T_[i + 1]; a, b = at_l(t0), at_l(t1); d = unit(b - a); mid = (a + b) / 2; r = -math.degrees(math.atan2(d[1], d[0])); up = V(-d[1], 0, d[0]); out_ = 0
        if i in (11, 12, 13): continue
        w = np.linalg.norm(b - a); s = block((w * 1.02, 1.30 + .14 * (i % 2), .92), (0, 0, 0), pick(g, ('#7d78ea', '#9080ea', '#6f7cee', '#a49af6')), (1.10, 1), sit=False, wob=.03, seed=i, a=.80); L.append(at(s, (mid[0], 0, mid[1]), (0, r, 0)))
    for i, (x, z, k, r) in enumerate(((1.35, 8.55, 1.0, 38), (2.15, 9.3, .92, 58), (2.75, 7.35, .85, 40), (3.1, 10.35, .74, 80), (2.3, 11.0, .60, 20), (3.7, 11.7, .50, 60), (3.1, 12.5, .38, 10), (4.1, 13.0, .28, 45))): L.append(at(block((.95 * k, 1.2 * k, .92 * k), (0, 0, 0), pick(g, ('#8f88f2', '#a49af6', '#b8b0ff')), (1.1, 1), sit=False, wob=.05 * k, seed=i + 20, a=.78), (x, g.uniform(-.1, .1), z), (g.uniform(-12, 12), r, g.uniform(-14, 14))))
    L += [at(star(.52, .34, '#ffe08a', .08), (0, 0, 5.9)), gold(pipe([(0, 0, 6.35), (0, 0, 8.0)], .03, 4, 1, GOLD, ends=(None, None)))]; L += [at(star(.20, .3, '#ffffff', .06), (dx, 0, z)) for dx, z in ((-.62, 5.2), (.66, 5.4), (.1, 4.8))] + [gold(pipe([(dx, 0, z + .18), (dx * .6, 0, 7.9)], .015, 3, 1, GOLD, ends=(None, None))) for dx, z in ((-.62, 5.2), (.66, 5.4))]
    L.append(roses([(-3.3, -.75, .1), (-3.6, -.62, 1.8), (-3.0, -.58, 3.4), (-3.4, -.80, 5.0), (-2.6, -.78, 6.6), (-1.2, -.78, 8.2)], 70, .34, .20, 9, .40)); L.append(cluster((3.7, -.4, .4), (.5, -.5, 1), .42, 71, 4, 0, rubble=3))
    return T + 'arch', L
MAKE['arch'] = arch_
def window_wall():
    """a piece of a great hall that forgot to fall: a window as high as a house, in it three lights and a rose, the queen of the night over the hills. Its upper stones float off. From both sides alike"""
    L = []; g = rng(12); W = 10; D = 1.15; w, h, z0 = 5.6, 10.0, 1.9; o = archline(w, h, 9, 'point') + [0, z0]; top = [(5, 11.4), (4.2, 11.4), (4.2, 12.6), (3.4, 12.6), (3.4, 13.5), (1.7, 13.5), (1.7, 13.0), (-.4, 13.0), (-.4, 14.0), (-2.6, 14.0), (-2.6, 13.2), (-3.9, 13.2), (-3.9, 12.2), (-5, 12.2)]
    for sg in (-1, 1): q = [(0, -1.5), (sg * 5, -1.5)] + [p for p in (top if sg > 0 else top[::-1]) if p[0] * sg >= -.41] ; q = q + [(0, 13.0)] + [tuple(p) for p in (o[len(o) // 2:] if sg > 0 else o[:len(o) // 2 + 1][::-1])] + [(0, z0)]; q = [p for i, p in enumerate(q) if i == 0 or np.linalg.norm(np.subtract(p, q[i - 1])) > .01]; q = [(max(p[0] * sg, 0) * sg, p[1]) for p in q]; L.append(slabbed_(q, D, 0, 14, 3))
    for q in (0, 180):
        S = [at(frame(archline(w, h, 9, 'point'), .42, .34, 'trim'), (0, -D / 2, z0)), foot_line((-5, -D / 2 - .16), (5, -D / 2 - .16), .95, 4 + q, 1.7)]; y = -D / 2 + .30
        for i, x in enumerate((-1.82, 0, 1.82)): a = archline(1.56, 5.4 if i != 1 else 6.0, 5, 'point') + [x, z0 + .15]; k = pane(a - [x, 0], ('cyan', 'pink', 'cyan')[i], 0, .34); k.p[:, 0] += x; k.p[:, 1] += y; S.append(k); S.append(at(shine(strip(a, .16, 0, PALE), .74), (0, y - .10, 0))); S += [at(shine(quad_([x - .78, z0 + z], [x + .78, z0 + z], .09, 0, tone(C(PLUM), .8)), 1), (0, y - .06, 0)) for z in (1.6, 3.1)]
        back = pane(archline(w, h, 9, 'point'), '#3a2fc0', 0, .55); S.append(at(back, (0, y + .04, z0))); S.append(at(rosewin(1.42, 8, ((ROSE, '#ffc0e0'), ('#ffb43c', '#fff0b0')), seed=3, d=.20, plain=True), (0, y - .02, z0 + 7.35))); S += [at(disc(.30, c_, .30, 8), (x, y - .05, z0 + zz)) for x, zz, c_ in ((-1.75, 6.5, '#ffb43c'), (1.75, 6.5, '#ffb43c'), (0, 9.15, CYAN))]
        P = np.array([(-.52, 2.0), (-.40, .9), (-.62, .15), (.62, .15), (.40, .9), (.52, 2.0), (.25, 2.75), (-.25, 2.75)]) + [0, z0 + .2]; S.append(at(sleepy(.62, 60, .08, '#fff4c8', thick=.10), (0, y - .10, z0 + 4.35))); S.append(at(stars([(-1.8, 0, z0 + 4.2), (1.85, 0, z0 + 3.9), (-1.6, 0, z0 + 2.4), (1.6, 0, z0 + 2.3), (-2.05, 0, z0 + .9), (.25, 0, z0 + 2.4), (-.25, 0, z0 + 1.1), (2.05, 0, z0 + .8)], [(0, -1, 0)] * 8, (.24, .20, .15, .17, .2, .16, .2, .15), '#ffffff', .05, 3, 4, .36, .05), (0, y - .02, 0)))
        for sx in (-1, 1): S += [shine(block((1.0, .55, 9.6), (sx * 4.45, -D / 2 - .12, 0), '#8a84ee', (.8, .6)), .78), at(shard(.9, .22, 5, AMBER, '#fff0c0', .14, 3, .1), (sx * 4.45, -D / 2 - .22, 9.55)), gold(block((.92, .60, .16), (sx * 4.45, -D / 2 - .12, 7.6), GOLD))]
        S.append(stone(12, on_flat(-4.9, 4.9, 1.5, 12.4, -D / 2 + .04, no=[(0, 1.4, 3.4, 11.2), (-4.45, 0, .55, 10), (4.45, 0, .55, 10)]), 90 + q, (.85, .46))); L.append(at(fuse(S), (0, 0, 0), (0, 0, q)))
    for i, (x, z, k) in enumerate(((3.9, 13.4, .9), (2.6, 14.5, 1.0), (4.6, 14.6, .6), (.9, 14.3, .7), (1.6, 15.5, .5), (-1.4, 15.0, .55))): L.append(at(block((1.2 * k, 1.0 * k, .8 * k), (0, 0, 0), pick(g, ('#8f88f2', '#a49af6', '#b8b0ff')), sit=False, wob=.06, seed=i, a=.78), (x, g.uniform(-.2, .2), z), g.uniform(-24, 24, 3)))
    L.append(roses([(-4.9, -1.0, .1), (-4.6, -1.05, 2.0), (-5.0, -.95, 4.2), (-4.0, -.95, 6.0), (-3.6, -.85, 8.4)], 56, .36, .22, 13, .4)); L.append(cluster((4.6, -.6, .5), (.5, -.7, 1), .62, 81, 5, 0, rubble=4))
    return T + 'window_wall', L
MAKE['window_wall'] = window_wall
if __name__ == '__main__': go(MAKE)
