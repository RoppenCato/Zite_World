"""Builders for towns: walls, windows, doors, curved tiled roofs, towers with bell roofs, balconies, banisters, flowers, flags. All cheap: a window 100 triangles, a tile 10, a stone 12.
z up, the front to -y, nought in the middle on the ground (as in zw.py). A builder gives back a Skin (or a list); set it with at(s, p, r).
    look(roof=.., wall=.. ...)     the style all builders use from then on (ST)
    block((w, d, h), p)  bar(a, b, w, t)  sweep(P, w, t, up)  band(w, d, z)          stones, bars, mouldings
    win(w, h)  door()  balcony(w)  balus(P)  steps(w, n)  arch(...)  arcade(...)  quoins(...)
    shingle(S, rows, n)  gable(w, d, h)  bell(r, h, kind)  dormer(w)  finial(h)      roofs: S(u, v) any surface, u along, v down
    tower(r, h, ...)  bush(p, r)  hang(p, l)  flag(l)  drape(w, h)
    done(path, solids, cloths)     the last hand (finish), a check that nothing is inside out, the file"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gems import *
def rng(s): return np.random.RandomState(int(s) % 99991)
zw.rng = rng
ST = {}
def look(**k): ST.update(k); return ST
CROWN = dict(wall='#ffe9c0', stone=('#f5e8d2', '#f2e0c8', '#e6daea'), trim='#fbf1e2', roof=('#17a5a8', '#22bdb6', '#38d2c4', '#1793a8'), wood='#8d5b52', leaf='#2a78b8', glass='#ffbe55', metal='gold', green=('leafdark', 'leaf', 'leaf2'), bloom=('#ff7fb8', '#ffa9d0', '#ffffff'), cloth=('#2f6fe0', 'gold'), under='#a58ac0', plinth=('#e6d8f2', '#d8caf0', '#f0e0ea'))
look(**CROWN)
def pick(g, c, l=.05, h=5): c = c if isinstance(c, (list, tuple)) else [c]; return tone(C(c[g.randint(len(c))]), g.uniform(1 - l, 1 + l), g.uniform(.92, 1.1), g.uniform(-h, h))
# ---------------------------------------------------------------- plain pieces
_BF = [((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)), ((1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)), ((-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)), ((1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)), ((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), ((-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1))]
_BP = np.array(_BF, float).reshape(-1, 3); _BI = np.array([(i * 4 + a, i * 4 + b, i * 4 + c) for i in range(6) for a, b, c in ((0, 1, 2), (0, 2, 3))])
def block(size, p=(0, 0, 0), col='trim', top=1.0, rz=0.0, sit=True, wob=0.0, seed=0, a=None):
    """a hewn stone or board, 12 triangles; p: the middle of its foot (sit) or its middle; top: its upper end against its lower, a number or (x, y)"""
    size = np.asarray(size, float); q = _BP * size / 2; t = np.broadcast_to(np.asarray(top, float), 2); up = _BP[:, 2] > 0; q[up, :2] *= t
    if wob: g = rng(seed); j = g.uniform(-wob, wob, (8, 3)); q = q + j[((_BP + 1) / 2 @ [1, 2, 4]).astype(int)]
    if sit: q[:, 2] += size[2] / 2
    s = Skin(q, _BI.copy()); s = paint_(s, ST.get(col, col) if isinstance(col, str) else col); s.normals(); s = at(s, p, (0, 0, rz)) if rz or np.any(p) else s
    if a is not None: s.a[:] = a
    return s
def paint_(s, col): c = col[0] if isinstance(col, (list, tuple)) and isinstance(col[0], str) else col; s.paint(C(c)); return s
def bar(a, b, w, t=None, col='trim', up=(0, -1, 0), a_=None):
    a, b = np.asarray(a, float), np.asarray(b, float); s = block((w, t or w, np.linalg.norm(b - a)), col=col, sit=False); s = at(s, (a + b) / 2, aim(b - a, up))
    if a_ is not None: s.a[:] = a_
    return s
def sweep(P, w, t, up=(0, 0, 1), col='trim', closed=False, ends=True, prof=None, mid=0.0):
    """a moulding, a rail, a border: a rectangle w broad and t thick (along `up`, mid: how far off the line) led along P. up: a vector, or one for each point; prof: another outline [(across, up) ..] against the clock"""
    P = np.asarray(P, float); n = len(P); D = unit((np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)); U = np.broadcast_to(np.asarray(up, float), P.shape); X = unit(np.cross(D, U)); U = np.cross(X, D); pr = np.array(prof if prof is not None else [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)], float) + [0, mid]
    k = np.ones(n); d1 = unit(P - np.roll(P, 1, 0)); d2 = unit(np.roll(P, -1, 0) - P); c = np.clip((d1 * d2).sum(1), -.6, 1); m = 1 / np.sqrt((1 + c) / 2); k = m if closed else np.concatenate([[1], m[1:-1], [1]])
    ring = P[:, None] + X[:, None] * (pr[None, :, :1] * k[:, None, None]) + U[:, None] * pr[None, :, 1:]; ring = np.concatenate([ring, ring[:1]]) if closed else ring
    s = loft(ring[:, ::-1], 'white', (ends and not closed, ends and not closed)); s = paint_(s, ST.get(col, col) if isinstance(col, str) else col); return crisp(s, 40)
def band(w, d, z, h=.28, out=.14, col='trim', r=0.0):
    """a string course round a body w by d"""
    return at(box((w + 2 * out, d + 2 * out, h), min(.07, h * .3), C(ST.get(col, col) if isinstance(ST.get(col, col), str) else ST.get(col)[0])), (0, 0, z)) if 0 else crisp(box((w + 2 * out, d + 2 * out, h), min(.07, h * .3), C(first(col)), at_=(0, 0, z)), 30)
PLASTER = .80      # walls give a little light of their own: in the shade they stay warm, never grey
def lit(s, a=None): s.a = np.minimum(s.a, PLASTER if a is None else a); return s
def first(c): c = ST.get(c, c) if isinstance(c, str) else c; return c[0] if isinstance(c, (list, tuple)) and isinstance(c[0], str) else c
def body(w, d, h, z=0.0, col='wall', taper=.985, belly=.0, cuts=(3, 3, 3), bev=.12, c=(0, 0)):
    """a plastered body from z up; its foot goes down with stones of its own (footing)"""
    s = box((w, d, h), bev, C(first(col)), cuts, top=taper, belly=belly); s.p += [c[0], c[1], z + h / 2]; return lit(crisp(s, 40))
def footing(w, d, h=.7, down=1.5, c=(0, 0), seed=0, size=1.1, out=.16, stones=True):
    """the hewn stones a house stands on, h high, from `down` below"""
    g = rng(seed); L = [block((w + out, d + out, h + down - .06), (c[0], c[1], -down), 'plinth')]
    if stones:
        for ax, l, o in ((0, w, d), (1, d, w)):
            for sg in (-1, 1):
                x = -l / 2 - out / 2
                while x < l / 2 + out / 2 - .05:
                    e = min(size * g.uniform(.7, 1.4), l / 2 + out / 2 - x); e = l / 2 + out / 2 - x if l / 2 + out / 2 - x - e < .4 else e; q = g.uniform(.05, .15); s = block((e - .05, .3, h + .25), (0, 0, -.25), pick(g, ST['plinth']), (.97, .8), wob=.02, seed=g.randint(9999)); m = x + e / 2; x += e
                    L.append(at(s, (c[0] + m, c[1] + sg * (o / 2 + out / 2 + q - .12), 0), (0, 0, 0 if sg < 0 else 180)) if ax == 0 else at(s, (c[0] + sg * (o / 2 + out / 2 + q - .12), c[1] + m, 0), (0, 0, 90 if sg > 0 else -90)))
    return fuse(L)
def quoins(w, d, h, z=0.0, c=(0, 0), sh=.62, seed=0, col='stone', corners='nesw', size=.62, out=.07):
    """hewn stones at the corners, long and short by turns. corners: letters among a (front left), b (front right), c (back right), d (back left); 'nesw' all"""
    g = rng(seed); L = []; n = max(1, round(h / sh)); sh = h / n; Q = {'a': (-1, -1), 'b': (1, -1), 'c': (1, 1), 'd': (-1, 1)}
    for k in ('abcd' if corners == 'nesw' else corners):
        sx, sy = Q[k]
        for i in range(n):
            a, b = (size * 1.35, size * .8) if (i + (k in 'bd')) % 2 else (size * .8, size * 1.35); a *= g.uniform(.9, 1.12); b *= g.uniform(.9, 1.12); L.append(block((a, b, sh - .035), (c[0] + sx * (w / 2 + out - a / 2), c[1] + sy * (d / 2 + out - b / 2), z + i * sh), pick(g, ST[col] if isinstance(col, str) else col, .03, 4), wob=.012, seed=g.randint(9999)))
    return fuse(L)
def archline(w, h, n=5, kind='round'):
    """an opening's outline from its lower left up and over to its lower right: [(x, z) ..]; kind: round, point, flat (a low bow), ogee"""
    r = w / 2; t = np.linspace(math.pi, 0, n * 2 - 1 if kind != 'round' else n + 2)
    if kind == 'round': a = [(r * math.cos(q), h - r + r * math.sin(q)) for q in t]
    elif kind == 'flat': a = [(r * math.cos(q), h - r * .35 + r * .35 * math.sin(q)) for q in t]
    else:
        H = r * 1.45; a = []
        for q in np.linspace(0, 1, n): x = -r + r * q; a.append((x, h - H + H * (math.sin(q * math.pi / 2) ** .9 if kind == 'point' else (.5 - .5 * math.cos(q * math.pi)) * .55 + .45 * q ** 1.6)))
        a = a + [(-x, z) for x, z in a[-2::-1]]
    return np.array([(-r, 0)] + a + [(r, 0)])
