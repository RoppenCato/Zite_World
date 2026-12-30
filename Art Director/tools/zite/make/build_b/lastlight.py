"""Lastlight: a camp at the edge of the dark. Violet tents with stars sewn on, lanterns that nobody lets go out, and fat moths, each in love with its own lamp."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from saffra import *
from copperdig import pole, board, slat, bind, cluster, candle
VIO, IND, LIL, SIL, GOLDL, TEALL = '#7a5ae0', '#3f3a9c', '#b79cf4', '#e8e4fb', '#ffcf5e', '#7ff0f0'
LAST = dict(wall=VIO, stone=('#8a86b4', '#7a76a6', '#9a96c0'), trim=SIL, roof=(VIO,), wood='#8a6a72', leaf=IND, glass='#ffd06a', metal='gold', green=('#3f9a8a', '#5fc0a0', '#a2e4b4'), bloom=('#ff8fd0', '#ffffff', '#ffd86a'), cloth=(IND, 'gold'), under='#4a4478', plinth=('#7a76a6', '#6a6698', '#8a86b4'))
LW = ('#8a6a72', '#9a7a80', '#7a5c66')
def sheet_(T, col, z=0.0, both=True):
    """triangles [(x, y) x 3] lying flat at height z, seen from above, or from both sides"""
    P = np.array([[(x, y, z) for x, y in t] for t in T], float); d = P[:, 1] - P[:, 0]; e = P[:, 2] - P[:, 0]; w = d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0] < 0; P[w] = P[w][:, ::-1]; Q = np.concatenate([P, P[:, ::-1] - [0, 0, .004]]) if both else P; s = Skin(Q.reshape(-1, 3), [(i, i + 1, i + 2) for i in range(0, len(Q) * 3, 3)]); s.normals(); s.paint(C(col)); return s
def fan_(o, col, z=0.0, both=True): return sheet_([(o[0], o[i], o[i + 1]) for i in range(1, len(o) - 1)], col, z, both)
def moth(k=1.0, tilt=34, col='#fff3dc', w1='#f3e9ff', w2='#ffe6ef'):
    """a moth as fat as a bun, a hand long at k .3, its feet on the nought, its head to -y and a little down, so one sees its back: round pale wings, an eye spot on each, feathered feelers"""
    L = [shape_(ball((0, .10, .15), (.14, .23, .14), col, 9, 6)), shape_(ball((0, -.13, .17), (.13, .125, .125), sunny(C(col), .3), 8, 6)), shape_(ball((0, -.02, .19), (.155, .075, .145), '#ffffff', 9, 5))]
    for z in (.18, .26): L.append(shape_(ball((0, z, .15), (.128 - .5 * (z - .18), .026, .130 - .5 * (z - .18)), '#d9b8f0', 8, 5)))
    for sg in (1, -1):
        for x, y, rx, ry, a, c, rim, z in ((.34, -.02, .33, .25, -16, w1, '#d3bdf6', .20), (.27, .27, .24, .21, 34, w2, '#f6bcd4', .165)):      # fore and hind wing: broad ovals, a darker hem, the spot
            ov = lambda q, n=11: [(math.cos(u) * rx * q, math.sin(u) * ry * q) for u in np.arange(n) / n * TAU]; sp = lambda f, n, dx=0: [(math.cos(u) * ry * f + rx * .28 + dx, math.sin(u) * ry * f) for u in np.arange(n) / n * TAU]
            q = fuse([fan_(ov(1), rim), fan_(ov(.84), c, .006, False), fan_([(x_, y_) for x_, y_ in ov(.84)], c, -.006), fan_(sp(.44, 9), '#ffc861', .012, False), fan_(sp(.30, 8), '#6a4fc8', .017, False), fan_(sp(.11, 5, -.02), '#ffffff', .022, False)]); q = at(q, (x, y, 0), (0, 0, a)); q = at(q, (0, 0, z), (0, -13, 0)); L.append(q if sg > 0 else mirror(q))
        T = [((0, -.012), (.38, 0), (0, .012))] + [((.05 + i * .052, 0), (.075 + i * .052, 0), (.095 + i * .052, e * (.075 - .007 * i))) for i in range(6) for e in (1, -1)]; f = at(at(sheet_(T, '#ffc46a'), (0, 0, 0), (0, -34, 58)), (.045, -.20, .27)); L += [f if sg > 0 else mirror(f)]
        L += [ball((sg * .075, -.225, .205), (.043, .034, .050), 'ink', 6, 5), ball((sg * .086, -.254, .222), .014, 'white', 4, 3)]
    m = at(fuse(L), (0, 0, 0), (tilt, 0, 0)); return at(m, (0, 0, 0), (0, 0, 0), k)
def lant(p, k=1.0, col='#ffd06a'): return lantern(p, k, 0, col)
def tflame(h, r, seed=0):
    from anvilrest import flame
    s = flame(h, r, seed); t = np.clip(s.p[:, 2] / h, 0, 1); s.c = mix(mix('#eafff8', '#5ff0e8', np.clip(t * 1.8, 0, 1)), np.broadcast_to(C('#3f8af0'), s.p.shape), ss(.55, 1, t)); return s
def stars(P, r=.12, col=GOLDL): s = fuse([at(star8(r * (1 + .4 * (i % 3 == 0)), col, y=0, k=.42, n=4 + (i % 3 == 0)), p, aim(np.asarray(n, float), (0, 0, 1)) @ R(-90, 0, 0)) if 0 else on_(star8(r * (1 + .4 * (i % 3 == 0)), col, y=0, k=.42, n=4 + (i % 3 == 0)), p, n) for i, (p, n) in enumerate(P)]); s.a[:] = .30; return s
def on_(s, p, n):
    """a flat thing that faces -y laid on a surface at p whose outside is n"""
    n = unit(np.asarray(n, float)); u = np.array([0, 0, 1.0]); x = np.cross(-n, u) * -1; x = x / max(1e-6, np.linalg.norm(x)); z = np.cross(x, -n) * -1; z = z if z[2] > 0 else -z; x = np.cross(-n, z); M = np.stack([x, -n, z], 1); s = copy(s); s.p = s.p @ M.T + np.asarray(p, float) + n * .03; s.n = None; T = s.p[s.f]; f = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ n) < 0; s.f[f] = s.f[f][:, ::-1]; s.normals(); return s
def skyrow(Pr, el, z, n, r, seed=0, col=GOLDL, skip=0):
    """stars sewn on a turned tent whose profile is Pr, about height z"""
    g = rng(seed); L = []
    for i in range(n):
        a = (i + g.uniform(.2, .8)) / n * TAU; zz = z + g.uniform(-.25, .25); rr = np.interp(zz, [q[1] for q in Pr], [q[0] for q in Pr]); dr = (np.interp(zz + .1, [q[1] for q in Pr], [q[0] for q in Pr]) - np.interp(zz - .1, [q[1] for q in Pr], [q[0] for q in Pr])) / .2; am = math.degrees(a); am = (am + 180) % 360 - 180
        if abs(am) < skip: continue
        L.append(((math.sin(a) * rr, -math.cos(a) * rr * el, zz), (math.sin(a), -math.cos(a) / el, -dr)))
    return stars(L, r, col)
def tent_a():
    """a round tent with a tall crooked hat, stars on its hem, a lantern at its tip; a cot, a book, a moth above the door"""
    look(**LAST); P = [(2.62, 2.62), (2.05, 2.92), (1.25, 3.45), (.62, 4.05), (.20, 4.75), (.06, 5.05)]; el = .98; L = [gores(P, 12, (VIO, IND), el, scal=.30, turn_=0), gores([(2.42, 0), (2.48, 1.3), (2.52, 2.66)], 12, (SIL, LIL), el, skip=lambda a: abs(a) < 44, th=.05)]; tilt = lambda s: warp([s], lean((.30, .10), 0, 5))[0]; L = [tilt(q) for q in L] + [tilt(skyrow(P, el, 3.05, 11, .15, 3)), tilt(skyrow(P, el, 3.75, 6, .11, 4))]
    for sg in (1, -1): b = math.radians(45); x, y = math.sin(b) * 2.44, -math.cos(b) * 2.44 * el; L += [curtain(sg * x, y, 2.64, VIO), pole((sg * x * 1.03, y * 1.03, -.2), (sg * x * 1.03, y * 1.03, 2.72), .06, 3 + sg, LW)]
    top = tilt(ball((0, 0, 5.05), .02, 'gold', 4, 3)).p.mean(0); L += [shape_(turn([(.08, 0), (.07, 3.7)], 6, C(ST['wood']))), gilt(sweep([top + [0, 0, -.1], top + [.10, 0, .35], top + [.42, 0, .42], top + [.55, 0, .22]], .05, .05, (0, 1, 0), col='gold')), lant(tuple(top + [.55, 0, .20]), 1.15), at(moth(.8), tuple(top + [.62, -.05, .16]), (0, 0, 40)), lant((1.05, -2.42, 2.66), .95)]
    L += [at(rug(2.2, 2.4, (IND, GOLDL, VIO), fringe=False), (0, .1, .01)), block((.95, 2.0, .30), (.95, .65, .02), 'wood'), block((.90, 1.95, .16), (.95, .65, .32), SIL), block((.94, 1.2, .10), (.95, .30, .42), VIO), at(cushion(.30, GOLDL, (0, 0, 0), .2), (.95, 1.35, .46)), at(crate_(.55), (-.95, 1.1, 0)), at(candle(.26, .06, (0, 0, 0), 3), (-.95, 1.1, .55)), at(fuse([block((.34, .24, .05), (0, 0, 0), '#ff8fb0'), block((.31, .22, .05), (0, .01, .045), 'white')]), (-.75, .98, .55), (0, 0, 20))]
    for i in range(5): b = math.radians((62, 105, 180, 255, 298)[i]); u = V(math.sin(b), -math.cos(b), 0); L += [rope([u * 2.55 + [0, 0, 2.62], u * 2.75 + [0, 0, 1.3], u * 2.95 + [0, 0, .02]], .018, n=3), block((.07, .07, .3), tuple(u * 2.95 + V(0, 0, -.1)), 'wood')]
    return L, None
def crate_(s): return block((s, s, s), (0, 0, 0), '#9a7a80')
def tent_b():
    """a long tent with a ridge like a ship's back, a horn of wood at both ends and a string of little lanterns between them; two rolled beds and a drum for a table"""
    look(**LAST); L = []; m = 8; Y = np.linspace(-2.45, 2.3, m + 1); rz = lambda y: 3.15 + .62 * (abs(y + .07) / 2.4) ** 2.2; ex = 2.42
    for i in range(m):
        for sg in (1, -1): net = np.array([[(sg * ex * (u ** 1.25), y, .42 + (rz(y) - .42) * (1 - u) ** (1.0 + .45 * u) + .02) for u in np.linspace(0, 1, 6)] for y in (Y[i], Y[i + 1])]); s = cloth(net, (LIL, VIO)[i % 2], .035); s.w[:] = 0; L += [s, crisp(slab([(sg * ex - .02, .44), (sg * ex + .02, .44), (sg * (ex + .10), .12)], Y[1] - Y[0], .003, C((LIL, VIO)[i % 2])), 40)]; L[-1].p[:, 1] += (Y[i] + Y[i + 1]) / 2
    zf = lambda x: .42 + (3.6 - .42) * (1 - (abs(x) / ex) ** .8) ** 1.25; X = np.linspace(-2.2, 2.2, 11); bk = np.array([[(x, 2.12, z) for x in X] for z in (0, 1)]); bk[1, :, 2] = [min(3.4, max(.4, zf(x))) for x in X]; L.append(cloth(bk, SIL, .04))
    for y in (-2.45, 2.3): z = rz(y); L += [bar((-ex * 1.02, y, .1), (.22, y, z + .55), .10, .10, LW[0], (0, -1, 0)), bar((ex * 1.02, y, .1), (-.22, y, z + .55), .10, .10, LW[1], (0, -1, 0)), bind((0, y, z + .20), .17, (0, 1, 0)), at(gilt(ball((0, 0, 0), .07, n=6, m=4)), (.24, y, z + .60)), at(gilt(ball((0, 0, 0), .07, n=6, m=4)), (-.24, y, z + .60))]
    L += [sweep([(0, y, rz(y) + .04) for y in np.linspace(-2.45, 2.3, 9)], .14, .10, (0, 0, 1), col='wood'), rope([(0, -2.45, 4.45), (0, -.1, 3.72), (0, 2.3, 4.45)], .02, n=7)] + [lant((0, y, 4.45 - .73 * (1 - (abs(y + .08) / 2.38) ** 2) - .02), .55, c) for y, c in ((-1.7, '#ffd06a'), (-.6, '#ff9fc8'), (.5, '#8ff0e8'), (1.6, '#ffd06a'))] + [lant((0, -2.55, 3.1), 1.05), at(moth(.85), (.12, -2.62, 3.02), (0, 0, -30))]
    st = [((sg * ex * (u ** 1.25), y, .42 + (rz(y) - .42) * (1 - u) ** (1 + .45 * u) + .03), (sg * .8, 0, .6)) for sg in (1, -1) for u, y in ((.35, -1.5), (.62, -.2), (.30, .7), (.66, 1.5), (.48, -.9))]; L.append(stars(st, .16))
    for sg, c in ((1, IND), (-1, '#c85a9a')): L += [block((.80, 1.9, .14), (sg * .95, .75, .02), c), block((.80, .5, .16), (sg * .95, 1.45, .10), SIL), shape_(at(turn([(.16, -.38), (.16, .38)], 9, C(sunny(C(c), 1))), (sg * .95, -.25, .30), (0, 90, 0)))]
    L += [shape_(turn([(.30, 0), (.34, .25), (.30, .5), (0, .5)], 12, C('#d86a5a'))), candle(.22, .05, (.05, .05, .5), 5)]; [setattr(q, 'p', q.p + [0, 1.35, 0]) for q in L[-2:]]; return L, None
