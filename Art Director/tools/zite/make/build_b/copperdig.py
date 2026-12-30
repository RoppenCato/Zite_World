"""Copperdig, the kobolds' mine: crooked warm timber in violet rock, copper in veins, amber lamps, candles on everything. A hut there is a miner's hat with a candle on its brim."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from anvilrest import *
MINE = dict(wall='#c08a58', stone=('#8575b0', '#9384bb', '#786aa4'), trim='#dba368', roof=('#8a7fae', '#9a8fbc', '#7a6fa0'), wood='#a8683e', leaf='#7a4a36', glass='#ffae48', metal='gold', under='#5d4a7a', plinth=('#6d5f9c', '#796ba8', '#625592'), cloth=('#d8553a', 'gold'))
WOODS = ('#b8764a', '#a8683e', '#c4865a', '#9a5c38'); ROCK, PINK, AMBER, ORE = '#8c7cb4', '#ff6ad0', '#ffb02e', '#f08a4a'
def pole(a, b, r=.12, seed=0, col=None, n=6, crook=.05, cut=True):
    """a crooked round timber from a to b with pale sawn ends"""
    a, b = np.asarray(a, float), np.asarray(b, float); g = rng(seed); l = np.linalg.norm(b - a); j = lambda: g.uniform(-1, 1, 3) * crook * min(l, 3); s = pipe([a, a + (b - a) * .33 + j(), a + (b - a) * .68 + j(), b], [r * 1.12, r, r * 1.04, r * .92], n, 4, pick(g, col or WOODS), ends=('flat', 'flat')); s = crisp(s, 50)
    d = np.linalg.norm(s.p - b, axis=1) < r * 1.2; dye(s, sunny(C('#e8b882'), .3), (d & (s.normals() @ unit(b - a) > .7)) * 1.0); return s
def board(size, p, seed=0, rz=0.0, col=None): g = rng(seed); return block(size, p, pick(g, col or WOODS, .07), 1, rz, wob=min(.03, min(size) * .3), seed=seed)
def slat(a, b, w, t, seed=0, col=None, up=(0, -1, 0)):
    g = rng(seed); s = bar(a, b, w, t, 'white', up); s.c[:] = pick(g, col or WOODS, .07); return s
def bind(p, r, d=(0, 0, 1), col='#e8cf9a'): return at(crisp(hoop(r, .05, .14, 7, col, 1), 40), p, aim(d))
def cluster(n, h, r, p=(0, 0, 0), col='pink', seed=0, lean=28, spread=.6, sides=6, sub=0):
    """crystals out of one place: n of them, the tallest h, r thick; they shine from their foot"""
    g = rng(seed); S = dict(pink=[(0, '#a02fd0'), (.45, '#ff5ac8'), (1, '#ffd2f4')], blue=[(0, '#3a48d8'), (.5, '#3fa8ff'), (1, '#d4f4ff')], amber=[(0, '#d8541e'), (.5, '#ff9a34'), (1, '#ffe6a0')], violet=[(0, '#4a22b8'), (.5, '#8f5aff'), (1, '#e6d2ff')], teal=[(0, '#106a8a'), (.5, '#22c8c0'), (1, '#d2fff2')])[col]; L = []
    for i in range(n):
        k = 1.0 if i == 0 else g.uniform(.35, .75); a = g.uniform(0, 360) if i else 0; q = 0 if i == 0 else spread * g.uniform(.5, 1.1); t = 6 if i == 0 else lean * g.uniform(.6, 1.2); s = facets(needle(h * k, r * (.55 + .45 * k), sides, .30, .5, seed=seed * 7 + i), glass(S, h * k, var=.08, seed=i), (0 if h < 2.4 or i else r * .06), .15, .05, sub=sub, inner=False); L.append(at(s, (q * math.sin(math.radians(a)), -q * math.cos(math.radians(a)), -h * k * .08), R(0, 0, a) @ R(t, 0, 0)))
    return at(fuse(L), p)
def candle(h=.4, r=.07, p=(0, 0, 0), seed=0, n=6, lit_=True):
    """a stub of tallow, run down one side, its flame alight"""
    g = rng(seed); s = [crisp(turn([(r * 1.7, 0), (r * 1.15, h * .12), (r, h * .4), (r * .95, h * .96), (r * .55, h)], n, C(pick(g, ('#fff0d0', '#ffe6b8', '#f8e2c8'), .03))), 50)]; s[0].a[:] = .7
    if lit_: f = turn([(r * .20, h), (r * .55, h + r * 1.1), (r * .30, h + r * 2.4), (0, h + r * 3.8)], 5, C('#ffb42a')); f.c = mix(np.broadcast_to(C('#ff8a1e'), f.p.shape), np.broadcast_to(C('#fff0a0'), f.p.shape), ss(h, h + r * 1.6, f.p[:, 2])); f.a[:] = .03; s.append(f)
    return at(fuse(s), p)
def nugget(r, p, col, seed): return crisp(ball(p, (r, r * .85, r * .75), col, 6, 4, .28, seed), 22)
# ---------------------------------------------------------------- the mine
def mine_entrance():
    """a hole in violet rock with copper in it, shored up with timbers that lean on one another; a board with a dog's face, candles along the lintel"""
    look(**MINE); L = [crag((4.8, 7.0, 7.3), 11, (-4.6, .6, 0), 620, 6, veins=1.0), crag((4.8, 6.8, 6.6), 12, (4.75, .7, 0), 620, -6, veins=1.0), crag((8.4, 6.2, 3.6), 13, (0, 1.3, 4.5), 560, 4, sink=.08), crag((2.4, 2.2, 1.6), 14, (-5.4, -2.6, 0), 200, 20), crag((2.0, 2.0, 1.3), 15, (5.6, -2.4, 0), 200, 70)]
    d = block((4.6, .3, 5.0), (0, 2.9, -.5), '#2a1f4a'); L.append(d); L += [block((.3, 5.0, 5.0), (sx * 2.15, .8, -.5), '#3a2c5e') for sx in (1, -1)] + [block((4.4, 5.0, .3), (0, .8, 4.5), '#33265a')]
    for j, y in enumerate((-2.1, .1, 2.0)):
        for sx in (1, -1): L.append(pole((sx * 1.95, y, -.6), (sx * 1.72, y + .05, 4.0), .27 - .03 * j, 3 + j * 2 + sx))
        L += [pole((-2.55 + .1 * j, y, 3.98), (2.55, y, 4.18 - .1 * j), .29 - .03 * j, 9 + j)] + [bind((sx * 1.74, y + .04, 3.72), .30, (0, 0, 1)) for sx in (1, -1) if j == 0]
    for i in range(4): L.append(slat((-1.9 + i * .1, -2.0 + i * 1.3, 4.35), (2.0, -1.9 + i * 1.3, 4.45), .9, .08, 20 + i, up=(0, 0, 1)))
    L += [pole((-2.0, -2.32, .9), (-1.0, -2.36, 3.9), .12, 31), pole((2.0, -2.32, 1.2), (1.0, -2.36, 4.0), .12, 32)]
    # the board: a dog's face in a miner's hat
    B = [at(slat((-1.35, 0, 0), (1.4, 0, .06), .95, .12, 41, ('#dba368',)), (0, 0, 0))]; f = [crisp(slab([(-.30, -.28), (.30, -.28), (.40, .10), (.20, .34), (-.20, .34), (-.40, .10)], .10, .02, C('#8a4a34')), 40), at(crisp(slab([(-.10, 0), (.12, 0), (.03, .34)], .08, .01, C('#8a4a34')), 40), (.33, -.02, .16), (0, 24, 0)), at(crisp(slab([(-.12, 0), (.10, 0), (-.03, .34)], .08, .01, C('#8a4a34')), 40), (-.33, -.02, .16), (0, -24, 0)), ball((0, -.10, -.14), (.15, .12, .11), '#c07a52', 7, 5), ball((0, -.21, -.08), (.05, .04, .04), 'ink', 5, 4)] + [ball((sg * .16, -.07, .09), (.055, .03, .07), '#ffd84a', 6, 4) for sg in (1, -1)]
    f[-1].a[:] = f[-2].a[:] = .1; f += [crisp(slab([(-.42, .26), (.42, .26), (.30, .34), (.20, .56), (-.20, .56), (-.30, .34)], .16, .03, C('#f0a030')), 40), candle(.16, .045, (0, -.05, .56), 2)]; B.append(at(fuse(f), (0, -.10, .02), (0, 0, 0), 1.25)); L.append(at(fuse(B), (0, -2.52, 4.78), (0, -3, 0)))
    L += [candle(g_, .075, (x, -2.16, 4.30 + .02 * i), i) for i, (x, g_) in enumerate(((-2.1, .34), (-1.85, .22), (1.75, .28), (2.0, .42), (2.25, .2)))]
    L += [lantern((sx * 1.5, -2.42, 3.84), 1.25, .3, AMBER) for sx in (1, -1)] + [cluster(5, 1.5, .24, (-3.6, -2.6, .1), 'pink', 3), cluster(4, 1.1, .2, (4.6, -2.5, .2), 'blue', 4), cluster(4, 1.6, .26, (3.0, -.9, 6.1), 'pink', 6), cluster(3, .9, .16, (-1.3, 1.9, .0), 'blue', 8)]
    L += [block((.22, 1.5, .1), (x, 0, 0), 'wood', rz=90) for x in ()]
    for sg in (1, -1): L.append(metal(bar((sg * .45, -2.9, .08), (sg * .45, 2.6, .08), .07, .07, '#9aa0c8'), 'steel'))
    for i in range(6): L.append(board((1.5, .22, .1), (0, -2.6 + i * .95, -.05), 60 + i, 3 * (i % 3 - 1)))
    return L, None
