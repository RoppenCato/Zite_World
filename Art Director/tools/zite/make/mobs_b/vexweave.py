"""vexweave, boss of the Silk Cathedral: the Silkmother. 4 m high; eggs shine through her hind body, a collar and crown of silk stand behind her face, three of her children ride on her back."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from many import *; from aid import *
OUT = args()[0]
b = Many(h=1.62, body=(1.70, 1.20, .92), abdomen=(2.75, 2.2, 2.1), reach=(2.75, 2.45, 2.40, 2.95), knee=3.25, fan=(48, 14, -22, -60), parts=4, prof=[(.10, .72), (.40, 1.0), (.76, .55), (1, 0)], lift=36, feelers=True, head=.8, jaw=.55); J = b.J; H = J['body'].copy(); A = J['abdomen'].copy()
BL, DP, VI, LT, GL, PK, SI = '#2a56e6', '#2a2790', '#7a3fe0', '#79b0ff', '#5ff6ee', '#ff86d2', '#efe4ff'
F_ = H + V(0, -.66, .62)      # the middle of her face
b.head['head'] = H + V(0, -.36, .42); b.tip['head'] = F_ + V(0, -.3, .1)
for s, x in (('L', 1), ('R', -1)): b.head['jaw' + s] = F_ + V(.15 * x, -.24, -.30); b.tip['jaw' + s] = F_ + V(.10 * x, -.42, -.98); b.head['feel' + s] = F_ + V(.36 * x, -.10, -.34); b.tip['feel' + s] = F_ + V(.34 * x, -.86, -.62)
Mlift = R(36, 0, 0); onab = lambda v: A + Mlift @ np.asarray(v, float)
for i, (x, y, z) in enumerate(((.34, .95, 1.14), (-.42, 1.45, 1.04), (.05, 1.95, .74))): b.bone('child%d' % (i + 1), 'abdomen', onab((x, y, z)), onab((x, y, z + .2)), .05)
parts = []; g = rng(7)
# ---- the front: a slim waist, a breast raised like a queen's, a small proud face
f = Field(H + V(-1.0, -1.6, -.85), H + V(1.0, 1.1, 1.5), .034); f.ell(H + V(0, .20, -.02), (.58, .70, .42)); f.ell(H + V(0, -.30, .16), (.50, .46, .50), .2); f.ell(H + V(0, .55, .10), (.30, .40, .28), .15); f.limb(H + V(0, -.35, .35), F_ + V(0, .1, -.05), .34, .34, .15); f.ell(F_ + V(0, .02, .06), (.47, .40, .42), .12); f.ell(F_ + V(0, -.20, -.18), (.33, .28, .22), .12); [f.ell(F_ + V(.20 * x, -.28, -.02), (.20, .14, .20), .08) for x in (1, -1)]; [f.ell(H + V(.42 * x, .02, .06), (.22, .55, .22), .12) for x in (1, -1)]
fr = blob(f, 2200, BL, 1); q = fr.p - H; dye(fr, DP, ss(.05, -.30, q[:, 2])); dye(fr, VI, ss(-.15, .7, q[:, 1]) * .8); dye(fr, LT, ss(.55, .95, q[:, 2]) * .5); fz = ss(.30, .52, q[:, 2]) * ss(.0, -.28, q[:, 1]); dye(fr, '#c9b6ff', np.exp(-((fr.p - F_ - V(0, -.36, -.10)) ** 2 / np.array([.075, .2, .11])).sum(1)) * .95); hd = ss(H[2] + .32, H[2] + .55, fr.p[:, 2]) * ss(.25, -.05, q[:, 1]); parts.append((fr, b.share(fr, {'head': hd, 'body': 1 - hd})))
mk = []
def put(k, sh, at_, out, bone, **kw):
    o = lay(k, sh, at_, out, **{**dict(up=(0, 0, 1), lift=.018), **kw})
    if o is not None: mk.append((o, bone))
put(fr, curl(.17, 1.3, .045, GL, .08), H + V(.0, -.75, .12), (0, -1, .1), 'body'); [put(fr, stroke([(0, -.22), (.05 * x, -.05), (.0, .14)], [.01, .05, .01], GL, .1), H + V(.30 * x, -.60, .10), (.5 * x, -1, 0), 'body') for x in (1, -1)]
# ---- eyes: two great ones under heavy lids, six like a string of jewels over them
for x in (1, -1):
    e0 = F_ + V(.205 * x, -.335, .055); parts += [(eye(e0, .165, (.24 * x, -1, -.02), '#48e6ff', '#0f1a5a', .40, 2.0, .10, None, size=1.02), 'head')]; parts.append((pipe([e0 + V(-.155 * x, -.115, .040), e0 + V(-.02 * x, -.160, .120), e0 + V(.150 * x, -.095, .165), e0 + V(.27 * x, .02, .26)], [.028, .062, .055, .010], 7, 8, DP, ends=('round', 'tip')), 'head'))
    for j, (dx, dy, dz, r_, c) in enumerate(((.115, -.285, .315, .078, PK), (.275, -.215, .330, .066, '#7ff8ff'), (.395, -.085, .270, .055, PK))): parts.append((gem_eye(F_ + V(dx * x, dy, dz), r_, (dx * x * 1.5, -1, .55), c, DP, a=.08), 'head'))
put(fr, star(.075, 4, .4, '#fff2b0', .02), F_ + V(0, -.42, .20), (0, -1, .3), 'head', lift=.03)
for s, x in (('L', 1), ('R', -1)):      # fangs like ivory sabres; two small hands folded before her
    a, t = b.head['jaw' + s], b.tip['jaw' + s]; ch = ball(a + V(0, -.01, .02), (.155, .175, .20), VI, 11, 8); dye(ch, LT, ss(.0, .2, ch.p[:, 2] - a[2]) * .6); fg = horn([a + V(0, -.05, -.08), lerp(a, t, .5) + V(.06 * x, -.09, 0), t + V(-.03 * x, .06, 0)], .095, 9, 'cream', 8); dye(fg, PK, ss(a[2] - .40, t[2], fg.p[:, 2]) * .9); fg.a = 1 - .5 * ss(a[2] - .45, t[2], fg.p[:, 2]); parts += [(ch, 'jaw' + s), (fg, 'jaw' + s)]
    a, t = b.head['feel' + s], b.tip['feel' + s]; m_ = lerp(a, t, .45) + V(.16 * x, -.02, .20); c_ = ball(t + V(0, -.03, 0), (.10, .12, .10), SI, 9, 6); c_.normals(); cf = fur_on(c_, 14, .17, .10, lambda P_, N_: N_ + V(0, .4, 0), '#c9b0ff', '#ffffff', None, 3, .5, 2); parts += [(pipe([a, m_, t], [.075, .062, .070], 8, 7, BL), 'feel' + s), (c_, 'feel' + s), (cf, 'feel' + s)]
# ---- the hind body: a lantern. A dark shell on top, below and at the sides the eggs shine through
f = Field(V(-1.45, -.45, -1.45), V(1.45, 3.05, 1.45), .046); f.chain([V(0, .02, 0), V(0, .75, .04), V(0, 1.35, .04), V(0, 2.05, -.02), V(0, 2.55, -.12)], [.30, .86, 1.00, .66, .16], .25); [f.ell(V(.36 * x, .62, .34), (.52, .62, .52), .2) for x in (1, -1)]; f.ell(V(0, .85, 1.10), (.09, .85, .22), .15, cut=True)
hb = blob(f, 2800, BL, 1); q = hb.p; n = hb.normals(); side = np.clip(np.abs(q[:, 0]) / .95, 0, 1); shell = ss(.10, .55, q[:, 2] + .10 * np.sin(q[:, 1] * 5)); dye(hb, '#6a2fc0', 1 - shell); dye(hb, LT, ss(.62, 1.05, q[:, 2]) * ss(2.0, .3, q[:, 1]) * .65); dye(hb, VI, ss(1.5, 2.5, q[:, 1]) * .9)
from mathutils.bvhtree import BVHTree
tree = BVHTree.FromPolygons(hb.p.tolist(), hb.f.tolist()); eggs = []; cand = on_ball(260, 2); cen = V(0, 1.25, .02); near_ = []
for d in cand:
    h = tree.ray_cast(Vector(cen + d * 3), Vector(-d))
    if h[0] is None: continue
    c = np.array(h[0]); nn = np.array(h[1]); r_ = g.uniform(.17, .30) * (1 - .35 * ss(1.6, 2.4, c[1])) * (1 - .3 * ss(.6, .1, c[1]))
    if c[2] > .20 + .12 * math.sin(c[1] * 5) or c[1] < .28 or c[1] > 2.38 or any(np.linalg.norm(c - e[0]) < (r_ + e[1]) * .86 for e in near_): continue
    near_.append((c, r_, nn))
EC = ('#ff86cf', '#f76cc0', '#ffa577', '#e48af2')
for i, (c, r_, nn) in enumerate(near_):
    e = ball((0, 0, 0), (r_, r_, r_ * 1.0), EC[i % 4], 10, 7, .05, i); cc = c - nn * r_ * .42; up_ = (e.p @ nn) / r_; dye(e, '#ffe3c4', ss(.55, 1, up_) * .55); dye(e, '#b8329c', ss(.55, -.1, up_) * .85); e.a = .56 + .24 * ss(.7, .0, up_); e.p = e.p + cc; e.n = None; eggs.append(e)
    dd = np.linalg.norm(hb.p - c, axis=1); gl_ = ss(r_ * 1.9, r_ * .8, dd); dye(hb, '#e052c0', gl_ * .60); hb.a = np.minimum(hb.a, 1 - .24 * gl_)
    if i % 3 == 0:      # somebody looks out
        side_v = unit(np.cross(nn, Mlift.T @ V(0, 0, 1))); up2 = np.cross(side_v, nn); up2 = up2 if (Mlift @ up2)[2] > 0 else -up2; lo = unit(nn + .25 * up2 * g.uniform(-1, 1) + .25 * side_v * g.uniform(-1, 1)); eggs += [ball(cc + unit(lo + side_v * .17 * k) * r_ * .985, r_ * .115, '#5a2070', 6, 4) for k in (1, -1)]
ribs = []      # dark seams between shell and eggs, like the lead of a window
for x in (1, -1): Y = np.linspace(.12, 2.35, 9); P_ = []; 
seam = []
for x in (1, -1):
    P_ = []
    for y in np.linspace(.15, 2.40, 11):
        zz = .30 + .13 * math.sin(y * 5); h = tree.ray_cast(Vector((3 * x, y, zz)), Vector((-x, 0, 0)))
        if h[0] is not None: P_.append(np.array(h[0]))
    seam.append(pipe(P_, [.030, .055, .062, .055, .025], 6, 26, DP)); seam += [shine(p_, .055, GL, .06, 7, 5) for p_ in P_[1:-1:2]]
hm = []
for sh, at_, out, kw in ((moon(.40, .55, GL, .05, 18, -90), (0, .98, 1.1), (0, -.10, 1), {}), (star(.13, 4, .4, '#fff2b0', .03), (0, 1.02, 1.1), (0, 0, 1), {}), (dot(.075, PK, .05, 9), (0, 1.55, .9), (0, .3, 1), {}), (dot(.055, GL, .05, 9), (0, 1.80, .8), (0, .5, 1), {}), (dot(.040, GL, .05, 9), (0, 2.02, .7), (0, .7, 1), {}), *[(at(curl(.25, 1.3, .072, GL, .07), (0, 0, 0), (0, 0, 0), (x, 1, 1)), (.66 * x, .75, .7), (.75 * x, -.1, 1), {}) for x in (1, -1)], *[(stroke([(-.05 * x, -.40), (.05 * x, -.1), (.0, .2), (-.12 * x, .42)], [.02, .07, .05, .01], GL, .08), (.62 * x, 1.60, .55), (.9 * x, .3, 1), {}) for x in (1, -1)]):
    o = lay(hb, sh, at_, out, up=(0, 1, 0), lift=.022, **kw); hm += [o] if o is not None else []
hind = at(fuse([hb, *eggs, *seam, *hm]), A, Mlift); parts.append((hind, 'abdomen')); parts += [(at(horn([(0, 0, 0), (0, .20, .01), (0, .40, .05)], .10, 7, PK, 5), onab((x, 2.52, z)), Mlift @ R(0, 0, a)), 'rear') for x, z, a in ((0, -.06, 0), (.12, -.18, -16), (-.12, -.18, 16))]
# ---- a mantle of white down where the two bodies meet
col = ball(A + V(0, -.22, .10), (.60, .30, .52), '#b79cff', 16, 10); col.normals(); rf = fur_on(col, 120, .50, .22, lambda P_, N_: unit(N_ * [1, 0, 1] + V(0, -.05, .1)) + V(0, .60, 0), '#b79cff', '#ffffff', lambda P_, N_: ss(-.6, -.1, N_[:, 2]) * ss(-.75, -.3, N_[:, 1]), 4, .75, 2); parts += [(col, 'body'), (rf, 'body')]
bib = fur_on(fr, 60, .30, .15, lambda P_, N_: unit(N_ * [1, 1, 0]) * .35 + V(0, .1, -1), '#b79cff', '#ffffff', lambda P_, N_: ss(H[2] + .16, H[2] + .30, P_[:, 2]) * ss(H[2] + .50, H[2] + .36, P_[:, 2]) * (P_[:, 1] < H[1] + .1), 6, .55, 2); parts.append((bib, 'body'))
# ---- the silk: a collar like a queen's, spokes with drops of dew, threads between them
Q0 = F_ + V(0, .20, .02); tilt = R(-14, 0, 0); silk = []; an = np.linspace(-112, 112, 11); LN = [.80, 1.02, 1.10, 1.24, 1.38, 1.72, 1.38, 1.24, 1.10, 1.02, .80]; sp_ = lambda a, r_, back=.0: Q0 + tilt @ V(math.sin(math.radians(a)) * r_, .10 * r_ + back, math.cos(math.radians(a)) * r_)
for a, l in zip(an, LN):
    k = pipe([sp_(a, .30), sp_(a, l * .6, -.03), sp_(a, l, .05)], [.050, .036, .020], 6, 5, SI); k.a[:] = .72; dr = ball(sp_(a, l + .05, .05), .062 if l < 1.5 else .10, GL if l < 1.5 else '#ffe08a', 9, 6); dr.a[:] = .06; silk += [k, dr]
for t, r_ in ((.42, .022), (.62, .022), (.82, .024), (.98, .026)):
    for i in range(10): l0, l1 = LN[i] * t, LN[i + 1] * t; a0, a1 = an[i], an[i + 1]; k = pipe([sp_(a0, l0), sp_((a0 + a1) / 2, (l0 + l1) / 2 * .86, .02), sp_(a1, l1)], r_, 4, 4, SI, ends=(None, None)); k.a[:] = .55; silk.append(k)
silk = fuse(silk); parts.append((silk, 'head'))
# ---- legs: long and fine, silk cuffs over the knees, feet like needles
for i, s in b.FEET:
    L = b.leg(i, s, .190, BL, GL, .08, 9, [(.75, 1.0, .70), (.62, .92, .52), (.50, .60, .34), (.34, .38, .06)], None, .78, 7); a = b.line(i, s)
    for k, bn in L:
        if k.a.min() < 1: continue
        seg = 'abcd'.index(bn[2]); e = a[seg + 1] - a[seg]; t = (k.p - a[seg]) @ e / (e @ e); up_ = k.normals()[:, 2]; dye(k, DP, ss(.1, -.7, up_) * .7); dye(k, LT, ss(.2, .9, up_) * ss(.10, .30, t) * ss(.9, .6, t) * .55)
        if seg == 2: dye(k, VI, ss(.2, .9, t))
        if seg == 3: dye(k, VI, 1 - ss(.0, .7, t)); dye(k, PK, ss(.35, .9, t))
        if seg == 1: dye(k, GL, ((np.abs(t - .42) < .030) | (np.abs(t - .54) < .022)).astype(float)); k.a = np.where((np.abs(t - .42) < .030) | (np.abs(t - .54) < .022), .15, k.a)
    parts += L; K_ = a[2]; dn = unit(a[3] - a[2]); cu = at(turn([(.10, -.02), (.135, .08), (.125, .22), (.08, .26)], 10, SI), K_, aim(dn)); cu.normals(); ft = fur_on(cu, 16, .26, .12, lambda P_, N_: N_ * .35 + dn, '#c9b0ff', '#ffffff', None, i + 3, .45, 2); parts += [(cu, 'l%dc%s' % (i, s)), (ft, 'l%dc%s' % (i, s))]
# ---- her children: round, eight-legged, all eyes
for i, (c, sz, yaw) in enumerate((('#7fd0ff', .20, 200), ('#ff9ade', .17, 150), ('#b79cff', .23, 185))):
    L = [ball((0, .02, .5), (.62, .62, .50), c, 11, 8), ball((0, -.45, .55), (.40, .34, .34), c, 9, 6)]; L += [eye(V(.17 * x, -.72, .66), .16, (.3 * x, -1, .3), GL, '#0f1a5a', .5, 1, .2, None, size=1.1) for x in (1, -1)]; L += [pipe([(.35 * x, -.35 + .24 * j, .45), (.85 * x, -.55 + .38 * j, .95), (1.15 * x, -.70 + .50 * j, .0)], [.11, .09, .04], 5, 4, c) for x in (1, -1) for j in range(4)]; L.append(dot(.01, GL)); k = fuse(L[:-1]); bn = 'child%d' % (i + 1); parts.append((at(k, b.head[bn], Mlift @ R(-10, 0, yaw - 180), sz), bn))
parts += mk; b.one(parts, reach=.42, rays=14)
# ------------------------------------------------------------ movements: large, unhurried; the children hop when she shakes
def kids(u, p, k=1.0, n=1):
    for i, o in ((1, .0), (2, .33), (3, .6)): h = abs(S(u * n + o)) ** 3 * k; p.move('child%d' % i, 0, 0, .10 * h); p.rot('child%d' % i, 0, 25 * S(u * n * .5 + o) * k if n % 2 == 0 else 25 * k * S(u * n + o))
def idle_(u, p, s): g = bump(u, .20, .32, .50); g2 = bump(u, .58, .70, .88); p.rot('head', -5 * g, 15 * g - 13 * g2, 5 * g - 4 * g2); p.rot('jawL', -10 * bump(u, .66, .72, .80)); p.rot('jawR', -10 * bump(u, .68, .74, .82)); kids(u, p, .9, 2)
b.idle(secs=4.0, also=idle_, breath=.9, tap=((1, 'R', .10), (2, 'L', .55))); b.walk(secs=1.6, stride=1.25, lift=.36, sway=2.2, also=lambda u, p, s: kids(u, p, .5, 2)); b.run(secs=.87, stride=1.75, lift=.40, sway=3.0, also=lambda u, p, s: kids(u, p, .8, 2))
b.bite(secs=1.30, hit=.48, reach=.75, also=lambda u, p, s: kids(u, p, .6, 3)); b.rear('attack2', 1.67, hit=.54, high=26, reach=.5, also=lambda u, p, s: kids(u, p, 1.2, 3)); b.call('cast', 2.2, up=.34, also=lambda u, p, s: kids(u, p, 1.4, 6)); b.spin('web', 1.9, hit=.60, over=74, also=lambda u, p, s: kids(u, p, .5, 3)); b.flinch('hit', .60, also=lambda u, p, s: kids(u, p, 1, 1)); 
def sink(u, p):      # rises once more, then sinks down on her belly, leaning; the legs slide apart, the crown bows
    k = b.h; g = key(u, (0, 0), (.14, 1), (.30, .2), (1, 0)); a = key(u, (0, 0), (.16, 0), (.46, 1), (.53, .93), (.60, 1), (1, 1)); c = key(u, (0, 0), (.22, 0), (.52, .72), (.70, .95), (.76, .84), (.82, 1), (1, 1)); p.move('body', .16 * a * k, .10 * k * g, (.28 * g - .68 * a) * k); p.rot('body', -14 * g + 4 * a, 9 * a, 15 * a); p.rot('head', -12 * g + 11 * a, -10 * a, 12 * a); p.rot('abdomen', 14 * g - 17 * a); p.rot('rear', -10 * a); b.extras(p, u, 4, 4, 5 * (1 - a)); [p.rot('jaw' + x, -30 * g - 46 * a) for x in 'LR']; [p.rot('feel' + x, -20 * g - 30 * a) for x in 'LR']; kids(u, p, .8, 3)
    return {l: b.out[l] * (.30 + .28 * ((l[0] * 3 + (l[1] == 'L')) % 4)) * c + V(0, 0, .5 * k * g * (l[0] < 3)) for l in b.FEET}
b._go('death', 2.4, sink, False, None); b.ground('death', 'body', only=lambda u: u > .30)
def eggs_(u, p):      # rises, bends her hind body under her, shivers three times, and at .72 the clutch lies on the ground
    k = b.h; g = key(u, (0, 0), (.24, 1), (.82, 1), (1, 0)); s = sum(bump(u, c - .06, c, c + .06) for c in (.38, .50, .62)); d = bump(u, .66, .72, .86); p.move('body', 0, -.10 * k * g, (.30 * g + .05 * s - .12 * d) * k); p.rot('body', -16 * g + 5 * d); p.rot('head', 22 * g + 6 * s, 0, 4 * S(u * 2) * g); p.rot('abdomen', -58 * g - 6 * s - 8 * d, 4 * S(u * 12) * s); p.rot('rear', -14 * g - 12 * s); b.extras(p, u, 4, 4, 6); kids(u, p, 1, 4)
    b.feet(p, {(4, x): V(y * .18, .10, 0) * k * g for x, y in (('L', 1), ('R', -1))})
b.clip('eggs', 2.5, eggs_, False); beats(b, attack=.63, attack2=.90, web=1.14, eggs=1.80); b.save(OUT)
