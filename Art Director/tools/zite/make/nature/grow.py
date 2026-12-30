"""What grows and lies: the builders all nine zones share (nature/<zone>.py). On top of zw.py.
    run('sunblossom', MAKE)                 MAKE: {name: a function that gives a Skin, or (Skin, {finish's words})}. Arguments of the script: names or their beginnings (none: all), and `trial` (into work/nature/<zone>, not into out)
    Wood(seed)                              trunk, roots and boughs melted into one skin: .limb(points, radii, k) as often as wanted, then .skin(triangles, colour)
    cloud(puffs, cols, n, size)             a crown of clear clouds: each lobe light above, violet-blue in its depth, its own shade of the colour
    tree(...)                               both together: a path for the trunk, boughs that end in clouds
    kites, ribbon, blades, head, patch      flowers and grass of few, large faces
    crag, stones, cap, frond, onto          hewn cliffs, groups of stones, small mushrooms, ferns; onto(skin) finds the place on a skin where a thing is to sit"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *
AD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..')).replace('\\', '/')
def run(zone, MAKE, a=None):
    import time, traceback
    a = args() if a is None else a; trial = 'trial' in a; want = [q for q in a if q != 'trial']; to = AD + ('/work/nature/' if trial else '/out/game/models/nature/') + zone; os.makedirs(to, exist_ok=True); bad = 0
    for name, fn in MAKE.items():
        if want and not any(name.startswith(q) for q in want): continue
        t = time.time()
        try: q = fn(); s, kw = q if isinstance(q, tuple) else (q, {}); kw = {**getattr(s, 'hand', {}), **kw}; still('%s/%s.glb' % (to, name), finish(s, **kw)); sys.stdout.flush()
        except Exception: traceback.print_exc(); print('BROKEN', name); bad += 1
    print('MADE', zone, 'broken: %d' % bad, flush=True); return bad
def pol(yaw, up=0, l=1.0): a, b = math.radians(yaw), math.radians(up); return V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)) * l
def along(P, u): return spline(np.asarray(P, float), u) if len(P) > 2 else lerp(np.asarray(P[0], float), np.asarray(P[1], float), u)
def scatter(n, r, seed=0, gap=None, inner=0.0):
    """n places in a disc, none too near another"""
    g = rng(seed); o = []; gap = gap if gap is not None else r * 1.5 / math.sqrt(max(1, n))
    for i in range(n):
        best = None
        for _ in range(24):
            a = g.uniform(0, TAU); d = math.sqrt(g.uniform((inner / r) ** 2 if r else 0, 1)) * r; p = V(math.cos(a) * d, math.sin(a) * d, 0); q = min([np.linalg.norm(p - z) for z in o] + [9e9])
            if best is None or q > best[0]: best = (q, p)
            if q > gap: break
        o.append(best[1])
    return o
# ================================================================ wood
class Wood:
    """trunk, roots, boughs as one skin; the bark's strokes run along each limb"""
    def __init__(s, seed=0): s.L, s.seed = [], seed
    def limb(s, P, R, k=.12, n=None, cut=False, flat=None, up=(0, 0, 1)):
        """a limb along P (smoothed), R its radius at each point; the first limb is the trunk"""
        P = np.asarray(P, float); R = np.asarray(R, float); n = n or max(4, len(P) * 3); T = np.linspace(0, 1, n + 1); Q = np.array([along(P, u) for u in T]); r = np.interp(T, np.linspace(0, 1, len(R)), R); s.L.append((Q, r, k, cut, flat, up)); return Q
    def roots(s, n, r, reach, seed=0, h=1.0, yaw0=0, down=.5, at_=(0, 0, 0), skip=(), thick=.46):
        """n roots that grip: out of the trunk's foot, over the ground in a bow, and in"""
        g = rng(seed + 5); o = np.asarray(at_, float)
        for i in range(n):
            if i in skip: continue
            a = yaw0 + i / n * 360 + g.uniform(-14, 14); l = reach * g.uniform(.75, 1.25); b = a + g.uniform(-28, 28); s.limb([o + pol(a, 0, r * .25) + V(0, 0, r * h * 1.5), o + pol(a, 0, r * .95) + V(0, 0, r * h * .55), o + pol(a, 0, r * .8 + l * .45) + V(0, 0, r * .14), o + pol(b, 0, r * .7 + l * .85) - V(0, 0, r * .10), o + pol(b, 0, r * .7 + l) - V(0, 0, down)], [r * thick * .8, r * thick, r * thick * .72, r * thick * .48, r * thick * .3], r * .35, 9)
    def skin(s, tris, col, light=None, dark=None, vox=None, lobes=5, twist=.5, gnarl=.10, sway=.15, moss=None, mossy=.5, k=.75, fine=1.0, smooth=0):
        A = np.concatenate([q[0] for q in s.L]); r = np.concatenate([q[1] for q in s.L]); lo, hi = (A - r[:, None]).min(0) - .2, (A + r[:, None]).max(0) + .2; vox = vox or max(np.max(hi - lo) / 150, .012); f = Field(lo - vox * 3, hi + vox * 3, vox); T = s.L[0]
        for Q, R_, k_, cut, flat, up in s.L:
            for i in range(len(Q) - 1): f.limb(Q[i], Q[i + 1], R_[i], R_[i + 1], k_ if i == 0 else max(k_ * .35, vox * .5), flat, up, cut)
        r0 = T[1][0]
        if gnarl:
            zz = T[0][:, 2]; o = np.argsort(zz); X, Y, Z = f.grid()[1:]; ax, ay, ar = (np.interp(Z, zz[o], q[o]) for q in (T[0][:, 0], T[0][:, 1], T[1])); a = np.arctan2(Y - ay, X - ax); d = np.sqrt((X - ax) ** 2 + (Y - ay) ** 2); near = np.clip(1.6 - d / (ar * 1.6), 0, 1); f.push(lambda X, Y, Z: near * ar * gnarl * (np.cos(a * lobes + Z / r0 * twist + 1.5 * noise(Z / r0 * .5 + s.seed, 1.3)) + .8 * (noise(np.cos(a) * 1.5 + s.seed, np.sin(a) * 1.5, Z / r0 * .5) - .5)))
        if smooth: f.smooth(smooth)
        m = f.mesh(tris); m.relax(1, .25); paint_(m, col); c = C(col); f.d = None
        best = np.full(len(m.p), 9e9); u = np.zeros(len(m.p)); ang = np.zeros((len(m.p), 2)); rad = np.ones(len(m.p)); far = np.zeros(len(m.p)); run_ = 0
        for j, (Q, R_, *_r) in enumerate(s.L):
            D = unit(np.gradient(Q, axis=0)); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); q = m.p[:, None] - Q[None]; e = np.linalg.norm(q, axis=2) - R_[None]; i = e.argmin(1); w = e[np.arange(len(e)), i]; ok = w < best; best = np.where(ok, w, best); v = q[np.arange(len(e)), i]; al = (v * D[i]).sum(1); x = unit(np.cross(D[i], V(.31, .9, .2))); y = np.cross(D[i], x); u = np.where(ok, l[i] + al + j * 7.7, u); ang = np.where(ok[:, None], np.stack([(v * x).sum(1), (v * y).sum(1)], 1), ang); rad = np.where(ok, R_[i], rad); far = np.where(ok, l[i] if j else 0, far)
        w = unit(np.c_[ang, np.zeros(len(ang))])[:, :2]; tw = u / max(r0, .05) * .35; ca, sa = np.cos(tw), np.sin(tw); w = np.stack([w[:, 0] * ca - w[:, 1] * sa, w[:, 0] * sa + w[:, 1] * ca], 1); q = noise(w[:, 0] * 2.3 * fine + s.seed * 3.1, w[:, 1] * 2.3 * fine + 5, u / max(r0, .05) * .22); q2 = noise(w[:, 0] * 4.1 * fine + s.seed, w[:, 1] * 4.1 * fine + 9, u / max(r0, .05) * .3)
        dye(m, light if light is not None else sunny(c, 1.15), ss(.52, .74, q) * k); dye(m, dark if dark is not None else dusky(c, .85), ss(.50, .28, q) * k); dye(m, sunny(c, .7), ss(.62, .82, q2) * .5 * k)
        m.normals()
        if moss: z = m.p[:, 2]; n = noise(m.p[:, 0] / r0 * .9 + 4, m.p[:, 1] / r0 * .9, z / r0 * .5); dye(m, moss, np.clip(ss(.25, .8, m.n[:, 2] + (n - .5) * 1.1 + mossy - .5) * ss(r0 * 9, r0 * 2, z) + ss(.45, .75, n) * ss(r0 * 3.2, 0, z) * mossy, 0, 1))
        top = max(1e-6, np.max(hi - lo)); m.w = np.clip(far / top * 2.2, 0, 1) * sway; m.k[:] = .5; return m
