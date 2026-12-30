"""Evernight's castle: the builders its pieces share. Midnight blue and plum stone with moonlit rims, tall towers that lean, roofs full of stars, rose windows, crystals grown through the walls, a dragon asleep.
z up, the front to -y (+z in the file), nought in the middle on the ground, metres. Built on build_b/city.py (blocks, windows, tiles) and nature/grow2.py; neither is changed.
    out(path, solids, cloths, extra)      the last hand, the check that nothing is inside out, the file
    spire(r, h, rh, ...)                  a tower: foot, drawn-in shaft, swelling head, a hat of stars
    hat(r, h, ...)  barn(w, d, h, ...)    roofs with stars in them, round and with a ridge
    rosewin(r)  lancet(w, h)              windows that shine; stars(P, N, r)  moon(r)  star(r)
    cluster(p, d, k)  adrift(...)         crystals through a wall, stones that float
    sleeper(P, R, ...)                    a dragon asleep along the points P"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for q in ('../nature', '../build_b', '.'): sys.path.insert(0, os.path.normpath(os.path.join(HERE, q)))
from city import *
import grow2 as G
from grow2 import star5, veins, onto, facing, pol, along, Field, streaks, kites
AD = os.path.normpath(os.path.join(HERE, '../../../..')).replace('\\', '/')
BLUE, PLUM, DEEP, PALE = '#5f6ad0', '#8a5cc0', '#2f2f8c', '#d3d8ff'
GOLD, AMBER, CYAN, ROSE, MOON, VIOLET = '#ffc94a', '#ffae38', '#38e0e8', '#ff5aa8', '#e6ecff', '#9a5cff'
ROOF = ('#2a3aa8', '#3348c0', '#2650b4', '#3a3ab4'); ROOF2 = ('#5a2f9c', '#6a3ab0', '#4c349c', '#7a48b8')
NIGHT = dict(wall=BLUE, stone=('#6a74d8', '#8a62c4', '#5660c4', '#7c6cd4'), trim=PALE, roof=ROOF, wood='#6a3f8c', leaf='#5a3aa0', glass=AMBER, metal='gold', green=('#2450a0', '#2f7ec0', '#6fd0e0'), bloom=(ROSE, '#ff9ac8', '#ffe0f0'), cloth=('#c02a78', 'gold'), under='#2c2c80', plinth=('#6a4cae', '#5a4ab0', '#7a58b8', '#4f4fae'))
look(**NIGHT)
GLASS['amber'] = ('#ff8a1e', '#ffb43c', '#ffdc8a'); GLASS['moon'] = ('#7aa0ff', '#c4d8ff', '#f4f8ff'); GLASS['cyan'] = ('#12a8c8', '#38e0e8', '#c0fff8'); GLASS['pink'] = ('#d8308c', '#ff6ab4', '#ffc8e4')
LAST = dict(ao=.62, low=.26, sun=.20, edge=.75)
def out(path, solids, cloths=None, extra=None, ground=0.0, **k):
    """finished and written: path as in names.md; extra: {mesh name: (skin, its nought)}; with the word trial it goes to work/build_e"""
    name = path.split('/')[-1]; s = outside(fuse(solids)); u, inv, vol = right(s); bad = [i for i in range(len(u)) if vol[i] < -1e-3]
    if bad: print('   INSIDE OUT in %s: %d pieces, first near %s' % (name, len(bad), s.p[s.f[inv == bad[0]]].mean((0, 1)).round(2)))
    w = (s.a > .95) & (s.c.min(1) > .62); s.a = np.where(w, .80, s.a); P = {name: finish(s, ground=ground, **{**LAST, **k})}      # pale edges keep a little of the moon
    if cloths: P['cloth'] = finish(fuse(cloths), ground=None, ao=.3, edge=.3, low=.2)
    for n, e in (extra or {}).items(): P[n] = (finish(e[0], ground=None, **{**LAST, **k}), e[1]) if isinstance(e, tuple) else finish(e, ground=None, **{**LAST, **k})
    f = (AD + '/work/build_e/trial/' if 'trial' in args() else AD + '/out/game/models/') + path + '.glb'; os.makedirs(os.path.dirname(f), exist_ok=True); still(f, P)
def go(MAKE):
    import time, traceback
    want = [q for q in args() if q != 'trial']; bad = 0
    for n, fn in MAKE.items():
        if want and n not in want: continue
        t = time.time(); look(**NIGHT)
        try: q = fn(); out(q[0], *q[1:3], **(q[3] if len(q) > 3 else {})); print('      %.1f s' % (time.time() - t))
        except Exception: traceback.print_exc(file=sys.stdout); print('BROKEN', n); bad += 1
        sys.stdout.flush()
    print('MADE, broken: %d' % bad, flush=True)
def gold(s): return metal(crisp(s, 40) if s.n is None else s, 'gold')
def shine(s, a): s.a = np.full(len(s.p), float(a)); return s
def spin(s, a, c=(0, 0)): return at(s, (*c, 0) if len(c) == 2 else c, (0, 0, a))
# ---------------------------------------------------------------- stone
def moonlit(s, z0, z1, lo='#5a3a9c', mid=None, hi='#9aa6ff', seed=0, a=.78, patch=.5):
    """a wall's colours: plum and dark at its foot, moonlight toward its top, clouds of plum and pale over it"""
    mid = mid or first('wall'); z = s.p[:, 2] + (noise(s.p[:, 0] * .5 + seed, s.p[:, 1] * .5, s.p[:, 2] * .3) - .5) * (z1 - z0) * .22; ramp_ = np.array([lab(C(c)) for c in (lo, mid, mid, hi)]); t = np.clip((z - z0) / (z1 - z0), 0, 1); s.c = unlab(np.stack([np.interp(t, [0, .32, .62, 1], ramp_[:, i]) for i in range(3)], 1))
    q = noise(s.p[:, 0] * .33 + 9 + seed, s.p[:, 1] * .33, s.p[:, 2] * .16); dye(s, PLUM, ss(.52, .78, q) * patch); s.a = np.minimum(s.a, a); return s