def hut():
    """a kobold's hut: crooked boards beneath a miner's hat of dented tin, a candle as thick as a man on its brim"""
    look(**MINE); w, d = 4.4, 3.6; F = -d / 2; g = rng(5); L = [block((w + .2, d + .2, .75), (0, 0, -.5), 'plinth', (.98, .98)), block((w - .1, d - .1, 1.9), (0, 0, .2), '#7a4a3a')]
    for sy, n in ((F, 9), (-F, 9)):
        for i in range(n): x = (i + .5) / n * w - w / 2; 
        L += [slat(((i + .5) / n * w - w / 2, sy, .1), ((i + .5) / n * w - w / 2 + g.uniform(-.07, .07), sy, 2.15 + g.uniform(-.06, .10)), w / n - .03, .12, i + 5) for i in range(n) if not (sy < 0 and abs((i + .5) / n * w - w / 2) < .62)]
    for sx in (1, -1): L += [slat((sx * w / 2, (i + .5) / 7 * d - d / 2, .1), (sx * w / 2, (i + .5) / 7 * d - d / 2 + g.uniform(-.06, .06), 2.12), d / 7 - .03, .12, i + 30, up=(sx, 0, 0)) for i in range(7)]
    for sx in (1, -1):
        for sy in (1, -1): L.append(pole((sx * (w / 2 + .02), sy * (d / 2 + .02), -.4), (sx * (w / 2 - .02), sy * d / 2, 2.35), .14, int(7 + sx * 2 + sy)))
    o = lambda rx, ry, z, k=0: [(rx * math.cos(a) * (1 + k * math.sin(3 * a)), ry * math.sin(a) * (1 + k * math.cos(2 * a)), z + k * 1.4 * math.sin(2 * a + 1)) for a in np.arange(16) / 16 * TAU]; T = C('#f0a63a')
    H = shape(loft(np.array([o(2.78, 2.38, 2.02, .03), o(2.86, 2.46, 2.10, .03), o(2.20, 1.86, 2.34, .02), o(2.02, 1.70, 2.62), o(1.86, 1.56, 3.25, .02), o(1.35, 1.12, 3.72), o(.55, .5, 3.92)]), T, (True, True))); H = metal(H, 'brass'); H.c = mix(H.c, np.broadcast_to(T, H.c.shape), .6); dye(H, '#b5602e', ss(.62, .80, noise(H.p[:, 0] * 1.5, H.p[:, 1] * 1.5, H.p[:, 2] * 1.5)) * .55); L += [H, sweep([(0, -1.66, 2.66), (0, -1.54, 3.28), (0, -1.1, 3.76), (0, 0, 3.98), (0, 1.1, 3.76), (0, 1.54, 3.28), (0, 1.66, 2.66)], .30, .14, (0, 0, 1), col='#ffc860'), at(crisp(hoop(1.0, .10, .24, 16, '#a8522e', 1), 40), (0, 0, 2.62))]; L[-1].p *= [2.04, 1.72, 1]; L[-2] = L[-2]
    L += [block((.95, .34, .5), (0, -1.86, 2.62), '#c9702e', (.9, .9)), candle(1.0, .24, (0, -1.98, 3.08), 3, 9), at(fuse([ball((.22, -.12, .30), (.09, .09, .22), '#fff0d0', 6, 5), ball((-.24, -.02, .16), (.08, .08, .26), '#ffe6b8', 6, 5)]), (0, -1.98, 3.0))]
    q = cutline(1.15, 1.75, .3); L += [at(fuse([pane(q, '#4a2a34', -.02, 1.0)] + [slat(((i - 1) * .36, -.07, .02), ((i - 1) * .36 + .02, -.07, 1.62 - .1 * abs(i - 1)), .34, .07, 50 + i, ('#8a4a34', '#7a4030')) for i in range(3)] + [slat((-.62, -.10, -.1), (-.66, -.10, 1.86), .16, .16, 55), slat((.62, -.10, -.1), (.60, -.10, 1.80), .16, .16, 56), slat((-.85, -.12, 1.84), (.82, -.12, 1.76), .20, .18, 57), slat((-.5, -.13, .5), (.5, -.13, .95), .12, .05, 58), gilt(ball((.36, -.15, .85), .055, n=6, m=4))]), (0, F - .05, .1))]
    L += [at(fuse([pane(np.array([(-.32, 0), (-.34, .5), (.30, .56), (.34, .02)]), 'warm', -.08, .12), slat((-.45, -.12, -.05), (.45, -.12, .0), .12, .12, 61), slat((-.42, -.12, .56), (.42, -.12, .62), .12, .12, 62), slat((-.36, -.12, -.02), (-.38, -.12, .58), .10, .10, 63), slat((.36, -.12, 0), (.34, -.12, .6), .10, .10, 64), slat((0, -.11, 0), (0, -.11, .56), .05, .05, 65)]), (1.5, F - .02, .85), (0, -4, 0)), candle(.3, .07, (1.35, F - .22, .84), 7), candle(.2, .06, (1.55, F - .22, .84), 8)]
    L += [slat((-2.0, F - .35, .55), (-1.0, F - .35, .55), .30, .07, 70, up=(0, 0, 1)), pole((-1.9, F - .35, 0), (-1.85, F - .35, .55), .05, 71), pole((-1.1, F - .35, 0), (-1.1, F - .35, .55), .05, 72)]
    p = fuse([pole((0, 0, 0), (0, 0, 1.3), .035, 74, crook=.01), metal(crisp(pipe([(-.42, 0, 1.12), (-.2, 0, 1.28), (0, 0, 1.32), (.2, 0, 1.28), (.42, 0, 1.12)], [.01, .05, .06, .05, .01], 5, 6), 40), 'steel')]); L.append(at(p, (-1.7, F - .38, .05), (-12, 9, 0))); return L, None
