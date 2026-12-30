"""Pieces made of rings, boards and leaves, each a Skin (kit.py). What needs no distance field: faster, and it keeps a sharp edge.
    tube(points, radii, sides, seg, col, bump)      anything bent and round: branch, horn, handle. col(t, a, p) and bump(t, a): by the way along (0..1) and round
    twigged, tail                                   a branch that ends in nothing, with twigs off it
    cards, combs, sprigs, lobed (P, D, N, wide, long, colours)   thousands of leaves at once: at P, pointing along D, facing N
    ball(centre, radii, seed, colour)               a lump, a berry, a clump's dark core
    board, log, split, trunk, burnt, round_         wood with worn edges, grain along it and pale ends; bark('pine' | 'oak' | 'birch')
    lathe([(radius, height)], sides, colour)        turned things: pot, barrel, post, helmet
    sheet(points [m, n, 3], colours, thickness)     cloth, a sail, a hide
    cobble, cord, straws, disc, loft                a laid stone, a rope, thatch, sawn end wood, rings skinned
    fur(skin, weights, R, n, ...)                   locks laid the way a coat grows, each going whole with its root
    ao(skin)                                        last of all: the soft dark where things meet and stand. Always do this one."""
from kit import *
from kit import _G
def rnd(R, n): v = R.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1, keepdims=True)
def tube(P, r, sides=8, seg=None, col=None, bump=None, cap=False, sway=0.0):
    """a bent round thing: points, a radius at each; col(t, a, p) and bump(t, a) by the way along and round"""
    P = np.array(P, float); seg = seg or len(P) - 1; T = np.linspace(0, 1, seg + 1); Q = np.array([spline(P, u) for u in T]); R = np.interp(T, np.linspace(0, 1, len(r)), r); D = np.gradient(Q, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; u = np.cross(D[0], V(.13, .98, .17)); u /= np.linalg.norm(u); p, tt, aa = [], [], []
    for i in range(seg + 1):
        u = u - D[i] * (u @ D[i]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(D[i], u); a = np.arange(sides) / sides * 2 * math.pi; rr = R[i] * (1 + (bump(T[i], a) if bump else 0)); p.append(Q[i] + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * np.broadcast_to(rr, a.shape)[:, None]); tt.append(np.full(sides, T[i])); aa.append(a)
    p = np.concatenate(p); i, k = np.meshgrid(np.arange(seg), np.arange(sides), indexing='ij'); a, b = (i * sides + k).ravel(), (i * sides + (k + 1) % sides).ravel(); f = np.concatenate([np.stack([a, b, b + sides], 1), np.stack([a, b + sides, a + sides], 1)])
    if cap: n = len(p); p = np.concatenate([p, Q[:1], Q[-1:]]); k = np.arange(sides); k2 = (k + 1) % sides; f = np.concatenate([f, np.stack([k2, k, k * 0 + n], 1), np.stack([k + seg * sides, k2 + seg * sides, k * 0 + n + 1], 1)]); tt.append(np.array([0, 1.])); aa.append(np.zeros(2))
    s = Skin(p, f); s.normals(); s.c = np.broadcast_to(col(np.concatenate(tt), np.concatenate(aa), p) if callable(col) else np.array(col if col is not None else (.5, .5, .5)), p.shape).astype(float).copy(); s.w = np.full(len(p), float(sway)); return s
def tail(q, cut=None, tip=.0015, k=.74, n=25, P=None, top=None):
    """the radii of a limb P that ends in nothing: k of its thickness while the grown bark covers it, flush with the bark where that leaves off (at the thickness `cut`, or above the height `top`), and from there down to the tip"""
    T = np.linspace(0, 1, n); r = np.interp(T, np.linspace(0, 1, len(q)), q); z = np.array([spline(np.array(P, float), u)[2] for u in T]) if top else r * 0; kk = k + (1.05 - k) * ss(top - .55, top - .12, z) if top else k + r * 0
    u0 = T[np.argmax(r < cut)] if cut and (r < cut).any() and not (top and z[np.argmax(r < cut)] > top) else .80; r0 = np.interp(u0, T, r) * (1.0 if cut else np.interp(u0, T, kk))
    return np.where(T < u0 - .06, r * kk, np.where(T < u0, np.maximum(r0, r * kk), tip + (r0 - tip) * np.clip((1 - T) / max(1e-6, 1 - u0), 0, 1) ** .8))
def twigged(R, P, D, l, r, col, sway=.2, n=2, sides=4, tips=None):
    """a branch's last joint: a bent stem that tapers to nothing and n thin twigs off it, to one side and the other. tips, if given, gets (where, which way) of every end, for a leaf"""
    D = np.array(D, float); D /= np.linalg.norm(D); s = np.cross(D, rnd(R, 1)[0]); s /= np.linalg.norm(s) + 1e-9; o = np.cross(D, s); z = V(0, 0, 1); q = [r, r * .60, r * .34, .0010]
    Q = np.array([P, P + D * l * .34 + s * l * .05, P + D * l * .68 - s * l * .03 + z * l * .03, P + D * l + s * l * .07 + z * l * .07]); L = [tube(Q, q, sides, 5, col=col, sway=sway)]; E = [(Q[-1], Q[-1] - Q[-2])]
    for j in range(n):
        u = .34 + .34 * j / max(1, n - 1) + R.uniform(-.05, .05); b = spline(Q, u); a = 2.6 * j + R.uniform(-.5, .5); d = D * .80 + (s * math.cos(a) + o * math.sin(a)) * .68 + z * .10; m = l * (.52 - .12 * j) * R.uniform(.85, 1.2); r1 = np.interp(u, np.linspace(0, 1, 4), q) * .66; K = np.array([b, b + d * m * .52, b + d * m * .86 + D * m * .20]); L.append(tube(K, [r1, r1 * .55, .0008], 3, 3, col=col, sway=sway)); E.append((K[-1], K[-1] - K[-2]))
    if tips is not None: tips += E
    return L
def cards(P, D, N, wid, ln, col, sway=1.0, fold=.25, tip=None):
    """many leaves at once: at P, pointing along D, facing N, each a folded lozenge of two faces; col one colour a leaf"""
    P, D, N = (np.asarray(q, float) for q in (P, D, N)); n = len(P); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9); S = np.cross(D, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(S, D); wid, ln = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (wid, ln)); mid = P + D * ln * .45
    p = np.stack([P, mid + S * wid / 2 + U * wid * fold, P + D * ln, mid - S * wid / 2 + U * wid * fold], 1).reshape(-1, 3); b = np.arange(n)[:, None] * 4; f = np.concatenate([b + [0, 1, 2], b + [0, 2, 3]]); s = Skin(p, f); s.n = np.repeat(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), 4, 0); c = np.repeat(np.asarray(col, float), 4, 0); s.c = c
    if tip is not None: s.c[2::4] = np.clip(s.c[2::4] * tip, 0, 1)
    s.w = np.full(len(p), float(sway)); return s
