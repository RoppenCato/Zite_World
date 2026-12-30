"""Hair and beards, in light cream (the game multiplies the colour on). Every hair fits every face: they share one skull.
    s, W = hair(m, 1)        six for each sex: Skin and weights;   beard(m, 1)   four
The way of it: a close cap on the scalp, and over it large locks that flow: lay(p0, D, L, out ..) goes from p0 along the way D(p, t), held `out` metres off head and body."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from heads import *
CE = V(0, .012, 1.715); DARK, MID, LIGHT = '#887c8a', '#d6ccbf', '#fffaf0'
def d_skull(p): X, Y, Z = np.asarray(p, float).T; return smin(d_ell(X, Y, Z, (0, .022, 1.722), (.0885, .1060, .1050)), d_ell(X, Y, Z, (0, -.010, 1.722), (.080, .092, .084)), .03)
_B = {}
def d_all(p, sex='m'):
    """how far outside head and body"""
    if sex not in _B: _B[sex] = field(sex, False)
    p = np.atleast_2d(np.asarray(p, float)); f = _B[sex]; X, Y, Z = p.T; d = np.minimum(d_skull(p), f.at(p) + np.maximum(0, Z - 1.60) * 4); jaw = d_ell(X, Y, Z, (0, -.018, 1.640), (.076, .080, .092)); return np.minimum(d, jaw)
_E6 = np.concatenate([np.eye(3), -np.eye(3)]) * .003
def nrm(p, sex='m'): p = np.atleast_2d(p); q = d_all((p[:, None] + _E6).reshape(-1, 3), sex).reshape(-1, 6); return unit(q[:, :3] - q[:, 3:])
def on(az, el, out=0.0):
    """a place on the scalp: az 0 the brow, 90 his left, 180 the back; el 90 the crown"""
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)); r = np.linspace(.05, .16, 111); q = d_skull(CE + d * r[:, None]); i = max(1, int((q > 0).argmax())); t = q[i - 1] / (q[i - 1] - q[i] + 1e-12); return CE + d * (lerp(r[i - 1], r[i], t) + out)
def lay(p0, D, L, out=.012, n=6, stick=1.0, sex='m', free=.012):
    """a way for a lock: n steps of L metres in all along D(p, t); `out` a number, a list along it or f(t); stick 1 pressed to that height, 0 only kept from going in (or a f(t))"""
    o = out if callable(out) else (lambda t: float(np.interp(t, np.linspace(0, 1, len(out)), out))) if isinstance(out, (list, tuple)) else (lambda t: out); st = stick if callable(stick) else lambda t: stick; p = np.asarray(p0, float); N = nrm(p, sex)[0]; p = p + N * (o(0) - d_all(p, sex)[0]); P = [p]; h = L / n
    for i in range(n):
        t = (i + 1) / n; d = np.asarray(D(p, t), float); N = nrm(p, sex)[0]; k = st(t); d = d - N * (d @ N) * (k if d @ N > 0 else 1.0 if k > .5 else .9 if d_all(p, sex)[0] < .02 else 0); p = p + unit(d) * h
        for _ in range(2): g = d_all(p, sex)[0]; N = nrm(p, sex)[0]; p = p + N * ((o(t) - g) * (1 if g < o(t) else k))
        P.append(p)
    return np.array(P)
_rs = np.random.RandomState(5)
def strand(P, w, th=.012, tone=0.0, sex='m', seg=7, sides=7, wp=(.50, .92, 1, .86, .52, .03), tp=(.30, .85, 1, .80, .45, .04), up=None, tip=0.0, stripes=.85):
    """one lock along P: w half its breadth, th half its thickness; tone -1 dark .. 1 light"""
    U = up if up is not None else (lambda q: nrm(q, sex)[0]); s = lock(P, [w * x for x in wp], [th * x for x in tp], U, MID, None, seg, .40, sides); i = np.arange(len(s.p)); t = np.minimum(i // sides, seg) / seg; k = i % sides; a = k / sides * TAU; top = np.sin(a); s.paint(C(MID))
    if tone: dye(s, LIGHT if tone > 0 else DARK, abs(tone) * .55)
    st = _rs.rand(sides)[k]; dye(s, DARK, ss(.62, .80, st) * stripes * ss(-.2, .3, top)); dye(s, LIGHT, ss(.42, .22, st) * stripes * ss(-.2, .3, top) * ss(.05, .3, t) * ss(1.0, .6, t))
    dye(s, DARK, ss(.32, .0, t) * .60 + ss(.1, -.5, top) * .75); dye(s, LIGHT, np.exp(-((t - .42) / .16) ** 2) * ss(.2, .9, top) * .65)
    if tip: dye(s, LIGHT, ss(.5, 1, t) * tip)
    return s
def edge(az, up=0.0):
    """the place on the hairline in that direction"""
    e = np.linspace(-45, 88, 134); q = np.array([on(az, x) for x in e]); d = q[:, 2] - line(q[:, 1]) - up; i = int(np.nonzero(d > 0)[0][0]); return q[max(0, i)]
LINE = ([-.115, -.092, -.066, -.040, -.018, .004, .018, .040, .052, .064, .13], [1.777, 1.772, 1.757, 1.730, 1.676, 1.672, 1.704, 1.704, 1.660, 1.605, 1.592])
def line(Y, up=0.0): return np.interp(Y, *LINE) + up
def cap(tris=520, top=.012, side=.006, up=0.0, more=None, cut=None, tex=1.0, vox=.0036):
    f = Field((-.125, -.14, 1.56), (.125, .165, 1.88), vox); X, Y, Z = np.meshgrid(*f.ax, indexing='ij'); q = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); L = line(Y, up); o = lerp(side, top, ss(1.70, 1.80, Z)) * ss(-.002, .016, Z - L) + .0012; f.d = np.maximum(d_skull(q).reshape(X.shape) - o, (L - Z) * .8).astype(np.float32); f.d = np.maximum(f.d, -(d_skull(q).reshape(X.shape) + .012)).astype(np.float32)
    if more: more(f)
    s = f.mesh(tris); s.relax(1, .3); s.paint(C(DARK)); dye(s, MID, .35); streaks(s, LIGHT, 2, 1, 90, .35, .1, .35 * tex); return s
def spread(n, seed, keep=lambda p: True, el=(0, 90)):
    """n places over the scalp, even but not in rows"""
    r = rng(seed); O = []; k = 0
    while len(O) < n and k < 4000:
        k += 1; az, e = r.uniform(-180, 180), math.degrees(math.asin(r.uniform(math.sin(math.radians(el[0])), math.sin(math.radians(el[1]))))); p = on(az, e)
        if p[2] > line(p[1]) + .004 and keep(p) and all(np.linalg.norm(p - q) > .85 * math.sqrt(.06 / n) for q in O): O.append(p)
    return O
def braid(P, r, turns, seg=None, sex='m', tone=0.0, up=None, n=3, taper=.55, sides=5):
    """three locks plaited along P"""
    P = np.asarray(P, float); seg = seg or turns * 6; T = np.linspace(0, 1, seg + 1); Q = np.array([spline(P, t) for t in T]); D = unit(np.gradient(Q, axis=0)); U0 = np.array([(up(q) if callable(up) else up) if up is not None else nrm(q, sex)[0] for q in Q]); U_ = unit(U0 - D * (U0 * D).sum(1)[:, None]); S_ = np.cross(D, U_); o = []
    for k in range(3):
        a = TAU * (T * turns + k / 3); z = r * np.interp(T, [0, .12, 1], [.75, 1, taper]); X = Q + S_ * (np.sin(a) * z * .82)[:, None] + U_ * (np.sin(2 * a) * z * .42)[:, None]; s = pipe(X, z * .60, sides, seg, MID, ends=('round', 'round')) if sides != 5 else pipe(X, z * .60, 5, seg, MID); y = np.sin(a); s.paint(C(MID)); dye(s, LIGHT if k == 1 else DARK, .22 + .1 * k); o.append(s)
    s = fuse(o); i = ((s.p[:, None] - Q[None]) ** 2).sum(2).argmin(1); h = ((s.p - Q[i]) * U_[i]).sum(1) / r; dye(s, DARK, ss(.35, -.35, h) * .75); dye(s, LIGHT, ss(.45, .95, h) * .55); return s
def tie(c, d, r, col='#7c5a74', h=.012): return paint_(at(turn([(r * .9, -h), (r * 1.12, -h * .5), (r * 1.12, h * .5), (r * .9, h)], 9), c, aim(d)), col)
def done(m, parts, hang_=None, soft_=.05):
    """the parts made one, painted, and weighed: hang_ ('braid' or 'hair'): what lies behind and below swings"""
    s = fuse(parts); finish(s, ao=.75, reach=.030, edge=.30, sun=.30, low=.35, brush=.35, ground=None); p = s.p
    if not hang_: return s, m.solid(s, 'Head')
    W = hang(m, p, [hang_ + 'A', hang_ + 'B'], soft=soft_); t = ss(.030, .075, p[:, 1]) * ss(1.70, 1.64, p[:, 2]) if hang_ == 'hair' else ss(.095, .125, p[:, 1]); H = m.solid(s, 'Head'); return s, W * t + H * (1 - t)
def jit(r, k): return r.uniform(-k, k)
# ================================================================ his
def m1(m):
    """short at the sides, parted on his left and swept over and back from the brow"""
    r = rng(4); L = [cap(460, .014, .006)]
    for i, (az, l, k) in enumerate(((36, .150, .75), (22, .175, 1.0), (7, .180, 1.08), (-9, .170, .95), (-25, .155, .80), (-42, .135, .60), (-57, .115, .42))):      # the crest: from the parting over to his right and back
        L.append(strand(lay(edge(az, .001), lambda p, t: V(-.62 + .35 * t - .3 * (az < -30), .55 + .7 * t, .75 * (1 - 2.2 * t) * k), l, [.000, .022 * k, .038 * k, .036 * k, .024 * k, .010], 8), .0235, .0145, (-.4, .5, -.1, .7, -.5, .4, -.2)[i], seg=8, wp=(.62, 1, 1.05, .9, .55, .03)))
    for i, (az, l) in enumerate(((44, .150), (56, .130), (66, .110))): L.append(strand(lay(edge(az, .001), lambda p, t: V(.55 - .9 * t, 1, .25 - .9 * t), l, [.000, .012, .016, .014, .008, .004], 6), .0195, .0095, (.5, -.4, .3)[i], seg=6))
    for i in range(6): x = ((i + .5) / 6 * 2 - 1) * .074; L.append(strand(lay(V(x, -.012 + r.uniform(-.01, .01), 1.83 - abs(x) * .55), lambda p, t: V(-.28 + p[0] * .6, 1.0, -.1 - t), .150 * r.uniform(.9, 1.1), [.012, .026, .028, .023, .018, .015], 6), .0265, .0125, jit(r, .9)))
    for i in range(7): x = ((i + .5) / 7 * 2 - 1) * .080; L.append(strand(lay(V(x, .062, 1.775 - abs(x) * .5), lambda p, t: V(p[0] * 1.2 - .12, .55, -.8 - t), .125 * r.uniform(.9, 1.1), [.010, .019, .020, .016, .010], 6), .0250, .0110, jit(r, .9)))
    for x in (1, -1):
        for y, z, l, w in ((-.050, 1.744, .090, .0150), (-.028, 1.715, .070, .0135), (-.026, 1.762, .105, .0160), (.030, 1.735, .085, .0155), (.046, 1.700, .070, .0145)): L.append(strand(lay(V(x * .09, y, z), lambda p, t: V(-x * .1, 1, -.40 - .5 * t), l, [.001, .006, .008, .006, .001], 5), w, .0062, jit(r, .8), seg=5))
        L.append(strand(lay(V(x * .085, -.010, 1.702), lambda p, t: V(0, .15, -1), .048, [.003, .005, .001], 3), .0110, .0042, -.2, seg=3))
    for a in (-58, -35, -12, 12, 35, 58): L.append(strand(lay(on(180 + a, 6), lambda p, t: V(p[0] * -2, .1, -1), .092, [.004, .012, .012, .006], 4), .0200, .0085, jit(r, .8), seg=5))
    return done(m, L)
def away(c, down=.6):
    """the way out from a whorl at c, and down"""
    def D(p, t): d = p - c; return unit(d) + V(0, 0, -down * (.3 + t))
    return D
def heart(P, r, flat=.6, tris=160, sex='m', back=(0, 1, 0)):
    """the dark mass within hair that hangs"""
    P = np.asarray(P, float); f = Field(P.min(0) - max(r) - .02, P.max(0) + max(r) + .02, .007); f.chain(P, r, .02, flat, back); return paint_(f.mesh(tris), DARK)
def coil(P, R_, r_, turns, sides=5, seg=None, tone=0.0, a0=0.0):
    """a corkscrew curl along P"""
    P = np.asarray(P, float); seg = seg or int(turns * 7); T = np.linspace(0, 1, seg + 1); Q = np.array([spline(P, t) for t in T]); D = unit(np.gradient(Q, axis=0)); u = unit(np.cross(D, (.3, .9, .2))); v = np.cross(D, u); a = a0 + TAU * turns * T; k = R_ * np.interp(T, [0, .15, .8, 1], [.5, 1, .9, .5]); X = Q + u * (np.cos(a) * k)[:, None] + v * (np.sin(a) * k)[:, None]; s = pipe(X, r_ * np.interp(T, [0, .2, .8, 1], [.8, 1, .9, .5]), sides, seg, MID); i = ((s.p[:, None] - Q[None]) ** 2).sum(2).argmin(1); h = np.linalg.norm(s.p - Q[i], axis=1) / (R_ + r_); dye(s, DARK, ss(.75, .35, h) * .8); dye(s, LIGHT, ss(.75, 1.0, h) * .5)
    if tone: dye(s, LIGHT if tone > 0 else DARK, abs(tone) * .45)
    return s
def m2(m):
    """tousled: from a whorl out to all sides, ends that lift, choppy over the brow"""
    r = rng(11); c = on(168, 66); L = [cap(420, .018, .012)]
    for i in range(11): az = i / 11 * 360 + jit(r, 8); p = on(168, 66) + unit(V(math.sin(math.radians(az)), -math.cos(math.radians(az)), 0)) * .035; L.append(strand(lay(p, away(c, .7), .150 * r.uniform(.85, 1.15), [.014, .030, .032, .028, .022, .024], 6), .0250, .0130, jit(r, .9)))
    for i in range(13):
        az = 62 + i / 12 * 236 + jit(r, 6); q = edge(az, .085 * (1 if 100 < az < 260 else .7) + r.uniform(-.01, .012)); g = V(jit(r, .25), jit(r, .25), 0); L.append(strand(lay(q, lambda p, t: V(p[0] * 3, (p[1] - .01) * 3, -.9) + g, (.115 if 100 < az < 260 else .082) * r.uniform(.9, 1.15), [.012, .023, .022, .017, .022], 6), .0225, .0105, jit(r, .9), seg=6))
    for i in range(8): az = 106 + i / 7 * 148 + jit(r, 6); q = edge(az, .036); g = jit(r, .35); L.append(strand(lay(q, lambda p, t: V(g, .1 + .5 * t, -1), .080 * r.uniform(.85, 1.2), [.006, .013, .013, .012, .022], 5), .0175, .0080, jit(r, .9), seg=5))
    for i, (x, l, s) in enumerate(((-.062, .105, -.2), (-.042, .125, .1), (-.018, .135, -.15), (.006, .125, .12), (.030, .140, -.1), (.052, .110, .3))): L.append(strand(lay(V(x * .72, -.055, 1.825 - abs(x) * .4), lambda p, t: V(s + p[0] * 3, -1, .35 - 1.6 * t), l, [.012, .030, .032, .024, .014, .013], 7), .0190, .0110, (.6, -.4, .8, -.2, .5, -.5)[i], seg=7))
    for i in range(4): a = i * 1.7; q = c + V(math.cos(a), math.sin(a), 0) * .012 + V(0, -.02, .004); L.append(strand(lay(q, lambda p, t: V(math.cos(a + 1.2 * t), math.sin(a + 1.2 * t), -.2), .075, [.022, .038, .040, .036], 5), .0190, .0110, jit(r, .9), seg=5))
    for x in (1, -1): L.append(strand(lay(V(x * .082, -.030, 1.738), lambda p, t: V(0, .05, -1), .078, [.006, .012, .010, .010], 4), .0135, .0070, .3 * x, seg=4))
    return done(m, L)
def rim(L, r, sex, azs, D, l, out=(.001, .013, .017, .013, .006), w=.0180, th=.0085):
    """locks that begin at the hairline itself, so that no bare cap is seen over the brow"""
    for i, az in enumerate(azs): L.append(strand(lay(edge(az, .001), D, l * r.uniform(.92, 1.08), list(out), 6, 1.0, sex), w, th, (.6, -.4, .3, -.6, .5, -.2)[i % 6], sex, seg=6, wp=(.18, .72, 1, .95, .75, .45)))
def fall(L, r, xs, y0, z0, end, sex, w=.030, th=.013, tone=.9, wave=0.0, out=.016, lift=.0):
    """locks from the crown back and down behind the shoulders"""
    for i, x in enumerate(xs):
        e = end(x); p = V(x * .55, y0, z0 - abs(x) * .4); g = r.uniform(0, 6)
        P = lay(p, lambda p, t: V((x - p[0]) * 5 * ss(0, .4, t) + wave * math.sin(t * 9 + g), 1.0 * ss(.40, .22, t) + .08, .15 - 2.4 * ss(.0, .35, t)), (1.88 - e) * 1.05, [.012, .026, .030, .026, .022, out, out, out + lift], 11, lambda t: 1.0 - ss(.35, .55, t), sex); L.append(strand(P, w * r.uniform(.9, 1.1), th, jit(r, tone), sex, seg=10, wp=(.5, .95, 1, 1.05, 1.05, .95, .7, .10), tp=(.4, .9, 1, 1, 1, .9, .7, .15)))
def frame(L, r, sex, side, x0, end, tone=.4, w=.018, o=.012, y=-.048, z=1.80, fwd=-.02):
    """one that frames the face, from the parting down before the ear"""
    P = lay(V(x0, y, z), lambda p, t: V(side * 1.0 * ss(.55, .1, t) + side * .05, -.35 * ss(.4, 0, t) + (fwd - p[1] - .030) * 6 * ss(.2, .5, t), .30 - 2.0 * ss(.05, .45, t)), (1.86 - end) * 1.12, [.004, .018, .022, .020, .016, o, o + .004], 9, lambda t: 1.0 - ss(.45, .7, t), sex); L.append(strand(P, w, .0100, tone, sex, seg=9, wp=(.6, 1, 1.05, 1.05, 1, .75, .06), tp=(.3, .9, 1, 1, .9, .7, .1)))
def m3(m):
    """long: parted near the middle, behind the ears, down on his shoulders"""
    r = rng(21); L = [cap(460, .016, .010)]; e = lambda x: 1.435 + abs(x) * .35
    L.append(heart([(0, .080, 1.70), (0, .062, 1.60), (0, .060, 1.54)], [.070, .052, .030], .45))
    for x, l, w, tn, s, o in ((-.080, .420, .0390, -.5, -.35, .015), (-.030, .520, .0430, .4, .30, .023), (.028, .455, .0410, -.3, -.30, .019), (.080, .385, .0390, .6, .35, .014), (-.056, .345, .0310, .7, .45, .030), (.002, .385, .0320, -.6, -.4, .034), (.056, .310, .0300, .3, -.45, .030)):      # they follow the neck, no two of one length
        L.append(strand(lay(V(x * .5, .030, 1.835 - abs(x) * .3), lambda p, t: V((x * (1.0 + .30 * ss(.45, .8, t)) - p[0]) * 11 + s * math.sin(t * 5.5), .9 * ss(.30, .10, t) + .10, .15 - 2.2 * ss(.0, .30, t)), l, [.010, o * .9, o, o, o * .9, o * .8, o * .7 + .004, o * .6 + .008], 11, lambda t: 1 - .72 * ss(.32, .44, t) + .55 * ss(.62, .80, t), 'm'), w, .0145, tn, 'm', seg=10, wp=(.5, .9, 1, 1.05, 1.05, .98, .78, .18), tp=(.4, .9, 1, 1, 1, .9, .7, .15)))
    for s in (1, -1):
        for i, (x0, y, l) in enumerate(((.012, -.070, .235), (.012, -.035, .260), (.014, .002, .275))): L.append(strand(lay(V(x0 * s + .006, y, 1.83), lambda p, t: V(s * 1.0 * ss(.7, .1, t) - s * .15 * ss(.6, 1, t), -.10 + 1.25 * ss(.15, .6, t), .25 - 1.6 * t), l, [.002, .022, .026, .022, .017, .016, .012], 9, lambda t: 1 - ss(.75, .95, t)), .0245, .0120, (.6, -.4, .3)[i] * s, seg=9))
        rim(L, r, 'm', [s * a + 5 for a in (5, 20, 36, 52)], lambda p, t: V(s * (1.0 - .6 * t), .05 + 1.2 * t, .35 - 1.2 * t), .120, (.001, .013, .018, .016, .012), .0190)
        frame(L, r, 'm', s, .020 * s, 1.600 + .015 * (s > 0), -.3 * s, .0195, .014)
        for y, l in ((.030, .20), (.055, .22)): L.append(strand(lay(V(s * .088, y, 1.72), lambda p, t: V(-s * .1, .35, -1), l, [.010, .018, .016, .015, .014], 7, lambda t: 1 - ss(.3, .6, t)), .0225, .0110, jit(r, .7), seg=8))
    return done(m, L, 'hair')
def m4(m):
    """combed back in broad bands, a thin plait at each temple, one thick braid down his back"""
    r = rng(8); L = [cap(520, .012, .007)]; K = V(0, .118, 1.690)
    for i, az in enumerate((-66, -48, -32, -16, 0, 16, 32, 48, 66)): q = edge(az, .001); L.append(strand(lay(q, lambda p, t: (K - p) * [1.0 if t > .35 else -.1, 1, 1] + V(0, .06, .10 * (1 - t)), np.linalg.norm(K - q) * (1.32 - abs(az) * .0028), [.001, .012, .017, .018, .017, .012, .006], 8), .0245, .0098, (-.6, .4, -.3, .6, -.1, .5, -.5, .3, -.4)[i], seg=8, wp=(.6, .95, 1, .95, .8, .55))) 
    for x in (1, -1):
        L.append(braid(lay(V(x * .083, -.030, 1.735), lambda p, t: V(-x * .15, 1, -.12 - .3 * t) if t < .75 else K - p, .185, .012, 9), .0125, 3.2, 20, up=None, tone=0, sides=4))
        for y, z, l in ((.000, 1.710, .115), (.046, 1.672, .070)): L.append(strand(lay(V(x * .09, y, z), lambda p, t: unit(K - p), l, [.003, .009, .010, .006], 5), .0160, .0070, jit(r, .8), seg=5))
    L += [paint_(ball(K + V(0, .004, -.012), (.030, .024, .026), n=9, m=6), DARK), tie(K + V(0, .016, -.030), V(0, .25, -1), .0265)]
    P = [K + V(0, .010, -.012), K + V(0, .034, -.060), V(0, .148, 1.55), V(0, .162, 1.44), V(0, .168, 1.34)]; L.append(braid(P, .031, 3.0, 24, up=lambda q: V(0, 1, .1), taper=.62)); L.append(tie(P[-1] + V(0, .000, -.004), V(0, .1, -1), .0175)); L.append(strand([P[-1], P[-1] + V(.002, .004, -.035), P[-1] + V(-.004, .000, -.075)], .016, .013, .5, up=V(0, 1, 0), wp=(.7, 1.1, .1), tp=(.7, 1, .1), seg=4)); return done(m, L, 'braid')
def m5(m):
    """thick twisted locks, tied behind: a sheaf of them on his shoulders"""
    r = rng(31); L = [cap(460, .012, .010)]; K = V(0, .118, 1.735)
    def rope_(P, w, tone): s = pipe(P, [w * .8, w, w * .95, w * .9], 6 if w > .0125 else 5, len(P) + 2, MID, twist=3.0, bump=lambda t, a: .12 * np.sin(a * 2 + t * 40)); q = np.arange(len(s.p)); dye(s, DARK, ss(.45, .6, noise(s.p[:, 0] * 90, s.p[:, 1] * 90, s.p[:, 2] * 90)) * .55); dye(s, LIGHT if tone > 0 else DARK, abs(tone) * .5); return s
    for i, az in enumerate((-70, -52, -36, -21, -7, 7, 21, 36, 52, 70)): q = edge(az, .001); L.append(rope_(lay(q, lambda p, t: (K - p) * [1.0 if t > .3 else -.3, 1, 1] + V(0, .06, .11 * (1 - t)), np.linalg.norm(K - q) * (1.30 - abs(az) * .0022), [.004, .016, .022, .022, .018, .012], 8), .0132, jit(r, .9)))
    for x in (1, -1):
        for y, z in ((-.010, 1.712), (.040, 1.690), (.062, 1.650)): q = V(x * .09, y, z); L.append(rope_(lay(q, lambda p, t: K - p, np.linalg.norm(K - q) * 1.12, [.005, .012, .014, .012], 5), .0115, jit(r, .9)))
    L.append(tie(K + V(0, .014, .002), V(0, 1, .05), .0330, '#4f8f94', .015))
    for i in range(12): a = i / 12 * TAU; u = V(math.cos(a), 0, math.sin(a)); o = K + V(0, .020, 0) + u * .020 * [1, 0, 1]; x = u[0] * (.085 + .02 * (i % 3)); e = V(x * 1.15, .155 + .020 * u[2] + jit(r, .008), 1.47 + jit(r, .035) + .05 * (u[2] < 0)); L.append(rope_(np.array([o, o + V(u[0] * .02, .040, .012 + u[2] * .016), lerp(o, e, .45) + V(x * .35, .030 + .012 * u[2], .012), lerp(o, e, .75) + V(x * .15, .012, 0), e]), .0140, jit(r, .9)))
    q = edge(-20, .004); L.append(rope_(lay(q, lambda p, t: V(-.6 + .5 * t, -.4 + .3 * t, .8 - 3.0 * t), .125, [.004, .020, .024, .018, .014], 6, .6), .0098, .7)); return done(m, L, 'hair')
def m6(m):
    """wild: a mane that stands up and back like fire"""
    r = rng(17); L = [cap(380, .014, .010)]
    for i, (az, l, k) in enumerate(((-64, .120, .55), (-49, .150, .75), (-34, .175, .95), (-19, .190, 1.1), (-4, .200, 1.2), (11, .190, 1.05), (26, .175, .95), (41, .150, .75), (57, .120, .55))): L.append(strand(lay(edge(az, .001), lambda p, t: V(p[0] * 4 + .15 * math.sin(i * 2), .75 + .5 * t, .9 - 1.0 * t), l, [.001, .015 * k + .004, .026 * k + .004, .036 * k + .004, .046 * k, .062 * k], 7, lambda t: 1 - .4 * t), .0265, .0140, jit(r, .9), seg=8, wp=(.75, 1, 1, .95, .8, .5), tip=.25))
    for row, (el, n, l, o) in enumerate(((66, 7, .150, .075), (40, 9, .150, .062), (14, 9, .135, .046), (-8, 7, .110, .030))):
        for i in range(n):
            az = 78 + (i + .5 * (row % 2)) / (n - .5) * 204 + jit(r, 6); p = on(az, el + jit(r, 4))
            if p[2] < line(p[1]) + .004: p = edge(az, .006)
            L.append(strand(lay(p, lambda p, t: V(p[0] * 5, .75, .35 - .28 * row - .5 * t), l * r.uniform(.88, 1.15), [.008, .024, o * .7, o * .9, o * 1.15], 6, lambda t: 1 - .5 * t), .0250, .0140, jit(r, .9), seg=7, tip=.25))
    for x in (1, -1): L.append(strand(lay(V(x * .084, -.020, 1.72), lambda p, t: V(x * .1, .15, -1), .085, [.005, .012, .012, .016], 4), .0150, .0075, .2, seg=5))
    return done(m, L)
def f1(m):
    """short to the chin, round, a full fringe"""
    r = rng(3); L = [cap(420, .020, .016)]; c = on(180, 74); L.append(heart([(0, .070, 1.71), (0, .078, 1.625)], [.074, .070], .5, 120, 'f'))
    for i in range(19):
        az = 47 + i / 18 * 266; a = math.radians(az); u = V(math.sin(a), -math.cos(a), 0); p = on(180, 74) + u * .030; e = 1.572 + .020 * abs(math.cos(a)) + r.uniform(-.006, .008); L.append(strand(lay(p, lambda p, t: u * (1.2 - 2.0 * ss(.55, 1, t)) + V(0, 0, -.1 - 3 * ss(.05, .45, t)), 1.86 - e + .045, [.012, .026, .031, .031, .030, .028, .018], 10, lambda t: 1 - ss(.55, .8, t), 'f'), .0255, .0125, jit(r, .9), 'f', seg=9, wp=(.35, .8, 1, 1.1, 1.1, 1, .30), tp=(.4, .9, 1, 1, 1, .8, .25)))
    for i, x in enumerate((-.080, -.059, -.037, -.014, .010, .033, .055, .077)): L.append(strand(lay(V(x * .55, -.026, 1.838 - abs(x) * .2), lambda p, t: V((x - p[0]) * 9, -1.2 + .9 * t, .45 - 2.3 * t), .152 - abs(x) * .12, [.010, .026, .030, .024, .017, .013], 7, 1.0, 'f'), .0180, .0095, (.5, -.4, .7, -.3, .6, -.5, .4, -.2)[i], 'f', seg=7, wp=(.5, .9, 1, 1, .9, .40), tp=(.4, .9, 1, .9, .7, .3)))
    return done(m, L)
def f2(m):
    """long and flowing in waves, parted on her left"""
    r = rng(5); L = [cap(420, .018, .012)]; e = lambda x: 1.300 + abs(x) * .5; L.append(heart([(0, .080, 1.70), (0, .095, 1.58), (0, .110, 1.45), (0, .125, 1.36)], [.072, .080, .075, .045], .40, 200, 'f'))
    fall(L, r, (-.100, -.074, -.048, -.022, .004, .030, .056, .082, .102), .025, 1.838, e, 'f', .032, .014, .9, .35, .020, .012); rim(L, r, 'f', (8, -8, -24, -40, -55), lambda p, t: V(-1.0 + .6 * t, -.1 + 1.2 * t, .45 - 1.3 * t), .135, (.001, .016, .022, .020, .014), .0205); rim(L, r, 'f', (20, 34, 48, 60), lambda p, t: V(1.0 - .7 * t, .0 + 1.2 * t, .35 - 1.3 * t), .115, (.001, .014, .019, .017, .012), .0190)
    for s, n in ((-1, 4), (1, 3)):
        for i in range(n): y = -.070 + i * .032; L.append(strand(lay(V(.022 - .004 * (s < 0), y, 1.832), lambda p, t: V(s * 1.0 * ss(.75, .1, t) + s * .20 * math.sin(t * 8 + i), -.18 + 1.05 * ss(.25, .7, t) * (i > 0) + .35 * ss(.4, .8, t), .35 - 1.7 * ss(0, .6, t)), .30 + .02 * i, [.002, .026, .032, .028, .022, .020, .018, .022], 10, lambda t: 1 - ss(.55, .8, t), 'f'), .0250, .0125, jit(r, .9), 'f', seg=10))
        frame(L, r, 'f', s, .022, 1.545 if s < 0 else 1.575, .5 * s, .0170, .016)
        for y, l in ((.025, .27), (.050, .30)): L.append(strand(lay(V(s * .088, y, 1.73), lambda p, t: V(s * (.12 + .5 * math.sin(t * 7 + y * 90) * .5), .30, -1), l, [.012, .024, .022, .020, .020, .024], 9, lambda t: 1 - ss(.3, .55, t), 'f'), .0250, .0120, jit(r, .8), 'f', seg=9))
    return done(m, L, 'hair')
def f3(m):
    """a plait round the brow like a crown, a soft fringe, one long braid"""
    r = rng(9); L = [cap(460, .014, .010)]; K = V(0, .118, 1.665)
    for x in (1, -1):
        L.append(braid(lay(V(x * .004, -.030, 1.832), lambda p, t: V(x * 1.0 * ss(.75, .25, t) - x * .5 * ss(.75, 1, t), -.15 + 1.2 * ss(.15, .55, t), -.15 - .75 * t), .235, [.014, .018, .018, .016, .012], 12, 1.0, 'f'), .0165, 4.0, 21, 'f', sides=4))
        for i, (az, l) in enumerate(((14, .100), (34, .120), (56, .105))): L.append(strand(lay(V(x * (.006 + .012 * i), -.048 + .006 * i, 1.826 - .006 * i), lambda p, t: V(x * (.45 + 1.2 * t), -1 + 1.7 * t, .1 - 1.6 * t), l, [.006, .018, .020, .013, .010], 6, 1.0, 'f'), .0165, .0085, (.5, -.4, .3)[i] * x, 'f', seg=6))
        for y, z, l in ((-.010, 1.795, .17), (.030, 1.800, .16), (-.022, 1.725, .150), (.020, 1.712, .110), (.055, 1.665, .070)): q = V(x * .07, y, z); L.append(strand(lay(q, lambda p, t: K - p + V(0, .03, 0), l, [.008, .016, .017, .014, .010, .006], 6, 1.0, 'f'), .0200, .0095, jit(r, .8), 'f', seg=6))
        frame(L, r, 'f', x, x * .030, 1.590, .4 * x, .0095, .010, -.050, 1.79)
    for x in (1, -1): rim(L, r, 'f', (x * 5, x * 20, x * 36, x * 52), lambda p, t: V(x * (1.0 - .5 * t), .15 + 1.1 * t, .25 - 1.2 * t), .105, (.001, .010, .013, .011, .007), .0170, .0075)
    for x in (-.04, 0, .04): L.append(strand(lay(V(x, .010, 1.83), lambda p, t: V(-x * 4 * t, 1, .05 - 1.8 * t), .215, [.010, .018, .018, .016, .012], 8, 1.0, 'f'), .0230, .0105, jit(r, .8), 'f', seg=7))
    L += [paint_(ball(K + V(0, .006, -.010), (.032, .024, .028), n=9, m=6), DARK)]; P = [K + V(0, .014, -.010), K + V(0, .032, -.055), V(0, .142, 1.52), V(0, .152, 1.40), V(0, .160, 1.27)]; L.append(braid(P, .032, 3.6, 24, 'f', up=lambda q: V(0, 1, .1), taper=.58)); L.append(tie(P[-1], V(0, .1, -1), .0170, '#d9668a')); L.append(strand([P[-1], P[-1] + V(.003, .004, -.04), P[-1] + V(-.006, .002, -.085)], .017, .013, .6, up=V(0, 1, 0), wp=(.6, 1.2, .1), tp=(.7, 1, .1), seg=5)); return done(m, L, 'braid')
def f4(m):
    """drawn up into a high tail that swings, two loose locks at the temples"""
    r = rng(13); L = [cap(460, .012, .008)]; K = V(0, .098, 1.797)
    for i, az in enumerate((-72, -54, -38, -22, -7, 9, 25, 41, 57, 74)): q = edge(az, .001); L.append(strand(lay(q, lambda p, t: (K - p) * [1.0 if t > .3 else -.1, 1, 1] + V(0, .04, .09 * (1 - t)), np.linalg.norm(K - q) * (1.22 - abs(az) * .0012), [.001, .013, .017, .017, .015, .012], 7, 1.0, 'f'), .0190, .0092, (-.6, .4, -.3, .6, -.1, .5, -.5, .3, -.4, .5)[i], 'f', seg=7, wp=(.6, .95, 1, .95, .75, .5)))
    for x in (1, -1):
        for y, z in ((.012, 1.704), (.046, 1.690), (.064, 1.645)): q = V(x * .09, y, z); L.append(strand(lay(q, lambda p, t: K - p, np.linalg.norm(K - q) * 1.15, [.002, .011, .013, .012, .010], 6, 1.0, 'f'), .0195, .0085, jit(r, .8), 'f', seg=6, wp=(.6, 1, .95, .8, .5)))
        frame(L, r, 'f', x, x * .052, 1.575 + .02 * (x > 0), .5, .0120, .012, -.066, 1.772)
    for x in (-.026, .026): q = V(x, .108, 1.612); L.append(strand(lay(q, lambda p, t: K - p, .20, [.002, .010, .012, .010], 6, 1.0, 'f'), .0215, .0085, jit(r, .8), 'f', seg=6, wp=(.6, 1, .95, .8, .5)))
    L += [paint_(ball(K + V(0, -.004, -.004), (.040, .034, .034), n=9, m=6), DARK), tie(K + V(0, .024, .014), V(0, 1, .62), .0300, '#d9668a', .015)]
    for i in range(10): a = i / 10 * TAU + .3; u = V(math.cos(a), 0, math.sin(a)); o = K + V(0, .016, .008) + u * .014; e = V(u[0] * .040 + .012, .160 + .020 * u[2], 1.415 + .05 * u[2] + jit(r, .030)); L.append(strand(np.array([o, o + V(u[0] * .018, .044, .026 + u[2] * .016), o + V(u[0] * .042, .078 + .016 * u[2], -.030 + .018 * u[2]), lerp(o, e, .60) + V(u[0] * .040, .040 + .016 * u[2], 0), lerp(o, e, .82) + V(u[0] * .022 - .010, -.002, 0), e + V(0, .022, 0)]), .0270, .0155, jit(r, .9), 'f', seg=9, up=lambda q, u=u: unit(V(u[0], .5 + .5 * abs(u[2]), u[2] * .7)), wp=(.45, .9, 1.05, 1.05, .85, .06), tp=(.7, 1, 1, 1, .8, .1)))
    return done(m, L, 'hair', .06)
def f5(m):
    """wild: a cloud of curls"""
    r = rng(23); f = Field((-.20, -.17, 1.50), (.20, .24, 1.95), .0065); X, Y, Z = np.meshgrid(*f.ax, indexing='ij'); q = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); d = d_skull(q).reshape(X.shape); L_ = line(Y, .004) - .055 * ss(.03, .07, Y); o = .018 + .030 * ss(1.66, 1.80, Z) + .014 * ss(.0, .06, Y); b = np.maximum(d - o * ss(-.004, .030, Z - L_), (L_ - Z)); f.d = np.maximum(b, -(d + .010)).astype(np.float32)
    P = spread(40, 6, lambda p: p[2] > line(p[1]) + .012, (-20, 90)); 
    for p in P: n = nrm(p, 'f')[0]; k = r.uniform(.020, .028); z = p + n * (.014 + .026 * float(ss(1.66, 1.80, p[2]))) ; f.ell(z, (k, k, k * .9), .006)
    f.push(lambda X, Y, Z: .0045 * (np.sin(X * 210 + 3 * np.sin(Z * 80)) * np.sin(Z * 190 + 2 * np.sin(Y * 90)))); s = f.mesh(620); s.relax(1, .2); s.paint(C(MID)); n = noise(s.p[:, 0] * 60, s.p[:, 1] * 60, s.p[:, 2] * 60); dye(s, LIGHT, ss(.55, .75, n) * .5); dye(s, DARK, ss(.45, .25, n) * .6); L = [s, cap(200, .012, .006)]
    def curl(p, D, l, out, tone, R_=.0115, r_=.0090, turns=1.9): Q = lay(p, D, l, out, 4, .8, 'f'); L.append(coil(Q, R_, r_, turns, 4, 9, tone, r.uniform(0, 6)))
    E_ = np.eye(3) * .008; grad_ = lambda p: unit(np.array([f.at((p + e)[None])[0] - f.at((p - e)[None])[0] for e in E_]))
    def onto(p, h):
        for _ in range(6): p = p + grad_(p) * float(np.clip(h - f.at(p[None])[0], -.02, .02))
        return p
    for p in spread(44, 9, lambda p: p[2] > line(p[1]) + .010 and (p[1] > -.055 or p[2] > 1.80), (-22, 90)):      # fat short curls that lie on the cloud itself
        q = onto(p + nrm(p, 'f')[0] * .045, .004); g = unit(V(q[0] * 2 + jit(r, .5), (q[1] - .02) * 2 + jit(r, .5), -.9)); l = r.uniform(.050, .070); Q = np.array([onto(q + g * l * s, h) for s, h in ((-.5, .000), (-.15, .006), (.2, .007), (.5, .001))]); L.append(coil(Q, .0145, .0122, 1.35, 4, 7, jit(r, .9), r.uniform(0, 6)))
    for i, x in enumerate((-.060, -.036, -.012, .012, .036, .060)): curl(V(x, -.090 + abs(x) * .4, 1.792 - abs(x) * .3), lambda p, t: V(x * 3, -.15, -1), .056 + .010 * (i % 2), [.026, .028, .020, .015], jit(r, .9), .0100, .0082, 1.5)
    for s in (1, -1):
        for y, e in ((-.036, .100), (.000, .118), (.036, .110)): curl(V(s * .092, y, 1.715), lambda p, t: V(s * .2, 0, -1), e, [.022, .030, .028, .024], jit(r, .9), .0125, .0092, 2.4)
    return done(m, L)
def f6(m):
    """short and tousled, a long sweep over one side of the brow"""
    r = rng(29); L = [cap(420, .014, .008)]; c = on(150, 68)
    for i, (x, y, l, k) in enumerate(((.030, -.036, .150, .8), (.026, -.012, .190, 1.0), (.018, .014, .220, 1.05), (.006, .040, .215, .95))): L.append(strand(lay(V(x, y, 1.828), lambda p, t: V(-.62 - .5 * t, -1.0 + 1.1 * t, .30 - 1.35 * t), l, [.006, .026 * k, .032 * k, .028 * k, .022, .017, .016], 9, 1.0, 'f'), .0240, .0115, (.6, -.3, .5, -.5)[i], 'f', seg=9))
    rim(L, r, 'f', (32, 18, 4, -10, -25, -40, -54), lambda p, t: V(-1.0, -.1 + .9 * t, .15 - .9 * t), .100, (.001, .010, .013, .012, .010), .0170, .0070)
    for i in range(3): L.append(strand(lay(V(.038 + .004 * i, -.048 + .03 * i, 1.820), lambda p, t: V(1.0 - .6 * t, -.35 + 1.4 * t, .1 - 1.6 * t), .125, [.004, .016, .018, .012, .006], 6, 1.0, 'f'), .0200, .0095, (-.4, .5, -.2)[i], 'f', seg=6))
    for i in range(9): az = 95 + i / 8 * 190; u = V(math.sin(math.radians(az)), -math.cos(math.radians(az)), 0); L.append(strand(lay(c + u * .030, away(c, .7), .165 * r.uniform(.9, 1.1), [.012, .026, .028, .024, .016, .014], 6, 1.0, 'f'), .0235, .0115, jit(r, .9), 'f'))
    for i in range(11): az = 72 + i / 10 * 216; q = edge(az, .066 + r.uniform(-.010, .010)); L.append(strand(lay(q, lambda p, t: V(p[0] * 2, (p[1] - .01) * 2 + .3, -1), (.108 if 100 < az < 260 else .066) * r.uniform(.9, 1.15), [.008, .014, .012, .008, .012], 5, 1.0, 'f'), .0180, .0080, jit(r, .9), 'f', seg=5))
    for x in (1, -1): L.append(strand(lay(V(x * .084, -.028, 1.735), lambda p, t: V(0, -.05 + .1 * t, -1), .098, [.005, .010, .008, .008], 5, 1.0, 'f'), .0115, .0060, .3, 'f', seg=5))
    return done(m, L)
# ================================================================ beards: over all four jaws at once
_J = []
def jaws():
    """the four heads' skins laid together: what a beard lies on"""
    if not _J:
        F_ = [head_field(want('m', i), .0030) for i in (1, 2, 3, 4)]; g = F_[0]; g.d = np.minimum.reduce([f.d for f in F_]); _J.append(g)
    return _J[0]
