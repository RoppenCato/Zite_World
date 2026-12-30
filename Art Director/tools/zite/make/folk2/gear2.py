"""What the second half of the townspeople needs beside the kit of ../folk (folk.py, gear.py: used, not changed): short legs, great noses, beards with rings and lamps, and the things of the woods, the hold, the sand, the marsh, the ice, the coast and the night.
from gear2 import *      Folk here is the kit's own with: legs that may be shorter (build legs=.6: skirts and cloaks come up with them), and more movements in the file (tend, sit_ground; for short legs all that the game may ask, on their own bones)."""
import os, sys
H2 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H2, os.path.join(H2, '..', 'folk')]
from gear import *
import folk as FK
WORK2 = os.path.join(AD, 'work', 'folk2')
# ---------------------------------------------------------------- the build
def top(p, col='linen', out=.014, **k): k.setdefault('x1', .222); return FK.top(p, col, out, **k)
class Bend2(FK.Bend):
    """as the kit's, with legs of another length: what hangs from the hips (skirts, tails of coats) comes up with them, and a cloak by `cape` (1: as long as on the hero)"""
    def __init__(s, m, bd):
        legs = bd.get('legs', 1.0); ck = bd.get('cape', 1.0 if legs == 1 else .74); super().__init__(m, {k: v for k, v in bd.items() if k not in ('size', 'legs')}); s.bd = bd; s.legs = legs; size = bd.get('size', 1.0); mv = {b: np.zeros(3) for b in m.order}
        for b, v in bd.get('move', {}).items():
            for n in sides(m, b): mv[n] = np.asarray(v, float) * [side_(n) if n != b and side_(n) else 1, 1, 1]
        for n in m.order:
            if n[:4] == 'cape': s.S[n] = s.S[n] * [1, 1, ck]
            if n in ('LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg'): s.S[n] = s.S[n] * [1, 1, legs]
        new = {}
        for n in m.order: p = m.bones[n][0]; new[n] = (s.old[n] if p is None else new[p] + s.S[p] * (s.old[n] - s.old[p]) * ([1, 1, legs] if p == 'Hips' and s.old[n][2] < s.old[p][2] else 1)) + mv[n]
        dz = new['LeftFoot'][2] - s.old['LeftFoot'][2] * s.S['LeftFoot'][2]; dz = dz if legs != 1 else 0.0; s.new = {n: (v - [0, 0, dz]) * size for n, v in new.items()}; s.size = size
    def points(s, p, W):
        q = s.push(p, W); o = np.zeros_like(p)
        for i, b in enumerate(s.m.order):
            w = W[i]; j = w > 0
            if not j.any(): continue
            d = (q[j] - s.old[b]) * s.S[b]
            if b == 'Hips' and s.legs != 1: d[:, 2] = np.where(d[:, 2] < 0, d[:, 2] * s.legs, d[:, 2])
            o[j] += w[j, None] * (s.new[b] + d * s.size)
        return o
FK.Bend = Bend2
_Folk = FK.Folk
# what the game may ask of a townsman (src/folk/person.gd, src/body/man.gd); what is not in the file it takes from the starter's people, whose legs are the hero's
ALSO = dict(idle_look='idle_look', listen='idle_look', greet='wave', bless='channel_loop', drink='drink', sit_drink='sit', jog='jog', run='run')
def each(L): return [k for k, _ in FK.flat_(L if isinstance(L, list) else [L])]      # the skins of parts however deep they lie in lists
MOST = 11450      # triangles for one of them, all in all (the check allows 11500)
class Folk(_Folk):
    glowing = None      # a number: all of him shines by so much (alpha), the ghost's way
    def save(p, *a, **k):
        if p.glowing is not None: [s.a.__setitem__(slice(None), np.minimum(s.a, p.glowing)) for L in (p.L, p.D) for s, _ in L]; [s.a.__setitem__(slice(None), np.minimum(s.a, p.glowing)) for n, s, _ in p.done if n not in ('iris',)]
        solid = lambda k, w: p.m.solid(k, w) if isinstance(w, str) else np.asarray(w); p.L, p.D = ([(k, solid(k, w)) for k, w in L] for L in (p.L, p.D)); much = sum(len(k.f) for k, _ in p.L + p.D) + sum(len(k.f) for _, k, _ in p.done) - MOST
        if much > 0:      # what is over the measure is taken where it shows least
            import thin; h = [i for i, q in enumerate(p.done) if q[0] in ('hair', 'beard')]; al, had, far = thin.thin(p.L + p.D + [(p.done[i][1], p.done[i][2]) for i in h], much); nl, nd = len(p.L), len(p.D); p.L, p.D = al[:nl], al[nl:nl + nd]; [p.done.__setitem__(i, (p.done[i][0], *q)) for i, q in zip(h, al[nl + nd:])]; print('     %d triangles left out, the dearest %.1f mm' % (had, far * 1000))
        try:      # where his head is in the file, for touch.py
            b = Bend2(p.m, p.build); S = b.S['Head'] * b.size; f = os.path.join(WORK2, 'heads', p.id + '.json'); os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(dict(at=[float(q) for q in b.new['Head'] + (V(0, -.004, 1.690) - b.old['Head']) * S], r=[float(q) for q in V(.080, .100, .118) * S], arm=float(b.S['LeftArm'][1] * b.size)), open(f, 'w'))
        except Exception as x: print('no head for touch.py:', x)
        return super().save(*a, **k)
    def moves(p):
        super().moves(); m = p.m; h = p.how; L = dict(tend='tend', sit_ground='sit_ground')
        if p.build.get('legs', 1) != 1 or p.build.get('size', 1) != 1: L.update(ALSO)
        for n, d in L.items():
            q = h.get(n, d); q = dict(src=q) if isinstance(q, str) else dict(q); m.lend(n, loop=n not in ('greet', 'drink'), **q)
DWARF = dict(legs=.60, size=.93, cape=.70, scale=dict(Hips=(1.34, 1.24, 1), Spine=(1.40, 1.30, 1), Spine1=(1.40, 1.28, 1), Spine2=(1.36, 1.24, .97), Shoulder=(1.0, 1.15, 1.15), Arm=(.93, 1.46, 1.46), ForeArm=(.93, 1.44, 1.44), Hand=1.34, UpLeg=(1.42, 1.42, 1), Leg=(1.40, 1.40, 1), Foot=(1.34, 1.30, 1.22), Neck=(1.30, 1.20, .62), Head=1.24), belly=.075, out=13)
DWARFIN = dict(legs=.58, size=.92, cape=.70, scale=dict(Hips=(1.36, 1.26, 1), Spine=(1.32, 1.24, 1), Spine1=(1.28, 1.20, 1), Spine2=(1.24, 1.16, .97), Shoulder=(.96, 1.1, 1.1), Arm=(.90, 1.38, 1.38), ForeArm=(.90, 1.30, 1.30), Hand=1.24, UpLeg=(1.36, 1.36, 1), Leg=(1.34, 1.34, 1), Foot=(1.24, 1.22, 1.14), Neck=(1.20, 1.16, .66), Head=1.24), belly=.045, bust=.040, seat=.035, out=12)
NOSE = dict(w=.0235, bridge=.0125, wing=.0195, out=-.139, tip=1.628, hump=.004)      # a dwarf's
# ---------------------------------------------------------------- small helpers (first.py's are written while this is; so these stand here)
def split_hem(p, q):
    """a skirt the game tints, its hem in a colour of its own (skirt(.., hemcol=))"""
    k, W = q[0]; low = k.lab[k.f[:, 0]] > 0; p.dye(FK.cut_(k, ~low, W)); p.put(FK.cut_(k, low, W), q[1:])
def rimtop(N, all_=False): l = np.zeros((N.m - 1, N.nc), int); l[0] = 1; (all_ and (l.__setitem__((slice(None), 0), 1), l.__setitem__((slice(None), -1), 1), l.__setitem__(-1, 1))); return l
def on_cloth(H, ang, z, s, out=.03, turn_=0.0):
    """a thing (its face to -y, its foot at the nought) set on a hanging cloth (a skirt's N.hang)"""
    s = at(s, H.pt(np.array(float(ang)), np.array(float(z)), out), R(0, 0, ang) @ R(0, turn_, 0)); return (s, H.W(np.array([float(ang)]), np.array([float(z)]))[:, :1] @ np.ones((1, len(s.p))))
def cuffs2(p, col, x0=.60, x1=.715, r0=.012, r1=.020, n=10): N = cuff(p.c, x0, x1, r0, r1, n=n, m=4); return pair(N.skin(col, hem=.008, fold=0))
def rings2(p, x, w, col, kind=None): q = ring_on_arm(p, x, w, col); kind and [metal(k, kind) for k, _ in q]; return pair(q)
def hole(r): 
    def f_(f, c): X, Y, Z = f.grid()[1:]; f.d = np.maximum(f.d, r - np.hypot(np.abs(X) - .240, Z - 1.395)).astype(np.float32)
    return f_
def bodice(p, col, out=.026, z0=.985, x1=.150, neck=1.335, r=.122, tris=360, vneck=0.0): return worn(p.c, body_(p.c, out, tris, z0, x1, neck, col, hole(r), vneck))
def straps(p, col, w=.032, out=.024, top_=1.315, back=1.32, x=(.080, .092, .070)): return [strip(p.c, [(k * x[0], -.10, top_), (k * x[1], -.05, 1.46), (k * .085, .04, 1.49), (k * x[2], .11, back)], w, out, .008, col, m=7) for k in (1, -1)]
def fur_round(p, col, tip, r=.044, n=90, z=1.490, wide=.122, ln=.085): s = scarf(p, col, r, z, seg=16, n=7, wide=wide)[0]; dye(s[0], dusky(C(col), .3), .5); return [furry((s[0], np.asarray(p.m.solid(s[0], 'Spine2'))), n, ln, .048, col, tip, (0, 0, -1), lift=.55)]
def star(r=.03, n=5, thick=.010, col='yellow', a=.25, inner=.45, core=True):
    """a star, its face to -y; it shines"""
    o = [((r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / n)) for i in range(2 * n)][::-1]; return glow(slab(o, thick, thick * .3, col), None, a)
def moon(r=.04, col='yellow', a=.25, thick=.010):
    t = np.linspace(rad(-128), rad(128), 9); o = [(r * math.sin(q), -r * math.cos(q)) for q in t][::1]; i = [(r * .74 * math.sin(q) , -r * .74 * math.cos(q) + r * .36) for q in np.linspace(rad(112), rad(-112), 7)]; return at(glow(slab(o + i, thick, thick * .3, col), None, a), (0, 0, 0), (0, 90, 0))
def fan(o, y=0.0, col='white'):
    """a flat shape seen from the front (-y) alone, cheap: for what is painted or sewn on cloth"""
    o = np.asarray(o, float); area = (o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]).sum(); o = o if area > 0 else o[::-1]; n = len(o); c = o.mean(0); p = np.concatenate([[[c[0], y, c[1]]], np.stack([o[:, 0], np.full(n, y), o[:, 1]], 1)]); return paint_(Skin(p, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]), col)
def painted(r=.05, col='red', heart='yellow', n=6, leaves_=True):
    """a flower painted on cloth: flat, its face to -y"""
    a = np.arange(n * 4) / (n * 4) * TAU; q = r * np.tile([1, .93, .58, .93], n); f = fan(np.stack([q * np.sin(a), q * np.cos(a)], 1), 0, col); dye(f, sunny(C(col), 1.4), np.array([.8] + [0] * (n * 4))); o = [f, fan(circle(r * .34, 6), -.003, heart)]
    if leaves_: o += [at(fan([(0, 0), (r * .36, r * .55), (0, r * 1.2), (-r * .36, r * .55)], .002, 'leafdark'), (x * r * .5, 0, -r * .3), (0, x * 122, 0)) for x in (1, -1)]
    q = fuse(o); q.k[:] = .9; return q
def starlit(r=.03, n=5, col='yellow', a=.25, inner=.42):
    """a star sewn on cloth: flat, shining"""
    o = [((r if i % 2 == 0 else r * inner) * math.sin(i * math.pi / n), (r if i % 2 == 0 else r * inner) * math.cos(i * math.pi / n)) for i in range(2 * n)]; return glow(fan(o, 0, col), None, a)