def combs(P, D, N, wid, ln, col, sway=1.0, m=3, droop=.10, tip=1.25):
    """sprays of needles: a stem with m teeth a side and one at the end, each tooth one thin face"""
    P, D, N = (np.asarray(q, float) for q in (P, D, N)); n = len(P); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9); S = np.cross(D, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(S, D); wid, ln = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (wid, ln)); p, bright = [], []
    for j in range(m):
        u = .02 + .74 * j / m; w = 1 - .55 * abs(j / m - .25) * 1.6
        for sd in (-1, 1): a = P + D * ln * u; p += [a, a + D * ln * (.80 / m), a + D * ln * (.34 + .08 * (sd > 0)) + S * sd * wid * .5 * w - U * wid * droop]; bright += [0, 0, 1]
    p += [P + D * ln * .62 - S * wid * .10, P + D * ln * .62 + S * wid * .10, P + D * ln]; bright += [0, 0, 1]; k = len(p); s = Skin(np.stack(p, 1).reshape(-1, 3), np.arange(n * k).reshape(-1, 3)); s.n = np.repeat(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), k, 0); s.c = np.clip(np.repeat(np.asarray(col, float), k, 0) * np.where(np.tile(bright, n) == 1, tip, .88)[:, None], 0, 1); s.w = np.full(len(s.p), float(sway)); return s
def sprigs(P, D, N, ln, wid, col, droop=.25, sway=1.0):
    """spruce twigs, each a narrow card that bends down along its way; uv: how far along it (never 0) and from side to side. The game's shader cuts the needles out of it (NEEDLE), so that they are
    fine a metre off and close to a whole twig further away; a surface without uv is left as it is"""
    n = len(P); ln, wid = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (ln, wid)); P, D, N = (np.asarray(q, float) for q in (P, D, N)); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9); S = np.cross(D, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; ln, wid = ln[:, None], wid[:, None]; p, uv, b = [], [], []
    for u in (.01, .5, 1):
        for s in (0, 1): p.append(P + D * ln * u - V(0, 0, 1) * droop * ln * u * u + S * (s - .5) * wid); uv.append((u, s)); b.append((.86, 1.0, 1.22)[int(u * 2)])
    f = np.array([(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]); s = Skin(np.stack(p, 1).reshape(-1, 3), (np.arange(n)[:, None, None] * 6 + f[None]).reshape(-1, 3)); s.uv = np.tile(np.array(uv, float), (n, 1)); s.n = np.repeat(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), 6, 0); s.c = np.clip(np.repeat(np.broadcast_to(np.asarray(col, float), (n, 3)), 6, 0) * np.tile(b, n)[:, None], 0, 1); s.w = np.full(len(s.p), float(sway)); return s
def lobed(P, D, N, wid, ln, col, sway=1.0, fold=.18, tip=None):
    """oak sprigs: a leaf with a lobe to each side and one ahead"""
    P, D, N = (np.asarray(q, float) for q in (P, D, N)); n = len(P); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9); S = np.cross(D, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(S, D); wid, ln = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (wid, ln))
    p = np.stack([P + D * ln * u + S * wid * v + U * wid * abs(v) * fold for u, v in ((0, 0), (.30, .42), (.46, .26), (.74, .40), (1.02, 0), (.74, -.40), (.46, -.26), (.30, -.42))], 1).reshape(-1, 3); b = np.arange(n)[:, None] * 8; s = Skin(p, np.concatenate([b + [0, i, i + 1] for i in range(1, 7)])); s.n = np.repeat(N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), 8, 0); s.c = np.repeat(np.asarray(col, float), 8, 0)
    if tip is not None: s.c[4::8] = np.clip(s.c[4::8] * tip, 0, 1)
    s.w = np.full(len(p), float(sway)); return s
def ball(c, r, seed, col, sides=10, rows=6, rough=.18, w=.6):
    c, r = np.array(c, float), np.broadcast_to(np.array(r, float), 3); p = [V(0, 0, 1)]
    for i in range(1, rows): t = i / rows * math.pi; p += [V(math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)) for a in np.arange(sides) / sides * 2 * math.pi + i * .3]
    p.append(V(0, 0, -1)); p = np.array(p); f = [(0, 1 + k, 1 + (k + 1) % sides) for k in range(sides)]; L = len(p) - 1
    for i in range(rows - 2):
        for k in range(sides): a, b = 1 + i * sides + k, 1 + i * sides + (k + 1) % sides; f += [(a, a + sides, b + sides), (a, b + sides, b)]
    f += [(L, 1 + (rows - 2) * sides + (k + 1) % sides, 1 + (rows - 2) * sides + k) for k in range(sides)]; q = p * (1 + (noise(p[:, 0] * 2 + seed, p[:, 1] * 2, p[:, 2] * 2) - .5) * 2 * rough)[:, None]; s = Skin(q * r + c, f); s.normals(); s.paint(np.array(col)); s.w[:] = w; return s

# ---------------------------------------------------------------- what people make
PL = ['#9a7b59', '#8b6d4e', '#a68763', '#7f6349']; GREY = ['#9c9183', '#8b8072', '#aca192', '#7d7265']; DARK = ['#6b523c', '#5d4733', '#775d45']; END, BARK, IRON, STRAW = '#c9a77c', '#64503f', '#4b4d50', ['#d3b566', '#c2a253', '#dfc67d', '#b08f45']; CH = ['#26211f', '#2b2623', '#221d1b']
def trim(s, keep):
    k = keep(s.p); f = s.f[k[s.f].all(1)]; u, i = np.unique(f, return_inverse=True); r = Skin(s.p[u], i.reshape(-1, 3)); r.c = s.c[u]; r.a = s.a[u]; r.w = s.w[u]; r.k = s.k[u]; return r
def whole(s, least=.04):
    """without the crumbs a torn edge leaves"""
    n = len(s.p); lab = np.arange(n)
    while True:
        m = np.minimum(np.minimum(lab[s.f[:, 0]], lab[s.f[:, 1]]), lab[s.f[:, 2]]); new = lab.copy()
        for i in range(3): np.minimum.at(new, s.f[:, i], m)
        new = new[new]
        if (new == lab).all(): break
        lab = new
    c = np.bincount(lab, minlength=n); return trim(s, lambda p: c[lab] > least * n)
