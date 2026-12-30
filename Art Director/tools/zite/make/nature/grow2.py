"""What the marsh, the coast and the night need on top of grow.py (mistveil.py, stormcoast.py, evernight.py).
    run2(zone, MAKE)            as grow.run, but trials go to work/nature2/<zone>
    Wood2(seed)                 Wood with .crook(...): a bare, knuckled bough with its twigs; .stilts(...): roots a tree stands on
    crowned(w, puffs, ...)      any Wood with a crown, without tree()'s own trunk
    cloud2(..., flow=)          cloud() whose leaves stream one way (a wind)
    veil(puffs, n, l, ...)      curtains of leaves that hang from a crown's rim; drape(skin, n, l): moss that hangs from wood or stone
    veins(skin, n, ...)         cracks of light running over a stone; rim(skin): its edges caught by the moon
    column, brick, vault        ruins: a fluted pillar of drums, one hewn block, a round or pointed arch
    frog, crow, gull, dragonfly, starfish, candle, wisp        the small things one smiles at"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grow import *
from moonwhisper import shelf, spark, fungi, crystals_, curl
from sunblossom import fern, turf
def run2(zone, MAKE, a=None):
    import time, traceback, twin, zw; put = twin.last(zw.still)      # leaves and grass on stones and crystals get a back
    a = args() if a is None else a; trial = 'trial' in a; want = [q for q in a if q != 'trial']; to = AD + ('/work/nature2/' if trial else '/out/game/models/nature/') + zone; os.makedirs(to, exist_ok=True); bad = 0
    for name, fn in MAKE.items():
        if want and not any(name.startswith(q) for q in want): continue
        try: q = fn(); s, kw = q if isinstance(q, tuple) else (q, {}); kw = {**getattr(s, 'hand', {}), **kw}; put('%s/%s.glb' % (to, name), finish(s, **kw)); sys.stdout.flush()
        except Exception: traceback.print_exc(file=sys.stdout); print('BROKEN', name); bad += 1
    print('MADE', zone, 'broken: %d' % bad, flush=True); return bad
def hand(s, **kw): s.hand = {**getattr(s, 'hand', {}), **kw}; return s
def six(q): return np.array([*q, q[3], q[3]] if len(q) == 4 else q, float)
# ================================================================ wood
class Wood2(Wood):
    def crook(s, a, yaw, up, l, r, seed=0, kids=2, joints=4, bend_=30, droop=0.0, k=None, thin=.30, tipr=.055):
        """a bare bough: straight from knuckle to knuckle, each time another way; kids: twigs out of its knuckles. Gives its points"""
        g = rng(seed); P = [np.asarray(a, float)]; y, u = yaw, up; sg = 1 if g.rand() < .5 else -1
        for j in range(joints): P.append(P[-1] + pol(y, u, l / joints * g.uniform(.85, 1.2))); y += sg * bend_ * g.uniform(.5, 1.2); u += (sg * bend_ * g.uniform(.3, .9)) - droop; sg = -sg
        R_ = np.maximum(np.linspace(r, r * thin, joints + 1), tipr); s.limb(P, R_, k or r * .5, joints * 3)
        for i in range(kids): j = 1 + (i * 2 + 1) % max(1, joints - 1) if joints > 2 else 1; q = P[j]; s.crook(q, yaw + (55 if i % 2 else -55) * g.uniform(.7, 1.2), up + g.uniform(5, 40), l * g.uniform(.36, .52), max(tipr, R_[j] * .62), seed * 7 + i + 1, 0 if kids < 3 else 1, 3, bend_, droop, None, thin, tipr)
        return P
    def stilts(s, n, top, r, reach, seed=0, yaw0=0, high=.55, knee=.62, foot=-.7, skip=(), arc=360, wob=12):
        """roots that lift a tree out of the water: from the point `top` out, over a knee and down"""
        g = rng(seed); o = np.asarray(top, float); E = []
        for i in range(n):
            if i in skip: continue
            a = yaw0 + (i + .5) / n * arc + g.uniform(-wob, wob); l = reach * g.uniform(.72, 1.18); h = o[2]; b = a + g.uniform(-22, 22); k = pol(a, 0, l * knee); e = pol(b, 0, l); q = [o + V(0, 0, .25 * r), o + k * .45 + V(0, 0, -h * .06), [o[0] + k[0], o[1] + k[1], h * high * g.uniform(.85, 1.15)], [o[0] + e[0] * .96, o[1] + e[1] * .96, h * .16], [o[0] + e[0], o[1] + e[1], foot]]; s.limb(q, [r * .95, r * .78, r * .62, r * .52, r * .42], r * .45, 11); E.append(np.array(q))
            if g.rand() < .55: j = np.asarray(q[2]); d = pol(b + g.choice([-50, 50]), 0, l * .42); s.limb([j, j + d * .6 - V(0, 0, h * .10), [j[0] + d[0], j[1] + d[1], foot]], [r * .46, r * .40, r * .30], r * .3, 7)
        return E
def cloud2(puffs, cols, n=800, size=.45, seed=0, low=-.75, droop=.25, sway=.7, aspect=.62, heart=.82, sides=8, out=.30, hue=(-4, 8), tops=.0, shape='kite', tipk=.45, sunward=(-.35, -.35, .87), rise=.42, heartlit=.55, lit=0.0, litcol=None, lita=.45, flow=(0, 0, 0), litk=.7, spread=.8, rough=.20):
    """cloud(), with a wind: flow turns every leaf that way; litk: how large the shining leaves are against the others"""
    g = rng(seed); L = []; Q = [six(q) for q in puffs]; cen = np.mean([q[:3] for q in Q], 0); z0, z1 = min(q[2] - q[5] for q in Q), max(q[2] + q[5] for q in Q); A = np.array([(q[3] * q[4] + q[4] * q[5] + q[3] * q[5]) for q in Q]) ** .92; cnt = np.maximum(10, (A / A.sum() * n).astype(int)); K = np.array([lab(C(c)) for c in cols]); X = np.linspace(0, 1, len(K)); sun = unit(sunward); flow = np.asarray(flow, float); pick = lambda t: unlab(np.stack([np.interp(t, X, K[:, i]) for i in range(3)], 1))
    inside = lambda p, skip, m=.90: np.any([(((p - q[:3]) / (q[3:6] * m)) ** 2).sum(1) < 1 for j, q in enumerate(Q) if j != skip], 0) if len(Q) > 1 else np.zeros(len(p), bool)
    for i, q in enumerate(Q):
        hu, li = g.uniform(*hue), g.uniform(.94, 1.05); own = lambda c: tone(c, li, 1.0, hu); lvl = lambda p, d: np.clip(.10 + rise * (p[:, 2] - z0) / (z1 - z0) + .55 * ss(-.55, .95, d @ sun), 0, 1)
        h = ball((0, 0, 0), 1, 'leaf', sides, max(5, sides * 2 // 3), rough, seed + i); d = unit(h.p); h.p = q[:3] + h.p * q[3:6] * heart; h.n = None; h.c = own(pick(lvl(h.p, d) * heartlit)); h.w[:] = sway * .5; h.k[:] = (i + .5) / len(Q); L.append(h)
        d = even(int(cnt[i]), seed + i * 7, low); d = unit(d + g.normal(0, .09, d.shape)); p = q[:3] + d * q[3:6] * g.uniform(heart * .98, 1.03, (len(d), 1)); ok = ~inside(p, i); d, p = d[ok], p[ok]
        if not len(d): continue
        side = unit(np.cross(d, g.normal(size=d.shape))); D = unit(side * spread + d * out - [0, 0, droop] + flow); nn = unit(unit(d / q[3:6]) * .75 + unit(p - cen) * .35 + [0, 0, .12]); t = np.clip(lvl(p, d) + g.normal(0, .075, len(p)), 0, 1); c = own(pick(t))
        if tops: b = (g.rand(len(p)) < tops) & (t > .6); c[b] = sunny(c[b], 1.2)
        al = np.ones(len(p))
        if lit: b = g.rand(len(p)) < lit; al[b] = lita; cs = litcol if isinstance(litcol, (list, tuple)) else [litcol]; c[b] = np.array([C(z) for z in cs])[g.randint(len(cs), size=int(b.sum()))]
        ln = size * g.uniform(.75, 1.3, len(p)) * np.where(al < 1, litk, 1); L.append(strokes(p - D * ln[:, None] * .45, D, nn, ln * aspect, ln, c, shape, tipk=tipk, sway=sway, k=np.clip((i + .5) / len(Q) + g.uniform(-.05, .05, len(p)), 0, 1))); L[-1].a = np.repeat(al, len(SHAPE[shape][0]))
    return fuse(L)
def crowned(w, puffs, cols, n, size, seed, wood=1000, bark='bark', light=None, dark=None, moss=None, mossy=.36, more=None, lobes=5, twist=.5, gnarl=.10, vox=None, k=.8, fine=1.0, sway=.12, crown_=None, **kw):
    b = w.skin(wood, bark, light, dark, vox, lobes, twist, gnarl, sway, moss, mossy, k, fine); L = [b]
    if puffs and cols is not None: L.append((crown_ or cloud2)(puffs, cols, n, size, seed, **kw))
    if more: L.append(more(b, puffs))
    return hand(fuse(L), sun=.22, ground=0.0)
def boughs(w, path, B, lift=.35, seed=0, k=None):
    """boughs as in tree(): [(where on the path, yaw, up, length, radius, cloud or None)]; gives their clouds"""
    g = rng(seed); o = []
    for t, yaw, up, l, r, pf in B:
        q = bow(along(path, t), yaw, up, l, lift, g.uniform(-.14, .14)); w.limb(q, [r, r * .74, r * .52, r * .26], k or r * .8, 8)
        if pf is not None: o.append((*(np.array(q[-1]) + [0, 0, pf[2] * .25]), *pf))
    return o
# ================================================================ what hangs
def veil(puffs, n, l, seed, cols, w=.28, wave=3, leafs=5, ground=None, lights=0.0, light='#c8ff7a', rimz=-.15, sway=1.0, arc=None, every=None, out=.95, fly=(0, 0, 0)):
    """curtains of leaves from the rim of a crown's clouds, long and short in waves. cols: root, middle, end; ground: how near the ground they may come; arc: only these ways (from, to); fly: how the wind carries their ends (metres)"""
    g = rng(seed); Q = [six(q) for q in puffs]; T = np.array([q[3] + q[4] for q in Q]); T = T / T.sum(); L = []; fly = np.asarray(fly, float); K = np.array([lab(C(c)) for c in cols])
    for i, q in enumerate(Q):
        if every is not None and i not in every: continue
        m = max(6, int(n * T[i])); ph = g.uniform(0, 6); hu, li = g.uniform(-6, 6), g.uniform(.94, 1.06)
        for j in range(m):
            a = (j + g.uniform(-.28, .28)) / m * TAU; dg = math.degrees(a) % 360
            if arc and not (arc[0] <= dg <= arc[1] or arc[0] <= dg - 360 <= arc[1]): continue
            d = V(math.cos(a), math.sin(a), 0); p = q[:3] + V(math.cos(a) * q[3] * out, math.sin(a) * q[4] * out, q[5] * rimz)
            if any((((p - z[:3]) / z[3:6]) ** 2).sum() < .92 for e, z in enumerate(Q) if e != i): continue
            h = l * (.66 + .34 * math.sin(a * wave + ph)) * g.uniform(.86, 1.14); h = min(h, p[2] - ground - g.uniform(0, .5)) if ground is not None else h
            if h < .4: continue
            k = g.rand(); s_ = V(-d[1], d[0], 0) * g.uniform(-.12, .12) * h * .5; P = np.array([p + d * -.10 + V(0, 0, .18), p + d * .17 - V(0, 0, h * .28) + fly * .10, p + d * .20 + s_ * .5 - V(0, 0, h * .64) + fly * .45, p + d * .08 + s_ - V(0, 0, h) + fly]); r = ribbon(P, [w * .75, w * .85, w * .62, 0], cols[0], cols[2], d, (.12 * sway, sway), k, True); u = np.array([0, 0, .30, .30, .66, .66, 1.0]); c = unlab(np.stack([np.interp(u, [0, .45, 1], K[:, e]) for e in range(3)], 1)); r.c = tone(c, li, 1, hu); r.n = np.broadcast_to(unit(d * .9 + V(0, 0, .55)), r.p.shape).copy(); L.append(r)
            if leafs:
                t = (np.arange(leafs) + .7) / (leafs + .3); z = np.array([along(P, e) for e in t]); sg = np.where(np.arange(leafs) % 2, 1, -1); x = V(-d[1], d[0], 0); D = x[None] * (sg * .75)[:, None] + d * .15 - V(0, 0, 1); f = kites(z, D, [d * .9 + V(0, 0, .5)] * leafs, .21, .50, 'leaf', 'leaf', .45, .1, sway, sway * .5, k); c = np.array([unlab(np.stack([np.interp(e, [0, .45, 1], K[:, b]) for b in range(3)])) for e in np.clip(np.repeat(t, 4) * .8 + np.tile([0, .12, .3, .12], leafs), 0, 1)]); f.c = tone(c, li, 1, hu); f.w = np.repeat(.12 + .88 * t, 4) * sway; f.n = np.broadcast_to(unit(d * .9 + V(0, 0, .55)), f.p.shape).copy(); L.append(f)
            if g.rand() < lights: L.append(spark(P[-1] - V(0, 0, .05), .085, light, .05, sway)); L[-1].k[:] = k
    return fuse(L)