def cheekline(Y, low=0.0): return np.interp(Y, [-.115, -.090, -.075, -.055, -.030, -.004, .012], [1.606, 1.609, 1.613, 1.620, 1.638, 1.672, 1.690]) - low
def mass(grow, tris, low=0.0, front=9, extra=None, back=.016, vox=.0034):
    """the beard's body: grow(X, Y, Z) metres thick, under the line of the cheek, open at the mouth"""
    j = jaws(); f = Field((-.12, -.20, 1.40), (.12, .05, 1.72), vox); X, Y, Z = np.meshgrid(*f.ax, indexing='ij'); d = j.at(np.stack([X.ravel(), Y.ravel(), np.maximum(Z, 1.522).ravel()], 1)).reshape(X.shape) + np.maximum(0, 1.522 - Z); L_ = np.maximum(np.maximum(Z - cheekline(Y, low), Y - back), 0 * X - 1); mth = 1 - np.sqrt((X / .0315) ** 2 + ((Z - 1.5945) / .0115) ** 2); soft_ = ss(.002, -.016, np.maximum(L_, mth * .02)); f.d = np.maximum(np.maximum(d - grow(X, Y, Z) * soft_ - .0006, L_), np.where(Y < -.05, mth * .012, -1)).astype(np.float32); f.d = np.maximum(f.d, -(d + .010)).astype(np.float32)
    if extra: extra(f)
    s = f.mesh(tris); s.relax(1, .3); s.paint(C(MID)); return s
