"""Hats, and what the folk carry. from gear import *      brings folk.py
HATS (parts for 'Head'; each says with p.under(...) what of the hair it hides):  straw  witch  feathercap  beret  puffcap  turban  potcap  veilhat  mobcap  kerchief  skullcap  hood_down
THINGS, small and light, made round the nought: tools with the grip at the nought and z their length; animals sitting on z 0 with the face to -y; baskets standing on z 0.   p.put((at(mouse(), ..), 'Head'))
ON THE BACK: back_(p, thing, x, z, tilt): a long thing (its middle at the nought, z its length) across his back.   AT THE HIP: on_waist (folk.py)"""
from folk import *
HAY, HAYD = '#f6cf62', '#d99a3a'
def head_(q): return [(k, 'Head') for k in (q if isinstance(q, list) else [q])]
def weave(part, z0=None, col=HAYD, f=.024, k=.5):
    s = part[0]; r = np.hypot(s.p[:, 0], s.p[:, 1] - .012); u = r + 0 * s.p[:, 2] if z0 is None else s.p[:, 2] + .4 * r; dye(s, col, ss(.2, .8, np.sin(u / f * TAU)) * k); s.k[:] = .6; return part
def lst(q): return q if isinstance(q, list) else [q]
# ================================================================ hats
def straw(p, r=(.27, .29), col=HAY, band_='coral', z=1.772, tilt=9, h=.13, wave=.014, droop=.045, seed=0, n=22, tip=None, under=True, keep_=.0):
    """a broad straw hat"""
    g = seed * 1.7; a, b = brim((.112, .132), r, z + .004, n=n, m=4, tilt=tilt, droop=lambda a, t: t * t * (droop + wave * math.sin(rad(a * 2 + 30) + g) + wave * .7 * math.sin(rad(a * 5) + g)) - .010 * math.sin(t * math.pi), thick=.014)
    hh = hat([(z - .010, .122, .142), (z + .032, .124, .144), (z + .036, .122, .142), (z + h * .62, .114, .130), (z + h * .92, .088, .098), (z + h, .030, .034)] + ([] if tip is None else []), n=16, tilt=tilt, tip=tip or (0, .030, z + h * 1.0)); hs = hh.skin(col, np.repeat([[1], [1], [0], [0], [0], [0]], 16, 1), [col, band_], fold=0); weave(hs, .1); q = hs[0].p[:, 2]
    under and p.under(z, tilt); return [weave(a.skin(col, fold=0)), weave(b.skin(tone(C(col), .86, 1.1, -10), fold=0)), hs]
def witch(p, col, band_='gold', r=(.25, .27), h=.42, z=1.768, tilt=11, bendy=1.0, seed=0, n=20, under_=None, wide=1.0, lean=(-.06, .10), droop=.05, star_=None):
    """a pointed hat whose tip falls over"""
    lx, ly = lean; g = seed * 2.1; a, b = brim((.112, .132), r, z + .004, n=24, m=4, tilt=tilt, droop=lambda a, t: t * t * (droop + .022 * math.sin(rad(a * 2 + 60) + g) + .014 * math.sin(rad(a * 3) + g)), thick=.013)
    hh = hat([(z - .012, .122, .142), (z + .030, .123, .143), (z + .034, .118, .138), (z + h * .30, .094 * wide, .104 * wide, lx * .10, .014 + ly * .15, tilt + 2), (z + h * .58, .066 * wide, .070 * wide, lx * .35, .018 + ly * .45, tilt + 12 * bendy), (z + h * .80, .042 * wide, .044 * wide, lx * .75, .024 + ly * .85, tilt + 34 * bendy), (z + h * .90, .024, .025, lx * 1.35, .034 + ly * 1.35, tilt + 70 * bendy)], n=16, tilt=tilt, tip=(lx * 2.1, .05 + ly * 1.9, z + h * (.90 - .10 * bendy)))
    q = hh.skin(col, np.repeat([[1], [1], [0], [0], [0], [0], [0]], 16, 1), [col, band_], fold=0); s = q[0]; wobble(s, .005, 13, 2 + seed); s.normals(); p.under(z, tilt); p.hat = hh; o = [a.skin(col, fold=0), b.skin(under_ or dusky(C(col), .5), fold=0), q]; p.hattip = V(lx * 2.1, .05 + ly * 1.9, z + h * (.90 - .10 * bendy)); return o
def feathercap(p, col='leaf', rim='leafdark', feather_='red', z=1.770, tilt=7, seed=0, side=1, long_=.30):
    """a woodman's cap: long and pointed before, turned up behind, with a feather"""
    n = 20; th = np.arange(n) / n * 360; co = np.cos(rad(th)); R0 = lambda k, dz, y0=0, f=0.0: np.stack([np.sin(rad(th)) * .124 * k, .012 + y0 - co * (.144 * k + f * np.maximum(co, 0) ** 3), z + dz - (-co) * 0 + .0 * co], 1); tl = lambda P: np.stack([P[:, 0], P[:, 1], P[:, 2] - (P[:, 1] - .012) * math.tan(rad(tilt))], 1)
    up_ = ss(.15, -.8, co); P = [tl(R0(1.0, -.012)), tl(R0(1.03, .012)), tl(R0(.98, .062, .004)), tl(R0(.74, .118, .012)), tl(R0(.34, .152, .026)), tl(R0(.03, .158, .036))]; N = Net(np.array(P), 'Head', True, True, th); s = N.skin(col, fold=0); b = [tl(R0(1.00, -.010)), tl(R0(1.12, -.004 + 0, 0, .070)), tl(R0(1.18, .0, 0, .130))]; b[2][:, 2] += .062 * up_ + .012 * (1 - up_) * np.abs(np.sin(rad(th))); b[1][:, 2] += .020 * up_; Bn = Net(np.array(b), 'Head', True, True, th); q = Bn.skin(rim, fold=0, hem=.0); q2 = Net(np.array([b[0], b[1] + [0, 0, .010], b[2] + [0, 0, .004]]), 'Head', True, False, th).skin(rim, fold=0); p.under(z, tilt); o = [s, q, q2]
    if feather_: x = .122 * side; f = pipe([(x, .02, z + .035), (x * 1.18, .12, z + .13), (x * 1.0, .12 + long_ * .55, z + .20), (x * .80, .10 + long_, z + .17)], [.007, .036, .040, .010], 5, 8, feather_, flat=.28, up=(1 * side, 0, .2)); dye(f, sunny(C(feather_), 1), ss(-.01, .02, f.p[:, 2] - z - .15) * .5); f.k[:] = .5; o.append((f, 'Head'))
    return o
def beret(p, col='violet', z=1.775, tilt=10, fall=1, big=1.0, rim='gold', pom=None, high=.085):
    """soft and wide, falling to one side"""
    k = big; x = fall * .030; h = hat([(z - .010, .122, .142), (z + .018, .123, .143), (z + .028, .150 * k, .168 * k, x * .6, .016, tilt + 2), (z + .052, .186 * k, .196 * k, x * 1.4, .022, tilt + 6), (z + high, .150 * k, .158 * k, x * 1.6, .026, tilt + 8), (z + high * 1.28, .070 * k, .074 * k, x * 1.4, .028, tilt + 9)], n=18, tilt=tilt, tip=(x * 1.3, .030, z + high * 1.34)); s = h.skin(col, np.repeat([[1], [0], [0], [0], [0], [0]], 18, 1), [col, rim], fold=0); q = s[0]; q.p[:, 2] -= .040 * ss(.05, .22, q.p[:, 0] * fall); q.n = None; q.normals(); p.under(z, tilt); o = [s]
    if pom: o.append((ball((x * 1.3, .028, z + high * 1.42), .026, pom, 8, 6, .15), 'Head'))
    return o