def unit(v): v = np.array(v, float); return v / (np.linalg.norm(v) + 1e-12)
def col(c, R=None): c = c if not isinstance(c, (list, tuple)) else c[R.randint(len(c)) if R is not None else 0]; return hx(c) if isinstance(c, str) else np.array(c, float)
def frame(a, b, up): D = unit(np.array(b, float) - a); S = np.cross(D, np.array(up, float)); S = unit(S) if np.linalg.norm(S) > 1e-6 else unit(np.cross(D, V(.1, 1, .2))); return D, S, np.cross(S, D)
def cap(ring, c, D, cc, dark=.72, rings=((.62, .80), (.3, 1.0)), seed=0):
    """end wood: the ring closed in steps, light and dark by turns, a crack or two"""
    n = len(ring); cen = ring.mean(0); p = [ring]; cl = [np.full(n, dark)]; R = np.random.RandomState(seed); w = R.randint(n)
    for u, k in rings: p.append(cen + (ring - cen) * u); q = np.full(n, k); q[w] *= .55; cl.append(q)
    p.append(cen[None]); cl.append(np.array([.62])); P = np.concatenate(p); f = []
    for i in range(len(rings)):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; f += [(a, b, b + n), (a, b + n, a + n)]
    m = len(rings) * n; f += [(m + k, m + (k + 1) % n, m + n) for k in range(n)]; f = np.array(f); v = np.cross(P[f[0, 1]] - P[f[0, 0]], P[f[0, 2]] - P[f[0, 0]]) @ D
    if v < 0: f = f[:, ::-1]
    s = Skin(P, f); s.c = np.clip(cc[None] * np.concatenate(cl)[:, None], 0, 1); s.n = np.broadcast_to(D, P.shape).copy(); return s
def loft(rings, colr, D0, D1, cc, seed=0, caps=True, rng_=((.62, .85), (.3, 1.0))):
    """rings of points [m, n, 3] skinned, capped at both ends"""
    m, n = rings.shape[:2]; i, k = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); a, b = (i * n + k).ravel(), (i * n + (k + 1) % n).ravel(); f = np.concatenate([np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1)]); s = Skin.of(rings.reshape(-1, 3), f.tolist()); s.c = np.clip(colr.reshape(-1, 3), 0, 1); s.normals(); return join([s] + ([cap(rings[0], None, -np.array(D0), cc, rings=rng_, seed=seed), cap(rings[-1], None, np.array(D1), cc, rings=rng_, seed=seed + 1)] if caps else []))
_n = [0]
def seed_(s): _n[0] += 1; return _n[0] * 7 + 3 if s is None else s
def board(a, b, w, t, up=(0, 0, 1), c=PL, seed=None, seg=4, rag=.0, bow=0.0, end=END, wear=1.0, dirt=0.0, taper=1.0, crack=1.0):
    seed = seed_(seed); R = np.random.RandomState(seed); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); D, S, U = frame(a, b, up); e = min(.18 * t, .010) + .0015; hw, ht = w / 2, t / 2; ins = np.sort(R.uniform(-.75, .75, 3)); xs = np.array([-hw, -hw + e, *(ins * (hw - e)), hw - e, hw, hw, hw - e, *(ins[::-1] * (hw - e)), -hw + e, -hw]); ys = np.array([ht - e] + [ht] * 5 + [ht - e, -ht + e] + [-ht] * 5 + [-ht + e]); n = len(xs); ed = np.array([1, .8, 0, 0, 0, .8, 1, 1, .8, 0, 0, 0, .8, 1]); g = 2 + R.randint(3)
    T = np.concatenate([[0, min(.012, .2 * L)], np.linspace(0, L, seg + 1)[1:-1], [L - min(.012, .2 * L), L]]) / L; m = len(T); P = np.zeros((m, n, 3)); C = np.zeros((m, n, 3)); base = col(c, R) * R.uniform(.90, 1.10); jag = R.uniform(-1, 1, (2, n)); st = .5 + .35 * (noise(np.arange(n) * 2.7 + seed, seed * .37) - .5)
    for i, u in enumerate(T):
        x = xs * lerp(1, taper, u) * (.955 if i in (0, m - 1) else 1) + (noise(u * L * 2.2 + seed, 5.5) - .5) * .06 * w; y = ys * (.86 if i in (0, m - 1) else 1) + (noise(u * L * 1.7 + seed, 9.1) - .5) * .12 * t; cr = crack * ss(.42, .62, noise(u * L * 2 + seed * 1.3, 2.2)); y[g] -= t * .20 * cr; off = np.zeros(n)
        if rag and i < 2: off = -jag[0] * rag * (1 if i == 0 else .9)
        if rag and i > m - 3: off = jag[1] * rag * (1 if i == m - 1 else .9)
        P[i] = a + D * (u * L) + D * off[:, None] + S * x[:, None] + U * (y + bow * 4 * u * (1 - u))[:, None]; k = .93 + .14 * noise(np.arange(n) * 1.9 + seed, u * L * 1.4 + seed) + .10 * (noise(u * L * .9 + seed, 3.3) - .5); k = k * (1 + .16 * wear * ed) * (.5 + .5 * st + .25); k[g] *= 1 - .45 * cr; C[i] = base * k[:, None]
    if dirt: C *= (1 - .42 * ss(dirt, 0, P[..., 2]))[..., None]
    s = loft(P, C, D, D, col(end) * .92, seed, rng_=((.5, 1.0),)); s.tag = 'board'; return s
def log(a, b, r, r2=None, c=BARK, seed=None, sides=11, seg=None, bark=.05, end=END, knots=0, moss=0.0, up=(0, 0, 1), bend=0.0, char=False, squeeze=1.0, peel=0.0):
    seed = seed_(seed); R = np.random.RandomState(seed); a, b = np.array(a, float), np.array(b, float); r2 = r if r2 is None else r2; L = np.linalg.norm(b - a); D, S, U = frame(a, b, up); seg = seg or max(3, int(L / (.10 if char else .28))); T = np.concatenate([[0, min(.01, .1 * L) / L], np.linspace(0, 1, seg + 1)[1:-1], [1 - min(.01, .1 * L) / L, 1]]); m = len(T); A = np.arange(sides) / sides * 2 * math.pi; base = col(c, R) * R.uniform(.92, 1.08); P, C = np.zeros((m, sides, 3)), np.zeros((m, sides, 3)); kn = [(R.uniform(.1, .9), R.uniform(0, 6.28)) for _ in range(knots)]
    for i, u in enumerate(T):
        q = noise(np.cos(A) * 2.2 + seed, np.sin(A) * 2.2, u * L * .9) - .5; h = noise(np.cos(A) * 5 + seed, np.sin(A) * 5, u * L * 2.4); rr = lerp(r, r2, u) * (1 + bark * 2 * (h - .5) + .10 * q) * (.94 if i in (0, m - 1) else 1); k = .74 + .5 * h
        if char: ci, ck = i // 2, (np.arange(sides) + (i // 2) % 2) // 2; ce = _G[(ci * 37 + ck * 11 + seed) % 256]; gr = np.where((np.arange(sides) + (i // 2) % 2) % 2, 1.0, .0) * (i % 2); rr = rr * (1 - .10 * ce) * (1 + .05 * gr) * (1 - .10 * noise(u * L * 3 + seed, A * 1.2)); k = (.86 + .26 * ce) * (.78 + .44 * h) * np.where(noise(np.cos(A) * 3 + seed, np.sin(A) * 3, u * L * 9) > .60, .45, 1.0)
        cc = (lerp(base, hx('#2b2623'), .6) if char else base) * k[:, None]
        if char: cc = lerp(cc, hx('#6f6b66'), (ss(.58, .74, noise(np.cos(A) * 1.4 + seed, np.sin(A) * 1.4, u * L * 1.1)) * ss(.35, .7, h) * .45)[:, None]); cc = lerp(cc, hx('#4a3628') * (.8 + .4 * h)[:, None], (ss(.70, .80, noise(np.cos(A) * 1.1 + seed + 7, np.sin(A) * 1.1, u * L * .7)) * .8)[:, None])
        if peel: cc = lerp(cc, col(PL, R) * 1.05, (ss(.52, .60, noise(np.cos(A) * 1.3 + seed + 4, np.sin(A) * 1.3, u * L * .8)) * peel)[:, None])
        for (ku, ka) in kn: d = np.sqrt(((u - ku) * L) ** 2 + (r * np.angle(np.exp(1j * (A - ka)))) ** 2) / (r * .45); rr = rr * (1 + .14 * np.exp(-d * d)); cc = lerp(cc, base * .5, np.exp(-d * d * 1.5)[:, None] * .8)
        W = S * np.cos(A)[:, None] + U * np.sin(A)[:, None] * squeeze
        if moss: cc = lerp(cc, hx('#6d7f33') * (.8 + .5 * h)[:, None], np.clip(ss(.35, .8, W[:, 2] + .6 * (noise(np.cos(A) * 2 + seed + 5, np.sin(A) * 2, u * L * 1.4) - .5)) * moss, 0, 1)[:, None])
        P[i] = a + D * (u * L) + U * bend * 4 * u * (1 - u) + W * rr[:, None]; C[i] = cc
    return loft(P, C, D, D, col('#4a3a2e' if char else end), seed, rng_=((.88, 1.05), (.6, .84), (.3, 1.0)))
