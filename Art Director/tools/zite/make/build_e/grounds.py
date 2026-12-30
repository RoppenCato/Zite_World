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
def plate(o, thick):
    """a flat shape of stone with sharp edges, half the faces of zw's slab"""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    o = np.asarray(o, float); area = (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum(); o = o if area > 0 else o[::-1]; n = len(o); h = thick / 2; P = lambda y: np.stack([o[:, 0], np.full(n, y), o[:, 1]], 1); T = np.array([t if np.cross(o[t[1]] - o[t[0]], o[t[2]] - o[t[0]]) > 0 else t[::-1] for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in o]])]); k = np.arange(n); k2 = (k + 1) % n; s = Skin(np.concatenate([P(-h), P(h)]), np.concatenate([T, T[:, ::-1] + n, np.stack([k, k + n, k2 + n], 1), np.stack([k, k2 + n, k2], 1)])); s.paint(C(BLUE)); return crisp(s, 35)
def slabbed_(o, thick, z0, z1, seed=0): s = moonlit(plate(o, thick), z0, z1, seed=seed); dye(s, PALE, ss(.6, .95, s.n[:, 2]) * .45); return s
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
    b = fuse([at(sign(2, w * .62, .13, .03, '#ffd66a', .22), (0, .09 * w + .03, -h * .42 - w * .31), (0, 0, 180)), at(copy(e), (0, 0, 0), (0, 0, 180))]); b.w = np.clip(-b.p[:, 2] / h, 0, 1); b.k[:] = c.k[0]      # the court sees its back
    return T + 'banner', L, [at(fuse([c, e, b]), (1.06, 0, 6.52))]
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
    L = [box((5.0, 4.0, 1.2), .10, C(FOOT[0]), at_=(0, 0, -.20)), box((4.2, 3.4, .42), .10, C('#8a78e8'), at_=(0, .1, .60))]; [shine(q, .80) for q in L]; L.append(shine(block((5.04, 4.04, .07), (0, 0, .36), SEAM), .30))
    s = box((2.5, 2.1, 1.15), .12, C('#5a48c8'), at_=(0, .25, 1.36)); L += [shine(s, .78), shine(box((2.2, 1.9, .26), .12, C('#d23a8c'), (2, 2, 1), at_=(0, .12, 2.02), belly=.05), .66), gold(block((2.6, .12, .16), (0, -.84, 1.72)))]
    o = [(-1.35, 0), (1.35, 0), (1.55, 1.9), (1.35, 3.6), (.75, 4.6), (0, 5.2), (-.75, 4.6), (-1.35, 3.6), (-1.55, 1.9)]; b = crisp(slab(o, .42, .08, C('#5040b8')), 35); b.a[:] = .78; L.append(at(b, (0, 1.15, 1.9), (-5, 0, 0))); L.append(at(gold(frame([(x * .97, z * .97) for x, z in o[1:] + o[:1]][::-1], .16, .14, GOLD)), (0, .90, 1.95), (-5, 0, 0)))
    b = slab([(x * .74, .35 + z * .74) for x, z in o], .16, .05, C('#d23a8c'), .10, True, 1); b = crisp(b, 50); L.append(at(shine(b, .66), (0, .92, 1.95), (-5, 0, 0)))
    for i, (x, z) in enumerate(((0, 1.2), (-.45, 1.9), (.45, 1.9), (0, 2.6), (-.4, 3.3), (.4, 3.3))): L.append(at(gold(ball((0, 0, 0), .09, GOLD, 6, 3)), (x, .72 + z * .087, 2.1 + z)))
    L.append(at(stars([(0, .24, 3.7), (-.55, .24, 3.0), (.6, .24, 2.7), (-.2, .24, 2.1), (.5, .24, 1.5), (-.6, .24, 1.2)], [(0, 1, 0)] * 6, (.36, .22, .26, .20, .24, .18), STARS, .08, 7), (0, 1.15, 1.9), (-5, 0, 0)))      # and on its back a few stars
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
    L.append(shine(block((5.5, 23.5, .30), (0, 0, -.42), SEAM), .34)); L.append(flags_([[(x0 + .02, y0), (x1, y0), (x1, y1), (x0 + .02, y1)] for i in range(n) for y0, y1 in [(-12 + d * i + .1, -12 + d * (i + 1) - .1)] for x0, x1 in ([(-2.4, -.9), (-.9, 1.1), (1.1, 2.4)] if i % 2 else [(-2.4, -1.1), (-1.1, .8), (.8, 2.4)])], .012, ('#a7a0f8', '#948cf0', '#b4a4f4', '#9a9cf8'), 5, .07))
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
        if i in (10, 11, 12, 13): continue
        w = np.linalg.norm(b - a); s = block((w * 1.02, 1.30 + .14 * (i % 2), .92), (0, 0, 0), pick(g, ('#7d78ea', '#9080ea', '#6f7cee', '#a49af6')), (1.10, 1), sit=False, wob=.03, seed=i, a=.80); L.append(at(s, (mid[0], 0, mid[1]), (0, r, 0)))
    for i, (x, z, k, r) in enumerate(((1.55, 9.10, .92, 40), (2.55, 9.95, .80, 56), (2.75, 7.95, .62, 48), (3.25, 11.0, .66, 20), (3.95, 11.85, .52, 60), (3.55, 12.75, .38, 10), (4.35, 13.35, .27, 45))): L.append(at(block((.95 * k, 1.2 * k, .92 * k), (0, 0, 0), pick(g, ('#8f88f2', '#a49af6', '#b8b0ff')), (1.1, 1), sit=False, wob=.05 * k, seed=i + 20, a=.78), (x, g.uniform(-.1, .1), z), (g.uniform(-12, 12), r, g.uniform(-14, 14))))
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
        P = np.array([(-.52, 2.0), (-.40, .9), (-.62, .15), (.62, .15), (.40, .9), (.52, 2.0), (.25, 2.75), (-.25, 2.75)]) + [0, z0 + .2]; S.append(at(sleepy(.62, 60, .08, '#fff4c8', thick=.10), (0, y - .10, z0 + 4.35))); S.append(at(stars([(-1.8, 0, z0 + 4.2), (1.85, 0, z0 + 3.9), (-1.6, 0, z0 + 2.4), (1.6, 0, z0 + 2.3), (-2.05, 0, z0 + .9), (2.05, 0, z0 + .8)], [(0, -1, 0)] * 6, (.24, .20, .15, .17, .2, .15), '#ffffff', .05, 3, 4, .36, .05), (0, y - .02, 0)))
        for sx in (-1, 1): S += [shine(block((1.0, .55, 9.6), (sx * 4.45, -D / 2 - .12, 0), '#8a84ee', (.8, .6)), .78), at(shard(.9, .22, 5, AMBER, '#fff0c0', .14, 3, .1), (sx * 4.45, -D / 2 - .22, 9.55)), gold(block((.92, .60, .16), (sx * 4.45, -D / 2 - .12, 7.6), GOLD))]
        S.append(stone(12, on_flat(-4.9, 4.9, 1.5, 12.4, -D / 2 + .04, no=[(0, 1.4, 3.4, 11.2), (-4.45, 0, .55, 10), (4.45, 0, .55, 10)]), 90 + q, (.85, .46))); L.append(at(fuse(S), (0, 0, 0), (0, 0, q)))
    for i, (x, z, k) in enumerate(((3.9, 13.4, .9), (2.6, 14.5, 1.0), (4.6, 14.6, .6), (.9, 14.3, .7), (1.6, 15.5, .5), (-1.4, 15.0, .55))): L.append(at(block((1.2 * k, 1.0 * k, .8 * k), (0, 0, 0), pick(g, ('#8f88f2', '#a49af6', '#b8b0ff')), sit=False, wob=.06, seed=i, a=.78), (x, g.uniform(-.2, .2), z), g.uniform(-24, 24, 3)))
    L.append(roses([(-4.9, -1.0, .1), (-4.6, -1.05, 2.0), (-5.0, -.95, 4.2), (-4.0, -.95, 6.0), (-3.6, -.85, 8.4)], 56, .36, .22, 13, .4)); L.append(cluster((4.6, -.6, .5), (.5, -.7, 1), .62, 81, 5, 0, rubble=4))
    return T + 'window_wall', L
