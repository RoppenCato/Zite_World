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
import twin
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
def gold(s):
    """gold that keeps a warm light of its own: by night plain metal goes brown"""
    s = metal(crisp(s, 40) if s.n is None else s, 'gold'); dye(s, '#ffb42e', .45); s.a[:] = .55; return s
def two(s): return twin.twin(s, .006)      # leaves and sheets seen from both sides: the game draws a town from without only
def shine(s, a): s.a = np.full(len(s.p), float(a)); return s
def spin(s, a, c=(0, 0)): return at(s, (*c, 0) if len(c) == 2 else c, (0, 0, a))
# ---------------------------------------------------------------- stone
def moonlit(s, z0, z1, lo='#6a48b4', mid=None, hi='#9aa6ff', seed=0, a=.78, patch=.5):
    """a wall's colours: plum and dark at its foot, moonlight toward its top, clouds of plum and pale over it"""
    mid = mid or first('wall'); z = s.p[:, 2] + (noise(s.p[:, 0] * .5 + seed, s.p[:, 1] * .5, s.p[:, 2] * .3) - .5) * (z1 - z0) * .22; ramp_ = np.array([lab(C(c)) for c in (lo, mid, mid, hi)]); t = np.clip((z - z0) / (z1 - z0), 0, 1); s.c = unlab(np.stack([np.interp(t, [0, .32, .62, 1], ramp_[:, i]) for i in range(3)], 1))
    q = noise(s.p[:, 0] * .33 + 9 + seed, s.p[:, 1] * .33, s.p[:, 2] * .16); dye(s, PLUM, ss(.52, .78, q) * patch); s.a = np.minimum(s.a, a); return s
def stone(n, spot, seed, size=(1.1, .55), out_=.16, cols=None, a=.86):
    """hewn stones that show where the smooth of a wall has gone: n of them, four or five together, laid in their courses. spot: on_round or on_flat"""
    g = rng(seed); L = []; cols = cols or ('#7680ec', '#8f6ed6', '#5560c8', '#8a94f2'); w, h = size; LAY = ((0, 0), (1.04, 0), (.50, 1.06), (-.55, 1.06), (.0, -1.06), (1.5, 1.06), (.1, 2.12)); k = 0
    for _ in range(n * 8):
        if k >= n: break
        u, z = spot.pick(g); m = min(n - k, g.randint(3, 6)); sg = 1 if g.rand() < .5 else -1
        for x, y in LAY[:m]:
            if spot.taken(u + sg * x * w, z + y * h, w * .55, h * .6): continue
            p, r = spot.put(u + sg * x * w, z + y * h); k += 1; L.append(at(block((w * .95, out_ * 2, h * .92), (0, 0, 0), pick(g, cols), (.94, .7), sit=False, wob=.03, seed=g.randint(9999), a=a), p, (0, 0, r)))
    return fuse(L) if L else None
class on_round:
    """no: what is taken, [(turn, height, half its width, its height)]"""
    def __init__(s, rf, z0, z1, c=(0, 0), arc=(0, 360), no=()): s.rf, s.z0, s.z1, s.c, s.arc, s.no = rf, z0, z1, c, arc, no
    def taken(s, u, z, w, h): r = float(s.rf(z)); return z - h < s.z0 - .3 or z + h > s.z1 or any(abs((math.degrees(u / r) - a + 180) % 360 - 180) * r * math.pi / 180 < hw + w and zz - .2 < z + h and z - h < zz + hh for a, zz, hw, hh in s.no)
    def pick(s, g): z = lerp(s.z0, s.z1, g.rand() ** 1.3); return math.radians(g.uniform(*s.arc)) * float(s.rf(z)), z
    def put(s, u, z): r = float(s.rf(z)); a = u / r; return V(s.c[0] + math.sin(a) * r, s.c[1] - math.cos(a) * r, z), math.degrees(a)
class on_flat:
    def __init__(s, x0, x1, z0, z1, y, no=()): s.x0, s.x1, s.z0, s.z1, s.y, s.no = x0, x1, z0, z1, y, no
    def taken(s, u, z, w, h): return u - w < s.x0 or u + w > s.x1 or z - h < s.z0 - .3 or z + h > s.z1 or any(abs(u - x) < hw + w and zz - .2 < z + h and z - h < zz + hh for x, zz, hw, hh in s.no)
    def pick(s, g): return g.uniform(s.x0, s.x1), lerp(s.z0, s.z1, g.rand() ** 1.2)
    def put(s, u, z): return V(u, s.y, z), 0