def frame(o, f=.16, d=.14, col='trim', stones=0, seed=0, key=False, shut=False):
    """a stone border f broad along an outline [(x, z)] at the wall y = 0, standing out d; stones: cut into so many wedges of two tones"""
    o = np.asarray(o, float); D = np.gradient(o, axis=0); e1 = unit(np.diff(o, axis=0)); n1 = np.concatenate([e1[:1], e1]); n2 = np.concatenate([e1, e1[-1:]]); N1 = np.stack([-n1[:, 1], n1[:, 0]], 1); N2 = np.stack([-n2[:, 1], n2[:, 0]], 1); m = unit(N1 + N2); k = 1 / np.maximum((m * N1).sum(1), .5); q = o + m * (f * k)[:, None]
    ring = np.stack([np.stack([o[:, 0], o[:, 0] * 0 + .04, o[:, 1]], 1), np.stack([o[:, 0], o[:, 0] * 0 - d * .65, o[:, 1]], 1), np.stack([q[:, 0], q[:, 0] * 0 - d, q[:, 1]], 1), np.stack([q[:, 0], q[:, 0] * 0 + .04, q[:, 1]], 1)], 1); s = loft(ring, 'white', (True, True)); s = paint_(s, first(col)); s = outside(crisp(s, 30))
    if stones: g = rng(seed); c2 = C(ST['stone'][1]); i = np.round(((s.p[:, 0] ** 2 + s.p[:, 2] ** 2) ** .5) * 0 + np.arctan2(s.p[:, 2] - o[:, 1].max() * .5, s.p[:, 0]) * stones / math.pi); dye(s, c2, (i % 2 == 0) * .7)
    return s
GLASS = dict(warm=('#ff9a2e', '#ffc964', '#ffe9a8'), blue=('#2f7fe8', '#5fc8ff', '#c8f4ff'), rose=('#e84f9a', '#ff8fc0', '#ffd8ea'), violet=('#7a3df0', '#b07aff', '#ecd6ff'), dark=('#2a3a80', '#3f5fae', '#6f9ae0'), green=('#1fae8a', '#5fe0b8', '#d8ffe8'))
def pane(o, glass='warm', y=-.02, a=.22, stained=None, seed=0):
    """the lit glass within an outline [(x, z)]"""
    o = np.asarray(o, float); c = np.array([o[:, 0].mean() * 0, (o[:, 1].min() + o[:, 1].max()) * .45]); n = len(o); g = rng(seed); lo, md, hi = (C(q) for q in (GLASS[glass] if isinstance(glass, str) and glass in GLASS else (glass,) * 3))
    if stained:
        P, F, K = [], [], []; mid = c + (o - c) * .48
        for i in range(n):
            j = (i + 1) % n
            for tri in ((c, mid[j], mid[i]), (mid[i], mid[j], o[j]), (mid[i], o[j], o[i])): k = len(P); P += [(q[0], y, q[1]) for q in tri]; F.append((k, k + 1, k + 2)); K += [pick(g, stained, .10, 8)] * 3
        s = Skin(np.array(P), F); s.c = np.array(K)
    else: p = np.concatenate([[c], o]); s = Skin(np.stack([p[:, 0], p[:, 0] * 0 + y, p[:, 1]], 1), [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]); t = np.clip((p[:, 1] - o[:, 1].min()) / np.ptp(o[:, 1]), 0, 1); s.c = np.where(np.arange(n + 1)[:, None] == 0, hi, mix(np.broadcast_to(lo, (n + 1, 3)), np.broadcast_to(md, (n + 1, 3)), t))
    s.n = np.tile(V(0, -1.0, 0), (len(s.p), 1)); T = s.p[s.f[0]]; s.f = s.f if np.cross(T[1] - T[0], T[2] - T[0])[1] < 0 else s.f[:, ::-1]; s.a[:] = a; return s
def win(w=.9, h=1.5, glass='warm', kind='round', f=.13, d=.13, bars=(1, 2), sill=True, shutters=None, flowers=0, stained=None, a=.22, seed=0, n=3, col='trim', key=False, barcol=None, out=.03):
    """a window standing on the nought against the wall y = 0: arch, lit glass, bars, sill; shutters: a colour; flowers: how many leaves in a box beneath it; out: how far the glass stands before the wall (lapped boards and flaring walls need .055)"""
    o = archline(w, h, n, kind); L = [frame(o, f, d, col), pane(o, glass, -.02 - out, a=a, stained=stained, seed=seed)]; bc = barcol or tone(C(first('trim')), .93)
    for i in range(bars[0]): x = w * ((i + 1) / (bars[0] + 1) - .5); L.append(block((.055, .05, h - .02 - (0 if abs(x) < .01 else abs(x) * .5)), (x, -.035 - out, 0), bc))
    for i in range(bars[1]): L.append(block((w, .05, .055), (0, -.035 - out, (h - w * .4) * (i + 1) / (bars[1] + .35)), bc))
    if sill: L.append(block((w + f * 2 + .16, d + .16, .13), (0, -(d + .16) / 2 + .02, -.13), col))
    if key: L.append(block((f * 1.5, d + .12, f * 2.2), (0, -(d + .12) / 2 + .02, h - f * .3), col, (1.35, 1)))
    if shutters is not None:
        for sg in (-1, 1): hh = h - w * .22; L += [block((w * .52, .06, hh), (sg * (w / 2 + f + w * .27), -.07, 0), shutters), block((w * .40, .05, .10), (sg * (w / 2 + f + w * .27), -.11, hh * .22), sunny(C(shutters), .8)), block((w * .40, .05, .10), (sg * (w / 2 + f + w * .27), -.11, hh * .72), sunny(C(shutters), .8))]
    if flowers: L.append(at(flowerbox(w + f * 2, flowers, seed), (0, -d - .05, -.12)))
    return fuse(L)