MAKE['window_wall'] = window_wall
# ---------------------------------------------------------------- what stands open to the sky
def walled(x0, x1, tops, D=1.1, w=0, h=0, z0=0, c=0.0, zf=-1.5, ztop=14, seed=0):
    """a wall from x0 to x1 (front to -y), its broken upper edge `tops` from x1 to x0, with a pointed opening w by h over z0 at c"""
    if not w: return slabbed_([(x0, zf), (x1, zf)] + list(tops), D, 0, ztop, seed)
    o = archline(w, h, 4, 'point') + [c, z0]; m = len(o) // 2; hc = max([a[1] for a, b in zip(tops[::2], tops[1::2]) if a[0] >= c >= b[0]] or [z0 + h + .5]); hc = max(hc, z0 + h + .35); L = []
    for sg in (1, -1):
        up = [p for p in (tops if sg > 0 else tops[::-1]) if (p[0] - c) * sg > .02]; q = [(c, zf), (x1 if sg > 0 else x0, zf)] + up + [(c, up[-1][1] if up else hc)] * (abs((up[-1][1] if up else hc) - hc) > .02) + [(c, hc)] + [tuple(p) for p in (o[m:] if sg > 0 else o[:m + 1][::-1])] + [(c, z0)]; k = [q[0]]
        for p in q[1:]: k += [p] if np.linalg.norm(np.subtract(p, k[-1])) > .01 else []
        L.append(slabbed_(k, D, 0, ztop, seed))
    return fuse(L)
def glass2(w, h, col, D=1.1, bloom_='#ff9ac8', seed=0, sill=True):
    """the lit glass of an opening, from both sides alike; its foot at the nought"""
    o = archline(w, h, 4, 'point'); L = []; g = rng(seed)
    for q in (0, 180): S = [at(frame(o, .22, .24, 'trim'), (0, -D / 2, 0)), pane(o, col, -D / 2 + .26, .34), quad_([0, .1], [0, h * .66], .10, -D / 2 + .20, tone(C(PLUM), .8))] + [quad_([-w / 2, z], [w / 2, z], .09, -D / 2 + .20, tone(C(PLUM), .8)) for z in (h * .22, h * .44, h * .66)] + [at(disc(w * .20, bloom_, .25, 8), (0, -D / 2 + .18, h * .77))] + [stars([(sg * w * .25, -D / 2 + .16, h * k) for sg, k in ((-1, .33), (1, .55), (1, .11))], [(0, -1, 0)] * 3, w * .11, '#ffffff', .06, seed, 4, .36, .0)]; S += [shine(block((w + .5, .34, .20), (0, -D / 2 - .06, -.20), 'trim'), .74)] if sill else []; L.append(at(fuse(S), (0, 0, 0), (0, 0, q)))
    return fuse(L)
def roofpiece(l, w, rows, n, seed=0, col=ROOF, starry=8):
    """a piece of a star roof lying flat, its middle at the nought, its ridge to +y; stars are painted on its underside too"""
    g = rng(seed); jag = lambda sg: [(sg * (l / 2 + g.uniform(-.5, .35)), y) for y in np.linspace(-w / 2, w / 2, 6) * sg]; b = slab(jag(1) + jag(-1), .26, .03, C('#4a3ab0')); b = crisp(at(b, (0, 0, -.16), (90, 0, 0)), 35); b.p[:, 1] *= -1 if 0 else 1; b.a[:] = .78; dye(b, '#6a4ed0', ss(-.5, -.9, b.n[:, 2]) * .8); S = lambda u, v: np.stack(np.broadcast_arrays((np.asarray(u, float) - .5) * (l - .7), (.5 - np.asarray(v, float)) * w, 0 * np.asarray(u, float) + .0), -1); L = [b, tiles(S, rows, n, col, seed, False, .13, lip=False)]
    P = [(g.uniform(-.42, .42) * l, g.uniform(-.42, .42) * w, 0) for _ in range(starry * 2)]; L.append(stars([V(*p) + V(0, 0, .22) for p in P[:starry]], [(0, 0, 1)] * starry, .28, STARS, .08, seed, 5)); L.append(stars([V(*p) - V(0, 0, .31) for p in P[starry:]], [(0, 0, -1)] * starry, .24, STARS, .06, seed + 1, 4, .38)); return fuse(L)