FOOT = ('#a49cf6', '#b8a4f4', '#98a2fa', '#c6c2ff'); SEAM = '#86e6ff'
def foot_round(r, h=1.0, seed=0, c=(0, 0), l=1.5, down=.5):
    """the lowest course round a tower: pale stones, and light in the seams between them, so that by night one sees where the wall meets the ground"""
    g = rng(seed); n = max(8, round(TAU * r / l)); w = TAU * r / n; L = [shine(collar(r + .10, h * .5 - down * .5, h + down - .12, .03, n, SEAM, c), .30)]
    for i in range(n): L.append(at(at(block((w - .10, .44, h * g.uniform(.86, 1.12) + down), (0, -r - .10, -down), pick(g, FOOT), (.95, .62), wob=.03, seed=g.randint(9999), a=.80), (0, 0, 0), (0, 0, i / n * 360)), (*c, 0)))
    return fuse(L)
def foot_line(a, b, h=1.0, seed=0, l=2.0, down=.5, thick=.44):
    """the same along a straight wall from a to b (x, y), whose outer side is on the right hand of one who goes from a to b"""
    g = rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; m = np.linalg.norm(d); d = d / m; n = max(1, round(m / l)); w = m / n; r = math.degrees(math.atan2(d[1], d[0])); q = quad_([0, (h - down) / 2], [m, (h - down) / 2], h + down - .14, -.05, SEAM, .30); L = [at(q, (*a, 0), (0, 0, r))]
    for i in range(n): p = a + d * w * (i + .5); L.append(at(block((w - .10, thick, h * g.uniform(.86, 1.12) + down), (0, 0, -down), pick(g, FOOT), (.97, .62), wob=.03, seed=g.randint(9999), a=.80), (*p, 0), (0, 0, r)))
    return fuse(L)
def disc(r, col='#fff2c0', a=.10, n=16):
    """a round light lying on the wall y = 0"""
    A = np.arange(n) / n * TAU; s = Skin(np.concatenate([[[0, -r * .12, 0]], np.stack([np.cos(A) * r, A * 0, np.sin(A) * r], 1)]), [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]); s.n = np.tile(V(0, -1.0, 0), (n + 1, 1)); s.paint(C(col)); return shine(s, a)
def collar(r, z, h=.4, o=.22, n=12, col='trim', c=(0, 0), a0=0):
    """a string course round a tower, cheap: six faces a corner"""
    A = np.arange(n) / n * TAU + math.radians(a0); ring_ = lambda q, zz: np.stack([np.cos(A) * q + c[0], np.sin(A) * q + c[1], A * 0 + zz], 1); s = loft([ring_(r - .1, z - h / 2), ring_(r + o, z - h * .22), ring_(r + o, z + h * .25), ring_(r - .1, z + h / 2)], C(first(col)), (False, False)); return shine(crisp(s, 35), .74) if col == 'trim' else crisp(s, 35)
# ---------------------------------------------------------------- lights
def stars(P, N, r, col='#ffe58a', a=.10, seed=0, pts=5, inner=.42, lift=.05):
    """small stars lying on a surface at P, looking along N; ten faces each (a point has two)"""
    g = rng(seed); P, N = np.atleast_2d(P), unit(np.atleast_2d(np.asarray(N, float))); L = []; r = np.broadcast_to(np.asarray(r, float), (len(P),)); m = pts * 2
    for i, (p, n) in enumerate(zip(P, N)):
        X = unit(np.cross((0, 0, 1.0), n)) if abs(n[2]) < .96 else V(1, 0, 0); Y = np.cross(n, X); t = np.arange(m) / m * TAU + math.pi / 2 + g.uniform(-.25, .25); q = np.where(np.arange(m) % 2, inner, 1.0) * r[i]; o = p + n * lift + X * (np.cos(t) * q)[:, None] + Y * (np.sin(t) * q)[:, None]; s = Skin(np.concatenate([o, [p + n * (lift + r[i] * .22)]]), [(j, (j + 1) % m, m) for j in range(m)]); s.n = np.tile(n, (m + 1, 1)); s.paint(C(col[i % len(col)] if isinstance(col, (list, tuple)) else col)); s.a[:] = a; L.append(s)
    return fuse(L)
