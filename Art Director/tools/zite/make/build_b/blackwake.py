"""Blackwake Cove: pirates who never learnt to build houses, so they live in what is left of their ships. Plum wood, red and bone sails, a fish's skeleton on the flag, and a crab who thinks he is the captain."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea import *
from ruins_dragon import bone
PLUM, DARK, RED, BONEC, VERD_, EMB = '#7a4a62', '#4a3350', '#e8483a', '#f6e4c4', '#2fae9c', '#ff9a4a'
WAKE = dict(wall=PLUM, stone=('#8f86a8', '#7f769a', '#a097b8'), trim='#e8c89a', roof=(RED,), wood='#8a5a4a', leaf='#e8483a', glass='#ff9a4a', metal='gold', green=('#3f8a6a', '#5fae7a', '#9ad08a'), bloom=('#ff6f5a',), cloth=(RED, 'gold'), under='#5a4468', plinth=('#7f769a', '#8f86a8', '#6f668a'))
PW = (PLUM, '#8a566c', '#6c4058', '#946276')
def fishbone(l=1.4, col=BONEC, t=.03):
    """our pirates' sign: a fish's skeleton with a grin, l long, middle at the nought, facing -y (and seen from behind), its head to -x"""
    L = [crisp(slab([(-.50 * l, .02 * l), (-.36 * l, .19 * l), (-.16 * l, .13 * l), (-.13 * l, -.12 * l), (-.34 * l, -.17 * l), (-.42 * l, -.09 * l), (-.30 * l, -.05 * l)], t, .004, C(col)), 40), block((.52 * l, t, .045 * l), (.12 * l, 0, -.02 * l), col)] + [block((.05 * l, t, h * l), (x * l, 0, -h * l / 2), col, rz=0) for x, h in ((-.05, .30), (.06, .26), (.17, .20), (.27, .13))] + [crisp(slab([(.34 * l, 0), (.52 * l, .17 * l), (.45 * l, 0), (.52 * l, -.17 * l)], t, .004, C(col)), 40), at(turn([(.035 * l, -t * .75), (.035 * l, t * .75)], 7, C(DARK)), (-.31 * l, 0, .07 * l), (90, 0, 0))]; return fuse(L)
def bigflag(l, h, p, seed=0, col=DARK, trim=RED, cut=True):
    """a flag at p, its staff side there, flying to +x, with the fishbone on it: cloth"""
    n = 10; U = np.linspace(0, 1, n + 1); L = []; y = lambda u: .10 * math.sin(u * 7 + seed) * u
    for i in range(n):
        net = np.array([[(l * u * (1 - (.14 * (1 - abs(2 * v - 1)) if cut and i == n - 1 and u == U[-1] else 0)), y(u), -h * v - .18 * u * u) for v in np.linspace(0, 1, 5)] for u in (U[i], U[i + 1])]); s = cloth(net, trim if i == n - 1 else col, .02); w = np.repeat(U[[i, i + 1]], 5); s.w = np.concatenate([w, w]); s.k[:] = seed * .3; L.append(s)
    b = fishbone(l * .66, t=.07); b.p += [l * .48, 0, -h * .52]; u = np.clip(b.p[:, 0] / l, 0, 1); b.p[:, 1] += np.array([y(q) for q in u]); b.p[:, 2] -= .18 * u * u; b.w = u; b.k = np.full(len(b.p), seed * .3); L.append(b); s = fuse(L); s.p = s.p + np.asarray(p, float); return s
def crab(k=1.0, hat=True, col='#ff6a3a'):
    """a crab, the captain, one claw up"""
    L = [shape(ball((0, 0, .20), (.30, .21, .13), col, 10, 6))] + [shape(pipe([(sg * .22, y, .18), (sg * .42, y * 1.5, .26), (sg * .50, y * 1.8, 0)], [.045, .04, .02], 5, 3, col)) for sg in (1, -1) for y in (-.10, .02, .13)]
    for sg, z in ((1, .52), (-1, .24)): L += [shape(pipe([(sg * .24, -.12, .22), (sg * .44, -.20, .24 + (z - .24) * .4), (sg * .44, -.24, z)], [.05, .05, .06], 5, 3, col)), shape(ball((sg * .44, -.26, z + .08), (.11, .075, .10), col, 7, 5)), crisp(at(turn([(.055, 0), (0, .16)], 5, C(col)), (sg * .50, -.26, z + .12), (0, sg * -14, 0)), 40), crisp(at(turn([(.045, 0), (0, .14)], 5, C(col)), (sg * .39, -.26, z + .13), (0, sg * 16, 0)), 40), bar((sg * .09, -.13, .28), (sg * .10, -.17, .42), .03, .03, col), ball((sg * .10, -.18, .44), .055, '#fffaf0', 6, 5), ball((sg * .10, -.225, .445), .026, 'ink', 5, 4)]
    if hat: h = crisp(slab([(-.26, 0), (.26, 0), (.20, .10), (.10, .20), (0, .23), (-.10, .20), (-.20, .10)], .14, .02, C(DARK)), 40); L += [at(h, (0, -.02, .32)), at(fishbone(.22, t=.02), (0, -.10, .42)), bar((-.26, -.10, .335), (.26, -.10, .335), .03, .03, 'gold')]
    return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def patch(w, h, col, seed=0): g = rng(seed); return fuse([block((w, .04, h), (0, 0, 0), col, wob=.03, seed=seed)] + [bar((x + dx, -.03, z - .05), (x + dx, -.03, z + .05), .025, .02, BONEC) for x, z in ((-w / 2, h * .3), (-w / 2, h * .7), (w / 2, h * .3), (w / 2, h * .7)) for dx in (0,)])
def shack_a():
    """the stern of a ship set down on the beach: its row of windows looks at the sea, under them somebody has sawn a door; a deck on top with a mast, a hammock and a stove"""
    look(**WAKE); L = [pole((sx * 2.3, sy * 1.7, -1.4), (sx * 2.3, sy * 1.7, .1), .22, 3 + sx + 2 * sy, PW, crook=.02) for sx in (1, -1) for sy in (1, -1)]
    X = lambda t: 2.45 + .62 * math.sin(min(1, t * 1.25) * math.pi / 2) - .32 * max(0, t - .7) / .3; T = np.linspace(0, 1, 9); r = []; K = []
    for i in range(8):
        q = tone(C(PW[i % 4] if i not in (5,) else RED), 1 + .04 * (-1) ** i)
        for t, o in ((T[i], .05), (T[i + 1], 0)): x = X(t) + o; z = .05 + 3.85 * t; yf = -2.18 - .30 * t - o; r.append([(-x, yf, z), (x, yf, z), (x * .93, 2.3, z), (-x * .93, 2.3, z)]); K.append(q)
    s = outside(crisp(loft(np.array(r), 'white', (True, True)), 25)); j = np.clip(((s.p[:, 2] - .05) / 3.85 * 8 + .001).astype(int), 0, 7); m = s.p[s.f][:, :, 2].mean(1); e = s.facet(); jj = np.clip(((e.p.reshape(-1, 3, 3)[:, :, 2].mean(1) - .05) / 3.85 * 8).astype(int), 0, 7); e.c = np.repeat(np.array([K[2 * i] for i in jj]), 3, 0); e.normals(); e.a[:] = .84; L.append(e)
    F = -2.36; L += [at(door(1.2, 2.15, RED, step=1, kind='flat', seed=2, lamp=False, wide=.2), (0, F + .04, 0)), sweep([(-3.0, F - .05, 2.62), (0, F - .16, 2.74), (3.0, F - .05, 2.62)], .24, .18, (0, -1, 0), col='gold')] + [at(win(.80, .98, 'warm', 'flat', .11, .12, (1, 1), sill=False, col=BONEC), (x, F - .11, 2.84), (4.5, 0, 0)) for x in (-2.0, -1.0, 0, 1.0, 2.0)] + [at(port(.30), (sg * 1.75, F + .04, 1.35)) for sg in (1, -1)] + [at(port(.34), (sg * 2.95, .3, 2.0), (0, 0, sg * 88)) for sg in (1, -1)]
    L += [block((5.9, 4.95, .16), (0, -.12, 3.88), '#c99a72')] + [balus([(-2.75, -2.45, 4.03), (-2.75, 2.2, 4.03), (2.75, 2.2, 4.03), (2.75, -2.45, 4.03), (-2.75, -2.45, 4.03)], .72, .62, col='trim', rail=.16, r=.06), pole((-1.9, 1.3, 3.9), (-1.9, 1.3, 7.2), .11, 9, PW), pole((2.3, 1.7, 3.9), (2.3, 1.7, 5.4), .09, 8, PW), lantern((1.2, -2.7, 2.72), 1.25, .4, EMB)]
    h = cloth(np.array([[(-1.9 + 4.2 * u, 1.35 + .35 * u + (v - .5) * .75 * math.sin(math.pi * u) ** .5, 5.2 - .62 * math.sin(math.pi * u) - .16 * math.sin(math.pi * v)) for v in np.linspace(0, 1, 4)] for u in np.linspace(.02, .98, 8)]), BONEC, .03); L += [h, shape(pipe([(1.9, -.9, 4.0), (1.9, -.9, 5.3)], [.15, .15], 7, 2, '#5a5478')), shape(at(turn([(.28, 0), (.04, .22), (0, .22)], 7, C('#5a5478')), (1.9, -.9, 5.4))), at(barrel(.8, .3), (2.55, -2.95, 0)), at(coil(.26, 3), (-1.9, -2.9, 0)), at(buoy_ring(.33, BONEC, RED), (-2.75, F - .16, 1.95)) if 0 else fuse([at(anchor(1.3), (-2.6, F - .22, .1), (8, 0, 0))])]
    return L, [bigflag(1.7, 1.0, (-1.9, 1.3, 7.1), 1)]
def shack_b():
    """half a boat stood on its end in the sand, its stem to the sky; planks across the open side, a door in them, a striped sail over it"""
    look(**WAKE); H = 6.6; W = 2.75; b = lambda s: W * (1 - max(0, s) ** 2.5) + .04; k = lambda s: -(3.9 * (1 - max(0, s) ** 3.2) + .1); gu = lambda s: 0.0; h = hullskin(2 * H, b, k, gu, 6, 11, (VERD_, VERD_, '#27988a', BONEC, RED, VERD_), .07, s0=-.09, s1=1.0)
    h = fuse([h, rail(2 * H, b, gu, .26, .22, 11, BONEC, s0=-.09), sweep([(0, -s * H, k(s) - .06) for s in np.linspace(-.09, 1, 10)], .2, .24, (0, 0, 1), col=PLUM)]); up = at(h, (0, 0, 0), (-90, 0, 0))      # the bow to the sky, the keel behind
    T = up; T.p = T.p * [1, 1, 1]; L = [at(T, (0, -2.05, 0))] if T.p[:, 1].max() > 1 else [at(T, (0, -2.05, 0), (0, 0, 180))]
    n = 11; g = rng(4); xs = np.linspace(-W + .05, W - .05, n + 1)
    for i in range(n): xm = (xs[i] + xs[i + 1]) / 2; z = min(H * (1 - (abs(xm) / W) ** 1) ** (1 / 2.5) * .985 if abs(xm) < W else .1, H); z = H * max(.05, (1 - (abs(xm) + .2) / W)) ** (1 / 2.5); L.append(block((xs[i + 1] - xs[i] - .02, .14, z + .6), (xm, -1.98 + .02 * (i % 2), -.6), pick(g, PW, .06)))
    L += [at(door(1.2, 2.15, BONEC, step=1, kind='flat', seed=3, lamp=False, wide=.2), (0, -2.10, 0)), at(port(.46), (0, -2.08, 4.45)), at(port(.27), (-1.55, -2.08, 1.55)), at(port(.27), (1.65, -2.08, 1.55)), lantern((1.2, -2.7, 2.72), 1.25, .6, EMB), at(patch(.7, .6, '#c99a72', 3), (-1.3, -2.08, 2.55), (0, 8, 0)), at(patch(.6, .5, '#8a566c', 4), (1.35, -2.08, 3.2), (0, -6, 0)), at(gull(1.1), (-.05, -2.02, 6.62), (0, 0, 20))]
    L += [pole((sg * 1.75, -3.75, -.4), (sg * 1.75, -3.75, 2.55), .07, 5 + sg, PW) for sg in (1, -1)] + [at(crate(.7, 3, '#a8705a'), (-2.35, -2.6, 0), (0, 0, 12)), at(barrel(.85, .33), (2.4, -2.55, 0)), at(fishy(.7, '#8f86a8', BONEC, '#8f86a8'), (-2.35, -2.6, .82), (0, 0, 20))]
    c = awning(3.7, 1.72, .55, (RED, BONEC), 3.10, 8, 3); c.p[:, 1] -= 2.05; return L, [c]
def pship():
    look(**WAKE); fb = at(fishbone(2.4, t=.22), (0, 0, 0), (0, 0, 90)); P = dict(hull=('#5a3a58', '#5a3a58', '#6a4462', DARK, DARK, RED, DARK, '#5a4468'), rail='#e0a84e', deck='#b98a6a', cabin='#6a4462', mast='#8a5a4a', glass='warm', sail=BONEC, sail2=RED, rope='#c8a87a', door=RED, flag=DARK)
    S, K = ship(26, 7.6, 22, 3.4, P, 3, False, light=EMB, lamps=(2.43, 11.96, 6.90), seed=6, figure=at(fb, (0, -.5, .2), (-30, 0, 0))); K.append(bigflag(3.4, 2.0, (0, -.7, 23.4), 2)); S += [pole((0, -.7, 21.8), (0, -.7, 23.6), .10, 3, '#8a5a4a')]
    b = lambda y: 7.6 / 2 * (1 - max(0, -y / 13) ** 2.6) * (1 - .25 * max(0, y / 13) ** 3)
    for sg in (1, -1):
        for y in (-5.6, -2.8, 0, 2.8): S += [at(block((.12, 1.05, .95), (0, 0, 0), RED), (sg * (b(y) + .02), y, 1.85)), at(block((.14, .8, .7), (0, 0, 0), '#2a2038'), (sg * (b(y) + .04), y, 1.97)), metal(shape(at(turn([(.20, 0), (.17, .7), (.22, .74), (.22, .9), (.12, .88)], 8, C('#c98a4a')), (sg * (b(y) - .05), y, 2.3), (0, sg * 90, 0))), 'brass')]
    S += [at(barrel(), (1.6, -1.8, 3.4)), at(crate(.9, 2, '#a8705a'), (-1.7, 1.0, 3.4), (0, 0, 8)), at(crab(1.4), (0, 9.6, 6.25))]; return S, K
def galleon():
    """the Black Wake: she broke her bow on the rocks and lies where the sea left her, ribs bare, weed on her ropes, green lights in the cabin that nobody lit. A plank leads in where the bow was"""
    look(**WAKE); G = '#7fffb0'; H1, H2, H3 = '#3f5a68', '#4a6876', '#35505e'; P = dict(hull=('#4f7a72', H3, H1, H2, '#6a8a8a', H3, H1, H2, VERD_, H1), rail='#8ab8a0', deck='#8fa098', cabin='#55707c', mast='#6a7484', glass='green', sail='#a8c8c0', sail2='#7f9fae', rope='#8a9a88', door='#35505e', flag='#35505e')
    S, K = ship(40, 13, 26, 5.0, P, 3, False, True, G, seed=9, rows=10, cab=3.0, lamps=(4.16, 18.4, 8.5), s1=.56); hl = 20; b = lambda s: 6.5 * (1 - max(0, s) ** 2.6) * (1 - .25 * max(0, -s) ** 3) + .05; g = rng(3)
    y0 = -.56 * hl; o = [(sg * 1.0, z) for sg, z in ()]; th = np.linspace(-math.pi / 2, math.pi / 2, 13); tz = lambda t: -2.2 + 8.2 * (1 - math.cos(t)) ** .9; o = [(b(.56) * math.copysign(abs(math.sin(t)) ** .72, t) * .97, min(tz(t), 4.95)) for t in th]; q = flat_dark(o); q.p[:, 1] += y0 + .15; S.append(q)
    for i in range(18): x = (i - 8.5) * .68; w = b(.56) - abs(x); L_ = g.uniform(.3, 1.6); S.append(at(block((.55, L_ + 1.0, .16), (x, y0 - L_ / 2 + .3, 4.84), pick(g, ('#8fa098', '#7f9088', '#9fb0a4')), wob=.05, seed=i), (0, 0, 0)))      # broken deck boards
    for s, h in ((.63, 1.0), (.72, .82), (.81, .95), (.90, .6)):
        for sg in (1, -1): t = np.linspace(.12, 1, 7) * h; keel = -2.4 + 1.7 * s ** 4; gu = 5.9 + 1.2 * s ** 3; pts = [(sg * b(s) * math.sin(u * math.pi / 2) ** .72, -s * hl, keel + (gu - keel) * (1 - math.cos(u * math.pi / 2)) ** .9) for u in t]; S.append(shape(pipe(pts, [.30, .28, .27, .25, .23, .20, .10], 5, 7, pick(g, ('#6a7484', '#7a8894')))))
    S += [shape(pipe([(0, y0 + 1, -2.2), (0, -16, -1.8), (0, -18.6, -.6), (0, -20.2, 2.4), (0, -20.6, 5.2)], [.42, .42, .4, .36, .2], 6, 8, '#5a6a78')), shape(pipe([(2.6, -17.5, -.6), (4.6, -22.5, 1.0), (6.0, -24.6, 2.0)], [.34, .28, .16], 7, 3, '#6a7484'))]
    n = 17; L_ = 11.55; a = math.degrees(math.atan2(5.0, 10.4)); R_ = [bar((sg * 1.15, -22.0, -.12), (sg * 1.15, -11.5, 4.88), .20, .22, '#6a7484', (0, 0, 1)) for sg in (1, -1)]
    for i in range(n): t = (i + .5) / n; S.append(at(block((2.75, .56, .10), (g.uniform(-.06, .06), 0, 0), pick(g, ('#9fb0a4', '#8fa098', '#a8b8a8')), wob=.02, seed=i), (0, -22.0 + 10.4 * t, 5.0 * t - .09), (a, 0, 0)))
    S += R_ + [rope([(sg * 1.35, -21.6, 1.1), (sg * 1.35, -17, 3.0), (sg * 1.35, -12, 5.9)], .035, n=4) for sg in (1, -1)] + [pole((sg * 1.35, y, z), (sg * 1.35, y, z + 1.1), .06, 4, '#6a7484') for sg in (1, -1) for y, z in ((-21.6, .1), (-16.8, 2.4), (-12.0, 4.7))]
    for i, (sg, s, z, r) in enumerate(((1, .14, 1.0, 1.5), (-1, .16, 1.0, 1.6), (1, -.33, .7, 1.2), (-1, -.33, .8, 1.4))):      # holes: dark, with ribs in them and a green light behind
        x = b(s) * .90 + .05; hh = hole(r, i); S.append(at(hh, (sg * (x + .16 - .10 * (z < 1.5)), -s * hl, z), (0, 0, sg * 90)))
    B1 = b(-1); st = [at(win(1.05, 1.35, 'green', 'round', bars=(1, 2), sill=True, col='#8ab8a0', n=3), (x, 0, 2.55)) for x in (-3.1, -1.55, 0, 1.55, 3.1)] + [bar((x, -.10, 2.0), (x, -.10, 7.0), .30, .22, '#d8b45a') for x in (-2.33, -.78, .78, 2.33)] + [bar((sg * (B1 - .15), -.12, 1.9), (sg * (B1 + .02), -.12, 7.4), .42, .3, '#d8b45a') for sg in (1, -1)]
    st += [sweep([(-B1 - .1, -.16, z), (0, -.30, z + .10), (B1 + .1, -.16, z)], h, .34, (0, -1, 0), col=c) for z, h, c in ((2.18, .34, '#d8b45a'), (4.72, .40, '#8ab8a0'), (6.98, .34, '#d8b45a'))] + [sweep([(-B1 - .2, -.1, 7.45), (-B1 * .55, -.14, 7.95), (0, -.16, 8.35), (B1 * .55, -.14, 7.95), (B1 + .2, -.1, 7.45)], .42, .36, (0, -1, 0), col='#d8b45a'), at(fishbone(4.6, '#f0e8d0', .22), (0, -.14, .72))] + [shape(pipe([(sg * (B1 + .1), -.1, 7.4), (sg * (B1 + .55), -.3, 8.0), (sg * (B1 + .3), -.5, 8.6), (sg * (B1 - .05), -.45, 8.25)], [.26, .24, .18, .08], 6, 6, '#d8b45a')) for sg in (1, -1)]
    S += [at(fuse(st), (0, hl + .14, 0), (0, 0, 180)), pole((0, hl - .3, 7.6), (0, hl + .2, 9.7), .10, 3, '#6a7484'), lantern((0, hl + .3, 9.75), 2.2, 0, G)]
    for sg in (1, -1):
        for i, s in enumerate((-.62, -.46, -.20, -.04, .32, .44)): x = b(s) * .985; S += [at(block((1.15, .16, 1.0), (0, 0, 0), '#d8b45a'), (sg * x, -s * hl, 2.75), (0, 0, sg * 90)), at(block((.86, .2, .74), (0, 0, 0), '#22303c'), (sg * (x + .02), -s * hl, 2.88), (0, 0, sg * 90)), at(block((1.0, .10, .9), (0, 0, 0), VERD_), (sg * (x + .34), -s * hl, 3.72), (48 + 18 * (i % 3 == 1), 0, sg * 90)), glow(ball((sg * (x + .08), -s * hl, 3.2), (.05, .24, .20), '#7fffb0', 6, 4), '#7fffb0', .05)]
    for i in range(24): sg = (-1) ** i; s = g.uniform(-.9, .5); z = g.uniform(-.4, 3.2); t = 1 - (z + 2.4) / 8.3; x = b(s) * (1 - max(0, t) ** 2.6) ** .5 + .05; r = g.uniform(.12, .34); S.append(shape(at(turn([(r, 0), (r * .5, r * .9), (r * .36, r * .8)], 6, C(('#d8e4d0', '#a8c8b8', '#f0d8e0')[i % 3])), (sg * x, -s * hl, z), (0, sg * 90, 0))))
    for i in range(10): sg = (-1) ** i; s = g.uniform(-.85, .5); gu = 5.85 + 2.4 * max(0, -s - .35); S.append(weed((sg * (b(s) + .16), -s * hl, gu), g.uniform(1.4, 3.6), i, sg))
    S += [at(anchor(3.4, 'iron', '#5f7a80'), (-6.95, -6.8, 1.0), (0, 0, 90)), at(patch(1.8, 1.4, '#8fa098', 5), (6.45, 4.0, 3.2), (0, 0, 90))]
    for i, (x, y, z) in enumerate(((-3.4, 2.0, 9.0), (3.0, -5.0, 11.5), (0.6, 6.0, 14.0), (-5.0, -9.0, 7.4))): o_ = shape(pipe([(0, 0, -.22), (0, 0, -.12), (0, 0, .10), (.07, 0, .42), (-.03, .03, .78), (.07, 0, 1.05)], [.05, .25, .30, .20, .10, .01], 7, 7, G)); o_.c = mix(np.broadcast_to(C('#d8ffc8'), o_.p.shape), np.broadcast_to(C('#1fc88a'), o_.p.shape), ss(-.1, .7, o_.p[:, 2])); o_.a[:] = .12; S.append(at(o_, (x, y, z), (0, 0, 70 * i), 1.15))
    return S, K
def flat_dark(o): from_ = pane(o, 'dark', 0, 1.0); from_.c[:] = C('#26323e'); return from_
def hole(r, seed=0):
    g = rng(seed + 20); n = 11; o = [(math.cos(a) * r * k * 1.15, math.sin(a) * r * k * .85) for a, k in zip(-np.arange(n) / n * TAU, np.where(np.arange(n) % 2, 1.0, .72) * g.uniform(.85, 1.1, n))]; q = pane(o, 'dark', 0, 1.0); q.c[:] = C('#22303c'); d = np.hypot(q.p[:, 0], q.p[:, 2]); q.c = np.where((d < .05)[:, None], C('#3fd89a'), q.c); q.a = np.where(d < .05, .25, 1.0); L = [q]
    for x in (-.45, .15, .6): L.append(bar((x * r, -.05, -.62 * r), (x * r + .05, -.05, .62 * r), .16, .08, '#5a6a78'))
    for i in range(n): x, z = o[i]; L.append(bar((x * 1.25, -.07, z * 1.25), (x * .72, -.10, z * .80), .22, .06, pick(g, ('#4a6876', '#6a8a8a', '#3f5a68')))) if i % 2 == 0 else None
    return fuse(L)
def weed(p, l, seed=0, sg=1, col=('#2f8a6a', '#5fc08a')):
    """weed that hangs from p"""
    g = rng(seed); L = []
    for i in range(3): x = g.uniform(-.35, .35); k = l * g.uniform(.5, 1); s = crisp(pipe([(0, x, 0), (sg * .08, x + g.uniform(-.1, .1), -k * .5), (sg * .02, x + g.uniform(-.2, .2), -k)], [.09, .13, .02], 4, 4, pick(g, col), flat=.3, up=(sg, 0, 0)), 40); L.append(s)
    return at(fuse(L), p)
def mast():
    """a ship's mast planted in the sand, crooked, with a rag of sail and the lookout's barrel; the gull in it is still on duty"""
    look(**WAKE); L = [shape(pipe([(0, 0, -1), (-.6, 0, 4), (-1.6, 0, 9), (-2.05, 0, 11.4)], [.44, .38, .30, .26], 8, 6, '#8a5a4a')), crisp(turn([(.95, -.3), (.7, .25), (.3, .5), (0, .5)], 8, C('#8f86a8')), 40), shape(pipe([(-5.0, -.35, 9.0), (-1.6, -.42, 9.3), (1.6, -.35, 8.6)], [.09, .15, .09], 6, 3, '#8a5a4a'))]
    L += [at(fuse([shape(turn([(.62, 0), (.95, .95), (.86, .95), (.6, .1), (0, .08)], 10, C(PLUM))), shape(turn([(.80, .5), (.86, .56), (.84, .66), (.80, .68)], 10, C('#e0a84e'))), at(gull(1.4, hat=True), (0, 0, .62), (0, 0, 25))]), (-2.05, 0, 11.2), (0, -8, 0)), rope([(-4.9, -.3, 9.0), (-5.0, -1.2, 4.5), (-4.4, -1.4, .1)], .03, n=3), rope([(1.5, -.3, 8.6), (2.6, 1.0, 4.0), (3.0, 1.3, .1)], .03, n=3), at(coil(.34, 3), (1.1, -.6, 0)), at(anchor(1.5), (1.0, .7, .05), (14, 0, -30))]
    g = rng(5); u = np.linspace(0, 1, 9); re = (.9, .55, 1, .35, .75, 1, .45, .85, .6); K = []
    for i in range(8): net = np.array([[(-4.6 + 5.8 * uu, -.52 - .55 * math.sin(math.pi * v * .9), 9.0 - .3 * uu - v * 4.2 * r) for v in np.linspace(0, 1, 5)] for uu, r in ((u[i], re[i]), (u[i + 1], re[i + 1]))]); s = cloth(net, (BONEC, RED)[i % 2], .03); w = np.tile(np.linspace(0, 1, 5), 2); s.w = np.concatenate([w, w]); s.k[:] = .2; K.append(s)
    return L, K
def cannon():
    """a bronze gun whose mouth is a fish's, on a red carriage"""
    look(**WAKE); br = lambda s: metal(s, 'brass'); L = [block((.72, 1.35, .26), (0, .10, .28), RED)] + [crisp(at(slab([(-.62, 0), (.60, 0), (.60, .22), (.10, .40), (-.62, .34)], .13, .02, C(RED)), (sg * .33, .10, .44), (0, 0, 90)), 40) for sg in (1, -1)] + [shape(at(turn([(0, -.07), (.25, -.07), (.25, .07), (0, .07)], 10, C('#8a5a4a')), (sg * .48, y, .25), (0, 90, 0))) for sg in (1, -1) for y in (-.40, .55)]
    b = [br(shape(turn([(.0, -.22), (.10, -.16), (.09, -.08), (.27, 0), (.30, .12), (.24, .5), (.20, 1.35), (.27, 1.55), (.30, 1.85), (.20, 1.83), (.16, 1.4), (0, 1.38)], 10, C('#d8944a')))), br(shape(turn([(.265, .42), (.30, .47), (.26, .53)], 10, C('#f0b85a'))))] + [br(crisp(at(slab([(0, 0), (.30, .10), (.24, -.16)], .05, .01, C('#f0b85a')), (sg * .22, 0, 1.45), (0, 60 if sg > 0 else 120, 0)), 40)) for sg in ()] + [ball((sg * .24, -.13, 1.60), (.07, .07, .07), BONEC, 6, 5) for sg in (1, -1)] + [ball((sg * .28, -.17, 1.62), .035, 'ink', 5, 4) for sg in (1, -1)]
    s = at(fuse(b), (0, 0, 0), (0, 0, 180)); L += [at(s, (0, .62, .84), (84, 0, 0)), at(fuse([metal(shape(ball(p, .13, '#4a4a6a', 7, 5)), 'iron') for p in ((0, 0, .13), (.27, 0, .13), (.13, .22, .13), (.13, .08, .35))]), (.42 - .1, .75, 0), (0, 0, 0), .8) if 0 else rope([(0, .82, .84), (.1, .95, .5), (.22, .88, .05)], .03, n=3)]; return L, None
