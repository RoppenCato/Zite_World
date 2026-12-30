"""The builder's box for all storybook houses, camps and props (z up, front to -y, metres). Built straight, bent last: put everything on flat walls, then `crook` leans, sags and bulges it all together.
  make(name), run(folder)      a script's models by name; run() makes those asked for (or all) into out/game/models/<folder> (out=<folder> for trials)
  done(parts, **finish)        fuse and finish, once; a dict {'body': .., 'cloth': ..} is painted as one and taken apart again
  board(P, w, t)  swept beam   shell(rings)  wall body   Gable / Cone  roof surfaces S(u, v)   shingle / turf / thatch / deck  what lies on them
  window door steps chimney laid studs (cheap stones) wrap (round a tower)  rail  lantern  string_  blooms posy climber  cat bird snail  sign  crook"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *
from zw import _srgb
MODELS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'out', 'game', 'models'))
HONEY, DARK, CREAM, WARM = '#d18a45', '#8a4f3c', '#fff0d2', '#ffe27a'
CORAL, TURQ, SUNF, VIO, ROSE = ('#ff7a5a', '#f2604e', '#ff9468'), ('#2fd0c8', '#1fb3bd', '#56e0cc'), ('#ffc53d', '#ffae35', '#ffd868'), ('#9a62ee', '#8250d2', '#b483f6'), ('#ff8fc0', '#f0558f', '#ffb0d0')
def rng(seed): return np.random.RandomState(abs(int(seed)) % 4294967291)
import zw as _zw; _zw.rng = rng      # any number will do for a seed, also under nought
JOBS = {}
from zw import metal as _metal
DEEPGOLD = ('#a4482a', '#f0982a', '#ffbe34', '#ffe58a')
def metal(s, kind='steel', *a, **k): return _metal(s, DEEPGOLD if isinstance(kind, str) and kind == 'gold' else kind, *a, **k)      # gold that stays gold in full sun
FOLDER = dict(hearthglade='town/hearthglade', props='props', millbrook='town/millbrook', lanternroot='town/lanternroot', sunblossom='ruins/sunblossom', moonwhisper='ruins/moonwhisper', stiltmere='town/stiltmere', mistveil='ruins/mistveil', emberhall='town/emberhall', rime='town/rime', evernight='ruins/evernight')
def make(*names):
    def d(f):
        for i, n in enumerate(names): JOBS.setdefault(f.__module__, {})[n] = (lambda f=f, i=i: f(i)) if len(names) > 1 else f
        return f
    return d
def build(mod, folder, want=(), out=None):
    """the models of one script, by name (or all, or `tent*`); one that breaks says so and the rest go on"""
    import traceback
    bad = []; g = out or MODELS + '/' + folder
    for n, f in list(JOBS.get(mod, {}).items()):
        if want and not any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in want): continue
        p = g + '/%s.glb' % n; os.makedirs(os.path.dirname(p), exist_ok=True)
        try: still(p, f())
        except Exception: bad.append(n); e = traceback.format_exc().splitlines(); print('  BROKEN', n, '|', ' | '.join(q.strip()[:170] for q in e if 'File' in q and 'build_a' in q)[-420:], '|', e[-1])
    if bad: print('  BROKEN in %s: %s' % (folder, ' '.join(bad)))
def run(folder):
    a = args(); build('__main__', folder, [q for q in a if '=' not in q], next((q[4:] for q in a if q.startswith('out=')), None))
def flat(L):
    if L is None: return []
    if isinstance(L, (list, tuple)): return [z for q in L for z in flat(q)]
    return [L] if len(L.p) else []
def tally(L, n=12):
    """which parts eat the triangles, and where a number went wrong"""
    q = sorted(((len(s.f), i, bool(np.isnan(s.p).any())) for i, s in enumerate(flat(L))), reverse=True); print('  tally', sum(a for a, _, _ in q), q[:n], 'NAN' if any(b for _, _, b in q) else '')
    from collections import Counter
    k = Counter(a for a, _, _ in q); print('  kinds', ' '.join('%dx%d=%d' % (c, a, a * c) for a, c in sorted(k.items(), key=lambda t: -t[0] * t[1])[:16]))
def done(parts, **k):
    if 'tally' in os.environ.get('SHOW', ''): tally(list(parts.values()) if isinstance(parts, dict) else parts)
    if not isinstance(parts, dict): return finish(fuse(parts), **k)
    S = {n: fuse(q) for n, q in parts.items()}; s = finish(fuse(list(S.values())), **k); o, a, b = {}, 0, 0
    for n, q in S.items():
        c, d = a + len(q.p), b + len(q.f); z = Skin(s.p[a:c], s.f[b:d] - a); z.c, z.a, z.w, z.k, z.n = s.c[a:c], s.a[a:c], s.w[a:c], s.k[a:c], s.n[a:c]; o[n] = z; a, b = c, d
    return o
def bent(L, fn):
    """every part pushed by fn(points); leaves keep the way they catch the light"""
    o = []
    for s in flat(L): q = copy(s); q.p = np.asarray(fn(q.p.copy()), float); q.n = s.n if getattr(s, 'leaf', False) else None; q.leaf = getattr(s, 'leaf', False); o.append(q)
    return o
def put(L, p=(0, 0, 0), r=(0, 0, 0), k=1.0):
    o = []
    for s in flat(L): q = at(s, p, r, k); q.leaf = getattr(s, 'leaf', False); o.append(q)
    return o
def crook(L, z0, zr, w=8.0, lean=(0, 0), sag=.2, belly=.03, twist=0, wob=.06, seed=0, c=(0, 0)):
    """a straight house made a storybook one: walls belly out between ground and eaves (z0), the top (zr) leans and turns, the ridge sags in its middle"""
    def fn(p):
        x, y, z = p[:, 0] - c[0], p[:, 1] - c[1], p[:, 2]; t = np.clip(z / zr, 0, 1.4); b = 1 + belly * np.sin(np.clip(z / z0, 0, 1.25) * math.pi * .8); a = np.radians(twist) * t; u, v = x * b, y * b; X, Y = u * np.cos(a) - v * np.sin(a), u * np.sin(a) + v * np.cos(a); g = ss(0, 1, t)
        q = np.stack([X + lean[0] * g * t, Y + lean[1] * g * t, z - sag * np.cos(np.clip(x / w, -.5, .5) * math.pi) * ss(z0 / zr * .7, 1, t)], 1); n = np.stack([noise(p[:, 0] * .45 + seed * 3.1 + i * 31, p[:, 1] * .45 + i * 7, z * .45) - .5 for i in range(3)], 1); return q * [1, 1, 1] + n * 2 * wob * ss(0, .8, z)[:, None] + [c[0], c[1], 0]
    return bent(L, fn)
def bx(size, p=(0, 0, 0), col=HONEY, r=(0, 0, 0)):
    """a plain small box, 12 triangles: bars, straps, laths"""
    h = np.asarray(size, float) / 2; q = np.array([(x, y, z) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * h; s = Skin.of(q, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); return at(crisp(s.paint(C(col)), 30), p, r)
# ---------------------------------------------------------------- timber
def grain(s, seed, L, n, k=.5):
    """streaks along something swept: n corners a ring"""
    m = len(s.p); i = np.arange(m); ring, a = i // n, i % n; u = noise(a * 2.3 + seed * 3.7, ring * .55 + seed, 1.3); dye(s, sunny(s.c, 1.0), ss(.52, .8, u) * k); dye(s, dusky(s.c, .7), ss(.45, .2, u) * k); return s
def board(P, w, t, col=HONEY, up=(0, 0, 1), seg=None, seed=0, bev=.16, caps=True, pale=.45):
    """a beam or board along the points P (bent softly), w wide across `up`, t thick along it (numbers or lists)"""
    P = np.asarray(P, float); seg = seg or (1 if len(P) == 2 else (len(P) - 1) * 3); T = np.linspace(0, 1, seg + 1); Q = P[0] + (P[1] - P[0]) * T[:, None] if len(P) == 2 else np.array([spline(P, u) for u in T]); D = unit(np.gradient(Q, axis=0)); f = lambda v: np.interp(T, np.linspace(0, 1, len(np.atleast_1d(v))), np.atleast_1d(v)); W, H = f(w) / 2, f(t) / 2; R_ = []; u = np.asarray(up, float); u = V(0, 1, 0) if abs(unit(u) @ D[0]) > .97 else u
    for i in range(seg + 1):
        U = unit(u - D[i] * (u @ D[i])); A = np.cross(U, D[i]); b = bev * 2 * min(W[i], H[i]); a_, h_ = W[i], H[i]; sec = [(a_, -h_), (a_, h_), (-a_, h_), (-a_, -h_)] if not bev else [(a_ - b, -h_), (a_, b - h_), (a_, h_ - b), (a_ - b, h_), (b - a_, h_), (-a_, h_ - b), (-a_, b - h_), (b - a_, -h_)]; R_.append([Q[i] + A * x + U * y for x, y in sec])
    g = rng(seed); n = len(R_[0]); s = loft(np.array(R_), tone(C(col), g.uniform(.92, 1.07), g.uniform(.94, 1.08), g.uniform(-5, 5)), (caps, caps)); grain(s, seed, 1, n)
    if caps and pale: s.c[-2:] = mix(s.c[-2:], np.broadcast_to(C('palewood'), (2, 3)), np.full(2, pale))
    return crisp(s, 34)
def curl(p, d, r, th, col=HONEY, turns=1.1, side=(1, 0, 0), up=(0, 0, 1), n=6):
    """a carved scroll at a beam's end: from p, going out along d and rolling up"""
    d, u = unit(d), unit(up); c = np.asarray(p, float) + u * r; T = np.linspace(0, 1, 9); P = [c + (d * math.sin(t * turns * TAU) - u * math.cos(t * turns * TAU)) * r * (1 - .62 * t) for t in T]; return pipe(P, th * (1 - .5 * T), n, 11, col, ends=('flat', 'round'))
def post(h, r, col=HONEY, n=8, seed=0, foot=1.2, top='ball', z=0.0):
    """a turned post with a foot and a carved head, standing from z"""
    pr = [(r * 1.25, z - foot), (r * 1.25, z + .10), (r, z + .22), (r * .92, z + h * .5), (r, z + h - .20), (r * 1.35, z + h - .14), (r * 1.35, z + h - .05)]; pr += {'ball': [(r * .7, z + h), (r * 1.2, z + h + r * .9), (r * .9, z + h + r * 1.9), (0, z + h + r * 2.4)], 'point': [(r * 1.1, z + h), (0, z + h + r * 3)], 'flat': [(r * 1.0, z + h), (0, z + h + .01)], 'onion': [(r * .6, z + h), (r * 1.5, z + h + r * 1.2), (r * 1.1, z + h + r * 2.4), (r * .3, z + h + r * 3.6), (0, z + h + r * 4.8)]}[top]
    s = turn(pr, n, col); streaks(s, sunny(C(col)), seed, 2, 9, .4, .12, .5); streaks(s, dusky(C(col), .7), seed + 4, 2, 9, .35, .12, .5); return crisp(s, 40)
def log_(a, b, r, col='bark', seed=0, n=8, cut='palewood', bark=True, seg=3):
    """a round log with cut ends"""
    a, b = np.asarray(a, float), np.asarray(b, float); g = rng(seed); m = (a + b) / 2 + g.uniform(-.06, .06, 3) * np.linalg.norm(b - a) * .3; s = pipe([a, m, b], [r * g.uniform(.95, 1.1), r, r * g.uniform(.85, 1.0)], n, seg, col, ends=(None, None), bump=lambda t, A: .07 * np.sin(A * 3 + seed) + .05 * np.sin(A * 2 + t * 5)); grain(s, seed, 1, n, .6); o = [s]
    for i, (p, q) in enumerate(((a, a - b), (b, b - a))): ring = s.p[:n] if i == 0 else s.p[-n:]; d = unit(q); k = np.concatenate([ring, p + (ring - p) * .78 + d * .012, [p + d * .015]]); f = []; j = np.arange(n); j2 = (j + 1) % n; f = np.concatenate([np.stack([j, j2, j2 + n], 1), np.stack([j, j2 + n, j + n], 1), np.stack([j + n, j2 + n, j * 0 + 2 * n], 1)]); e = Skin(k, f); nn = np.cross(k[f[-1][1]] - k[f[-1][0]], k[f[-1][2]] - k[f[-1][0]]); e.f = e.f if nn @ d > 0 else e.f[:, ::-1]; e.c = np.concatenate([np.tile(dusky(C(col), .5), (n, 1)), np.tile(C(cut), (n, 1)), [tone(C(cut), .82, 1.2)]]); o.append(crisp(e, 30))
    return fuse(o)