def flowerbox(w, n=26, seed=0, col=None, bloom=None):
    """a box of flowers, its back at y = 0, top at z 0"""
    g = rng(seed + 77); L = [block((w, .30, .26), (0, -.15, -.26), col or 'wood', (1.04, 1.12))]; m = max(2, round(w / .45)); L.append(bush([((i + .5) / m * w - w / 2, -.17 - g.uniform(0, .06), .05 + g.uniform(-.02, .06), .27, .22, .22) for i in range(m)], int(n * 1.25), .20, seed, bloom, .72)); return fuse(L)
def heads(P, N, r, col, heart='#ffd84a', n=5, seed=0, sway=.35, cup=.28):
    """round flower heads, flat fans of n petals (2n triangles each), at P and looking along N: r one size or one a head, col one colour or one a head"""
    P, N = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(N, float)); m = len(P); g = rng(seed); N = unit(np.broadcast_to(N, P.shape) + 0.0); r = np.broadcast_to(np.asarray(r, float), (m,)); X = unit(np.cross(N, np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.0]], [[0, 1.0, 0]]))); Y = np.cross(N, X); k = 2 * n; o = g.uniform(0, TAU, m)
    q = [P + N * (r * .02)[:, None]]
    for i in range(k): a = o + i / k * TAU; w = (1.0 if i % 2 == 0 else .80) * r; q.append(P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * w[:, None] + N * (r * (cup if i % 2 == 0 else cup * .35))[:, None])
    p = np.stack(q, 1).reshape(-1, 3); f0 = np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]); s = Skin(p, (np.arange(m)[:, None, None] * (k + 1) + f0[None]).reshape(-1, 3)); s.n = np.repeat(unit(N + [0, 0, .25]), k + 1, 0); c = np.broadcast_to(C(col), (m, 3)); s.c = np.repeat(c, k + 1, 0).copy(); t = np.tile([0.0] + [1.0 if i % 2 == 0 else .35 for i in range(k)], m); s.c = mix(tone(s.c, .80, 1.15), sunny(s.c, .5), t); s.c[::k + 1] = tone(c, .62, 1.2) if heart is None else C(heart); s.w = np.full(len(p), float(sway)); s.k = np.repeat(g.rand(m), k + 1); s.leaf = True; return s
def blooms(P, N, r, col, heart='#ffce3a', n=5, seed=0, sway=.35, cup=22):
    """flower heads of n round petals each and a raised heart (4n + 6 triangles), for what stands near one"""
    P, N = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(N, float)); m = len(P); g = rng(seed); N = unit(np.broadcast_to(N, P.shape) + 0.0); r = np.broadcast_to(np.asarray(r, float), (m,)); X = unit(np.cross(N, np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.0]], [[0, 1.0, 0]]))); Y = np.cross(N, X); o = g.uniform(0, TAU, m); c = np.broadcast_to(C(col), (m, 3)); e = math.radians(cup); L = []
    for i in range(n):
        a = o + i / n * TAU; D = X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]; q = leaves(P + D * (r * .10)[:, None] + N * (r * .03 * (i % 2))[:, None], unit(D * math.cos(e) + N * math.sin(e)), unit(N * math.cos(e) - D * math.sin(e)), r * 1.05, r * .95, tone(c, .82, 1.1), sunny(c, .7), sway, -.10, seed + i, True, k=np.arange(m) / m); L.append(q)
    k = 6; h = [P + N * (r * .34)[:, None]] + [P + (X * math.cos(i / k * TAU) + Y * math.sin(i / k * TAU)) * (r * .27)[:, None] + N * (r * .10)[:, None] for i in range(k)]; p = np.stack(h, 1).reshape(-1, 3); f0 = np.array([(0, 1 + i, 1 + (i + 1) % k) for i in range(k)]); b = Skin(p, (np.arange(m)[:, None, None] * (k + 1) + f0[None]).reshape(-1, 3)); b.c[:] = C(heart); b.w = np.full(len(p), float(sway)); b.k = np.repeat(np.arange(m) / m, k + 1); L.append(b); return fuse(L)
def bush(puffs, n=40, size=.25, seed=0, bloom=None, share=.55, green=None, sides=5, near=False):
    """green with round blossoms on it. near: every head of single petals, for what stands beside one"""
    g = rng(seed); b = bloom or ST['bloom']; b = b if isinstance(b, (list, tuple)) else [b]; L = [crown(puffs, green or ST['green'], max(6, int(n * (1 - share) * (2.6 if near else 1.15))), size * 1.05, seed, sides=sides, round_=True, aspect=.66, heart=.70 if near else .76, droop=.1, sway=.35, low=-.7)]; Q = [np.array([*q, q[3], q[3]] if len(q) == 4 else q, float) for q in puffs]; m = max(2, int(round(n * share * .42 / len(Q))))
    for i, q in enumerate(Q):
        d = on_ball(m, seed * 3 + i * 5, -.35); d = unit(d + g.normal(0, .12, d.shape)); P = q[:3] + d * q[3:6] * 1.04; c = np.array([mix(C(b[(seed + g.randint(2)) % len(b)]), C('white'), .16 * g.rand()) for _ in d])
        if near: L.append(blooms(P + d * .02, unit(d + [0, 0, .25]), size * g.uniform(.50, .66, len(d)), c, seed=seed + i))
        else: L.append(heads(P, d, size * g.uniform(.46, .66, len(d)), c, seed=seed + i))
    return fuse(L)
