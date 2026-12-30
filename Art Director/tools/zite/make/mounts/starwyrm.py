"""mount_starwyrm, freed from King Zithrael (level 60, 10.8 m/s): a long night-blue dragon with white-gold belly plates, crystal horns, and the night sky in the skin of his wings. He goes on the ground with his wings folded behind the saddle; when he runs he opens them and glides just over it.
    python tools/zite/bl.py tools/zite/make/mounts/starwyrm.py [out]        trial in work/mounts; with `out` also delivered"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tack import *
from man import _part
BL, NI, VI, WG, CY = '#3042b8', '#1d2370', '#6440d4', '#fff0cc', '#8fefff'
NT = 8; ty = [1.00 + .27 * i for i in range(NT + 1)]; tz = [1.10, .97, .80, .62, .47, .38, .35, .40, .52]
b = Steed(shift=.20, tipy=.11, slide=(.24, .14), h=1.32, long=1.30, wide=.20, neck=(.36, .30), head=.62, tail=(.8, NT), leg=.60, ear=.14, joints={
    'hips': ((0, .72, 1.12), (0, .98, 1.09), .18), 'spine': ((0, .42, 1.15), (0, -.10, 1.16), .19), 'chest': ((0, -.10, 1.16), (0, -.50, 1.12), .21), 'neck1': ((0, -.50, 1.20), (0, -.72, 1.43), .15), 'neck2': ((0, -.72, 1.43), (0, -.84, 1.70), .12), 'head': ((0, -1.20, 2.06), (0, -1.80, 1.96), .13), 'jaw': ((0, -1.27, 1.97), (0, -1.70, 1.88), .05),
    **{'tail%d' % (i + 1): ((0, ty[i], tz[i]), (0, ty[i + 1], tz[i + 1]), .10 - .010 * i) for i in range(NT)}, 'ear': ((.12, -1.12, 2.10), (.24, -.92, 2.16), .03),
    'fUp': ((.165, -.40, 1.00), (.215, -.28, .72), .09), 'fLo': ((.215, -.28, .72), (.215, -.40, .30), .055), 'fFt': ((.215, -.40, .30), (.215, -.42, .08), .042), 'fTo': ((.215, -.42, .08), (.215, -.54, .03), .05),
    'hUp': ((.150, .78, 1.02), (.225, .56, .72), .115), 'hLo': ((.225, .56, .72), (.210, .92, .40), .056), 'hFt': ((.210, .92, .40), (.210, .82, .08), .042), 'hTo': ((.210, .82, .08), (.210, .70, .03), .05)})
J = b.J; Y = V(0, b.sh, 0); g = rng(9)
def bone_(n, par, h, t, r): b.bone(n, par, V(*h) + Y, V(*t) + Y, r)
bone_('neck3', 'neck2', (0, -.84, 1.70), (0, -.98, 1.94), .105); bone_('neck4', 'neck3', (0, -.98, 1.94), (0, -1.20, 2.06), .095); b.bones['head'] = ('neck4', b.head['head'])
# the wing at rest is spread; fold() lays it along the flank behind the rider
S_, E_, K_ = V(.155, .40, 1.25), V(.56, .60, 1.42), V(1.12, .28, 1.60); TIP = [V(2.50, .62, 1.62), V(2.30, 1.30, 1.48), V(1.72, 1.74, 1.36), V(1.02, 1.80, 1.28)]; FN = ['w1', 'w2', 'w3', 'w4']
for x, s in ((1, 'L'), (-1, 'R')):
    m = V(x, 1, 1); bone_('wA' + s, 'spine', S_ * m, E_ * m, .05); bone_('wB' + s, 'wA' + s, E_ * m, K_ * m, .04); [bone_(n + s, 'wB' + s, K_ * m, t * m, .03) for n, t in zip(FN, TIP)]
RB = [n + s for s in 'LR' for n in ('r1', 'r2')]
for x, s in ((1, 'L'), (-1, 'R')): m = V(x, 1, 1); bone_('r1' + s, 'w1' + s, TIP[0] * m, (TIP[0] + V(.05, .95, 0)) * m, .03); bone_('r2' + s, 'r1' + s, (TIP[0] + V(.05, .95, 0)) * m, (TIP[0] + V(.05, 2.1, 0)) * m, .03)      # ribbons of light behind the tips of his wings
b.pair('fin', 'head', V(.12, -1.10, 2.02) + Y, V(.26, -.90, 1.98) + Y, .03)
o_ = {}
def _put(n):
    if n in o_: return
    if b.bones[n][0]: _put(b.bones[n][0])
    o_[n] = b.bones[n]
[_put(n) for n in list(b.bones)]; b.bones = o_; b.order = list(o_)
WB = [n + s for s in 'LR' for n in ['wA', 'wB'] + FN]; TN = ['tail%d' % (i + 1) for i in range(NT)]; NK = ['neck1', 'neck2', 'neck3', 'neck4']
# ---------------------------------------------------------------- the body: a long slim keel, a swan's breast, clean legs
f = Field((-.36, -1.30 + .20, .02), (.36, 1.46 + .20, 2.22), .0175); e = lambda c, r, k=.08, R_=None: f.ell(V(*c) + Y, r, k, R_)
e((0, -.28, 1.09), (.215, .40, .275)); e((0, -.50, 1.10), (.165, .20, .245)); e((0, .24, 1.145), (.190, .50, .200), .10); e((0, .76, 1.10), (.185, .32, .220), .10)
f.chain([V(0, -.40, 1.16) + Y, J['neck1'] + V(0, -.02, .02), J['neck2'], J['neck3'], J['neck4'], J['head'] + V(0, -.04, -.01)], [.215, .175, .130, .108, .094, .100], .10)
f.chain([V(0, .86, 1.10) + Y, J['tail1'], J['tail2'], lerp(J['tail2'], J['tail3'], .6)], [.175, .150, .112, .06], .08)
for x in (1, -1):
    P = lambda n: J[n + ('L' if x > 0 else 'R')]
    e((.145 * x, -.38, 1.05), (.085, .150, .220), .06, R(-14, 0, 0)); f.chain([P('fUp') + V(0, 0, -.02), P('fLo') + V(0, .025, .02), lerp(P('fLo'), P('fFt'), .28), lerp(P('fLo'), P('fFt'), .85), P('fFt'), lerp(P('fFt'), P('fTo'), .8)], [.112, .092, .078, .054, .056, .054], .05)
    e((.135 * x, .75, 1.00), (.095, .190, .215), .07, R(14, 0, 0)); f.chain([P('hUp') + V(0, .02, -.04), lerp(P('hUp'), P('hLo'), .6) + V(0, .04, 0), P('hLo') + V(0, .045, -.03), lerp(P('hLo'), P('hFt'), .5) + V(0, .02, 0), P('hFt') + V(0, .012, 0), lerp(P('hFt'), P('hTo'), .3), lerp(P('hFt'), P('hTo'), .85)], [.145, .130, .100, .066, .056, .050, .052], .05)
body = blob(f, 2300, BL, 1); p = body.p - Y; n = body.normals(); nz = fbm(p[:, 0] * 2.6 + 7, p[:, 1] * 2.0, p[:, 2] * 2.4, 3) - .5
def night(s, p, n):
    """night blue above, violet dust in it, the legs running out into violet and rose"""
    q = fbm(p[:, 0] * 2.6 + 7, p[:, 1] * 1.8, p[:, 2] * 2.2, 3); dye(s, NI, ss(.1, .9, n[:, 2]) * .75); dye(s, VI, ss(.50, .68, q) * .75); dye(s, '#b558e0', ss(.64, .78, q) * .6); dye(s, '#5f86ff', ss(.1, -.5, n[:, 2]) * .35); return s
night(body, p, n); dye(body, VI, ss(.72, .34, p[:, 2]) * .8); dye(body, NI, ss(.36, .08, p[:, 2]) * .85); dye(body, NI, ss(1.7, 1.95, p[:, 2]) * .4)
SK = tuple(WB + RB + TN[2:] + ['earL', 'earR', 'finL', 'finR', 'jaw', 'head']); W = b.smooth(body, b.weigh(body, but=SK), 4); parts = [(body, W)]; tr = tree(body)
# ---------------------------------------------------------------- the belly plates of white gold, from the throat to the hips
AX = [V(0, -1.17, 2.03), V(0, -1.00, 1.93), V(0, -.86, 1.72), V(0, -.72, 1.45), V(0, -.52, 1.20), V(0, -.24, 1.12), V(0, .16, 1.14), V(0, .56, 1.13), V(0, .92, 1.10)]; NP = 22
for i in range(NP):
    t = i / (NP - 1) * .93; c = spline(AX, t) + Y; D = unit(spline(AX, min(1, t + .02)) - spline(AX, max(0, t - .02))); X = V(1, 0, 0); U = np.cross(X, D); U = U if U[2] > 0 or abs(D[2]) > .9 else -U
    if U @ V(0, 1, .6) < 0: U = -U
    wa = 40 + 6 * math.sin(i * 1.7) + 14 * ss(.25, .55, t) - 16 * ss(.66, .95, t) - 10 * ss(.44, .52, t) * ss(.66, .60, t); L = max(.072 + .034 * ss(.2, .5, t), 1.04 * np.linalg.norm(spline(AX, t + .022) - spline(AX, max(0, t - .022)))); rows = []
    for dl, off in ((-L * .55, .010), (L * .62, .030), (L * .66, .006)):
        row = []
        for a in np.linspace(180 - wa, 180 + wa, 7): k = 1 - .30 * ((a - 180) / wa) ** 2; o = U * math.cos(math.radians(a)) + X * math.sin(math.radians(a)); c2 = c + D * dl * (k if dl > 0 else 1); h = tr.ray_cast(Vec(c2), Vec(o), .6); q = (np.array(h[0]) if h[0] is not None else c2 + o * .12); row.append(q + o * off)
        rows.append(row)
    s = Skin.of(np.array(rows).reshape(-1, 3), [(r * 7 + k, r * 7 + k + 1, r * 7 + k + 8, r * 7 + k + 7) for r in range(2) for k in range(6)]); nn = s.normals()
    if (nn * (s.p - c)).sum() < 0: s.f = s.f[:, ::-1]; s.n = None
    s = crisp(s, 45); paint_(s, WG); vv = s.p @ D; vv = (vv - vv.min()) / np.ptp(vv); dye(s, '#f3b95f', ss(.45, .0, vv) * .8); dye(s, '#ffffff', ss(.75, 1.0, vv) * .6); parts.append((s, W[:, near(body, s.p)]))
# ---------------------------------------------------------------- the head: long, fine, a clear brow; the crown of crystal
d = .62; q_ = lambda x, y, z: V(x, y, z) * d; f = Field(V(-.45, -1.2, -.5) * d, V(.45, .40, .5) * d, .0098)
f.ell(q_(0, -.10, .0), q_(.205, .29, .185)); [f.ell(q_(.105 * x, -.20, -.055), q_(.110, .21, .135), .07 * d) for x in (1, -1)]; f.chain([q_(0, -.26, .03), q_(0, -.52, -.005), q_(0, -.80, -.035), q_(0, -.98, -.045)], np.array([.165, .118, .100, .088]) * d, .08 * d, flat=.85); f.ell(q_(0, -.97, .01), q_(.075, .085, .06), .05 * d)
f.chain([q_(0, -.22, -.15), q_(0, -.54, -.150), q_(0, -.90, -.140)], np.array([.115, .080, .058]) * d, .04 * d); [f.limb(q_(.05 * x, -.48, .105), q_(.175 * x, -.23, .145), .032 * d, .055 * d, .04 * d) for x in (1, -1)]; [f.ell(q_(.165 * x, -.335, .045), q_(.065, .100, .062), .035 * d, cut=True) for x in (1, -1)]
[f.chain([q_(.02 * x, -1.08, -.105), q_(.085 * x, -.92, -.110), q_(.115 * x, -.62, -.095), q_(.17 * x, -.36, -.10)], [.012 * d] * 4, .016 * d, cut=True) for x in (1, -1)]; [f.ell(q_(.050 * x, -1.035, .018), q_(.018, .032, .020), .014 * d, cut=True) for x in (1, -1)]
head = blob(f, 800, BL); q = head.p / d; hn = head.normals(); dye(head, NI, ss(.2, .8, hn[:, 2]) * .75); dye(head, VI, ss(-.55, -.95, q[:, 1]) * .55); dye(head, WG, ss(-.125, -.165, q[:, 2]) * .95); dye(head, WG, np.exp(-((np.abs(q[:, 0]) - .115) ** 2 + ((q[:, 1] + .36) / 2.2) ** 2 + (q[:, 2] - .15) ** 2) / .0016) * .8); dye(head, '#b558e0', ss(-.16, -.02, q[:, 1]) * ss(.05, -.05, q[:, 2]) * .5); HD = mouth(b, head, d, ([-1.08, -.92, -.62, -.36], [-.105, -.110, -.097, -.100]), (-.24, -.40), (-.62, -.060, -.150), '#4a1a6a', NI); HD.append((at(ball((0, 0, 0), q_(.045, .24, .016), '#e27cf0', 6, 4), q_(0, -.68, -.112)), 'jaw'))
HD += [(slim(eye(q_(.126 * x, -.335, .052), .074 * d, (x * 1.0, -.75, .10), '#4fe4ff', '#d8f0ff', .44, 1.7, .45, NI, .34, size=1.15), q_(.126 * x, -.335, .052), (x * 1.0, -.75, .10)), 'head') for x in (1, -1)]
HD += [(horn([q_(.088 * x, y, -.085), q_(.092 * x, y - .01, -.135), q_(.086 * x, y, -.175)], .018 * d, 5, '#fff6e0', 3), 'head') for x in (1, -1) for y in (-.93, -.74)]
def crystal(P, r, cols=('#5b6cf0', '#8fd8ff', '#f4fdff'), n=5, seg=8, a=(.65, .30, .10), flat=None):
    """a horn of clear crystal, faceted"""
    s = horn(P, r, n, cols[0], seg, .03, flat=flat, power=.75); L = np.linalg.norm(s.p - np.asarray(P[0]), axis=1); t = np.clip(L / L.max(), 0, 1); c = np.array([lab(C(k)) for k in cols]); s.c = unlab(np.stack([np.interp(t, [0, .5, 1], c[:, i]) for i in range(3)], 1)); s.a = np.interp(t, [0, .5, 1], a); return crisp(s, 14)
for x in (1, -1):
    HD += [(crystal([q_(.10 * x, .00, .12), q_(.17 * x, .20, .26), q_(.24 * x, .50, .36), q_(.27 * x, .86, .54)], .060 * d, seg=7), 'head'), (crystal([q_(.16 * x, -.02, .06), q_(.28 * x, .14, .10), q_(.38 * x, .36, .11), q_(.42 * x, .58, .19)], .042 * d, seg=6), 'head'), (crystal([q_(.17 * x, -.10, -.08), q_(.27 * x, .04, -.11), q_(.34 * x, .20, -.12)], .030 * d, seg=5), 'head'), (crystal([q_(.045 * x, -.10, .165), q_(.07 * x, .02, .28), q_(.08 * x, .20, .37)], .030 * d, seg=5), 'head')]
HD += [(crystal([q_(.045 * x, y, -.19), q_(.05 * x, y + .03, -.25), q_(.05 * x, y + .10, -.31)], .020 * d, seg=3, n=4), 'jaw') for x, y in ((1, -.42), (-1, -.42), (0, -.58))]
HD.append((crystal([q_(0, -.80, .045), q_(0, -.84, .12), q_(0, -.80, .20)], .030 * d, seg=4), 'head')); st = star(.052 * d, 4, .30, '#f6fdff', .03); o = lay(head, st, q_(0, -.30, .3), (0, -.3, 1), (0, .9, .3), lift=.006); HD.append((o, 'head')) if o is not None else None
def fin(x):
    """a small fan of wing skin behind the cheek"""
    O = q_(.150 * x, -.02, -.02); R_ = [q_(.36 * x, .30, .02), q_(.40 * x, .22, -.12), q_(.34 * x, .10, -.24)]; P = [O]; f_ = []; T = 5
    for i in range(2):
        for j in range(T + 1):
            if i and not j: continue
            w = j / T; e_ = lerp(R_[i], R_[i + 1], w); P.append(O + (e_ - O) * (1 - .22 * math.sin(math.pi * w)))
    f_ = [(0, k, k + 1) for k in range(1, len(P) - 1)]; s = paint_(Skin(np.array(P), f_), VI); t = np.linalg.norm(s.p - O, axis=1) / (.42 * d); dye(s, '#e27cf0', ss(.5, 1, t)); s.a[:] = .55; L = [s] + [pipe([O, lerp(O, k, .5) + V(.01 * x, 0, .01), k], [.010, .007, .003], 4, 3, WG, ends=(None, 'tip')) for k in R_]; return fuse(L)
HD += [(fin(1), 'finL'), (fin(-1), 'finR')]
for s, w in HD: parts.append((at(s, J['head'], R(7, 0, 0)), w))
# ---------------------------------------------------------------- the tail and its star-sail; crystals down the back
T = [J[t] for t in TN] + [b.tip[TN[-1]]]; core = pipe([T[0] + V(0, -.10, .02)] + T, [.150, .142, .112, .092, .076, .062, .050, .038, .028, .014], 8, 18, BL, ends=('round', 'tip')); core.normals(); night(core, core.p - Y, core.n); dye(core, WG, ss(-.35, -.62, core.n[:, 2]) * .95); wt = b.weigh(core, ['hips'] + TN, .03); parts.append((core, wt))
def sail(P, cols, a=.5): s = paint_(Skin(np.array(P), [(0, i, i + 1) for i in range(1, len(P) - 1)]), cols[0]); t = np.linalg.norm(s.p - s.p[0], axis=1); dye(s, cols[1], ss(.3, 1, t / t.max())); s.a[:] = a; return s
e0 = b.tip[TN[-1]]; Dt = unit(T[-1] - T[-2]); Ut = np.cross(V(1, 0, 0), Dt); Ut = Ut if Ut[2] > 0 else -Ut
for k in (1, -1):
    pts = [T[-2] + Dt * .02]; ray_ = [(.98, .16), (.72, .54), (.34, .64)]
    out_ = [T[-2] + Dt * (.30 + l) + Ut * h * k * .9 for l, h in ray_]; w_ = [out_[0], lerp(out_[0], out_[1], .5) - Dt * .10, out_[1], lerp(out_[1], out_[2], .5) - Dt * .08, out_[2]]; s = sail(pts + w_, (VI, '#8fd8ff'), .45); parts.append((s, TN[-1]))
    for q in out_: parts.append((crystal([pts[0], lerp(pts[0], q, .5) + Ut * k * .02, q + (q - pts[0]) * .06], .016, seg=4, n=4), TN[-1]))
def shard(h, w, lean): p_ = [(0, -w / 2, -.03), (w * .17, 0, -.03), (0, w / 2, -.03), (-w * .17, 0, -.03), (0, -w * .30 + lean * .35, h * .45), (w * .13, lean * .4, h * .42), (0, w * .28 + lean * .5, h * .40), (-w * .13, lean * .4, h * .42), (0, lean, h)]; f_ = [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8) for i in range(4)]; s = Skin.of(np.array(p_, float), f_); paint_(s, '#6f7cf5'); dye(s, '#a8ecff', ss(.15, .8, s.p[:, 2] / h)); dye(s, '#ffffff', ss(.8, 1, s.p[:, 2] / h) * .7); s.a = .62 - .45 * ss(.1, .9, s.p[:, 2] / h); return crisp(s, 12)
SP = [V(0, -1.12, 2.05), V(0, -.98, 1.94), V(0, -.84, 1.70), V(0, -.72, 1.45), V(0, -.52, 1.24)]
for i in range(9): t = .04 + i * .108; c = spline(SP, t) + Y; D = unit(spline(SP, t + .02) - spline(SP, t - .02)); U = np.cross(D, V(1, 0, 0)); U = U if U[1] > 0 else -U; h = tr.ray_cast(Vec(c), Vec(U)); q = np.array(h[0]); sz = .125 + .045 * math.sin(i / 8 * math.pi); s = at(shard(sz, .085, .07), q, np.stack([V(1, 0, 0), D, np.cross(V(1, 0, 0), D)], 1) if np.cross(V(1, 0, 0), D) @ U > 0 else np.stack([V(-1, 0, 0), D, np.cross(V(-1, 0, 0), D)], 1)); parts.append((s, np.repeat(W[:, near(body, q[None])], len(s.p), 1)))
TA = [V(0, .70, 1.13) + Y] + T
for i in range(17):
    t = i / 16 * .94; c = spline(TA, t); D = unit(spline(TA, min(1, t + .02)) - spline(TA, max(0, t - .02))); U = np.cross(V(1, 0, 0), D); h = tr.ray_cast(Vec(c), Vec(U)); r_ = np.interp(t * 9, range(10), [.2, .142, .112, .092, .076, .062, .050, .038, .028, .014]); q = np.array(h[0]) if h[0] is not None and t < .16 else c + U * r_ * .92; sz = (.22 * (1 - .50 * t) + .03) * (.82 if i % 2 else 1.05); s = at(shard(sz, .10 * (1 - .4 * t), .09), q, np.stack([V(1, 0, 0), D, U], 1)); parts.append((s, np.repeat(W[:, near(body, q[None])], len(s.p), 1) if t < .16 else np.repeat(b.weigh(q[None], ['hips'] + TN, .03), len(s.p), 1)))
# ---------------------------------------------------------------- the wings: long fingers of white gold, between them the sky
bow = [V(.02, -.13, .05), V(.02, -.05, .06), V(.02, .04, .06), V(-.05, .06, .05)]
fing = lambda i, t: spline([K_, lerp(K_, TIP[i], .5) + bow[i], TIP[i]], t)
def weights(L): o = np.zeros((len(b.order), len(L))); [[o.__setitem__((b.ix(n), k), o[b.ix(n), k] + v) for n, v in q.items()] for k, q in enumerate(L)]; return o / o.sum(0)
def wing():
    """the left one; skins and weights by name"""
    P, Wn, F_, UV = [], [], [], []; nv = 11
    def net(rows): a = len(P) and sum(len(r) for r in P); return a
    base = 0
    def panel(pt, wt_, nu):
        nonlocal base
        for i in range(nu + 1):
            for j in range(nv + 1): u, v = i / nu, j / nv; P.append(pt(u, v)); Wn.append(wt_(u, v)); UV.append((u, v))
        for i in range(nu):
            for j in range(nv): a = base + i * (nv + 1) + j; F_.append((a, a + nv + 1, a + nv + 2, a + 1))
        base += (nu + 1) * (nv + 1)
    for k in range(3): panel(lambda u, v, k=k: lerp(fing(k, v), fing(k + 1, v), u) + (K_ - lerp(TIP[k], TIP[k + 1], u)) * .17 * math.sin(math.pi * u) * v ** 2 + V(0, 0, -.07) * math.sin(math.pi * u) * v, lambda u, v, k=k: {FN[k] + 'L': 1 - u + 1e-4, FN[k + 1] + 'L': u + 1e-4}, 4)
    arm = lambda u: spline([K_, lerp(K_, E_, .5) + V(0, .01, 0), E_, lerp(E_, S_, .5), S_ + V(-.02, .02, 0)], u); Bd = V(.13, 1.12, 1.14)
    def pt(u, v): a = arm(u); e_ = lerp(TIP[3], Bd, u ** .85) + V(0, -.42, .03) * math.sin(math.pi * u); top = fing(3, v) if u == 0 else None; q = lerp(a, e_, v); return top if top is not None else q + V(0, 0, -.05) * math.sin(math.pi * v) + (fing(3, v) - lerp(K_, TIP[3], v)) * (1 - u) ** 2
    def wg(u, v): up_ = {'wBL': float(ss(.62, .38, u)) + 1e-4, 'wAL': float(ss(.38, .62, u) * ss(1.0, .78, u)) + 1e-4, 'spine': float(ss(.78, 1.0, u)) + 1e-4}; dn = {'w4L': float(1 - ss(.0, .85, u)) + 1e-4, 'hips': float(ss(.0, .85, u)) + 1e-4}; o = {n: q * (1 - v) for n, q in up_.items()}; [o.__setitem__(n, o.get(n, 0) + q * v) for n, q in dn.items()]; return o
    panel(pt, wg, 8); s = Skin(np.array([q + Y for q in P]), [t for q in F_ for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    if s.normals()[:, 2].mean() < 0: s.f = s.f[:, ::-1]; s.normals()
    uv = np.array(UV); pp = s.p; q = fbm(pp[:, 0] * 1.5 + 3, pp[:, 1] * 1.5 + 1, 0, 3); q2 = fbm(pp[:, 0] * 2.3 + 11, pp[:, 1] * 2.3, 0, 2); paint_(s, '#2d2f9c'); dye(s, '#5a3fd0', ss(.40, .60, q)); dye(s, '#b04fe0', ss(.56, .74, q) * .9); dye(s, '#3f8df0', ss(.52, .70, q2) * .6); dye(s, '#1d2070', ss(.30, .0, uv[:, 1]) * .6); ed = ss(.80, 1.0, uv[:, 1]); dye(s, '#8fdcff', ed * .85); s.a = 1 - .30 * ss(.35, .75, np.maximum(q, q2)) - .45 * ed; s.a = np.clip(s.a - .12, .2, 1); W0 = weights(Wn); out = [(s, W0)]
    arm_ = pipe([S_ + V(-.05, 0, 0) + Y, S_ + Y, lerp(S_, E_, .5) + V(0, 0, .015) + Y, E_ + Y, lerp(E_, K_, .5) + V(0, 0, .02) + Y, K_ + Y], [.075, .080, .058, .052, .042, .044], 7, 12, BL, ends=('round', 'round')); arm_.normals(); dye(arm_, NI, ss(.2, .8, arm_.n[:, 2]) * .7); dye(arm_, WG, ss(.08, .0, np.linalg.norm(arm_.p - K_ - Y, axis=1)) * .9); out.append((arm_, b.weigh(arm_, ['spine', 'wAL', 'wBL'], .02)))
    for i in range(4): c = pipe([fing(i, t) + Y + V(0, 0, .012) for t in (0, .3, .62, 1.0)], [.032, .024, .017, .005], 4, 7, WG, ends=('round', 'tip')); t = np.linalg.norm(c.p - K_ - Y, axis=1) / np.linalg.norm(TIP[i] - K_); dye(c, '#c9b6ff', ss(.45, .95, t) * .8); c.a = 1 - .7 * ss(.75, 1.0, t); out.append((c, FN[i] + 'L'))
    out.append((crystal([K_ + Y, K_ + Y + V(.02, -.10, .05), K_ + Y + V(.0, -.20, .03)], .034, seg=5), 'wBL'))
    kt = KDTree(len(s.p)); [kt.insert(Vec(q), i) for i, q in enumerate(s.p)]; kt.balance(); done = []; gg = rng(31); ft = s.p[s.f]; ar = np.linalg.norm(np.cross(ft[:, 1] - ft[:, 0], ft[:, 2] - ft[:, 0]), axis=1); fn = unit(np.cross(ft[:, 1] - ft[:, 0], ft[:, 2] - ft[:, 0]))
    for j in gg.choice(len(ft), 400, True, ar / ar.sum()):
        c = ft[j].mean(0); r = gg.choice([.020, .028, .040, .062], p=[.20, .30, .28, .22])
        if len(done) >= 22 or any(np.linalg.norm(c - q) < .11 + r + e_ for q, e_ in done) or min(np.linalg.norm(c - Y - fing(i, t)) for i in range(4) for t in (.2, .4, .6, .8, 1)) < r + .05: continue
        done.append((c, r)); m = aim_face(fn[j], (0, 1, 0)); w = W0[:, kt.find(Vec(c))[1]][:, None]
        for sg in (1, -1): z = at(star(r, 4, .30, '#fffbe6' if gg.rand() < .6 else '#bff4ff', .02, gg.uniform(-20, 20)), c + fn[j] * .010 * sg, m); z.n = np.repeat(fn[j][None], len(z.p), 0); out.append((z, np.repeat(w, len(z.p), 1)))
    return out
SW = [b.ix(n[:-1] + {'L': 'R', 'R': 'L'}[n[-1]]) if n[-1] in 'LR' and n[:-1] + 'L' in b.bones else b.ix(n) for n in b.order]
for s, w in wing(): w = b.solid(s, w) if isinstance(w, str) else w; parts += [(s, w), (mirror(s), w[SW])]
# ---------------------------------------------------------------- claws, stars, the saddle
for l in LEGS: k = b.paw(l, NI, 1.25, '#fff0cc', 150, 3); dye(k, VI, ss(.10, .03, k.p[:, 2]) * .5); parts.append((k, b.weigh(k.p, [l[0] + 'Ft' + l[1], l[0] + 'To' + l[1]], .02)))
for x in (1, -1):
    m = 0; seen = []
    for i in range(140):
        y, z = g.uniform(-.62, .98), g.uniform(.80, 1.34); r = g.choice([.014, .020, .028, .038], p=[.35, .33, .20, .12])
        if -.44 < y < .44 or any(math.hypot(y - a, z - c) < .085 for a, c in seen) or m > 11: continue
        o = lay(body, star(r, 4, .30, '#fffbe6' if m % 3 else CY, .03, g.uniform(-15, 15)), (.16 * x, y + b.sh, z), (x, .3 * ss(.6, .95, y) - .4 * ss(-.4, -.6, y), .15), lift=.007, quiet=True)
        if o is not None: m += 1; seen.append((y, z)); parts.append((o, W[:, o.root]))
# ribbons of light behind the tips of his wings (Robin, 2026-12-30: "fastest and coolest at 60")
def ribbon(dx, L, w, cols, ph):
    P = [TIP[0] + V(dx * min(1, t * 4) + .07 * math.sin(t * 7 + ph) * t, L * t, .06 * math.sin(t * 6 + ph) * t) + Y for t in np.linspace(0, 1, 9)]; q = pipe(P, w * np.array([.4, .9, 1, .95, .85, .7, .5, .3, .05]), 4, 14, cols[0], .16, (0, 0, 1), ends=('tip', 'tip')); t = np.clip((q.p[:, 1] - P[0][1]) / L, 0, 1); dye(q, cols[1], ss(.10, .55, t)); dye(q, cols[2], ss(.50, .95, t)); q.a[:] = .14 + .25 * t
    k = ss(.30, .62, t * L / 2.1); W_ = np.zeros((len(b.order), len(q.p))); W_[b.ix('r1L')] = 1 - k; W_[b.ix('r2L')] = k; return q, W_
for a_ in ((.0, 2.1, .075, ('#d8fbff', '#58d8ff', '#a06bff'), 0), (.10, 1.75, .055, ('#fff3c4', '#ff9ae8', '#a06bff'), 2.0)): q, w = ribbon(*a_); parts += [(q, w), (mirror(q), w[SW])]
# he grows here: the saddle and all after it are made at the rider's own size
Y0 = Y; M = b.grow(parts, 1.28); Y = V(0, b.sh, 0)
def ruby_(r=.045): s = crisp(ball((0, 0, 0), (r, r * .6, r * 1.3), '#7ff0ff', 6, 4), 12); s.normals(); dye(s, '#ffffff', ss(.4, .9, s.n[:, 2]) * .9); dye(s, VI, ss(-.2, -.9, s.n[:, 2]) * .7); s.a[:] = .15; return s
def sign(): return [(star(.080, 8, .36, '#fff3c4', .08), (.10, -.35)), (dot(.022, CY, .05), (.10, -.35))]
look = dict(seat='#7a5be0', dark='#3a2f96', trim='whitegold', blanket='#fff1d6', inner='#5140b8', edge='#ffe2a0', line='#fff6dc', under='#4a3a9c', sign=sign, jewel=lambda: [at(ruby_(), (0, -.01, .05))])
sd, blanket = saddle(b, body, W, .14, look, kw=.95, hem=lambda y: .50 + .03 * ss(.4, .2, y), cloth_=(.33, .24, .5), flap=.38, ny=7); parts += sd
Bp = lambda P_: [M(V(*q) + Y0) for q in P_]; br = strap(tr, Bp([(.22, -.16, 1.10), (.215, -.38, 1.05), (.15, -.60, 1.06), (0, -.72, 1.06), (-.15, -.60, 1.06), (-.215, -.38, 1.05), (-.22, -.16, 1.10)]), [.05, .05, .065, .05, .05], .020, .036, look['dark'], 24); parts.append((br, b.smooth(br, W[:, near(body, br.p)], 4)))
k = br.path[12] + br.nor[12] * .026; o = at(ruby_(.05), k); parts.append((o, np.repeat(W[:, near(body, k[None])], len(o.p), 1)))
for x, s_ in ((1, 'L'), (-1, 'R')):
    for n_, dy, sz in (('fLo', .055, .13), ('hFt', .035, .12)):
        o = at(shard(sz * 1.5, .10, .07), J[n_ + s_] + V(0, dy, .02) * b.big, R(-118, 0, 0)); parts.append((o, np.repeat(W[:, near(body, (J[n_ + s_] + V(0, .06, 0) * b.big)[None])], len(o.p), 1)))
tally(parts); b.one(parts, reach=.17, rays=14, low=.30, sun=.30)
# ---------------------------------------------------------------- movements
AW = {'wA': (E_ - S_, V(.17, .40, .02), V(-.35, 0, 1), V(1, -.2, .5)), 'wB': (K_ - E_, V(.05, -.60, -.10), V(-.3, .1, 1), V(1, 0, .35))}
for n, t, dr in zip(FN, TIP, (V(-.03, 1, -.15), V(-.04, 1, -.22), V(-.05, 1, -.30), V(-.06, 1, -.39))): AW[n] = (t - K_, dr, V(-.1, 0, 1), V(1, 0, .18))
FM = {}
for s, x in (('L', 1), ('R', -1)):
    G = {n: frame2(b1 * V(x, 1, 1), n1 * V(x, 1, 1)) @ frame2(a0 * V(x, 1, 1), n0 * V(x, 1, 1)).T for n, (a0, b1, n0, n1) in AW.items()}; FM['wA' + s] = G['wA']; FM['wB' + s] = G['wA'].T @ G['wB']; [FM.__setitem__(n + s, G['wB'].T @ G[n]) for n in FN]
def wings(p, k, up=0.0, sweep=0.0, tip=0.0, one=None):
    """k 1 folded .. 0 spread; up: raised (degrees), tip: the hand's share, later; sweep: drawn back"""
    for s in 'LR':
        q = k if one is None or s == one else 1.0
        if up or sweep: p.lift('wA' + s, up); p.swing('wA' + s, -sweep)
        p._put('wA' + s, _part(FM['wA' + s], q));
        if tip: p.lift('wB' + s, tip)
        p._put('wB' + s, _part(FM['wB' + s], q))
        for i, n in enumerate(FN):
            if tip: p.lift(n + s, tip * .8)
            p._put(n + s, _part(FM[n + s], q))
