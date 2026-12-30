"""Aurenhal's walls and great buildings.  bl.py aur_great.py out [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from city import *
T = 'town/aurenhal/'; WHITE, CREAM, ROSE, SKY, HONEY, LILAC, PEACH, MINT = '#f7e8d0', '#ffe2a8', '#ffb0ba', '#a6d6f8', '#fbd070', '#d8bcfa', '#ffc496', '#b0ecd0'
STAIN = ('#ff5fa6', '#38acff', '#ffc52a', '#9350ff', '#34dcae'); TEAL = '#25b8b4'
def ramp_(s, z0, z1, col): dye(s, tone(C(col), .93, 1.18, -8), ss(.5, 0, (s.p[:, 2] - z0) / (z1 - z0)) * .8); dye(s, sunny(C(col), .5), ss(.55, 1, (s.p[:, 2] - z0) / (z1 - z0)) * .6); return s
def wall_with(w, d, h, z, col, c=(0, 0), **k): return ramp_(body(w, d, h, z, col, c=c, **k), z, z + h, col)
def round_body(P, n=16, col=WHITE, lo=None): s = lit(turn(P, n, C(col))); z = [q[1] for q in P]; return ramp_(s, max(0, min(z)), max(z), col)
def frieze(L_, z, y, n, h=.5, col=TEAL, seed=0):
    """a row of turquoise lozenges set in the wall, along x"""
    return fuse([at(slab([(0, -h / 2), (h * .42, 0), (0, h / 2), (-h * .42, 0)], .10, .03, tone(C(col), 1 + .06 * (i % 3 - 1))), (-L_ / 2 + (i + .5) * L_ / n, y, z)) for i in range(n)])
def rose(r, seed=0, a=.34, petals_=10, y=-.1):
    """a round window of stained glass with stone tracery, its middle at the nought"""
    n = petals_ * 2; A = np.linspace(0, TAU, n + 1)[:-1]; o = np.stack([np.sin(A) * r, np.cos(A) * r], 1); g = rng(seed); P, F, K = [], [], []; R1, R2 = r * .30, r * .66; c = lambda q, t: (math.sin(t) * q, y, math.cos(t) * q)
    def tri(*q): k = len(P); P.extend(q); F.append((k, k + 1, k + 2))
    for i in range(petals_):
        t0, t1 = i / petals_ * TAU, (i + 1) / petals_ * TAU; tm = (t0 + t1) / 2; c1, c2, c3 = pick(g, (STAIN[i % 5],), .05), pick(g, (STAIN[(i * 2 + 1) % 5],), .05), pick(g, ('#ffe08a', '#ffc83a'), .03)
        for q, k in (((c(0, 0), c(R1, t0), c(R1, t1)), c3), ((c(R1, t0), c(R2, tm), c(R1, t1)), c1), ((c(R1, t0), c(R2, t0), c(R2, tm)), c2), ((c(R1, t1), c(R2, tm), c(R2, t1)), c2), ((c(R2, t0), c(r, t0), c(r, tm)), c1), ((c(R2, t0), c(r, tm), c(R2, tm)), c1), ((c(R2, tm), c(r, tm), c(r, t1)), c2), ((c(R2, tm), c(r, t1), c(R2, t1)), c2)): tri(*q); K += [k] * 3
    s = Skin(np.array(P), F); s.c = np.array(K); s.n = np.tile(V(0, -1.0, 0), (len(P), 1)); s.a[:] = a; T_ = s.p[s.f[0]]; s.f = s.f if np.cross(T_[1] - T_[0], T_[2] - T_[0])[1] < 0 else s.f[:, ::-1]; w = max(.07, r * .045); L = [s, frame(np.concatenate([o, o[:1]]), r * .16, .28 + r * .03)]
    for i in range(petals_): t = i / petals_ * TAU; L.append(bar(c(R1, t), c(r, t), w, .1))
    k = np.linspace(0, TAU, petals_ + 1); L.append(sweep([V(*c(R1, t)) for t in k[:-1]], w, .1, (0, -1, 0), closed=True)); return fuse(L)
def paved(x0, x1, y0, y1, z, dx, dy, cols, seed=0, gap=.03):
    """a level floor of stones in a running bond, two triangles each, on whatever lies a little under it"""
    g = rng(seed); P, F, K = [], [], []; ny = max(1, round((y1 - y0) / dy)); nx = max(1, round((x1 - x0) / dx)); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for j in range(ny):
        for i in range(nx + j % 2):
            a, b = x0 + (i - (j % 2) / 2) * dx, x0 + (i + 1 - (j % 2) / 2) * dx; a, b = max(a, x0), min(b, x1); c = pick(g, cols, .06); k = len(P); P += [(a + gap, y0 + j * dy + gap, z), (b - gap, y0 + j * dy + gap, z), (b - gap, y0 + (j + 1) * dy - gap, z), (a + gap, y0 + (j + 1) * dy - gap, z)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; K += [c] * 4
    s = Skin(np.array(P, float), F); s.c = np.array(K); s.n = np.tile(V(0, 0, 1.0), (len(P), 1)); return s
def gold(s, k=None): return metal(crisp(s, 40) if s.n is None else s, k or 'gold')
def tower(r, h, rh, kind='bell', z=0, col=WHITE, n=16, rows=2, wins=4, a0=0, w=.8, wh=1.6, seed=0, tile=.8, gal=None, ringz=(), over=1.36, fin=None, c=(0, 0), foot=True, top=.92, glass='warm', lean_=(0, 0), wz=None, bars=(1, 1), skip=()):
    """a round tower: r at its foot, h to its eaves, rh its roof; rows of lit windows; gal: a gallery at that height"""
    L = [round_body([(r * 1.16, z - 1.5), (r * 1.16, z + .3), (r * 1.05, z + .8)] * foot + [(r, z + (1.2 if foot else 0))] + [(lerp(r, r * top, t), z + h * t) for t in (.35, .7, 1.0)], n, col)]
    if foot: L.append(ring(r * 1.1, z + .55, .5, .14, n))
    L += [ring(np.interp(q, [0, h], [r, r * top]), z + q, .32, .16, n) for q in ringz]; L.append(crisp(turn([(r * top - .1, z + h - 1.2), (r * top + .05, z + h - 1.0), (r * (over - .18), z + h - .25), (r * (over - .14), z + h + .05), (r * top - .1, z + h + .05)], n, C(first('trim'))), 40))
    if gal: L.append(gallery(np.interp(gal, [0, h], [r, r * top]), z + gal, .8, 1.0, n, corbels=8))
    for j in range(rows):
        q = wz[j] if wz else lerp(h * .16, h * .74, j / max(1, rows - 1))
        for i in range(wins):
            if (j, i) in skip: continue
            L.append(round_win(np.interp(q + wh / 2, [0, h], [r, r * top]) + .01, z + q, a0 + i * 360 / wins + j * (180 / wins), w, wh, n=2, bars=bars, seed=seed + i + j * 9, glass=glass, sill=j == 0 or wh > 1.8))
    L.append(at(bell(r * over, rh, kind, tile=tile, fin=fin or rh * .24, seed=seed, lean=lean_), (0, 0, z + h))); return at(fuse(L), (*c, 0))
def wall():
    """twelve metres of it, in three bays between pilasters: in the middle a guardian of stone in a pointed niche, on either side a pair of lit windows; over them the blue frieze with golden lilies; roses climb at its foot. Ends are flush: they join (a pilaster is halved on each end)"""
    look(**CROWN); L = [lit(crisp(ringed([(-1.5, [(-6, -1.8), (6, -1.8), (6, 1.55), (-6, 1.55)]), (.9, [(-6, -1.75), (6, -1.75), (6, 1.5), (-6, 1.5)]), (1.0, [(-6, -1.5), (6, -1.5), (6, 1.4), (-6, 1.4)]), (4.2, [(-6, -1.38), (6, -1.38), (6, 1.36), (-6, 1.36)]), (7.5, [(-6, -1.3), (6, -1.3), (6, 1.35), (-6, 1.35)])], C(WHITE)), 30))]; g = rng(2); dye(L[0], ST['plinth'][0], ss(1.0, .9, L[0].p[:, 2])); F = -1.36
    for x, w in ((-2.05, 1.0), (2.05, 1.0), (-5.75, .5), (5.75, .5)): L += [block((w, .55, 5.4), (x, -1.55, 0), 'trim', (1 if w < 1 else .86, .8)), block((w * (1 if w < 1 else 1.16), .72, .30), (x, -1.52, 5.05), 'trim'), gold(block((w, .60, .12), (x, -1.54, 4.86), 'gold'))]
    o = archline(2.0, 3.9, 6, 'point'); q = pane(o, '#5f8fe0', -.02, 1.0); q.c = mix(np.broadcast_to(C('#3b62c0'), q.p.shape), np.broadcast_to(C('#a9d2ff'), q.p.shape), ss(0, 3.6, q.p[:, 2])); q.a[:] = .72
    L += [at(fuse([q, frame(o, .24, .34)]), (0, F - .15, 1.05)), block((2.6, .95, .34), (0, F - .42, .86), 'trim'), block((2.1, .75, .30), (0, F - .40, 1.18), 'trim'), at(guardian(2.65), (0, F - .40, 1.46)), gold(at(star(.34), (0, F - .30, 4.72), (90, 0, 0)))]
    for sx in (-1, 1):
        for dx in (-.62, .62): L.append(at(win(.72, 2.25, bars=(0, 2), f=.14, kind='point', seed=int(3 + dx), sill=False), (sx * 3.92 + dx, F - .13, 2.05)))
        L += [block((2.5, .42, .22), (sx * 3.92, F - .16, 1.82), 'trim'), at(gold(at(hoop(.30, .10, .10, 14, 'gold', 1), (0, 0, 0), (90, 0, 0))), (sx * 3.92, F - .09, 4.42))]
    for i in range(10): L.append(block((1.12, .34, .8 + .1 * (i % 2)), (-5.4 + i * 1.2, -1.76, 0), pick(g, ST['plinth']), (.97, .7), wob=.02, seed=i))
    blue = lit(block((12, .30, 1.16), (0, -1.38, 5.44), '#2f63d8')); L += [blue, gold(block((12, .40, .10), (0, -1.40, 5.38), 'gold')), gold(block((12, .40, .10), (0, -1.40, 6.58), 'gold'))]
    for i in range(6): x = -5 + i * 2; L.append(at(zite_mark(.86, .10, 'gold', 1), (x, -1.58, 5.84))); L.append(gold(at(slab([(0, -.20), (.13, 0), (0, .20), (-.13, 0)], .08, .015, C('gold')), (x + (1 if i < 5 else .82), -1.56, 6.02))))
    L += [block((12, 3.3, .3), (0, -.03, 6.78), 'trim'), block((12, 3.5, .42), (0, -.02, 7.08), 'trim'), block((12, .45, .75), (0, -1.5, 7.5), 'trim')]
    for i in range(6): x = -5 + i * 2.0; m = slab([(-.62, 0), (.62, 0), (.62, .55), (.40, .86), (0, 1.0), (-.40, .86), (-.62, .55)], .5, .06, C(first('trim'))); m.p += [x, -1.5, 8.2]; L += [crisp(m, 40), gold(ball((x, -1.5, 9.28), .13, n=5, m=4))] if i % 2 == 0 else [crisp(m, 40)]
    P1, P2 = ('#f0558f', '#ff8fc0', '#ffd6e6'), ('#ffffff', '#ffe6b0', '#ffd0dc')
    L += [vine([(-5.2, -1.86, .05), (-5.0, -1.72, 1.3), (-5.35, -1.66, 2.8), (-4.9, -1.66, 4.3), (-3.6, -1.66, 4.95)], 88, .34, .22, 5, share=.42, bloom=P1), vine([(2.0, -1.95, .05), (2.2, -1.92, 1.6), (1.85, -1.92, 3.0), (2.3, -1.90, 4.3)], 62, .34, .20, 8, share=.42, bloom=P1), vine([(5.0, -1.86, .05), (5.3, -1.72, 1.1), (4.9, -1.66, 1.9)], 34, .32, .20, 9, share=.4, bloom=P2), bush([(-4.6, -1.98, .28, .62, .34, .42), (-3.7, -1.95, .20, .5, .30, .32), (2.5, -2.02, .25, .55, .32, .38), (4.7, -1.98, .24, .55, .32, .36)], 90, .28, 4, P1, .5)]
    L.append(balus([(-6, 1.45, 7.5), (6, 1.45, 7.5)], 1.0, .75, False, r=.11)); return L, None
def wall_tower():
    look(**CROWN); L = [tower(4.3, 10.6, 5.3, 'bell', rows=1, wins=6, wz=(2.6,), a0=0, w=.8, wh=2.0, tile=1.05, ringz=(6.9,), over=1.32, fin=1.6, n=20, bars=(1, 1), seed=3)]; g = rng(4)
    for i in range(18): L.append(at(block((1.55, .5, .95), (0, -4.92, -.1), pick(g, ST['plinth']), (.97, .75), wob=.03, seed=i), (0, 0, 0), (0, 0, i * 20)))
    for i in range(10): L.append(at(at(win(.95, 1.9, bars=(0, 1), n=3, f=.16, sill=False, seed=i), (0, -4.02, 7.75)), (0, 0, 0), (0, 0, i * 36 + 18)))
    r, c = drape(1.5, 4.0, 2, emblem=-1); return L + [at(r, (0, -5.25, 6.7))] + [bar((x, -4.4, 6.85), (x, -5.3, 6.72), .12, .12, 'trim', (0, 0, 1)) for x in (-.6, .6)], [at(c, (0, -5.25, 6.7))]
def gate():
    """the way in: 6.6 wide, 9 high, between two slender towers; over it a rose of glass, a balcony in bloom, a high swept gable"""
    look(**CROWN); L = []; d = 6.2; v = lit(wallarch(8.6, 14.0, d, 6.6, 9.0, 'round', WHITE, n=11)); v.p[:, 1] -= d / 2; ramp_(v, 0, 14, WHITE); L.append(v); dn = [block((1.0, d, 1.6), (sg * 3.8, 0, -1.5), 'plinth') for sg in (1, -1)]; L += dn
    r, zf = gable(8.6, d, 4.6, .7, .9, .5, 1.35, seed=5, tile=1.0, fin=1.9); L += [at(r, (0, 0, 14.0)), at(gablewall(8.6, zf, .4, WHITE), (0, -d / 2, 13.98)), at(gablewall(8.6, zf, .4, WHITE), (0, d / 2, 13.98), (0, 0, 180))]
    for y, q in ((-d / 2, 0), (d / 2, 180)):
        L += [at(frame(archline(6.6, 9.0, 11), .62, .38, 'trim', 15), (0, y, 0), (0, 0, q)), at(block((1.1, .7, 1.5), (0, -.2, 8.75), 'trim', (1.3, 1)), (0, y, 0), (0, 0, q)), at(zite_mark(1.5, .1, '#8ff5ea', .15), (0, y - .62 * (1 if q == 0 else -1), 8.8), (0, 0, q)), at(rose(1.75, 3 + q), (0, y - .05 * (1 if q == 0 else -1), 12.2), (0, 0, q)), at(frieze(4.8, 15.0, -.05, 4, .55), (0, y, 0), (0, 0, q))]
    for sx in (1, -1): L.append(tower(2.6, 14.0, 5.8, 'bell', c=(sx * 6.0, 0), rows=3, wins=5, wz=(1.9, 5.6, 11.0), a0=sx * 14, w=.8, wh=1.8, ringz=(4.9, 9.7), tile=.95, seed=6 + sx, fin=1.4, over=1.34, n=16, bars=(0, 1), skip=[(q, i) for q in range(3) for i in range(5) if math.cos(math.radians(sx * 14 + i * 72 + q * 36 - (90 if sx < 0 else -90))) > .75 or (q == 1 and math.cos(math.radians(sx * 14 + i * 72 + 36)) > .6)]))
    for sx in (1, -1): # the leaves of the gate, open against the passage's sides
        o = [(0, 0), (2.9, 0), (2.9, 6.1), (2.2, 7.3), (1.0, 8.2), (0, 8.7)]; m = slab(o, .22, .04, C('#2a8fae')); m = crisp(m, 40); k = [m] + [gold(block((2.75, .30, .22), (1.45, 0, z)), 'gold') for z in (1.0, 3.6, 6.0)] + [gold(ball((2.5, -.2, 3.2), .16, n=6, m=4))] + [at(slab([(0, -.8), (.45, 0), (0, .8), (-.45, 0)], .3, .05, C('#8ff5ea')), (1.4, 0, 4.9))]; L.append(at(fuse(k), (sx * 3.22, -.5, 0), (0, 0, 90)))
    c2 = []
    for sx in (1, -1): r_, c_ = drape(1.5, 5.2, 3 + sx, emblem=-1); L.append(at(r_, (sx * 6.05, -3.2, 11.3))); L.append(bar((sx * 6.05, -2.5, 11.35), (sx * 6.05, -3.25, 11.35), .12, .12, 'trim', (0, 0, 1))); c2.append(at(c_, (sx * 6.05, -3.2, 11.3)))
    L.append(bush([(x, -3.42, 10.15, .5, .32, .30) for x in np.linspace(-2.9, 2.9, 7)], 90, .32, 5)); L.append(block((7.2, .5, .35), (0, -3.32, 9.75), 'trim')); L += [at(lantern((0, 0, 8.2), 2.4), (0, -1.0, 0)), gold(bar((0, -1.0, 8.2), (0, -1.0, 9.0), .08))]
    return L, c2
def bridge():
    """forty metres along x, 9 broad: four bows on round feet that go 9 m down, a banister, lamps on its piers"""
    look(**CROWN); o = []; n = 4; W = 40; pier = 1.9; w = (W - n * pier) / n; P = [(-20, -9.0)]
    for i in range(n): c = -20 + pier / 2 + w / 2 + i * (w + pier); a = archline(w, 6.6, 9, 'flat'); a = np.stack([a[:, 0] + c, np.where(a[:, 1] > 0, a[:, 1] - 8.2, -9)], 1); P += [tuple(q) for q in a]
    P += [(20, -9.0), (20, -.35), (-20, -.35)]; s = slab(P[::-1], 7.6, .03, C(WHITE)); s = lit(crisp(s, 35)); ramp_(s, -9, 0, WHITE); L = [s, block((40, 9.0, .32), (0, 0, -.35), 'stone'), paved(-20, 20, -3.7, 3.7, 0, 1.6, 1.06, ('#e9d6b8', '#e4cdce', '#d3c5ea')), paved(-20, 20, -4.05, -3.7, .0, 2.5, .35, (TEAL,)), paved(-20, 20, 3.7, 4.05, .0, 2.5, .35, (TEAL,))]; g = rng(5)
    for sy, q in ((-1, 0), (1, 180)):
        for i in range(n): c = -20 + pier / 2 + w / 2 + i * (w + pier); a = archline(w, 6.6, 9, 'flat')[1:-1]; L.append(at(frame(a, .55, .28, 'trim', 13), (c * (1 if q == 0 else -1), sy * 3.8, -8.2), (0, 0, q)))
        L += [block((40, .5, .4), (0, sy * 4.15, -.72), 'trim'), at(frieze(40, -1.25, -3.86, 20, .5), (0, 0, 0), (0, 0, q)), balus([(-20, sy * 4.2, 0), (20, sy * 4.2, 0)], 1.0, 1.0, False, r=.14, rail=.42)]
        for i in range(n + 1):
            x = -20 + i * (w + pier) if 0 < i < n else (-19.4 if i == 0 else 19.4); r = 1.35 if 0 < i < n else .9
            if 0 < i < n: L += [crisp(at(turn([(r * 1.25, -9.2), (r * 1.25, -7.6), (r, -7.2), (r * .92, -2.0), (r * 1.2, -1.2), (r * 1.25, -.3), (r * 1.1, 0), (r * 1.1, 1.05), (r * 1.2, 1.1), (r * 1.2, 1.28), (0, 1.3)], 10, C(first('trim'))), (x, sy * 4.1, 0)), 40)]
            else: L += [block((1.1, .9, 1.3), (x, sy * 4.2, 0), 'trim')]
            L += [at(post_lamp(3.0, 1.15), (x, sy * 4.2, 1.28))]
    return L, None
def post_lamp(h=2.6, k=1.0):
    """a white and gold lamp whose light is a cut crystal"""
    s = facets(needle(.85, .24, 6, .4, .4, seed=2), glass([(0, '#ffb53a'), (1, '#fff0b0')], .85, var=.08), .03, .05, .02, sub=0, inner=False); L = [crisp(turn([(.24, 0), (.24, .18), (.12, .30), (.09, .5), (.075, h * .62), (.15, h * .66), (.06, h * .70)], 7, C(first('trim'))), 40), at(s, (0, 0, h * .70))]
    for i in range(3): a = i * TAU / 3 + .5; d = V(math.cos(a), math.sin(a), 0); L.append(gold(sweep([V(0, 0, h * .66), d * .30 + V(0, 0, h * .72), d * .33 + V(0, 0, h * .90), d * .06 + V(0, 0, h * 1.02)], .06, .05, np.cross(d, (0, 0, 1.0))), 'gold'))
    L.append(at(finial(.30, .08), (0, 0, h * 1.02))); return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def market_hall():
    """open arches all round, a floor one step up, a great hollow roof with a lit lantern storey, lanterns and cloths inside"""
    look(**CROWN); w, d = 17.0, 11.0; L = [block((w + .8, d + .8, 1.7), (0, 0, -1.5), 'stone'), block((w + 1.8, d + 1.8, 1.55), (0, 0, -1.5), 'plinth')]; A, W = arcade(5, 2.55, 3.9, .75, .75, 4.7, 'round', HONEY); B, W2 = arcade(3, 2.65, 3.9, .75, .75, 4.7, 'round', HONEY)
    k = w / W; k2 = d / W2; L += [at(A, (0, -d / 2, .2), (0, 0, 0), (k, 1, 1)), at(A, (0, d / 2, .2), (0, 0, 180), (k, 1, 1)), at(B, (w / 2, 0, .2), (0, 0, 90), (k2, 1, 1)), at(B, (-w / 2, 0, .2), (0, 0, -90), (k2, 1, 1)), block((w - .2, d - .2, .3), (0, 0, 4.6), 'under'), crisp(box((w + .3, d + .3, .4), .1, C(first('trim')), at_=(0, 0, 4.95)), 30)]
    pr = [(.30, 1), (.36, .86), (.46, .60), (.60, .34), (.80, .10), (1.0, 0)]; L += [roof4(w, d, 3.0, pr, .8, 5.30, tile=1.1, fin=0, seed=4)]
    lw, ld = 7.0, 4.2; L += [lit(body(lw, ld, 1.5, 8.1, HONEY)), band(lw, ld, 8.25, .25, .12), roof4(lw, ld, 2.4, 'bell', .6, 9.55, tile=.9, fin=1.3, seed=5)]
    for sg, q in ((-1, 0), (1, 180)): L += [at(win(.8, .95, bars=(1, 0), n=2, f=.1), (x, sg * ld / 2, 8.5), (0, 0, q)) for x in (-2.4, -.8, .8, 2.4)]
    L += [at(win(.8, .95, bars=(1, 0), n=2, f=.1), (sg * lw / 2, 0, 8.5), (0, 0, 90 * sg)) for sg in (1, -1)]
    for sg, q in ((-1, 0), (1, 180)):
        zz, zf = gable(3.0, 2.0, 1.7, .35, .4, .2, 1.3, tile=.7, seed=8, fin=1.0, back=False); L.append(at(fuse([zz, body(3.0, 2.0, 1.2, -1.2, HONEY, c=(0, 0)), at(gablewall(3.0, zf, .3, HONEY), (0, -1.0, 0)), at(rose(.62, 4), (0, -1.0, .15))]), (0, sg * (d / 2 - .4), 6.25), (0, 0, q)))
    L += [at(lantern((0, 0, 0), 1.7), (x, y, 4.3)) for x in (-5, 0, 5) for y in (-2, 2)]; c = []
    for i, x in enumerate((-3.3 * k, 3.3 * k)): r, q = drape(1.0, 1.5, i, ('#ff7f9f', '#2f6fe0')[i], rod=True, emblem=-1); L.append(at(r, (x, -d / 2 - .2, 4.55))); c.append(at(q, (x, -d / 2 - .2, 4.55)))
    return L, c
def smithy():
    """peach and copper: a deep porch with the forge glowing in it, a stout chimney that shines at its mouth, a roof like a pulled-down hat"""
    look(**CROWN); w, d, h = 10.2, 7.8, 4.2; F = -d / 2; L = [footing(w, d, .7, seed=3), wall_with(6.0, d, h - .5, .5, PEACH, c=(2.1, 0)), wall_with(4.4, 3.2, h - .5, .5, PEACH, c=(-2.9, 2.3)), quoins(6.0, d, h - .9, .7, (2.1, 0), seed=4), block((4.4, 5.0, .12), (-2.95, -1.2, .1), 'stone')]
    r, z = gable(d, w, 5.0, .9, .6, .55, 1.5, seed=5, tile=.95, fin=1.5); L += [at(r, (0, 0, h), (0, 0, 90))] + [at(at(gablewall(d, z, .3, PEACH), (0, -w / 2, h - .02)), (0, 0, 0), (0, 0, 90 * sg)) for sg in (1, -1)]
    for x, y in ((-w / 2 + .35, F + .35), (-1.35, F + .35)): L += [crisp(at(turn([(.42, 0), (.42, .5), (.28, .7), (.24, 2.6), (.44, 3.2), (.44, 3.5)], 8, C(first('trim'))), (x, y, 0)), 40)]
    a = wallarch(4.4, 1.6, .5, 3.4, 1.0, 'flat', PEACH); L += [at(a, (-2.92, F + .1, h - 1.55)), at(frame(archline(3.4, 1.0, 5, 'flat')[1:-1], .2, .12), (-2.92, F + .1, h - 1.55))]
    # the forge
    L += [block((2.6, 1.5, 1.0), (-2.9, .2, .2), pick(rng(1), ST['plinth'])), block((2.9, 1.7, .2), (-2.9, .2, 1.2), 'trim'), crisp(ringed([(2.3, oval(3.0, 1.8, 8, 4, 0, (-2.9, .2))), (3.4, oval(1.7, 1.2, 8, 4, 0, (-2.9, .35))), (4.6, oval(1.4, 1.1, 8, 4, 0, (-2.9, .35)))], C('#e08a5e')), 40)]; g = rng(6); L += [glow(ball((-2.9 + g.uniform(-.95, .95), .15 + g.uniform(-.45, .45), 1.42), g.uniform(.16, .28), ('#ff6a1f', '#ffb52a', '#ff4a1f')[i % 3], 6, 4, .1, i), None, .03) for i in range(10)]; e = pane([(-1.0, 0), (-1.0, .9), (0, 1.2), (1.0, .9), (1.0, 0)], '#ff8a2a', 0, .05); L.append(at(e, (-2.9, .72, 1.35)))
    ch = [crisp(ringed([(h - .5, oval(1.9, 1.5, 8, 4)), (h + 4.6, oval(1.6, 1.3, 8, 4)), (h + 6.6, oval(1.35, 1.1, 8, 4)), (h + 6.9, oval(1.95, 1.65, 8, 4)), (h + 7.4, oval(1.95, 1.65, 8, 4))], C('#f0a478')), 40), glow(ball((0, 0, h + 7.35), (.66, .55, .38), '#ff8a2a', 8, 5), None, .04)]; L.append(at(fuse(ch), (-2.9, 1.0, 0)))
    # the anvil on its block, tubs, tools
    L += [crisp(turn([(.42, 0), (.38, .55)], 8, C(ST['wood'])), 40)]; L[-1].p += [-2.6, F + 1.2, .2]; an = crisp(slab([(-.55, .30), (-.20, .16), (-.22, 0), (.24, 0), (.20, .16), (.46, .22), (.46, .42), (-.30, .42)], .30, .03, C('steel')), 40); L.append(at(metal(an, 'steel'), (-2.6, F + 1.2, .75), (0, 0, 25), 1.3))
    L += [at(door(1.4, 2.5, '#c8542e', step=2, seed=4), (.75, F, .1)), at(win(1.6, 1.8, kind='flat', bars=(2, 1), flowers=22, seed=3), (3.4, F, 1.3)), at(dormer(1.5, 1.2, 2.4, 1.1, col=PEACH, seed=3), (2.2, F + .3, h + .9)), at(sign_smith(1.6), (4.85, F - .05, 3.0), (0, 0, 0))]
    L += [at(win(.9, 1.5, n=2, seed=i), (w / 2, y, 1.4), (0, 0, 90)) for i, y in enumerate((-2, 1.8))] + [at(win(1.1, 1.4, n=3), (sg * w / 2, 0, h + 1.0), (0, 0, 90 * sg)) for sg in (1, -1)] + [at(win(.9, 1.5, n=2, seed=i), (x, d / 2, 1.4), (0, 0, 180)) for i, x in enumerate((-3, 0, 3))]; return L, None
def sign_smith(k=1.0): s = slab([(-.42, 0), (-.18, -.10), (-.14, -.34), (-.30, -.50), (.30, -.50), (.14, -.34), (.18, -.10), (.42, -.06), (.46, .10), (-.30, .10)], .12, .03, C('gold')); s = gold(crisp(s, 40)); return at(fuse([at(s, (0, -.75, -.55), (0, 0, 90)), gold(sweep([(0, .1, .25), (0, -.7, .32), (0, -1.35, .2)], .08, .08, (1, 0, 0))), gold(bar((0, -.75, .30), (0, -.75, -.45), .05))]), (0, 0, 0), (0, 0, 0), k)
def mages_tower():
    """lilac and tall, a little askew: a stair of blue windows winds up it, three small towers hang on its sides, and over the open star room at its top a splinter of the Zite floats in a gold hoop"""
    look(**CROWN); n = 20; P = [(6.6, -1.5), (6.6, .5), (5.7, 1.4), (5.0, 5), (4.55, 10), (4.35, 16), (4.6, 20.5), (5.6, 23.2)]; L = [round_body(P, n, LILAC)]; g = rng(8); R_ = lambda z: np.interp(z, [q[1] for q in P], [q[0] for q in P])
    for i in range(20): L.append(at(block((2.0, .55, 1.0), (0, -6.62, -.1), pick(g, ST['plinth']), (.97, .72), wob=.03, seed=i), (0, 0, 0), (0, 0, i * 18)))
    # a band that winds up, windows over it
    m = 44; t = np.linspace(0, 1, m); a = np.radians(-60 + t * 360 * 2.1); z = 3.2 + t * 17; Q = np.stack([np.cos(a) * (R_(z) + .04), np.sin(a) * (R_(z) + .04), z], 1); L += [sweep(Q, .50, .40, (0, 0, 1), 'trim'), sweep(Q * [1.045, 1.045, 1] + [0, 0, .05], .16, .20, (0, 0, 1), TEAL)]
    for i in range(13): u = (i + .5) / 13; zz = 3.2 + u * 17; an = -60 + u * 360 * 2.1; q = R_(zz + 1.4); s = win(1.15, 2.4, ('warm', 'blue')[i % 2], 'point', bars=(1, 2), n=3, f=.2, seed=i, sill=False); L.append(at(at(s, (0, -q + .04, zz + .55), (0, 0, 0)), (0, 0, 0), (0, 0, an + 90)))
    L += [ring(5.6, 23.2, .5, .3, n), gallery(5.0, 23.6, 1.0, 1.0, n, corbels=14, gap=.62)]
    # the star room: columns, a low dome of deep blue within, a roof
    for i in range(8): b = i / 8 * TAU + .2; L.append(crisp(at(turn([(.36, 0), (.36, .3), (.22, .45), (.2, 3.0), (.36, 3.4), (.36, 3.6)], 7, C(first('trim'))), (math.cos(b) * 4.1, math.sin(b) * 4.1, 23.6)), 40))
    L += [round_body([(3.0, 23.5), (3.0, 27.2)], 14, '#7a6ae8'), crisp(turn([(4.0, 27.0), (4.9, 27.15), (4.95, 27.6), (4.0, 27.7)], n, C(first('trim'))), 40)]; L += [round_win(3.02, 23.9, i * 45 + 10, .9, 2.4, glass='violet', kind='point', n=3, bars=(0, 0), stained=('#5f7fff', '#b07aff', '#6ff0ff', '#ff8fe0'), sill=False) for i in range(8)]
    L.append(at(bell(5.7, 8.6, 'bell', tile=1.05, fin=0, seed=9, lean=(.5, 0), cols=ST['roof']), (0, 0, 27.6)))
    for i in range(14): b = g.uniform(0, TAU); v = g.uniform(.25, .9); q, l = profile('bell'); rr = np.interp(v, l, q[:, 0]) * 5.7 + .22; zz = 27.6 + np.interp(v, l, q[:, 1]) * 8.6 + .1; L.append(at(star(.34 + .2 * (i % 3 == 0)), (math.cos(b) * rr + .5 * ((zz - 27.6) / 8.6) ** 2, math.sin(b) * rr, zz), aim_out(b, 35)))
    top = V(.5, 0, 35.9); L += [gold(at(turn([(.25, 0), (.34, .15), (.12, .5), (.10, .9)], 6), top)), gold(at(hoop(1.05, .16, .14, 20, 'gold', 1), top + V(0, 0, 1.75), (90, 0, 30))), at(facets(needle(1.9, .42, 6, .4, .45, seed=4), glass([(0, '#7a35f0'), (.5, '#3a7cf5'), (1, '#28e8c0')], 1.9), .05, .18, .06, sub=0), top + V(0, 0, .8))]
    # three small towers on corbels
    for a_, zz, h, r in ((-150, 13.0, 5.0, 1.35), (-20, 8.2, 5.4, 1.5), (95, 15.5, 4.2, 1.2)): b = math.radians(a_); c = V(math.cos(b), math.sin(b), 0) * (R_(zz) + r * .35); L.append(at(fuse([round_body([(r, 0), (r, h)], 12, LILAC), crisp(turn([(.05, -r * 1.9), (r * .4, -r * 1.3), (r * .85, -r * .5), (r * 1.1, -.15), (r * 1.1, .1), (r, .2)], 12, C(first('trim'))), 40), ring(r, h - .05, .25, .15, 12), at(bell(r * 1.42, r * 2.7, 'bell', tile=.65, fin=1.1, seed=int(zz)), (0, 0, h))] + [round_win(r + .01, .9, math.degrees(b) + 90 + o, .6, 1.4, glass='blue', kind='point', n=3, bars=(0, 1)) for o in (-50, 20)]), c + V(0, 0, zz)))
    L += [block((3.0, 1.9, 4.05), (0, -5.42, .3), LILAC), block((3.3, 2.1, .22), (0, -5.42, 4.35), 'trim'), crisp(at(slab([(-1.75, 0), (1.75, 0), (0, 1.15)], 2.05, .04, C(ST['roof'][0])), (0, -5.42, 4.57)), 40), at(door(1.8, 3.2, '#5a3fd0', step=4, seed=5, kind='round', wide=1.6), (0, -6.39, .0)), at(gold(star(.36)), (0, -6.50, 5.0), (90, 0, 0)), vine([(-3.2, -4.7, .6), (-3.0, -4.5, 3), (-2.2, -4.55, 5.2), (-1.0, -4.8, 6.4)], 90, .42, .3, 4, share=.5, bloom=('#c98aff', '#f0d8ff'), N=(-.4, -.9, 0))]
    return L, None
def star(r, n=5): o = [(math.sin(i / n * math.pi) * r * (1 if i % 2 == 0 else .45), math.cos(i / n * math.pi) * r * (1 if i % 2 == 0 else .45)) for i in range(n * 2)]; s = slab(o, r * .22, r * .06, C('#ffd84a')); s = at(crisp(s, 40), (0, 0, 0), (-90, 0, 0)); s.a[:] = .25; return s
def aim_out(b, up): return aim((math.cos(b) * math.cos(math.radians(up)), math.sin(b) * math.cos(math.radians(up)), math.sin(math.radians(up))))
def warriors_hall():
    """rose stone and blue cloth: one mighty gable between two stout towers, a door for giants, a gold shield with two swords"""
    look(**CROWN); w, d, h = 14.0, 13.0, 7.6; F = -d / 2; L = [footing(w, d, .9, seed=5, size=1.6), wall_with(w, d, h - .5, .5, '#f9c3b2'), quoins(w, d, h - 1.0, .9, seed=6, sh=.8, size=.8)]
    r, z = gable(w, d, 6.8, 1.0, 1.0, .6, 1.4, seed=7, tile=1.15, fin=2.0); L += [at(r, (0, 0, h)), at(gablewall(w, z, .4, '#f9c3b2'), (0, F, h - .02)), at(gablewall(w, z, .4, '#f9c3b2'), (0, -F, h - .02), (0, 0, 180)), band(w - .1, d + .06, h - .1, .45, .2)]
    for sx in (1, -1): L.append(tower(2.6, 9.6, 5.2, 'bell', c=(sx * 8.5, F + 2.0), rows=2, wins=5, wz=(2.2, 6.0), a0=sx * 20, w=.75, wh=1.9, ringz=(4.6,), tile=.95, seed=8 + sx, col='#f9c3b2', n=16, fin=1.6, bars=(0, 1)))
    L += [at(fuse([wall_with(3.4, 6.4, 4.4, .5, '#f9c3b2'), footing(3.4, 6.4, .7, seed=9 + sx), roof4(3.4, 6.4, 2.6, 'bell', .4, 4.9, tile=1.0, fin=1.0, seed=3)] + [at(win(.95, 1.8, n=2, bars=(1, 1), seed=i), (1.7 * sx, y, 1.6), (0, 0, 90 * sx)) for i, y in enumerate((-1.7, 1.7))]), (sx * 8.55, 2.5, 0)) for sx in (1, -1)]
    L += [at(steps(6.0, 4, .2, .42), (0, F, 0)), at(great_door(3.6, 5.2, '#2f5fc0'), (0, F, .8))]; sh = shield(1.55); L += [at(sh, (0, F - .25, 9.1))]
    for sx in (1, -1): L += [at(win(1.2, 3.0, stained=STAIN, bars=(0, 0), kind='point', n=4, key=False, f=.2), (sx * 4.6, F, 2.0)), at(win(.8, 1.6, kind='point', n=3, bars=(0, 1)), (sx * 3.5, F, 8.6))]
    L += [at(win(1.2, 2.2, n=3, bars=(1, 2), seed=i, kind='point'), (x, -F, 2.0), (0, 0, 180)) for i, x in enumerate((-4.4, 0, 4.4))]
    L += [at(win(1.5, 1.5, 'blue', stained=STAIN, bars=(0, 0), n=5), (0, -F, 9.0), (0, 0, 180))]; c = []
    for i, x in enumerate((-6.0, -2.9, 2.9, 6.0)): r_, q = drape(1.15, 4.2, i, ('#2f6fe0', '#e0405f')[i % 2], emblem=-1); y = F - .32; L.append(at(r_, (x, y, 7.1))); c.append(at(q, (x, y, 7.1)))
    p, f = flag(2.6, 1.1, 3.4, 1, '#e0405f'); L.append(at(p, (0, 3.5, h + 6.9))); c.append(at(f, (0, 3.5, h + 6.9))); return L, c
def great_door(w, h, col, f=.42):
    """two leaves under a round arch, gold straps, shut"""
    o = archline(w, h, 7); L = [frame(o, f, .34, 'trim', 11), block((f * 1.6, .55, f * 2.2), (0, -.2, h - .05), 'trim', (1.3, 1))]; q = pane(o, 'dark', -.02, 1.0); q.c[:] = dusky(C(col), .6); L.append(q); n = 6
    for i in range(n): x0, x1 = (i / n - .5) * w, ((i + 1) / n - .5) * w; xm = max(abs(x0), abs(x1)); zt = h - w / 2 + math.sqrt(max(0, (w / 2) ** 2 - xm ** 2 * .92)); L.append(block((w / n - .05, .12, zt - .03), ((x0 + x1) / 2, -.07, .01), tone(C(col), 1 + .07 * (i % 2))))
    for z in (.14, .42, .66): L += [gold(block((w * .45, .10, .20), (sg * w * .245, -.15, h * z))) for sg in (1, -1)]
    L += [gold(at(hoop(.20, .07, .07, 10, 'gold', 1), (sg * .32, -.22, h * .36), (90, 0, 0))) for sg in (1, -1)] + [gold(block((.10, .10, h * .96), (0, -.14, 0)))]; return fuse(L)
def shield(r):
    """a gold shield, the lily on it, two swords behind"""
    o = [(0, -1.15), (.55, -.70), (.86, -.05), (.86, .62), (.42, .70), (0, .92), (-.42, .70), (-.86, .62), (-.86, -.05), (-.55, -.70)]; a = gold(crisp(slab([(x * r, z * r) for x, z in o], .3, .06, C('gold'), .1), 40)); b = crisp(slab([(x * r * .82, z * r * .82) for x, z in o], .34, .05, C('#2f6fe0'), .12), 40); L = [a, b, at(zite_mark(r * 1.05, .10, '#aef8f0', .25), (0, -.34, -r * .55))]
    for sg in (1, -1): s = fuse([blade([(0, -.13, .13, .05), (2.6, -.10, .10, .04), (3.1, -.01, .01, .02)]), gold(block((.8, .16, .14), (0, 0, -.12))), block((.12, .12, .5), (0, 0, -.6), '#5a2f8a'), gold(ball((0, 0, -.68), .13, n=6, m=4))]); L.append(at(s, (sg * r * 1.05, .02, -r * 1.05), (0, -sg * 40, 0), r * .72))
    return fuse(L)
def inn():
    """mint and honey, wide and warm: two wings that meet at a round stair tower, balconies, a lit bay, a terrace with a table, a big sign with a sleeping moon"""
    look(**CROWN); L = []; w1, d1, h1 = 9.0, 6.6, 6.6; c1 = (-2.6, 1.0); w2, d2, h2 = 5.2, 9.4, 6.2; c2 = (4.4, -.4); F1, F2 = c1[1] - d1 / 2, c2[1] - d2 / 2
    L += [footing(w1, d1, .7, c=c1, seed=1), wall_with(w1, d1, h1 - .5, .5, MINT, c=c1), footing(w2, d2, .7, c=c2, seed=2), wall_with(w2, d2, h2 - .5, .5, '#fbd88c', c=c2), quoins(w1, d1, h1 - 1.0, .7, c1, seed=3, corners='ad'), quoins(w2, d2, h2 - 1, .7, c2, seed=4), at(band(w1, d1, 3.65, .28, .1), (*c1, 0)), at(band(w2, d2, 3.65, .28, .1), (*c2, 0))]
    r, z = gable(d1, w1, 4.0, .6, .6, .35, 1.3, seed=5, tile=1.05); L += [at(r, (*c1, h1), (0, 0, 90)), at(at(gablewall(d1, z, .3, MINT), (0, -w1 / 2, h1 - .02)), (*c1, 0), (0, 0, -90))]; r, z = gable(w2, d2, 4.2, .6, .7, .4, 1.35, seed=6, tile=1.05); L += [at(r, (*c2, h2)), at(gablewall(w2, z, .3, '#fbd88c'), (c2[0], F2, h2 - .02)), at(gablewall(w2, z, .3, '#fbd88c'), (c2[0], F2 + d2, h2 - .02), (0, 0, 180))]
    tx, ty = 1.35, F1 - .3; L.append(tower(1.75, 8.8, 4.4, 'bell', c=(tx, ty), rows=3, wins=3, wz=(3.4, 5.2, 7.0), a0=-20, w=.65, wh=1.3, ringz=(3.4,), tile=.7, seed=7, col=MINT, n=14, fin=1.4, bars=(1, 1)))
    L += [at(door(1.5, 2.6, '#e07a2e', step=2, seed=6), (tx, ty - 1.72, .1)), at(balcony(3.4, 1.2, 5, 62), (c2[0], F2, 4.0)), at(win(2.5, 2.1, kind='flat', bars=(4, 1), flowers=36, seed=7, key=True), (c2[0], F2, 1.15)), at(win(1.1, 1.5, 'rose', stained=STAIN, bars=(0, 0)), (c2[0], F2, 7.3))]
    for i, x in enumerate((-5.4, -2.9)): L += [at(win(1.5, 1.9, kind='flat', bars=(2, 1), flowers=26, seed=8 + i), (x, F1, 1.2)), at(win(1.0, 1.7, shutters='#e8804a', flowers=18, seed=10 + i), (x + .1, F1, 4.2))]
    L += [at(dormer(1.4, 1.2, 2.2, 1.1, col=MINT, seed=i), (x, F1 + .35, h1 + .8)) for i, x in enumerate((-5.6, -3.0, ))] + [at(win(.9, 1.5, n=2, seed=i, shutters='#2fb8b0' if zz > 4 else None), (c2[0] + w2 / 2, y, zz), (0, 0, 90)) for i, (y, zz) in enumerate(((-2.8, 1.3), (1.2, 1.3), (-2.8, 4.2), (1.2, 4.2)))]
    L += [at(win(.9, 1.5, n=2, seed=i), (x, F1 + d1, zz), (0, 0, 180)) for i, (x, zz) in enumerate(((-4.8, 1.3), (-1.4, 1.3), (-4.8, 4.2), (-1.4, 4.2)))] + [at(win(.9, 1.5, n=2, seed=i), (c1[0] - w1 / 2, y, zz), (0, 0, -90)) for i, (y, zz) in enumerate(((-.8, 1.3), (2.6, 1.3), (-.8, 4.2), (2.6, 4.2)))]
    L += [at(chimney(1.1, 3.6, 4, 3), (-6.0, 2.4, 8.2)), at(chimney(.9, 3.0, 5), (5.2, 2.0, 8.4)), at(moon_sign(1.5), (c2[0] - w2 / 2 - .1, F2 + .7, 4.6), (0, 0, -90)), vine([(-6.8, F1 - .03, .4), (-6.9, F1 - .03, 2.6), (-6.4, F1 - .03, 5.0), (-5, F1 - .03, 6.0)], 100, .38, .26, 8, share=.4)]
    # the terrace
    L += [block((6.6, 2.9, 1.62), (-3.7, F1 - 1.45, -1.5), 'stone'), balus([(-7.0, F1 - .1, .12), (-7.0, F1 - 2.8, .12), (-1.2, F1 - 2.8, .12)], .8, .75)]
    for x in (-5.4, -3.0): L += [crisp(turn([(.32, 0), (.10, .12), (.09, .68), (.62, .72), (.62, .80), (0, .81)], 10, C(ST['wood'])), 40)]; L[-1].p += [x, F1 - 1.5, .12]; L += [crisp(at(turn([(.18, 0), (.24, .42), (0, .43)], 7, C('#e8804a')), (x + math.cos(b) * .95, F1 - 1.5 + math.sin(b) * .95, .12)), 40) for b in (.4, 2.6, 4.4)] + [at(lantern((0, 0, .60), 1.0), (x, F1 - 1.5, .92))]
    return L, None
def moon_sign(k=1.0):
    """a sleeping moon hung from a gold arm (the arm goes out to -y)"""
    t = np.linspace(-2.2, 2.2, 13); o = [(math.cos(a) * .62, math.sin(a) * .62) for a in t] + [(math.cos(a) * .50 + .26 - .52, math.sin(a) * .50) for a in t[::-1]]; m = slab([(-x, z) for x, z in o], .14, .03, C('#ffe27a')); m = crisp(m, 40); m.a[:] = .35; e = sweep([(-.52, -.10, .10), (-.44, -.10, .04), (-.34, -.10, .08)], .035, .05, (0, -1, 0), '#5a3fa0')
    return at(fuse([at(fuse([m, e]), (0, -.95, -.85), (0, 0, 90)), gold(sweep([(0, .1, .25), (0, -.8, .38), (0, -1.75, .2)], .09, .09, (1, 0, 0))), gold(bar((0, -.95, .34), (0, -.95, -.3), .05))]), (0, 0, 0), (0, 0, 0), k)
def stables():
    """honey and white, long and low: four arched boxes with half doors, a hay door above, a cupola with a gold stag that shows the wind"""
    look(**CROWN); w, d, h = 17.0, 7.4, 4.3; F = -d / 2; L = [footing(w, d, .6, seed=1), wall_with(w, d, h - .5, .5, '#fbd88c'), quoins(w, d, h - .8, .6, seed=2)]; r, z = gable(d, w, 4.2, .8, .7, .5, 1.35, seed=3, tile=1.0); L += [at(r, (0, 0, h), (0, 0, 90))] + [at(at(gablewall(d, z, .3, '#fbd88c'), (0, -w / 2, h - .02)), (0, 0, 0), (0, 0, 90 * sg)) for sg in (1, -1)]
    for i, x in enumerate((-6.6, -3.6, 3.6, 6.6)):
        o = archline(2.0, 3.2, 5); q = pane(o, 'dark', -.03, 1.0); q.c = np.where(q.p[:, 2:3] > 1.5, C('#7a4a7a'), C('#c07a4a')); q.c[0] = C('#ffb860'); q.a[:] = .75; L += [at(fuse([frame(o, .24, .2, 'trim', 7), q, block((1.96, .12, 1.35), (0, -.1, 0), '#3f8fc8'), gold(block((1.8, .06, .12), (0, -.18, .35))), gold(block((1.8, .06, .12), (0, -.18, .95))), block((2.05, .24, .12), (0, -.1, 1.35), 'wood')]), (x, F, .12))]; L.append(bush([(x - .5, F - .02, 1.6, .5, .25, .22), (x + .4, F - .02, 1.58, .5, .25, .2)], 14, .3, i, ('#ffd84a', '#f2c95c'), .8, ('#c89a3a', '#e8c04a', '#ffe08a')))
        L.append(at(horse_shoe(.34), (x, F - .24, 3.55)))
    m, zz = gable(4.2, 4.4, 3.0, .5, .55, .3, 1.35, seed=5, back=False, tile=.8); L += [wall_with(4.2, 1.0, 6.0, .5, '#fbd88c', c=(0, F - .05)), body(4.2, 3.6, 1.8, h, '#fbd88c', 1.0, c=(0, F + 1.5)), at(m, (0, F + 1.5, 6.1)), at(gablewall(4.2, zz, .3, '#fbd88c'), (0, F - .56, 6.08)), quoins(4.2, 1.0, 5.6, .6, (0, F - .05), seed=6, corners='ab', size=.5), at(great_door(2.5, 3.3, '#3f8fc8', .3), (0, F - .55, .1))]
    o = archline(1.3, 1.5, 4); L += [at(fuse([frame(o, .16, .14), pane(o, '#ffc95a', -.03, .3), bush([(0, -.12, .25, .55, .3, .32)], 26, .34, 5, ('#ffd84a', '#f2c95c'), .8, ('#c89a3a', '#e8c04a', '#ffe08a'))]), (0, F - .56, 4.6))]
    L += [lit(body(1.6, 1.6, 1.5, h + 3.4, '#fbd88c', c=(-4.6, 0))), at(roof4(1.6, 1.6, 1.9, 'bell', .35, 0, tile=.6, fin=0, seed=6), (-4.6, 0, h + 4.9)), at(stag(.95), (-4.6, 0, h + 6.7))] + [at(win(.7, .9, n=2, bars=(1, 0), f=.1, sill=False), (-4.6 + math.sin(math.radians(q)) * .8, -math.cos(math.radians(q)) * .8, h + 3.75), (0, 0, q)) for q in (0, 90, 180, 270)]
    L += [at(win(1.1, 1.5, n=3, bars=(1, 1)), (sg * w / 2, 0, h + .7), (0, 0, 90 * sg)) for sg in (1, -1)] + [at(win(.9, 1.4, n=2, seed=i), (x, -F, 1.6), (0, 0, 180)) for i, x in enumerate((-6.5, -3.2, 0, 3.2, 6.5))]; return L, None
def horse_shoe(r): t = np.radians(np.linspace(-60, 240, 9)); return gold(sweep([(math.cos(a) * r, 0, math.sin(a) * r) for a in t], .12, .08, (0, -1, 0)))
def stag(k=1.0):
    """the gold stag of the weathervane, leaping to +x"""
    o = [(-.95, .55), (-.70, .72), (-.10, .70), (.30, .80), (.50, 1.12), (.42, 1.20), (.60, 1.28), (.86, 1.12), (.86, 1.02), (.70, 1.0), (.62, .62), (.70, .30), (1.0, .18), (.98, .08), (.58, .16), (.40, .34), (-.25, .34), (-.62, .30), (-.95, .02), (-1.12, .0), (-.86, .36)]; s = slab(o, .09, .02, C('gold')); a = [sweep([(.48, 0, 1.2), (.36, 0, 1.55), (.55, 0, 1.85)], .06, .05, (0, 1, 0)), sweep([(.40, 0, 1.45), (.16, 0, 1.70)], .05, .05, (0, 1, 0)), sweep([(.56, 0, 1.24), (.66, 0, 1.5), (.86, 0, 1.68)], .06, .05, (0, 1, 0))]; return at(gold(fuse([crisp(s, 40), *a, crisp(turn([(.05, -.5), (.05, .5)], 5), 40), ball((0, 0, -.05), .12, n=6, m=4)])), (0, 0, .45), (0, 0, 0), k)
def temple():
    """white and gold, eight-sided: columns all round it, tall stained windows between, a turquoise dome with gold ribs, a light on top"""
    look(**CROWN); n = 8; L = []; a8 = (np.arange(n) + .5) / n * TAU
    for i, (r, z) in enumerate(((7.4, .25), (7.0, .5), (6.6, .75))): L.append(crisp(turn([(r, -1.5 if i == 0 else z - .3), (r, z), (0, z + .001)], 24, C(ST['stone'][i % 2])), 30))
    b = lambda r, z: [(math.cos(q) * r, math.sin(q) * r, z) for q in a8]; s = lit(crisp(loft([b(4.6, .7), b(4.6, 7.4)], C(WHITE)), 30)); ramp_(s, .7, 7.4, WHITE); L.append(s)
    for i in range(16): q = i / 16 * TAU + TAU / 32; L.append(crisp(at(turn([(.50, 0), (.50, .35), (.33, .5), (.30, 2.4), (.27, 4.3), (.46, 4.85), (.50, 5.1)], 7, C(first('trim'))), (math.cos(q) * 6.0, math.sin(q) * 6.0, .75)), 40))
    L += [crisp(turn([(4.4, 5.8), (6.45, 5.8), (6.6, 6.0), (6.6, 6.5), (6.75, 6.7), (6.75, 6.95), (4.4, 7.2)], 24, C(first('trim'))), 35)]; L += [at(at(slab([(0, -.22), (.18, 0), (0, .22), (-.18, 0)], .1, .02, C(TEAL)), (0, -6.62, 6.25)), (0, 0, 0), (0, 0, i * 15)) for i in range(24)]
    L += [at(bell(6.9, 1.5, [(.70, 1), (.80, .55), (1.0, 0)], rows=3, tile=.9, fin=0, seed=3, sheet=False, trim=False), (0, 0, 6.95)), lit(turn([(4.5, 7.6), (4.5, 10.0)], 20, C(WHITE))), ring(4.5, 10.0, .4, .25, 20)]
    L += [round_win(4.52, 8.35, i * 30, .9, 1.4, glass='warm', n=3, bars=(0, 0), f=.14, stained=STAIN) for i in range(12)]
    for i in range(n):
        q = i / n * 360
        if i != 0: L.append(at(at(win(1.7, 4.0, stained=STAIN, bars=(0, 0), kind='point', n=4, f=.2, seed=i), (0, -4.6 * math.cos(math.pi / 8), 1.7)), (0, 0, 0), (0, 0, q)))
    L += [at(great_door(2.2, 3.8, '#2f9fae', .34), (0, -4.6 * math.cos(math.pi / 8), .75))]
    dome = [(1.0, 0), (1.035, .16), (1.0, .38), (.88, .60), (.68, .80), (.42, .94), (.18, 1.0)][::-1]; L.append(at(bell(4.75, 5.3, dome, tile=1.0, fin=0, seed=4, trim=True), (0, 0, 10.15)))
    q_, l = profile(dome); v = np.linspace(.03, 1, 12); rr = np.interp(v, l, q_[:, 0]) * 4.75 + .14; zz = np.interp(v, l, q_[:, 1]) * 5.3 + 10.2
    for i in range(8): t = i / 8 * TAU + TAU / 16; d = V(math.cos(t), math.sin(t), 0); L.append(gold(sweep(d[None] * rr[:, None] + np.stack([zz * 0, zz * 0, zz], 1), .22, .16, d[None] * .8 + V(0, 0, .5))))
    L += [gold(at(turn([(1.05, 0), (1.15, .2), (.5, .5), (.35, .8), (.55, 1.0), (.2, 1.1)], 10), (0, 0, 15.4))), at(facets(needle(2.0, .48, 6, .42, .4, seed=5), glass([(0, '#ffb53a'), (1, '#fff3c0')], 2.0, var=.08), .05, .06, .02, sub=0), (0, 0, 16.3))]; return L, None
def spire():
    """a slender white tower, one of nine: each foot rounder than a reed, a balcony two thirds up, a great bell for a roof"""
    look(**CROWN); L = [tower(2.35, 19.0, 9.6, 'bell', rows=5, wins=3, wz=(2.4, 6.0, 9.6, 14.2, 16.4), a0=0, w=.75, wh=1.7, ringz=(5.0, 11.6), tile=.95, over=1.32, fin=2.4, gal=13.0, n=16, top=.80, seed=11, bars=(0, 1), lean_=(.0, .0))]; g = rng(3)
    for i in range(12): L.append(at(block((1.35, .4, .8), (0, -2.78, -.05), pick(g, ST['plinth']), (.97, .72), wob=.03, seed=i), (0, 0, 0), (0, 0, i * 30)))
    L += [at(door(1.3, 2.4, '#2f8fae', step=2, seed=3), (0, -2.72, .0)), at(fuse([round_body([(.85, 0), (.85, 3.0)], 10, WHITE), crisp(turn([(.04, -1.8), (.35, -1.2), (.7, -.5), (.95, -.1), (.95, .1), (.85, .2)], 10, C(first('trim'))), 40), at(bell(1.25, 2.6, 'bell', tile=.5, fin=.9, seed=2), (0, 0, 3.0)), round_win(.86, .9, 90, .5, 1.2, n=2, bars=(0, 0))]), (2.0, -.6, 8.0))]
    return L, None
def bell_tower():
    """square and light: an open belfry on slim pillars with a gold bell in it, under a high four-sided roof"""
    look(**CROWN); w = 5.6; L = [footing(w + .5, w + .5, 1.0, seed=3, size=1.3), wall_with(w, w, 16.6, .9, SKY, taper=.94, cuts=(3, 3, 6)), quoins(w + .1, w + .1, 3.2, 1.0, seed=4, sh=.8, size=.8)]; L += [band(w * (1 - .06 * q), w * (1 - .06 * q), .9 + 16.6 * q, .4, .16) for q in (.30, .64)]
    t = w * .94; L += [crisp(box((t + 1.4, t + 1.4, .6), .15, C(first('trim')), at_=(0, 0, 17.6)), 30), band(t + .5, t + .5, 17.1, .5, .16)]
    a, W = arcade(3, 1.18, 3.6, .46, .42, 4.4, 'round', SKY); k = t / W
    for q in range(4): L += [at(at(a, (0, -t / 2, 17.9), (0, 0, 0), (k, 1, 1)), (0, 0, 0), (0, 0, q * 90)), at(at(balus([(-t / 2 - .5, -t / 2 - .5, 17.9), (t / 2 + .5, -t / 2 - .5, 17.9)], .9, .55), (0, 0, 0)), (0, 0, 0), (0, 0, q * 90)), at(at(fuse([win(1.0, 2.2, kind='point', n=3, bars=(1, 2), seed=q)]), (0, -w / 2 * .975, 8.4)), (0, 0, 0), (0, 0, q * 90)), at(at(clock(1.15), (0, -w / 2 * .955, 13.4)), (0, 0, 0), (0, 0, q * 90))]
    L += [block((t - .5, t - .5, .12), (0, 0, 17.88), 'stone'), crisp(box((t + .5, t + .5, .4), .1, C(first('trim')), at_=(0, 0, 22.45)), 30), roof4(t, t, 7.6, 'bell', .75, 22.6, tile=1.05, fin=2.0, seed=6)]; L += [at(at(win(.8, 1.7, n=2, bars=(0, 1), seed=q), (0, -w / 2 * .99, 4.0)), (0, 0, 0), (0, 0, q * 90)) for q in (1, 2, 3)]
    B = gold(crisp(turn([(.0, 1.55), (.45, 1.5), (.62, 1.15), (.72, .6), (.95, .15), (1.08, 0), (.95, .0), (.6, .55), (.0, 1.3)][::-1], 14), 45)); L += [at(B, (0, 0, 19.3), (0, 0, 0), 1.05), block((t, .22, .26), (0, 0, 21.0), 'wood'), gold(ball((0, 0, 19.3), .22, n=6, m=4))]
    L += [at(door(1.6, 2.8, '#2f8fae', step=4, seed=3, wide=1.2), (0, -w / 2 - .05, .1)), vine([(2.4, -w / 2 - .03, 1.2), (2.2, -w / 2 - .03, 4), (2.6, -w / 2 - .03, 7.0)], 60, .4, .25, 4)]; return L, None
def clock(r):
    """a clock's face with gold hands, five to noon"""
    A = np.linspace(0, TAU, 17)[:-1]; o = np.stack([np.sin(A) * r, np.cos(A) * r], 1); f = pane(np.concatenate([o]), '#fff6e0', -.06, .35); L = [f, gold(frame(np.concatenate([o, o[:1]]), r * .14, .18), 'gold')]; L += [gold(at(block((.08, .06, r * .18), (0, -.09, r * .74)), (0, 0, 0), (0, i * 30, 0))) for i in range(12)] + [at(block((.10, .06, r * .72), (0, -.13, -.05), '#3f55c8'), (0, 0, 0), (0, -30, 0)), at(block((.14, .06, r * .48), (0, -.11, -.05), '#3f55c8'), (0, 0, 0), (0, -2, 0))]; return fuse(L)