def hang(p, l=2.0, r=.45, n=50, seed=0, col=None, out=(0, -1, 0), green=False):
    """a hanging cluster of blossom (wisteria) or of leaves, from p down"""
    g = rng(seed); p = np.asarray(p, float); c = col or ('#b06af0', '#d9a4ff', '#f6e2ff'); t = np.sort(g.uniform(0, 1, n)); a = g.uniform(0, TAU, n); rr = r * (1 - t) ** .7 * g.uniform(.5, 1, n) + .04; d = np.stack([np.cos(a), np.sin(a), a * 0], 1); P = p + d * rr[:, None] + np.stack([t * 0, t * 0, -t * l], 1); q = np.array([lab(C(k)) for k in c]); col_ = unlab(np.stack([np.interp(1 - t + g.normal(0, .12, n), [0, .5, 1], q[:, i]) for i in range(3)], 1)) if not green else np.array([pick(g, ST['green']) for _ in range(n)]); D = unit(d * .7 + [0, 0, -1])
    if not green: k = g.rand(n) < .62; return heads(P[k], unit(d[k] + g.normal(0, .3, (int(k.sum()), 3)) + [0, 0, -.1]), (.15 - .06 * t[k]) * g.uniform(.8, 1.15, int(k.sum())) * min(1, .55 + r), col_[k], sunny(C(c[1]), .9), 5, seed, .5)
    s = leaves(P, D, unit(d + [0, 0, .5]), .17 + .1 * (1 - t), .24, col_, sway=.5, seed=seed, round_=True); s.w = np.repeat(t, len(s.p) // n) * .7; return s
def vine(P, n=60, size=.3, spread=.35, seed=0, bloom=None, share=.25, N=(0, -1, 0)):
    """leaves that climb along the points P on a wall that looks to N"""
    g = rng(seed); P = np.asarray(P, float); T = g.uniform(0, 1, n); Q = np.array([spline(P, t) for t in T]); N = np.asarray(N, float); X = unit(np.cross((0, 0, 1.0), N)); a = g.normal(0, spread, n); b = g.normal(0, spread, n); Q = Q + X * a[:, None] + np.outer(b, (0, 0, 1)) + N * g.uniform(.05, .22, (n, 1)); D = unit(X * g.normal(0, .8, (n, 1)) + np.array([0, 0, -1]) + N * .25); c = np.array([pick(g, ST['green'], .06) for _ in range(n)]); bl = bloom or ST['bloom']; k = g.rand(n) < share * .75; h = ~k; o = [leaves(Q[h], D[h], unit(N + [0, 0, .35]), size * .72, size, c[h], sway=.25, seed=seed, round_=True)]
    if k.any(): o.append(heads(Q[k] + N * .08, unit(np.broadcast_to(N, Q[k].shape) + g.normal(0, .25, Q[k].shape) + [0, 0, .2]), size * g.uniform(.42, .60, int(k.sum())), np.array([pick(g, bl) for _ in range(int(k.sum()))]), seed=seed, sway=.2, heart=None))
    return fuse(o)
def steps(w, n, rise=.2, run=.34, col='stone', seed=0, down=1.0, sides=None):
    """n steps up to z = n * rise, whose upper edge is at y = 0; they come out to -y"""
    g = rng(seed); return fuse([block((w + (n - i) * .0, run * (n - i) + .02 if i else run * n, rise + (down if i == 0 else 0)), (0, -run * (n - i) / 2, i * rise - (down if i == 0 else 0)), pick(g, ST[col], .03, 3)) for i in range(n)])
def lantern(p=(0, 0, 0), k=1.0, arm=0.0, glass='#ffd06a', col='gold'):
    """a small lit lantern hanging from p; arm: the bracket's length from a wall behind (+y)"""
    m = lambda s: metal(s, ST['metal'] if col == 'gold' else col); g = turn([(.10, -.52), (.15, -.42), (.15, -.18), (.09, -.12)], 6, glass); g.a[:] = .04; g.c[:] = C(glass); L = [g, m(crisp(turn([(.0, -.60), (.13, -.52), (.09, -.50)], 6), 40)), m(crisp(turn([(.21, -.16), (.13, -.06), (.03, .02)], 6), 40))]; 
    if arm: L += [m(sweep([(0, arm, .10), (0, arm * .4, .16), (0, 0, .06), (0, 0, -.02)], .05, .05, (1, 0, 0)))]
    return at(fuse(L), p, (0, 0, 0), k)
def door(w=1.3, h=2.4, col=None, glass='warm', f=.24, n=2, lamp=True, seed=0, kind='round', step=2, wide=.6, d=.2):
    """a door on the ground against the wall y = 0, its sill `step` steps up: painted boards, gold bands, a small lit light in it"""
    o = archline(w, h, 5, kind); c = C(col or ST['leaf']); g = rng(seed); L = [frame(o, f, d, 'trim', 7), block((f * 1.3, d + .14, f * 1.9), (0, -(d + .1) / 2, h - .02), 'trim', (1.3, 1))]; m = 4; q = pane(o, 'dark', -.05, 1.0); q.c[:] = dusky(c, .7); L.append(q)
    for i in range(m): x0, x1 = (i / m - .5) * w, ((i + 1) / m - .5) * w; xm = max(abs(x0), abs(x1)); top = (h - w / 2 + math.sqrt(max(0, (w / 2) ** 2 - (min(abs(x0), abs(x1)) * .5 + xm * .5) ** 2))) if kind == 'round' else h - .1; L.append(block((w / m - .03, .07, top - .02), ((x0 + x1) / 2, -.045, .01), tone(c, g.uniform(.92, 1.08))))
    gold = lambda s: metal(s, ST['metal']); L += [gold(block((w * .92, .05, .10), (0, -.09, z))) for z in (h * .16, h * .58)]; L.append(gold(ball((w * .30, -.13, h * .44), .07, n=6, m=4))); 
    e = archline(.42, .42, 3); r = [(x, z + h * .68) for x, z in e]; L += [pane(r, glass, -.095, .1)]
    s = at(fuse(L), (0, 0, step * .2)); Q = [s]
    if step: Q.append(at(steps(w + f * 2 + wide, step, seed=seed), (0, .02, 0)))
    if lamp: Q.append(lantern((w / 2 + f + .38, -.42, h * .92 + step * .2), 1.15, .42))
    return fuse(Q)
# ---------------------------------------------------------------- roofs
def outside(s):
    """closed pieces that came out inside out are turned right"""
    u, inv, vol = right(s); bad = vol < 0; fl = bad[inv]; vs = np.unique(s.f[fl]); s.f = np.where(fl[:, None], s.f[:, ::-1], s.f)
    if s.n is not None and len(vs): s.n = s.n.copy(); s.n[vs] *= -1
    return s
def shingle(S, rows, n, cols=None, lap=.34, thick=.09, seed=0, closed=False, a=1.0, round_=.70, tint=.06):
    """a surface S(u, v) -> points (u across 0..1, v down 0..1) laid with tongues of tile, 10 triangles each; n: how many in a row, or n(v)"""
    g = rng(seed); base = np.array([lab(C(c)) for c in (cols or ST['roof'])]); PP, NN, CC, FF, k0 = [], [], [], [], 0; e = 1e-3
    def Q(u, v): u = u % 1.0 if closed else u; o = np.clip(v, 0, 1); p = S(u, o); x = v - o; return p + ((S(u, np.full_like(u, 1.0)) - S(u, np.full_like(u, 1 - .03))) / .03) * x[..., None] * .9 if (x > 0).any() else p
    for r in range(rows):
        v0, v1 = r / rows, (r + 1) / rows; m = int(n((v0 + v1) / 2)) if callable(n) else n; off = .5 if r % 2 else 0.0; k = np.arange(-1 if off and not closed else 0, m); u0, u1 = (k + off) / m, (k + 1 + off) / m
        if not closed: u0, u1 = np.clip(u0, 0, 1), np.clip(u1, 0, 1); ok = u1 - u0 > .2 / m; u0, u1 = u0[ok], u1[ok]
        N_ = len(u0); w = u1 - u0; j = g.uniform(-.05, .05, N_) / rows; h = v1 - v0; U = u0[:, None] + w[:, None] * np.array([.02, .98, .97, round_, 1 - round_, .03]); VV = np.stack([np.full(N_, max(v0 - .10 * h, 0))] * 2 + [v1 + h * (lap - .32) + j, v1 + h * lap + j, v1 + h * lap + j, v1 + h * (lap - .32) + j], 1); um, vm = (u0 + u1) / 2, np.full(N_, (v0 + v1) / 2); du = Q(um + e, vm) - Q(um - e, vm); dv = Q(um, vm + e) - Q(um, vm - e); X, D = unit(du), unit(dv); N = unit(np.cross(du, dv)); N = N * np.where((N @ V(0, 0, 1)) < 0, -1, 1)[:, None] if not closed else N * np.where((N * (Q(um, vm) - Q(um, vm) * [0, 0, 1] )).sum(1) + N[:, 2] * .2 < 0, -1, 1)[:, None]
        lift = np.array([.05, .05, .95, 1.25, 1.25, .95]) * thick; P = Q(U.ravel(), VV.ravel()).reshape(N_, 6, 3) + N[:, None] * (lift[None, :, None] + g.uniform(-.12, .12, (N_, 1, 1)) * thick); low = P[:, 2:6] - N[:, None] * thick * .95 - D[:, None] * thick * .15; pts = np.concatenate([P, P[:, 2:6], low], 1); nx = np.array([-.35, .35, .45, .22, -.22, -.45]); n1 = unit(N[:, None] + X[:, None] * nx[None, :, None]); n2 = unit(D[:, None] * 1.0 + N[:, None] * .25 + X[:, None] * np.array([.7, .3, -.3, -.7])[None, :, None]); nn = np.concatenate([n1, n2, n2], 1)
        b = base[g.randint(len(base), size=N_)] * np.stack([g.uniform(1 - tint, 1 + tint, N_), g.uniform(.9, 1.1, N_), g.uniform(.9, 1.1, N_)], 1); b = unlab(b); cc = np.stack([dusky(b, .40)] * 2 + [b, sunny(b, .5), sunny(b, .5), b] + [dusky(b, .25)] * 4 + [dusky(b, .7)] * 4, 1); F = np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (6, 10, 7), (7, 10, 11), (7, 11, 8), (8, 11, 12), (8, 12, 9), (9, 12, 13)]); PP.append(pts.reshape(-1, 3)); NN.append(nn.reshape(-1, 3)); CC.append(cc.reshape(-1, 3)); f = (np.arange(N_)[:, None, None] * 14 + F[None]).reshape(-1, 3) + k0; T = pts[0]; f = f if np.cross(T[1] - T[0], T[2] - T[0]) @ N[0] > 0 else f[:, ::-1]; FF.append(f); k0 += N_ * 14
    s = Skin(np.concatenate(PP), np.concatenate(FF)); s.n = np.concatenate(NN); s.c = np.concatenate(CC); s.a[:] = a; return s