def star(r, thick=.28, col=GOLD, a=.12, inner=.45): return star5(r, thick, col, a, 0, inner)
def moon(r, thick=.24, col='#ffe08a', a=.12, horns=300, turn_=0.0, fat=.50, n=13, flat=False):
    """a crescent standing at its own middle, face to -y; its opening looks to turn_ (0 right, 90 up); horns: how far round it goes; fat: its thickness at the back"""
    h = math.radians(horns / 2); A = np.linspace(math.pi - h, math.pi + h, n); o = np.stack([np.cos(A), np.sin(A)], 1); tx, ty = o[0]; l = fat - 1; cx = (1 - l * l) / (2 * (tx - l)); k = cx - l; b = math.atan2(ty, tx - cx); B = np.linspace(TAU - b, b, n)[1:-1]; q = np.concatenate([o, np.stack([cx + np.cos(B) * k, np.sin(B) * k], 1)]) * r
    if flat: n = 9; A = np.linspace(math.pi - h, math.pi + h, n); B = np.linspace(b, TAU - b, n); q = np.concatenate([np.stack([np.cos(A), np.sin(A)], 1), np.stack([cx + np.cos(B) * k, np.sin(B) * k], 1)]) * r
    t = math.radians(turn_); q = np.stack([q[:, 0] * math.cos(t) - q[:, 1] * math.sin(t), q[:, 0] * math.sin(t) + q[:, 1] * math.cos(t)], 1)
    if flat: s = Skin(np.stack([q[:, 0], q[:, 0] * 0, q[:, 1]], 1), [t_ for i in range(n - 1) for t_ in ((i, i + 1, n + i + 1), (i, n + i + 1, n + i))]); s.n = np.tile(V(0, -1.0, 0), (2 * n, 1)); X = s.p[s.f]; m = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])[:, 1] > 0; s.f = np.where(m[:, None], s.f[:, ::-1], s.f); s.paint(C(col)); return shine(s, a)
    s = crisp(slab(q, r * thick, r * .03, C(col)), 35); return shine(s, a)
def lancet(w=.9, h=2.6, glass='amber', kind='point', f=.18, d=.22, bars=(1, 2), sill=False, n=4, a=.30, seed=0, far=False):
    """a tall lit window on the wall y = 0, its foot at z 0"""
    o = archline(w, h, 3 if far else n, kind); L = [strip(np.concatenate([[o[0] - [0, .0]], o[1:-1], [o[-1]]]) + 0, f * 2, -.12, PALE, .72) if far else frame(o, f, d, 'trim'), pane(o, glass, -.03, a)]; bc = tone(C(PLUM), .8)
    if far: bars = (bars[0], min(1, bars[1])); sill = False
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
def rosewin(r, n=12, cols=((ROSE, '#ffb0d8'), (CYAN, '#a8fff4')), heart='#ffd25a', seed=0, a=.34, d=.5, y=-.06, plain=False, hub=True):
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
    m = 18 if plain else max(20, n * 2); A = np.arange(m + 1) / m * TAU; o = np.stack([np.sin(A) * r, np.cos(A) * r], 1); dark = Skin(np.concatenate([[[0, y + .03, 0]], np.stack([o[:-1, 0], A[:-1] * 0 + y + .03, o[:-1, 1]], 1)]), [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)]); dark.paint(C(PALE)); dark.n = np.tile(V(0, -1.0, 0), (m + 1, 1)); X = dark.p[dark.f[0]]; dark.f = dark.f if np.cross(X[1] - X[0], X[2] - X[0])[1] < 0 else dark.f[:, ::-1]; dye(dark, '#8890e8', .7)
    L = [dark, s, W, frame(o, r * .13, d, 'trim')]; plain or L.append(gold(at(collar(r * 1.10, 0, r * .06, r * .045, m, 'gold'), (0, -d * .72, 0), (90, 0, 0))))
    if hub: L += [at(shine(ball((0, 0, 0), (r * .23, .16, r * .23), GOLD, 10, 4), 1.0), (0, y - .06, 0)), stars([(0, y - .20, 0)], [(0, -1, 0)], r * .20, '#fff0b0', .06, 1)]; L[-2] = gold(L[-2])
    return fuse(L)