def lozenge(w, h, col, kind='gold', thick=.012, a=.55):
    """a cut stone in its setting, flat, its face to -y"""
    o = [(0, -h), (w, 0), (0, h), (-w, 0)]; f = crisp(slab([(x * 1.28, z * 1.22) for x, z in o], thick, .003), 25); s = crisp(slab(o, thick * 2.0, thick * .8, col), 20); s.a[:] = a; dye(s, sunny(C(col), 1.6), ss(-.1, .7, s.normals()[:, 2]) * .7); dye(s, dusky(C(col), .7), ss(.1, .7, -s.normals()[:, 2]) * .7); return fuse([metal(f, kind), s])
def stud(r=.012, kind='gold'): return metal(ball((0, 0, 0), (r, r * .7, r), 'gold', 6, 4), kind)
def ring_at(q, d, r, kind='copper', h=.013, n=8): return metal(crisp(at(turn([(r * .96, -h), (r * 1.20, -h * .6), (r * 1.20, h * .6), (r * .96, h)], n), q, aim(d)), 60), kind)
def lamplet(k=1.0, light='amber', kind='copper'):
    """a tiny lamp hanging from the nought"""
    return at(fuse([metal(turn([(.0, 0), (.007, -.004), (.020, -.020), (.017, -.024)], 6), kind), glow(turn([(.011, -.058), (.0165, -.042), (.012, -.023)], 6, light), None, .05), metal(turn([(0, -.070), (.014, -.064), (.016, -.056), (.010, -.056)], 6), kind)]), k=k)
# ---------------------------------------------------------------- beards that hang
def tress(P, r, col, rings=(), lamp_=None, seg=9, tip=None, kind='copper', plait=0.0, flat=.72):
    """one great lock of a beard along P, with copper rings at the parts `rings` of its length, and a lamp at its end"""
    P = np.asarray(P, float); r = np.asarray(r, float); T = np.linspace(0, 1, len(r)); rr = r * (1 - .30 * sum(np.exp(-((T - k) / .10) ** 2) for k in rings)) if len(rings) else r
    s = pipe(P, np.interp(np.linspace(0, 1, 13), T, rr), 7, seg, col, flat=flat, up=(0, -1, .1), ends=('round', 'tip'), bump=(lambda t, a: .16 * math.sin(t * plait * TAU)) if plait else None); i = np.arange(len(s.p)); a = (i % 7) / 7 * TAU; t = np.clip(i / len(s.p), 0, 1)
    dye(s, dusky(C(col), .9), ss(.3, .9, np.sin(a * 3 + 1.0 + (t * plait * 6 if plait else t * 2.0))) * .65); dye(s, sunny(C(col), 1.2), ss(.4, .9, np.sin(a * 3 + 2.9 + (t * plait * 6 if plait else t * 2.0))) * .6); tip is not None and dye(s, tip, ss(.55, 1, t)); o = [s]
    for k in rings: q = spline(P, k); d = unit(spline(P, min(1, k + .03)) - spline(P, max(0, k - .03))); o.append(ring_at(q, d, float(np.interp(k, T, r)) * .80, kind))
    if lamp_: o.append(at(lamplet(lamp_), P[-1] + V(0, 0, -.006)))
    return fuse(o)
def beard_w(p, s, z0=1.545, z1=1.43):
    """a hanging beard goes with his head above and lies on his breast below"""
    t = ss(z1, z0, s.p[:, 2]); W = p.m.solid(s, 'Head') * t; q = s.p.copy(); q[:, 1] += .05; w = p.c.wear(q); keep = [p.m.ix(b) for b in ('Hips', 'Spine', 'Spine1', 'Spine2')]; k = np.zeros_like(w); k[keep] = w[keep]; k[p.m.ix('Spine2')] += 1e-3; k /= k.sum(0); return (s, W + k * (1 - t))
def great_beard(p, col, plan, tip=None, kind='copper', lip=True, mass=True, y=-.02):
    """plan: [(x where it begins, x where it ends, z of its end, r, rings, lamp, plait)]; over the short beard of the kit that covers his jaw"""
    c = C(HAIRS.get(col, col)) * .92; o = []
    for x0, x1, z, r, rg, lm, pl in plan:
        a = abs(x0) / .075; P = [(x0, -.072 + .050 * a, 1.572 + .034 * a * a), (x0 * 1.12, -.128 + .040 * a + y * .5, 1.520 + .020 * a), (lerp(x0, x1, .55), -.168 + .030 * a + y, 1.440), (x1, -.180 + .030 * a + y, (1.440 + z) / 2 - .01), (x1 * 1.02, -.176 + .030 * a + y, z)]; o.append(tress(P, [r * .62, r, r * 1.10, r * .98, r * .55], hexc(c), rg, lm, tip=tip, kind=kind, plait=pl))
    if mass: b = ball((0, -.092, 1.545), (.074, .052, .062), hexc(dusky(c, .35)), 10, 7); o.append(b)
    if lip:
        for x in (1, -1): o.append(tress([(x * .006, -.128, 1.6085), (x * .034, -.133, 1.603), (x * .068, -.120, 1.583), (x * .100, -.112, 1.590), (x * .118, -.110, 1.616)], [.011, .017, .016, .011, .005], hexc(sunny(c, .3)), (), None, 8, flat=.8))
    return beard_w(p, fuse(o))
# ---------------------------------------------------------------- hats
def reed_hat(p, r=.32, h=.17, z=1.775, tilt=6, col='#d9b45a', dark='#9c6a3c', band_='plum', ragged=.05, n=22, seed=0, round_=.0):
    """a wide cone of reeds, its edge ragged; band_: what is wound round it"""
    g = rng(seed + 3); jag = g.uniform(-1, 1, n) * ragged; th = np.arange(n) / n * 360; ty = math.tan(rad(tilt)); rows = [(.985, -.052), (.70, .006), (.40, .080), (.36, .092), (.17, .148), (.02, h)]; P = []
    for i, (k, z_) in enumerate(rows): rr = r * k * (1 + (jag if i == 0 else 0)); zz = z + .040 + z_ * h / .17 + (jag * -.10 * r if i == 0 else 0) + round_ * (1 - k) * k * .16; x, y = np.sin(rad(th)) * rr, .012 - np.cos(rad(th)) * rr; P.append(np.stack([x, y, zz - (y - .012) * ty], 1))
    N = Net(np.array(P), 'Head', True, True, th); s, W = N.skin(col, np.repeat([[0], [0], [1], [0], [0]], n, 1), [col, band_], fold=0); a = np.arctan2(s.p[:, 0], .012 - s.p[:, 1]); dye(s, dark, ss(.2, .9, np.sin(a * n / 2 * 1.0 + .6)) * .45 * (s.lab == 0)); dye(s, '#f5dc8c', ss(.5, 1, np.sin(a * n + 1.4)) * .5 * (s.lab == 0))
    u = Net(np.array([P[0], P[1] - [0, 0, .016], np.stack([np.sin(rad(th)) * .118, .012 - np.cos(rad(th)) * .138, np.full(n, z + .012) + np.cos(rad(th)) * .138 * ty], 1)]), 'Head', True, False, th); u.up = u.N[..., 2].mean() > 0; u._n = None; k = u.skin(dusky(C(dark), .3), fold=0); o = [(s, W), k]
    for i in range(0, n, 1):      # reeds that stand out from the edge
        if g.rand() < .55: a_ = rad(th[i] + 8); d = V(math.sin(a_), -math.cos(a_), 0); q = V(0, .012, 0) + d * r * .93; q[2] = z + .040 - .044 * h / .17 - (q[1] - .012) * ty; l = r * g.uniform(.13, .30); o.append((slab_reed(q, unit(d + V(g.uniform(-.25, .25), g.uniform(-.25, .25), -.42)), l, .017, col if i % 3 else dark), 'Head'))
    p.under(z, tilt); p.hat = N; return o
def slab_reed(q, d, l, w, col): s = pipe([q, q + d * l * .5 + V(0, 0, .004), q + d * l], [w * .5, w * .45, w * .12], 4, 2, col, flat=.35, up=(0, 0, 1), ends=('flat', 'tip')); return s
def mushroom_hat(p, r=.30, h=.20, z=1.772, tilt=9, col='#e85a9a', rim='#ffd0e6', gill='#8ff0e0', dots='#fff3d6', n=20):
    """a mushroom's cap worn as a hat: it glows from beneath, softly"""
    prof = [(r * .98, -.040), (r * 1.03, -.022), (r * .97, .016), (r * .80, .070), (r * .52, .125), (r * .22, .155), (0, .160)]; s = turn([(a, b * h / .2) for a, b in prof], n, col, (1, 1.04), bump=lambda A, z_: .035 * np.sin(A * 3 + .8) + .02 * np.sin(A * 5)); dye(s, rim, ss(.030, -.030, s.p[:, 2]) * .85); dye(s, sunny(C(col), 1.3), ss(.07, .16, s.p[:, 2]) * .5); o = [s]
    for i in range(13): a = i * 2.4; q = ((i + .7) / 13) ** .55 * .84; zz = np.interp(q, [0, .22, .52, .80, .97], [.160, .155, .125, .070, .016]) * h / .2; nn = unit(V(math.cos(a) * q * 1.1, math.sin(a) * q * 1.1, 1.15 - q * .6)); o.append(at(glow(ball((0, 0, 0), (.026 - .010 * (i % 3) * .5, .026 - .010 * (i % 3) * .5, .008), dots, 7, 4), None, .45), (math.cos(a) * q * r, math.sin(a) * q * r * 1.04, zz + .001), aim(nn)))
    g = turn([(.105, .012), (r * .55, -.010), (r * .97, -.036)], n * 2, gill, (1, 1.04)); g.f = g.f[:, ::-1] if g.normals()[:, 2].mean() > 0 else g.f; g.n = None; i = np.arange(len(g.p)) % (n * 2); dye(g, '#2f9aa0', (i % 2) * .75); glow(g, None, .30); o.append(g); q = fuse(o); p.under(z, tilt); return [(at(q, (0, .012, z + .026), R(-tilt, 5, 0)), 'Head')]
def antennae(z=1.86, y=-.05, col='#e8d8b0', tip='#ffb8d8', l=.20):
    """a moth's: two feathers"""
    o = []
    for x in (1, -1):
        P = np.array([(x * .035, y, z), (x * .075, y - .05, z + l * .55), (x * .150, y - .085, z + l * .85), (x * .215, y - .080, z + l * .78)]); s = pipe(P, [.007, .006, .004], 4, 6, '#6a4a5a'); o.append(s)
        for i in range(8): t = .26 + i * .10; q = spline(P, t); d = unit(spline(P, min(1, t + .02)) - spline(P, t - .02)); w = .060 * math.sin(min(1, (t - .1) * 1.1) * math.pi) + .012; n_ = unit(np.cross(d, (0, -1, .2))); [o.append(pipe([q, q + (n_ * k + d * .5) * w], [.0065, .0015], 3, 1, mix(col, tip, t), ends=('flat', 'tip'))) for k in (1, -1)]
    return fuse(o)
def hood_up(p, col, lining='violet', edge=None, r=(.132, .158), peak=.05, n=18, z=1.765, tilt=8, out=.0):
    """a hood drawn up: open before, falling to the shoulders behind"""
    a0 = 52; th = np.linspace(a0, 360 - a0, n); co = np.cos(rad(th)); si = np.sin(rad(th)); rows = [(1.500, .118, .118, .02), (1.560, .112, .128, .02), (1.640, .124, .150, .012), (1.720, r[0], r[1], .012)]; P = []
    for zz, rx, ry, y0 in rows: P.append(np.stack([si * rx, y0 - co * ry - .020 * ss(100, 52, np.minimum(th, 360 - th)), np.full(n, zz)], 1))
    for u in (.35, .68, .92): k = math.cos(u * math.pi / 2); h_ = math.sin(u * math.pi / 2) * .135; P.append(np.stack([si * r[0] * lerp(1, k, .92), .012 - co * r[1] * lerp(1, k, .80) + peak * u * .6, np.full(n, 1.735 + h_) + peak * .25 * u * (co < 0)], 1))
    P.append(np.stack([si * .004, np.linspace(-.075, -.075, n) * 1.0 + ss(60, 150, np.minimum(th, 360 - th)) * .11, np.full(n, 1.878)], 1)); P = np.array(P); N = Net(P, None or p.c.m.share(Skin(np.zeros((len(P) * n, 3)), [[0, 0, 0]]), {'Head': ss(1.50, 1.60, P[..., 2]).ravel(), 'Spine2': 1 - ss(1.50, 1.60, P[..., 2]).ravel()}), False, True, None); N.up = False; N._n = None; N.up = bool((N.N * (P - V(0, .02, 1.70))).sum(-1).mean() < 0); N._n = None
    q = N.skin(col, lining=lining, hem=.012, fold=0); o = q if isinstance(q, list) else [q]; e = pipe(np.concatenate([P[:, 0], P[::-1, -1]]), .012, 5, 20, edge or col, ends=('round', 'round')); o.append((e, p.c.m.share(e, {'Head': ss(1.50, 1.60, e.p[:, 2]), 'Spine2': 1 - ss(1.50, 1.60, e.p[:, 2])}))); return o
