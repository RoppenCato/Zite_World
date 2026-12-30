"""What the creatures of the Stormcoast share: faces of sailors, hats, claws, fish, shells, coral, a parrot, a gun on a bone of its own. from coast import * (brings night.py along). By Percy, AD's helper for the night and the coast.
  mug(m, ...)                      a sailor's head out of a few numbers: skull, jaw, chin, nose, cheeks, ears, mouth; (skin, Z) - Z(x, y, z) a place on it
  tricorn(...)                     a three-cornered hat, its rim's nought at the brow
  fish(L, ...) scallop(r) conch(r, h) starfish(r) coral(h, seed) barnacle(r) strewn(skin, n, make)      small things of the sea; strewn: many of them grown on a skin (.root)
  claw(k)                          a crab's great claw along +x: (hand, moving finger, its hinge)
  parrot(k)                        a loud bird: [(skin, bone)], and its bones by perch()
  hold_at(m, p, bone, ...)         a thing on a bone of its own (its length +z, its top +x) brought before him, both fists on it
  stripe(s, ...)                   sailors' stripes round body and arms"""
from night import *
from man import Man
CORAL, TURQ, SUN, STORM, PEARL, FOAM = '#ff6a55', '#22c4c2', '#ffd033', '#2c5fb0', '#fbf1e0', '#eafcff'
def stripe(s, a, b, wide=.055, x0=.20, mask=1.0, off=0.0):
    """round the body by height, along the arms by how far out"""
    x, z = np.abs(s.p[:, 0]), s.p[:, 2]; q = np.where(x > x0, x - x0 + 1.0, z); dye(s, a, mask); return dye(s, b, ss(-.12, .12, np.sin((q + off) * math.pi / wide)) * mask)
def mug(m, col='#f2b48c', dark='#b8604a', k=None, skull=(.094, .106, .108, .016, .145), face=(.076, .080, .072, -.028, .068), chin=(.044, .036, .036, -.074, .008), nose=(((0, -.092, .116), (0, -.132, .090), (0, -.146, .066)), (.016, .024, .026)), cheek=(.056, -.062, .062, .033), ear=.034, brow=.016, sock=(.040, -.106, .108, .025), mouth=None, tris=1000, blush='#ff6a4a', more=None, jowl=0.0):
    k = k or m.hs * m.S * 1.04; H = m.J['Head']; Z = lambda x, y, z: H + V(x, y, z) * k; f = Field(Z(-.20, -.26, -.10), Z(.20, .18, .30), .0078 * k); E = lambda q, kk=0.0, **a: f.ell(Z(0, q[3], q[4]), np.array(q[:3]) * k, kk * k, **a); E(skull); E(face, .035); E(chin, .028)
    f.chain([Z(*q) for q in nose[0]], [r * k for r in nose[1]], .014 * k)
    for x in (1, -1):
        f.limb(Z(.010 * x, -.104, .136), Z(.064 * x, -.076, .148), brow * k, brow * .8 * k, .012 * k); f.ell(Z(cheek[0] * x, cheek[1], cheek[2]), np.array([1, .92, .82]) * cheek[3] * k, .018 * k); f.ell(Z(sock[0] * x, sock[1], sock[2]), np.array([1.05, .9, .95]) * sock[3] * k, .008 * k, cut=True)
        if jowl: f.ell(Z(.050 * x, -.040, .012), np.array([.034, .040, .034]) * jowl * k, .02 * k)
        if ear: f.ell(Z(.100 * x, .012, .088), np.array([.016, .024, 1.15 * ear]) * k, .008 * k); f.ell(Z(.112 * x, .004, .088), np.array([.010, .013, .72 * ear]) * k, .004 * k, cut=True)
    if mouth: f.ell(Z(mouth[3] if len(mouth) > 3 else 0, -.115, mouth[0]), np.array([mouth[1], .050, mouth[2]]) * k, .008 * k, cut=True)
    if more: more(f, Z, k)
    s = blob(f, tris, col); q = (s.p - H) / k; tip = np.asarray(nose[0][-1], float); dye(s, blush, np.exp(-((q - tip) ** 2).sum(1) / .0010) * .75); dye(s, blush, np.exp(-((np.abs(q[:, 0]) - cheek[0]) ** 2 + (q[:, 1] - cheek[1] + .02) ** 2 + (q[:, 2] - cheek[2]) ** 2) / .0011) * .55); dye(s, dark, np.exp(-((np.abs(q[:, 0]) - sock[0]) ** 2 + (q[:, 2] - sock[2]) ** 2) / .0010) * ss(-.04, -.08, q[:, 1]) * .45)
    if mouth: dye(s, '#6e1c30', ((q[:, 0] - (mouth[3] if len(mouth) > 3 else 0)) ** 2 / mouth[1] ** 2 + (q[:, 2] - mouth[0]) ** 2 / mouth[2] ** 2 < 1.25) * (q[:, 1] < -.05) * 1.0 * (q[:, 1] > (-.118 if len(mouth) < 5 else mouth[4])))
    return s, Z, k