# ---------------------------------------------------------------- roofs
def tiles(S, rows, n, cols, seed=0, closed=True, thick=.14, lap=.32, lip=False, tint=.07):
    """a surface S(u, v) (u across, v down, both 0..1) laid with pointed tiles, three faces each (seven with a lip): what lies under them must be dark"""
    g = rng(seed); base = np.array([lab(C(c)) for c in cols]); PP, NN, CC, FF, k0 = [], [], [], [], 0; e = 1e-3; nv = 13 if lip else 5
    def Q(u, v): u = u % 1.0 if closed else np.clip(u, 0, 1); o = np.clip(v, 0, 1); p = S(u, o); x = v - o; return p + ((S(u, np.full_like(u, 1.0)) - S(u, np.full_like(u, .97))) / .03) * x[..., None] * .9
    for r in range(rows):
        h = 1 / rows; v0, v1 = r * h, (r + 1) * h; m = int(n((v0 + v1) / 2)) if callable(n) else n; off = .5 if r % 2 else 0.0; k = np.arange(-1 if off and not closed else 0, m); u0, u1 = (k + off) / m, (k + 1 + off) / m
        if not closed: u0, u1 = np.clip(u0, 0, 1), np.clip(u1, 0, 1); ok = u1 - u0 > .2 / m; u0, u1 = u0[ok], u1[ok]
        N_ = len(u0); w = u1 - u0; j = g.uniform(-.05, .05, N_) * h; U = u0[:, None] + w[:, None] * np.array([.0, 1.0, .97, .5, .03]); vt = np.full(N_, max(v0 - .10 * h, 0)); VV = np.stack([vt, vt, v1 + h * (lap - .42) + j, v1 + h * lap + j, v1 + h * (lap - .42) + j], 1); um, vm = (u0 + u1) / 2, np.full(N_, (v0 + v1) / 2)
        du, dv = Q(um + e, vm) - Q(um - e, vm), Q(um, vm + e) - Q(um, vm - e); X, D = unit(du), unit(dv); N = unit(np.cross(du, dv)); out_ = (N * (Q(um, vm) - Q(um, vm) * [0, 0, 1])).sum(1) + N[:, 2] * .2 if closed else N[:, 2]; N = N * np.where(out_ < 0, -1, 1)[:, None]
        lift = np.array([.0, .0, .9, 1.3, .9]) * thick; P = Q(U.ravel(), VV.ravel()).reshape(N_, 5, 3) + N[:, None] * (lift[None, :, None] + g.uniform(-.15, .15, (N_, 1, 1)) * thick); n1 = unit(N[:, None] + X[:, None] * np.array([-.30, .30, .40, 0, -.40])[None, :, None] + D[:, None] * np.array([0, 0, .1, .3, .1])[None, :, None]); b = unlab(base[g.randint(len(base), size=N_)] * np.stack([g.uniform(1 - tint, 1 + tint, N_), g.uniform(.9, 1.1, N_), g.uniform(.9, 1.1, N_)], 1)); cc = np.stack([dusky(b, .55)] * 2 + [b, sunny(b, .35), b], 1); F = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]
        if lip: low = P[:, 2:5] - N[:, None] * thick; P = np.concatenate([P, P[:, 2:5], low, low[:, :2]], 1); n1 = np.concatenate([n1, np.repeat(unit(D + N * .2)[:, None], 8, 1)], 1); cc = np.concatenate([cc, np.stack([mix(b, C(PALE), .35)] * 3 + [dusky(b, .5)] * 5, 1)], 1); F = F + [(5, 8, 6), (6, 8, 9), (6, 9, 7), (7, 9, 10)]
        F = np.array(F); T = P[0]; F = F if np.cross(T[1] - T[0], T[2] - T[0]) @ N[0] > 0 else F[:, ::-1]; PP.append(P.reshape(-1, 3)); NN.append(n1.reshape(-1, 3)); CC.append(cc.reshape(-1, 3)); FF.append((np.arange(N_)[:, None, None] * nv + F[None]).reshape(-1, 3) + k0); k0 += N_ * nv
    s = Skin(np.concatenate(PP), np.concatenate(FF)); s.n = np.concatenate(NN); s.c = np.clip(np.concatenate(CC), 0, 1); s.a[:] = .90; return s
STARS = ('#ffe08a', '#ffffff', '#ffd25a', '#a8f4ff')
def band_(P, w, t, col, a=None, gilt_=False):
    """a closed band about a roof, seen from without only: four faces a corner"""
    P = np.asarray(P, float); c = P.mean(0); O = unit((P - c) * [1, 1, 0]); s = loft([P - O * w * .3 - [0, 0, t * .5], P + O * w - [0, 0, t * .35], P + O * w * .8 + [0, 0, t * .5], P - O * w * .3 + [0, 0, t * .6]], C(first(col)), (False, False)); s = crisp(s, 35); s = gold(s) if gilt_ else s
    if a is not None: s.a[:] = a
    return s
