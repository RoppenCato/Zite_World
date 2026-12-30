"""Saffra Oasis: warm white walls, bands of lapis tile with stars, melon domes in coral, lapis and cream, keel arches, striped sails for shade."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stones import *
from anvilrest import coals, flame
SAFF = dict(wall='#f6d8ae', stone=('#ecd0a2', '#e4c290', '#f2dcb4'), trim='#ffecd0', roof=('#ff7f5c', '#ff9470', '#f26e4e'), wood='#a8683c', leaf='#2a5fd0', glass='#ffc25a', metal='gold', green=('#3f9a5a', '#5fbf62', '#a2dc6a'), bloom=('#ff5f9a', '#ff8fb8', '#ffb060'), cloth=('#ff7f5c', '#fff2dc'), under='#c89a86', plinth=('#e0bd8c', '#e8caa0', '#d8b080'))
CORAL, LAPIS, TURQ, SAF, CREAM, PLUM = '#ff7a58', '#2456c8', '#1fc0b6', '#ffb02e', '#fff0d6', '#b0407c'
def keel(w, h, n=5, spread=.94, rise=1.25):
    """a keel arch: drawn in a little at its foot, a point like a ship's keel"""
    r = w / 2; s = h - r * rise; a = [(-r * (1 - t ** 1.7), s + (h - s) * ((1 - (1 - t) ** 1.7) * .86 + .14 * t ** 7)) for t in np.linspace(0, 1, n)]; return np.array([(-r * spread, 0), (-r * spread, s * .82)] + a + [(-x, z) for x, z in a[-2::-1]] + [(r * spread, s * .82), (r * spread, 0)])
def flat_(o, col, y=-.03, a=1.0):
    """a flat figure [(x, z)] on the wall y = 0, facing -y"""
    o = np.asarray(o, float); m = o.mean(0); p = np.concatenate([[m], o]); n = len(o); s = Skin(np.stack([p[:, 0], p[:, 0] * 0 + y, p[:, 1]], 1), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]); T = s.p[s.f]; f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1] > 0; s.f[f] = s.f[f][:, ::-1]; s.paint(C(col)); s.n = np.tile(V(0, -1.0, 0), (n + 1, 1)); s.a[:] = a; return s
def star8(r, col=CREAM, c=(0, 0), k=.62, n=8, y=-.05, turn_=0): return flat_([(c[0] + r * (1 if i % 2 == 0 else k) * math.sin(i / n * math.pi + turn_), c[1] + r * (1 if i % 2 == 0 else k) * math.cos(i / n * math.pi + turn_)) for i in range(n * 2)], col, y)
def loz(w, h, col, c=(0, 0), y=-.05): return flat_([(c[0] - w / 2, c[1]), (c[0], c[1] + h / 2), (c[0] + w / 2, c[1]), (c[0], c[1] - h / 2)], col, y)
def mosaic(w, h, n, seed=0, base=LAPIS, d=.10):
    """a band of tile on the wall y = 0, foot at z 0: stars and lozenges by turns, gold at its edges"""
    L = [block((w, d, h), (0, -d / 2 + .02, 0), base), block((w, d + .05, h * .10), (0, -d / 2 + .02, 0), 'gold'), block((w, d + .05, h * .10), (0, -d / 2 + .02, h * .90), 'gold')]
    for i in range(n): x = ((i + .5) / n - .5) * w; L += [star8(h * .34, CREAM, (x, h / 2), y=-d - .01), loz(h * .20, h * .20, CORAL, (x, h / 2), -d - .025)] if (i + seed) % 2 == 0 else [loz(h * .42, h * .62, TURQ, (x, h / 2), -d - .01), loz(h * .18, h * .28, SAF, (x, h / 2), -d - .025)]
    return fuse(L)
_DOME = dict(onion=[(.94, -.02), (1.04, .14), (1.06, .30), (.96, .50), (.72, .69), (.40, .84), (.14, .95), (0, 1.04)], half=[(1.0, -.02), (1.0, .22), (.92, .46), (.74, .68), (.46, .86), (.18, .97), (0, 1.02)], bud=[(.88, -.02), (1.0, .16), (1.0, .30), (.84, .48), (.52, .66), (.24, .80), (.08, .92), (0, 1.0)])
def melon(r, h, n=10, cols=(CORAL, CREAM), kind='onion', deep=.10, rib=None, fin=1.0, z=0.0, a=1.0, turn_=0.0):
    """a dome in n ribs like a melon, colours by turns, a gold point"""
    P = _DOME[kind]; L = []
    for i in range(n):
        A = [(i + q) / n * TAU + math.radians(turn_) for q in (0, .5, 1)]; k = [1 - deep, 1, 1 - deep]; p = np.array([[(math.cos(b) * r * rr * kk, math.sin(b) * r * rr * kk, z + h * zz) for b, kk in zip(A, k)] for rr, zz in P]); m = len(P); f = [t for j in range(m - 1) for q in range(2) for o in (j * 3 + q,) for t in ((o, o + 1, o + 4), (o, o + 4, o + 3))]; s = Skin(p.reshape(-1, 3), f); s.f = s.f if s.normals()[4] @ (s.p[4] * [1, 1, 0]) > 0 else s.f[:, ::-1]; s.n = None; s.normals(); c = C(cols[i % len(cols)]); t = np.tile([.0, 1.0, .0], m); s.c = mix(np.broadcast_to(dusky(c, .35), s.p.shape), np.broadcast_to(sunny(c, .45), s.p.shape), t * .8 + .2 * np.repeat(np.linspace(0, 1, m), 3)); L.append(s)
        if rib: L.append(sweep([(math.cos(A[0]) * r * rr * (1 - deep), math.sin(A[0]) * r * rr * (1 - deep), z + h * zz) for rr, zz in P[:-1]], .10 * r ** .5, .07 * r ** .5, (math.cos(A[0]), math.sin(A[0]), .5), col=rib))
    L += [gilt(shape_(turn([(r * .98, z - .16), (r * 1.10, z - .10), (r * 1.10, z + .02), (r * .96, z + .06)], n * 2)))]
    if fin: L.append(gilt(shape_(turn([(.05, z + h * .96), (.17, z + h * .96 + .16 * fin), (.05, z + h * .96 + .34 * fin), (.11, z + h * .96 + .46 * fin), (.03, z + h * .96 + .60 * fin), (0, z + h * .96 + 1.05 * fin)], 7))))
    s = fuse(L); s.a = np.minimum(s.a, a); return s
def shape_(s): return outside(crisp(s, 40))
def kwin(w=.9, h=1.5, col=LAPIS, seed=0, f=.13, sill=True, lat=True, glass='warm'):
    o = keel(w, h, 4); L = [frame(o, f, .13, col), frame(keel(w + f * 2, h + f * 1.6, 4), .06, .08, 'gold'), pane(o, glass, -.05)]; z1 = h - w * .6
    if lat: L += [bar((-w * .45, -.08, .04 + k * z1 * .5), (w * .45, -.08, z1 * .5 + k * z1 * .5), .045, .04, 'wood') for k in (0, 1)] + [bar((w * .45, -.09, .04 + k * z1 * .5), (-w * .45, -.09, z1 * .5 + k * z1 * .5), .045, .04, 'wood') for k in (0, 1)]
    if sill: L.append(block((w + f * 2 + .2, .32, .13), (0, -.13, -.13), 'trim'))
    return fuse(L)