def rib(P, r=.20, col=PALE, a=.72, sides=4, seg=8): s = pipe(P, r, sides, seg, col, ends=('flat', 'flat')); s.a[:] = a; return crisp(s, 50)
def owl(k=1.0, col='#a890f0'):
    """she has seen every star there is; faces -y, sits on the nought"""
    b = ball((0, 0, .36), (.27, .25, .37), col, 8, 6); dye(b, '#e8e0ff', ss(.02, -.16, b.p[:, 1]) * ss(.55, .3, b.p[:, 2]) * .8); b.a[:] = .7; L = [b] + [at(disc(.125, '#ffd25a', .10, 8), (x * .115, -.235, .50), (-8, 0, x * 14)) for x in (-1, 1)] + [at(disc(.055, '#2a1a5c', .9, 6), (x * .105, -.262, .50), (-8, 0, x * 14)) for x in (-1, 1)]; L += [at(shard(.20, .07, 4, col, '#e8e0ff', .7, 1), (x * .16, -.02, .64), (0, x * 24, 0)) for x in (-1, 1)] + [at(shard(.12, .04, 4, GOLD, '#fff0b0', .4, 2), (0, -.24, .43), (118, 0, 0))]; return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def sleeping_star(r, col='#ffe08a'):
    """a star that fell and was put to bed"""
    e = [strip([(sx * r * .20 + math.cos(t) * r * .11, r * .04 - math.sin(t) * r * .08) for t in np.linspace(.15, math.pi - .15, 5)], r * .05, -r * .24, '#8a4a9c', .9) for sx in (-1, 1)] + [strip([(math.cos(t) * r * .07, -r * .10 - math.sin(t) * r * .05) for t in np.linspace(.2, math.pi - .2, 4)], r * .045, -r * .24, '#8a4a9c', .9)] + [at(disc(r * .07, '#ff9ab0', .4, 6), (sx * r * .34, -r * .22, -r * .07)) for sx in (-1, 1)]; return fuse([star(r, .30, col, .14, .52)] + e)