def lit(s, k=.18): s.a = np.minimum(s.a, 1 - k); return s      # what lies in a great hat's shade keeps a little light of its own
def grin(Z, k, z, w, y=-.098, n=6, col='#fff3d8', gold=(1,), miss=(3,), r=.009, up=True):
    """a row of teeth, some gold, some gone"""
    o = []
    for i in range(n):
        if i in miss: continue
        x = (i / (n - 1) - .5) * 2 * w * .82; t = box((2 * w * .82 / (n - 1) * .86 * k, .014 * k, r * 2 * k), .003 * k, 'gold' if i in gold else col); o.append(at(t, Z(x, y + abs(x) * .45, z), (0, 0, x * 300)))
    return fuse(o)
def tricorn(r=.13, out=.15, crown=.10, lift=.13, col=STORM, trim='gold', corner=.35, n=36, front=-90, th=.010, under=None, tilt=0, rim=.009, back=1.0):
    A = np.radians(np.linspace(0, 360, n + 1)); c = .5 + .5 * np.cos(3 * (A - math.radians(front))); net = []
    for t in (0, .22, .45, .68, .86, 1.0): rad = r + out * t * (1 + corner * c) * (1 - .30 * (1 - c) * t); z = lift * (1 - c) ** .9 * t ** 1.7 + lift * .10 * c * t * t; net.append(np.stack([np.cos(A) * rad, np.sin(A) * rad * 1.08, z], 1))
    net = np.array(net); b = cloth(net[:, ::-1], col, th, under); e = net[-1][:-1]; ed = metal(pipe(np.concatenate([e, e[:1]]), rim, 5, n, trim, ends=(None, None)), trim) if trim in ('gold', 'silver', 'brass') else pipe(np.concatenate([e, e[:1]]), rim, 5, n, trim, ends=(None, None)); cr = turn([(r * 1.02, -.012), (r * 1.04, .012), (r * 1.0, crown * .55), (r * .86, crown * .88), (r * .5, crown * 1.04), (0, crown * 1.08)], 18, col, (1, 1.08)); bd = turn([(r * 1.05, .004), (r * 1.075, .010), (r * 1.06, .034), (r * 1.03, .038)], 18, trim if trim.startswith('#') else 'gold', (1, 1.08)); return fuse([b, ed, cr, hollow(bd, .6)])
