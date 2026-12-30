"""The one hand all of Zite World is made with: a painted storybook of light. Runs in Blender's Python (python tools/zite/bl.py my_script.py out.glb).
    from zw import *            brings the sculpting kit too (kit.py: Field, V, ss, lerp, noise, fbm, rot, hx, spline, lock)
z is up, the front looks to -y, its left is +x, metres. The file comes out y up, looking along +z.

HOW A THING IS MADE
  1. shapes, each a Skin: s.p corners, s.f faces, s.c colour 0..1 as seen, s.a 1 lit .. 0 shines by itself, s.w how much the wind takes it (0..1), s.k its clump's own number
       blob(field, tris, col)  ball(c, r)  box((w, d, h), bevel)  loft(rings)  turn(profile)  pipe(points, radii)  horn(points, r)  slab(outline, thick)  blade(...)  gem(h, r)  crystals(...)
       leaf(...)  leaves(P, D, N, ...)  crown(...)  fronds(...)  petals(...)  mushroom(...)  rock(...)  plank(...)  tiles(...)  masonry(...)  cloth(net)  feather(...)  fur_on(...)  rune(...)  eye(...)
       s.move(rot(rx, ry, rz), (x, y, z)) turns and sets it (rot: radians, R(..) the same in degrees); mirror(s) is its twin on the other side; at(s, ...) moves, turns and scales in one call
  2. colour: s.paint(C('leaf')) one colour; dye(s, col, mask) over a part; ramp(s, [(height, col) ..]) along z; metal(s, 'gold') painted metal; streaks, spots
  3. out = finish(fuse([...]))        what a painter lays in last: light from above warm, shade below and in the corners violet, edges caught by the light, brush strokes. ALWAYS, and only once, last
  4. still(path, out)  or  still(path, {'body': out, 'lid': lid})      |  for what moves: rig.py
THE LOOK, IN SIX LINES
  Big soft shapes first, an outline one knows in black; exaggerate: thick is thicker, thin is thinner. Then a second size of forms, then a few small ones. 70 parts plain, 25 middle, 5 small.
  Saturated, luminous colour. Shade is never the same colour darker: it goes to violet and blue. Light goes to warm yellow. No grey, no black (darkest: ink, a deep violet), no brown mud.
  Two neighbouring colours and one opposite accent for each thing; something on many things glows (rune, crystal, eye, sap, lantern): s.a = .15 to .4, and its colour bright.
  Nothing symmetrical to the hair, nothing ruler-straight: taper, lean, bulge a little. Never a plain box or a plain cylinder.
  Chunky: straps, rims, horns, leaves, bricks are fewer and larger than in life. Thickness everywhere.
  It is seen from 6 to 20 m: what cannot be read there is left out."""
import math, os, sys
import numpy as np
from kit import *
from kit import Field, Skin, spline, lock as _lock
import kit
TAU = 2 * math.pi
def args(): return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def R(rx=0, ry=0, rz=0): return rot(math.radians(rx), math.radians(ry), math.radians(rz))
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def rng(seed): return np.random.RandomState(seed)
# ================================================================ colour
def _lin(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def _srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
_M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); _M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]); _M1i, _M2i = np.linalg.inv(_M1), np.linalg.inv(_M2)
def lab(c): return np.cbrt(_lin(c) @ _M1.T) @ _M2.T
def unlab(q):
    """back from lab; what no screen can show loses colour, not light"""
    q = np.asarray(q, float); o = (np.maximum(q @ _M2i.T, 0) ** 3) @ _M1i.T
    for k in (.9, .8, .7, .55, .4):
        bad = (o.max(-1) > 1.02) | (o.min(-1) < -.02)
        if not np.any(bad): break
        z = q * np.array([1, k, k]); z = np.where(z[..., :1] > 1, z * [0, 1, 1] + [1, 0, 0], z); o = np.where(bad[..., None], (np.maximum(z @ _M2i.T, 0) ** 3) @ _M1i.T, o)
    return _srgb(o)
def mix(a, b, t): t = np.asarray(t, float); t = t[..., None] if t.ndim else t; return unlab(lerp(lab(C(a)), lab(C(b)), t))
def tone(c, L=1.0, sat=1.0, hue=0.0):
    """lighter or darker (L times), more or less coloured, the hue turned so many degrees"""
    q = lab(C(c)); a = math.radians(hue); ca, sa = math.cos(a), math.sin(a); return unlab(np.stack([np.clip(q[..., 0] * L, 0, 1), (q[..., 1] * ca - q[..., 2] * sa) * sat, (q[..., 1] * sa + q[..., 2] * ca) * sat], -1))
SUN, DUSK = np.array([.96, .015, .075]), np.array([.34, .030, -.115])      # where light goes to and where shade goes to, in lab
def sunny(c, k=1.0): q = lab(C(c)); t = np.asarray(k, float); t = t[..., None] if t.ndim else t; o = q + (SUN - q) * [.30, .10, .30] * t; o[..., 0] = np.maximum(o[..., 0], q[..., 0]); return unlab(o)
def dusky(c, k=1.0): q = lab(C(c)); t = np.asarray(k, float); t = t[..., None] if t.ndim else t; return unlab(q + (DUSK - q) * [.50, .24, .24] * t)
PAL = dict(ink='#2a1f4a', night='#2b2d6b', cream='#fff3d6', white='#f6f3ff', bone='#f0dfba', 
    leaf='#5cc04a', leaf2='#8fd84f', leafdark='#2f8f57', pine='#2c8a78', moss='#86b93a', teal='#22b8a6', lime='#c4e84a', grass='#6ccb4c',
    pink='#ff8fc0', rose='#f0558f', red='#e8413f', coral='#ff7a5a', orange='#ff9a3c', amber='#ffb53a', yellow='#ffd84a', sky='#5cc0ff', blue='#3f7ff0', navy='#2f3f8f', turquoise='#2fd0c8', cyan='#6ff0ff', violet='#9a62ee', lilac='#c7a2ff', plum='#6d3a94', magenta='#e05adf',
    wood='#b9743f', darkwood='#7a4636', palewood='#e2b373', redwood='#a5503a', bark='#8a5c4c', barkviolet='#6c5078', birch='#f3ead9', leather='#ad6636', darkleather='#6e4038', rope='#dcb878', straw='#f2c95c', linen='#f0e2c0',
    stone='#b9b2c6', warmstone='#dcc6a8', whitestone='#f2ebe4', violetstone='#8f80b8', darkstone='#5d5686', sandstone='#eebd78', redrock='#d9804f', slate='#5f7396', snow='#eef6ff', ice='#a8e6ff', sand='#f6d793', mud='#7b5a56',
    steel='#b4c4dc', darksteel='#5f6f98', iron='#7c86a8', bronze='#dc9048', gold='#ffc33d', silver='#e2ebfa', brass='#e8b04a', copper='#e58157', verdigris='#4fbfa0', obsidian='#3b3168',
    skin='#f2b48c', skindark='#a8674a', skinpale='#ffd6b8', goblin='#86c24a', troll='#7f9cc8', fur='#c27a4a', slime='#6fe06a')
def C(c):
    """a colour by its name here, as '#rrggbb', or as three numbers"""
    return hx(PAL.get(c, c)) if isinstance(c, str) else np.asarray(c, float)
def dye(s, col, mask=1.0): m = np.broadcast_to(np.asarray(mask, float), (len(s.p),)); s.c = mix(s.c, np.broadcast_to(C(col), s.c.shape), np.clip(m, 0, 1)); return s
def ramp(s, stops, axis=2, wob=.0, freq=3.0):
    """colours along an axis: [(place in metres, colour) ...]"""
    x = s.p[:, axis] + (wob * 2 * (noise(s.p[:, 0] * freq + 3, s.p[:, 1] * freq, s.p[:, 2] * freq) - .5) if wob else 0); L = np.array([lab(C(c)) for _, c in stops]); z = [q for q, _ in stops]; s.c = unlab(np.stack([np.interp(x, z, L[:, i]) for i in range(3)], 1)); return s
def spots(s, col, seed=0, f=6.0, much=.5, soft=.08, mask=1.0): n = noise(s.p[:, 0] * f + seed * 7.1, s.p[:, 1] * f + 3, s.p[:, 2] * f); return dye(s, col, ss(1 - much - soft, 1 - much + soft, n) * mask)
def streaks(s, col, seed=0, axis=2, f=9.0, much=.4, soft=.12, k=.5): q = s.p.copy(); q[:, axis] *= .14; n = noise(q[:, 0] * f + seed * 5.3, q[:, 1] * f + 3, q[:, 2] * f); return dye(s, col, ss(1 - much - soft, 1 - much + soft, n) * k)
def glow(s, col=None, a=.25, mask=None):
    """shines by itself: a 0 fully, 1 not at all"""
    m = np.ones(len(s.p)) if mask is None else np.clip(mask, 0, 1)
    if col is not None: dye(s, col, m)
    s.a = np.minimum(s.a, 1 - m * (1 - a)); return s
METAL = dict(steel=('#4a5688', '#9fb2d4', '#dfeaff', '#ffffff'), silver=('#6f7fc0', '#c3d2f2', '#f2f8ff', '#ffffff'), iron=('#3b3f68', '#7480a6', '#aab6d6', '#e4ecff'), gold=('#a4502e', '#f2a52c', '#ffda5c', '#fffbd0'), bronze=('#7c3a3c', '#cf7f3e', '#f6b768', '#fff0c0'), copper=('#8a3a48', '#dd7450', '#ffb088', '#fff0dc'), brass=('#8a5030', '#dba23c', '#fbd974', '#fffbd8'),
    verdigris=('#275c72', '#3fae94', '#8fe6c4', '#eafff0'), obsidian=('#1f1a44', '#403672', '#7a68c0', '#d9ccff'), dark=('#25234e', '#4a4c7c', '#8088b8', '#d4dcff'), whitegold=('#8f7ab8', '#f0e2cc', '#fff8e4', '#ffffff'), greenbronze=('#2c4a50', '#6f9a5a', '#b8d488', '#fbffe0'), rosegold=('#93405c', '#ee9a84', '#ffcdb4', '#fff6ea'), navy=('#1d2560', '#34509c', '#6f95e0', '#dcecff'))
