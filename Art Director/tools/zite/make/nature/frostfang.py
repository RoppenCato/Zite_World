"""nature/frostfang: snow that is violet and cyan in the shade and pink where the low sun lies, ice that shines from within, firs bowed like old men. python tools/zite/bl.py tools/zite/make/nature/frostfang.py [names or their beginnings] [trial]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from high import *
MAKE = {}
STONE, SLIT = '#7c80cc', '#d6dcff'
ICE = ('#2c56d0', '#3f9cf4', '#7fdcff', '#eafcff')      # deep within, the body, thin places, edges
CY, BLU, PINK, VIO = '#5cc8ff', '#3f8cf6', '#ff9ad4', '#a98cff'
BARK = dict(bark='#6e5a92', light='#c79ac0', dark='#3a3480')
FIR = ('#2a2c82', '#23508c', '#2c8496', '#62b8b4', '#bfe8dc')
TUFT = ('#6f8fd8', '#e0f0ff')
BANDS = [(-1.6, '#4a4aa8'), (.8, '#6a70c0'), (3, '#8088d2'), (6, '#969ede'), (10, '#b4b8ea')]
SUN2 = unit((-.72, -.40, .56))
# ---------------------------------------------------------------- ice and snow
def icy(s, z0, z1, a=.50, seed=0, jit=.10, kiss=.75, up=.40):
    """paints a skin as ice: deep blue below and in the turned-off faces, thin and pale above, pink where the low sun lies; it shines"""
    s.normals() if s.n is None else None; j = (noise(s.n[:, 0] * 2.6 + seed, s.n[:, 1] * 2.6, s.n[:, 2] * 2.6 + 5) - .5) * 3 * jit; z = np.clip((s.p[:, 2] - z0) / (z1 - z0), 0, 1); q = s.n @ unit((-.40, -.50, .77)); l = np.clip(.10 + up * z + .42 * ss(-.65, .95, q) + j, 0, 1); K = np.array([lab(C(c)) for c in ICE]); s.c = unlab(np.stack([np.interp(l, (0, .36, .70, 1), K[:, i]) for i in range(3)], 1)); dye(s, '#ffc0e2', ss(.62, .95, s.n @ SUN2) * kiss); s.a = np.clip(a + (1 - l) * .30, .1, 1); return s
def ice(B, tris, vox, seed, z0, z1, a=.50, low=-1.6, cut=None, tight=(.80, .98), k=.03): return icy(hewn(B, tris, CY, vox, k, 0, None, None, .5, 20, None, seed, 9, low, tight, cut=cut), z0, z1, a, seed)
def frost(s, n, r, th, seed=0, up=.62, z0=.1, tris=400, **kw): return snow_on(s, n, r, th, seed, up, z0, tris, FROST, **kw)
def heap(L, tris=160, vox=None): return pillows([((x, y, z), (a, b, c), R(0, 0, t)) for x, y, z, a, b, c, t in L], tris, FROST, vox)
def shard(h, r, n=5, seed=0, col=CY, a=.42, foot=.3, tip=.26): return prism(h, r, n, col, '#f4fdff', tip, seed, a, foot, .14, .86, .30)
def shards(L, seed=0, a=.40, foot=.35): return fuse([at(shard(h, r, (q[0] if q else 5), seed * 17 + i, col, a, foot * (.5 + .5 * h / L[0][0]) + r * .3), (*p, *([0] if len(p) == 2 else [])), aim(pol(yaw, 90 - tilt))) for i, (h, r, p, yaw, tilt, col, *q) in enumerate(L)])
def icicle(p, l, r=None, seed=0): s = horn([V(0, 0, .06), V(0, 0, -l * .5), V(0, 0, -l)], r or .035 + l * .055, 5, '#9fe2ff', 3, .04); s.normals(); s.c = mix(np.broadcast_to(C('#f4fdff'), s.p.shape), np.broadcast_to(C('#5cc0ff'), s.p.shape), ss(0, 1, -s.p[:, 2] / l) * .8 + .1); s.a[:] = .55; s.w[:] = 0; return at(s, p)
def hanging(s, L, seed=0):
    """icicles under whatever hangs over: [(x, y, from below at z, length)]"""
    hit = onto(s); o = []
    for x, y, z, l in L:
        q = hit((x, y, z), (0, 0, 1))
        if q is not None and q[0][2] - l > .02: o.append(icicle(q[0], l))
    return fuse(o) if o else None
def scarf(p, r, n, seed=0, col='#f0404a', l=.8, k=1.0):
    """somebody's red scarf round a trunk (or a neck), its end hanging"""
    a = turn([(r * .98, -.10 * k), (r * 1.16, -.07 * k), (r * 1.18, .06 * k), (r * 1.0, .10 * k)], 10, col); t = ribbon([V(r * .3, -r * 1.12, -.02), V(r * .42, -r * 1.5, -.30 * l), V(r * .30, -r * 1.35, -.72 * l), V(r * .5, -r * 1.7, -1.0 * l)], .19 * k, col, col, (0, -1, .2), (0, .7), .3, False); t2 = ribbon([V(r * .1, -r * 1.15, -.02), V(-.10 * k, -r * 1.4, -.30 * l), V(0, -r * 1.3, -.62 * l)], .17 * k, col, col, (0, -1, .2), (0, .6), .6, False)
    for q, m in ((t, 1.0), (t2, .62)): dye(q, '#fff0e0', ((np.abs(q.p[:, 2] / l / m + .92) < .09)) * .9)
    kn = ball((r * .22, -r * 1.12, 0), (.085 * k, .06 * k, .09 * k), dusky(C(col), .2), 6, 4); a.w[:] = 0; return at(fuse([a, t, t2, kn]), p, aim(n))
def seal(k=1.0):
    """a pup, white and round, with eyes like two wet stones; looks to -y, .8 long at k 1"""
    b = pipe([(0, -.16, .16), (0, .02, .17), (0, .28, .12), (0, .48, .05)], [.14, .175, .125, .035], 9, 8, '#f6f8ff'); h = ball((0, -.25, .25), (.135, .13, .125), '#ffffff', 9, 7); L = [b, h, ball((0, -.365, .215), (.065, .04, .045), '#e2e6fa', 7, 5), ball((0, -.402, .232), (.022, .014, .016), 'ink', 5, 4)] + [ball((x, -.345, .275), (.028, .018, .032), 'ink', 6, 5) for x in (.058, -.058)] + [ball((x + .008, -.362, .288), .008, 'white', 4, 3) for x in (.058, -.058)]
    for x in (1, -1): L += [at(ball((0, 0, 0), (.11, .055, .02), '#dfe4fb', 7, 4), (x * .19, -.08, .06), (0, x * 22, x * -24)), at(ball((0, 0, 0), (.045, .10, .016), '#dfe4fb', 6, 4), (x * .055, .53, .045), (0, 0, x * -22))]
    s = fuse(L); s.normals(); dye(s, '#a4b0f0', ss(.1, -.8, s.n[:, 2]) * .5); return still_(s, k)