def abbey():
    """its roof has gone, half of it hangs in the air still; roses and lit glass, a path of lights from the door to the altar, and on the altar, tucked in, a star that fell"""
    L = []; g = rng(21); D = 1.15; pal = ('cyan', 'pink', 'moon', 'amber'); XS = (-7.4, -3.4, .6, 4.6, 8.6)
    for side, HH in ((1, (13, 11.5, 8, 10, 6)), (-1, (8, 10, 6, 13, 11.5))):
        S = []; rz = 180 if side > 0 else 0; X = lambda x: -x if side > 0 else x
        for i, (x, h) in enumerate(zip(XS, HH)):
            x = X(x); wh = {13: 8.6, 11.5: 7.4, 10: 6.2, 8: 4.4, 6: 0}[h]; full = (side > 0 and i < 2); tops = [(x + 2.03, h), (x - 2.03, h)] if full else ragged(x - 2.03, x + 2.03, h - .3, 31 + i + side * 7, 1.1, .7); S.append(walled(x - 2.03, x + 2.03, tops, D, 1.75 if wh else 0, wh, 2.1, x, seed=i)); S += [at(glass2(1.75, wh, pal[(i + (side > 0)) % 3], D, (ROSE, '#ffb43c', CYAN)[i % 3], i), (x, 0, 2.1))] if wh else [at(rosewin(1.05, 6, seed=4, d=.24, plain=True, hub=False), (x, -D / 2 - .03, 3.4)), at(disc(.95, CYAN, .34, 12), (x, D / 2 + .05, 3.4), (0, 0, 180)), at(stars([(0, 0, 0)], [(0, -1, 0)], .7, '#fff0b8', .06, 1, 5, .5, .05), (x, D / 2 + .08, 3.4), (0, 0, 180))]
            S.append(stone(5, on_flat(x - 1.9, x + 1.9, 1.5, h - 1.2, -D / 2 + .04, no=[(x, 1.9, 1.25, wh + .6 if wh else 3.0)]), 50 + i, (.62, .40)))
        for i, x in enumerate((-9.42, -5.4, -1.4, 2.6, 6.6, 10.6)):
            h = min(HH[max(i - 1, 0)], HH[min(i, 4)]) * .78; x = X(x); S += [shine(block((.80, .85, h), (x, -D / 2 - .30, 0), '#8089ee', (.8, .55)), .76), shine(block((.92, 1.0, .22), (x, -D / 2 - .28, h), 'trim'), .74), at(shard(.85, .20, 5, AMBER, '#fff0c0', .14, i, .1), (x, -D / 2 - .30, h + .2)) if i % 2 == 0 else gold(ball((x, -D / 2 - .30, h + .34), .18, GOLD, 6, 4))]
        S.append(foot_line((-9.6, -D / 2 - .62), (10.9 if side < 0 else 9.6, -D / 2 - .62) if side < 0 else (9.6, -D / 2 - .62), .95, 5 + side, 1.7)); L.append(at(fuse(S), (0, side * 6.6, 0), (0, 0, rz)))
    # the front: it looks to -x; its own left hand is where the roof still holds
    w, h = 4.3, 8.2; o = archline(w, h, 7, 'point'); m = len(o) // 2; P = [[(-w / 2, -1.5), (-7.1, -1.5), (-7.1, 12.6), (-4.6, 14.1), (-2.2, 16.2), (0, 19.4)] + [tuple(p) for p in o[:m + 1][::-1]], [(w / 2, -1.5), (7.1, -1.5), (7.1, 9.6), (5.9, 9.6), (5.9, 11.2), (4.7, 11.2), (4.7, 13.0), (3.5, 13.0), (3.5, 14.6), (2.3, 14.6), (2.3, 16.6), (1.1, 16.6), (1.1, 18.0), (.4, 18.0), (0, 19.4)] + [tuple(p) for p in o[m:]]]; S = [slabbed_(q, 1.4, 0, 18, 4) for q in P]
    for q in (0, 180): sg = -1 if q else 1; S.append(at(fuse([at(frame(o, .46, .5, 'trim'), (0, -.7, 0)), at(rosewin(2.05, 10, seed=6, d=.4), (0, -.72, 11.75)), gold(frame(archline(w + 1.2, h + .75, 7, 'point'), .10, .16, GOLD)) if 0 else None, stars([(-4.3 * sg, -.74, 10.6), (4.0 * sg, -.74, 10.4), (-2.9 * sg, -.74, 14.0), (0, -.74, 15.2), (0, -.74, 16.6)], [(0, -1, 0)] * 5, (.30, .30, .26, .34, .24), GOLD, .12, 2)]), (0, 0, 0), (0, 0, q)))
    for x in (-1, 1): S += [shine(block((1.5, .8, 11.2 if x < 0 else 8.4), (x * 6.3, -.95, 0), '#8089ee', (.7, .5)), .76), at(flag_(x), (x * 4.1, -.86, 7.9)), at(lamp_(1.5), (x * 2.95, -1.35, 5.0)), gold(bar((x * 2.95, -.6, 5.15), (x * 2.95, -1.45, 5.1), .07, .07))]; S.append(foot_line((x * 7.1, -.86) if x < 0 else (2.45, -.86), (-2.45, -.86) if x < 0 else (7.1, -.86), 1.0, 9 + x, 1.5))
    S += [shine(sweep([(-7.5, 0, 12.45), (-4.6, 0, 14.35), (-2.2, 0, 16.5), (0, 0, 19.7)], 1.9, .30, (0, 0, 1), 'trim'), .74), at(star(.62), (0, 0, 20.3)), stone(12, on_flat(-6.9, 6.9, 1.5, 12, -.66, no=[(0, 0, 2.7, 9), (0, 9.5, 2.5, 5), (-6.3, 0, .9, 12), (6.3, 0, .9, 9), (-4.1, 3, 1.1, 5.6), (4.1, 3, 1.1, 5.6)]), 71, (.8, .44))]; L.append(at(fuse(S), (-10.4, 0, 0), (0, 0, -90)))
    # the end wall
    S = [walled(-6.0, 6.0, ragged(-6.0, 6.0, 9.4, 44, 1.2, .8), 1.1, 2.5, 6.8, 1.9, 0, ztop=11, seed=5), at(glass2(2.5, 6.8, 'moon', 1.1, ROSE, 3), (0, 0, 1.9)), foot_line((5.9, .68), (-5.9, .68), .95, 6, 1.7)]; S += [at(glass2(1.1, 3.6, c, 1.70, '#ffb43c', 5, False), (x, 0, 2.6)) for x, c in ((-3.6, 'cyan'), (3.6, 'pink'))]; L.append(at(fuse(S), (10.6, 0, 0), (0, 0, -90)))
    # the floor: pale flags, a way of lights down its middle
    L.append(shine(block((21.6, 13.4, 1.6), (0, 0, -1.44), '#6a5cd4'), .82)); q = []; way = []
    for i in range(12):
        x0 = -10.6 + i * 1.75; way.append([(x0, -1.3), (x0 + 1.75, -1.3), (x0 + 1.75, 1.3), (x0, 1.3)])
        for j in range(3): y0 = 1.35 + j * 1.55; q += [[(x0, y0), (x0 + 1.75, y0), (x0 + 1.75, y0 + 1.55), (x0, y0 + 1.55)], [(x0, -y0 - 1.55), (x0 + 1.75, -y0 - 1.55), (x0 + 1.75, -y0), (x0, -y0)]]
    L += [flags_(q, .19, ('#7466dc', '#6458cc', '#8478e4', '#6a62d8'), 5), flags_(way, .19, ('#b0a4f8', '#a49cf6', '#bcb0ff'), 6), floorstars([(-9.0 + i * 1.75, 0) for i in range(9)], [(i, i + 1) for i in range(8)], .30, .08, .21)]
    for x, h, br in ((-6, 7, False), (-1, 4, True), (4, 6, False)): L += [at(pillar(h, .42, br, int(x + 8 + y), 8), (x, y, .15)) for y in (-3.4, 3.4)]
    A = archline(6.8, 5.0, 8, 'point'); L.append(rib([(-6, y, 7.05 + z) for y, z in A], .24, seg=14)); L.append(rib([(4, y, 6.05 + z) for y, z in A[:6]], .24, seg=8)); L.append(rib([(4, -y, 6.05 + z) for y, z in A[:3]], .24, seg=4))
    for x, y, z, k in ((-6, 0, 10.0, 2.0), (4, A[5][0], 6.05 + A[5][1] - 1.1, 1.6)): L += [at(lamp_(k), (x, y, z)), gold(pipe([(x, y, z), (x, y, z + (2.1 if k > 1.8 else 1.1))], .03, 3, 1, GOLD, ends=(None, None)))]
    L.append(at(roofpiece(8.8, 9.8, 8, 7, 3), (-5.5, 3.95, 15.45), (38, 0, 180))); L.append(at(roofpiece(5.4, 5.6, 5, 4, 5, ROOF2, 5), (7.3, -5.4, 15.2), (44, 9, -8)))
    for i, (x, l) in enumerate(((-9.0, 2.6), (-6.9, 1.5), (-4.4, 3.1), (-2.2, 1.9))): L.append(rib([(x, .5, 18.2), (x, -l, 18.5 - l * .77)], .15, '#9a6ad8', seg=1))
    for i, p in enumerate(((3.4, -3.2, 12.6), (5.0, -1.4, 13.6), (2.0, 2.6, 11.4), (8.2, -1.6, 12.2), (.2, 4.0, 10.6), (9.3, 3.6, 11.2))): L.append(at(block((.9, .7, .5), (0, 0, 0), pick(g, ('#8f88f2', '#a49af6', '#b8b0ff')), sit=False, wob=.07, seed=i, a=.78), p, g.uniform(-30, 30, 3)))
    # the altar
    L += [shine(block((1.4, 2.6, 1.15), (0, 0, 0), '#8f86f0', (.9, .94)), .76), shine(block((1.75, 3.0, .22), (0, 0, 1.15), 'trim'), .74), gold(block((1.50, 2.70, .10), (0, 0, .98), GOLD))] if 0 else [at(fuse([shine(block((2.3, 1.2, 1.0), (0, 0, 0), '#8f86f0', (.92, .9)), .76), shine(block((2.7, 1.5, .20), (0, 0, 1.0), 'trim'), .74), gold(block((2.45, 1.32, .10), (0, 0, .86), GOLD))]), (7.6, 0, .15))]
    bed = [shine(box((1.35, 1.0, .26), .10, C('#d23a8c'), (2, 2, 1), belly=.05), .62), at(shine(box((.86, .34, .26), .10, C('#ffd9ec'), (2, 1, 1), belly=.05), .6), (0, .38, .22), (24, 0, 0)), at(sleeping_star(.52), (0, .06, .52), (-34, 0, 5)), at(shine(box((1.1, .62, .18), .08, C('#4a5ae0'), (3, 1, 1), belly=.06), .6), (0, -.26, .26), (-16, 0, 0)), at(stars([(-.3, 0, 0), (.05, .1, 0), (.34, -.05, 0)], [(0, 0, 1)] * 3, .10, GOLD, .15), (0, -.27, .39), (-16, 0, 0))]; L.append(at(fuse(bed), (7.5, 0, 1.48), (0, 0, -90)))
    L += [at(shard(h_, .13, 5, AMBER, '#fff0c0', .12, i), (7.6 + .3 * (i % 2), y, 1.34)) for i, (y, h_) in enumerate(((-.58, .40), (.60, .50)))]
    L += [roses([(-8.4, -7.4, .1), (-8.8, -7.35, 2.6), (-7.9, -7.3, 4.8), (-6.2, -7.4, 6.8)], 38, .46, .24, 3, .4), roses([(1.4, -7.3, .1), (.4, -7.32, 2.0), (1.6, -7.3, 4.2), (.6, -7.3, 5.6)], 30, .46, .26, 5, .4), roses([(-11.25, 6.6, .1), (-11.3, 6.2, 3.4), (-11.25, 6.7, 6.4), (-11.25, 5.6, 9.6)], 38, .46, .24, 6, .4, (-1, 0, 0)), cluster((10.9, -6.6, .4), (.8, -.8, .9), 1.05, 90, 6, 0, rubble=6), cluster((-9.4, 5.0, .2), (.5, -.4, 1), .55, 92, 5, 1, rubble=3)]
    return T + 'abbey', L