def metal(s, kind='steel', mask=None, sun=(-.35, -.55, .76), k=1.0):
    """metal as a painter does it: dark in the middle of the turn, a clear light above, light thrown back from below. Edges stay sharp: call it after the shape is whole and has its normals"""
    if s.n is None: s.normals()
    d, b, l, w = (lab(C(q)) for q in (METAL[kind] if isinstance(kind, str) else kind)); n = s.n; t = n @ unit(sun); q = np.stack([np.interp(t, [-1, -.55, -.15, .25, .62, .86, 1], [b[i] * .5 + d[i] * .5, d[i] * .75 + b[i] * .25, d[i], b[i], l[i], w[i], w[i]]) for i in range(3)], 1); c = unlab(q)
    s.c = c if mask is None else mix(s.c, c, np.clip(mask, 0, 1) * k); return s
# ================================================================ many into one, twins, places
def fuse(L):
    """one skin of many (lists in lists are fine); sharp edges and everything painted stay"""
    o = []
    def go(q):
        if q is None: return
        if isinstance(q, (list, tuple)): [go(z) for z in q]
        elif len(q.p): o.append(q)
    go(L); r = join(o); return r
def copy(s): o = Skin(s.p.copy(), s.f.copy()); o.c, o.a, o.w, o.k = s.c.copy(), s.a.copy(), s.w.copy(), s.k.copy(); o.n = None if s.n is None else s.n.copy(); return o
def mirror(s):
    """its twin on the other side (x turned round)"""
    o = copy(s); o.p = o.p * [-1, 1, 1]; o.f = o.f[:, ::-1]; o.n = None if o.n is None else o.n * [-1, 1, 1]; return o
def both(s): return fuse([s, mirror(s)])
def at(s, p=(0, 0, 0), r=(0, 0, 0), k=1.0):
    """a copy, scaled k (a number or three), turned r (degrees x, y, z), set at p"""
    o = copy(s); k = np.broadcast_to(np.asarray(k, float), 3); M = r if isinstance(r, np.ndarray) and r.shape == (3, 3) else R(*r); o.p = (o.p * k) @ M.T + np.asarray(p, float)
    if o.n is not None: o.n = unit((o.n / k) @ M.T)
    if np.prod(k) < 0: o.f = o.f[:, ::-1]
    return o
def bend(s, fn): s.p = np.asarray(fn(s.p.copy())); s.n = None; return s
def wobble(s, amt, f=2.0, seed=0):
    """nothing ruler-straight: corners pushed softly about, the same for corners at one place"""
    p = s.p; q = np.stack([noise(p[:, 0] * f + seed * 3.7 + i * 31, p[:, 1] * f + i * 7, p[:, 2] * f) - .5 for i in range(3)], 1); s.p = p + q * 2 * amt; s.n = None; return s
def aim(d, up=(0, 0, 1)):
    """the turn that lays z along d, with -y as near `up` turned away as may be: for things made standing (z up)"""
    z = unit(d); u = np.asarray(up, float); x = np.cross(-u, z) if abs(unit(u) @ z) < .98 else np.cross((0, 1, 0), z); x = unit(x) if np.linalg.norm(x) > 1e-6 else V(1, 0, 0); return np.stack([x, np.cross(z, x), z], 1)
def weld(s, e=1e-5):
    _, i, inv = np.unique(np.round(s.p / e).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[s.f]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; o = Skin(s.p[i], f); o.c, o.a, o.w, o.k = s.c[i], s.a[i], s.w[i], s.k[i]; return o
def crisp(s, angle=38):
    """edges sharper than `angle` degrees stay edges, the rest is round; large faces lead (so that a bevel looks like a bevel)"""
    _, wd = np.unique(np.round(s.p / 1e-5).astype(np.int64), axis=0, return_inverse=True); wd = wd.ravel(); P = s.p[s.f]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fu = unit(fn); cv = wd[s.f].ravel(); cf = np.repeat(np.arange(len(s.f)), 3); o = np.argsort(cv, kind='stable'); cnt = np.bincount(cv); st = np.concatenate([[0], np.cumsum(cnt)[:-1]]); m = cnt[cv[o]]
    i = np.repeat(np.arange(len(o)), m); j = np.arange(len(i)) - np.repeat(np.cumsum(m) - m, m) + np.repeat(st[cv[o]], m); fi, fj = cf[o][i], cf[o][j]; ok = (fu[fi] * fu[fj]).sum(1) > math.cos(math.radians(angle)); N = np.stack([np.bincount(i[ok], fn[fj[ok], k], len(o)) for k in range(3)], 1); N = unit(N); Nc = np.zeros_like(N); Nc[o] = N
    key = np.concatenate([s.f.ravel()[:, None], np.round(Nc * 40).astype(int)], 1); _, u, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = s.f.ravel()[u]; q = Skin(s.p[v], inv.ravel().reshape(-1, 3)); q.c, q.a, q.w, q.k, q.n = s.c[v], s.a[v], s.w[v], s.k[v], Nc[u]; return q
def subdivide(s, n=1):
    """every face in four: more corners for the paint to lie on"""
    for _ in range(n):
        e = np.sort(np.concatenate([s.f[:, [0, 1]], s.f[:, [1, 2]], s.f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel() + len(s.p); m = len(s.f); ab, bc, ca = inv[:m], inv[m:2 * m], inv[2 * m:]; a, b, c = s.f.T; mid = lambda q: np.concatenate([q, (q[u[:, 0]] + q[u[:, 1]]) / 2]); o = Skin(mid(s.p), np.concatenate([np.stack(t, 1) for t in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca))])); o.c, o.a, o.w, o.k = mid(s.c), mid(s.a), mid(s.w), mid(s.k); s = o
    return s
# ================================================================ shapes
def paint_(s, col): s.paint(C(col)); return s
def blob(f, tris, col='stone', smooth=0): 
    """a field (kit.Field) taken off as one soft skin"""
    if smooth: f.smooth(smooth)
    s = f.mesh(tris); s.relax(1, .3); return paint_(s, col)
def ball(c, r, col='stone', n=12, m=8, rough=0.0, seed=0):
    """a round thing, r a number or three; rough: how lumpy (0 to .3)"""
    c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), 3); p = [V(0, 0, 1)] + [V(math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)) for t in np.arange(1, m) / m * math.pi for a in np.arange(n) / n * TAU] + [V(0, 0, -1)]; p = np.array(p); L = len(p) - 1; f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    for i in range(m - 2):
        for k in range(n): a, b = 1 + i * n + k, 1 + i * n + (k + 1) % n; f += [(a, a + n, b + n), (a, b + n, b)]
    f += [(L, 1 + (m - 2) * n + (k + 1) % n, 1 + (m - 2) * n + k) for k in range(n)]; q = p * (1 + (noise(p[:, 0] * 1.7 + seed * 3.3, p[:, 1] * 1.7, p[:, 2] * 1.7) - .5) * 2 * rough)[:, None]; return paint_(Skin(q * r + c, f), col)
def box(size, bevel=.02, col='stone', cuts=(1, 1, 1), at_=(0, 0, 0), top=1.0, belly=0.0):
    """a block with its edges taken off, its middle at at_; cuts: how often it is divided along x, y, z (more corners for paint and for wobble); top: how wide its upper end is against the lower; belly: how far its sides swell"""
    h = np.asarray(size, float) / 2; b = min(bevel, *(h * .9)); P, Fc = [], []
    def grid(o, u, v, nu, nv):
        n0 = sum(len(q) for q in P); a = np.linspace(0, 1, nu + 1); c = np.linspace(0, 1, nv + 1); A, B = np.meshgrid(a, c, indexing='ij'); P.append((o + A[..., None] * u + B[..., None] * v).reshape(-1, 3)); w = nv + 1; i, k = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); q = (i * w + k).ravel() + n0; Fc.append(np.concatenate([np.stack([q, q + w, q + w + 1], 1), np.stack([q, q + w + 1, q + 1], 1)]))
    E = np.eye(3); I = h - b
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg in (1, -1): grid(sg * h[ax] * E[ax] - I[u] * E[u] * (1 if sg > 0 else -1) - I[v] * E[v], E[u] * 2 * I[u] * (1 if sg > 0 else -1), E[v] * 2 * I[v], cuts[u], cuts[v])
        for su in (1, -1):
            for sv in (1, -1):      # the edge along ax between the faces su of u and sv of v
                a0 = su * h[u] * E[u] + sv * I[v] * E[v]; a1 = su * I[u] * E[u] + sv * h[v] * E[v]; g = 1 if su * sv > 0 else -1; o = (a0 if g > 0 else a1) - I[ax] * E[ax]; grid(o, (a1 - a0) * g, 2 * I[ax] * E[ax], 1, cuts[ax])
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1): q = np.array([sx, sy, sz]) * I; n0 = sum(len(z) for z in P); t = [q + E[i] * b * (sx, sy, sz)[i] for i in range(3)]; P.append(np.array(t)); Fc.append(np.array([[n0, n0 + 1, n0 + 2] if sx * sy * sz > 0 else [n0, n0 + 2, n0 + 1]]))
    s = weld(Skin(np.concatenate(P), np.concatenate(Fc)), 1e-6)
    if top != 1.0 or belly: t = (s.p[:, 2] + h[2]) / (2 * h[2]); k = lerp(1, top, t) * (1 + belly * 4 * t * (1 - t)); s.p[:, :2] *= k[:, None]
    s.p = s.p + np.asarray(at_, float); return paint_(s, col)