def plume(P, w, col, tip=None, n=3, seed=0, up=(0, 0, 1)):
    """an ostrich feather: broad tongues laid one over the other along a spine, each curling out at its end"""
    P = np.asarray(P, float); up = unit(np.asarray(up, float)); L = []; tip = tip or col; T = np.linspace(0, 1, 7); Q = np.array([spline(P, t) for t in T]); D = unit(np.gradient(Q, axis=0))
    L.append(lock([*Q], [w * k for k in (.25, .55, .80, .90, .80, .50, .06)], [w * .16, w * .18, w * .18, w * .16, w * .14, w * .10, .003], up, col, tip, 9, sides=6))
    for i in range(1, 6):
        for x in (1, -1):
            s = unit(np.cross(D[i], up)) * x; l = w * (.72, .95, 1.05, .95, .70)[i - 1] * (1.0 if (i + (x > 0)) % 2 else .85); q = Q[i]; c = mix(C(col), C(tip), np.array(T[i] * .8)); L.append(lock([q - D[i] * l * .25, q + s * l * .55 + D[i] * l * .30, q + s * l * .98 + D[i] * l * .80 - up * l * .10, q + s * l * .88 + D[i] * l * 1.15 - up * l * .45], [w * .22, w * .46, w * .34, w * .04], [w * .10, w * .13, w * .09, .002], up, c, tip, 4, sides=5))
    return fuse(L)
# ---------------------------------------------------------------- of the sea
def fish(L=.3, col=CORAL, belly=SUN, fin=TURQ, high=.36, stripes=None, fat=.17, a=None, n=9):
    """swims along -y, its back up"""
    T = np.linspace(0, 1, n); y = -L * .5 + T * L * .80; h = L * high * np.sin(np.pi * np.minimum(T * .94 + .05, 1)) ** .72 * (1 - .35 * T); w = L * fat * np.sin(np.pi * np.minimum(T * .95 + .05, 1)) ** .8 * (1 - .4 * T); R_ = [[(math.cos(b) * w[i], y[i], math.sin(b) * h[i] * .5) for b in np.arange(8) / 8 * TAU] for i in range(n)]; b = loft(np.array(R_), col, ((0, -L * .52, -L * .01), (0, L * .32, 0))); 
    if (b.normals() * (b.p - b.p.mean(0))).sum() < 0: b.f = b.f[:, ::-1]; b.n = None
    dye(b, belly, ss(-.02 * L, -.10 * L, b.p[:, 2])); stripes and dye(b, stripes, ss(.2, .5, np.sin(b.p[:, 1] / L * 22)) * ss(-.12 * L, .0, b.p[:, 2]))
    t = slab([(0, -.02 * L), (.24 * L, -.20 * L), (.17 * L, 0), (.24 * L, .20 * L), (0, .02 * L)], .016 * L, .004 * L, fin); d = slab([(-.18 * L, 0), (.20 * L, 0), (.16 * L, .10 * L), (-.02 * L, .16 * L)], .014 * L, .004 * L, fin); q = R(0, 0, 90); o = [b, at(t, (0, L * .28, 0), q), at(d, (0, -L * .02, h.max() * .42), q)]
    for x in (1, -1): e = ball((x * w[1] * .86, -L * .36, h[1] * .12), (.018 * L, .045 * L, .045 * L), 'white', 6, 4); k = ball((x * (w[1] * .86 + .012 * L), -L * .365, h[1] * .12), (.012 * L, .026 * L, .026 * L), '#1c1a44', 6, 4); pf = at(slab([(0, -.03 * L), (.15 * L, -.09 * L), (.13 * L, .03 * L), (0, .03 * L)], .010 * L, .003 * L, fin), (x * w[3] * .8, -L * .18, -h[3] * .12), R(0, 0, 90 - x * 32)); o += [e, k, pf]
    s = fuse(o); 
    if a is not None: s.a[:] = a
    return s
def scallop(r=.1, col=CORAL, rib=PEARL, n=13, deep=.32, sub=4):
    """a shell like a fan, its hinge at the nought, opening up +z, its back to -y"""
    A = np.radians(np.linspace(-68, 68, n)); P = []
    for t in np.linspace(.08, 1, sub + 1): P.append([(math.sin(a) * r * 1.9 * t * (1 + .05 * (i % 2)), -deep * r * math.sin(math.pi * min(1, t * .80 + .06)) * math.cos(a * .9) - (.035 * r if i % 2 else 0) * t, math.cos(a) * r * 1.9 * t * (1 + .04 * (i % 2))) for i, a in enumerate(A)])
    s = cloth(np.array(P), col, .010 * r / .1, rib); v = np.linalg.norm(s.p[:, [0, 2]], axis=1) / (1.9 * r); dye(s, rib, ss(.30, .10, v)); dye(s, rib, (np.abs(np.sin(v * 9)) > .93) * .5); e = [at(slab([(-.42 * r, -.05 * r), (.42 * r, -.05 * r), (.30 * r, .28 * r), (-.30 * r, .28 * r)], .09 * r, .02 * r, col), (0, -.05 * r, 0))]; return fuse([s] + e)