def grain_(s, seed=1): q = s.p; n = noise(q[:, 0] * 150 + seed, q[:, 1] * 60, q[:, 2] * 26); dye(s, DARK, ss(.50, .30, n) * .75); dye(s, LIGHT, ss(.55, .75, n) * .60); dye(s, DARK, ss(1.625, 1.67, q[:, 2]) * .25); return s
def jn(p): p = np.atleast_2d(p); f = jaws(); q = f.at((p[:, None] + _E6).reshape(-1, 3)).reshape(-1, 6); return unit(q[:, :3] - q[:, 3:])
def jlay(p0, D, L, out, n=6):
    f = jaws(); p = np.asarray(p0, float); P = []; o = lambda t: float(np.interp(t, np.linspace(0, 1, len(out)), out))
    for i in range(n + 1):
        for _ in range(3): 
            g = f.at(p[None])[0]; k = o(i / n)
            if p[2] > 1.545 or g < k: p = p + jn(p)[0] * (k - min(g, .05))
        P.append(p); N = jn(p)[0]; d = np.asarray(D(p, i / n), float); d = d - N * (d @ N) * (1 if p[2] > 1.555 else .0); p = p + unit(d) * L / n
    return np.array(P)
def tuft(P, w, th, tone): return strand(P, w, th, tone, up=lambda q: jn(q)[0] if q[2] > 1.55 else unit(V(q[0] * 3, -1, .1)), seg=max(4, len(P) - 1), sides=6)
def lip_beard(r, w=.0105, th=.0085, l=.052, curl=0.0, drop=1.0):
    """the moustache: two great locks from under the nose, one small over each"""
    o = []
    for x in (1, -1):
        o.append(tuft(jlay(V(x * .003, -.110, 1.6165), lambda p, t: V(x, .1, -.10 - .75 * drop * ss(.15, .8, t) + curl * ss(.55, .9, t) * 2.2), l, [.004, .007, .008, .008, .006 + abs(curl) * .008], 7), w, th, .3)); o.append(tuft(jlay(V(x * .009, -.108, 1.6185), lambda p, t: V(x, .1, -.30 - .5 * drop * t), l * .62, [.003, .006, .006, .003], 5), w * .75, th * .75, -.4))
    return o