def crown_hall():
    """the great hall under the crystal: a white front with a rose of glass, a door up five steps, buttresses like wings, and five spires, the middle one highest"""
    look(**CROWN); L = []; w, d, h = 17.0, 18.0, 15.0; F = -9.0; g = rng(4)
    L += [footing(w, d, 1.2, seed=1, size=1.9), wall_with(w, d, h - 1, 1, WHITE, cuts=(3, 3, 5))]; r, z = gable(w, d, 8.2, .9, .8, .7, 1.4, seed=2, tile=1.7, fin=2.4, thick=.14); L += [at(r, (0, 0, h)), at(gablewall(w, z, .5, WHITE, n=6), (0, F, h - .02)), at(gablewall(w, z, .5, WHITE, n=6), (0, -F, h - .02), (0, 0, 180))]
    # the front: door, rose, galleries of small arches
    L += [at(steps(8.0, 5, .2, .5, seed=3), (0, F - .1, 0)), block((8.0, .2, 1.0), (0, F - .08, 0), 'stone'), at(great_door(4.2, 6.6, '#2a8fae', .7), (0, F - .05, 1.0)), at(rose(3.0, 5, petals_=12), (0, F - .05, 13.0)), at(frieze(16.4, 8.65, -.05, 14, .7), (0, F, 0)), at(band(w, .4, 9.35, .4, .22), (0, F, 0)), at(zite_mark(2.6, .1, '#8ff5ea', .12), (0, F - .12, 17.2))]
    for sx in (1, -1):
        L += [at(win(1.5, 4.8, stained=STAIN, bars=(0, 0), kind='point', n=5, f=.26, seed=sx + 3), (sx * 5.0, F, 2.6)), at(win(1.0, 2.6, stained=STAIN, bars=(0, 0), kind='point', n=4, f=.2, seed=sx + 7), (sx * 5.6, F, 10.6))]
        L.append(tower(2.7, 23.0, 9.0, 'bell', c=(sx * 9.6, F + 2.2), rows=5, wins=4, wz=(2.6, 7.0, 11.4, 15.8, 19.4), a0=sx * 45, w=.9, wh=2.2, ringz=(5.6, 14.4), tile=1.5, over=1.34, fin=2.2, n=14, top=.86, seed=20 + sx, bars=(0, 1), skip=[(q, i) for q in range(5) for i in range(4) if math.sin(math.radians(sx * 45 + i * 90 + q * 45)) * sx < -.6]))
        L.append(tower(2.3, 17.5, 7.4, 'bell', c=(sx * 9.4, -F - 2.4), rows=4, wins=3, wz=(3, 7.4, 11.6, 15.0), a0=sx * 90, w=.85, wh=2.0, ringz=(9.6,), tile=1.6, over=1.34, fin=1.9, n=12, top=.86, seed=24 + sx, bars=(0, 0), skip=((0, 2), (1, 2))))
        # the side aisle and its flying bows
        L += [footing(3.6, 9.0, 1.0, c=(sx * 10.2, .4), seed=6 + sx, size=1.6), wall_with(3.6, 9.0, 6.0, 1, WHITE, c=(sx * 10.2, .4))]; S = lambda u, v, sx=sx: np.stack([sx * (8.4 + 4.4 * v), .4 - 5.0 + 10.0 * u, 10.2 - 3.3 * v ** .8 - .3 * np.sin(v * math.pi)], -1); L.append(shingle(S, 5, 9, seed=5)); u, v = np.meshgrid(np.linspace(0, 1, 3), np.linspace(0, 1, 5), indexing='ij'); q = cloth((S(u, v) - [0, 0, .15])[::sx], dusky(C(ST['roof'][0]), .4), .2); L.append(outside(crisp(q, 40))); L += [crisp(slab([(sx * 8.4, 6.8), (sx * 12.0, 6.8), (sx * 12.0, 7.0), (sx * 8.4, 10.0)], .3, .02, C(WHITE)), 30)]; L[-1].p[:, 1] += -3.9; L.append(at(L[-1], (0, 8.6, 0)))
        for i, y in enumerate((-2.6, .4, 3.4)): L += [at(win(1.2, 3.0, stained=STAIN, bars=(0, 0), kind='point', n=4, f=.18, seed=i + 11), (sx * 12.0, y, 2.4), (0, 0, 90 * sx)), at(win(1.2, 2.8, kind='point', bars=(1, 1), n=3, f=.18, seed=i + 14), (sx * w / 2, y, 10.9), (0, 0, 90 * sx))]
        for y in (-4.1, -1.1, 1.9, 4.9): L += [block((.9, .7, 9.4), (sx * 12.3, y, -1.5), 'trim', (.7, .85)), at(finial(1.5, .3, 'gold'), (sx * 12.3, y, 7.9)), sweep([(sx * 12.2, y, 7.4), (sx * 11.2, y, 9.6), (sx * 9.8, y, 11.2), (sx * 8.4, y, 12.0)], .45, .6, (0, 0, 1), 'trim')]
    # the middle spire
    a8 = (np.arange(8) + .5) / 8 * TAU; b = lambda r, z: [(math.cos(q) * r, math.sin(q) * r + 1.5, z) for q in a8]; s = lit(crisp(loft([b(4.2, 17), b(4.1, 27.5)], C(WHITE)), 30)); L += [s, crisp(loft([b(4.1, 21.6), b(4.6, 21.9), b(4.6, 22.3), b(4.1, 22.5)], C(first('trim'))), 30), crisp(loft([b(4.0, 27.0), b(5.2, 28.0), b(5.2, 28.5), b(4.0, 28.6)], C(first('trim'))), 30)]
    for i in range(8): L.append(at(at(win(1.3, 3.6, stained=STAIN if i % 2 == 0 else None, bars=(0, 0) if i % 2 == 0 else (1, 1), kind='point', n=4, f=.2, seed=i, sill=False), (0, -4.15 * math.cos(math.pi / 8), 23.0)), (0, 1.5, 0), (0, 0, i * 45)))
    L += [at(bell(5.9, 13.0, 'bell', tile=1.35, fin=2.9, seed=8, finr=.34, thick=.12), (0, 1.5, 28.4))]
    for i in range(4): t = (i + .5) / 4 * TAU; L.append(at(fuse([round_body([(.7, 0), (.7, 2.8)], 8, WHITE), at(bell(1.15, 2.8, 'bell', tile=1.1, fin=.8, seed=i, sheet=False), (0, 0, 2.8))]), (math.cos(t) * 4.7, math.sin(t) * 4.7 + 1.5, 27.4)))
    L += [at(win(1.6, 5.0, stained=STAIN, bars=(0, 0), kind='point', n=5, f=.26, seed=30 + i), (x, -F, zz), (0, 0, 180)) for i, (x, zz) in enumerate(((-4.6, 3), (0, 3), (4.6, 3)))] + [at(rose(2.0, 9), (0, -F + .05, 13), (0, 0, 180))]; c = []
    for sx in (1, -1): r_, q = drape(1.5, 6.4, 4 + sx, emblem=-1); L.append(at(r_, (sx * 3.35, F - .5, 8.3))); c.append(at(q, (sx * 3.35, F - .5, 8.3)))
    return L, c