def drape(b, n, l, seed, z0=1.0, z1=99, w=.22, cols=('#3f6a4e', '#b8c45a'), lights=0.0, light='#c8ff7a', down=-.25, where=None, sway=.9):
    """moss hanging in rags from the under side of wood or stone, between the heights z0 and z1"""
    if b.n is None: b.normals()
    g = rng(seed); ok = np.nonzero((b.p[:, 2] > z0) & (b.p[:, 2] < z1) & (b.n[:, 2] < down) & (where(b.p) if where else True))[0]; L = []; got = []
    if not len(ok): return None
    for i in g.permutation(ok):
        p = b.p[i]
        if any(np.hypot(*(p - q)[:2]) < w * 1.5 for q in got): continue
        got.append(p); h = min(l * g.uniform(.45, 1.25), p[2] - .25); a = g.uniform(0, 360); k = g.rand(); x = pol(a, 0, .07 * h); y = pol(a + 90)
        for j, (o, f, q) in enumerate(((0, 1, 1), (.8, .62, .8), (-.75, .42, .7))):      # three rags side by side, none as long as another
            ww = w * q * g.uniform(.8, 1.2); e = p + y * o * w * .7; hh = h * f; sw = (-1) ** j * .05 * hh; L.append(ribbon([e + [0, 0, .07], e + x * .4 + y * sw - V(0, 0, hh * .38), e + x * .8 - y * sw - V(0, 0, hh * .74), e + x - V(0, 0, hh)], [ww * .7, ww, ww * .6, 0], cols[0], cols[1], pol(a), (.05, sway), k, True))
        if g.rand() < lights: L.append(spark(p + x - V(0, 0, h + .05), .07, light, .05, sway)); L[-1].k[:] = k
        if len(got) >= n: break
    return fuse(L)