def rail(P, h=1.0, col=HONEY, gap=1.3, seed=0, r=.055, kind='x', rope_=False):
    """a railing along the points P (on the floor): posts, a hand rail, crosses or bars; rope_: ropes for rails"""
    P = np.asarray(P, float); L = []; seg = np.linalg.norm(np.diff(P, axis=0), axis=1); m = max(1, int(round(seg.sum() / gap))); cs = np.concatenate([[0], np.cumsum(seg)]); Q = np.stack([np.interp(np.linspace(0, cs[-1], m + 1), cs, P[:, i]) for i in range(3)], 1); up = V(0, 0, 1)
    for i, q in enumerate(Q): L.append(board([q - up * .15, q + up * (h + .08)], r * 2, r * 2, col, (0, 1, .01), 1, seed + i, .22))
    for i in range(m):
        a, b = Q[i], Q[i + 1]; d = unit(b - a)
        if rope_: L += [pipe([a + up * z, (a + b) / 2 + up * (z - .10), b + up * z], .03, 5, 4, 'rope', ends=(None, None)) for z in (h, h * .52)]; continue
        L.append(board([a + up * h - d * .04, b + up * h + d * .04], r * 2.6, r * 1.5, col, up, 1, seed + 40 + i))
        if kind == 'x': L += [board([a + up * .12, b + up * (h - .1)], r * 1.1, r * 1.3, col, up, 1, seed + 70 + i, 0, False), board([a + up * (h - .1), b + up * .12], r * 1.1, r * 1.3, col, up, 1, seed + 90 + i, 0, False)]
        elif kind == 'bars': k = max(2, int(np.linalg.norm(b - a) / .28)); L += [board([a + (b - a) * j / k + up * .05, a + (b - a) * j / k + up * h], r * .9, r * .9, col, d, 1, seed + j, 0, False) for j in range(1, k)]
        else: L.append(board([a + up * h * .5, b + up * h * .5], r * 1.3, r * 1.6, col, up, 1, seed + 70 + i, 0, False))
    return L
# ---------------------------------------------------------------- walls and stones
def rrect(w, d, r=.12, nx=1, ny=1):
    """a rectangle with cut corners, its sides divided: against the clock from above"""
    a, b, r = w / 2, d / 2, min(r, w * .3, d * .3); o = []
    for (x0, y0), (x1, y1), n in (((-a + r, -b), (a - r, -b), nx), ((a, -b + r), (a, b - r), ny), ((a - r, b), (-a + r, b), nx), ((-a, b - r), (-a, -b + r), ny)): o += [(lerp(x0, x1, i / n), lerp(y0, y1, i / n)) for i in range(n + 1)]
    return np.array(o)
def shell(rings, col=CREAM, r=.14, nx=6, ny=5, c=(0, 0), low='#e0a58e', patch=None, seed=0, caps=(False, True), lowz=.9):
    """a house's body: rings [(z, w, d)] or [(z, w, d, x, y)]; low: the colour damp earth and shade give its foot"""
    s = ringed([(q[0], rrect(q[1], q[2], r, nx, ny) + (np.array(q[3:5]) if len(q) > 3 else 0) + np.array(c)) for q in rings], col, caps); s = crisp(s, 34)
    if low is not None: q = noise(s.p[:, 0] * .9 + seed, s.p[:, 1] * .9, 2.2) * .7; dye(s, low, ss(lowz + .5, 0, s.p[:, 2] - q + .3) * .55)
    q = noise(s.p[:, 0] * .8 + 5 + seed, s.p[:, 1] * .8, s.p[:, 2] * .8); dye(s, sunny(C(col), 1.0), ss(.55, .8, q) * .6); dye(s, tone(C(col), .93, 1.6, 8), ss(.42, .15, q) * .7); return s
def studs(P, w, h, out, cols, seed=0, M=None, bev=.05):
    """stones that only show their faces (10 triangles each): at P [n, 3] on the plane y = 0, w and h each"""
    P = np.atleast_2d(np.asarray(P, float)); n = len(P); g = rng(seed); w, h, out = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (w, h, out)); b = np.minimum(bev, np.minimum(w, h) * .28); X = np.array([-1, 1, 1, -1]) / 2; Z = np.array([-1, -1, 1, 1]) / 2; j = g.uniform(-.10, .10, (n, 4, 2)) * np.minimum(w, h)[:, None, None] * .7
    bx, bz = P[:, 0:1] + X * w[:, None] + j[..., 0], P[:, 2:3] + Z * h[:, None] + j[..., 1]; fx, fz = P[:, 0:1] + X * (w - 2 * b)[:, None] + j[..., 0], P[:, 2:3] + Z * (h - 2 * b)[:, None] + j[..., 1]; y = P[:, 1:2]; back = np.stack([bx, np.broadcast_to(y + .06, bx.shape), bz], -1); mid = np.stack([bx, np.broadcast_to(y - out[:, None] + b[:, None], bx.shape), bz], -1); front = np.stack([fx, np.broadcast_to(y - out[:, None], fx.shape) + g.uniform(-.02, .02, (n, 4)) * 1, fz], -1)
    p = np.concatenate([mid, front], 1) if (out - b).max() < .02 else np.concatenate([back * [1, 1, 1], front], 1); F0 = [(4, 5, 6), (4, 6, 7)] + [t for i in range(4) for t in ((i, (i + 1) % 4, (i + 1) % 4 + 4), (i, (i + 1) % 4 + 4, i + 4))]; s = Skin(p.reshape(-1, 3), (np.arange(n)[:, None, None] * 8 + np.array(F0)[None]).reshape(-1, 3)); base = np.array([C(c) for c in cols]); c = base[g.randint(len(base), size=n)]; c = np.array([tone(q, g.uniform(.90, 1.09), g.uniform(.85, 1.2), g.uniform(-9, 9)) for q in c]); s.c = np.repeat(c, 8, 0); lo = np.tile([1, 1, 1, 1, 0, 0, 0, 0], n); dye(s, dusky(s.c, .75), lo * .8); return crisp(s, 30)
def laid(w, h, sw=.7, sh=.38, cols=('whitestone', 'warmstone'), seed=0, out=.09, only=None, gap=.035, miss=0.0, z=0.0, bev=.05):
    """a wall's face of laid stones on the plane y = 0 from height z up, w wide; only(x, z) says where; the wall itself lies behind"""
    g = rng(seed); P, W, H, O = [], [], [], []; zz = z; top = z + h
    while zz < top - sh * .4:
        hh = min(sh * g.uniform(.85, 1.2), top - zz); hh = top - zz if top - zz - hh < sh * .4 else hh; x = -w / 2; first = True
        while x < w / 2 - sw * .2:
            ww = sw * g.uniform(.7, 1.35) * (.6 if first and g.rand() < .5 else 1); ww = w / 2 - x if w / 2 - x - ww < sw * .45 else ww; first = False
            if (only is None or only(x + ww / 2, zz + hh / 2)) and g.rand() >= miss: P.append((x + ww / 2, 0, zz + hh / 2)); W.append(ww - gap); H.append(hh - gap); O.append(out * g.uniform(.5, 1.25))
            x += ww
        zz += hh
    return studs(P, W, H, O, cols, seed, bev=bev) if P else None
def wrap(L, r, c=(0, 0)):
    """what is made on the plane y = 0 laid round a tower of radius r (a number or a function of height): x becomes the way round, 0 in front"""
    def fn(p): q = r(p[:, 2]) if callable(r) else r; r0 = float(r(np.array([0.0]))[0]) if callable(r) else r; a = p[:, 0] / r0; k = q - p[:, 1]; return np.stack([np.sin(a) * k + c[0], -np.cos(a) * k + c[1], p[:, 2]], 1)
    return bent(L, fn)
def footing(w, d, h=.5, cols=('stone', 'violetstone', 'warmstone'), seed=0, sw=.8, sh=.5, skip=None, out=.10, c=(0, 0), sides='fblr'):
    """a house's stone foot: a dark core 1.5 m down and a course of stones; skip: (x0, x1) left out in front, for a door"""
    core = box((w + .04, d + .04, h + 1.5), .05, dusky(C(cols[0]), .7), at_=(c[0], c[1], h / 2 - .75)); L = [core]; f = (lambda x, z: not (skip[0] < x < skip[1])) if skip else None
    for i, (k, l, e, a) in enumerate((('f', w, d, 0), ('r', d, w, 90), ('b', w, d, 180), ('l', d, w, -90))):
        if k in sides: q = laid(l + .12, h + .25, sw, sh, cols, seed + i, out, f if k == 'f' else None, z=-.25); L += put([q], tuple(R(0, 0, a) @ V(0, -e / 2, 0) + V(c[0], c[1], 0)), (0, 0, a)) if q else []
    return L
def steps(w, n=2, rise=.2, run=.34, col='warmstone', seed=0, round_=True, down=.5):
    """stone steps in front of a door: their back at y = 0, going down towards -y; the top one n * rise high"""
    L = []
    for i in range(n):
        h = (n - i) * rise; d = run * (i + 1) + .12; ww = w + i * .34; o = oval(ww, d * 2, 14, 3.2) if round_ else rrect(ww, d * 2, .08); o = o[o[:, 1] < 1e-6] if 0 else o; s = ringed([(-down, o * [1.02, 1.0]), (h - .05, o * [1.02, 1.0]), (h, o * [.96, .94])], tone(C(col), 1 - .03 * i, 1, i * 4)); s.p[:, 1] = np.minimum(s.p[:, 1], .05); L.append(crisp(wobble(s, .018, 2, seed + i), 40))
    return L
def slate(w, d, h, col='warmstone', seed=0, n=9):
    """a flat stepping stone, a plate"""
    g = rng(seed); a = np.arange(n) / n * TAU; r = g.uniform(.86, 1.08, n); o = np.stack([np.cos(a) * r * w / 2, np.sin(a) * r * d / 2], 1); return crisp(ringed([(-h, o), (h * .55, o), (h, o * .90)], col), 40)
def chimney(h, w=.8, col=('whitestone', 'warmstone', 'stone'), seed=0, pots=2, lean=(.12, 0), sh=.42, potcol='coral', smoke=False):
    """a crooked stack standing on z 0 (let it start inside the roof)"""
    g = rng(seed); L = []; z = 0; n = int(h / sh); f = lambda z: V(lean[0] * math.sin(z / h * 4.2), lean[1] * math.sin(z / h * 3.4), 0)
    for i in range(n): c = tone(C(col[g.randint(len(col))]), g.uniform(.93, 1.05), 1, g.uniform(-8, 8)); k = 1.0 - .14 * i / n; L.append(at(box((w * k * g.uniform(.96, 1.05), w * k * g.uniform(.96, 1.05), sh * 1.03), .06, c), tuple(f(z) + [0, 0, z + sh / 2]), (g.uniform(-2, 2), g.uniform(-2, 2), g.uniform(-9, 9)))); z += sh
    L.append(at(box((w * 1.28, w * 1.28, .16), .05, tone(C(col[0]), 1.02), top=.94), tuple(f(z) + [0, 0, z + .06]), (3, -2, 7)))
    for i in range(pots): x = (i - (pots - 1) / 2) * w * .5; q = turn([(w * .17, 0), (w * .20, .12), (w * .15, .34 + .12 * (i % 2)), (w * .19, .40 + .12 * (i % 2)), (w * .12, .40 + .12 * (i % 2)), (w * .10, .20)], 8, potcol); L.append(at(q, tuple(f(z) + [x, 0, z + .10]), (g.uniform(-5, 5), g.uniform(-5, 5), 0)))
    return L
# ---------------------------------------------------------------- roofs: a surface S(u, v): u along the ridge or round, v from the ridge (0) down to the eaves (1)
class Gable:
    """a ridge along x at height zr over walls w wide; yf, yb: how far its front and back walls stand from the ridge, z0f, z0b their tops; k: how much the slope hollows out like a witch's hat; sweep: the corners' lift; flare: broader at the eaves"""
    def __init__(g, w, yf, zr, z0, yb=None, z0b=None, over=.55, eave=.65, k=.5, sweep=.28, flare=.03, eaveb=None, y=0.0, x=0.0):
        g.w, g.zr, g.over, g.k, g.sweep, g.flare, g.x, g.y = w, zr, over, k, sweep, flare, x, y; yb = yf if yb is None else yb; z0b = z0 if z0b is None else z0b; eaveb = eave if eaveb is None else eaveb; g.s = {}
        for sd, yy, zz, e in ((-1, yf, z0, eave), (1, yb, z0b, eaveb)): Y = yy + e; g.s[sd] = (Y, (zr - zz) / g.drop(yy / Y), yy, zz)
    def drop(g, v): return (1 - g.k) * v + g.k * (1 - (1 - np.minimum(v, 1.0)) ** 2 + np.maximum(v - 1, 0) * 0)
    def S(g, side):
        Y, H, _, _ = g.s[side]
        def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); e = np.abs(2 * u - 1); return np.stack([(u - .5) * (g.w + 2 * g.over) * (1 + g.flare * v) + g.x, side * Y * v + g.y, g.zr - H * g.drop(v) + g.sweep * e ** 3 * (.35 + .65 * v)], -1)
        return f
    def len_(g, side): v = np.linspace(0, 1, 20); p = g.S(side)(v * 0 + .5, v); return np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    def gable(g, n=5, low=.22):
        """rings (z, w, d, x, y) for shell(): the body's upper part, up into the ridge"""
        Yf, Hf, yf, zf = g.s[-1]; Yb, Hb, yb, zb = g.s[1]; o = []; zs = np.linspace(max(zf, zb), g.zr - low - .06, n + 1)
        for z in zs: v = np.linspace(0, 1, 200); f = np.interp(g.zr - low * .6 - z, Hf * g.drop(v), v * Yf); b = np.interp(g.zr - low * .6 - z, Hb * g.drop(v), v * Yb); f, b = min(f, yf), min(b, yb); o.append((z, g.w, max(f + b, .12), g.x, g.y + (b - f) / 2))
        return o