def kdoor(w=1.5, h=2.6, col=LAPIS, step=1, seed=0, big=1.0, mos=True, lamp=True):
    """a door under a keel arch in a raised field of tile"""
    o = keel(w, h, 5); c = C(col); W, H = w + .95 * big, h + .62 * big; q = pane(o, 'dark', -.10, 1.0); q.c[:] = dusky(c, .6); g = rng(seed); L = [block((W, .22, H), (0, -.03, 0), 'trim'), q, at(frame(o, .15 * big, .12, 'gold'), (0, -.10, 0))]
    if mos:
        for sg in (1, -1): L += [star8(.20 * big, LAPIS, (sg * (W / 2 - .30 * big), H - .32 * big), y=-.155), loz(.13 * big, .13 * big, SAF, (sg * (W / 2 - .30 * big), H - .32 * big), -.17)] + [loz(.15 * big, .26 * big, (TURQ, CORAL)[k % 2], (sg * (W / 2 - .17 * big), .35 * big + k * .42 * big), -.155) for k in range(int((h * .62) / (.42 * big)))]
    for sg in (1, -1): L.append(block((w * .44, .08, h - w * .62), (sg * w * .235, -.13, .02), tone(c, 1.0 + .05 * sg))); L += [gilt(ball((sg * w * .235 + dx * w, -.18, z), .045 * big, n=5, m=3)) for dx in (-.12, .12) for z in (h * .16, h * .34, h * .50)]
    L += [gilt(at(hoop(.10 * big, .04, .04, 9, 'gold', 1), (sg * w * .08, -.20, h * .40), (90, 0, 0))) for sg in (1, -1)]
    Q = [at(fuse(L), (0, 0, step * .2))] + ([at(steps(W + .3, step, seed=seed), (0, -.02, 0))] if step else [])
    if lamp: Q.append(glow_lamp((W / 2 + .30, -.42, h * .95 + step * .2), 1.0, .42))
    return fuse(Q)
def glow_lamp(p, k=1.0, arm=0.0, col=('#ff9a1e', '#f0552e', '#12a8c8')):
    """a lamp of coloured glass in gold, hanging from p"""
    q = turn([(.03, -.62), (.12, -.50), (.17, -.34), (.12, -.16), (.05, -.10)], 8, C(col[0])); i = np.round(np.arctan2(q.p[:, 1], q.p[:, 0]) / TAU * 8).astype(int) % 3; q.c = np.array([C(c) for c in col])[i]; q.a[:] = .16; L = [q, gilt(shape_(turn([(.0, -.72), (.06, -.62), (.0, -.60)], 6))), gilt(shape_(turn([(.15, -.14), (.05, -.04), (0, .02)], 8))), gilt(shape_(turn([(.185, -.37), (.20, -.34), (.185, -.31)], 8)))]
    if arm: L.append(gilt(sweep([(0, arm / k, -.12), (0, arm / k * .7, .10), (0, 0, .03)], .05, .05, (1, 0, 0), col='gold')))
    return at(fuse(L), p, (0, 0, 0), k)
def merlons(w, n, h=.62, t=.34):
    """a parapet's stepped teeth along x, on the line y = 0, foot z 0"""
    e = w / n; return fuse([q for i in range(n) for x in (((i + .5) / n - .5) * w,) for q in (block((e * .74, t, h * .5), (x, 0, 0), 'trim'), block((e * .40, t, h * .52), (x, 0, h * .48), 'trim', (.55, .9)))])
def parapet(w, d, z, n=6, h=.62):
    L = [block((w + .24, d + .24, .30), (0, 0, z - .06), 'trim')]
    for q, l, o in ((0, w, d), (180, w, d), (90, d, w), (-90, d, w)): L.append(at(at(merlons(l, n, h), (0, -o / 2 + .10, z + .22)), (0, 0, 0), (0, 0, q)))
    return fuse(L)
def sail(c, cols=(CORAL, CREAM), n=6, m=7, sag=.6, seed=0, lift=0.0):
    """a striped sail between four corners [front left, front right, back right, back left], sagging: cloth"""
    c = np.array(c, float); L = []; U, W = np.linspace(0, 1, n + 1), np.linspace(0, 1, m); pt = lambda u, v: (c[0] * (1 - u) + c[1] * u) * (1 - v) + (c[3] * (1 - u) + c[2] * u) * v - V(0, 0, 1) * (sag * math.sin(math.pi * u) * math.sin(math.pi * v) + sag * .30 * (math.sin(math.pi * u) + math.sin(math.pi * v)) * .5)
    for i in range(n):
        u0, u1 = U[i], U[i + 1]; net = np.array([[pt(u, v) for v in W] for u in (u0, u1)]); s = cloth(net, cols[i % len(cols)], .025); w = np.array([[math.sin(math.pi * u) * math.sin(math.pi * v) * .55 for v in W] for u in (u0, u1)]).ravel(); s.w = np.concatenate([w, w]); s.k[:] = (seed * .31) % 1; L.append(s)
    return fuse(L)
def chhatri(r, h, n=6, cols=(CORAL, CREAM), dome=1.35, kind='onion', fin=.8, light=False):
    """a little open pavilion on a roof: n slim pillars, a melon dome"""
    L = [shape_(turn([(r * 1.12, -.1), (r * 1.12, .16), (r * 1.0, .16), (0, .17)], n * 2, C(ST['trim']))), shape_(turn([(r * .86, h - .28), (r * 1.08, h - .12), (r * 1.16, h), (0, h + .01)], n * 2, C(ST['trim'])))]
    for i in range(n): a = (i + .5) / n * TAU; L.append(shape_(at(turn([(.13, .1), (.08, .3), (.075, h * .74), (.15, h - .22)], 5, C(first('trim'))), (math.cos(a) * r * .86, math.sin(a) * r * .86, 0))))
    L.append(melon(r * .98, r * dome, 8, cols, kind, z=h + .14, fin=fin))
    if light: b = ball((0, 0, h * .5), .22 * r + .1, '#ffb43a', 8, 6); b.a[:] = .04; L.append(b)
    return fuse(L)
def pot(h, r, col=CORAL, band_=LAPIS, p=(0, 0, 0), n=10, lid=False):
    P = [(r * .55, 0), (r * .92, h * .28), (r, h * .50), (r * .72, h * .76), (r * .42, h * .86), (r * .60, h), (r * .44, h * .97), (r * .36, h * .80)]; s = shape_(turn(P, n, C(col))); z = s.p[:, 2] / h; dye(s, sunny(C(col), .8), ss(.6, .1, np.abs(z - .55)) * .3); L = [s, shape_(turn([(r * .99, h * .40), (r * 1.03, h * .50), (r * .93, h * .60)], n, C(band_)))]
    return at(fuse(L), p)
def cone_heap(r, h, col, p): s = turn([(r, 0), (r * .62, h * .45), (0, h)], 9, C(col)); s.c = mix(np.broadcast_to(dusky(C(col), .3), s.p.shape), np.broadcast_to(sunny(C(col), .8), s.p.shape), np.clip(s.p[:, 2] / h, 0, 1)); return at(s, p)
def rug(w, l, cols=(PLUM, SAF, LAPIS), seed=0, fringe=True):
    """a carpet lying flat: borders, a star in the middle, a fringe"""
    L = [block((w, l, .035), (0, 0, 0), cols[0])]; up = lambda s, z: at(s, (0, 0, z), (-90, 0, 0)); fr = lambda k, c, z: up(flat_([(-w * k, -l * k), (-w * k, l * k), (w * k, l * k), (w * k, -l * k)], c, 0), z); L += [fr(.44, cols[1], .040), fr(.40, cols[2], .045), fr(.33, cols[0], .050), up(star8(min(w, l) * .24, cols[1], y=0), .056), up(star8(min(w, l) * .13, cols[2], y=0), .062)]
    if fringe: L += [block((.06, .16, .02), (((i + .5) / 9 - .5) * w, sy * (l / 2 + .06), .005), CREAM) for i in range(9) for sy in (1, -1)]
    return fuse(L)
