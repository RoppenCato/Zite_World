"""Aurenhal's houses: six and a narrow one and one with a passage, each another outline and another plaster, all under turquoise roofs.  bl.py aur_houses.py out [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
T = 'town/aurenhal/'
CREAM, ROSE, SKY, HONEY, LILAC, PEACH, MINT = '#ffe7b2', '#ffbcc4', '#b4e0ff', '#ffda7e', '#e2ccff', '#ffcfa6', '#c0f4da'
def wall_with(w, d, h, z, col, c=(0, 0), **k): s = body(w, d, h, z, col, c=c, **k); ramp_(s, z, z + h, col); return s
def ramp_(s, z0, z1, col): dye(s, tone(C(col), .93, 1.18, -8), ss(.5, 0, (s.p[:, 2] - z0) / (z1 - z0)) * .8); dye(s, sunny(C(col), .5), ss(.55, 1, (s.p[:, 2] - z0) / (z1 - z0)) * .6); return s
def house_a():
    """the baker's: a broad gable to the street, its upper floor standing out, a bay window like a barrel, a round turret at the corner"""
    look(**CROWN); w, d = 8.2, 7.2; L = [footing(w, d, .7, seed=1), wall_with(w, d, 3.4, .5, CREAM), wall_with(w + .7, d + .5, 3.0, 3.9, CREAM), band(w + .7, d + .5, 3.95, .34, .12), quoins(w, d, 3.2, .7, seed=1, corners='bcd'), quoins(w + .7, d + .5, 2.7, 4.15, seed=2, corners='bcd')]; F = -(d + .5) / 2
    r, z = gable(w + .7, d + .5, 4.9, .6, .7, .35, 1.3, seed=3); L += [at(r, (0, 0, 6.9)), at(gablewall(w + .7, z, .3, CREAM), (0, F, 6.88)), at(gablewall(w + .7, z, .3, CREAM), (0, -F, 6.88), (0, 0, 180))]
    for i in range(6): x = -3.2 + i * 1.28; L.append(at(sweep([(0, 0, 0), (0, -.32, .32), (0, -.36, .55)], .2, .2, (1, 0, 0)), (x + .3, -d / 2 + .06, 3.32)))
    L += [at(door(1.35, 2.4, '#d8456a', step=2, seed=1), (1.15, -d / 2, .1)), at(win(1.7, 1.8, 'warm', 'flat', bars=(3, 1), flowers=27, seed=1, key=True), (-1.7, -d / 2, 1.15)), at(win(1.0, 1.7, shutters='#38a0d8', flowers=16, seed=2), (-1.2, F, 4.65)), at(win(1.0, 1.7, shutters='#38a0d8', flowers=16, seed=3), (1.9, F, 4.65)), at(win(1.3, 1.9, 'rose', stained=('#ff8fc0', '#5fc8ff', '#ffd84a', '#b07aff'), bars=(0, 0), seed=4, sill=True), (0, F, 7.6))]
    a = (-(w + .7) / 2 + .25, F + .25); L += [at(fuse([shaft(1.35, 1.35, 7.2, 3.4, 14, CREAM, 1.0, 0), turn([(.08, 1.6), (.5, 2.1), (1.0, 2.8), (1.42, 3.3), (1.48, 3.5), (1.36, 3.6)], 14, C(first('trim'))), ring(1.35, 6.9, n=14), ring(1.35, 10.5, n=14), at(bell(1.95, 4.6, 'bell', tile=.62, fin=1.3, seed=5), (0, 0, 10.5))] + [round_win(1.38, 4.4 + 3.2 * k, b, .62, 1.5, bars=(1, 1), n=2) for k in (0, 1) for b in (-55, 0, 90)]), (*a, 0))]
    L += [at(chimney(.8, 2.6, 1), (2.4, 1.6, 9.2))]; L += side_wins(w + .7, d + .5, ((4.65, 2, .9, 1.6),), 5) + side_wins(w, d, ((1.3, 2, .9, 1.6),), 6) + back(d + .5, ((-2, 4.65), (2, 4.65), (0, 7.6)), 7) + back(d, ((-2, 1.3), (2, 1.3)), 8); L.append(vine([(w / 2 - .4, -d / 2 - .02, .3), (w / 2 - .7, -d / 2 - .02, 1.7), (w / 2 - .2, -d / 2 - .02, 3.0)], 50, .34, .22, 3))
    s = bun_sign(); L.append(at(s, (3.1, F + .1, 3.7)))
    return warp(warp(L, squat(.86)), lean((.15, 0), .008, 11, 1.0)), None