def hat(r, h, kind='hat', lean_=(0, 0), tile=1.4, cols=None, n_stars=10, seed=0, fin='star', rows=None, nmin=5, thick=.14, seg=14, starr=.30, lip=False, deck=5):
    """a wizard's hat of tiles, r at its eaves, h high, its tip leaning by lean_; stars are set in it and shine; fin: star, moon, ball or None"""
    q, l = profile(kind); f = lambda v: np.interp(v, l, q[:, 0]) * r; z = lambda v: np.interp(v, l, q[:, 1]) * h; L_ = np.linalg.norm(np.diff(q * [r, h], axis=0), axis=1).sum(); cols = cols or ST['roof']; sag = .10 * h * min(1, math.hypot(*lean_) / (h * .35))
    def S(u, v): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); b = u * TAU; R_ = f(v) + .02; zz = z(v); t = np.clip(zz / h, 0, 1); k = t ** 2.2; return np.stack([np.cos(b) * R_ + lean_[0] * k, np.sin(b) * R_ + lean_[1] * k, zz - sag * k], -1)
    rows = rows or max(4, round(L_ / tile)); th = thick * tile ** .4; L = [tiles(S, rows, lambda v: max(nmin, int(round(TAU * f(v) / tile))), cols, seed, True, th, lip=lip)]
    U = np.arange(seg) / seg; m = []
    for v in np.linspace(.03, 1, deck): p = S(U, np.full(seg, v)); c = p.mean(0); m.append((p - c) * [.96, .96, 1] + c)
    d = outside(loft(m[::-1], dusky(C(cols[0]), .55), (True, False))); d = crisp(d, 60); dye(d, '#3a2f9c', ss(-.5, -.9, d.n[:, 2])); L.append(d); L.append(band_(S(U, U * 0 + 1.0) - [0, 0, .04], .16 * tile ** .5, .30 * tile ** .5, 'trim', .74)); g = rng(seed + 5)
    if n_stars:
        u = (np.arange(n_stars) * .618 + g.uniform(0, 1)) % 1; v = .30 + .62 * ((np.arange(n_stars) + .5) / n_stars) ** .8; p = S(u, v); du, dv = S(u + .01, v) - S(u - .01, v), S(u, v + .01) - S(u, v - .01); N = unit(np.cross(du, dv)); N = N * np.where((N[:, :2] * (p[:, :2] - S(u + .5, v)[:, :2])).sum(1) < 0, -1, 1)[:, None]; L.append(stars(p + N * th * 1.1, N, starr * g.uniform(.65, 1.3, n_stars), STARS, .10, seed))
    v = .15; L.append(band_(S(U, np.full(seg, v)), .07 * tile ** .5, .20 * tile ** .5, GOLD, gilt_=True)); tip = S(np.array([0.0]), np.array([0.0]))[0]; w = unit(tip - (S(np.array([0.0]), np.array([.12]))[0] + S(np.array([.5]), np.array([.12]))[0]) / 2)
    if fin: L.append(topping(tip, w, max(.5, r * .20), fin, seed))
    return fuse(L)
def planet(r, col='#ffe9b0'):
    """a globe that shines, a gold ring round it (no crescent on a roof: that is a real faith's sign)"""
    return fuse([shine(ball((0, 0, 0), r, col, 8, 6), .12), at(gold(hoop(r * 1.75, r * .38, r * .14, 14, GOLD, 1)), (0, 0, 0), (24, 14, 0))])
def sleepy(r, turn_=105, a=.08, col='#fff0b8', fat=.52, thick=.18):
    """a crescent with her eye shut"""
    t = math.radians(turn_ + 180); m = V(math.cos(t), 0, math.sin(t)) * r * (1 - fat * .52); e = strip([(m[0] + math.cos(q) * r * .15, m[2] + r * .02 - math.sin(q) * r * .11) for q in np.linspace(.15, math.pi - .15, 6)], r * .055, -r * thick * .5 - .02, '#4a2f9c', .9); return fuse([moon(r, thick, col, a, 300, turn_, fat), e])
def topping(tip, w, k, fin='star', seed=0):
    """gold on a roof's end, with a star, a moon or a globe that shines"""
    c = tip + w * k * 1.9; e = (0, 0, seed * 40 % 60 - 30); return fuse([gold(pipe([tip - w * k * 1.2, tip + w * k * .9], [k * .16, k * .10], 5, 1, GOLD, ends=(None, None))), gold(ball(tip + w * k * .1, k * .30, GOLD, 6, 4)), at(star(k * 1.15) if fin == 'star' else planet(k * .72) if fin == 'moon' else shine(ball((0, 0, 0), k * .8, '#ffe8a8', 8, 6), .12), c, e)])