def furhat(p, col='#c8553a', fur='#f6ead8', tip='#ffffff', z=1.768, tilt=6, flaps=True, high=.10, n=16, k=1.0):
    """a quilted cap with a thick fur edge, its flaps down over the ears"""
    h = hat([(z, .121 * k, .141 * k), (z + .050, .130 * k, .150 * k), (z + high, .112 * k, .128 * k, 0, .016), (z + high * 1.35, .060 * k, .070 * k, 0, .020)], n=n, tilt=tilt, tip=(0, .024, z + high * 1.48)); lab = (np.add.outer(np.arange(4), np.arange(n) // 2) % 2); s = h.skin(col, lab, [col, sunny(C(col), .9)], fold=0); o = [s]; ty = math.tan(rad(tilt)); a = np.linspace(0, TAU, 17); P = [(.134 * k * math.sin(t), .012 - .154 * k * math.cos(t), z + .012 + .154 * k * math.cos(t) * ty) for t in a]; e = pipe(P, .030, 7, 16, fur, ends=(None, None)); o.append(furry((e, 'Head'), 90, .055, .042, fur, tip, (0, 0, -1), lift=.7)); o.append((e, 'Head'))
    if flaps:
        for x in (1, -1): f = pipe([(x * .128, .020, z - .010), (x * .128, .018, z - .075), (x * .112, .006, z - .150)], [.040, .046, .024], 6, 5, fur, flat=.42, up=(1, 0, 0)); o += [(f, 'Head'), furry((f, 'Head'), 26, .05, .040, fur, tip, (0, 0, -1), lift=.5), (pipe([(x * .112, .0, z - .165), (x * .095, -.050, z - .235), (x * .088, -.065, z - .29)], .006, 4, 4, col), 'Head')]
    p.under(z, tilt); p.hat = h; return o
def tricorn(p, col='navy', rim='gold', z=1.770, tilt=5, r=.265, n=24, plume=None):
    """a hat turned up on three sides, a point before"""
    th = np.arange(n) / n * 360; w = np.cos(rad(th * 3)); ty = math.tan(rad(tilt)); up_ = .5 - .5 * w; f = lambda k: ring_(lerp(.116, r, k), lerp(.136, r, k), 0, n)      # w 1: a corner
    rows = []
    for k in (0, .45, 1.0): out_ = lerp(.120, r * 1.12, k) * (1 - .34 * up_ * k); hz = k * k * (.150 * up_ + .010); rows.append(np.stack([np.sin(rad(th)) * out_, .012 - np.cos(rad(th)) * (out_ + .018), z + hz + np.cos(rad(th)) * out_ * ty], 1))
    a = Net(np.array(rows), 'Head', True, False, th); a.up = a.N[..., 2].mean() < 0; a._n = None; b = Net(np.array(rows) - np.array([[[0, 0, .010]]]), 'Head', True, True, th); b.up = not a.up; b._n = None; h = hat([(z - .008, .121, .141), (z + .055, .124, .144), (z + .110, .108, .124), (z + .128, .06, .07)], n=16, tilt=tilt, tip=(0, .012, z + .134)); o = [a.skin(col, fold=0), b.skin(col, fold=0), h.skin(col, fold=0)]; e = metal(pipe(np.concatenate([rows[2], rows[2][:1]]), .0085, 4, n * 2, 'gold', ends=(None, None)), rim); o.append((e, 'Head')); p.under(z, tilt); p.hat = h
    if plume: q = pipe([(.10, -.02, z + .06), (.17, .06, z + .20), (.14, .20, z + .24), (.12, .30, z + .15)], [.006, .036, .044, .010], 5, 8, plume, flat=.32, up=(1, 0, 0)); o.append((q, 'Head'))
    return o
def souwester(p, col='#ffc928', z=1.772, tilt=12, n=22, band_=None):
    """an oilskin hat: short before, long over the neck"""
    dr = lambda a, t: t * (.018 + .070 * ss(.0, -.9, math.cos(rad(a))) * t + .010 * math.cos(rad(2 * a))); a, b = brim((.112, .132), (.200, .200), z + .004, n=n, m=4, tilt=tilt, droop=dr, thick=.012); bk = ss(.0, -1.0, np.cos(rad(np.arange(n) / n * 360)))
    for N in (a, b):
        for i in range(N.m): t = min(1, i / 3); N.P[i, :, 1] += bk * .085 * t; N._n = None
    h = hat([(z - .008, .121, .141), (z + .030, .124, .144), (z + .085, .114, .130), (z + .125, .078, .088, 0, .016)], n=18, tilt=tilt, tip=(0, .020, z + .146)); o = [a.skin(col, fold=0), b.skin(dusky(C(col), .4), fold=0), h.skin(col, np.repeat([[1], [0], [0], [0]], 18, 1), [col, band_ or dusky(C(col), .35)], fold=0)]; k = np.arange(4) / 4 * TAU + .8
    for t in k: P = [(math.sin(t) * r_, .012 - math.cos(t) * r_ * 1.15, z + z_ - (-math.cos(t) * r_ * 1.15) * math.tan(rad(tilt))) for r_, z_ in ((.126, .030), (.116, .086), (.080, .126), (.01, .150))]; o.append((pipe(P, .0055, 4, 5, sunny(C(col), .9)), 'Head'))
    p.under(z, tilt); p.hat = h; return o
def flatcap(p, col='navy', rim='white', pom='red', z=1.778, tilt=10, n=18):
    """a sailor's round cap with a ball on it"""
    o = beret(p, col, z, tilt, 1, .82, rim, pom, .060); return o
def sunring(r0=.15, r1=.24, n=13, kind='gold', a0=-104, a1=104, c=(0, .085, 1.80), face_=.0):
    """half a sun behind the head: rays of gold, a ring with a stone in every second ray"""
    o = [metal(pipe([(r0 * math.sin(rad(a)), 0, r0 * math.cos(rad(a))) for a in np.linspace(a0, a1, 13)], .010, 5, 16, 'gold'), kind)]
    for i, a in enumerate(np.linspace(a0, a1, n)):
        l = r1 if i % 2 == 0 else lerp(r0, r1, .60); w = .017 if i % 2 == 0 else .012; s = metal(crisp(slab([(-w, r0 - .004), (w, r0 - .004), (w * .8, lerp(r0, l, .6)), (0, l), (-w * .8, lerp(r0, l, .6))], .012, .004), 30), kind); o.append(at(s, (0, 0, 0), (0, a, 0)))
        if i % 2 == 0: q = at(glow(ball((0, -.008, r0 + .020), (.0095, .008, .0125), 'coral' if i % 4 else 'cyan', 6, 4), None, .35), (0, 0, 0), (0, a, 0)); o.append(q)
    return at(fuse(o), c, (-6, 0, 0))
def candle(h=.085, r=.011, wax='#fff3d6', fl=.030): return fuse([turn([(r, 0), (r * 1.05, h * .5), (r * .9, h), (0, h * 1.02)], 7, wax), glow(turn([(0, h + .002), (fl * .33, h + fl * .42), (fl * .20, h + fl * .85), (0, h + fl * 1.45)], 6, 'amber'), None, .0)])
# ---------------------------------------------------------------- worn over the shoulders and on the back
def leafslab(L, W, col, thick=.010, tip=None):
    """a leaf hanging from the nought, its face to -y"""
    o = [(0, 0), (W * .34, -L * .10), (W * .5, -L * .38), (W * .36, -L * .70), (0, -L), (-W * .36, -L * .70), (-W * .5, -L * .38), (-W * .34, -L * .10)]; s = slab(o, thick, thick * .35, col, .006); dye(s, sunny(C(col), 1.2), np.exp(-(s.p[:, 0] / (W * .10)) ** 2) * .8); dye(s, tip or dusky(C(col), .6), ss(-.45 * L, -L, s.p[:, 2]) * .8); return s
def leaf_collar(p, cols=('leaf', 'teal', 'leaf2', 'leafdark'), rows=((0, 13, .175, .110), (1, 11, .135, .095)), front=-10, side=28, back=-16, seed=0, base='leafdark', out=(.030, .044)):
    """a collar of great leaves in two rows"""
    g = rng(seed); q, Y = mantle(p, base, front + 8, side + 6, back + 8, 26, 4, 7, .006, seed, out=out, behind=(.036, .052)); o = [*q]
    for r, n, L, W in rows:
        for i in range(n): a = (i + .5 * r) / n * 360; l = leafslab(L * g.uniform(.88, 1.12), W * g.uniform(.9, 1.1), cols[(i * 2 + r) % len(cols)]); o.append(Y.on(l, a, row=1.1 - .9 * r, out=.012 + .012 * r, turn=g.uniform(-9, 9)))
    return o, Y
def moth_cloak(p, col='#5a6ab8', edge='#e8c98a', dark='#3a3a78', eye_='amber', z1=.34, w=(.42, 1.16), n=15):
    """two great folded wings down the back, a glowing eye on each"""
    hem = lambda u: .26 * math.exp(-(u / .16) ** 2) + .15 * ss(.72, 1.0, abs(u)) + .018 * math.cos(u * 26); rows = [0, .16, .34, .52, .68, .82, .92, 1]; N = cape(p.c, 1.46, z1, w[0], w[1], n, 8, .10, 2, .012, 0, hem, rows, .055, None); lab = np.zeros((7, n - 1), int); lab[5] = 1; lab[6] = 2; lab[2, ::1] = 0; q = N.skin(col, lab, [col, dark, edge], hem=.012, lining=hexc(dusky(C(dark), .5)), fold=.4); s = q[0][0]; x = s.p[:, 0]; zz = s.p[:, 2]; r = np.hypot(x, (zz - 1.50) * .9); dye(s, sunny(C(col), 1.3), ss(.45, .9, np.sin(r * 24)) * .55 * (s.lab == 0)); dye(s, dark, np.exp(-(x / .035) ** 2) * .6 * (s.lab == 0)); o = [*q]
    for x_ in (1, -1):
        k0 = (n - 1) / 2 + x_ * (n - 1) * -.25; e = fuse([slab(circle(.092, 14), .010, .003, edge), at(slab(circle(.072, 12), .018, .003, '#2c2a5c'), (0, 0, 0)), at(glow(slab(circle(.046, 10), .026, .004, eye_), None, .22), (0, 0, 0)), at(slab(circle(.020, 8), .034, .004, '#2c2a5c'), (0, 0, 0)), at(glow(ball((.018, -.018, .020), (.010, .005, .010), 'white', 5, 3), None, .1), (0, 0, 0))]); o.append(N.on(e, k0, row=3.0, out=.004)); o.append(N.on(fuse([slab(circle(.040, 10), .010, .003, edge), glow(slab(circle(.024, 8), .018, .003, 'pink'), None, .30)]), k0 + x_ * -2.2, row=1.75, out=.004))
    return o, N
def moss_mound(p, side=1, r=(.118, .132, .082), seed=0, cols=('moss', 'leaf2', 'leafdark'), caps=3, fern=True):
    """a cushion of moss on a shoulder, with small mushrooms and a fern in it"""
    g = rng(seed + 4); c = V(side * .168, .022, 1.490); b = ball(c, r, cols[0], 11, 7, .16, seed); spots(b, cols[2], seed, 16, .42, .1, .8); dye(b, cols[1], ss(.02, .065, b.p[:, 2] - c[2]) * .65); o = [b]
    for i in range(16): d = unit(V(g.normal(), g.normal(), abs(g.normal()) * .8 + .15)); q = c + d * r * .97; o.append(at(ball((0, 0, 0), (.022, .022, .016), cols[i % 3], 5, 3), q, aim(d)))
    for i in range(caps): a = i * 2.2 + seed; d = V(math.cos(a) * .5, math.sin(a) * .55, .9); q = c + unit(d) * r * .92; o.append(at(mushroom(.062 + .018 * (i % 2), .026 + .006 * (i % 2), ('#ff9a5a', '#ff7ab0', '#8ff0e0')[(i + seed) % 3], dots='#fff3d6', n=7, seed=i, a=.55), q, R(g.uniform(-14, 14), side * 14, 0)))
    if fern:
        for i in range(5): o.append(at(leaf(.150, .046, 'leaf' if i % 2 else 'leaf2', .55, .2, 3, None, .45, 0, .004), c + V(side * .02, .04, r[2] * .8), aim_flat(i * 72 + 20, 52)))
    return (fuse(o), 'Spine2')
def nest(r=.115, seed=1, eggs=3):
    """a bird's nest lying on z 0"""
    g = rng(seed); o = [turn([(r * .60, .000), (r * 1.0, .014), (r * 1.10, .040), (r * .98, .062), (r * .76, .056), (r * .60, .030), (0, .024)], 12, '#a8703c')]; k = np.arctan2(o[0].p[:, 1], o[0].p[:, 0]); dye(o[0], '#6e4636', ss(.1, .8, np.sin(k * 9 + o[0].p[:, 2] * 130)) * .75)
    for i in range(17): a = g.uniform(0, TAU); d = V(-math.sin(a), math.cos(a), g.uniform(-.25, .35)); c = V(math.cos(a), math.sin(a), 0) * r * g.uniform(.90, 1.10) + V(0, 0, g.uniform(.018, .062)); l = g.uniform(.06, .11); o.append(pipe([c - d * l * .7, c + V(math.cos(a), math.sin(a), 0) * .012, c + d * l], [.006, .0055, .002], 4, 2, ('#d9a05a', '#8a5a3c', '#e8c070')[i % 3], ends=('flat', 'tip')))
    for i in range(eggs): a = i / eggs * TAU + .4; o.append(at(ball((0, 0, 0), (.024, .024, .031), '#8fdcea', 7, 5), (math.cos(a) * r * .34, math.sin(a) * r * .34, .052), (24, 0, math.degrees(a))))
    return fuse(o)
def crook_lantern(p, side=-1, light='amber', wood='barkviolet', big=1.5, high=2.17):
    """a crooked staff strapped to the back; it rises over a shoulder and holds a great lantern beside the head"""
    x = side; c = [V(-x * .10, .20, .82), V(x * .02, .235, 1.12), V(x * .20, .215, 1.48), V(x * .33, .17, 1.84), V(x * .38, .06, high - .03), V(x * .42, -.09, high + .035), V(x * .455, -.21, high - .03), V(x * .43, -.27, high - .11), V(x * .385, -.235, high - .105)]; s = wood_(pipe(c, [.017, .022, .021, .019, .018, .016, .014, .012, .009], 7, 22, wood, ends=('round', 'round')), wood, 3, 22); K = c[6] + V(0, 0, -.012); o = [s, pipe([K, K + V(0, 0, -.05)], .0045, 4, 2, 'gold'), at(lantern(big, 'brass', light, .13), K + V(0, 0, -.045))]
    for i, t in enumerate((.42, .55, .70)): q = spline(np.array(c), t); o.append(at(leaf(.11, .050, ('teal', 'leaf2', 'leaf')[i], .3, .2, 3, None, .45, 0, .005), q, aim_flat(60 + i * 130, 30)))
    o.append(at(mushroom(.06, .030, 'pink', n=8, a=.5, seed=2), spline(np.array(c), .62) + V(x * .012, -.01, .01), R(0, x * 50, 0))); return (fuse(o), 'Spine2')
def bird_wing(L, W, col, tip, side): return at(leaf(L, W, col, .10, .10, 3, tip, .45, 0, .010), (0, 0, 0), R(0, 0, 180 - side * 6) @ R(8, side * 72, 0))
def goose(k=1.0, look=-20, body=True):
    """white, very much in charge; sits on z 0, faces -y"""
    b = ball((0, .06, .10), (.105, .150, .100), '#fbf6ff', 11, 7); dye(b, '#c9c2ea', ss(-.02, -.09, b.p[:, 2] - .10) * .7); o = [b, horn([(0, .18, .125), (0, .25, .175)], .050, 6, '#fbf6ff', 3)] if body else []
    n = pipe([(0, -.035, .13), (0, -.095, .23), (0, -.085, .335), (0, -.090, .400)], [.050, .034, .030, .032], 8, 9, '#fbf6ff'); h = [ball((0, 0, 0), (.040, .046, .038), '#fbf6ff', 9, 7), horn([(0, -.036, -.004), (0, -.078, -.012), (0, -.098, -.018)], .020, 6, 'orange', 4, .30, flat=.62), ball((0, -.040, .010), (.017, .014, .013), 'orange', 6, 4)]
    for x in (1, -1): h += [ball((x * .034, -.016, .012), (.007, .009, .010), 'ink', 6, 4), ball((x * .039, -.020, .016), .0032, 'white', 4, 3), pipe([(x * .034, -.030, .030), (x * .040, -.012, .026)], .0045, 4, 1, '#cfc6ee')]
    o += [n, at(fuse(h), (0, -.092, .420), (4, 0, look))]
    if body: o += [at(bird_wing(.19, .11, '#e6e0fa', '#b9b2e6', x), (x * .088, -.02, .135)) for x in (1, -1)]
    return at(fuse(o), k=k)
def gull(k=1.0, look=16):
    """stands on z 0, faces -y"""
    f = Field((-.07, -.10, .0), (.07, .13, .24), .0085); f.ell((0, .012, .085), (.043, .070, .045), 0, R(14, 0, 0)); f.limb((0, -.03, .11), (0, -.045, .165), .026, .022, .03); f.ell((0, -.052, .178), (.028, .033, .027), .012); b = blob(f, 230, '#fdfaff'); dye(b, '#cbd2ee', ss(.070, .045, b.p[:, 2]) * .6); o = [b, horn([(0, -.078, .176), (0, -.112, .172), (0, -.122, .158)], .013, 5, 'amber', 4, .1), ball((0, -.112, .163), (.004, .005, .004), 'red', 4, 3)]
    for x in (1, -1): o += [ball((x * .022, -.066, .186), (.007, .007, .009), 'ink', 6, 4), ball((x * .026, -.071, .190), .0028, 'white', 4, 3), at(bird_wing(.150, .070, '#a9b8dc', '#4a5688', x), (x * .040, -.030, .112)), pipe([(x * .018, .012, .050), (x * .018, .004, .004)], .0048, 4, 1, 'orange'), at(slab([(0, 0), (.016, -.034), (-.016, -.034)], .006, .002, 'orange'), (x * .018, .004, .003), (90, 0, 0))]
    o.append(at(leaf(.075, .046, '#fdfaff', .05, .05, 2, '#4a5688', .6, 0, .006), (0, .070, .072), R(0, 0, 180) @ R(8, 0, 0))); return at(fuse(o), k=k)
def bat(k=1.0, col='#7a5aa8'):
    """asleep, hanging by its feet from the nought, wrapped in its wings"""
    b = ball((0, 0, -.075), (.030, .026, .050), col, 8, 6); h = ball((0, -.006, -.135), (.026, .024, .023), sunny(C(col), .4), 8, 6); o = [b, h, ball((0, -.030, -.139), .0050, 'pink', 5, 3)]
    for x in (1, -1): o += [at(leaf(.110, .058, dusky(C(col), .7), -.12, .32, 4, '#4a3a78', .45, 0, .005), (x * .017, -.012, -.018), R(0, 0, x * 26) @ R(90, 0, 0)), horn([(x * .014, 0, -.150), (x * .026, -.004, -.186)], .013, 5, col, 3), pipe([(x * .016, -.027, -.136), (x * .011, -.030, -.133), (x * .006, -.029, -.136)], .0022, 3, 3, 'ink'), pipe([(x * .010, 0, -.03), (x * .010, -.002, .002)], .004, 4, 1, 'ink')]
    return at(fuse(o), k=k)
def mole(k=1.0):
    """looks out of a pocket: head and paws over z 0, faces -y; a small lamp on its brow"""
    c = '#6a5a86'; o = [ball((0, 0, .028), (.036, .033, .042), c, 9, 6), horn([(0, -.026, .034), (0, -.058, .032)], .015, 6, '#c9a8c0', 3, .35), ball((0, -.060, .033), .0085, 'pink', 6, 4), pipe([(-.036, .004, .046), (0, -.030, .058), (.036, .004, .046)], .0045, 4, 5, 'leather'), glow(ball((0, -.034, .062), (.010, .008, .010), 'yellow', 7, 4), None, .1)]
    for x in (1, -1): o += [ball((x * .015, -.028, .044), .0036, 'ink', 5, 3), ball((x * .026, -.030, .004), (.013, .012, .015), 'pink', 6, 4)]
    return at(fuse(o), k=k)
def salamander(k=1.0, col='#ff8a3a'):
    """a fire newt asleep, curled over a shoulder along -y..y; it glows"""
    P = [(-.015, -.120, -.050), (.005, -.078, .010), (0, -.02, .026), (.004, .05, .018), (-.022, .105, -.028), (-.055, .125, -.095)]; b = pipe(P, [.020, .026, .031, .027, .014, .004], 7, 14, col, ends=('round', 'tip')); dye(b, 'yellow', ss(.35, .9, np.sin(b.p[:, 1] * 95 + b.p[:, 0] * 40)) * .8); glow(b, None, .35); H = V(-.018, -.142, -.066); h = ball(H, (.026, .034, .021), col, 8, 6); glow(h, None, .4); o = [b, h]
    for x in (1, -1): o += [pipe([H + V(x * .022, -.010, .010), H + V(x * .014, -.020, .013), H + V(x * .006, -.026, .013)], .0024, 3, 3, 'ink'), pipe([V(x * .020, -.055, .004), V(x * .052, -.060, -.018), V(x * .058, -.078, -.034)], [.010, .008, .009], 5, 4, col), pipe([V(x * .020, .055, .002), V(x * .050, .066, -.022), V(x * .054, .050, -.040)], [.010, .008, .009], 5, 4, col)]
    return at(fuse(o), k=k)
def fennec(k=1.0, col='#ffd9a0'):
    """a small desert fox's head and paws looking out of a bag; over z 0, faces -y"""
    o = [ball((0, 0, .045), (.044, .040, .040), col, 9, 7), horn([(0, -.030, .036), (0, -.068, .028)], .021, 6, '#fff3dc', 4, .2), ball((0, -.069, .030), .0075, 'ink', 6, 4), ball((0, .012, .0), (.036, .032, .034), col, 7, 5)]
    for x in (1, -1): e = at(leaf(.120, .066, col, -.10, .30, 3, '#e8a868', .40, 0, .006), (x * .020, .004, .068), R(0, x * 25, 0) @ R(0, 0, 180 - x * 24) @ R(-86, 0, 0)); o += [e, at(leaf(.092, .036, 'pink', -.10, .30, 3, None, .40, 0), (x * .022, -.003, .074), R(0, x * 25, 0) @ R(0, 0, 180 - x * 24) @ R(-86, 0, 0)), ball((x * .021, -.031, .052), (.0085, .006, .0105), 'ink', 7, 5), ball((x * .024, -.037, .057), .0030, 'white', 4, 3), ball((x * .024, -.034, .004), (.012, .014, .010), col, 6, 4)]
    return at(fuse(o), k=k)
def hare(k=1.0, col='#fdfaff'):
    """a white kit in a hood: head and paws over z 0, faces -y"""
    o = [ball((0, 0, .040), (.037, .040, .036), col, 9, 7), ball((0, .015, .0), (.036, .034, .034), col, 7, 5), ball((0, -.039, .040), .0055, 'pink', 5, 3)]
    for x in (1, -1): o += [pipe([(x * .014, .006, .066), (x * .024, .016, .112), (x * (.032 if x > 0 else .058), .024 - .02 * (x < 0), .160 if x > 0 else .128)], [.010, .017, .007], 6, 6, col, flat=.45, up=(0, 1, .1)), pipe([(x * .016, -.001, .074), (x * .024, .008, .110), (x * (.030 if x > 0 else .048), .016 - .02 * (x < 0), .142 if x > 0 else .122)], [.004, .009, .003], 4, 5, 'pink', flat=.4, up=(0, 1, .1)), ball((x * .021, -.027, .049), (.0085, .0075, .0105), 'ink', 7, 5), ball((x * .024, -.034, .054), .0030, 'white', 4, 3), ball((x * .020, -.034, .004), (.012, .013, .010), col, 6, 4)]
    return at(fuse(o), k=k)
def stoat(p, col='#fff6ea', z=1.530, r=.150):
    """a white stoat asleep round her neck: its black tail's tip hangs before on one side, its head lies on the other"""
    a = np.linspace(48, 300, 11); P = [(r * math.sin(rad(t)), .022 - (r - .006) * math.cos(rad(t)), z - .020 * math.cos(rad(t)) + .004 * math.sin(i)) for i, t in enumerate(a)]; b = pipe(P, [.022, .030, .033, .034, .034, .034, .033, .031, .028, .020, .015], 7, 20, col); H = np.array(P[0]) + V(-.012, -.026, .010); h = ball(H, (.027, .034, .024), col, 8, 6); o = [b, h, ball(H + V(-.006, -.034, .0), .006, 'pink', 5, 3)]
    for x in (1, -1): o += [ball(H + V(x * .018, .010, .020), (.009, .005, .010), col, 6, 4), pipe([H + V(x * .020, -.018, .007), H + V(x * .013, -.027, .005), H + V(x * .007, -.030, .008)], .0023, 3, 3, 'ink')]
    T = np.array(P[-1]); t = pipe([T, T + V(-.008, -.030, -.030), T + V(-.010, -.036, -.100), T + V(-.004, -.042, -.165)], [.016, .017, .018, .008], 6, 8, col, ends=('round', 'tip')); dye(t, '#3a2f58', ss(T[2] - .100, T[2] - .125, t.p[:, 2])); o.append(t); return [(fuse(o), 'Spine2')]
def crab(k=1.0, col='#ff6a4a'):
    """lies flat, its belly on z 0, its claws to -y"""
    b = ball((0, 0, .018), (.048, .036, .020), col, 10, 5); dye(b, '#ffd0a0', ss(.012, .002, b.p[:, 2])); o = [b]
    for x in (1, -1):
        o += [pipe([(x * .036, -.018, .018), (x * .066, -.036, .024), (x * .058, -.064, .026)], [.010, .009, .010], 5, 5, col), ball((x * .052, -.080, .028), (.018, .021, .013), col, 7, 5), horn([(x * .044, -.094, .029), (x * .036, -.112, .031)], .009, 5, col, 2), horn([(x * .060, -.094, .029), (x * .054, -.114, .031)], .008, 5, col, 2), pipe([(x * .014, -.032, .026), (x * .016, -.038, .048)], .0032, 4, 1, col), ball((x * .016, -.039, .050), .0072, 'ink', 6, 4)]
        for i in range(3): o.append(pipe([(x * .040, .004 + i * .014, .016), (x * .072, .010 + i * .022, .030), (x * .086, .012 + i * .030, .002)], [.0062, .005, .0025], 4, 4, col))
    return at(fuse(o), k=k)
def puffin(k=1.0):
    """head and breast looking out of a pocket: over z 0, faces -y"""
    b = ball((0, 0, .02), (.036, .034, .050), '#3a3a6c', 9, 6); dye(b, 'white', ss(-.004, -.016, b.p[:, 1])); h = ball((0, -.004, .082), (.030, .032, .030), '#3a3a6c', 9, 7); dye(h, 'white', np.exp(-(((np.abs(h.p[:, 0]) - .022) / .014) ** 2 + ((h.p[:, 2] - .082) / .018) ** 2)) * ss(.01, -.01, h.p[:, 1]) * 2); q = at(slab([(-.004, -.017), (.032, -.012), (.047, .000), (.032, .014), (-.004, .019)], .018, .005, 'orange'), (0, -.026, .080), (0, 0, -90)); dye(q, 'yellow', ss(-.042, -.036, q.p[:, 1]) * 0 + np.exp(-((q.p[:, 1] + .036) / .005) ** 2)); dye(q, '#4a6ab8', ss(-.034, -.026, q.p[:, 1])); o = [b, h, q]
    for x in (1, -1): o += [ball((x * .0265, -.016, .089), (.004, .006, .006), 'ink', 6, 4), at(bird_wing(.075, .040, '#3a3a6c', None, x), (x * .034, -.006, .040))]
    return at(fuse(o), k=k)
def camel_toy(k=1.0):
    """a carved camel hanging by a cord from the nought, with a very superior face"""
    c = '#e8a860'; f = Field((-.05, -.12, -.24), (.05, .11, -.02), .0072); f.ell((0, .02, -.135), (.026, .058, .030)); f.ell((0, .02, -.100), (.019, .028, .030), .02); f.chain([(0, -.032, -.130), (0, -.070, -.120), (0, -.078, -.070)], [.018, .014, .013], .01); f.ell((0, -.094, -.062), (.015, .027, .013), .01); [f.limb((x * .015, y, -.145), (x * .017, y, -.215), .010, .008, .01) for x in (1, -1) for y in (-.018, .058)]; b = blob(f, 230, c); cl = at(slab([(-.034, -.030), (.034, -.030), (.030, .030), (-.030, .030)], .008, .002, 'coral'), (0, .02, -.128)); o = [b, pipe([(0, .02, -.075), (0, 0, 0)], .0028, 3, 2, 'rope')]
    for x in (1, -1): o += [ball((x * .0125, -.092, -.056), .0030, 'ink', 5, 3), at(slab(circle(.022, 8), .006, .002, 'coral' if x > 0 else 'coral'), (x * .0275, .02, -.130), (0, 0, 90)), horn([(x * .009, -.078, -.066), (x * .015, -.070, -.040)], .007, 4, c, 2)]
    return at(fuse(o), k=k)
def eel(P, r=.018, col='#5a4a8a', belly='#e8c86a'):
    s = pipe(P, [r * 1.0, r * .92, r, r * .8, r * .5], 7, 14, col); H = V(P[0]); o = [s]; d = unit(V(P[0]) - V(P[1])); 
    u = unit(np.cross(d, (0, 0, 1))); [o.extend([ball(H + u * x * r * .75 + d * r * .5 + V(0, 0, r * .3), r * .28, 'yellow', 5, 4), ball(H + u * x * r * .95 + d * r * .6 + V(0, 0, r * .3), r * .15, 'ink', 4, 3)]) for x in (1, -1)]; return fuse(o)
# ================================================================ the sand
def headcloth(p, col, rim, z=1.752, tilt=16, z1=1.14, n=17, band_='gold', lining=None, wide=1.0):
    """a cloth over the hair, a band of gold round it, falling behind to z1"""
    h = hat([(z, .121, .141), (z + .020, .126, .147), (z + .062, .118, .136), (z + .100, .086, .100, 0, .018)], n=18, tilt=tilt, tip=(0, .030, z + .118)); s = h.skin(col, np.repeat([[1], [0], [0], [0]], 18, 1), [col, band_], fold=0); metal(s[0], 'gold', (s[0].lab == 1) * 1.0); T = np.linspace(0, 1, 7); rows = [(z + .030, .126, .150, .012, 72), (z - .040, .134, .158, .014, 78), (z - .130, .142, .160, .020, 86), (1.520, .165, .158, .030, 96), (1.400, .215, .178, .040, 106), (lerp(1.400, z1, .5), .245 * wide, .200, .045, 110), (z1, .270 * wide, .222, .045, 112)]; P = []
    for zz, rx, ry, y0, a0 in rows: th = np.linspace(a0, 360 - a0, n); w = 1 + .055 * np.cos(rad(th) * 9) * ss(1.55, 1.25, zz); P.append(np.stack([np.sin(rad(th)) * rx * w, y0 - np.cos(rad(th)) * ry * w, np.full(n, zz) + (.020 * np.cos(rad(th)) if zz > 1.6 else 0)], 1))
    P = np.array(P); t = ss(1.44, 1.60, P[..., 2]).ravel(); W = p.c.m.share(Skin(np.zeros((len(t), 3)), [[0, 0, 0]]), {'Head': t, 'Spine2': 1 - t}); N = Net(P, W, False, False, None); N.up = bool((N.N * (P - V(0, .03, 0)) * [1, 1, 0]).sum() < 0); N._n = None; N.fold = np.tile(np.cos(rad(np.linspace(100, 260, n)) * 9), (7, 1)) * ss(1.6, 1.3, P[..., 2]); lab = np.zeros((6, n - 1), int); lab[-1] = 1
    q = N.skin(col, lab, [col, rim], hem=.010, lining=lining or hexc(dusky(C(col), .4)), fold=.5); p.under(z, tilt); p.hat = h; p.cloth = N; return [s, *q]
def jug(k=1.0, col='turquoise', kind='gold'):
    """a water jar on z 0; its water shines"""
    b = turn([(.050, 0), (.085, .045), (.098, .105), (.080, .165), (.045, .200), (.042, .230), (.060, .250)], 12, col); dye(b, '#ffe6b0', np.exp(-((b.p[:, 2] - .115) / .014) ** 2)); o = [b, glow(turn([(.0545, .243), (.0, .246)], 12, 'cyan'), None, .15), metal(turn([(.058, .244), (.066, .250), (.064, .260), (.056, .256)], 12), kind)]
    for x in (1, -1): o.append(pipe([(x * .050, 0, .215), (x * .110, 0, .215), (x * .122, 0, .160), (x * .094, 0, .125)], .0095, 5, 7, col))
    for i in range(6): t = i / 6 * TAU; o.append(at(slab([(0, -.022), (.013, 0), (0, .022), (-.013, 0)], .008, .002, 'coral'), (math.sin(t) * .0995, -math.cos(t) * .0995, .105), (0, 0, math.degrees(t))))
    return at(fuse(o), k=k)
def carpet(L=.62, r=.055, cols=('#c8323f', '#f2b83a', '#2f3f9f')):
    """rolled up, its length along x"""
    s = pipe([(-L / 2, 0, 0), (-L / 4, 0, 0), (0, 0, 0), (L / 4, 0, 0), (L / 2, 0, 0)], r, 8, 12, cols[0], ends=('flat', 'flat')); x = np.abs(s.p[:, 0]) / (L / 2); [dye(s, c, (np.abs(x - m) < w) * 1.0) for c, m, w in ((cols[1], .86, .07), (cols[2], .55, .09), (cols[1], .30, .05), (cols[2], .0, .09))]; o = [s]
    for k in (1, -1):
        o.append(at(pipe([(0, math.cos(a) * r * (1 - a / 16), math.sin(a) * r * (1 - a / 16)) for a in np.linspace(0, 12, 13)], .0045, 3, 9, cols[1], ends=(None, None)), (k * (L / 2 + .003), 0, 0))); [o.append(pipe([(k * L / 2, r * .7 * math.cos(b), r * .7 * math.sin(b)), (k * (L / 2 + .045), r * .85 * math.cos(b), r * .85 * math.sin(b) - .012)], [.006, .003], 3, 1, cols[1])) for b in (0, 1.57, 3.14, 4.7)]
    return fuse(o)
def cushion(w=.34, h=.12, col='coral', trim='gold'): b = box((w, w * .8, h), .045, col, (2, 2, 1), top=.9, belly=.10); return fuse([b, *[pipe([(x * w * .47, y * w * .37, 0), (x * w * .56, y * w * .44, -.035)], [.008, .013], 5, 2, trim) for x in (1, -1) for y in (1, -1)]])
def genie_lamp(k=1.0): return at(fuse([metal(turn([(.030, 0), (.020, .012), (.052, .030), (.058, .052), (.036, .074), (.012, .086), (.012, .098), (0, .102)], 10), 'gold'), metal(pipe([(.045, 0, .044), (.090, 0, .052), (.120, 0, .082)], [.020, .012, .009], 6, 6), 'gold'), metal(pipe([(-.050, 0, .060), (-.098, 0, .066), (-.092, 0, .024), (-.050, 0, .034)], .006, 4, 7), 'gold'), glow(ball((.124, 0, .096), (.010, .010, .017), 'cyan', 6, 5), None, .0)]), k=k)
def cage(k=1.0):
    """a small golden cage hanging from the nought, a bird in it"""
    o = [metal(turn([(.052, -.170), (.060, -.166), (.060, -.150), (.052, -.146)], 9), 'gold'), metal(pipe([(0, 0, 0), (0, 0, -.022)], .006, 5, 1), 'gold')]
    for i in range(6): a = i / 6 * TAU; c, s = math.cos(a), math.sin(a); o.append(metal(pipe([(.056 * c, .056 * s, -.150), (.058 * c, .058 * s, -.080), (.034 * c, .034 * s, -.032), (0, 0, -.018)], .0034, 3, 4), 'gold'))
    o.append(at(chick(.72, '#ff7a5a', '#ffd84a'), (0, 0, -.148), (0, 0, 40))); return at(fuse(o), k=k)
def parasol(r=.46, h=.17, cols=('#ff7a5a', '#fff0d0'), n=16, trim='gold'):
    """open, its middle at the nought (the top of its pole)"""
    th = np.arange(n) / n * 360; P = []
    for k, z in ((.03, h), (.35, h * .86), (.70, h * .48), (1.0, 0)): rr = r * k * (1 - (.06 * (np.arange(n) % 2) if k == 1 else 0)); P.append(np.stack([np.sin(rad(th)) * rr, -np.cos(rad(th)) * rr, np.full(n, z - h) - (.028 * (np.arange(n) % 2 == 0) if k == 1 else 0)], 1))
    N = Net(np.array(P), 'Spine2', True, False, th); N.up = N.N[..., 2].mean() < 0; N._n = None; lab = np.tile((np.arange(n) // 2) % 2, (3, 1)); q = N.skin(cols[0], lab, list(cols), fold=0, lining=hexc(dusky(C(cols[0]), .5)), hem=.008); o = [k for k, _ in q]; o.append(metal(at(turn([(.012, 0), (.022, .012), (.016, .030), (0, .058)], 8), (0, 0, -.006)), trim))
    for i in range(0, n, 2): a = rad(th[i]); o.append(metal(ball((math.sin(a) * r, -math.cos(a) * r, -h - .040), (.012, .012, .016), 'gold', 5, 4), trim))
    return fuse(o)
def bazaar():
    """all he sells: its back (towards him) at y 0, its middle at the nought"""
    o = [at(box((.40, .24, .34), .030, '#2f3f9f', (2, 1, 2)), (0, .15, -.12))]
    for x in (-.17, .17): o += [metal(crisp(box((.050, .262, .362), .010, 'gold', (1, 1, 1), (x, .15, -.12)), 30), 'gold')]
    for i, (x, z, c) in enumerate(((-.08, -.05, 'coral'), (.08, -.05, 'cyan'), (0, -.17, 'yellow'))): o.append(at(lozenge(.034, .046, c), (x, .277, z), (0, 0, 180)))
    o += [at(cushion(.38, .10, '#ff7a5a'), (0, .15, .10)), at(cushion(.33, .09, '#8a4ab8'), (.015, .15, .185), (0, 0, 14)), at(carpet(.66, .058), (0, .11, .285)), at(carpet(.60, .052, ('#1f9aa0', '#ffe2a0', '#c8323f')), (.02, .215, .270), (0, 0, 4)), at(genie_lamp(1.25), (.10, .16, .335), (0, 0, 60))]
    pole = V(-.135, .17, 0); o.append(wood_(pipe([pole + V(0, 0, -.28), pole + V(0, 0, 1.13)], .013, 6, 4, 'redwood'), 'redwood', 2, 22)); o.append(at(parasol(), pole + V(.10, -.06, 1.15), (6, 6, 11))); K = pole + V(.10, -.06, 1.15)
    for d, s in ((V(.40, .16, -.30), at(lantern(.75, 'brass', 'coral', .10), (0, 0, 0))), (V(-.30, .30, -.24), cage(1.1)), (V(.20, .43, -.24), lamplet(1.7, 'cyan', 'brass'))): o += [pipe([K + d + V(0, 0, .08), K + d], .0035, 3, 1, 'rope'), at(s, K + d)]
    o += [at(teapot(1.15, '#e8a03a', '#2f3f9f'), (-.285, .15, -.05), (0, 14, 90)), at(camel_toy(1.15), (.245, .17, .02), (0, 0, 20)), at(jug(.62), (-.235, .19, -.33), (0, 0, 0)), at(crisp(slab(circle(.075, 11), .014, .004, 'gold'), 30), (.225, .20, -.17), (0, 10, 90))]; metal(o[-1], 'copper'); return fuse(o)
def curved_sword(L=.74, col='#2f3f9f'):
    """in its scabbard, hanging from the nought and curving backward"""
    P = [(0, 0, 0), (0, .02, -L * .35), (0, .085, -L * .70), (0, .19, -L)]; s = pipe(P, [.027, .030, .034, .030, .010], 7, 9, col, flat=.42, up=(1, 0, 0)); o = [s]
    for t in (.02, .45, .93): q = spline(np.array(P), t); d = unit(spline(np.array(P), min(1, t + .02)) - spline(np.array(P), max(0, t - .02))); o.append(metal(at(turn([(.032, -.016), (.036, -.010), (.036, .010), (.032, .016)], 9, 'gold', (.55, 1.05)), q, aim(-d)), 'gold'))
    o += [metal(crisp(box((.030, .150, .022), .008, 'gold', (1, 2, 1), (0, -.005, .018)), 40), 'gold'), pipe([(0, -.004, .03), (0, -.012, .10), (0, .008, .150)], [.013, .015, .016], 6, 5, 'coral'), metal(ball((0, .014, .162), (.018, .024, .017), 'gold', 7, 5), 'gold')]; return fuse(o)
def sunshield(r=.30):
    """a round shield, its face to -y: a sun in gold on indigo"""
    b = at(turn([(r, .010), (r * 1.03, .022), (r * .98, .036), (r * .70, .056), (r * .30, .072), (0, .074)], 20, '#2f3f9f'), (0, 0, 0), (90, 0, 0)); o = [b, metal(at(turn([(r * .99, .000), (r * 1.06, .012), (r * 1.05, .034), (r * .95, .044), (r * .94, .034)], 20), (0, 0, 0), (90, 0, 0)), 'gold')]
    for i in range(12): a = i * 30; l = .82 if i % 2 == 0 else .62; o.append(at(metal(crisp(slab([(-.026, r * .30), (.026, r * .30), (0, r * l)], .012, .004), 25), 'gold'), (0, -.060, 0), (0, a, 0)))
    o += [metal(at(turn([(r * .34, .0), (r * .33, .024), (r * .20, .046), (0, .054)], 14), (0, -.052, 0), (90, 0, 0)), 'gold'), glow(at(ball((0, 0, 0), (.032, .020, .032), 'coral', 9, 6), (0, -.106, 0)), None, .3)]; return fuse(o)
def spear(L=2.05, col='coral'):
    z = L / 2; o = [wood_(pipe([(0, 0, -z), (0, 0, z - .24)], [.015, .016], 6, 6), 'redwood', 2, 22), metal(crisp(slab([(-.022, z - .24), (.022, z - .24), (.052, z - .14), (0, z + .06), (-.052, z - .14)], .022, .009), 25), 'steel'), metal(turn([(.020, z - .30), (.027, z - .29), (.027, z - .25), (.018, z - .23)], 8), 'gold'), metal(horn([(0, 0, -z + .03), (0, 0, -z - .07)], .017, 6, 'gold', 2), 'gold')]; w = np.linspace(0, 1, 6); P = [np.stack([np.full(6, 0) + .34 * t, .022 * np.sin(t * 6 + w * .5), z - .33 - w * .15 * (1 - .75 * t) - t * .035], 1) for t in np.linspace(.03, 1, 7)]; N = Net(np.array(P), 'Spine2', False, False, None); s = N.skin(col, fold=0)[0]; dye(s, 'gold', (np.repeat(np.linspace(0, 1, 7), 6) > .9) * 1.0); b = copy(s); b.f = b.f[:, ::-1]; b.n = None; b.p = b.p + [0, .004, 0]; o += [s, b]; return fuse(o)
def lizard(k=1.0, col='#ffd23a'):
    """basking on z 0, faces -y"""
    b = pipe([(0, -.030, .012), (0, .010, .014), (.004, .045, .010), (.022, .085, .006), (.012, .120, .004)], [.013, .016, .011, .006, .002], 6, 10, col, ends=('round', 'tip')); dye(b, 'coral', ss(.3, .9, np.sin(b.p[:, 1] * 150)) * .8); h = ball((0, -.046, .019), (.013, .018, .011), col, 7, 5); o = [b, h]
    for x in (1, -1): o += [ball((x * .010, -.052, .026), .0048, 'ink', 5, 4), pipe([(x * .010, -.018, .010), (x * .030, -.028, .010), (x * .034, -.042, .002)], [.0055, .004, .005], 4, 4, col), pipe([(x * .010, .022, .010), (x * .032, .030, .010), (x * .036, .016, .002)], [.0055, .004, .005], 4, 4, col)]
    return at(fuse(o), k=k)
def scales(p, col='gold', kind='gold', z0=1.02, z1=1.32, rows=6, n=20, out=.036, cols=None):
    """a coat of scales round the body, from under the arms to the hips"""
    o = []
    for r in range(rows):
        z = lerp(z1, z0, r / (rows - 1)); th = (np.arange(n) + .5 * (r % 2)) / n * 360; R_ = p.c.torso(th, np.full(n, z)) + out + .004 * (r % 2); d = np.stack([np.sin(rad(th)), -np.cos(rad(th)), th * 0], 1); c = d * R_[:, None] + [0, .012, z]; w = R_ * TAU / n * .62; h = (z1 - z0) / (rows - 1) * 1.25; t = np.stack([np.cos(rad(th)), np.sin(rad(th)), th * 0], 1)
        for i in range(n): q = np.array([c[i] - t[i] * w[i], c[i] - t[i] * w[i] * .92 - [0, 0, h * .62] + d[i] * .008, c[i] - [0, 0, h] + d[i] * .012, c[i] + t[i] * w[i] * .92 - [0, 0, h * .62] + d[i] * .008, c[i] + t[i] * w[i], c[i] - [0, 0, h * .5] + d[i] * .016]); s = Skin(q, [(5, 0, 1), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 0)]); s.normals(); o.append(s)
    s = fuse(o); (s.normals()[:, :2] * (s.p[:, :2] - [0, .012])).sum() < 0 and (s.__setattr__('f', s.f[:, ::-1]), s.__setattr__('n', None), s.normals()); metal(s, kind); return (s, p.c.wear(s.p - s.n * .03))
# ================================================================ the marsh
def reed_cape(p, col='#c9b25a', dark='#8a7a3a', rows=((0, 24, .30), (1, 22, .24)), seed=0, front=-6, side=26, back=-24, band_='#7a4a9a'):
    """a rain cape of reeds in two layers"""
    g = rng(seed + 9); q, Y = mantle(p, dark, front, side, back, 26, 4, 7, .006, seed, out=(.030, .046), behind=(.038, .058)); o = [*q]
    for r, n, L in rows:
        for i in range(n): a = (i + .5 * r + g.uniform(-.2, .2)) / n * 360; l = L * g.uniform(.82, 1.15); w = .046 * g.uniform(.8, 1.2); s = slab([(-w * .4, 0), (w * .4, 0), (w * .5, -l * .55), (w * .1, -l), (-w * .3, -l * .92), (-w * .5, -l * .5)], .008, .002, (col, '#dcc878', '#a89a48', '#8fa85a')[int(g.randint(4))]); dye(s, dark, ss(-l * .5, -l, s.p[:, 2]) * .6); o.append(Y.on(s, a, row=1.9 - 1.6 * r, out=.012 + .014 * r, turn=g.uniform(-7, 7)))
    o.append(scarf(p, band_, .026, 1.496, seg=12, n=6)[0]); return o, Y
def tadjar(k=1.0):
    """a jar hanging from the nought: two tadpoles that shine"""
    o = [metal(turn([(.030, -.030), (.036, -.024), (.036, -.008), (.0, -.004)], 10), 'brass'), pipe([(-.030, 0, -.02), (0, 0, .012), (.030, 0, -.02)], .004, 4, 5, 'rope'), glow(turn([(.0, -.128), (.040, -.124), (.050, -.100), (.050, -.060), (.032, -.034)], 11, '#7af0b0'), None, .42)]
    for x, z, s in ((.014, -.070, 1), (-.016, -.098, -1)): o += [glow(ball((x, -.050, z), (.013, .006, .011), '#fff6a0', 7, 5), None, .0), glow(pipe([(x + s * .010, -.050, z), (x + s * .022, -.048, z + .006), (x + s * .032, -.044, z - .002)], [.0055, .004, .0015], 4, 4, '#fff6a0'), None, .0), ball((x - s * .004, -.0565, z + .002), .0028, 'ink', 4, 3)]
    return at(fuse(o), k=k)
def creel(k=1.0):
    """a tall eel basket for the back: its back at y 0, its middle at the nought; two eels look out"""
    b = turn([(.090, -.30), (.125, -.27), (.140, -.05), (.115, .16), (.085, .235), (.100, .275)], 13, '#b98a4a', (1, .86)); a = np.arctan2(b.p[:, 1], b.p[:, 0]); dye(b, '#6e4a34', ss(-.2, .6, np.sin(a * 6.5 + (np.round(b.p[:, 2] / .045) % 2) * math.pi)) * .7); o = [b, at(turn([(.082, .262), (.110, .268), (.112, .292), (.084, .296)], 13, '#e0b060', (1, .86)), (0, 0, 0)), *[turn([(r, z - .012), (r + .012, z - .008), (r + .012, z + .008), (r, z + .012)], 13, '#7a4a9a', (1, .86)) for r, z in ((.137, -.10), (.122, .13))]]; q = at(fuse(o), (0, .135, 0))
    return at(fuse([q, eel([(.115, .035, .375), (.085, .060, .395), (.030, .110, .345), (.010, .130, .20)], .022), eel([(-.150, .200, .400), (-.105, .175, .425), (-.040, .150, .36), (-.02, .130, .20)], .020, '#3f7a5a'), at(pipe([(.02, .20, .22), (.05, .235, .36), (.10, .25, .38), (.12, .235, .33)], [.016, .013, .008, .003], 6, 9, '#5a4a8a', ends=('round', 'tip')), (0, 0, 0))]), k=k)
def fishes(cols=('#7ad0c0', '#c9b0f0')):
    """two fish on a string, hanging from the nought"""
    o = [pipe([(-.020, 0, 0), (.0, 0, -.012), (.020, 0, 0)], .005, 4, 3, 'rope')]
    for i, (x, l, c) in enumerate(((-.020, .27, cols[0]), (.034, .22, cols[1]))): b = ball((0, 0, 0), (.017, .034, l * .36), c, 8, 7); dye(b, 'cream', ss(-.004, -.024, b.p[:, 1])); dye(b, dusky(C(c), .7), ss(.010, .030, b.p[:, 1])); f = fuse([b, at(slab([(0, 0), (.034, -.050), (0, -.036), (-.034, -.050)], .008, .002, dusky(C(c), .3)), (0, 0, -l * .34), (0, 0, 90)), at(slab([(0, .02), (.020, -.03), (0, -.05)], .006, .002, dusky(C(c), .3)), (0, .030, 0), (0, 0, 90)), *[ball((k * .013, -.012, l * .24), .0062, 'white', 5, 4) for k in (1, -1)], *[ball((k * .0175, -.013, l * .24), .0032, 'ink', 4, 3) for k in (1, -1)]]); o += [pipe([(0, 0, -.006), (x, 0, -.055)], .0030, 3, 1, 'rope'), at(f, (x, 0, -.050 - l * .36), (0, 0, 24 * (1 - 2 * i)))]
    return fuse(o)
def cattail(h=.34, seed=0): g = rng(seed); return fuse([pipe([(0, 0, 0), (g.uniform(-.02, .02), 0, h * .5), (g.uniform(-.04, .04), .01, h)], .0048, 4, 4, 'leafdark'), pipe([(g.uniform(-.02, .02) * 0, 0, h * .60), (0, .004, h * .88)], [.015, .017, .014], 7, 3, '#8a4a34'), at(leaf(h * .75, .026, 'leaf', .35, .2, 3, None, .45, 0, .004), (0, 0, 0), aim_flat(g.uniform(0, 360), 62))])
def lily(k=1.0): return at(fuse([at(slab(circle(.085, 11), .010, .003, '#4aa84a'), (0, 0, 0), (-90, 0, 0)), at(petals(7, .070, .040, 'white', 34, 'yellow', 'pink', .26, 2, .2), (0, 0, .010))]), k=k)
# ================================================================ the ice: quilts and painted flowers
def quilt_net(N, cols, seed=0, block=1, rim=None):
    """patchwork over a net: each square a colour, `rim` round its lower edge"""
    g = rng(seed); lab = np.zeros((N.m - 1, N.nc), int)
    for i in range(N.m - 1):
        for j in range(N.nc): lab[i, j] = (i * 2 + (j // block) * 3 + int(g.randint(2))) % len(cols)
    if rim is not None: lab[-1] = len(cols)
    return lab, [*cols] + ([rim] if rim is not None else [])
def puffs(p, zs, a0=.255, a1=.330, col=DYE, n=22, depth=.024, front=.80, back=.98, seed=0):
    """a quilted coat's lower part: thick rolls one under the other, stitched between"""
    H = Hang(p.c, [(z, a, a * front, a * back) for z, a in ((1.12, a0 * .93), (1.0, a0), (min(zs), a1))], .050); th = np.arange(n) / n * 360; P, Z = [], []
    for i in range(len(zs) - 1):
        for t, d in ((0, -.004), (.28, depth * .86), (.62, depth), (.92, depth * .5)): z = lerp(zs[i], zs[i + 1], t); P.append(H.pt(th, z, d + depth * .22 * np.cos(rad(th * n / 2)))); Z.append(z)
    P.append(H.pt(th, zs[-1], -.006)); Z.append(zs[-1]); N = Net(np.array(P), H.W(np.broadcast_to(th, (len(P), n)), np.repeat(np.array(Z)[:, None], n, 1)), True, False, th); N.fold = np.repeat([-.9 if i % 4 == 0 else .35 if i % 4 in (1, 2) else -.2 for i in range(len(P))], n).reshape(len(P), n) * 1.0; q = N.skin(col, fold=.75, hem=.016); N.hang = H; return (q if isinstance(q, list) else [q]), N
def puff_sleeves(p, col=DYE, n=11, k=1.0):
    prof = []
    for x in np.linspace(.215, .66, 5): prof += [(x, .014 + .006 * k, .018 + .008 * k), (x + .034, .040 * k, .050 * k), (x + .068, .040 * k, .052 * k)]
    prof.append((.735, .014, .018)); N = sleeve(p.c, prof, n, len(prof), 38, 0, 4, .0, 1, rows=np.array([(q[0] - .20) / (.735 - .20) for q in prof])); N.fold = np.repeat([-.8 if i % 3 == 0 else .35 for i in range(len(prof))], n).reshape(len(prof), n) * 1.0; q = N.skin(col, fold=.7); return pair(q)
def mitten(col='#e8413f', cuffc='#fff0dc'):
    """for his left fist"""
    return lambda p: pair([glove(p.c, .016, 220, col), *each_part(cuff(p.c, .640, .735, .030, .040, n=10, m=3).skin(cuffc, hem=.012, fold=0))])
def each_part(L): return list(FK.flat_(L if isinstance(L, list) else [L]))
def icicles(z=1.585): return fuse([at(glow(horn([(0, 0, 0), (0, 0, -l)], .007, 5, 'ice', 2), None, .55), (x, y, z + dz)) for x, y, l, dz in ((-.052, -.135, .050, .002), (-.030, -.145, .034, .004), (.036, -.144, .042, .004), (.060, -.130, .030, .004))])
def snowshoes(k=1.0):
    """a pair, crossed, their faces to -y"""
    o = []
    for s in (1, -1):
        r = pipe([(0, 0, -.40), (.030, 0, -.22), (.125, 0, .02), (.115, 0, .24), (0, 0, .33), (-.115, 0, .24), (-.125, 0, .02), (-.030, 0, -.22), (0, 0, -.40)], .015, 6, 26, '#c8783c', ends=(None, None)); q = [r, pipe([(0, 0, -.36), (0, 0, -.56)], [.014, .009], 5, 2, '#c8783c')]
        for z, w in ((.24, .110), (.10, .128), (-.04, .118), (-.16, .070)): q.append(pipe([(-w, 0, z), (w, 0, z)], .0052, 4, 2, 'cream'))
        for a, b in (((-.10, .22), (.10, -.10)), ((.10, .22), (-.10, -.10)), ((-.05, .30), (.12, .04)), ((.05, .30), (-.12, .04)), ((-.02, -.22), (.10, .06)), ((.02, -.22), (-.10, .06))): q.append(pipe([(a[0], .004, a[1]), (b[0], .004, b[1])], .0045, 3, 1, 'cream'))
        q.append(at(slab([(-.045, -.03), (.045, -.03), (.045, .06), (-.045, .06)], .012, .003, '#e8413f'), (0, -.008, .03))); o.append(at(fuse(q), (0, -.012 * s, 0), (0, 27 * s, 0)))
    return at(fuse(o), k=k)
def hearth_crown(p, z=1.800, n=5):
    """a wreath of red berries and green with five small flames that never go out"""
    a = np.linspace(0, TAU, 17); P = [(.112 * math.sin(t), .016 - .128 * math.cos(t), z + .128 * math.cos(t) * .14) for t in a]; o = [pipe(P, .019, 6, 16, 'leafdark', ends=(None, None))]; g = rng(5)
    for i in range(26): t = g.uniform(0, TAU); q = V(.112 * math.sin(t), .016 - .128 * math.cos(t), z + .128 * math.cos(t) * .14); d = unit(V(math.sin(t), -math.cos(t), g.uniform(-.2, 1.1))); o.append(at(leaf(.062, .026, ('leaf', 'leafdark', 'leaf2')[i % 3], .1, .2, 2, None, .45, 0, .004), q + d * .012, aim_flat(math.degrees(math.atan2(d[0], -d[1])) + g.uniform(-30, 30), 25 + 40 * d[2])))
    for i in range(14): t = i / 14 * TAU + .1; o.append(ball((.126 * math.sin(t), .016 - .144 * math.cos(t), z + .010 + .128 * math.cos(t) * .14), .0105, 'red', 5, 4))
    for i in range(n): t = rad(-72 + 144 * i / (n - 1)) if n > 1 else 0; o.append(at(candle(.075 + .020 * math.cos(t), .0125, fl=.036), (.112 * math.sin(t), .016 - .128 * math.cos(t), z + .012 + .128 * math.cos(t) * .14)))
    return (fuse(o), 'Head')
def yarn(r=.04, col='coral'):
    b = ball((0, 0, 0), r, col, 9, 6); o = [b]
    for i in range(5): u = unit(V(math.sin(i * 1.9), math.cos(i * 1.3), .5 * math.sin(i))); v = unit(np.cross(u, (0, 0, 1))); w = np.cross(u, v); o.append(pipe([u * r * .45 * (1 if i % 2 else -1) + (v * math.cos(t) + w * math.sin(t)) * r * .93 for t in np.linspace(0, TAU, 9)], r * .075, 3, 9, sunny(C(col), .8) if i % 2 else dusky(C(col), .5), ends=(None, None)))
    return fuse(o)
def sockmouse(k=1.0, col='#e8413f'):
    """a knitted sock hanging from the nought with a mouse asleep in it"""
    s = pipe([(0, 0, -.012), (0, .004, -.10), (0, -.008, -.165), (0, -.075, -.190)], [.040, .036, .040, .026], 9, 11, col, ends=('flat', 'round')); dye(s, 'cream', (np.sin(s.p[:, 2] * 150) > .2) * (s.p[:, 2] < -.045) * 1.0); r = turn([(.040, -.036), (.048, -.030), (.048, .000), (.040, .004)], 10, 'cream'); m = [ball((0, -.004, .020), (.028, .030, .026), '#d8b498', 8, 6), ball((0, -.034, .016), .0055, 'pink', 5, 3)]
    for x in (1, -1): m += [at(ball((0, 0, 0), (.0165, .005, .0165), '#d8b498', 7, 4), (x * .020, .002, .042), (0, x * 14, 0)), at(ball((0, -.004, 0), (.010, .003, .010), 'pink', 6, 3), (x * .020, .002, .042), (0, x * 14, 0)), pipe([(x * .018, -.024, .025), (x * .012, -.030, .022), (x * .006, -.031, .025)], .0021, 3, 3, 'ink')]
    return at(fuse([s, r, *m]), k=k)
# ================================================================ the coast
def jersey(p, cols=('white', 'navy'), z0=.99, z1=1.335, rows=8, n=22, out=.026):
    """a striped shirt's body, over the plain one"""
    zs = np.linspace(z1, z0, rows + 1); th = np.arange(n) / n * 360; P = []; 
    for z in zs: r = p.c.torso(th, np.full(n, z)) + out; P.append(np.stack([np.sin(rad(th)) * r, .012 - np.cos(rad(th)) * r, np.full(n, z)], 1))
    P = np.array(P); N = Net(P, p.c.wear(P - np.stack([np.sin(rad(th)), -np.cos(rad(th)), th * 0], 1)[None] * out), True, False, th); return N.skin(cols[0], np.repeat([[(i + 1) % 2] for i in range(rows)], n, 1), list(cols), fold=0)
def stripe_sleeves(p, cols=('white', 'navy'), kind='rolled', m=9, n=11): N = sleeve(p.c, SLV[kind], n, m, 38, 0, 4, .002, 1); return pair(N.skin(cols[0], np.repeat([[(i + 1) % 2] for i in range(m - 1)], n, 1), list(cols), fold=0))
def ropecoil(p, turns=3, col='rope', out=.052, side=1):
    """a coil of rope worn across the body, from a shoulder to the other hip"""
    o = []
    for k in range(turns):
        d = (k - (turns - 1) / 2) * .044; Q = [(side * .108, -.055, 1.462), (side * (.062 + d), -.115, 1.365), (side * (-.045 + d), -.125, 1.205), (-side * (.150 - d * .4), -.070, 1.035 + d * .7), (-side * .178, .015, 1.000 + d), (-side * (.140 - d * .4), .100, 1.040 + d * .7), (side * (-.030 + d), .120, 1.220), (side * (.072 + d), .110, 1.375), (side * .112, .050, 1.466)]; Q = np.array(Q); Q[[0, 8], 0] += side * d * .8; Q[[0, 8], 2] -= abs(d) * .3 + (d > 0) * .008; q = np.array([spline(np.concatenate([Q, Q[:1]]), t) for t in np.linspace(0, 1, 27)[:-1]]); b = p.c.on(q, out); b = np.concatenate([b, b[:1]]); s = pipe(b, .0215, 6, 34, col, ends=(None, None)); i = np.arange(len(s.p)); a = (i % 6) / 6 * TAU + (i // 6) * 1.05; dye(s, dusky(C(col), .85), ss(.2, .8, np.sin(a)) * .7); dye(s, '#fff0c8', ss(.4, 1, np.sin(a + 2.4)) * .6); o.append((s, p.c.wear(s.p)))
    return o
def spyglass(L=.24):
    """hanging, its mouth at the nought"""
    return fuse([metal(turn([(.018, -L), (.026, -L + .004), (.026, -L * .62), (.021, -L * .60), (.021, -L * .30), (.017, -L * .28), (.017, 0), (.022, .006), (.0, .010)], 9), 'gold'), turn([(.0275, -L * .92), (.0285, -L * .90), (.0285, -L * .70), (.0275, -L * .68)], 9, '#8a3a4a'), turn([(.0225, -L * .54), (.0235, -L * .52), (.0235, -L * .38), (.0225, -L * .36)], 9, '#8a3a4a')])
def lens(k=1.0):
    """the lamp of a lighthouse, small, for the back: its back at y 0, its middle at the nought; it shines"""
    n = 10; b = [metal(turn([(.0, -.20), (.125, -.20), (.135, -.185), (.135, -.165), (.120, -.155)], n), 'brass'), glow(turn([(.085, -.155), (.108, -.110), (.095, -.060), (.115, -.005), (.095, .050), (.108, .100), (.085, .145)], n, '#fff0a0'), None, .0), metal(turn([(.118, .145), (.140, .150), (.138, .165), (.060, .225), (.040, .230), (.040, .255), (.022, .270), (0, .275)], n), 'copper')]
    for z in (-.060, .050): b.append(metal(turn([(.098, z - .010), (.118, z - .006), (.118, z + .006), (.098, z + .010)], n), 'brass'))
    for i in range(5): a = i / 5 * TAU + .3; c, s = math.cos(a) * .122, math.sin(a) * .122; b.append(metal(pipe([(c, s, -.165), (c, s, .155)], .0075, 4, 1), 'brass'))
    b.append(metal(at(ring3(.030, .0065, 9), (0, 0, .300)), 'copper')); q = at(fuse(b), (0, .150, 0)); return at(fuse([q, box((.20, .030, .34), .010, '#2f3f8f', (1, 1, 1), (0, .008, .0))]), k=k)
# ================================================================ the night
def stars_on(N, plan, col='#fff0a0', a=.12, lines=None):
    """stars sewn on a cape's net: plan [(column, row, radius, points)]; lines: pairs of their numbers joined by a thin bright thread"""
    o = [N.on(starlit(r, n, col if i % 3 else '#c8f0ff', a), k, row=w, out=.010, turn=i * 23 % 40) for i, (k, w, r, n) in enumerate(plan)]
    for i, j in lines or []:
        k0, w0, k1, w1 = *plan[i][:2], *plan[j][:2]; t = np.linspace(.06, .94, 6); k, w = lerp(k0, k1, t), lerp(w0, w1, t); P = N._bil(N.P, w, k) + unit(N._bil(N.N, w, k)) * .008; s = glow(pipe(P, .0038, 3, 5, '#a8d8ff'), None, .35); W = N._bil(np.moveaxis(N.W, 0, -1), np.repeat(np.linspace(w0, w1, 5 + 1), 1), np.linspace(k0, k1, 6)); u = np.clip(((s.p - P[0]) @ (P[-1] - P[0])) / max(1e-9, ((P[-1] - P[0]) ** 2).sum()), 0, 1) * 5; b = u.astype(int); b1 = np.minimum(b + 1, 5); o.append((s, (W[b] * (1 - (u - b))[:, None] + W[b1] * (u - b)[:, None]).T))
    return o
def starjar(k=1.0):
    """a small star kept in a jar, hanging from the nought; it has a face and is asleep"""
    o = [metal(turn([(.030, -.030), (.038, -.024), (.038, -.008), (.0, -.002)], 9), 'silver'), pipe([(-.032, 0, -.018), (0, 0, .014), (.032, 0, -.018)], .004, 4, 5, 'silver')]
    for a in range(4): t = a * TAU / 4 + .78; o.append(metal(pipe([(.034 * math.cos(t), .034 * math.sin(t), -.030), (.052 * math.cos(t), .052 * math.sin(t), -.075), (.036 * math.cos(t), .036 * math.sin(t), -.135)], .0032, 3, 5), 'silver'))
    o.append(metal(turn([(.0, -.142), (.038, -.140), (.040, -.130), (.0, -.128)], 9), 'silver')); s = at(glow(slab([((.040 if i % 2 == 0 else .021) * math.sin(-i * math.pi / 5), (.040 if i % 2 == 0 else .021) * math.cos(-i * math.pi / 5)) for i in range(10)], .026, .009, 'yellow'), None, .0), (0, 0, -.084)); o.append(s)
    for x in (1, -1): o.append(pipe([(x * .014, -.0145, -.082), (x * .009, -.0150, -.086), (x * .004, -.0145, -.082)], .0020, 3, 3, 'ink'))
    return at(fuse(o), k=k)
def shard(h=.20, r=.040, col='#c8b0ff', a=.12, seed=1): s = gem(h, r, 6, col, .36, .30, seed=seed, a=a); return at(s, (0, 0, -h * .5))
def puff_body(p, zs=(1.345, 1.262, 1.180, 1.090), n=22, depth=.020, out=.034, col=DYE):
    """rolls of quilting round the chest, under the arms"""
    th = np.arange(n) / n * 360; P = []
    for i in range(len(zs) - 1):
        for t, d in ((0, 0), (.28, depth * .86), (.62, depth), (.92, depth * .4)): z = lerp(zs[i], zs[i + 1], t); r = p.c.torso(th, np.full(n, z)) + out + d; P.append(np.stack([np.sin(rad(th)) * r, .012 - np.cos(rad(th)) * r, np.full(n, z)], 1))
    P = np.array(P); N = Net(P, p.c.wear(P - np.stack([np.sin(rad(th)), -np.cos(rad(th)), th * 0], 1)[None] * out), True, False, th); N.fold = np.repeat([-.9 if i % 4 == 0 else .35 if i % 4 in (1, 2) else -.2 for i in range(len(P))], n).reshape(len(P), n) * 1.0; return N.skin(col, fold=.75)
def fur_line(N, idx, r=.020, n=44, ln=.062, wd=.044, col='#f0dcc0', tip='#fff6ea', flow=(0, 0, -1), lift=.35, seed=0):
    """thick fur along a line of a net's corners [(row, column)]"""
    P = np.array([N.P[i, k] for i, k in idx]); f = pipe(P, r, 6, len(P) - 1, col, ends=(None, None)); W = np.stack([N.W[:, i, k] for i, k in idx], 1)[:, np.clip(np.arange(len(f.p)) // 6, 0, len(P) - 1)]; return [(f, W), furry((f, W), n, ln, wd, col, tip, flow, lift=lift, seed=seed)]
ROLL = [(.0, .0), (.10, .52), (.32, .94), (.62, 1.0), (.86, .74), (1.0, .06)]
def padded(p, rolls, H=None, gap=17, n=23, col='#c4552e', band='#e8a53a', out=.036, k=9, fur=('#f0dcc0', '#fff6ea')):
    """a padded coat open before: rolls [(from, to, how thick)], flat cloth of another colour between them, fur along each roll's foot and up both fronts. H: the Hang it follows; None: the ribs"""
    th = np.linspace(gap, 360 - gap, n); P, lab, foot = [], [], []; st = 1 - .16 * np.abs(np.cos(rad(th * k / 2))) ** 5
    def row(z, d):
        if H is None: r = p.c.torso(th, np.full(n, z)) + out + d; return np.stack([np.sin(rad(th)) * r, .012 - np.cos(rad(th)) * r, np.full(n, z)], 1)
        return H.pt(th, z, d)
    for i, (a, b, t) in enumerate(rolls):
        for u, d in ROLL: P.append(row(lerp(a, b, u), t * d * st)); lab.append(0)
        foot.append(len(P) - 1); lab[-1] = 1
    P = np.array(P); Zs = P[..., 2]; W = H.W(np.broadcast_to(th, Zs.shape), Zs) if H is not None else p.c.wear(P - np.stack([np.sin(rad(th)), -np.cos(rad(th)), th * 0], 1)[None] * out)
    N = Net(P, W, False, False, th); N.up = bool((N.N * (P - V(0, .012, 0)) * [1, 1, 0]).sum() < 0); N._n = None; N.fold = np.repeat([-.7 if j % 6 in (0, 5) else .25 for j in range(len(P))], n).reshape(len(P), n) * 1.0; q = N.skin(col, np.repeat(np.array(lab[:-1])[:, None], n - 1, 1), [col, band], fold=.6); o = [*(q if isinstance(q, list) else [q])]
    for j, i in enumerate(foot): o += fur_line(N, [(i, c) for c in range(n)], .017, 40, seed=j, col=fur[0], tip=fur[1])
    for c in (0, n - 1): o += fur_line(N, [(i, c) for i in range(len(P))], .022, 9 * len(rolls), .052, .040, seed=9 + c, col=fur[0], tip=fur[1])
    return o, N
def padded_sleeves(p, col='#c4552e', band='#e8a53a', fur='#f0dcc0', n=11):
    """two unequal rolls down each arm, a strip of the other cloth between them, fur at the wrist"""
    pr = [(.205, .014, .016), (.225, .038, .044), (.290, .054, .066), (.370, .054, .068), (.425, .038, .046), (.445, .016, .020), (.480, .016, .020), (.500, .038, .046), (.560, .048, .060), (.620, .046, .058), (.665, .030, .036), (.685, .014, .018)]; N = sleeve(p.c, pr, n, len(pr), 38, 0, 4, .0, 1, rows=np.array([(q[0] - .205) / .480 for q in pr])); lab = np.zeros((len(pr) - 1, n), int); lab[5] = 1; o = N.skin(col, lab, [col, band], fold=0); return pair(o) + pair(each_part(cuff(p.c, .655, .735, .030, .040, n=10, m=3).skin(fur, hem=.012, fold=0)))