def side_wins(w, d, rows, seed, sides=(1, -1), glass='warm', **k):
    """windows in the two long sides: rows ((z, how many, w, h) ..)"""
    L = []
    for sg in sides:
        for z, n, ww, hh in rows:
            for i in range(n): y = (i + .5) / n * d - d / 2; L.append(at(win(ww, hh, glass, seed=seed + i, n=2, **k), (sg * w / 2, y, z), (0, 0, 90 * sg)))
    return L
def back(d, P, seed, w=.9, h=1.55, **k): return [at(win(w, h, seed=seed, n=2, **k), (x, d / 2, z), (0, 0, 180)) for x, z in P]
def bun_sign():
    """a gold arm with a painted bun"""
    b = ball((0, -.95, -.62), (.12, .42, .32), '#e8974a', 10, 6); dye(b, '#ffd890', ss(-.6, -.35, b.p[:, 2])); return fuse([metal(sweep([(0, .1, 0), (0, -.5, .10), (0, -1.45, 0)], .07, .07, (1, 0, 0)), 'gold'), metal(bar((0, -.7, .02), (0, -.7, -.36), .04), 'gold'), metal(bar((0, -1.2, .02), (0, -1.2, -.36), .04), 'gold'), b])
def house_b():
    """rose: broad under a long roof, a great middle gable with a balcony full of flowers, two dormers"""
    look(**CROWN); w, d, h = 10.4, 7.2, 6.4; L = [footing(w, d, .7, seed=11), wall_with(w, d, h - .5, .5, ROSE), band(w, d, 3.6, .26, .1), band(w, d, h - .5, .34, .16), quoins(w, d, h - 1.1, .7, seed=12)]; F = -d / 2
    r, z = gable(d, w, 4.1, .6, .5, .3, 1.25, seed=13); R90 = (0, 0, 90); L += [at(r, (0, 0, h), R90), at(at(gablewall(d, z, .3, ROSE), (0, -w / 2, h)), (0, 0, 0), R90), at(at(gablewall(d, z, .3, ROSE), (0, -w / 2, h)), (0, 0, 0), (0, 0, -90))]
    m, zz = gable(3.6, 4.6, 3.0, .45, .55, .3, 1.35, seed=14, back=False, tile=.62); L += [wall_with(3.6, 1.2, 7.1, .5, ROSE, c=(0, F - .1)), body(3.6, 3.4, 1.3, h, ROSE, 1.0, c=(0, F + 1.4)), at(m, (0, F + 1.6, 7.6)), at(gablewall(3.6, zz, .3, ROSE), (0, F - .70, 7.58)), quoins(3.6, 1.2, 6.8, .7, (0, F - .1), seed=15, corners='ab', size=.5)]
    L += [at(door(1.4, 2.5, '#2f8f9a', seed=2), (0, F - .7, .1)), at(balcony(2.9, 1.15, 3, 74), (0, F - .68, 4.1)), at(win(.9, .9, 'blue', bars=(1, 1), sill=False, stained=('#5fc8ff', '#ff8fc0', '#ffd84a', '#8ff0d8'), n=5), (0, F - .70, 8.2))]
    for x in (-3.5, 3.5): L += [at(win(1.5, 1.8, kind='flat', bars=(2, 1), flowers=22, seed=4 + int(x)), (x, F, 1.2)), at(win(.95, 1.6, shutters='#fff2dc', seed=6), (x - .02, F, 4.2)), at(dormer(1.35, 1.2, 2.2, 1.0, col=ROSE, seed=int(x) + 5), (x, F + .35, h + .75))]
    L += [at(chimney(.85, 2.4, 2), (-3.2, 1.2, 8.6)), vine([(-w / 2 + .5, F - .03, .4), (-w / 2 + .3, F - .03, 2.4), (-w / 2 + .9, F - .03, 3.7), (-w / 2 + 2.6, F - .03, 3.9)], 90, .36, .24, 5, share=.45)]; L += side_wins(w, d, ((1.3, 2, .9, 1.6), (4.2, 2, .9, 1.5)), 21) + back(d, ((-3.4, 1.3), (0, 1.3), (3.4, 1.3), (-3.4, 4.2), (0, 4.2), (3.4, 4.2)), 22); L += [at(win(.9, .9, 'warm', n=5, bars=(1, 1)), (sg * w / 2, 0, h + .9), (0, 0, 90 * sg)) for sg in (1, -1)]
    return warp(warp(L, squat(.88)), lean((0, 0), .012, 10)), None