def command_tent():
    """the great tent: a roof like two bells one on the other, midnight and violet with a sky of stars, a crown of lanterns; within a table with the map of the dark, little flags on it, and the moth who thinks it is the moon"""
    look(**LAST); n = 14; el = 1.0; P = [(4.72, 2.75), (3.9, 3.10), (2.9, 3.55), (2.2, 4.10), (1.75, 4.62), (2.05, 4.72), (1.55, 5.15), (.95, 5.75), (.42, 6.5), (.08, 7.1)]; lo, hi = P[:5], P[5:]
    L = [gores(lo, n, (IND, VIO), el, scal=.38, th=.06), gores(hi, n, (VIO, IND), el, scal=.24, th=.05), gores([(4.05, 0), (4.10, 1.4), (4.18, 2.84)], n, (SIL, LIL), el, skip=lambda a: abs(a) < 30, th=.05), skyrow(lo, 1, 3.15, 18, .20, 5), skyrow(lo, 1, 3.8, 11, .15, 6), skyrow(hi, 1, 5.3, 8, .13, 7)]
    for sg in (1, -1): b = math.radians(38.5); x, y = math.sin(b) * 4.12, -math.cos(b) * 4.12; L += [curtain(sg * x, y, 2.82, VIO), pole((sg * x * 1.03, y * 1.03, -.3), (sg * x * 1.03, y * 1.03, 2.95), .09, 3 + sg, LW)]
    for i in range(7): a = (i + .5) / 7 * TAU; L.append(lant((math.sin(a) * 2.12, -math.cos(a) * 2.12, 4.52), .80, ('#ffd06a', '#ffd06a', '#ff9fc8')[i % 3]))
    L += [shape_(turn([(.15, 0), (.12, 7.0), (0, 7.02)], 8, C(ST['wood']))), gilt(shape_(turn([(.10, 6.95), (.26, 7.10), (.10, 7.24), (.05, 7.5), (0, 7.52)], 8))), at(gilt(star8(.55, 'gold', y=-.05, k=.45)), (0, 0, 7.95)), at(gilt(star8(.55, 'gold', y=-.05, k=.45)), (0, 0, 7.95), (0, 0, 180)), gilt(at(hoop(.62, .07, .09, 18, 'gold', 1), (0, 0, 7.95), (90, 0, 0)))]
    T = [block((2.3, 1.45, .12), (0, 0, .78), '#9a7a80')] + [block((.14, .14, .8), (sx * .95, sy * .55, 0), '#7a5c66') for sx in (1, -1) for sy in (1, -1)] + [block((1.95, 1.18, .02), (0, 0, .90), '#fbe8c0')] + [at(flat_([(math.cos(t) * r_, math.sin(t) * r_ * .7) for t, r_ in zip(np.arange(9) * TAU / 9, (.42, .36, .45, .33, .40, .38, .44, .34, .39))], c, y=0), (x, y, .925), (-90, 0, 0)) for x, y, c in ((-.45, .05, '#8fd08a'), (.5, .1, '#5a4a9a'))]
    for i, (x, y, c) in enumerate(((-.6, -.1, '#ff6a8a'), (-.3, .2, '#ff6a8a'), (.15, -.2, GOLDL), (.45, .15, '#2a2048'), (.7, -.15, '#2a2048'))): T += [bar((x, y, .92), (x, y, 1.12), .012, .012, 'wood'), crisp(slab([(x, 1.12), (x + .11, 1.085), (x, 1.05)], .012, .002, C(c)), 40)]; T[-1].p[:, 1] += y
    T += [candle(.22, .05, (.95, .42, .90), 2), at(small_shard(.36, .08), (-.92, .42, .90))]; L.append(at(fuse(T), (0, -.20, 0))); L += [lant((0, -.75, 3.05), 1.5), rope([(0, -.75, 3.05), (0, -.1, 3.75)], .02, n=2), at(moth(1.5), (.05, -.95, 3.02), (0, 0, -15)), at(rug(4.4, 4.0, (IND, GOLDL, VIO), fringe=False), (0, .1, .008))] + [at(cushion(.42, c, (0, 0, 0), .34, i), p) for i, (p, c) in enumerate((((-1.7, -.3, 0), VIO), ((1.75, .1, 0), GOLDL), ((-1.0, 1.3, 0), '#ff8fc0'), ((1.1, 1.4, 0), TEALL)))]
    L += [at(crate_(.8), (-2.6, 1.9, 0), (0, 0, 20)), at(crate_(.6), (-2.5, 1.9, .8), (0, 0, 40)), at(small_shard(.7, .15), (2.6, 2.0, 0))]
    for i in range(8): b = math.radians(58 + i * 34.8); u = V(math.sin(b), -math.cos(b), 0); L += [rope([u * 4.62 + [0, 0, 2.78], u * 4.9 + [0, 0, 1.4], u * 5.15 + [0, 0, .02]], .022, n=3), block((.08, .08, .34), tuple(u * 5.15 + V(0, 0, -.12)), 'wood')]
    return L, None
