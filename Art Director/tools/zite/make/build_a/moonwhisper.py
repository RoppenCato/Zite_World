"""The deep of Moonwhisper: the moon well, the Silk Cathedral of the spiders, and Hollow Heart, the husk of the oldest tree. Blue, silver and violet; eerie, but beautiful."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from craft import _nrm
from sunblossom import hit, puddle
FL = ('#b8d8ff', 'white', 'lilac', '#8ff0ff'); DEAD = '#7a70a8'; SILK = '#eaf0ff'; GLASS = ('#5f8dff', '#b06af5', '#3fd8e8', '#ff8fd8', '#7a5cf0', '#8ff0ff'); LEAF = ('#1f7a8c', '#5fd0d8')
def moonflower(p, r=.22, seed=0): return blooms([p], r, ('#7fa8f0',), seed, (0, -.5, 1), heart='#ffd86a', cup=.5, a=.7, n=7)
@make('moon_well')
def _():
    """a round basin on two steps, a crescent standing over it, water like moonlight"""
    n = 24; L = [crisp(turn([(3.0, -1.0), (3.0, .16), (2.94, .22), (2.42, .22), (2.40, .38), (2.34, .44), (1.9, .44)], n, '#a8a4dc', bump=lambda A, z: .010 * np.sin(A * 12)), 35), crisp(turn([(1.92, .40), (1.78, .55), (1.72, .85), (1.86, 1.05), (1.98, 1.10), (1.98, 1.20), (1.88, 1.25), (1.62, 1.25), (1.56, 1.18), (1.56, .8)], n, '#b4aee4'), 35)]
    for s in L: q = noise(s.p[:, 0] * 1.4, s.p[:, 1] * 1.4, s.p[:, 2] * 1.4); dye(s, '#8a80cc', ss(.5, .75, q) * .6); s.normals(); dye(s, '#5fb0a8', ss(.5, .9, s.n[:, 2] + (q - .5) * 1.6) * ss(1.0, .3, s.p[:, 2]) * .6)
    w = turn([(1.60, 1.08), (1.2, 1.10), (.6, 1.11), (0, 1.115)], n, '#2f6fd8'); rr = np.hypot(w.p[:, 0], w.p[:, 1]); a = np.arctan2(w.p[:, 1], w.p[:, 0]); dye(w, '#7fc8ff', ss(.35, 1, np.sin(rr * 5 - a * 2) * .5 + .5) * .7); w.a[:] = .42; L += [w] + [glow(at(turn([(r, 0), (r + .05, .010), (r - .04, .014)], 20, '#a8e4ff'), (.25, -.15, 1.115)), None, .5) for r in (.30, .68)]
    L += [glow(ball((.25, -.15, 1.13), (.20, .20, .02), '#ffe48a', 12, 4), None, .35)] + [at(rune(i * 3, .30, .15, 'cyan', .15, .03), (math.sin(i / 10 * TAU) * 1.79, -math.cos(i / 10 * TAU) * 1.79, .74), (0, 0, i * 36)) for i in range(10)]
    t = np.linspace(-2.2, 2.2, 15); mo = np.concatenate([np.stack([np.sin(t) * 0 - np.cos(t), np.sin(t)], 1), np.stack([-np.cos(t[::-1]) * .70 + .42, np.sin(t[::-1]) * .78], 1)[1:-1]]); m = slab(mo[::-1] * .95 if 0 else mo * .95, .22, .06, '#ffc84a'); 
    L += put([glow(m, None, .55)], (.12, 1.95, 2.30), (0, 14, 0)) + [crisp(box((.75, .5, 1.1), .08, '#a8a4dc', at_=(-.28, 1.98, .95), top=.8), 40)]
    L += [at(gem(h, r, 6, c, .42, seed=i, a=.3, foot=.15), (math.cos(a) * 2.62, math.sin(a) * 2.62, .20), (math.sin(a) * -12, math.cos(a) * 12, 0)) for i, (a, h, r, c) in enumerate(((.5, .85, .16, '#7a9cff'), (.75, .5, .11, '#b48cff'), (2.5, .95, .17, '#5fd8ff'), (2.75, .55, .12, '#b48cff'), (4.0, .5, .11, '#7a9cff'), (5.5, .6, .13, '#5fd8ff')))] + [moonflower((math.cos(a) * r, math.sin(a) * r, z), .20, i) for i, (a, r, z) in enumerate(((3.7, 2.7, .42), (3.9, 2.85, .34), (5.7, 2.75, .40), (5.9, 2.85, .30), (1.4, 2.8, .36)))] + [fern_((math.cos(a) * 3.0, math.sin(a) * 3.0, -.02), .55, 6, i, LEAF, .7) for i, a in enumerate((3.8, 5.8, 1.5, 2.6))] + [at(snail('#8ab4ff', 1.8), (-1.2, -1.45, 1.24), (0, 0, 60))]; return done(L, reach=.6)
def strand(a, b, sag=.3, r=.03, n=7, a_=.6): s = pipe(sagline(a, b, sag, n), r, 4, n + 1, SILK, ends=(None, None)); s.a[:] = a_; return s
def webglass(c, R_, rings, spokes, seed=0, shape=None, y=0.0, a=.38, thread=.035, fill=.75, cols=GLASS):
    """a web in the x-z plane round c, its fields filled like stained glass; shape(angle) says how far each spoke reaches (1 = R_)"""
    g = rng(seed); A = (np.arange(spokes) + g.uniform(-.18, .18, spokes)) / spokes * TAU; reach = np.array([(shape(q) if shape else 1.0) * R_ for q in A]); T = np.linspace(.12, 1, rings + 1); P = np.array([[(c[0] + math.cos(q) * l * t, y, c[1] + math.sin(q) * l * t) for t in T] for q, l in zip(A, reach)]); L = []
    for i in range(spokes):
        j = (i + 1) % spokes; e = strand((c[0], y, c[1]), P[i, -1], .0, thread, 2); L.append(e)
        for k in range(rings):
            m = lambda t: P[i, t] * .5 + P[j, t] * .5 + (V(c[0], y, c[1]) - P[i, t] * .5 - P[j, t] * .5) * .10
            L.append(pipe([P[i, k + 1], m(k + 1), P[j, k + 1]], thread * .8, 3, 2, SILK, ends=(None, None))); L[-1].a[:] = .6
            if g.rand() < fill:
                col = C(cols[int(g.randint(len(cols)) if g.rand() < .45 else (k + i) % len(cols))]); q = np.array([P[i, k], m(k), P[j, k], P[j, k + 1], m(k + 1), P[i, k + 1]]); mid = q.mean(0)
                for sy, od in ((-.012, 1), (.012, -1)): s = Skin(np.concatenate([q, [mid]]) + [0, sy, 0], np.array([(b, (b + 1) % 6, 6)[::od] for b in range(6)])); v = np.cross(s.p[s.f[0, 1]] - s.p[s.f[0, 0]], s.p[s.f[0, 2]] - s.p[s.f[0, 0]])[1] * sy; s.f = s.f if v > 0 else s.f[:, ::-1]; s.paint(col); dye(s, 'white', (np.arange(7) == 6) * .25); s.a[:] = a; L.append(s)
    return L
def cocoon(p, h=1.2, r=.38, seed=0, col=SILK):
    s = turn([(0, 0), (r * .6, -h * .08), (r, -h * .42), (r * .85, -h * .75), (r * .3, -h * .97), (0, -h)], 11, col, bump=lambda A, z: .07 * np.sin(z / h * 34 + A * 2)); s.a[:] = .75; dye(s, '#b8a8f0', ss(.5, .8, noise(s.p[:, 0] * 5, s.p[:, 1] * 5, s.p[:, 2] * 9 + seed)) * .6); return [at(s, p), strand(np.asarray(p) + [0, 0, 1.2], p, 0, .035, 2)]
def deadtree(P, r, seed, extra, roots=6, reach=2.2, tris=2300): return grown(P, r, roots, reach, seed, DEAD, tris, .20, '#4f8f9a', ridge_=.12, extra=extra, rr=(.55, .22), z0=1.0, down=1.2, light='#b0a8e0')
@make('web_arch')
def _():
    """the Silk Cathedral: two dead trees leaning together, the webs between them like stained glass"""
    L = [deadtree([(-4.7, 0, 0), (-4.8, 0, 4), (-4.2, 0, 8), (-2.4, 0, 11.4)], [1.35, 1.0, .8, .45], 3, [([(-2.6, 0, 11.0), (-1.0, 0, 12.6), (.6, .1, 13.2)], [.45, .28, .08]), ([(-4.5, 0, 6.8), (-6.2, .2, 8.8), (-7.0, 0, 11.0), (-6.5, 0, 12.4)], [.55, .36, .20, .07]), ([(-4.8, 0, 4.6), (-6.6, -.3, 5.8), (-7.5, -.4, 7.4)], [.42, .24, .07])]), deadtree([(4.8, 0, 0), (4.7, 0, 3.6), (4.4, 0, 7.6), (2.8, 0, 11.0)], [1.45, 1.05, .82, .45], 7, [([(3.0, 0, 10.6), (1.5, 0, 12.2), (-.2, -.1, 12.9)], [.45, .28, .08]), ([(4.5, 0, 7.2), (6.3, .1, 9.0), (6.9, .2, 11.4), (6.2, .2, 13.2)], [.55, .36, .20, .07]), ([(4.8, 0, 4.0), (6.7, -.2, 5.0), (7.6, -.3, 4.7)], [.40, .22, .07])])]
    for t in L: pass
    # the great rose window above the way (the way itself stays free to 6.6 m)
    sh = lambda q: 1.0 + .10 * math.sin(q * 3) - .16 * max(0, -math.sin(q)); L += webglass((0, 9.35), 3.1, 5, 14, 3, sh, 0, .36) + [glow(at(ball((0, 0, 0), (.30, .12, .30), '#fff4d0', 10, 6), (0, 0, 9.35)), None, .25)]
    L += webglass((-6.35, 7.2), 1.45, 3, 9, 5, None, .1, .42, .03, .7) + webglass((6.2, 6.7), 1.40, 3, 9, 6, None, .1, .42, .03, .7)
    for i in range(8): t = i / 7; x = -3.4 + 6.8 * t; L.append(strand((x * 1.10, -.1, 7.3 + 1.0 * (1 - (2 * t - 1) ** 2) * -.25), (x * .55, -.05, 8.0), .1, .03, 3))
    L += [strand((-3.75, -.2, 6.9), (3.75, -.2, 6.9), .28, .045, 9), strand((-4.0, -.7, 5.0), (-6.9, -1.0, .2), .3, .035, 5), strand((4.0, -.7, 5.2), (6.9, -1.1, .2), .3, .035, 5), strand((-4.6, .8, 6.0), (-6.4, 1.8, .2), .3, .035, 5), strand((4.6, .8, 6.0), (6.6, 1.7, .2), .3, .035, 5)]
    dew = [(x, -.22, 6.9 - .28 * 4 * t * (1 - t)) for t, x in ((q, -3.75 + 7.5 * q) for q in np.linspace(.08, .92, 12))]; L += [glow(ball(np.array(p) - [0, 0, .08], .075, '#8ff0ff', 6, 4), None, .2) for p in dew] + cocoon((-6.55, -.2, 5.7), 1.5, .42, 1) + cocoon((6.9, -.3, 4.4), 1.2, .36, 2) + cocoon((-7.3, -.3, 6.9), .9, .28, 3)
    for s_, z in ((-1, 2.6), (1, 3.1)): L += [glow(ball((s_ * 4.4 + dx, -1.0 + abs(dx) * .4, z + dz), (.075, .05, .10), '#8ff0ff', 6, 4), None, .15) for dx, dz in ((-.14, 0), (.14, 0), (-.28, .16), (.28, .16))]      # someone looks out of the bark
    L += [fern_((x, y, 0), k, 7, i, LEAF, .7) for i, (x, y, k) in enumerate(((-3.1, -1.6, .9), (3.3, -1.8, 1.0), (-6.4, -1.8, .8), (6.6, -1.4, .8)))] + [at(mushroom(h, r, '#7a8cff', 'cream', 'white', a=.4, seed=i), (x, y, 0)) for i, (x, y, h, r) in enumerate(((-3.4, -2.0, .8, .38), (-3.8, -2.3, .5, .25), (6.0, -2.0, .7, .33)))]; return done(L, reach=1.8, rays=10)
@make('web_pillar')
def _():
    t = deadtree([(0, 0, 0), (.15, 0, 4), (-.15, .1, 8), (.1, 0, 12.2)], [.95, .72, .60, .34], 5, [([(-.1, .1, 8.6), (-1.1, .2, 10.2), (-1.5, .1, 11.7)], [.34, .20, .06]), ([(0, 0, 9.4), (1.0, -.1, 10.8), (1.5, 0, 12.6)], [.32, .18, .05]), ([(.1, 0, 5.6), (1.1, -.3, 6.6), (1.6, -.3, 7.6)], [.28, .15, .05])], 6, 1.6, 1900); T = tree_of(t); L = [t]; g = rng(4)
    for k in range(6):      # broad bands of silk wound about it, each a soft ribbon
        z0 = 1.1 + k * 1.45; n = 26; P = []
        for i in range(n): a = i / (n - 1) * TAU * 1.35 + k * 1.7; z = z0 + i / (n - 1) * 1.55 * (1 if k % 2 else .8); p = hit(T, (math.cos(a) * 9, math.sin(a) * 9, z), (-math.cos(a), -math.sin(a), 0)); P.append((p if p is not None else V(0, 0, z)) + V(math.cos(a), math.sin(a), 0) * .07)
        P = np.array(P); w = .52 + .16 * (k % 2); m_ = len(P); t_ = np.linspace(0, 1, m_); wd = w * (.35 + .65 * np.sin(math.pi * np.clip(t_ * 1.0, .02, .98)) ** .5); N_ = []
        for dz in (-1, -.33, .33, 1):
            row_ = []
            for q, h_ in zip(P, wd): d_ = unit(V(q[0], q[1], 0)); z_ = q[2] + dz * h_; e_ = hit(T, d_ * 9 + [0, 0, z_], -d_); row_.append((e_ if e_ is not None else V(d_[0] * .5, d_[1] * .5, z_)) + d_ * (.10 if abs(dz) < .5 else .035))
            N_.append(row_)
        s = cloth(np.array(N_), SILK, .02); s.a[:] = .80; dye(s, '#a8a0f0', ss(.45, .70, noise(s.p[:, 0] * 1.5, s.p[:, 1] * 1.5, s.p[:, 2] * 7)) * .7); s.w[:] = 0; L.append(s)
    for i in range(12): a = i * 2.4; z0 = 3 + (i * 1.37) % 8; r1 = 1.75; L.append(strand(V(math.cos(a) * .7, math.sin(a) * .7, z0), V(math.cos(a) * r1, math.sin(a) * r1, .05 if i % 2 else z0 - 2.6 if i % 4 else .05), .25, .03, 5)) if i % 2 or i % 4 == 0 else None
    L += cocoon((1.45, -.35, 6.6), 1.35, .38, 2) + cocoon((-1.35, .1, 10.0), 1.0, .30, 3) + webglass((.95, 9.1), .95, 3, 8, 4, None, -.05, .42, .025, .7); L += [glow(ball((x, -.78 + abs(x) * .35, 3.4 + dz), (.07, .05, .09), '#8ff0ff', 6, 4), None, .15) for x, dz in ((-.12, 0), (.12, 0), (-.25, .14), (.25, .14))]
    L += [glow(at(ball((0, 0, 0), .07, '#8ff0ff', 6, 4), (math.cos(i * 2.1) * 1.25, math.sin(i * 2.1) * 1.25, 1.2 + i * .9)), None, .2) for i in range(5)] + [fern_((-1.2, -1.2, 0), .7, 6, 2, LEAF, .7), fern_((1.4, -.9, 0), .6, 6, 3, LEAF, .7)]; return done(L, reach=1.0, rays=10)
@make('eggs')
def _():
    """a nest of eggs that shine through: in the largest something small is asleep"""
    g = rng(6); L = []; E = [(0, .15, .0, .62, 1.75, '#8a7cff'), (-.82, -.30, 0, .48, 1.25, '#5fb8ff'), (.80, -.25, 0, .50, 1.35, '#c08cff'), (.10, -.95, 0, .40, .95, '#7ae4ff'), (-.62, .75, 0, .42, 1.1, '#c08cff'), (.75, .75, 0, .40, 1.0, '#8a7cff'), (-1.05, -.95, 0, .28, .62, '#7ae4ff'), (1.05, -.95, 0, .26, .58, '#ff9fe0')]
    for i, (x, y, z, r, h, c) in enumerate(E):
        c = tone(C(c), .80, 1.20); s = turn([(r * .55, -.10), (r * .92, h * .20), (r, h * .42), (r * .82, h * .70), (r * .45, h * .92), (0, h)], 14, c, bump=lambda A, z_: .02 * np.sin(A * 3)); t = s.p[:, 2] / h; dye(s, '#e0c8ff', np.exp(-((t - .45) / .20) ** 2) * ss(-.2, .9, -np.sin(np.arctan2(s.p[:, 1], s.p[:, 0]))) * .55); dye(s, tone(C(c), .75, 1.1), ss(.80, 1.0, t) * .6 + ss(.16, 0, t) * .6); s.a[:] = .55; L.append(at(s, (x, y, z), (g.uniform(-9, 9), g.uniform(-10, 10), 0))); L += [at(ball((0, 0, 0), (.05, .02, .05), tone(C(c), .7), 5, 3), (x + dx * r, y - r * .93, z + h * dz)) for dx, dz in ((-.30, .60), (.25, .68), (.32, .32))]
    d = '#5a48c0'; L += [ball((0, -.47, .80), (.17, .06, .15), d, 9, 6)] + [pipe([(s * .10, -.46, .84), (s * .30, -.44, 1.02), (s * .36, -.40, .74)], .022, 4, 4, d, ends=(None, None)) for s in (1, -1)] + [pipe([(s * .10, -.46, .78), (s * .28, -.44, .80), (s * .30, -.42, .54)], .022, 4, 4, d, ends=(None, None)) for s in (1, -1)] + [pipe([(s * .09, -.505, .82), (s * .06, -.51, .795), (s * .03, -.505, .82)], .009, 3, 3, 'white', ends=(None, None)) for s in (1, -1)]
    L += [strand((math.cos(a) * 1.45, math.sin(a) * 1.45, -.02), (math.cos(a) * .45 + .1, math.sin(a) * .45, .60 + .35 * math.sin(i * 2) ** 2), .10, .016, 5) for i, a in enumerate(np.arange(11) / 11 * TAU)] + [strand((math.cos(a) * 1.0, math.sin(a) * 1.0, .4), (math.cos(a + 1.1) * .95, math.sin(a + 1.1) * .95, .55), .10, .014, 4) for a in np.arange(9) / 9 * TAU] + [turn([(1.45, -.1), (1.35, .06), (.9, .14), (0, .16)], 16, '#9a98dc', bump=lambda A, z: .10 * np.sin(A * 5) + .06 * np.sin(A * 9))]; return done(L, reach=.5)
@make('hollow_tree')
def _():
    """Hollow Heart: the husk of the oldest tree. A wall of root and bark round an empty hall (r 13), a cleft to the front 9 wide and 14 high, blue light in its cracks, one bough still in leaf. Within: roots come down the wall, a stair of glowing shelves winds up it, and the old signs stand in a ring"""
    v = .62; f = Field((-21, -19, -3), (21, 19, 41), v); Rz = lambda Z: np.interp(Z, [-3, 0, 3, 8, 16, 26, 34], [17.6, 16.8, 16.1, 15.6, 15.2, 14.9, 14.6]); ang = lambda X, Y: np.arctan2(Y, X); topz = lambda A: 28.5 + 3.8 * np.sin(A * 2 + 1.9) + 2.8 * np.sin(A * 5 + .6) + 1.7 * np.sin(A * 11)
    def body(X, Y, Z):
        A = ang(X, Y); r = np.sqrt(X * X + Y * Y); ro = Rz(Z) + .85 * np.sin(A * 9 + 1.2 * np.sin(Z * .13)) * ss(34, 0, Z) + .45 * np.sin(A * 17 + Z * .08); ri = 13.1 + .035 * np.maximum(Z - 10, 0) * 0 + .30 * np.sin(A * 7 + Z * .2); return np.maximum(np.maximum(r - ro, ri - np.sqrt(X * X + Y * Y)), (Z - topz(A)) * .75)
    f.put(body, (-20, -17, -3), (20, 17, 40), 0); g = rng(12)
    for i, a in enumerate(np.radians((18, 52, 88, 125, 160, 196, 232, 308, 342))): d = V(math.cos(a), math.sin(a), 0); k = V(1, .88, 1); s_ = V(-d[1], d[0], 0) * g.uniform(-1.4, 1.4); f.chain([(d * 14.6 + [0, 0, 7.5]) * k, (d * 16.6 + s_ * .4 + [0, 0, 3.0]) * k, (d * 18.6 + s_ + [0, 0, .4]) * k, (d * 19.6 + s_ * 1.3 - [0, 0, 2.5]) * k], [1.6, 1.7, 1.15, .7], .9)
    top = [([(-13.6, 3, 19), (-13.8, 3, 23), (-15.0, 4, 29), (-13.5, 4, 35), (-9.5, 3, 38.5)], [1.6, 2.1, 1.7, 1.1, .35]), ([(12.9, 5, 18), (13.2, 5, 22), (15.5, 6, 27), (16.8, 5, 33), (14.5, 4, 38)], [1.6, 2.0, 1.6, 1.0, .3]), ([(2, 13.8, 20), (2, 13.8, 26), (3.5, 14, 32), (1.0, 12.5, 39)], [1.5, 1.8, 1.3, .35]), ([(-15.0, 4, 28.5), (-18.6, 2, 32), (-19.2, 1, 35)], [1.1, .6, .2]), ([(16.0, 5, 29), (19.0, 3, 31.5), (19.6, 2, 34.5)], [1.0, .55, .2]), ([(-8.4, -11.2, 18), (-8.2, -11.4, 22), (-6.5, -12, 26), (-2.8, -12.6, 29.5)], [1.4, 1.6, 1.0, .3])]
    for P, r in top: f.chain(P, r, .8)
    f.push(lambda X, Y, Z: (noise(X * .28, Y * .28, Z * .12) - .5) * 1.1); f.put(lambda X, Y, Z: np.maximum(np.sqrt((X / (4.75 - .035 * 0)) ** 2 + (np.maximum(Z - 7.0, 0) / 7.6) ** 2) * 4.75 - 4.75 - .25 * np.sin(Z * .9), Y + 6), (-6, -19, -3), (6, -5, 16), .5, True)
    f.put(lambda X, Y, Z: np.maximum(np.sqrt(X * X + Y * Y) - 13.0, np.abs(Z - 20) - 24), (-13, -13, -3), (13, 13, 40), .1, True)
    s = blob(f, 2820, DEAD); a = ang(s.p[:, 0], s.p[:, 1]); r = np.hypot(s.p[:, 0], s.p[:, 1]); z = s.p[:, 2]; inside = ss(14.0, 13.3, r); q = noise(np.cos(a) * 5, np.sin(a) * 5, z * .10); dye(s, '#aca2e2', ss(.54, .80, q) * .75); dye(s, '#4a3a86', ss(.45, .20, q) * .8); dye(s, '#4f44b0', inside * ss(24, 6, z) * .45); dye(s, '#8f7cf0', inside * ss(.50, .72, noise(np.cos(a) * 11, np.sin(a) * 11, z * .16 + 7)) * .75); dye(s, '#3fb4c8', inside * ss(5, 0, z) * .55); s.a = 1 - .10 * inside * ss(16, 2, z); s.normals(); m = noise(s.p[:, 0] * .3, s.p[:, 1] * .3, z * .3); dye(s, '#3f9a98', ss(.40, .85, s.n[:, 2] + (m - .5) * 1.1) * .9); dye(s, '#3f9a98', ss(4, 0, z + (m - .5) * 6) * .5 * (1 - inside)); s = crisp(s, 58); T = tree_of(s); L = [s]
    def crack(a0, z0, z1, w, seed, inner=False):      # blue light in the bark: a jagged cleft that lies in the skin, its edges burnt dark, with a side branch or two
        g_ = rng(seed); o = []
        def band(Q, N_, W, off, col, k):
            p = np.array(Q) + np.array(N_) * off; n = np.array(N_); X = unit(np.cross(unit(np.gradient(p, axis=0)), n)); m = len(p); W = np.array(W)[:, None]; s_ = Skin(np.stack([p - X * W, p + X * W], 1).reshape(-1, 3), np.array([t for i in range(m - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))])); c_ = np.cross(s_.p[s_.f[:, 1]] - s_.p[s_.f[:, 0]], s_.p[s_.f[:, 2]] - s_.p[s_.f[:, 0]]); s_.f = s_.f if (c_ * n[s_.f[:, 0] // 2]).sum() > 0 else s_.f[:, ::-1]; s_.n = np.repeat(n, 2, 0); s_.paint(C(col)); s_.a[:] = k; return s_
        def run_(a1, za, zb, w_, lean, n):
            Q, N_, W = [], [], []; aa = a1; k = 1
            for i in range(n):
                t = i / (n - 1); zz = za + (zb - za) * t; d = V(math.cos(aa), math.sin(aa), 0); p, nn = hit(T, d * (0 if inner else 40) + [0, 0, zz], d if inner else -d, True); aa += k * g_.uniform(.012, .042) * (.72 if inner else 1) + lean; k = -k
                if p is None or not (math.hypot(p[0], p[1]) < 14.6 if inner else math.hypot(p[0], p[1]) > 13.4) or (Q and np.linalg.norm(p - Q[-1]) > 4): continue
                nn = nn if nn @ d * (-1 if inner else 1) > 0 else -nn; Q.append(p); N_.append(unit(nn + d * (-.5 if inner else .5))); W.append(w_ * (math.sin(math.pi * (.05 + .90 * t)) ** .8) * g_.uniform(.7, 1.25) + .02)
            if len(Q) < 3: return []
            return [band(Q, N_, [q * 1.9 + .10 for q in W], .09, '#2a2070', 1.0), band(Q, N_, W, .16, '#1f6ff0', .30)] + ([band(Q, N_, [q * .36 for q in W], .20, '#5fd0ff', .12)] if n > 6 else [])
        o += run_(a0, z0, z1, w, 0, 15 if inner else 10)
        for j in range(2): z_ = z0 + (z1 - z0) * (.3 + .32 * j); o += run_(a0 + g_.uniform(-.01, .01), z_, z_ + (z1 - z0) * .22, w * .5, (.035 if (j + seed) % 2 else -.035), 5)
        return o
    for i, (a0, z0, z1, w) in enumerate(((-122, 3, 15, .42), (-139, 8, 20, .34), (-58, 4, 17, .44), (-40, 9, 19, .30), (-78, 15.5, 22, .30), (-104, 16, 24, .32), (-10, 4, 14, .4), (170, 5, 17, .4), (120, 3, 16, .4), (60, 5, 18, .4), (88, 8, 20, .32), (30, 7, 16, .3), (-165, 7, 18, .3))): L += crack(math.radians(a0), z0, z1, w, i)
    for i, a0 in enumerate((174, 119, 79, 33, 2)): L += crack(math.radians(a0), 1.0 + (i % 3), 14 + 3 * (i % 3), .17, i + 40, True)
    def within(a0, z, d=0.0): t = math.radians(a0); u = V(math.cos(t), math.sin(t), 0); p, n = hit(T, V(0, 0, z), u, True); return (None, None) if p is None or math.hypot(p[0], p[1]) > 15.2 else (p - u * d, -u)
    for i, (a0, z1, r0) in enumerate(((158, 25, .95), (139, 19, .75), (106, 26, 1.05), (90, 17, .7), (62, 24, .9), (46, 27, 1.0), (18, 22, .8), (-14, 24, .95), (-34, 18, .75), (192, 23, .9), (214, 18, .8))):      # roots that came down the inside to look for water, thick at the foot, and fork there
        g_ = rng(i + 90); aa = a0; Q = []; W = []
        for t in np.linspace(0, 1, 9):
            p, u = within(aa, z1 * (1 - t) ** 1.15 + .1, .10); aa += g_.uniform(-3.4, 3.4)
            if p is not None: Q.append(p + u * .5 * t ** 3); W.append(r0 * (.22 + .78 * t ** .8))
        if len(Q) < 5: continue
        e = Q[-1]; u = -unit(e * [1, 1, 0]); y_ = V(-u[1], u[0], 0)
        for c in [pipe(Q + [e + u * .9 - V(0, 0, 1.2)], W + [r0 * .9], 6, 8, DEAD, ends=('tip', None))] + [pipe([Q[-3] + u * .1, Q[-2] + y_ * k * r0 * 1.3 + u * .2, e + y_ * k * r0 * 2.5 + u * .4 - V(0, 0, .2), e + y_ * k * r0 * 3.3 + u * .8 - V(0, 0, 1.0)], [r0 * .4, r0 * .55, r0 * .5, r0 * .3], 4, 4, DEAD, ends=('tip', None)) for k in ((1, -1) if i % 2 == 0 else (1,))]: q = noise(c.p[:, 0] * .6, c.p[:, 1] * .6, c.p[:, 2] * .3); dye(c, '#a898f0', ss(.40, .66, q) * .8); dye(c, '#5a48b0', ss(.34, .14, q) * .6); dye(c, '#4fc0c0', ss(2.4, 0, c.p[:, 2]) * .55); dye(c, '#4a3a9c', ss(5, 22, c.p[:, 2]) * .6); c.a = .95 - .13 * ss(9, 0, c.p[:, 2]); L.append(c)
    for i in range(22):      # the stair of shelves: once round the hall and a half, out of reach, big ones and small, blue below and rose above
        a0 = -48 + i * 20.5 + 3 * math.sin(i * 2.1); z = 5.0 + i * .76 + .3 * math.sin(i * 1.7); p, u = within(a0, z)
        if p is None or (abs((a0 + 90 + 180) % 360 - 180) < 24 and z < 16): continue
        k = 1.45 + .55 * math.sin(i * 2.3) ** 2; c = tuple(mix(C('#3f9cf0'), C('#f070c8'), min(1, i / 21))); s_ = shelf(k, c, 1.0, .34, i, 7); low = s_.p[:, 2] < -.02; s_.a = np.where(low, .30, .75); s_.c = np.where(low[:, None], np.array(mix(C('#1f8cff'), C('#f040b8'), min(1, i / 21))), s_.c); L += put([s_], tuple(p - u * .25), R(0, 0, math.degrees(math.atan2(u[1], u[0])) + 90))
    for i, a0 in enumerate((168, 148, 129, 98, 70, 55, 25, 10, -24, 203)):      # the signs, taller than a man, cut into the wood
        p, u = within(a0, 3.6)
        if p is not None: L += put([rune(i * 3 + 1, 1.9, .15, '#7fd8ff', .08, .05)], tuple(p + u * .10 - V(0, 0, .95)), R(0, 0, math.degrees(math.atan2(u[1], u[0])) + 90))
    def climb(a0, z1, r0, seed):      # a dead root as thick as a man that climbs the bark, out of the ground and up into the rim
        g_ = rng(seed); aa = math.radians(a0); Q = []; sw = g_.uniform(-.05, .05)
        for zz in np.linspace(.2, z1, 7):
            d = V(math.cos(aa), math.sin(aa), 0); p = hit(T, d * 40 + [0, 0, zz], -d); aa += sw + g_.uniform(-.045, .045)
            if p is not None and math.hypot(p[0], p[1]) > 13.2: Q.append(p + d * .12)
        if len(Q) < 4: return []
        d = V(math.cos(math.radians(a0)), math.sin(math.radians(a0)), 0); c = pipe([Q[0] + d * 1.6 - [0, 0, 2.2]] + Q, [r0 * 1.5, r0 * 1.25] + [r0 * (1 - .75 * i / len(Q)) for i in range(len(Q) - 1)], 5, 8, DEAD, ends=(None, 'tip')); q = noise(c.p[:, 0] * .5, c.p[:, 1] * .5, c.p[:, 2] * .25); dye(c, '#b4aae6', ss(.5, .75, q) * .8); dye(c, '#4a3a86', ss(.45, .2, q) * .7); return [c]
    for i, (a0, z1, r0) in enumerate(((-128, 19, .72), (-113, 14.5, .62), (-146, 24, .8), (-66, 15, .66), (-50, 21, .74), (-16, 22, .8), (8, 17, .7), (32, 21, .74), (98, 23, .8), (130, 19, .74), (160, 21, .8))): L += climb(a0, z1, r0, i + 3)
    for P in ([(-13.4, 3.2, 33), (-11.5, 3.2, 36.4), (-8.6, 2.6, 38.6)], [(16.6, 5.0, 31.5), (16.6, 4.7, 34.6), (13.7, 4.0, 37.6)], [(16.8, 5, 32.4), (18.4, 3, 33.4)], [(2.6, 13.8, 31), (2.6, 13.6, 35.5), (.6, 12.4, 39)], [(-15.6, 3.6, 29.2), (-18.4, 2.2, 32), (-19.2, .8, 35.4)]): L.append(pipe(P, [.85, .55, .12][:len(P)], 6, 7, '#8a80b8', ends=(None, 'tip')))
    # great shelves, ferns and lamps by the way in, roots hanging over it, and the one green bough
    for i, (a0, z, k, c) in enumerate(((-113, 6.5, 1.9, '#6f8cff'), (-116, 8.4, 1.4, '#6f8cff'), (-66, 5.4, 1.8, '#5fd8e8'), (-63, 7.2, 1.3, '#5fd8e8'), (-30, 10, 1.6, '#b48cff'), (-155, 11, 1.7, '#b48cff'), (100, 8, 1.8, '#6f8cff'), (20, 6, 1.6, '#5fd8e8'), (-52, 13, 1.3, '#b48cff'))): L += stick(T, [shelf(k, c, .5, seed=i, n=7)], a0, z, -.25, far=40)
    for i, x in enumerate((-3.4, -2.3, -1.0, .3, 1.5, 2.6, 3.6)):
        z = 7.0 + 7.6 * math.sqrt(max(0, 1 - (x / 4.75) ** 2)); l = 1.6 + 1.3 * abs(math.sin(i * 2.2)); L.append(pipe([(x, -14.4, z + .9), (x + .15, -14.7, z - l * .5), (x - .1, -14.5, z - l)], [.16, .10, .02], 5, 6, '#6a5c9c', ends=(None, 'tip'))); L += [at(lantern('bell', .7, ('#8fd8ff', '#c8a0ff')[i % 2], hang=.1), (x - .1, -14.5, z - l + .1))] if i % 2 else []
    L += [crown([(16.6, 4.6, 35.0, 2.9, 2.6, 1.6), (13.6, 4.0, 38.0, 2.5, 2.3, 1.5), (18.6, 2.6, 33.0, 1.7, 1.6, 1.1)], ('#1f7a9c', 'teal', '#8ff4e0'), 110, 1.9, 5, round_=False, sides=6)] + [q for i, (x, y, k) in enumerate(((-6.2, -16.2, 1.8), (6.4, -16.0, 1.9), (-9.5, -15.6, 1.5), (10.2, -15.0, 1.5))) for q in (fern_((x, y, 0), k, 7, i, LEAF, .7), at(mushroom(.99, .7 * k / 1.8, '#6f9cff', 'cream', 'white', a=.4, seed=i), (x * 1.14, y - .5, 0)))]; tally(L) if 'tally' in sys.argv else None; return done(L, reach=4.0, rays=10)
@make('heart_root')
def _():
    """the last living thing in there: roots knotted round a blue light, like hands round a candle"""
    L = [glow(ball((0, 0, 2.55), (1.02, .98, 1.12), '#1f6fe0', 16, 11, .10, 2), None, .32), glow(ball((-.05, -.35, 2.6), (.72, .72, .80), '#5fc8ff', 12, 9), None, .3)]; dye(L[0], '#4fb8ff', ss(.45, .75, noise(L[0].p[:, 0] * 2, L[0].p[:, 1] * 2, L[0].p[:, 2] * 2)) * .8); n = 9
    for i in range(n):
        a = i / n * TAU + .18; tw = .95 * (1 if i % 2 else -.75); q = lambda da, r, z: (math.cos(a + da * tw) * r, math.sin(a + da * tw) * r, z); L_ = 3.55 + .4 * math.sin(i * 2.3); s = pipe([q(-.25, L_ + .5, -1.0), q(-.1, L_, .05), q(.15, 2.1, .55), q(.45, 1.35, 1.55), q(.9, 1.28, 2.7), q(1.4, .85, 3.75), q(1.9, .45 + .3 * (i % 2), 4.45), q(2.3, .75 + .3 * (i % 3), 4.9)], [.24, .34, .40, .33, .26, .20, .13, .02], 8, 18, '#8478b8', ends=(None, 'tip'), bump=lambda t, A: .10 * np.sin(A * 3 + t * 9)); u = noise(s.p[:, 0] * 1.2, s.p[:, 1] * 1.2, s.p[:, 2] * 1.2); dye(s, '#b8b0ec', ss(.52, .78, u) * .7); dye(s, '#4a3a86', ss(.46, .22, u) * .7); s.normals(); inn = -(s.n[:, 0] * s.p[:, 0] + s.n[:, 1] * s.p[:, 1] + s.n[:, 2] * (s.p[:, 2] - 2.55)) / (np.linalg.norm(s.p - [0, 0, 2.55], axis=1) + .01); glow(s, '#5fc8ff', .45, ss(.25, .9, inn) * ss(2.3, 1.3, np.linalg.norm(s.p - [0, 0, 2.55], axis=1)) * .85); L.append(s)
    L += [at(leaf(.55, .30, 'teal', .4, .2, 4, '#8ff4e0', .5, .5), (math.cos(a) * r, math.sin(a) * r, z), aim_flat(math.degrees(a) + 90, 25)) for a, r, z in ((-1.2, .75, 4.7), (-.7, .85, 4.5), (2.0, .7, 4.8), (3.4, .8, 4.6), (-1.9, 1.0, 4.2))] + [moonflower((math.cos(a) * r, math.sin(a) * r, z), .26, i) for i, (a, r, z) in enumerate(((-1.5, 2.4, .75), (-1.0, 2.7, .62), (-2.3, 2.9, .60), (.4, 2.6, .7), (2.6, 2.7, .65)))] + [glow(ball((math.cos(i * 2.4) * (1.7 + .2 * (i % 3)), math.sin(i * 2.4) * 1.7, 1.2 + i * .42), .06, '#b8f4ff', 5, 4), None, .1) for i in range(9)] + [fern_((math.cos(a) * 3.3, math.sin(a) * 3.3, 0), .6, 6, i, LEAF, .7) for i, a in enumerate((-1.9, -.6, .9, 2.4))]; return done(L, reach=1.2)
if __name__ == '__main__': run('ruins/moonwhisper')