def trail(p, u, turns=1, a=8, down=0.0):
    """the ribbons lie straight behind him whatever the wings do, and run in waves"""
    for s, x in (('L', 1), ('R', -1)):
        G = np.eye(3)
        for n in ('hips', 'spine', 'wA' + s, 'wB' + s, 'w1' + s): G = G @ p.R.get(n, np.eye(3))
        p._put('r1' + s, G.T @ ypr(a * S(u * turns, .1 * x) - down, x * (4 + a * .8 * S(u * turns, .30)), 0)); p._put('r2' + s, ypr(a * 1.7 * S(u * turns, .1 * x - .28) - down * .4, x * a * 1.5 * S(u * turns, .02), 0))
def swan(p, k=1.0): [p.rot(n, a * k) for n, a in zip(NK, (13, -13, -10, 9))]; p.rot('head', 3 * k)
def snake(p, u, a=1.0, turns=1, up=0.0):
    p.wave(NK, u, 2.2 * a, .12, 'yaw', 1.1, turns); p.rot('head', 0, -3.5 * a * S(u * turns, -.42)); p.wave(TN, u, 6.5 * a, .09, 'yaw', 1.06, turns); [p.rot(n, up / NT + 1.6 * a * S(u * turns, -.08 * i)) for i, n in enumerate(TN)]