def pavilion():
    look(**CROWN); L = [crisp(turn([(3.1, -1.5), (3.1, .18), (2.8, .18), (2.8, .38), (0, .39)], 16, C(ST['stone'][0])), 30)]
    for i in range(8):
        q = (i + .5) / 8 * TAU; L.append(crisp(at(turn([(.24, 0), (.24, .25), (.14, .35), (.12, 1.9), (.24, 2.3), (.24, 2.45)], 7, C(first('trim'))), (math.cos(q) * 2.45, math.sin(q) * 2.45, .38)), 40))
        if i not in (1, 5): a, b = [(math.cos((i + k) / 8 * TAU) * 2.45, math.sin((i + k) / 8 * TAU) * 2.45, .38) for k in (.55, 1.45)]; L.append(balus([a, b], .75, .4, False))
    L += [crisp(turn([(2.1, 2.75), (2.65, 2.75), (2.75, 2.9), (2.75, 3.1), (2.1, 3.1)], 16, C(first('trim'))), 35), at(bell(3.2, 2.5, 'tulip', tile=.65, fin=1.0, seed=2), (0, 0, 3.05)), at(lantern((0, 0, 3.0), 1.4), (0, 0, 0))]; L += [hang((math.cos(q) * 2.75, math.sin(q) * 2.75, 3.05), 1.0, .32, 22, i) for i, q in enumerate(np.arange(8) / 8 * TAU + .2)]; return L, None