def finial(h=1.2, r=.16, col=None, kind='spike', n=5):
    """gold on a roof's end"""
    p = {'spike': [(.5, -.08), (1.0, .02), (.95, .12), (.32, .25), (.85, .40), (.30, .56), (0, 1.0)], 'ball': [(.5, -.1), (.5, .12), (.3, .2), (1.15, .42), (1.3, .6), (1.0, .82), (0, 1.0)]}[kind]; s = crisp(turn([(a * r, z * h) for a, z in p], n), 40); return metal(s, col or ST['metal'])
def gable(w, d, h, over=.55, front=.6, rise=.35, p=1.25, rows=None, tile=.9, cols=None, seed=0, trim='trim', ridge=True, fin=1.2, sheet=.14, thick=.09, hip=0.0, back=True):
    """a swept roof, its ridge along y from the front gable to the back, over walls w (x) by d (y) whose top is at z 0; h: how high the ridge is over them. over, front: how far it stands out at the eaves and the gables; rise: how far the ridge climbs at its ends; p: 1 straight, 1.3 hollow like a tent; hip: how far the gables lean in at the top.
    Gives (skin, z(x): the roof's height over the wall at x, for the gable's wall)"""
    W = w / 2 + over; vw = (w / 2) / W; z0 = h - h; H = h / (1 - (1 - vw) ** p); base = -H * (1 - vw) ** p; zz = lambda x: H * np.clip(1 - np.abs(x) / W, 0, 1) ** p + base; yf = d / 2 + front
    def side(sg):
        def S(u, v): u, v = np.asarray(u, float), np.asarray(v, float); t = 2 * u - 1; y = t * (yf + .35 * (1 - v) * (1 if hip == 0 else 0) - hip * (1 - v)); return np.stack([sg * v * W, y, zz(v * W) + rise * np.abs(t) ** 3 * (1 - .45 * v)], -1)
        return S
    small = w < 3; L = []; slope = math.hypot(W, H); rows = rows or max(3, round(slope / tile)); n = max(3, round(2 * yf / tile))
    for sg in (1, -1):
        S = side(sg); L.append(shingle(S, rows, n, cols, seed=seed + sg, thick=thick)); u, v = np.meshgrid(np.linspace(.004, .996, 3 if small else 6), np.linspace(0, 1.0, 4 if small else 6), indexing='ij'); net = S(u, v) - [0, 0, sheet * .5]; q = cloth(net if sg < 0 else net[::-1], first('under'), sheet); q = outside(crisp(q, 40)); dye(q, dusky(C((cols or ST['roof'])[0]), .35), (q.n[:, 2] > .1) * 1.0); L.append(q)
        for e in ((0.0, 1.0) if back else (0.0,)):
            k = 5 if small else 7; t = np.linspace(0, 1.03, k); P = S(np.full(k, e), np.minimum(t, 1)) ; P = P + (t > 1)[:, None] * (P - P[-2]) * .1; P[:, 1] += (-.05 if e == 0 else .05); L.append(sweep(P, .12, .34, (0, 0, 1), trim, mid=-.04))
    if ridge:
        t = np.linspace(0, 1, 9); P = side(1)(t, t * 0) + [0, 0, .02]; c = tone(C((cols or ST['roof'])[0]), .86, 1.05); L.append(crisp(pipe(P, .11 if small else .17, 5, 7 if small else 12, c, bump=lambda t, a: .16 * (int(t * (7 if small else 12) + .5) % 2)), 60))
    if fin:
        for e, sg in ((0.0, -1), (1.0, 1)): L.append(at(finial(fin), side(1)(np.array([e]), np.array([0.0]))[0] + [0, -sg * .15, .05]))
    return fuse(L), lambda x: zz(np.asarray(x, float))
def gablewall(w, zf, t=.3, col='wall', down=0.0, n=4):
    """the wall under a gable roof, face at y = 0 (thick t inward), its top following zf(x)"""
    x = np.linspace(-w / 2, w / 2, n * 2 + 1); o = [(-w / 2, -down)] + [(w / 2, -down)] + [(q, max(zf(q) - .05, -down + .01)) for q in x[::-1]]; s = slab(o, t, .01, C(first(col))); s.p[:, 1] += t / 2; return lit(crisp(s, 40))