def idle(u, p):
    k = S(u * 2); lk = key(u, (0, 0), (.08, 0), (.20, 1), (.38, 1), (.50, 0), (1, 0)); ru = bump(u, .56, .68, .86); fl = S((u - .60) * 9) * bump(u, .60, .68, .80); p.move('hips', .012 * S(u), 0, -.008 - .006 * k); p.rot('hips', .3 * k, 0, .7 * S(u)); p.rot('chest', -1.2 * S(u * 2, .05) - 3 * ru); swan(p); snake(p, u, 1.0); [p.rot(n, 1.2 * S(u * 2, .10 + .05 * i) - 1.5 * lk - 2.5 * ru, 8 * lk) for i, n in enumerate(NK)]; p.rot('head', 1.5 * S(u * 2, .3) + 7 * lk + 6 * ru, 10 * lk, -8 * lk); p.rot('jaw', 2 + 2 * k + 6 * ru); wings(p, 1 - .42 * ru, 10 * ru + 1.2 * k + 3 * fl); trail(p, u, 1, 5, 16); [p.rot('fin' + e, 0, x * (-10 * ru - 5 * S(u * 3)), 0) for e, x in (('L', 1), ('R', -1))]; b.legs(p, {'fL': dict(y=-.03 * lk)})
b.clip('idle', 4.6, idle, True)
b.pace('walk', 32, 1.8, .62, lift=(.16, .14), fold=(38, 26), sway=4.0, neck=(4, 0, -3), nod=2, tail=(0, 0), narrow=.05, sink=.03, over=.45, rise=.012, reach=(.0, -.04), also=lambda u, p, s: (swan(p), snake(p, u, 1.5), wings(p, .98, 1.5 * S(u * 2)), trail(p, u, 1, 6, 14)))
b.pace('step', 26, .15, .60, lift=(.14, .12), fold=(38, 28), sway=2.2, neck=(4, 0, -3), nod=2, tail=(0, 0), roll=10, narrow=.05, sink=.03, rise=.010, reach=(.0, -.04), also=lambda u, p, s: (swan(p), snake(p, u, 1.0), wings(p, .98, 1.5 * S(u * 2)), trail(p, u, 1, 6, 14)))      # it turns where it stands
b.go('run_slow', 20, 5.4, .30, lift=(.26, .20), fold=(56, 34), rise=.05, sink=.05, pitch=4, flex=8, neck=(10, 6, -8), tail=(24, 6), narrow=.05, also=lambda u, p, s: ([p.rot(n, 5) for n in ('neck3', 'neck4')], snake(p, u, .9, 1, 14), p.rot('head', -12), wings(p, .74 + .05 * S(u), 12 + 5 * S(u, .1), 0, 3 * S(u, -.1)), trail(p, u, 1, 9, 4)))
def glide(u, p):
    """low over the ground: one long beat of the wings a round, the body going after it like a wave, the claws just off the grass"""
    B = S(u, .25); p.move('hips', 0, 0, .46 + .070 * S(u, -.12)); p.rot('hips', 1.5 * S(u, .05)); p.rot('spine', -1.5 * S(u, .0)); p.rot('chest', -3 + 1.5 * S(u, -.05)); p.rot('neck1', 12 + 2.5 * S(u, .10)); p.rot('neck2', 8 + 2.5 * S(u, .02)); p.rot('neck3', 2 + 2 * S(u, -.06)); p.rot('neck4', -8 + 2 * S(u, -.14)); p.rot('head', -6 - 4 * S(u, -.05)); snake(p, u, .8, 1, 0); p.rot('jaw', 5)
    for i, n in enumerate(TN): p.rot(n, (9, 8, 5, -1, -6, -8, -5, -5)[i] + 4.0 * S(u, -.09 * i - .05), 0)
    wings(p, 0, 4 + 19 * B, 4 - 5 * S(u, .1), 12 * S(u, .10)); trail(p, u, 1, 9); [p.rot('fin' + e, 0, x * 16 + 4 * S(u * 2), 0) for e, x in (('L', -1), ('R', 1))]
    for l in LEGS: k = 3 * S(u, .1 * LEGS.index(l)); a, s = l; F = (-6, 62, 34, 30) if a == 'f' else (46, 26, 20, 28); p.rot(a + 'Up' + s, F[0] + k); p.rot(a + 'Lo' + s, F[1] + k); p.rot(a + 'Ft' + s, F[2]); p.rot(a + 'To' + s, F[3])