def bow(a, yaw, up, l, lift=.35, side=0.0, sag=0.0):
    """a bough's path: out of a, along yaw and up, and rising toward its end"""
    d = pol(yaw, up); s_ = pol(yaw + 90, 0); a = np.asarray(a, float); return [a, a + d * l * .35 + s_ * side * l * .5 - V(0, 0, sag * l), a + d * l * .72 + s_ * side * l + V(0, 0, lift * l * .22), a + d * l + s_ * side * l * .6 + V(0, 0, lift * l * .62)]
# ================================================================ crowns
SHAPE = {'blunt': (((0, 0), (.36, .52), (1, .04), (.66, -.40), (.22, -.42)), .5), 'kite': (((0, 0), (.45, .5), (1, 0), (.45, -.5)), .5), 'round': (((0, 0), (.30, .42), (.70, .36), (1, 0), (.70, -.36), (.30, -.42)), .5), 'slim': (((0, 0), (.5, .5), (1, 0), (.5, -.5)), .5)}
def strokes(P, D, N, wid, ln, c, shape='blunt', fold=.22, sway=.7, k=0.0, tipk=.7):
    """leaves as brush strokes, three triangles each (kite two, round four), all lit by N"""
    sh = SHAPE[shape][0]; n = len(P); D, N = unit(D), unit(N); X = np.cross(D, N); bad = np.linalg.norm(X, axis=1) < .1; X[bad] = np.cross(D[bad], unit(N[bad] + [.3, .5, .2])); X = unit(X); U = np.cross(X, D); wid, ln = wid[:, None], ln[:, None]; m = len(sh); p = np.stack([P + D * ln * u + X * wid * v + U * wid * abs(v) * fold for u, v in sh], 1).reshape(-1, 3); s = Skin(p, (np.arange(n)[:, None, None] * m + np.array([(0, i, i + 1) for i in range(1, m - 1)])[None]).reshape(-1, 3)); s.n = np.repeat(N, m, 0); t = np.tile([q[0] for q in sh], n); c = np.repeat(c, m, 0); s.c = mix(dusky(c, .18), sunny(c, tipk), ss(.05, 1, t)); s.w = sway * (.6 + .4 * t); s.k = np.repeat(np.broadcast_to(k, (n,)), m); return s
def even(n, seed=0, low=-1.0):
    """n points laid evenly over a ball above the height `low`"""
    m = max(4, int(round(n * 2 / (1 - low)))); i = np.arange(m) + .5; z = 1 - 2 * i / m; a = i * 2.39996 + seed; p = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1); return p[p[:, 2] > low]