def small_shard(h, r, seed=1, a=.12, S=((0, '#2f7fe0'), (.45, '#3fd8dc'), (1, '#e4fff6'))): return facets(needle(h, r, 6, .25, .3, seed=seed), glass(list(S), h, var=.08, seed=seed), 0, a, .05, sub=0, inner=False)
def shard():
    """what still shines: a splinter of the Zite as tall as two men, gold bands holding the crack; candles and small gifts round its foot, and the only flowers for miles"""
    look(**LAST); L = [shape_(turn([(2.45, -.6), (2.45, .10), (2.3, .13), (1.75, .14), (1.75, .30), (1.6, .34), (0, .35)], 14, C('#8a86b4')))]; S = [(0, '#1f8fd8'), (.35, '#2fd8d4'), (.7, '#58d8ee'), (1, '#b79cf8')]
    L += [at(facets(needle(4.3, .84, 7, .22, .34, seed=5), glass(S, 4.3, var=.10, seed=3), .35, .42, .16, sub=1), (0, 0, .15), (5, 4, 0))] + [at(facets(needle(h, .32, 6, .25, .3, seed=9 + i), glass([(0, '#5a3fd0'), (.5, c), (1, '#cfd8ff')], h, var=.1, seed=i), .25, .40, .16, sub=0, inner=False), (math.sin(a) * .85, -math.cos(a) * .85, .15), R(0, 0, math.degrees(a)) @ R(17, 0, 0)) for i, (a, h, c) in enumerate(((.4, 1.9, '#9a7af8'), (1.9, 1.4, '#3fd8dc'), (3.2, 2.3, '#4fb8f8'), (4.6, 1.3, '#c08af8'), (5.5, 1.75, '#3fd8dc')))]
    L += [gilt(at(hoop(.80, .10, .16, 14, 'gold', 1), (.10, .12, 1.55), (5, 4, 0))), gilt(at(hoop(.86, .10, .16, 14, 'gold', 1), (.16, .20, 2.45), (5, 4, 0)))]
    for i, (a, y) in enumerate(((1.0, 2.2), (2.7, 3.2), (4.2, 2.7), (5.8, 3.5))): L.append(at(small_shard(.55, .13, i + 20), (math.sin(a) * 1.65, -math.cos(a) * 1.65, y), (10, 14 * (-1) ** i, 0)))
    g = rng(3)
    for i in range(13): a = i / 13 * TAU + g.uniform(-.15, .15); q = 1.98 + g.uniform(-.12, .16); L.append(candle(g.uniform(.14, .42), g.uniform(.045, .065), (math.sin(a) * q, -math.cos(a) * q, .13), i))
    pal = ('#ff8fd0', '#ffffff', '#ffd86a', '#b79cf4')
    for i in range(12): a = i / 12 * TAU + .25; q = 2.5 + g.uniform(-.05, .18); p = (math.sin(a) * q, -math.cos(a) * q, 0); L += [at(tufts([(0, 0, 0)], 4, .34, .07, ('#3f9a8a', '#8fdcae'), .6, i, .1), p), at(flower(g.uniform(.26, .42), petals(5, .11, .10, pal[i % 4], 30, seed=i), .2, 30, 30 * i, seed=i), p)]
    L += [at(moth(.95), (.32, -.60, 2.55), (28, 0, -14)), at(fuse([shape_(ball((0, 0, .15), (.13, .10, .14), '#c8925a', 7, 5)), shape_(ball((0, -.02, .33), .095, '#d8a26a', 7, 5))] + [ball((sg * .075, -.01, .41), .035, '#c8925a', 5, 4) for sg in (1, -1)] + [ball((sg * .035, -.105, .35), .014, 'ink', 4, 3) for sg in (1, -1)] + [shape_(ball((sg * .09, -.10, .06), (.05, .09, .05), '#c8925a', 6, 4)) for sg in (1, -1)]), (-.75, -1.72, .13), (0, 0, -20))]; return L, None