def loft(rings, col='stone', caps=(True, True), closed=True):
    """rings [m, n, 3] of points skinned one to the next, their ends shut flat (a cap may also be a point (x, y, z): a tip); rings run against the clock seen from the end they go to"""
    Q = np.asarray(rings, float); m, n = Q.shape[:2]; k1 = n if closed else n - 1; i, k = np.meshgrid(np.arange(m - 1), np.arange(k1), indexing='ij'); a, b = (i * n + k).ravel(), (i * n + (k + 1) % n).ravel(); f = [np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1)]; p = [Q.reshape(-1, 3)]; N = m * n
    if closed:
        for e, r0 in ((0, 0), (1, (m - 1) * n)):
            flat = isinstance(caps[e], (bool, np.bool_))
            if caps[e] is None or flat and not caps[e]: continue
            tip = Q[-1 if e else 0].mean(0) if flat else np.asarray(caps[e], float); p.append(tip[None]); q = np.arange(n); z = (q + 1) % n; f.append(np.stack([q + r0, z + r0, q * 0 + N], 1) if e else np.stack([z + r0, q + r0, q * 0 + N], 1)); N += 1
    return paint_(Skin(np.concatenate(p), np.concatenate(f)), col)
def turn(profile, n=16, col='stone', sq=(1, 1), bump=None):
    """turned about z: [(radius, height) ..] from below upward (and down again inside, for a hollow thing); bump(angle, height): radius times 1 + that"""
    P = np.asarray(profile, float); A = np.arange(n) / n * TAU; q = np.array([np.stack([np.cos(A) * r * (1 + (bump(A, z) if bump else 0)) * sq[0], np.sin(A) * r * (1 + (bump(A, z) if bump else 0)) * sq[1], A * 0 + z], 1) for r, z in np.maximum(P, [1e-4, -1e9])]); return loft(q, col, (P[0, 0] > .002, P[-1, 0] > .002))
def pipe(P, r, n=8, seg=None, col='wood', flat=None, up=(0, 0, 1), twist=0.0, ends=('round', 'round'), bump=None):
    """something bent and round along the points P (smoothed), r its radius at each point (or one number); flat: how thin across `up` (1 round); ends: 'round', 'tip', 'flat' or None (open); bump(t, angle): radius times 1 + that"""
    P = np.asarray(P, float); r = np.atleast_1d(np.asarray(r, float)); seg = seg or max(2, (len(P) - 1) * 3); T = np.linspace(0, 1, seg + 1); T = T if len(P) > 2 or len(r) > 2 else T; Q = np.array([spline(P, u) for u in T]) if len(P) > 2 else P[0] + (P[1] - P[0]) * T[:, None]; rr = np.interp(T, np.linspace(0, 1, len(r)), r); D = unit(np.gradient(Q, axis=0)); u = np.asarray(up, float); u = u - D[0] * (u @ D[0]); u = unit(u) if np.linalg.norm(u) > .05 else unit(np.cross(D[0], (.31, .9, .2))); A = np.arange(n) / n * TAU; rings, fl = [], np.interp(T, np.linspace(0, 1, len(np.atleast_1d(flat if flat is not None else 1))), np.atleast_1d(flat if flat is not None else 1))
    for i in range(seg + 1):
        u = unit(u - D[i] * (u @ D[i])); w = np.cross(u, D[i]); a = A + math.radians(twist) * T[i]; q = rr[i] * (1 + (bump(T[i], a) if bump else 0)); rings.append(Q[i] + w * (np.cos(a) * q)[:, None] + u * (np.sin(a) * q * fl[i])[:, None])
    c = []
    for e, i in ((0, 0), (1, -1)):
        s = -1 if e == 0 else 1
        if ends[e] == 'round':
            ring = rings[i]; mid = Q[i]; add = [mid + (ring - mid) * k + D[i] * s * rr[i] * z for k, z in ((.76, .38),)]; rings = (add[::-1] + rings) if e == 0 else rings + add; c.append(mid + D[i] * s * rr[i] * .56)
        elif ends[e] == 'tip': c.append(Q[i] + D[i] * s * max(rr[i] * 1.5, 1e-3))
        else: c.append(True if ends[e] == 'flat' else False)
    return loft(np.array(rings), col, c)
def horn(P, r, n=7, col='bone', seg=None, tip=.03, ridges=0, flat=None, up=(0, 0, 1), power=.8):
    """a horn, claw, spike, thorn, tooth: thick at the first point, sharp at the last; ridges: rings round it"""
    m = seg or max(5, len(P) * 3); T = np.linspace(0, 1, 9); s = pipe(P, r * np.maximum((1 - T) ** power, tip), n, m, col, flat, up, ends=('flat', 'tip'), bump=(lambda t, a: .16 * (abs(math.sin(t * ridges * math.pi)) - .5) * (1 - t)) if ridges else None); return s
def inset(o, d):
    """an outline [n, 2] (against the clock) drawn in by d"""
    a, b, c = np.roll(o, 1, 0), o, np.roll(o, -1, 0); e1, e2 = unit(b - a), unit(c - b); n1, n2 = np.stack([-e1[:, 1], e1[:, 0]], 1), np.stack([-e2[:, 1], e2[:, 0]], 1); m = n1 + n2; k = np.clip(1 / np.maximum((unit(m) * n1).sum(1), .35), 0, 2.6); return b + unit(m) * (d * k)[:, None]