def cloud(puffs, cols, n=800, size=.6, seed=0, low=-.75, droop=.25, sway=.7, aspect=.70, heart=.80, sides=8, out=.30, hue=(-3, 9), tops=.0, shape='blunt', tipk=.45, mix_=None, share=0.0, sunward=(-.35, -.35, .87), rise=.42, heartlit=.55, lit=0.0, litcol=None, lita=.45):
    """lit: so many of the leaves shine by themselves, lita how much, litcol their colour (one or several). a crown: puffs [(x, y, z, r) or (x, y, z, rx, ry, rz)]. cols: depth, dark, middle, light (and spark, for the uppermost). droop: how far the leaves hang (under 0 they stand); mix_, share: another colour for some leaves"""
    g = rng(seed); L = []; Q = [np.array([*q, q[3], q[3]] if len(q) == 4 else q, float) for q in puffs]; cen = np.mean([q[:3] for q in Q], 0); z0, z1 = min(q[2] - q[5] for q in Q), max(q[2] + q[5] for q in Q); A = np.array([(q[3] * q[4] + q[4] * q[5] + q[3] * q[5]) for q in Q]) ** .92; cnt = np.maximum(10, (A / A.sum() * n).astype(int)); K = np.array([lab(C(c)) for c in cols]); X = np.linspace(0, 1, len(K)); sun = unit(sunward)
    pick = lambda t: unlab(np.stack([np.interp(t, X, K[:, i]) for i in range(3)], 1))
    inside = lambda p, skip, m=.90: np.any([(((p - q[:3]) / (q[3:6] * m)) ** 2).sum(1) < 1 for j, q in enumerate(Q) if j != skip], 0) if len(Q) > 1 else np.zeros(len(p), bool)
    for i, q in enumerate(Q):
        hu, li = g.uniform(*(hue if isinstance(hue, tuple) else (-hue, hue))), g.uniform(.94, 1.05); own = lambda c: tone(c, li, 1.0, hu); lvl = lambda p, d: np.clip(.10 + rise * (p[:, 2] - z0) / (z1 - z0) + .55 * ss(-.55, .95, d @ sun), 0, 1)
        h = ball((0, 0, 0), 1, 'leaf', sides, max(5, sides * 2 // 3), .20, seed + i); d = unit(h.p); h.p = q[:3] + h.p * q[3:6] * heart; h.n = None; h.c = own(pick(lvl(h.p, d) * heartlit)); h.w[:] = sway * .5; h.k[:] = (i + .5) / len(Q); L.append(h)
        d = even(int(cnt[i]), seed + i * 7, low); d = unit(d + g.normal(0, .09, d.shape)); p = q[:3] + d * q[3:6] * g.uniform(heart * .98, 1.02, (len(d), 1)); ok = ~inside(p, i); d, p = d[ok], p[ok]
        if not len(d): continue
        side = unit(np.cross(d, g.normal(size=d.shape))); D = unit(side * .8 + d * out - [0, 0, droop]); nn = unit(unit(d / q[3:6]) * .75 + unit(p - cen) * .35 + [0, 0, .12]); t = np.clip(lvl(p, d) + g.normal(0, .075, len(p)), 0, 1); c = own(pick(t))
        if tops: b = (g.rand(len(p)) < tops) & (t > .6); c[b] = sunny(c[b], 1.2)
        if mix_ is not None and share: b = g.rand(len(p)) < share; c[b] = mix(np.broadcast_to(C(mix_), d.shape), np.broadcast_to(dusky(C(mix_), .8), d.shape), 1 - t)[b]
        al = np.ones(len(p))
        if lit: b = g.rand(len(p)) < lit * (.4 + 1.2 * (d[:, 2] < .1)); al[b] = lita; cs = litcol if isinstance(litcol, (list, tuple)) else [litcol]; c[b] = np.array([C(q) for q in cs])[g.randint(len(cs), size=int(b.sum()))]
        ln = size * g.uniform(.75, 1.3, len(p)) * np.where(al < 1, .55, 1); L.append(strokes(p - D * ln[:, None] * .45, D, nn, ln * aspect, ln, c, shape, tipk=tipk, sway=sway, k=np.clip((i + .5) / len(Q) + g.uniform(-.05, .05, len(p)), 0, 1))); L[-1].a = np.repeat(al, len(SHAPE[shape][0]))
    return fuse(L)
def on_puffs(puffs, n, seed=0, low=-.2, high=1.0, out=1.0):
    """places on a crown's skin, not inside another cloud: [(point, way out)]"""
    g = rng(seed); Q = [np.array([*q, q[3], q[3]] if len(q) == 4 else q, float) for q in puffs]; o = []; t = 0; A = np.array([q[3] * q[5] for q in Q]); A = A / A.sum()
    while len(o) < n and t < n * 60:
        t += 1; i = g.choice(len(Q), p=A); q = Q[i]; d = unit(g.normal(size=3))
        if not low < d[2] < high: continue
        p = q[:3] + d * q[3:6] * out
        if any((((p - z[:3]) / z[3:6]) ** 2).sum() < .95 for j, z in enumerate(Q) if j != i) or any(np.linalg.norm(p - z[0]) < q[3] * (.55 - .5 * min(1, t / (n * 40))) for z in o): continue
        o.append((p, d))
    return o
def tree(seed, path, R, boughs, cols, n=800, size=.6, bark='bark', roots=6, reach=None, wood=1000, puffs=(), rz=.72, moss='#79ad45', lobes=5, twist=.5, gnarl=.10, light=None, dark=None, lift=.35, k=None, crown_=None, more=None, sway=.15, rh=1.0, mossy=.36, vox=None, thick=.46, fine=1.0, kbark=.75, **kw):
    """path, R: the trunk's points and radii; boughs: [(where on the trunk 0..1, yaw, up, length, radius, cloud's radius or (rx, ry, rz) or None)]; puffs: further clouds. Gives the skin; more(wood skin, puffs): further things"""
    w = Wood(seed); g = rng(seed + 11); r0 = R[0]; P = np.asarray(path, float); w.limb(np.concatenate([[P[0] - [0, 0, .5]], P]), [r0, *R], n=max(8, len(P) * 4)); w.roots(roots, r0, reach or r0 * 3, seed, rh, g.uniform(0, 360), thick=thick); C_ = []
    for t, yaw, up, l, r, pf in boughs:
        B = bow(along(P, t), yaw, up, l, lift, g.uniform(-.14, .14)); w.limb(B, [r, r * .74, r * .52, r * .26], k or r * .8, 8)
        if pf is not None: a = (pf, pf, pf * rz) if np.isscalar(pf) else pf; C_.append((*(np.array(B[-1]) + [0, 0, a[2] * .25]), *a))
    C_ += list(puffs); b = w.skin(wood, bark, light, dark, vox, lobes, twist, gnarl, sway, moss, mossy, kbark, fine); L = [b]
    if C_ and cols is not None: L.append((crown_ or cloud)(C_, cols, n, size, seed, **kw))
    if more: L.append(more(b, C_))
    s = fuse(L); s.hand = dict(sun=.24, ground=0.0); return s
# ================================================================ where a thing sits
def onto(s):
    """a function (from, way) -> (place, normal) or None: where a line meets the skin"""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist())
    def go(o, d, far=99):
        h = t.ray_cast(Vector(o), Vector(unit(d)), far); 
        if h[0] is None: return None
        n = np.array(h[1]); return np.array(h[0]), n if n @ unit(d) < 0 else -n
    return go
def facing(n, up=(0, 0, 1)):
    """the turn that lays a thing made looking to -y so that it looks along n, its top up"""
    y = -unit(n); u = np.asarray(up, float); z = u - y * (u @ y); z = unit(z) if np.linalg.norm(z) > .05 else unit(np.cross((1, 0, 0), y)); return np.stack([np.cross(y, z), y, z], 1)
def runes(s, places, h=.3, col='cyan', a=.10, thick=.15, deep=.02, seed=0):
    """signs cut into a stone's front, or wherever: places [(x, z)] seen from the front, or [(from, way)]"""
    hit = onto(s); L = []; g = rng(seed)
    for i, q in enumerate(places):
        o, d = (V(q[0], -30, q[1]), V(0, 1, 0)) if len(q) == 2 and np.isscalar(q[0]) else q; z = hit(o, d)
        if z is None: continue
        L.append(at(at(rune(g.randint(10), h, thick, col, a, deep), (0, 0, -h / 2)), z[0] + z[1] * deep * .15, facing(z[1])))
    return fuse(L) if L else None
# ================================================================ flowers and grass, few and large faces
def kites(P, D, N, wid, ln, c0, c1, wide=.55, fold=.12, sway=1.0, sway0=None, k=0.0, blunt=0.0, a=1.0):
    """petals, leaflets: at P along D, their faces to N; c0 at the root, c1 at the end; two triangles each (three when blunt, the width of the end)"""
    P, D, N = (np.atleast_2d(np.asarray(q, float)) for q in (P, D, N)); m = max(len(P), len(D), len(N)); P, D, N = (np.broadcast_to(q, (m, 3)) for q in (P, D, N)); D = unit(D); X = unit(np.cross(D, N)); wid, ln = (np.broadcast_to(np.asarray(q, float), (m,))[:, None] for q in (wid, ln)); U = np.cross(X, D)
    if blunt: q = [P, P + D * ln * wide + X * wid / 2 + U * wid * fold, P + D * ln + X * wid * blunt / 2, P + D * ln - X * wid * blunt / 2, P + D * ln * wide - X * wid / 2 + U * wid * fold]; F0 = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]; t = [0, .6, 1, 1, .6]
    else: q = [P, P + D * ln * wide + X * wid / 2 + U * wid * fold, P + D * ln, P + D * ln * wide - X * wid / 2 + U * wid * fold]; F0 = [(0, 1, 2), (0, 2, 3)]; t = [0, .55, 1, .55]
    v = len(q); s = Skin(np.stack(q, 1).reshape(-1, 3), (np.arange(m)[:, None, None] * v + np.array(F0)[None]).reshape(-1, 3)); s.n = np.repeat(unit(N + U * .3), v, 0); T = np.tile(t, m); c0, c1 = (np.repeat(np.broadcast_to(C(c), (m, 3)), v, 0) for c in (c0, c1)); s.c = mix(c0, c1, ss(0, .9, T)); s0 = sway if sway0 is None else sway0; s.w = s0 + (sway - s0) * T; s.k[:] = np.repeat(np.broadcast_to(k, (m,)), v); s.a[:] = a; return s