def barricade():
    """stakes pointed at the dark, and on them what the camp had to hand, each with a sign the children painted: a door, a table top, and the kite of the smallest"""
    look(**LAST); g = rng(2); L = []
    for i, x in enumerate(np.linspace(-1.75, 1.75, 6)): p, q = np.array([x, -.55 * -1, -.35]), np.array([x + g.uniform(-.1, .1), -.72, 2.05 + g.uniform(-.1, .2)]); L += [pole(p, p + (q - p) * .86, .12, i, LW), crisp(at(turn([(.12, 0), (0, .46)], 6, C('#e8d0c0')), p + (q - p) * .84, aim(q - p)), 30)]
    L += [pole((x + .2, -.62, -.35), (x + .1, .55, 1.55), .10, i + 10, LW) for i, x in enumerate(np.linspace(-1.55, 1.35, 5))] + [pole((-2.0, -.06, 1.02), (2.0, .0, 1.06), .12, 20, LW)]
    d_ = [crisp(slab([(x0, 0), (x0 + .225, 0), (x0 + .225, z1), (x0, z0)], .09, .012, c), 40) for x0, z0, z1, c in ((-.46, 1.36, 1.56, C(VIO)), (-.23, 1.56, 1.66, C('#8a6cf0')), (0, 1.66, 1.56, C(VIO)), (.23, 1.56, 1.36, C('#6c4cd0')))] + [gilt(block((.80, .05, .10), (-.05, -.06, z), 'gold')) for z in (.24, 1.18)] + [gilt(at(hoop(.075, .02, .03, 8, 'gold', 1), (.34, -.08, .70), (90, 0, 0))), at(sign(1, .74, .15, .08, GOLDL, .8), (-.02, -.08, .34))]
    t_ = [block((1.12, .09, .235), (0, 0, .06 + .24 * i), c, wob=.012, seed=i) for i, c in enumerate(('#ffcf5e', '#f4bc4a', '#ffd878', '#f4bc4a'))] + [block((.12, .13, 1.0), (sx * .52, 0, .04), '#d8924a') for sx in (1, -1)] + [bar((sx * .44, .04, z), (sx * .50, .62, z), .09, .09, '#b87848', (0, 0, 1)) for sx in (1, -1) for z in (.16, .90)] + [at(sign(5, .76, .15, .08, '#e8503f', .95), (0, -.07, .15))]
    k_ = [crisp(slab([(0, 0), (.50, 1.02), (0, 1.62), (-.50, 1.02)], .045, .008, C('#3f8fe0')), 40), bar((0, -.03, .02), (0, -.03, 1.62), .035, .03, SIL), bar((-.50, -.03, 1.02), (.50, -.03, 1.02), .035, .03, SIL, (0, 0, 1)), at(sign(2, .64, .15, .10, '#ffffff', .8), (0, -.07, .66)), rope([(0, -.02, .02), (.20, -.10, .05), (.42, -.22, .03), (.66, -.16, .03), (.84, -.30, .03)], .014, n=6, col='#e8e4fb') if 0 else rope([(0, -.02, .02), (.20, -.10, .05), (.42, -.22, .03), (.66, -.16, .03), (.84, -.30, .03)], .014, n=6)]
    for x, y, c in ((.20, -.10, '#ff8fc0'), (.44, -.22, GOLDL), (.68, -.17, '#7ff0c0')): k_ += [crisp(at(slab([(0, 0), (sg * .11, .065), (sg * .11, -.065)][::sg], .025, .004, C(c)), (x, y - .02, .09)), 40) for sg in (1, -1)]
    for q, x, r_ in ((d_, -1.27, 4), (t_, .06, -3), (k_, 1.22, -7)): L.append(at(fuse(q), (x, -.92, 0), (-6, r_, 0)))
    L += [shape_(ball((-1.6 + k * .62, .72 + .05 * (k % 2), .16), (.38, .24, .18), pick(g, ('#d8c8b8', '#c8b8b0')), 8, 5)) for k in range(6)] + [shape_(ball((-1.3 + k * .62, .74, .44), (.36, .22, .17), pick(g, ('#d8c8b8', '#c8b8b0')), 8, 5)) for k in range(4)] + [bar((1.86, -.60, 1.95), (1.98, -.95, 2.02), .05, .05, 'wood', (0, 0, 1)), lant((1.97, -.92, 2.0), .85), at(moth(.7), (1.98, -.98, 1.98), (0, 0, 20))]; return L, None