def stones(L, seed=0, tris=1.0): return fuse([tones(at(rock(z, seed + i, STONE, int(t * tris), 10, .06, None, .4, .25, edge=30, light=SLIT), (*p, 0), r if isinstance(r, tuple) else (0, 0, r)), seed + i, .06) for i, (z, p, r, t) in enumerate(L)])
# ---------------------------------------------------------------- firs like old men
def spread(n, t0, r0, r1, H0, H1, d0, d1, p=.85, t1=.97, z=.82): return [(lerp(t0, t1, (i / (n - 1)) ** z), lerp(r1, r0, (1 - i / (n - 1)) ** p), lerp(H0, H1, i / (n - 1)), lerp(d0, d1, i / (n - 1))) for i in range(n)]
SNF = ('#6f74e4', '#7fb6f6', '#c2d2fa', '#f0d6f2')
FK = dict(pal=SNF, tint=.42, tintcol='#d4ecff', thick=.30, ragged=.20, curl=.04, broad=1.35, **BARK)
def fir_a():      # bent double under his load, and somebody has given him a scarf
    return conifer(1001, [(0, 0, 0), (-.55, 0, 2.6), (-.60, 0, 5.2), (.30, 0, 7.9), (2.1, 0, 9.6), (3.7, 0, 9.0)], [.46, .37, .28, .20, .12, .06], [(.22, 2.6, 1.65, 1.35), (.35, 2.4, 1.6, 1.3), (.48, 2.1, 1.5, 1.2), (.60, 1.8, 1.4, 1.1), (.71, 1.45, 1.15, 1.05), (.81, 1.15, .95, 1.0), (.90, .88, .72, .85), (.97, .62, .5, .7)], FIR, snow=.64, lee=20, more=lambda b: scarf((-.36, 0, 1.55), .45, (-.16, 0, 1), 0, l=1.15, k=1.7), **FK)
MAKE['fir_a'] = fir_a
def fir_b():      # two that have leant on each other for a hundred winters
    a = conifer(1011, [(-1.25, 0, 0), (-1.35, 0, 2.6), (-1.0, 0, 5.5), (-.35, 0, 8.6), (.45, .05, 11.2)], [.40, .32, .24, .15, .05], spread(7, .20, 2.1, .55, 1.7, 1.15, 1.25, .5), FIR, snow=.54, lee=0, wood=360, teeth=5, **FK); b = conifer(1013, [(1.35, -.3, 0), (1.55, -.3, 2.2), (1.35, -.3, 4.6), (.75, -.25, 7.0), (.05, -.2, 8.6)], [.34, .27, .20, .12, .05], spread(6, .22, 1.8, .50, 1.5, 1.0, 1.1, .45), ('#2c2f8a', '#275a92', '#3a909c', '#74c4ba', '#cdeee0'), snow=.54, lee=180, wood=300, teeth=5, roots=5, **FK); s = fuse([a, b]); s.hand = a.hand; return s
MAKE['fir_b'] = fir_b
def fir_c():      # the tallest; the wind has loaded one side of him
    return conifer(1021, [(0, 0, 0), (.4, 0, 3.5), (.15, 0, 7.5), (.3, 0, 11.5), (1.1, 0, 14.6), (1.9, 0, 15.3)], [.52, .42, .32, .21, .10, .05], spread(9, .17, 2.9, .62, 1.9, 1.05, 1.35, .65), FIR, snow=.62, lee=180, teeth=6, bend=.10, **{**FK, 'thick': .30})
MAKE['fir_c'] = fir_c
def deadfir_a():      # long dead, and still the best seat in the valley
    w = Wood(1031); P = [(0, 0, -.5), (0, 0, 0), (.3, 0, 2.4), (.05, .05, 5.0), (.5, 0, 7.4), (.35, 0, 9.0)]; w.limb(P, [.44, .42, .33, .25, .15, .04], n=24); w.roots(6, .42, 1.2, 1031, 1.0, 20); g = rng(3); E = []
    for i, (t, yaw, up, l, r) in enumerate(((.30, -70, 4, 2.2, .17), (.36, 165, 8, 2.0, .16), (.44, 20, -2, 2.3, .15), (.51, 235, 10, 1.7, .13), (.58, -45, 12, 1.8, .12), (.65, 120, 6, 1.4, .11), (.72, 200, 14, 1.3, .09), (.80, -10, 20, 1.0, .08), (.87, 170, 26, .8, .06))): b = bow(along(P, t), yaw, up, l, .25, 0, .06); w.limb(b, [r, r * .75, r * .5, r * .2], r, 7); w.limb(bow(along(b, .55), yaw + (55 if i % 2 else -55), up - 4, l * .42, .2), [r * .55, r * .45, r * .3, r * .15], r * .4, 5); E.append(b)
    b = w.skin(1250, BARK['bark'], BARK['light'], BARK['dark'], .06, gnarl=.10); L = [b]; sn = []
    for i, q in enumerate(E):
        for t in (.45, .80): p = along(q, t); sn.append((p + V(0, 0, .13), (.36, .17, .11), R(0, 0, math.degrees(math.atan2(*(q[-1] - q[0])[[1, 0]])))))
        for t in (.35, .58, .85): p = along(q, t); L.append(icicle(p - V(0, 0, .04), g.uniform(.25, .75)))
    L.append(pillows(sn, 420, FROST, .06, .05)); q = along(E[2], .62); L.append(at(owl(1.7, '#eef2ff', '#ffffff', 'amber'), q + V(0, 0, .12), (0, 0, 30))); q = along(P, .985); s = fuse(L); s.w[:] = 0; s.hand = dict(sun=.24); return s
MAKE['deadfir_a'] = deadfir_a
def icetree_a():      # every spring it blossoms, in ice
    P = [(0, 0, 0), (.25, 0, 1.1), (-.10, 0, 2.3), (.25, 0, 3.5), (.1, 0, 4.4)]; B = [(.45, 175, 34, 2.0, .17, (1.45, 1.25, .95)), (.60, 10, 36, 2.1, .15, (1.4, 1.25, .95)), (.75, 95, 44, 1.6, .13, (1.15, 1.0, .8)), (.78, -85, 40, 1.7, .13, (1.2, 1.05, .8))]; crown = lambda C_, cols, n, size, seed, **kw: fine(C_, cols, n, size, seed, low=-.6, droop=.3, out=.5, sway=.30, hue=(-6, 6), lit=.16, litcol=['#9ff0ff', '#ffc6ea', '#ffffff'], lita=.25, mix_='#ffb4de', share=.34)
    return tree(1041, P, [.36, .28, .23, .18, .12], B, ('#4a50c8', '#5a96f0', '#8fd4ff', '#d8f2ff', '#ffffff'), 1550, .36, '#5f8ee8', 6, 1.2, 640, [(.1, 0, 5.75, 1.6, 1.45, 1.1)], light='#d4f2ff', dark='#3f4cc0', moss=None, twist=1.1, crown_=crown, lift=.35)