MAKE['abbey'] = abbey
def flag_(i): r, c = flagcloth(1.5, 4.0, i + 2, 3 + i, '#3a34d8', '#ffc24a'); c.w[:] = 0; return fuse([r, c])
def grid(S, nu, nv, away, col):
    """a sheet S(u, v) seen from the side that looks away from the point `away`"""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); p = S(u, v).reshape(-1, 3); k = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1); q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4); f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); s = Skin(p, f); X_ = p[f]; n = np.cross(X_[:, 1] - X_[:, 0], X_[:, 2] - X_[:, 0]); s.f = f if (n * (X_.mean(1) - np.asarray(away, float))).sum() > 0 else f[:, ::-1]; s.paint(C(col)); s.normals(); return s
def observatory():
    """a round hall for looking at the sky. Half its dome is left, and on the inside of it the night is painted with every star in its place; a golden telescope still looks out, and she who keeps it sits on top"""
    L = []; g = rng(33); R = 10.7; Hz = 8.4; low = {36: 5.4, 252: 7.2, 270: 6.0, 288: 4.7, 306: 5.6, 324: 4.4}
    for i, a in enumerate(range(36, 325, 18)):
        h = low.get(a, Hz); tops = [(1.74, h), (-1.74, h)] if a not in low else ragged(-1.74, 1.74, h, a, 1.2, .8); wh = 0 if h < 5 else min(4.6, h - 3.0); S = [walled(-1.74, 1.74, tops, .95, 1.35 if wh else 0, wh, 2.0, 0, seed=i, ztop=11)]
        if wh: S.append(at(glass2(1.35, wh, ('amber', 'cyan', 'pink')[i % 3], .95, ('#ffffff', ROSE, '#ffb43c')[i % 3], i), (0, 0, 2.0)))
        S.append(stone(4, on_flat(-1.45, 1.45, 1.4, h - .8, -.44, no=[(0, 1.8, 1.0, wh + .6)] if wh else ()), 20 + i, (.6, .38))); S.append(foot_line((-1.6, -.62), (1.6, -.62), .95, i, 1.6))
        if a not in low: S += [shine(block((3.75, 1.45, .42), (0, 0, Hz - .12), 'trim'), .74), gold(block((3.62, 1.25, .16), (0, 0, Hz - .30), GOLD))]
        L.append(round_at(fuse(S), R, 0, a))
    for i, a in enumerate(range(27, 334, 18)):
        end = a in (27, 333); h = 6.4 if end else min(low.get(a - 9, Hz), low.get(a + 9, Hz)); S = [shine(block((.72, 1.62, h), (0, 0, -.2), '#8a86f0', (.86, .9)), .76), shine(block((.90, 1.86, 1.05), (0, 0, -.3), FOOT[i % 4], (.95, .9)), .80)]
        if end: S += [shine(block((1.05, 1.9, .34), (0, 0, h - .1), 'trim'), .74), at(fire_(1.3, .42, i, ((AMBER, '#fff0b0'), ('#ff8a3c', '#ffe08a'))), (0, 0, h + .2)), gold(block((.80, 1.66, .18), (0, 0, h - .75), GOLD))]
        elif i % 2: S.append(at(star(.30), (0, -.86, h * .80)))
        L.append(round_at(fuse(S), R, 0, a))
    # the dome
    el = (44, 60, 74, 80, 82, 82, 78, 82, 64, 40); A0 = 54; RR, HH, zb = 10.95, 7.7, Hz + .28; dome = lambda a, e, k=0.0: np.stack(np.broadcast_arrays(np.sin(np.radians(a)) * (RR - k) * np.cos(np.radians(e)), -np.cos(np.radians(a)) * (RR - k) * np.cos(np.radians(e)), zb + (HH - k) * np.sin(np.radians(e))), -1)
    for j, e1 in enumerate(el):
        a0 = A0 + 18 * j; S = lambda u, v, a0=a0, e1=e1: dome(a0 + 18 * np.asarray(u, float), lerp(e1, 2.5, np.asarray(v, float)))
        L.append(tiles(S, max(3, round(e1 / 10)), lambda v, e1=e1: max(1, round(3 * math.cos(math.radians(lerp(e1, 2.5, v))) + .2)), ROOF, j, False, .13, lip=False)); s = grid(lambda u, v: dome(a0 + 18 * u, lerp(e1, 0, v), .06), 2, 4, (0, 0, 6), '#2a2c90'); L.append(s)
        s = grid(lambda u, v: dome(a0 + 18 * u, lerp(e1, 0, v), .40), 3, 7, (0, 0, 6), '#4a3ae0'); s.f = s.f[:, ::-1]; s.n = -s.n; z = (s.p[:, 2] - zb) / HH; q = noise(s.p[:, 0] * .35 + 3, s.p[:, 1] * .35, s.p[:, 2] * .35); s.c = mix(np.broadcast_to(C('#7a44e0'), s.p.shape), np.broadcast_to(C('#2a2ab8'), s.p.shape), ss(0, .75, z)); dye(s, '#d060d8', ss(.52, .78, q) * .6); L.append(shine(s, .58)); t0, t1 = dome(a0, e1, .22), dome(a0 + 18, e1, .22); L.append(rib([t0, t1], .22, seg=1))
    for j in range(11): e = max(el[max(j - 1, 0)], el[min(j, 9)]); s = pipe([dome(A0 + 18 * j, q, .2) for q in np.linspace(0, e, 5)], .27, 4, 5, GOLD, ends=('flat', 'flat')); L.append(gold(crisp(s, 50)))
    P = []; J = []
    for j, e1 in enumerate(el):
        for _ in range(5): P.append((A0 + 18 * j + g.uniform(2, 16), g.uniform(6, e1 - 5)))
    Q = np.array([dome(a, e, .47) for a, e in P]); N = unit(V(0, 0, 6) - Q); r = np.array([(.34, .16, .22, .13, .18)[i % 5] for i in range(len(Q))]); L.append(stars(Q, N, r, STARS, .04, 5, 4, .34, .02))
    for i in range(0, len(Q) - 5, 5):
        for p, q in ((Q[i], Q[i + 2]), (Q[i + 2], Q[i + 5])):
            if np.linalg.norm(p - q) < 6: d = unit(q - p); n = unit(V(0, 0, 6) - (p + q) / 2); x = np.cross(n, d) * .035; m = n * .05; s = Skin(np.array([p + d * .4 - x + m, q - d * .4 - x + m, q - d * .4 + x + m, p + d * .4 + x + m]), [(0, 1, 2), (0, 2, 3)]); s.n = np.tile(n, (4, 1)); s.paint(C('#a8ecff')); X_ = s.p[s.f[0]]; s.f = s.f if np.cross(X_[1] - X_[0], X_[2] - X_[0]) @ n > 0 else s.f[:, ::-1]; L.append(shine(s, .25))
    for i, (a, r_, z, k) in enumerate(((246, 9.4, 12.4, 1.0), (262, 8.4, 14.4, .75), (276, 9.8, 11.0, .6), (44, 9.8, 12.2, .8))): L.append(at(roofpiece(2.6 * k, 2.4 * k, 2, 2, i + 9, ROOF, 1), V(math.sin(math.radians(a)) * r_, -math.cos(math.radians(a)) * r_, z), (38 + 8 * i, 10 - 7 * i, a)))
    # the floor: a compass of stars
    f = crisp(turn([(11.6, -1.5), (11.6, .10), (11.45, .15), (0, .15)], 40, C('#6a5cd4')), 30); f.a[:] = .82; L += [f, shine(collar(11.58, -.04, .10, .02, 40, SEAM), .3), flags_(wedges(8.7, 11.3, 24, 0, 2), .165, ('#8a7ee8', '#7a6ee0', '#988cf0')), flags_(wedges(5.2, 8.5, 18, .1, 3), .165, ('#6054c8', '#6e60d4')), flags_(wedges(.01, 5.0, 12, 0, 3), .165, ('#4a42b4', '#544cc0'))]
    L += [shine(hoop(r_, .12, .03, 30, c_, 1, .175), .3) for r_, c_ in ((8.6, SEAM), (5.1, '#ffd27a'))] + [stars([(0, 0, .175)], [(0, 0, 1)], 4.6, '#8fa0ff', .55, 1, 8, .30, .01), at(stars([(0, 0, .27)], [(0, 0, 1)], 2.5, '#ffe08a', .20, 1, 8, .40, .02), (0, 0, 0), (0, 0, 22.5))]; L.append(floorstars([(pol(t * 30, 0, 1) * 6.8)[:2] for t in range(12)], [], .34, z=.18)); L.append(floorstars([(0, y) for y in (-10.6, -9.4, -8.0)], [(0, 1), (1, 2)], .30, .08, .185))
    # the telescope on the crown of the wall
    tube = turn([(0, -2.3), (.26, -2.3), (.30, -1.9), (.30, -1.2), (.46, -1.1), (.46, .5), (.62, .6), (.62, 2.3), (.80, 2.5), (.80, 2.9), (.68, 2.9), (.66, 2.6)], 10, C('#2fa0d0')); tube = crisp(tube, 35); tube.a[:] = .66; t = [tube, shine(at(disc(.68, '#c8fbff', .12, 10), (0, 0, 2.72), (-90, 0, 0)), .12)] + [gold(collar(r_, z, .22, .07, 10, GOLD)) for r_, z in ((.30, -1.95), (.46, -.95), (.46, .3), (.62, .85), (.80, 2.72))]; t = at(fuse(t), (0, 0, 0), (52, 0, 0)); foot = [gold(turn([(.75, -.3), (.62, 0), (.22, .5), (.18, 1.5), (.34, 1.75), (.2, 1.95)], 8, GOLD))]; L.append(round_at(fuse(foot + [at(t, (0, 0, 2.2)), at(owl(1.35), (0, -.30, 2.95), (0, 0, 180 - 24))]), 10.7, 6.9, 252))
    L += [at(roses([(-1.5, -.62, .1), (-1.0, -.62, 2.0), (-1.5, -.6, 3.6), (-.4, -.6, 5.2)], 32, .46, .26, 3, .4), pol(a - 90, 0, 10.7), (0, 0, a)) for a in (306, 36)]; L += [cluster((math.sin(math.radians(a)) * 11.2, -math.cos(math.radians(a)) * 11.2, .4), (math.sin(math.radians(a)), -math.cos(math.radians(a)), .9), k, 95 + i, 5, i, rubble=5) for i, (a, k) in enumerate(((282, .95), (72, .8), (170, 1.0)))]
    return T + 'observatory', L