def scaffold(levels, seed):
    look(**MINE); L = [pole((x, y, -.8), (x + (.06 if y > 0 else -.05), y, 6.0 + .12 * ((i + j) % 3)), .12, seed + i * 3 + j) for i, x in enumerate((-1.8, 0, 1.8)) for j, y in enumerate((-1.2, 1.2))]; g = rng(seed)
    for k, z in enumerate(levels):
        L += [pole((-2.0, y, z - .16), (2.0, y, z - .12), .085, seed + 20 + k * 3 + int(y)) for y in (-1.2, 1.2)] + [board((.64, 2.7 + g.uniform(-.12, .12), .09), (-1.68 + i * .67, g.uniform(-.06, .06), z - .05), seed + k * 10 + i, g.uniform(-2, 2)) for i in range(6) if not (k == 1 and i == seed % 5 + 1)]
        a, b = ((-1.8, 1.8) if k % 2 == 0 else (1.8, -1.8)); L.append(slat((a, 1.32, z - 1.7), (b, 1.32, z - .2), .14, .06, seed + 40 + k)); L += [bind((x, -1.2, z - .14), .15) for x in (-1.8, 1.8)]
    top = levels[-1]; L += [pole((1.22, -1.48, -.1), (1.18, -1.34, top + .7), .05, seed + 50, crook=.015), pole((1.70, -1.48, -.1), (1.72, -1.34, top + .7), .05, seed + 51, crook=.015)] + [slat((1.14, -1.47 + .14 * i / 10, .35 + i * .42), (1.78, -1.47 + .14 * i / 10, .35 + i * .42), .07, .05, seed + 60 + i) for i in range(int(top / .42))]
    L += [bar((-1.4, -1.1, 4.28), (-1.4, -1.42, 4.28), .08, .08, 'wood'), lantern((-1.4, -1.32, 4.24), 1.3, 0, AMBER)]; return L