MAKE['icetree_a'] = icetree_a
def icetree_b():      # a willow of icicles; when the wind goes through it, it rings
    P = [(0, 0, 0), (-.3, 0, 1.3), (.05, 0, 2.8), (-.1, 0, 4.2), (.1, 0, 5.4)]; w = Wood(1051); w.limb(np.concatenate([[(0, 0, -.5)], P]), [.36, .36, .29, .24, .18, .10], n=20); w.roots(6, .36, 1.1, 1051, 1.0, 10); g = rng(6); S = []
    for i in range(11): t = .62 + .36 * (i / 10); yaw = i * 137.5; l = g.uniform(1.7, 2.5) * (1.1 - .35 * i / 10); a = along(P, t); d = pol(yaw, 0); q = [a, a + d * l * .35 + V(0, 0, .75), a + d * l * .75 + V(0, 0, .95), a + d * l * 1.08 + V(0, 0, .55)]; w.limb(q, [.10, .075, .05, .025], .08, 8); S += [(along(q, u), i) for u in (.38, .52, .66, .80, .92, 1.0)]
    b = w.skin(900, '#5f8ee8', '#d4f2ff', '#3f4cc0', .055, gnarl=.05); b.a[:] = .75; PP, DD, NN, W_, LN, C0, C1, WW, KK = [], [], [], [], [], [], [], [], []
    for p, i in S:
        a = g.uniform(0, 360); p = p + pol(a, 0, .10); n = g.randint(4, 7); z = 0; k = g.rand(); c = (('#8fe4ff', '#e8fcff'), ('#ffb0de', '#fff0fa'), ('#7fb8ff', '#d8f0ff'))[(0, 1, 0, 2, 0)[g.randint(5)]]
        for j in range(n):
            l = g.uniform(.34, .52) * (1.1 - .10 * j)
            if p[2] - z - l < .45: break
            for q in (0, 90): PP.append(p - V(0, 0, z)); DD.append(V(g.normal() * .05, g.normal() * .05, -1)); NN.append(pol(a + q + j * 40)); W_.append(.11 * (1.1 - .1 * j)); LN.append(l); C0.append(C(c[0])); C1.append(C(c[1])); WW.append(.18 + .13 * j); KK.append(k)
            z += l * .93
    m = len(PP); st = fuse([kites(np.array(PP), np.array(DD), np.array(NN), np.array(W_), np.array(LN), np.array(C0), np.array(C1), .45, .1, .5, a=.30)]); r = len(st.p) // m; st.w = np.repeat(np.array(WW), r) + np.tile(np.linspace(0, .13, r), m); st.k = np.repeat(np.array(KK), r); s = fuse([b, st, frost(b, 9, .24, .12, 2, .5, 3.5, 150)]); s.hand = dict(sun=.24); return s
MAKE['icetree_b'] = icetree_b
# ---------------------------------------------------------------- low growth
def frostflower_a():
    H = [head('star', r, c, h, i, n=6, a=.42) for i, (r, c, h) in enumerate(((.15, '#8fe0ff', '#ffffff'), (.12, '#ffb2e0', '#fff4c8'), (.135, '#b8a4ff', '#ffffff')))]; g = rng(4); m = 9; D = np.array([pol(i * 137.5, g.uniform(25, 60)) for i in range(m)]); L = kites(np.array([pol(i * 137.5, 0, .10 + .03 * (i % 4)) for i in range(m)]) - [0, 0, .06], D, -D + [0, 0, 1.4], .09, [g.uniform(.22, .34) for _ in range(m)], '#4a8ee8', '#d4f6ff', .4, .15, .35); return fuse([patch(H, 9, (.16, .36), .40, 1061, '#5fa8e8', .028, 18), L]), dict(sun=.15)
MAKE['frostflower_a'] = frostflower_a
def bush_a():      # red berries under the snow, and one who knows of them
    s = bush([(0, 0, .38, .56, .50, .36), (.46, -.05, .28, .40, .38, .28), (-.48, .06, .28, .40, .38, .28)], ('#2a2c82', '#23608c', '#2f8f92', '#7cc8a8', '#c8ecc8'), 210, .22, 1071, shape='kite', heart=.87, heartlit=.88); g = rng(5); o = []
    for x, y, z, r in ((0, 0, .38, .54), (.46, -.05, .28, .40), (-.48, .06, .28, .40)):
        for i in range(5): d = pol(g.uniform(180, 360), g.uniform(-5, 45)); p = V(x, y, z) + d * [r, r * .92, r * .72] * 1.02; o += [ball(p + g.normal(0, .035, 3), .052, '#f2304a', 4, 2) for _ in range(2)]
    f = fuse(o); f.w[:] = .3; sn = pillows([((0, .05, .66), (.44, .36, .13), None), ((.44, 0, .50), (.28, .25, .10), None), ((-.46, .10, .50), (.28, .25, .10), None), ((-.22, .0, .60), (.25, .25, .10), None)], 130, FROST, .055, .08, .2); return fuse([s, f, sn, at(bird(1.35, '#8a7ac0', '#ff6a4a', '#3a3480'), (.08, -.06, .705), (0, 0, -25))])
MAKE['bush_a'] = bush_a
# ---------------------------------------------------------------- stones
def ff(P, seed): return at(frostflower_a()[0], (*P, 0), (0, 0, seed * 50), .62)
def rock_a(): b = stones([((1.55, 1.25, 1.2), (0, 0), (6, -10, 0), 380), ((.7, .6, .5), (.85, -.35), 40, 120)], 1081); return fuse([b, frost(b, 10, .34, .19, 1, .50, .35, 260), heap([(-.55, -.55, .0, .55, .35, .22, 20), (.5, .5, .0, .6, .4, .3, 0)], 80), hanging(b, [(-.62, -.45, -.5, .3), (.62, -.35, -.5, .25)])])
MAKE['rock_a'] = rock_a
def rock_b():      # ice has got into it and is taking it apart
    b = stones([((.95, .95, 1.75), (-.42, .05), (4, -10, 10), 260), ((.85, .85, 1.35), (.45, .10), (0, 13, 50), 220)], 1087); k = shards([(1.55, .20, (.02, -.05), -90, 4, CY), (1.0, .16, (.05, -.34), -80, 18, BLU), (.62, .12, (-.20, -.45), -120, 30, CY), (.5, .10, (.32, -.46), -50, 34, PINK)], 1087); lit_by(b, [(0, -.1, .6), (0, -.2, 1.1)], '#7fdcff', .70, .85, .6); return fuse([b, k, frost(b, 7, .24, .14, 2, .55, .6, 180), heap([(-.7, -.4, .0, .45, .3, .18, 0)], 40)])
MAKE['rock_b'] = rock_b
def rock_c():      # a seal pup has found the one flat place
    b = stones([((2.0, 1.5, .8), (0, 0), (0, 5, 0), 380), ((.6, .5, .45), (-1.05, -.4), 70, 110)], 1093); sn = frost(b, 12, .40, .15, 3, .6, .2, 260); q = onto(fuse([b, sn]))((.15, -.15, 9), (0, 0, -1)); return fuse([b, sn, at(seal(1.15), q[0] - [0, 0, .03], (0, 0, -24)), heap([(.8, -.55, .0, .5, .35, .2, 0)], 40)])