def split(a, b, r, ang, spread=1.35, seed=None):
    """a stick of firewood riven from a round: bark on its back, two pale split faces"""
    seed = seed_(seed); R = np.random.RandomState(seed); a, b = np.array(a, float), np.array(b, float); D, S, U = frame(a, b, (0, 0, 1)); t = np.linspace(-spread / 2, spread / 2, 4) + ang; o = -V(math.cos(ang), math.sin(ang), 0) * r * .55; q = [(math.cos(x) * r, math.sin(x) * r) for x in t] + [(math.cos(t[-1]) * r * .5, math.sin(t[-1]) * r * .5), (0.0, 0.0), (math.cos(t[0]) * r * .5, math.sin(t[0]) * r * .5)]; q = np.array(q) + o[:2]; w = np.array([1, 1, 1, 1, 0, 0, 0]); P, C = np.zeros((4, 7, 3)), np.zeros((4, 7, 3)); bk, fc = hx('#6d5846') * R.uniform(.85, 1.15), hx('#c39f73') * R.uniform(.85, 1.08)
    for i, u in enumerate((0, .04, .96, 1)): k = .95 if i in (0, 3) else 1; P[i] = a + (b - a) * u + (S * q[:, :1] + U * q[:, 1:]) * k + D * 0; C[i] = np.where(w[:, None], bk, fc) * (.85 + .3 * R.rand(7))[:, None]
    s = loft(P, C, D, D, hx('#d2b083') * R.uniform(.85, 1.05), seed, rng_=((.6, 1.0),)); return s
def cord(P, r, c='#a98a5c', turns=None, sides=5):
    P = [V(*p) for p in P]; L = sum(np.linalg.norm(P[i + 1] - P[i]) for i in range(len(P) - 1)); seg = max(len(P) * 3, int(L / (r * 3.2))); cc = hx(c) if isinstance(c, str) else c; return tube(P, [r], sides, min(seg, 90), lambda t, a, p: cc * (.70 + .42 * (np.sin(a + t * L / r * .9) > 0))[:, None], cap=True)
def lathe(prof, sides=20, colf=None, c=(0, 0, 0), bump=None, sq=(1, 1)):
    """turned about z: (radius, height) pairs from the bottom up, both skins if the line comes back down inside"""
    prof = np.array(prof, float); A = np.arange(sides) / sides * 2 * math.pi; m = len(prof); P = np.zeros((m, sides, 3))
    for i, (r, z) in enumerate(prof): rr = max(r, 1e-4) * (1 + (bump(A, z) if bump else 0)); P[i] = np.stack([np.cos(A) * rr * sq[0], np.sin(A) * rr * sq[1], np.broadcast_to(z, A.shape)], 1)
    i, k = np.meshgrid(np.arange(m - 1), np.arange(sides), indexing='ij'); a, b = (i * sides + k).ravel(), (i * sides + (k + 1) % sides).ravel(); s = Skin(P.reshape(-1, 3), np.concatenate([np.stack([a, b, b + sides], 1), np.stack([a, b + sides, a + sides], 1)])); s.normals(); AA = np.tile(A, m); q = colf(AA, s.p[:, 2], np.repeat(np.arange(m), sides)) if callable(colf) else col(colf); s.c = np.clip(np.broadcast_to(q, s.p.shape), 0, 1).copy(); s.p = s.p + np.array(c, float); return s
def sheet(P, C, th=.008):
    """cloth: a net of points [m, n, 3] given two sides and a hem"""
    m, n = P.shape[:2]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(du, dv); bad = np.linalg.norm(N, axis=2) < 1e-7; N[bad] = N[~bad].mean(0); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; i, k = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); f = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); s1 = Skin((P + N * th / 2).reshape(-1, 3), f); s2 = Skin((P - N * th / 2).reshape(-1, 3), f[:, ::-1]); C = np.clip(C.reshape(-1, 3), 0, 1)
    for s, sg in ((s1, 1), (s2, -1)): s.c = C * (1 if sg > 0 else .82); s.n = N.reshape(-1, 3) * sg
    e = [(x * n, (x + 1) * n) for x in range(m - 1)] + [(x * n + n - 1, (x + 1) * n + n - 1) for x in range(m - 1)] + [(x, x + 1) for x in range(n - 1)] + [((m - 1) * n + x, (m - 1) * n + x + 1) for x in range(n - 1)]; q = m * n; h = Skin(np.concatenate([s1.p, s2.p]), [t for a, b in e for t in ((a, b, b + q), (a, b + q, a + q), (b, a, b + q), (a, a + q, b + q))]); h.c = np.concatenate([C, C]) * .8; h.n = np.concatenate([s1.n, s2.n]); return join([s1, s2, h])