_PR = dict(bell=[(0, 1), (.07, .86), (.16, .70), (.30, .54), (.50, .38), (.62, .24), (.69, .13), (.82, .04), (1.0, -.02)], onion=[(0, 1), (.05, .86), (.14, .74), (.40, .60), (.74, .44), (.86, .29), (.80, .13), (.72, .04), (.86, -.02)], hat=[(0, 1), (.08, .80), (.20, .57), (.38, .33), (.62, .13), (1.0, -.02)], dome=[(0, 1), (.18, .97), (.45, .86), (.72, .66), (.90, .38), (.97, .12), (1.0, 0)], cone=[(0, 1), (.30, .68), (.62, .36), (1.0, 0)], tulip=[(0, 1), (.06, .80), (.15, .62), (.34, .50), (.60, .40), (.74, .26), (.72, .12), (.80, .04), (1.0, -.03)])
def profile(kind, m=60):
    P = np.array(_PR[kind] if isinstance(kind, str) else kind, float); q = np.array([spline(P, t) for t in np.linspace(0, 1, m)]); q[:, 0] = np.maximum(q[:, 0], 0); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); return q, l / l[-1]
def ngon(a, n): return 1.0 if not n else math.cos(math.pi / n) / np.cos((np.asarray(a) + math.pi / n) % (TAU / n) - math.pi / n)
def bell(r, h, kind='bell', rows=None, tile=.75, sides=0, cols=None, seed=0, fin=1.6, lean=(0, 0), nmin=5, thick=.08, turn_=0.0, sheet=True, a=1.0, trim=True, finr=None):
    """a turned roof over a round tower (sides 0) or one of so many sides (4: square, its flats to the front), r at its eaves, h high from z 0; kind: bell, onion, hat, dome, cone, tulip; lean: how far its tip leans"""
    q, l = profile(kind); f = lambda v: np.interp(v, l, q[:, 0]) * r; z = lambda v: np.interp(v, l, q[:, 1]) * h; L_ = np.linalg.norm(np.diff(q * [r, h], axis=0), axis=1).sum()
    def S(u, v): u, v = np.asarray(u, float), np.asarray(v, float); b = u * TAU + (math.pi / sides if sides == 4 else 0); R_ = (f(v) + .02) * ngon(b if sides != 4 else u * TAU + math.pi / 4 * 0, sides); b = u * TAU + turn_; zz = z(v); t = np.clip(zz / h, 0, 1) ** 2; return np.stack([np.cos(b) * R_ + lean[0] * t, np.sin(b) * R_ + lean[1] * t, zz], -1)
    rows = rows or max(4, round(L_ / tile)); n = lambda v: max(nmin, int(round(TAU * f(v) / tile / (2 if sides else 1))) * (2 if sides else 1)); L = [shingle(S, rows, n, cols, seed=seed, closed=True, thick=thick, a=a)]
    if sheet: m = 8 if sides else 12; u, v = np.meshgrid(np.linspace(0, 1, max(m, sides * 2) + 1), np.concatenate([np.linspace(.03, 1, 7)]), indexing='ij'); net = S(u, v); net[..., :2] *= .97; top = net; s = Skin(top.reshape(-1, 3), [t for i in range(u.shape[0] - 1) for j in range(6) for t in ((i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1), (i * 7 + j, (i + 1) * 7 + j + 1, (i + 1) * 7 + j))]); s = paint_(s, dusky(C((cols or ST['roof'])[0]), .5)); e = net[:, -1]; k = len(e); c = e[:-1].mean(0) + [0, 0, .02]; d = Skin(np.concatenate([e, [c]]), [(i + 1, i, k) for i in range(k - 1)]); d = paint_(d, first('under')); s.normals(); s.n = s.n if (s.n * (s.p - s.p.mean(0)) * [1, 1, 0]).sum() > 0 else -s.n; T = s.p[s.f[5]]; s.f = s.f if np.cross(T[1] - T[0], T[2] - T[0]) @ s.n[s.f[5][0]] > 0 else s.f[:, ::-1]; d.normals(); d.f = d.f if d.n[-1][2] < 0 else d.f[:, ::-1]; d.normals(); L += [s, d]
    if trim: u = np.arange(max(12, sides * 3)) / max(12, sides * 3); L.append(sweep(S(u, u * 0 + 1.0) - [0, 0, .05], .12, .16, (0, 0, 1), 'trim', closed=True))
    if fin: L.append(at(finial(fin, finr or .10 + fin * .05), (lean[0], lean[1], h - fin * .06)))
    return fuse(L)
def roof4(w, d, h, kind='bell', over=.6, z=0.0, **k):
    """a four-sided turned roof over a house w by d, going `over` beyond its walls, its eaves at z"""
    r = (min(w, d) / 2 + over) * math.sqrt(2); f = (max(w, d) / 2 + over) / (min(w, d) / 2 + over); return at(bell(r, h, kind, sides=4, nmin=8, **k), (0, 0, z), (0, 0, 0), (f, 1, 1) if w > d else (1, f, 1))
def dormer(w=1.3, h=1.3, d=1.6, rh=1.0, glass='warm', seed=0, col='wall', cols=None, **k):
    """a small house on a roof: its window's wall at y = 0, its foot at z 0, it goes d back"""
    r, zf = gable(w, d, rh, .22, .22, .12, 1.2, tile=.62, seed=seed, fin=.6, cols=cols, thick=.06, back=False); return fuse([body(w, d, h + .6, -.6, col, 1.0, cuts=(1, 1, 1), bev=.04, c=(0, d / 2)), at(gablewall(w, zf, .2, col, n=2), (0, 0, h)), at(win(w * .52, h * .82, glass, sill=True, bars=(1, 1), f=.10, seed=seed, **k), (0, 0, h * .12)), at(r, (0, d / 2, h))])
def chimney(w=.8, h=2.0, seed=0, pots=2):
    L = [block((w, w * .8, h), (0, 0, -.0), 'wall', .94), block((w * 1.2, w, .18), (0, 0, h * .80), 'trim'), block((w * 1.25, w * 1.05, .2), (0, 0, h), 'trim')]
    for i in range(pots): L.append(crisp(turn([(.13, 0), (.17, .05), (.13, .36), (.17, .42), (.10, .43), (.06, .2)], 7, C(ST['roof'][1])), 40)); L[-1].p += [(i - (pots - 1) / 2) * w * .48, 0, h + .2]
    return fuse(L)
# ---------------------------------------------------------------- banisters, balconies, arches, towers
def baluster(h=.72, r=.085, n=5, col='trim'): A = np.arange(n) / n * TAU + math.pi / n; return paint_(loft([np.stack([np.cos(A) * q, np.sin(A) * q, A * 0 + z], 1) for q, z in ((r * .7, 0), (r * 1.3, h * .32), (r * .6, h * .74), (r * 1.1, h))], caps=(False, False)), first(col))
def balus(P, h=1.0, gap=.42, posts=True, col='trim', n=4, r=.09, rail=.24):
    """a banister along the points P (its foot): rail, round balusters, posts at the ends"""
    P = np.asarray(P, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); m = max(1, round(l[-1] / gap)); Q = lambda t: np.array([np.interp(t, l, P[:, i]) for i in range(3)]); L = [sweep(P + [0, 0, h - .08], rail, .16, (0, 0, 1), col), sweep(P + [0, 0, .06], rail * .85, .12, (0, 0, 1), col)]; b = baluster(h - .28, r, n, col); L += [at(b, Q((i + .5) / m * l[-1]) + [0, 0, .12]) for i in range(m)]
    if posts: L += [fuse([block((rail * 1.35, rail * 1.35, h + .08), p, col), block((rail * 1.7, rail * 1.7, .12), p + [0, 0, h + .06], col)]) for p in (P[0], P[-1])]
    return fuse(L)