def keg(): look(**WAKE); return [barrel(.70, .30, '#a84a3a', '#4a4a6a'), at(fishbone(.27, t=.03), (0, -.292, .36), (0, 0, 0)), rope([(0, 0, .68), (.05, -.05, .80), (.12, -.02, .86)], .02, n=3), glow(ball((.13, -.02, .87), .035, '#ffb040', 5, 4), '#ff8a2a', .05)], None
def tent():
    """an old sail over two crossed oars, patched; somebody sleeps in it with his boots out"""
    look(**WAKE); K = []; L = []; z1 = 2.72
    for sy in (-2.1, 2.1): L += [bar((-1.95, sy, -.2), (.32, sy, z1 + .42), .09, .09, '#a8705a', (0, -1, 0)), bar((1.95, sy, -.2), (-.32, sy, z1 + .42), .09, .09, '#a8705a', (0, -1, 0))]
    L += [bar((0, -2.4, z1), (0, 2.3, z1), .10, .10, '#8a5a4a')]; m = 8; V_ = np.linspace(-2.35, 2.2, m + 1)
    for i in range(m):
        for sg in (1, -1): net = np.array([[(sg * (u * 2.12 - .10 * math.sin(math.pi * u)), y, z1 + .06 - (z1 + .02) * u - .10 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 5)] for y in (V_[i], V_[i + 1])]); s = cloth(net, (RED, BONEC)[i % 2], .035); s.w[:] = 0; L.append(s)
    b = crisp(slab([(-1.9, 0), (1.9, 0), (0, 2.6)], .05, .01, C('#c8a88a')), 40); L += [at(b, (0, 2.05, .05)), at(rug_(1.1, 2.6), (.1, .0, .02))] + [shape(at(pipe([(0, 0, .10), (0, -.02, .34), (0, -.16, .42)], [.10, .11, .07], 6, 4, '#5a3a4a'), (.0 + dx, -1.75, 0), (0, 0, dx * 60))) for dx in (-.14, .16)] + [shape(ball((.05, -.55, .20), (.38, 1.0, .22), '#6a7ab8', 9, 5)), at(barrel(.62, .26), (-1.0, 1.4, 0)), at(patch(.5, .5, PLUM, 2), (.98, -.8, 1.35), (0, 0, 0)) if 0 else fuse([at(crate(.5, 2, '#a8705a'), (1.0, 1.5, 0))])]; return L, None
