"""Aurenhal's smaller things: plaza, fountain, statues, stairs, lamps, stalls, signs, boats.  bl.py go.py out aur_small[:names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
from aur_great import gold, star, zite_mark, stag, horse_shoe, post_lamp, tint, STAIN, TEAL, WHITE
T = 'town/aurenhal/'; WATER = ('#1fa8e0', '#38d8f0', '#c8fbff')
def tone_rand(g, c, l=.05): return tone(C(c), g.uniform(1 - l, 1 + l), g.uniform(.92, 1.08), g.uniform(-5, 5))
def turned(P, n=10, col='trim', a=45): return crisp(turn(P, n, C(first(col))), a)
def water(r, z, n=16, a=.35, col=WATER, wave=.05, seed=0, rings=4):
    """a round water's face, lighter toward its edge, rings on it"""
    A = np.arange(n) / n * TAU; P = [(0, 0, z)] + [(math.cos(b) * r * k / rings, math.sin(b) * r * k / rings, z + wave * math.sin(k * 2.4 + seed)) for k in range(1, rings + 1) for b in A]; f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for k in range(rings - 1):
        for i in range(n): p, q = 1 + k * n + i, 1 + k * n + (i + 1) % n; f += [(p, p + n, q + n), (p, q + n, q)]
    s = Skin(np.array(P), f); s.normals(); d = np.hypot(s.p[:, 0], s.p[:, 1]) / r; s.c = np.where((d < .8)[:, None], mix(np.broadcast_to(C(col[1]), s.p.shape), np.broadcast_to(C(col[0]), s.p.shape), np.clip(d, 0, 1)), C(col[2])); s.a[:] = a; return s
def jet(P, w, seed=0, a=.12, n=5, cols=WATER):
    """a thread of falling water along P, w wide at each point"""
    s = pipe(P, w, n, 8, cols[1], flat=.55, ends=('tip', 'tip')); t = np.linspace(0, 1, len(s.p)); s.c = mix(np.broadcast_to(C(cols[2]), s.p.shape), np.broadcast_to(C(cols[1]), s.p.shape), t); s.a[:] = a; return s
def small_crystal(h, r, p=(0, 0, 0), seed=0, cols=((0, '#7a35f0'), (.5, '#3a7cf5'), (1, '#28e8c0')), a=.2, sub=0): return at(facets(needle(h, r, 6, .38, .42, seed=seed), glass(list(cols), h, seed=seed, var=.12), .03 * h ** .5, a, .06, sub=sub, seed=seed), p)
def fountain():
    """three shells one over the other, a splinter of the Zite floating over the highest, water that shines; four white swans spit into it"""
    look(**CROWN); L = [turned([(4.5, -1.2), (4.5, .22), (4.2, .24), (4.2, .62), (4.42, .74), (4.42, .92), (3.95, .92), (3.9, .5), (0, .45)], 28), water(3.95, .74, 28, .45)]; g = rng(1)
    for i in range(14): L.append(at(slab([(0, -.2), (.20, 0), (0, .2), (-.2, 0)], .08, .02, tone(C(TEAL), 1 + .05 * (i % 3 - 1))), R(0, 0, i * 360 / 14) @ V(0, -4.22, .43), (0, 0, i * 360 / 14)))
    L += [turned([(1.15, .4), (1.25, .7), (.70, 1.0), (.50, 1.5), (.62, 2.0), (.95, 2.15), (2.0, 2.42), (2.35, 2.72), (2.42, 2.86), (2.18, 2.86), (1.9, 2.66), (0, 2.6)], 20), water(2.16, 2.76, 20, .4, seed=1, rings=3), turned([(.45, 2.6), (.34, 3.0), (.26, 3.5), (.40, 3.85), (1.0, 4.05), (1.25, 4.3), (1.28, 4.4), (1.08, 4.4), (.8, 4.2), (0, 4.15)], 16), water(1.07, 4.31, 16, .35, seed=2, rings=2)]
    L += [gold(turned([(.42, 4.2), (.30, 4.45), (.36, 4.62), (.2, 4.7)], 10)), small_crystal(2.1, .42, (0, 0, 4.95), 3, a=.22, sub=1), gold(at(hoop(.80, .10, .10, 24, 'gold', 1), (0, 0, 6.0), (18, 0, 0)))]
    for i in range(8): b = i / 8 * TAU + .2; d = V(math.cos(b), math.sin(b), 0); L.append(jet([d * 2.36 + V(0, 0, 2.84), d * 2.72 + V(0, 0, 2.6), d * 2.88 + V(0, 0, 1.6), d * 2.95 + V(0, 0, .72)], [.16, .20, .15, .22], i))
    for i in range(6): b = i / 6 * TAU; d = V(math.cos(b), math.sin(b), 0); L.append(jet([d * 1.24 + V(0, 0, 4.38), d * 1.5 + V(0, 0, 4.2), d * 1.6 + V(0, 0, 3.4), d * 1.66 + V(0, 0, 2.76)], [.11, .14, .10, .15], i))
    for i in range(4): b = i / 4 * TAU + TAU / 8; d = V(math.cos(b), math.sin(b), 0); L += [at(swan(.62), d * 3.95 + V(0, 0, .90), (0, 0, math.degrees(b) - 90)), jet([d * 3.30 + V(0, 0, 1.86), d * 2.95 + V(0, 0, 1.95), d * 2.6 + V(0, 0, 1.5), d * 2.45 + V(0, 0, .76)], [.05, .06, .06, .09], i, .10)]
    return L, None
def swan(k=1.0, wings=True):
    """a white swan at rest, looking to +y ... turned so that its beak points to the nought's far side; its foot at z 0"""
    N = [(0, .30, .30), (0, .62, .62), (0, .50, 1.05), (0, .55, 1.42), (0, .80, 1.52)]; L = [ball((0, -.05, .30), (.42, .72, .34), 'white', 10, 7), pipe(N, [.24, .15, .11, .11, .13], 7, 10, 'white'), horn([(0, .86, 1.52), (0, 1.02, 1.47), (0, 1.14, 1.40)], .075, 6, 'orange'), ball((.10, .84, 1.57), .032, 'ink', 5, 4), ball((-.10, .84, 1.57), .032, 'ink', 5, 4)]
    if wings:
        for sg in (1, -1): w = slab([(-.35, .05), (.30, .0), (.62, .34), (.86, .86), (.50, .72), (.30, .84), (.10, .64), (-.14, .66), (-.42, .40)], .10, .03, C('white')); L.append(at(crisp(w, 40), (sg * .36, -.10, .18), (0, sg * 18, 90 + 180)))
    return at(fuse(L), (0, 0, 0), (0, 0, 180), k)
def plinth(w, h, L, mark=True):
    L += [crisp(box((w + .9, w + .9, 1.7), .08, C(ST['plinth'][0]), at_=(0, 0, -.55)), 30), crisp(box((w + .3, w + .3, .35), .08, C(first('trim')), at_=(0, 0, .45)), 30), lit(body(w, w, h - .8, .6, '#f7e8d0', cuts=(1, 1, 2), bev=.06)), crisp(box((w + .35, w + .35, .3), .08, C(first('trim')), at_=(0, 0, h - .15)), 30)]
    if mark: L += [at(gold(frame(archline(w * .62, h * .46, 5), .08, .06)), (0, -w / 2, .78)), at(zite_mark(h * .38, .07), (0, -w / 2 - .06, .84))]