def conch(r=.08, h=.2, col=PEARL, tip=CORAL, turns=4.5, n=7):
    """a snail's tower, its tip up"""
    T = np.linspace(0, 1, int(turns * 9)); P = [(math.cos(t * turns * TAU) * r * (1 - t) ** 1.15 * .62, math.sin(t * turns * TAU) * r * (1 - t) ** 1.15 * .62, h * t) for t in T]; s = pipe(P, (r * .55 * (1 - T) ** 1.0 + .003), n, len(T) - 1, col); dye(s, tip, ss(.1, 1, s.p[:, 2] / h)); return s
def starfish(r=.08, col=CORAL, dot=PEARL, seed=0):
    g = rng(seed); L = [ball((0, 0, .02 * r), (.36 * r, .36 * r, .22 * r), col, 8, 5)]
    for i in range(5): a = i / 5 * TAU + g.uniform(-.1, .1); d = V(math.cos(a), math.sin(a), 0); e = V(-d[1], d[0], 0) * g.uniform(-.15, .15); L.append(lock([d * .1 * r, d * .55 * r + e * r * .5 + V(0, 0, .03 * r), d * r + e * r], [.30 * r, .21 * r, .04 * r], [.16 * r, .12 * r, .03 * r], (0, 0, 1), col, None, 3, sides=5)); L += [ball(d * q * r + V(0, 0, .13 * r * (1.2 - q)), .045 * r, dot, 4, 3) for q in (.3, .55)]
    return fuse(L)
def coral(h=.3, r=.03, seed=0, col=CORAL, tip='#ffd9b0', levels=3, spread=38, n=6, flat=.35, a=None):
    """a branch of coral standing on the nought, forking"""
    g = rng(seed); L = []
    def grow(p, d, l, r_, lv, k):
        m_ = p + unit(d + V(*g.uniform(-.2, .2, 3)) * [1, flat, .4]) * l * .5; e = m_ + unit(d + V(*g.uniform(-.25, .25, 3)) * [1, flat, .4]) * l * .5; s = pipe([p, m_, e], [r_, r_ * .85, r_ * .70], n if lv == levels else max(4, n - 1), 3, col, ends=(None, 'round')); t = ((s.p - p) @ d) / l; dye(s, tip, ss(.55, 1.1, t) * (1.0 if lv <= 1 else .12)); L.append(s)
        if lv > 1:
            for q in range(2 if g.uniform() < .62 or lv == levels else 3): b = (q - .5) * 2 * spread * g.uniform(.6, 1.25); ax = V(0, 1, 0); grow(lerp(m_, e, g.uniform(.5, 1)), unit(about(ax, b) @ d + V(0, g.uniform(-1, 1) * flat, .15)), l * g.uniform(.62, .84), r_ * .74, lv - 1, q)
    grow(V(0, 0, -.02), V(0, 0, 1), h * .44, r, levels, 0); s = fuse(L)
    if a is not None: s.a = np.minimum(s.a, 1 - (1 - a) * ss(.45 * h, h, s.p[:, 2]))
    return s
def barnacle(r=.05, col=PEARL, seed=0, n=7, deep='#3b4f78'):
    b = lambda a, h: .10 * np.cos(a * n) * (1 - h / r * .4); s = turn([(r, -.2 * r), (r * .92, .15 * r), (r * .62, .80 * r), (r * .46, .95 * r)], n * 2, col, (1, 1), b); c = ball((0, 0, .66 * r), (.40 * r, .40 * r, .18 * r), deep, 6, 3); dye(s, deep, ss(.3 * r, -.1 * r, s.p[:, 2]) * .35); return at(fuse([s, c]), (0, 0, 0), (0, 0, seed * 37))