MAKE['rock_c'] = rock_c
def boulder_a():      # asleep under his snow cap, with an icy beard
    b = stones([((3.0, 2.6, 4.1), (0, .1), (0, 0, 12), 620), ((1.1, .9, .8), (1.65, -.75), 40, 140)], 1097); hit = onto(b); L = [b, frost(b, 16, .62, .34, 4, .50, 2.0, 400)]; g = rng(2)
    for x in (-.45, .45): q = hit((x, -9, 1.62), (0, 1, 0)); L.append(at(pipe([(-.26, 0, .03), (-.12, -.03, -.08), (.12, -.03, -.08), (.26, 0, .03)], .045, 5, 5, '#3a3480'), q[0], facing(q[1]))); q = hit((x, -9, 1.92), (0, 1, 0)); L.append(at(ball((0, 0, 0), (.36, .13, .11), STONE, 8, 5, .06, 3), q[0], facing(unit(q[1] + [0, 0, .2]))))
    q = hit((0, -9, 1.36), (0, 1, 0)); L.append(at(ball((0, 0, 0), (.21, .22, .27), tone(C(STONE), 1.08), 8, 6, .05, 5), q[0] + V(0, .04, 0))); L.append(heap([(0, q[0][1] - .01, 1.06, .52, .14, .12, 0)], 50, .06))
    for i, x in enumerate(np.linspace(-.52, .52, 8)): z = 1.04 + .05 * abs(x); r = hit((x, -9, z), (0, 1, 0)); L.append(icicle(r[0] + V(0, -.05, .05), .22 + .42 * (1 - (x / .62) ** 2) + g.uniform(-.06, .06), .062))
    L.append(heap([(-1.1, -1.0, .0, .8, .5, .32, 20), (1.0, -1.3, .0, .7, .4, .25, 0)], 90)); return fuse(L)
MAKE['boulder_a'] = boulder_a
def boulder_b():      # in its lee stands somebody small who does not mind the cold
    b = stones([((2.3, 2.0, 3.0), (.55, .35), (-6, 8, 20), 560)], 1103); sm = [ball((0, 0, .34), (.42, .40, .38), 'white', 11, 8, .04, 1), ball((.01, 0, .88), (.30, .29, .28), 'white', 10, 7, .04, 2), ball((.02, 0, 1.30), (.21, .20, .20), 'white', 10, 7, .03, 3)]; sm = [snowy(x, FROST) for x in sm]; o = [horn([(.02, -.18, 1.30), (.05, -.42, 1.28)], .042, 5, '#ff8a2a', 2)] + dots([(-.06, -.185, 1.36), (.10, -.185, 1.36)], .026) + dots([(.01, -.29, .96), (.01, -.30, .84)], .028) + [pipe([(x * .26, 0, .95), (x * .52, -.04, 1.12), (x * .72, -.06, 1.05 + .22 * (x > 0))], [.022, .018, .010], 4, 3, '#8a5a6a') for x in (1, -1)] + [scarf((.015, 0, 1.12), .19, (0, 0, 1), 1, '#3f7ff0', .42, .72)]; top = at(fuse([crisp(turn([(.24, 0), (.25, .025), (.155, .03), (.15, .22), (.165, .235), (0, .24)], 11, '#7a4aa8'), 30), turn([(.158, .035), (.158, .085)], 11, 'amber')]), (.03, .02, 1.45), (6, 9, 0)); man = still_(fuse([sm, o, top])); return fuse([b, frost(b, 11, .50, .28, 5, .5, 1.6, 300), at(man, (-1.12, -.62, .0), (0, 0, -22)), heap([(-1.0, -.55, .0, .85, .6, .16, 0), (1.3, -.7, 0, .8, .5, .32, 10)], 100)])
MAKE['boulder_b'] = boulder_b
def mount(seed, B, tris, snow, vox=.13, cut=None): b = hewn(B, tris, STONE, vox, .05, .10, SLIT, None, .5, 29, BANDS, seed, 9, -1.6, (.76, .97), cut=cut); n, r, th, t, up, z0 = snow; return b, frost(b, n, r, th, seed, up, z0, t, gap=.7)
def cliff_a():      # the waterfall stopped one night in the middle of a word
    B = [((-2.8, .4, 2.6), (1.5, 1.9, 6.0), (2, 5, 9), 1111, .16), ((2.7, .4, 2.2), (1.45, 1.9, 5.6), (-2, -5, -9), 1112, .16), ((0, 1.3, 2.6), (1.9, 1.2, 5.8), (0, 0, 4), 1113), ((-3.2, -1.3, -.3), (.95, .8, 2.2), (0, -7, 14), 1114, .2), ((3.1, -1.4, -.5), (.95, .8, 1.8), (0, 8, -18), 1115, .2)]; b, sn = mount(1111, B, 1100, (22, .70, .30, 420, .60, 1.2)); f = Field((-2.3, -2.6, -1.0), (2.3, 1.4, 9.0), .13); g = rng(5)
    for i, x in enumerate((-1.25, -.75, -.25, .25, .75, 1.25)): y = -.55 - .30 * math.cos(x * 1.2); z1 = (1.3, .1, -.6, -.6, .4, 2.2)[i]; f.limb((x * .92, .2, 8.3), (x, y, 7.3), .42, .40, .22); f.limb((x, y, 7.4), (x * 1.05, y - .28, z1), .40, (.16, .34, .46, .44, .30, .10)[i], .14)
    f.ell((0, -.95, -.15), (1.75, 1.15, .62), .3); f.ell((-.95, -1.2, .1), (.7, .6, .45), .2); f.halve(2, -.8, 1); w = icy(f.mesh(950), -.6, 8.2, .42, 5, .07, .55); lit_by(b, [(0, -.3, z) for z in (.5, 2.2, 4, 5.8, 7.2)], '#8fe0ff', 1.6, .6, .75); return fuse([b, sn, w, [icicle((x, -.80, z), l, .09) for x, z, l in ((-1.55, 6.7, 1.3), (1.62, 6.6, 1.7), (-1.72, 6.9, .8), (1.85, 6.9, .9))], heap([(0, .1, 8.45, 1.7, 1.0, .42, 0), (-2.0, -2.0, -.05, 1.1, .6, .40, 8), (2.1, -2.0, -.05, 1.0, .6, .36, -8)], 220, .20)])
MAKE['cliff_a'] = cliff_a
def cliff_b():      # the glacier's own wall, with the blue of a thousand years in its cracks
    B = [((-3.1, .3, 2.4), (1.25, 1.9, 5.5), (3, 4, 7), 1121, .08), ((-1.1, .1, 3.1), (1.25, 1.9, 6.1), (-3, -4, -9), 1122, .10), ((1.0, .4, 2.5), (1.25, 1.8, 5.8), (2, 5, 12), 1123, .08), ((3.0, .2, 1.9), (1.3, 1.9, 5.2), (-2, -5, -7), 1124, .10), ((-2.2, -1.6, -.1), (.95, .75, 2.5), (-7, 6, 20), 1125, .15), ((.2, -1.75, -.5), (.95, .7, 1.8), (-6, -6, -14), 1126, .12), ((2.2, -1.6, -.3), (.95, .8, 2.2), (-6, 4, 26), 1127, .15), ((-3.7, -1.4, -.8), (.6, .7, 1.5), (0, 0, 10), 1128)]; s = ice(B, 1700, .13, 1121, -1.0, 8.6, .55, tight=(.80, .98)); v = [crack(s, P, w, '#1f6cff', .10) for P, w in (([(-2.1, 6.2), (-1.95, 5.0), (-2.15, 3.8), (-1.95, 2.8)], .14), ([(1.95, 5.6), (2.05, 4.4), (1.9, 3.2), (2.1, 2.2)], .13), ([(-.6, 4.6), (-.9, 3.4), (-.5, 2.4)], .10))]; return fuse([s, v, frost(s, 24, .68, .30, 6, .62, 1.2, 460, gap=.7), heap([(-1.0, -2.2, -.05, 1.1, .5, .36, 5), (2.9, -2.1, -.05, 1.0, .5, .34, -6)], 90, .20), hanging(s, [(-2.4, -1.4, 3.0, .7), (1.3, -1.4, 3.0, .8)])])