class Prof:
    """a roof side of any bend: pts [(y, z)] from the ridge down to the eaves, x from -w/2 - over to w/2 + over; for one side at a time (give y with its sign)"""
    def __init__(g, w, pts, over=.4, sweep=.0, x=0.0, soft=False):
        P = np.asarray(pts, float); P = np.array([spline(P, t) for t in np.linspace(0, 1, 13)]) if soft else P; g.w, g.over, g.sweep, g.x = w, over, sweep, x; l = np.linalg.norm(np.diff(P, axis=0), axis=1); g.L = l.sum(); g.c = np.concatenate([[0], np.cumsum(l)]) / g.L; g.P = P
    def S(g, side=1):
        def f(u, v):
            u, v = np.asarray(u, float), np.asarray(v, float); e = np.abs(2 * u - 1); d = (g.P[-1] - g.P[-2]) / (g.c[-1] - g.c[-2]); q = np.maximum(v - 1, 0); return np.stack([(u - .5) * (g.w + 2 * g.over) + g.x, np.interp(v, g.c, g.P[:, 0]) + d[0] * q, np.interp(v, g.c, g.P[:, 1]) + d[1] * q + g.sweep * e ** 3 * v], -1)
        return f
    def len_(g, side=1): return g.L
class Cone:
    """a pointed roof: radius r at the wall (height z0), its tip at zr, leaning by tip (x, y); k hollows it; sq: 2 round, 4 nearly square, 1.5 lozenge; wave: an edge that swings (n, metres)"""
    def __init__(g, r, z0, zr, eave=.6, k=.55, tip=(0, 0), c=(0, 0), sq=2, sy=1.0, wave=None, ph=0.0): g.r, g.z0, g.zr, g.R, g.k, g.tip, g.c, g.sq, g.sy, g.wave, g.ph = r, z0, zr, r + eave, k, tip, c, sq, sy, wave, ph; g.H = (zr - z0) / g.drop(r / g.R)
    def drop(g, v): return (1 - g.k) * v + g.k * (1 - (1 - np.minimum(v, 1.0)) ** 2)
    def S(g, side=1):
        def f(u, v):
            a = np.asarray(u, float) * TAU + g.ph; v = np.asarray(v, float); x, y = np.cos(a), np.sin(a); q = (np.abs(x) ** g.sq + np.abs(y) ** g.sq) ** (-1 / g.sq); m = np.maximum(1 - v, 0) ** 2; z = g.zr - g.H * g.drop(v)
            if g.wave: z = z + g.wave[1] * np.cos(a * g.wave[0]) * v ** 3
            return np.stack([x * q * g.R * v + g.tip[0] * m + g.c[0], y * q * g.R * v * g.sy + g.tip[1] * m + g.c[1], z], -1)
        return f
    def per(g, w): return lambda v: max(5, int(round(TAU * g.R * max(v, .04) / w)))
def _nrm(S, u, v, ref=None):
    e = 1e-3; a = S(u + e, v) - S(u - e, v); v2 = np.maximum(v, 2e-3); b = S(u, v2 + e) - S(u, v2 - e); n = unit(np.cross(a, b)); p = S(u, v); s = n[..., 2] if ref is None else ((p - np.asarray(ref, float)) * n).sum(-1); return n * np.where(s < 0, -1, 1)[..., None]
TILE = {'round': [(-.48, 0), (-.50, .55), (-.40, .86), (-.18, 1.0), (.18, 1.0), (.40, .86), (.50, .55), (.48, 0)], 'soft': [(-.49, 0), (-.50, .62), (-.26, 1.0), (.26, 1.0), (.50, .62), (.49, 0)], 'point': [(-.49, 0), (-.50, .55), (0, 1.08), (.50, .55), (.49, 0)], 'shake': [(-.48, 0), (-.49, .97), (.49, 1.0), (.48, 0)], 'leaf': [(-.30, 0), (-.50, .45), (-.30, .80), (0, 1.12), (.30, .80), (.50, .45), (.30, 0)]}
def shingle(S, rows, per, cols=CORAL, seed=0, thick=.07, shape='soft', lap=1.32, odd=.12, closed=False, ref=None, keep=None, bulge=.6, odd_col=None, odd_share=.05, v0=0.0, v1=1.0):
    """tiles on any bent roof. per: how many in a row (or a function of v); keep(u, v): where they lie; odd_col: a few of another colour"""
    g = rng(seed); O = TILE[shape]; m = len(O); I = []
    for r in range(rows):
        n = per((r + .7) / rows * (v1 - v0) + v0) if callable(per) else per; off = .5 * (r % 2)
        for k in range(-1 if off and not closed else 0, n):
            a, b = (k + off) / n, (k + 1 + off) / n
            if not closed: a, b = max(a, 0), min(b, 1)
            if b - a < .25 / n: continue
            if keep is None or keep((a + b) / 2, (r + .6) / rows): I.append(((a + b) / 2, b - a, r))
    I = np.array(I); n = len(I); tip = g.uniform(-1, 1, n) * odd; jig = g.uniform(-1, 1, n); pu = np.array([q[0] for q in O] + [0.0]); pv = np.array([q[1] for q in O] + [.62]); L1, L2 = (pv > .5), pu * 0
    u = I[:, 0:1] + pu * I[:, 1:2] * .965; vv = I[:, 2:3] + pv * lap - .10 + L1 * tip[:, None]; v = np.maximum(vv, 0) / rows * (v1 - v0) + v0; arch = 1 - (2 * pu) ** 2; h = thick * (.4 + 1.1 * pv + bulge * arch + .30 * jig[:, None] * pv); U, W = u.ravel(), v.ravel(); P = S(U, W); N = _nrm(S, U, W, ref); top = (P + N * h.ravel()[:, None]).reshape(n, m + 1, 3); low = (P + N * (h.ravel() - np.tile(thick * (.35 + .75 * pv), n))[:, None]).reshape(n, m + 1, 3)[:, :m]
    F0 = [(m, i, i + 1) for i in range(m - 1)] + [t for i in range(1, m - 2) for t in ((i, i + m + 1, i + m + 2), (i, i + m + 2, i + 1))]; q = np.concatenate([top, low], 1); k = 2 * m + 1; s = Skin(q.reshape(-1, 3), (np.arange(n)[:, None, None] * k + np.array(F0)[None]).reshape(-1, 3)); T = s.p[s.f[::len(F0)]]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N0 = N.reshape(n, m + 1, 3)[:, m]
    if (fn * N0).sum() < 0: s.f = s.f[:, ::-1]
    base = np.array([C(c) for c in cols]); c = base[g.randint(len(base), size=n)]
    if odd_col is not None: c[g.rand(n) < odd_share] = C(odd_col)
    c = np.stack([tone(c[i], g.uniform(.92, 1.08), g.uniform(.9, 1.1), g.uniform(-6, 6)) for i in range(n)]); K = np.concatenate([np.where(pv < .1, 0, 1)[:m], [2], np.full(m, 3)]); X = np.stack([dusky(c, .40), c, sunny(c, .45), dusky(c, .85)], 1); s.c = X[:, K].reshape(-1, 3); return crisp(s, 50)
def under_(cols):
    """the boards under tiles: the tiles' own colour in deep shade, so a gap reads as shadow and not as a hole"""
    return tone(np.mean([C(c) for c in cols], 0), .60, 1.25)
def deck(S, nu=10, nv=6, thick=.14, col=DARK, u=(0, 1), v=(0, 1), sink=0.0, closed=False):
    """the boards a roof lies on: a thick plate below the surface S"""
    A, B = np.meshgrid(np.linspace(*u, nu + 1), np.linspace(max(v[0], .004), v[1], nv + 1), indexing='ij'); a, b = A.ravel(), B.ravel(); N = _nrm(S, a, b); p = S(a, b) - N * (thick / 2 + sink); return crisp(cloth(p.reshape(nu + 1, nv + 1, 3), col, thick, dusky(C(col), .2)), 40)
def verge(S, u, w=.24, t=.09, col=HONEY, n=7, v=(0, 1.02), low=.05, seed=0, out=0.0):
    """the board along a gable's edge, bent as the roof is"""
    T = np.linspace(*v, n); p = S(np.full(n, u), T); N = _nrm(S, np.full(n, min(max(u, .002), .998)), np.maximum(T, .01)); p = p - N * low + V(np.sign(u - .5) * out, 0, 0); return board(p, t, w, col, N[n // 2], n + 1, seed, 0)
def ridge(P, r=.16, n=10, cols=CORAL, seed=0, flat_=.8):
    """round tiles over the ridge, along P"""
    P = np.asarray(P, float); g = rng(seed); T = np.linspace(0, 1, n + 1); Q = np.array([spline(P, t) for t in T]) if len(P) > 2 else P[0] + (P[-1] - P[0]) * T[:, None]; L = []
    for i in range(n): d = Q[i + 1] - Q[i]; c = tone(C(cols[g.randint(len(cols))]), g.uniform(.94, 1.06), 1, g.uniform(-5, 5)); L.append(pipe([Q[i] - d * .06, Q[i + 1] + d * .10], [r * .92, r * 1.12], 7, 1, c, flat_, ends=('flat', 'flat')))
    return [crisp(s, 50) for s in L]
def turf(S, n, cols=('leafdark', 'leaf', 'leaf2'), size=.55, seed=0, lift=.10, aspect=.55, u=(0, 1), v=(0, 1.02), sway=.15, keep=None, spread=.35, ref=None, vpow=1.0):
    """leaves or grass laid down a roof like brush strokes"""
    g = rng(seed); a, b = g.uniform(*u, n), v[0] + (v[1] - v[0]) * g.rand(n) ** vpow
    if keep is not None: ok = keep(a, b); a, b = a[ok], b[ok]
    b = np.sort(b)[::-1]; P = S(a, b); N = _nrm(S, a, b, ref); D = unit(S(a, b + .02) - S(a, b)); D = unit(D + g.normal(0, spread, D.shape)); D = unit(D - N * (D * N).sum(1)[:, None] + N * .16); t = np.clip((noise(P[:, 0] * .7 + seed, P[:, 1] * .7, P[:, 2] * .7) - .3) * 1.6 + g.normal(0, .16, len(P)), 0, 1); dk, md, lt = (C(c) for c in cols); c = np.where((t < .5)[:, None], mix(np.broadcast_to(dk, P.shape), np.broadcast_to(md, P.shape), t * 2), mix(np.broadcast_to(md, P.shape), np.broadcast_to(lt, P.shape), t * 2 - 1)); ln = size * g.uniform(.7, 1.3, len(P)); return leaves(P + N * lift * g.uniform(.4, 1.3, len(P))[:, None] - D * (ln * .4)[:, None], D, unit(N + [0, 0, .2]), ln * aspect, ln, c, sway=sway, seed=seed)
def thatch(S, n, cols=('#d99a3c', 'straw', '#ffe08a'), size=.9, seed=0, **k): return turf(S, n, cols, size, seed, aspect=k.pop('aspect', .30), spread=k.pop('spread', .10), sway=0, **k)
# ---------------------------------------------------------------- openings
def arch(w, h, n=8, kind='round', rise=None):
    """an opening's outline [(x, z)] from its foot at z 0, against the clock from the front; kind: round, point, flat, ring (a whole circle standing on z 0), basket"""
    if kind == 'ring': a = np.arange(max(n, 10)) / max(n, 10) * TAU - math.pi / 2; return np.stack([np.cos(a) * w / 2, np.sin(a) * h / 2 + h / 2], 1)
    if kind == 'flat': return np.array([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)])
    r = rise if rise is not None else {'round': w / 2, 'point': w * .75, 'basket': w * .28}[kind]; a = np.linspace(0, math.pi, n + 1)
    if kind == 'point': t = np.linspace(-1, 1, n + 1); x = -t * w / 2; z = h - r + r * (1 - np.abs(t) ** 1.7)
    else: x, z = np.cos(a) * w / 2, h - r + np.sin(a) * r
    return np.concatenate([[(-w / 2, 0), (w / 2, 0)], np.stack([x, z], 1)])
def rim(o, w=.12, d=.14, col=HONEY, y=0.0, seed=0, bev=.03, back=.1):
    """a frame round the outline o, w wide, standing d out of the wall (towards -y)"""
    P = lambda q, y: np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], 1); i, e = o, inset(o, -w); s = loft(np.array([P(i, y + back), P(i, y - d + bev), P(inset(o, -bev), y - d), P(inset(o, -w + bev), y - d), P(e, y - d + bev), P(e, y + back)]), col, (False, False)); c = np.arange(len(s.p)) % len(o); u = noise(c * 1.7 + seed, 3.1, 0); dye(s, sunny(C(col)), ss(.5, .8, u) * .4); dye(s, dusky(C(col), .5), ss(.45, .2, u) * .4)
    if (s.normals() * (s.p - s.p.mean(0)) * [0, 1, 0]).sum() < 0: s.f = s.f[:, ::-1]
    return crisp(s, 40)