def strewn(s, n, make, r=.05, where=None, seed=0, near=2.0, vary=.45, sink=.0):
    """make(i, k) grown on a skin at n places, along its normals, k 1 the common size"""
    g = rng(seed); s.normals(); w = np.ones(len(s.p)) if where is None else np.clip(where(s.p, s.n), 0, None); j = g.choice(len(s.p), min(n * 8, int((w > 0).sum())), False, w / w.sum()); keep = []
    for i in j:
        if all(np.linalg.norm(s.p[i] - s.p[q]) > r * near for q in keep): keep.append(i)
        if len(keep) >= n: break
    L, root = [], []
    for c, i in enumerate(keep): k = g.uniform(1 - vary, 1 + vary); o = at(make(c, k), s.p[i] - s.n[i] * r * sink, aim(s.n[i]) @ R(0, 0, g.uniform(0, 360)), k); L.append(o); root += [i] * len(o.p)
    o = fuse(L); o.root = np.array(root); return o
def claw(k=1.0, col=CORAL, light='#ffc79a', dark='#b8243c', teeth=PEARL, tris=520, seed=0):
    """a crab's claw along +x from a wrist at the nought, opening up and down; k 1: .62 m long. (hand, finger that moves, its hinge)"""
    f = Field(V(-.10, -.17, -.24), V(.72, .17, .30), .0125); f.ell((.03, 0, 0), (.095, .075, .080)); f.ell((.24, 0, .0), (.185, .098, .160), .05); f.ell((.14, 0, -.06), (.11, .085, .09), .05); f.chain([(.34, 0, -.075), (.47, 0, -.115), (.59, 0, -.070), (.655, 0, .010)], [.080, .064, .044, .012], .04); f.ell((.40, 0, .07), (.09, .055, .06), .02, cut=True); h = blob(f, tris, col)
    f = Field(V(.22, -.12, -.06), V(.76, .12, .36), .0115); f.chain([(.325, 0, .095), (.42, 0, .180), (.55, 0, .190), (.655, 0, .120), (.70, 0, .050)], [.062, .070, .058, .036, .010], .03); d = blob(f, int(tris * .55), col); o = []
    for s in (h, d): dye(s, dark, np.maximum(ss(.50, .66, s.p[:, 0]) * .9, 0)); dye(s, light, ss(.0, -.16, s.p[:, 2]) * .7 if s is h else ss(.14, .06, s.p[:, 2]) * .5); spots(s, light, 3, 16, .30, .06, .7)
    g = rng(seed); bumps = [horn([V(x, 0, z), V(x + .01, 0, z + dz)], r_, 5, teeth, 2) for x, z, dz, r_ in ((.44, -.055, .040, .018), (.50, -.062, .045, .020), (.565, -.045, .036, .015))]; bd = [horn([V(x, 0, z), V(x, 0, z - dz)], r_, 5, teeth, 2) for x, z, dz, r_ in ((.44, .125, .040, .018), (.51, .135, .045, .020), (.58, .125, .036, .015))]
    sp = [horn([V(x, y, z), V(x - .02, y * 1.25, z + dz)], .024, 5, light, 3) for x, y, z, dz in ((.12, .0, .135, .06), (.20, .03, .150, .06), (.18, .0, -.135, -.05), (.30, 0, -.140, -.045))]
    hd = fuse([h] + bumps + sp); dd = fuse([d] + bd); hinge = V(.33, 0, .07); return at(hd, (0, 0, 0), (0, 0, 0), k), at(dd, (0, 0, 0), (0, 0, 0), k), hinge * k
