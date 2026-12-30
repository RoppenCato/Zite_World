"""nature/stormcoast: slate and sea green under a storm with bright breaks; the wind blows toward +x, everything has bowed to it. python tools/zite/bl.py tools/zite/make/nature/stormcoast.py [names] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow2 import *
MAKE = {}
SLATE, SLIGHT, WET, ALGA = '#7299b4', '#e2f0e4', '#2a5f84', '#4fb090'; LICHEN = '#f2b84c'; TURF = ('#1f7a72', '#56b87c', '#a8e08a'); TUFT = ('#1f7a72', '#a4d88a')
BARK, BLIGHT, BDARK = '#93708e', '#ecc4a4', '#4a3c7c'; CORAL, VIOLET, YELLOW, SEA = '#ff5a50', '#a45cff', '#ffc02e', '#48f0d8'
PINE = ('#22407e', '#1a6c80', '#2c9a80', '#70c884', '#cdf0a0')
# ---------------------------------------------------------------- the pines, all bowed one way
def flag(p, l, w, h, n=3, rise=.10, seed=0, taper=.72):
    """a crown like a flag in the wind: clouds one behind the other toward +x, each smaller"""
    g = rng(seed); o = []; x = 0; r = l * .46; w = w * 1.16; h = h * 1.12; p = np.asarray(p, float)
    for i in range(n): k = taper ** i; o.append((p[0] + x, p[1] + g.uniform(-.16, .16) * w, p[2] + rise * x + g.uniform(-.06, .06), r * k, w * k, h * (.55 + .45 * k))); x += r * k * 1.05
    return o
def pine(w, C_, cols, seed, n=1700, more=None, wood=1000, size=.52): return crowned(w, C_, cols, n, size, seed, wood, BARK, BLIGHT, BDARK, ALGA, .30, tops=.12, droop=.05, flow=(1.7, 0, .10), aspect=.30, shape='slim', spread=.45, out=.42, heart=.86, sides=9, more=more, tipk=.6, sway=.10, vox=.06)
def windpine_a():      # a long bow, like one who runs with her hair flying
    P = [(0, 0, 0), (-.30, 0, 1.3), (.35, 0, 3.0), (1.75, 0, 4.5), (3.5, 0, 5.2)]; w = Wood2(601); w.limb([(.15, 0, -.6)] + P, [.58, .46, .38, .32, .26, .14], n=18); w.roots(7, .50, 1.9, 601, 1.1, 0, thick=.46); C_ = flag((3.0, 0, 6.3), 4.4, 1.55, .72, 3, .10, 1) + flag((.9, .9, 5.1), 3.0, 1.1, .5, 2, .08, 2) + flag((1.3, -1.0, 4.4), 3.0, 1.1, .5, 2, .08, 3) + [(2.0, .1, 6.9, 1.2, 1.0, .5)]
    for q, r in (([(.75, 0, 3.6), (.95, .5, 4.3), (1.3, .9, 4.9)], .15), ([(1.1, 0, 4.0), (1.3, -.6, 4.1), (1.8, -1.0, 4.25)], .15), ([(1.75, 0, 4.6), (1.95, 0, 5.6), (2.3, .1, 6.6)], .16), ([(3.0, 0, 5.4), (4.0, 0, 5.9), (5.0, 0, 6.4)], .14)): w.limb(q, [r, r * .8, r * .5], .12, 7)
    w.crook((.0, 0, 2.3), 170, 24, 1.3, .13, 3, 1, 3, 30, 0, None, .4); w.crook((.6, 0, 3.3), 140, 40, 1.1, .11, 4, 1, 3, 30, 0, None, .4); return pine(w, C_, PINE, 601)
MAKE['windpine_a'] = windpine_a
def windpine_b():      # pressed almost to the ground, her elbow on a stone
    P = [(0, 0, 0), (-.45, 0, .9), (-.35, 0, 2.0), (.7, 0, 2.9), (2.2, 0, 3.15), (3.6, 0, 3.7), (4.6, 0, 4.9)]; w = Wood2(602); w.limb([(.2, 0, -.6)] + P, [.66, .56, .48, .42, .36, .30, .23, .13], n=24); w.roots(7, .58, 2.0, 602, 1.1, 30, thick=.46); C_ = flag((4.4, 0, 5.8), 3.8, 1.45, .70, 3, .08, 4) + flag((1.5, .7, 4.5), 3.6, 1.25, .58, 3, .06, 5) + flag((2.4, -1.05, 3.8), 3.2, 1.1, .5, 2, .05, 6)
    for q, r in (([(.7, 0, 2.9), (1.0, .4, 3.7), (1.4, .7, 4.3)], .18), ([(2.0, 0, 3.1), (2.4, -.6, 3.3), (2.9, -1.0, 3.6)], .15), ([(4.5, 0, 4.8), (5.2, 0, 5.3), (6.0, 0, 5.8)], .13)): w.limb(q, [r, r * .8, r * .5], .12, 7)
    w.crook((-.45, 0, 1.5), 175, 34, 1.6, .16, 3, 2, 4, 30, 0, None, .35); w.crook((.0, 0, 2.5), 150, 66, 1.4, .14, 5, 1, 3, 30, 0, None, .35)
    return pine(w, C_, ('#253c80', '#22748a', '#3aa48c', '#86d29a', '#d8f4b4'), 602, more=lambda b, q: fuse([st([((1.9, 1.6, 2.9), (2.2, .25), (0, 7, 15), 260, .35), ((1.0, .9, .9), (1.2, -.75), (0, -8, 40), 110, .4)], 6021), at(gull(1.7), onto(b)((2.05, 0, 9), (0, 0, -1))[0] - V(0, 0, .03), (0, 0, -60))]))
MAKE['windpine_b'] = windpine_b
def windpine_c():      # tall, five pennants from one mast
    P = [(0, 0, 0), (.25, 0, 1.7), (.05, 0, 3.6), (.45, 0, 5.6), (1.15, 0, 7.4), (2.3, 0, 9.1)]; w = Wood2(603); w.limb([(0, 0, -.6)] + P, [.60, .50, .40, .34, .28, .20, .10], n=22); w.roots(6, .52, 1.6, 603, 1.0, 10, thick=.46); C_ = []
    for t, y, z, l, wd, sd in ((.48, .35, 4.6, 2.8, 1.05, 1), (.60, -.45, 5.7, 3.3, 1.15, 2), (.72, .35, 6.9, 3.3, 1.1, 3), (.86, -.2, 8.0, 3.0, 1.0, 4)): a = along(P, t); e = V(a[0] + 1.0, y, z); w.limb([a, (a + e) / 2 - V(0, 0, .12), e + V(.5, 0, 0)], [.16, .12, .06], .12, 7); C_ += flag(e, l, wd, .48, 3, .07, sd)
    C_ += flag((2.2, 0, 9.3), 2.4, .85, .48, 2, .12, 5)
    for t, u, l in ((.40, 24, 1.2), (.56, 30, 1.0), (.70, 36, .9)): w.crook(along(P, t), 178, u, l, .11, int(l * 10), 1, 3, 30, 0, None, .45)
    return pine(w, C_, ('#1e3a78', '#1f6476', '#30907a', '#66bc78', '#bce694'), 603, 1650, more=lambda b, q: at(nest(.40), along(P, .62) + V(-.42, 0, .15)))
MAKE['windpine_c'] = windpine_c
# ---------------------------------------------------------------- what grows
def seagrass():
    g = rng(611); L = [windblades(scatter(8, .38, 611), 24, .84, .068, ('#1c6a78', '#b8e088'), (1, .1, 0), .72, 611, .14, 4)]
    for i, p in enumerate(scatter(5, .32, 612)): h = g.uniform(.72, .92); k = g.rand(); e = p + V(.40 * h, .04, h * .92); L += [ribbon([p - V(0, 0, .1), p + V(.10 * h, 0, h * .62), e], .022, '#2a7a78', '#e8dc8a', (.2, -1, .2), (0, 1), k, False), kites([e - V(.02, 0, .03)] * 3, [V(1, 0, .20), V(1, .3, -.10), V(1, -.3, .02)], [(0, 0, 1)] * 3, .07, .26, '#d8b45c', '#fff2b0', .4, .3, 1, k=k)]
    return fuse(L), BLOOM
MAKE['seagrass_a'] = seagrass
def thrift():
    m = ball((0, 0, -.06), (.46, .42, .15), '#2f8a72', 8, 4, .16, 613); dye(m, '#8cd08a', ss(-.02, .09, m.p[:, 2])); m.w[:] = 0; L = [m, windblades(scatter(9, .42, 614), 12, .20, .05, TUFT, (1, 0, 0), .5, 614, .06, 2)]; H = [head('pompom', .088, c, n=5) for c in ('#ff7ab8', '#ff9ccc', '#f45aa4')]; g = rng(615)
    for i, p in enumerate(scatter(9, .40, 616)): h = g.uniform(.20, .36); k = g.rand(); e = p + V(.09, .01, h); s = copy(H[i % 3]); s.k[:] = k; L += [ribbon([p + V(0, 0, .02), e], .024, '#3f9a7c', '#c0d890', (0, -1, .2), (0, .9), k, False), at(s, e, (0, 14, i * 50), g.uniform(.85, 1.15))]
    return fuse(L), BLOOM
MAKE['thrift_a'] = thrift
def berries(): L = [ball(V(math.cos(i * 2.1), math.sin(i * 2.1), .5 * (i % 2)) * .055, .062, ('#ff9a2e', '#ffb43c')[i % 2], 5, 2) for i in range(3)]; s = fuse(L); s.a[:] = .75; return s
def windbush():
    C_ = [(-.35, 0, .34, .52, .52, .42), (.18, .05, .50, .60, .56, .48), (.72, -.02, .62, .50, .46, .38), (.15, -.44, .32, .50, .38, .34), (1.10, .05, .66, .32, .30, .24)]; b = cloud2(C_, ('#2a4a88', '#2a8a8a', '#54b49a', '#a0dcb4', '#e2f8d0'), 225, .38, 621, -.6, .0, .5, .34, .84, 6, .4, flow=(1.2, 0, .15), shape='slim', spread=.6); L = [b]; g = rng(3)
    for p, d in on_puffs(C_, 15, 622, -.1, 1, 1.02): L.append(at(berries(), p, aim(unit(d + [0, 0, .5])), g.uniform(.8, 1.2))); L[-1].w[:] = .5
    s = fuse(L); s.p[:, 2] -= .08; w = pipe([(-.2, 0, -.4), (-.1, 0, .1), (.2, 0, .3)], [.12, .10, .08], 6, 3, BARK, ends=(None, None)); s.w = s.w * ss(0, .5, s.p[:, 2]); return hand(fuse([s, w]), sun=.24)
MAKE['bush_a'] = windbush
def kelp():
    g = rng(631); L = []
    for i in range(11):
        a = i * 33 + g.uniform(-12, 12); l = g.uniform(.48, .70); p = pol(a, 0, .06); y = pol(a + 90); n = 6; T = np.linspace(0, 1, n + 1); h = g.uniform(.22, .42); Q = np.array([p + pol(a, 0, l * t) + y * .07 * math.sin(t * 7 + i) + V(0, 0, h * math.sin(math.pi * min(1, t * 1.15)) * (1 - .3 * t) + .03 + .03 * math.sin(t * 16 + i)) for t in T]); c = ('#a8842c', '#6a8a34', '#c07a2c')[i % 3]; L.append(ribbon(Q, [.05, .12, .15, .13, .02], dusky(C(c), .45), sunny(C(c), .9), (0, 0, 1), (0, .35), g.rand(), True))
        if i % 2 == 0: b = ball(Q[2] + V(0, 0, .03), (.040, .040, .052), '#ffa82c', 5, 3); b.a[:] = .40; b.w[:] = .2; L.append(b)
    return fuse(L + [at(starfish(.15, CORAL, 2), (.34, -.40, .0), (0, 0, 10)), at(rock((.40, .34, .24), 6, SLATE, 50, 6, .1, light=SLIGHT), (-.05, .06, 0))]), dict(ao=.4, sun=.3, low=.2)
MAKE['kelp_a'] = kelp
# ---------------------------------------------------------------- corals
def foot(w, d, h, seed, t=130): return rock((w, d, h), seed, SLATE, t, 8, .10, ALGA, .4, .35, light=SLIGHT)
def coral_a():      # a red stag's head, .9 high
    w = Wood(641); g = rng(641); w.limb([(0, 0, -.05), (0, 0, .06), (0, 0, .14)], [.10, .09, .07], n=4)
    for i in range(7):
        a = i * 51.4 + g.uniform(-10, 10); l = g.uniform(.66, .82) * (1.15 if i == 0 else 1); u = (30, 52, 36, 60, 32, 50, 84)[i]; b = V(0, 0, .08) + pol(a, 0, .03); P = [b, b + pol(a, u - 10, l * .5), b + pol(a, u - 4, l * .5) + pol(a, min(88, u + 34), l * .5)]; w.limb(P, [.052, .040, .026], .02, 8)
        for j, t in enumerate((.34, .55, .76)): s_ = 1 if (i + j) % 2 else -1; q = along(P, t); m = (.30, .26, .20)[j]; w.limb([q, q + pol(a + s_ * 62, u - 6, m * .5), q + pol(a + s_ * 62, u - 6, m * .5) + pol(a + s_ * 40, 74, m * .62)], [.034, .029, .020], .012, 5)
    b = w.skin(1050, CORAL, '#ff8a66', '#a82a78', .0165, gnarl=0, sway=0, k=.35); r = np.hypot(b.p[:, 0], b.p[:, 1]); z = b.p[:, 2] + .55 * r; dye(b, '#c02a70', ss(.40, .05, z) * .7); dye(b, '#ffd9b0', ss(.62, 1.02, z) * .85); b.a = 1 - .35 * ss(.6, 1.0, z); return fuse([b, foot(.62, .55, .28, 641, 110)]), dict(sun=.2, ao=.7)
MAKE['coral_a'] = coral_a
def fan(r, seed, c0, c1, c2, ribs=8, m=5):
    """a sea fan: a pleated net spread from its foot, its brim scalloped and shining"""
    n = ribs * 2 + 1; T = np.linspace(-22, 202, n); g = rng(seed); K = np.linspace(.10, 1, m); wav = np.where(np.arange(n) % 2, 1.0, -1.0); q = 1 + .10 * np.sin(np.radians(T) * 1.7 + seed) + g.uniform(-.05, .05, n); N = np.zeros((m, n, 3))
    for i, k in enumerate(K): rr = r * k * q * (1 + .10 * wav * k ** 3); x = np.cos(np.radians(T)) * rr; z = r * .28 * min(1, k * 2.5) + np.sin(np.radians(T)) * rr * .95; N[i] = np.stack([x, .11 * r * np.sin(x / r * 3.2 + seed) + .20 * r * k ** 2 + .035 * r * wav * k, z], 1)
    s = cloth(N, c1, .05 * r, c1); d = np.tile(np.repeat(K, n), 2); w = np.tile(wav, 2 * m); s.c = mix(np.broadcast_to(C(c0), s.p.shape), np.broadcast_to(C(c1), s.p.shape), ss(.1, .7, d)); dye(s, c2, ss(.62, 1.0, d) * .8); dye(s, c0, (w > 0) * ss(.98, .5, d) * .75); s.a = 1 - .38 * ss(.70, 1.0, d); st_ = pipe([(0, .02 * r, -.14 * r), (0, .02 * r, .12 * r), (0, .03 * r, .36 * r)], [.10 * r, .075 * r, .05 * r], 6, 3, c0, ends=(None, 'round')); return crisp(fuse([s, st_]), 30)
def coral_b(): return fuse([at(fan(.82, 1, '#5a34c0', '#a44cf0', '#ee9cff', 9, 6), (0, .10, .16), (0, 4, 8)), at(fan(.54, 2, '#8a2cb8', '#d850d8', '#ffa8e0', 7), (.48, -.22, .10), (4, 12, -38)), at(fan(.42, 3, '#3a48c8', '#5a88ff', '#a8e8ff', 6), (-.46, -.24, .08), (4, -14, 42)), foot(1.15, .8, .36, 645, 170)]), dict(sun=.2, ao=.6)
MAKE['coral_b'] = coral_b
def tube(h, r, col, inn, seed, lean=(0, 0), n=10):
    g = rng(seed); z = h; s = turn([(r * .66, -.1), (r * .80, h * .35), (r * .92, h * .75), (r * 1.30, h), (r * 1.06, h * 1.03), (r * .74, h * .90), (0, h * .74)], n, col, bump=lambda A, q: .09 * np.cos(A * n / 2) + .05 * np.sin(A * 2 + seed + q * 4)); k = np.minimum(np.arange(len(s.p)) // n, 6); s.c = mix(np.broadcast_to(dusky(C(col), .55), s.p.shape), np.broadcast_to(sunny(C(col), .7), s.p.shape), ss(0, h, s.p[:, 2])); dye(s, inn, (k >= 5) * 1.0); s.a = np.where(k >= 5, .08, np.where(k == 4, .5, 1.0)); return bend(s, lambda p: p + np.stack([lean[0] * h * (p[:, 2] / h) ** 2, lean[1] * h * (p[:, 2] / h) ** 2, 0 * p[:, 0]], 1))
def anemone(r, col, tip, seed=0, n=14):
    g = rng(seed); L = [turn([(r * .42, -.08), (r * .34, r * .3), (r * .46, r * .55), (0, r * .5)], 8, dusky(C(col), .2))]
    for i in range(n): a = i * 137.5; q = .25 + .75 * (i / n); p = pol(a, 0, r * .36 * q) + V(0, 0, r * .5); e = ribbon([p, p + pol(a, 62 - 30 * q, r * .55), p + pol(a, 34 - 24 * q, r * 1.05)], [r * .17, r * .15, r * .10], col, tip, pol(a) + [0, 0, .4], (.1, .8), g.rand(), True); e.a = 1 - .85 * ss(.3, 1, e.w); L.append(e)
    return fuse(L)
def coral_c():      # organ pipes in gold, a green brain, a flower that is an animal
    L = [at(tube(h, r, c, SEA, i, l), (x, y, .1)) for i, (x, y, h, r, l, c) in enumerate(((0, .15, 1.85, .20, (.06, -.12), YELLOW), (.34, .05, 1.42, .17, (.16, -.03), '#ffa42e'), (-.32, .10, 1.50, .175, (-.13, -.10), YELLOW), (.14, -.26, 1.05, .15, (.05, -.20), '#ffb43a'), (-.20, -.24, .82, .14, (-.13, -.20), '#ffa42e'), (.58, -.12, .78, .13, (.30, -.10), YELLOW)))]
    b = ball((0, 0, 0), (.42, .38, .30), '#2fb89a', 14, 9, .06, 3); b.normals(); dye(b, '#b4ffd0', ss(.1, .6, np.sin(b.p[:, 0] * 22 + 3 * np.sin(b.p[:, 1] * 13))) * .8); L += [at(b, (-.78, -.38, .22)), at(anemone(.34, '#e0408c', '#ffc8f0', 4), (.62, -.62, .14)), at(starfish(.17, CORAL, 5), (-.32, -.66, .20), (24, 0, 0)), foot(1.9, 1.35, .46, 648, 240)]; return fuse(L), dict(sun=.22, ao=.7)
MAKE['coral_c'] = coral_c
# ---------------------------------------------------------------- slate
def wet(s, z=.35, k=.75): dye(s, WET, ss(z, z - .7, s.p[:, 2]) * k); return s
def st(L, seed, z=.30): return wet(stones(L, seed, SLATE, ALGA, SLIGHT, .05, 8), z)
def lichen(s, seed, k=.8, z=.5, f=1.5, much=.66):
    """gold on the grey, where the spray does not reach"""
    n = noise(s.p[:, 0] * f + seed, s.p[:, 1] * f, s.p[:, 2] * f * 1.3); return dye(s, LICHEN, ss(much, much + .10, n) * ss(z, z + .5, s.p[:, 2]) * k)
def leaves_of_slate(n, w, d, t, seed, tilt=(0, 14, 0), tris=420, z=0.0, moss=.45, low=-.5, vox=.05, shrink=.86, off=(.10, .06)):
    """slate in its layers: slabs one on another, all leaning the same way"""
    g = rng(seed); B = []; zz = z; x = y = 0.0; k = 1.0
    for i in range(n): h = t * g.uniform(.75, 1.3); B.append(((x, y, zz + h), (w / 2 * k * g.uniform(.9, 1.08), d / 2 * k * g.uniform(.9, 1.08), h * 1.02), (tilt[0], tilt[1], tilt[2] + g.uniform(-13, 13)), seed + i)); zz += h * 1.82; x += g.uniform(-1, 1.3) * off[0] * w; y += g.uniform(-1, 1) * off[1] * d; k *= shrink
    s = hewn(B, tris, SLATE, vox, .02, .02, SLIGHT, ALGA, moss, 30, None, seed, 7, low, (.80, .98)); return wet(s, z + .30)
def barnacle(r, col='#f0e8dc', a=1.0, seed=0): s = turn([(r, -.2 * r), (r * .60, r * .80), (r * .38, r * .74), (0, r * .40)], 6, col, bump=lambda A, z: .12 * np.sin(A * 3 + seed)); k = np.minimum(np.arange(len(s.p)) // 6, 3); s.c = np.array([C(q) for q in ('#8a94c0', '#ffffff', '#6a5ab0' if a == 1 else SEA, '#4a3c8a' if a == 1 else SEA)])[k]; s.a = np.where(k >= 2, a, 1.0); return crisp(s, 50)
def crust(b, n, r, seed, z=(0, 9), lit=.3, face=(-1, 1), way=None, gap=.9):
    """barnacles in families over a stone"""
    hit = onto(b); g = rng(seed); L = []; P = []; lo, hi = b.p.min(0), b.p.max(0); t = 0
    while len(P) < n and t < n * 40:
        t += 1; a = g.uniform(*(way or (180, 360))); u = g.uniform(z[0], min(z[1], hi[2])); q = hit(V(0, 0, u) + pol(a, g.uniform(-5, 40), 30), -pol(a, g.uniform(0, 30)))
        if q is None or not z[0] < q[0][2] < z[1]: continue
        k = r * g.choice([.6, .8, 1.0, 1.35])
        if any(np.linalg.norm(q[0] - e) < (k + f) * gap for e, f in P): continue
        P.append((q[0], k)); L.append(at(barnacle(k, a=.08 if g.rand() < lit else 1.0, seed=len(P)), q[0], aim(q[1])))
    return fuse(L) if L else None
def tuftring(b, n, seed, h=.30, heads_=True): return skirt(b, n, seed, h, TUFT, [head('pompom', .075, '#ff8ac0', n=5)] if heads_ else (), 4 if heads_ else 0, (180, 400))
def on_(b, x, y, d=0.0): q = onto(b)((x, y, 99), (0, 0, -1)); return q[0] - V(0, 0, d), q[1]
def rock_a(): b = fuse([leaves_of_slate(4, 1.7, 1.25, .17, 651, (0, 15, 0), 420), at(st([((.6, .5, .45), (0, 0), 20, 100, .4)], 652), (-1.0, -.35, 0))]); hit = onto(b); q = hit((.15, -9, .42), (0, 1, 0)); return fuse([b, at(starfish(.20, CORAL, 3), q[0], aim(q[1])), crust(b, 6, .055, 651, (.05, .5), .4), tuftring(b, 5, 1)])
MAKE['rock_a'] = rock_a
def rock_b():      # a pool the tide forgot: it shines, and someone has moved in
    f = [((0, 0, .02), (.95, .78, .52), (0, 5, 0), 654), ((-.75, .15, .10), (.38, .42, .46), (0, -10, 30), 655), ((.62, .42, .14), (.42, .36, .50), (0, 12, -20), 656), ((.72, -.42, -.06), (.34, .30, .34), (0, 6, 40), 657)]; b = wet(hewn(f, 520, SLATE, .042, .03, .02, SLIGHT, ALGA, .42, 32, None, 654, 7, -.4, (.80, .98), cut=lambda F: F.ell((-.02, -.05, .62), (.56, .44, .26), .05, cut=True)), .25); A = np.arange(12) / 12 * TAU; w = Skin(np.concatenate([[[-.02, -.05, .47]], np.stack([-.02 + np.cos(A) * .60, -.05 + np.sin(A) * .47, A * 0 + .47], 1)]), [(0, i + 1, (i + 1) % 12 + 1) for i in range(12)]); paint_(w, '#2fd8d0'); w.c[0] = C('#a8fff0'); w.a[:] = .30; return fuse([b, w, at(anemone(.20, '#ff5a94', '#ffd0ec', 3, 11), (-.28, .08, .42)), at(starfish(.12, YELLOW, 4), (.24, -.12, .475)), at(crab(1.15), on_(b, .72, -.40, .01)[0], (0, 0, 30)), tuftring(b, 5, 2, .28)])
MAKE['rock_b'] = rock_b
def rock_c(): b = st([((.75, .65, 1.9), (0, 0), (4, 14, 20), 300, .3), ((.60, .55, 1.15), (.55, -.10), (0, 19, 50), 200, .35), ((.55, .5, .45), (-.55, -.30), 0, 110, .4)], 658); p, n = on_(b, .72, -.12); return fuse([b, crust(b, 7, .06, 658, (.05, .7), .3), at(gull(1.25), p - V(0, 0, .02), (0, 0, -30)), tuftring(b, 5, 3)])
MAKE['rock_c'] = rock_c
def boulder_a():      # hollowed by the sea, one can look through it; a gull sits on her eggs
    b = [((-1.15, 0, .75), (.70, 1.0, 1.55), (0, 9, 10), 661), ((1.15, .1, .55), (.72, .95, 1.40), (0, -10, -14), 662), ((.05, .05, 2.25), (1.70, .95, .62), (0, 7, 5), 663), ((1.9, -.55, -.1), (.55, .55, .55), (0, 10, 30), 664), ((-.2, .0, -.35), (1.7, 1.0, .5), None, 665)]; b = lichen(wet(hewn(b, 700, SLATE, .075, .05, .03, SLIGHT, ALGA, .45, 31, None, 661, 8, -.7, (.78, .97), cut=lambda f: f.limb((0, -2.5, .85), (.1, 2.5, 1.0), .78, .72, .12, cut=True)), .55), 661, .8); p, n = on_(b, -.55, 0); return fuse([b, at(nest(.44), p - V(0, 0, .02)), at(gull(1.7), p + V(0, 0, .12), (0, 0, 20)), crust(b, 10, .09, 661, (.1, 1.0), .35), drape(b, 6, .5, 661, 1.3, 2.1, .13, ('#3a7a5c', '#a8b84c'), down=-.1), tuftring(b, 6, 5, .34)])
MAKE['boulder_a'] = boulder_a
def mussel(l, op=.0): s = ball((0, 0, 0), (l * .30, l, l * .22), '#3a3f8c', 6, 4); dye(s, '#8a7ae0', ss(-.3 * l, .9 * l, s.p[:, 1]) * .8); return s
def barnacle_rock():
    b = st([((1.5, 1.3, 1.75), (0, 0), (0, -8, 0), 440, .35), ((.75, .65, .65), (.85, -.30), 40, 150, .4)], 671, .5); hit = onto(b); L = [crust(b, 19, .135, 671, (.1, 1.45), .40, way=(170, 370), gap=.92)]; g = rng(6)
    for i in range(6): a = 215 + i * 9 + g.uniform(-4, 4); q = hit(V(0, 0, .28 + .09 * (i % 3)) + pol(a, 0, 9), -pol(a)); L.append(at(mussel(.13), q[0] + q[1] * .02, facing(q[1]) @ R(90, 0, 0) @ R(0, g.uniform(-40, 40), 0)))
    return fuse([b, L, at(crab(1.3, '#ff7a3a'), on_(b, .1, -.05, .01)[0], (0, 0, -20)), tuftring(b, 5, 6, heads_=False)])
MAKE['barnacle_rock_a'] = barnacle_rock
# ---------------------------------------------------------------- cliffs, stacks
def strata(stacks, tris, seed, vox=.13, tilt=(0, 7, 0), low=-1.6, tall=10.0, moss=.42, t=.8, extra=(), cut=None, cuts=7, k=.05, waist=.10, rough=.10):
    """cliffs of slate in beds: stacks [(x, y, half width, half depth, height, layers)]; each bed steps in or out a little"""
    g = rng(seed); B = []
    for i, (x, y, hx, hy, h, n) in enumerate(stacks):
        z0 = low - .3; H = g.uniform(.55, 1.5, n); H = H / H.sum() * (h - z0); Zs = z0 + np.concatenate([[0], np.cumsum(H)])
        for j in range(n): hh = H[j]; u = j / max(1, n - 1); z = Zs[j] + hh * .5; q = 1 - waist * math.sin(u * math.pi) + g.uniform(-.09, .09) - .06 * u; B.append(((x + g.uniform(-.10, .10) * hx + math.tan(math.radians(tilt[1])) * z * .10, y + g.uniform(-.10, .10) * hy, z), (hx * q, hy * q, hh * .56), (tilt[0] + g.uniform(-2, 2), tilt[1] + g.uniform(-2, 2), tilt[2] + g.uniform(-14, 14)), seed + i * 13 + j))
    B += list(extra); s = hewn(B, tris, SLATE, vox, k, rough, SLIGHT, TURF[1], moss, 30, [(-1.6, '#24527c'), (.2, '#33708e'), (1.4, '#5a90a4'), (tall * .40, '#7fa6bc'), (tall * .55, '#6d92b4'), (tall * .75, '#9cb8c4'), (tall, '#c4d2c8')], seed, cuts, low, (.80, .98), cut=cut); dye(s, '#2a4c88', ss(.45, .62, np.abs(((s.p[:, 2] - math.tan(math.radians(tilt[1])) * -s.p[:, 0]) / 1.35 + .12 * noise(s.p[:, 0], s.p[:, 1], 1)) % 1 - .5) + .12) * .22 * ss(.5, .2, np.abs(s.n[:, 2]))); dye(s, ALGA, ss(.45, .7, noise(s.p[:, 0] * .8, s.p[:, 1] * .8, s.p[:, 2] * .5)) * ss(2.4, .2, s.p[:, 2]) * .7); return lichen(s, seed, .85, 1.8, .55 if tall < 16 else .36, .64)
def topping(b, z0, n, seed, flowers=5, w=.42, l=.62):
    """grass over the brim, thrift in it"""
    g = rng(seed); hit = onto(b); lo, hi = b.p.min(0), b.p.max(0); L = [turf(b, z0, n, seed, w, l, TURF)]; m = t = 0
    while m < flowers and t < flowers * 30:
        t += 1; q = hit((g.uniform(lo[0], hi[0]), g.uniform(lo[1], hi[1]), hi[2] + 1), (0, 0, -1))
        if q is None or q[0][2] < z0 or q[1][2] < .75: continue
        m += 1; L += [windblades(q[0], 4, .55, .10, TUFT, (1, 0, 0), .6, seed + m, .25, 2), at(head('pompom', .15, ('#ff7ab8', '#ff9ccc')[m % 2], n=5), q[0] + V(g.uniform(-.1, .1), -.1, .24)), at(head('pompom', .12, '#ff9ccc', n=5), q[0] + V(g.uniform(.15, .3), .1, .20))]
    return fuse(L)
def ledge(b, x, z, y=-30): q = onto(b)((x, y, z), (0, 1, 0)); return None if q is None else onto(b)(q[0] + V(0, .28, 1.5), (0, 0, -1))
def cliff_a():      # three towers of beds, falling to the right; gulls on the shelves
    b = strata([(-2.7, .35, 1.75, 1.7, 10.0, 7), (.35, .15, 1.7, 1.75, 8.5, 6), (3.1, .45, 1.55, 1.55, 6.3, 5), (-1.2, -1.15, 1.2, .95, 4.4, 4), (2.0, -1.35, 1.1, .85, 2.7, 3)], 1500, 681); L = [topping(b, 5.4, 30, 681, 4)]
    for i, (x, y, k) in enumerate(((-1.0, -1.35, 0), (2.1, -1.4, 1))): p, n = on_(b, x, y); L += [at(nest(.36), p), at(gull(1.5), p + V(.0, 0, .10), (0, 0, 30 - 60 * k))] if i == 0 else [at(gull(1.6), p, (0, 0, -30))]
    return fuse([b, L, crust(b, 7, .16, 681, (.2, 1.6), .4, way=(230, 310))]), dict(reach=1.2)
MAKE['cliff_a'] = cliff_a
def cliff_b():      # the sea has bitten a cave into it and left its light there
    b = strata([(-2.8, .3, 1.6, 1.7, 8.8, 6), (2.7, .3, 1.7, 1.7, 9.9, 7), (0, .75, 1.7, 1.35, 9.2, 6), (-3.4, -1.2, .9, .8, 3.0, 3), (3.3, -1.3, .9, .8, 4.6, 4)], 1500, 691, extra=[((.1, -.35, 6.7), (2.3, 1.55, 1.25), (0, 5, 4), 699)], cut=lambda f: f.chain([(-.1, -3.2, 1.0), (-.05, -.9, 1.7), (.1, .1, 1.6)], [1.45, 1.25, .7], .15, cut=True) or f.limb((.0, -3.0, 2.8), (.0, -.6, 3.0), .75, .55, .3, cut=True)); d = np.linalg.norm((b.p - V(0, -.1, 1.2)) / V(1.7, 1.4, 2.3), axis=1); glow(b, '#2cc8c8', .45, ss(1.1, .45, d) * (b.p[:, 1] < .7)); A = np.arange(14) / 14 * TAU; q = Skin(np.concatenate([[[0, -.9, .12]], np.stack([np.cos(A) * 1.45, -.9 + np.sin(A) * 1.0, A * 0 + .12], 1)]), [(0, i + 1, (i + 1) % 14 + 1) for i in range(14)]); paint_(q, '#38e4d8'); q.c[0] = C('#d0fff4'); q.a[:] = .25; hit = onto(b); L = [topping(b, 7.2, 30, 691, 4)]
    for i, x in enumerate((-1.3, -.7, .8, 1.5)): h = hit((x, -9, 5.9), (0, 1, 0)); L.append(windblades(h[0] + V(0, -.05, -.1), 4, .5, .09, TUFT, (1, -.4, -.3), .9, i, .15, 2)) if h is not None else None
    p, n = on_(b, 3.4, -1.45); L.append(at(gull(1.6), p, (0, 0, -40))); return fuse([b, q, L, crust(b, 7, .16, 691, (.2, 1.6), .4, way=(230, 310))]), dict(reach=1.2)
MAKE['cliff_b'] = cliff_b
def birds(n, c, r, seed, k=2.2): g = rng(seed); return fuse([at(flying(k * g.uniform(.8, 1.2)), V(*c) + pol(i * 137.5, 0, r * g.uniform(.7, 1.1)) + V(0, 0, g.uniform(-1.2, 1.2)), (0, g.uniform(-16, 16), i * 137.5 + 90)) for i in range(n)])
def nests(b, S): return [z for x, y, a in S for p in [on_(b, x, y)[0]] for z in (at(nest(.62), p - V(0, 0, .04)), at(gull(2.4), p + V(0, 0, .18), (0, 0, a)))]
def seastack_a():      # a gate that wades: 12 high, two legs, grass on its back
    b = strata([(-2.35, 0, 1.45, 1.55, 9.0, 6), (2.45, .1, 1.25, 1.4, 8.2, 6)], 1500, 701, .15, (0, -6, 0), extra=[((.1, 0, 9.0), (3.9, 1.7, .95), (0, -6, 4), 711), ((-1.0, .1, 10.4), (2.5, 1.45, .85), (0, -4, -8), 712), ((.35, 0, 7.6), (1.9, 1.1, .7), (0, -6, 0), 713), ((-3.9, -.5, .1), (1.0, 1.0, 1.0), (0, 8, 20), 714), ((4.0, -.6, -.2), (.9, .9, .9), (0, -8, 40), 715)], tall=12); return fuse([b, topping(b, 8.6, 34, 701, 4, .55, .8), nests(b, [(1.9, -.2, 20)]), crust(b, 9, .24, 701, (.2, 1.6), .4, way=(210, 330))]), dict(reach=1.6)
MAKE['seastack_a'] = seastack_a
def seastack_b():      # 18 high: a head too heavy for its neck
    b = strata([(0, 0, 2.5, 2.3, 4.6, 4), (.35, .1, 1.75, 1.65, 12.0, 8)], 1500, 721, .19, (0, 9, 0), extra=[((.9, 0, 12.6), (2.2, 2.0, 1.1), (0, 9, 10), 731), ((1.15, 0, 14.6), (2.9, 2.5, 1.25), (0, 8, -8), 732), ((.8, .1, 16.6), (2.3, 2.0, 1.15), (0, 7, 14), 733), ((-2.5, -.9, .3), (1.3, 1.2, 1.5), (0, -7, 20), 734), ((2.6, -.8, -.2), (1.2, 1.1, 1.1), (0, 8, 40), 735)], tall=18); return fuse([b, topping(b, 14.8, 36, 721, 4, .62, .95), nests(b, [(.2, -.6, 25), (-2.5, -1.0, -20)]), crust(b, 9, .28, 721, (.3, 2.0), .4, way=(210, 330)), birds(3, (.5, 0, 13.2), 5.2, 721)]), dict(reach=2.0)
MAKE['seastack_b'] = seastack_b
def seastack_c():      # the needle, 26 high, its young brother on its arm, and the one pine that made it to the top
    b = strata([(-.3, 0, 2.7, 2.6, 6.0, 4), (-.5, .1, 2.05, 1.95, 13.5, 6), (-.1, 0, 1.45, 1.4, 20.8, 6), (4.3, -.3, 1.5, 1.5, 7.4, 4), (4.5, -.2, 1.0, 1.0, 11.6, 4)], 1450, 741, .26, (0, -6, 0), extra=[((2.3, -.1, 6.9), (2.9, 1.0, .75), (0, 8, 6), 751), ((-3.3, -.8, .4), (1.4, 1.3, 1.9), (0, 7, -20), 752)], tall=22); p = on_(b, .3, 0)[0]; w = Wood2(6); w.limb([p - V(0, 0, .5), p + V(-.1, 0, .9), p + V(.45, 0, 2.2), p + V(1.3, 0, 3.0)], [.34, .27, .20, .10], n=9); w.roots(4, .28, .9, 6, .9, 30, at_=p); t = w.skin(200, BARK, BLIGHT, BDARK, .07, gnarl=0); C_ = flag(p + V(1.2, 0, 3.5), 3.0, 1.1, .55, 3, .08, 1) + flag(p + V(.4, .3, 2.7), 2.0, .8, .4, 2, .06, 2); c = cloud2(C_, PINE, 260, .78, 6, flow=(1.5, 0, .1), aspect=.34, shape='slim', spread=.55, out=.45, sides=6, tops=.1)
    return fuse([b, topping(b, 10.6, 22, 741, 3, .62, .95), t, c, nests(b, [(4.6, -.4, 15)]), crust(b, 6, .32, 741, (.3, 2.2), .4, way=(210, 330)), birds(3, (0, 0, 17.0), 5.0, 742)]), dict(reach=2.4)
MAKE['seastack_c'] = seastack_c
# ---------------------------------------------------------------- what the sea has left
def shell_a():      # a horned snail's house, big as a cushion; one can hear light in it
    turns, k0, H = 4.2, .045, .36; T = np.linspace(0, 1, 40); e_ = k0 ** (1 - T); a = T * TAU * turns; P = np.stack([np.cos(a) * .44 * e_, np.sin(a) * .44 * e_, 1.45 * (1 - e_)], 1) * H; r = .50 * e_ * H; s = pipe(P, r, 8, 39, '#ffe6cc', ends=('tip', None), up=(0, 0, 1)); i = np.arange(len(s.p)) // 8; dye(s, '#ff7a72', ss(.1, .7, np.sin(i * 1.5)) * .85); dye(s, '#ffc86a', ss(.6, 1, np.sin(i * 1.5 + 2)) * .5); L = [s]; e, d = P[-1], unit(P[-1] - P[-2]); u = V(0, 0, 1); y = unit(np.cross(u, d)); A = np.arange(12) / 12 * TAU; R1 = r[-1]; o_ = unit(V(e[0], e[1], 0)); ring = lambda k, o, sh=0: e + d * o * R1 + o_ * sh * R1 + (np.cos(A)[:, None] * y * k + np.sin(A)[:, None] * u * k * 1.15) * R1; m = pearly(loft(np.array([ring(1.0, 0), ring(1.42, .45, .20), ring(1.30, .60, .20), ring(.70, .10)]), 'white', (None, tuple(e - d * R1 * .5))), '#ffe0f0', .8, .45); k = np.minimum(np.arange(len(m.p)) // 12, 4); dye(m, '#ff8ac0', (k >= 3) * .8); m.a = np.select([k >= 3], [.12], .75); L.append(m)
    for j in range(7): t = 1 - j * .034 * 1.05; b = along(P, t); o = unit(V(b[0], b[1], 0)); rr = np.interp(t, T, r); L.append(horn([b + o * rr * .6 - V(0, 0, rr * -.55), b + o * rr * 1.25 + V(0, 0, rr * 1.0), b + o * rr * 1.6 + V(0, 0, rr * 1.75)], rr * .30, 5, '#fff4e0', 3))
    M = R(0, 0, -20) @ R(0, 62, 0) @ R(0, 0, 115); return fuse([at(fuse(L), (-.12, 0, .25), M, 1.12), at(starfish(.11, YELLOW, 2), (.40, -.30, .0))]), dict(sun=.25, ao=.7)
MAKE['shell_a'] = shell_a
def valve(r, col, inn, ribs=6, n=19, m=7, deep=.42, up=1):
    """half a giant clam, its hinge at the nought, opening toward -y"""
    A = np.linspace(-1.30, 1.30, n); V_ = np.linspace(.06, 1, m); N = np.zeros((m, n, 3))
    for i, v in enumerate(V_):
        w = np.cos(A * ribs * 2 / 2.6 * math.pi / 2 * 1.0 * 2); q = r * v * (1 + .05 * w * v ** 2); N[i] = np.stack([np.sin(A) * q * 1.12, -np.cos(A) * q, (deep * r * (v - 1.0 * v ** 2.6 * .55) * -1 + .10 * r * w * v ** 1.6 * 1.0 + deep * r * .45 * v ** 4) * np.cos(A * .55)], 1)
    s = cloth(N if up > 0 else N, inn, .045 * r, col); return s
def shell_b():      # a clam one could sleep in; the pearl is awake
    r = 1.0; lo = valve(r, '#8a78d8', '#ffe6f0'); q = len(lo.p) // 2; front = np.arange(len(lo.p)); lo.normals(); inner = lo.n[:, 2] > 0; pe = pearly(copy(lo), '#fff0f4', .75, .62); lo.c = np.where(inner[:, None], pe.c, lo.c); lo.a = np.where(inner, pe.a, 1.0); v = np.hypot(lo.p[:, 0] / 1.12, lo.p[:, 1]) / r; dye(lo, '#5a4ab8', ss(.5, .0, v) * ~inner * .6); dye(lo, '#c8f0e4', ss(.8, 1.0, v) * ~inner * .8); hi = mirror_z(lo); M = R(-62, 0, 0); b = [at(lo, (0, .62, .30), (0, 0, 0)), at(hi, (0, .66, .40), M)]; p = ball((0, -.02, .36), .23, '#fff4ff', 12, 8); pearly(p, '#ffffff', .45, .10)
    A = np.linspace(-1.22, 1.22, 25); rim_ = np.stack([np.sin(A) * .98 * 1.12, .62 - np.cos(A) * .98, .30 + .16 * np.cos(A * .55) + .09 * np.cos(A * 6 * 2 / 2.6 * math.pi)], 1); inr = np.stack([np.sin(A) * .74 * 1.12, .62 - np.cos(A) * .74, .13 + .05 * np.cos(A * 14)], 1); z = Skin(np.concatenate([rim_, inr]), [t for i in range(24) for t in ((i, i + 1, i + 26), (i, i + 26, i + 25))]); z.c = np.concatenate([np.array([C(('#38e0d8', '#8a5cff')[i % 2]) for i in range(25)]), np.broadcast_to(C('#2a4ac8'), (25, 3))]); z.a[:] = .45; return fuse([b, z, p, foot(1.7, 1.3, .34, 761, 170), at(windblades(scatter(4, .5, 3), 7, .32, .06, TUFT, (1, 0, 0), .5, 3, .2, 2), (.95, .3, 0))]), dict(sun=.22, ao=.7)
def mirror_z(s): o = copy(s); o.p = o.p * [1, 1, -1]; o.f = o.f[:, ::-1]; o.n = None if o.n is None else o.n * [1, 1, -1]; return o
MAKE['shell_b'] = shell_b
DRIFT, DLIGHT, DDARK = '#c4b4c4', '#fff0dc', '#7a6a9c'
def driftwood_a():      # a root that went to sea and came home white
    w = Wood2(771); w.limb([(-1.5, .05, .18), (-.4, -.10, .26), (.6, .05, .34), (1.05, .10, .46)], [.14, .19, .22, .26], n=10); g = rng(2)
    for i in range(7): a = i * 51 + 10; d = V(.55, math.cos(math.radians(a)) * .9, math.sin(math.radians(a)) * .9); o = V(1.05, .10, .46); w.limb([o, o + d * .42 + V(.1, 0, 0), o + d * .75 + V(.05, .10 * (-1) ** i, .12)], [.16, .10, .055], .08, 6)
    w.crook((-.3, -.1, .3), 100, 50, .7, .10, 3, 0, 3, 30, 0, .05, .45, .035); b = w.skin(620, DRIFT, DLIGHT, DDARK, .032, gnarl=0, sway=0, k=1.0, fine=1.4); return fuse([b, at(crab(1.1), on_(b, -.75, -.02, .01)[0], (0, 0, 20)), windblades(scatter(4, .4, 5) + V(.6, -.3, 0), 6, .34, .06, TUFT, (1, 0, 0), .5, 5, .2, 2), at(starfish(.13, YELLOW, 6), (-.2, -.52, .0))])
MAKE['driftwood_a'] = driftwood_a
def driftwood_b():      # some say it was a sea serpent; a glass float has caught in its horns
    w = Wood2(773); w.limb([(-1.6, 0, -.25), (-1.3, 0, .30), (-.8, .05, .52), (-.3, .05, .22), (.0, 0, .02), (.45, 0, .34), (.75, 0, .95), (1.05, -.02, 1.38), (1.45, -.05, 1.34), (1.85, -.08, 1.08)], [.06, .10, .14, .17, .19, .19, .17, .15, .16, .07], n=30); w.limb([(1.35, -.05, 1.26), (1.55, -.06, 1.10), (1.75, -.08, .92)], [.09, .07, .035], .04, 5)
    for y in (-1, 1): w.limb([(1.10, 0, 1.45), (.82, y * .20, 1.80), (.55, y * .28, 1.92), (.35, y * .24, 2.22)], [.08, .06, .045, .03], .04, 9); w.limb([(.76, y * .22, 1.84), (.78, y * .38, 2.12)], [.045, .028], .02, 4)
    for x, z in ((-.8, .60), (-1.1, .50), (.45, .50), (.62, .85)): w.limb([(x, 0, z), (x - .10, 0, z + .22), (x - .22, 0, z + .32)], [.07, .045, .025], .04, 4)
    b = w.skin(820, DRIFT, DLIGHT, DDARK, .032, gnarl=0, sway=0, k=1.0, fine=1.4); hit = onto(b); h = hit((1.42, -9, 1.40), (0, 1, 0)); e = ball(h[0] + V(0, .015, 0), (.045, .02, .045), '#5a4a9a', 7, 4); f = ball((.48, -.02, 1.98), .155, '#3ad8a8', 10, 7); f.a[:] = .30; dye(f, '#d8fff0', ss(.05, .15, f.p[:, 2] - 1.98)); N = [pipe([V(.48, -.02, 1.98) + M @ V(math.cos(t) * .162, math.sin(t) * .162, 0) for t in np.linspace(0, TAU, 9)], .013, 3, 8, 'rope', ends=(None, None)) for M in (R(0, 0, 0), R(90, 0, 0), R(90, 0, 90))]; return fuse([b, e, f, N, windblades(scatter(4, .4, 6) + V(.1, -.2, 0), 7, .34, .06, TUFT, (1, 0, 0), .5, 6, .3, 2)])
MAKE['driftwood_b'] = driftwood_b
BONE = '#f4e6c8'
def vertebra(k, spike=1.0): b = ball((0, 0, 0), (.20, .17, .17), BONE, 7, 4); return at(fuse([b, horn([(0, 0, .10), (-.05, 0, .30 * spike), (-.12, 0, .46 * spike)], .075, 5, BONE, 3, flat=.5), horn([(0, .1, .02), (0, .32, .0)], .06, 4, BONE, 2), horn([(0, -.1, .02), (0, -.32, .0)], .06, 4, BONE, 2)]), k=k)
def whalebone():      # half sunk where it came ashore; flowers live in its breast now
    L = []; T = np.linspace(0, 1, 12); sp = lambda t: V(-2.9 + 4.3 * t, .10 * math.sin(t * 5), .50 + 1.55 * math.sin(math.pi * (t * .85 + .12)) ** .8)
    for i, t in enumerate(T): d = unit(sp(min(1, t + .02)) - sp(max(0, t - .02))); L.append(at(vertebra(.62 + .75 * math.sin(math.pi * min(1, t * .8 + .15)), 1.0), sp(t), R(0, -math.degrees(math.atan2(d[2], d[0])), 0)))
    for i, t in enumerate((.34, .47, .60, .73, .86)):
        q = sp(t); h = (1.1, 1.35, 1.5, 1.42, 1.15)[i]
        for y in (1, -1): k = 1 if not (i == 1 and y < 0) else .55; L.append(pipe([q + V(0, y * .10, 0), q + V(-.05, y * h * .72, -.02), q + V(-.16, y * h * .98, -q[2] * .55 * k), q + V(-.10 + .1 * i / 4, y * h * (.62 if k == 1 else .98), -q[2] * (1.16 if k == 1 else .62))], [.10, .125, .105, .05], 6, 9, BONE, .75, ends=('round', 'round')))
    f = Field((1.1, -1.1, -.5), (3.6, 1.1, 1.9), .045); f.ell((1.75, 0, .95), (.52, .62, .50), 0); f.limb((1.9, 0, .92), (3.25, 0, .22), .36, .13, .12, .62); f.limb((1.8, -.40, .85), (2.45, -.30, .60), .17, .13, .08); f.limb((1.8, .40, .85), (2.45, .30, .60), .17, .13, .08); f.ell((2.02, -.60, .98), (.18, .16, .15), .04, cut=True); f.ell((2.02, .60, .98), (.18, .16, .15), .04, cut=True); f.limb((1.55, -.62, .50), (3.05, -.10, .02), .11, .08, .02); f.limb((1.55, .62, .50), (3.05, .10, .02), .11, .08, .02); s = crisp(paint_(f.mesh(620), BONE), 42); L.append(s); b = fuse(L); dye(b, ALGA, ss(.5, .75, noise(b.p[:, 0] * 1.6, b.p[:, 1] * 1.6, b.p[:, 2] * 1.6)) * ss(1.1, .1, b.p[:, 2]) * .7); dye(b, '#c8a8c8', ss(.9, -.2, b.p[:, 2]) * .4); hit = onto(b); e = [glow(ball((2.03, y * .52, .98), .075, SEA, 6, 4), SEA, .05) for y in (-1, 1)]; p = on_(b, .3, .06)[0]; F_ = [at(head('pompom', .10, ('#ff7ab8', '#ff9ccc', '#ffc0dc')[i % 3], n=5), q + V(.06, 0, .26 + .05 * (i % 3))) for i, q in enumerate(scatter(6, .6, 9) + V(-.2, -.1, 0))]
    s = fuse([b, e, at(gull(1.7), p - V(0, 0, .03), (0, 0, -20)), F_, windblades(scatter(7, .8, 9) + V(-.2, -.1, 0), 15, .36, .07, TUFT, (1, 0, 0), .5, 9, .2, 2), crust(b, 5, .07, 9, (.1, .8), .4)]); return s
MAKE['whalebone_a'] = whalebone
if __name__ == '__main__': run2('stormcoast', MAKE)