def puffcap(p, col='white', rim='cream', z=1.772, tilt=8, k=1.0, lobes=7, high=.13, lean=.02):
    """a miller's or cook's soft white cap"""
    h = hat([(z - .012, .121, .141), (z + .034, .123, .143), (z + .042, .128, .148), (z + .075, .158 * k, .172 * k, lean * .5, .016), (z + high, .140 * k, .150 * k, lean, .020), (z + high * 1.35, .070 * k, .078 * k, lean, .022)], n=21, tilt=tilt, tip=(lean, .022, z + high * 1.42)); P = h.P; a = rad(h.ang); w = 1 + .055 * np.cos(a * lobes); [P.__setitem__((i, slice(None), slice(0, 2)), V(P[i][:, 0].mean(), P[i][:, 1].mean()) + (P[i][:, :2] - V(P[i][:, 0].mean(), P[i][:, 1].mean())) * w[:, None]) for i in (3, 4, 5)]; h._n = None; s = h.skin(col, np.repeat([[1], [1], [0], [0], [0], [0]], 21, 1), [col, rim], fold=0); dye(s[0], '#cfc6e8', ss(.2, -.8, np.cos(np.arctan2(s[0].p[:, 0] - lean, .02 - s[0].p[:, 1]) * lobes)) * ss(z + .05, z + .08, s[0].p[:, 2]) * .30); s[0].k[:] = .6; p.under(z, tilt); return [s]