def bdone(m, parts): s = fuse(parts); finish(s, ao=.65, reach=.025, edge=.30, sun=.25, low=.35, brush=.3, ground=None); return s, m.solid(s, 'Head')
def b1(m):
    """short, close to the jaw"""
    r = rng(2); s = grain_(mass(lambda X, Y, Z: .006 + .007 * ss(-.04, -.09, Y) * ss(1.60, 1.57, Z), 900, .002)); L = [s, *lip_beard(r, .0085, .0060, .044)]
    for x in (-.034, -.019, -.004, .011, .026, .040): L.append(tuft(jlay(V(x, -.10, 1.578 + abs(x) * .3), lambda p, t: V(-x * 4, -.1 + .5 * t, -1), .044, [.005, .011, .010, .004], 4), .0110, .0065, jit(r, .8)))
    return bdone(m, L)
def b2(m):
    """great and full, down on his chest"""
    r = rng(6); s = grain_(mass(lambda X, Y, Z: .009 + .010 * ss(-.02, -.08, Y) * ss(1.62, 1.56, Z), 560, -.002, extra=lambda f: f.chain([(0, -.082, 1.560), (0, -.106, 1.510), (0, -.112, 1.465)], [.042, .034, .014], .03, .62, (0, 1, 0)))); L = [s, *lip_beard(r, .0135, .0105, .068, 0, 1.1)]
    for row, (z, n, l, o, wd) in enumerate(((1.612, 8, .085, .019, .066), (1.590, 7, .105, .026, .056), (1.565, 6, .118, .031, .044))):
        for i in range(n): u = (i + .5 * (row % 2)) / (n - .5) * 2 - 1; x = u * wd; y = -.095 + .075 * u * u * (1.2 - .3 * row); L.append(tuft(jlay(V(x * 1.15, y, z + .016 * u * u), lambda p, t: V(-p[0] * (3 + 6 * t), -.45 + .75 * t, -1), l * (1 - .28 * abs(u)) * r.uniform(.9, 1.1), [.007, o * .85, o, o, o * .9], 6), .0175, .0125, jit(r, .9)))
    return bdone(m, L)