def rug_(w, l): return fuse([block((w, l, .05), (0, 0, 0), PLUM), block((w * .8, l * .9, .06), (0, 0, 0), '#c8705a')])
def treasure():
    """a chest that will not shut any more, and the captain on top"""
    from tombs import gold_heap_a
    L, _ = gold_heap_a(); look(**WAKE); s = fuse(L[:-9] if 0 else L); s = at(s, (0, 0, 0), (0, 0, 30), (.92)); s.p[:, 2] *= .62; L = [s]; W = '#8a4a3a'; ch = [block((1.15, .75, .55), (0, 0, 0), W)] + [block((.10, .80, .58), (x, 0, -.01), 'gold') for x in (-.42, .42)] + [block((1.2, .82, .08), (0, 0, .50), 'gold')]
    lid = [crisp(at(turn([(.40, -.575), (.40, .575)], 12, C(W)), (0, 0, 0), (0, 90, 0)), 40)] + [gilt(crisp(at(turn([(.43, -.05), (.43, .05)], 12), (x, 0, 0), (0, 90, 0)), 40)) for x in (-.42, .42)]; li = fuse(lid); keep = li.p[li.f][:, :, 2].mean(1) > -.02; li.f = li.f[keep]; li = fuse([li, block((1.15, .8, .03), (0, 0, -.02), DARK)]); ch.append(at(li, (0, .55, .82), (-62, 0, 0)))
    g = rng(3); ch += [gilt(crisp(at(turn([(.10, 0), (.10, .025), (0, .03)], 7), (g.uniform(-.45, .45), g.uniform(-.28, .22), .56 + g.uniform(0, .10)), (g.uniform(-30, 30), g.uniform(-30, 30), 0)), 40)) for i in range(16)]; L += [at(fuse(ch), (.1, .1, .12), (-7, 5, 14)), at(crab(.95), (-.02, -.05, .72), (0, 0, 8))]; return L, None