def house_c():
    """pale blue: a stout round tower to live in, under one great bell of a roof, a small wing leaning on it, a stair window that winds up"""
    look(**CROWN); r = 3.7; L = [turn([(r + .22, -1.5), (r + .22, .55), (r + .02, .7)], 20, C(ST['plinth'][0])), lit(ramp_(turn([(r, .5), (r * .97, 2.6), (r * .95, 5.2), (r * .97, 7.7), (r * 1.0, 8.0)], 20, C(SKY)), .5, 8, SKY)), ring(r * .955, 3.75, .3, .16, 20), ring(r * .97, 7.75, .45, .3, 20)]; g = rng(4)
    for i in range(20): L.append(at(block((TAU * (r + .25) / 20 - .05, .3, .62), (0, -r - .16, 0), pick(g, ST['plinth']), (.97, .8), wob=.02, seed=i), (0, 0, 0), (0, 0, i * 18)))
    L += [at(bell(r + 1.0, 5.4, [(0, 1), (.06, .84), (.15, .68), (.34, .54), (.56, .42), (.72, .27), (.80, .13), (.88, .05), (1.0, -.02)], tile=.95, fin=1.9, seed=8, lean=(.35, 0)), (0, 0, 7.9))]
    wx = 2.9; q, z = gable(3.6, 4.2, 2.5, .45, .55, .25, 1.25, seed=9, tile=.65); L += [at(fuse([footing(3.6, 4.2, .7, seed=5), wall_with(3.6, 4.2, 3.5, .5, SKY), quoins(3.6, 4.2, 3.2, .7, seed=6, corners='abc', size=.5), at(q, (0, 0, 4.0)), at(gablewall(3.6, z, .3, SKY), (0, -2.1, 3.98)), at(gablewall(3.6, z, .3, SKY), (0, 2.1, 3.98), (0, 0, 180)), at(win(1.2, 1.7, flowers=19, bars=(2, 1), seed=2), (0, -2.1, 1.3)), at(win(.6, .6, 'rose', bars=(1, 1), n=5, sill=False), (0, -2.1, 4.35))] + side_wins(3.6, 4.2, ((1.3, 1, .9, 1.6),), 3, (1,)) + back(4.2, ((0, 1.3),), 3)), (wx + .75, .1, 0))]
    L += [at(at(door(1.35, 2.4, '#e8862e', seed=3), (0, -r - .02, .1)), (0, 0, 0), (0, 0, -14))]
    for i, (a, zz) in enumerate(((-62, 1.5), (-100, 2.6), (-20, 4.6), (18, 4.6) , (-58, 4.6), (62, 5.0), (150, 4.6), (190, 1.5), (230, 4.6), (110, 4.8))): L.append(round_win(r * .96, zz, a, .85, 1.7, seed=i, flowers=15 if i in (0, 3, 4) else 0, bars=(1, 2), n=2))
    for i in range(4): L.append(at(at(dormer(1.1, 1.0, 1.8, .9, col=SKY, seed=i), (0, -r * .90, 9.0)), (0, 0, 0), (0, 0, i * 90 - 18)))
    L += [vine([(-r * .72, -r * .72, .4), (-r * .74, -r * .70, 2.4), (-r * .62, -r * .80, 3.7)], 46, .34, .22, 7, N=(-.7, -.7, 0), bloom=('#ffffff', '#ffe08a')), at(chimney(.7, 2.0, 3, 1), (4.6, 1.0, 4.6))]
    return warp([at(q, (-.6, 0, 0)) for q in L if q is not None], squat(.88)), None