def cobble(c, r, seed=None, cc='#928b84', sides=9, rows=6, sq=3.2, flat=.0, moss=.0):
    """a stone laid by hand: squarish, worn"""
    seed = seed_(seed); R = np.random.RandomState(seed); s = ball((0, 0, 0), 1, seed, (1, 1, 1), sides, rows, 0); q = s.p; k = (np.abs(q) ** sq).sum(1) ** (-1 / sq); p = q * k[:, None]; p = p * (1 + .30 * (noise(p[:, 0] * 1.3 + seed, p[:, 1] * 1.3, p[:, 2] * 1.3) - .5))[:, None]; b = noise(p[:, 0] * 2 + seed + 3, p[:, 1] * 2, p[:, 2] * 2); s.c = np.clip(col(cc, R) * R.uniform(.80, 1.14) * (.82 + .36 * b)[:, None] * (1 + .10 * np.clip(p[:, 2:3], -1, 1)), 0, 1)
    if moss: s.c = lerp(s.c, hx('#6b7c33') * (.8 + .5 * b)[:, None], np.clip(ss(.3, .9, p[:, 2] + 1.2 * (b - .5)) * moss, 0, 1)[:, None])
    s.p = p * np.broadcast_to(np.array(r, float), 3) @ rot(R.uniform(-.1, .1), R.uniform(-.1, .1), R.uniform(-.25, .25)).T + np.array(c, float); s.normals(); s.w[:] = 0; return s
def straws(P, D, N, L, w=.012, seed=0, cols=STRAW, k=(.75, 1.12)):
    R = np.random.RandomState(seed); n = len(P); c = np.array([hx(x) for x in cols])[R.randint(len(cols), size=n)] * R.uniform(*k, n)[:, None]; s = cards(P, D, N, w * R.uniform(.7, 1.4, n), np.asarray(L) * R.uniform(.7, 1.25, n), c, 0, .15); s.w[:] = 0; b = Skin(s.p.copy(), s.f[:, ::-1].copy()); b.c, b.w, b.n = s.c * .8, s.w, s.n; return join([s, b])
def ao(s, vox=None, k=.62, ground=0.0, tint=(.30, .22, .26)):
    """the soft dark where things meet and where they stand"""
    lo, hi = s.p.min(0), s.p.max(0); vox = vox or float((hi - lo).max()) / 64; lo = lo - vox * 6; n = np.ceil((hi - lo) / vox).astype(int) + 7; G = np.zeros(n, F); a, b, c = (s.p[s.f[:, i]] for i in range(3)); A = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; R = np.random.RandomState(1); m = np.minimum(np.ceil(A / vox ** 2 * 2.5).astype(int), 400); i = np.repeat(np.arange(len(A)), m); u, v = R.rand(len(i)), R.rand(len(i)); q = u + v > 1; u, v = np.where(q, 1 - u, u), np.where(q, 1 - v, v); P = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; I = ((P - lo) / vox).astype(int); G[I[:, 0], I[:, 1], I[:, 2]] = 1
    if ground is not None: g = int((ground - lo[2]) / vox); G[:, :, :max(0, g)] = 1
    def blur(X, t):
        for _ in range(t):
            for ax in range(3): X = (np.roll(X, 1, ax) + X + np.roll(X, -1, ax)) / 3
        return X
    if s.n is None: s.normals()
    def at(X, p): J = np.clip((p - lo) / vox - .5, 0, np.array(n) - 1.01); j = J.astype(int); f = J - j; o = 0; return sum(X[j[:, 0] + x, j[:, 1] + y, j[:, 2] + z] * (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2]) for x in (0, 1) for y in (0, 1) for z in (0, 1))
    B1 = blur(G, 1); B2 = blur(B1, 4); o = np.clip((at(B1, s.p + s.n * vox * 2.0) - .06) * 1.0 + (at(B2, s.p + s.n * vox * 3.6) - .10) * 1.5, 0, 1); s.c = np.clip(s.c * (1 - k * o[:, None] * (1 - np.array(tint))), 0, 1); return s
def grain(s, amt=.10, f=40): s.c = np.clip(s.c * (1 + amt * (noise(s.p[:, 0] * f, s.p[:, 1] * f, s.p[:, 2] * f) - .5) * 2)[:, None], 0, 1); return s
def disc(c, D, r, seed=0, cc=END, sides=18):
    """sawn end wood: year rings and two or three cracks from the heart"""
    D = unit(D); S = unit(np.cross(D, V(.1, .3, 1))); U = np.cross(D, S); R = np.random.RandomState(seed); rs = np.linspace(1, .12, 9); A = np.arange(sides) / sides * 6.2832; off = V(R.uniform(-.1, .1), R.uniform(-.1, .1), 0); p, k = [], []; ck = R.choice(sides, 3, False)
    for i, q in enumerate(rs): x, y = np.cos(A) * q * r + off[0] * r * (1 - q), np.sin(A) * q * r + off[1] * r * (1 - q); p.append(np.array(c, float) + np.outer(x, S) + np.outer(y, U)); kk = np.full(sides, .84 if i % 2 else 1.04); kk[ck] = np.where(q > np.array([.2, .45, .6]), .42, kk[ck]); k.append(kk)
    p.append(np.array(c, float)[None] + S * off[0] * r + U * off[1] * r); k.append(np.array([.6])); P = np.concatenate(p); f = [t for i in range(8) for j in range(sides) for t in ((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides), (i * sides + j, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))] + [(8 * sides + j, 8 * sides + (j + 1) % sides, 9 * sides) for j in range(sides)]; s = Skin(P, f); s.normals()
    if (s.n @ D).mean() < 0: s.f = s.f[:, ::-1]
    s.n = np.tile(D, (len(P), 1)); s.c = np.clip(hx(cc) * np.concatenate(k)[:, None], 0, 1); return s

# ---------------------------------------------------------------- wood seen close
def cells(u, v, seed=0):
    """broken into cells: how near the crack between two (nought in it), and a number for each cell"""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); iu, iv = np.floor(u), np.floor(v); d1 = np.full(u.shape, 9.0); d2 = d1.copy(); w = d1 * 0
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            cu, cv = iu + a, iv + b; h = np.sin(cu * 127.1 + cv * 311.7 + seed * 7.7) * 43758.5453; h1 = h - np.floor(h); h = np.sin(cu * 269.5 + cv * 183.3 + seed * 3.1) * 28001.837; h2 = h - np.floor(h); d = np.hypot(cu + .5 + (h1 - .5) * .8 - u, cv + .5 + (h2 - .5) * .7 - v)
            n = d < d1; d2 = np.where(n, d1, np.minimum(d2, d)); d1 = np.where(n, d, d1); w = np.where(n, h1, w)
    return d2 - d1, w
def round_(a, b, rad, colf, na=30, nl=24, up=(0, 0, 1), T=None, jag=None, ends=('#caa06c', '#caa06c'), seed=0, cx=None, cut=None):
    """a round of wood from a to b: rad(A, u) its radius and colf(A, u) its colour all over; jag: how far each end is torn out along it"""
    a, b = V(*a), V(*b); D, S, U = frame(a, b, up); L = np.linalg.norm(b - a); T = np.linspace(0, 1, nl + 1) if T is None else np.asarray(T); A = np.arange(na) / na * 2 * math.pi; AA, UU = np.meshgrid(A, T); R = np.broadcast_to(rad(AA, UU), AA.shape); X = UU * L
    if jag is not None: X = X - jag[0](A)[None] * np.clip(1 - UU * 6, 0, 1) + jag[1](A)[None] * np.clip(1 - (1 - UU) * 6, 0, 1)
    P = a + D * X[..., None] + S * (np.cos(AA) * R)[..., None] + U * (np.sin(AA) * R)[..., None]
    if cx is not None: P = P + cx(UU)
    if cut is not None: P = cut(P, UU)
    C = np.clip(colf(AA, UU), 0, 1); m = len(T); i, k = np.meshgrid(np.arange(m - 1), np.arange(na), indexing='ij'); p, q = (i * na + k).ravel(), (i * na + (k + 1) % na).ravel(); s = Skin.of(P.reshape(-1, 3), np.concatenate([np.stack([p, q, q + na], 1), np.stack([p, q + na, p + na], 1)]).tolist()); s.c = C.reshape(-1, 3); s.normals(); out = [s]
    for e, (ring, d) in enumerate(((P[0], -D), (P[-1], D))):
        if ends[e]: out.append(face(ring, d, ends[e], seed + e, deep=.06 if jag is not None else 0))
    return join(out)