def ribbon(P, w, c0, c1, face=None, sway=(0, 1), k=0.0, tip=True, n=None):
    """a flat stalk or blade along P (smoothed when n is given), w wide (one number or one a point); tip: it ends in a point"""
    P = np.asarray(P, float); P = np.array([along(P, u) for u in np.linspace(0, 1, n + 1)]) if n else P; m = len(P); w = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(np.atleast_1d(w))), np.atleast_1d(w)); D = unit(np.gradient(P, axis=0)); f = np.asarray(face, float) if face is not None else unit(np.cross(D.mean(0), (.3, .5, .1))); X = unit(np.cross(D, f)); p = []; t = []
    for i in range(m):
        if tip and i == m - 1: p.append(P[i]); t.append(1)
        else: p += [P[i] - X[i] * w[i] / 2, P[i] + X[i] * w[i] / 2]; t += [i / (m - 1)] * 2
    F_ = []
    for i in range(m - 1): a = i * 2; F_ += [(a, a + 1, a + 2)] if tip and i == m - 2 else [(a, a + 1, a + 3), (a, a + 3, a + 2)]
    s = Skin(np.array(p), F_); t = np.array(t, float); s.c = mix(np.broadcast_to(C(c0), s.p.shape), np.broadcast_to(C(c1), s.p.shape), t); s.w = sway[0] + (sway[1] - sway[0]) * t ** 1.3; s.k[:] = k; s.n = np.broadcast_to(unit(f * .35 + V(0, 0, 1)), s.p.shape).copy(); return s
def blades(P, n, h, w, cols=('leafdark', 'leaf2'), lean=.5, seed=0, spread=.3, seg=2, curl=.6, sway=1.0): return tufts(P, n, h, w, cols, lean, seed, spread, seg, curl, sway)
def button(r, h, col, top=None, n=5, sway=1.0, k=0.0, a=1.0, z=0.0, up=1):
    """a flower's heart: a low cone"""
    A = np.arange(n) / n * TAU; p = np.concatenate([np.stack([np.cos(A) * r, np.sin(A) * r, A * 0 + z], 1), [[0, 0, z + h]]]); s = Skin(p, [(i, (i + 1) % n, n) if up > 0 else ((i + 1) % n, i, n) for i in range(n)]); s.c = np.array([C(col)] * n + [C(top) if top is not None else sunny(C(col), 1)]); s.n = unit(np.concatenate([np.stack([np.cos(A), np.sin(A), A * 0 + .8], 1), [[0, 0, 1]]])); s.w[:] = sway; s.k[:] = k; s.a[:] = a; return s