def stone(n, spots, seed, size=(1.1, .55), out_=.16, cols=None, a=.86):
    """hewn stones that stand out of a wall: spots(g) gives (place, turn about z) for each"""
    g = rng(seed); L = []; cols = cols or ('#7f8af0', '#a07ae0', '#4f58bc', '#b4bcff')
    for i in range(n):
        p, r = spots(g); w, h = size[0] * g.uniform(.65, 1.25), size[1] * g.uniform(.8, 1.2); q = block((w, out_ * 2, h), (0, 0, 0), pick(g, cols), (.94, .7), sit=False, wob=.03, seed=g.randint(9999), a=a); L.append(at(q, p, (0, 0, r)))
    return fuse(L)
def on_round(rf, z0, z1, c=(0, 0), arc=(0, 360)):
    def go_(g): a = g.uniform(*arc); z = lerp(z0, z1, g.rand() ** 1.5); r = float(rf(z)); return V(c[0] + math.sin(math.radians(a)) * r, c[1] - math.cos(math.radians(a)) * r, z), a
    return go_
def on_flat(x0, x1, z0, z1, y, turn_=0): return lambda g: (V(g.uniform(x0, x1), y, lerp(z0, z1, g.rand() ** 1.4)), turn_)
def collar(r, z, h=.4, o=.22, n=12, col='trim', c=(0, 0), a0=0):
    """a string course round a tower, cheap: six faces a corner"""
    A = np.arange(n) / n * TAU + math.radians(a0); ring_ = lambda q, zz: np.stack([np.cos(A) * q + c[0], np.sin(A) * q + c[1], A * 0 + zz], 1); s = loft([ring_(r - .1, z - h / 2), ring_(r + o, z - h * .22), ring_(r + o, z + h * .25), ring_(r - .1, z + h / 2)], C(first(col)), (False, False)); return crisp(s, 35)
# ---------------------------------------------------------------- lights
def stars(P, N, r, col='#ffe58a', a=.10, seed=0, pts=5, inner=.42, lift=.05):
    """small stars lying on a surface at P, looking along N; ten faces each (a point has two)"""
    g = rng(seed); P, N = np.atleast_2d(P), unit(np.atleast_2d(np.asarray(N, float))); L = []; r = np.broadcast_to(np.asarray(r, float), (len(P),)); m = pts * 2
    for i, (p, n) in enumerate(zip(P, N)):
        X = unit(np.cross((0, 0, 1.0), n)) if abs(n[2]) < .96 else V(1, 0, 0); Y = np.cross(n, X); t = np.arange(m) / m * TAU + math.pi / 2 + g.uniform(-.25, .25); q = np.where(np.arange(m) % 2, inner, 1.0) * r[i]; o = p + n * lift + X * (np.cos(t) * q)[:, None] + Y * (np.sin(t) * q)[:, None]; s = Skin(np.concatenate([o, [p + n * (lift + r[i] * .22)]]), [(j, (j + 1) % m, m) for j in range(m)]); s.n = np.tile(n, (m + 1, 1)); s.paint(C(col[i % len(col)] if isinstance(col, (list, tuple)) else col)); s.a[:] = a; L.append(s)
    return fuse(L)