def face(ring, D, c, seed=0, deep=0.0, k=9):
    """an end: the rings of its years, wider toward the heart, two cracks out of it, the bark a dark line round it"""
    n = len(ring); cen = ring.mean(0) + (ring[seed % n] - ring.mean(0)) * .12 - np.array(D) * deep; R = np.random.RandomState(seed + 5); A = np.arange(n); ck = R.choice(n, 3, False); p, cc = [], []; q0 = 1.0
    for i, u in enumerate(np.concatenate([[1, .93], np.linspace(.86, .10, k)])):
        p.append(cen + (ring - cen) * u); v = np.full(n, .55 if i == 0 else .80 if i % 2 else 1.06) * (1 + .12 * (noise(np.cos(A / n * 6.283) * 2 + seed, np.sin(A / n * 6.283) * 2, u * 6) - .5)); far = np.array([.2, .45, .62]); v[ck] = np.where(u > far, .46, v[ck]); cc.append(v)
    p.append(cen[None]); cc.append(np.array([.62])); P = np.concatenate(p); m = len(p) - 1; f = [t for i in range(m - 1) for j in range(n) for t in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))] + [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n) for j in range(n)]; f = np.array(f); g = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]).sum(0)
    if g @ np.array(D) < 0: f = f[:, ::-1]
    s = Skin(P, f); s.normals()
    if not deep: s.n = np.tile(np.array(D, float), (len(P), 1))
    s.c = np.clip(hx(c) * np.concatenate(cc)[:, None], 0, 1); return s
# --- bark of each kind: how it swells and how it is coloured, about A and along x (metres), on a round of radius r
def bark(kind, seed=0):
    def pine(A, x, r): e, w = cells(A / 6.2832 * round(6.2832 * r / .055), x / .13 + .4 * noise(np.cos(A) * 3, np.sin(A) * 3, x * 3), seed); k = ss(.02, .26, e); fl = noise(np.cos(A) * 9 + w * 9, np.sin(A) * 9, x * 22); c = lerp(hx('#352a25'), lerp(hx('#7b604f'), hx('#867a6e'), ss(.25, .7, w)[..., None]) * (.78 + .40 * fl)[..., None], k[..., None]); return 1 + .075 * (k - .6) + .02 * (fl - .5), c
    def oak(A, x, r): t = A / 6.2832 * round(6.2832 * r / .058); w = noise(np.cos(A) * 2, np.sin(A) * 2, x * 2.6 + seed); e = np.abs(((t + 1.1 * (noise(np.cos(A) * 4, np.sin(A) * 4, x * 5 + seed) - .5)) % 1) - .5) * 2; k = ss(.14, .52, 1 - e) * (.45 + .55 * ss(.22, .34, noise(np.cos(A) * 5 + 3, np.sin(A) * 5, x * 7))); fl = noise(np.cos(A) * 9, np.sin(A) * 9, x * 26); c = lerp(hx('#2b2420'), lerp(hx('#85745f'), hx('#75715e'), w[..., None]) * (.74 + .46 * fl)[..., None], k[..., None]); return 1 + .10 * (k - .5), c
    def birch(A, x, r): fl = noise(np.cos(A) * 3 + seed, np.sin(A) * 3, x * 14); w = noise(np.cos(A) * 1.6 + 5, np.sin(A) * 1.6, x * 2 + seed); c = lerp(hx('#e4dfd2'), hx('#c3b8a6'), ss(.50, .72, w)[..., None]) * (.88 + .20 * fl)[..., None]; return 1 + .015 * (fl - .5), c
    return {'pine': pine, 'oak': oak, 'birch': birch}[kind]
def marks(a, b, r, n, seed, up=(0, 0, 1), big=3, keep=lambda x, A: True):
    """birch: thin dark lines across it, and black scars where branches were"""
    a, b = V(*a), V(*b); D, S, U = frame(a, b, up); L = np.linalg.norm(b - a); R = np.random.RandomState(seed); out = []; r0 = r(0) if callable(r) else r
    for i in range(n + big):
        x, A = R.uniform(.03, .97) * L, R.uniform(0, 6.283); B = i >= n; w = R.uniform(.045, .085) / r0 if B else R.uniform(.022, .090) / r0; h = R.uniform(.016, .030) if B else R.uniform(.0028, .0062); t = np.linspace(-1, 1, 9 if B else 7); e = np.sqrt(1 - t ** 2) * (1 + .5 * (R.rand(len(t)) - .5)); q = r(x / L) if callable(r) else r
        if not keep(x, A): continue
        P = np.array([[a + D * (x + s * h * k) + (S * math.cos(A + tt * w / 2) + U * math.sin(A + tt * w / 2)) * q * (1.012 if B else 1.010) for tt, k in zip(t, e)] for s in ((-1, -.4, .4, 1) if B else (-1, 1))]); m, k = P.shape[:2]; f = [z for i_ in range(m - 1) for j in range(k - 1) for z in ((i_ * k + j, i_ * k + j + 1, i_ * k + k + j + 1), (i_ * k + j, i_ * k + k + j + 1, i_ * k + k + j))]; s = Skin(P.reshape(-1, 3), f); s.n = np.concatenate([[S * math.cos(A + tt * w / 2) + U * math.sin(A + tt * w / 2) for tt in t] for _ in range(m)]); g = np.cross(s.p[f[4][1]] - s.p[f[4][0]], s.p[f[4][2]] - s.p[f[4][0]])
        if g @ s.n[f[4][0]] < 0: s.f = s.f[:, ::-1]
        s.c = np.tile(hx('#2c2623') * R.uniform(.8, 1.25), (len(s.p), 1)); out.append(s)
    return out