def cushion(r, col, p, h=.30, seed=0): s = ball((0, 0, h * .55), (r, r, h * .55), col, 10, 6); i = np.round(np.arctan2(s.p[:, 1], s.p[:, 0]) / TAU * 10).astype(int) % 2; dye(s, sunny(C(col), 1.0), i * .4); return at(fuse([s, gilt(ball((0, 0, h * 1.06), .05, n=5, m=3))]), p, (0, 0, seed * 40))
def camel(k=1.0):
    """a camel's neck and head looking out to -y from the nought, half asleep, a tassel at its ear"""
    c, l = C('#d9a05e'), C('#f0c78c'); L = [shape_(pipe([(0, .5, -.25), (0, -.05, -.10), (0, -.42, .28), (0, -.52, .80)], [.24, .22, .17, .15], 8, 6, c)), shape_(ball((0, -.66, .95), (.19, .27, .17), c, 9, 6)), shape_(ball((0, -.98, .84), (.155, .22, .125), l, 9, 6)), shape_(ball((0, -1.10, .76), (.12, .13, .07), l, 8, 5)), shape_(ball((0, -.58, 1.10), (.12, .13, .09), '#a8683c', 7, 5))]
    for sg in (1, -1): L += [ball((sg * .155, -.72, 1.0), (.05, .062, .055), 'ink', 7, 5), ball((sg * .16, -.725, 1.025), (.066, .078, .052), c, 7, 4), at(leaf(.20, .11, '#c08a4c', .1, .3, 3), (sg * .13, -.50, 1.06), (30, 0, sg * 130)), ball((sg * .045, -1.185, .86), (.018, .012, .012), 'ink', 4, 3)] + [bar((sg * .19, -.76 + j * .045, 1.02), (sg * .26, -.80 + j * .05, 1.00), .014, .014, 'ink') for j in range(3)]
    L += [bar((-.10, -1.19, .775), (.11, -1.17, .80), .016, .02, '#8a5a34'), gilt(at(hoop(.165, .03, .04, 10, 'gold', 1), (0, -.90, .87), (70, 0, 0))), at(turn([(.0, 0), (.05, .03), (.06, .16), (0, .17)], 6, C(CORAL)), (.19, -.54, .74))]; return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def cat(col='#f0a04a'):
    c = C(col); L = [ball((0, 0, .09), (.21, .16, .10), c, 9, 6), ball((.17, -.08, .13), (.085, .08, .075), c, 8, 5), pipe([(-.18, .04, .07), (-.16, -.14, .06), (.04, -.19, .05), (.16, -.17, .05)], [.035, .035, .03, .025], 5, 6, c)]; L += [crisp(at(turn([(.030, 0), (0, .06)], 4, c), (.17 + dx, -.07, .18)), 30) for dx in (-.045, .045)] + [bar((.24, -.10 + dy, .135), (.245, -.12 + dy, .13), .012, .01, 'ink') for dy in (0, .05)]; return fuse(L)
# ---------------------------------------------------------------- houses
def core(w, d, h, z=0.0, taper=.96, c=(0, 0)): s = lit(crisp(at(box((w, d, h), .28, C(first('wall')), (2, 2, 2), top=taper), (c[0], c[1], z + h / 2)), 40)); return s
def beams(w, y, z, n=6): return fuse([shape_(at(turn([(.10, 0), (.10, .5)], 6, C(ST['wood'])), (((i + .5) / n - .5) * w, y, z), (90, 0, 0))) for i in range(n)])
def side_wins_(w, d, L_, z, big=(.9, 1.5)): return [at(at(kwin(*big, seed=i), (dx, -w / 2 - .0, z)), (0, 0, 0), (0, 0, sg * 90)) for sg in (1, -1) for i, dx in enumerate(L_)]
def dome_house_a():
    """a great coral dome on a drum of windows, a parapet of teeth, a tiled band; on the roof a small lapis dome keeps watch"""
    look(**SAFF); L = [footing(7.9, 7.9, .5, 1.5, seed=1, size=1.4), core(7.7, 7.7, 4.0), parapet(7.4, 7.4, 3.95, 6)]
    for q in range(4): L.append(at(at(mosaic(6.6, .46, 9, q), (0, -3.74, 3.28)), (0, 0, 0), (0, 0, q * 90)))
    L += [lit(shape_(turn([(2.75, 3.9), (2.75, 5.35), (2.95, 5.5), (2.95, 5.65), (0, 5.66)], 20, C(ST['wall']))))] + [at(at(kwin(.52, .85, sill=False, lat=False, f=.10), (0, -2.74, 4.38)), (0, 0, 0), (0, 0, i * 36 + 18)) for i in range(10)] + [melon(2.72, 2.75, 12, (CORAL, '#ffb091'), 'onion', z=5.72, fin=1.0)]
    L += [at(chhatri(.72, 1.35, 5, (LAPIS, '#5f9af0'), 1.4, fin=.5), (2.85, -2.75, 4.25)), at(kdoor(1.5, 2.5, LAPIS, 1, 1), (0, -3.80, 0))] + [at(kwin(1.0, 1.6, seed=i), (x, -3.82, 1.25)) for i, x in enumerate((-2.45, 2.5))]
    L += [at(q, (0, 0, 0)) for q in side_wins_(7.66, 7.7, (-1.7, 1.7), 1.3)] + [at(kwin(1.0, 1.6), (x, 3.82, 1.25), (0, 0, 180)) for x in (-1.7, 1.7)]
    L += [pot(.95, .34, '#e07a50', TURQ, (-1.75, -4.05, 0)), at(bush([(0, 0, .2, .36, .36, .34)], 40, .24, 4, ('#ff5f9a',), .6), (-1.75, -4.05, .95)), vine([(3.55, -3.92, .1), (3.6, -3.88, 1.6), (3.35, -3.86, 2.8), (2.2, -3.95, 3.45)], 70, .30, .22, 5, share=.6, bloom=('#ff4f92', '#ff7fb0', '#ffb0cc'))]; return L, None
def dome_house_b():
    """a low house and a high room on it, a striped sail over the terrace; out of the upper window looks a camel"""
    look(**SAFF); L = [footing(7.9, 7.9, .5, 1.5, seed=2, size=1.4), core(7.7, 7.7, 3.7), parapet(7.4, 7.4, 3.65, 6, .5)]; w2 = (1.75, 1.3)
    for q in range(4): L.append(at(at(mosaic(6.6, .40, 9, q + 1, TURQ), (0, -3.75, 3.08)), (0, 0, 0), (0, 0, q * 90)))
    L += [core(3.9, 4.6, 2.75, 3.6, .97, w2), at(parapet(3.7, 4.4, 6.3, 4, .45), (w2[0], w2[1], 0)), at(melon(1.45, 1.55, 10, (LAPIS, CREAM), 'onion', z=0, fin=.8), (w2[0], w2[1], 6.62))]
    L += [at(chhatri(.95, 1.7, 6, (SAF, CREAM), 1.3, fin=.6), (-2.6, 2.4, 3.9)), at(kdoor(1.5, 2.45, CORAL, 1, 2), (-1.6, -3.80, 0)), at(kwin(1.1, 1.6), (1.6, -3.82, 1.2))]
    o = keel(1.35, 1.75, 5); q = pane(o, 'dark', -.02, 1.0); q.c[:] = C('#5a3a6a'); L += [at(fuse([q, frame(o, .16, .16, LAPIS), frame(keel(1.67, 2.0, 5), .07, .10, 'gold'), block((1.9, .5, .15), (0, -.2, -.15), 'trim')]), (w2[0], w2[1] - 2.27, 4.05)), at(camel(1.0), (w2[0], w2[1] - 2.32, 4.55))]
    L += side_wins_(7.66, 7.7, (-1.7, 1.7), 1.2, (.9, 1.45)) + [at(kwin(1.0, 1.5), (x, 3.82, 1.2), (0, 0, 180)) for x in (-1.7, 1.7)] + [at(kwin(.8, 1.2, sill=False), (w2[0] + 1.93, w2[1], 4.5), (0, 0, 90))]
    P = [(-3.2, -3.1, 6.0), (.0, -3.1, 5.9), (.0, .6, 6.35), (-3.2, .6, 6.2)]; L += [bar((x, y, 3.8), (x, y, z + .06), .10, .10, 'wood') for x, y, z in P[:2] + P[3:]]; c = [sail(P, (CORAL, CREAM), 6, 6, .45, 1)]
    r = rug(1.25, 2.1, (PLUM, SAF, LAPIS)); r = at(r, (0, 0, 0), (90, 0, 0)); L += [at(r, (-3.0 + .7, -3.90, 2.75))] if 0 else [at(cushion(.42, SAF, (0, 0, 0)), (-2.3, -2.2, 3.85)), at(cushion(.42, PLUM, (0, 0, 0)), (-1.3, -2.4, 3.85)), at(cushion(.38, TURQ, (0, 0, 0)), (-1.8, -1.2, 3.85))]; L += [pot(1.0, .36, LAPIS, SAF, (3.45, -4.1, 0)), pot(.7, .28, CORAL, CREAM, (2.85, -4.2, 0))]; return L, c