def star(r, thick=.28, col=GOLD, a=.12, inner=.45): return star5(r, thick, col, a, 0, inner)
def moon(r, thick=.24, col='#ffe08a', a=.12, horns=300, turn_=0.0, bite=.44, n=14):
    """a crescent standing at its own middle, face to -y; its opening looks to turn_ (0 right, 90 up)"""
    h = math.radians(horns / 2); A = np.linspace(math.pi - h, math.pi + h, n); o = np.stack([np.cos(A), np.sin(A)], 1) * r; k = r * (1 - bite) + .0; tip = o[0]; cx = tip[0] - math.sqrt(max(k * k - tip[1] ** 2, 0)) if k > abs(tip[1]) else tip[0]; k = math.hypot(tip[0] - cx, tip[1]); b = math.atan2(tip[1], tip[0] - cx); B = np.linspace(TAU - b, b, n)[1:-1]; i = np.stack([cx + np.cos(B) * k, np.sin(B) * k], 1)
    q = np.concatenate([o, i]); t = math.radians(turn_); q = np.stack([q[:, 0] * math.cos(t) - q[:, 1] * math.sin(t), q[:, 0] * math.sin(t) + q[:, 1] * math.cos(t)], 1); s = slab(q, r * thick, r * .05, C(col)); s = crisp(s, 35); return shine(s, a)
