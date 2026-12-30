"""What is seen from everywhere: the Isles of Evernight (nought in the middle of the upper face), the far peaks, cloud isles, the moon.  bl.py land.py out [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
T = 'land/'
NIGHT = dict(wall='#b3a6f2', stone=('#d8ceff', '#c5b8fa', '#e6deff'), trim='#e2d8ff', roof=('#3c44b4', '#4a59d0', '#343a9c', '#5a49c4'), glass='#ffbe55', plinth=('#8f80d8', '#7d70c8'), under='#4a3f98', cloth=('#6a3fd0', 'gold'), green=('#1f7f8c', '#2fb8a8', '#7ff0d0'), bloom=('#ff9be0', '#c79aff', '#8ff0ff'))
ROCK, ROCK2 = '#9582e2', '#cdb8ff'
# ---------------------------------------------------------------- isles
def isle(tops, roots, vox, tris, seed, hill=3.0, grass=('#2aa88e', '#57d8a0', '#8b6be0'), k=6.0, strata=5.0):
    """a floating rock: tops [(x, y, rx, ry)] of its upper face, roots [(x, y, r, how deep, x2, y2)] that hang from it"""
    lo = np.min([(x - a, y - b) for x, y, a, b in tops], 0) - 8; hi = np.max([(x + a, y + b) for x, y, a, b in tops], 0) + 8; deep = max(q[3] for q in roots); f = Field((lo[0], lo[1], -deep - 10), (hi[0], hi[1], 12), vox)
    for x, y, a, b in tops: f.ell((x, y, -min(a, b) * .10), (a, b, min(a, b) * .30), k)
    for x, y, r, d, x2, y2 in roots: f.chain([(x, y, -r * .35), (lerp(x, x2, .55), lerp(y, y2, .55), -d * .55), (x2, y2, -d)], [r, r * .52, max(r * .07, vox * .8)], k)
    s0 = seed * 3.7; f.push(lambda X, Y, Z: 4.0 * (fbm(X / 17 + s0, Y / 17, Z / 34) - .5) * 2 + (3.0 * (np.abs(noise(X / 8 + s0, Y / 8, Z / 40) - .5) * -4 + 1) + .2 * np.sin(Z / strata * TAU + 5 * noise(X / 20, Y / 20 + s0))) * ss(-1, -7, Z))
    X, Y, Z = f.grid()[1:]; h = hill * 2 * (fbm(X / 26 + s0, Y / 26, .3) - .42) * ss(5, 24, np.sqrt(X ** 2 + Y ** 2)); f.d = np.maximum(f.d, (Z - h).astype(f.d.dtype)); s = f.mesh(tris); s = crisp(s, 24); p, n = s.p, s.n; s.paint(C(ROCK))
    v = noise(np.round(n[:, 0] * 2.5) * 2.1 + seed, np.round(n[:, 1] * 2.5) * 2.7, np.round(n[:, 2] * 2.5) * 3.3); dye(s, ROCK2, ss(.5, .85, v) * .8); dye(s, '#6a5ac8', ss(.45, .15, v) * .6); dye(s, '#c79af0', ss(.35, .8, np.sin(p[:, 2] / strata * 2.3 + 3 * noise(p[:, 0] / 22, p[:, 1] / 22, 1))) * .35); dye(s, '#6f7cf0', ss(-.2 * deep, -deep, p[:, 2]) * .5)
    q = fbm(p[:, 0] / 15 + s0, p[:, 1] / 15, 2.2); rim = ss(.50, .72, n[:, 2]) * ss(-7, -3, p[:, 2] + 3.0 * (noise(p[:, 0] / 4, p[:, 1] / 4, 3) - .5)); dye(s, mix(np.broadcast_to(C(grass[0]), p.shape), np.broadcast_to(C(grass[1]), p.shape), ss(.35, .65, q)), rim); dye(s, grass[2], rim * ss(.56, .70, noise(p[:, 0] / 9 + s0, p[:, 1] / 9 + 4, .5)) * .75); s.a = 1 - .16 * (1 - rim); return s
def sit(s, x, y):
    """how high the isle's upper face lies at x, y"""
    from mathutils.bvhtree import BVHTree
    if not hasattr(s, 'tree'): s.tree = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
    h = s.tree.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1))); return V(x, y, h[0][2] if h[0] is not None else 0)
def rim(s, a, r0=0, back=1.0):
    """the edge of the upper face toward a (degrees)"""
    t = math.radians(a); r = r0; z = 0
    while True:
        h = sit(s, math.cos(t) * r, math.sin(t) * r)
        if h[2] == 0 and r > r0 + 3 or h[2] < -5: return sit(s, math.cos(t) * (r - back), math.sin(t) * (r - back))
        r += .7
        if r > 200: return h