def pane(o, y=0.0, core='#ffe08a', edge='#ff9426', a=.24, c=None, gold=.75):
    """warm light in a window: bright in the middle, deep at the edge"""
    o = inset(np.asarray(o, float), -.03); n = len(o); c = o.mean(0) if c is None else np.asarray(c, float); q = np.concatenate([o, c + (o - c) * .55, [c]]); p = np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], 1); i = np.arange(n); j = (i + 1) % n; f = np.concatenate([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1), np.stack([i + n, j + n, i * 0 + 2 * n], 1)]); s = Skin(p, f); s.c = np.concatenate([np.tile(C(edge), (n, 1)), np.tile(mix(edge, core, gold), (n, 1)), [C(core)]]); s.a = np.concatenate([np.full(n, a + .22), np.full(n, a), [a * .6]]); return s
def heart_(k): a = np.linspace(0, TAU, 12, endpoint=False); return np.stack([np.sin(a) ** 3 * k, (.81 * np.cos(a) - .31 * np.cos(2 * a) - .12 * np.cos(3 * a) - .06 * np.cos(4 * a)) * k], 1)[::-1]
def plate(o, col, p=(0, 0, 0), y=0.0):
    """a flat picture (one side, facing -y) of the outline o: hearts, moons, letters on boards"""
    from mathutils.geometry import tessellate_polygon
    o = np.asarray(o, float); T = np.array(tessellate_polygon([[Vector((x, z, 0)) for x, z in o]])); q = Skin(np.stack([o[:, 0], np.full(len(o), y), o[:, 1]], 1), T); a, b, c = (q.p[T[:, i]] for i in range(3)); bad = np.cross(b - a, c - a)[:, 1] > 0; q.f[bad] = q.f[bad][:, ::-1]; return at(q.paint(C(col)), p)
def shutter(w, h, col='turquoise', sign='heart', top=None, side=1, seed=0):
    """a leaf of a shutter, hinged at x = 0, going to +x (side 1) or -x; a heart, moon or nothing cut in it"""
    o = [(0, 0), (w, 0), (w, h * (1 if not top else .84)), (w * .5, h * (1 if not top else .96)), (0, h)]; o = np.array(o) * [side, 1]; s = slab(o if side > 0 else o[::-1], .06, .015, col); L = [streaks(s, sunny(C(col)), seed, 2, 9, .4, .1, .5)]; L += [bx((w * .84, .03, .07), (side * w / 2, -.04, z), tone(C(col), .84, 1.1)) for z in (h * .16, h * .74)]
    if sign == 'heart': L.append(plate(heart_(w * .22), tone(C(col), .55, 1.1), (side * w / 2, -.037, h * .47)))
    elif sign == 'dot': L.append(plate(arch(w * .3, w * .3, 8, 'ring'), 'yellow', (side * w / 2, -.037, h * .40)))
    elif sign == 'moon': t = np.linspace(-2.2, 2.2, 7); L.append(plate(np.concatenate([np.stack([-np.cos(t), np.sin(t)], 1), np.stack([-np.cos(t[::-1]) * .75 + .32, np.sin(t[::-1]) * .78], 1)[1:-1]]) * w * .22, 'yellow', (side * w / 2, -.037, h * .47)))
    return L