MAKE['cliff_b'] = cliff_b
# ---------------------------------------------------------------- ice
def ringed_snow(r, seed, n=5): return heap([(math.cos(a) * r, math.sin(a) * r, -.02, r * .62, r * .48, r * .26, math.degrees(a) + 90) for a in np.arange(n) / n * TAU + seed], 44 * n)
MAKE['iceshard_a'] = lambda: fuse([shards([(1.05, .17, (0, 0), 70, 5, CY), (.70, .13, (-.20, -.03), 185, 20, BLU), (.52, .11, (.20, -.05), -10, 26, CY), (.38, .09, (.02, -.20), -85, 32, PINK)], 1131), ringed_snow(.30, 1, 4)])
def claw(p, yaw, h, r, seed, lean=.75, n=5, seg=6):      # ice the wind has drawn out while it froze
    d = pol(yaw, 0); g = rng(seed); s = horn([V(0, 0, -.25 - .05 * h), d * h * .04 + V(0, 0, h * .35), d * h * .22 * lean + V(0, 0, h * .72), d * h * .62 * lean + V(0, 0, h)], r, n, CY, seg, .02, flat=.72, up=d, power=.75); s = crisp(s, 24); return at(icy(s, 0, h, .50, seed, .10, .85, .26), (*p, 0) if len(p) == 2 else p)
MAKE['iceshard_b'] = lambda: fuse([claw((-.25, 0), 8, 1.9, .30, 1), claw((.25, -.12), -4, 1.35, .24, 2), claw((-.55, -.25), 14, 1.0, .19, 3), claw((.55, -.28), -10, .75, .16, 4), claw((0, .32), 20, 1.3, .20, 5), ringed_snow(.55, 2, 5)])
MAKE['iceshard_c'] = lambda: fuse([shards([(2.9, .36, (0, .05), 110, 4, CY, 6), (2.0, .28, (-.40, 0), 180, 14, BLU, 6), (1.7, .26, (.40, -.05), 0, 18, CY, 5), (1.0, .18, (.02, -.42), -90, 22, PINK), (.75, .15, (-.45, -.42), -130, 32, VIO), (.6, .12, (.46, -.44), -45, 36, CY)], 1133), ringed_snow(.62, 3, 6)])
def iceshard_d():      # four metres. A sword has frozen into it, hilt out; nobody has got it loose
    k = shards([(4.0, .52, (-.10, .1), 160, 5, CY, 6), (3.0, .42, (.55, .1), 10, 13, BLU, 6), (2.5, .36, (-.75, 0), 185, 17, CY, 6), (1.6, .27, (-.35, -.58), -110, 17, VIO), (1.1, .20, (1.0, -.35), -20, 34, PINK), (.8, .16, (-.95, -.62), -140, 36, CY)], 1137); h = fuse([crisp(slab([(-.055, -.75), (.055, -.75), (.055, 0), (-.055, 0)], .035, .012, 'steel'), 25), box((.44, .08, .07), .02, 'gold', at_=(0, 0, .03)), pipe([(0, 0, .06), (0, 0, .34)], .032, 6, 2, '#8a3a5a'), ball((0, 0, .38), .055, 'gold', 7, 5)]); h.normals(); metal(h, 'gold', (np.abs(h.p[:, 0]) > .06) | (h.p[:, 2] > .34)); metal(h, 'steel', h.p[:, 2] < -.02); q = onto(k)((.18, -9, 1.55), (0, 1, 0)); return fuse([k, at(h, q[0] + V(.03, -.30, .16), aim((.35, -.70, .58))) if q is not None else None, ringed_snow(.95, 4, 7)])
MAKE['iceshard_d'] = iceshard_d
def icespire_a():      # 12 m: a wave of ice that stood up in the wind and stayed
    L = [claw((x, y), yaw, h, r, 1141 + i, lean, 7, 11) for i, (x, y, yaw, h, r, lean) in enumerate(((-.5, .2, 6, 12.6, 1.55, .62), (1.5, -.1, -4, 9.2, 1.20, .66), (-2.1, -.2, 12, 7.0, 1.05, .70), (.4, -1.35, -2, 5.6, .85, .72), (3.0, .2, -10, 5.2, .80, .70), (-1.4, -1.5, 16, 3.6, .62, .74), (1.9, -1.6, -14, 2.9, .50, .74), (.6, 1.6, 10, 6.2, .95, .66)))]; s = fuse(L); lit_by(s, [(0, -.4, .8), (.8, -.8, .6)], '#4f8cff', 2.2, .45, .5); return fuse([s, frost(s, 6, .34, .18, 7, .45, .6, 110), heap([(-1.6, -1.9, .0, 1.5, .8, .55, 10), (1.6, -2.0, .0, 1.3, .7, .46, -10), (0, 1.9, 0, 2.2, .9, .5, 0), (3.5, -.5, 0, .8, .9, .4, 0), (-3.0, -.2, 0, .9, 1.0, .45, 0)], 260, .20)])
MAKE['icespire_a'] = icespire_a
def icespire_b():      # 18 m: a hand of ice, and in it a light that nobody has seen go out
    L = []
    for i, (a, R_, h, r, lean) in enumerate(((95, 2.3, 18.4, 1.75, .20), (32, 2.8, 12.6, 1.35, .30), (158, 2.8, 14.2, 1.45, .27), (-18, 3.1, 8.4, 1.10, .40), (206, 3.1, 9.6, 1.15, .38), (-46, 3.4, 4.4, .75, .36), (228, 3.4, 5.0, .80, .36), (-80, 3.7, 1.9, .42, .30))): p = pol(a, 0, R_); L.append(claw((p[0], p[1]), a + 180, h, r, 1151 + i, lean, 7, 11))
    s = fuse(L); H = [(0, -.2, z) for z in (2.8, 4.2, 5.6)]; lit_by(s, H, '#ffc2ea', 2.3, .72, .40); lit_by(s, [(0, 0, .2)], '#3f78f8', 2.6, .5, .5); hr = fuse([at(prism(3.3, .86, 6, '#ff62bc', '#fff0fa', .42, 9, .04, 0, base=1.0), (0, -.2, 4.0)), at(prism(1.7, .85, 6, '#ff62bc', '#fff0fa', .9, 9, .04, 0, base=1.0), (0, -.2, 4.05), (180, 0, 0)), [at(shard(h, h * .22, 5, i, c, .22, h * .3), p, (14 * i, 24, 0)) for i, (h, c, p) in enumerate(((.60, CY, (-1.15, -.6, 3.3)), (.50, PINK, (1.15, -.6, 5.0)), (.40, CY, (.55, -1.1, 2.7)), (.36, PINK, (-.85, -.9, 6.0))))]]); return fuse([s, hr, heap([(-1.9, -2.6, .0, 1.5, .8, .50, 20), (2.0, -2.6, .0, 1.4, .8, .46, -20), (3.4, .2, 0, .9, 1.2, .5, 0), (-3.4, .2, 0, .9, 1.2, .5, 0), (0, 2.9, 0, 2.2, .9, .6, 0), (0, 0, -.05, 2.4, 2.2, .24, 0)], 300, .22)])