LIGHT = [(0, '#8ffff0'), (.25, '#1fd8f0'), (.6, '#2f86ff'), (1, '#6a4af8')]
def fall(p, a, h, w, seed=0, strands=4):
    """a waterfall of light from p on the rim, over the edge toward a (degrees), h deep: ribbons that thin out, and drops"""
    g = rng(seed); t = math.radians(a); d = V(math.cos(t), math.sin(t), 0); x = V(-math.sin(t), math.cos(t), 0); L = []; S = np.array([q for q, _ in LIGHT]); K = np.array([lab(C(c)) for _, c in LIGHT])
    for i in range(strands):
        o = (i - (strands - 1) / 2) * w / strands * .95; hh = h * g.uniform(.6, 1.0) * (1 if i in (1, 2) else .75); ww = w / strands * g.uniform(.95, 1.4); T_ = np.linspace(0, 1, 13); Q = np.array([p + d * (5.5 * min(1, u * 9) + 4.5 * (1 - math.exp(-u * 4))) + x * (o + math.sin(u * 5 + i) * .4 * w * u * .3) + V(0, 0, .6 - hh * max(0, u - .05) ** 1.35) for u in T_]); width = ww * (1 - T_ ** 2.6) * .5 + .05
        net = np.stack([Q - x * width[:, None], Q + d * width[:, None] * .5, Q + x * width[:, None]], 1); s = cloth(net, 'cyan', .35); u = np.clip((p[2] - s.p[:, 2]) / h, 0, 1); s.c = unlab(np.stack([np.interp(u, S, K[:, j]) for j in range(3)], 1)); s.a = .06 + .10 * u; L.append(outside(s))
    for i in range(9): u = g.uniform(.45, 1.12); q = p + d * (10 + g.uniform(-1.5, 1.5)) + x * g.uniform(-.5, .5) * w + V(0, 0, -h * u); b = facets(needle(g.uniform(1.6, 3.6), .45, 4, .4, .5, seed=i), lambda P, N, i_: np.broadcast_to(C('#3fc8ff'), P.shape).copy(), .1, .08, .0, inner=False, sub=0); L.append(at(b, q))
    return fuse(L)
def brook(s, P, w=2.4):
    """a stream of light over the upper face through the points [(x, y)]"""
    Q = np.array([spline(np.array([(*q, 0) for q in P], float), t) for t in np.linspace(0, 1, 14)]); Q = np.array([sit(s, q[0], q[1]) + V(0, 0, .18) for q in Q]); b = sweep(Q, w, .5, col='#35e4e8'); b.a[:] = .10; return b
def tree(p, h, seed=0, kind='dome', cols=None, n=46, blossom=None, w=None):
    g = rng(seed); w = w or h * .8; c = cols or (('#1f6fa8', '#2fa8d8', '#8ff0ff') if seed % 3 else ('#8a3fb0', '#d86ad8', '#ffc0f0')); t = pipe([(0, 0, -1.2), (g.uniform(-.05, .05) * h, 0, h * .3), (g.uniform(-.08, .08) * h, g.uniform(-.08, .08) * h, h * .6)], [h * .06, h * .035, h * .03], 5, 4, '#6a4f94', ends=(None, None)); P = canopy(w, h * .62, kind, seed, n=3, z=h * .42)[:5]; s = fuse([t, crown(P, c, n, h * .20, seed, sides=6, round_=False, sway=.2, aspect=.8)]); s.a = np.where(s.p[:, 2] > h * .45, .80, 1.0); return at(s, p)
def spikes(p, h, n=5, seed=0, down=False, cols=('#8a5cff', '#28d8e8'), spread=.42, d=None, a=.55, edge=1):
    """a cluster of cut crystals at p, growing up, down, or along d"""
    g = rng(seed); L = []
    for i in range(n): k = (1 - i / n) ** .8 * .8 + .2; hh = h * k * g.uniform(.85, 1.1); t = i * 2.4 + g.uniform(-.4, .4); tl = math.radians(i / max(1, n - 1) * 40 * g.uniform(.7, 1.2)); F = needle(hh, hh * g.uniform(.12, .17), g.randint(5, 7), .34, .25, seed=seed * 13 + i); q = facets(F, glass([(0, cols[0]), (1, cols[1])], hh, seed=seed + i, var=.18), (hh * .010 + .05) * edge, a, .45, seed=i, sub=0, ek=.18); L.append(at(q, V(math.cos(t), math.sin(t), 0) * h * spread * (i / n) ** .8 * .5 - V(0, 0, hh * .14), aim((math.cos(t) * math.sin(tl), math.sin(t) * math.sin(tl), math.cos(tl)))))
    s = fuse(L); return at(s, p, aim(d) if d is not None else (180, 0, 0) if down else (0, 0, 0))
def keep_tower(r, h, rh, seed=0, rows=3, wins=3, kind='bell', k=1.0, gal=True, tile=1.0, fl=False, n=12, a0=0, face=None, w=.9, wh=1.9):
    """a tower of a far castle, few triangles: shaft, rings, lit windows in rows, a bell roof"""
    L = [shaft(r, r * .88, h, 0, n, rows=3)]; g = rng(seed); L += [ring(r * .97, h * .45, .4, .2, n)]
    if gal: L.append(crisp(turn([(r * .85, h - 2.2), (r * 1.0, h - 1.6), (r * 1.22, h - .6), (r * 1.25, h + .5), (r * 1.1, h + .5), (r * .8, h + .4)], n, C(first('trim'))), 40))
    for j in range(rows):
        z = lerp(h * .16, h * .80, j / max(1, rows - 1)); rr = np.interp(z / h, [0, 1], [r * 1.0, r * .90])
        for i in range(wins): L.append(round_win(rr + .02, z, a0 + i * 360 / wins + j * 35, w, wh, n=2, bars=(0, 0), sill=False, f=.18, d=.2, a=.06))
    b = bell(r * 1.42, rh, kind, tile=tile, fin=rh * .24, seed=seed, sheet=True, finr=.12 + rh * .012, thick=.12); L.append(at(b, (0, 0, h + .3))); return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def ruin_ring(s, c, r, n, h, seed=0, cap=.55, k=1.0):
    """a ring of old columns, some broken, a lintel where two still stand"""
    g = rng(seed); L = []; H = [h if g.rand() < .62 else h * g.uniform(.25, .7) for _ in range(n)]; A = [i / n * TAU for i in range(n)]; P = [sit(s, c[0] + math.cos(a) * r, c[1] + math.sin(a) * r) for a in A]; z = max(p[2] for p in P)
    for p, hh, a in zip(P, H, A): L.append(at(crisp(turn([(1.15 * k, -2), (1.15 * k, .5), (.85 * k, .8), (.75 * k, hh * .5), (.7 * k, hh - .6), (1.05 * k, hh - .1), (1.05 * k, hh)] if hh == h else [(1.15 * k, -2), (1.15 * k, .5), (.85 * k, .8), (.78 * k, hh * .6), (.72 * k, hh), (.0, hh + .5)], 8, pick(g, ST['stone'])), 45), (p[0], p[1], z if hh == h else p[2])))
    for i in range(n):
        j = (i + 1) % n
        if H[i] == h and H[j] == h: L.append(bar(V(P[i][0], P[i][1], z + h + .5), V(P[j][0], P[j][1], z + h + .5), 1.5 * k, 1.1 * k, pick(g, ST['stone']), (0, 0, 1)))
    return fuse(L)