def statue_a():
    """the Moon Stag of white stone, its horns of gold, rearing on a wave of flowers"""
    look(**CROWN); L = []; plinth(2.5, 2.2, L); f = Field((-1.3, -2.4, 1.9), (1.3, 2.0, 6.6), .055); k = .16
    f.ell((0, .30, 4.05), (.52, .85, .60), k, R(-38, 0, 0)); f.ell((0, -.42, 4.62), (.50, .62, .66), k, R(-30, 0, 0)); f.ell((0, .82, 3.55), (.50, .60, .58), k)
    f.chain([(0, -.55, 4.8), (0, -.92, 5.35), (0, -1.02, 5.72)], [.42, .27, .21], .14); f.chain([(0, -.98, 5.80), (0, -1.32, 5.72), (0, -1.62, 5.54)], [.22, .17, .12], .08)
    for sg in (1, -1):
        f.chain([(sg * .30, .92, 3.45), (sg * .38, .50, 2.95), (sg * .36, .98, 2.52), (sg * .36, .90, 2.18)], [.36, .22, .13, .13], .08); f.chain([(sg * .26, -.72, 4.45), (sg * .30, -1.18, 4.28 + .16 * sg), (sg * .30, -1.12, 3.72 + .16 * sg), (sg * .30, -1.30, 3.50 + .16 * sg)], [.26, .15, .11, .10], .08); f.chain([(sg * .16, -.90, 5.92), (sg * .42, -.82, 6.06)], [.09, .03], .04)
    f.chain([(0, 1.22, 3.72), (0, 1.55, 3.80), (0, 1.60, 3.45)], [.20, .20, .05], .08); s = f.mesh(3800); s.relax(2, .3); s = crisp(s, 55); s.paint(C('#fbf4ff')); L.append(s)
    for sg in (1, -1): M = [(sg * .13, -.95, 5.95), (sg * .42, -.70, 6.35), (sg * .62, -.62, 6.72), (sg * .46, -.72, 7.05)]; L += [gold(horn(M, .085, 6, seg=8)), gold(horn([(sg * .40, -.72, 6.32), (sg * .52, -1.05, 6.52), (sg * .48, -1.18, 6.76)], .06, 5)), gold(horn([(sg * .60, -.62, 6.66), (sg * .90, -.60, 6.86), (sg * .95, -.62, 7.05)], .055, 5)), ball((sg * .175, -1.14, 5.86), .05, '#3f7ff0', 6, 4)]; L[-1].a[:] = .1
    L += [gold(at(hoop(.36, .10, .12, 14, 'gold', 1), (0, -.80, 5.12), (-52, 0, 0))), small_crystal(.42, .10, (0, -1.26, 4.92), 2), rock((1.6, 1.6, 1.5), 4, '#e8ddf6', 260, 9, .1, sink=.3)]; L[-1].p += [0, -.35, 2.05]; g = rng(3); L.append(bush([(math.cos(q) * .95, math.sin(q) * .95, 2.32, .36, .36, .28) for q in np.arange(9) / 9 * TAU], 90, .26, 3, share=.7)); return L, None
def statue_b():
    """the First Keeper: a tall cloaked woman of white stone who lifts a splinter of light over her head"""
    look(**CROWN); L = []; plinth(2.3, 1.9, L); f = Field((-1.5, -1.4, 1.8), (1.5, 1.6, 6.6), .055); z0 = 1.9
    f.chain([(0, .06, z0 + .1), (0, .02, z0 + 1.2), (0, 0, z0 + 2.2)], [.86, .56, .34], .10); f.ell((0, -.02, z0 + 2.62), (.38, .27, .44), .12); f.ell((0, -.06, z0 + 3.45), (.225, .25, .29), .05); f.limb((0, 0, z0 + 2.95), (0, -.02, z0 + 3.2), .13, .12, .06)
    f.chain([(0, .30, z0 + 2.95), (0, .50, z0 + 2.0), (0, .82, z0 + .9), (0, 1.02, z0 + .12)], [.36, .46, .62, .66], .14, flat=.45, up=(0, 1, .3))
    for sg in (1, -1): f.chain([(sg * .36, 0, z0 + 2.86), (sg * .60, -.16, z0 + 3.20), (sg * .36, -.26, z0 + 3.86), (sg * .12, -.28, z0 + 4.22)], [.15, .14, .10, .09], .06); f.chain([(sg * .52, -.10, z0 + 3.10), (sg * .72, .10, z0 + 2.55), (sg * .66, .20, z0 + 1.95)], [.14, .20, .05], .08, flat=.4, up=(0, 1, 0))
    f.push(lambda X, Y, Z: .035 * np.sin(np.arctan2(Y - .1, X) * 11 + 1.5 * np.sin(Z * 1.6)) * ss(z0 + 2.2, z0 + .6, Z)); s = f.mesh(3800); s.relax(1, .3); s = crisp(s, 55); s.paint(C('#fbf4ff')); L.append(s)
    P = lambda *q: np.array(q, float) + [0, 0, z0]; hr = [lock([P(sg * .06, .16, 3.66), P(sg * .26, .28, 3.3), P(sg * .34, .40, 2.7), P(sg * .22, .56, 2.0), P(sg * .34, .74, 1.45)], [.10, .20, .24, .18, .03], [.10, .14, .14, .10, .03], (0, 1, .3), '#ece2ff') for sg in (1, -1)] + [lock([P(0, .06, 3.74), P(0, .34, 3.5), P(0, .50, 2.8), P(0, .72, 1.9), P(0, .92, 1.2)], [.16, .26, .30, .22, .03], [.10, .14, .16, .10, .03], (0, 1, .3), '#ece2ff')]; L += hr
    L += [gold(at(hoop(.26, .06, .10, 16, 'gold', 1), P(0, -.05, 3.62), (-10, 0, 0))), gold(at(hoop(.385, .07, .12, 16, 'gold', 1), P(0, 0, 2.28), (0, 0, 0), (1, .92, 1))), small_crystal(1.5, .30, P(0, -.28, 4.32), 5, a=.12), gold(at(hoop(.95, .09, .09, 28, 'gold', 1), P(0, -.28, 4.95), (90, 0, 0)))]
    for i in range(8): q = i / 8 * TAU; L.append(gold(at(slab([(0, .0), (.07, .12), (0, .42), (-.07, .12)], .06, .015, C('gold')), P(math.sin(q) * 1.02, -.28, 4.95 + math.cos(q) * 1.02), (0, math.degrees(q), 0))))
    return [at(q, (0, 0, 0), (0, 0, 0), .87) for q in L], None