def brazier():
    """a bowl of the last blue fire on three crooked legs; a kettle keeps warm on its rim"""
    look(**LAST); L = [metal(shape_(turn([(.10, .72), (.42, .82), (.78, 1.12), (.86, 1.30), (.74, 1.30), (.60, 1.12), (0, 1.02)], 12, C('#5a5690'))), 'iron'), gilt(shape_(turn([(.82, 1.22), (.92, 1.28), (.90, 1.36), (.80, 1.37)], 12)))]
    for i in range(3): a = i / 3 * TAU + .3; u = V(math.sin(a), -math.cos(a), 0); L.append(metal(shape_(pipe([u * .62 + [0, 0, 1.05], u * .80 + [0, 0, .70], u * .46 + [0, 0, .34], u * .80 + [0, 0, -.1]], [.06, .065, .055, .07], 6, 7, '#5a5690')), 'iron'))
    cl = coals(.66, 1.12, 3, 9, .22); cl.c = np.where((cl.a < .5)[:, None], C('#4fe0e8'), C('#3a3a70')); L += [cl, at(tflame(.95, .52, 4), (0, 0, 1.18)), at(kettle(), (.62, -.42, 1.36), (0, 0, 30)), gilt(shape_(turn([(.44, .30), (.50, .35), (.44, .40)], 12)))]; return L, None