def scatter(s, n, r0, r1, seed, no=()):
    g = rng(seed); O = []; tr = 0
    while len(O) < n and tr < 3000:
        tr += 1; a, r = g.uniform(0, TAU), math.sqrt(g.uniform(r0 ** 2, r1 ** 2)); x, y = math.cos(a) * r, math.sin(a) * r; p = sit(s, x, y); q = [sit(s, x + dx, y + dy)[2] for dx, dy in ((4, 0), (-4, 0), (0, 4), (0, -4))]
        if p[2] == 0 or min(q) < p[2] - 4 or min(q) == 0 or any(math.hypot(x - o[0], y - o[1]) < o[2] for o in no) or any(math.hypot(x - o[0], y - o[1]) < 6 for o in O): continue
        O.append(p)
    return O
def under(s, n, seed, deep, h=(5, 13), m=4):
    """crystals that grow out of the rock beneath"""
    g = rng(seed); L = []; P, N = s.p, s.n; ok = np.nonzero((P[:, 2] < -deep * .12) & (P[:, 2] > -deep * .8) & (N[:, 2] < .1))[0]
    for i in g.choice(ok, n, False): L.append(spikes(P[i] - N[i] * 1.0, g.uniform(*h), m, int(i) % 997, edge=0, d=unit(N[i] + [0, 0, -.6]), cols=(('#7a3df0', '#28d8e8'), ('#c03fe0', '#ff9be8'))[g.randint(2)]))
    return fuse(L)
def isle_a():
    """the meadow: a great tree of light in its middle, a stream that falls over both ends"""
    s = isle([(0, 0, 52, 38), (-30, 10, 30, 24), (32, -12, 28, 22)], [(0, 0, 27, 78, 6, -3), (-28, 8, 15, 46, -22, 4), (30, -10, 14, 40, 26, -6), (10, 16, 13, 55, 8, 10), (-12, -16, 12, 36, -10, -12)], 1.7, 7500, 1); g = rng(1); L = [s]
    L += [brook(s, [(-46, 8), (-24, -8), (0, -14), (22, -8), (44, -16)], 3.0)]; a, b = rim(s, 171), rim(s, -20); L += [fall(a, 171, 62, 9, 1), fall(b, -20, 70, 10, 2)]
    L.append(at(fuse([trunk([(0, 0, 0), (1.5, 0, 9), (0, 1, 18)], [3.4, 2.2, 1.8], 9, '#7a5fb4', 3, sink=2), *[branch((0, 0, 14), (math.cos(q), math.sin(q), .5), 11, 1.2, '#7a5fb4', .3, i) for i, q in enumerate((.3, 2.2, 4.3))], tint_a(crown(canopy(34, 19, 'layers', 4, z=15), ('#1f7fb8', '#33c6e0', '#b8fff4'), 420, 3.2, 5, sides=8, round_=False, sway=.25), .62)]), sit(s, 2, 6)))
    L += [tree(p, g.uniform(8, 13), i) for i, p in enumerate(scatter(s, 11, 18, 60, 5, ((2, 6, 15),)))]; L.append(under(s, 7, 2, 78)); return L
def tint_a(s, a): s.a = np.minimum(s.a, a); return s
def isle_b():
    """the ruined temple: a ring of columns round a light, half the isle broken away"""
    look(**NIGHT); s = isle([(0, 0, 38, 34), (22, 12, 24, 20)], [(0, 0, 24, 62, -8, 2), (20, 10, 13, 44, 16, 8), (-16, -10, 11, 34, -16, -6), (4, -18, 10, 28, 2, -14)], 1.35, 6500, 2); g = rng(2); L = [s, ruin_ring(s, (0, 0), 17, 11, 13, 3), at(crisp(turn([(22, -2.5), (22, .25), (20.5, .3), (20.5, .7), (0, .75)], 22, '#c5b8fa'), 30), (0, 0, 0)), at(tint_a(hoop(12, .8, .3, 40, '#3fe0f0'), .05), (0, 0, .9)), at(sign(3, 9, .14, .1, '#3fe0f0', .05), (0, 4.5, .95), (-90, 0, 0)), spikes((0, 0, 6.5), 11, 1, 5, a=.35), at(spikes((0, 0, 0), 9, 1, 6, a=.35), (0, 0, 9.5), (180, 0, 0))]
    L += [fall(rim(s, 205), 205, 58, 8, 3)] + [tree(p, g.uniform(8, 12), i + 20) for i, p in enumerate(scatter(s, 8, 24, 44, 6))] + [under(s, 6, 3, 62)]
    for i in range(4): a = 60 + i * 23; L.append(at(shard_rock(6 + i * 1.5, i), (math.cos(math.radians(a)) * (52 + i * 4), math.sin(math.radians(a)) * (46 + i * 3), -10 + i * 6)))
    return L