def lancet(w=.9, h=2.6, glass='amber', kind='point', f=.18, d=.22, bars=(1, 2), sill=False, n=4, a=.30, seed=0, k=1.0):
    """a tall lit window on the wall y = 0, its foot at z 0"""
    o = archline(w, h, n, kind); L = [frame(o, f, d, 'trim'), pane(o, glass, -.03, a)]; bc = tone(C(PLUM), .8)
    for i in range(bars[0]): L.append(quad_([((i + 1) / (bars[0] + 1) - .5) * w, 0], [((i + 1) / (bars[0] + 1) - .5) * w, h * .97 - (0 if bars[0] % 2 and i == bars[0] // 2 else w * .5)], .08, -.07, bc))
    for i in range(bars[1]): z = (h - w * .72) * (i + 1) / (bars[1] + .15); L.append(quad_([-w / 2, z], [w / 2, z], .08, -.07, bc))
    if sill: L.append(block((w + f * 2 + .2, d + .22, .18), (0, -(d + .1) / 2, -.18), 'trim'))
    return fuse(L)
def quad_(a, b, w, y, col, a_=1.0):
    """a flat strip on the wall from (x, z) to (x, z), two faces"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = V(-d[1], d[0]) * w / 2; q = [a - n, b - n, b + n, a + n]; s = Skin(np.array([(x, y, z) for x, z in q]), [(0, 1, 2), (0, 2, 3)]); s.n = np.tile(V(0, -1.0, 0), (4, 1)); s.paint(C(col)); s.a[:] = a_; return s
def strip(P, w, y, col, a_=1.0, closed=False):
    """a flat band on the wall along [(x, z)]"""
    P = np.asarray(P, float); d = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); n = np.stack([-d[:, 1], d[:, 0]], 1) * np.broadcast_to(np.asarray(w, float), (len(P),))[:, None] / 2; A, B = P - n, P + n; m = len(P); p = np.array([(x, y, z) for x, z in np.concatenate([A, B])]); f = []
    for i in range(m if closed else m - 1): j = (i + 1) % m; f += [(i, j, m + j), (i, m + j, m + i)]
    s = Skin(p, f); s.n = np.tile(V(0, -1.0, 0), (len(p), 1)); s.paint(C(col)); s.a[:] = a_; return s
def rosewin(r, n=12, cols=((ROSE, '#ffb0d8'), (CYAN, '#a8fff4')), heart='#ffd25a', seed=0, a=.34, d=.5, y=-.06, back=False, hub=True):
    """a great round window: petals of one colour, between them drops of another, a star in its heart, pale tracery. Its middle at the nought, looks to -y"""
    T = lambda q, t: np.array([math.sin(t) * q, math.cos(t) * q]); P, F, K = [], [], []; dt = TAU / n; R1, R2, R3 = r * .24, r * .66, r * .97; white = C(MOON)
    def poly(pts, mid, cm, ce):
        k = len(P); P.append((mid[0], y, mid[1])); K.append(cm); m = len(pts)
        for p, c in zip(pts, ce): P.append((p[0], y, p[1])); K.append(c)
        F.extend((k, k + 1 + j, k + 1 + (j + 1) % m) for j in range(m))
    W = []; c0, c1 = (C(q) for q in cols[0]); e0, e1 = (C(q) for q in cols[1])
    for i in range(n):
        t = i * dt; o = [T(R1, t - dt * .40), T(R2 * .86, t - dt * .47), T(R2 * 1.10, t - dt * .34), T(R3 * .96, t), T(R2 * 1.10, t + dt * .34), T(R2 * .86, t + dt * .47), T(R1, t + dt * .40)]; poly(o, T(R2 * .80, t), mix(c1, white, .35), [c0, c0, c1, c1, c1, c0, c0]); W.append(strip(o, r * .035, y - .08, PALE))
        u = t + dt / 2; o = [T(R2 * 1.02, u), T(r * .80, u - dt * .30), T(R3, u - dt * .30), T(R3, u + dt * .30), T(r * .80, u + dt * .30)]; poly(o, T(r * .86, u), e1, [e0, e0, e0, e0, e0])
    s = Skin(np.array(P, float), F); s.c = np.array(K); s.n = np.tile(V(0, -1.0, 0), (len(P), 1)); s.a[:] = a; X = s.p[s.f]; nrm = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); s.f = np.where((nrm[:, 1] > 0)[:, None], s.f[:, ::-1], s.f)
    m = max(20, n * 2); A = np.arange(m + 1) / m * TAU; o = np.stack([np.sin(A) * r, np.cos(A) * r], 1); dark = Skin(np.concatenate([[[0, y + .03, 0]], np.stack([o[:-1, 0], A[:-1] * 0 + y + .03, o[:-1, 1]], 1)]), [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)]); dark.paint(C(PALE)); dark.n = np.tile(V(0, -1.0, 0), (m + 1, 1)); X = dark.p[dark.f[0]]; dark.f = dark.f if np.cross(X[1] - X[0], X[2] - X[0])[1] < 0 else dark.f[:, ::-1]; dye(dark, '#8890e8', .7)
    L = [dark, s, W, frame(o, r * .13, d, 'trim')]; L.append(gold(at(collar(r * 1.10, 0, r * .06, r * .045, m, 'gold'), (0, -d * .72, 0), (90, 0, 0))))
    if hub: L += [at(shine(ball((0, 0, 0), (r * .23, .16, r * .23), GOLD, 10, 4), 1.0), (0, y - .06, 0)), stars([(0, y - .20, 0)], [(0, -1, 0)], r * .20, '#fff0b0', .06, 1)]; L[-2] = metal(L[-2], 'gold')
    return fuse(L)
# ---------------------------------------------------------------- roofs
def hat(r, h, kind='hat', lean_=(0, 0), tile=1.4, cols=None, n_stars=10, seed=0, fin='star', rows=None, nmin=5, thick=.10, seg=14, over=0.0, starr=.30, gilt_=True):
    """a wizard's hat of tiles, r at its eaves, h high, its tip leaning by lean_; stars are set in it and shine; fin: star, moon, ball or None"""
    q, l = profile(kind); f = lambda v: np.interp(v, l, q[:, 0]) * r; z = lambda v: np.interp(v, l, q[:, 1]) * h; L_ = np.linalg.norm(np.diff(q * [r, h], axis=0), axis=1).sum(); cols = cols or ST['roof']
    def S(u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); b = u * TAU; R_ = f(v) + .02; zz = z(v); t = np.clip(zz / h, 0, 1); k = t ** 2.2; return np.stack([np.cos(b) * R_ + lean_[0] * k, np.sin(b) * R_ + lean_[1] * k, zz - .10 * h * k * min(1, math.hypot(*lean_) / (h * .35))], -1)
    rows = rows or max(4, round(L_ / tile)); L = [shingle(S, rows, lambda v: max(nmin, int(round(TAU * f(v) / tile))), cols, seed=seed, closed=True, thick=thick * tile ** .4)]
    U = np.arange(seg) / seg; rg = [S(U, np.full(seg, v)) for v in np.linspace(.04, 1, 7)]; m = [np.concatenate([(p - p.mean(0)) * [.965, .965, 1] + p.mean(0)]) for p in rg]; d = loft(m[::-1], dusky(C(cols[0]), .35), (True, False)); d = crisp(d, 50); L.append(d)
    e = S(U, U * 0 + 1.0) - [0, 0, .06]; L.append(sweep(e, .16 * tile ** .5, .22 * tile ** .5, (0, 0, 1), 'trim', closed=True)); g = rng(seed + 5)
    if n_stars:
        u = (np.arange(n_stars) * .618 + g.uniform(0, 1)) % 1; v = .30 + .62 * ((np.arange(n_stars) + .5) / n_stars) ** .8; p = S(u, v); du, dv = S(u + .01, v) - S(u - .01, v), S(u, v + .01) - S(u, v - .01); N = unit(np.cross(du, dv)); N = N * np.where((N[:, :2] * (p[:, :2] - S(u + .5, v)[:, :2])).sum(1) < 0, -1, 1)[:, None]; L.append(stars(p + N * thick * 1.4 * tile ** .4, N, starr * g.uniform(.65, 1.3, n_stars), ('#ffe08a', '#ffffff', '#ffd25a', '#a8f4ff'), .10, seed))
    tip = S(np.array([0.0]), np.array([0.0]))[0]; w = unit(tip - S(np.array([0.0, .5]), np.array([.12, .12])).mean(0))
    if fin: k = max(.5, r * .20); post = pipe([tip - w * k * 1.2, tip + w * k * .9], [k * .16, k * .10], 6, 1, GOLD); c = tip + w * k * 1.9; L += [gold(post), gold(ball(tip + w * k * .1, k * .30, GOLD, 7, 5)), at(star(k * 1.15) if fin == 'star' else moon(k * 1.15, turn_=118) if fin == 'moon' else shine(ball((0, 0, 0), k * .8, '#ffe8a8', 8, 6), .12), c, (0, 0, seed * 40 % 60 - 30))]
    if gilt_: v = .16; p = S(U, np.full(seg, v)); L.append(gold(sweep((p - p.mean(0)) * 1.05 + p.mean(0), .10 * tile ** .5, .16 * tile ** .5, (0, 0, 1), GOLD, closed=True)))
    return fuse(L)
def barn(w, d, h, over=.9, front=.8, rise=.8, p=1.35, tile=1.9, cols=None, seed=0, n_stars=16, fin='star', starr=.34, thick=.15, back=True):
    """a swept roof with a ridge along y over walls w by d, stars in it. Gives (skin, z(x))"""
    s, zf = gable(w, d, h, over, front, rise, p, tile=tile, cols=cols, seed=seed, fin=0, thick=thick, back=back); hit = onto(s); g = rng(seed + 3); L = [s]
    for i in range(n_stars):
        sg = 1 if i % 2 else -1; x = sg * (w / 2 + over) * (.14 + .74 * ((i * .618) % 1)); y = lerp(-d / 2, d / 2, (i + g.uniform(.2, .8)) / n_stars); q = hit(V(x, y, h + 9), (0, 0, -1))
        if q is not None: L.append(stars([q[0]], [q[1]], starr * g.uniform(.65, 1.3), ('#ffe08a', '#ffffff', '#ffd25a', '#a8f4ff')[i % 4], .10, i))
    if fin:
        for sg in (-1, 1) if back else (-1,): y = sg * (d / 2 + front + .1); z = float(zf(0)) + rise; k = max(.45, w * .055); L += [gold(pipe([(0, y, z - .4), (0, y, z + k * 1.0)], [k * .2, k * .1], 6, 1, GOLD)), at(star(k) if fin == 'star' else moon(k * 1.1, turn_=112), (0, y, z + k * 1.9))]
    return fuse(L), zf
# ---------------------------------------------------------------- what the night has done to it
CRYS = (('#2ad0e8', '#d8fff8'), ('#ff5ab0', '#ffe0f0'), ('#8a6cff', '#e8dcff'))
def cluster(p, d, k=1.0, seed=0, n=5, col=0, a=.34, rubble=5, spread=.62):
    """crystals that have grown out of a wall at p along d, with the stones they pushed aside"""
    g = rng(seed); d = unit(np.asarray(d, float)); X = unit(np.cross(d, (.3, .2, 1))); Y = np.cross(d, X); L = []
    for i in range(n):
        t = i * 2.4 + g.uniform(-.3, .3); s_ = 0 if i == 0 else spread * g.uniform(.6, 1.1); w = unit(d + (X * math.cos(t) + Y * math.sin(t)) * s_); h = k * (3.0 if i == 0 else g.uniform(1.1, 2.1)); r = k * (.52 if i == 0 else g.uniform(.24, .36)); c = CRYS[(col + (1 if i == 3 else 0)) % 3]; q = G.gem(h, r, 6, c[0], .36, .62, seed=seed + i, a=a, foot=k * .8, core=.3); q.c = mix(q.c, np.broadcast_to(C(c[1]), q.c.shape), ss(h * .35, h, q.p[:, 2]) * .75); L.append(at(q, np.asarray(p, float) + (w - d * (w @ d)) * k * .45, aim(w)))
    for i in range(rubble): t = i / max(rubble, 1) * TAU + g.uniform(-.3, .3); w = X * math.cos(t) + Y * math.sin(t); L.append(at(block((k * g.uniform(.45, .8), k * g.uniform(.35, .55), k * g.uniform(.4, .7)), col=pick(g, ('#8a92f4', '#a584e4', '#b8c0ff')), sit=False, wob=.08 * k, seed=seed + i, a=.84), np.asarray(p, float) + w * k * g.uniform(.75, 1.0) + d * k * g.uniform(.0, .3), g.uniform(-40, 40, 3)))
    return fuse(L)
def slabstone(w, d, h, seed=0, lit=True, col=None):
    """a stone that floats: flat above, torn off below; its upper face at z 0"""
    g = rng(seed); n = 7; A = np.arange(n) / n * TAU + g.uniform(0, 1); q = g.uniform(.82, 1.08, n); ring_ = lambda k, z: np.stack([np.cos(A) * w / 2 * q * k, np.sin(A) * d / 2 * q * k, A * 0 + z], 1); s = loft([ring_(.96, 0), ring_(1.0, -h * .22), ring_(.62, -h * .62)][::-1], C(col or BLUE), ((g.uniform(-.1, .1) * w, 0, -h), True)); s = crisp(outside(s), 30); dye(s, PALE, ss(.6, .95, s.n[:, 2]) * .75); dye(s, '#5a3a9c', ss(-h * .3, -h, s.p[:, 2])); s.a = np.where(s.p[:, 2] < -h * .55, .5, .82) if lit else np.full(len(s.p), .82); return s
def adrift(P, size, seed=0, lamp=None):
    """steps of stone in the air along the points P; lamp: every so many carries a small light"""
    g = rng(seed); L = []
    for i, p in enumerate(np.asarray(P, float)):
        L.append(at(slabstone(size[0], size[1], size[2] * g.uniform(.8, 1.3), seed + i), p, (g.uniform(-4, 4), g.uniform(-4, 4), g.uniform(0, 360))))
        if lamp and i % lamp == 0: L.append(at(G.gem(.55, .13, 5, AMBER, .5, .4, seed=i, a=.12), p + V(size[0] * .30, 0, .02)))
    return fuse(L)
def spire(r, h, rh, c=(0, 0), lean_=(0, 0), tip=(0, 0), n=12, wins=(), top=4, seed=0, tile=1.4, n_stars=8, fin='star', cols=None, wall=None, foot=-3.0, head=1.26, kind='hat', stones=10, over=1.24, glass='amber', rings=(.14, .52), base=1.28, w=.9, wh=2.8, topglass='amber', gal=None, eave=None):
    """a tower: r its shaft at the foot, h to the eaves, rh its hat. wins: [(height, turn)] of tall windows; top: how many small windows look out of its swelling head. lean_: how far its head stands off its foot; tip: how far the hat's tip bends on"""
    hd = h * .82 if h > 14 else h - 3.4; P = [(r * base, foot), (r * base, .3), (r * lerp(base, 1, .45), h * .035 + .7), (r, h * .12 + .8), (r * .90, h * .42), (r * .84, hd * .90), (r * .88, hd), (r * head * .97, hd + (h - hd) * .24), (r * head, hd + (h - hd) * .36), (r * head * .98, h + .1)]; Z = [q[1] for q in P]; R_ = [q[0] for q in P]; rf = lambda z: np.interp(z, Z, R_); L = [crisp(moonlit(turn(P, n, C(wall or first('wall'))), 0, h, mid=wall, seed=seed), 40)]
    L += [collar(rf(h * q), h * q, .42 * r ** .4, .14 * r ** .4, n) for q in rings] + [collar(r * head * .97, hd + (h - hd) * .27, .38 * r ** .4, .16 * r ** .4, n), collar(r * head * .98, h - .15, .40 * r ** .4, .26 * r ** .4, n)]
    for i, (z, a) in enumerate(wins): L.append(round_at(lancet(w, wh, glass if not isinstance(glass, (list, tuple)) else glass[i % len(glass)], seed=i), rf(z + wh * .5) + .01, z, a))
    for i in range(top): zz = hd + (h - hd) * .44; ww = min(w * .95, r * head * TAU / max(top, 1) * .42); L.append(round_at(lancet(ww, (h - zz) * .82, topglass, bars=(0, 1), n=3, f=.13, d=.16), r * head * .985, zz, i * 360 / top + (seed * 31) % 40))
    if stones: L.append(stone(stones, on_round(lambda z: rf(z) - .06, .6, hd * .95), seed + 40, (r * .36, r * .19)))
    s = fuse(L); H = at(hat(r * head * over, rh, kind, tip, tile, cols, n_stars, seed, fin), (0, 0, h)); s = fuse([s, H]); s = warp(s, lean(lean_, h=h)); return at(s, (*c, 0))
def round_at(s, r, z, a): return at(at(s, (0, -r, z)), (0, 0, 0), (0, 0, a))
def tooth(h=1.6, w=1.5, d=.6, cap=True):
    """a merlon like a petal, a gold bead on it"""
    o = [(-w / 2, 0), (w / 2, 0), (w * .56, h * .35), (w * .36, h * .72), (0, h), (-w * .36, h * .72), (-w * .56, h * .35)]; s = crisp(slab(o, d, .06, C(BLUE)), 35); dye(s, PALE, ss(.2, 1.0, s.p[:, 2] / h)); s.a[:] = .80; return fuse([s] + ([gold(ball((0, 0, h + .10), .16, GOLD, 6, 4))] if cap else []))
def lamp_(k=1.0, col=AMBER, a=.10):
    """a light in a gold cage, hanging from the nought"""
    g = G.gem(.62 * k, .20 * k, 6, col, .42, .42, a=a, seed=2); return fuse([at(g, (0, 0, -.98 * k)), gold(turn([(.26 * k, -.34 * k), (.18 * k, -.20 * k), (.05 * k, -.08 * k), (.03 * k, .02 * k)], 6, GOLD)), gold(turn([(.0, -1.10 * k), (.16 * k, -1.02 * k), (.17 * k, -.92 * k)], 6, GOLD))])
# ---------------------------------------------------------------- the one who sleeps
def sleeper(P, R, seed=0, col='#25a8c0', light='#8af0e8', belly='#e8e0ff', spine=GOLD, seg=34, sides=9, head_yaw=None, wing=None, k=None, plates=16, wingside=1):
    """a dragon asleep: P from the tip of its tail over its back to where the neck ends, R how thick at each; its chin lies flat at the last point. k: the head's size; wing: (t, length, yaw, drop) one wing laid over its flank"""
    P = np.asarray(P, float); s = pipe(P, R, sides, seg, C(col), ends=('tip', 'round')); s.normals(); up = s.n[:, 2]; dye(s, belly, ss(.0, -.65, up)); dye(s, light, ss(.45, .95, up) * .35); q = noise(s.p[:, 0] * 1.4 + seed, s.p[:, 1] * 1.4, s.p[:, 2] * 1.4); dye(s, '#2a5ac8', ss(.5, .8, q) * .5 * ss(-.2, .3, up)); s.a = np.minimum(s.a, .82); L = [s]; Q = np.array([spline(P, t) for t in np.linspace(0, 1, 80)]); R0 = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(R)), R); D = unit(np.gradient(Q, axis=0))
    for i in range(plates): j = int(lerp(5, 74, i / (plates - 1))); u = unit(V(0, 0, 1) - D[j] * D[j][2]); h = R0[j] * .85 + .06; p = Q[j] + u * R0[j] * .86; o = [(-.42 * h, 0), (.42 * h, 0), (-.30 * h, h)]; m = np.stack([D[j], unit(np.cross(u, D[j])), u], 1); b = crisp(slab([(-x, z) for x, z in o], h * .22, .01, C(spine)), 30); L.append(at(metal(b, 'gold') if spine == GOLD else b, p, m))
    k = k or R[-1] * 2.1; e = P[-1]; d = D[-1]; yaw = math.degrees(math.atan2(d[1], d[0])) + 90 if head_yaw is None else head_yaw; L.append(at(dragonhead(col, light, belly), e, (0, 0, yaw), k))
    if wing: L.append(foldwing(Q, D, R0, *wing, side=wingside, col='#3a3ac8', bone=light))
    return fuse(L)
def dragonhead(col, light, belly):
    """a sleeping head at size 1: from its nape at the nought to the tip of its nose 1.5 along -y; chin at z -.32"""
    F = [(.10, .30, .28, .02), (-.22, .42, .38, .05), (-.52, .36, .32, .0), (-.85, .23, .21, -.08), (-1.18, .22, .19, -.11), (-1.42, .15, .13, -.13)]; n = 10; A = np.arange(n) / n * TAU; rings = [np.stack([np.cos(A) * w, A * 0 + y, z + np.sin(A) * h * np.where(np.sin(A) < 0, .82, 1)], 1) for y, w, h, z in F]; s = outside(loft(rings, C(col), (True, True))); s.normals(); dye(s, belly, ss(-.02, -.5, s.n[:, 2])); dye(s, light, ss(-.6, -1.4, s.p[:, 1]) * .55); s.a[:] = .82; L = [s]
    for x in (1, -1):
        L += [horn([(x * .20, -.02, .30), (x * .36, .34, .46), (x * .40, .72, .40), (x * .30, .98, .60)], .10, 6, '#ffe6b0', 5), horn([(x * .34, -.10, .10), (x * .58, .14, .12), (x * .70, .40, .22)], .065, 5, '#ffe6b0', 3), pipe([(x * .325, -.36, .20), (x * .385, -.45, .10), (x * .365, -.58, .06), (x * .30, -.68, .10)], [.018, .034, .034, .016], 4, 6, '#fff2b8'), ball((x * .10, -1.36, -.02), (.035, .05, .03), '#ffb050', 5, 3), kites([(x * .36, .02, .12)], [(x * 1.0, .55, .35)], [(0, -.6, 1)], .30, .52, col, light, .45, .12, 0)]; L[-3].a[:] = .15; L[-2].a[:] = .1
    for i in range(3): L.append(horn([(0, -.62 + i * .22, .30 + .05 * i), (0, -.52 + i * .22, .46 + .06 * i)], .06, 4, GOLD, 2))
    return fuse(L)
def foldwing(Q, D, R0, t, l, yaw, drop, side=1, col='#3a3ac8', bone='#8af0e8', n=4):
    """a wing folded over its flank: from the back at t, l long along yaw, its lower edge `drop` below"""
    j = int(t * 79); b = Q[j] + V(0, 0, R0[j] * 1.02); a = pol(yaw); s_ = unit(np.cross(V(0, 0, 1), a)) * side; L = []; T = []
    for i in range(n): u = i / (n - 1); e = b + a * l * (.30 + .70 * u) + s_ * (R0[j] * 1.25 + drop * .22 * (1 - .5 * u)) - V(0, 0, drop * (1 - .55 * u)); m = b + a * l * (.16 + .45 * u) + s_ * R0[j] * .9 + V(0, 0, R0[j] * .28); T.append([b, m, e]); L.append(pipe([b, m, e], [.13 * l / 6, .10 * l / 6, .04 * l / 6], 5, 4, bone, ends=('round', 'tip')))
    net = np.array([[along(np.array(p), v) for v in np.linspace(0, 1, 6)] for p in T]); fin = []
    for i in range(n - 1):
        for h in (0, .5): r = lerp(net[i], net[i + 1], h); r = r + V(0, 0, .02) - (r - b) * (.16 if h else 0) * np.linspace(0, 1, 6)[:, None] ** 2; fin.append(r)
    fin.append(net[-1]); s = cloth(np.array(fin), C(col), .05); d = np.linalg.norm(s.p - b, axis=1) / l; s.c = mix(np.broadcast_to(C('#3a2ab0'), s.p.shape), np.broadcast_to(C('#b45cf0'), s.p.shape), ss(.1, 1, d)); s.a = .85 - .35 * ss(.3, 1, d); L.append(outside(s)); return fuse(L)