def glasshouse():
    """gold ribs and pale glass, bent like a bell jar; inside flowers that shine"""
    look(**CROWN); w, d = 9.6, 5.8; L = [block((w + .7, d + .7, 2.0), (0, 0, -1.5), 'stone'), block((w - .3, d - .3, .1), (0, 0, .48), '#8a5c6c')]; 
    A = np.linspace(0, math.pi, 9); P = [(-d / 2 + .05, .5)] + [(-math.cos(t) * (d / 2 - .05), 2.4 + math.sin(t) * 2.4 + .25 * math.exp(-((t - math.pi / 2) / .25) ** 2)) for t in A] + [(d / 2 - .05, .5)]; X = np.linspace(-w / 2, w / 2, 8); g = rng(5)
    for x in X: L.append(gold(sweep([(x, y, z) for y, z in P], .12, .14, (1, 0, 0)), 'gold'))
    for y, z in P[1:-1:2]: L.append(gold(bar((-w / 2, y, z), (w / 2, y, z), .09, .09, up=(0, 0, 1))))
    for sx in (1, -1):
        for k in range(1, len(P) - 2):
            (y0, z0), (y1, z1) = P[k], P[k + 1]; m = 3
            for q in range(m):
                a0, a1, b0, b1 = [lerp(.5, t, u) for t in (z0, z1) for u in (q / m, (q + 1) / m)]; x = sx * w / 2; f = Skin(np.array([(x, y0, a0), (x, y1, b0), (x, y1, b1), (x, y0, a1)]), [(0, 1, 2), (0, 2, 3)] if sx > 0 else [(0, 2, 1), (0, 3, 2)]); f.normals(); f.paint(C(('#8fdcf6', '#b4ecff', '#a4dcff')[(k + q + (sx > 0)) % 3])); f.a[:] = .7; L.append(f)
        L += [gold(bar((sx * (w / 2 + .03), y, .5), (sx * (w / 2 + .03), y, z), .10)) for y, z in P[2:-2]] + [gold(sweep([(sx * (w / 2 + .03), y, lerp(.5, z, u)) for y, z in P[1:-1]], .08, .08, (1, 0, 0))) for u in (1 / 3, 2 / 3)]
    # what grows inside, close beneath the glass so that it shows: panes only on the back half and the lower sides
    for i in range(7):
        for j in range(10):
            if (i + j) % 4 == 0: x0, x1 = X[i] + .06, X[i + 1] - .06; (y0, z0), (y1, z1) = P[j], P[j + 1]; s = Skin(np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]), [(0, 1, 2), (0, 2, 3)]); s = outside_out(s); s.paint(C('#c8f4ff')); s.a[:] = .55; L.append(s)
    cols = ('#ff7fc8', '#8a7aff', '#ffd84a', '#5fe8ff', '#ff8a6a')
    for i in range(16): x = -w / 2 + .7 + (i % 8) * 1.17; y = (-1.6 if i < 8 else 1.6) + g.uniform(-.3, .3); h = g.uniform(1.2, 2.3); f = petals(6, .55, .36, cols[i % 5], 40, '#fff0a0', None, .3, seed=i, a=.18); L += [at(flower(h, f, .15, 30, 8, 'leaf', .035, 3, i), (x, y, .5), (0, 0, g.uniform(-60, 60)))]
    L += [tufts([(x, y, .5) for x in np.linspace(-4.2, 4.2, 10) for y in (-1.7, 0.9, 1.7)], 44, .9, .14, seed=3, spread=.5), at(fuse([trunk([(0, 0, 0), (.1, 0, 1.4), (-.1, 0, 2.2)], [.2, .14, .1], 6, seed=3, sink=.1), tint(crown([(0, 0, 2.7, .95), (.7, .2, 2.3, .6), (-.7, -.1, 2.4, .6)], ('#c65a9c', 'pink', '#ffd0e2'), 130, .36, 4, sides=6, round_=False), .6)]), (0, .3, .5))]
    L += [at(fuse([gold(frame(archline(1.4, 2.5, 5), .16, .3)), at(win(1.4, 2.5, 'blue', bars=(1, 2), sill=False, a=.45), (0, 0, 0))]), (0, -d / 2 - .1, .5)), at(steps(2.2, 2, .25, .4), (0, -d / 2 - .35, 0)), gold(bar((-w / 2, 0, P[5][1] + .1), (w / 2, 0, P[5][1] + .1), .22, .22, up=(0, 0, 1)))] + [at(finial(1.5, .2), (sx * w / 2, 0, P[5][1] + .1)) for sx in (1, -1)] + [at(finial(2.0, .26), (0, 0, P[5][1] + .1))]; return L, None
def outside_out(s): n = np.cross(s.p[1] - s.p[0], s.p[2] - s.p[0]); s.f = s.f if n @ (s.p.mean(0) - V(s.p[:, 0].mean(), 0, 2.0)) > 0 else s.f[:, ::-1]; s.normals(); return s
def tint(s, a): s.a = np.minimum(s.a, a); return s
ALL = 'wall wall_tower gate bridge market_hall smithy mages_tower warriors_hall inn stables temple spire bell_tower crown_hall pavilion glasshouse'.split()
def make(n): L, c = globals()[n](); done(T + n, L, c)