def shard_rock(w, seed):
    """a small piece of floating land"""
    s = rock((w, w * .85, w * 1.1), seed, ROCK, 180, 8, .1, sink=.8, light=ROCK2); dye(s, '#4fd0a0', ss(.55, .75, s.n[:, 2])); return s
def isle_c():
    """the watch: a needle of rock with one tower, a winding stair of floating stones"""
    look(**NIGHT); s = isle([(0, 0, 28, 25), (-9, 5, 20, 17)], [(0, 0, 19, 104, 5, 3), (-8, 5, 11, 62, -9, 6), (8, -7, 9, 48, 9, -5)], 1.25, 5500, 3, strata=7); g = rng(3); L = [s, at(keep_tower(4.2, 25, 15, 3, 4, 3, 'bell', tile=1.5), (0, 0, -1)), at(keep_tower(2.3, 13, 8, 4, 2, 3, 'hat', tile=1.2, w=.8, wh=1.5), (6.2, 2.0, -1)), at(at(door(2.0, 3.6, '#5a2fb8', lamp=False, step=3), (0, -4.6, -.6)), (0, 0, 0))]
    for i in range(16): a = math.radians(-60 + i * 21); r = 25 + i * .8; L.append(at(rock((4.2, 3.4, 2.0), i, ROCK2, 60, 6, .1, sink=.5), (math.cos(a) * r, math.sin(a) * r, -1 - i * 2.4), (0, 0, i * 21)))
    L += [fall(rim(s, 200), 200, 74, 6, 4, 3)] + [tree(p, g.uniform(6, 10), i + 40, 'tall' if i % 2 else 'dome') for i, p in enumerate(scatter(s, 7, 11, 27, 8))] + [under(s, 7, 5, 100, (4, 10))]; return L
def isle_d():
    """the split one: an isle broken in two, held together by cracks of golden light like those of the Zite; stones float in the gap for who dares to step over; a small house with its lamp lit"""
    look(**NIGHT); s = isle([(-30, 0, 34, 28), (-44, -10, 22, 18)], [(-30, 0, 21, 66, -28, -2), (-46, -8, 12, 42, -46, -6), (-16, 8, 11, 38, -16, 6)], 1.5, 5000, 4); q = isle([(48, 8, 22, 19)], [(48, 8, 14, 52, 46, 9), (56, 2, 8, 30, 57, 3)], 1.4, 3000, 5); q.p[:, 2] += 6; g = rng(4); L = [s, q]
    for i in range(8): u = i / 7; q_ = rock((g.uniform(3.4, 5.2), g.uniform(3.2, 4.6), 2.6), 60 + i, ROCK, 90, 7, .12, light=ROCK2); dye(q_, '#57d8a0', ss(.6, .85, q_.n[:, 2]) * .8); L.append(at(q_, (lerp(-4, 30, u), 5 + 2.2 * math.sin(u * 7), lerp(-1.5, 4.5, u) + 1.6 * math.sin(u * 5 + 1)), (0, 0, i * 47)))
    for k in range(5):
        m = 8; T_ = np.linspace(0, 1, m); z0, z1 = -5 - k * 7.5, 1 - k * 5.5; Q = [V(lerp(-10 - k * 2.2, 37 + k * 1.6, t_), 4 + 7 * math.sin(k * 2.1) * (1 - t_) + g.uniform(-2, 2), lerp(z0, z1, t_) + (g.uniform(-2.6, 2.6) if 0 < i_ < m - 1 else 0)) for i_, t_ in enumerate(T_)]
        for c, d in zip(Q[:-1], Q[1:]): e = pipe([c, d], [.62 - k * .07, .5 - k * .06], 4, 1, '#ff9f28', ends=('tip', 'tip')); e.a = np.full(len(e.p), .10); L.append(e)
    r, z = gable(9, 8, 7, 1.0, 1.0, .5, 1.35, tile=1.5, seed=3, fin=2.4); h = fuse([body(9, 8, 6, -1), at(r, (0, 0, 5)), at(gablewall(9, z, .3), (0, -4, 5)), at(gablewall(9, z, .3), (0, 4, 5), (0, 0, 180)), at(door(1.9, 3.2, '#6a3fd0', step=1, lamp=True), (-1.6, -4, 0)), at(win(1.5, 2.2, bars=(1, 1), f=.2), (2.4, -4, 1.4)), at(win(1.4, 1.8, bars=(1, 1), f=.2), (0, -4, 6)), at(keep_tower(1.7, 9, 6, 5, 2, 3, 'hat', tile=1.0, w=.7, wh=1.3), (4.4, 1, -1))] + [at(win(1.4, 2.0, bars=(1, 1), f=.2), (sg * 4.5, 0, 1.6), (0, 0, 90 * sg)) for sg in (1, -1)]); L.append(at(h, sit(s, -36, -2), (0, 0, 20)))
    L += [fall(V(68, 9, 5), 8, 60, 7, 5, 3), fall(rim(s, 190, 30), 190, 50, 7, 6, 3)]; L += [tree(p, g.uniform(8, 13), i + 60) for i, p in enumerate(scatter(s, 9, 14, 66, 9, ((-36, -2, 12),)))]; L += [tree(sit(q, x, y), h, 70 + i) for i, (x, y, h) in enumerate(((50, 16, 11), (55, 4, 8), (46, 1, 9)))]; L += [under(s, 6, 6, 66), under(q, 3, 7, 46)]; return L