def parrot(k=1.0, body=CORAL, band=SUN, wing=TURQ, far=STORM, beak='#3c3550'):
    """standing on the nought, facing -y, .46 high at k 1: {bone: (skin, place it turns about)}; bones: pbird phead pbeak pwingL pwingR ptail"""
    f = Field(V(-.16, -.18, -.02), V(.16, .20, .36), .0095); f.ell((0, .0, .155), (.082, .088, .115)); f.ell((0, .035, .085), (.060, .070, .080), .04); f.ell((0, -.012, .235), (.060, .062, .060), .04); b = blob(f, 300, body); dye(b, band, ss(.06, .0, np.abs(b.p[:, 2] - .10 + b.p[:, 1] * .4)) * ss(.05, -.05, b.p[:, 1]))
    ft = [horn([V(x * .036, .0, .05), V(x * .040, -.030, .010), V(x * .040, -.070, -.012)], .017, 5, '#6a5a78', 3) for x in (1, -1)] + [horn([V(x * .036, .0, .05), V(x * .060, -.018, .010), V(x * .075, -.050, -.012)], .014, 4, '#6a5a78', 3) for x in (1, -1)]
    c = V(0, -.012, .262); f = Field(c + V(-.12, -.14, -.10), c + V(.12, .14, .16), .0085); f.ell(c + V(0, .004, .055), (.074, .080, .070)); f.ell(c + V(0, -.040, .038), (.046, .045, .044), .03); hd = blob(f, 240, body); q = hd.p - c; dye(hd, PEARL, ss(.034, .020, np.hypot(q[:, 1] + .034, q[:, 2] - .056)) * (np.abs(q[:, 0]) > .025)); up_ = horn([c + V(0, -.055, .058), c + V(0, -.105, .064), c + V(0, -.135, .030), c + V(0, -.122, -.012)], .037, 8, beak, 6); L = [hd, up_]
    for x in (1, -1): L.append(eye(c + V(x * .058, -.030, .062), .024, (x * .9, -.5, .05), 'amber', '#fffbe8', .42, 1, .7, None, 0, True, .80))
    L += [lock([c + V(x, .010 + j * .012, .115), c + V(x * 1.5, .035 + j * .02, .165 + l * .4), c + V(x * 2, .085 + j * .03, .165 + l)], [.016, .024, .005], [.008, .008, .002], (0, -1, .4), cc, None, 4, sides=4) for j, (x, l, cc) in enumerate(((0, .07, band), (.018, .045, body), (-.018, .05, band), (.0, .02, wing)))]
    lo = horn([c + V(0, -.050, .022), c + V(0, -.088, .012), c + V(0, -.106, .004)], .024, 7, '#57496e', 4); tg = lock([c + V(0, -.05, .034), c + V(0, -.085, .030), c + V(0, -.105, .034)], [.014, .016, .008], [.006, .006, .004], (0, 0, 1), '#ff9aa8', None, 3, sides=4)
    o = {'pbird': (fuse([b] + ft), V(0, 0, 0)), 'phead': (fuse(L), c), 'pbeak': (fuse([lo, tg]), c + V(0, -.045, .028))}
    for x, n in ((1, 'pwingL'), (-1, 'pwingR')):
        s0 = V(.070 * x, .0, .205); F = [lock([s0 + V(0, .0, .015 - .012 * i), s0 + V(x * (.016 + .004 * i), .055, -.05 - .012 * i), s0 + V(x * .010, .105 + .012 * i, -.125 - .028 * i), s0 + V(0, .135 + .02 * i, -.170 - .045 * i)], [.030, .046, .038, .006], [.012, .012, .009, .003], (x, 0, .1), (body, band, wing, far, far)[i], None, 4, sides=5) for i in range(5)]; o[n] = (fuse(F), s0)
    o['ptail'] = (fuse([lock([V(x * .5, .085, .06), V(x, .150, -.04), V(x * 1.4, .195 + .01 * i, -.17 - .05 * (2 - abs(i - 2)))], [.022, .028, .006], [.008, .008, .003], (0, 1, .4), (far, wing, body, wing, far)[i], None, 4, sides=4) for i, x in enumerate((-.034, -.017, 0, .017, .034))]), V(0, .08, .07)); o['beak'] = c + V(0, -.12, .02)
    return {n: (at(s[0], (0, 0, 0), (0, 0, 0), k), s[1] * k) if isinstance(s, tuple) else s * k for n, s in o.items()}