b.clip('run', 1.4, glide, True)
b.leap('jump', tuck=(.34, .30), fold=(64, 46), pitch=10, neck=(10, 6, -12), tail=0, also=lambda u, p, s: (swan(p, 1 - bump(u, .02, .4, .98)), snake(p, u, .5), [p.rot(n, -5 * bump(u, .1, .5, .95)) for n in TN[:4]], wings(p, key(u, (0, .8), (.16, .10), (.62, .0), (.86, .35), (1, .74)), key(u, (0, 10), (.14, 46), (.32, -16), (.62, 14), (.86, 34), (1, 12)), 0, key(u, (0, 0), (.20, 16), (.38, -12), (.66, 6), (1, 0))), trail(p, u, 1, 9, 4)))
def greet(u, p):
    """he rises, throws his wings wide with all their stars, and bows"""
    g_ = key(u, (0, 0), (.14, -.12), (.42, 1), (.66, .95), (.88, 0), (1, 0)); c = max(g_, 0); swan(p, 1 - .5 * c); w = key(u, (0, 0), (.12, 0), (.38, 1), (.70, 1), (.96, .0), (1, 0)); bo = bump(u, .74, .88, 1.0); A = 30 * g_; p.move('hips', 0, .06 * c, -.09 * c - .02 * bo); p.rot('hips', -A); p.rot('chest', -6 * g_ + 4 * bo); [p.rot(n, a * c + 7 * bo) for n, a in zip(NK, (4, 2, -4, 8))]; p.rot('head', 22 * c - 6 * bo); p.rot('jaw', 20 * bump(u, .30, .46, .70)); [p.rot(n, (9 if i < 4 else 2) * c, 5 * S(u * 1.5, -.1 * i)) for i, n in enumerate(TN)]; wings(p, 1 - w, 24 * w + 10 * S(u * 3) * w, 0, 8 * S(u * 3, -.12) * w); trail(p, u, 2, 9, 12 * (1 - w)); [p.rot('fin' + e, 0, x * 24 * c, 0) for e, x in (('L', -1), ('R', 1))]
    Sh = b.where(p, 'chest') - b.J['chest']; b.legs(p, {'fL': dict(y=-.16 * c + Sh[1] * .8 * c, z=.74 * c, q=48 * c, r=46 * c, s=.3, k=.2), 'fR': dict(y=-.06 * c + Sh[1] * .8 * c, z=.68 * c, q=60 * c, r=56 * c, s=.3, k=.2), 'hL': dict(y=-.05 * c, s=0), 'hR': dict(y=.08 * c, s=0)})
b.clip('cast', 1.2, greet, False)
deliver(b, 'mount_starwyrm', 17000)
