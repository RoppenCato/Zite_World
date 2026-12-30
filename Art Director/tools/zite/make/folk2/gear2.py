"""What the second half of the townspeople needs beside the kit of ../folk (folk.py, gear.py: used, not changed): short legs, great noses, beards with rings and lamps, and the things of the woods, the hold, the sand, the marsh, the ice, the coast and the night.
from gear2 import *      Folk here is the kit's own with: legs that may be shorter (build legs=.6: skirts and cloaks come up with them), and more movements in the file (tend, sit_ground; for short legs all that the game may ask, on their own bones)."""
import os, sys
H2 = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H2, os.path.join(H2, '..', 'folk')]
from gear import *
import folk as FK
WORK2 = os.path.join(AD, 'work', 'folk2')
# ---------------------------------------------------------------- the build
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
ALSO = dict(idle_look='idle_look', idle_arms='idle', idle_hip='idle_look', idle_clasp='idle', listen='idle_look', greet='wave', bless='channel_loop', drink='drink', eat='drink', sit_drink='sit', sit_eat='sit', jog='jog', run='run', chop='chop', interact='interact', pickup='pickup')
class Folk(_Folk):
    def moves(p):
        super().moves(); m = p.m; h = p.how; L = dict(tend='tend', sit_ground='sit_ground')
        if p.build.get('legs', 1) != 1: L.update(ALSO)
        for n, d in L.items():
            q = h.get(n, d); q = dict(src=q) if isinstance(q, str) else dict(q); m.lend(n, loop=n not in ('greet', 'drink', 'eat', 'chop', 'interact', 'pickup'), **q)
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
def painted(r=.05, col='red', heart='yellow', n=6, leaves_=True, thick=.006):
    """a flower painted on cloth: flat, its face to -y"""
    a = np.arange(n * 4) / (n * 4) * TAU; q = r * (.74 + .26 * np.cos(a * n)); o = [slab(np.stack([q * np.sin(a), q * np.cos(a)], 1)[::2 if n > 7 else 1], thick, .002, col), at(slab(circle(r * .34, 6), thick * 1.6, .002, heart), (0, 0, 0))]
    if leaves_: o += [at(slab([(0, 0), (r * .34, r * .55), (0, r * 1.15), (-r * .34, r * .55)], thick * .7, .001, 'leafdark'), (0, 0, 0), (0, b, 0)) for b in (118, -118)]; o[-1] = at(o[-1], (0, 0, 0)); 
    if leaves_: o[2] = at(o[2], (r * .55, .001, -r * .30)); o[3] = at(o[3], (-r * .55, .001, -r * .30))
    return fuse(o)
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