def slab(outline, thick, bevel=.01, col='stone', bulge=0.0, back=True, detail=0):
    """a flat shape cut out of a plate: outline [(x, z) ..] against the clock seen from the front (-y); thick along y, its middle at y 0; bulge: its face swells by so much in the middle. For plates, shields, signs, wings, letters"""
    from mathutils.geometry import tessellate_polygon
    o = np.asarray(outline, float); area = (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum(); o = o if area > 0 else o[::-1]; n = len(o); i = inset(o, bevel); h = thick / 2; P = lambda q, y: np.stack([q[:, 0], np.broadcast_to(y, (len(q),)), q[:, 1]], 1); T = tessellate_polygon([[Vector((x, z, 0)) for x, z in i]]); T = np.array([t if np.cross(i[t[1]] - i[t[0]], i[t[2]] - i[t[0]]) > 0 else t[::-1] for t in T]); k = np.arange(n); k2 = (k + 1) % n
    p = np.concatenate([P(i, -h), P(o, -h + bevel), P(o, h - bevel), P(i, h)]); f = [T, T[:, ::-1] + 3 * n]
    for a in range(3): x, y = k + a * n, k2 + a * n; f += [np.stack([x, x + n, y + n], 1), np.stack([x, y + n, y], 1)]
    s = Skin(p, np.concatenate(f)); s = paint_(s, col)
    if detail: s = subdivide(s, detail)
    if bulge: c = o.mean(0); q = s.p[:, [0, 2]] - c; ext = np.abs(o - c).max(0); w = np.clip(1 - ((q / ext) ** 2).sum(1), 0, 1); s.p[:, 1] += np.where(s.p[:, 1] < 0, -1, 1 if back else 0) * w * bulge
    return s
def blade(rows, col=None, sharp=.12, steel='steel', fuller=0.0, edge=None):
    """a blade standing along z: rows [(z, left x, right x, half thickness)], the last its point; sharp: how broad the ground edge is (part of the width); fuller: how deep the groove down its middle (part of the thickness)"""
    ring = []
    for z, a, b, t in rows: w = b - a; m = (a + b) / 2; e = min(sharp * max(w, 1e-4), .45 * max(w, 1e-4)); g = t * (1 - fuller); xs = [(b, 0), (b - e, t), (m + w * .10, t * (1 - fuller * .15)), (m, g), (m - w * .10, t * (1 - fuller * .15)), (a + e, t), (a, 0), (a + e, -t), (m - w * .10, -t * (1 - fuller * .15)), (m, -g), (m + w * .10, -t * (1 - fuller * .15)), (b - e, -t)]; ring.append([(x, y, z) for x, y in xs])
    s = crisp(loft(np.array(ring), 'steel'), 24)
    if col is None: metal(s, steel)
    else: paint_(s, col)
    return s
def ringed(outlines, col='stone', caps=(True, True)):
    """a thing from outlines at heights: [(z, [(x, y) ..])], all with the same number of points against the clock seen from above"""
    return loft(np.array([[(x, y, z) for x, y in o] for z, o in outlines]), col, caps)
def oval(w, d, n=16, k=2.0, turn_=0.0, c=(0, 0)):
    """an outline: k 2 an ellipse, 4 a box with round corners, 1.3 nearly a lozenge"""
    a = np.arange(n) / n * TAU + turn_; x, y = np.cos(a), np.sin(a); return np.stack([np.sign(x) * np.abs(x) ** (2 / k) * w / 2 + c[0], np.sign(y) * np.abs(y) ** (2 / k) * d / 2 + c[1]], 1)
# ---------------------------------------------------------------- crystals
def gem(h, r, n=6, col='violet', tip=.34, base=.72, lean=(0, 0), seed=0, core=.35, a=.42, foot=0.0):
    """a crystal standing on z 0: flat faces, a sharp skew tip, light gathering within; a: how much it shines (0 most); foot: how far it goes on below"""
    g = rng(seed); A = (np.arange(n) + g.uniform(-.13, .13, n)) / n * TAU; q = np.stack([np.cos(A), np.sin(A)], 1) * g.uniform(.86, 1.1, n)[:, None] * r; tz = h * (1 - tip); top = V(g.uniform(-.25, .25) * r + lean[0] * h, g.uniform(-.25, .25) * r + lean[1] * h, h); ring = []
    for z, k in ((-foot, base), (h * .28, .98), (tz, 1.0)): ring.append(np.concatenate([q * k + np.array(lean) * max(z, 0), np.full((n, 1), z)], 1))
    ring[2][:, 2] += g.uniform(-.10, .10, n) * h * tip; s = loft(np.array(ring), col, (False, top)); s = subdivide(s, 1).facet(); s.normals(); fn = s.n[::3]; key = np.round(fn * 6); v = noise(key[:, 0] * 2.7 + seed, key[:, 1] * 3.1, key[:, 2] * 3.7); t = np.repeat(v, 3); z = np.clip(s.p[:, 2] / h, 0, 1)
    c = C(col); lo, hi = tone(c, .66, 1.15, -14), tone(c, 1.20, .84, 14); L = np.clip(.18 + .62 * z + (t - .5) * .7 + core * np.exp(-((z - .25) / .22) ** 2) * .5, 0, 1); s.c = np.where(L[:, None] < .5, mix(np.broadcast_to(lo, s.p.shape), np.broadcast_to(c, s.p.shape), np.clip(L * 2, 0, 1)), mix(np.broadcast_to(c, s.p.shape), np.broadcast_to(hi, s.p.shape), np.clip(L * 2 - 1, 0, 1))); s.a = np.clip(a + (1 - L) * .35, 0, 1); return s
def crystals(n, h, r, col='violet', spread=.5, seed=0, sides=6, a=.42, foot=.1, cols=None):
    """a cluster: one great, some middle, small ones leaning outward round it"""
    g = rng(seed); L = []
    for i in range(n): u = i / max(1, n - 1); k = (1 - u) ** .8 * .82 + .18; t = i * 2.4 + g.uniform(-.4, .4); d = spread * h * (u ** .7) * .5; tilt = u * 38 * g.uniform(.6, 1.2); s = gem(h * k * g.uniform(.85, 1.1), r * (k * .8 + .2), sides, (cols[i % len(cols)] if cols else col), seed=seed * 31 + i, a=a, foot=foot * (1 + u)); L.append(at(s, (math.cos(t) * d, math.sin(t) * d, 0), aim((math.cos(t) * math.sin(math.radians(tilt)), math.sin(t) * math.sin(math.radians(tilt)), math.cos(math.radians(tilt))))))
    return fuse(L)
# ---------------------------------------------------------------- growing things
def leaf(L, W, col='leaf', bend_=.25, fold=.25, n=5, tip=None, wide=.42, sway=1.0, thick=0.0):
    """one great leaf or petal lying along -y from the nought, its face up; bend_: how far its tip droops (part of L); wide: where it is broadest; tip: the colour of its end"""
    wide = min(wide, .97)
    T = np.linspace(0, 1, n + 1); w = np.where(T < wide, np.sin(T / wide * math.pi / 2) ** .8, np.clip(np.cos((T - wide) / (1 - wide) * math.pi / 2), 0, 1) ** .75) * W / 2; w[0] = max(w[0], W * .06); p = []
    for t, q in zip(T, w): z = L * bend_ * (math.sin(t * math.pi) * .35 - t * t); p += [(-q, -L * t, z + q * fold * 2), (0, -L * t, z), (q, -L * t, z + q * fold * 2)]
    f = []
    for i in range(n): a = i * 3; f += [(a, a + 3, a + 4), (a, a + 4, a + 1), (a + 1, a + 4, a + 5), (a + 1, a + 5, a + 2)]
    s = paint_(Skin(np.array(p), f), col); s.f = s.f[:, ::-1] if s.normals()[:, 2].mean() < 0 else s.f; s.n = None; t = np.repeat(T, 3); mid = np.tile([0, 1, 0], n + 1); s.c = mix(s.c, np.broadcast_to(sunny(C(col), .8), s.c.shape), mid * .5)
    if tip is not None: dye(s, tip, ss(.35, 1, t))
    s.w = t * sway
    if thick: b = copy(s); b.p = b.p - s.normals() * thick; b.f = b.f[:, ::-1]; b.n = None; s.n = None; s = fuse([s, b])
    return s
def leaves(P, D, N, wid, ln, col, tip=None, sway=1.0, fold=.22, seed=0, round_=False, k=None):
    """thousands of leaves at once: at P, pointing along D, lit as if they faced N (give the crown's own outward way: then a tree is one soft form); col one colour or one a leaf; round_: six corners, not four"""
    P, D, N = (np.atleast_2d(np.asarray(q, float)) for q in (P, D, N)); n = len(P); D = unit(np.broadcast_to(D, P.shape)); N = unit(np.broadcast_to(N, P.shape)); X = np.cross(D, N); bad = np.linalg.norm(X, axis=1) < .1; X[bad] = np.cross(D[bad], unit(N[bad] + [.3, .5, .2])); X = unit(X); U = np.cross(X, D); wid, ln = (np.broadcast_to(np.asarray(q, float), (n,))[:, None] for q in (wid, ln)); g = rng(seed)
    sh = ((0, 0), (.30, .42), (.70, .36), (1, 0), (.70, -.36), (.30, -.42)) if round_ else ((0, 0), (.45, .5), (1, 0), (.45, -.5)); p = np.stack([P + D * ln * u + X * wid * v + U * wid * abs(v) * fold for u, v in sh], 1).reshape(-1, 3); m = len(sh); F0 = np.array([(0, i, i + 1) for i in range(1, m - 1)]); s = Skin(p, (np.arange(n)[:, None, None] * m + F0[None]).reshape(-1, 3)); s.n = np.repeat(N, m, 0); c = np.broadcast_to(C(col), (n, 3)); s.c = np.repeat(c, m, 0).copy(); t = np.tile([q[0] for q in sh], n); tc = np.repeat(sunny(c, .7) if tip is None else np.broadcast_to(C(tip), (n, 3)), m, 0); s.c = mix(s.c, tc, ss(.2, 1, t) * .8); s.w = np.full(len(p), float(sway)) * (.6 + .4 * t); s.k = np.repeat(g.rand(n) if k is None else np.broadcast_to(k, (n,)), m); s.leaf = True; return s
def on_ball(n, seed=0, low=-1.0):
    """n points spread evenly over a ball, those above height `low`"""
    i = np.arange(n * 3) + .5; z = 1 - 2 * i / (n * 3); a = i * 2.39996 + seed; p = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1); p = p[p[:, 2] > low]; return p[rng(seed).choice(len(p), min(n, len(p)), False)]