MAKE['observatory'] = observatory
# ---------------------------------------------------------------- the ruins that float
def drift_(B, tris, seed, vox, r, hangs, l, tufts, C_):
    """a piece of ground that floats: its rock keeps some light of its own, or it is a black lump before the night sky; light runs in its cracks"""
    b = EV.islet(B, tris, seed, 0.0, vox); z = b.p[:, 2]; lo = z.min(); nz = b.n[:, 2]; b.c = mix(b.c, mix(np.broadcast_to(C('#4c4ad0'), b.p.shape), np.broadcast_to(C('#9a86f0'), b.p.shape), ss(lo * .9, -.2, z)), .62); dye(b, '#b7b0ff', ss(-1.1, -.1, z) * ss(.6, .2, np.abs(nz)) * .55); dye(b, '#6fd0f0', ss(-.35, -.95, nz) * .30); b.a[:] = np.where(nz > .7, .84, .72)
    return b, [b, EV.veins(b, 7, seed, lo * .62, -.5, .075 * r / 3.4, '#9ae8ff', .14, 8), EV.meadow(b, 0.0, tufts, seed, r * .8, .42, 3, 26), two(EV.hang(b, hangs, l, seed, r * .8))] + [cluster(p, d, k, seed + i, n, c, rubble=0) for i, (p, d, k, n, c) in enumerate(C_)]