def window(w=.8, h=1.0, kind='round', frame=HONEY, shut=None, flowers=None, bars=(1, 1), seed=0, sill=True, hood=None, sign='heart', d=.13, a=.24, open_=26, core='#ffe08a', edge='#ff9426'):
    """facing -y, the wall at y = 0, its foot's middle at the nought. shut: the shutters' colour; flowers: colours of a flower box; hood: a colour, a little roof above; bars: how many upright and across"""
    o = arch(w, h, 6, kind); L = [pane(o, -.045, core, edge, a), rim(o, .10 + w * .02, d, frame, 0, seed)]; hw = lambda z: w / 2
    for i in range(bars[0]): x = ((i + 1) / (bars[0] + 1) - .5) * w; zt = h if kind == 'flat' else np.interp(abs(x), np.abs(o[2:, 0][len(o[2:]) // 2:]), o[2:, 1][len(o[2:]) // 2:]) if kind != 'ring' else h / 2 + math.sqrt(max(0, 1 - (2 * x / w) ** 2)) * h / 2; L.append(bx((.05, .05, zt - (h - zt if kind == 'ring' else 0)), (x, -.07, h / 2 if kind == 'ring' else zt / 2), frame))
    for i in range(bars[1]): z = h * ((i + 1) / (bars[1] + 1)) * (1 if kind in ('flat', 'ring') else .92); ww = w if kind != 'ring' else w * math.sqrt(max(.05, 1 - (2 * z / h - 1) ** 2)); L.append(bx((ww, .05, .05), (0, -.07, z), frame))
    if sill and kind != 'ring' and not flowers: L.append(box((w + .42, .24, .09), .025, tone(C(frame), 1.05), at_=(0, -.10, -.10)))
    if shut:
        sh = h - (w * .25 if kind == 'round' else 0)
        for sd in (1, -1): L += put(shutter(w * .54, sh, shut, sign, kind == 'round', sd, seed + sd), (sd * (w / 2 + .13), -.05, 0), (0, 0, sd * -open_ if sd > 0 else open_))
    if flowers: L += put(flowerbox(w + .30, flowers, seed), (0, -.20, -.30))
    if hood: L += eyebrow(w + .5, .42, hood, seed, (0, 0, h + .16 + (0 if kind != 'round' else .02)))
    return L
def eyebrow(w, d, cols, seed=0, p=(0, 0, 0), h=.28, rows=2, per=None):
    """a small roof over a door or window, its back at the wall"""
    S = lambda u, v: np.stack([(np.asarray(u) - .5) * w * (1 + .10 * np.asarray(v)), -d * np.asarray(v) + .02, h * np.maximum(1 - np.asarray(v), 0) ** 1.3 - .25 * np.maximum(np.asarray(v) - 1, 0) - .16 * (2 * np.asarray(u) - 1) ** 2 + 0 * np.asarray(u)], -1); return put([shingle(S, rows, per or max(3, int(w / .32)), cols, seed, .05), deck(S, 4, 2, .06)], p)
def flowerbox(w, cols=('pink', 'red', 'yellow'), seed=0, col=HONEY, n=None):
    """a trough full of flowers, hung on a wall: its back near y = +.15"""
    t = [box((w, .28, .24), .03, col, at_=(0, 0, 0), top=1.12)]; t += [bx((.06, .24, .20), (x * w * .36, .04, -.18), tone(C(col), .8)) for x in (-1, 1)]; return t + put(posy(w * .98, .34, .24, cols, n or max(4, int(w * 5.5)), seed, lv=int(w * 10), m=max(1, round(w * 1.1)), r=.115, lf=1.55), (0, -.02, .10))
def door(w=1.3, h=2.4, col='turquoise', frame=HONEY, kind='round', seed=0, light=True, stone=None, planks=4, knob='gold', hood=None, latch=1, wreath=None):
    """facing -y, the wall at y = 0, its sill's middle at the nought. stone: colours, then the frame is of stones; light: a little round window; wreath: colours of a ring of flowers"""
    o = arch(w, h, 10, kind); L = []; g = rng(seed); top = lambda x: np.interp(x, o[2:, 0][::-1], o[2:, 1][::-1]) if kind != 'flat' else h
    for i in range(planks):
        a, b = -w / 2 + w * i / planks + .008, -w / 2 + w * (i + 1) / planks - .008; m = (a + b) / 2; q = [(a, 0), (b, 0), (b, float(top(b))), (m, float(top(m))), (a, float(top(a)))]; c = tone(C(col), g.uniform(.92, 1.08), 1, g.uniform(-5, 5)); s = slab(q, .07 + g.uniform(0, .02), .018, c); streaks(s, sunny(c), seed + i, 2, 7, .4, .1, .6); L.append(s)
    L.append(at(slab(o, .03, .01, dusky(C(col), .9)), (0, .03, 0)))
    for z in (h * .20, h * .66): L += [board([(-latch * w * .48, -.05, z), (-latch * w * .1, -.055, z + .01), (latch * w * .22, -.05, z)], .02, [.10, .08, .05], 'darksteel', (0, 0, 1), 3, 0, 0), ball((latch * w * .24, -.055, z), (.055, .03, .055), 'darksteel', 6, 4)]
    L.append(metal(ball((latch * w * .36, -.10, h * .44), .065, knob, 8, 6), 'gold'))
    if light: r = w * .30; q = arch(r, r, 10, 'ring'); L += put([pane(q, -.05), rim(q, .05, .10, frame), bx((.03, .04, r), (0, -.06, r / 2), frame), bx((r, .04, .03), (0, -.06, r / 2), frame)], (0, 0, h * .62))
    L = put(L, (0, -.10, 0)) + ([bx((w, .14, .10), (0, -.02, -.03), 'warmstone')] if stone else []) + (voussoirs(o, stone, seed, d=.20) if stone else [rim(o, .17, .24, frame, 0, seed, .04)])
    if hood: L += eyebrow(w + 1.0, .75, hood, seed, (0, 0, h + .30), .45, 3)
    if wreath: a = np.arange(9) / 9 * TAU; L += [blooms([(math.cos(q) * .20, -.20, h * .50 + math.sin(q) * .20) for q in a], .085, wreath, seed, (0, -1, 0))]
    return L
def voussoirs(o, cols, seed=0, w=.34, d=.16, foot=True):
    """hewn stones round an opening's outline o (its floor side left free)"""
    g = rng(seed); P = o[1:] if len(o) > 5 else np.array([o[1], o[2], o[3], o[0]]); P = np.concatenate([P, o[:1]]) if len(o) > 5 else P; sg = np.linalg.norm(np.diff(P, axis=0), axis=1); cs = np.concatenate([[0], np.cumsum(sg)]); n = max(5, int(cs[-1] / .42)) | 1; L = []; e = np.linspace(0, cs[-1], n + 1); Q = np.stack([np.interp(e, cs, P[:, i]) for i in (0, 1)], 1)
    for i in range(n):
        a, b = Q[i], Q[i + 1]; m = (a + b) / 2; t = unit(b - a); nn = V(t[1], -t[0]); key = i == n // 2; ww = w * (g.uniform(.85, 1.2) if not key else 1.45); A, B = a + t * .015, b - t * .015; q = np.array([A, A + nn * ww, B + nn * ww, B]); c = tone(C(cols[g.randint(len(cols))]), g.uniform(.93, 1.07), 1, g.uniform(-8, 8)); s = slab(q, d * 2 * (1.25 if key else g.uniform(.85, 1.1)), .035, c); L.append(s)
    return L
# ---------------------------------------------------------------- flowers and green
def blooms(P, r=.1, cols=('pink', 'yellow', 'white'), seed=0, N=(0, 0, 1), sway=.3, heart='yellow', cup=.35, a=1.0, n=5):
    """flower heads (10 triangles each) at P, looking along N"""
    P = np.atleast_2d(np.asarray(P, float)); g = rng(seed); m = len(P); N = unit(np.broadcast_to(np.asarray(N, float), P.shape) + g.normal(0, .28, P.shape)); X = unit(np.cross(N, g.normal(size=P.shape))); Y = np.cross(N, X); A = np.arange(2 * n) / (2 * n) * TAU; rr = np.where(np.arange(2 * n) % 2 == 0, 1.0, .60); k = np.broadcast_to(np.asarray(r, float), (m,)) * g.uniform(.8, 1.25, m)
    ring = P[:, None] + (X[:, None] * np.cos(A)[:, None] + Y[:, None] * np.sin(A)[:, None]) * (rr * k[:, None])[..., None] + N[:, None] * (rr * k[:, None] * cup)[..., None]; q = np.concatenate([(P + N * (k * .12)[:, None])[:, None], ring], 1); i = np.arange(2 * n); F0 = np.stack([i * 0, 1 + i, 1 + (i + 1) % (2 * n)], 1); s = Skin(q.reshape(-1, 3), (np.arange(m)[:, None, None] * (2 * n + 1) + F0[None]).reshape(-1, 3)); base = np.array([C(c) for c in cols]); c = base[g.randint(len(base), size=m)]; c = np.stack([tone(z, g.uniform(.94, 1.06), 1, g.uniform(-6, 6)) for z in c]); s.c = np.concatenate([np.broadcast_to(C(heart), (m, 1, 3)), np.where((np.arange(2 * n) % 2 == 0)[None, :, None], sunny(c, .12)[:, None], tone(c, .84, 1.25)[:, None])], 1).reshape(-1, 3); s.n = np.repeat(unit(N + [0, 0, .3]), 2 * n + 1, 0); s.w = np.full(len(s.p), sway); s.k = np.repeat(g.rand(m), 2 * n + 1); s.leaf = True
    if a < 1: s.a[:] = a
    return s
def posy(w, d, h, cols=('pink', 'yellow', 'white'), n=12, seed=0, green=('leafdark', 'leaf', 'leaf2'), r=.085, lv=None, sway=.3, spill=.25, m=None, lf=1.0):
    """a low mound of leaves with flowers on it, w by d, h high, its foot at z 0"""
    g = rng(seed); m = m or max(1, int(round(w / max(d, .3) * .8))); L = []; H = []
    for i in range(m): x = ((i + .5) / m - .5) * w * .86; q = (x, g.uniform(-.06, .06) * d, h * .40, w / m * .62 + .02, d * .50, h * g.uniform(.50, .64)); H.append(q); b = ball(q[:3], np.array(q[3:]) * .92, green[0], 7, 5, .2, seed + i); dye(b, green[1], ss(-.2, .9, b.normals()[:, 2]) * .8); b.w[:] = sway * .4; L.append(b)
    for j, k in ((0, lv or int(n * 2.2)), (1, n)):
        i = g.randint(m, size=k); D = unit(g.normal(size=(k, 3)) * [1, 1, .8] + [0, -.25, .75]); D[:, 2] = np.abs(D[:, 2]) - spill * (j == 0); D = unit(D); q = np.array([H[z] for z in i]); p = q[:, :3] + D * q[:, 3:] * 1.0
        if j == 0: t = g.rand(k); L.append(leaves(p - [0, 0, .02], unit(D * [1, 1, -.1] + g.normal(0, .3, D.shape)), unit(D + [0, 0, .4]), .11 * lf, .22 * lf, np.where((t < .5)[:, None], C(green[1]), C(green[2])), sway=sway, seed=seed))
        else: L.append(blooms(p + D * .05, r, cols, seed, D, sway))
    return L
def climber(P, N, width=.5, n=60, seed=0, cols=('rose', 'pink'), nb=14, green=('leafdark', 'leaf', 'leaf2'), size=.26, r=.10, stem_=.05, grow=1.0, a=1.0):
    """roses or ivy along the points P (on a wall that looks along N): a stem, leaves over it, flowers"""
    P = np.asarray(P, float); N = np.asarray(N, float); g = rng(seed); L = [pipe(P + unit(N) * .05, [stem_, stem_ * .4], 5, max(4, len(P) * 2), '#7a5548', ends=(None, 'tip'))]
    for j, k in ((0, n), (1, nb)):
        if not k: continue
        t = g.uniform(.03, 1, k) ** (.8 if j else 1); q = np.array([spline(P, u) for u in t]); q2 = np.array([spline(P, min(1, u + .02)) - spline(P, max(0, u - .02)) for u in t]); T = unit(q2); S_ = np.cross(T, unit(N)); w = width * (.35 + .65 * np.sin(np.clip(t * grow, 0, 1) * math.pi) ** .6) * g.uniform(-.5, .5, k); p = q + S_ * w[:, None] + unit(N) * g.uniform(.06, .16, k)[:, None]
        if j == 0: c = np.array([C(green[z]) for z in g.choice(3, k, p=(.3, .45, .25))]); L.append(leaves(p, unit(T * g.uniform(-.2, 1, k)[:, None] + S_ * g.normal(0, .8, k)[:, None] - [0, 0, .5] + unit(N) * .2), unit(unit(N) + [0, 0, .35] + S_ * (w / width)[:, None]), size * .72, size * g.uniform(.8, 1.3, k), c, sway=.25, seed=seed))
        else: L.append(blooms(p + unit(N) * .05, r, cols, seed, unit(N) + [0, 0, .2], .2, a=a))
    return L
def bush(w, h, seed=0, cols=('leafdark', 'leaf', 'leaf2'), n=90, flowers=None, nb=14, p=(0, 0, 0), size=.30, r=.10):
    c = canopy(w, h * 1.1, 'round', seed, 5, z=-h * .12); L = [crown(c, cols, n, size, seed, sway=.35, sides=7)]
    if flowers: g = rng(seed); D = unit(g.normal(size=(nb, 3)) + [0, -.3, .6]); D[:, 2] = np.abs(D[:, 2]); q = np.array(c)[g.randint(len(c), size=nb)]; L.append(blooms(q[:, :3] + D * q[:, 3:6] * 1.05, r, flowers, seed, D, .35))
    return put(L, p)
def moss(S, n, seed=0, cols=('#5f9a3a', 'moss', 'lime'), size=.34, keep=None, **k): return turf(S, n, cols, size, seed, keep=keep, aspect=.8, lift=.08, sway=0, spread=.8, **k)
# ---------------------------------------------------------------- light
def lantern(kind='house', h=.42, col='#ffb53a', frame='gold', a=.30, seed=0, hang=.12, core='#ffe28a'):
    """hangs from the nought downward, h high; kind: house (six panes), globe (paper), bell (a flower), jar, drop, star"""
    col = tone(C(col), .90, 1.15); L = [pipe([(0, 0, .0), (0, 0, -hang)], .012 + h * .012, 4, 1, frame, ends=(None, None))] if hang else []; z = -hang; M = lambda s: metal(crisp(s, 40), frame) if frame in METAL else s
    if kind == 'house':
        r = h * .34; g = turn([(r * .72, z - h * .92), (r, z - h * .60), (r * .92, z - h * .28)], 6, col); g.c = mix(np.broadcast_to(C(col), g.p.shape), np.broadcast_to(C(core), g.p.shape), ss(z - h * .95, z - h * .55, g.p[:, 2]) * .8); g.a[:] = a; L.append(crisp(g, 30)); L.append(M(turn([(r * 1.28, z - h * .32), (r * .80, z - h * .16), (r * .28, z - h * .04), (r * .10, z)], 6, frame))); L.append(M(turn([(0, z - h * 1.06), (r * .5, z - h * 1.0), (r * .9, z - h * .92), (r * .9, z - h * .86)], 6, frame)))
        A = np.arange(6) / 6 * TAU; L += [M(board([(math.cos(q) * r * .76, math.sin(q) * r * .76, z - h * .90), (math.cos(q) * r * 1.03, math.sin(q) * r * 1.03, z - h * .60), (math.cos(q) * r * .96, math.sin(q) * r * .96, z - h * .28)], h * .045, h * .045, frame, (math.cos(q), math.sin(q), 0), 2, 0, 0, False)) for q in A]
    elif kind == 'globe':
        r = h * .46; b = turn([(r * .30, z - h * .97), (r * .80, z - h * .82), (r * 1.06, z - h * .52), (r * .82, z - h * .22), (r * .30, z - h * .07)], 7, col); k = np.exp(-((b.p[:, 2] - z + h * .56) / (h * .26)) ** 2); b.c = mix(np.broadcast_to(C(col), b.p.shape), np.broadcast_to(C(core), b.p.shape), k * .62); b.a[:] = a + .12 * (1 - k); L.append(b); L += [M(turn([(r * .34, z - h * .10), (r * .36, z - h * .02), (r * .1, z)], 6, frame)), M(turn([(r * .06, z - h * 1.06), (r * .34, z - h * 1.0), (r * .32, z - h * .94)], 6, frame)), pipe([(0, 0, z - h * 1.04), (0, 0, z - h * 1.30)], [r * .10, r * .16], 4, 1, 'coral', ends=(None, None))]
    elif kind == 'ball':      # the cheap one, for what stands by the hundred
        r = h * .50; b = turn([(r * .35, z - h), (r * .92, z - h * .70), (r * .92, z - h * .34), (r * .35, z - h * .04)], 6, col); k = np.exp(-((b.p[:, 2] - z + h * .60) / (h * .28)) ** 2); b.c = mix(np.broadcast_to(C(col), b.p.shape), np.broadcast_to(C(core), b.p.shape), k * .7); b.a[:] = a + .10 * (1 - k); L += [b, M(turn([(r * .42, z - h * .10), (r * .30, z + h * .02)], 5, frame))]
    elif kind == 'bell':
        r = h * .50; b = turn([(r * .12, z), (r * .55, z - h * .14), (r * .72, z - h * .48), (r * 1.0, z - h * .86)], 10, col, bump=lambda A, q: .10 * np.cos(A * 5) * ss(z - h * .3, z - h, q)); b = b if b.normals()[:, 0] @ b.p[:, 0] > 0 else b; b.c = mix(np.broadcast_to(C(col), b.p.shape), np.broadcast_to(C(core), b.p.shape), ss(z - h * .1, z - h * .95, b.p[:, 2]) * .55); b.a[:] = a + .2; L += [b, glow(ball((0, 0, z - h * .70), (r * .34, r * .34, h * .22), core, 7, 5), core, .03)]; L += [at(leaf(h * .5, h * .24, 'leafdark', .5, .2, 3, 'leaf', .4, 0), (0, 0, z + .01), aim_flat(q, 12)) for q in (20, 140, 260)]
    elif kind == 'jar':
        r = h * .36; b = turn([(r * .8, z - h), (r, z - h * .9), (r, z - h * .3), (r * .7, z - h * .16)], 8, col); b.c = mix(np.broadcast_to(C(col), b.p.shape), np.broadcast_to(C(core), b.p.shape), ss(z, z - h * .8, b.p[:, 2]) * .6); b.a[:] = a + .1; L += [b, turn([(r * .8, z - h * .18), (r * .8, z), (0, z + .01)], 8, 'palewood')]
    elif kind == 'drop': g = gem(h, h * .26, 6, col, a=a + .1, seed=seed); L.append(at(g, (0, 0, z), (180, 0, 0)))
    return fuse(L)
def sagline(a, b, sag=.4, n=9): a, b = np.asarray(a, float), np.asarray(b, float); t = np.linspace(0, 1, n); return a + (b - a) * t[:, None] - V(0, 0, 1) * (sag * 4 * t * (1 - t))[:, None]
def string_(a, b, n=5, sag=.5, cols=('#ffb53a', '#ff8fc0', '#5fe6dc', '#ffe27a'), h=.34, seed=0, kinds=('globe',), r=.022, hang=.10):
    """a cord from a to b with lanterns on it"""
    P = sagline(a, b, sag, 9); L = [pipe(P, r, 4, 10, 'rope', ends=(None, None))]; g = rng(seed)
    for i in range(n): t = (i + .5) / n; q = P[0] + (P[-1] - P[0]) * t - V(0, 0, 1) * sag * 4 * t * (1 - t); L.append(at(lantern(kinds[i % len(kinds)], h * g.uniform(.85, 1.2), cols[(i + seed) % len(cols)], seed=i, hang=hang), q, (0, 0, g.uniform(0, 90))))
    return L
def candle(h=.2, r=.04, col='cream', p=(0, 0, 0)): return put([turn([(r * 1.15, 0), (r, h * .3), (r * .95, h), (0, h * .96)], 6, col), flame(r * 2.2, h=.16 + r)], p) if 0 else put([turn([(r * 1.2, 0), (r, h * .3), (r * .95, h), (0, h * .97)], 6, col), at(flame(.16 + r, r * 1.1), (0, 0, h))], p)
def flame(h=.3, r=.1, seed=0, cols=('#ff4a1a', '#ff8a1f', '#ffd24a'), n=6):
    """a tongue of fire, standing on z 0"""
    g = rng(seed); T = np.linspace(0, 1, 6); s = pipe([(0, 0, 0), (g.uniform(-.1, .1) * h, g.uniform(-.1, .1) * h, h * .45), (g.uniform(-.25, .25) * h, g.uniform(-.2, .2) * h, h)], r * np.array([.55, 1.0, .95, .62, .28, .05]), n, 5, cols[0], ends=('round', 'tip')); z = np.clip(s.p[:, 2] / h, 0, 1); s.c = mix(np.broadcast_to(C(cols[1]), s.p.shape), np.broadcast_to(C(cols[0]), s.p.shape), ss(.35, 1, z)); dye(s, cols[2], ss(.40, .0, z) * .9); s.a[:] = .22; return s
def fire(r=.5, h=1.0, seed=0, n=6):
    g = rng(seed); return [at(flame(h * (1 if i == 0 else g.uniform(.45, .75)), r * (.42 if i == 0 else .26), seed + i), (0 if i == 0 else math.cos(i * 2.4) * r * .45, 0 if i == 0 else math.sin(i * 2.4) * r * .45, 0), (g.uniform(-8, 8), g.uniform(-8, 8), i * 50)) for i in range(n)]
# ---------------------------------------------------------------- signs, animals
def sign(o, col=HONEY, th=.09, icon=None, icol='gold', trim=None, seed=0):
    """a board of outline o, facing -y (its back plain), with a picture on both sides"""
    s = slab(o, th, .025, col); streaks(s, sunny(C(col)), seed, 0, 5, .4, .1, .5); L = [s]; L += [rim(inset(o, .05), .05, .02, trim, -th / 2 + .002, back=.0)] if trim else []
    if icon is not None: L += [at(q, (0, y, 0), (0, 0, z)) for q in flat(icon) for y, z in ((-th / 2 - .005, 0), (th / 2 + .005, 180))]
    return L
def cat(col='orange', col2='cream', k=1.0, seed=0, lie=False, look=20):
    """a cat (sitting .55 m high, or lying); faces -y"""
    c, d = C(col), C(col2); L = []
    if lie: L += [pipe([(-.26, .02, .13), (0, 0, .16), (.24, -.02, .13)], [.13, .15, .12], 8, 6, c), pipe([(-.30, .03, .10), (-.42, -.10, .06), (-.30, -.24, .05)], [.05, .045, .03], 6, 5, c), pipe([(.24, -.06, .08), (.36, -.16, .04), (.40, -.24, .035)], .045, 6, 3, c)]; hp = V(.33, -.08, .27)
    else: L += [pipe([(0, .06, 0), (0, .06, .14), (0, -.01, .32), (0, -.04, .42)], [.15, .17, .12, .085], 9, 6, c), pipe([(-.05, .18, .03), (-.26, .16, .03), (-.30, -.02, .035), (-.18, -.10, .035)], [.05, .045, .04, .03], 6, 7, c)] + [pipe([(x, -.05, .28), (x * 1.1, -.12, .12), (x * 1.1, -.15, .02)], [.05, .04, .045], 6, 3, d) for x in (-.06, .06)]; hp = V(0, -.08, .50)
    h = [ball((0, 0, 0), (.13, .115, .105), c, 9, 6), ball((0, -.09, -.03), (.055, .05, .04), d, 6, 4), ball((0, -.135, -.012), (.016, .012, .012), 'rose', 4, 3)] + [horn([(x, .01, .06), (x * 1.35, 0, .17)], .052, 5, c, 2) for x in (-.075, .075)] + [glow(ball((x, -.105, .025), (.026, .014, .03), 'lime', 6, 4), 'lime', .35) for x in (-.05, .05)]; L += put(h, hp, (0, 0, look)); s = fuse(L); st = np.sin(s.p[:, 1] * 30 + s.p[:, 2] * 34) ; dye(s, tone(c, .78, 1.1), ss(.45, .8, st) * .5 * (np.linalg.norm(s.c - c, axis=1) < .02)); return at(s, (0, 0, 0), (0, 0, 0), k)
def bird(col='sky', belly='coral', k=1.0):
    return at(fuse([pipe([(0, .10, .10), (0, .02, .12), (0, -.07, .20)], [.045, .085, .06], 8, 5, col), ball((0, -.09, .235), .062, col, 8, 6), ball((0, -.04, .12), (.066, .075, .07), belly, 7, 5), horn([(0, -.14, .235), (0, -.21, .225)], .024, 5, 'amber', 2), lock([(0, .10, .11), (0, .20, .13), (0, .30, .17)], [.03, .045, .04], [.012, .01, .006], (0, 0, 1), col, None, 3)] + [lock([(x * .07, -.02, .16), (x * .09, .08, .12), (x * .05, .18, .12)], [.03, .055, .012], [.02, .02, .008], (x, 0, .3), tone(C(col), .8), None, 3) for x in (-1, 1)] + [ball((x * .045, -.125, .25), .014, 'ink', 5, 3) for x in (-1, 1)] + [pipe([(x * .03, -.01, .07), (x * .03, -.02, 0)], .009, 4, 1, 'amber') for x in (-1, 1)]), (0, 0, 0), (0, 0, 0), k)
def snail(col='coral', k=1.0): return at(fuse([pipe([(0, .16, .02), (0, 0, .035), (0, -.13, .05), (0, -.17, .11)], [.015, .05, .042, .03], 7, 6, '#e8c48a')] + [pipe([(x, -.17, .12), (x * 1.8, -.20, .20)], [.010, .008], 4, 1, '#e8c48a') for x in (-.018, .018)] + [pipe([(0, .02 + math.cos(t) * r, .115 + math.sin(t) * r) for t, r in ((i * .75, .085 * (1 - i / 14)) for i in range(12))], [.05, .02], 7, 14, col)]), (0, 0, 0), (0, 0, 0), k)
def owl(col='#b07ad8', k=1.0): return at(fuse([turn([(.10, 0), (.17, .10), (.18, .26), (.14, .40), (.15, .48), (.10, .58), (0, .61)], 9, col), ball((0, -.09, .22), (.12, .10, .16), 'cream', 8, 6)] + [ball((x * .065, -.125, .47), (.055, .035, .06), 'white', 8, 5) for x in (-1, 1)] + [glow(ball((x * .06, -.150, .47), (.036, .020, .040), 'amber', 7, 4), 'amber', .35) for x in (-1, 1)] + [ball((x * .058, -.166, .47), (.018, .010, .022), 'ink', 6, 4) for x in (-1, 1)] + [horn([(x * .10, -.02, .54), (x * .15, -.02, .70)], .04, 5, col, 2) for x in (-1, 1)] + [horn([(0, -.14, .42), (0, -.20, .37)], .025, 4, 'amber', 2)] + [lock([(x * .16, 0, .40), (x * .21, .03, .22), (x * .12, .06, .04)], [.05, .09, .02], [.03, .03, .01], (x, 0, 0), tone(C(col), .8), None, 3) for x in (-1, 1)]), (0, 0, 0), (0, 0, 0), k)
def mouse(col='#c9b8d8', k=1.0): return at(fuse([pipe([(0, .10, .05), (0, 0, .07), (0, -.10, .06), (0, -.16, .045)], [.04, .06, .045, .012], 7, 6, col)] + [ball((x * .045, -.06, .12), (.035, .012, .035), 'pink', 6, 4) for x in (-1, 1)] + [ball((x * .025, -.125, .07), .010, 'ink', 4, 3) for x in (-1, 1)] + [pipe([(0, .10, .04), (.05, .20, .02), (0, .28, .02)], [.012, .005], 4, 4, 'pink')]), (0, 0, 0), (0, 0, 0), k)
def turned(L, a=90): return put(L, (0, 0, 0), (0, 0, a))
def dormer(w=1.4, h=1.2, d=1.8, cols=TURQ, rise=.95, col=CREAM, frame=HONEY, shut=None, flowers=None, seed=0, kind='round', win=.72, tile=.32):
    """a small gabled window house for a roof: its front at y = 0, its foot at z 0, going back d (+y)"""
    g = Gable(d, w / 2, h + rise, h, over=.22, eave=.26, k=.45, sweep=.12, x=d / 2); sh = shell([(-.6, d, w, d / 2, 0), (h * .5, d, w, d / 2, 0), (h, d, w, d / 2, 0)] + g.gable(3, .12), col, .06, 2, 2, low=None, seed=seed); L = [sh]
    for s in (-1, 1): S = g.S(s); L += [shingle(S, max(3, int(g.len_(s) / tile)), max(3, int(d / tile)), cols, seed + s, .05), deck(S, 3, 3, .07, under_(cols)), verge(S, 0, .15, .07, frame, 5)]
    L += ridge([(-.22, 0, h + rise + .12), (d, 0, h + rise + .03)], .09, 4, cols, seed); L = turned(L); return L + put(window(win, h * .82, kind, frame, shut, flowers, seed=seed, sill=not flowers), (0, -.01, h * .16))
def roof(g, cols=CORAL, seed=0, tile=.5, thick=.07, shape='soft', verge_=HONEY, rcols=None, rr=.17, th=.13, sides=(-1, 1), odd_col=None, curls=True, keep=None, vw=.26):
    """a whole gable roof: boards, tiles, verges with curled ends, ridge"""
    L = []; n = max(3, int(round((g.w + 2 * g.over) / tile)))
    for s in sides: S = g.S(s); L += [deck(S, 8, 5, th, under_(cols)), shingle(S, max(3, int(round(g.len_(s) / tile * 1.05))), n, cols, seed + s, thick, shape, odd_col=odd_col, keep=keep)] + [verge(S, u, vw, .10, verge_, 7, seed=seed, out=.03) for u in (0, 1)]
    S = g.S(-1); T = np.linspace(0, 1, 7); P = S(T, T * 0) + [0, 0, thick * 1.2]; P[0, 0] -= .05; P[-1, 0] += .05; L += ridge(P, rr, max(5, int(g.w / .55)), rcols or cols, seed)
    if curls: L += [curl(P[0] + [.1, 0, .02], (-1, 0, .3), .22, .085, verge_, 1.0), curl(P[-1] + [-.1, 0, .02], (1, 0, .3), .22, .085, verge_, 1.0)]
    return L
def wall_beams(pts, y, t=.20, col=HONEY, seed=0, out=.07, face='f', x=0.0):
    """timbers on a flat wall: pts [(a0, z0, a1, z1)]; face f (plane y), b, l (plane x = -..), r"""
    L = []
    for i, (a0, z0, a1, z1) in enumerate(pts):
        P = {'f': lambda a, z: (a, -y, z), 'b': lambda a, z: (-a, y, z), 'r': lambda a, z: (y, a, z), 'l': lambda a, z: (-y, -a, z)}[face]; N = {'f': (0, -1, 0), 'b': (0, 1, 0), 'r': (1, 0, 0), 'l': (-1, 0, 0)}[face]; q = [np.array(P(a0, z0)) + np.array(N) * (out - .06), np.array(P(a1, z1)) + np.array(N) * (out - .06)]; L.append(board(q, t, .14, col, N, max(1, int(np.linalg.norm(q[1] - q[0]) / 1.2)), seed + i, .2))
    return L
def palings(x0, x1, w, lo, hi, y=0.0, col='coral', t=.07, seed=0, gap=.012, skip=None, back=True):
    """an upright boarded wall on the plane y (facing -y): boards w wide, their foot and head from numbers or functions of x; skip: (x0, x1, z) an opening"""
    g = rng(seed); n = max(1, int(round((x1 - x0) / w))); e = np.linspace(x0, x1, n + 1); L = []; f = lambda q, x: float(q(x)) if callable(q) else q
    for a, b in zip(e[:-1], e[1:]):
        m = (a + b) / 2; z0 = max(f(lo, m), skip[2]) if skip and skip[0] < m < skip[1] else f(lo, m)
        if min(f(hi, a), f(hi, b)) - z0 < .06: continue
        c = tone(C(col), g.uniform(.90, 1.08), g.uniform(.92, 1.08), g.uniform(-6, 6)); s = bx((b - a - gap, t, 1.0), (0, 0, 0), c); tt = t * g.uniform(-.25, .25); X = np.where(s.p[:, 0] < 0, a, b) - np.sign(s.p[:, 0]) * gap / 2; up = s.p[:, 2] > 0; z = np.where(up, np.where(s.p[:, 0] < 0, f(hi, a), f(hi, b)), z0); s.p = np.stack([X, s.p[:, 1] + y + tt, z], 1); s.n = None; s = crisp(s, 30); dye(s, dusky(c, .6), ~up * .35); L.append(s)
    return L
def on(face, L, a, z, y, tilt=0):
    """what is made facing -y set on another wall: face f b l r, a along it (seen from outside to the right), z up, y the wall's distance"""
    r = {'f': 0, 'r': 90, 'b': 180, 'l': -90}[face]; return put(L, tuple(R(0, 0, r) @ V(a, -y, z)), R(0, 0, r) @ R(tilt, 0, 0))
# ---------------------------------------------------------------- cloth: tents, pennants, awnings
def gore(S, u0, u1, v0=0.0, v1=1.0, col='coral', sag=.06, nx=3, nv=6, thick=.03, back=None, ref=None, hem=None, trim='gold'):
    """one strip of a tent between two seams, sagging inward between them; hem: how much of its lower end is a coloured border"""
    A, B = np.meshgrid(np.linspace(u0, u1, nx + 1), np.linspace(max(v0, .004), v1, nv + 1), indexing='ij'); a, b = A.ravel(), B.ravel(); N = _nrm(S, a, b, ref); t = (a - u0) / (u1 - u0); p = S(a, b) - N * (sag * 4 * t * (1 - t) * np.clip((b - v0) / max(1e-6, v1 - v0) * 2, .25, 1))[:, None]; s = cloth(p.reshape(nx + 1, nv + 1, 3), col, thick, back if back is not None else dusky(C(col), .25))
    k = (nx + 1) * (nv + 1); e = np.cross(s.p[s.f[0, 1]] - s.p[s.f[0, 0]], s.p[s.f[0, 2]] - s.p[s.f[0, 0]])
    if e @ N[0] < 0: s.c = np.concatenate([s.c[k:], s.c[:k]])      # the outer side is the coloured one
    if hem: vv = np.concatenate([b, b]); dye(s, trim, ss(v1 - hem - .02, v1 - hem + .02, vv))
    return s
def tongues(Q, d=.3, cols=('coral', 'cream'), out=(0, 0, 0), th=.02, pointed=False):
    """a scalloped border hanging from the points Q, one tongue between each two; out: how it stands off at its foot"""
    Q = np.asarray(Q, float); L = []; o = np.asarray(out, float)
    for i in range(len(Q) - 1):
        a, b = Q[i], Q[i + 1]; m = (a + b) / 2; D = V(0, 0, -d) + (o if o.ndim == 1 else o[i]); p = np.array([a, b, b + D * .62, m + D, a + D * .62] if not pointed else [a, b, m + D]); n = unit(np.cross(p[1] - p[0], p[2] - p[0])); k = len(p); q = np.concatenate([p + n * th / 2, p - n * th / 2]); f = [(0, j, j + 1) for j in range(1, k - 1)]; f = f + [(z + k, y + k, x + k) for x, y, z in f]; s = Skin(q, f); s.c[:] = C(cols[i % len(cols)]); s.n = np.concatenate([np.tile(n, (k, 1)), np.tile(-n, (k, 1))]); L.append(s)
    return L
def pennon(p, L=1.0, h=.4, col='coral', d=(1, 0, 0), seed=0, col2=None, tail=True):
    """a long flag from the pole at p, out along d: for the mesh `cloth` (UV.x 0 at the pole, 1 at its free end)"""
    d = unit(d); s_ = V(-d[1], d[0], 0); T, H = np.meshgrid(np.linspace(0, 1, 7), np.linspace(-.5, .5, 3), indexing='ij'); k = 1 - T * (.75 if tail else .1); q = np.asarray(p, float) + d * (T * L)[..., None] + s_ * (np.sin(T * 7 + seed) * .07 * L * T)[..., None] + V(0, 0, 1) * (H * h * k - T * T * h * .5)[..., None]; s = cloth(q, col, .012, col); t = np.concatenate([T.ravel()] * 2); hh = np.concatenate([H.ravel()] * 2)
    if col2: dye(s, col2, ss(.1, .3, np.abs(hh)) * 0 + (np.abs(hh) < .1) * 1.0)
    s.w = t; return s
def rug(w, d, cols=('coral', 'cream', 'turquoise'), seed=0, z=.02, fringe=True):
    """a carpet lying on z: borders one in another"""
    L = []
    for i, c in enumerate(cols): k = 1 - i * .26; o = rrect(w - i * .34 * min(1, w / 2), d - i * .34 * min(1, d / 2), .06); L.append(crisp(ringed([(z - .02 if i == 0 else z + i * .006 - .004, o), (z + .012 + i * .006, o * .985)], c, (False, True)), 40))
    if fringe: L += [bx((.05, .10, .012), (x, s * (d / 2 + .03), z), cols[1]) for s in (-1, 1) for x in np.linspace(-w / 2 + .06, w / 2 - .06, max(3, int(w / .2)))]
    return L
def cushion(w=.5, h=.22, col='violet', p=(0, 0, 0), r=(0, 0, 0)): s = ball((0, 0, h / 2), (w / 2, w / 2, h / 2), col, 10, 6); q = s.p; k = 1 + .16 * np.cos(np.arctan2(q[:, 1], q[:, 0]) * 4 + math.pi) ** 2; s.p[:, :2] *= k[:, None]; return at(s, p, r)
def bedroll(l=1.7, w=.75, col='violet', col2='cream', p=(0, 0, 0), yaw=0): return put([crisp(ringed([(0, rrect(w, l, .1)), (.12, rrect(w, l, .1)), (.17, rrect(w * .9, l * .95, .1))], 'linen'), 40), crisp(ringed([(.08, rrect(w * 1.08, l * .64, .1, 2, 2)), (.20, rrect(w * 1.08, l * .64, .1, 2, 2)), (.26, rrect(w * .94, l * .60, .1, 2, 2))], col), 40), bx((w * 1.1, .14, .20), (0, l * .30, .17), col2), cushion(w * .75, .16, col2, (0, l * .40 + .06, .15))], p, (0, 0, yaw))
def guy(a, b, col='rope', peg=True): a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); return [pipe([a, b], .016, 4, 1, col, ends=(None, None))] + ([board([b + [d[0] * -.03, d[1] * -.03, .14], b + [d[0] * .1, d[1] * .1, -.25]], .06, .05, HONEY, (0, 1, .1), 1, 0, 0)] if peg else [])
def tree_(P, r, puffs, cols, n, size, seed=0, bark='bark', twigs=5, blossom=None, share=0, nn=10, **k):
    """a tree of one's own: its trunk along P with radii r, puffs of leaves, branches to some of them"""
    t = trunk(P, r, nn, bark, seed, seg=len(P) * 2 + 2); P = np.asarray(P, float); L = [t]
    for i, q in enumerate(puffs[1:twigs + 1]): a = spline(P, .62 + .3 * (i % 3) / 3); d = np.array(q[:3]) - a; L.append(branch(a, d, np.linalg.norm(d) * .85, r[-1] * .75, bark, .1, seed + i))
    return L + [crown(puffs, cols, n, size, seed, blossom=blossom, share=share, round_=False, sides=8, **k)]
def curtain(A, B, E, D, col='coral', tie=.52, pinch=.22, foot=.5, folds=2.5, depth=.07, N=(0, -1, 0), nx=9, nt=7, band=SUNF[0], hem=None, back=None):
    """a flap or curtain drawn aside: top from A (its fixed side) to B, foot from E to D as it would hang free; gathered at the height `tie` to `pinch` of its width"""
    A, B, C_, D = (np.asarray(q, float) for q in (A, B, E, D)); N = unit(N); T, S = np.linspace(0, 1, nt + 1), np.linspace(0, 1, nx + 1); k = np.where(T < tie, lerp(1, pinch, ss(0, tie, T) ** .8), lerp(pinch, foot, ss(tie, 1.05, T))); P = []
    for t, q in zip(T, k): o, i = lerp(A, C_, t), lerp(B, D, t); P.append(o + (i - o) * (q * S)[:, None] + N * (depth * (.35 + 1.1 * (1 - q)) * np.sin(S * folds * TAU + t * 1.3) + .05 * (1 - q))[:, None])
    s = cloth(np.array(P).transpose(1, 0, 2), col, .03, back or dusky(C(col) if isinstance(col, str) else col, .25)); zz = np.concatenate([np.tile(T, nx + 1)] * 2); wv = np.concatenate([np.repeat(np.sin(S * folds * TAU), nt + 1)] * 2); dye(s, dusky(s.c, .6), ss(.2, -1, wv) * .5)
    if hem: dye(s, hem, ss(.86, .92, zz))
    o, i = lerp(A, C_, tie), lerp(B, D, tie); m = o + (i - o) * pinch; q = N * (depth * 1.4 + .04); return [s, pipe([o - q * .3, o + q * 1.1 + (m - o) * .1, m + q * 1.2, m + unit(m - o) * .05 - q * .4], .035, 5, 6, band)]
def seam(S, u, v0=.03, v1=1.0, r=.024, col='cream', n=6, off=.012, ref=None): T = np.linspace(v0, v1, n); a = np.full(n, u); return pipe(S(a, T) + _nrm(S, a, T, ref) * off, r, 4, n, col, ends=(None, None))

def spiral(z1, r0, r1, a0, a1, rise=.2, col=HONEY, seed=0, rail_=True, z0=0.0, c=(0, 0), posts=4, rh=.95, tread=.10):
    """a stair winding from the angle a0 (degrees, at height z0) to a1 at z1, treads between the radii r0 and r1, a rail on its outer side; the last tread lies level with z1"""
    n = int(round((z1 - z0) / rise)); L = []; g = rng(seed); P = lambda a, r, z: np.array([math.cos(a) * r + c[0], math.sin(a) * r + c[1], z]); A = np.radians(np.linspace(a0, a1, n + 1)); da = abs(A[1] - A[0]); m = (r0 + r1) / 2
    for i in range(n): a = (A[i] + A[i + 1]) / 2; q = bx((r1 - r0, da * m * 1.22, tread), P(a, m, z0 + (i + 1) * rise - tread / 2), tone(C(col), g.uniform(.92, 1.10), 1, g.uniform(-6, 6)), (g.uniform(-1, 1), 0, math.degrees(a) + g.uniform(-2, 2))); L.append(q)
    T = np.linspace(0, 1, 8); f = lambda t, r, dz: np.array([P(np.interp(q, np.linspace(0, 1, n + 1), A), r, z0 + q * (z1 - z0) + dz) for q in t])
    for r in (r0 + .10, r1 - .10): L.append(board(f(T, r, -.10), .10, .24, tone(C(col), .86), (0, 0, 1), 14, seed, 0))
    if rail_:
        k = max(3, int(da * n * r1 / 1.15)); K = np.linspace(.02, 1, k + 1); L += [board([q + [0, 0, .02], q + [0, 0, rh + .1]], .09, .09, col, (0, 1, .01), 1, seed + i, 0) for i, q in enumerate(f(K, r1 - .06, 0))]; L.append(board(f(T, r1 - .06, rh), .13, .09, col, (0, 0, 1), 14, seed + 1, 0)); L.append(board(f(T, r1 - .06, rh * .5), .06, .07, col, (0, 0, 1), 14, seed + 2, 0))
    for t in np.linspace(.35, .95, posts): q = f([t], r1 - .12, -.25)[0]; b = P(math.atan2(q[1] - c[1], q[0] - c[0]), r1 - .30, z0 - .8); L.append(log_(tuple(b), tuple(q), .085, col, seed + int(t * 10), 6, seg=2))
    return L
def floor_(r, z, th=.14, w=.42, col=HONEY, seed=0, c=(0, 0), hole=None, keep=None):
    """a round floor of boards with a hoop, its upper face at z"""
    L = []; n = int(round(2 * r / w)); g = rng(seed); e = np.linspace(-r, r, n + 1)
    for a, b in zip(e[:-1], e[1:]): m = (a + b) / 2; h = math.sqrt(max(.02, r * r - m * m)) - .02; L.append(bx((2 * h * g.uniform(.99, 1.02), b - a - .02, th), (c[0], m + c[1], z - th / 2 + g.uniform(-.008, .008)), tone(C(col), g.uniform(.90, 1.10), 1, g.uniform(-6, 6))))
    T = np.arange(25) / 24 * TAU; L.append(board(np.stack([np.cos(T) * r + c[0], np.sin(T) * r + c[1], T * 0 + z - th * .6], 1), .10, .26, tone(C(col), .82), (0, 0, 1), 24, seed, 0, False)); return L
def round_wall(r, z0, z1, col=CREAM, n=16, belly=.06, seed=0, c=(0, 0), low='#e0a58e'):
    T = np.linspace(0, 1, 5); s = turn([(r * (1 + belly * math.sin(t * math.pi)), lerp(z0, z1, t)) for t in T], n, col); s = at(s, (c[0], c[1], 0)); q = noise(s.p[:, 0] * .8 + 5 + seed, s.p[:, 1] * .8, s.p[:, 2] * .8); dye(s, sunny(C(col), 1), ss(.55, .8, q) * .6); dye(s, tone(C(col), .93, 1.6, 8), ss(.42, .15, q) * .7)
    if low: dye(s, low, ss(z0 + .9, z0, s.p[:, 2]) * .5)
    return s
def round_(L, a, r, z, c=(0, 0), tilt=0):
    """what is made facing -y set on a round wall of radius r at the angle a (degrees, -90 the front)"""
    t = math.radians(a); return put(L, (math.cos(t) * r + c[0], math.sin(t) * r + c[1], z), R(0, 0, a + 90) @ R(tilt, 0, 0))
def hat(r, z0, zr, cols=CORAL, eave=.6, k=.6, tip=(0, 0), c=(0, 0), tile=.42, shape='soft', seed=0, wave=None, th=.12, ball_=SUNF[0], sq=2, sy=1.0, thick=.06, odd_col=None, rim_=HONEY):
    """a whole pointed roof in tiles"""
    g = Cone(r, z0, zr, eave, k, tip, c, sq, sy, wave); S = g.S(); v = np.linspace(0, 1, 20); l = np.linalg.norm(np.diff(S(v * 0, v), axis=0), axis=1).sum(); L = [deck(S, 16, 4, th, under_(cols), v=(.04, 1)), shingle(S, max(3, int(l / tile)), g.per(tile * 1.05), cols, seed, thick, shape, closed=True, odd_col=odd_col)]
    if rim_: T = np.linspace(0, 1, 25); L.append(board(S(T, T * 0 + 1.0) - [0, 0, .07], .10, .15, rim_, (0, 0, 1), 24, seed, 0, False))
    if ball_: L.append(at(turn([(.13, -.25), (.10, .0), (.05, .10), (.11, .20), (.13, .30), (.08, .40), (0, .62)], 7, ball_), S(np.array([0.]), np.array([0.]))[0]))
    return L
def _arc(x, z, r, a, b, n=6, k=1.0): return [(x + math.cos(math.radians(t)) * r, z + math.sin(math.radians(t)) * r * k) for t in np.linspace(a, b, n)]
_SIGNS = [      # an alphabet of our own, a storybook's: moon, star, spiral, leaf, drop, sun, wave, eye, flame, seed. Strokes in a square of 1, x from -.5 to .5
    [_arc(0, .5, .46, 50, 310, 8), _arc(.17, .5, .34, 62, 298, 7)],
    [[(0, 1), (.12, .62), (.48, .5), (.12, .38), (0, 0), (-.12, .38), (-.48, .5), (-.12, .62), (0, 1)]],
    [[(math.cos(t) * (.06 + .066 * t), .5 + math.sin(t) * (.06 + .066 * t)) for t in np.linspace(0, 6.6, 13)]],
    [[(0, 0), (-.30, .38), (-.22, .72), (0, 1), (.22, .72), (.30, .38), (0, 0)], [(0, .1), (0, .66)]],
    [[(0, 1), (-.20, .62), (-.32, .34), (-.20, .08), (0, 0), (.20, .08), (.32, .34), (.20, .62), (0, 1)]],
    [_arc(0, .5, .22, 0, 360, 8)] + [[(math.cos(a) * .34, .5 + math.sin(a) * .34), (math.cos(a) * .50, .5 + math.sin(a) * .50)] for a in np.arange(6) * TAU / 6 + .5],
    [[(x, z + .10 * math.sin(x * 9)) for x in np.linspace(-.45, .45, 8)] for z in (.25, .5, .75)],
    [[(-.5, .5), (-.25, .72), (0, .8), (.25, .72), (.5, .5), (.25, .28), (0, .2), (-.25, .28), (-.5, .5)], _arc(0, .5, .10, 0, 360, 6)],
    [[(0, 0), (-.30, .22), (-.24, .52), (-.06, .70), (0, 1), (.20, .66), (.30, .30), (0, 0)]],
    [_arc(0, .32, .26, 0, 360, 8), [(0, .58), (0, .80), (.20, 1)], [(0, .80), (-.20, 1)]]]
def rune(i, h=.2, thick=.12, col='cyan', a=.12, deep=.012):
    """one of our signs (0 to 9), h high, standing at the nought facing -y: strokes that shine"""
    L = []; r = h * thick * .42
    for P in _SIGNS[i % 10]: s = pipe([(x * h * .9, 0, z * h) for x, z in P], r, 4, max(1, len(P) - 1), col); s.p[:, 1] *= max(deep, .006) / r; L.append(s)
    return glow(fuse(L), col, a)
def rune_ring(n, r, h, col='cyan', a=.12, seed=0, up=True):
    """signs in a ring lying on the ground (up) or standing round a pillar"""
    L = []
    for i in range(n): s = at(rune(i * 3 + seed, h, .13, col, a), (0, 0, -h / 2)); L.append(at(at(s, (0, -r, 0), (-90, 0, 0) if up else (0, 0, 0)), (0, 0, 0), (0, 0, i / n * 360)))
    return fuse(L)
from zw import mushroom as _mushroom
def mushroom(h, r, cap='red', col='cream', dots='white', n=12, lean=(0, 0), seed=0, a=1.0, tall=.62, under=None, droop=.25):
    """zw's mushroom; a small one (under 1 m) with fewer corners and flat dots: 200 triangles for 470"""
    if h >= 1.0: return _mushroom(h, r, cap, col, dots, n, lean, seed, a, tall, under, droop)
    s = _mushroom(h, r, cap, col, None, min(n, 8), lean, seed, a, tall, under, droop)
    if dots is None: return s
    H = r * tall; top = V(lean[0] * h, lean[1] * h, h * (1 - tall * r / h * .6)); M = R(math.degrees(-lean[1] * 1.2), math.degrees(lean[0] * 1.2), 0); L = []
    for i in range(5): b = i * 2.4 + seed; q = r * lerp(.22, .86, ((i + .5) / 5) ** .6); z = H * np.interp(q / r, [0, .32, .66, .93], [.99, .92, .69, .34]); L.append(at(turn([(r * .15, -.02 * r), (0, r * .035)], 6, dots), (math.cos(b) * q, math.sin(b) * q, z), aim(unit((math.cos(b) * q * .9, math.sin(b) * q * .9, r * .75))), 1.15 - .1 * i))
    return fuse([s, at(fuse(L), top, M)])
# ---------------------------------------------------------------- grown things: fat trunks one lives in, great rocks
def bark_(s, col, seed=0, moss_=None, f=1.1, light=None):
    """a grown skin painted: long streaks up the wood, moss on what looks up and at the foot"""
    c = C(col); a = np.arctan2(s.p[:, 1], s.p[:, 0]); q = noise(np.cos(a) * 3.2 + seed, np.sin(a) * 3.2, s.p[:, 2] * .22 * f); dye(s, light or sunny(c, 1.0), ss(.54, .80, q) * .75); dye(s, dusky(c, .9), ss(.44, .20, q) * .8); s.normals()
    if moss_: m = noise(s.p[:, 0] * .9 + seed, s.p[:, 1] * .9, s.p[:, 2] * .9); dye(s, moss_, ss(.25, .75, s.n[:, 2] + (m - .5) * 1.0) * .9); dye(s, moss_, ss(1.0, .0, s.p[:, 2] + (m - .5) * 1.6) * .5)
    return s
def grown(P, r, roots=7, reach=3.8, seed=0, col='barkviolet', tris=2800, vox=.17, moss_='moss', knots=(), ridge_=.16, extra=(), rr=(.75, .30), z0=1.3, down=1.3, light=None, lobes=7):
    """a giant's trunk as one soft skin: along P with radii r, roots reaching out; knots [(point, radius)]; extra [(points, radii)] more limbs"""
    g = rng(seed); P = [np.asarray(q, float) for q in P]; R_ = max(max(r), reach) + .9; top = max([q[2] + k for q, k in zip(P, r)] + [np.max(np.array(e[0])[:, 2]) + max(e[1]) for e in extra] + [0]) + .7; X = max([R_] + [np.abs(np.array(e[0])[:, :2]).max() + max(e[1]) + .4 for e in extra]); f = Field((-X, -X, -down - .5), (X, X, top), vox); f.chain([P[0] - [0, 0, down + .6]] + P, [r[0] * 1.1] + list(r), .5)
    for i in range(roots): a = (i + g.uniform(-.25, .25)) / roots * TAU + .3; d = V(math.cos(a), math.sin(a), 0); s_ = V(-d[1], d[0], 0) * g.uniform(-.7, .7); l = reach * g.uniform(.82, 1.08); f.chain([P[0] + d * r[0] * .55 + [0, 0, z0 * g.uniform(.8, 1.3)], P[0] + d * lerp(r[0], l, .45) + s_ * .4 + [0, 0, z0 * .42], P[0] + d * l * .85 + s_ + [0, 0, .02], P[0] + d * l * 1.05 + s_ * 1.3 - [0, 0, .8]], [rr[0], rr[0] * .8, rr[1] * 1.25, rr[1]], .45)
    for p, k in knots: f.ell(p, (k, k, k), .4)
    for q, k in extra: f.chain(q, k, .4)
    f.push(lambda X, Y, Z: ridge_ * (np.cos(np.arctan2(Y, X) * lobes + 1.4 * np.sin(Z * .5 + seed)) * .55 + (noise(X * 1.1 + seed, Y * 1.1, Z * .5) - .5) * 1.5)); s = blob(f, tris, col); return bark_(s, col, seed, moss_, light=light)
def tree_of(s): from mathutils.bvhtree import BVHTree; return BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
def stick(T, L, a, z, out=0.0, c=(0, 0), turn_=.5, far=30, tilt=0):
    """what is made facing -y set on a grown skin (T = tree_of(skin)) where one sees it from the angle a (degrees, -90 the front) at the height z"""
    t = math.radians(a); d = V(math.cos(t), math.sin(t), 0); h = T.ray_cast(Vector(np.array([c[0], c[1], z]) + d * far), Vector(-d)); 
    if h[0] is None: return []
    p, n = np.array(h[0]), np.array(h[1]); n = n if n @ d > 0 else -n; m = unit(unit(V(n[0], n[1], 0) + 1e-6) * turn_ + d * (1 - turn_)); return put(L, tuple(p + d * out), R(0, 0, math.degrees(math.atan2(m[1], m[0])) + 90) @ R(tilt, 0, 0))
def shelf(r, col='coral', a=1.0, th=.30, seed=0, n=9):
    """a shelf mushroom growing out of a wall at y = 0 towards -y"""
    A = np.linspace(-math.pi * .98, -.02 * math.pi, n); k = 1 + .06 * np.sin(A * 5 + seed); top = np.stack([np.cos(A) * r * k, np.sin(A) * r * .8 * k, A * 0], 1); P = [np.array([(0, .05, r * th)] * n), top * [.62, .62, 1] + [0, 0, r * th * .72], top + [0, 0, r * th * .12], top * .985 - [0, 0, r * th * .12], top * [.4, .4, 1] - [0, 0, r * th * .25], np.array([(0, .05, -r * th * .7)] * n)]; s = loft(np.array(P), col, (False, False), closed=False); f = s.p[s.f].mean(1) - [0, -r * .2, 0]; nn = np.cross(s.p[s.f[:, 1]] - s.p[s.f[:, 0]], s.p[s.f[:, 2]] - s.p[s.f[:, 0]]); s.f = s.f if (f * nn).sum() > 0 else s.f[:, ::-1]; i = np.arange(len(s.p)) // n; dye(s, sunny(C(col), 1), (i <= 1) * .5); dye(s, 'cream', (i == 2) * .35); dye(s, dusky(C(col), .4), (i >= 3) * .6); s = crisp(s, 60)
    if a < 1: s.a[:] = a
    return s
def cap_(r, h, col, under='#ffe0c8', n=22, droop=.30, seed=0, dots='cream', nd=11, glow_=.45, wave=.05, gills=26, tip=(0, 0), dot_r=.13):
    """a great mushroom cap one lives under, its rim at z 0, h high; its gills shine"""
    prof = [(r * .22, -h * .02), (r * .70, -h * .06), (r * .97, -h * droop * .8), (r * 1.03, -h * droop * .55), (r * 1.02, -h * .02), (r * .93, h * .26), (r * .76, h * .52), (r * .52, h * .77), (r * .26, h * .94), (0, h)]; w = lambda A, z: wave * (np.sin(A * 3 + seed) * .7 + np.sin(A * 5 + seed * 2) * .5); s = turn(prof, n, col, bump=w); i = np.minimum(np.arange(len(s.p)) // n, len(prof) - 1); z = s.p[:, 2]; ins = i < 3; dye(s, under, ins * 1.0); q = noise(s.p[:, 0] * 1.1 + seed, s.p[:, 1] * 1.1, z * 1.1); dye(s, sunny(C(col), 1.1), ss(h * .35, h, z) * .55 * ~ins + ss(.6, .8, q) * .35 * ~ins); dye(s, tone(C(col), .80, 1.12, -12), ss(h * .30, -h * .3, z) * .75 * ~ins); s.a = np.where(ins, glow_, 1.0); s = crisp(s, 60); L = [s]
    if gills: L += [glow(Skin(np.array([(math.cos(a) * r * k, math.sin(a) * r * k, zz) for k, zz in ((.20, -h * .02), (.95, -h * droop * .8), (.72, -h * .24), (.24, -h * .16))]), np.array([(0, 1, 2), (0, 2, 3)])).paint(C(under)), None, glow_) for a in np.arange(gills) / gills * TAU]
    pr = np.array(prof[4:]); L += [at(ball((0, 0, 0), (r * dot_r, r * dot_r, r * .035), dots, 8, 4), (math.cos(a) * q * r * (1 + w(a, 0)), math.sin(a) * q * r * (1 + w(a, 0)), zz), aim(unit((math.cos(a) * q * h, math.sin(a) * q * h, r * (1.02 - q) + .12 * r))), k) for a, q, zz, k in [(j * 2.4 + seed, qq, float(np.interp(-qq, -pr[:, 0] / r, pr[:, 1])), 1.25 - .55 * qq) for j, qq in [(j, .10 + .80 * ((j + .3) / nd) ** .6) for j in range(nd)]]] if dots else []
    if tip != (0, 0): L = bent(L, lambda p: p + np.stack([tip[0] * np.clip(p[:, 2] / h, 0, 1) ** 1.5, tip[1] * np.clip(p[:, 2] / h, 0, 1) ** 1.5, 0 * p[:, 0]], 1))
    return L
def fern_(p=(0, 0, 0), r=.6, n=7, seed=0, cols=('leafdark', 'leaf2'), a=1.0, up=42):
    """a fern of arching fronds, each a folded blade with a toothed edge"""
    g = rng(seed); L = []
    for i in range(n): s = leaf(r * g.uniform(.8, 1.15), r * .34, cols[0], .55, .22, 6, cols[1], .35, .5); q = s.p; k = np.repeat(np.arange(7) % 2, 3) * np.tile([1, 0, 1], 7); q[:, 0] *= 1 - .45 * k; s.n = None; L.append(at(s, (0, 0, 0), aim_flat(i / n * 360 + g.uniform(-15, 15), up + g.uniform(-10, 12))))
    s = at(fuse(L), p); 
    if a < 1: s.a[:] = a
    return s