MAKE['icespire_b'] = icespire_b
def icicles_a():
    g = rng(3); L = [heap([(x, 0, .02, .34, .18, .10, 0) for x in np.linspace(-.85, .85, 5)], 120, .055)]
    for i, x in enumerate(np.linspace(-.92, .92, 11)): L.append(icicle((x + g.uniform(-.04, .04), g.uniform(-.07, .07), 0), (.45, .8, .35, 1.25, .6, 1.6, .9, .4, 1.1, .55, .3)[i], None, i))
    return fuse(L), dict(low=0, ground=-9)
MAKE['icicles_a'] = icicles_a
def snowdrift_a():      # a wave that froze as it broke
    U = np.linspace(-1, 1, 13); S = np.array([(1.35, -.22), (1.05, .10), (.60, .42), (.18, .74), (-.22, .93), (-.56, .92), (-.78, .74), (-.74, .56), (-.52, .46), (-.44, .28), (-.62, .08), (-1.0, -.22)]); P = []
    for i, u in enumerate(U): h = (1 - abs(u) ** 2.4) ** .7 if abs(u) < 1 else .0; h = max(.04, h) * (1 + .10 * math.sin(u * 5)); c = .35 + .65 * h; P.append(np.stack([np.full(len(S), u * 2.05) + S[:, 1] * .25, S[:, 0] * c + .22 * math.sin(u * 2.6), np.where(S[:, 1] > 0, S[:, 1] * h * 1.12, S[:, 1])], 1))
    m, n = len(P), len(S); i, k = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); s = Skin(np.array(P).reshape(-1, 3), np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])); s.normals(); s = s if s.n[n * 6 + 3][2] > 0 else Skin(s.p, s.f[:, ::-1]); s.normals(); snowy(s, FROST); dye(s, '#7fc8ff', ss(-.1, -.8, s.n[:, 2]) * .7); s.a[:] = .95; return fuse([s, shards([(.42, .08, (1.45, -.72), -40, 24, CY), (.28, .06, (1.25, -.80), -100, 30, PINK)], 1161)])
MAKE['snowdrift_a'] = snowdrift_a
def snowdrift_b():      # warm enough, if one has a tail
    d = heap([(-1.0, .25, .05, 1.15, .95, .55, 8), (.9, .45, .05, 1.2, .8, .62, -10), (0, .85, .05, 1.4, .7, .70, 0), (.1, -.35, -.05, 1.3, .75, .22, 0), (1.5, -.2, 0, .7, .5, .25, 0), (-1.6, -.25, 0, .6, .45, .22, 0)], 420, .12); q = onto(d)((-.05, -.22, 9), (0, 0, -1)); return fuse([d, at(fox(1.55, '#ff9450', '#fff4ee', '#b04a86'), q[0] - [0, 0, .10], (0, 0, 14))])
MAKE['snowdrift_b'] = snowdrift_b
# ---------------------------------------------------------------- what lies about
def log_a():      # somebody has moved in
    w = Wood(1171); w.limb([(-1.8, .1, .40), (-.6, -.04, .42), (.6, .04, .39), (1.75, -.04, .36)], [.42, .41, .38, .35], n=10); w.limb([(-.5, .1, .5), (-.65, .35, .95), (-.55, .45, 1.2)], [.12, .09, .05], .1, 5); b = w.skin(620, BARK['bark'], BARK['light'], BARK['dark'], .045, gnarl=0); hole = at(ball((0, 0, 0), (.27, .27, .04), '#241f5c', 12, 5), (1.98, -.05, .36), aim((1, -.10, 0))); rim = at(turn([(.26, 0), (.34, .03), (.36, -.03)], 12, '#d8b0c8'), (1.97, -.05, .36), aim((1, -.10, 0))); e = at(ends_of(0, .40, 4, n=10), (-2.05, .13, .40), aim((-1, .1, 0)))
    er = [pipe([(1.75, -.05, .34), (2.12, -.10, .34), (2.28, -.16, .50)], [.09, .085, .075], 7, 5, '#fbfcff'), ball((2.31, -.20, .58), (.085, .10, .078), '#ffffff', 8, 6), ball((2.335, -.29, .565), (.016, .012, .012), 'ink', 5, 4)] + dots([(2.275, -.262, .605), (2.365, -.255, .605)], .015) + [ball((x, -.165, .645), (.024, .014, .024), '#ffd0e4', 5, 4) for x in (2.262, 2.352)] + [pipe([(x, -.12, .36), (x + .015, -.22, .33)], .026, 4, 1, '#ffffff') for x in (2.06, 2.16)]
    return fuse([b, hole, rim, e, still_(fuse(er)), frost(b, 18, .30, .17, 6, .5, .45, 460), heap([(-1.0, -.50, .0, .9, .3, .22, 0), (.9, .45, 0, 1.0, .35, .25, 0)], 90)])
MAKE['log_a'] = log_a
def figure(pose, tris, seed, vox=.045):
    """a man of our proportions, under a coat of ice: pose gives the joints"""
    J = {k: V(*v) for k, v in pose.items()}; f = Field((-1.1, -1.1, -.15), (1.1, 1.1, 2.5), vox); hp, ch, nk, hd = J['hip'], J['chest'], J['neck'], J['head']; f.limb(hp, ch, .20, .25, .08); f.ell(ch + V(0, 0, .04), (.30, .21, .22), .08); f.limb(ch, nk, .15, .09, .06); f.ell(hd, (.165, .18, .195), .04)
    for s_ in 'lr': f.chain([hp + V(.10 if s_ == 'l' else -.10, 0, -.04), J['knee_' + s_], J['foot_' + s_]], [.14, .115, .10], .04); q = J['foot_' + s_]; f.ell(q + V(0, -.09, -.02), (.10, .19, .09), .05); f.chain([ch + V(.27 if s_ == 'l' else -.27, 0, .10), J['elbow_' + s_], J['hand_' + s_]], [.115, .085, .075], .04); f.ell(J['hand_' + s_], (.085, .085, .085), .03)
    if 'cloak' in J: f.chain([nk + V(0, .10, -.06), J['cloak'] + V(0, 0, .5), J['cloak']], [.17, .26, .34], .10)
    f.halve(2, -.12, 1); return f.mesh(tris)