def ruin_a():
    """a doorway that leads from the sky into the sky; a star hangs in it"""
    b, L = drift_([((0, 0, -.9), (3.8, 3.6, 1.35), (0, 3, 0), 941), ((.3, .1, -2.3), (2.5, 2.3, 1.4), (0, -6, 30), 942), ((-1.6, -.8, -1.6), (1.5, 1.6, 1.3), (0, 12, 20), 944), ((.1, 0, -3.5), (1.15, 1.05, 1.2), (0, 8, 10), 943)], 760, 941, .14, 3.4, 9, 1.4, 14, [((.1, 0, -4.0), (.05, .05, -1), .75, 4, 0), ((-1.9, -.9, -2.2), (-.7, -.3, -1), .55, 3, 1), ((2.2, .6, -2.0), (.7, .1, -1), .5, 3, 2)])
    L += [at(pillar(2.75, .30, False, 3, 8), (x, .6, -.1)) for x in (-1.35, 1.35)] + [shine(block((3.9, .95, .42), (0, .6, 2.66), '#a49af6', wob=.02), .78), gold(block((3.5, 1.0, .12), (0, .6, 2.56), GOLD)), at(star(.34), (0, .6, 1.72)), gold(pipe([(0, .6, 2.0), (0, .6, 2.6)], .02, 3, 1, GOLD, ends=(None, None))), at(block((.8, .6, .4), (0, 0, 0), '#b8b0ff', sit=False, wob=.05, seed=2, a=.78), (1.0, .7, 3.45), (12, 24, 20)), at(pillar(1.3, .30, True, 5, 8), (-2.5, -1.3, -.1)), at(block((1.3, .56, .56), (0, 0, 0), '#8f88f2', sit=False, wob=.03, a=.8), (2.1, -1.5, .22), (0, 8, 34))]; L += [at(block((1.7 - .1 * i, .55, .22), (0, 0, 0), FOOT[i], a=.80), (0, -.25 - .55 * i, .18 - .16 * i)) for i in range(2)]; L.append(roses([(-1.6, .22, 0), (-1.3, .25, 1.2), (-1.5, .22, 2.5)], 30, .28, .16, 4, .4)); return T + 'floating_ruin_a', L