def house_d():
    """honey: two gables of two heights, an outside stair up to a door over a round arch, wash of flowers down its rail"""
    look(**CROWN); L = []; w1, d1, h1 = 5.0, 7.4, 6.8; w2, d2, h2 = 5.4, 6.2, 4.6; c1, c2 = (-2.4, 0), (2.7, .5)
    for (w, d, h), c, s, gh in (((w1, d1, h1), c1, 31, 4.2), ((w2, d2, h2), c2, 32, 3.4)):
        r, z = gable(w, d, gh, .5, .6, .3, 1.3, seed=s); L += [footing(w, d, .7, c=c, seed=s), wall_with(w, d, h - .5, .5, HONEY, c=c), quoins(w, d, h - .8, .7, c, seed=s, corners='abcd' if s == 31 else 'bc'), at(r, (*c, h)), at(gablewall(w, z, .3, HONEY), (c[0], c[1] - d / 2, h - .02)), at(gablewall(w, z, .3, HONEY), (c[0], c[1] + d / 2, h - .02), (0, 0, 180))]
    F1, F2 = c1[1] - d1 / 2, c2[1] - d2 / 2; L += [at(band(w1, d1, 3.9, .28, .1), (*c1, 0)), at(door(1.35, 2.4, '#3f7ff0', seed=4), (c1[0] - .3, F1, .1)), at(win(1.0, 1.7, shutters='#e85f8f', flowers=17, seed=1), (c1[0], F1, 4.45)), at(win(1.0, 1.5, 'violet', stained=('#b07aff', '#ff8fc0', '#ffd84a', '#5fc8ff'), bars=(0, 0)), (c1[0], F1, 7.4)), at(win(.9, 1.4, bars=(1, 1), seed=3), (c2[0] - .1, F2, 4.95))]
    # the stair and its arch
    n = 13; y0 = F2 - .85; ex = 5.3; L += [lit(block((1.5, 1.6, 2.65), (c2[0] - .9, y0, 0), HONEY)), block((1.7, 1.8, .2), (c2[0] - .9, y0, 2.6), 'trim')]; g = rng(3)
    for i in range(n): L.append(block((.36, 1.5, .22), (c2[0] - .1 + i * .30, y0, 2.6 - (i + 1) * .2), pick(g, ST['stone'], .03, 3)))
    o = np.array([(c2[0] - .2, 2.4), (c2[0] - .2, .0), (c2[0] + .35, 0), (c2[0] + .35, .9), (c2[0] + .75, 1.45), (c2[0] + 1.3, 1.35), (c2[0] + 1.6, .8), (c2[0] + 1.6, 0), (c2[0] + 3.7, 0), (c2[0] + 3.7, .2)]); s = slab(o, 1.3, .02, C(HONEY)); s.p[:, 1] += y0; L.append(lit(crisp(s, 35)))
    L += [balus([(c2[0] - 1.6, y0 - .72, 2.8), (c2[0] - .15, y0 - .72, 2.8)], .9, .4), balus([(c2[0] - .05, y0 - .72, 2.7), (c2[0] + 3.7, y0 - .72, .15)], .9, .42), bush([(c2[0] - 1.4 + i * .5, y0 - .78, 3.55, .3, .24, .24) for i in range(3)] + [(c2[0] + .5 + i * .9, y0 - .8, 3.1 - i * .6, .3, .24, .26) for i in range(3)], 66, .25, 6, share=.6), at(door(1.2, 2.2, '#e85f8f', step=0, seed=5), (c2[0] - .9, F2, 2.8)), at(win(1.0, 1.5, bars=(2, 1), flowers=16, seed=7), (c2[0] + 1.5, F2, 2.9))]
    L += side_wins(w1, d1, ((1.3, 2, .9, 1.6), (4.5, 2, .9, 1.5)), 41, (-1,)); L = L + [at(fuse(side_wins(w2, d2, ((1.3, 2, .9, 1.6),), 42, (1,))), (c2[0], c2[1], 0))]
    L += [at(q_, (c2[0], c2[1], 0)) for q_ in back(d2, ((-1.2, 1.3), (1.2, 1.3), (0, 4.9)), 43)] + [at(q_, (c1[0], 0, 0)) for q_ in back(d1, ((0, 1.3), (0, 4.5), (0, 7.4)), 44)] + [at(chimney(.8, 2.6, 4), (c2[0] + 1.3, 1.6, 6.0))]
    return warp([at(q, (-.6, 0, 0)) for q in L], squat(.94)), None