def balcony(w=2.4, out=1.1, seed=0, flowers=60, door_=True, glass='warm', h=2.3):
    """a rounded balcony on the wall y = 0, its floor at z 0: corbel beneath, banister, flowers over the rail, a lit door behind"""
    a = np.linspace(math.pi, TAU, 9); e = np.stack([np.cos(a) * w / 2, np.sin(a) * out, a * 0], 1); ring = lambda k, z: [(0 + x * k, min(y * k, 0) + .0, z) for x, y in e[:, :2]] + [(w / 2 * k, .15, z), (-w / 2 * k, .15, z)]
    s = crisp(loft(np.array([ring(.12, -1.1), ring(.30, -.85), ring(.45, -.55), ring(.86, -.30), ring(1.0, -.22), ring(1.04, 0)]), C(first('trim'))), 45); L = [outside(s), balus(e * [.95, .92, 1], .95, .36, False)]
    if door_: L.append(win(w * .42, h, glass, bars=(1, 2), sill=False, seed=seed))
    if flowers: g = rng(seed); L.append(bush([(math.cos(b) * w / 2 * .98, math.sin(b) * out * .98, .72 + g.uniform(-.06, .08), .32, .26, .24) for b in np.linspace(math.pi * 1.08, math.pi * 1.92, 6)], flowers, .24, seed)); L.append(vine([(-w * .45, -out * .3, .6), (-w * .2, -out, .3), (0, -out * 1.05, -.05)], 14, .24, .16, seed)); 
    return fuse(L)
def wallarch(W, H, t, w, h, kind='round', col='wall', at_=0.0, n=7):
    """a wall W wide, H high, t thick (y from 0 back to t), with an opening w by h in it; its foot at z 0"""
    o = archline(w, h, n, kind); o = o + [at_, 0]; P = [(-W / 2, 0)] + [tuple(q) for q in o] + [(W / 2, 0), (W / 2, H), (-W / 2, H)]; s = slab(P[::-1], t, .02, C(first(col))); s.p[:, 1] += t / 2; return lit(crisp(s, 35))
def arcade(n, w, h, pier=.7, t=.6, H=None, kind='round', col='wall', capital=True, cols=None, col_h=None, round_=True):
    """n arches in a row, each w wide and h high on round pillars; the wall over them up to H; y from 0 to t, its middle at x 0. Gives (skin, total width)"""
    W = n * w + (n + 1) * pier; H = H or h + .8; sp = h - w / 2 if kind == 'round' else h - w * .35 / 2 if kind == 'flat' else h - w * .72; L = []; P = [(-W / 2, sp)]
    for i in range(n): c = -W / 2 + pier + w / 2 + i * (w + pier); o = archline(w, h, 5, kind)[1:-1]; P += [(x + c, max(z, sp)) for x, z in o]; q = at(frame(archline(w, h, 5, kind)[1:-1], .22, .1, 'trim'), (c, 0, 0)); L.append(q)
    P += [(W / 2, sp), (W / 2, H), (-W / 2, H)]; s = slab(P[::-1], t, .02, C(first(col))); s.p[:, 1] += t / 2; L.append(lit(crisp(s, 35)))
    for i in range(n + 1): x = -W / 2 + pier / 2 + i * (w + pier); r = pier * .40; L.append(at(crisp(turn([(r * 1.5, -.3), (r * 1.5, .22), (r * 1.15, .32), (r * 1.0, .45), (r * .92, sp * .6), (r * .85, sp - .5), (r * 1.1, sp - .42), (r * 1.0, sp - .34), (r * 1.45, sp - .08), (r * 1.5, sp + .02)], 8, C(first('trim'))), 40), (x, t / 2, 0)))
    return fuse(L), W
def ring(r, z, h=.3, out=.16, n=16, col='trim'):
    """a string course round a round tower"""
    return crisp(turn([(r - .1, z - h / 2), (r + out * .6, z - h / 2), (r + out, z - h * .1), (r + out, z + h * .3), (r + out * .5, z + h / 2), (r - .1, z + h / 2)], n, C(first(col))), 35)
def shaft(r0, r1, h, z=0.0, n=16, col='wall', flare=1.12, down=1.5, rows=6, sides=0):
    """a round tower's body: a broad foot, drawn in a little, n corners"""
    P = [(r0 * flare, z - down), (r0 * flare, z + .1), (r0 * (1 + (flare - 1) * .4), z + h * .05 + .3)] + [(lerp(r0, r1, ss(0, 1, t)), z + h * t) for t in np.linspace(.12, 1, rows)]; return lit(turn(P, n, C(first(col))))
def round_win(r, z, turn_, w=.7, h=1.4, **k): return at(at(win(w, h, **k), (0, -r + .03, z)), (0, 0, 0), (0, 0, turn_))
def gallery(r, z, out=.7, h=1.0, n=16, bal=True, col='trim', gap=.5, corbels=10):
    """a walk round a tower at height z on a swelling corbel, with a banister"""
    L = [crisp(turn([(r - .15, z - out * 1.5), (r + .05, z - out * 1.3), (r + out * .35, z - out * .75), (r + out * .85, z - .32), (r + out, z - .26), (r + out + .06, z), (r - .1, z)], n, C(first(col))), 45)]
    for i in range(corbels): L.append(at(block((.22, out * .9, .5), (0, -r - out * .35, z - .82), col, (1, 1.25)), (0, 0, 0), (0, 0, i * 360 / corbels)))
    if bal: a = np.arange(n) / n * TAU; P = np.stack([np.cos(a) * (r + out - .12), np.sin(a) * (r + out - .12), a * 0 + z], 1); m = round(TAU * (r + out) / gap); b = baluster(h - .28, .09, 4, col); L += [sweep(P + [0, 0, h - .08], .22, .16, (0, 0, 1), col, True), *[at(b, (math.cos(q) * (r + out - .12), math.sin(q) * (r + out - .12), z + .04)) for q in np.arange(m) / m * TAU]]
    return fuse(L)
def flag(l=2.2, h=.9, pole=2.6, seed=0, col=None, trim=None, m=9, cut=True, n=4):
    """(a gold pole standing at the nought, its flag's cloth flying to +x)"""
    c, t = col or ST['cloth'][0], trim or ST['cloth'][1]; U, W = np.meshgrid(np.linspace(0, 1, m), np.linspace(0, 1, n), indexing='ij'); hh = h * (1 - .45 * U); z = pole - .12 - (W * hh + (h - hh) * .5) - .10 * U * l * .3; y = .16 * np.sin(U * 6.5 + seed + W * .8) * U * l * .5; x = .06 + U * l * (1 - (.16 * (1 - np.abs(W * 2 - 1)) * (U > .99) if cut else 0)); s = cloth(np.stack([x, y, z], -1), c, .03); u = np.concatenate([U.ravel()] * 2); w = np.concatenate([W.ravel()] * 2); dye(s, t, np.maximum(ss(.80, .90, np.abs(w * 2 - 1)), ss(.88, .95, u))); s.w = u.copy(); s.k[:] = (seed * .37) % 1; p = fuse([metal(crisp(turn([(.05, 0), (.045, pole)], 5), 40), ST['metal']), at(finial(.4, .1), (0, 0, pole))]); return p, outside(s)