def dome_house_c():
    """three beehives grown together, white and gold and coral, a round door; the lowest one has grass and flowers for a hat"""
    look(**SAFF); g = rng(3); L = [shape_(turn([(4.0, -1.5), (4.0, .08), (3.93, .14), (0, .14)], 24, C(ST['plinth'][0])))]; B = lambda r, h, c, k: at(k, (c[0], c[1], 0))
    A = [(2.45, 3.0, (-1.15, -.55), (CREAM, '#ffe0b0'), 2.9), (1.85, 2.4, (1.75, .65), (CORAL, '#ff9f7c'), 2.2), (1.5, 1.8, (.65, -2.0), (LAPIS, '#4f86e8'), 1.7)]
    L += [lit(shape_(at(turn([(2.72, 0), (2.68, 1.6), (2.52, 3.0)], 18, C(ST['wall'])), (-1.15, -.75, 0)))), lit(shape_(at(turn([(2.05, 0), (2.0, 1.4), (1.9, 2.5)], 16, C(ST['wall'])), (1.95, .85, 0)))), lit(shape_(at(turn([(1.7, 0), (1.66, 1.2), (1.55, 2.1)], 14, C(ST['wall'])), (1.85, -2.15, 0)))), lit(shape_(at(turn([(1.95, 0), (1.9, 1.4), (1.8, 2.3)], 14, C(ST['wall'])), (-1.6, 2.0, 0))))]
    L += [at(melon(2.58, 2.75, 14, (CREAM, '#ffd79a'), 'half', z=3.1, fin=.9), (-1.15, -.75, 0)), at(melon(1.95, 2.0, 12, (CORAL, '#ff9f7c'), 'onion', z=2.6, fin=.8), (1.95, .85, 0)), at(melon(1.6, 1.55, 10, (LAPIS, '#4f86e8'), 'half', z=2.2, fin=.7), (1.85, -2.15, 0)), at(shape_(turn([(1.82, 2.2), (1.70, 2.7), (1.1, 3.2), (0, 3.4)], 14, C('#7ac86a'))), (-1.6, 2.0, 0)), at(bush([(math.cos(a) * r, math.sin(a) * r, 3.0 - r * .3, .5, .5, .24) for a, r in zip(np.arange(7) * .9, (1.2, 1.1, 1.25, 1.1, 1.2, .4, 1.1))], 70, .3, 5, ('#ff5f9a', '#ffd84a'), .6), (-1.6, 2.0, 0))]
    for (x, y), r, z, n, s_ in (((-1.15, -.75), 2.60, 2.55, 12, 0), ((1.95, .85), 1.98, 2.0, 10, 1), ((1.85, -2.15), 1.64, 1.68, 9, 0)):
        for i in range(n): b = i / n * 360; u = V(math.sin(math.radians(b)), -math.cos(math.radians(b)), 0); L.append(at(at(mosaic(TAU * r / n * .98, .34, 1, i + s_), (0, -r * math.cos(math.pi / n) - .02, z)), (x, y, 0), (0, 0, b)))
    L += [at(kdoor(1.45, 2.3, TURQ, 1, 3, .8), (-.55, -3.40, 0)), at(at(kwin(.8, 1.2), (0, -2.66, 1.0)), (-1.15, -.75, 0), (0, 0, -52)), at(at(kwin(.8, 1.2), (0, -1.68, .75)), (1.85, -2.15, 0), (0, 0, 20)), at(at(kwin(.75, 1.1), (0, -2.0, .95)), (1.95, .85, 0), (0, 0, 80)), at(at(kwin(.75, 1.1), (0, -1.90, .8)), (-1.6, 2.0, 0), (0, 0, 190)), at(at(kwin(.75, 1.1), (0, -2.0, .95)), (1.95, .85, 0), (0, 0, 160))]
    L += [pot(.8, .3, SAF, LAPIS, (.78, -3.52, .13)), pot(.55, .22, TURQ, CREAM, (1.12, -4.15, 0))]; return L, None
def palace():
    """the prince's house: a dome of cream and gold on a crown of windows, four open pavilions, a great keel arch of lapis and stars over the doors"""
    look(**SAFF); L = [footing(16.0, 12.0, .62, 1.8, seed=5, size=2.0), core(14.8, 10.6, 6.2, .5, .97), at(parapet(14.3, 10.1, 6.65, 8, .6), (0, 0, 0))]; F = -5.3
    L += [at(mosaic(14.0, .62, 15, 0), (0, F - .06, 5.7)), at(mosaic(14.0, .62, 15, 1), (0, -F + .06, 5.7), (0, 0, 180))] + [at(at(mosaic(9.8, .62, 11, 1), (0, -7.36, 5.7)), (0, 0, 0), (0, 0, q)) for q in (90, -90)]
    L += [lit(shape_(turn([(3.85, 6.7), (3.75, 8.4), (4.0, 8.55), (4.0, 8.75), (0, 8.76)], 24, C(ST['wall']))))] + [at(at(kwin(.62, 1.1, sill=False, lat=False, f=.10), (0, -3.80, 7.15)), (0, .4, 0), (0, 0, i * 30 + 15)) for i in range(12)]; L[-13].p[:, 1] += .4; L.append(at(melon(3.65, 3.7, 16, (CREAM, '#ffe2ae'), 'onion', z=8.82, rib='gold', fin=1.35), (0, .4, 0)))
    for sx in (1, -1): L += [at(chhatri(1.35, 2.0, 6, (CORAL, '#ffa888'), 1.35, fin=.8), (sx * 5.7, -3.4, 6.95)), at(chhatri(1.15, 1.8, 6, (LAPIS, '#5f94ee'), 1.35, fin=.7), (sx * 5.7, 3.5, 6.95))]
    I = F - 1.35; a = keel(3.5, 5.6, 7); L += [lit(at(wallarch_(6.2, 8.3, 1.75, a, 'wall'), (0, I, 0))), at(frame(a, .34, .18, 'gold'), (0, I, 0)), at(frame(keel(4.4, 6.4, 7), .40, .10, LAPIS), (0, I, 0)), at(mosaic(6.2, .60, 7, 0), (0, I, 7.55)), at(merlons(6.2, 6, .6), (0, I + .2, 8.3)), block((6.4, 1.9, .16), (0, I + .87, 8.22), 'trim')]
    L += [at(star8(.42, SAF, (sg * 2.35, 6.75), y=-.05), (0, I, 0)) for sg in (1, -1)] + [at(star8(.22, CORAL, (sg * 2.35, 6.75), y=-.07), (0, I, 0)) for sg in (1, -1)] + [at(mosaic(.62, .62, 1, k), (sg * 2.72, I, 1.0 + k * 1.15)) for sg in (1, -1) for k in range(4)]
    v = np.array([[(x, I + y, z) for y in (.05, 1.45)] for x, z in a[1:-1]]); L.append(outside(crisp(loft(np.concatenate([v, (v * [1.04, 1, 1.03])[:, ::-1]], 1), C('#3a74dc'), (True, True)), 40)))
    L += [at(kdoor(2.5, 4.0, LAPIS, 3, 5, 1.0, True, False), (0, F - .02, 0)), at(steps(5.6, 3, seed=4), (0, I - .02, 0)), glow_lamp((0, I + .7, 5.3), 2.0)] + [at(kwin(1.25, 2.7, seed=i, f=.18), (x, F + .02, 1.8)) for i, x in enumerate((-5.9, -3.95, 3.95, 5.9))] + [at(kwin(1.25, 2.7, seed=i, f=.18), (x, -F - .02, 1.8), (0, 0, 180)) for i, x in enumerate((-5.0, -1.7, 1.7, 5.0))] + side_wins_(14.7, 10.6, (-3.0, 0, 3.0), 1.8, (1.25, 2.7))
    for sg in (1, -1): L += [pot(1.35, .50, CORAL, LAPIS, (sg * 3.75, I + .35, 0)), at(fuse([trunk([(0, 0, 0), (.05, 0, .5), (0, 0, 1.0)], [.09, .07, .05], 5, sink=.1, seg=3), bush([(0, 0, 1.35, .62, .62, .55)], 70, .3, 5 + sg, ('#ffa02e', '#ff7f2e'), .4)]), (sg * 3.75, I + .35, 1.2))]
    return L, None
