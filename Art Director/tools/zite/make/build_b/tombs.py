"""The tombs of Golden Sands: warm sandstone without, black stone with gold and turquoise within. The kings of stone sleep, and nobody should wake them."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from saffra import *
SAND, SAND2, BLACK, BLACK2, GOLD_, TEAL, LAP, EMBER = '#eab571', '#dfa35e', '#352c52', '#443a66', '#ffb53a', '#1fd6c6', '#2a5fd0', '#e8643a'
TOMB = dict(wall=SAND, stone=(SAND2, '#e6ae68', '#d29552'), trim='#f7cf94', roof=('#2f7fc0',), wood='#8a5a3c', leaf='#2a5fd0', glass='#ffb040', metal='gold', under='#8a5a5a', plinth=('#c98a4e', '#d4985a', '#bd7f46'), cloth=('#1fa8a0', 'gold'))
def oval_(rx, ry, z, y=0.0, n=12, k=1.0): a = np.arange(n) / n * TAU; return np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** k * rx, y + np.sign(np.sin(a)) * np.abs(np.sin(a)) ** k * ry, a * 0 + z], 1)
def arc(c, w, h, n=5): return [(c[0] - w / 2 + w * t, c[1], c[2] + h * (1 - (2 * t - 1) ** 2)) for t in np.linspace(0, 1, n)]
def king(k=1.0, skin=GOLD_, c1=LAP, c2=GOLD_, eyes='shut', beard=True, long=1.0, plain=False, cap=True):
    """the head of a sleeping king, two high from chin to crown, its middle at the nought, looking to -y: a striped headcloth to the shoulders, lids shut, the ghost of a smile"""
    c = C(skin); L = [shape_(loft(np.array([oval_(.26, .24, -.96, -.30), oval_(.50, .50, -.78, -.18), oval_(.68, .66, -.38, -.06), oval_(.73, .74, .05, 0), oval_(.70, .74, .45, .02), oval_(.52, .58, .86, .06)]), c, (True, True)))]; m = (lambda s: s) if plain else gilt; dk = tone(c, .72) if plain else C('#2a2140')
    L[0].c = np.broadcast_to(sunny(c, .5), L[0].p.shape).copy()
    L += [shape_(loft(np.array([[(-.17, -.62, -.16), (.17, -.62, -.16), (.10, -.99, -.17), (-.10, -.99, -.17)], [(-.09, -.66, .26), (.09, -.66, .26), (.05, -.80, .24), (-.05, -.80, .24)]])[:, ::-1], tone(c, 1.06), (True, True))), ball((0, -.68, -.40), (.24, .11, .065), tone(c, .86, 1.2), 8, 5), ball((0, -.66, -.50), (.18, .11, .06), tone(c, .92, 1.15), 8, 5)]
    for sg in (1, -1):
        L += [ball((sg * .31, -.60, .10), (.19, .13, .12), tone(c, 1.05), 8, 5), sweep(np.array(arc((sg * .31, -.735, .05), .40, -.055)), .045, .045, (0, 0, 1), col=dk), bar((sg * .49, -.69, .05), (sg * .68, -.50, .00), .045, .04, dk), sweep(np.array(arc((sg * .32, -.70, .26), .46, .06)), .07, .06, (0, 0, 1), col=dk), shape_(ball((sg * .76, -.05, .02), (.09, .15, .22), tone(c, .95), 6, 5))]
        if eyes != 'shut': e = ball((sg * .31, -.73, .045), (.15, .03, .02), eyes, 7, 4); e.a[:] = .03; L.append(e)
    if cap: q = melon(1.0, .72, 12, (c1, c2), 'half', deep=.02, fin=0, z=.42); q.p[:, 1] = q.p[:, 1] * .98 + .10; L.append(q)
    n = 7
    for sg in (1, -1):
        for i in range(n): t0, t1 = i / n, (i + 1) / n; z1, z0 = .52 - 1.75 * long * t0, .52 - 1.75 * long * t1; wm = .30 + .46 * math.sin(min(1, (t0 + t1) / 2 * 1.35) * math.pi / 2); y = -.02 - .12 * t0; s = block((wm, .92 - .25 * t0, z0 * -1 + z1 - .01), (sg * (.70 + wm / 2 - .02 + .02 * i), y, z0), (c1, c2)[i % 2]); L.append(s if i % 2 == 0 or plain else gilt(s))
    L += [m(sweep([(sg_ * .02 + math.sin(b) * .80, .02 - math.cos(b) * .82, .50) for sg_ in (0,) for b in np.linspace(-1.75, 1.75, 11)], .16, .10, [(math.sin(b), -math.cos(b), 0) for b in np.linspace(-1.75, 1.75, 11)], col='gold' if not plain else tone(c, 1.08))), m(shape_(at(turn([(.20, 0), (.16, .06), (0, .09)], 10, C(GOLD_ if not plain else tone(c, 1.08))), (0, -.84, .62), (90, 0, 0)))), at(glow(shape_(at(turn([(.09, .02), (0, .10)], 6, C(TEAL)), (0, 0, 0), (90, 0, 0))), TEAL, .06) if not plain else ball((0, 0, 0), .05, TEAL, 5, 4), (0, -.90, .62))]
    if beard: b = shape_(loft(np.array([oval_(.10, .10, -.92, -.42, 6), oval_(.15, .13, -1.45 * (.6 + .4 * long), -.50, 6), oval_(.17, .14, -1.55 * (.6 + .4 * long), -.52, 6)]), C(LAP if not plain else tone(c, .9)), (True, True))); L.append(b)
    return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def glyph(i, h=.5, col=GOLD_, y=-.03, a=1.0):
    """picture signs of our own, flat on a wall, h high, middle at x 0, foot z 0: sun, water, boat, bird, shut eye, lotus, moon, jar"""
    f = lambda o, c=col: flat_(np.array(o) * h, c, y, a); i = i % 8; Z = lambda z0, n=4: [f([(-.45 + .9 * k / n, z0), (-.45 + .9 * (k + .5) / n, z0 + .13), (-.45 + .9 * (k + 1) / n, z0), (-.45 + .9 * (k + .5) / n, z0 + .045)]) for k in range(n)]; cir = lambda r, x, z, n=9: [(x + r * math.sin(t), z + r * math.cos(t)) for t in np.arange(n) / n * TAU]
    S = {0: lambda: [f(cir(.27, 0, .5))] + [f([(.34 * math.sin(t - .12), .5 + .34 * math.cos(t - .12)), (.50 * math.sin(t), .5 + .50 * math.cos(t)), (.34 * math.sin(t + .12), .5 + .34 * math.cos(t + .12))]) for t in np.arange(8) * TAU / 8], 1: lambda: Z(.15) + Z(.43) + Z(.71), 2: lambda: [f([(-.46, .42), (0, .30), (.46, .42), (.30, .12), (-.30, .12)]), f([(-.02, .42), (-.02, .98), (.34, .48)])],
         3: lambda: [f([(-.44, .34), (-.10, .62), (.20, .56), (.10, .24), (-.12, .20)]), f([(.10, .56), (.14, .88), (.32, .86), (.28, .56)]), f([(.30, .82), (.48, .74), (.30, .72)]), f([(-.04, .22), (-.02, .0), (.04, .0), (.02, .22)])], 4: lambda: [f([(-.46, .56), (-.2, .40), (.1, .36), (.46, .52), (.1, .28), (-.2, .31)][:3] + [(.46, .56), (.1, .27), (-.2, .30)])] + [f([(x - .035, .30), (x + .035, .30), (x * 1.2, .08)]) for x in (-.28, -.09, .11, .3)],
         5: lambda: [f([(0, .25), (-.13, .62), (0, .98), (.13, .62)]), f([(-.03, .25), (-.32, .50), (-.40, .84), (-.10, .55)]), f([(.03, .25), (.32, .50), (.40, .84), (.10, .55)]), f([(-.03, 0), (-.03, .27), (.03, .27), (.03, 0)])], 6: lambda: [f([(.30 * math.sin(t) + .05, .5 + .42 * math.cos(t)), (.30 * math.sin(t + .55) + .05, .5 + .42 * math.cos(t + .55)), (.13 * math.sin(t + .55) + .13, .5 + .34 * math.cos(t + .55)), (.13 * math.sin(t) + .13, .5 + .34 * math.cos(t))]) for t in np.linspace(math.pi, TAU - .55, 6)],
         7: lambda: [f([(-.15, 0), (-.30, .40), (-.16, .68), (.16, .68), (.30, .40), (.15, 0)]), f([(-.20, .74), (-.20, .84), (.20, .84), (.20, .74)])]}[i]; return fuse(S())
def column_of(n, h, seed=0, col=GOLD_, gap=1.25, a=1.0): g = rng(seed); return fuse([at(glyph(g.randint(8), h, col, a=a), (0, 0, i * h * gap)) for i in range(n)])
def panel(w, h, col=BLACK, rim=GOLD_, d=.08): return fuse([block((w, d, h), (0, -d / 2 + .02, 0), col)] + [gilt(block((w + .10, d + .06, .08), (0, -d / 2 + .02, z), rim)) for z in (-.04, h - .04)] + [gilt(block((.08, d + .06, h), (sg * w / 2, -d / 2 + .02, 0), rim)) for sg in (1, -1)])
def battered(w, d, h, z=0.0, t=.8, col='wall', courses=0, seed=0): return lit(crisp(at(box((w, d, h), .12, C(first(col)), (1, 1, 2), top=t), (0, 0, z + h / 2)), 40))
def cornice(w, d, z, h=.8, col=GOLD_):
    """a hollow cornice that swings out, striped"""
    o = lambda k, zz: [(-w / 2 - k, -d / 2 - k, zz), (w / 2 + k, -d / 2 - k, zz), (w / 2 + k, d / 2 + k, zz), (-w / 2 - k, d / 2 + k, zz)]; s = crisp(loft(np.array([o(0, z), o(.05, z + h * .45), o(.24, z + h * .80), o(.42, z + h)]), C(col), (False, True)), 30); s = outside(s); L = [gilt(s), gilt(block((w + .16, d + .16, .16), (0, 0, z - .10), col))]; n = int(w / .62)
    for sy in (1, -1): L += [bar(((i + .5) / n * w - w / 2, sy * (d / 2 + .05), z + .08), ((i + .5) / n * w - w / 2, sy * (d / 2 + .27), z + h * .84), .20, .04, (LAP, TEAL)[i % 2], (0, sy, 0)) for i in range(n)]
    return fuse(L)
def sleeper(h, skin=GOLD_, wrap='#f0d6a2', staff=False, seed=0, plain=False, lean=0.0):
    """a king standing asleep, wrapped like a mummy, arms crossed; h high, his feet at the nought"""
    k = h / 6.0; c = C(wrap); m = (lambda s: s) if plain else gilt; B = [shape_(loft(np.array([oval_(.62, .72, 0, -.16, 12, .8), oval_(.55, .52, .5, -.02, 12, .8), oval_(.62, .50, 1.6, 0, 12, .8), oval_(.80, .56, 2.6, 0, 12, .8), oval_(1.02, .58, 3.5, 0, 12, .8), oval_(1.06, .52, 3.9, 0, 12, .8), oval_(.50, .36, 4.25, 0, 12, .8)]), c, (True, True)))]
    for i, z in enumerate((.55, 1.05, 1.55, 2.05)): r = np.interp(z, [0, .5, 1.6, 2.6], [.62, .56, .63, .81]); ry = np.interp(z, [0, .5, 1.6, 2.6], [.72, .53, .51, .57]); B.append(m(shape_(loft(np.array([oval_(r + .03, ry + .03, z, -.02, 12, .8), oval_(r + .05, ry + .05, z + .08, -.02, 12, .8), oval_(r + .04, ry + .03, z + .16, -.02, 12, .8)]), C(GOLD_ if not plain else tone(c, .85)), (False, False)))))
    for i, (r, z, q) in enumerate(((1.03, 3.58, LAP), (.92, 3.80, GOLD_), (.76, 3.98, TEAL))): B.append(shape_(loft(np.array([oval_(r + .06, .60 - .04 * i, z - .10, -.02, 14, .85), oval_(r + .02, .60 - .05 * i, z + .12, -.02, 14, .85)]), C(q if not plain else tone(c, 1.06)), (True, True))))
    for sg in (1, -1): B += [shape_(pipe([(sg * 1.00, -.05, 3.70), (sg * 1.04, -.36, 2.95), (sg * .20, -.72, 2.98), (-sg * .42, -.70, 3.36)], [.27, .25, .20, .15], 7, 7, c)), m(ball((-sg * .46, -.72, 3.40), (.17, .15, .18), GOLD_ if not plain else c, 7, 5))]
    if staff: B += [gilt(pipe([(.9, -.95, .0), (.9, -.95, 4.9)], [.055, .055], 6, 2, 'gold')), gilt(sweep([(.9, -.95, 4.9), (.9, -1.2, 5.3), (.9, -1.55, 5.2), (.9, -1.5, 4.85)], .12, .10, (1, 0, 0), col='gold')), glow(ball((.9, -.95, 5.0), .16, TEAL, 7, 5), TEAL, .05)]
    B.append(at(king(.86, skin, LAP, GOLD_, long=1.0, plain=plain), (0, -.10, 5.02), (6 + lean, 0, 0))); return at(fuse(B), (0, 0, 0), (0, 0, 0), k)
def flush_stones(w, d, h, seed, n=4): g = rng(seed); return []
# ---------------------------------------------------------------- outside
def pyramid():
    """nine steps, the lowest six of sand, the three upper ones black and edged with gold, a point of gold that shines; a stair to a door under a sleeping king's face as large as a house"""
    look(**TOMB); L = []; g = rng(3); n = 9
    for k in range(n):
        w = 34 * (1 - k / n) + .8; b = k >= 6; c = (BLACK if b else pick(g, (SAND, '#e4ab64', '#efbd7c'), .02)); z = k * 2.45; q = lit(crisp(at(box((w, w, 2.45 + (2 if k == 0 else 0)), .10, C(c), (1, 1, 1), top=.965 if k == 0 else 1 - 1.1 / w), (0, 0, z + (2.45 + (2 if k == 0 else 0)) / 2 - (2 if k == 0 else 0))), 40), .92); L.append(q)
        t = w * (.965 if k == 0 else 1 - 1.1 / w); L.append(gilt(crisp(box((t + .14, t + .14, .26), .05, at_=(0, 0, z + 2.36)), 40)) if b else crisp(box((t + .30, t + .30, .34), .08, C(tone(C(c), 1.06)), at_=(0, 0, z + 2.30)), 40))
        if k in (1, 3, 5):
            for q_ in range(4):
                m = int(t / 1.5); L += [at(at(glyph(int(g.randint(8)), 1.0, '#c07a3e', y=0), ((i - (m - 1) / 2) * 1.5, -w / 2 * (1 - .3 / w) + .14, z + .65)), (0, 0, 0), (0, 0, q_ * 90)) for i in range(m) if not (q_ == 0 and abs((i - (m - 1) / 2) * 1.5) < 3.4)]
        elif b:
            for q_ in range(4): m = int(t / 1.3); L += [at(at(glyph(int(g.randint(8)), 1.05, TEAL, y=0, a=.08), ((i - (m - 1) / 2) * 1.3, -w / 2 * (1 - .45 / w) + .14, z + .6)), (0, 0, 0), (0, 0, q_ * 90)) for i in range(m)]
        else:
            for q_ in range(4):
                for i in range(5): x = g.uniform(-.44, .44) * w; L.append(at(block((g.uniform(1.2, 2.2), .3, g.uniform(.8, 1.1)), (x, -w / 2 + .14, z + g.choice([.1, 1.1])), pick(g, ST['stone'], .04), (.97, .95), wob=.03, seed=i), (0, 0, 0), (0, 0, q_ * 90))) if not (q_ == 0 and abs(x) < 4.2) else None
    p = turn([(1.75, 21.95), (.02, 24.35)], 4, C(GOLD_)); p = gilt(crisp(at(p, (0, 0, 0), (0, 0, 45)), 30)); p.a[:] = .45; L += [p, at(at(sign(4, .1), (0, 0, 0)), (0, 0, 0))][:1]
    F = -17.2; L += [battered(6.6, 3.4, 6.4, -.2, .90, SAND2), at(cornice(5.95, 3.0, 6.1, .75), (0, 0, 0))]; L[-2].p[:, 1] += F + 1.4; L[-1].p[:, 1] += F + 1.4; y = F - .28
    L += [at(panel(3.4, 4.7, BLACK), (0, y + .10, 0)), at(fuse([block((1.12, .14, 3.75), (sg * .58, 0, .0), '#26604f' if 0 else LAP) for sg in (1, -1)] + [gilt(block((2.3, .17, .10), (0, -.01, z), 'gold')) for z in (.5, 1.9, 3.3)] + [at(glyph(4, .9, GOLD_), (sg * .58, -.06, 2.15)) for sg in (1, -1)] + [at(glyph(5, .9, GOLD_), (sg * .58, -.06, .75)) for sg in (1, -1)]), (0, y - .02, .1)), at(glyph(0, 1.0, TEAL, a=.06), (0, y - .07, 3.78)), at(steps(4.4, 2, seed=2), (0, y - .02, 0))]
    L += [at(king(2.7, SAND, '#d9964f', '#f3c98c', plain=True, long=1.02), (0, F + 1.2, 10.5), (4, 0, 0)), battered(8.2, 2.2, 2.2, 6.9, .8, SAND2)]; L[-1].p[:, 1] += F + 2.0
    for sg in (1, -1): L += [battered(1.5, 1.5, 3.0, -.4, .8, BLACK), gilt(shape_(turn([(.5, 2.6), (.85, 3.0), (.85, 3.2), (0, 3.1)], 10))), coals(.66, 3.12, 3, 7, .25), at(flame(.6, .5, 3), (0, 0, 3.25))]; [setattr(q, 'p', q.p + [sg * 4.4, F - .3, 0]) for q in L[-4:]]
    return L, None