def head(kind, r, col, heart='amber', seed=0, k=0.0, a=.88, n=None):
    """a flower's head looking up, r wide each way, of few faces. star (daisy), cup (poppy, buttercup), bell (hangs), tulip, pompom (clover, thrift), rose"""
    g = rng(seed); c = C(col); L = []; way = lambda m, up, o=0: np.array([pol(i / m * 360 + o, up) for i in range(m)]); up = V(0, 0, 1)
    if kind == 'star': m = n or 7; o = g.uniform(0, 60); D = way(m, 14, o); L = [kites(D * r * .10, D, unit(up - D * .12), r * .64, r * g.uniform(.86, 1.06, m), tone(c, .92, 1.1), sunny(c, .4), .62, .08, k=k, blunt=.35 if m < 7 else 0), button(r * .30, r * .20, heart, None, 5, k=k)]
    elif kind == 'cup': m = n or 5; o = g.uniform(0, 60); D = way(m, 38, o); L = [kites(D * r * .04, D, unit(up - D * .30), r * 1.05, r * g.uniform(.95, 1.1, m), dusky(c, .35), sunny(c, .35), .62, .16, k=k, blunt=.62), button(r * .20, r * .24, heart, None, 5, k=k)]
    elif kind == 'tulip': m = 6; A = np.arange(m) / m * TAU + .3; ring = lambda q, z: np.stack([np.cos(A) * q, np.sin(A) * q, A * 0 + z], 1); s = loft([ring(r * .28, 0), ring(r * .92, r * .60), ring(r * .66, np.where(np.arange(m) % 2, 1.95, 1.45) * r)], c, (True, False)); h = s.p[:, 2] / r; s.c = mix(np.broadcast_to(dusky(c, .35), s.p.shape), np.broadcast_to(sunny(c, .7), s.p.shape), ss(0, 1.7, h)); s.k[:] = k; L = [s, button(r * .40, r * .35, heart, None, 4, z=r * .75, k=k)]
    elif kind == 'bell': m = 5; A = np.arange(m) / m * TAU; ring = lambda q, z, o=0: np.stack([np.cos(A + o) * q, np.sin(A + o) * q, A * 0 + z], 1); s = loft([ring(r * .66, -r * .50), ring(r * 1.0, -r * 1.65, .3)], c, ((0, 0, r * .15), False)); s.f = s.f[:, ::-1]; h = -s.p[:, 2] / r; s.c = mix(np.broadcast_to(dusky(c, .3), s.p.shape), np.broadcast_to(sunny(c, .5), s.p.shape), ss(0, 1.5, h)); s.w[:] = 1; s.k[:] = k; L = [s]
    elif kind == 'pompom': m = n or 6; s = ball((0, 0, r * .55), (r, r, r * .9), c, m, 3 if m < 6 else 4, .12, seed); h = s.p[:, 2] / r; s.c = mix(np.broadcast_to(dusky(c, .45), s.p.shape), np.broadcast_to(sunny(c, .9), s.p.shape), ss(-.2, 1.3, h)); s.w[:] = 1; s.k[:] = k; L = [s]
    elif kind == 'rose':
        for j, (m, up_, q, z, l) in enumerate(((5, 14, .0, 0, 1.0), (4, 52, .0, .12, .78))): D = way(m, up_, j * 31 + g.uniform(0, 30)); L.append(kites(D * r * .06 + [0, 0, z * r], D, unit(up - D * .4), r * l * .98, r * l, dusky(c, .25 + .15 * j), sunny(c, .5 - .12 * j), .62, .16, k=k, blunt=.6))
        L.append(button(r * .22, r * .34, dusky(c, .3), c, 4, z=r * .22, k=k))
    s = fuse(L); s.w[:] = 1; s.a[:] = a; return s
BLOOM = dict(ao=.45, low=.12, sun=.35, edge=.15, brush=.3)      # finish() for flowers: their colour stays clear
def patch(heads, n, h, r=.40, seed=0, stalk='leafdark', w=.03, tilt=26, lean=.22, leafs=None, segs=2):
    """flowers on stalks in a disc r wide each way, looking outward and up. heads: a list of made heads, taken in turn; h: (least, most)"""
    g = rng(seed); L = []; Q = scatter(n, r, seed)
    for i, p in enumerate(Q):
        d = np.linalg.norm(p[:2]); a = math.degrees(math.atan2(p[1], p[0])) + g.uniform(-35, 35) if d > .05 else g.uniform(0, 360); hh = lerp(h[1], h[0], min(1, (d / max(r, 1e-6)) ** 1.2 * .6 + g.uniform(0, .4))); e = p + pol(a, 0, lean * hh) + V(0, 0, hh); k = g.rand(); L.append(ribbon([p - V(0, 0, .12), p + pol(a, 0, lean * hh * .2) + V(0, 0, hh * .55), e], w, dusky(C(stalk), .3), sunny(C(stalk), .4), pol(a, 20) if g.rand() < .5 else pol(a + 60, 20), (0, .9), k, False)); H = copy(heads[i % len(heads)]); H.k[:] = k; t = tilt * g.uniform(.6, 1.3); L.append(at(H, e, R(0, 0, a) @ R(0, t, 0) @ R(0, 0, g.uniform(0, 360)), g.uniform(.86, 1.14)))
    return fuse(L)
def frond(l, w, n=6, cols=('leafdark', 'leaf', 'lime'), arch=.55, up=62, yaw=0, k=0.0, seed=0, a=1.0, sway=1.0, base=(0, 0, 0), fold=.22, slim=1.0):
    """a fern's frond, one whole leaf with a cut edge: pairs of leaflets that grow together along a bow; 4 n triangles"""
    g = rng(seed); m = n + 1; u = np.radians(up - np.linspace(0, 1, 25) ** 1.7 * arch * 150); px = np.concatenate([[0], np.cumsum(np.cos(u[:-1]) / 24)]) * l; pz = np.concatenate([[0], np.cumsum(np.sin(u[:-1]) / 24)]) * l; S = np.linspace(0, 1, 25); T = np.linspace(.03, .94, m) ** .94; at_ = lambda t: (np.stack([np.interp(t, S, px), 0 * t, np.interp(t, S, pz)], 1), np.stack([np.cos(np.interp(t, S, u)), 0 * t, np.sin(np.interp(t, S, u))], 1)); O, d = at_(T); N = np.stack([-d[:, 2], d[:, 1], d[:, 0]], 1); c = [lab(C(q)) for q in cols]; col = lambda t, e: unlab(np.stack([np.interp(np.clip(t * .75 + e * .30, 0, 1), [0, .5, 1], [q[i] for q in c]) for i in range(3)], -1)); P, Cc, Nn, W_, F_ = [], [], [], [], []; st = l / n
    for sd in (1, -1):
        y = np.array([0, sd, 0.0])
        for i in range(n):
            t = (T[i] + T[i + 1]) / 2; W = w * (.10 + .90 * math.sin(min(1, t * .80 + .20) * math.pi) ** .75) * .62 * g.uniform(.9, 1.1); j = len(P); P += [O[i], O[i + 1], O[i] + d[i] * st * .95 * slim + y * W * .62 + N[i] * W * fold, O[i] + d[i] * st * .85 + y * W - N[i] * W * .10]; Cc += [col(T[i], 0), col(T[i + 1], 0), col(t, .5), col(t, 1)]; q = unit(N[i] - y * .22 + [0, 0, .35]); Nn += [q] * 4; W_ += [T[i] * .8, T[i + 1] * .8, t * .9 + .05, min(1, t + .08)]; F_ += [(j, j + 1, j + 2), (j, j + 2, j + 3)] if sd > 0 else [(j, j + 2, j + 1), (j, j + 3, j + 2)]
    j = len(P); e, de = at_(np.array([1.0])); P += [O[-1] + [0, w * .05, 0], O[-1] - [0, w * .05, 0], e[0]]; Cc += [col(1, 0)] * 2 + [col(1, 1)]; Nn += [N[-1]] * 3; W_ += [.95, .95, 1]; F_.append((j, j + 1, j + 2)); r = np.linspace(0, T[0], 2); s = Skin(np.array(P), F_); s.c = np.array(Cc).reshape(-1, 3); s.n = unit(np.array(Nn)); s.w = np.array(W_) * sway; s.k[:] = k; s.a[:] = a; return at(s, np.asarray(base, float) - [0, 0, .06], (0, 0, yaw))