# ================================================================ stone
def stones(L, seed, col, moss=None, light=None, soft=.07, cuts=9, edge=31, k=.06, sink=.25):
    """[((w, d, h), (x, y), turn, triangles, how much moss)]"""
    return fuse([tones(at(rock(z, seed + i, C(col), t, cuts, soft, moss, m, sink, edge=edge, light=light), (*p, 0), r if isinstance(r, tuple) else (0, 0, r)), seed + i, k) for i, (z, p, r, t, m) in enumerate(L)])
def rim(s, col='#b8b0ff', k=.8, up=.25, lit=0.0):
    """its edges and what looks up caught by the moon: a dark thing keeps its shape"""
    if s.n is None: s.normals()
    e = ss(.05, .35, -curve_(s)); dye(s, col, np.clip(e * k + ss(.3, 1, s.n[:, 2]) * up, 0, 1)); s.a = s.a * (1 - lit * e); return s
def veins(b, n, seed, z0, z1, w=.06, col='#ffe08a', a=.18, m=7, centre=(0, 0), arc=(0, 360), fork=.6, slant=.8):
    """cracks full of light that wander over a stone"""
    g = rng(seed); hit = onto(b); o = []; st = w * 2.6; cx, cy = centre
    def walk(ang, z, m, w, sg):
        P = []; Q = []
        for j in range(m * 2):
            f = V(cx, cy, z) + pol(ang, 0, 40); h = hit(f, -pol(ang))
            if h is None: break
            rad = max(.15, np.hypot(h[0][0] - cx, h[0][1] - cy)); P.append((f, -pol(ang))); Q.append((ang, z))
            if j % 2 == 0: sl = g.uniform(-1, 1) * slant; up = g.uniform(.45, 1)
            ang += math.degrees(sl * st / rad); z += st * up * sg
        if len(P) > 3: o.append(crack(b, P, w, col, a))
        return Q
    for i in range(n):
        q = walk(lerp(arc[0], arc[1], (i + g.uniform(.2, .8)) / n), g.uniform(z0, z1), m, w, 1 if g.rand() < .75 else -1)
        if len(q) > 6 and g.rand() < fork: s = q[len(q) // 2]; walk(s[0], s[1], max(3, m // 2), w * .7, 1 if g.rand() < .5 else -1)
    return fuse(o) if any(z is not None for z in o) else None
def brick(c, size, r=(0, 0, 0), seed=0, col='stone', light=None, moss=None, much=.4, bevel=None, wob=None, top=1.0):
    """one hewn block, its middle at c"""
    g = rng(seed); m = min(size); q = tone(C(col), g.uniform(.90, 1.08), g.uniform(.9, 1.12), g.uniform(-9, 9)); s = box(size, bevel or m * .14, q, (1, 1, 1), top=top); s = crisp(at(wobble(s, wob if wob is not None else m * .06, 1.1 / max(size), seed), c, r), 35); up = s.n[:, 2]; dye(s, light or sunny(q, 1), ss(.4, .95, up) * .7)
    if moss: v = noise(s.p[:, 0] * 1.7 + seed, s.p[:, 1] * 1.7, s.p[:, 2] * 1.3); dye(s, moss, ss(.45, .72, up + (v - .5) * .8 + much - .5))
    return s
def column(h, r, seed, col, light=None, flutes=9, drums=3, sink=.6, broken=.5, taper=.86, shift=.06, moss=None, much=.35, base=True, head_=False, ring=None):
    """a fluted pillar of drums that sit a little askew, standing on nought; broken: how ragged its top is (parts of r); head_: a capital instead"""
    g = rng(seed); n = flutes * 2; A = np.arange(n) / n * TAU; fl = np.where(np.arange(n) % 2, .86, 1.0); L = []; Z = np.linspace(0, h, drums + 1); Z[1:-1] += g.uniform(-.1, .1, drums - 1) * h / drums; o = V(0, 0, 0);
    for i in range(drums):
        z0, z1 = Z[i] - (sink if i == 0 and not base else 0), Z[i + 1]; r0, r1 = (r * lerp(1, taper, max(z, 0) / h) for z in (z0, z1)); e = r * .07; P = []; last = i == drums - 1 and broken > 0
        for z, q in ((z0, r0 - e), (z0 + e, r0), (z1 - e, r1), (z1, r1 - e)):
            zz = np.full(n, z)
            if last and z > z0 + e * 2: zz = zz - r * broken * (1.6 * noise(np.cos(A) * 1.4 + seed, np.sin(A) * 1.4, 3.1) + .5 * np.cos(A + seed))
            P.append(np.stack([o[0] + np.cos(A) * q * fl, o[1] + np.sin(A) * q * fl, zz], 1))
        if ring and i and ring[i % len(ring)]: c = turn([(r0 * .80, z0 - r * .09), (r0 * .80, z0 + r * .09)], 9, ring[i % len(ring)]); c.a[:] = .10; L.append(at(c, o))
        s = loft(np.array(P), tone(C(col), g.uniform(.92, 1.08), 1, g.uniform(-8, 8)), (i == 0, True)); L.append(at(crisp(s, 33), (0, 0, 0), (0, 0, g.uniform(-9, 9)))); o = o + V(g.normal() * shift * r, g.normal() * shift * r, 0)
    if base: b = crisp(box((r * 2.9, r * 2.9, sink + .28 * r), r * .10, col, (1, 1, 1)), 35); L += [at(b, (0, 0, -(sink + .28 * r) / 2 + .02)), crisp(turn([(r * 1.32, -.02), (r * 1.36, r * .10), (r * 1.22, r * .24), (r * 1.02, r * .30)], 12, col), 40)]
    if head_: L += [crisp(turn([(r * taper * .98, h - .02), (r * 1.06, h + r * .16), (r * 1.34, h + r * .46), (r * 1.38, h + r * .52)], 12, col), 40), crisp(at(box((r * 2.9, r * 2.9, r * .34), r * .08, col), (0, 0, h + r * .66)), 35)]
    s = fuse(L); up = s.n[:, 2]; dye(s, light or sunny(C(col), 1), ss(.4, .95, up) * .7)
    if moss: v = noise(s.p[:, 0] * 1.7 + seed, s.p[:, 1] * 1.7, s.p[:, 2] * 1.1); dye(s, moss, np.clip(ss(.45, .72, up + (v - .5) * .8 + much - .5) + ss(.5, .75, v) * ss(h * .7, 0, s.p[:, 2]) * much * 1.6, 0, 1))
    return s
def vault(w, z0, t, d, n, col, seed=0, point=.0, skip=(), light=None, moss=None, much=.4, y=0.0):
    """the bow of an arch, w wide between its feet at height z0, of n blocks t thick and d deep; point: 0 round, .5 and more pointed; skip: blocks that fell"""
    r = w / 2 * (1 + point); L = []; h = n // 2; a1 = math.acos(point / (1 + point)) if point else math.pi / 2
    for sd in (-1, 1):
        c = -sd * w / 2 * point
        for i in range(h):
            j = i if sd < 0 else n - 1 - i
            if j in skip: continue
            a = (i + .5) / h * a1; m = r + t / 2; p = V(c + sd * math.cos(a) * m, y, z0 + math.sin(a) * m); l = a1 / h * (r + t * .55); L.append(brick(p, (t, d, l * .97), (0, -sd * math.degrees(a), 0), seed + j, col, light, moss, much, bevel=t * .09, wob=t * .035))
    return fuse(L)
# ================================================================ small life
def frog(k=1.0, col='#7fc84a', belly='#f2f0a0', eye_='#ffcf4a', few=False):
    """sitting at the nought, looking to -y, about .3 long at k 1; few: some 220 faces instead of 360"""
    N = ((7, 4), (5, 3), (4, 2), (5, 3), 3) if few else ((8, 5), (6, 4), (5, 3), (6, 4), 4)
    b = ball((0, .03, .10), (.115, .15, .09), col, *N[0]); hd = ball((0, -.09, .145), (.11, .095, .072), col, *N[0]); s = fuse([b, hd]); s.normals(); dye(s, belly, ss(-.05, -.5, s.n[:, 2]) + ss(.12, .09, s.p[:, 2]) * ss(-.12, -.17, s.p[:, 1])); L = [s]
    for x in (1, -1): L += [ball((x * .065, -.105, .215), .042, eye_, *N[1]), ball((x * .072, -.138, .222), (.018, .014, .024), 'ink', *N[2]), ball((x * .125, .09, .07), (.05, .105, .062), dusky(C(col), .15), *N[3]), pipe([(x * .08, -.05, .10), (x * .12, -.09, .05), (x * .11, -.13, .01)], [.028, .022, .024], N[4], 2, col, ends=(None, None)), kites([(x * .11, -.12, .015)] * 2, [(x * .5, -1, 0), (-x * .2, -1, 0)], [(0, 0, 1)] * 2, .035, .06, col, sunny(C(col), .6)), kites([(x * .13, .05, .015)] * 2, [(x * 1, -.8, 0), (x * .3, -1, 0)], [(0, 0, 1)] * 2, .05, .10, col, sunny(C(col), .6))]
    s = at(fuse(L), k=k); s.w[:] = 0; return s
def crow(k=1.0, col='#45408c', beak='#d8b04a', eye_='#ffd24a'):
    s = bird(k, col, tone(C(col), 1.25), beak); e = [ball((x * k, -.118 * k, .226 * k), .021 * k, eye_, 5, 4) for x in (.038, -.038)]; [glow(q, eye_, .10) for q in e]; o = fuse([s] + e); o.w[:] = 0; return o
def gull(k=1.0):
    """wings folded, looking to -y; about a hundred faces"""
    b = ball((0, .01, .115), (.085, .15, .085), 'white', 7, 4); h = ball((0, -.10, .235), .066, 'white', 6, 4); L = [b, h, kites([(0, .10, .13)], [(0, 1, .10)], [(0, 0, 1)], .10, .16, 'white', '#53608f', .6, 0, 0), horn([(0, -.15, .23), (0, -.225, .215)], .024, 4, '#ffa61e', 1)] + [kites([(x * .070, -.07, .165)], [(x * .05, 1, -.12)], [(x, 0, .45)], .15, .30, '#a8bce0', '#53608f', .4, .1, 0) for x in (1, -1)] + [ball((x * .048, -.135, .255), .014, 'ink', 4, 2) for x in (1, -1)] + [pipe([(x * .03, 0, .05), (x * .03, -.01, -.01)], .010, 3, 1, '#ffa61e', ends=(None, None)) for x in (1, -1)]; s = at(fuse(L), k=k); s.w[:] = 0; return s
def flying(k=1.0, col='white', tip='#53608f', yaw=0):
    """a bird far out on its wings: a few faces"""
    o = []
    for x in (1, -1): o += [kites([(x * .03, .02, 0)], [(x, -.22, .30)], [(0, 0, 1)], .26, .56, col, col, .5, .05, 0), kites([(x * .48, -.10, .15)], [(x, .38, -.12)], [(0, 0, 1)], .17, .46, col, tip, .3, .05, 0)]
    o += [ball((0, 0, 0), (.07, .20, .07), col, 6, 4), kites([(0, .14, 0)], [(0, 1, 0)], [(0, 0, 1)], .20, .20, col, col, .7, 0, 0), kites([(0, -.18, 0)], [(0, -1, -.1)], [(0, 0, 1)], .06, .10, '#ffae2a', '#ffae2a', .3, 0, 0)]; s = at(fuse(o), (0, 0, 0), (0, 0, yaw), k); s.w[:] = 0; return s
def dragonfly(k=1.0, col='#4fd8e8'):
    b = pipe([(0, -.05, 0), (0, .06, .01), (0, .24, .03)], [.026, .016, .008], 4, 2, col, ends=('tip', 'tip')); glow(b, col, .45); w = [kites([(0, 0, .02)], [(x, y, .22)], [(0, 0, 1)], .055, .19, '#e6fff4', '#9ff0e0', .6, 0, 1) for x in (1, -1) for y in (-.18, .32)]; s = at(fuse([b] + w), k=k); s.a[:] = np.minimum(s.a, .55); s.w[:] = .8; return s
def crab(k=1.0, col='#ff6a4a'):
    """looking to -y, one claw larger than the other"""
    b = ball((0, 0, .075), (.13, .095, .06), col, 8, 4, .08, 2); L = [b]
    for x in (1, -1): q = 1.25 if x > 0 else .85; L += [pipe([(x * .10, -.05, .07), (x * .19, -.10, .09), (x * .17, -.19, .10)], [.022, .02, .03], 4, 2, col, ends=(None, None)), horn([(x * .17, -.17, .10), (x * (.17 + .05 * q), -.17 - .09 * q, .12), (x * .13, -.17 - .15 * q, .12)], .045 * q, 5, sunny(C(col), .5), 3), horn([(x * .15, -.17, .09), (x * .11, -.17 - .06 * q, .09), (x * .12, -.17 - .11 * q, .10)], .028 * q, 4, sunny(C(col), .5), 2), ball((x * .05, -.10, .165), .024, 'ink', 5, 3), pipe([(x * .05, -.08, .11), (x * .05, -.10, .15)], .010, 3, 1, col, ends=(None, None))] + [ribbon([(x * .09, y, .07), (x * .19, y * 1.7, .12), (x * .26, y * 2.4, 0)], [.03, .026, .01], col, dusky(C(col), .4), (0, -.3, 1), (0, 0), 0, True) for y in (-.03, .02, .07)]
    s = at(fuse(L), k=k); s.w[:] = 0; return s
def starfish(r=.16, col='#ff7a4a', seed=0):
    """lying at the nought, looking up"""
    g = rng(seed); A = np.arange(10) / 10 * TAU; q = np.where(np.arange(10) % 2, .40, 1.0) * r * g.uniform(.9, 1.1, 10); p = np.concatenate([np.stack([np.cos(A) * q, np.sin(A) * q, A * 0 + .005], 1), [[0, 0, r * .30]]]); s = Skin(p, [(i, (i + 1) % 10, 10) for i in range(10)]); s = s.facet(); s.normals(); paint_(s, col); dye(s, sunny(C(col), 1), ss(.02, .28 * r, s.p[:, 2]) * .8); return s
def candle(h=.22, r=.05, flame='#ffe08a', wax='#f4e6c4', a=.03):
    s = pipe([(0, 0, -.05), (.006, 0, h * .5), (0, 0, h)], [r * 1.35, r, r * .92], 6, 2, wax, ends=(None, 'flat')); dye(s, flame, ss(h * .3, h, s.p[:, 2]) * .5); s.a = 1 - .55 * ss(h * .3, h, s.p[:, 2]); f = turn([(.01, h), (r * .62, h + r * .9), (r * .34, h + r * 2.1), (.004, h + r * 3.4)], 5, flame); f.a[:] = a; f.w[:] = .25; return fuse([s, f])
def wisp(p, r=.13, col='#c4ff7a', a=.03, w=.6, tail=1.0, yaw=0):
    """a will-o'-wisp: a drop of light with a curling tail"""
    s = turn([(.01, -r), (r * .75, -r * .62), (r, 0), (r * .70, r * .75), (r * .36, r * 1.6 * tail), (r * .14, r * 2.4 * tail), (.004, r * 3.1 * tail)], 6, col); s = bend(s, lambda q: q + np.stack([r * .55 * np.sin(np.clip(q[:, 2] / r, 0, 9) * 1.25), 0 * q[:, 0], 0 * q[:, 0]], 1)); s.normals(); dye(s, sunny(C(col), 1.2), ss(r * .9, -r * .4, s.p[:, 2]) * .7); s.a[:] = a; s.w[:] = w; s = at(s, p, (0, 0, yaw)); s.w[:] = w; return s
def pearly(s, base='#fff0f4', k=.7, a=.75):
    """mother of pearl: rose, sea green and gold by the way each face looks"""
    if s.n is None: s.normals()
    n = s.n; h = np.sin(n[:, 0] * 4.1 + n[:, 2] * 3.0 + s.p[:, 0] * 5); c = np.where((h > 0)[:, None], mix(np.broadcast_to(C(base), n.shape), np.broadcast_to(C('#ff9cd0'), n.shape), np.abs(h) * k), mix(np.broadcast_to(C(base), n.shape), np.broadcast_to(C('#74e6e0'), n.shape), np.abs(h) * k)); s.c = c; s.a[:] = a; return s
def ivy(b, P, seed=0, size=.34, cols=('#1f6a5c', '#7ccf58'), y=-9, way=(0, 1, 0), step=.30, off=.05, sway=.3):
    """leaves climbing over a front along the points P [(x, z)]"""
    hit = onto(b); g = rng(seed); k = g.rand(); q = []
    for (x0, z0), (x1, z1) in zip(P[:-1], P[1:]):
        m = max(1, int(math.hypot(x1 - x0, z1 - z0) / step)); q += [hit((lerp(x0, x1, j / m) + g.uniform(-.06, .06), y, lerp(z0, z1, j / m)), way) for j in range(m)]
    q = [z for z in q if z is not None]
    if not q: return None
    n = len(q); return kites([z[0] + z[1] * off for z in q], [V(.75 * (-1) ** j, 0, g.uniform(-.7, .35)) for j in range(n)], [unit(z[1] + [0, 0, .3]) for z in q], size * g.uniform(.8, 1.15, n), size * 1.25 * g.uniform(.8, 1.15, n), cols[0], cols[1], .45, .15, sway, sway * .5, k, .3)
def lantern(col, k=1.0):
    """hangs from the nought"""
    c = '#8a6a4a'; b = [turn([(.02, -.02), (.10, -.10), (.15, -.16), (.13, -.18)], 6, c), turn([(.13, -.50), (.15, -.48), (.12, -.44)], 6, c)]; g_ = turn([(.10, -.47), (.125, -.32), (.10, -.17)], 6, col); g_.a[:] = .04; s = at(crisp(fuse(b), 40), k=k); g_ = at(g_, k=k); r = [at(pipe([(math.cos(a) * .135, math.sin(a) * .135, -.17), (math.cos(a) * .135, math.sin(a) * .135, -.48)], .014, 3, 1, c, ends=(None, None)), k=k) for a in np.arange(3) * TAU / 3]; o = fuse([s, g_] + r); o.w[:] = .4; o.k[:] = .4; return o
def nest(r, eggs=3, col='#a98a5c', egg='#bfeee0'):
    g = rng(5); s = turn([(r * .55, -r * .12), (r * .95, r * .12), (r * 1.05, r * .42), (r * .82, r * .46), (r * .55, r * .16), (0, r * .10)], 9, col, bump=lambda A, z: .07 * np.sin(A * 5 + z * 20)); s = crisp(s, 20); streaks(s, '#e8c98a', 3, 2, 16, .45, .1, .8); L = [s]
    for i in range(8): a = i * 45 + g.uniform(-9, 9); p = pol(a, 0, r * .92) + V(0, 0, r * g.uniform(.05, .42)); L.append(ribbon([p, p + pol(a + 78 * (-1) ** i, 14, r * .85)], [r * .10, r * .04], '#7a5a4a', '#dcbc84', pol(a), (0, 0), 0, False))
    for i in range(eggs): L.append(ball(pol(i * 120, 0, r * .26) + V(0, 0, r * .34), (r * .19, r * .19, r * .25), egg, 5, 3)); L[-1].a[:] = .7
    o = fuse(L); o.w[:] = 0; return o

def windblades(P, n, h, w, cols, way=(1, 0, 0), lean=.75, seed=0, spread=.3, seg=3, k0=None):
    """grass that a steady wind has combed: every blade bows the same way, some more, some less"""
    g = rng(seed); P = np.atleast_2d(np.asarray(P, float)); L = []; d0 = unit(way)
    for i in range(n):
        b = P[g.randint(len(P))] + V(g.normal() * spread, g.normal() * spread, 0) * .6; hh = h * g.uniform(.6, 1.12); l = lean * hh * g.uniform(.55, 1.2); d = unit(d0 + V(g.normal() * .28, g.normal() * .28, 0)); T = np.linspace(0, 1, seg + 1); Q = [b + d * l * t ** 1.9 + V(0, 0, hh * (t - .34 * t ** 2.4)) for t in T]; L.append(ribbon(Q, [w * .6, w, w * .7, 0], cols[0], tone(C(cols[1]), g.uniform(.9, 1.08), 1, g.uniform(-8, 8)), V(-d[1], d[0], 0) + V(0, 0, .15) if g.rand() < .35 else d - V(0, 0, .3), (0, 1), g.rand() if k0 is None else k0, True))
        if L[-1].n[0][2] < 0: L[-1].n = -L[-1].n
    return fuse(L)
def block(size, col, c=(0, 0, 0)):
    """twelve faces: what is only seen through the joints"""
    h = np.asarray(size, float) / 2; p = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * h + np.asarray(c, float); f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; s = Skin(p, f).facet(); s.normals(); return paint_(s, col)
def wall(w, h, t, sw, sh, col, seed=0, only=None, light=None, moss=None, much=.4, shine=None, share=.4, dark=None, gap=.045, out=.05, x0=0.0):
    """a wall of through-stones standing on nought from -w / 2 to w / 2; only(x, z): where a stone lies; shine: the light that comes out of `share` of its joints"""
    g = rng(seed); L = []; z = 0; row = 0
    while z < h - sh * .3:
        hh = sh * g.uniform(.88, 1.15); x = -w / 2; first = True
        while x < w / 2 - sw * .3:
            ww = sw * g.uniform(.75, 1.3) * (.55 if first and row % 2 else 1); ww = w / 2 - x if w / 2 - x - ww < sw * .5 else ww; first = False; c = (x + ww / 2, z + hh / 2)
            if only is None or only(*c): L.append(brick((x0 + c[0], g.uniform(-out, out) * .5, c[1]), (ww - gap, t + g.uniform(0, out), hh - gap), (g.uniform(-1, 1), g.uniform(-1.5, 1.5), g.uniform(-1.5, 1.5)), seed * 7 + len(L), col, light, moss, much, bevel=.05, wob=.018)); q = shine is not None and g.rand() < share and (only is None or all(only(c[0] + i * ww * .95, c[1] + j * hh) for i, j in ((1, 0), (-1, 0), (0, 1)))) and abs(c[0]) + ww * .6 < w / 2 and row > 0; k = block((ww + gap * .6, t * .86, hh + gap * .6), shine if q else (dark or dusky(C(col), 1.2)), (x0 + c[0], 0, c[1])); k.a[:] = .12 if q else 1; L.append(k)
            x += ww
        z += hh; row += 1
    return fuse(L)
def star5(r, thick=.3, col='#ffe89a', a=.05, seed=0, inner=.46):
    """a small star, standing, face to -y"""
    A = np.arange(10) / 10 * TAU + math.pi / 2; q = np.where(np.arange(10) % 2, inner, 1.0) * r; o = np.stack([np.cos(A) * q, A * 0, np.sin(A) * q], 1); p = np.concatenate([o, [[0, -thick * r, 0], [0, thick * r, 0]]]); f = [t for i in range(10) for t in ((i, (i + 1) % 10, 10), ((i + 1) % 10, i, 11))]; s = Skin(p, f); n = s.normals(); s.f = s.f if n[10][1] < 0 else s.f[:, ::-1]; s = s.facet(); s.normals(); paint_(s, col); s.a[:] = a; s.w[:] = 0; return s
def briar(P, r, n, seed, col='#8a4aa8', light='#f0a0e0', tip='#ff7ad8', a=.15, sides=5, seg=None, long=3.4, sway=.05):
    """a thorny bough along P, its thorns lit at their tips"""
    g = rng(seed); P = np.asarray(P, float); m = seg or (len(P) - 1) * 4; s = pipe(P, r, sides, m, col, ends=(None, 'tip')); streaks(s, light, seed, 0, 6, .45, .1, .8); L = [s]; R0 = np.atleast_1d(np.asarray(r, float))
    for i in range(n):
        t = (i + .6) / n * .94; q = along(P, t)
        if q[2] < .22: continue
        d = unit(along(P, min(1, t + .02)) - along(P, max(0, t - .02))); rr = float(np.interp(t, np.linspace(0, 1, len(R0)), R0)); x = unit(np.cross(d, (.2, .3, 1) if abs(d[2]) < .9 else (1, 0, 0))); y = np.cross(d, x); b = i * 2.4 + g.uniform(-.4, .4); o = x * math.cos(b) + y * math.sin(b); l = rr * long * g.uniform(.8, 1.3); h = horn([q + o * rr * .5, q + o * (rr + l * .55) + d * l * .12, q + o * (rr + l) + d * l * .5], rr * .62, 3, col, 2); e = np.linalg.norm(h.p - q, axis=1) / (rr + l); dye(h, tip, ss(.45, .95, e)); h.a = 1 - (1 - a) * ss(.5, 1, e); L.append(h)
    o = fuse(L); z = np.clip(o.p[:, 2], 0, 9); o.w = np.clip(z / 3, 0, 1) * sway; return o