def crown(puffs, cols=('leafdark', 'leaf', 'leaf2'), n=700, size=.55, seed=0, low=-.55, droop=.25, sway=.7, aspect=.62, heart=.80, blossom=None, share=.0, sides=9, clump=1.0, round_=True):
    """a tree's crown: puffs [(x, y, z, r) or (x, y, z, rx, ry, rz)], each a dark soft heart with leaves laid over it like brush strokes. cols: deep, middle, light. blossom: a second colour for `share` of the leaves; n leaves in all, `size` metres long"""
    g = rng(seed); L = []; Q = [np.array([*q, q[3], q[3]] if len(q) == 4 else q, float) for q in puffs]; cen = np.mean([q[:3] for q in Q], 0); zs = [q[2] - q[5] for q in Q] + [q[2] + q[5] for q in Q]; z0, z1 = min(zs), max(zs); A = np.array([(q[3] * q[4] + q[4] * q[5] + q[3] * q[5]) for q in Q]); cnt = np.maximum(8, (A / A.sum() * n).astype(int)); dk, md, lt = (C(c) for c in cols)
    inside = lambda p, skip: np.any([((((p - q[:3]) / (q[3:6] * .86)) ** 2).sum(1) < 1) for j, q in enumerate(Q) if j != skip], 0) if len(Q) > 1 else np.zeros(len(p), bool)
    for i, q in enumerate(Q):
        h = ball(q[:3], q[3:6] * heart, dk, sides, max(5, sides * 2 // 3), .16, seed + i); h.w[:] = sway * .5; h.k[:] = i / len(Q); t = np.clip((h.p[:, 2] - z0) / (z1 - z0), 0, 1); h.c = mix(np.broadcast_to(dusky(dk, .55), h.p.shape), np.broadcast_to(dk, h.p.shape), t); L.append(h)
        d = on_ball(cnt[i], seed + i * 7, low); d = unit(d + g.normal(0, .10, d.shape)); p = q[:3] + d * q[3:6] * g.uniform(heart * .97, 1.0, (len(d), 1)); ok = ~inside(p, i); d, p = d[ok], p[ok]
        if not len(d): continue
        side = unit(np.cross(d, g.normal(size=d.shape))); D = unit(side * .9 + d * .30 - [0, 0, droop]); out = unit(d * .7 + unit(p - cen) * .5 + [0, 0, .15]); t = np.clip((p[:, 2] - z0) / (z1 - z0) * .45 + .62 * ss(-.6, .95, d[:, 2]) - .06 + g.normal(0, .08, len(p)), 0, 1); c = np.where((t < .5)[:, None], mix(np.broadcast_to(dk, d.shape), np.broadcast_to(md, d.shape), t * 2), mix(np.broadcast_to(md, d.shape), np.broadcast_to(lt, d.shape), t * 2 - 1))
        if blossom is not None and share: b = g.rand(len(p)) < share; c[b] = tone(np.broadcast_to(C(blossom), d.shape), 1, 1)[b]
        ln = size * g.uniform(.75, 1.25, len(p)); L.append(leaves(p - D * ln[:, None] * .45, D, out, ln * aspect, ln, c, sway=sway, seed=seed + i, k=np.clip(i / len(Q) + g.uniform(-.05, .05, len(p)), 0, 1), round_=round_))
    return fuse(L)
def trunk(P, r, n=9, col='bark', seed=0, seg=None, flare=1.9, lobes=5, twist=40, gnarl=.10, light=None, sink=.4):
    """a storybook trunk along P: a broad foot with root lobes, a twist in the bark, streaks of light; it goes `sink` below its first point"""
    P = np.asarray(P, float); P = np.concatenate([[P[0] - [0, 0, sink]], P]) if sink else P; r = np.concatenate([[r[0]], r]) if sink else np.asarray(r); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); g = rng(seed); ph = g.uniform(0, 6)
    def bump(t, a): h = max(0, t * L - sink) / max(r[0], 1e-6); k = math.exp(-h / 1.5); return (flare - 1) * k * (.55 + .45 * np.cos(a * lobes + ph)) + gnarl * (noise(np.cos(a) * 1.6 + seed, np.sin(a) * 1.6, t * L / max(r[0], .02) * .35) - .5) * 2 + gnarl * .6 * np.cos(a * lobes + ph + t * 3)
    s = pipe(P, r, n, seg or max(6, int(len(P) * 2.5)), col, twist=twist, ends=(None, 'round'), bump=bump); c = C(col); streaks(s, light or sunny(c, 1.0), seed, 2, 5 / max(r[0], .05) * .35, .38, .12, .7); streaks(s, dusky(c, .8), seed + 9, 2, 5 / max(r[0], .05) * .35, .35, .12, .7); s.w = np.zeros(len(s.p)); return s
def branch(a, d, l, r, col='bark', up=.35, seed=0, n=6, sway=.15):
    g = rng(seed); d = unit(d); s_ = unit(np.cross(d, g.normal(size=3))); a = np.asarray(a, float); P = [a, a + d * l * .4 + s_ * l * .06, a + d * l * .75 + V(0, 0, up * l * .3) - s_ * l * .04, a + d * l + V(0, 0, up * l * .75)]; s = pipe(P, [r, r * .7, r * .5, r * .28], n, 7, col, ends=(None, 'round')); streaks(s, sunny(C(col)), seed, 2, 6, .35, .1, .5); s.w = np.linspace(0, 1, len(s.p)) * sway; s.tip = P[-1]; return s
def tufts(P, n, h, w, cols=('leafdark', 'leaf2'), lean=.5, seed=0, spread=.2, seg=3, curl=.5, sway=1.0):
    """grass, reeds, long leaves: blades rising from the points P (or one point), root dark, tip light"""
    g = rng(seed); P = np.atleast_2d(np.asarray(P, float)); L = []; lo, hi = lab(C(cols[0])), lab(C(cols[1]))
    for i in range(n):
        b = P[g.randint(len(P))] + V(g.normal() * spread, g.normal() * spread, 0) * .6; a = g.uniform(0, TAU); k = g.uniform(.65, 1.15); d = V(math.cos(a), math.sin(a), 0) * lean * g.uniform(.3, 1.2) * h * k; x = V(-math.sin(a), math.cos(a), 0) * w * k / 2; T = np.linspace(0, 1, seg + 1); p = []
        for t in T: q = b + d * (t ** (1 + curl)) + V(0, 0, h * k * (t - .28 * curl * t * t)); ww = (1 - t ** 2.2) * (.55 + .45 * min(1, t * 4)); p += [q - x * ww, q + x * ww] if t < 1 else [q]
        f = []
        for j in range(seg - 1): z = j * 2; f += [(z, z + 1, z + 3), (z, z + 3, z + 2)]
        z = (seg - 1) * 2; f.append((z, z + 1, z + 2)); s = Skin(np.array(p), f); t = np.array([q for q in T[:-1] for _ in (0, 1)] + [1.0]); s.c = unlab(lo + (hi - lo) * (t * g.uniform(.8, 1.1))[:, None]); s.n = unit(np.tile(V(0, 0, 1.0), (len(p), 1)) + d * .5 / max(h, 1e-6)); s.w = t ** 1.5 * sway; s.k[:] = g.rand(); s.leaf = True; L.append(s)
    return fuse(L)
def petals(n, L, W, col='pink', cup=35, heart='yellow', tip=None, hr=.28, layers=1, bend_=.2, seed=0, a=1.0, sway=1.0):
    """a flower's head looking up, at the nought: cup: how far the petals stand up (0 flat, 90 a bell); a: under 1 it glows"""
    g = rng(seed); o = []
    for j in range(layers):
        for i in range(n): k = 1 - .25 * j; o.append(at(leaf(L * k * g.uniform(.92, 1.08), W * k, C(col) if j % 2 == 0 else sunny(C(col), .5), bend_, .18, 3, tip, .6, sway), tuple(aim_flat((i + j * .5) / n * 360, 0) @ V(0, -L * hr * .55, .02 * L * j)), aim_flat((i + j * .5) / n * 360 + g.uniform(-6, 6), cup + 14 * j)))
    b = ball((0, 0, L * hr * (.30 + .5 * math.sin(math.radians(cup)))), (L * hr, L * hr, L * hr * .7), heart, 7, 5); b.w[:] = sway; s = fuse(o + [b]); 
    if a < 1: s.a[:] = a
    return s
def flower(h, head, lean=.25, tilt=28, yaw=0, col='leafdark', r=.010, leaves_=2, seed=0, sway=1.0):
    """a flower on its stem, h high: head (from petals) tilted `tilt` degrees toward where it leans, so that one sees into it from a man's height; a few long leaves at its foot"""
    g = rng(seed); t = V(0, -lean * h, h); o = [stem([(0, 0, -.05), (0, -lean * h * .15, h * .55), t], r, col, sway), at(head, t, R(tilt, 0, 0))]
    for i in range(leaves_): o.append(at(leaf(h * g.uniform(.45, .7), h * .13, col, .55, .3, 3, 'leaf', .4, sway * .6), (0, 0, 0), aim_flat(g.uniform(0, 360), g.uniform(48, 68))))
    return at(fuse(o), (0, 0, 0), (0, 0, yaw))
def canopy(w, h, kind='round', seed=0, n=None, z=0.0):
    """where a crown's puffs lie, for crown(): w wide, h high, its foot at height z. round (an oak's broad cloud), tall (a poplar), dome (flat below, an umbrella), layers (shelves of cloud with air between), heart"""
    g = rng(seed); o = []; r = w / 2
    if kind == 'tall':
        n = n or 6
        for i in range(n): u = i / (n - 1); k = r * (.62 + .38 * math.sin(math.pi * min(1, u * .9 + .22))) * (1 - .45 * u ** 2); a = g.uniform(0, TAU); o.append((math.cos(a) * r * .18, math.sin(a) * r * .18, z + k * .9 + u * (h - k * 1.7), k, k, max(k, h / n * .8)))
    elif kind == 'layers':
        n = n or 4
        for i in range(n):
            u = i / (n - 1); a = i * 2.3 + g.uniform(-.3, .3); d = r * .48 * (1 - u * .8)
            o.append((math.cos(a) * d, math.sin(a) * d, z + h * (.14 + .74 * u), r * (.66 - .22 * u), r * (.66 - .22 * u), h * .15)); o.append((math.cos(a + 1.2) * d * 1.35, math.sin(a + 1.2) * d * 1.35, z + h * (.10 + .74 * u), r * .38, r * .38, h * .11))
    else:
        n = n or 8; flat = {'round': .52, 'dome': .36, 'heart': .55}[kind]; o.append((0, 0, z + h * .56, r * .66, r * .64, h * .44))
        for i in range(n): a = i / n * TAU + g.uniform(-.25, .25); k = r * g.uniform(.36, .48); zz = {'round': g.uniform(.26, .62), 'dome': g.uniform(.24, .36), 'heart': g.uniform(.35, .65)}[kind]; o.append((math.cos(a) * (r - k * .9), math.sin(a) * (r - k * .9), z + h * zz, k, k, min(k, h * flat * .6)))
        for i in range(max(2, n // 3)): a = i * 2.2 + g.uniform(0, 1); o.append((math.cos(a) * r * .36, math.sin(a) * r * .36, z + h * g.uniform(.72, .82), r * .40, r * .40, h * .20))
    return o
def aim_flat(yaw, up): return R(0, 0, yaw) @ R(-up, 0, 0)
def stem(P, r=.012, col='leafdark', sway=.8): s = pipe(P, [r, r * .7], 4, 4, col, ends=(None, None)); z = s.p[:, 2]; s.w = np.clip((z - z.min()) / max(1e-6, np.ptp(z)), 0, 1) * sway; return s
def mushroom(h, r, cap='red', col='cream', dots='white', n=12, lean=(0, 0), seed=0, a=1.0, tall=.62, under=None, droop=.25):
    """h high, its cap r wide each way; a under 1: the cap and what is under it glow"""
    g = rng(seed); top = V(lean[0] * h, lean[1] * h, h * (1 - tall * r / h * .6)); st = pipe([(0, 0, -.06 * h), (lean[0] * h * .2, lean[1] * h * .2, h * .35), top], [r * .30, r * .19, r * .22], max(6, n // 2), 6, col, ends=(None, None)); ramp(st, [(0, dusky(C(col), .7)), (h * .6, C(col))]); H = r * tall
    prof = [(r * .20, -H * .02), (r * .62, -H * .14), (r * .98, -H * droop), (r * 1.03, -H * droop + H * .14), (r * .93, H * .30), (r * .66, H * .66), (r * .32, H * .90), (0, H * .97)]; c = turn(prof, n, cap, bump=lambda A, z: .04 * np.sin(A * 3 + seed) + .03 * np.sin(A * 5 + seed * 2)); z = c.p[:, 2]; ins = np.arange(len(c.p)) < n * 2; dye(c, sunny(C(cap), 1), ss(H * .3, H, z) * .6 * ~ins); dye(c, tone(C(cap), .8, 1.1, -12), ss(H * .25, -H * .2, z) * .7 * ~ins); dye(c, under or col, ins.astype(float))
    if a < 1: c.a = np.where(ins, a * .7, a)
    L = [c]
    if dots is not None:
        m_ = max(5, n // 2)
        for i in range(m_): b = i * 2.4 + g.uniform(-.35, .35); q = ((i + .6) / m_) ** .6 * .86; rr = r * .93 * math.sqrt(max(0, 1 - (1 - q) ** 2)) if 0 else r * lerp(.25, .92, q); zz = H * np.interp(rr / r, [0, .32, .66, .93], [.97, .90, .66, .30]); d = ball((0, 0, 0), (r * .12, r * .12, r * .05), dots, 6, 4); nn = unit((math.cos(b) * rr * .9, math.sin(b) * rr * .9, r * .75)); L.append(at(d, (math.cos(b) * rr, math.sin(b) * rr, zz), aim(nn), g.uniform(.6, 1.25)))
    s = at(fuse(L), top, R(math.degrees(-lean[1] * 1.2), math.degrees(lean[0] * 1.2), 0)); return fuse([st, s])
# ---------------------------------------------------------------- stone, wood, tiles, cloth
def rock(size, seed=0, col='stone', tris=500, cuts=11, soft=.10, moss=None, much=.4, sink=.3, vox=None, light=None, edge=46):
    """a stone hewn by broad planes with soft edges, its size (w, d, h); it goes `sink` of its height into the ground; moss: a colour that lies on what looks up"""
    g = rng(seed); h = np.asarray(size, float) / 2; vx = vox or max(h) / 17; lo, hi = -h * 1.25 - vx * 3, h * 1.25 + vx * 3; f = Field(lo, hi, vx); f.ell((0, 0, 0), h * 1.12); X, Y, Z = f.grid()[1:]; D = on_ball(cuts, seed); D = unit(D + g.normal(0, .18, D.shape)); k = soft * h.min()
    for d in D: e = 1 / math.sqrt(((d / h) ** 2).sum()) if False else math.sqrt(((d * h) ** 2).sum()); pl = X * d[0] + Y * d[1] + Z * d[2] - e * g.uniform(.68, .94); f.d = -smin(-f.d, -pl, k).astype(f.d.dtype) if k > 0 else np.maximum(f.d, pl).astype(f.d.dtype)
    f.push(lambda X, Y, Z: h.min() * .05 * (fbm(X / h.min() * 1.3 + seed, Y / h.min() * 1.3, Z / h.min() * 1.3) - .5) * 2); s = crisp(paint_(f.mesh(tris), col), edge); c = C(col); s.p[:, 2] += h[2] * (1 - 2 * sink); up = s.n[:, 2]; dye(s, light or sunny(c, 1.1), ss(.35, .95, up) * .75); v = noise(np.round(s.n[:, 0] * 3) * 2.1 + seed, np.round(s.n[:, 1] * 3) * 2.7, np.round(s.n[:, 2] * 3) * 3.3); dye(s, tone(c, .84, 1.1, -8), ss(.45, .8, v) * .6); dye(s, tone(c, 1.0, 1.25, 14), ss(.62, .3, v) * .35)
    if moss: q = noise(s.p[:, 0] / h.max() * 2.6 + seed, s.p[:, 1] / h.max() * 2.6, 1.7); dye(s, moss, ss(.45, .8, up + (q - .5) * .9 + much - .5))
    return s
def plank(a, b, w, t, col='wood', up=(0, 0, 1), seed=0, bevel=.012, cuts=2, wob=.012, ends=True):
    """a board from a to b, w wide, t thick, its broad side to `up`; no two alike"""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); g = rng(seed); c = tone(C(col), g.uniform(.90, 1.08), g.uniform(.9, 1.1), g.uniform(-6, 6)); s = box((w, t, L), min(bevel, t * .3), c, (1, 1, cuts), top=g.uniform(.93, 1.04)); streaks(s, sunny(c, 1), seed, 2, 3 / w, .4, .1, .5); streaks(s, dusky(c, .6), seed + 5, 2, 3 / w, .35, .1, .5)
    if wob: wobble(s, wob, 1.3, seed)
    if ends: dye(s, 'palewood', ss(L / 2 - bevel * 1.1, L / 2, np.abs(s.p[:, 2])) * .55)
    d = unit(b - a); u = np.asarray(up, float); M = aim(d, u); s = at(s, (a + b) / 2, M); return s
def beam(a, b, w, col='darkwood', seed=0, up=(0, 0, 1), cuts=2, wob=.015): return plank(a, b, w, w, col, up, seed, w * .14, cuts, wob, True)
def tiles(o, along, down, w, l, col='coral', n=None, rows=None, seed=0, thick=.05, bulge=.35, odd=.10, lift=.12, shade_=True, cols=None):
    """a roof's side in great round tiles: o its upper left corner, `along` the ridge's vector, `down` the slope's vector, w and l about how large a tile is. Each tile is a tongue with a round end, laid over the one below"""
    g = rng(seed); o, along, down = (np.asarray(q, float) for q in (o, along, down)); LA, LD = np.linalg.norm(along), np.linalg.norm(down); n = n or max(1, round(LA / w)); rows = rows or max(1, round(LD / l)); ea, ed = along / LA, down / LD; N = unit(np.cross(ed, ea)); N = N if N[2] > 0 else -N; w, l = LA / n, LD / rows; out = []; base = [C(c) for c in (cols or [col])]
    prof = [(-.48, 0), (-.50, .55), (-.40, .86), (-.18, 1.0), (.18, 1.0), (.40, .86), (.50, .55), (.48, 0)]; ht = [0, .1, .2, .28, .28, .2, .1, 0]
    P, Fc, Cc = [], [], []; F1 = [(8, 0, 1), (8, 1, 2), (8, 2, 3), (8, 3, 4), (8, 4, 5), (8, 5, 6), (8, 6, 7)]; F2 = []
    for i in range(1, 6): F2 += [(i, i + 9, i + 10), (i, i + 10, i + 1)]
    F0 = np.array([t[::-1] for t in F1] + [t[::-1] for t in F2])
    for r in range(rows):
        for k in range(-1 if r % 2 else 0, n):
            m = k + .5 + (.5 if r % 2 else 0)
            if m - .5 < -.01 and m + .5 > .01: x0, x1 = 0, m + .5
            else: x0, x1 = max(0, m - .5), min(n, m + .5)
            if x1 - x0 < .2: continue
            cx, sx = (x0 + x1) / 2, (x1 - x0); c = o + ea * cx * w + ed * r * l; tip = g.uniform(-1, 1) * odd; q = []
            for (u, v) in prof + [(0, .30)]: vv = v * 1.32; q.append(c + ea * (u * sx * w * .97) + ed * l * (vv + (tip if v > .5 else 0) - .12) + N * (thick * (.55 + 1.1 * v) + (1 - (2 * u) ** 2) * bulge * thick * 1.6 + lift * thick * g.uniform(-1, 1)))
            for (u, v) in prof: q.append(q[len(q) - 9] - N * thick * 1.5 if False else c + ea * (u * sx * w * .97) + ed * l * (v * 1.32 + (tip if v > .5 else 0) - .15) + N * thick * (-.35 + .6 * v))
            z = tone(base[g.randint(len(base))], g.uniform(.90, 1.10), g.uniform(.9, 1.12), g.uniform(-7, 7)); cc = np.array([dusky(z, .45)] * 1 + [z] * 1 + [sunny(z, .35)] * 4 + [z] + [dusky(z, .45)] + [z] + [dusky(z, .8)] * 8); n0 = len(P) * 17; P.append(np.array(q)); Fc.append(F0 + n0); Cc.append(cc)
    s = Skin(np.concatenate(P), np.concatenate(Fc)); a = np.cross(s.p[s.f[0, 1]] - s.p[s.f[0, 0]], s.p[s.f[0, 2]] - s.p[s.f[0, 0]]) @ N; s.f = s.f if a > 0 else s.f[:, ::-1]; s.c = np.concatenate(Cc); return crisp(s, 50)
def masonry(w, h, d, sw=.6, sh=.34, col='stone', seed=0, gap=.02, bevel=.04, out=.03, miss=0.0, cols=None, only=None, face_=True):
    """a wall's front laid of hewn stones: w wide (x), h high from z 0, d deep, its face at y = -d / 2; rows waver, some stones stand out; only(x, z): which places get a stone; miss: how many are left out (plaster there). A dark core lies behind"""
    g = rng(seed); L = []; z = 0; base = [C(c) for c in (cols or [col])]
    while z < h - sh * .4:
        hh = min(sh * g.uniform(.85, 1.2), h - z); hh = h - z if h - z - hh < sh * .4 else hh; x = -w / 2; first = True
        while x < w / 2 - sw * .25:
            ww = sw * g.uniform(.7, 1.35) * (.6 if first and g.rand() < .5 else 1); ww = w / 2 - x if w / 2 - x - ww < sw * .45 else ww; first = False
            if (only is None or only(x + ww / 2, z + hh / 2)) and g.rand() >= miss: c = tone(base[g.randint(len(base))], g.uniform(.90, 1.08), g.uniform(.85, 1.15), g.uniform(-10, 10)); e = g.uniform(0, out); s = box((ww - gap, d * .5 + e, hh - gap), bevel, c, (1, 1, 1)); L.append(wobble(at(s, (x + ww / 2, -d * .25 - e / 2, z + hh / 2)), bevel * .35, 3, seed))
            x += ww
        z += hh
    s = crisp(fuse(L), 50); return s if not face_ else fuse([s, box((w - gap * 2, d * .5, h - gap), .01, dusky(base[0], .8), at_=(0, d * .15, h / 2))])
def cloth(net, col='red', thick=.012, back=None):
    """a net of points [m, n, 3] as cloth with two sides and a hem"""
    P = np.asarray(net, float); m, n = P.shape[:2]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = unit(np.cross(du, dv)); i, k = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing='ij'); a = (i * n + k).ravel(); f = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)]); A, B = (P + N * thick / 2).reshape(-1, 3), (P - N * thick / 2).reshape(-1, 3); q = m * n
    rim = np.concatenate([np.arange(n), np.arange(1, m) * n + n - 1, (m - 1) * n + np.arange(n - 2, -1, -1), np.arange(m - 2, 0, -1) * n]); r2 = np.roll(rim, -1); f = np.concatenate([f, f[:, ::-1] + q, np.stack([rim, r2, r2 + q], 1), np.stack([rim, r2 + q, rim + q], 1)]); s = Skin(np.concatenate([A, B]), f); s.c = np.concatenate([np.broadcast_to(C(col), A.shape)] * 1 + [np.broadcast_to(C(back) if back is not None else dusky(C(col), .35), A.shape)]).copy()
    return s
def banner(w, h, col='red', trim='gold', seed=0, fold=.05, cut='swallow', emblem=None, n=9, m=10):
    """a hanging cloth, its top's middle at the nought, w wide, h long, face to -y; cut: 'swallow', 'point' or 'straight'"""
    X, Z = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(0, 1, m), indexing='ij'); e = {'swallow': -.16 * (1 - np.abs(X) * 2), 'point': .16 * (1 - np.abs(X) * 2), 'straight': X * 0}[cut]; z = -h * Z * (1 + e); y = fold * np.sin(X * 11 + seed) * (.35 + Z) + fold * .7 * np.sin(X * 5 + Z * 5 + seed * 2); s = cloth(np.stack([X * w * (1 - .06 * np.sin(Z * 3)), y, z], -1), col, .015); u = np.concatenate([X.ravel()] * 2); v = np.concatenate([Z.ravel()] * 2); dye(s, trim, np.maximum(ss(.36, .42, np.abs(u)), np.maximum(ss(.10, .06, v), ss(.86, .93, v)))); s.w = v * .35; return s