def frozen(L, seed, z1=2.2, a=.60, k=.42):      # L: skins in their own colours; the ice lies over them
    s = fuse(L); s.normals() if s.n is None else None; c = s.c.copy(); s = icy(s, -.3, z1, a, seed, .14, .25, .26); s.c = mix(s.c, tone(c, .92, 1.25), k * np.clip(1.15 - .6 * ss(.2, 1, s.n[:, 2]), 0, 1)); return s
def paint_man(b, P, cloth_, legs, skin):
    b.c = np.broadcast_to(C(cloth_), b.p.shape).copy(); dye(b, legs, ss(P['hip'][2] + .02, P['hip'][2] - .06, b.p[:, 2])); dye(b, '#5a3a6a', ss(.32, .28, b.p[:, 2])); dye(b, skin, ss(P['neck'][2] + .02, P['neck'][2] + .08, b.p[:, 2]) * (np.linalg.norm((b.p - V(*P['head']))[:, :2], axis=1) < .30)); return b
def frozen_man_a():      # an explorer with a net. He had almost caught it; now it sits on his mitten
    RED, FUR, CAP = '#ee4a54', ('#a89cf0', '#e0dcff', '#ffffff', '#ffe4f2'), '#c8703a'
    P = dict(hip=(0, .05, .88), chest=(.0, -.02, 1.28), neck=(.0, -.06, 1.50), head=(.02, -.10, 1.72), knee_l=(.17, -.26, .50), foot_l=(.20, -.34, .10), knee_r=(-.16, .16, .46), foot_r=(-.22, .42, .10), elbow_l=(.40, -.36, 1.22), hand_l=(.24, -.68, 1.42), elbow_r=(-.50, .02, 1.50), hand_r=(-.56, -.16, 1.86)); b = figure(P, 800, 1181); paint_man(b, P, RED, '#5a4ab0', '#ffc8b4'); O = lambda q, *a: at(q, *a)
    coat = turn([(.43, .60), (.40, .74), (.33, .95), (.31, 1.18), (.29, 1.34), (.17, 1.50)], 12, RED, sq=(1, .90), bump=lambda a, z: .05 * np.sin(a * 6) * (z < .9)); tog = [pipe([(-.07, -.345 + .02 * i, z), (.07, -.345 + .02 * i, z)], .026, 5, 1, 'gold') for i, z in enumerate((.86, 1.02, 1.18))]
    ring = lambda c, r, z, m, k: [((c[0] + r * math.cos(t), c[1] + r * .9 * math.sin(t), z), (k * 1.25, k * 1.15, k), None) for t in np.arange(m) / m * TAU]; fur = pillows(ring((0, 0), .40, .60, 9, .095) + ring((0, -.05), .19, 1.50, 7, .085), 330, FUR, .042)
    H = V(.02, -.10, 1.74); cap = turn([(.215, .02), (.225, .10), (.195, .21), (.11, .29), (0, .31)], 11, CAP); flap = [at(ball((0, 0, 0), (.055, .105, .17), CAP, 8, 6), (x * .205, .01, -.06), (0, x * 10, 0)) for x in (1, -1)]; brim = pillows([((.0, -.195, .10), (.17, .06, .085), None), ((.155, -.12, .09), (.08, .09, .08), None), ((-.155, -.12, .09), (.08, .09, .08), None), ((.19, .08, .07), (.06, .12, .07), None), ((-.19, .08, .07), (.06, .12, .07), None), ((0, .20, .07), (.16, .06, .07), None), ((0, 0, .34), (.075, .075, .07), None), ((.215, -.01, -.20), (.05, .08, .05), None), ((-.215, -.01, -.20), (.05, .08, .05), None)], 330, FUR, .036)
    gog = [fuse([at(turn([(.075, 0), (.082, .03), (.062, .05), (.055, .035)], 9, 'gold'), (x * .085, -.225, .175), (76, 0, 0)), glow(at(turn([(.058, .034), (0, .045)], 9, '#7ff0ff'), (x * .085, -.225, .175), (76, 0, 0)), None, .25)]) for x in (1, -1)]; face = [ball((0, -.20, -.035), (.042, .045, .038), '#ff9a90', 7, 5)] + [ball((x * .078, -.176, .02), (.024, .016, .036), '#2a2360', 7, 5) for x in (1, -1)] + [ball((x * .125, -.145, -.05), (.035, .018, .025), '#ff9ab0', 6, 4) for x in (1, -1)] + [pipe([(-.055, -.176, -.085), (0, -.186, -.108), (.055, -.176, -.085)], .011, 4, 3, '#8a3a6a')]
    pack = [box((.42, .26, .50), .09, '#6a4ac8', at_=(0, .40, 1.18)), box((.30, .10, .22), .04, '#8a6ae0', at_=(0, .55, 1.08)), O(turn([(0, -.33), (.115, -.33), (.115, .33), (0, .33)], 9, '#3fc4b8'), (0, .40, 1.52), (0, 90, 0)), [O(turn([(.122, -.03), (.128, 0), (.122, .03)], 9, 'gold'), (x, .40, 1.52), (0, 90, 0)) for x in (-.18, .18)], O(turn([(0, 0), (.05, 0), (.05, .55), (0, .55)], 7, '#fff0d0'), (.27, .42, 1.0), (0, 14, 0))]
    mit = [ball(P['hand_l'], (.10, .12, .085), '#3fc4b8', 8, 6), ball(P['hand_r'], (.095, .095, .10), '#3fc4b8', 8, 6), ball(V(*P['hand_l']) + V(-.09, .02, .05), (.04, .05, .05), '#3fc4b8', 6, 4)]; cuffs = pillows([(V(*P['hand_l']) + V(.05, .10, -.06), (.10, .08, .10), None), (V(*P['hand_r']) + V(.02, .05, -.12), (.11, .11, .07), None)], 90, FUR, .042)
    A, B_ = V(-.60, .02, 1.40), V(-.50, -.42, 2.78); d = unit(B_ - A); pole = pipe([A - d * .25, lerp(A, B_, .5), B_], [.030, .028, .026], 6, 2, '#c98a4e'); M = facing(unit(V(.30, -.80, -.25)), d); rg = [B_ + d * .30 + M @ V(math.cos(t) * .30, 0, math.sin(t) * .30) for t in np.linspace(0, TAU, 13)]; hoop_ = pipe(rg, .024, 5, 12, 'gold'); back = M @ V(0, 1, 0); tip = B_ + d * .30 + back * .72 - V(0, 0, .22); T = lambda i, u: lerp(rg[i], tip, u) + V(0, 0, -.10) * math.sin(u * math.pi) + (rg[i] - (B_ + d * .30)) * .45 * math.sin(u * math.pi); net = [pipe([T(i, u) for u in (0, .33, .66, 1.0)], .010, 3, 3, '#f4f0ff', ends=(None, None)) for i in range(0, 12)] + [pipe([T(i % 12, u) for i in range(13)], .010, 3, 12, '#f4f0ff', ends=(None, None)) for u in (.24, .48, .72)]
    sc = scarf(V(.0, -.07, 1.47), .20, (0, -.12, 1), 1181, '#ffc83a', .55, 1.0); L = [b, coat, tog, pack, mit, [O(q, H) for q in [cap] + flap + face]]; body = frozen(L, 1181, 2.4, k=.54); bf = O(butterfly(1.45, '#ff4fb4', '#ffd23a'), V(*P['hand_l']) + V(0, -.02, .09), (0, 0, 25)); bf.w[:] = 0; bf.a[:] = .55; lit_by(body, [V(*P['hand_l']) + V(0, 0, .15)], '#ffb0e8', .40, .5, .7)
    return fuse([body, fur, [O(q, H) for q in [brim] + gog], cuffs, sc, pole, hoop_, net, bf, shards([(1.25, .24, (-.44, .28), 150, 12, CY), (.92, .20, (.40, .12), 20, 14, BLU), (.42, .11, (-.34, -.34), -120, 26, CY), (.34, .09, (.30, -.66), -60, 30, PINK), (.60, .15, (.10, .66), 90, 18, BLU)], 1183), frost(body, 13, .15, .08, 3, .5, .9, 170), heap([(0, .08, .0, .98, .84, .22, 0)], 70), icicle((.40, -.36, 1.12), .24, .03), icicle((-.50, .02, 1.40), .30, .032), icicle(tuple(rg[9]), .26, .026), icicle(tuple(rg[7]), .18, .022)])