def kettle():
    c = '#e8785a'; return fuse([shape_(turn([(.16, 0), (.21, .08), (.18, .20), (.08, .26), (.03, .28), (.045, .32), (0, .34)], 10, C(c))), shape_(pipe([(.17, 0, .08), (.28, 0, .14), (.33, 0, .25)], [.045, .032, .022], 5, 4, c)), shape_(pipe([(-.14, 0, .20), (-.12, 0, .42), (.12, 0, .42), (.14, 0, .20)], [.018] * 4, 5, 7, '#5a5690'))])
def lastflag(l, h, col=VIO, trim=GOLDL): pass
def banner():
    """a tall staff with an arm, a long violet cloth on it with a gold star and a silver hem, a small lantern at the arm's end"""
    look(**LAST); L = [pole((0, 0, -.6), (0, 0, 3.75), .075, 2, LW), gilt(shape_(turn([(.04, 3.7), (.13, 3.84), (.04, 3.98), (0, 4.25)], 7))), gilt(sweep([(-.10, 0, 3.40), (.55, 0, 3.52), (1.10, 0, 3.44)], .06, .06, (0, 0, 1), col='gold')), lant((1.10, 0, 3.42), .75), crisp(turn([(.34, -.1), (.24, .14), (0, .18)], 7, C('#8a86b4')), 40), at(moth(.7), (1.12, -.02, 3.40), (0, 0, 60))]
    K = []; V_ = np.linspace(0, 1, 8); U = np.linspace(0, 1, 6)
    for i in range(5):
        cut = lambda u: 2.45 - .38 * abs(2 * u - 1) * -1 - .38; net = np.array([[(.10 + .84 * u, .05 * math.sin(v * 6 + u * 3) * v, 3.42 + .07 * math.sin(u * math.pi) - v * (2.1 + .35 * (1 - abs(2 * u - 1)))) for v in V_] for u in (U[i], U[i + 1])]); s = cloth(net, (IND, VIO, VIO, VIO, IND)[i], .02); w = np.tile(V_, 2); s.w = np.concatenate([w, w]) * .8; s.k[:] = .1; K.append(s)
    for y in (-1, 1): st = star8(.30, GOLDL, y=0, k=.45); mo = at(sign(0, .42, .18, .05, SIL, 1.0), (0, 0, -1.0)); e = fuse([st, mo]); e = e if y < 0 else at(e, (0, 0, 0), (0, 0, 180)); e.p = e.p + [.52, 0, 2.55]; v = np.clip((3.42 - e.p[:, 2]) / 2.3, 0, 1); e.p[:, 1] += .05 * np.sin(v * 6 + 1.5) * v + y * .035; e.w = v * .8; e.k = np.full(len(e.p), .1); K.append(e)
    return L, K