def cap(h, r, col='red', stem_='cream', dots=None, under=None, n=7, lean=(0, 0), seed=0, tall=.62, a=1.0, au=None, ndots=4, droop=.10, seg=2, sway=.12):
    """a small mushroom of few faces (about 70)"""
    g = rng(seed); t = V(lean[0] * h, lean[1] * h, h - r * tall); c = C(col); st = pipe([(0, 0, -.12), (lean[0] * h * .3, lean[1] * h * .3, h * .4), t + V(0, 0, r * tall * .1)], [r * .34, r * .20, r * .22], 5, seg, stem_, ends=(None, None)); st.c = mix(np.broadcast_to(dusky(C(stem_), .7), st.p.shape), st.c, ss(0, h * .7, st.p[:, 2])); H = r * tall; A = np.arange(n) / n * TAU; w = 1 + .05 * np.sin(A * 3 + seed) + g.uniform(-.03, .03, n); ring = lambda q, z: np.stack([np.cos(A) * q * w, np.sin(A) * q * w, A * 0 + z], 1)
    q = loft([ring(r * .22, 0), ring(r * .98, -H * droop), ring(r * .97, H * .26), ring(r * .58, H * .78)], c, (True, (0, 0, H))); z = q.p[:, 2]; q.c = mix(np.broadcast_to(dusky(c, .3), q.p.shape), np.broadcast_to(sunny(c, .7), q.p.shape), ss(0, H, z)); q.c = mix(q.c, np.broadcast_to(C(under or stem_), q.p.shape), ss(H * .55, -H * .1, z) * .75) if au is not None else q.c; un = (q.f < n).any(1) | (q.f == 4 * n).any(1); Tq = Skin(q.p, q.f[~un]); Tq.c = q.c.copy(); Tq.a[:] = a; Bq = Skin(q.p, q.f[un]); Bq.c = np.broadcast_to(C(under or stem_), q.p.shape).copy(); Bq.a[:] = au if au is not None else a; L = [tidy(Tq), tidy(Bq)]
    if dots:
        for i in range(ndots): b = i * 2.4 + g.uniform(-.4, .4); u = ((i + .4) / ndots) ** .6 * .84; zz = np.interp(u, [0, .32, .58, .97], [1, .92, .78, .26]) * H; m = unit((math.cos(b) * u, math.sin(b) * u, .8)); L.append(at(button(r * .16, r * .05, dots, dots, 4), V(math.cos(b) * r * u, math.sin(b) * r * u, zz) + m * r * .015, aim(m), g.uniform(.7, 1.3)))
    s = at(fuse(L), t, R(-lean[1] * 60, lean[0] * 60, 0)); s = fuse([st, s]); s.w = np.clip(s.p[:, 2] / h, 0, 1) * sway; return s
def tidy(s):
    """corners no face uses are thrown out"""
    u, i = np.unique(s.f, return_inverse=True); s.f = i.reshape(-1, 3); s.p, s.c, s.a, s.w, s.k = s.p[u], s.c[u], s.a[u], s.w[u], s.k[u]; s.n = None if s.n is None else s.n[u]; return s
# ================================================================ whole kinds of plant
def bush(puffs, cols, n=190, size=.30, seed=0, sides=6, heads=None, nh=0, low=-.1, **kw):
    """a bush sitting on the ground: puffs as in cloud; heads: flowers' heads or berries set on it, nh of them"""
    L = [cloud(puffs, cols, n, size, seed, sides=sides, sway=.5, low=-.62, **kw)]; g = rng(seed + 3)
    if heads:
        for i, (p, d) in enumerate(on_puffs(puffs, nh, seed + 1, low, 1, 1.03)): L.append(at(heads[i % len(heads)], p, aim(unit(d + [0, 0, .5])) @ R(0, 0, g.uniform(0, 360)), g.uniform(.8, 1.2))); L[-1].w[:] = .5
    for q in puffs:
        r, b = q[3], q[2] - q[-1] * .55
        if b > -.05 and b < .5: A = np.arange(5) / 5 * TAU + q[0]; f = loft([np.stack([q[0] + np.cos(A) * r * k, q[1] + np.sin(A) * r * k, A * 0 + z], 1) for k, z in ((.40, -.42), (.50, b + .12))], mix(cols[0], cols[1], .55), (False, False)); f.w[:] = 0; L.append(f)
    s = fuse(L); s.p[:, 2] -= .10; s.w = s.w * ss(0, .5, s.p[:, 2]); s.hand = dict(sun=.24); return s
def pad(r, seed=0, col='leaf', rim='lime', n=9, z=.03, a=1.0):
    """a water lily's leaf lying on the water at the nought, with its notch"""
    g = rng(seed); A = np.linspace(.18, TAU - .18, n) + g.uniform(0, TAU); q = r * g.uniform(.94, 1.05, n); p = np.concatenate([[[0, 0, z * .5]], np.stack([np.cos(A) * q, np.sin(A) * q, z + g.uniform(0, .05, n) * r], 1)]); s = Skin(p, [(0, i, i + 1) for i in range(1, n)]); s.c = np.array([dusky(C(col), .25)] + [sunny(C(rim), .1)] * n); s.a[:] = a; s.w[:] = .12; s.k[:] = g.rand(); return s
def waterlily(r, col='pink', heart='amber', seed=0, a=1.0, ah=1.0):
    g = rng(seed); L = []; c = C(col); up = V(0, 0, 1)
    for m, u, l, z, o in ((8, 20, 1, .02, 0), (7, 46, .86, .06, 20), (5, 70, .62, .08, 45)): D = np.array([pol(i / m * 360 + o, u) for i in range(m)]); L.append(kites(D * r * .08 + [0, 0, z], D, unit(up - D * .3), r * l * .52, r * l, mix(c, 'white', .55), c, .55, .16, a=a))
    b = button(r * .22, r * .30, heart, sunny(C(heart)), 6, z=.10, a=ah); s = fuse(L + [b]); s.w[:] = .1; return s