def barn(w, d, h, over=.9, front=.8, rise=.8, p=1.35, tile=1.9, cols=None, seed=0, n_stars=16, fin='star', starr=.34, thick=.16, back=True, lip=False):
    """a swept roof with a ridge along y over walls w by d whose top is z 0, stars in it. Gives (skin, z(x))"""
    cols = cols or ST['roof']; W = w / 2 + over; vw = (w / 2) / W; H = h / (1 - (1 - vw) ** p); base = -H * (1 - vw) ** p; zz = lambda x: H * np.clip(1 - np.abs(x) / W, 0, 1) ** p + base; yf = d / 2 + front; L = []; rows = max(3, round(math.hypot(W, H) / tile)); n = max(2, round(2 * yf / tile)); g = rng(seed + 3)
    for sg in (1, -1):
        def S(u, v, sg=sg): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); t = 2 * u - 1; return np.stack([sg * v * W, t * (yf + .35 * (1 - v)), zz(v * W) + rise * np.abs(t) ** 3 * (1 - .45 * v)], -1)
        L.append(tiles(S, rows, n, cols, seed + sg, False, thick, lip=lip)); u, v = np.meshgrid(np.linspace(.004, .996, 5), np.linspace(0, 1, 6), indexing='ij'); net = S(u, v) - [0, 0, .10]; q = outside(crisp(cloth(net if sg < 0 else net[::-1], '#3a2f9c', .18), 40)); dye(q, dusky(C(cols[0]), .55), (q.n[:, 2] > .1) * 1.0); L.append(q)
        for e in ((0.0, 1.0) if back else (0.0,)): t = np.linspace(0, 1, 6); P = S(np.full(6, e), t); P[:, 1] += (-.06 if e == 0 else .06); L.append(shine(sweep(P, .16, .42, (0, 0, 1), 'trim', mid=-.02), .74))
        t = np.linspace(0, 1, 5); L.append(shine(sweep(S(t, t * 0 + 1.0), .18, .22, (0, 0, 1), 'trim'), .74)); hit = onto(L[-4] if back else L[-3])
        for i in range(n_stars // 2):
            v = np.array([.16 + .72 * ((i * .618 + .3) % 1)]); u = np.array([(i + g.uniform(.2, .8)) / (n_stars // 2)]); q = S(u, v)[0]; N = np.cross(S(u + .01, v)[0] - q, S(u, v + .01)[0] - q); N = unit(N) * (1 if N[2] > 0 else -1); L.append(stars([q + N * thick * 1.15], [N], starr * g.uniform(.65, 1.3), STARS[i % 4], .10, i))
    t = np.linspace(0, 1, 7); P = np.stack([t * 0, (2 * t - 1) * (yf + .35), zz(t * 0) + rise * np.abs(2 * t - 1) ** 3 + .06], 1); L.append(gold(sweep(P, .26, .22, (0, 0, 1), GOLD)))
    if fin:
        for sg in (-1, 1) if back else (-1,): L.append(topping(P[0 if sg < 0 else -1] + [0, 0, .1], unit(V(0, sg * .25, 1)), max(.45, w * .055), fin, seed + sg))
    return fuse(L), zz
# ---------------------------------------------------------------- what the night has done to it
def shard(h, r, n=5, c0='#2ad0e8', c1='#d8fff8', a=.34, seed=0, foot=0.0, tip=.36, base=.62):
    """a crystal on the nought: flat faces, a skew tip, five times as light as zw's"""
    g = rng(seed); A = (np.arange(n) + g.uniform(-.14, .14, n)) / n * TAU; q = np.stack([np.cos(A), np.sin(A)], 1) * g.uniform(.86, 1.1, n)[:, None] * r; z = h * (1 - tip) * g.uniform(.93, 1.07, n); R1 = np.concatenate([q * base, np.full((n, 1), -foot)], 1); R2 = np.concatenate([q, z[:, None]], 1); t = V(g.uniform(-.3, .3) * r, g.uniform(-.3, .3) * r, h); p = []; c = []; F = []; lo, hi = C(c0), C(c1); mid = mix(lo, hi, .35)
    for i in range(n):
        j = (i + 1) % n; k = len(p); v = 1 + (.16 if i % 2 else -.10); p += [R1[i], R1[j], R2[j], R2[i], R2[i], R2[j], t]; c += [dusky(lo, .25) * v, dusky(lo, .25) * v, mid * v, mid * v, mix(lo, hi, .55) * v, mix(lo, hi, .55) * v, hi]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 4, k + 5, k + 6)]
    s = Skin(np.array(p), F); s.normals(); s.c = np.clip(np.array(c), 0, 1); s.a[:] = a; return s
CRYS = (('#2ad0e8', '#d8fff8'), ('#ff5ab0', '#ffe0f0'), ('#8a6cff', '#e8dcff'))
def cluster(p, d, k=1.0, seed=0, n=5, col=0, a=.34, rubble=5, spread=.62):
    """crystals that have grown out of a wall at p along d, with the stones they pushed aside"""
    g = rng(seed); d = unit(np.asarray(d, float)); X = unit(np.cross(d, (.3, .2, 1))); Y = np.cross(d, X); L = []
    for i in range(n):
        t = i * 2.4 + g.uniform(-.3, .3); s_ = 0 if i == 0 else spread * g.uniform(.6, 1.1); w = unit(d + (X * math.cos(t) + Y * math.sin(t)) * s_); h = k * (3.0 if i == 0 else g.uniform(1.1, 2.1)); r = k * (.52 if i == 0 else g.uniform(.24, .36)); c = CRYS[(col + (1 if i == 3 else 0)) % 3]; q = shard(h, r, 6 if i == 0 else 5, c[0], c[1], a, seed + i, k * .8); L.append(at(q, np.asarray(p, float) + (w - d * (w @ d)) * k * .45, aim(w)))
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
        if lamp and i % lamp == 0: L.append(at(shard(.60, .14, 4, AMBER, '#fff0c0', .12, i), p + V(size[0] * .30, 0, .02)))
    return fuse(L)
def spire(r, h, rh, c=(0, 0), lean_=(0, 0), tip=(0, 0), n=12, wins=(), top=4, seed=0, tile=1.4, n_stars=8, fin='star', cols=None, wall=None, foot=-3.0, head=1.24, stones=10, over=1.20, glass='amber', rings=(.16, .55), base=1.28, w=.9, wh=2.8, topglass='amber', far=False, starr=.30, lip=False, kind='hat', thick=None, z0=None, plinth=0.0):
    """a tower: plinth: how high its course of pale stones is; r its shaft at the foot, h to the eaves, rh its hat. wins: [(height, turn)] of tall windows; top: how many small windows look out of its swelling head. lean_: how far its head stands off its foot; tip: how far the hat's tip bends on; z0: it begins only there (what is under a roof)"""
    hd = h * .82 if h > 14 else h - 3.0; P = [(r * base, foot), (r * base, .3), (r * lerp(base, 1, .45), h * .035 + .7), (r, h * .12 + .8), (r * .90, h * .42), (r * .84, hd * .90), (r * .88, hd), (r * head * .97, hd + (h - hd) * .24), (r * head, hd + (h - hd) * .36), (r * head * .98, h + .1)]; Z = [q[1] for q in P]; R_ = [q[0] for q in P]; rf = lambda z: np.interp(z, Z, R_)
    if z0 is not None: P = [(float(rf(z0)), z0)] + [q for q in P if q[1] > z0 + .5]
    L = [crisp(moonlit(turn(P, n, C(wall or first('wall'))), 0, h, mid=wall, seed=seed), 40)]; k = r ** .4
    L += [collar(rf(h * q), h * q, .42 * k, .14 * k, n) for q in rings] + [gold(collar(r * head * .97, hd + (h - hd) * .27, .30 * k, .17 * k, n, GOLD))] + ([] if far else [collar(r * head * .98, h - .15, .40 * k, .22 * k, n)])
    for i, (z, a) in enumerate(wins): L.append(round_at(lancet(w, wh, glass if not isinstance(glass, (list, tuple)) else glass[i % len(glass)], seed=i, far=far, n=3), max(rf(z), rf(z + wh)) * lerp(1, math.cos(math.pi / n), .6) + .02, z, a))
    for i in range(top): zz = hd + (h - hd) * .44; ww = min(w * .95, r * head * TAU / max(top, 1) * .42); L.append(round_at(lancet(ww, (h - zz) * .80, topglass, bars=(0, 0 if far else 1), n=3, f=.13, d=.16, far=far), r * head * .985 * (1 - .02 * far) + .02, zz, i * 360 / top + (seed * 31) % 40))
    if plinth: L.append(foot_round(r * base, plinth, seed + 7))
    if stones: L.append(stone(stones, on_round(lambda z: rf(z) - .06, max(1.2, (z0 or 0) + 1), hd * .95, no=[(a, z, w * .5 + .35, wh + .3) for z, a in wins]), seed + 40, (r * .36, r * .19)))
    s = fuse(L); H = at(hat(r * head * over, rh, kind, tip, tile, cols, n_stars, seed, fin, seg=max(n, 12), starr=starr, lip=lip, deck=4 if far else 5), (0, 0, h)); s = fuse([s, H]); s = warp(s, lean(lean_, h=h)); return at(s, (*c, 0))
def round_at(s, r, z, a): return at(at(s, (0, -r, z)), (0, 0, 0), (0, 0, a))
def tooth(h=1.6, w=1.5, d=.6, cap=True):
    """a merlon like a petal, a gold bead on it"""
    o = [(-w / 2, 0), (w / 2, 0), (w * .56, h * .35), (w * .36, h * .72), (0, h), (-w * .36, h * .72), (-w * .56, h * .35)]; s = crisp(slab(o, d, .06, C(BLUE)), 35); dye(s, PALE, ss(.2, 1.0, s.p[:, 2] / h)); s.a[:] = .80; return fuse([s] + ([gold(ball((0, 0, h + .10), .16, GOLD, 6, 4))] if cap else []))
def lamp_(k=1.0, col=AMBER, a=.10):
    """a light in a gold cage, hanging from the nought"""
    g = shard(.62 * k, .20 * k, 6, col, '#ffe9a8', a, 2, tip=.42, base=.42); return fuse([at(g, (0, 0, -.98 * k)), gold(turn([(.26 * k, -.34 * k), (.18 * k, -.20 * k), (.05 * k, -.08 * k), (.03 * k, .02 * k)], 6, GOLD)), gold(turn([(.0, -1.10 * k), (.16 * k, -1.02 * k), (.17 * k, -.92 * k)], 6, GOLD))])
def flagcloth(w, h, seed=0, rune=2, col='#d02a80', trim='#ffc24a', cut='swallow'):
    """(a gold rod, its cloth with one of our signs in gold): the top's middle at the nought, face to -y; both keep some light"""
    s = banner(w, h, C(col), C(trim), seed, .05 * w, cut, n=5, m=7); s.w = np.clip(-s.p[:, 2] / h, 0, 1); s.k[:] = (seed * .37) % 1; dye(s, tone(C(col), .72), ss(-h * .5, -h, s.p[:, 2]) * .5); s.a[:] = .62; e = at(sign(rune, w * .62, .13, .03, '#ffd66a', .22), (0, -.09 * w - .03, -h * .42 - w * .31)); e.w = np.clip(-e.p[:, 2] / h, 0, 1); e.k[:] = (seed * .37) % 1
    return gold(fuse([at(turn([(.05, 0), (.05, w * 1.2)], 5, GOLD), (-w * .6, 0, 0), (0, 90, 0))] + [ball((q * w * .62, 0, 0), .11, GOLD, 6, 4) for q in (-1, 1)])), fuse([s, e])
# ---------------------------------------------------------------- the one who sleeps
def sleeper(P, R, seed=0, col='#2fbccc', light='#a4f8ee', belly='#e8e0ff', spine='#ffb030', seg=34, sides=9, head_yaw=None, wing=None, k=None, plates=16, wingside=1):
    """a dragon asleep: P from the tip of its tail over its back to where the neck ends, R how thick at each; its chin lies flat at the last point. k: the head's size; wing: (t, length, yaw, drop) one wing laid over its flank"""
    P = np.asarray(P, float); s = pipe(P, R, sides, seg, C(col), ends=('tip', 'round')); s.normals(); up = s.n[:, 2]; dye(s, belly, ss(.0, -.65, up)); dye(s, light, ss(.45, .95, up) * .35); q = noise(s.p[:, 0] * 1.4 + seed, s.p[:, 1] * 1.4, s.p[:, 2] * 1.4); dye(s, '#2a5ac8', ss(.5, .8, q) * .5 * ss(-.2, .3, up)); s.a = np.minimum(s.a, .72); L = [s]; Q = np.array([spline(P, t) for t in np.linspace(0, 1, 80)]); R0 = np.interp(np.linspace(0, 1, 80), np.linspace(0, 1, len(R)), R); D = unit(np.gradient(Q, axis=0))
    for i in range(plates): j = int(lerp(5, 74, i / (plates - 1))); u = unit(V(0, 0, 1) - D[j] * D[j][2]); h = R0[j] * .85 + .06; p = Q[j] + u * R0[j] * .86; o = [(-.42 * h, 0), (.42 * h, 0), (-.30 * h, h)]; m = np.stack([D[j], unit(np.cross(u, D[j])), u], 1); b = crisp(slab([(-x, z) for x, z in o], h * .22, .01, C(spine)), 30); b.a[:] = .5; L.append(at(b, p, m))
    k = k or R[-1] * 2.1; e = P[-1]; d = D[-1]; yaw = math.degrees(math.atan2(d[1], d[0])) + 90 if head_yaw is None else head_yaw; L.append(at(dragonhead(col, light, belly), e, (0, 0, yaw), k))
    if wing: L.append(foldwing(Q, D, R0, *wing, side=wingside, col='#3a3ac8', bone=light))
    return fuse(L)
def dragonhead(col, light, belly):
    """a sleeping head at size 1: from its nape at the nought to the tip of its nose 1.5 along -y; chin at z -.32"""
    F = [(.10, .30, .28, .02), (-.22, .42, .38, .05), (-.52, .36, .32, .0), (-.85, .23, .21, -.08), (-1.18, .22, .19, -.11), (-1.42, .15, .13, -.13)]; n = 10; A = np.arange(n) / n * TAU; rings = [np.stack([np.cos(A) * w, A * 0 + y, z + np.sin(A) * h * np.where(np.sin(A) < 0, .82, 1)], 1) for y, w, h, z in F]; s = outside(loft(rings, C(col), (True, True))); s.normals(); dye(s, belly, ss(-.02, -.5, s.n[:, 2])); dye(s, light, ss(-.6, -1.4, s.p[:, 1]) * .55); s.a[:] = .72; L = [s]
    for x in (1, -1):
        L += [horn([(x * .20, -.02, .30), (x * .36, .34, .46), (x * .40, .72, .40), (x * .30, .98, .60)], .10, 6, '#ffe6b0', 5), horn([(x * .34, -.10, .10), (x * .58, .14, .12), (x * .70, .40, .22)], .065, 5, '#ffe6b0', 3), pipe([(x * .325, -.36, .20), (x * .385, -.45, .10), (x * .365, -.58, .06), (x * .30, -.68, .10)], [.018, .034, .034, .016], 4, 6, '#fff2b8'), ball((x * .10, -1.36, -.02), (.035, .05, .03), '#ffb050', 5, 3), two(kites([(x * .36, .02, .12)], [(x * 1.0, .55, .35)], [(0, -.6, 1)], .30, .52, col, light, .45, .12, 0))]; L[-3].a[:] = .15; L[-2].a[:] = .1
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