def isle_e():
    """the crystal crown: great crystals break up through the rock, an arch of stone round them"""
    s = isle([(0, 0, 44, 36), (-18, 14, 26, 20)], [(0, 0, 25, 58, 3, 2), (-22, 12, 14, 42, -22, 10), (22, -8, 13, 36, 22, -6), (2, -20, 10, 30, 2, -16)], 1.5, 6500, 6, grass=('#4a58d0', '#7a7cf0', '#d06ae0')); g = rng(6); L = [s]; c = (('#6a2ff0', '#28e8d0'), ('#b03fe8', '#ffa0ec'), ('#2f6af0', '#8ff8ff'))
    L += [spikes((0, 4, -2), 50, 8, 3, cols=c[0], spread=.5, a=.5), spikes(sit(s, 22, -10), 26, 6, 4, cols=c[1], a=.5), spikes(sit(s, -26, 14), 22, 6, 5, cols=c[2], a=.5), spikes(sit(s, -14, -18), 13, 5, 7, cols=c[1], a=.5)]; L += [fall(rim(s, 250), 250, 50, 9, 7), fall(rim(s, 20), 20, 44, 7, 8, 3)]; L += [tree(p, g.uniform(6, 10), i + 81) for i, p in enumerate(scatter(s, 8, 20, 46, 10, ((22, -10, 10), (-26, 14, 10), (-14, -18, 7))))] + [under(s, 9, 8, 58, (6, 16))]; return L
def isle_castle():
    """the largest: a castle of seven towers on two terraces, its windows still lit, its gate open to a stair that ends in the air"""
    look(**NIGHT); s = isle([(0, 0, 76, 60), (-44, 14, 38, 32), (46, -12, 36, 32)], [(0, 0, 38, 128, 8, 0), (-40, 10, 22, 76, -34, 6), (42, -10, 20, 66, 38, -8), (12, 26, 18, 88, 10, 18), (-14, -28, 17, 60, -12, -22), (60, 0, 9, 34, 62, 0)], 2.3, 6400, 7, strata=8); g = rng(7); L = [s]
    def tw(x, y, r, h, rh, sd, kind='bell', z=0, **k): L.append(at(keep_tower(r, h, rh, sd, tile=3.9, n=10, w=1.3, wh=2.7, kind=kind, **{**dict(rows=3, wins=3), **k}), (x, y, z)))
    # the terraces, the keep, its towers
    L += [at(crisp(turn([(33, -8), (33, 3.6), (34, 3.8), (34, 4.6), (31.5, 4.7), (0, 4.7)], 14, C('#a498ee')), 30), (0, 8, 0), (0, 0, 13)), at(crisp(turn([(22, 0), (22, 9.5), (22.8, 9.8), (22.8, 10.6), (0, 10.7)], 12, C('#b3a6f2')), 30), (0, 12, 0))]
    L += [body(20, 16, 24, 10, taper=.94, c=(0, 13)), at(band(20, 16, 33, 1.0, .7), (0, 13, 0)), at(bell(16.2, 15, [(0, 1), (.08, .80), (.22, .56), (.42, .34), (.68, .14), (1.0, -.02)], sides=4, tile=3.3, fin=5, seed=2, nmin=8, finr=.5, thick=.18), (0, 13, 34), (0, 0, 0), (1.0, .82, 1))]
    for sg in (1, -1):
        for i in range(3): L += [at(win(1.6, 4.4, n=2, bars=(0, 1), f=.3, d=.3, a=.06, sill=False), (x, 13 - 8.0 * .99, z)) for x, z in ((-6 + i * 6, 25.5),)] if sg > 0 else [at(win(1.6, 4.4, n=2, bars=(0, 1), f=.3, d=.3, a=.06, sill=False), (sg2 * 9.9, 8 + i * 5, 18), (0, 0, 90 * sg2)) for sg2 in (1, -1)]
    a = np.linspace(0, TAU, 13)[:-1]; o = np.stack([np.sin(a) * 3.4, np.cos(a) * 3.4 + 3.4], 1); L += [at(fuse([frame(np.concatenate([o, o[:1]]), .6, .5), pane(o, stained=('#ff8fc0', '#5fc8ff', '#ffd84a', '#b07aff'), a=.06, y=-.1)]), (0, 5.05, 16.2))]
    tw(0, 24, 6.0, 52, 24, 1, z=4, rows=4); tw(-14, 6, 4.4, 34, 18, 2, z=4); tw(14, 6, 4.4, 40, 19, 3, z=4); tw(-24, 20, 3.8, 26, 15, 4, 'bell', 0); tw(25, 22, 4.0, 30, 16, 5, 'bell', 0); tw(-9, 27, 3.0, 44, 15, 6, 'hat', 4, rows=4); tw(10, 28, 2.8, 36, 13, 7, 'hat', 4)
    # the wall below and its gate
    W = [(-52, 2), (-40, -22), (-13, -36), (13, -36), (38, -30), (54, -8)]
    for (x0, y0), (x1, y1) in zip(W[:-1], W[1:]):
        if (x0, x1) == (-13, 13): continue
        p, q = V(x0, y0, 0), V(x1, y1, 0); l = np.linalg.norm(q - p); m = at(fuse([block((l, 2.6, 13), (0, 0, -5), 'wall'), block((l, 3.4, .8), (0, 0, 7.2), 'trim')] + [block((1.7, .9, 1.5), (-l / 2 + 1.6 + i * 3.2, -1.2, 8), 'trim', (.8, .9)) for i in range(int(l / 3.2))]), (p + q) / 2, (0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0)))); L.append(m)
    for i, (x, y) in enumerate(W): tw(x, y, 3.0 if abs(x) > 20 else 3.6, 14 if abs(x) > 20 else 20, 10 if abs(x) > 20 else 13, 10 + i, 'bell', -3 if abs(x) > 20 else -2, rows=2)
    L += [at(wallarch(26, 13, 4, 8, 10, 'point', '#b3a6f2'), (0, -38, 0)), at(frame(archline(8, 10, 7, 'point'), .9, .7), (0, -38, 0)), at(block((27, 5, 1.0), (0, -36, 13), 'trim'), (0, 0, 0)), at(tint_a(hoop(3.0, .5, .4, 24, '#ffb52a'), .05), (0, -38.4, 14.0 + 3.2), (90, 0, 0))]
    st = [block((8.5 - i * .25, 2.4, 1.0), (0, -42.5 - i * 2.4, -1.0 - i * .9), pick(g, ST['stone'])) for i in range(9)]; L += st
    L += [fall(rim(s, 185, 40), 185, 96, 13, 11, 4), fall(rim(s, -8, 40), -8, 84, 12, 12, 4), fall(rim(s, 238, 30), 238, 70, 8, 13, 3)] ; L += [tree(p, g.uniform(9, 15), i + 100) for i, p in enumerate(scatter(s, 9, 38, 86, 11, ((0, -50, 14), (0, 12, 34), (0, -20, 10))))]; L += [under(s, 8, 9, 128, (9, 22), 4)]; return L