def plaza():
    """a great round of stones laid in rings, the lily of the Zite in turquoise and gold in its middle, and a ring of signs that shine. One walks on it: its face is at 4 cm, level"""
    look(**CROWN); g = rng(5); P, F, K, A_ = [], [], [], []; z = .04
    def slab_(r0, r1, t0, t1, c, a=1.0, gap=.05, h=None):
        zz = z if h is None else h; m = 2 if (t1 - t0) * r1 > 3.4 else 1; T_ = np.linspace(t0, t1, m + 1); e = gap / 2
        for i in range(m):
            q = [(r0 + e, T_[i] + (e / max(r0, .5) if i == 0 else 0)), (r1 - e, T_[i] + (e / r1 if i == 0 else 0)), (r1 - e, T_[i + 1] - (e / r1 if i == m - 1 else 0)), (r0 + e, T_[i + 1] - (e / max(r0, .5) if i == m - 1 else 0))]; k = len(P); P.extend((r * math.cos(t), r * math.sin(t), zz) for r, t in q); F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)]); K.extend([c] * 4); A_.extend([a] * 4)
    S = ('#e8d5b8', '#e3cacb', '#cfc1e8', '#eed3a2'); R_ = [(5.6, 7.4, 20, S), (7.4, 8.2, 44, ('#25b8b4', '#38cfc4')), (8.2, 10.2, 26, S), (10.2, 12.4, 32, S), (12.4, 13.0, 60, ('#ffc75a', '#ffd88a')), (13.0, 16.4, 48, ('#8f7fd8', '#9a8ae2')), (16.4, 17.0, 72, ('#ffc75a', '#ffd88a')), (17.0, 19.2, 44, S), (19.2, 21.4, 48, S), (21.4, 22.2, 88, ('#25b8b4', '#38cfc4')), (22.2, 24.4, 54, S), (24.4, 26.0, 60, ('#efe0c8', '#d6c9ea'))]
    for j, (r0, r1, n, cs) in enumerate(R_):
        o = g.uniform(0, 1)
        for i in range(n): t0, t1 = (i + o) / n * TAU, (i + 1 + o) / n * TAU; slab_(r0, r1, t0, t1, tone_rand(g, cs[g.randint(len(cs))], .035))
    # the star of eight in the middle
    for i in range(16): t = i / 16 * TAU; r1 = 5.55; slab_(3.4, r1, t, t + TAU / 16, tone_rand(g, ('#8fd4cc', '#ead8ba')[i % 2], .03))
    s = Skin(np.array(P), F); s.c = np.array(K); s.a = np.array(A_); s.n = np.tile(V(0, 0, 1.0), (len(P), 1)); L = [s]; base = turned([(26.0, -1.2), (26.0, z - .0), (25.9, z - .012)], 72, '#a994d0', 30); L.append(base); cap = turn([(0.0001, z - .03), (25.95, z - .03)], 72, C('#b39fd8')); cap.normals(); cap.f = cap.f if cap.n[:, 2].mean() > 0 else cap.f[:, ::-1]; cap.normals(); L.append(cap)
    def flat(o, c, h=.052, a=1.0): o = np.asarray(o, float); k = Skin(np.concatenate([[[*o.mean(0), h]], np.c_[o, np.full(len(o), h)]]), [(0, 1 + i, 1 + (i + 1) % len(o)) for i in range(len(o))]); T_ = k.p[k.f[0]]; k.f = k.f if np.cross(T_[1] - T_[0], T_[2] - T_[0])[2] > 0 else k.f[:, ::-1]; k.paint(C(c)); k.n = np.tile(V(0, 0, 1.0), (len(k.p), 1)); k.a[:] = a; return k
    ro = lambda o, q: [(x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q)) for x, y in o]
    for i in range(8): q = i / 8 * TAU; L += [flat(ro([(.9, 0), (2.6, .85), (5.3, 0), (2.6, -.85)], q), ('#18a0a4', '#8a5cf0')[i % 2], .056), flat(ro([(1.3, 0), (2.6, .42), (4.5, 0), (2.6, -.42)], q), ('#5ff0dc', '#c8a8ff')[i % 2], .062, .45)]
    L.append(flat([(math.cos(q) * 3.45, math.sin(q) * 3.45) for q in np.arange(24) / 24 * TAU], '#ffe2a0', .046)); L.append(flat([(math.cos(q) * 1.0, math.sin(q) * 1.0) for q in np.arange(16) / 16 * TAU], '#ffc33d', .066))
    for i in range(24):
        e = at(at(sign(i * 7 % 10, 2.2, .15, .05, '#38f0dc', .10), (0, 0, -1.1)), (0, 0, 0), (-90, 0, 0)); e = at(at(e, (0, -14.7, 0)), (0, 0, 0), (0, 0, i * 15)); keep = e.n[:, 2] > .5; m = keep[e.f].all(1); e.f = e.f[m]; e.p[:, 2] = z + .02; L.append(e)
    return L, None
def zite_anchor():
    """what holds the Zite to the city: a round step, eight arms of gold that open like a flower, a ring of signs in their hands, and light that rises from its middle"""
    look(**CROWN); L = [turned([(6.0, -1.5), (6.0, .2), (5.6, .2), (5.6, .4), (5.2, .4), (5.2, .6), (0, .601)], 32, 'stone', 30), at(tint(hoop(4.5, .22, .05, 48, '#38f0dc'), .06), (0, 0, .62)), at(tint(hoop(2.5, .16, .05, 36, '#38f0dc'), .06), (0, 0, .62))]
    for i in range(8):
        b = i / 8 * TAU; d = V(math.cos(b), math.sin(b), 0); P = [d * 1.3 + V(0, 0, .5), d * 2.4 + V(0, 0, .85), d * 3.9 + V(0, 0, 1.7), d * 4.75 + V(0, 0, 3.0), d * 4.45 + V(0, 0, 4.3), d * 3.95 + V(0, 0, 4.85)]; x = V(-d[1], d[0], 0); L.append(gold(pipe(P, [.34, .30, .26, .22, .17, .06], 6, 14, 'gold', up=x, ends=('round', 'tip'))))
        if i % 2 == 0: L.append(gold(horn([P[2], P[2] + d * .55 + V(0, 0, .15), P[2] + d * .75 + V(0, 0, .75)], .16, 5)))
        L.append(small_crystal(.8, .17, d * 4.98 + V(0, 0, 2.75), i, a=.15))
    a, b = gold(hoop(4.35, .42, .34, 48, 'gold', 1)), gold(hoop(4.35, .62, .14, 48, 'gold', 1)); L += [at(a, (0, 0, 3.9)), at(b, (0, 0, 3.72)), at(b, (0, 0, 4.08))]
    for i in range(20): L.append(at(at(sign(i * 3 % 10, .62, .16, .10, '#58ffe8', .04), (0, -4.70, 3.60)), (0, 0, 0), (0, 0, i * 18)))
    L += [turned([(1.25, .6), (1.25, .8), (.9, .95), (.9, 1.05), (0, 1.06)], 16), gold(turned([(.95, 1.0), (1.0, 1.12), (.55, 1.25), (.45, 1.2)], 12)), small_crystal(2.6, .62, (0, 0, 1.15), 9, a=.16, sub=1)]
    for i in range(6): b = i * 1.05 + .3; L.append(small_crystal(1.0 + .3 * (i % 3), .20, (math.cos(b) * .85, math.sin(b) * .85, 1.0 + .25 * (i % 2)), 20 + i, a=.2))
    return L, None
def terrace_wall():
    """ten metres that hold a garden up: blind arches between pilasters, a coping, blossom hanging over. Its ends join; top at 4.0"""
    look(**CROWN); L = [lit(crisp(ringed([(-1.0, [(-5, -.55), (5, -.55), (5, .6), (-5, .6)]), (.55, [(-5, -.52), (5, -.52), (5, .6), (-5, .6)]), (.6, [(-5, -.32), (5, -.32), (5, .6), (-5, .6)]), (3.6, [(-5, -.22), (5, -.22), (5, .6), (-5, .6)])], C(WHITE)), 30)), block((10, 1.3, .4), (0, 0, 3.6), 'trim'), block((10, 1.0, .16), (0, .05, 3.46), 'stone')]; dye(L[0], ST['plinth'][0], ss(.62, .5, L[0].p[:, 2])); g = rng(3)
    for i in range(4): x = -3.75 + i * 2.5; L += [at(frame(archline(1.7, 2.35, 4), .16, .15), (x, -.30, .62)), at(pane(archline(1.7, 2.35, 4), '#dccbf4', -.02, .9), (x, -.30, .62)), at(slab([(0, -.24), (.2, 0), (0, .24), (-.2, 0)], .1, .03, C(TEAL)), (x, -.34, 1.95))]
    for x in (-2.5, 0, 2.5): L += [block((.55, .3, 3.0), (x, -.36, .6), 'trim', (.85, .8))]
    for i in range(9): L.append(block((1.06, .24, .72), (-4.44 + i * 1.11, -.56, -.1), pick(g, ST['plinth']), (.97, .75), wob=.02, seed=i))
    L += [bush([(x, -.42 + g.uniform(-.1, .1), 4.02, .55, .34, .26) for x in (-4.0, -3.3, .4, 1.1, 3.9)], 66, .30, 2), hang((-3.7, -.75, 4.0), 1.5, .4, 40, 1), hang((.8, -.78, 4.0), 1.1, .4, 32, 2), hang((4.0, -.76, 4.0), 1.8, .34, 36, 3)]; return L, None