def rope(P, r=.03, col='rope', n=5, turns=None):
    P = np.asarray(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); s = pipe(P, r, n, min(60, max(4, int(L / (r * 6)))), col, ends=('round', 'round')); q = np.arctan2(s.p[:, 1], s.p[:, 0]); dye(s, dusky(C(col), .8), (np.sin((s.p @ V(1, 1.3, 1.1)) / r * 1.1) > .2) * .6); return s
def feather(L, W, col='violet', tip=None, bend_=.12, n=5, thick=.004): 
    """a feather along -y, face up"""
    s = leaf(L, W, col, bend_, .10, n, tip, .62, 0, thick); return s
def fur_on(s, n, ln, wd, flow=(0, .7, -.6), col=None, tip=None, where=None, seed=0, lift=.35, seg=2, sway=0.0):
    """tufts of fur on a skin: broad locks, few and large (a painter's strokes, not hairs). where(p, normals): 0..1 how thick it grows; flow: which way it lies (a vector, or a function of p and normals); each lock is remembered by the corner it grows from in .root (for its weights: W[:, t.root])"""
    if s.n is None: s.normals()
    g = rng(seed); P, N = s.p, s.n; ar = np.zeros(len(P)); T = P[s.f]; q = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); [np.add.at(ar, s.f[:, i], q) for i in range(3)]; w = ar * (np.clip(where(P, N), 0, None) if where else 1); j = g.choice(len(P), min(n * 4, 60000), True, w / w.sum()); keep = []; cell = {}; wdv = wd(P[j]) if callable(wd) else np.full(len(j), wd)
    for i in range(len(j)):
        d = wdv[i] * .75; c = tuple(np.floor(P[j[i]] / d).astype(int)); near = any(((P[j[z]] - P[j[i]]) ** 2).sum() < (d * .9) ** 2 for x in (-1, 0, 1) for y in (-1, 0, 1) for u in (-1, 0, 1) for z in cell.get((c[0] + x, c[1] + y, c[2] + u), ()))
        if near: continue
        cell.setdefault(c, []).append(i); keep.append(i)
        if len(keep) >= n: break
    j = j[keep]; wdv = wdv[keep]; p, nn = P[j], N[j]; m = len(j); D = flow(p, nn) if callable(flow) else np.broadcast_to(np.asarray(flow, float), p.shape); D = unit(D + g.normal(0, .16, p.shape)); D = unit(D - nn * (D * nn).sum(1)[:, None]); X = np.cross(D, nn); l = (ln(p) if callable(ln) else np.full(m, ln)) * g.uniform(.75, 1.25, m); b = wdv * g.uniform(.85, 1.15, m) * .5; H = lift * g.uniform(.7, 1.3, m); c0 = s.c[j] if col is None else np.broadcast_to(C(col), p.shape); ct = sunny(c0, .7) if tip is None else np.broadcast_to(C(tip), p.shape); c0, ct = tone(c0, .97), ct; V_, C_, N_ = [], [], []; base = p - nn * (b * .5)[:, None] - D * (l * .15)[:, None]
    for i in range(seg + 1):
        t = i / seg; q = base + D * (l * t)[:, None] + nn * (l * H * (1.3 * t - .65 * t * t) + b * .5 * min(1, t * 3))[:, None]; bw = b * (.8 if i == 0 else 1.05 - .55 * t); c = mix(c0, ct, np.full(m, t ** 1.3))
        if i < seg: V_ += [q - X * bw[:, None], q + nn * (bw * .55)[:, None], q + X * bw[:, None]]; C_ += [c * .93, c, c * .93]; N_ += [nn - X * .45, nn, nn + X * .45]
        else: V_.append(q); C_.append(c); N_.append(nn)
    k = len(V_); F_ = []
    for i in range(seg - 1): a, z = i * 3, i * 3 + 3; F_ += [(a, a + 1, z + 1), (a, z + 1, z), (a + 1, a + 2, z + 2), (a + 1, z + 2, z + 1)]
    a = (seg - 1) * 3; F_ += [(a, a + 1, k - 1), (a + 1, a + 2, k - 1)]; f = (np.arange(m)[:, None, None] * k + np.array(F_)[None]).reshape(-1, 3); o = Skin(np.stack(V_, 1).reshape(-1, 3), f); e = o.p[o.f[0]]; o.f = o.f if np.cross(e[1] - e[0], e[2] - e[0]) @ nn[0] > 0 else o.f[:, ::-1]; o.c = np.stack(C_, 1).reshape(-1, 3); o.n = unit(np.stack(N_, 1).reshape(-1, 3)); o.root = np.repeat(j, k); o.w = np.tile([i / seg for i in range(seg) for _ in range(3)] + [1.0], m) * sway; o.leaf = True; return o