# ---------------------------------------------------------------- the far peaks
def peak(name, W, D, P, seed, snow, tris=9000, lean_=(0, 0), crys=(), n=(100, 84), floor=-14):
    """a mountain out of tents: P [(x, y, height, slope, ridges)], each falls away in broad planes; snow: above this height; crys: [(angle, how far out, size)]"""
    g = rng(seed); X, Y = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing='ij'); X = X + g.uniform(-.35, .35, X.shape) * 2 / n[0]; Y = Y + g.uniform(-.35, .35, X.shape) * 2 / n[1]; x, y = X * W / 2, Y * D / 2; H = np.full(x.shape, -40.0)
    for i, (px, py, h, sl, m) in enumerate(P):
        a = np.arctan2(y - py, x - px); r = np.hypot(x - px, y - py); A = (np.arange(m) + g.uniform(-.28, .28, m)) / m * TAU; K = np.empty(2 * m); K[0::2] = g.uniform(.72, 1.0, m); K[1::2] = g.uniform(1.25, 1.75, m); AA = np.empty(2 * m); AA[0::2] = A; AA[1::2] = (A + np.roll(np.concatenate([A]), -1) + (np.arange(m) == m - 1) * TAU) / 2; k = np.interp(a % TAU, np.concatenate([[AA[-1] - TAU], AA, [AA[0] + TAU]]), np.concatenate([[K[-1]], K, [K[0]]])) if AA[0] >= 0 else np.interp((a - AA[0]) % TAU, np.concatenate([AA - AA[0], [TAU]]), np.concatenate([K, [K[0]]]))
        z = h - sl * k * r * (1 - .28 * np.clip(r / (h / sl), 0, 1)); H = np.maximum(H, z)
    f = 1 / 34; H += 16 * (np.abs(fbm(x * f + seed, y * f, .5) - .5) * -4 + .9) * ss(0, 70, H + 14) + 7 * (noise(x / 13 + seed, y / 13, 1) - .5) * ss(-10, 50, H); e = 1 - (np.abs(X) ** 3.2 + np.abs(Y) ** 3.2) ** (1 / 3.2); H = np.where(e < .001, floor, np.maximum(H * ss(0, .30, e + .02) + floor * (1 - ss(0, .30, e + .02)), floor))
    p = np.stack([x + lean_[0] * np.clip(H, 0, None) ** 1.5 / max(q[2] for q in P) ** .5, y + lean_[1] * np.clip(H, 0, None), H], -1).reshape(-1, 3); i, k = np.meshgrid(np.arange(n[0] - 1), np.arange(n[1] - 1), indexing='ij'); q = (i * n[1] + k).ravel(); T3 = np.concatenate([np.stack([q, q + n[1], q + n[1] + 1], 1), np.stack([q, q + n[1] + 1, q + 1], 1)]); s = Skin(p, T3[(e.ravel()[T3] > .001).any(1)]).thin(tris); s = crisp(s, 26); z, N = s.p[:, 2], s.n; top = max(q[2] for q in P)
    s.paint(C('#8272d0')); v = noise(np.round(N[:, 0] * 2.2) * 2.1 + seed, np.round(N[:, 1] * 2.2) * 2.7, np.round(N[:, 2] * 3) * 3.3); dye(s, '#b39cf2', ss(.5, .85, v) * .8); dye(s, '#5a4ab0', ss(.45, .15, v) * .7); dye(s, '#e09ad8', ss(.55, .9, N @ unit((.6, -.4, .5))) * .35)
    w = noise(s.p[:, 0] / 22 + seed, s.p[:, 1] / 22, 4.0); line = snow + 34 * (w - .5) * 2; dye(s, '#5fae9a', ss(.55, .8, N[:, 2]) * ss(snow * .55, snow * .25, z) * .8); dye(s, mix(np.broadcast_to(C('#cfe0ff'), s.p.shape), np.broadcast_to(C('#ffffff'), s.p.shape), ss(.3, .8, N[:, 2])), ss(line - 8, line + 12, z) * ss(.30, .52, N[:, 2] + .25 * ss(.6 * top, top, z))); dye(s, '#a9c4f4', ss(snow * .5, -6, z) * .62)
    L = [s]
    for j, (a, far, h) in enumerate(crys):
        t = math.radians(a); d = np.abs(((np.degrees(np.arctan2(s.p[:, 1], s.p[:, 0])) - a + 180) % 360) - 180); i = np.argmin(d * 2.0 + np.abs(np.hypot(s.p[:, 0], s.p[:, 1]) - far) * 1.0); L.append(spikes(s.p[i] - N[i] * h * .05, h, 6, seed * 7 + j, d=unit(N[i] * .8 + [0, 0, .8]), cols=(('#7a3df0', '#ff8fe0'), ('#2f6af0', '#6ff8ff'))[j % 2], a=.45))
    done(T + name, [fuse(L)], ground=None, ao=.5, edge=.7, low=.15, check=False, brush=.7)