def perch(m, on, place, turn_, k=1.0, **kw):
    """gives the bird its bones on the bone `on` at a place; parts [(skin, bone)]"""
    B = parrot(k, **kw); M = R(0, 0, turn_); P = np.asarray(place, float); L = []; m.pturn = M
    for n, par in (('pbird', on), ('phead', 'pbird'), ('pbeak', 'phead'), ('pwingL', 'pbird'), ('pwingR', 'pbird'), ('ptail', 'pbird')): s, c = B[n]; m.bone(n, par, P + M @ c, None); L.append((at(s, P, M), n))
    m.marks['beak'] = ('phead', tuple(P + M @ B['beak'])); return L
def squawk(m, p, u, s, call=0.0, look=0.0, flap=0.0, bob=1.0, n=None):
    """the bird: call 0..1 how wide it screams; flap 0..1 wings thrown up; look: degrees; n: goes round n times (else by seconds)"""
    M = m.pturn; w = (lambda k, a=0: S(u * n * k, a)) if n else (lambda k, a=0: S(s * .6 * k, a)); t = lambda b, ax, d: p.turn(b, M @ np.asarray(ax, float), d); t('pbird', (1, 0, 0), 3 * bob * w(1) - 14 * call); t('phead', (0, 0, 1), look + 0 * bob); t('phead', (1, 0, 0), -22 * call + 5 * bob * w(2, .2)); t('phead', (0, 1, 0), 10 * bob * w(1, .4)); t('pbeak', (1, 0, 0), 38 * call + 3 + 3 * bob * max(0, w(3)))
    for x, b in ((1, 'pwingL'), (-1, 'pwingR')): t(b, (0, 1, 0), -x * (88 * flap + 3 * bob * max(0, w(2, .1)))); t(b, (0, 0, 1), -x * 30 * flap)
    t('ptail', (1, 0, 0), -26 * call - 5 * bob * w(1, .3))
def hold_at(m, p, b, at_, way, top=(0, 0, 1), space='Spine2', hands=((-1, 0.0), (1, .34)), poles={}, tilt=0.0):
    """the thing on bone b (made with its grip at the bone's place, its length +z, its top +x): grip and way in metres of a man of 1.8 from between the shoulders, turned with `space`; hands: (side, how far along it)"""
    G, P = fk(p); M = G[space] if space else np.eye(3); o = (P['LeftArm'] + P['RightArm']) / 2; g = o + M @ (np.asarray(at_, float) * m.S); w = unit(M @ np.asarray(way, float)); t = M @ np.asarray(top, float); t = unit(t - w * (t @ w)); F = np.stack([t, np.cross(w, t), w], 1); a = m.bones[b][0]; p.R[b] = G[a].T @ F; p.t[b] = G[a].T @ (g - P[a]) - (m.head[b] - m.head[a])
    for x, l in hands: _arm_(m, p, x, g + w * l * m.S, unit(w + t * tilt), M @ np.asarray(poles.get(x, (.75 * x, .35, -.75)), float), G, P)
    return g, w
from night import _arm as _arm_
# ---------------------------------------------------------------- those who are no men: whole poses as lists of numbers
def acting(m, poise, G0):
    """gives do(name, secs, keys, loop=False): poses [(u, {what changes})] glided through; poise(p, d, u, s, n) sets one (n rounds in the clip if it goes round, else None and s the seconds)"""
    def do(name, secs, K, loop=False, also=None):
        last, KK = {}, []
        for u, d in K: last = {**last, **d}; KK.append((u, last))
        def f(u, p):
            d = {n: glide(u, *[(a, np.asarray(q.get(n, G0[n]), float)) for a, q in KK]) for n in G0}; poise(p, d, u, u * secs, 1 if loop else None); also and also(u, p, d)
        m.clip(name, secs, f, loop)
    return do