def lock(P, wid, thick, up=(0, 0, 1), col='fur', tip=None, seg=6, ridge=.35, sides=6):
    """one large lock of hair, a strap, a tentacle's skin: along P, so wide and thick at each point, `up` the side it shows"""
    s = paint_(_lock(P, wid, thick, up, seg, ridge, sides), col); t = np.minimum(np.arange(len(s.p)) // sides, seg) / seg
    if tip is not None: dye(s, tip, ss(.25, 1, t))
    return s
# ---------------------------------------------------------------- signs of magic, eyes
def _arc(x, z, r, a, b, n=6): return [(x + math.cos(math.radians(t)) * r, z + math.sin(math.radians(t)) * r) for t in np.linspace(a, b, n)]
SIGNS = [      # the alphabet of this world, a storybook's, no runes: moon, star, spiral, leaf, drop, sun, wave, eye, flame, seed. Strokes in a square of 1, x from -.5 to .5 (drawn by Build A's helper)
    [_arc(0, .5, .46, 50, 310, 8), _arc(.17, .5, .34, 62, 298, 6)],
    [[(0, 1), (.12, .62), (.48, .5), (.12, .38), (0, 0), (-.12, .38), (-.48, .5), (-.12, .62), (0, 1)]],
    [[(math.cos(t) * (.03 + .036 * t), .5 + math.sin(t) * (.03 + .036 * t)) for t in np.linspace(.6, 12.2, 17)]],
    [[(0, 0), (-.30, .38), (-.22, .72), (0, 1), (.22, .72), (.30, .38), (0, 0)], [(0, .1), (0, .66)]],
    [[(0, 1), (-.20, .62), (-.32, .34), (-.20, .08), (0, 0), (.20, .08), (.32, .34), (.20, .62), (0, 1)]],
    [_arc(0, .5, .22, 0, 360, 7)] + [[(math.cos(a) * .34, .5 + math.sin(a) * .34), (math.cos(a) * .50, .5 + math.sin(a) * .50)] for a in np.arange(6) * TAU / 6 + .5],
    [[(x, z + .10 * math.sin(x * 9)) for x in np.linspace(-.45, .45, 7)] for z in (.25, .5, .75)],
    [[(-.5, .5), (-.25, .72), (0, .8), (.25, .72), (.5, .5), (.25, .28), (0, .2), (-.25, .28), (-.5, .5)], _arc(0, .5, .10, 0, 360, 5)],
    [[(0, 0), (-.30, .22), (-.24, .52), (-.06, .70), (0, 1), (.20, .66), (.30, .30), (0, 0)]],
    [_arc(0, .32, .26, 0, 360, 7), [(0, .58), (0, .80), (.20, 1)], [(0, .80), (-.20, 1)]]]
WIDE = (.76, .80, .88, .62, .62, .84, .66, .84, .62, .62)      # how wide each is for its height
_RUNES = [[(.25 + a[0] * w, a[1], .25 + b[0] * w, b[1]) for P in S for a, b in zip(P[:-1], P[1:])] for S, w in zip(SIGNS, WIDE)]      # the same as single straight strokes, x from 0 to .5
def rune(i, h=.2, thick=.12, col='cyan', a=.12, deep=.012):
    """a sign of our own (0 to 9: SIGNS), h high, .6 to .9 h wide (WIDE), standing at the nought facing -y: strokes that shine"""
    L = []; r = h * thick * .42
    for P in SIGNS[i % 10]: s = pipe([(x * h * WIDE[i % 10], 0, z * h) for x, z in P], r, 4, max(1, len(P) - 1), col); s.p[:, 1] *= max(deep, .006) / r; L.append(s)
    return glow(fuse(L), col, a)
def rune_ring(n, r, h, col='cyan', a=.12, seed=0, up=True):
    """signs in a ring lying on the ground (up) or standing round a pillar"""
    g = rng(seed); L = []
    for i in range(n): t = i / n * 360; s = rune(g.randint(10), h, .13, col, a); s = at(s, (0, 0, -h / 2)); L.append(at(at(s, (0, -r, 0), (-90, 0, 0)), (0, 0, 0), (0, 0, t)) if up else at(at(s, (0, -r, 0)), (0, 0, 0), (0, 0, t)))
    return fuse(L)
def eye(c, r, look=(0, -1, 0), iris='amber', white='white', pupil=.45, slit=1.0, a=1.0, lid=None, lid_down=.25, glint=True, size=.72):
    """a storybook eye: large iris, dark pupil, a clear glint up at the light. iris a colour; a: under 1 it shines; slit: 1 round, 3 a cat's; lid: a colour for the lid over its top, lid_down how far shut"""
    n, m = 14, 9; d = unit(look); x = unit(np.cross(d, (0, 0, 1)) if abs(d[2]) < .95 else V(1, 0, 0)); x = x if x[0] > 0 else -x; u = np.cross(x, d); u = u if u[2] > 0 else -u; p, q, al = [], [], []; I = C(iris)
    for i in range(m + 1):
        t = i / m * 1.75
        for j in range(n):
            g = j / n * TAU; cx, cy = math.cos(g), math.sin(g); e = d * math.cos(t) + (x * cx + u * cy) * math.sin(t); p.append(np.asarray(c, float) + e * r); k = t / size; kp = k * math.hypot(cx * slit, cy * (1 if slit == 1 else .8))
            if kp < pupil: q.append(C('ink') * .55); al.append(1)
            elif k < 1: v = (1 - cy) / 2; q.append(mix(tone(I, .72, 1.1), sunny(I, 1.1), np.array(v))); al.append(a)
            elif k < 1.16: q.append(C('ink')); al.append(1)
            else: q.append(C(white)); al.append(1)
    f = []
    for i in range(m):
        for j in range(n): b, k = i * n + j, i * n + (j + 1) % n; f.append((b, k, k + n, b + n))
    s = Skin.of(np.array(p), f); s.c = np.array(q); s.a = np.array(al); L = [s]; s.eye = True
    if glint: h = ball(np.asarray(c, float) + unit(d + u * .42 + x * .30) * r * .97, r * .20, 'white', 6, 4); h.a[:] = .1; h2 = ball(np.asarray(c, float) + unit(d - u * .38 - x * .30) * r * .97, r * .09, 'white', 5, 3); h2.a[:] = .3; L += [h, h2]
    if lid is not None:
        T = np.linspace(-1.25, 1.25, 9); G = []
        for t in T:
            for v in np.linspace(0, 1, 5): w = lerp(-.35, math.pi / 2 - .80 + lid_down * 1.3, v); e = (d * math.sin(w) + u * math.cos(w)); e = unit(e * math.cos(t) + x * math.sin(t)); G.append(np.asarray(c, float) + e * r * 1.09)
        G = np.array(G).reshape(9, 5, 3); s = cloth(G, lid, r * .12); L.append(s)
    return fuse(L)
# ================================================================ the painter's last hand
def rays_(s, reach, n=18, ground=None, seed=0):
    """how shut in each corner lies: 0 open .. 1 dark"""
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(s.p.tolist(), s.f.tolist()); g = rng(seed); i = np.arange(n) + .5; z = np.sqrt(1 - i / n * .96); a = i * 2.39996; H = np.stack([np.cos(a) * np.sqrt(1 - z * z), np.sin(a) * np.sqrt(1 - z * z), z], 1); N = s.n; o = np.zeros(len(s.p)); T = unit(np.cross(N, np.where(np.abs(N[:, 2:3]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]]))); B = np.cross(N, T); e = max(reach * .012, 1e-4); cast = t.ray_cast; key = {}
    _, u, inv = np.unique(np.round(np.concatenate([s.p / (reach * .02), N * 3], 1)).astype(int), axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); r = np.zeros(len(u))
    for k, v in enumerate(u):
        D = T[v] * H[:, :1] + B[v] * H[:, 1:2] + N[v] * H[:, 2:]; P = Vector(s.p[v] + N[v] * e); q = 0.0
        for d in D:
            h = cast(P, Vector(d), reach); w = 0.0
            if h[0] is not None: w = 1 - (h[3] / reach) ** 1.2
            if ground is not None and d[2] < -.05 and s.p[v][2] > ground: gd = (s.p[v][2] - ground) / -d[2]; w = max(w, .8 * (1 - gd / reach)) if gd < reach else w
            q += w
        r[k] = q / n
    return r[inv]