def skirt(s, n, seed=0, h=.3, cols=('leafdark', 'leaf2'), heads=(), nh=0, arc=(0, 360), w=.05, per=5, z=.06, hf=(.25, .4), stalk='leafdark'):
    """grass and flowers round the foot of a stone or a tree, just where it goes into the ground"""
    hit = onto(s); g = rng(seed); L = []; T = []
    for i in range(n):
        a = lerp(arc[0], arc[1], (i + g.uniform(.1, .9)) / n); q = hit(pol(a, 0, 40) + V(0, 0, z), -pol(a))
        if q is not None: T.append((a, q[0] * [1, 1, 0] + pol(a, 0, .05)))
    for i, (a, p) in enumerate(T): L.append(blades(p, per, h * g.uniform(.7, 1.2), w, cols, .55, seed + i, .16))
    for i in range(nh if T else 0): a, p = T[g.randint(len(T))]; p = p + pol(a + g.uniform(-70, 70), 0, g.uniform(.05, .22)); hh = g.uniform(*hf); e = p + pol(a, 0, .12) + V(0, 0, hh); k = g.rand(); H = copy(heads[i % len(heads)]); H.k[:] = k; L += [ribbon([p - V(0, 0, .1), e], .028, dusky(C(stalk), .3), stalk, pol(a + 90), (0, .9), k, False), at(H, e, R(0, 0, a) @ R(0, 35, 0), g.uniform(.85, 1.15))]
    return fuse(L) if L else None