MAKE['floating_ruin_a'] = ruin_a
def ruin_b():
    """the end of a chapel went up with its window still lit; light runs over the edge like water"""
    b, L = drift_([((0, 0, -1.2), (6.3, 5.6, 1.8), (0, 2, 0), 951), ((.5, .2, -3.2), (4.2, 3.7, 2.0), (0, -5, 30), 952), ((-3.2, -.8, -2.2), (2.3, 2.5, 1.8), (0, 12, 20), 954), ((.2, 0, -5.2), (2.1, 1.9, 1.8), (0, 8, 10), 953), ((3.6, .6, -2.4), (1.8, 2.0, 1.6), (0, -14, 0), 955)], 1000, 951, .22, 5.6, 12, 2.0, 18, [((.2, 0, -6.2), (0, .05, -1), 1.0, 5, 2), ((-3.6, -1.0, -3.4), (-.6, -.2, -1), .8, 4, 0), ((3.9, .8, -3.4), (.6, .1, -1), .7, 4, 1)])
    S = [walled(-2.9, 2.9, [(2.9, 3.0), (2.1, 3.0), (2.1, 4.3), (1.3, 4.3), (1.3, 5.2), (-1.4, 5.2), (-1.4, 4.7), (-2.3, 4.7), (-2.3, 3.6), (-2.9, 3.6)], .8, 2.5, 3.9, .7, 0, -.7, 6, 7), at(glass2(2.5, 3.9, 'pink', .8, '#ffe08a', 4), (0, 0, .7)), foot_line((-2.9, -.55), (2.9, -.55), .6, 3, 1.4), foot_line((2.9, .55), (-2.9, .55), .6, 3, 1.4)]; L.append(at(fuse(S), (-.4, 1.9, 0), (0, 0, 8))); L += [at(pillar(h, .36, True, i, 8), p) for i, (h, p) in enumerate(((2.6, (-4.0, .4, -.1)), (1.5, (3.6, .2, -.1)), (3.3, (3.9, 2.4, -.1))))]
    L += [at(block((1.0 * k, .8 * k, .6 * k), (0, 0, 0), '#a49af6', sit=False, wob=.06, seed=i, a=.78), p, (20 * i, 30, 14 * i)) for i, (p, k) in enumerate((((2.7, 2.2, 4.0), .8), ((3.4, 2.4, 4.9), .55), ((2.0, 2.0, 5.0), .4)))]; hit = EV.onto(b); F = []
    for i, (x, ww, l) in enumerate(((.9, .85, 5.2), (.35, .35, 3.6), (1.55, .40, 4.2))):
        Y = [q[0][1] for z in (-.25, -.6, -1.0, -1.5, -2.0, -2.6) for q in [hit((x, -20, z), (0, 1, 0))] if q is not None]; y = min(Y); e0 = Y[0]; s = EV.ribbon([(x * .4, e0 + 3.4, .07), (x * .8, e0 + 1.2, .09), (x, e0 - .02, .10), (x, y - .16, -.7), (x + .05, y - .26, -l * .6), (x, y - .22, -l)], [ww * .3, ww * .8, ww, ww * .95, ww * .7, ww * .2], '#c8f6ff', '#4a8aff', (0, -1, .1), (0, .25), .2 * i, True); s.a = np.linspace(.15, .45, len(s.p)); F.append(two(s))
    L += F; L.append(roses([(-3.0, 1.15, 0), (-2.7, 1.12, 1.6), (-2.9, 1.2, 3.0)], 36, .34, .2, 5, .4)); return T + 'floating_ruin_b', L
MAKE['floating_ruin_b'] = ruin_b
def ruin_c():
    """someone lives up here: a crooked little tower with a lit window, a blue tree with lights in it, and a lamp at the edge for whoever comes flying"""
    b, L = drift_([((0, 0, -1.5), (8.0, 7.2, 2.3), (0, 2, 0), 961), ((.6, .2, -4.0), (5.4, 4.8, 2.6), (0, -5, 30), 962), ((-4.4, -.8, -2.8), (2.9, 3.2, 2.3), (0, 12, 20), 964), ((.2, 0, -6.6), (2.8, 2.5, 2.4), (0, 8, 10), 963), ((4.9, .8, -3.0), (2.3, 2.6, 2.0), (0, -14, 0), 965)], 1250, 961, .28, 7.0, 14, 2.6, 26, [((.2, 0, -8.2), (.05, 0, -1), 1.35, 5, 0), ((-4.9, -1.0, -4.4), (-.6, -.2, -1), 1.0, 4, 1), ((5.2, 1.0, -4.3), (.6, .1, -1), .9, 4, 2)])
    L.append(at(spire(1.45, 4.0, 3.4, lean_=(.25, 0), tip=(-.9, .1), n=9, wins=((1.5, 14),), top=5, seed=5, tile=1.05, n_stars=5, stones=5, foot=-.9, w=.75, wh=1.5, plinth=.55, starr=.22, rings=(.55,)), (2.7, 1.9, 0))); L += [at(fuse([frame(archline(.85, 1.7, 4, 'point'), .14, .2, 'trim'), pane(archline(.85, 1.7, 4, 'point'), '#6b3aa4', -.04, .8), gold(ball((.22, -.14, .8), .07, GOLD, 5, 3))]), (2.7, 1.9, 0), (0, 0, -34))] if 0 else []
    w = EV.Wood2(9); p = V(-3.3, 1.2, 0); w.limb([p - V(0, 0, .6), p + V(.1, 0, .9), p + V(-.25, 0, 2.2), p + V(.2, 0, 3.5)], [.42, .28, .22, .12], n=9); w.roots(5, .34, 1.2, 9, 1.0, 20, .3, at_=p); t = w.skin(320, EV.SILVER, EV.SLIT, EV.SDRK, .085, gnarl=0); CC = [(*(p + V(.2, 0, 4.3)), 1.75, 1.65, 1.10), (*(p + V(1.35, -.2, 3.5)), 1.05, 1.0, .72), (*(p + V(-1.15, .1, 3.35)), 1.1, 1.0, .75)]; c = EV.cloud2(CC, EV.MOON, 330, .56, 9, sides=7, tops=.1, lit=.18, litcol=('#8fdcff', '#c4f0ff'), lita=.3); L += [t, c, EV.starfall(CC, 7, 1.5, 9)]
    L += [at(fuse(lamp()[1]), (-.6, -5.0, -.1), (0, 0, 20), .9), at(pillar(1.6, .42, True, 3, 8), (5.6, -1.4, -.1)), at(pillar(2.6, .42, True, 6, 8), (-6.2, -1.2, -.1))]; L += [at(slabstone(1.1, .9, .3, i, True, '#b0a4f8'), q, (0, 0, 40 * i)) for i, q in enumerate(((2.0, -.9, .06), (1.2, -2.1, .06), (.4, -3.2, .06), (0, -4.3, .06)))]; return T + 'floating_ruin_c', L
MAKE['floating_ruin_c'] = ruin_c
if __name__ == '__main__': go(MAKE)