def lamp():
    """a crooked staff with a blue lantern; a moth has fallen asleep on it"""
    look(**LAST); L = [shape_(pipe([(0, 0, -.5), (.05, .04, .9), (-.04, .03, 2.0), (0, .06, 2.8), (0, -.16, 3.08), (0, -.42, 3.02), (0, -.52, 2.88)], [.10, .085, .075, .065, .055, .045, .03], 7, 12, LW[0])), crisp(turn([(.32, -.1), (.22, .14), (0, .18)], 7, C('#8a86b4')), 40), gilt(shape_(turn([(.085, 1.5), (.12, 1.56), (.085, 1.62)], 7))), lantern((0, -.5, 2.92), 1.2, 0, TEALL), at(moth(.95), (.02, -.62, 2.90), (0, 0, 25)), at(small_shard(.34, .07, 3), (-.10, .03, 1.96), (0, -30, 0))]; return L, None
def watchtower():
    """four crooked legs, a railed floor, and on it a lamp as large as a cart with a mirror behind it that looks into the dark; the watchman's socks dry on the rail"""
    look(**LAST); g = rng(5); Q = [(sx, sy) for sx in (1, -1) for sy in (1, -1)]; L = []
    for sx, sy in Q: L += [pole((sx * 1.78, sy * 1.78, -.8), (sx * 1.60, sy * 1.60, 7.0), .20, 3 + sx + 2 * sy, LW, 7, .012), shape_(turn([(.42, -.6), (.42, .22), (.30, .34), (0, .35)], 7, C('#8a86b4')))]; L[-1].p += [sx * 1.77, sy * 1.77, 0]
    for q in range(4): L += [at(pole((-1.72, -1.72, 3.1), (1.66, -1.66, 5.0), .10, q + 20, LW), (0, 0, 0), (0, 0, q * 90)), at(pole((-1.70, -1.70, 5.4), (1.62, -1.62, 5.45), .11, q + 30, LW), (0, 0, 0), (0, 0, q * 90))] if q != 0 else [at(pole((-1.70, -1.70, 5.4), (1.62, -1.62, 5.45), .11, q + 30, LW), (0, 0, 0))]
    L += [board((.50, 4.9, .14), (-2.2 + i * .55, 0, 6.95), i, 0, LW) for i in range(9)] + [bar((-2.4, sy * 1.6, 6.82), (2.4, sy * 1.6, 6.82), .2, .24, 'wood') for sy in (1, -1)]
    H = 7.09; c4 = [(-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3)]
    for i in range(4): a, b = np.array(c4[i] + (0,), float), np.array(c4[(i + 1) % 4] + (0,), float); L += [bar(a + [0, 0, H + .95], b + [0, 0, H + .95], .13, .13, LW[1], (0, 0, 1)), bar(a + [0, 0, H + .5], b + [0, 0, H + .5], .09, .09, LW[0], (0, 0, 1))] + [bar(a + (b - a) * t + [0, 0, H], a + (b - a) * t + [0, 0, H + 1.0], .10, .10, LW[2], (0, -1, 0) if i % 2 == 0 else (1, 0, 0)) for t in (.33, .67)] + [bar(a + [0, 0, H], a + [0, 0, 10.35], .14, .14, LW[0], (0, -1, 0))]
    P = [(3.25, 0), (2.5, .45), (1.55, 1.05), (.75, 1.85), (.16, 2.75)]; rf = gores(P, 12, (VIO, IND), 1.0, scal=.32, th=.06); L += [at(rf, (0, 0, 10.05)), at(skyrow(P, 1, .75, 9, .17, 2), (0, 0, 10.05)), gilt(at(fuse([shape_(turn([(.10, 2.7), (.22, 2.84), (.08, 2.98), (0, 3.3)], 8))]), (0, 0, 10.05)))]
    lm = [gilt(shape_(turn([(.70, 0), (.78, .10), (.62, .20)], 12))), shape_(turn([(.62, .18), (.74, .60), (.74, 1.15), (.60, 1.5)], 12, C('#ffcf5a'))), gilt(shape_(turn([(.80, 1.46), (.70, 1.66), (.30, 1.86), (.08, 1.95), (0, 2.1)], 12)))]; lm[1].a[:] = .05; lm[1].c = mix(np.broadcast_to(C('#ffa830'), lm[1].p.shape), np.broadcast_to(C('#fff0b0'), lm[1].p.shape), np.clip(1 - np.abs(lm[1].p[:, 2] - .85) * 1.4, 0, 1)); lm += [gilt(bar((math.cos(a) * .77, math.sin(a) * .77, .1), (math.cos(a) * .77, math.sin(a) * .77, 1.5), .07, .07, 'gold')) for a in np.arange(6) * TAU / 6]
    L += [at(fuse(lm), (0, -.55, H + .55)), block((1.1, 1.1, .56), (0, -.55, H), '#9a7a80'), at(gilt(shape_(at(turn([(1.35, 0), (1.42, .10), (1.0, -.16), (0, -.30)][::-1], 16), (0, 0, 0), (90, 0, 0)))), (0, .75, H + 1.35))] if 0 else [at(fuse(lm), (0, -.55, H + .55)), block((1.1, 1.1, .56), (0, -.55, H), '#9a7a80')]
    a = np.arange(16) / 16 * TAU; ring = lambda r, y: [(math.cos(t) * r, y, math.sin(t) * r) for t in a]; mi = outside(loft(np.array([ring(.05, .62), ring(.8, .50), ring(1.30, .12), ring(1.42, .08), ring(1.42, .24), ring(.85, .66), ring(.05, .80)]), C('#dff0ff'), (True, True))); mi.a[:] = .55; L += [at(metal(mi, 'silver') if 0 else mi, (0, .55, H + 1.40)), at(gilt(at(hoop(1.42, .12, .2, 16, 'gold', 1), (0, 0, 0), (90, 0, 0))), (0, .70, H + 1.40)), bar((0, 1.2, H), (0, 1.0, H + 1.0), .14, .14, 'wood', (1, 0, 0)), at(moth(1.7), (.35, -1.40, H + 1.10), (16, 0, -20)), at(moth(1.1), (-.75, -1.05, H + 1.55), (8, 0, 40))]
    L += [bar((dx, -2.42, 0), (dx, -2.42, 7.6), .09, .09, LW[1]) for dx in (.55, 1.15)] + [bar((.55, -2.42, z), (1.15, -2.42, z), .07, .07, LW[0]) for z in np.arange(.35, 7.4, .42)]
    for i, (x, c, c2) in enumerate(((-1.7, '#ff7a8a', SIL), (-1.35, '#ff7a8a', SIL), (-.9, GOLDL, IND))): sk = [shape_(pipe([(0, 0, 0), (0, 0, -.30), (.05, 0, -.42), (.18, 0, -.45)], [.07, .075, .08, .06], 6, 5, c)), shape_(turn([(.078, -.10), (.085, -.06), (.078, -.02)], 7, C(c2))), shape_(turn([(.078, -.22), (.085, -.18), (.078, -.14)], 7, C(c2)))]; L.append(at(fuse(sk), (x, -2.40, H + .98)))
    p, c = flag(1.3, .55, .8, 2, VIO, GOLDL, 6, True); L += [at(p, (0, 0, 13.1)), lant((-2.3, -2.55, H + 2.55), .9), lant((2.3, -2.55, H + 2.55), .9)]; return L, [at(c, (0, 0, 13.1))]
ALL = 'tent_a tent_b command_tent watchtower shard barricade brazier banner lamp'.split()
def make(n): s, c = globals()[n](); done('town/lastlight/' + n, s, c)
if __name__ == '__main__': [make(n) for n in ALL]