def flag_(): look(**WAKE); return [shape(pipe([(0, 0, -.6), (.03, 0, 3), (0, 0, 6.05)], [.12, .10, .07], 7, 4, '#8a5a4a')), gilt(ball((0, 0, 6.1), .12, n=7, m=5)), crisp(turn([(.42, -.1), (.30, .16), (0, .2)], 7, C('#8f86a8')), 40)], [bigflag(2.6, 1.55, (.05, 0, 5.95), 1)]
def plank_bridge():
    """eight metres of odd boards over the water, humped a little, ropes for a rail"""
    look(**WAKE); g = rng(4); z = lambda y: .35 * (1 - (y / 4) ** 2); L = [at(block((2.0 + g.uniform(-.12, .10), .37, .10), (g.uniform(-.04, .04), 0, -.10), pick(g, PW + ('#a8705a', RED if i == 8 else '#9a6a78'), .06), wob=.015, seed=i), (0, y, z(y)), (math.degrees(math.atan(-.0438 * y)), 0, g.uniform(-1.5, 1.5))) for i, y in enumerate(np.linspace(-3.8, 3.8, 20))]
    L += [sweep([(sg * .8, y, z(y) - .20) for y in np.linspace(-4, 4, 7)], .16, .18, (0, 0, 1), col='wood') for sg in (1, -1)]
    for sg in (1, -1):
        P = (-3.8, -1.3, 1.3, 3.8); L += [pole((sg * .90, y, -.45), (sg * .90, y, z(y) + 1.05), .07, i + 3 * sg + 5, PW) for i, y in enumerate(P)] + [rope([(sg * .90, a, z(a) + .95), (sg * .90, (a + b) / 2, z((a + b) / 2) + .72), (sg * .90, b, z(b) + .95)], .035, n=4) for a, b in zip(P[:-1], P[1:])]
    L.append(at(gull(.9), (.90, -3.8, 1.10), (0, 0, 40))); return L, None
FN = dict(ship=pship, flag=flag_); ALL = 'galleon ship shack_a shack_b mast cannon keg tent treasure flag plank_bridge'.split()
def make(n): s, c = FN.get(n, globals()[n])(); done('town/blackwake/' + n, s, c, ground=None if n in ('galleon', 'ship') else 0.0)
if __name__ == '__main__': [make(n) for n in ALL]