def wall_foot():
    """ten metres of stone seat along a terrace wall's foot, joins along x: it hides where the ground runs up to the wall. Seat at .50; flowers in two troughs"""
    look(**CROWN); L = [block((10.05, 1.18, 1.44), (0, -1.12, -1.0), 'stone'), block((10.05, 1.36, .10), (0, -1.14, .42), 'trim'), block((10.05, .05, .06), (0, -1.735, .16), 'gold')]
    for x in (-3.75, -1.25, 1.25, 3.75): L += [block((.50, .16, 1.40), (x, -1.74, -1.0), 'trim'), at(slab([(0, -.13), (.11, 0), (0, .13), (-.11, 0)], .05, .015, C(TEAL)), (x, -1.83, .20))]
    for x, w, i in ((-2.55, 1.9, 0), (2.5, 1.5, 1)): L += [block((w, .62, .32), (x, -.92, .52), 'trim', (1.06, 1.06)), block((w + .12, .74, .07), (x, -.92, .82), 'gold'), bush([(x + q * w * .5, -.92 + .06 * (-1) ** j, .98, w * .23, .30, .24) for j, q in enumerate((-.62, 0, .62))], 46, .24, 5 + i, None, .5), hang((x - w * .25, -1.26, .92), .40, .20, 9, i)]
    return L, None
def stairs():
    """twenty steps, four metres up and seven deep, 8 wide: one climbs from the front to the back; cheeks with a sloped banister, urns at the foot"""
    look(**CROWN); n, run = 20, .36; D = n * run; L = []; g = rng(2)
    for i in range(n): L.append(block((6.9, D - i * run, .2 + (1.5 if i == 0 else 0)), (0, D / 2 - (D - i * run) / 2, i * .2 - (1.5 if i == 0 else 0)), pick(g, ST['stone'], .025, 3)))
    for sg in (1, -1):
        o = [(-D / 2 - .55, -1.5), (D / 2, -1.5), (D / 2, 4.05), (D / 2 - .4, 4.05), (-D / 2 + .1, .42), (-D / 2 - .55, .42)]; s = slab(o, .62, .03, C(WHITE)); s = lit(crisp(s, 30)); L.append(at(s, (sg * 3.72, 0, 0), (0, 0, 90))); P = [(sg * 3.72, -D / 2 + .35, .55), (sg * 3.72, D / 2 - .3, 3.98)]; L.append(balus(P, .95, .62, False, r=.10, rail=.36)); L.append(sweep([(sg * 4.0, -D / 2 - .5, .15), (sg * 4.0, -D / 2 + .15, .22), (sg * 4.0, D / 2, 3.85)], .16, .22, (0, 0, 1)))
        L += [block((.86, .86, 2.2), (sg * 3.72, -D / 2 - .25, -.5), 'trim'), block((1.02, 1.02, .16), (sg * 3.72, -D / 2 - .25, 1.68), 'trim'), at(urn(.72, 26, 3 + sg), (sg * 3.72, -D / 2 - .25, 1.84)), block((.80, .62, 1.25), (sg * 3.72, D / 2 - .31, 3.9), 'trim'), gold(ball((sg * 3.72, D / 2 - .31, 5.3), .22, n=8, m=6))]
    return L, None