def house_e():
    """white and lilac: tall and formal, four windows wide, a hollow mansard with round windows in it and an open lantern on top"""
    look(**CROWN); w, d, h = 8.6, 7.4, 7.0; L = [footing(w, d, .8, seed=51), wall_with(w, d, h - .5, .5, LILAC), band(w, d, 3.75, .3, .12), band(w, d, h - .05, .5, .3), quoins(w, d, h - 1.0, .8, seed=52)]; F = -d / 2
    L += [at(bell(6.35, 3.6, [(.42, 1), (.47, .93), (.55, .72), (.64, .46), (.76, .22), (.90, .06), (1.0, -.02)], sides=4, tile=.95, fin=0, seed=7, nmin=8), (0, 0, h + .1), (0, 0, 0), (1.03, .91, 1))]
    L += [band(4.5, 3.9, h + 3.68, .34, .12), at(balus([(-2.3, -1.95, 0), (2.3, -1.95, 0), (2.3, 1.95, 0), (-2.3, 1.95, 0), (-2.3, -1.95, 0)], .8, .5, True), (0, 0, h + 3.8))]
    k = [at(crisp(turn([(.18, 0), (.13, .2), (.12, 1.6), (.19, 1.8)], 6, C(first('trim'))), 40), (math.cos(a) * 1.05, math.sin(a) * 1.05, h + 3.8)) for a in np.arange(6) / 6 * TAU]; L += k + [ring(1.1, h + 5.68, .25, .2, 12), at(bell(1.6, 2.1, 'onion', tile=.5, fin=1.1, seed=4), (0, 0, h + 5.7)), at(facets(needle(1.1, .28, 6, .4, .4, seed=1), glass([(0, '#8a5cff'), (1, '#28e8d0')], 1.1), .03, .15, .05), (0, 0, h + 4.2))]
    for i, x in enumerate((-3.1, -1.1, 1.1, 3.1)): L.append(at(win(.95, 1.75, seed=i, shutters=None, key=True, flowers=16 if i in (0, 3) else 0, bars=(1, 2)), (x, F, 4.4)))
    for x in (-2.6, 2.6): L.append(at(win(1.25, 1.9, seed=int(x) + 5, bars=(2, 2), key=True, shutters='#2fb8b0'), (x, F, 1.35)))
    for x in (-2.1, 2.1): L.append(at(round_dormer(LILAC), (x, F + .55, h + .7)))
    L += [at(door(1.5, 2.6, '#7a48d8', step=3, seed=6, wide=1.4), (0, F - .0, .1)), at(block((2.9, .95, .22), (0, 0, 0), 'trim'), (0, F - .45, 3.45)), at(balus([(-1.35, -.0, 0), (-1.35, -.85, 0), (1.35, -.85, 0), (1.35, 0, 0)], .8, .4, False), (0, F, 3.67)), bush([(x, F - .85, 4.42, .32, .24, .24) for x in (-1.1, -.4, .4, 1.1)], 56, .25, 8)]
    L += [at(bracket(), (sg * 1.25, F, 3.45)) for sg in (1, -1)]; L += side_wins(w, d, ((1.35, 3, .95, 1.75), (4.4, 3, .95, 1.7)), 53) + back(d, ((-2.6, 1.35), (0, 1.35), (2.6, 1.35), (-2.6, 4.4), (0, 4.4), (2.6, 4.4)), 54, .95, 1.7); L += [at(at(round_dormer(LILAC), (0, -w / 2 + .6, h + .7)), (0, 0, 0), (0, 0, 90 * sg)) for sg in (1, -1)] + [at(round_dormer(LILAC), (0, -F - .55, h + .7), (0, 0, 180))]
    return warp(L, squat(.88)), None