MAKE['frozen_man_a'] = frozen_man_a
def frozen_man_b():      # he sat down to rest. His lantern is still alight
    P = dict(hip=(0, .18, .50), chest=(0, .06, .94), neck=(0, -.02, 1.18), head=(0, -.10, 1.37), knee_l=(.22, -.32, .62), foot_l=(.24, -.40, .10), knee_r=(-.24, -.24, .16), foot_r=(-.26, .36, .08), elbow_l=(.40, -.16, .98), hand_l=(.42, -.50, 1.16), elbow_r=(-.38, -.10, .74), hand_r=(-.18, -.36, .62), cloak=(0, .42, .30)); b = figure(P, 1050, 1191); paint_man(b, P, '#6a3aa8', '#6a3aa8', '#ffb8a8'); hood = turn([(.17, -.12), (.225, .0), (.215, .12), (.11, .25), (0, .31)], 9, '#6a3aa8'); br = horn([(0, -.24, 1.33), (.01, -.28, 1.18), (.0, -.24, 1.0)], .11, 6, '#fff0e6', 3, flat=.6); nose = ball((0, -.285, 1.38), (.035, .045, .045), '#ffb0a0', 6, 4); robe = pillows([((.08, -.05, .56), (.32, .34, .17), None), ((.23, -.33, .42), (.17, .15, .30), None), ((-.22, -.08, .30), (.22, .32, .28), None), ((0, .30, .35), (.42, .34, .38), None), ((0, .06, .92), (.31, .24, .30), None)], 420, vox=.055); robe.c = np.broadcast_to(C('#5a3aa8'), robe.p.shape).copy(); robe.snow = False; tr = turn([(.175, -.05), (.215, -.03), (.215, .03), (.175, .05)], 9, '#f4ecff', bump=lambda a, z: .06 * np.sin(a * 7 + z * 30)); eyes = [pipe([(x - .035, -.262, 1.415), (x, -.275, 1.402), (x + .035, -.262, 1.415)], .010, 4, 2, '#3a3480') for x in (-.065, .065)]; body = frozen([b, robe, at(hood, (0, -.02, 1.36), (-14, 0, 0)), at(tr, (0, -.115, 1.375), (78, 0, 0)), br, nose, eyes], 1191, 1.7); sf = pipe([(-.55, -.30, -.1), (-.50, -.32, .9), (-.42, -.30, 1.75)], [.035, .03, .035], 5, 5, '#8a5a7a'); ln = at(lantern(1.05), (.42, -.56, 1.10)); warm = [(.42, -.56, .84)]; lit_by(body, warm, '#ffd27a', .46, .70, .55); base = heap([(0, .1, .0, 1.05, .95, .24, 0), (-.05, .52, .10, .55, .40, .40, 0)], 130); lit_by(base, warm, '#ffcf80', .85, .6, .7); return fuse([body, sf, ln, base, frost(body, 11, .14, .08, 4, .5, .8, 150), shards([(.55, .12, (-.62, .35), 160, 20, CY), (.40, .10, (.55, .30), 10, 26, BLU)], 1193), icicle((.40, -.18, .90), .24, .03), icicle((-.42, -.30, 1.70), .22, .025)])
MAKE['frozen_man_b'] = frozen_man_b
def bones_a():      # the old bull; his tusks were too heavy for anybody to take
    f = Field((-1.0, -1.3, -.4), (1.0, 1.1, 1.75), .065); f.ell((0, .15, .95), (.62, .60, .66), .1); f.limb((0, -.10, .90), (0, -.55, .35), .48, .34, .2); f.ell((0, -.58, .80), (.17, .30, .20), .08, cut=True)
    for x in (1, -1): f.limb((x * .24, -.45, .55), (x * .34, -.85, .18), .24, .17, .12); f.ell((x * .52, -.28, .84), (.17, .24, .17), .05, cut=True); f.ell((x * .52, .25, .55), (.18, .30, .20), .1)
    f.halve(2, -.3, 1); b = f.mesh(900); b.c = np.broadcast_to(C('#f2e2d0'), b.p.shape).copy(); b.normals(); dye(b, '#8a80d8', ss(.2, -.85, b.n[:, 2]) * .65); dye(b, '#ffe8f0', ss(.5, 1, b.n[:, 2]) * .5)
    for c, r in (((.52, -.26, .84), (.17, .22, .16)), ((-.52, -.26, .84), (.17, .22, .16)), ((0, -.55, .80), (.16, .22, .18))): dye(b, '#3a3480', np.exp(-(np.linalg.norm((b.p - V(*c)) / np.array(r), axis=1) ** 4)) * .95)
    L = [b]
    for x in (1, -1): t = horn([(x * .33, -.80, .18), (x * .62, -1.45, .06), (x * .98, -1.95, .42), (x * .95, -2.05, 1.08), (x * .62, -1.85, 1.52)], .165, 8, '#fff0d8', 12, .10, power=.45); t.normals(); dye(t, '#c8a0c8', ss(.1, -.9, t.n[:, 2]) * .5); L.append(t)
    rb = [horn([(x * .10 + .1 * i, .95 + .42 * i, .20), (x * .62, 1.0 + .42 * i, .75 - .08 * i), (x * .78, .95 + .42 * i, 1.25 - .15 * i)], .062, 5, '#f2e2d0', 5, .3) for i in range(3) for x in (1, -1)]; return fuse([L, rb, frost(b, 8, .28, .14, 5, .55, .9, 170), heap([(0, .3, -.02, 1.1, .75, .30, 0), (.1, 1.5, 0, .95, .75, .26, 0), (-.75, -1.45, -.02, .55, .4, .14, 0)], 170), at(bird(1.3, '#6f8ff0', '#fff0f6', '#ffb53a'), (.60, -1.83, 1.50), (0, 0, 20))])
MAKE['bones_a'] = bones_a
if __name__ == '__main__': run('frostfang', MAKE)