def cloudy(P, vox, tris, seed, flat=-6, lump=2.0):
    """a heap of cloud: P [(x, y, z, r)]; flat below"""
    g = rng(seed + 50); P = list(P) + [(x + math.cos(a) * c * r * .92, y + math.sin(a) * c * r * .92, z + s_ * r * .80, r * g.uniform(.28, .44)) for x, y, z, r in P if r > 12 for a, s_ in zip(g.uniform(0, TAU, 7), g.uniform(-.25, .95, 7)) for c in (math.sqrt(1 - s_ ** 2),)]; P = np.array(P, float); lo, hi = (P[:, :3] - P[:, 3:]).min(0) - 6, (P[:, :3] + P[:, 3:]).max(0) + 6; lo[2] = max(lo[2], flat - 8); f = Field(lo, hi, vox)
    for x, y, z, r in P: f.ell((x, y, z), (r, r, r * .88), 1.6)
    f.push(lambda X, Y, Z: lump * (fbm(X / 11 + seed, Y / 11, Z / 11) - .5) * 2); Z = f.grid()[3]; f.d = -smin(-f.d, -(flat - Z), 6.0).astype(f.d.dtype); s = f.mesh(tris); s.relax(2, .4); s.normals(); z = s.p[:, 2]; t = (z - z.min()) / np.ptp(z); s.c = unlab(np.stack([np.interp(t * .7 + .3 * (s.n[:, 2] * .5 + .5), [0, .3, .55, .8, 1], [lab(C(c))[i] for c in ('#8f8ae8', '#c0a8f8', '#ffc4e4', '#ffe9d8', '#ffffff')]) for i in range(3)], 1)); s.a[:] = .80; return s
def moon():
    """a great moon for the sky, 100 m across, its face to the front; whoever looks long sees a hare in it"""
    m, n = 56, 128; R_ = 50; p, c = [(0, -9.0, 0)], []; 
    for i in range(1, m + 1):
        t = i / m * math.pi / 2 * .985
        for j in range(n): a = j / n * TAU + (i % 2) * TAU / n / 2; p.append((math.sin(t) * R_ * math.cos(a), -9.0 * math.cos(t), math.sin(t) * R_ * math.sin(a)))
    p.append((0, 1.5, 0)); f = [(0, 1 + (j + 1) % n, 1 + j) for j in range(n)]
    for i in range(m - 1):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; f += [(a, b, b + n), (a, b + n, a + n)]
    f += [(1 + (m - 1) * n + j, 1 + (m - 1) * n + (j + 1) % n, len(p) - 1) for j in range(n)]; s = outside(Skin(np.array(p), f)); x, z = s.p[:, 0], s.p[:, 2]; r = np.hypot(x, z) / R_; g = rng(3); s.paint(C('#fff2cf')); dye(s, '#e6d2ff', ss(.35, 1.0, r + .25 * (fbm(x / 22, z / 22, 1) - .5)) * .8); dye(s, '#ffffff', ss(.75, .2, np.hypot(x + 14, z - 16) / R_) * .6)
    e = lambda cx, cz, rx, rz, t=0: ((((x - cx) * math.cos(t) + (z - cz) * math.sin(t)) / rx) ** 2 + ((-(x - cx) * math.sin(t) + (z - cz) * math.cos(t)) / rz) ** 2) ** .5 - 1
    h = np.minimum.reduce([e(4, -10, 17, 13, .15), e(-13, 5, 9, 7.6, .2), e(-6, 20, 3.6, 11, .30), e(-15, 21, 3.4, 11, -.12) * 1.0, e(20, -5, 5, 5), e(-8, -21, 7, 4, 0), e(14, -21, 8, 4.2, 0)]) + .22 * (noise(x / 3, z / 3, 5) - .5); dye(s, '#a78ce8', ss(.10, -.10, h) * .75)
    for _ in range(26):
        a, q, k = g.uniform(0, TAU), 50 * math.sqrt(g.uniform(0, .85)), g.choice([2.2, 3.2, 5.5], p=[.5, .35, .15]); d = np.hypot(x - math.cos(a) * q, z - math.sin(a) * q) / k; dye(s, '#bda4ec', ss(1.0, .7, d) * .55); dye(s, '#ffffff', ss(.25, .0, np.abs(d - 1.08)) * .6)
    s.a[:] = 0; s.c = np.clip(np.where(s.c <= .04045, s.c / 12.92, ((s.c + .055) / 1.055) ** 2.4) / 1.85, 0, 1); s.c = np.where(s.c <= .0031308, s.c * 12.92, 1.055 * s.c ** (1 / 2.4) - .055); b = tint_a(hoop(53.5, 1.2, .8, 96, '#8a6af0'), .1); b = at(b, (0, 1.0, 0), (90, 0, 0)); s = fuse([s, b]); s.normals() if s.n is None else None; path = os.path.join(args()[0], T + 'moon.glb'); os.makedirs(os.path.dirname(path), exist_ok=True); still(path, s)