def scaffold_a(): 
    L = scaffold((2.0, 4.2), 3); L += [at(crisp(turn([(.26, 0), (.34, .42), (.30, .42), (.24, .1), (0, .1)], 8, C('#8a5a48')), 40), (.5, .3, 2.05)), nugget(.17, (.5, .3, 2.42), ORE, 3), nugget(.14, (.62, .2, 2.46), '#f0a060', 4), candle(.3, .07, (-1.1, .7, 4.25), 2), candle(.2, .06, (-.9, .8, 4.25), 3)]; return L, None
def scaffold_b():
    L = scaffold((1.6, 3.4, 5.4), 8); L += [board((.7, .5, .5), (-1.1, .5, 3.45), 9, 14), nugget(.18, (.4, .6, 5.6), ORE, 5), candle(.34, .07, (.1, .7, 5.45), 5), candle(.22, .06, (-1.0, .4, 3.95), 6)]; p = [(-.9, 1.25, 5.0), (-.2, 1.3, 4.5), (.6, 1.28, 5.0)]; L.append(rope(p, .03)); return L, None
def crane():
    """a mast on a block of stone, a leaning arm, a wheel to wind it up, a bucket of ore with a crystal in it"""
    look(**MINE); L = [block((2.6, 2.6, .95), (0, 0, -.5), 'plinth', (.92, .92)), block((2.1, 2.1, .22), (0, 0, .42), 'stone', (.95, .95)), pole((0, 0, .4), (.05, 0, 6.6), .27, 2, n=7), pole((0, 1.3, 5.3), (0, -3.6, 6.85), .20, 4, n=7), pole((0, -.15, 2.5), (0, -2.0, 6.2), .13, 5)]
    L += [pole((sx * .9, sy * .9, .5), (sx * .12, sy * .12, 2.6), .10, 6 + sx + 3 * sy) for sx in (1, -1) for sy in (1, -1)] + [bind((.05, -.1, 5.75), .36), bind((.02, 0, 2.5), .33), rope([(0, -3.5, 6.75), (0, -3.5, 4.6), (0, -3.5, 2.95)], .035), rope([(0, 1.2, 5.3), (.3, .7, 3.6), (.5, .15, 2.3)], .035), at(gilt(hoop(.17, .1, .12, 10, 'gold', 1)), (0, -3.5, 6.72), (0, 90, 0))]
    wh = [at(crisp(hoop(.86, .12, .16, 14, '#a8683e', 1), 40), (0, 0, 0), (0, 90, 0))] + [bar((0, -.82 * math.cos(a), -.82 * math.sin(a)), (0, .82 * math.cos(a), .82 * math.sin(a)), .08, .08, 'wood', (1, 0, 0)) for a in (0, 1.05, 2.09)] + [bar((0, .98 * math.cos(a), .98 * math.sin(a)), (.34, .98 * math.cos(a), .98 * math.sin(a)), .06, .06, 'trim', (0, 0, 1)) for a in np.arange(6) * TAU / 6 + .3] + [bar((-.5, 0, 0), (.2, 0, 0), .18, .18, 'wood', (0, 0, 1))]; L.append(at(fuse(wh), (.62, 0, 2.05)))
    b = [crisp(turn([(.34, 0), (.52, .8), (.45, .8), (.36, .55), (0, .55)], 9, C('#9a5c38')), 40)] + [metal(crisp(hoop(r, .05, .09, 9, '#7a80a8', 1), 40), 'iron') for r in (.40, .50)]; b[1].p[:, 2] += .2; b[2].p[:, 2] += .62; b += [pipe([(-.46, 0, .78), (-.30, 0, 1.15), (0, 0, 1.28), (.30, 0, 1.15), (.46, 0, .78)], [.03] * 5, 5, 6, '#7a80a8')] + [nugget(g_, (x, y, .72), c, i) for i, (x, y, g_, c) in enumerate(((.18, .1, .22, ORE), (-.18, .12, .20, '#f0a060'), (.02, -.2, .22, '#c8683a')))] + [cluster(2, .75, .12, (-.02, .05, .62), 'pink', 2)]; L.append(at(fuse(b), (0, -3.5, 1.72), (3, 0, 20))); L += [candle(.28, .07, (-.8, -.8, .64), 1), candle(.18, .06, (-.62, -.95, .64), 2)]; return L, None