def curve_(s):
    """over nought where the skin is hollow, under it on edges and tips"""
    _, i, w = np.unique(np.round(s.p / 1e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); w = w.ravel(); f = w[s.f]; P = s.p[i]; T = P[f]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.zeros_like(P); [np.add.at(n, f[:, k], fn) for k in range(3)]; n = unit(n); o, m = np.zeros(len(P)), np.zeros(len(P))
    for a, b in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)): d = P[f[:, b]] - P[f[:, a]]; l = np.linalg.norm(d, axis=1) + 1e-9; np.add.at(o, f[:, a], (d * n[f[:, a]]).sum(1) / l); np.add.at(m, f[:, a], 1)
    return (o / np.maximum(m, 1))[w]
def finish(s, ao=.85, reach=None, edge=.55, sun=.40, low=.42, brush=.5, ground=0.0, rays=16, soft=1, fade=.0):
    """the painter's last hand over the whole thing. reach: how far the soft dark reaches (metres, else an eighth of its size); edge: how much light catches on edges; sun: warm from above; low: violet from below; brush: strokes of a lighter and a darker tone.
    ground: the height it stands on, or None for what hangs, flies or is held; fade: how much darker it is toward its foot"""
    if s.n is None: s.normals()
    lo, hi = s.p.min(0), s.p.max(0); S = float(np.linalg.norm(hi - lo)); reach = reach or S * .10; lit = np.clip(s.a, 0, 1); lit = lit ** .7; leafy = getattr(s, 'leaf', False); up = s.n[:, 2]; k = curve_(s) * (0 if leafy else 1); c = s.c
    f = 6.0 / S; b1 = fbm(s.p[:, 0] * f + 4, s.p[:, 1] * f, s.p[:, 2] * f * .7, 2); b2 = noise(s.p[:, 0] * f * 4 + 9, s.p[:, 1] * f * 4, s.p[:, 2] * f * 2); q = lab(c); v = ((b1 - .5) * .16 + (b2 - .5) * .07) * brush * lit; h = (b1 - .5) * 26 * brush * lit; ca, sa = np.cos(np.radians(h)), np.sin(np.radians(h)); q = np.stack([q[:, 0] * (1 + v), q[:, 1] * ca - q[:, 2] * sa, q[:, 1] * sa + q[:, 2] * ca], 1); c = unlab(q)
    c = sunny(c, ss(.05, .95, up) * sun * lit); c = dusky(c, ss(.15, -.9, up) * low * lit)
    if edge: c = sunny(c, ss(.10, .45, -k) * edge * lit); c = dusky(c, ss(.08, .40, k) * edge * .7 * lit)
    if ao: o = rays_(s, reach, rays, ground); c = dusky(c, np.clip(ss(.10, .85, o) * 1.25, 0, 1) * ao * lit)
    if fade: z = (s.p[:, 2] - max(lo[2], ground or lo[2])) / max(1e-6, hi[2] - max(lo[2], ground or lo[2])); c = dusky(c, ss(.35, 0, z) * fade * lit)
    s.c = np.clip(c, 0, 1); return s
# ================================================================ the file
from glb import _Bin, up as _up
MAT = [{'name': 'painted', 'doubleSided': True, 'pbrMetallicRoughness': {'metallicFactor': 0, 'roughnessFactor': 1}}]
def _skin(b, k, small=True):
    n = unit(k.n if k.n is not None else k.normals()); o = {'POSITION': b.put(_up(k.p).astype('<f4'), 'VEC3', 5126, box=True, target=34962), 'NORMAL': b.normal(_up(n)) if small else b.put(_up(n).astype('<f4'), 'VEC3', 5126, target=34962), 'COLOR_0': b.put(np.round(np.concatenate([_lin(k.c), np.clip(k.a, 0, 1)[:, None]], 1) * 65535).astype('<u2'), 'VEC4', 5123, True, target=34962)}
    if k.w.any(): o['TEXCOORD_0'] = b.put(np.stack([np.clip(k.w, 0, 1), np.clip(k.k, 0, 1)], 1).astype('<f4'), 'VEC2', 5126, target=34962)
    f = np.asarray(k.f); big = len(k.p) >= 65535; return o, b.put(f.astype('<u4' if big else '<u2').reshape(-1, 1), 'SCALAR', 5125 if big else 5123, target=34963)
def still(path, parts, nodes=None):
    """a thing that stands: one Skin, or {name: Skin} for parts with names (each a mesh of its own); nodes: {name: (x, y, z)} empty marks; a part given as (Skin, (x, y, z)) has its nought there (what turns: a lid, a wheel; model it round its own nought)"""
    name = os.path.splitext(os.path.basename(path))[0]; parts = parts if isinstance(parts, dict) else {name: parts}; b = _Bin(); N, M, t = [], [], 0
    for n, k in parts.items():
        p = None
        if isinstance(k, tuple): k, p = k
        a, i = _skin(b, k); M.append({'name': n, 'primitives': [{'attributes': a, 'indices': i, 'material': 0}]}); N.append({'name': n, 'mesh': len(M) - 1, **({'translation': _up(np.array(p, float)).tolist()} if p is not None else {})}); t += len(k.f)
    for n, p in (nodes or {}).items(): N.append({'name': n, 'translation': _up(np.array(p, float)).tolist()})
    b.save(path, {'scenes': [{'nodes': list(range(len(N)))}], 'nodes': N, 'meshes': M, 'materials': MAT}); al = np.concatenate([(k[0].p + np.array(k[1], float)) if isinstance(k, tuple) else k.p for k in parts.values()]); q = np.ptp(al, 0); print('  %s: %d triangles, %.2f wide %.2f deep %.2f high, from %.2f' % (name, t, q[0], q[1], q[2], al[:, 2].min()))