def urn(k=1.0, n=40, seed=0, bloom=None, near=False):
    """an urn of white stone, gold on its rim, full of flowers"""
    g = rng(seed); return at(fuse([turned([(.36, 0), (.36, .10), (.15, .20), (.14, .34), (.42, .52), (.56, .82), (.60, 1.02), (.52, 1.0), (0, .96)], 12), gold(turned([(.56, .98), (.66, 1.04), (.66, 1.12), (.54, 1.12)], 12)), bush([(0, 0, 1.22, .42, .42, .36), (.32, .14, 1.12, .28, .28, .24), (-.30, -.16, 1.12, .30, .28, .25), (.04, -.32, 1.12, .28, .26, .24), (-.10, .32, 1.12, .28, .26, .24)], n * (3 if near else 2), .22, seed, bloom, .50, near=near), hang((-.44, -.42, 1.14), .75, .10, max(8, n // 2), seed), hang((.42, -.40, 1.14), .55, .10, max(8, n // 2), seed + 1)]), (0, 0, 0), (0, 0, 0), k)
def flower_urn(): look(**CROWN); return [urn(1.0, 44, 2, near=True)], None
def balustrade(): look(**CROWN); return [balus([(-2.5, 0, 0), (2.5, 0, 0)], 1.0, .55, False, r=.11, rail=.34), block((5.0, .46, .7), (0, 0, -.6), 'stone')] + [fuse([block((.46, .46, 1.0), (x, 0, 0), 'trim'), block((.56, .56, .12), (x, 0, .94), 'trim')]) for x in (-2.27, 2.27)], None
def arch():
    """a gateway that stands alone, 4 wide and 5.3 high within, wound with roses, the lily in gold over it"""
    look(**CROWN); L = [at(wallarch(5.7, 6.0, 1.1, 4.0, 5.2, 'round', '#f7e8d0', n=9), (0, -.55, 0))]
    for y, q in ((-.55, 0), (.55, 180)): L += [at(frame(archline(4.0, 5.2, 9), .36, .16, 'trim', 13), (0, y, 0), (0, 0, q)), at(block((.62, .34, .8), (0, -.06, 5.05), 'trim', (1.25, 1)), (0, y, 0), (0, 0, q))]
    for sg in (1, -1): L += [block((1.15, 1.5, 2.1), (sg * 2.45, 0, -1.5), 'plinth', (.95, .95)), gold(at(turned([(.26, 0), (.32, .1), (.16, .22), (.30, .5), (.22, .8), (0, .95)], 8), (sg * 2.45, 0, 6.35)))]
    L += [crisp(box((6.1, 1.45, .32), .08, C(first('trim')), at_=(0, 0, 6.15)), 30), crisp(slab([(-1.5, 0), (1.5, 0), (1.1, .42), (.5, .60), (0, .66), (-.5, .60), (-1.1, .42)], .9, .06, C(first('trim'))), 40), ]; L[-1].p[:, 2] += 6.3; L += [at(gold(zite_mark(.52, .12, 'gold', 1)), (0, -.48, 6.36)), small_crystal(1.0, .22, (0, 0, 6.95), 4)]
    L += [vine([(-2.5, -.66, .5), (-2.35, -.68, 2.2), (-2.6, -.68, 3.8), (-1.9, -.70, 5.2), (-.7, -.70, 5.75)], 110, .34, .20, 5, share=.45, bloom=('#ff7fb8', '#ffd0e2')), vine([(2.5, -.66, .5), (2.6, -.68, 2.0), (2.4, -.68, 3.2)], 46, .34, .20, 6, share=.45, bloom=('#ff7fb8', '#ffd0e2')), hang((-1.4, -.7, 5.5), .9, .26, 24, 2, ('#f0558f', '#ff8fc0', '#ffe0ee')), hang((-2.2, -.7, 4.6), .8, .26, 20, 3, ('#f0558f', '#ff8fc0', '#ffe0ee'))]; return L, None
def lamp():
    """four metres: a white stem, two gold arms like fern shoots, a crystal of warm light hanging from each and one upright on top"""
    look(**CROWN); L = [turned([(.34, -.6), (.34, .16), (.20, .28), (.24, .46), (.11, .62), (.085, 2.9), (.16, 3.02), (.07, 3.1)], 8), gold(turned([(.13, .60), (.16, .66), (.10, .74)], 8))]; warm = ((0, '#ffa03a'), (1, '#fff0a8'))
    for sg in (1, -1): L += [gold(sweep([(0, 0, 2.75), (sg * .30, 0, 3.10), (sg * .62, 0, 3.18), (sg * .82, 0, 2.98), (sg * .74, 0, 2.82), (sg * .64, 0, 2.90)], .06, .06, (0, 1, 0))), gold(at(turned([(.16, 0), (.10, .06), (.02, .12)], 6), (sg * .72, 0, 2.70))), small_crystal(.56, .13, (sg * .72, 0, 2.16), 3 + sg, warm, .04)]
    L += [small_crystal(.72, .17, (0, 0, 3.12), 5, warm, .04), gold(at(hoop(.24, .05, .05, 12, 'gold', 1), (0, 0, 3.42))), gold(sweep([(0, -.24, 3.42), (0, -.12, 3.12), (0, 0, 3.05)], .05, .04, (1, 0, 0))), gold(sweep([(0, .24, 3.42), (0, .12, 3.12), (0, 0, 3.05)], .05, .04, (1, 0, 0)))]; return L, None
def bench():
    look(**CROWN); L = []
    for sg in (1, -1): o = [(-.42, -.25), (-.30, -.25), (-.24, .30), (.26, .30), (.30, -.25), (.42, -.25), (.40, .45), (.52, .98), (.40, 1.06), (.26, .50), (-.36, .46), (-.46, .60), (-.54, .50)]; s = slab([(x, z) for x, z in o], .14, .03, C(first('trim'))); L.append(at(crisp(s, 40), (sg * .82, 0, 0), (0, 0, 90)))
    for i in range(3): L.append(block((1.9, .17, .07), (0, -.24 + i * .2, .46), pick(rng(i), ('#38b0ac',))))
    for i in range(2): L.append(at(block((1.9, .16, .06), sit=False, col=pick(rng(i + 5), ('#38b0ac',))), (0, .36 + i * .07, .66 + i * .22), (72, 0, 0)))
    L += [gold(ball((sg * .82, -.52, .56), .07, n=6, m=4)) for sg in (1, -1)]; return L, None
def banner_():
    """six metres: a white and gold mast, a blue cloth with the lily, a gold star on top"""
    look(**CROWN); r, c = drape(1.7, 3.6, 2, emblem=-1); p, f = drape(.5, 1.0, 1, '#ff7f9f'); L = [turned([(.42, -.6), (.42, .18), (.22, .32), (.26, .5), (.10, .66), (.07, 5.5)], 8), gold(turned([(.14, .6), (.17, .68), (.11, .78)], 8)), at(r, (0, -.16, 5.25)), gold(bar((0, .05, 5.25), (0, -.2, 5.25), .07)), at(star(.34), (0, -.04, 5.82), (90, 0, 0)), gold(ball((0, 0, 5.52), .11, n=6, m=4))]; return L, [at(c, (0, -.16, 5.25))]
def stall_base(w, d, col, cols, seed):
    """posts, a counter with a cloth front, a striped roof: gives (solids, cloths)"""
    L = []
    for x in (-w / 2, w / 2): L += [turned([(.10, -.4), (.10, .2), (.07, .3), (.06, 2.15), (.09, 2.2)], 6), turned([(.10, -.4), (.10, .2), (.07, .3), (.06, 2.75), (.09, 2.8)], 6)]; L[-2].p += [x, -d / 2, 0]; L[-1].p += [x, d / 2, 0]; L += [gold(ball((x, -d / 2, 2.28), .08, n=6, m=4)), gold(ball((x, d / 2, 2.9), .09, n=6, m=4))]
    L += [block((w + .1, .9, .10), (0, -d / 2 + .35, .92), 'wood'), block((w - .1, .7, .92), (0, -d / 2 + .38, -.0), tone(C(col), .9, 1.0)), block((w - .1, .72, .10), (0, -d / 2 + .37, .10), 'trim')]; a = awning(w + .5, d + .75, .72, cols, 2.80, None, seed); return L, [at(a, (0, d / 2 + .15, 0))]
def stall_a():
    """fruit in heaps, a rose and cream roof"""
    look(**CROWN); L, c = stall_base(2.8, 1.9, '#d98a5a', ('#ff7f9f', '#fff4e4'), 1); g = rng(1)
    for j, (cx, col) in enumerate(((-1.05, '#ff5a4a'), (-.35, '#ffc83a'), (.35, '#a4dc4a'), (1.05, '#a06af0'))):
        L.append(block((.62, .62, .14), (cx, -.62, 1.02), 'palewood', (1.12, 1.12)))
        for i in range(9): L.append(ball((cx + (i % 3 - 1) * .18 + g.uniform(-.02, .02) if i < 7 else cx + (i - 7.5) * .2, -.62 + (i // 3 - 1) * .18, 1.24 + (.13 if i > 6 else 0)), .115, tone_rand(g, col, .08), 6, 4, .06, i))
    L += [crisp(turn([(.0, 0), (.30, .02), (.40, .30), (.44, .55), (.36, .55), (0, .42)], 10, C('#d9a45a')), 40)]; L[-1].p += [1.75, -.95, 0]; L += [ball((1.75 + .14 * math.cos(i * 2.1), -.95 + .14 * math.sin(i * 2.1), .60 + .05 * (i % 2)), .14, '#ffa03a', 6, 4) for i in range(4)] + [at(lantern((0, 0, 0), .8), (0, .2, 2.4))]; return L, c
def stall_b():
    """bolts of cloth and hanging scarves, a blue and gold roof"""
    look(**CROWN); L, c = stall_base(2.8, 1.9, '#6a9ae0', ('#3f8ff0', '#ffe2a0'), 2); g = rng(2); cs = ('#e0405f', '#ffb53a', '#2fb8b0', '#9a62ee', '#ff8fc0', '#5cc0ff')
    for i in range(6): r = turned([(0, -.38), (.12, -.38), (.12, .38), (0, .38)], 7, cs[i]); L.append(at(r, (-1.0 + i * .36, -.62 + (i % 2) * .05, 1.14), (90, 0, g.uniform(-8, 8))))
    for i in range(3): r = turned([(0, -.38), (.12, -.38), (.12, .38), (0, .38)], 7, cs[(i + 3) % 6]); L.append(at(r, (-.8 + i * .36, -.62, 1.36), (90, 0, g.uniform(-8, 8))))
    L += [gold(bar((-1.4, .75, 2.35), (1.4, .75, 2.35), .05)), ball((1.0, -.62, 1.22), (.2, .2, .22), '#fff3d6', 8, 6)]; L += [turned([(.24, 0), (.26, .06), (.02, .09)], 8, '#e0405f')]; L[-1].p += [1.0, -.62, 1.40]
    for i in range(5): _, q = drape(.38, 1.0 + .2 * (i % 2), i, cs[(i * 2 + 1) % 6], '#ffe2a0', rod=False, cut='straight', n=4, m=6); c.append(at(q, (-1.1 + i * .55, .74, 2.33)))
    return L, c
def stall_c():
    """potions and splinters of light, a violet roof with stars"""
    look(**CROWN); L, c = stall_base(2.8, 1.9, '#8a6ad0', ('#8a5cf0', '#e2d0ff'), 3); g = rng(3); cs = ('#38f0dc', '#ff6fb0', '#ffd84a', '#8a5cff', '#6fe06a')
    for i in range(8): h = g.uniform(.8, 1.15); q = turn([(.02, 0), (.12, .02), (.15, .13), (.06, .24), (.045, .34), (.07, .36)], 7, C(cs[i % 5])); q.a[:] = .22; k = turn([(.05, .34), (.05, .40), (0, .41)], 5, C('palewood')); L.append(at(fuse([q, k]), (-1.15 + i * .33, -.72 + .22 * (i % 2), 1.02), (0, 0, 0), h))
    L += [small_crystal(.5, .11, (-.6, -.4, 1.05), 1), small_crystal(.42, .10, (.35, -.38, 1.05), 2, ((0, '#ff6fb0'), (1, '#ffe0f4'))), at(ball((0, 0, .26), .22, '#a8f0ff', 10, 7), (1.05, -.55, 1.08)), gold(at(turned([(.16, 0), (.18, .04), (.08, .1)], 8), (1.05, -.55, 1.02)))]; L[-2].a[:] = .25; L += [at(star(.20), (x, -1.72, 2.06), (90, 0, 0)) for x in (-.9, 0, .9)] + [at(lantern((0, 0, 0), .8, glass='#c8a0ff'), (0, .2, 2.4))]; return L, c
def sign_post(face, seed=0):
    """a white mast with a gold arm, from which `face` hangs (made around its hanging point, facing -y); 3.4 m high"""
    look(**CROWN); L = [turned([(.26, -.5), (.26, .14), (.15, .24), (.17, .38), (.08, .5), (.065, 3.0), (.11, 3.08), (0, 3.2)], 8), gold(sweep([(0, 0, 2.55), (.35, 0, 2.95), (.85, 0, 3.05), (1.35, 0, 2.95), (1.42, 0, 2.80)], .07, .07, (0, 1, 0))), gold(at(finial(.4, .09), (0, 0, 3.12)))]
    b = crisp(slab(oval(1.12, 1.12, 14, 2.4) * [1, 1], .12, .03, C('#2f7fae')), 40); rm = gold(crisp(outside(at(hoop(.565, .10, .20, 20, 'gold', 1), (0, 0, 0), (90, 0, 0))), 40)); c = (.85, 0, 2.24); L += [at(b, c), at(rm, c), gold(bar((.60, 0, 2.70), (.60, 0, 3.0), .035)), gold(bar((1.10, 0, 2.70), (1.10, 0, 3.02), .035))]
    for q in (0, 180): L.append(at(at(face, (0, -.09, 0)), c, (0, 0, q)))
    return L, None
def sign_a():
    o = [(-.36, .20), (-.36, .10), (-.12, .04), (-.10, -.12), (-.22, -.24), (.24, -.24), (.12, -.12), (.14, .04), (.34, .14), (.34, .20)]; h = [block((.10, .07, .34), (0, 0, 0), 'palewood'), block((.30, .10, .16), (0, 0, .30), 'steel')]; return sign_post(fuse([metal(crisp(slab(o, .08, .02, C('steel')), 40), 'silver'), at(fuse(h), (.05, -.02, .16), (0, 35, 0), .75)]))
def sign_b():
    m = [turned([(.20, -.22), (.23, -.18), (.22, .12), (.23, .16), (.16, .16)], 9, '#c98a4a'), ball((0, 0, .20), (.24, .22, .12), 'white', 8, 5), ball((-.12, -.08, .24), .10, 'white', 6, 4), ball((.12, -.04, .26), .11, 'white', 6, 4), gold(sweep([(.20, 0, .10), (.36, 0, .06), (.36, 0, -.12), (.20, 0, -.16)], .07, .06, (0, 1, 0)))]; return sign_post(at(fuse(m), (-.05, 0, -.02), (0, 0, 0), (1, .5, 1)))
def sign_c(): return sign_post(fuse([at(star(.40), (0, 0, 0), (90, 0, 0)), small_crystal(.36, .09, (0, -.10, -.18), 2)]))
def sign_d(): s = gold(horse_shoe(.26)); return sign_post(fuse([at(s, (0, 0, .0), (0, 180, 0)), *[ball((math.cos(math.radians(a)) * .26, -.06, -math.sin(math.radians(a)) * .26), .025, '#5a3fa0', 5, 3) for a in (-40, 0, 40, 90, 140, 180, 220)], at(star(.15), (0, 0, -.02), (90, 0, 0))]))
def canal_bridge():
    """a small high bow along z: deck from 0 to 1.3 in its middle"""
    look(**CROWN); n = 15; Y = np.linspace(-4, 4, n); Z = 1.3 * np.cos(Y / 4 * math.pi / 2) ** 1.25; L = [sweep(np.stack([Y * 0, Y, Z - .16], 1), 2.5, .32, col='stone')]; u = [(q[0], q[1]) for q in archline(4.9, 2.2, 8)]
    for sg in (1, -1):
        P = [(-4.0, -1.5), (-2.45, -1.5)] + [(x, z - 1.5) for x, z in u[1:-1]] + [(2.45, -1.5), (4.0, -1.5)] + [(y, z + .05) for y, z in zip(Y[::-1], Z[::-1])]; s = lit(crisp(slab(P, .34, .02, C(WHITE)), 35)); L.append(at(s, (sg * 1.30, 0, 0), (0, 0, 90))); f = at(frame(np.array(u[1:-1]) - [0, 1.5], .26, .12, 'trim', 9), (sg * 1.47, 0, 0), (0, 0, 90 * sg)); L.append(f)
        Q = np.stack([Y * 0 + sg * 1.32, Y, Z], 1); L.append(balus(Q[1:-1], .85, .5, False, r=.08, rail=.26)); L += [fuse([block((.5, .5, 1.5), (sg * 1.32, y, -.45), 'trim'), gold(ball((sg * 1.32, y, 1.2), .19, n=8, m=5))]) for y in (-3.75, 3.75)]
    a = archline(4.9, 2.2, 8)[1:-1] - [0, 1.5]; q = np.stack([np.stack([a[:, 0] * 0 + x, a[:, 0], a[:, 1]], 1) for x in (-1.2, 1.2)], 1); s = cloth(q, '#e6d6fa', .05); L.append(outside(crisp(s, 60))); L += [hang((sg * 1.52, y, z), .8, .14, 24, i) for i, (sg, y, z) in enumerate(((1, -1.2, 1.7), (1, 1.5, 1.6), (-1, .4, 1.8), (-1, -2, 1.4)))]; return L, None
def pergola():
    """four metres of wisteria on white posts; ends join along x"""
    look(**CROWN); L = []
    for x in (-1.0, 1.0):
        for y in (-1.45, 1.45): L.append(turned([(.20, -.6), (.20, .16), (.12, .26), (.10, 2.3), (.17, 2.42), (.17, 2.52)], 7)); L[-1].p += [x, y, 0]
    L += [block((4.0, .18, .2), (0, y, 2.52), 'trim') for y in (-1.45, 1.45)] + [block((.14, 3.4, .16), (x, 0, 2.70), 'trim') for x in (-1.5, -.5, .5, 1.5)]; g = rng(3); L.append(bush([(x, y, 2.95 + g.uniform(-.05, .08), .62, .55, .30) for x in (-1.5, -.5, .5, 1.5) for y in (-1.1, 0, 1.1)], 150, .34, 3, ('#c98aff',), .5)); L += [hang((-1.7 + i * .485, (-1.45, .9, -.5, 1.45, 0, -1.2, .4, 1.2)[i % 8], 2.85), g.uniform(.7, 1.25), .22, 24, i) for i in range(8)]; L.append(vine([(1.0, -1.58, .1), (.9, -1.6, 1.0), (1.1, -1.6, 2.4)], 26, .26, .12, 2)); return L, None
def book(w, h, seed, col):
    """an open book lying in the air, its pages shining, its back below"""
    X = np.array([-1, -.72, -.4, -.12, 0, .12, .4, .72, 1.0]) * w / 2; Z = np.array([.02, .10, .15, .10, 0, .10, .15, .10, .02]) * w; net = np.array([[(x, -h / 2, z), (x, h / 2, z)] for x, z in zip(X, Z)]); p = cloth(net, '#f6e2ae', .10 * w); p = outside(crisp(p, 75)); p.a[:] = .66; q = crisp(slab([(-w / 2 - .05, .0), (-.06, -.09 * w), (.06, -.09 * w), (w / 2 + .05, .0), (w / 2 + .05, .05), (.05, -.04 * w), (-.05, -.04 * w), (-w / 2 - .05, .05)], h + .12, .01, C(col)), 40); L = [p, at(q, (0, 0, -.045 * w))]
    for sg in (1, -1):
        for i in range(3): L.append(tint(at(block((w * .30, .035, .012), sit=False, col='#1f9fd8'), (sg * w * .27, h * (.22 - .2 * i), .165 * w + .05 * w), (0, 0, 0)), .2))
    return fuse(L)
def book_ring():
    look(**CROWN); g = rng(2); L = []; cs = ('#e0405f', '#2f7fe0', '#8a4fe0', '#2fa88a', '#e8862e', '#c03f9a')
    for i in range(10): t = i / 10 * 360; z = .55 * math.sin(i * 2.4); L.append(at(book(.78 + .16 * (i % 2), .58 + .1 * (i % 2), i, cs[i % 6]), R(0, 0, t) @ V(0, -1.95 - .12 * (i % 3), z), R(0, 0, t) @ R(26 + g.uniform(-8, 8), g.uniform(-12, 12), 0)))
    L += [tint(hoop(1.95, .05, .05, 48, '#38f0dc'), .05)] + [small_crystal(.26, .07, R(0, 0, i * 36 + 18) @ V(0, -2.1, .3 * math.cos(i * 2)), i) for i in range(10)]
    for i in range(5): t = i / 5 * 360 + 18; L.append(at(tint(leafpage(), .3), R(0, 0, t) @ V(0, -1.5, .75 - .3 * (i % 3)), R(0, 0, t + 20) @ R(40, 20, 0)))
    return L, None
def leafpage(): x = np.linspace(-.17, .17, 4); return outside(cloth(np.array([[(a, -.22, .05 * math.sin(a * 14)), (a, .22, .05 * math.sin(a * 14 + 1))] for a in x]), '#fff2c8', .02))
def orrery():
    """rings of gold about a small sun, a ball on each: worlds, one with a ring, one with a moon"""
    look(**CROWN); s = ball((0, 0, 0), .46, '#ffc02e', 14, 10); s.a[:] = .04; L = [s] + [tint(at(slab([(-.09, 0), (.09, 0), (0, .30)], .06, .01, C('#ff9a2e')), aim_ball(i, .47), aim(aim_ball(i, 1))), .05) for i in range(16)]
    for i, (r, tl, w, c, k, a) in enumerate(((.95, (12, 0, 0), .07, '#6ff0c8', .13, 40), (1.40, (-18, 10, 0), .08, '#ff7fb0', .19, 170), (1.92, (8, -16, 0), .09, '#5c9cff', .25, 290), (2.42, (-6, 8, 0), .10, '#b07aff', .22, 90))):
        M = R(*tl); h = gold(hoop(r, w, w, 48, 'gold', 1)); L.append(at(h, (0, 0, 0), M)); p = M @ V(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, 0); b = ball(p, k, c, 10, 7); spots(b, sunny(C(c), 1), i, 6, .5); b.a[:] = .30; L.append(b); L += [gold(at(ball((0, 0, 0), w * .95, n=6, m=4), M @ V(math.cos(q) * r, math.sin(q) * r, 0))) for q in (0, TAU / 3, TAU * 2 / 3)]
        if i == 2: e = hoop(.40, .13, .03, 20, '#ffe2a0', .3); L.append(at(e, p, (28, 14, 0)))
        if i == 3: m = ball(p + V(.32, .1, .2), .07, '#ffffff', 6, 4); m.a[:] = .1; L.append(m)
    u = gold(at(hoop(2.44, .12, .10, 48, 'gold', 1), (0, 0, 0), (90, 0, 20))); L.append(u); L += [at(sign(i * 3 % 10, .22, .16, .1, '#58ffe8', .05), R(0, 0, 20) @ V(math.cos(q) * 2.30, 0, math.sin(q) * 2.30 - .11)) for i, q in enumerate(np.arange(10) / 10 * TAU)]; return L, None
def aim_ball(i, r): return on_ball(48, 1)[::3][i % 16] * r
def swan_boat():
    """a white boat with a swan's neck and folded wings for its sides, a cushion, a lantern in its beak"""
    look(**CROWN); L = []; m = 13; T_ = np.linspace(0, 1, m); Y = lerp(-2.2, 2.3, T_); W = 1.02 * np.sin(np.clip(T_ * 1.02 + .02, 0, 1) * math.pi) ** .55; K = -.38 + .42 * np.abs(T_ * 2 - 1) ** 3; top = .55 + .35 * ss(.65, 1, T_) + .30 * ss(.3, 0, T_); rings = []
    for y, w, k, t in zip(Y, W, K, top): q = [(-w, t), (-w * .96, lerp(k, t, .55)), (-w * .62, lerp(k, t, .14)), (0, k), (w * .62, lerp(k, t, .14)), (w * .96, lerp(k, t, .55)), (w, t), (w * .86, t), (w * .76, max(.14, lerp(k, t, .5))), (0, max(.11, k + .16)), (-w * .76, max(.14, lerp(k, t, .5))), (-w * .86, t)]; rings.append([(x, y, z) for x, z in q])
    h = outside(crisp(loft(np.array(rings), 'white'), 42)); L.append(h); N = [(0, -1.75, .45), (0, -2.35, .95), (0, -2.35, 1.65), (0, -1.95, 2.25), (0, -1.98, 2.72), (0, -2.35, 2.85)]; L += [pipe(N, [.46, .32, .22, .18, .17, .20], 9, 16, 'white'), horn([(0, -2.46, 2.84), (0, -2.66, 2.80), (0, -2.84, 2.70)], .105, 7, 'orange'), ball((0, -2.50, 2.90), (.085, .06, .055), 'ink', 6, 4)]
    for sg in (1, -1):
        L.append(eye((sg * .150, -2.38, 2.92), .040, (sg, -.5, .1), 'blue', glint=False))
        for i in range(5): s = slab([(-1.0 + i * .10, .10 * i), (.55 - i * .08, .06 + .02 * i), (1.45 - .10 * i, .46 + .16 * i), (1.85 - .16 * i, .95 + .20 * i), (1.0 - .10 * i, .66 + .16 * i), (-.5, .40 + .10 * i), (-1.05 + .06 * i, .30 + .08 * i)], .09, .03, C(('#ffffff', '#f0e8ff')[i % 2])); L.append(at(crisp(s, 40), (sg * (1.06 - .05 * i), .15, .10), (0, sg * 9, 90))) if i % 2 == 0 else None
    t = [horn([(x * .3, 2.0, .7), (x * .5, 2.55, 1.0), (x * .8, 2.8, 1.5)], .26, 6, 'white', flat=.5) for x in (-.6, 0, .6)]; L += t; L += [ball((0, .75, .28), (.70, .55, .18), '#e85f9a', 12, 6), ball((0, 1.30, .55), (.66, .22, .34), '#ff8fc0', 12, 6), block((1.4, .34, .08), (0, -.55, .22), 'palewood'), gold(sweep([(x, y, t_ + .03) for x, y, t_ in zip(W * .93, Y, top)], .12, .07)), gold(sweep([(-x, y, t_ + .03) for x, y, t_ in zip(W * .93, Y, top)], .12, .07)), gold(at(hoop(.24, .08, .14, 12, 'gold', 1), (0, -2.33, 1.35), (8, 0, 0))), at(lantern((0, 0, 0), .8), (0, -2.84, 2.62)), gold(at(hoop(.13, .05, .07, 10, 'gold', 1), (0, -2.24, 3.05), (-14, 0, 0)))] + [gold(at(horn([(0, 0, 0), (0, 0, .15)], .045, 4), V(math.cos(q) * .13, -2.24 + math.sin(q) * .13, 3.07 - math.sin(q) * .03))) for q in np.arange(5) / 5 * TAU + .3]; return L, None
def terrace_walk():
    """the paved strip on a terrace's edge, ten long, joins along x: a gutter of turquoise, a border of gold"""
    from aur_great import paved
    look(**CROWN); L = [block((10.04, 3.4, .48), (0, 2.6, 3.55), 'stone'), paved(-5.0, 5.0, 1.42, 4.28, 4.05, .84, .715, ('#fdf4e4', '#f6e8d6', '#ece2f0', '#fbeedd'))]; g = rng(3)
    L += [block((10.04, .34, .07), (0, 1.12, 4.0), 'trim'), block((10.04, .07, .02), (0, 1.36, 4.045), 'gold')] + [block((.30, .16, .02), (-4.6 + i * 1.15, 1.12, 4.065), '#2fc4bd', rz=45) for i in range(9)]; return L, None
def stream(w, l, z, seed=0, a=.35, m=5, n=9):
    """a length of still water with a little light on it, w broad, l long along y"""
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, m), np.linspace(-l / 2, l / 2, n), indexing='ij'); q = np.stack([x, y, z + .02 * np.sin(y / l * TAU * 2 + x * 2) * (1 - (2 * y / l) ** 8)], -1).reshape(-1, 3); f = [t for i in range(m - 1) for j in range(n - 1) for k in (i * n + j,) for t in ((k, k + n, k + n + 1), (k, k + n + 1, k + 1))]; s = Skin(q, f); s.normals(); v = noise(q[:, 0] * 1.6 + seed, np.sin(q[:, 1] / l * TAU) * 1.4, np.cos(q[:, 1] / l * TAU) * 1.4); s.c = mix(np.broadcast_to(C(WATER[0]), q.shape), np.broadcast_to(C(WATER[1]), q.shape), ss(.3, .7, v)); s.c = np.where((np.abs(q[:, 0]) > w * .45)[:, None], C(WATER[2]), s.c); s.a[:] = a; return s
def pads(P, seed=0):
    """water lilies: a few round leaves and a flower"""
    g = rng(seed); L = []
    for i, (x, y, r) in enumerate(P):
        A = np.linspace(.35, TAU - .35, 8) + g.uniform(0, 6); s = Skin(np.array([(x, y, .0)] + [(x + r * math.cos(b), y + r * math.sin(b), .0) for b in A]), [(0, k, k + 1) for k in range(1, 8)]); s.paint(pick(g, ('#4fbf72', '#6fd07f', '#38a878'))); s.c[0] = sunny(s.c[0], 1); s.normals(); L.append(s)
        if i % 2 == 0: L += [blooms([(x, y, .05)], (0, 0, 1), r * .62, '#ffb0dc', n=6, seed=i, cup=38, sway=0), blooms([(x, y, .10)], (0, 0, 1), r * .40, '#ffe6f6', n=5, seed=i + 3, cup=60, sway=0)]
    return fuse(L)
def canal():
    """eight metres of water between white stone, joins along its length"""
    look(**CROWN); g = rng(4); L = [stream(3.6, 8.04, .32, 2)]; L[0].p[:, 2] += 0
    for sx in (1, -1): L += [block((.55, 8.04, 1.32), (sx * 2.0, 0, -.8), 'stone')] + [block((.72, 8.04 / 5 - .03, .13), (sx * 2.0, -4.02 + (i + .5) * 8.04 / 5, .49), pick(g, ('#fbf1e2', '#f4e6d8', '#efe4f2'), .03)) for i in range(5)]
    p = pads([(-1.1, -2.2, .34), (-.6, -2.7, .26), (1.2, 1.5, .36), (.8, 2.1, .24), (-1.3, 2.9, .22)], 5); p.p[:, 2] += .36; L.append(p); return L, None
def canal_basin():
    """the round basin where canals meet, lilies in it"""
    look(**CROWN); w = water(3.96, .32, 24, .35, seed=1, wave=.02); L = [w, turned([(4.62, -.8), (4.62, .42), (4.68, .50), (4.68, .62), (3.92, .62), (3.92, .10)], 28, 'trim'), gold(turned([(4.44, .622), (4.36, .632), (4.28, .622)], 28))]; p = pads([(2.0, -1.8, .42), (1.3, -2.4, .30), (-2.4, .8, .44), (-1.9, 1.6, .30), (.6, 2.8, .36), (-2.6, -.4, .24)], 3); p.p[:, 2] += .37; L.append(p); return L, None
def bridge_pier():
    """a round foot of white stone in the lake that the bridges lean on, its paved top level with the road"""
    look(**CROWN); L = [turned([(3.62, -9.0), (3.3, -7.2), (2.75, -5.4), (2.55, -2.2), (2.75, -1.1), (3.1, -.62), (3.1, -.10), (2.98, 0)], 18, 'trim'), turned([(2.98, -.0), (0, .012)], 18, 'stone'), turned([(3.02, -.42), (3.18, -.36), (3.18, -.24), (3.02, -.18)], 18, '#2fc4bd'), gold(at(hoop(2.5, .10, .02, 24, 'gold', 1), (0, 0, .012)))]; g = rng(4)
    for i in range(12): L.append(at(block((1.7, .5, 1.1), (0, -3.42, -9.0), pick(g, ST['plinth']), (.97, .8), wob=.03, seed=i), (0, 0, 0), (0, 0, i * 30)))
    L += [at(at(zite_mark(1.5, .1, 'gold', 1), (0, -2.68, -3.9)), (0, 0, 0), (0, 0, a)) for a in (0, 180)]; return L, None
FN = dict(banner=banner_)
ALL = 'fountain statue_a statue_b plaza zite_anchor terrace_wall wall_foot stairs balustrade arch lamp bench banner stall_a stall_b stall_c flower_urn sign_a sign_b sign_c sign_d canal_bridge pergola book_ring orrery swan_boat terrace_walk canal canal_basin bridge_pier'.split()
def make(n): L, c = FN.get(n, globals()[n])(); done(T + n, L, c, ground=None if n in ('book_ring', 'orrery') else 0.0)