WOOD = {'pine': '#dcb27a', 'birch': '#dcc59c', 'oak': '#c19a6a'}
def trunk(kind, a, b, r, r2, seed, na=42, nl=56):
    if kind == 'oak' and na == 42: na, nl = 76, 32
    f = bark(kind, seed); L = np.linalg.norm(V(*b) - V(*a)); T = np.concatenate([[0, .006], np.linspace(.02, .98, nl), [.994, 1]]); bulge = lambda A, u: 1 + .05 * (noise(np.cos(A) * 1.4 + seed, np.sin(A) * 1.4, u * L * 1.3) - .5); s = [round_(a, b, lambda A, u: lerp(r, r2, u) * bulge(A, u) * f(A, u * L, r)[0] * (1 - .05 * (np.minimum(u, 1 - u) < .003)), lambda A, u: f(A, u * L, r)[1], na, 0, T=T, ends=(WOOD[kind],) * 2, seed=seed)]
    return s + (marks(a, b, lambda u: lerp(r, r2, u) * 1.012, 120, seed + 2, big=5) if kind == 'birch' else [])
def riven(a, b, r, ang, spread, kind, seed, nl=16):
    """a stick riven from a round: bark on its back, two rough split faces with the grain standing up in them"""
    R = np.random.RandomState(seed); a, b = V(*a), V(*b); D, S, U = frame(a, b, (0, 0, 1)); L = np.linalg.norm(b - a); f = bark(kind, seed); nb, ns = 9, 7; t = ang + np.linspace(-spread / 2, spread / 2, nb); arc = np.stack([np.cos(t), np.sin(t)], 1) * r; o = np.array([math.cos(ang), math.sin(ang)]) * r * .06; e = np.linspace(0, 1, ns + 1)[1:, None]; Q = np.concatenate([arc, arc[-1] * (1 - e) + o * e, (o * (1 - e) + arc[0] * e)[:-1]]); n = len(Q); back = np.arange(n) < nb; mid = np.array([math.cos(ang), math.sin(ang)]) * r * .58; T = np.concatenate([[0, .012], np.linspace(.03, .97, nl), [.988, 1]]); P, C = np.zeros((len(T), n, 3)), np.zeros((len(T), n, 3)); g = R.uniform(0, 1, n); tl = R.uniform(-1, 1, n)
    for i, u in enumerate(T):
        x = u * L; w = .060 * r * (noise(np.arange(n) * 1.1 + seed, x * 7) - .5) * ~back + (g - .5) * r * .030 * ~back; dr = Q - mid; dr = dr / np.linalg.norm(dr, axis=1, keepdims=True); q = Q + dr * w[:, None]; rb, cb = f(np.full(n, 0) + np.concatenate([t, np.zeros(n - nb)]), np.full(n, x), r); q = np.where(back[:, None], Q * rb[:, None], q); q = mid + (q - mid) * (.93 if i in (0, len(T) - 1) else 1); k = .78 + .34 * noise(np.arange(n) * 2.3 + seed, x * 2.5) + .16 * (g - .5); fc = hx(WOOD[kind]) * k[:, None]; fc = lerp(fc, hx('#a06f42'), (ss(.70, .85, noise(np.arange(n) * 1.3 + seed + 9, x * 3.5)) * .55)[:, None]); P[i] = a + D * (x + (tl * .010 if i in (0, len(T) - 1) else 0))[..., None] + S * q[:, :1] + U * q[:, 1:]; C[i] = np.where(back[:, None], cb, fc)
    return loft(P, C, D, D, hx(WOOD[kind]) * .94, seed, rng_=((.80, .70), (.6, 1.02), (.4, .78), (.2, 1.0)))