def mountain_a(): peak('mountain_a', 260, 220, [(0, 0, 215, 1.75, 5), (44, 24, 118, 1.35, 5), (-52, -16, 96, 1.2, 6), (18, -48, 70, 1.1, 5)], 11, 98, lean_=(.10, 0), crys=((-70, 62, 26), (-120, 80, 18), (20, 84, 16)))
def mountain_b(): peak('mountain_b', 320, 230, [(-58, 0, 178, 1.5, 5), (50, 10, 206, 1.65, 6), (0, -30, 92, 1.1, 5), (112, 0, 82, 1.2, 5), (-116, 8, 70, 1.1, 5)], 12, 90, crys=((-85, 44, 30), (-40, 92, 18)))
def mountain_c(): peak('mountain_c', 400, 200, [(-140, 6, 104, 1.5, 5), (-92, -4, 142, 1.7, 5), (-46, 8, 122, 1.8, 4), (4, 0, 172, 1.8, 5), (52, 6, 134, 1.8, 5), (96, -6, 152, 1.7, 5), (144, 4, 92, 1.4, 5)], 13, 80, crys=((-100, 60, 22), (-20, 100, 18), (200, 110, 16)), n=(124, 66))
def mountain_d(): peak('mountain_d', 300, 280, [(math.cos(q) * 62, math.sin(q) * 56, h, 1.7, 5) for q, h in ((.2, 168), (1.25, 196), (2.3, 150), (3.3, 184), (4.25, 96), (5.3, 128))], 14, 88, crys=((-95, 6, 120), (-60, 92, 20), (-130, 96, 22)))
def mountain_e(): peak('mountain_e', 220, 200, [(-10, 0, 190, 2.0, 4), (22, 10, 130, 1.7, 5), (-40, 20, 84, 1.3, 5), (30, -40, 62, 1.1, 5)], 15, 84, lean_=(.42, 0), crys=((-80, 50, 24), (-150, 70, 14)), n=(92, 84))
def cloud_isle_a():
    P = [(0, 0, 10, 30), (-34, 4, 4, 22), (36, -4, 5, 23), (-14, -12, 24, 20), (14, 6, 34, 21), (-4, 8, 46, 13), (62, 0, 0, 13), (-60, 2, -1, 13), (22, -20, 8, 16), (-22, -20, 6, 15), (44, 12, 14, 14)]; c = cloudy(P, 1.7, 7000, 1); look(**NIGHT); done(T + 'cloud_isle_a', [c], ground=None, ao=.45, low=.2, edge=.2, brush=.3, check=False)
def cloud_isle_b():
    P = [(0, 0, -2, 27), (-32, 2, -4, 18), (30, 0, -4, 20), (54, 4, -6, 12), (-54, 0, -6, 11), (-12, -16, 0, 15), (16, -16, 0, 14), (-20, 12, 6, 14)]; c = cloudy(P, 1.5, 5500, 2, -14); look(**NIGHT); s = rock((34, 28, 16), 5, ROCK, 500, 11, .1, sink=.72, light=ROCK2); dye(s, '#4fd0a0', ss(.45, .7, s.n[:, 2])); s.p += [2, -2, 25.5]; top = s.p[:, 2].max(); L = [c, s] + [tree((2 + x, -2 + y, top - 2.0), h, i + 200) for i, (x, y, h) in enumerate(((-8, 3, 11), (8, 4, 9), (-3, -7, 7)))] + [at(keep_tower(2.2, 14, 9, 7, 2, 3, 'bell', tile=1.3), (3, -1, top - 3))]; done(T + 'cloud_isle_b', L, ground=None, ao=.55, low=.2, edge=.3, brush=.3, check=False)
ALL = 'isle_a isle_b isle_c isle_d isle_e isle_castle mountain_a mountain_b mountain_c mountain_d mountain_e cloud_isle_a cloud_isle_b moon'.split()
def make(n):
    look(**NIGHT); L = globals()[n]()
    if n.startswith('isle'): done(T + n, L, ground=None, ao=.75, low=.25, check=False, reach=9)
if __name__ == '__main__':
    import go; go.run('land', args()[1:])