def wallarch_(W, H, t, o, col):
    """a wall W wide, H high, t thick, y from 0 back to t, with an opening of any outline o in it: front, back and sides; not the lining"""
    o = np.asarray(o, float); n = len(o); top = np.interp(np.linspace(0, 1, n), [0, .001, .22, .78, .999, 1], [-W / 2, -W / 2, -W / 2, W / 2, W / 2, W / 2]); zt = np.interp(np.linspace(0, 1, n), [0, .22, .78, 1], [0, H, H, 0]); P, F_ = [], []
    for y, s in ((0, 1), (t, -1)):
        k = len(P); P += [(x, y, z) for x, z in o] + [(x, y, z) for x, z in zip(top, zt)]
        for i in range(n - 1): a, b, c, d = k + i, k + i + 1, k + n + i + 1, k + n + i; F_ += [(a, b, c), (a, c, d)] if s > 0 else [(a, c, b), (a, d, c)]
    s = Skin(np.array(P, float), F_); T = s.p[s.f]; ny = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; w = np.where(s.p[s.f[:, 0], 1] < t / 2, ny > 0, ny < 0); s.f[w] = s.f[w][:, ::-1]; s.n = np.array([(0, -1.0 if p[1] < t / 2 else 1.0, 0) for p in P]); s.paint(C(first(col)))
    e = block((.02, t, H), (0, 0, 0), col); L = [s] + [at(block((.03, t, H), (0, 0, 0), first(col)), (sg * (W / 2 - .015), t / 2, 0)) for sg in (1, -1)] + [at(block((W, t, .03), (0, 0, 0), first(col)), (0, t / 2, H - .03))]; return fuse(L)
def minaret():
    """a slender tower, a ribbon of lapis and stars wound up it, a walk near the top, and a lamp like a small sun under a coral dome"""
    look(**SAFF); R_ = lambda z: float(np.interp(z, [.7, 11, 11.6], [2.08, 1.62, 1.6])); L = [shape_(turn([(2.55, -2), (2.5, .5), (2.2, .72)], 16, C(ST['plinth'][0]))), lit(shape_(turn([(2.12, .5), (1.85, 6), (1.60, 11.2)], 16, C(ST['wall']))))]
    n = 60; A = np.linspace(0, TAU * 2.25, n); zz = np.linspace(2.9, 10.6, n); P = np.array([(math.sin(a) * (R_(z) + .02), -math.cos(a) * (R_(z) + .02), z) for a, z in zip(A, zz)]); U = np.array([(math.sin(a), -math.cos(a), 0) for a in A]); L += [sweep(P, .62, .10, U, col=LAPIS), sweep(P + [0, 0, .36], .07, .14, U, col='gold'), sweep(P - [0, 0, .36], .07, .14, U, col='gold')]
    for i in range(3, n - 2, 4): a = math.degrees(A[i]); L.append(at(at(star8(.24, CREAM, y=0) if i % 8 == 3 else loz(.24, .36, TURQ, y=0), (0, -R_(zz[i]) - .085, zz[i])), (0, 0, 0), (0, 0, a)))
    L += [gallery(1.62, 11.7, .72, .85, 16, corbels=12), lit(shape_(turn([(1.32, 11.6), (1.26, 13.0), (1.42, 13.15), (1.42, 13.3), (0, 13.31)], 12, C(ST['wall']))))] + [at(at(kwin(.55, 1.0, sill=False, lat=False, f=.09), (0, -1.28, 11.85)), (0, 0, 0), (0, 0, i * 60)) for i in range(6)]; L.append(at(chhatri(1.18, 1.95, 6, (CORAL, '#ffa888'), 1.25, fin=.9, light=False), (0, 0, 13.3))); b = ball((0, 0, 14.35), .50, '#ffb43a', 10, 8); b.c = np.where((b.p[:, 2] > 14.4)[:, None], C('#ffd76a'), b.c); b.a[:] = .04; L += [b, gilt(at(hoop(.56, .07, .08, 14, 'gold', 1), (0, 0, 14.35)))]
    L += [at(kdoor(1.15, 2.2, LAPIS, 2, 3, .62, True, False), (0, -2.12, .1))] + [at(at(kwin(.5, 1.1, sill=False, lat=False, f=.09), (0, -R_(z) - .03, z)), (0, 0, 0), (0, 0, a)) for a, z in ((150, 3.2), (-60, 5.2), (60, 7.8), (200, 8.6))]; return L, None