def burnt(a, b, r, seed, tip=.62, na=26, sq=1.0, brown=.0, heel=.0):
    """a burnt timber. tip: what is left of it at its end; brown: how far from a the fire did not reach; heel: a torn end there too"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); nl = max(10, int(L / .034)); R = np.random.RandomState(seed); g = [R.uniform(0, 1, na) for _ in range(2)]; per_ = round(6.2832 * r / .062)
    def sp(j): h = np.array([np.sin(np.arange(na) * 12.9898 + j * 78 + seed) * 43758.5453]).ravel(); h = h - np.floor(h); s = noise(np.cos(np.arange(na) / na * 6.283) * 1.5 + seed, np.sin(np.arange(na) / na * 6.283) * 1.5, j * 3.0); return h, s
    def tear(j, k):
        h, s = sp(j); d = np.where(np.arange(na) % 2 == 0, .35 + .65 * h, -.25 - .2 * h) * k * (.4 + 1.5 * s); return lambda A: d
    def rad(A, u):
        x = u * L; e, w = cells(A / 6.2832 * per_, x / .060, seed); ch = ss(brown * .9 - .05, brown + .10, u + .10 * (noise(np.cos(A) * 2 + seed, np.sin(A) * 2, 3) - .5)) if brown else 1.0; k = ss(.03, .30, e); t = u ** 1.6; thin = 1 - (1 - tip) * t - .22 * ss(.80, 1.0, u) - (.24 * ss(.14, 0, u) if heel else 0); eaten = .24 * (noise(np.cos(A) * 1.5 + seed, np.sin(A) * 1.5, x * 1.9) - .5) * (.25 + u); return r * np.maximum(.2, thin + eaten + .10 * (k - .7) * ch + .04 * (w - .5) * ch)
    def cl(A, u):
        x = u * L; e, w = cells(A / 6.2832 * per_, x / .060, seed); k = ss(.02, .22, e)[..., None]; fl = noise(np.cos(A) * 7 + seed, np.sin(A) * 7, x * 20); c = lerp(hx('#0f0d0e'), lerp(hx('#2b2a2f'), hx('#383338'), w[..., None]) * (.70 + .55 * fl)[..., None], k); gy = ss(.56, .74, noise(np.cos(A) * 1.7 + seed + 3, np.sin(A) * 1.7, x * 2.2) + .10 * u); edge = ss(.34, .10, e) * ss(.0, .07, e); c = lerp(c, hx('#8f8a86'), np.clip(gy * (.30 + .70 * edge) * .85, 0, 1)[..., None]); q = ss(brown + .06, brown - .16, u + .20 * (noise(np.cos(A) * 2.4 + seed, np.sin(A) * 2.4, x * 3) - .5)) if brown else u * 0; wd = hx('#7a5a40') * (.66 + .50 * noise(np.cos(A) * 6 + 2, np.sin(A) * 6, x * 1.6))[..., None]; sc = np.clip(4 * q * (1 - q), 0, 1); c = lerp(lerp(c, wd, q[..., None]), hx('#3b2417'), (sc * .6)[..., None]); raw = ss(.90, 1.0, u); return lerp(c, hx('#4c3425'), (raw * .55)[..., None])
    s = round_(a, b, lambda A, u: rad(A, u) * (1 if sq == 1 else 1 - (1 - sq) * np.abs(np.sin(A))), cl, na, nl, jag=(tear(0, r * (1.0 if heel else .06)), tear(1, min(r, .11) * 1.5)), ends=('#4a352a' if heel else '#6b4c35', '#3a2a22'), seed=seed); return s
# --- stone laid dry

# ---------------------------------------------------------------- a coat of fur
def smooth_w(k, W, n=6, keep=.4):
    """the weights let run into one another over the skin"""
    W = W.copy(); deg = np.zeros(len(k.p)); E = [(i, j) for i in range(3) for j in range(3) if i != j]
    for i, j in E: np.add.at(deg, k.f[:, i], 1)
    for _ in range(n):
        o = np.zeros_like(W)
        for i, j in E: np.add.at(o.T, k.f[:, i], W.T[k.f[:, j]])
        W = keep * W + (1 - keep) * o / np.maximum(deg, 1)
    return W / W.sum(0)
def fur(k, W, R, n, where, flow, ln, wd, col, lift=.25, bend=.25, mids=1, sink=.012, soft=.7, root=.86, stray=.22, thick=.35, tap=0):
    """locks of hair laid on the skin k the way it grows, each going whole with the skin it grows from (so it never swims). where, flow, ln, wd, lift: of the
    places and their outward ways; col(p, n, c): the tip's colour. Returns the skin and its weights."""
    k.normals(); w = np.clip(where(k.p, k.n), 0, None); ar = np.zeros(len(k.p)); a_ = np.linalg.norm(np.cross(k.p[k.f[:, 1]] - k.p[k.f[:, 0]], k.p[k.f[:, 2]] - k.p[k.f[:, 0]]), axis=1); [np.add.at(ar, k.f[:, i], a_) for i in range(3)]; w = w * ar
    # even over the skin: many tried, the crowded thrown out
    j = R.choice(len(k.p), n * 3, True, w / w.sum()); tri = {}; 
    P0 = k.p[j] + (k.p[k.f[R.randint(0, len(k.f), len(j)) * 0, 0]] * 0); order = []; cell = {}; W0 = np.broadcast_to(np.asarray(wd(P0) if callable(wd) else wd, float), (len(j),)); gap = 1.0
    for i in range(len(j)):
        g = W0[i] * gap; c = tuple(np.floor(P0[i] / g).astype(int)); near = False
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for q in cell.get((c[0] + dx, c[1] + dy, c[2] + dz, round(g * 500)), ()):
                        if ((P0[q] - P0[i]) ** 2).sum() < (g * .8) ** 2: near = True
        if near: continue
        cell.setdefault((*c, round(g * 500)), []).append(i); order.append(i)
        if len(order) >= n: break
    j = j[order]; P, N = k.p[j], k.n[j]; m = len(j); D = flow(P, N); D = D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9); D = D - N * (D * N).sum(1)[:, None] * .92; D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; S = np.cross(N, D); cl = (noise(P[:, 0] * 14, P[:, 1] * 14, P[:, 2] * 14) - .5) * 1.4; D = D + S * (cl * stray * 2 + R.uniform(-stray, stray, m) * .5)[:, None]; D /= np.linalg.norm(D, axis=1, keepdims=True); S = np.cross(N, D)
    L = (ln(P) if callable(ln) else np.full(m, ln)) * R.uniform(.72, 1.22, m); B = (wd(P) if callable(wd) else np.full(m, wd)) * R.uniform(.8, 1.15, m) * .5; H = (lift(P) if callable(lift) else np.full(m, lift)) * R.uniform(.7, 1.3, m); st = mids + 1; V_, C_, N_ = [], [], []; c0 = k.c[j]; ct = np.clip(col(P, N, c0), 0, 1) * R.uniform(.88, 1.12, m)[:, None]; bw = R.uniform(-1, 1, m) * bend
    base = P - N * sink - D * (L * .12)[:, None]
    for i in range(st + 1):
        t = i / st; q = base + D * (L * t * (1 - .12 * H * t))[:, None] + N * (L * H * (t * 1.35 - .62 * t * t) + sink * min(1, t * 2.5) * .6)[:, None] + S * (bw * L * t * t * .5)[:, None]; w_ = B * (.50 if i == 0 else 1.12 - .92 * i / st if tap else 1.08 - .62 * (i / st) ** 1.5); c = c0 * (root + (1.02 - root) * min(1, t * 1.6)) * (1 - t * t) + ct * t * t; tn = N * soft + (N - D * H[:, None] * .8) * (1 - soft)
        if i < st: V_ += [q - S * w_[:, None], q + N * (w_ * thick)[:, None], q + S * w_[:, None]]; C_ += [c * .90, c * 1.05, c * .90]; N_ += [tn - S * .38, tn, tn + S * .38]
        else: V_.append(q); C_.append(c); N_.append(tn)
    nv = len(V_); p = np.stack(V_, 1).reshape(-1, 3); F_ = []
    for i in range(st - 1): a, b = i * 3, i * 3 + 3; F_ += [(a, a + 1, b + 1), (a, b + 1, b), (a + 1, a + 2, b + 2), (a + 1, b + 2, b + 1), (a + 2, a, b), (a + 2, b, b + 2)]
    a = (st - 1) * 3; T = st * 3; F_ += [(a, a + 1, T), (a + 1, a + 2, T), (a + 2, a, T)]; f = (np.arange(m)[:, None, None] * nv + np.array(F_)[None]).reshape(-1, 3)
    # which way round: the ridge faces out
    e = p[f[0]]; s = Skin(p, f if np.cross(e[1] - e[0], e[2] - e[0]) @ N[0] > 0 else f[:, ::-1]); s.c = np.clip(np.stack(C_, 1).reshape(-1, 3), 0, 1); nn = np.stack(N_, 1).reshape(-1, 3); s.n = nn / (np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9); return s, np.repeat(W[:, j], nv, 1)
# ---------------------------------------------------------------- for what is held in a hand: the grip at 0, 0, 0, the haft up z, the edge toward +x
def lash(p, d, r, n, w, c='#a98a5c'):
    """n turns of cord about the line d through p, r out from it, over the width w"""
    p, d = np.array(p, float), unit(d); u = unit(np.cross(d, V(.3, .9, .2))); v = np.cross(d, u); return cord([p + d * w * (t / (n * 8)) + (u * math.cos(t / 8 * 6.283) + v * math.sin(t / 8 * 6.283)) * r for t in range(n * 8 + 1)], .0048, c)
def grip(L0, L1, a=-.10, b=.06, r=.0195, bend=.012):
    """a thong wound close about a haft from a to b; L0, L1, bend: the haft's own, which it follows"""
    n = int((b - a) / .0085); q = lambda z: 4 * bend * (z - L0) * (L1 - z) / (L1 - L0) ** 2; P = [V(q(z) + math.cos(t / 9 * 6.283) * r * (1 + .03 * math.sin(t * .9)), math.sin(t / 9 * 6.283) * r, z) for t in range(n * 9 + 1) for z in [a + (b - a) * t / (n * 9)]]; return join([tube([V(q(z), 0, z) for z in np.linspace(a, b, 6)], [r * .98], 10, 5, lambda t, A, p: hx('#3f2a1d')), tube(P, [.0053], 5, n * 9, lambda t, A, p: hx('#7a553a') * (.72 + .42 * np.clip(np.sin(A), 0, 1) + .22 * noise(t * 60, A))[:, None]), cord([P[-1], P[-1] + V(.004, -.012, -.016), P[-1] + V(.003, -.020, -.042)], .0036, '#8a6242')])