def bracket(): return sweep([(0, .05, -1.0), (0, -.25, -.55), (0, -.8, -.08)], .24, .24, (1, 0, 0))
def round_dormer(col, r=.62):
    """a round eye of a window in a roof"""
    a = np.linspace(0, TAU, 11)[:-1]; o = np.stack([np.sin(a) * r, np.cos(a) * r + r + .2], 1); p = np.concatenate([o, o[:1]]); t = [at(hood(r + .16, 1.6, col), (0, 0, r + .2)), pane(o, 'warm', -.02), at(crisp(outside(frame(p, .15, .16)), 30), (0, 0, 0)), block((.05, .06, r * 2), (0, -.05, .2), 'trim'), block((r * 2, .06, .05), (0, -.05, r + .18), 'trim')]; return fuse(t)
def hood(r, l, col): s = turn([(r, 0), (r, l)], 12, C(col)); s = at(s, (0, 0, 0), (-90, 0, 0)); return crisp(s, 50)
def house_f():
    """peach: a shop with an arcade and a striped awning, over it an eight-cornered oriel under a tulip roof"""
    look(**CROWN); w, d, h = 9.2, 7.0, 5.6; F = -d / 2; A, W = arcade(3, 2.1, 2.9, .72, .5, 3.4, 'round', PEACH); L = [footing(w, d - 1.6, .6, c=(0, .8), seed=61), wall_with(w, d - 1.6, h - .5, .5, PEACH, c=(0, .8)), at(A, (0, F, .2)), block((w + .3, 2.2, .24 + 1.5), (0, F + .75, -1.5), 'plinth'), block((w, 1.9, .3), (0, F + .9, 3.4), 'trim'), wall_with(w, d, 2.4, 3.6, PEACH), band(w, d, 3.65, .3, .16), quoins(w, d, 2.0, 3.85, seed=62), band(w, d, 5.55, .3, .14)]
    r, z = gable(d, w, 3.5, .6, .5, .3, 1.3, seed=63); L += [at(r, (0, 0, 6.0), (0, 0, 90))] + [at(at(gablewall(d, z, .3, PEACH), (0, -w / 2, 5.98)), (0, 0, 0), (0, 0, 90 * sg)) for sg in (1, -1)]
    o = lambda k, z_: [(1.75 * k * math.cos(a), 1.75 * k * math.sin(a), z_) for a in (np.arange(8) + .5) / 8 * TAU]; ox, oy = -2.6, F + .1; q = crisp(loft(np.array([o(.30, 3.35), o(.92, 3.75), o(1.0, 4.0), o(1.0, 8.0)]), C(PEACH)), 30); lit(ramp_(q, 3.4, 8, PEACH)); L += [at(q, (ox, oy, 0)), at(crisp(turn([(1.6, 3.6), (1.98, 3.8), (1.98, 4.05), (1.6, 4.2)], 8, C(first('trim'))), 30), (ox, oy, 0), (0, 0, 22.5)), at(crisp(turn([(1.6, 7.7), (2.0, 7.9), (2.05, 8.15), (1.6, 8.2)], 8, C(first('trim'))), 30), (ox, oy, 0), (0, 0, 22.5)), at(bell(2.35, 4.2, 'tulip', tile=.6, fin=1.3, seed=6), (ox, oy, 8.05))]
    for b in (-90, -45, 0, 45, 90): L += [at(at(win(.72, 1.35, bars=(1, 1), n=2, seed=int(b) + 100, flowers=12 if b in (0, -45) else 0), (0, -1.62, 4.55)), (ox, oy, 0), (0, 0, b)), at(at(win(.6, .7, 'blue', bars=(0, 0), stained=('#5fc8ff', '#ff8fc0', '#ffd84a'), sill=False, n=3), (0, -1.62, 6.85)), (ox, oy, 0), (0, 0, b))]
    L += [at(win(1.0, 1.5, shutters='#2fb8b0', flowers=16, seed=2), (.6, F, 4.15)), at(win(1.0, 1.5, shutters='#2fb8b0', flowers=16, seed=3), (3.2, F, 4.15)), at(dormer(1.3, 1.1, 2.0, 1.0, col=PEACH, seed=3), (1.9, F + .4, 6.7)), at(door(1.35, 2.4, '#2f9f8a', step=0, seed=7, lamp=False), (0, F + 1.62, .24)), at(win(1.7, 1.7, kind='flat', bars=(3, 1), seed=5), (-2.9, F + 1.62, 1.0)), at(win(1.7, 1.7, kind='flat', bars=(3, 1), seed=6), (2.9, F + 1.62, 1.0)), at(chimney(.8, 2.4, 5), (2.8, 1.4, 7.6))]
    aw = [at(awning(2.3, 1.2, .55, z=0, seed=1, cols=('#ff7f9f', '#fff4e4')), (2.84, F - .05, 3.05)), at(awning(2.3, 1.2, .55, z=0, seed=2, cols=('#ff7f9f', '#fff4e4')), (-2.84, F - .05, 3.05))]
    g = rng(8)
    for sg in (1, -1):
        L += [block((1.7, .7, .12), (sg * 2.84, F - .55, .78), 'wood'), block((1.5, .5, .78), (sg * 2.84, F - .55, 0), tone(C(ST['wood']), .85))]
        for i in range(9): L.append(ball((sg * 2.84 + (i % 5 - 2) * .30 + g.uniform(-.04, .04), F - .70 + (i // 5) * .26, 1.0), .15, ('#ff5f5f', '#ffb53a', '#c4e84a', '#ff8fc0', '#b07aff')[(i + (sg > 0)) % 5], 6, 4, .05, i))
    L += side_wins(w, d, ((4.3, 2, .9, 1.4),), 71) + back(d, ((-3, 1.2), (0, 1.2), (3, 1.2), (-3, 4.2), (0, 4.2), (3, 4.2)), 72)
    return warp(L, squat(.92, 3.1)), aw
def house_narrow():
    """a thin one of rose and cream that leans out over the lane, each floor a little further"""
    look(**CROWN); L = []; w = 4.6; H = [(2.9, 6.6, 0), (2.9, 7.1, .1), (2.7, 7.5, .2)]; z = .5; cols = (ROSE, CREAM, ROSE); L.append(footing(w, 6.6, .7, seed=81, c=(0, .4)))
    for i, (h, d, _) in enumerate(H):
        c = (0, .4 - (d - 6.6) / 2); F = c[1] - d / 2; L += [wall_with(w + i * .16, d, h, z, cols[i], c=c), band_at(w + i * .16, d, z + .02, c) if i else None]
        if i: L += [at(sweep([(0, .04, -.55), (0, -.10, -.24), (0, -.30, .0)], .2, .2, (1, 0, 0)), (x, F + .34, z)) for x in (-1.8, -.6, .6, 1.8)]
        z += h
    F = .4 - (7.5 - 6.6) / 2 - 7.5 / 2; r, zz = gable(w + .32, 7.5, 4.0, .45, .7, .35, 1.35, seed=82, tile=.66); cy = .4 - .45; L += [at(r, (0, cy, z)), at(gablewall(w + .32, zz, .3, CREAM), (0, F, z - .02)), at(gablewall(w + .32, zz, .3, CREAM), (0, F + 7.5, z - .02), (0, 0, 180)), quoins(w, 6.6, 2.6, .7, (0, .4), seed=83, size=.5)]
    F0, F1 = .4 - 3.3, .4 - .25 - 3.55; L += [at(door(1.25, 2.35, '#2f9f8a', seed=8, lamp=True), (-.7, F0, .1)), at(win(.7, 1.2, bars=(1, 1), n=2), (1.45, F0, 1.4)), at(balcony(2.6, .95, 4, 56, h=2.0), (0, F1, 3.95)), at(win(.85, 1.5, flowers=14, seed=2), (-1.05, F, 6.95)), at(win(.85, 1.5, flowers=14, seed=3), (1.05, F, 6.95)), at(win(.8, 1.2, 'rose', stained=('#ff8fc0', '#ffd84a', '#5fc8ff'), bars=(0, 0)), (0, F, 9.6)), at(chimney(.7, 2.0, 6, 1), (1.2, 1.8, z + 1.6))]
    L += side_wins(w + .1, 6.0, ((1.4, 1, .8, 1.4), (4.2, 2, .8, 1.4)), 85) + [at(q, (0, .4, 0)) for q in back(6.6, ((0, 1.4), (0, 4.2)), 86)] + back(7.4, ((0, 7.0), (0, 9.4)), 87, .8, 1.2)
    return warp(warp([q for q in L if q is not None], squat(.87)), lean((.12, -.35), 0, 12)), None
def band_at(w, d, z, c): return at(band(w, d, 0, .28, .1), (c[0], c[1], z))
def arch_house():
    """a town house with a passage right through (4.4 wide, 5 high), a room with a stained window over it, a small stair tower at its shoulder"""
    look(**CROWN); w, d, h = 9.2, 7.2, 8.6; F = -d / 2; L = []; pw = (w - 4.4) / 2
    for sg in (1, -1): L += [footing(pw, d, .7, c=(sg * (2.2 + pw / 2), 0), seed=91 + sg), wall_with(pw, d, h - .5, .5, CREAM, c=(sg * (2.2 + pw / 2), 0), taper=1.0, cuts=(1, 3, 4)), quoins(pw, d, h - .8, .7, (sg * (2.2 + pw / 2), 0), seed=93 + sg, corners='bc' if sg > 0 else 'ad')]
    v = wallarch(4.9, h, d - .02, 4.4, 5.0, 'round', CREAM, n=9); L.append(at(v, (0, F + .01, 0))); 
    for y, r_ in ((F, 0), (-F, 180)): L += [at(frame(archline(4.4, 5.0, 9), .42, .2, 'trim', 11), (0, y, 0), (0, 0, r_)), at(block((.7, .42, .95), (0, -.1, 4.85), 'trim', (1.25, 1)), (0, y, 0), (0, 0, r_)), at(win(1.9, 2.0, 'blue', bars=(0, 0), stained=('#5fc8ff', '#ff8fc0', '#ffd84a', '#b07aff', '#8ff0d8'), n=5, key=True, seed=9), (0, y, 5.9), (0, 0, r_))]
    L += [band(w, d, 5.55, .22, .1), band(w, d, h - .5, .34, .16)]; r, z = gable(d, w, 3.9, .6, .5, .35, 1.3, seed=94); L += [at(r, (0, 0, h), (0, 0, 90))] + [at(at(gablewall(d, z, .3, CREAM), (0, -w / 2, h - .02)), (0, 0, 0), (0, 0, 90 * sg)) for sg in (1, -1)]
    for sg in (1, -1): L += [at(win(.85, 1.6, shutters='#e85f8f', flowers=14, seed=95 + sg), (sg * (2.2 + pw / 2 + .1), F, 6.1)), at(win(.85, 1.5, bars=(1, 1), n=2), (sg * (2.2 + pw / 2 + .1), F, 1.4 if sg < 0 else 3.6)), at(win(.85, 1.6, n=2), (sg * (2.2 + pw / 2 + .1), -F, 6.1), (0, 0, 180)), at(dormer(1.3, 1.1, 2.0, 1.0, col=CREAM, seed=sg + 3), (sg * 2.6, F + .4, h + .75))]
    L += [at(door(1.2, 2.2, '#3f7ff0', step=1, lamp=False, seed=9), (2.2 + pw / 2 + .1, F, .1)), at(lantern((0, 0, 4.55), 2.0), (0, 0, 0)), metal(bar((0, 0, 4.5), (0, 0, 5.0), .06), 'gold')]
    a = (-w / 2 + .75, F + .2); L += [at(fuse([shaft(1.25, 1.2, 5.6, 5.4, 12, CREAM, 1.0, 0), turn([(.08, 3.4), (.5, 4.0), (1.0, 4.9), (1.36, 5.3), (1.36, 5.5), (1.2, 5.6)], 12, C(first('trim'))), ring(1.2, 10.9, n=12), at(bell(1.75, 3.0, 'bell', tile=.58, fin=1.2, seed=95), (0, 0, 10.9))] + [round_win(1.23, zz, b, .55, 1.3, bars=(0, 1), n=2) for zz, b in ((6.2, -30), (8.6, 20), (8.6, -70))]), (*a, 0))]
    L += side_wins(w, d, ((1.4, 2, .9, 1.6), (6.0, 2, .9, 1.5)), 96) + [vine([(2.6, F - .1, .5), (2.5, F - .2, 3.2), (1.6, F - .2, 5.0), (-.4, F - .2, 5.6)], 80, .36, .22, 9, share=.5, bloom=('#c98aff', '#f0d8ff'))]
    return warp(L, squat(.82, 5.3)), None
ALL = 'house_a house_b house_c house_d house_e house_f house_narrow arch_house'.split()
def make(n): L, c = globals()[n](); done(T + n, L, c)