def wheel_(r, p, w=.12): return at(fuse([metal(crisp(turn([(0, -w / 2), (r, -w / 2), (r, w / 2), (0, w / 2)], 10, C('#6a7098')), 40), 'iron'), gilt(crisp(turn([(0, -w / 2 - .03), (r * .35, -w / 2 - .03), (r * .35, w / 2 + .03), (0, w / 2 + .03)], 6), 40))]), p, (0, 90, 0))
def minecart():
    """a little wagon full of copper ore, one crystal and a candle stuck on its rim. It rides the rails: wheels 0.45 either way"""
    look(**MINE); L = []; o = lambda x, y, z: [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    for i in range(4): z = .42 + i * .19; x, y = .40 + i * .045, .66 + i * .05; L += [board((x * 2 + .1, .07, .185), (0, sy * y, z), i + 3 * sy + 9) for sy in (1, -1)] + [board((.07, y * 2, .185), (sx * x, 0, z), i + 5 * sx + 20) for sx in (1, -1)]
    L += [block((.95, 1.5, .14), (0, 0, .34), '#6a4030')] + [metal(block((.09, .09, .86), (sx * .53, sy * .76, .36), '#7a80a8', (1, 1)), 'iron') for sx in (1, -1) for sy in (1, -1)] + [copper(block((1.26, .10, .09), (0, sy * .86, 1.16), 'roof'), 1) for sy in (1, -1)] + [copper(block((.10, 1.82, .09), (sx * .59, 0, 1.16), 'roof'), 2) for sx in (1, -1)]
    L += [wheel_(.28, (sx * .45, sy * .48, .29)) for sx in (1, -1) for sy in (1, -1)] + [bar((-.5, sy * .48, .29), (.5, sy * .48, .29), .07, .07, '#6a7098', (0, 0, 1)) for sy in (1, -1)]; g = rng(4)
    L += [nugget(g.uniform(.20, .29), ((i % 3 - 1) * .32 + g.uniform(-.06, .06), (i // 3 - 1) * .42 + g.uniform(-.08, .08), 1.10 + g.uniform(0, .12) + (.18 if i == 4 else 0)), pick(g, (ORE, '#d8703a', '#f7a862', '#9384bb')), i) for i in range(9)] + [cluster(3, .62, .11, (.12, -.1, 1.25), 'pink', 5, 34, .16), candle(.26, .06, (-.59, -.86, 1.24), 2)]; return L, None
def _rails(f, n=7):
    look(**MINE); g = rng(3); L = [board((1.5, .24, .11), (f(t)[0], f(t)[1], -.05), i + 3, f(t)[2] + g.uniform(-2.5, 2.5)) for i, t in enumerate(np.linspace(.06, .94, n))]; T = np.linspace(0, 1, 2 if f(.5)[0] == 0 else 8)
    for s in (-1, 1): P = np.array([(f(t)[0] + s * .45, f(t)[1], .095) for t in T]); L.append(metal(sweep(P, .075, .10, (0, 0, 1), '#aab2d8'), 'steel'))
    L += [metal(block((.10, .10, .07), (f(t)[0] + s * .53, f(t)[1], .05), '#7a80a8'), 'iron') for t in np.linspace(.06, .94, n)[::2] for s in (-1, 1)]; return L
def rails(): return _rails(lambda t: (0.0, 2 - 4 * t, 0.0)), None
def rails_bend(): return _rails(lambda t: (1.2 * t * t, 2 - 4 * t, math.degrees(math.atan2(2.4 * t, 4)))), None
def heap(R_, cols, seed, w=1.1, d=.95):
    """stones heaped in rings [(how many, how far out, how high, how big)], the lowest ones sunk in the ground"""
    g = rng(seed); L = []; k = 0
    for n, q, z, r in R_:
        for i in range(n): a = (i + g.uniform(-.18, .18)) / n * TAU + z * 2; e = r * g.uniform(.82, 1.18); L.append(nugget(e, (math.cos(a) * q * w, math.sin(a) * q * d, z if z > .3 else e * .45), pick(g, cols, .06), seed * 40 + k)); k += 1
    return L
RINGS = ((8, .92, .16, .34), (3, .45, .20, .40), (5, .52, .52, .33), (3, .22, .82, .30), (1, 0, 1.06, .26))
def ore_pile_a():
    """copper ore, a pick left in it"""
    look(**MINE); L = heap(RINGS, (ORE, '#d8703a', '#c05c34', '#f7a862', '#8c7cb4'), 2); L += [cluster(3, .7, .12, (.62, -.62, .50), 'amber', 3, 30, .2), pole((-.2, .1, .7), (.5, -.5, 1.55), .04, 4, crook=.01), metal(crisp(at(pipe([(-.40, 0, -.10), (-.2, 0, .05), (0, 0, .08), (.2, 0, .05), (.40, 0, -.10)], [.01, .045, .055, .045, .01], 5, 6), (.5, -.5, 1.5), (0, 0, 40)), 40), 'steel')]; return L, None
def ore_pile_b():
    """violet rock with pink crystals in it"""
    look(**MINE); L = heap(RINGS, ('#8c7cb4', '#786aa4', '#a394c8', '#6a5a98'), 5, 1.05, .95); L += [cluster(4, .95, .15, (-.1, -.1, .92), 'pink', 6, 32, .3), cluster(3, .6, .10, (.70, -.72, .34), 'blue', 7, 34, .2), candle(.24, .06, (-.42, -.62, .74), 4)]; return L, None
def lamp():
    look(**MINE); L = [pole((0, 0, -.5), (.06, .05, 2.3), .10, 3), pole((.05, .1, 2.12), (-.02, -.56, 2.42), .065, 4), bind((.05, .04, 2.12), .13), lantern((0, -.5, 2.36), 1.3, 0, AMBER), board((.34, .30, .09), (0, .02, 2.28), 5), candle(.24, .06, (.05, .05, 2.36), 2), nugget(.2, (.2, -.12, .05), ROCK, 3), nugget(.16, (-.16, -.14, .04), '#786aa4', 5)]; return L, None
def candles_a():
    """a kobold's heap of candles in one great puddle of wax, on and round a dented hat; at its foot a bit of cheese, for luck"""
    look(**MINE); g = rng(3); L = [crisp(turn([(.60, -.1), (.56, .05), (.42, .12), (.16, .17), (0, .17)], 13, C('#e8b878')), 40)]; L[0].p[:, :2] *= (1 + .12 * np.sin(3 * np.arctan2(L[0].p[:, 1], L[0].p[:, 0])))[:, None]; 
    h = metal(crisp(turn([(.30, .12), (.31, .15), (.20, .19), (.18, .34), (.10, .42), (0, .44)], 10), 40), 'brass'); h.p += [.06, .06, 0]; L.append(h)
    for i in range(12): a = i * 2.4; q = .10 + .036 * i; x, y = q * math.cos(a), q * math.sin(a); k = i == 0; L.append(candle(.30 if k else g.uniform(.12, .44), g.uniform(.042, .062), (.06 if k else x, .06 if k else y, .42 if k else .10), i))
    ch = crisp(slab([(0, 0), (.22, 0), (.22, .12), (.0, .10)], .13, .01, C('#ffc93a')), 40); L += [at(ch, (.24, -.46, .06), (0, 0, 30)), ball((.30, -.50, .11), .022, '#d8902a', 5, 3)]; return L, None
ALL = {k: v for k, v in list(globals().items()) if k in 'mine_entrance hut scaffold_a scaffold_b crane minecart rails rails_bend ore_pile_a ore_pile_b lamp candles_a'.split()}
def make(n): s, c = ALL[n](); done('town/copperdig/' + n, s, c)
if __name__ == '__main__': [make(n) for n in ALL]