def ends_of(L, r, seed=0, col='palewood', ring='wood', n=10, z=0.0, a=1.0):
    """a sawn face with its rings, lying at the nought, looking up"""
    g = rng(seed); A = np.arange(n) / n * TAU; w = g.uniform(.94, 1.05, n); q = [(1.0, ring), (.90, col), (.62, ring), (.52, col), (.22, ring)]; p = [np.stack([np.cos(A) * r * k * w, np.sin(A) * r * k * w, A * 0 + z], 1) for k, _ in q] + [np.array([[0, 0, z]])]; f = []
    for i in range(len(q) - 1): f += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for j in range(n)] + [(i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    i = len(q) - 1; f += [(i * n + j, i * n + (j + 1) % n, len(q) * n) for j in range(n)]; s = Skin(np.concatenate(p), f); s.c = np.concatenate([np.broadcast_to(C(c), (n, 3)) for _, c in q] + [[C(col)]]); s.n = np.broadcast_to(V(0, 0, 1), s.p.shape).copy(); return s
# ================================================================ stone
def block(f, c, h, seed=0, cuts=9, M=None, k=.04, tight=(.72, .96), taper=0.0):
    """one hewn block put into a field: a box bevelled by broad planes. h half sizes"""
    g = rng(seed); c, h = np.asarray(c, float), np.asarray(h, float); M = np.eye(3) if M is None else M; D = np.concatenate([np.eye(3), -np.eye(3), unit(on_ball(cuts, seed) + g.normal(0, .2, (min(cuts, len(on_ball(cuts, seed))), 3)))]); E = [1.0] * 6 + list(g.uniform(*tight, len(D) - 6)); D[:6] = unit(D[:6] + g.normal(0, .07, (6, 3)))
    def d(X, Y, Z):
        x, y, z = X - c[0], Y - c[1], Z - c[2]; x, y, z = (M[0, i] * x + M[1, i] * y + M[2, i] * z for i in range(3)); o = None
        if taper: q = 1 + taper * (z / h[2] + 1) * .5; x, y = x * q, y * q
        for n, e in zip(D, E): r = (np.abs(n * h).sum() * .0 + math.sqrt(((n * h) ** 2).sum()) * (1.0 if e == 1.0 else e * 1.12)); q = x * n[0] + y * n[1] + z * n[2] - r; o = q if o is None else np.maximum(o, q)
        return o
    m = np.abs(M) @ h * 1.1; return f.put(d, c - m, c + m, k)
def hewn(blocks, tris, col='stone', vox=.1, k=.05, rough=.05, light=None, moss=None, much=.5, edge=32, bands=None, seed=0, cuts=9, low=None, tight=(.72, .96), dark=None, cut=None):
    """stone built of hewn blocks [(centre, half sizes, turn or None, seed[, taper])]; bands: [(height, colour)] in layers; moss: what lies on all that looks up"""
    lo = np.min([np.asarray(b[0], float) - np.linalg.norm(b[1]) for b in blocks], 0); hi = np.max([np.asarray(b[0], float) + np.linalg.norm(b[1]) for b in blocks], 0); 
    if low is not None: lo[2] = max(lo[2], low - vox * 2)
    f = Field(lo - vox * 3, hi + vox * 3, vox)
    for b in blocks: block(f, b[0], b[1], b[3], cuts, None if b[2] is None else (b[2] if isinstance(b[2], np.ndarray) else R(*b[2])), k, tight, b[4] if len(b) > 4 else 0)
    if cut: cut(f)
    if low is not None: f.halve(2, low, 1)
    f.smooth(1)
    if rough: f.push(lambda X, Y, Z: rough * (fbm(X / rough * .045 + seed, Y / rough * .045, Z / rough * .045) - .5) * 2)
    s = crisp(paint_(f.mesh(tris), col), edge); c = C(col)
    if bands: x = s.p[:, 2] + .5 * (noise(s.p[:, 0] * .6 + seed, s.p[:, 1] * .6, s.p[:, 2] * .3) - .5); K = np.array([lab(C(q)) for _, q in bands]); Z = [q for q, _ in bands]; s.c = unlab(np.stack([np.interp(x, Z, K[:, i]) for i in range(3)], 1))
    up = s.n[:, 2]; dye(s, light or sunny(c, 1.1), ss(.30, .9, up) * .7); v = noise(np.round(s.n[:, 0] * 3) * 2.1 + seed, np.round(s.n[:, 1] * 3) * 2.7, np.round(s.n[:, 2] * 3) * 3.3); dye(s, tone(s.c, .82, 1.12, -10), ss(.45, .8, v) * .65); dye(s, tone(s.c, 1.06, 1.2, 14), ss(.62, .3, v) * .4)
    if dark: dye(s, dark, ss(.1, -.7, up) * .5)
    if moss: q = noise(s.p[:, 0] * 1.3 + seed, s.p[:, 1] * 1.3, s.p[:, 2] * .8); dye(s, moss, ss(.45, .72, up + (q - .5) * .8 + much - .5))
    return s
def tones(s, seed=0, k=.10):
    """each stone or board of a group its own shade"""
    g = rng(seed); s.c = tone(s.c, 1 + g.uniform(-k, k), 1 + g.uniform(-k, k), g.uniform(-60, 60) * k); return s
def crack(s, P, w=.05, col='#ffc845', a=.30, off=.012):
    """a vein of light over a stone: P [(from, way)] or [(x, z)] seen from the front, joined by a thin band that lies on the skin"""
    hit = onto(s); Q = []; T_ = [(P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + (P[i + 1][1] - P[i][1]) * u) for i in range(len(P) - 1) for m in [max(1, int(round(math.dist(P[i], P[i + 1]) / (3.2 * w))))] for u in np.arange(m) / m] + [P[-1]] if np.isscalar(P[0][0]) else P
    for q in T_:
        z = hit(V(q[0], -30, q[1]), (0, 1, 0)) if len(q) == 2 and np.isscalar(q[0]) else hit(*q)
        if z is not None: Q.append(z)
    J = [0] + [i for i in range(1, len(Q)) if np.linalg.norm(Q[i][0] - Q[i - 1][0]) > 7 * w] + [len(Q)]; o = []
    for i0, i1 in zip(J[:-1], J[1:]):
        if i1 - i0 < 2: continue
        p = np.array([z[0] + z[1] * off for z in Q[i0:i1]]); n = np.array([z[1] for z in Q[i0:i1]]); D = unit(np.gradient(p, axis=0)); X = unit(np.cross(D, n)); m = len(p); ww = w * np.interp(np.arange(m), [0, 1, m - 2, m - 1], [.25, 1, .8, .1]) if m > 3 else np.array([.3, 1, .1])[:m] * w; v = np.stack([p - X * ww[:, None] / 2, p + X * ww[:, None] / 2], 1).reshape(-1, 3); q = Skin(v, [t for i in range(m - 1) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]); q.n = np.repeat(n, 2, 0); paint_(q, col); q.a[:] = a; o.append(q)
    return fuse(o) if o else None
def snail(k=1.0, shell='coral', body='cream'):
    """on the ground at the nought, looking to -x; about 0.32 long at k 1"""
    T = np.linspace(0, 1, 15); a = T * TAU * 1.75; q = .012 + .085 * T ** 1.2; P = np.stack([np.cos(a) * q, .035 * (1 - T), np.sin(a) * q], 1); s = pipe(P, .012 + .052 * T ** 1.1, 6, 16, shell, ends=('flat', 'flat'), up=(0, 1, 0)); dye(s, 'cream', (np.sin(np.repeat(np.linspace(0, 1, len(s.p) // 6 + 1), 6)[:len(s.p)] * 60) > .3) * .6); s = at(s, (.03, 0, .13)); b = pipe([(.17, 0, .012), (.05, 0, .03), (-.10, 0, .035), (-.17, 0, .10), (-.20, 0, .13)], [.012, .035, .04, .032, .03], 6, 7, body, .8); e = [pipe([(-.20, y * .4, .14), (-.235, y, .225)], [.009, .007], 4, 1, body, ends=(None, None)) for y in (.03, -.03)] + [ball((-.237, y, .232), .016, 'ink', 5, 4) for y in (.03, -.03)]; return at(fuse([s, b] + e), (0, 0, 0), (0, 0, 0), k)
def bird(k=1.0, col='sky', belly='cream', beak='amber'):
    """a small round bird sitting at the nought, looking to -y"""
    b = ball((0, 0, .11), (.085, .11, .10), col, 8, 6); dye(b, belly, ss(0, -.06, b.p[:, 1]) * ss(.16, .08, b.p[:, 2])); h = ball((0, -.07, .205), .068, col, 8, 6); t = kites([(0, .08, .12)], [(0, 1, .25)], [(0, -.2, 1)], .08, .17, col, dusky(C(col), .5)); n = horn([(0, -.13, .20), (0, -.185, .192)], .02, 4, beak, 1); e = [ball((x, -.112, .222), .014, 'ink', 5, 4) for x in (.035, -.035)]; w = [kites([(x * .075, -.02, .14)], [(x * .15, 1, -.25)], [(x, 0, .3)], .09, .17, dusky(C(col), .25), dusky(C(col), .5)) for x in (1, -1)]; s = at(fuse([b, h, t, n] + e + w), (0, 0, 0), (0, 0, 0), k); s.w[:] = 0; return s
def butterfly(k=1.0, col='pink', spot='cream'):
    o = [kites([(0, 0, 0)], [(x, -.45, .7)], [(0, -1, .3)], .16, .2, col, spot, .6) for x in (1, -1)] + [kites([(0, 0, 0)], [(x, .3, .1)], [(0, -1, .5)], .11, .14, tone(C(col), .9), col, .6) for x in (1, -1)]; s = at(fuse(o), (0, 0, 0), (0, 0, 0), k); s.w[:] = .8; return s
def signs(s, places, which, h=.8, col='cyan', a=.08, thick=.125, deep=.02):
    """chosen signs of our alphabet (zw.SIGNS, by number), large, lying on a stone as its face goes: places as in runes, which a number for each, h one height or one each. Few and large; the round ones (moon, star, spiral, sun, eye) nearly as wide as high, or they look squeezed"""
    from zw import SIGNS
    hit = onto(s); L = []
    for k, (q, i) in enumerate(zip(places, which)):
        H = h if np.isscalar(h) else h[k]; wd = .92 if i % 10 in (0, 1, 2, 5, 7) else .66; o, d = (V(q[0], -30, q[1]), V(0, 1, 0)) if len(q) == 2 and np.isscalar(q[0]) else q; z = hit(o, d)
        if z is None: print('signs: nothing under', q); continue
        c, n = z; e = [hit(V(*o) + V(x * H * .3, 0, y * H * .4), d) for x in (-1, 0, 1) for y in (-1, 0, 1)] if len(q) == 2 and np.isscalar(q[0]) else [z]; n = unit(sum(np.asarray(w[1]) for w in e if w is not None)); M = facing(n)
        for P in SIGNS[i % 10]:
            pts = [V(*P[0])[:2] if len(P[0]) > 2 else np.array(P[0], float)]
            for b in P[1:]: b = np.array(b, float); m = max(1, int(np.ceil(np.linalg.norm(b - pts[-1]) / .28))); u = pts[-1]; pts += [u + (b - u) * (j + 1) / m for j in range(m)]
            t = pipe([(x * H * wd, 0, (y - .5) * H) for x, y in pts], H * thick * .42, 4, len(pts) - 1, col); t.p[:, 1] *= deep / (H * thick * .42); p = []
            for v in t.p:
                w = hit(c + M @ V(v[0], -.7, v[2]), M @ V(0, 1, 0)); f = c + M @ V(v[0], 0, v[2]); w = w[0] if w is not None and np.linalg.norm(w[0] - f) < .22 * H else f; p.append(w + M @ V(0, v[1] - deep * .35, 0))
            t.p = np.array(p); t.normals(); L.append(t)
    return glow(fuse(L), col, a) if L else None