def gate():
    """two round towers under coral domes, a keel arch between them, a sun of gold over the way"""
    look(**SAFF); a = keel(4.7, 6.3, 7); L = [lit(at(wallarch_(6.6, 8.0, 1.7, a, 'wall'), (0, -.85, 0)))]; v = np.array([[(x, y, z) for y in (-.84, .84)] for x, z in a]); L.append(outside(crisp(loft(np.concatenate([v, (v * [1.04, 1, 1.02])[:, ::-1]], 1), C('#3a74dc'), (True, True)), 40)))
    for q in (0, 180): L += [at(fuse([at(frame(a, .30, .16, 'gold'), (0, -.85, 0)), at(mosaic(5.4, .56, 7, q // 180), (0, -.87, 7.25)), at(merlons(5.2, 5, .62), (0, -.55, 8.0))] + [at(star8(.44, LAPIS, (sg * 1.95, 6.35), y=-.03), (0, -.85, 0)) for sg in (1, -1)] + [at(star8(.24, SAF, (sg * 1.95, 6.35), y=-.05), (0, -.85, 0)) for sg in (1, -1)]), (0, 0, 0), (0, 0, q))]
    su = [gilt(crisp(at(turn([(.62, 0), (.50, .14), (0, .20)], 14), (0, 0, 0), (90, 0, 0)), 40))] + [gilt(crisp(at(slab([(-.10, .68), (.10, .68), (0, 1.12 if i % 2 else .96)], .1, .02, C('gold')), (0, -.06, 0), (0, i * 30, 0)), 40)) for i in range(12)]; L += [at(fuse(su), (0, 0, 9.3)), at(fuse(su), (0, 0, 9.3), (0, 0, 180)), block((6.6, 1.95, .2), (0, 0, 7.9), 'trim'), block((.3, .3, .6), (0, 0, 8.0), 'gold')]
    for sg in (1, -1):
        L += [shape_(at(turn([(1.35, -1.5), (1.32, .45), (1.16, .6)], 14, C(ST['plinth'][0])), (sg * 3.6, 0, 0))), lit(shape_(at(turn([(1.16, .4), (1.05, 4), (1.0, 7.5), (1.2, 7.75), (1.2, 8.0), (0, 8.01)], 14, C(ST['wall'])), (sg * 3.6, 0, 0)))), at(melon(1.12, 1.35, 10, (CORAL, CREAM), 'onion', z=8.08, fin=.8), (sg * 3.6, 0, 0))]
        for i in range(8): L.append(at(at(mosaic(.80, .42, 1, i), (0, -1.0, 6.4)), (sg * 3.6, 0, 0), (0, 0, i * 45)))
        L += [at(kwin(.5, 1.2, sill=False, lat=False, f=.09), (sg * 3.6, sy * 1.10, 3.6), (0, 0, 0 if sy < 0 else 180)) for sy in (1, -1)] + [glow_lamp((sg * 2.05, sy * 1.12, 4.7), 1.5) for sy in (1, -1)]
    return L, None
def wall():
    """eight metres, flush at both ends; teeth, a tiled band, roses fallen over it"""
    look(**SAFF); L = [lit(block((8.04, 1.3, 5.45), (0, 0, -1.5), 'wall')), block((8.04, 1.5, 1.85), (0, 0, -1.5), 'plinth', (1, .94)), block((8.04, 1.5, .18), (0, 0, 3.92), 'trim')]
    for q in (0, 180): L += [at(at(mosaic(8.04, .44, 12, q // 180), (0, -.65, 3.2)), (0, 0, 0), (0, 0, q)), at(at(block((.9, .5, 4.5), (0, 0, -1.0), 'trim', (.86, .7)), (0, -.72, 0)), (0, 0, 0), (0, 0, q))] + [at(at(block((.45, .5, 4.5), (sx * 3.795, 0, -1.0), 'trim', (1, .7)), (0, -.72, 0)), (0, 0, 0), (0, 0, q)) for sx in (1, -1)] + [at(frame(keel(1.5, 2.2, 5), .14, .10, 'gold'), (sx * 1.95, -.64 if q == 0 else .64, .6), (0, 0, q)) for sx in (1, -1)] + [at(flat_(keel(1.5, 2.2, 5), '#f4d3a6', -.02), (sx * 1.95, -.65 if q == 0 else .65, .6), (0, 0, q)) for sx in (1, -1)]
    L.append(at(merlons(8.04, 6, .8, .8), (0, 0, 4.08))); R_ = ('#ff4f92', '#ff7fb0', '#ffb8d0'); L += [vine([(-3.2, -.72, 4.0), (-2.6, -.80, 3.4), (-3.0, -.86, 2.4), (-2.5, -.86, 1.6)], 60, .30, .26, 4, share=.75, bloom=R_), bush([(-3.0, -.55, 4.05, .7, .35, .3), (-2.1, -.55, 4.05, .5, .3, .26)], 50, .28, 6, ('#ff4f92',), .7)]; return L, None
# ---------------------------------------------------------------- cloth and market
def gores(P, n, cols, el=.84, skip=None, th=.05, turn_=0.0, scal=0.0):
    """a tent's skin in n strips, colours by turns, seen from both sides: P its profile [(r, z)]; el: how deep against how wide; skip(angle from the front in degrees): strips left out; scal: a scalloped edge so long"""
    L = []
    for i in range(n):
        a0, a1 = (i - .5) / n * TAU, (i + .5) / n * TAU; am = math.degrees((a0 + a1) / 2); am = (am + 180) % 360 - 180
        if skip and skip(am): continue
        A = (a0, (a0 + a1) / 2, a1); pr = lambda q: np.array([[(math.sin(a) * r * q * (1.0 if j != 1 else .985), -math.cos(a) * r * el * q * (1.0 if j != 1 else .985), z) for j, a in enumerate(A)] for r, z in P]); m = len(P)
        for inner in (0, 1):
            p = pr(1.0) if not inner else pr(1.0) - [0, 0, th] - np.array([[(math.sin(a) * th, -math.cos(a) * th, 0) for a in A]] * m); f = [t for j in range(m - 1) for q in (0, 1) for o in (j * 3 + q,) for t in ((o, o + 1, o + 4), (o, o + 4, o + 3))]; s = Skin(p.reshape(-1, 3), f); no = s.normals(); out = (no * (s.p * [1, 1, 0] + [0, 0, .35 * max(r for r, _ in P)])).sum(); flip = (out < 0) != bool(inner); s.f = s.f[:, ::-1] if flip else s.f; s.n = None; s.normals(); c = C(cols[i % len(cols)]); s.c = np.broadcast_to(dusky(c, .35) if inner else c, s.p.shape).copy(); z = s.p[:, 2]
            if not inner: s.c = mix(np.broadcast_to(dusky(c, .15), s.p.shape), np.broadcast_to(sunny(c, .4), s.p.shape), (z - z.min()) / (np.ptp(z) + 1e-6))
            else: s.a[:] = .85
            L.append(s)
        if scal: r, z = P[0]; e = [(math.sin(a) * r * 1.01, -math.cos(a) * r * el * 1.01, z + .02) for a in A]; tip = ((e[0][0] + e[2][0]) / 2 * 1.01, (e[0][1] + e[2][1]) / 2 * 1.01, z - scal); t = Skin(np.array([e[0], e[1], e[2], (e[0] + np.array(tip) * 2) / 3 if 0 else tip]), [(0, 3, 1), (1, 3, 2)]); t.f = t.f if t.normals()[1] @ [e[1][0], e[1][1], 0] > 0 else t.f[:, ::-1]; t.n = None; t.paint(C(cols[i % len(cols)])); b = copy(t); b.f = b.f[:, ::-1]; b.n = None; b.p = b.p * [.985, .985, 1]; L += [t, b]
    return fuse(L)
def curtain(x, y, h, col, sg=1): s = shape_(at(turn([(.20, 0), (.24, h * .15), (.10, h * .50), (.20, h * .72), (.32, h)], 8, C(col), sq=(1, .6)), (x, y, 0))); return fuse([s, gilt(at(shape_(turn([(.12, 0), (.14, .05), (.12, .1)], 8, sq=(1, .7))), (x, y, h * .49)))])
def tent(P, cols, val, seed, fl, top=4.2):
    P = [(r_, z + .38) for r_, z in P]; top += .38; look(**SAFF); L = [gores(P, 14, cols, skip=None, scal=.26), gores([(2.92, 0), (2.96, 1.2), (3.0, P[0][1] - .02)], 14, cols[::-1], skip=lambda a: abs(a) < 28, th=.04)]
    for sg in (1, -1): b = math.radians(33); L += [curtain(sg * math.sin(b) * 2.95, -math.cos(b) * 2.95 * .84 - .03, P[0][1], cols[0], sg), bar((sg * math.sin(b) * 3.02, -math.cos(b) * 3.02 * .84, 0), (sg * math.sin(b) * 3.02, -math.cos(b) * 3.02 * .84, P[0][1] + .1), .09, .09, 'wood')]
    L += [shape_(turn([(.09, 0), (.07, top), (.0, top + .02)], 7, C(ST['wood']))), gilt(shape_(turn([(.06, top - .05), (.17, top + .10), (.05, top + .26), (.10, top + .38), (0, top + .72)], 7))), at(rug(3.3, 2.9, val, fringe=False), (0, .2, .01)), glow_lamp((.55, .1, 2.9), 1.3)]
    L += [cushion(.40, c, (x, y, .05), .32, i) for i, (x, y, c) in enumerate(((-1.3, .9, SAF), (-.5, 1.45, TURQ), (.6, 1.4, CORAL), (1.35, .75, PLUM)))]
    for i in range(5): b = math.radians((60, 100, 180, 260, 300)[i]); u = V(math.sin(b), -math.cos(b) * .84, 0); L += [rope([u * 2.98 + [0, 0, P[0][1]], u * 3.35 + [0, 0, .9], u * 3.55 + [0, 0, .02]], .018, n=3), block((.07, .07, .3), tuple(u * 3.55 + V(0, 0, -.1)), 'wood')]
    p, c = flag(.8, .38, .7, seed, fl, SAF, 6, True); return L + [at(p, (0, 0, top + .1))], [at(c, (0, 0, top + .1))]
def tent_a(): return tent([(3.08, 2.55), (2.35, 2.85), (1.3, 3.35), (.55, 3.95), (.08, 4.3)], (TURQ, CREAM), (PLUM, SAF, LAPIS), 1, CORAL, 4.3)
def tent_b(): return tent([(3.08, 2.55), (2.6, 3.0), (1.75, 3.12), (1.55, 3.45), (.9, 3.75), (.08, 4.15)], (SAF, CORAL), (LAPIS, CREAM, CORAL), 2, LAPIS, 4.15)
def tent_c(): return tent([(3.08, 2.55), (2.85, 3.05), (2.25, 3.55), (1.35, 3.88), (.55, 4.02), (.08, 4.3)], (PLUM, '#ffcf86'), (TURQ, CREAM, PLUM), 3, TURQ, 4.3)
def awning_():
    look(**SAFF); c = awning(5.0, 1.8, .78, (CORAL, CREAM), 0.0, 10, 1); c.p[:, 2] -= .02; L = [bar((-2.5, -1.8, -.80), (2.5, -1.8, -.80), .06, .06, 'wood')] + [bar((sg * 2.48, -1.8, -.80), (sg * 2.48, -.02, -1.05), .05, .05, 'wood') for sg in (1, -1)] + [gilt(ball((sg * 2.53, -1.8, -.80), .07, n=6, m=4)) for sg in (1, -1)]; return L, [c]
SPICE = ('#e0483a', '#ffb636', '#7ab84a', '#b06ae0', '#f07a3a', '#2fa8b8')
def counter(w, d, h, cols, seed=0, kind=0):
    """a trestle with a cloth hung over it and goods on it: 0 spices, 1 fruit, 2 rugs, 3 lamps and pots"""
    g = rng(seed); L = [block((w, d, h - .08), (0, 0, 0), 'wood', wob=.01), block((w + .14, d + .14, .10), (0, 0, h - .08), cols[0]), block((w * .62, d + .18, h * .42), (0, 0, h * .55), cols[1]), loz(.34, .34, cols[0], (0, h * .77), -d / 2 - .10)]
    if kind == 0: L += [q for i in range(5) for x in (((i + .5) / 5 - .5) * (w - .15),) for q in (crisp(at(turn([(.17, 0), (.25, .12), (.21, .12), (0, .10)], 8, C('#c08a50')), (x, -.08 + .22 * (i % 2), h + .02)), 40), cone_heap(.21, .30, SPICE[(i + seed) % 6], (x, -.08 + .22 * (i % 2), h + .12)))]
    if kind == 1: L += [ball((((i % 6 + .5) / 6 - .5) * (w - .3) + (.12 if i // 6 else 0), -.18 + .26 * (i // 6), h + .14 + .02 * (i % 2)), (.17, .17, .15), ('#6fbf4a', '#ff8a3a', '#e8455a')[(i // 2 + seed) % 3], 8, 5) for i in range(11)]
    if kind == 2: L += [at(shape_(at(turn([(.15, -.55), (.15, .55)], 9, C((PLUM, LAPIS, TURQ, CORAL, SAF)[i % 5])), (0, 0, 0), (90, 0, 0))), (((i % 4 + .5) / 4 - .5) * (w - .5) + (.2 if i > 3 else 0), 0, h + .16 + (.26 if i > 3 else 0))) for i in range(7)]
    if kind == 3: L += [pot(.42 + .1 * (i % 2), .16, (CORAL, LAPIS, SAF, TURQ)[i % 4], (CREAM, SAF, LAPIS, CORAL)[i % 4], (((i + .5) / 5 - .5) * (w - .3), .1 * (-1) ** i, h + .02), 8) for i in range(5)]
    return fuse(L)
def bazaar():
    """a hall of posts under three great sails, five counters of spices, fruit, rugs and pots, lamps of coloured glass"""
    look(**SAFF); L = [block((14.2, 6.3, .86), (0, 0, -.8), 'stone')]; H = lambda x, y: 4.2 + .28 * (1 if (round((x + 6.8) / 4.5) + (y > 0)) % 2 else -.3); xs = (-6.8, -2.3, 2.3, 6.8)
    for x in xs:
        for y in (-2.8, 2.8): z = H(x, y); L += [shape_(at(turn([(.26, -.3), (.26, .12), (.15, .2), (.13, z), (.0, z + .02)], 7, C(ST['wood'])), (x, y, 0))), gilt(shape_(at(turn([(.0, 0), (.14, .10), (.12, .22), (0, .46)], 7), (x, y, z)))), gilt(shape_(at(turn([(.15, 0), (.19, .07), (.15, .14)], 7), (x, y, 1.2))))]
    c = [sail([(xs[k] + .08, -2.8, H(xs[k], -2.8)), (xs[k + 1] - .08, -2.8, H(xs[k + 1], -2.8)), (xs[k + 1] - .08, 2.8, H(xs[k + 1], 2.8)), (xs[k] + .08, 2.8, H(xs[k], 2.8))], q, 6, 7, .55, k) for k, q in enumerate(((CORAL, CREAM), (SAF, CREAM), (TURQ, CREAM)))]
    for i, (x, y, col, kd) in enumerate(((-4.6, 1.6, (PLUM, SAF), 0), (0, 1.6, (LAPIS, CREAM), 3), (4.6, 1.6, (CORAL, TURQ), 2), (-4.6, -1.6, (TURQ, CREAM), 1), (4.6, -1.6, (SAF, PLUM), 0))): L.append(at(counter(3.2, 1.2, .86, col, i, kd), (x, y, .06)))
    L += [glow_lamp((x, 0, 3.62), 1.6) for x in (-4.6, 0, 4.6)] + [rope([(xs[k], 0, 4.1), ((xs[k] + xs[k + 1]) / 2, 0, 3.62), (xs[k + 1], 0, 4.1)], .02, n=3) for k in range(3)] + [bar((x, -2.8, 4.02), (x, 2.8, 4.02), .10, .10, 'wood') for x in xs]
    L += [pot(1.0, .36, CORAL, LAPIS, (-1.75, 2.4, .06)), pot(.7, .27, SAF, TURQ, (1.8, 2.5, .06)), at(cat(), (.95, 1.25, .98))]; return L, c
def stall(kind, cols, seed):
    look(**SAFF); L = [at(counter(2.9, 1.0, .92, cols, seed, kind), (0, -.45, 0))]
    for sg in (1, -1): L += [bar((sg * 1.45, .9, -.4), (sg * 1.45, .9, 2.75), .12, .12, 'wood'), bar((sg * 1.40, -1.0, 1.0), (sg * 1.40, -1.0, 2.34), .07, .07, 'wood'), bar((sg * 1.42, .9, 2.65), (sg * 1.42, -1.15, 2.33), .07, .07, 'wood', (0, 0, 1)), gilt(ball((sg * 1.45, .9, 2.82), .09, n=6, m=4))]
    c = awning(3.3, 2.15, .40, (cols[0], CREAM), 2.80, 8, seed); c.p[:, 1] += .95; L += [bar((-1.5, .9, 2.68), (1.5, .9, 2.68), .08, .08, 'wood'), glow_lamp((1.1, -1.1, 2.36), 1.0)]; return L, [c]
def stall_a(): L, c = stall(0, (CORAL, SAF), 1); L += [pot(.8, .3, LAPIS, SAF, (-1.0, .55, 0)), at(fuse([crisp(turn([(.24, 0), (.32, .42), (.28, .42), (0, .36)], 9, C('#d8a868')), 40), cone_heap(.27, .30, '#ffb636', (0, 0, .38))]), (1.05, .5, 0))]; return L, c
def stall_b(): L, c = stall(1, (LAPIS, TURQ), 4); L += [at(rug(1.5, 1.0, (PLUM, SAF, LAPIS)), (0, 1.02, 1.5), (90, 0, 180)), ball((1.0, .5, .2), (.26, .26, .22), '#6fbf4a', 9, 6), ball((.55, .62, .16), (.2, .2, .17), '#8fd05a', 8, 5)]; return L, c
def pool_rim():
    """six metres of the pool's edge, bent toward the water (its front): lapis tile between white stones. Its ends join the next"""
    look(**SAFF); L = []; f = lambda x: -.0513 * x * x
    for k in range(6): x = -2.55 + k * 1.02; L += [at(block((1.05, 1.0, 1.0), (0, 0, -.6), 'stone' if k % 2 else 'trim', (1, .94)), (x, f(x), 0), (0, 0, math.degrees(math.atan(-.1026 * x)))), at(block((1.05, 1.08, .10), (0, 0, .32), 'trim'), (x, f(x), 0), (0, 0, math.degrees(math.atan(-.1026 * x)))), at(at(mosaic(.98, .36, 1, k), (0, -.49, -.08)), (x, f(x), 0), (0, 0, math.degrees(math.atan(-.1026 * x)))), at(at(star8(.22, (LAPIS, TURQ)[k % 2], y=0), (0, 0, .425), (-90, 0, 0)), (x, f(x), 0))]
    return L, None
def lamp():
    look(**SAFF); L = [shape_(turn([(.30, -.5), (.30, .16), (.17, .28), (.20, .42), (.09, .55), (.075, 2.9), (.13, 3.0), (.0, 3.2)], 8, C(ST['wood']))), gilt(shape_(turn([(.12, 1.5), (.15, 1.56), (.12, 1.62)], 8))), gilt(sweep([(0, 0, 2.86), (0, -.18, 3.12), (0, -.42, 3.16), (0, -.52, 3.02)], .06, .06, (1, 0, 0), col='gold')), gilt(ball((0, 0, 3.2), .10, n=6, m=4)), glow_lamp((0, -.5, 3.04), 1.15)]; L[0].c = np.where((L[0].p[:, 2] < .5)[:, None], C(LAPIS), L[0].c); return L, None
def cushions():
    """a carpet, six cushions, a tray with a tea pot; a cat has the best place"""
    look(**SAFF); L = [rug(3.4, 2.7, (PLUM, SAF, LAPIS))]; A = np.linspace(.6, 5.7, 6); L += [cushion(.37, c, (math.sin(a) * 1.15, -math.cos(a) * .92, .05), .34, i) for i, (a, c) in enumerate(zip(A, (SAF, TURQ, CORAL, PLUM, LAPIS, SAF)))]
    L += [shape_(turn([(.20, .04), (.13, .10), (.12, .28), (.46, .30), (.52, .36), (.46, .34), (0, .345)], 14, C(ST['wood']))), gilt(hoop(.49, .06, .03, 14, 'gold', 1))]; L[-1].p[:, 2] += .34
    t = [gilt(shape_(turn([(.07, 0), (.15, .06), (.13, .16), (.05, .22), (.07, .25), (.02, .30), (0, .36)], 9))), gilt(pipe([(.12, 0, .08), (.22, 0, .14), (.26, 0, .24)], [.03, .022, .015], 5, 4)), gilt(pipe([(-.11, 0, .06), (-.22, 0, .10), (-.20, 0, .20), (-.09, 0, .19)], [.018] * 4, 4, 5))]; L += [at(fuse(t), (0, .05, .35))] + [crisp(at(turn([(.03, 0), (.05, .07), (.04, .07), (0, .05)], 6, C((LAPIS, CORAL, TURQ)[i])), (.26 * math.cos(i * 2 + 1), .26 * math.sin(i * 2 + 1) - .02, .35)), 40) for i in range(3)]; a = A[2]; L.append(at(cat(), (math.sin(a) * 1.15, -math.cos(a) * .92, .38), (0, 0, 120))); return L, None
def pots(): look(**SAFF); return [pot(.94, .33, CORAL, LAPIS, (-.30, .25, 0), 12), pot(.70, .28, TURQ, CREAM, (.30, .10, 0), 12), pot(.46, .20, SAF, PLUM, (-.02, -.28, 0), 10), at(fuse([tufts([(0, 0, 0)], 12, .7, .09, ('#3f9a5a', '#8fd06a'), .5, 3, .05), flower(.62, petals(5, .16, .15, '#ff5f9a', 30, seed=2), .2, 30, 20, seed=1), flower(.5, petals(5, .15, .14, '#ffb060', 30, seed=3), .3, 30, 200, seed=2)]), (.30, .10, .62))], None
def well():
    """a ring of white stone and lapis, a small coral dome on two posts, a bucket on its rope"""
    look(**SAFF); L = [shape_(turn([(1.14, -.8), (1.14, .14), (1.02, .22), (1.0, .82), (1.12, .90), (1.12, 1.02), (.80, 1.02), (.78, .3)], 16, C(ST['trim']))), shape_(turn([(.80, .55), (0, .56)], 16, C('#1fb8c8')))]; L[1].a[:] = .3
    for i in range(10): L.append(at(at(mosaic(.62, .42, 1, i), (0, -.98, .30)), (0, 0, 0), (0, 0, i * 36)))
    for sg in (1, -1): L += [shape_(at(turn([(.11, .9), (.07, 1.1), (.065, 2.2), (.12, 2.4)], 6, C(ST['wood'])), (sg * .88, 0, 0)))]
    L += [shape_(turn([(1.10, 2.36), (1.20, 2.44), (1.12, 2.52), (0, 2.53)], 14, C(ST['trim']))), melon(1.05, .68, 10, (CORAL, CREAM), 'half', z=2.52, fin=.35), bar((-.88, 0, 2.06), (.88, 0, 2.06), .10, .10, 'wood'), shape_(at(turn([(.14, -.2), (.14, .2)], 8, C('#d8b080')), (0, 0, 2.06), (0, 90, 0))), rope([(.05, -.12, 2.0), (.05, -.12, 1.7), (.05, -.12, 1.42)], .02, n=4), at(fuse([crisp(turn([(.14, 0), (.19, .28), (.16, .28), (0, .22)], 9, C('#c08a50')), 40), gilt(hoop(.185, .03, .05, 9, 'gold', 1))]), (.05, -.12, 1.12)), bar((.96, 0, 2.06), (1.12, 0, 2.06), .05, .05, 'wood', (0, 0, 1)), bar((1.12, 0, 2.06), (1.12, -.2, 1.9), .05, .05, 'wood')]; return L, None
FN = dict(awning=awning_)
ALL = 'dome_house_a dome_house_b dome_house_c tent_a tent_b tent_c palace minaret bazaar awning stall_a stall_b pool_rim lamp gate wall cushions pots well'.split()
def make(n): s, c = FN.get(n, globals()[n])(); done('town/saffra/' + n, s, c, ground=None if n == 'awning' else 0.0)
if __name__ == '__main__': [make(n) for n in ALL]