def turban(p, col='violet', z=1.768, tilt=7, k=1.0, jewel='gold', plume=None, rolls=3, seed=1, col2=None):
    """wound cloth: rolls that cross before"""
    o = [(fuse([ball((0, .018, z + .062), (.112 * k, .130 * k, .085 * k), col, 12, 6)]), 'Head')]
    for i in range(rolls): u = i / max(1, rolls - 1); rr = lerp(1.0, .74, u) * k; sg = 1 if i % 2 else -1; a = np.linspace(0, TAU, 13); P = [(.124 * rr * math.sin(t), .014 - .143 * rr * math.cos(t), z + .010 + .046 * i + .022 * sg * math.sin(t) + .018 * math.cos(t) * (1 if i < 1 else -.6) - .010) for t in a]; q = pipe(P, [.030 * k] * 13, 7, 14, (col2 if col2 and i % 2 else col), flat=1.0, ends=(None, None)); dye(q, dusky(C(col), .6), ss(.3, .8, np.sin(np.arange(len(q.p)) % 7 / 7 * TAU * 2 + np.arange(len(q.p)) // 7 * .8)) * .45); o.append((q, 'Head'))
    if jewel: o.append((at(fuse([metal(crisp(slab(circle(.026, 8), .014, .005), 30), 'gold'), glow(ball((0, -.010, 0), (.014, .010, .016), 'cyan' if jewel == 'gold' else jewel, 6, 4), None, .3)]), (0, -.168 * k, z + .050), R(-8, 0, 0)), 'Head'))
    if plume: f = pipe([(0, -.150, z + .07), (.01, -.150, z + .16), (.03, -.10, z + .25), (.04, -.04, z + .26)], [.008, .034, .036, .012], 5, 6, plume, flat=.3, up=(1, 0, 0)); f.k[:] = .4; o.append((f, 'Head'))
    p.under(z - .004, tilt); return o
def potcap(p, z=1.772, tilt=4, kind='copper', yaw=28):
    """a saucepan for a helmet, its handle out behind"""
    prof = [(.128, 0), (.138, .004), (.136, .012), (.128, .016), (.124, .090), (.112, .108), (.060, .116), (0, .118)]; s = crisp(turn(prof, 16, 'steel', (1.0, 1.14)), 40); s = metal(s, kind); h = fuse([metal(pipe([(0, .13, .055), (0, .22, .070), (0, .33, .066)], [.014, .010, .012], 6, 4, 'iron'), 'iron'), metal(ball((0, .345, .066), (.020, .022, .010), 'iron', 6, 4), 'iron')]); q = fuse([s, at(h, (0, 0, 0), (0, 0, yaw))]); p.under(z, tilt); return [(at(q, (0, .012, z - .012), R(-tilt, 6, 0)), 'Head')]
def veilhat(p, col='#ffe9a8', veil='#fff8e2', z=1.775, net='#c9b8e0', band_='orange', tilt=5):
    """a beekeeper's hat: round brim, the net thrown up before and hanging behind to the shoulders"""
    o = straw(p, (.285, .285), col, band_, z, tilt, .125, .004, .018); n = 22; a0 = 58; th = np.linspace(a0, 360 - a0, n); Z = [z - .020, z - .10, z - .19, z - .27, z - .335]; R_ = [(.270, .268), (.262, .262), (.245, .240), (.222, .212), (.200, .192)]; P = []
    for (rx, ry), zz in zip(R_, Z): w = 1 + .025 * np.cos(rad(th) * 9) * (z - zz) * 6; P.append(np.stack([np.sin(rad(th)) * rx * w, .014 - np.cos(rad(th)) * ry * w, np.full(n, zz) - (0) * th], 1))
    P = np.array(P); N = Net(P, 'Head', False, False, None); N.up = False; c = P.mean((0, 1)); N._n = None; N.up = bool(((N.N * (P - c)).sum(-1)).mean() < 0); N._n = None; m, k = N.m - 1, N.nc; q = N.skin(veil, None, None, fold=0, hem=.006, lining=None); s, W = q[0]; s2 = subdivide_part(s); s2.k[:] = .7; o.append((s2, 'Head')); o.append(q[1])
    r = pipe([(math.sin(rad(a)) * .262, .014 - math.cos(rad(a)) * .262, z + .016 + .012 * math.cos(rad(a * 6))) for a in np.linspace(-62, 62, 11)], [.012, .026, .030, .031, .030, .031, .030, .031, .030, .026, .012], 6, 14, veil); r.k[:] = .6; o.append((r, 'Head')); p.veil = N; return o
def subdivide_part(s): s.n is None and s.normals(); return s
def mobcap(p, col='white', bow='coral', z=1.772, tilt=16, k=1.0, frill=True):
    """a housewife's round cap with a frill"""
    n = 24; h = hat([(z - .004, .124, .144), (z + .010, .126, .146), (z + .050, .146 * k, .162 * k, 0, .024), (z + .100, .122 * k, .134 * k, 0, .032), (z + .132, .062 * k, .070 * k, 0, .038)], n=n, tilt=tilt, tip=(0, .040, z + .140)); s = h.skin(col, np.repeat([[1], [0], [0], [0], [0]], n, 1), [col, bow], fold=0); s[0].k[:] = .6; o = [s]
    a, b = brim((.120, .140), (.158, .178), z + .002, n=n, m=2, tilt=tilt, droop=lambda a, t: t * (.012 + .014 * math.cos(rad(a * 6))), thick=.006); q = [a.skin(col, fold=0), b.skin(tone(C(col) if isinstance(col, str) else col, .92), fold=0)]
    for z_ in q: z_[0].k[:] = .6
    o += q; bow and o.append((at(bowknot(.055, bow, .8), (.100, -.118, z + .045), R(-6, 0, 40)), 'Head')); p.under(z, tilt); return o
def kerchief(p, col='red', z=1.758, tilt=20, dots=None, knot=True, tails=1.0, bulge=1.0):
    """a cloth tied over the hair, its knot behind"""
    n = 18; h = hat([(z, .119, .139), (z + .014, .124, .144), (z + .050, .121 * bulge, .139 * bulge), (z + .088, .096 * bulge, .112 * bulge, 0, .020), (z + .110, .050, .060, 0, .026)], n=n, tilt=tilt, tip=(0, .030, z + .118)); s = h.skin(col, fold=0); o = [s]
    if dots:
        for i in range(12): a = i * 137.5; e = .2 + .55 * ((i + .5) / 12); q = p_on(h, a, e * 3.6); o.append((at(ball((0, 0, 0), (.011, .004, .011), dots, 5, 3), q[0], frame_(q[1])), 'Head'))
    if knot: k = V(0, .012 + .143, z - .143 * math.tan(rad(tilt)) + .012); o.append((fuse([ball(k, (.024, .020, .020), col, 7, 5), *[pipe([k, k + V(x * .035, .030, -.020 * tails), k + V(x * (.045 + .012 * x), .034, -.090 * tails)], [.010, .024, .030], 5, 4, col, flat=.35, up=(0, 1, 0), ends=('round', 'flat')) for x in (1, -1)]]), 'Head'))
    p.under(z, tilt); return o
def p_on(N, ang, row): k0 = np.array([float(N.col_(ang))]); i = np.array([float(row)]); return N._bil(N.P, i, k0)[0], unit(N._bil(N.N, i, k0)[0])
def frame_(n, up=(0, 0, 1)):
    """turns a thing made facing -y so that it faces along n"""
    n = unit(n); z = np.asarray(up, float); z = unit(z - n * (z @ n)) if abs(z @ n) < .98 else unit(np.cross(n, (1, 0, 0))); return np.stack([np.cross(-n, z), -n, z], 1)
def on_hat(N, s, ang, row, out=0.0, turn=0): q, n = p_on(N, ang, row); return (at(s, q + n * out, frame_(n) @ R(0, turn, 0)), 'Head')
def hood_down(p, col, lining=None, big=1.0, open_=62):
    """a hood lying back on the shoulders"""
    a = np.linspace(rad(open_), TAU - rad(open_), 11); P = [(.118 * math.sin(t), .024 - .112 * math.cos(t) + .035 * ss(.2, -1, math.cos(t)) * big, 1.500 - .030 * math.cos(t) - .012 * abs(math.sin(t))) for t in a]; r = pipe(P, [.012 * big, .030 * big, .036 * big, .040 * big, .046 * big, .052 * big, .046 * big, .040 * big, .036 * big, .030 * big, .012 * big], 7, 14, col, flat=.85); f = Field((-.15, .06, 1.24), (.15, .30, 1.56), .012); f.ell((0, .155, 1.455), (.090 * big, .050 * big, .055 * big)); f.limb((0, .165, 1.44), (0, .190, 1.32), .055 * big, .016, .03); b = blob(f, 130, col); q = [(r, 'Spine2'), (b, 'Spine2')]
    if lining: i = ball((0, .125, 1.512), (.075 * big, .055 * big, .016), lining, 9, 3); q.append((i, 'Spine2'))
    return q
def headband(p, col, z=1.755, tilt=8, r=(.121, .141), h=.024, n=20): N = hat([(z, r[0] - .004, r[1] - .004), (z + .002, *r), (z + h, r[0] * .985, r[1] * .985), (z + h + .002, r[0] * .94, r[1] * .94)], n=n, tilt=tilt); return [N.skin(col, fold=0)]
def spectacles(p, kind='gold', r=.024, glass=None, z=1.668, y=None):
    o = []; y0 = -.112
    for x in (1, -1): o.append(at(metal(ring3(r, .0030, 12), kind), (x * .0370, y0, z), R(0, 0, x * 12))); o.append(metal(pipe([(x * (.037 + r), y0 + .006, z + .002), (x * .092, -.04, z + .008), (x * .099, .020, z + .004)], .0026, 4, 4, 'gold'), kind))
    o.append(metal(pipe([(-.014, y0 - .001, z + .004), (0, y0 - .007, z + .009), (.014, y0 - .001, z + .004)], .0028, 4, 4, 'gold'), kind)); return [(fuse(o), 'Head')]
def ring3(r, w, n=12): a = np.linspace(0, TAU, n + 1); return pipe([(r * math.cos(t), 0, r * math.sin(t)) for t in a], w, 4, n, 'gold', ends=(None, None))
# ================================================================ things carried
def back_(p, s, x=.0, z=1.18, tilt=35, out=.05, yaw=0): return (at(s, back_pt(p, x, z, out), R(0, tilt, 0) @ R(0, 0, yaw)), 'Spine2')
def wood1(s, col='wood', seed=0): return wood_(s, col, seed, 22)
def axe(L=.78, kind='steel', col='wood'):
    h = wood1(pipe([(0, 0, -L / 2), (.012, 0, 0), (0, 0, L / 2)], [.016, .013, .017], 6, 5), col); o = path([(-.02, .06, 0), (.05, .055, 0), (.155, .11, 1), (.180, 0, 1), (.150, -.12, 0), (.05, -.045, 0), (-.03, -.045, 0)], 2); b = crisp(slab(o, .034, .012), 30); metal(b, kind); return fuse([h, at(b, (0, 0, L / 2 - .08))])
def bow_(L=1.05): return fuse([wood1(pipe([(0, .0, -L / 2), (.10, 0, -L * .30), (.13, 0, 0), (.10, 0, L * .30), (0, 0, L / 2)], [.008, .015, .018, .015, .008], 5, 9), 'redwood'), pipe([(0, 0, -L / 2), (0, 0, L / 2)], .0035, 3, 2, 'cream'), pipe([(.127, 0, -.05), (.131, 0, .05)], .021, 6, 2, 'leaf')])
def quiver(cols=('red', 'yellow', 'white', 'red'), L=.50, col='leather', rim='gold'):
    b = turn([(.036, -L / 2), (.050, -L / 2 + .03), (.058, L / 2 - .02), (.062, L / 2), (.046, L / 2 - .01), (.040, L / 2 - .08)], 9, col); streaks(b, '#7a4030', 2, 2, 20, .4, .1, .5); r = metal(turn([(.058, L / 2 - .05), (.066, L / 2 - .045), (.066, L / 2 - .012), (.058, L / 2 - .008)], 9), rim); o = [b, r]
    for i, q in enumerate(cols): a = i * 2.4; x, y = .024 * math.cos(a), .024 * math.sin(a); o.append(pipe([(x, y, 0), (x * 1.3, y * 1.3, L / 2 + .05 + .02 * (i % 3))], .005, 3, 1, 'palewood')); [o.append(at(slab([(0, 0), (.028, .02), (.028, .085), (0, .10)], .006, .002, q), (x * 1.3, y * 1.3, L / 2 + .02 + .02 * (i % 3)), (0, 0, k + i * 40))) for k in (0, 120, 240)]
    return fuse(o)
def staff_(L=1.75, col='wood', gem_col='cyan', kind='curl', trim='gold', seed=0):
    """a wizard's staff, its middle at the nought"""
    z1 = L / 2; o = [wood1(pipe([(0, 0, -z1), (.012, .0, -z1 * .4), (-.010, 0, z1 * .2), (0, 0, z1 - .28)], [.013, .017, .015, .020], 6, 8), col, seed)]
    if kind == 'curl': o.append(wood1(pipe([(0, 0, z1 - .30), (.045, 0, z1 - .17), (.125, 0, z1 - .06), (.055, 0, z1 + .055), (-.055, 0, z1 + .005), (-.040, 0, z1 - .080)], [.020, .021, .019, .016, .012, .007], 6, 14), col, seed)); c = V(.032, 0, z1 - .055)
    elif kind == 'fork':
        for x in (1, -1): o.append(wood1(pipe([(0, 0, z1 - .30), (x * .075, 0, z1 - .20), (x * .070, 0, z1 - .06), (x * .020, 0, z1 + .02)], [.020, .017, .013, .005], 6, 8), col, seed))
        c = V(0, 0, z1 - .115)
    else:
        for i in range(3): a = i * TAU / 3 + .5; u = V(math.cos(a), math.sin(a), 0); o.append(metal(pipe([V(0, 0, z1 - .29), V(0, 0, z1 - .22) + u * .062, V(0, 0, z1 - .10) + u * .052, V(0, 0, z1 - .05) + u * .010], [.014, .012, .009, .004], 5, 7, 'gold'), trim))
        c = V(0, 0, z1 - .15)
    g = gem(.150, .042, 6, gem_col, .4, .5, seed=seed + 2, a=.22); o.append(at(g, c - V(0, 0, .065))); o += [metal(at(turn([(.018, -.020), (.027, -.012), (.027, .012), (.018, .020)], 8), (0, 0, z)), trim) for z in (z1 - .30, -z1 + .03)]; return fuse(o)
def sword_side(L=.80, col='leather', grip='#7a3c34', trim='gold', gem_='red'):
    """in its scabbard, hanging: the mouth at the nought, the blade down -z"""
    s = crisp(pipe([(0, 0, 0), (0, 0, -L)], [.037, .036, .034, .030, .012], 6, 5, col, flat=.42, up=(0, 1, 0), ends=('flat', 'round')), 40); o = [s]; o += [metal(pipe([(0, 0, z + .03), (0, 0, z - .03)], [.041, .042], 6, 2, 'gold', flat=.48, up=(0, 1, 0), ends=('flat', 'flat')), trim) for z in (-.02, -L * .90)]
    o.append(metal(crisp(box((.200, .034, .030), .010, 'gold', (2, 1, 1), (0, 0, .025)), 40), trim)); o.append(pipe([(0, 0, .04), (0, 0, .165)], [.016, .018, .015], 6, 4, grip)); o.append(metal(ball((0, 0, .185), (.026, .022, .024), 'gold', 7, 5), trim)); o.append(glow(ball((0, -.020, .025), (.012, .008, .012), gem_, 6, 4), None, .4)); return fuse(o)
def hammer(L=.34, kind='iron', k=1.0): b = box((.13, .062, .066), .014, 'iron', (2, 1, 1)); return at(fuse([wood1(pipe([(0, 0, -L * .75), (0, 0, L * .25)], [.017, .014], 6, 2), 'wood'), at(metal(crisp(b, 30), kind), (0, 0, L * .25 + .012))]), k=k)
def ladle(L=.34, kind='copper'): return fuse([metal(pipe([(0, 0, L / 2), (0, 0, -L / 2 + .04), (0, -.012, -L / 2)], [.009, .008, .011], 5, 4), kind), metal(ball((0, -.045, -L / 2 - .010), (.044, .044, .030), 'copper', 9, 5), kind), metal(ball((0, -.045, -L / 2 + .012), (.034, .034, .012), 'gold', 8, 3), 'gold')])
def mug(k=1.0, col='wood', foam=True):
    o = [turn([(.044, 0), (.048, .02), (.045, .10), (.048, .115)], 9, col), pipe([(.046, 0, .09), (.090, 0, .085), (.088, 0, .035), (.046, 0, .025)], .009, 5, 6, 'gold')]; [o.append(metal(turn([(.045, z - .008), (.052, z - .005), (.052, z + .005), (.045, z + .008)], 9), 'brass')) for z in (.022, .092)]
    if foam: o += [ball((x, y, .118), r, 'cream', 6, 4) for x, y, r in ((0, 0, .040), (.026, .014, .024), (-.022, .018, .026), (.004, -.028, .024))]
    return at(fuse(o), k=k)
def basket(w=.15, h=.12, handle=.16, col='#d9984a', dark='#a8623a', n=11, deep=.8):
    """a wicker basket standing on z 0, open above; its handle's top is at h + handle"""
    b = turn([(w * .66, 0), (w * .92, h * .35), (w, h * .85), (w * 1.05, h), (w * .94, h * 1.02), (w * .88, h * .80), (0, h * .74)], n, col, (1, deep)); a = np.arctan2(b.p[:, 1], b.p[:, 0]); q = np.sin(a * n * .5 + (np.round(b.p[:, 2] / (h * .3)) % 2) * math.pi); dye(b, dark, ss(-.2, .6, q) * .55); o = [b, turn([(w * .97, h * .92), (w * 1.09, h * .95), (w * 1.09, h * 1.06), (w * .95, h * 1.08)], n, '#efb863', (1, deep))]
    if handle: o.append(pipe([(-w, 0, h), (-w * .92, 0, h + handle * .62), (0, 0, h + handle), (w * .92, 0, h + handle * .62), (w, 0, h)], .011, 5, 9, '#efb863'))
    return fuse(o)
def fruit(r=.03, col='red', leaf_=True): b = ball((0, 0, 0), (r, r, r * .94), col, 7, 5); dye(b, 'yellow', ss(.2, 1, b.p[:, 2] / r) * .35); return fuse([b, pipe([(0, 0, r * .8), (r * .2, 0, r * 1.4)], r * .12, 3, 1, 'darkwood')] + ([at(leaf(r * 1.1, r * .8, 'leaf', .2, .2, 2), (0, 0, r), (20, 0, 60))] if leaf_ else []))
def loaf(L=.13, r=.034, col='#e09a48'): s = pipe([(-L / 2, 0, 0), (0, 0, r * .3), (L / 2, 0, 0)], [r * .6, r, r * .6], 7, 5, col); dye(s, '#a8602c', ss(.3, -.6, s.normals()[:, 2]) * .5); q = np.sin(s.p[:, 0] / L * 26 + s.p[:, 1] * 30); dye(s, '#ffe2a8', ss(.5, .9, q) * ss(.2, .6, s.normals()[:, 2]) * .9); return s
def bloom_(r=.05, col='pink', heart='yellow', n=6, stem_=.0, a=1.0, cup=26): s = petals(n, r, r * .85, col, cup, heart, None, .30, 1, .2, a=a); return fuse([at(s, (0, 0, stem_)), pipe([(0, 0, -.02), (0, 0, stem_)], .006, 3, 1, 'leafdark')]) if stem_ else s
def pouch(k=1.0, col='leather', flap_=None, stud='gold'): f = Field((-.08, -.07, -.13), (.08, .07, .05), .0095); f.ell((0, 0, -.055), (.055, .034, .055)); f.box((0, 0, -.02), (.050, .026, .026), None, .012, .02); s = blob(f, 110, col); o = [s, at(slab([(-.054, .012), (-.050, -.048), (0, -.066), (.050, -.048), (.054, .012)], .012, .004, flap_ or sunny(C(col), .5)), (0, -.034, 0), (6, 0, 0)), metal(ball((0, -.044, -.050), .010, 'gold', 5, 4), stud)]; return at(fuse(o), k=k)
def lantern(k=1.0, kind='iron', light='amber', h=.15):
    """hanging from the nought"""
    b = [metal(crisp(turn([(.0, -.050), (.050, -.075), (.056, -.085), (.044, -.090)], 6), 30), kind), metal(crisp(turn([(.044, -.090 - h), (.056, -.095 - h), (.050, -.115 - h), (.0, -.12 - h)], 6), 30), kind), glow(turn([(.036, -.088 - h), (.043, -.09 - h / 2), (.036, -.088)], 6, light), None, .05), pipe([(0, 0, -.052), (.020, 0, -.028), (0, 0, 0), (-.020, 0, -.028), (0, 0, -.052)], .005, 4, 8, 'iron')]
    for i in range(3): a = i / 3 * TAU + .5; b.append(pipe([(.048 * math.cos(a), .048 * math.sin(a), -.085), (.048 * math.cos(a), .048 * math.sin(a), -.095 - h)], .0055, 4, 1, 'iron'))
    return at(fuse(b), k=k)
def brooch(r=.034, col='cyan', kind='gold'): return fuse([metal(crisp(slab(circle(r, 9), .014, .005), 30), kind), glow(ball((0, -.010, 0), (r * .6, .012, r * .6), col, 7, 4), None, .3)])
def starlet(r=.03, col='gold', n=5): return slab(rays_out(n, r * .46, r), .008, .002, col)
def moonlet(r=.036, col='yellow'): return glow(slab(crescent(r, r * .55, .6, n=9), .010, .003, col), None, .5)
# ---- small animals: the thing one smiles at
def _eye(p, r=.006): e = ball(p, r, 'ink', 5, 4); g = ball(np.asarray(p) + V(r * .3, -r * .8, r * .4), r * .35, 'white', 4, 3); g.a[:] = .3; return [e, g]
def mouse(k=1.0, col='#c9a58c', cheese=True):
    o = [ball((0, .012, .030), (.026, .034, .030), col, 8, 5), ball((0, -.020, .052), (.020, .024, .019), col, 7, 5), ball((0, -.045, .050), .005, 'pink', 5, 3), pipe([(0, .040, .012), (.030, .062, .010), (.050, .050, .018), (.062, .060, .034)], [.005, .004, .003, .0015], 4, 6, 'pink')]
    for x in (1, -1): o += [at(ball((0, 0, 0), (.0145, .004, .0145), col, 7, 4), (x * .018, -.012, .073), (0, x * 15, 0)), at(ball((0, -.003, 0), (.009, .003, .009), 'pink', 6, 3), (x * .018, -.012, .073), (0, x * 15, 0)), *_eye((x * .011, -.037, .060), .0050), ball((x * .012, -.030, .028), (.006, .008, .006), 'pink', 4, 3)]
    if cheese: o.append(at(crisp(slab([(-.014, -.010), (.016, -.010), (.0, .016)], .018, .003, 'yellow'), 30), (0, -.044, .026)))
    return at(fuse(o), k=k)
def squirrel(k=1.0, col='#e0703a', nut=True):
    f = Field((-.05, -.07, -.01), (.05, .06, .14), .0065); f.ell((0, .010, .036), (.028, .032, .036)); f.ell((0, -.012, .074), (.020, .020, .024), .02); f.ell((0, -.026, .096), (.021, .024, .020), .008); b = blob(f, 170, col); dye(b, 'cream', ss(-.018, -.035, b.p[:, 1]) * ss(.085, .070, b.p[:, 2])); o = [b, pipe([(0, .036, .016), (0, .078, .040), (0, .080, .100), (0, .050, .135), (0, .066, .160)], [.012, .026, .032, .028, .012], 6, 9, col)]; dye(o[1], '#ffc07a', ss(.07, .10, o[1].p[:, 1]) * .8)
    for x in (1, -1): o += [horn([(x * .012, -.018, .110), (x * .017, -.014, .134)], .008, 4, col, 2), *_eye((x * .015, -.040, .101), .0055), pipe([(x * .018, -.018, .066), (x * .010, -.042, .060)], .006, 4, 2, col)]
    if nut: o += [ball((0, -.048, .060), (.011, .011, .012), '#c98a4a', 6, 4), ball((0, -.048, .068), (.012, .012, .006), '#7a4a34', 6, 3)]
    return at(fuse(o), k=k)
def parrot(k=1.0, col='red', wing_='turquoise', belly='yellow'):
    f = Field((-.05, -.07, -.02), (.05, .09, .17), .0068); f.ell((0, .006, .060), (.030, .034, .050), 0, R(18, 0, 0)); f.ell((0, -.012, .122), (.025, .027, .026), .015); b = blob(f, 170, col); dye(b, belly, ss(-.010, -.028, b.p[:, 1]) * ss(.105, .085, b.p[:, 2]) * ss(.0, .03, b.p[:, 2])); o = [b, horn([(0, -.030, .128), (0, -.052, .124), (0, -.056, .104)], .013, 5, '#ffe9b0', 4)]
    for x in (1, -1): o += [ball((x * .013, -.026, .130), (.012, .011, .013), 'white', 6, 4), *_eye((x * .018, -.035, .131), .0060), at(leaf(.105, .044, wing_, .10, .1, 3, 'blue', .4, 0, .008), (x * .026, .000, .092), R(0, 0, 180 + x * 8) @ R(62, x * 60, 0)), pipe([(x * .012, -.002, .016), (x * .012, -.010, -.004)], .005, 4, 1, 'orange')]
    for i, q in enumerate((wing_, col, 'blue')): o.append(at(leaf(.13 + .015 * i, .022, q, .1, .1, 3, None, .5, 0, .005), (.010 * (i - 1), .030, .030), R(0, 0, 180 + (i - 1) * 9) @ R(58, 0, 0)))
    o += [at(leaf(.040, .014, 'yellow', -.4, .1, 2, None, .5, 0, .004), (0, -.008, .144), R(0, 0, 180 + j) @ R(-40, 0, 0)) for j in (-25, 0, 25)]; return at(fuse(o), k=k)
def bee(k=1.0, wings=True):
    b = ball((0, 0, 0), (.018, .027, .019), 'yellow', 8, 7); dye(b, '#4a2a4a', ss(.2, .5, np.sin(b.p[:, 1] / .027 * 6.6 + 1.2))); b.a[:] = .75; h = ball((0, -.028, .002), .013, '#5a3450', 6, 5); o = [b, h]
    for x in (1, -1): o += [*_eye((x * .008, -.037, .006), .0055), pipe([(x * .005, -.036, .012), (x * .010, -.048, .024)], .0018, 3, 2, 'ink')]; wings and o.append(glow(at(leaf(.044, .026, '#e8fbff', -.1, .1, 3, None, .6, 0), (x * .006, .004, .016), R(0, 0, x * 118) @ R(-32, 0, 0)), None, .6))
    return at(fuse(o), k=k)
def snail(k=1.0, col='#f0c48a', house='pink'):
    o = [pipe([(0, .045, .004), (0, .010, .008), (0, -.030, .010), (0, -.046, .030)], [.004, .013, .012, .010], 6, 6, col), at(crisp(turn([(.0, -.014), (.020, -.013), (.028, 0), (.020, .013), (0, .018)], 10, house), 60), (0, .008, .036), (0, 90, 0)), at(pipe([(.018 * math.cos(t) * (1 - t / 14), .018 * math.sin(t) * (1 - t / 14), .0165) for t in np.linspace(0, 11, 14)], .0032, 3, 14, 'cream'), (0, .008, .036), (0, 90, 0))]
    for x in (1, -1): o += [pipe([(x * .004, -.047, .036), (x * .012, -.054, .056)], .0024, 4, 2, col), ball((x * .012, -.054, .058), .0048, 'ink', 5, 4)]
    return at(fuse(o), k=k)
def owl(k=1.0, col='#a88ae0', face_='cream'):
    f = Field((-.06, -.06, -.02), (.06, .06, .15), .0072); f.ell((0, .004, .048), (.036, .034, .046)); f.ell((0, -.004, .100), (.036, .031, .031), .018); b = blob(f, 170, col); dye(b, face_, np.exp(-((b.p[:, 0] / .030) ** 2 + ((b.p[:, 2] - .100) / .024) ** 2)) * ss(-.005, -.018, b.p[:, 1])); dye(b, face_, ss(-.012, -.026, b.p[:, 1]) * ss(.078, .066, b.p[:, 2]) * (.5 + .5 * np.sign(np.sin(b.p[:, 2] * 420 + np.abs(b.p[:, 0]) * 200)))); o = [b, horn([(0, -.034, .098), (0, -.046, .088)], .007, 4, 'orange', 2)]
    for x in (1, -1): o += [ball((x * .0145, -.026, .104), (.0135, .009, .0135), 'yellow', 7, 4), *_eye((x * .0145, -.035, .104), .0078), horn([(x * .020, -.006, .122), (x * .032, -.004, .148)], .012, 4, col, 2), at(leaf(.075, .040, dusky(C(col), .4), .1, .1, 3, None, .4, 0, .008), (x * .033, .0, .078), R(0, 0, 180 + x * 6) @ R(70, x * 62, 0)), ball((x * .013, -.024, .004), (.009, .012, .006), 'orange', 5, 3)]
    return at(fuse(o), k=k)
def butterfly(k=1.0, col='#7ad0ff', tip='violet'):
    o = [pipe([(0, .018, 0), (0, -.018, .002)], [.003, .0045], 4, 2, 'ink')]
    for x in (1, -1): o += [at(leaf(.050, .040, col, 0, .05, 3, tip, .6, 0), (0, -.004, .002), R(0, 0, x * 65) @ R(-38, 0, 0)), at(leaf(.034, .030, col, 0, .05, 3, tip, .6, 0), (0, .006, .002), R(0, 0, x * 125) @ R(-30, 0, 0))]
    s = fuse(o); s.a[:] = .55; return at(s, k=k)
def frog(k=1.0, col='#7fd04a'):
    f = Field((-.05, -.05, -.01), (.05, .05, .08), .0062); f.ell((0, .006, .024), (.030, .034, .024)); f.ell((0, -.018, .042), (.026, .022, .018), .012); [f.ell((x * .017, -.018, .060), (.011, .011, .011), .006) or f.ell((x * .030, .012, .012), (.012, .022, .014), .006) for x in (1, -1)]; b = blob(f, 170, col); dye(b, '#f2f7a8', ss(-.018, -.034, b.p[:, 1]) * ss(.045, .034, b.p[:, 2])); o = [b]; [o.extend(_eye((x * .018, -.027, .063), .0070)) for x in (1, -1)]; return at(fuse(o), k=k)
def pipe_smoke(): return fuse([pipe([(0, 0, 0), (.004, -.040, -.006), (.006, -.070, -.018)], [.0040, .0045, .006], 5, 4, '#6a3a34'), wood1(pipe([(.006, -.070, -.030), (.006, -.074, .010)], [.012, .015], 7, 2, 'redwood', ends=('round', 'flat')), 'redwood'), glow(ball((.006, -.074, .011), (.011, .011, .004), 'orange', 6, 3), None, .1)])
def teapot(k=1.0, col='turquoise', spot='cream'): b = ball((0, 0, 0), (.058, .058, .050), col, 10, 7); o = [b, pipe([(.045, 0, -.005), (.080, 0, .012), (.095, 0, .050)], [.016, .010, .008], 6, 5, col), pipe([(-.050, 0, .025), (-.095, 0, .025), (-.090, 0, -.020), (-.048, 0, -.022)], .007, 5, 6, 'gold'), turn([(.038, .040), (.036, .050), (0, .060)], 9, 'gold'), ball((0, 0, .066), .010, 'gold', 6, 4)]; [o.append(ball((.052 * math.cos(a), .052 * math.sin(a), .012 * math.sin(a * 3)), .0095, spot, 5, 3)) for a in np.arange(6) * TAU / 6 + .3]; return at(fuse(o), k=k)
def hedgehog(k=1.0, col='#8a5a4a', face_='#f2cfa0'):
    b = ball((0, .010, .030), (.036, .044, .032), col, 9, 6); f_ = ball((0, -.030, .024), (.021, .030, .019), face_, 7, 5); o = [b, f_, ball((0, -.060, .026), .0055, 'ink', 5, 3)]; r = rng(4)
    for i in range(34): a = i * 2.399; e = math.asin(min(.98, .05 + i / 34 * .93)); u = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); (u[1] < -.62 and u[2] < .75) or o.append(at(turn([(.0075, 0), (0, .022)], 4, '#e8b888' if i % 3 else '#5a3a3e'), V(0, .010, .030) + u * [.034, .042, .030], aim(u + V(0, .5, 0))))
    for x in (1, -1): o += [*_eye((x * .010, -.050, .034), .0050), ball((x * .017, -.022, .040), (.007, .004, .007), face_, 5, 3)]
    return at(fuse(o), k=k)
def chick(k=1.0, col='#6fb4e8', belly='#ff8a4a'):
    """a small round bird"""
    b = ball((0, .004, .032), (.027, .032, .027), col, 9, 6); dye(b, belly, ss(-.008, -.022, b.p[:, 1]) * ss(.040, .028, b.p[:, 2])); h = ball((0, -.012, .062), (.021, .022, .020), col, 8, 6); dye(h, belly, ss(-.016, -.028, h.p[:, 1]) * ss(.064, .056, h.p[:, 2])); o = [b, h, horn([(0, -.030, .060), (0, -.045, .058)], .006, 4, 'yellow', 1), at(leaf(.060, .026, dusky(C(col), .5), .1, .1, 2, None, .4, 0, .005), (0, .026, .036), R(18, 0, 180))]
    for x in (1, -1): o += [*_eye((x * .011, -.029, .066), .0052), at(leaf(.046, .028, dusky(C(col), .35), .1, .1, 2, None, .4, 0, .006), (x * .025, -.012, .044), R(0, 0, 180 + x * 8) @ R(-12, x * 70, 0)), pipe([(x * .008, .0, .010), (x * .009, -.004, 0)], .003, 3, 1, 'orange')]
    return at(fuse(o), k=k)
def cat_scarf(p, col='#f0a050', stripe='#c8602c', z=1.520):
    """a cat asleep round his neck: the head on his left shoulder, the tail hanging before on the other"""
    a = np.linspace(-72, -292, 10); P = [(-.128 * math.sin(rad(t)), .028 - .122 * math.cos(rad(t)), z + .004 * math.sin(i) - .012 * math.cos(rad(t))) for i, t in enumerate(a)]; b = pipe(P, [.036, .050, .056, .058, .060, .060, .060, .058, .052, .036], 8, 18, col, ends=('round', 'round')); q = np.arange(len(b.p)) // 8; b.normals(); dye(b, stripe, ss(.35, .75, np.sin(q * 2.1)) * ss(-.3, .4, b.n[:, 2])); H = V(*P[0]) + V(.040, -.050, .022); h = ball(H, (.052, .045, .043), col, 10, 7); dye(h, 'cream', ss(-.022, -.038, h.p[:, 1] - H[1]) * ss(.004, -.010, h.p[:, 2] - H[2])); dye(h, stripe, ss(.4, .8, np.cos((h.p[:, 0] - H[0]) * 260)) * ss(.012, .026, h.p[:, 2] - H[2])); o = [b, h, ball(H + V(0, -.047, -.004), .0075, 'pink', 5, 3), pipe([P[0], tuple(H)], [.040, .040], 7, 2, col)]
    for x in (1, -1): o += [horn([H + V(x * .030, 0, .026), H + V(x * .040, .002, .066)], .021, 4, col, 2), pipe([H + V(x * .034, -.034, .008), H + V(x * .022, -.043, .001), H + V(x * .010, -.043, .008)], .0034, 4, 4, 'ink'), pipe([H + V(x * .024, .010, -.030), H + V(x * .026, -.036, -.062), H + V(x * .028, -.040, -.112)], [.022, .019, .020], 6, 4, col)]; dye(o[-1], 'cream', ss(-.080, -.090, o[-1].p[:, 2] - H[2]))
    T = V(*P[-1]); t = pipe([T, T + V(-.020, -.050, -.030), T + V(-.024, -.062, -.130), T + V(-.044, -.060, -.215), T + V(-.016, -.070, -.250)], [.034, .025, .024, .023, .013], 7, 13, col); dye(t, stripe, ss(.3, .7, np.sin(t.p[:, 2] * 120))); o.append(t); return [(fuse(o), 'Spine2')]
def rabbit_doll(k=1.0, col='#fbe6e0', cloth_='#6fb8e8'):
    """a rag rabbit, held by an ear: hangs from the nought"""
    f = Field((-.10, -.07, -.40), (.10, .07, -.06), .0088); f.ell((0, 0, -.165), (.046, .040, .042)); f.ell((0, 0, -.250), (.042, .034, .055), .012)
    for x in (1, -1): f.limb((x * .030, 0, -.225), (x * .080, -.010, -.270), .016, .017, .012); f.limb((x * .022, 0, -.290), (x * .036, -.010, -.365), .019, .022, .012)
    b = blob(f, 260, col); dye(b, cloth_, ss(-.212, -.217, b.p[:, 2]) * ss(-.300, -.292, b.p[:, 2]) * ss(.055, .050, np.abs(b.p[:, 0]))); o = [b, pipe([(.022, 0, -.130), (.018, .0, -.06), (0, 0, .015)], [.013, .016, .011], 6, 4, col, flat=.55, up=(0, 1, 0)), pipe([(-.022, 0, -.130), (-.055, -.004, -.080), (-.090, -.010, -.115)], [.013, .017, .011], 6, 5, col, flat=.55, up=(0, 1, 0)), ball((0, -.041, -.172), (.006, .004, .004), 'rose', 5, 3), at(slab([(-.016, -.016), (.016, -.016), (.016, .016), (-.016, .016)], .008, .002, 'orange'), (.016, -.036, -.255), (0, 12, 0))]
    for x in (1, -1): o.append(ball((x * .017, -.038, -.158), (.0065, .004, .0075), 'ink', 6, 4))
    return at(fuse(o), k=k)
def pack(seed=0, cloth_='#c8553a', roll='#f2c04a'):
    """a pedlar's great pack; its back (towards him) at y 0, its middle at the nought: rolls, pots, a lantern, a ladle"""
    o = [at(box((.40, .20, .40), .045, 'leather', (2, 1, 2), (0, .13, -.02), .94, .02), (0, 0, 0))]; s = o[0]; dye(s, 'darkleather', ss(-.10, -.20, s.p[:, 2]) * .5); fl = box((.43, .23, .15), .040, cloth_, (3, 1, 1), (0, .135, .17), .92, .01); o.append(fl); r = pipe([(-.27, .13, .295), (0, .13, .300), (.27, .13, .295)], [.072, .075, .072], 9, 4, roll, ends=('flat', 'flat')); dye(r, '#d9743a', ss(.3, .6, np.sin(r.p[:, 0] * 42))); o.append(r); r2 = pipe([(-.20, .12, .405), (.20, .12, .415)], [.048, .048], 8, 2, 'leaf', ends=('flat', 'flat')); o.append(r2); r3 = pipe([(-.17, .17, -.280), (.17, .17, -.280)], [.055, .055], 8, 2, '#5a9ad0', ends=('flat', 'flat')); o.append(r3)
    for x in (-.13, .13): o += [box((.040, .245, .46), .010, 'darkleather', (1, 1, 1), (x, .135, .0)), metal(box((.056, .020, .044), .006, 'gold', (1, 1, 1), (x, .262, .090)), 'gold'), pipe([(x, .040, .30), (x, .13, .388), (x, .222, .30)], .010, 4, 6, 'darkleather')]
    o += [at(crisp(slab(circle(.060, 9), .10, .010), 40), (.215, .15, -.06), (0, 0, 90))]; metal(o[-1], 'copper'); o.append(metal(pipe([(.235, .15, .0), (.245, .15, .12)], [.011, .008], 5, 2, 'copper'), 'copper')); o.append(at(lantern(.95, 'brass'), (-.275, .15, .23))); o.append(pipe([(-.17, .14, .26), (-.275, .15, .235)], .009, 4, 2, 'darkwood')); o.append(at(mug(.8, 'turquoise', False), (.10, .255, -.185), (0, 0, 40))); return fuse(o)
def sack(h=.42, r=.13, col='#f3e6c8', patch='#e8a04a'):
    """a full flour sack lying: its length along x"""
    f = Field((-h / 2 - .08, -r - .05, -r - .05), (h / 2 + .10, r + .05, r + .05), .016); f.ell((0, 0, 0), (h * .52, r, r * .92)); f.ell((-h * .25, 0, 0), (h * .30, r * 1.02, r * .96), .03); f.limb((h * .42, 0, .01), (h * .60, 0, .03), .045, .030, .03); f.ell((h * .60, 0, .03), (.030, .060, .055), .02); s = blob(f, 260, col); o = [s, pipe([(h * .50 + .02, .046 * math.cos(a), .02 + .046 * math.sin(a)) for a in np.linspace(0, TAU, 9)], .011, 4, 8, 'red', ends=(None, None))]; dye(s, '#b9a8c8', ss(.0, -.9, s.normals()[:, 2]) * .4); return fuse(o)
def wheat(r=.05, k=1.0):
    """a sheaf of ears, flat, its face to -y"""
    o = []
    for i, a in enumerate((-34, -12, 12, 34)): u = V(math.sin(rad(a)), -.04 * (i % 2), math.cos(rad(a))); o.append(pipe([V(0, 0, 0) - u * .7 * r, u * r * 1.0], .0035, 3, 2, HAYD)); o += [at(ball((0, 0, 0), (.0062, .0062, .0125), 'yellow', 5, 4), u * (r * (.9 + .32 * j)) + V((.006 if j % 2 else -.006), -.004, 0), (0, a, 0)) for j in range(4)]
    o.append(ball((0, -.004, -.004), (.016, .010, .010), 'red', 6, 4)); return at(fuse(o), k=k)
def wooden_sword(L=.52): return fuse([wood1(crisp(slab([(-.022, 0), (.022, 0), (.024, L * .85), (0, L), (-.024, L * .85)], .022, .006), 30), 'palewood'), wood1(box((.16, .030, .030), .008, 'wood', (2, 1, 1)), 'wood'), pipe([(0, 0, 0), (0, 0, -.12)], [.014, .016], 6, 2, 'red')])
def hayfork(L=1.45): return fuse([wood1(pipe([(0, 0, -L / 2), (.010, 0, 0), (0, 0, L / 2 - .28)], [.015, .014, .017], 6, 5), 'palewood'), metal(pipe([(0, 0, L / 2 - .32), (0, 0, L / 2 - .24)], [.021, .021], 7, 1, 'iron'), 'iron'), *[metal(pipe([(0, 0, L / 2 - .25), (x * .06, -.006, L / 2 - .215), (x * .075, .0, L / 2 - .11), (x * .066, .030, L / 2)], [.010, .010, .009, .004], 5, 7, 'steel'), 'steel') for x in (1, 0, -1)]])
def walrus(p, col='white', big=1.0):
    """a great drooping moustache"""
    o = []
    for x in (1, -1):
        for i, (dx, dz, r) in enumerate(((.050, -.040, .0125), (.040, -.052, .0115), (.024, -.050, .0100))): s = pipe([(x * .003, -.112, 1.6115 - .002 * i), (x * dx * .45 * big, -.112 - .004 * (2 - i), 1.6085 - .004 * i), (x * dx * .85 * big, -.100, 1.6085 + dz * .45 * big), (x * dx * 1.05 * big, -.092, 1.6085 + dz * big)], [r * .75, r * big, r * .95 * big, r * .25], 6, 6, col); dye(s, dusky(C(col), .45), ss(.0, -.8, s.normals()[:, 2]) * .6); o.append(s)
    s = fuse(o); p.done.append(('beard', s, p.m.solid(s, 'Head'))); return p
def fluff(p, col='#c9a184', tip='#fff0dc', r=.050, wide=.122, z=1.488, n=46, seed=3, ln=.058, low=(4, 36, -2)):
    """a thick collar of fur round neck and shoulders: round soft locks in three rows, each lying down over the next. low: how far down it comes before, at the side, behind (degrees, as yoke's); ln: a lock's length"""
    g = rng(seed); y = yoke(p.c, *low, 66, (.030, .034), (.034, .040), n=24, m=5, k=0, amp=0); u_, W_ = lst(y.skin(dusky(C(col), .35), fold=0))[0]; o = [(u_, W_)]; big = r / .050
    for row, (t, m, k) in enumerate(((3.30, .46, 1.0), (1.95, .38, 1.0), (.75, .30, .92))):
        m = max(9, int(round(n * m)))
        for i in range(m):
            th = (i + .5 * (row % 2) + g.uniform(-.14, .14)) / m * 360; q, nn = p_on(y, th, t); q2, _ = p_on(y, th, max(0, t - .5)); d = unit(q - q2); s = np.cross(d, nn); w = g.uniform(.88, 1.12) * k * big; l = ln * 1.22 * w; sw = s * g.uniform(-.012, .012); dn = V(0, 0, -1)
            E_ = ((-.42, .62, -.004, 0), (.10, 1.0, .019 * w, 0), (.55, .92, .021 * w, .12), (.88, .52, .012, .36), (1.0, .10, .000, .52)); pt = [q + d * l * e + dn * l * z + s * (x * .040 * w * k_) + nn * (h - (.017 * w if x else 0)) + sw * max(e, 0) for e, k_, h, z in E_ for x in (-1, 0, 1)]; F_ = [t_ for r_ in range(4) for c_ in range(2) for t_ in ((r_ * 3 + c_, r_ * 3 + c_ + 1, r_ * 3 + c_ + 4), (r_ * 3 + c_, r_ * 3 + c_ + 4, r_ * 3 + c_ + 3))]
            f = Skin(np.array(pt), np.array(F_)); f = f if (f.normals() @ nn).mean() > 0 else Skin(np.array(pt), np.array(F_)[:, ::-1]); f.n = None; f.normals(); paint_(f, col); e = np.repeat([q_[0] for q_ in E_], 3); dye(f, tip, ss(.05, .95, e) * .92); w_ = p.m.solid(u_, 'Spine2') if isinstance(W_, str) else W_
            j = int(np.argmin(((u_.p - q) ** 2).sum(1))); o.append((f, np.repeat(w_[:, j:j + 1], len(f.p), 1)))
    for f, _ in o: f.k[:] = .35
    return o
def diamond(r=.05, col='cream', k=1.4): return slab([(0, -r * k), (r, 0), (0, r * k), (-r, 0)], .008, .002, col)
def flat_collar(p, col, front=20, side=46, back=16, out=(.034, .040), n=26, open_=14, hem=None):
    """a turned-down collar lying on the shoulders"""
    y = yoke(p.c, front, side, back, 66, out, (out[0] + .008, out[1] + .010), n=n, m=3, a0=open_, a1=360 - open_, hem=hem); q = y.skin(col, hem=.008, fold=0); return q if isinstance(q, list) else [q]
def goggles(z=1.785, tilt=6, rim='brass'):
    """pushed up over the brow"""
    o = [];
    for x in (1, -1): o += [at(fuse([metal(turn([(.024, -.012), (.032, -.010), (.033, .010), (.025, .014)], 10), rim), ball((0, 0, .013), (.0255, .0255, .008), '#4fb8dc', 9, 4)]), (x * .036, -.128, z), R(0, 0, x * 14) @ R(90 - 18, 0, 0))]
    o.append(metal(ball((0, -.137, z), (.010, .008, .008), 'gold', 5, 3), rim)); o.append(pipe([(.126 * math.sin(t), .010 - .142 * math.cos(t), z - .004 - .010 * math.cos(t)) for t in np.linspace(rad(28), TAU - rad(28), 12)], [.009] * 12, 5, 12, 'darkleather', flat=1.7)); return [(fuse(o), 'Head')]
def keys(k=1.0):
    o = [metal(at(ring3(.034, .0045, 10), (0, 0, -.030)), 'gold')]
    for i, (a, q) in enumerate(((-22, 'gold'), (4, 'steel'), (26, 'copper'))): u = at(metal(fuse([pipe([(0, 0, 0), (0, 0, -.085)], .0062, 5, 1, 'gold'), at(ring3(.014, .0050, 7), (0, 0, .010)), box((.026, .008, .012), .002, 'gold', (1, 1, 1), (.013, 0, -.078)), box((.020, .008, .010), .002, 'gold', (1, 1, 1), (.010, 0, -.058))]), q), (.010 * (i - 1), -.004 * i, -.070), (0, a, 0)); o.append(u)
    return at(fuse(o), k=k)
def honeypot(k=1.0):
    """hanging from the nought"""
    b = turn([(.040, -.155), (.062, -.130), (.066, -.095), (.052, -.055), (.044, -.050), (.050, -.040), (.044, -.032), (0, -.030)], 11, '#e8934a'); dye(b, 'yellow', ss(-.075, -.060, b.p[:, 2] + .014 * np.sin(np.arctan2(b.p[:, 1], b.p[:, 0]) * 5))); s = [b, pipe([(-.050, 0, -.045), (-.030, 0, -.008), (0, 0, 0), (.030, 0, -.008), (.050, 0, -.045)], .006, 4, 7, 'rope'), at(bee(.75), (.0, -.070, -.090), R(80, 0, 0) @ R(0, 0, 20)), wood1(pipe([(.018, 0, -.04), (.044, 0, .045)], .006, 4, 1, 'wood'), 'wood')]; return at(fuse(s), k=k)
def horseshoe(r=.05, kind='steel'): a = np.linspace(rad(-215), rad(35), 11); s = metal(pipe([(r * math.cos(t), 0, r * 1.1 * math.sin(t)) for t in a], [.009, .011, .012, .013, .014, .014, .014, .013, .012, .011, .009], 5, 14, 'steel', flat=.7, up=(0, 1, 0)), kind); return fuse([s, at(glow(ball((0, 0, 0), (.016, .009, .016), 'coral', 7, 5), None, .5), (0, 0, 0))])
def carrots(k=1.0):
    """a bunch hanging from the nought, green end up"""
    o = []
    for i, (a, l) in enumerate(((-20, .15), (-2, .18), (17, .155))): c = horn([(0, 0, -.045), (0, 0, -.045 - l)], .021, 7, 'orange', 3, .06); dye(c, '#e8662c', ss(.4, .8, np.sin(c.p[:, 2] * 160)) * .5); o.append(at(c, (.013 * (i - 1), -.008 * (i == 1), 0), (0, -a, 0)))
    o += [at(leaf(.12, .035, q, .5, .1, 3, None, .6, 0), (0, 0, -.042), R(0, 0, a) @ R(-66, 0, 0)) for q, a in (('leaf', 0), ('leafdark', 75), ('leaf2', 150), ('leaf', 220), ('leafdark', 290))]; o.append(pipe([(0, 0, 0), (0, 0, -.05)], .010, 4, 1, 'rope')); return at(fuse(o), k=k)