def temple_gate():
    """two leaning pylons with sleeping kings before them; over the way a sun with wings, its disc shines"""
    look(**TOMB); L = []; g = rng(5)
    for sg in (1, -1):
        P = [battered(6.5, 5.4, 14.0, -1.5, .78), block((6.8, 5.7, 2.0), (0, 0, -1.5), BLACK, (.97, .97)), at(cornice(5.1, 4.25, 12.3, .85), (0, 0, 0))]; f = lambda z: -2.7 + (z + 1.5) / 14 * .594
        for q in (0, 180):
            P += [at(at(panel(3.7 - .22 * i, 2.5, BLACK), (0, f(z) - .02, z), (-2.4, 0, 0)), (0, 0, 0), (0, 0, q)) for i, z in enumerate((1.7, 5.0, 8.3))]
            for i, z in enumerate((1.7, 5.0, 8.3)): P += [at(at(glyph(int(g.randint(8)), 1.0, (GOLD_, TEAL)[(j + i) % 2], a=(1.0, .10)[(j + i) % 2]), ((j - 1) * 1.05, f(z + .7) - .10, z + (.22 if j != 1 else .22))), (0, 0, 0), (0, 0, q)) for j in range(3)] + [at(at(glyph(1, .8, LAP), ((j - 1) * 1.05, f(z + 1.7) - .10, z + 1.50)), (0, 0, 0), (0, 0, q)) for j in range(3)]
        L.append(at(fuse(P), (sg * 5.8, 0, 0)))
        L += [at(block((2.2, 2.2, 1.5), (0, 0, -1.0), BLACK, (.94, .94)), (sg * 4.4, -4.2, 0)), at(sleeper(5.3, GOLD_, SAND, seed=sg, lean=4), (sg * 4.4, -4.2, .5))]
    L += [block((6.6, 3.7, 2.1), (0, 0, 7.4), SAND2), block((6.4, 3.9, .34), (0, 0, 7.3), BLACK), at(cornice(6.0, 3.5, 9.5, .8), (0, 0, 0))]
    for q in (0, 180):
        su = [glow(shape_(at(turn([(.95, 0), (.80, .16), (0, .26)], 16, C('#ffb23a')), (0, 0, 0), (90, 0, 0))), '#ffa82e', .10), gilt(at(hoop(1.0, .14, .16, 16, 'gold', 1), (0, 0, 0), (90, 0, 0)))]
        for sg in (1, -1):
            for r in range(3): su += [gilt(crisp(slab([(sg * (.9 + .0 * i), .30 - .22 * r), (sg * (1.35 + i * .42), .62 - .30 * r + .06 * i), (sg * (1.62 + i * .42), .30 - .34 * r + .05 * i), (sg * 1.1, .02 - .24 * r)][::sg], .06, .01, C((GOLD_, TEAL, LAP)[r])), 40)) if r == 0 else crisp(slab([(sg * .9, .30 - .22 * r), (sg * (1.35 + i * .42), .62 - .30 * r + .06 * i), (sg * (1.62 + i * .42), .30 - .34 * r + .05 * i), (sg * 1.1, .02 - .24 * r)][::sg], .05, .01, C((GOLD_, TEAL, LAP)[r])), 40) for i in range(3 - r // 2)]
        L.append(at(at(fuse(su), (0, -1.95, 8.55)), (0, 0, 0), (0, 0, q)))
    L += [block((5.4, 5.2, .32), (0, 0, -.3), 'stone')]; return L, None
def sphinx():
    """a cat with a king's headcloth, asleep with its chin on its paws, its tail round its side. A bird has made its nest between its ears"""
    look(**TOMB); L = [block((6.0, 14.0, 2.5), (0, 0, -1.5), SAND2, (.96, .98)), block((5.7, 13.7, .24), (0, 0, .92), 'trim')]; c, l = C('#f2c27c'), C('#fbd9a0'); g = rng(3); z = 1.15
    B = lambda p, r, col=c, n=12, m=9: shape_(ball(p, r, col, n, m)); L += [B((0, 2.8, z + 1.75), (2.05, 3.0, 2.05)), B((0, -.2, z + 1.55), (1.75, 3.0, 1.75)), B((0, -2.3, z + 1.45), (1.6, 1.5, 1.5))]
    for sg in (1, -1): L += [B((sg * 1.55, 3.7, z + 1.15), (.95, 1.75, 1.35)), B((sg * 1.85, 2.0, z + .38), (.55, 1.35, .42)), shape_(pipe([(sg * 1.3, -2.2, z + .7), (sg * 1.35, -4.0, z + .42), (sg * .95, -5.6, z + .42)], [.62, .50, .52], 8, 6, c)), B((sg * .92, -6.0, z + .44), (.62, .62, .46), l)] + [bar((sg * .92 + dx, -6.50, z + .16), (sg * .92 + dx, -6.52, z + .52), .06, .05, '#b0743c') for dx in (-.2, .2)]
    L += [shape_(pipe([(1.6, 5.4, z + .6), (2.45, 4.6, z + .35), (2.6, 2.4, z + .30), (2.45, .4, z + .34), (1.9, -.9, z + .42)], [.36, .34, .32, .32, .26], 7, 12, c)), B((1.85, -1.05, z + .44), (.42, .5, .40), LAP)]
    k = king(1.62, '#f2c27c', LAP, GOLD_, long=.80, beard=False); L.append(at(k, (0, -4.35, z + 2.05), (10, 0, 0)))
    for sg in (1, -1): L += [crisp(at(turn([(.52, 0), (.30, .55), (.0, 1.15)], 5, c, sq=(1, .5)), (sg * .95, -4.0, z + 3.55), (0, sg * 14, 0)), 40), crisp(at(turn([(.28, 0), (.0, .72)], 4, C('#ff9f8a'), sq=(1, .3)), (sg * .97, -4.24, z + 3.66), (0, sg * 14, 0)), 40)] + [bar((sg * .55, -5.72, z + 1.55 - .10 * j), (sg * 1.75, -5.95, z + 1.75 - .28 * j), .035, .035, '#fff2d8') for j in range(3)]
    L += [ball((0, -5.92, z + 1.80), (.26, .16, .16), '#ff9f8a', 7, 5), crisp(turn([(.34, 0), (.56, .22), (.50, .28), (.22, .12), (0, .10)], 9, C('#a07048')), 40), ball((0, 0, .26), (.20, .28, .20), '#4fc0e8', 8, 5), ball((0, -.24, .46), .13, '#4fc0e8', 7, 5), crisp(at(turn([(.05, 0), (0, .14)], 4, C('#ffb03a')), (0, -.36, .46), (90, 0, 0)), 40)]; [setattr(q, 'p', q.p + [0, -3.95, z + 3.60]) for q in L[-4:]]
    for sg in (1, -1): L += [at(at(column_of(1, .8, i + 3, '#b0743c'), (y, -3.0 + .02, -.05)), (0, 0, 0), (0, 0, sg * 90)) for i, y in enumerate(np.linspace(-5.4, 5.4, 9))]
    L += [at(panel(2.6, 1.15, BLACK), (0, -6.95, -.35)), at(glyph(4, .8, TEAL, a=.08), (-.7, -7.04, -.25)), at(glyph(6, .8, GOLD_), (.1, -7.04, -.2)), at(glyph(4, .8, TEAL, a=.08), (.8, -7.04, -.25))]; return L, None
def obelisk():
    look(**TOMB); L = [block((2.6, 2.6, 1.7), (0, 0, -1.0), BLACK, (.94, .94)), gilt(block((2.2, 2.2, .18), (0, 0, .68), 'gold')), lit(block((1.55, 1.55, 9.0), (0, 0, .8), SAND, (.70, .70))), at(crisp(at(turn([(.80, 9.8), (0, 11.3)], 4, C(GOLD_)), (0, 0, 0), (0, 0, 45)), 30), (0, 0, 0))]; L[-1] = gilt(L[-1]); L[-1].a[:] = .4; g = rng(3)
    for q in range(4): L += [at(at(glyph(int(g.randint(8)), .82, (TEAL, '#b0702e')[i % 2], y=0, a=(.08, 1)[i % 2]), (0, -.80 + (1.35 + i * 1.02 - .4) / 9 * .235, 1.35 + i * 1.02)), (0, 0, 0), (0, 0, q * 90)) for i in range(8)]
    return L, None
def guard_statue(): look(**TOMB); return [block((2.2, 2.2, 1.35), (0, 0, -1.0), BLACK, (.94, .94)), gilt(block((2.12, 2.12, .10), (0, 0, .30), 'gold')), at(sleeper(5.6, GOLD_, SAND, True, 1), (0, .1, .38))] + [at(at(glyph(i + 3, .3, GOLD_, y=0), (0, -1.10, -.05)), (0, 0, 0), (0, 0, i * 90)) for i in range(4)], None
# ---------------------------------------------------------------- within
def hall_column():
    """black stone, bands of gold, a capital like an opening lotus, turquoise light in its signs"""
    look(**TOMB); L = [shape_(turn([(1.45, -1.0), (1.45, .30), (1.25, .55)], 12, C(BLACK2))), gilt(shape_(turn([(1.12, .5), (1.2, .62), (1.12, .74)], 12))), shape_(turn([(1.0, .7), (.98, 3.0), (.88, 7.6)], 12, C(BLACK)))]
    for z, c, h in ((1.4, LAP, .34), (1.76, GOLD_, .12), (6.1, TEAL, .22), (6.4, GOLD_, .12), (7.15, LAP, .3), (7.5, GOLD_, .14)): r = np.interp(z, [.7, 3, 7.6], [1.0, .98, .88]); s = shape_(turn([(r + .01, z), (r + .05, z + h * .2), (r + .05, z + h * .8), (r + .01, z + h)], 12, C(c))); L.append(gilt(s) if c == GOLD_ else s)
    for j in range(6):
        a = j * 60; L += [at(at(glyph((j * 3 + i) % 8, .80, TEAL if i % 2 else GOLD_, y=0, a=.08 if i % 2 else 1), (0, -1.02 + i * .012, 2.2 + i * .95)), (0, 0, 0), (0, 0, a)) for i in range(4)]
    for i in range(8): b = i / 8 * 360; q = shape_(pipe([(0, -.55, 7.5), (0, -.98, 8.3), (0, -1.50, 9.25)], [.22, .36, .10], 5, 5, (LAP, TEAL)[i % 2], flat=.35, up=(0, -1, .6))); L += [at(q, (0, 0, 0), (0, 0, b)), at(gilt(shape_(pipe([(0, -.55, 7.6), (0, -1.02, 8.5), (0, -1.42, 9.35)], [.10, .20, .05], 4, 4, 'gold', flat=.4, up=(0, -1, .6)))), (0, 0, 0), (0, 0, b + 22.5))]
    L += [shape_(turn([(.84, 7.6), (.95, 8.4), (1.2, 9.2), (0, 9.21)], 12, C(BLACK2))), gilt(shape_(turn([(1.3, 9.2), (1.42, 9.3), (1.42, 9.48), (0, 9.49)], 12))), block((2.2, 2.2, .55), (0, 0, 9.46), BLACK)]; return L, None
def hall_wall():
    """eight metres, flush: black stone, a gold foot and cornice, two kings asleep in their niches, signs that shine between"""
    look(**TOMB); L = [block((8.04, 1.6, 10.4), (0, 0, -1.5), BLACK), block((8.04, 1.78, .9), (0, 0, -.4), BLACK2), gilt(block((8.04, 1.86, .16), (0, 0, .50), 'gold')), gilt(block((8.04, 1.9, .50), (0, 0, 8.45), 'gold')), block((8.04, 1.72, .22), (0, 0, 8.12), LAP), gilt(block((8.04, 1.72, .08), (0, 0, 8.02), 'gold'))]; g = rng(7)
    for q in (0, 180):
        W = [at(panel(1.9, 6.4, '#1f6f78'), (sg * 2.0, -.80, .95)) for sg in (1, -1)] + [at(sleeper(5.2, GOLD_, '#4c4274', seed=1), (sg * 2.0, -.62, 1.0)) for sg in (1, -1)]
        for x in (0, -3.55, 3.55): W += [at(glyph(int(g.randint(8)), .72, (GOLD_, TEAL)[i % 2], y=0, a=(1, .08)[i % 2]), (x, -.84, 1.15 + i * .92)) for i in range(7)]
        W += [bar((x, -.83, .9), (x, -.83, 7.7), .06, .05, 'gold') for x in (-.62, .62, -3.05, 3.05)]; L.append(at(fuse(W if q == 0 else [w for i, w in enumerate(W) if i not in (2, 3)]), (0, 0, 0), (0, 0, q)))
    return L, None
def throne():
    """gold on black: a seat between two cats of stone, behind it a sun disc that shines"""
    look(**TOMB); L = [block((6.0, 5.0, 1.1), (0, 0, -.5), BLACK, (.97, .97)), gilt(block((5.86, 4.86, .10), (0, 0, .58), 'gold')), block((4.5, 3.6, .56), (0, .35, .62), BLACK2, (.97, .97)), gilt(block((4.4, 3.5, .08), (0, .35, 1.16), 'gold')), block((2.3, 1.8, 1.0), (0, .6, 1.2), BLACK), gilt(block((2.4, 1.9, .16), (0, .6, 2.14), 'gold')), at(cushion(.9, EMBER, (0, 0, 0), .34), (0, .55, 2.28))]
    ba = crisp(slab([(-1.3, 0), (1.3, 0), (1.15, 3.2), (.6, 3.9), (-.6, 3.9), (-1.15, 3.2)], .4, .06, C(BLACK)), 40); L += [at(ba, (0, 1.5, 1.2)), at(gilt(frame([(-1.12, .9), (-1.0, 3.1), (-.55, 3.7), (.55, 3.7), (1.0, 3.1), (1.12, .9)], .16, .12, 'gold')), (0, 1.32, 1.2)), at(column_of(3, .52, 4, TEAL, a=.06), (0, 1.27, 2.55))]
    L += [at(glow(shape_(at(turn([(1.05, 0), (.95, .14), (0, .22)], 18, C('#ffb23a')), (0, 0, 0), (90, 0, 0))), '#ffa82e', .08), (0, 1.35, 5.35)), at(gilt(at(hoop(1.16, .20, .24, 18, 'gold', 1), (0, 0, 0), (90, 0, 0))), (0, 1.45, 5.35))] + [at(gilt(crisp(slab([(-.09, 1.24), (.09, 1.24), (0, 1.60 if i % 2 else 1.46)], .10, .02, C('gold')), 40)), (0, 1.45, 5.35), (0, i * 30 - 90, 0)) for i in range(7)]
    for sg in (1, -1):
        s = [shape_(ball((0, .1, .45), (.36, .62, .45), BLACK2, 9, 6)), shape_(pipe([(0, -.35, .55), (0, -.42, 1.05)], [.30, .22], 8, 3, BLACK2)), shape_(ball((0, -.50, 1.28), (.28, .28, .25), BLACK2, 9, 6)), shape_(ball((0, -.74, 1.20), (.13, .10, .09), BLACK2, 7, 5)), gilt(at(hoop(.27, .06, .10, 10, 'gold', 1), (0, -.40, .98)))] + [crisp(at(turn([(.10, 0), (0, .24)], 4, C(GOLD_)), (dx, -.46, 1.46)), 40) for dx in (-.15, .15)] + [glow(ball((dx, -.755, 1.32), (.045, .02, .02), TEAL, 6, 4), TEAL, .05) for dx in (-.10, .10)] + [shape_(pipe([(dx, -.45, .5), (dx, -.62, .1)], [.11, .13], 6, 2, BLACK2)) for dx in (-.16, .16)]; L.append(at(fuse(s), (sg * 1.75, -.35, 1.2), (0, 0, 0), 1.15)); L.append(gilt(block((.42, 1.7, .22), (sg * 1.35, .7, 2.9), 'gold'))); L.append(block((.34, .34, 1.2), (sg * 1.35, .1, 1.8), LAP))
    return L, None
def brazier(): look(**TOMB); return [shape_(turn([(.80, -.4), (.80, .14), (.52, .26), (.26, .40), (.20, .80), (.34, 1.05), (.80, 1.24), (.90, 1.44), (.78, 1.44), (0, 1.30)], 10, C(BLACK))), gilt(shape_(turn([(.86, 1.34), (.95, 1.40), (.95, 1.50), (.84, 1.52)], 10))), gilt(shape_(turn([(.23, .56), (.30, .62), (.23, .68)], 10))), coals(.76, 1.32, 3, 10, .25), at(flame(.42, .5, 4), (0, 0, 1.42))] + [at(glow(ball((0, -.805, -.02), (.07, .03, .07), TEAL, 6, 5), TEAL, .06), (0, 0, 0), (0, 0, i * 36 + 18)) for i in range(10)], None
def jar(head, c1):
    look(**TOMB); L = [shape_(turn([(.26, 0), (.36, .12), (.46, .50), (.42, .74), (.28, .86), (0, .87)], 12, C(BLACK))), gilt(shape_(turn([(.45, .40), (.49, .46), (.48, .56), (.44, .62)], 12))), gilt(shape_(turn([(.27, .82), (.33, .87), (.27, .92)], 12))), at(glyph(4, .20, TEAL, y=0, a=.06), (0, -.395, .14), (12, 0, 0))]; return L + [at(head, (0, 0, .92))], None
def jar_a():
    c = C(GOLD_); h = [gilt(shape_(ball((0, 0, .15), (.23, .21, .19), c, 10, 7))), gilt(shape_(ball((0, -.19, .11), (.10, .08, .07), c, 7, 5)))] + [gilt(crisp(at(turn([(.09, 0), (0, .19)], 4, c), (sg * .13, .0, .26), (0, sg * 12, 0)), 40)) for sg in (1, -1)] + [sweep(np.array(arc((sg * .10, -.21, .18), .10, -.02, 4)), .018, .018, (0, 0, 1), col='#2a2140') for sg in (1, -1)] + [ball((0, -.265, .13), (.025, .02, .018), '#2a2140', 5, 3)]; return jar(fuse(h), LAP)
def jar_b():
    c = C(TEAL); h = [shape_(ball((0, 0, .15), (.21, .21, .20), c, 10, 7)), gilt(shape_(pipe([(0, -.16, .18), (0, -.30, .15), (0, -.33, .05)], [.075, .05, .012], 6, 4, 'gold')))] + [ball((sg * .13, -.14, .20), (.07, .06, .06), '#fff0d0', 7, 5) for sg in (1, -1)] + [sweep(np.array(arc((sg * .13, -.205, .20), .10, -.02, 4)), .018, .018, (0, 0, 1), col='#2a2140') for sg in (1, -1)] + [crisp(at(leaf(.22, .09, LAP, .1, .2, 3), (0, .05, .33), (-60 + q, 0, 180)), 40) for q in (0, 25, -25)]; return jar(fuse(h), GOLD_)
def gold_heap_a():
    """coins, a crown, a cup, gems: what the dead could not take along"""
    look(**TOMB); g = rng(4); s = turn([(1.42, 0), (1.15, .22), (.75, .52), (.35, .74), (0, .82)], 16, C('#c9781c')); s.p[:, :2] *= (1 + .10 * np.sin(3 * np.arctan2(s.p[:, 1], s.p[:, 0]) + 1))[:, None]; s.p = s.p + g.uniform(-.05, .05, s.p.shape) * (s.p[:, 2:3] > .02); L = [crisp(s, 25)]
    for i in range(96): q = 1.38 * math.sqrt(g.rand()); a = g.uniform(0, TAU); z = np.interp(q, [0, .35, .75, 1.15, 1.42], [.82, .74, .52, .22, .02]); n = R(g.uniform(-28, 28) + 0, g.uniform(-28, 28), g.uniform(0, 90)); c = crisp(turn([(.125, 0), (.125, .03), (0, .032)], 7, C(('#ffb01e', '#f59a1a', '#ffc84a')[i % 3])), 40); c = gilt(c) if i % 4 == 0 else c; L.append(at(c, (q * math.cos(a), q * math.sin(a), z + .02), n))
    L += [at(gilt(fuse([hoop(.23, .03, .12, 10, 'gold', 1)] + [crisp(at(turn([(.05, 0), (0, .16)], 4), (.23 * math.cos(b), .23 * math.sin(b), .05)), 40) for b in np.arange(6) * TAU / 6])), (.12, -.15, .92), (16, -12, 0)), at(gilt(shape_(turn([(.13, 0), (.04, .05), (.035, .2), (.13, .27), (.15, .42), (.12, .42), (0, .3)], 9))), (-.62, -.62, .42), (40, 30, 0))]
    L += [at(facets(needle(.30, .11, 6, .35, .4, seed=i), glass([(0, c), (1, sunny(C(c), 1))], .3, var=.12), 0, .3, .05, sub=0, inner=False), (x, y, z), (g.uniform(30, 80), 0, g.uniform(0, 360))) for i, (x, y, z, c) in enumerate(((.55, -.6, .42, '#e8304a'), (-.2, -.95, .30, TEAL), (.9, .1, .36, '#7a4af0'), (-.85, .3, .42, '#e8304a'), (.1, .7, .55, '#2f7fff'), (-.4, .0, .78, TEAL)))]; return L, None
ALL = 'pyramid temple_gate hall_column hall_wall throne sphinx brazier jar_a jar_b gold_heap_a obelisk guard_statue'.split()
def make(n): s, c = globals()[n](); done('town/tombs/' + n, s, c)
if __name__ == '__main__': [make(n) for n in ALL]