def drape(w, h, seed=0, col=None, trim=None, cut='swallow', emblem=None, n=7, m=8, rod=True):
    """(a gold rod, a cloth that hangs from it): top's middle at the nought, face to -y; emblem: a rune's number, in gold"""
    c, t = col or ST['cloth'][0], trim or ST['cloth'][1]; s = banner(w, h, c, t, seed, .05 * w, cut, n=n, m=m); s.w = np.clip(-s.p[:, 2] / h, 0, 1); s.k[:] = (seed * .37) % 1; L = [s]
    if emblem is not None: e = sign(emblem, h * .26, .15, .05, first('trim'), .55) if emblem >= 0 else zite_mark(h * .34); e = at(e, (0, -.06 * w - .04, -h * (.58 if emblem >= 0 else .62))); e.w = np.clip(-e.p[:, 2] / h, 0, 1); e.k[:] = (seed * .37) % 1; L.append(e)
    r = metal(crisp(at(turn([(.045, 0), (.045, w * 1.16)], 5), (-w * .58, -.0, 0), (0, 90, 0)), 40), ST['metal']) if rod else None
    if rod: r = fuse([r] + [metal(ball((q * w * .6, 0, 0), .10, n=6, m=4), ST['metal']) for q in (-1, 1)])
    return r, fuse(L)
def gilt(s): return metal(s, ST['metal'])
def guardian(h=2.7, col='#fbf1e2', seed=0):
    """a stone figure for a niche, cheap: a hooded one in a long robe, both hands on a sword set point down"""
    k = h / 2.7; o = lambda rx, ry, z, y=0: [(rx * math.cos(a), y + ry * math.sin(a), z) for a in np.arange(10) / 10 * TAU]; c = C(col); L = [crisp(loft(np.array([o(.46, .36, 0), o(.40, .31, .5), o(.33, .25, 1.25), o(.40, .27, 1.85), o(.44, .26, 2.02), o(.20, .18, 2.20)]), c, (False, True)), 60), ball((0, -.02, 2.42), (.21, .22, .27), c, 9, 7)]; hood = ball((0, .05, 2.44), (.27, .27, .33), tone(c, .96, 1.05), 9, 7); L.append(hood)
    for sg in (1, -1): L.append(pipe([(sg * .40, 0, 1.92), (sg * .47, -.16, 1.60), (sg * .10, -.40, 1.44)], [.13, .14, .08], 6, 4, c))
    L += [gilt(at(box((.10, .035, 1.42), .012, 'gold', at_=(0, 0, .71)), (0, -.45, .02))), gilt(at(box((.52, .07, .08), .02, 'gold', at_=(0, 0, 0)), (0, -.45, 1.40))), gilt(ball((0, -.45, 1.62), .075, n=6, m=4)), pipe([(0, -.45, 1.42), (0, -.45, 1.6)], [.04, .04], 5, 1, 'gold')]; return at(fuse(L), (0, 0, 0), (0, 0, 0), k)
def zite_mark(h, d=.05, col='#9ff5ea', a=.35):
    """the city's sign: the lily of the Zite, its spire apart, over a bow. Middle at x 0, foot at z 0, faces -y"""
    P = [[(0, 0), (.11, .30), (0, .50), (-.11, .30)], [(0, .56), (.10, .72), (0, 1.0), (-.10, .72)]]; o = [slab([(x * h, z * h) for x, z in q], h * d, h * .02, C(col)) for q in P]
    for sg in (1, -1): o += [slab([(x * h * sg, z * h) for x, z in ((.03, .02), (.20, .22), (.26, .58), (.12, .34))], h * d, h * .015, C(col)), slab([(x * h * sg, z * h) for x, z in ((.06, .0), (.32, .12), (.44, .36), (.22, .22))], h * d, h * .015, C(col))]
    s = crisp(outside(fuse(o)), 30); s.a[:] = a; return s
def awning(w, out, drop=.7, cols=('#ff8fb0', '#fff6e8'), z=0.0, n=None, seed=0):
    """a striped cloth over a stall or shop, its upper edge on the wall y = 0 at z; scalloped at the front"""
    n = n or max(4, round(w / .42)); L = []
    for i in range(n): x0, x1 = -w / 2 + i * w / n, -w / 2 + (i + 1) * w / n; U = np.array([0, .33, .66, 1.0, 1.0, 1.0]); xm = (x0 + x1) / 2; net = np.array([[(x0, -out * u, z - drop * u ** .8 - k), (xm, -out * u - (.03 if k else 0), z - drop * u ** .8 - k * 1.45), (x1, -out * u, z - drop * u ** .8 - k)] for u, k in zip([0, .33, .66, 1.0, 1.02], [0, 0, 0, 0, .22])]); s = cloth(net, cols[i % 2], .03); s.w = np.concatenate([np.repeat([0, .25, .5, .8, 1.0], 3)] * 2); s.k[:] = (seed * .37) % 1; L.append(s)
    return outside(fuse(L))
def warp(s, fn):
    """the whole house pushed out of true, its painted edges kept: s one Skin or a list"""
    for q in (s if isinstance(s, (list, tuple)) else [s]):
        if q is not None: q.p = np.asarray(fn(q.p.copy()))
    return s
def lean(k=(0, 0), swell=0.0, h=10.0, twist=0.0):
    """for warp(): leans by k metres at height h, swells in the middle, turns a little"""
    def f(p): t = np.clip(p[:, 2] / h, -.05, 2); a = np.radians(twist) * t; x, y = p[:, 0] * (1 + swell * 4 * t * (1 - np.minimum(t, 1))), p[:, 1] * (1 + swell * 4 * t * (1 - np.minimum(t, 1))); p[:, 0], p[:, 1] = x * np.cos(a) - y * np.sin(a) + k[0] * np.maximum(t, 0) ** 1.4, x * np.sin(a) + y * np.cos(a) + k[1] * np.maximum(t, 0) ** 1.4; return p
    return f
OUT = 'out/game/models/'
def squat(k, z0=2.9):
    """for warp(): what stands over z0 is made k times as high"""
    def f(p): p[:, 2] = np.where(p[:, 2] > z0, z0 + (p[:, 2] - z0) * k, p[:, 2]); return p
    return f
def done(path, solids, cloths=None, extra=None, ground=0.0, check=True, **k):
    """finished, checked, written: path as in names.md; extra: {mesh name: skin or (skin, nought)}"""
    name = path.split('/')[-1]; root = args()[0] if args() else OUT; P = {}; s = fuse(solids); 
    if check:
        u, inv, vol = right(s); bad = [i for i in range(len(u)) if vol[i] < -1e-3]
        if bad: print('   INSIDE OUT in %s: %d pieces, first near %s' % (name, len(bad), s.p[s.f[inv == bad[0]]].mean((0, 1)).round(2)))
    w = (s.a > .95) & (s.c.min(1) > .70); s.a = np.where(w, .86, s.a)      # white stone keeps a little light too, or its shade goes brown
    k = {**dict(ao=.70, low=.28), **k}; P[name] = finish(s, ground=ground, **k); c = fuse(cloths) if cloths else None
    if cloths: c = finish(c, ground=None, ao=.3, edge=.2, low=.25); P['cloth'] = c
    for n, e in (extra or {}).items(): P[n] = (finish(e[0], ground=None, ao=.6), e[1]) if isinstance(e, tuple) else finish(e, ground=None, ao=.6)
    f = os.path.join(root, path + '.glb').replace('\\', '/'); os.makedirs(os.path.dirname(f), exist_ok=True); still(f, P)