def b3(m):
    """a moustache with turned ends and a pointed tuft on the chin"""
    r = rng(7); L = lip_beard(r, .0100, .0085, .070, .55, .75)
    for x, l, w, tn in ((-.013, .054, .0110, -.4), (.013, .054, .0110, .5), (0, .074, .0125, .2)): L.append(tuft(jlay(V(x, -.103, 1.580), lambda p, t: V(-p[0] * 14 * t, -.12, -1), l, [.002, .008, .010, .009, .008], 6), w, .0095, tn))
    L.append(tuft(jlay(V(0, -.106, 1.5835), lambda p, t: V(0, -.2, -1), .026, [.002, .006, .004], 4), .0060, .0050, .4)); return bdone(m, L)
def b4(m):
    """two braids from a full jaw, with rings on them"""
    r = rng(10); s = grain_(mass(lambda X, Y, Z: .009 + .012 * ss(-.03, -.08, Y) * ss(1.61, 1.56, Z), 760, .0)); L = [s, *lip_beard(r, .0125, .0095, .062, .0, 1.25)]
    for x in (1, -1):
        for a, b, l in ((.050, 1.606, .070), (.036, 1.588, .062), (.012, 1.584, .056)): L.append(tuft(jlay(V(x * a, -.098 + (a / .05) ** 2 * .03, b), lambda p, t: V((x * .024 - p[0]) * 14, -.30, -1), l, [.004, .013, .015, .012], 5), .0145, .0085, jit(r, .9)))
        P = [V(x * .024, -.103, 1.553), V(x * .027, -.120, 1.520), V(x * .031, -.126, 1.480), V(x * .034, -.124, 1.440)]; L.append(braid(P, .0165, 2.2, 14, up=lambda q: V(0, -1, .1), taper=.7, sides=4)); L.append(at(metal(turn([(.0125, -.008), (.0150, -.006), (.0150, .006), (.0125, .008)], 8), 'gold'), P[-1] + V(0, 0, .004), aim(V(0, 0, 1)))); L.append(strand([P[-1], P[-1] + V(x * .002, 0, -.016), P[-1] + V(0, .003, -.036)], .0100, .0090, .5, up=V(0, -1, 0), seg=4, sides=5))
    return bdone(m, L)
def beard(m, i): return (b1, b2, b3, b4)[i - 1](m)
HIS = {1: m1, 2: m2, 3: m3, 4: m4, 5: m5, 6: m6}
HERS = {1: f1, 2: f2, 3: f3, 4: f4, 5: f5, 6: f6}
def hair(m, i): return (HIS if m.sex == 'm' else HERS)[i](m)
