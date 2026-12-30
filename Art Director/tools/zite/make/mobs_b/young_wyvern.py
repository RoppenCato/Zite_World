"""young_wyvern, the Wyvern Roost: a dragon half grown, all feet and eyes, teal above and copper below; he still wears the broken top of his own egg for a hat, it slips over his eyes, and a bit of the rest sits on his tail. 2.3 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wyvern import *
OUT = args()[0]; TE, TD, TL, CO, CP, PE, PK, VI = '#1fae9f', '#126f8c', '#6fe6c4', '#ff9a56', '#d9623f', '#ffd9a4', '#ff6f8f', '#5a3fb0'
b = Wyvern(dict(hips=(0, .24, 1.06), spine=(0, .02, 1.10), chest=(0, -.22, 1.17), neck1=(0, -.44, 1.30), neck2=(0, -.58, 1.52), neck3=(0, -.63, 1.74), head=(0, -.70, 1.90)),
    [(0, .42, 1.05), (0, .74, .98), (0, 1.05, .88), (0, 1.34, .78), (0, 1.62, .72), (0, 1.88, .72), (0, 2.12, .78)], [(.185, .20, 1.00), (.270, -.13, .66), (.255, .20, .33), (.265, -.02, .070), (.265, -.20, .04)],
    dict(S=(.17, -.20, 1.30), E=(.56, .04, 1.50), W=(1.00, -.26, 1.56), F1=(1.92, -.16, 1.50), M1=(1.50, -.30, 1.60), F2=(1.72, .66, 1.42), M2=(1.42, .16, 1.54), F3=(1.16, 1.06, 1.34), M3=(1.14, .42, 1.48)), 3)
HD = b.J['head']; Z = lambda x, y, z: HD + V(x, y, z); b.bone('jaw', 'head', Z(0, -.03, -.03), Z(0, -.34, -.06), .05); b.pair('ear', 'head', Z(.14, .10, .10), Z(.30, .26, .16), .02); b.bone('shell', 'head', Z(0, -.02, .20), Z(0, -.02, .34), .02); b.pair('lid', 'head', Z(.112, -.110, .118), None); HEAD_ = ('head', 'jaw', 'earL', 'earR', 'shell', 'lidL', 'lidR'); b.poses(); J = b.J; parts = []; add = lambda s, w: parts.append((s, w))
# ---- flesh
f = Field((-.48, -1.0, .0), (.48, 2.3, 2.05), .0205); f.ell((0, -.20, 1.13), (.225, .285, .255)); f.ell((0, .04, 1.04), (.215, .30, .235), .10); f.ell((0, .26, 1.03), (.205, .24, .215), .10); f.chain([(0, -.30, 1.20), J['neck1'], J['neck2'], J['neck3'], HD + V(0, .03, .0)], [.185, .140, .112, .102, .108], .08); f.chain([(0, .30, 1.04), *b.T[:-1], b.T[-1] - V(0, .06, .01)], [.17, .140, .112, .088, .068, .052, .038, .026], .07)
for x in (1, -1): m_ = V(x, 1, 1); L = [q * m_ for q in b.L]; f.ell(b.w.pts['S'] * m_ + V(-.03 * x, .02, -.03), (.115, .155, .115), .06); f.chain([L[0] + V(0, .02, .0), lerp(L[0], L[1], .5) + V(.015 * x, .02, 0), L[1]], [.160, .140, .088], .06); f.chain([L[1], lerp(L[1], L[2], .35) + V(0, .02, 0), L[2]], [.085, .074, .048], .03); f.chain([L[2], L[3] + V(0, .01, .02)], [.047, .052], .02)
body = blob(f, 2500, TE, 1); q, n = body.p, body.normals(); belly = ss(-.25, -.75, n[:, 2] + .40 * n[:, 1] * (q[:, 1] < .1)) * ss(.24, .14, np.abs(q[:, 0])) * ss(.62, .80, q[:, 2]); bars = .5 + .5 * np.sin((q[:, 1] - q[:, 2] * .9) * 44); spots(body, TD, 4, 4.5, .36, .06, ss(-.2, .5, n[:, 2]) * .8); dye(body, TD, ss(.55, .95, n[:, 2]) * .45); dye(body, TL, ss(.3, -.4, n[:, 2]) * (1 - belly) * .35); dye(body, PE, belly * .95); dye(body, CO, belly * ss(.55, .9, bars) * .75); dye(body, CP, ss(.55, .16, q[:, 2]) * (np.abs(q[:, 0]) > .15) * .85); dye(body, CO, ss(1.45, 2.0, q[:, 1]) * .8)
W = b.smooth(body, b.weigh(body, but=('jaw', 'head', 'earL', 'earR', 'shell', *b.wb), tau=.05), 3); hw = ss(HD[2] - .06, HD[2] + .02, q[:, 2]) * (q[:, 1] < -.4); W = W * (1 - hw); W[b.ix('head')] += hw; add(body, W)
# ---- the head: large, short in the snout, all eyes
f = Field(Z(-.30, -.56, -.20), Z(.30, .30, .34), .0125); f.ell(Z(0, .02, .085), (.158, .185, .135)); f.chain([Z(0, -.10, .055), Z(0, -.27, .035), Z(0, -.375, .030)], [.125, .092, .080], .06, flat=.88); f.ell(Z(0, -.385, .062), (.072, .06, .045), .03)
for x in (1, -1): f.ell(Z(.095 * x, .02, .02), (.085, .12, .08), .05); f.limb(Z(.045 * x, -.22, .115), Z(.125 * x, -.03, .190), .028, .040, .03); f.ell(Z(.112 * x, -.112, .118), (.058, .066, .056), .018, cut=True); f.ell(Z(.040 * x, -.425, .080), (.014, .022, .014), .008, cut=True)
f.chain([Z(-.10, -.10, -.045), Z(-.075, -.30, -.040), Z(0, -.42, -.035), Z(.075, -.30, -.040), Z(.10, -.10, -.045)], [.020] * 5, .012, cut=True); hd = blob(f, 1300, TE); q = hd.p - HD; n = hd.normals(); spots(hd, TD, 7, 8, .32, .06, ss(.05, .15, q[:, 2]) * .7); dye(hd, PE, ss(.015, -.04, q[:, 2]) * .85); dye(hd, CO, np.exp(-((q - V(0, -.42, .04)) ** 2).sum(1) / .006) * .7); dye(hd, PK, np.exp(-(((np.abs(q[:, 0]) - .13) / .035) ** 2 + ((q[:, 1] + .19) / .05) ** 2 + ((q[:, 2] - .035) / .03) ** 2)) * .7); add(hd, 'head')
f = Field(Z(-.24, -.50, -.20), Z(.24, .14, .04), .0115); f.chain([Z(0, .0, -.055), Z(0, -.22, -.075), Z(0, -.345, -.068)], [.100, .078, .064], .05, flat=.62); f.halve(2, HD[2] - .036, -1); jw = blob(f, 380, PE); dye(jw, '#d8406f', ss(HD[2] - .050, HD[2] - .040, jw.p[:, 2])); dye(jw, CO, ss(-.25, -.38, jw.p[:, 1] - HD[1]) * ss(-.04, -.07, jw.p[:, 2] - HD[2]) * .6); add(jw, 'jaw'); tg = lock([Z(0, -.06, -.040), Z(0, -.20, -.030), Z(0, -.31, -.034)], [.06, .075, .03], [.022, .024, .012], (0, 0, 1), PK, None, 4, .2, 6); add(tg, 'jaw')
for x in (1, -1):
    c = Z(.112 * x, -.110, .118); add(eye(c, .064, (.42 * x, -1, .02), 'amber', '#fff6d8', .40, 1.6, .25, TD, .12, True, .82), 'head'); l_ = ball((0, 0, 0), .070, TE, 10, 7); l_.f = l_.f[(l_.p[l_.f][:, :, 2] > -.002).all(1)]; l_.n = None; add(at(l_, c, R(0, 0, 22 * x) @ R(-24, 0, 0)), 'lid' + ('L' if x > 0 else 'R'))
    add(horn([Z(.092 * x, .075, .165), Z(.125 * x, .16, .235), Z(.150 * x, .26, .245), Z(.155 * x, .33, .215)], .042, 7, PE, 7, .12, 3), 'head'); [add(horn([Z(sx * x, y, -.030), Z(sx * x * 1.04, y - .006, -.072)], .016, 5, 'white', 2, .1), 'head') for sx, y in ((.052, -.385), (.082, -.27))]
    for j, (a, l, wd) in enumerate(((28, .25, .10), (2, .27, .11), (-26, .20, .09))): e = leaf(l, wd, TE, .06, .25, 4, CO, .5, 0, .010); d = V(math.cos(math.radians(a)) * x * .62, .62, math.sin(math.radians(a))); y = -unit(d); z = unit(np.cross(V(x, 0, 0), V(0, 0, 1)) * -1 + V(.4 * x, -.4, 0)); z = unit(z - y * (z @ y)); add(at(e, Z(.135 * x, .09, .085 - .03 * j), np.stack([np.cross(y, z), y, z], 1)), 'ear' + ('L' if x > 0 else 'R'))
    add(horn([Z(.012 * x, -.435, .085), Z(.014 * x, -.450, .125)], .020, 5, PE, 2, .1), 'head') if x > 0 else None
# ---- the top of his own egg for a hat, broken all round, painted by nobody knows whom; a bit of the rest of it on his tail
def eggshell(r, h, n=22, m_=5, teeth=.055, part=1.0, seed=2, z0=0.0):
    """the cap of an egg: r its half width, h its height, teeth: how deep the broken edge goes; part: how much of the way round; hollow"""
    g = rng(seed); N_ = n + (part < 1); A = np.linspace(0, TAU * part, N_, endpoint=part < 1); tz = np.where(np.arange(N_) % 2, 1, -.55) * g.uniform(.55, 1.1, N_) * teeth; L_ = []
    for k in (1.0, .90):
        p_, f_ = [], []
        for j in range(m_ + 1):
            v = j / m_; z = z0 + (h - z0) * v; q = math.sqrt(max(0, 1 - (max(z, 0) / h) ** 2)) if v < 1 else 0
            for i in range(N_): zz = z + tz[i] * (1 - v) ** 2; p_.append((math.cos(A[i]) * r * q * k, math.sin(A[i]) * r * q * k, zz if k == 1 else zz * .93))
        for j in range(m_):
            for i in range(n): a_, b_ = j * N_ + i, j * N_ + (i + 1) % N_; f_ += [(a_, b_, b_ + N_), (a_, b_ + N_, a_ + N_)]
        L_.append((np.array(p_), np.array(f_)))
    o = paint_(Skin(*L_[0]), '#fff3dc'); i_ = paint_(Skin(L_[1][0], L_[1][1][:, ::-1]), '#c9a2ea'); k_ = N_; rim = Skin(np.concatenate([L_[0][0][:k_], L_[1][0][:k_]]), np.array([t for i in range(n) for t in ((i, k_ + i, k_ + (i + 1) % N_), (i, k_ + (i + 1) % N_, (i + 1) % N_))])); rim = paint_(rim, '#ffffff'); dye(o, '#ffd9b0', ss(.45, .0, o.p[:, 2] / h) * .55); return o, i_, rim
SP = [((.2, -1, .55), .046, PK), ((-.75, -.72, .42), .040, '#4fc3f0'), ((.85, -.55, .62), .036, '#ffc24a'), ((-.25, -.62, 1.35), .038, '#a06be0'), ((-1, .25, .60), .044, PK), ((.55, .75, .60), .046, '#4fc3f0'), ((-.35, 1, .55), .040, '#ffc24a'), ((.45, .1, 1.5), .030, PK)]
EH = .225; o_, i_, rm_ = eggshell(.196, EH, z0=-.030); hat = [o_, i_, rm_] + [q for q in (lay(o_, dot(r_, c_, .95, 9), V(*d_) * .12, d_, lift=.0045, far=.5) for d_, r_, c_ in SP) if q is not None]
[add(at(k, Z(.006, .034, .150), R(-12, 7, 0)), 'shell') for k in hat]
t_ = b.T[-3]; al = unit(b.T[-2] - b.T[-4]); o_, i_, rm_ = eggshell(.115, .20, 14, 4, .040, seed=5, z0=.0); bit = [o_, i_, rm_] + [q for q in (lay(o_, dot(r_, c_, .95, 8), V(*d_) * .06, d_, lift=.0045, far=.4) for d_, r_, c_ in (((0, -1, .5), .028, '#4fc3f0'), ((.9, .4, .5), .026, PK), ((-.8, .5, .7), .024, '#ffc24a'))) if q is not None]
[add(at(k, t_ - al * .055 + V(0, 0, .012), aim(-al)), 'tail%d' % (b.nt - 2)) for k in bit]
# ---- spines down the back, a fan at the tail's end
TR = BVHTree.FromPolygons(body.p.tolist(), body.f.tolist()); LN = [HD + V(0, .12, .02), J['neck3'], J['neck2'], J['neck1'], J['chest'], J['spine'], J['hips'], *b.T]; BN = ['neck3', 'neck3', 'neck2', 'neck1', 'chest', 'spine', 'hips'] + ['tail%d' % (i + 1) for i in range(b.nt)]
def skinpt(c, d): h_ = TR.ray_cast(Vec(c + d * .6), Vec(-d), .62); return np.array(h_[0]) if h_[0] is not None else c + d * .1
Ls = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(LN), axis=0), axis=1))])
for i, t in enumerate(np.linspace(.03, .93, 17)):
    d_ = t * Ls[-1]; k = min(len(LN) - 2, int(np.searchsorted(Ls, d_, 'right') - 1)); u = (d_ - Ls[k]) / (Ls[k + 1] - Ls[k]); c = lerp(LN[k], LN[k + 1], u); al = unit(LN[k + 1] - LN[k]); up_ = unit(V(0, .15, 1) - al * (V(0, .15, 1) @ al)); h_ = .125 * (1 - .55 * t) * (1.15 if i % 2 else .85); o = skinpt(c, up_); s = leaf(h_ * 1.5, h_ * .95, CO, .20, .20, 3, PK, .30, 0, .012); y = -unit(up_ + al * .75); z = unit(np.cross(y, V(1, 0, 0))); add(at(s, o - up_ * .02, np.stack([V(1, 0, 0), y, z], 1) @ R(0, 90, 0)), BN[k])
e = b.T[-1]; [add(at(leaf(.34 if a == 0 else .26, .15, TE, .0, .12, 5, CO, .55, 0, .010), e - V(0, .09, .02), R(12, 0, 180 + a)), 'tail%d' % b.nt) for a in (0, 38, -38)]
# ---- wings: teal arms, the skin like copper with the sun behind it
def paint(s): dye(s, CP, 1); dye(s, CO, ss(.15, .85, s.u) * .9); dye(s, '#ffc65a', ss(.72, 1.0, s.u) * .8); dye(s, PK, ss(.55, .05, s.u) * ss(.8, .3, s.rib) * .55); dye(s, TE, ss(.80, 1.0, s.rib) * ss(.9, .3, s.u) * .8); s.a[:] = .86
parts += b.sheets(V(.13, .22, 1.16), .62, nu=6, nv=4, paint=paint); parts += b.ribs(TE, .036, CO, 7, PE)
# ---- feet far too large for him
for x, s in ((1, 'L'), (-1, 'R')):
    o = b.head['to' + s]; f = Field(o - V(.19, .34, .09), o + V(.19, .20, .15), .0125); f.ell(o + V(0, .0, .018), (.085, .095, .068)); C_ = []
    for a in (-26, 0, 26): d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); e = o + d * .20 - V(0, 0, .016); f.chain([o + d * .05, o + d * .13 + V(0, 0, .018), e], [.055, .050, .046], .025); C_.append((e, d))
    f.halve(2, .004, 1); ft = blob(f, 330, CP); dye(ft, CO, ss(.02, .12, ft.p[:, 2]) * .6); add(ft, b.share(ft, {'to' + s: ss(.03, -.03, ft.p[:, 1] - o[1]) + 1e-6, 'ft' + s: ss(-.03, .03, ft.p[:, 1] - o[1])})); [add(horn([e - d * .01 + V(0, 0, .012), e + d * .05 + V(0, 0, .016), e + d * .090 - V(0, 0, .030)], .026, 6, PE, 4), 'to' + s) for e, d in C_]; k_ = o + V(0, .09, -.005); add(horn([k_, k_ + V(0, .05, .02), k_ + V(0, .09, -.03)], .026, 6, PE, 4), 'ft' + s)
KH = 1.30      # all head: he has not grown into it
for n_ in HEAD_[1:]: b.head[n_] = HD + (b.head[n_] - HD) * KH
def big(k): k.p = HD + (k.p - HD) * KH; k.n = None
for k_, w_ in parts:
    if isinstance(w_, str) and w_ in HEAD_: big(k_)
cost(parts, 8); b.one(parts, reach=.17, rays=14); b.marks['mouth'] = ('head', tuple(Z(0, -.57, -.04)))
# ================================================================ movements
def lids(p, a): p.rot('lidL', 74 * a); p.rot('lidR', 74 * a)
def ears(p, u, k=5, up=0): [p.lift('ear' + s, up + k * S_(u, .1 if s == 'L' else .25)) for s in 'LR']
def idle(u, p):
    """he shifts from foot to foot; the shell slips over his eyes; he tosses his head, it flies up and comes down where it belongs"""
    a = S_(u); sl = key(u, (0, 0), (.36, 0), (.46, 1), (.585, 1), (.63, 0), (1, 0)); to = key(u, (0, 0), (.56, 0), (.600, 1), (.68, 0), (1, 0)); hop = key(u, (0, 0), (.595, 0), (.655, 1), (.72, 0), (.745, .12), (.77, 0), (1, 0)); lk = bump(u, .08, .16, .30)
    p.move('hips', .035 * a, 0, -.02 + .012 * S_(u * 2)); p.rot('hips', 1.0 * S_(u * 2), 0, -2.5 * a); p.rot('chest', -1.6 * S_(u * 2, .08)); b.necks(p, 3 * S_(u, .1) + 5 * sl, -4 * S_(u, .16), 3 * S_(u, .22) - 6 * to, 2 * S_(u, .3) + 14 * sl - 30 * to, 40 * lk - 10 * sl, 10 * lk + 8 * sl); p.rot('shell', 34 * sl, 0, 5 * sl); p.move('shell', 0, -.045 * sl, .05 * sl * 0 + .20 * hop); p.rot('shell', -40 * bump(u, .60, .65, .72)); p.rot('jaw', 2 + 12 * bump(u, .47, .52, .60) + 2 * S_(u * 2)); b.tails(p, u, 9, 6); r = bump(u, .74, .80, .93); b.wings(p, {'fold': 1 - .4 * r, 'half': .4 * r}, flap=2 * S_(u * 2, .1) + 7 * r * S_(u * 12)); ears(p, u * 2, 6, -14 * sl); lids(p, bump(u, .28, .30, .32) + .9 * bump(u, .44, .47, .50) + bump(u, .86, .88, .90)); b.feet(p)
b.clip('idle', 4.6, idle)
def going(k, wing, flap, jaw=4, low=0.0, lean=0.0, neck=0.0):
    def f(u, p, s): p.move('hips', .025 * k * S_(u, .25), 0, -low); p.rot('hips', lean, 0, 3 * k * S_(u, .25)); p.rot('chest', 0, 4 * k * S_(u)); b.necks(p, neck + 5 * k * S_(u * 2, .30), neck * .6 - 4 * k * S_(u * 2, .22), 0, -neck * 1.4 - lean + 2 * S_(u * 2, .2), -4 * k * S_(u)); p.rot('jaw', jaw + 2 * S_(u * 2)); b.tails(p, u, 7 * k, 8); b.wings(p, wing, flap=flap * S_(u * 2, .1)); ears(p, u * 2, 6, -6 * k); p.rot('shell', 4 * k * S_(u * 2, .3)); p.move('shell', 0, 0, .014 * k * (1 + S_(u * 2, .15)))
    return f
b.gait('walk', .97, .66, .60, .16, .022, going(1, {'fold': .92, 'half': .08}, 3, low=.03)); b.gait('run', .60, 1.35, .40, .26, .045, going(1.5, {'fold': .40, 'half': .60}, 12, 12, .06, 7, 16), 42, -20)
def bite(u, p):
    g = key(u, (0, 0), (.28, 1), (.37, .9), (.455, 0), (1, 0)); d = key(u, (0, 0), (.34, 0), (.455, 1), (.56, .92), (1, 0)); p.move('hips', 0, .10 * g - .26 * d, -.07 * g - .07 * d); p.rot('hips', -7 * g + 11 * d); p.rot('chest', -5 * g + 7 * d); b.necks(p, -24 * g + 34 * d, -20 * g + 26 * d, 4 * g + 6 * d, 30 * g - 46 * d, 0, 14 * bump(u, .40, .50, .72)); p.rot('jaw', 34 * key(u, (0, 0), (.24, .5), (.42, 1), (.465, .05), (1, 0)) + 2); b.tails(p, u, 6, 10 * g + 14 * d); m = max(g, d); b.wings(p, {'fold': 1 - .7 * m, 'half': .7 * m}, flap=16 * g - 8 * d); ears(p, u, 3, -20 * m); p.move('shell', 0, .03 * d, .10 * bump(u, .44, .54, .66)); p.rot('shell', -14 * d); b.feet(p, {'L': (0, -.24 * d, .10 * bump(u, .32, .40, .46), 0), 'R': (0, .0, 0, 26 * d)})
b.clip('attack', 1.0, bite, False)
def kick(u, p):
    """a jump with a beat of the wings, both feet first, as a cock fights"""
    c = bump(u, .0, .20, .33); h = key(u, (0, 0), (.24, 0), (.42, 1), (.52, .75), (.66, 0), (1, 0)); d = key(u, (0, 0), (.30, 0), (.455, 1), (.54, .9), (.68, 0), (1, 0)); l = bump(u, .62, .70, .88); p.move('hips', 0, -.16 * d + .04 * c, -.17 * c + .58 * h - .12 * l); p.rot('hips', 8 * c - 34 * d + 5 * l); p.rot('chest', -4 * d); b.necks(p, 8 * c + 6 * d, 6 * d, 4 * d, -10 * c + 14 * d, 0, 0); p.rot('jaw', 8 + 24 * d); b.tails(p, u, 5, -18 * d + 12 * c); w = max(c * .8, h, d); b.wings(p, {'fold': max(0, 1 - w), 'half': w * (1 - d) + 1e-3, 'down': w * d}, flap=30 * c - 6 * d); ears(p, u, 3, -20 * d); p.move('shell', 0, 0, .12 * bump(u, .46, .60, .74)); q = V(0, -.62 * d, 0); b.feet(p, {'L': (0, -.66 * d, .66 * h + .26 * d, -46 * d + 20 * h * (1 - d)), 'R': (0, -.46 * d, .62 * h + .12 * d, -40 * d + 20 * h * (1 - d))})
b.clip('attack2', 1.27, kick, False)
def roar(u, p): g = 1 + .06 * S_(u * 2); t = S_(u * 12); p.move('hips', 0, .02, -.06); p.rot('hips', -9 * g); p.rot('chest', -7 * g); b.necks(p, -10 * g, -8 * g, -8, -12 * g + 1.5 * t, 10 * S_(u), 4 * S_(u, .2)); p.rot('jaw', 36 + 2 * t); b.tails(p, u * 2, 6, 16); b.wings(p, {'mantle': .9, 'fold': .1}, flap=6 * S_(u * 2) + 1.5 * t); ears(p, u * 2, 8, 16); lids(p, .35); p.rot('shell', 2 * t - 6); b.feet(p)
b.clip('cast', 1.6, roar)
A, E_ = .45, .84
def breath(u, p):
    """drawn in till his cheeks are full (0.45: it comes), then out over the ground from his right to his left"""
    g = key(u, (0, 0), (A * .78, 1), (A * .92, 1), (A + .02, 0), (1, 0)); d = key(u, (0, 0), (A * .92, 0), (A + .04, 1), (E_, 1), (E_ + .10, 0), (1, 0)); y = 26 * key(u, (0, 0), (A * .7, -.8), (A, -1), (E_, 1), (1, 0)); t = S_(u * 26) * d; p.move('hips', 0, .09 * g - .06 * d, -.05 * g - .08 * d); p.rot('hips', -10 * g + 5 * d, y * .1); p.rot('chest', -9 * g + 6 * d, y * .15); b.necks(p, -20 * g + 22 * d, -16 * g + 20 * d, -2 * g + 8 * d, 22 * g - 26 * d + t, y * 1.8); p.rot('jaw', 5 + 34 * d + 1.5 * t); b.tails(p, u * 2, 6, 14 * d + 8 * g); m = max(g, d); b.wings(p, {'fold': 1 - m, 'mantle': m}, flap=10 * g + 2 * t); ears(p, u * 3, 5, 14 * m); lids(p, .6 * bump(u, .1, A * .8, A)); p.rot('shell', -10 * d + 2 * t); b.feet(p, {'L': (0, -.10 * d, 0, 0), 'R': (0, .06 * d, 0, 10 * d)})
b.clip('breath', 3.0, breath, False)
def fly(u, p): b.wings(p, {'spread': 1 - .42 * max(0, S_(u, .02)), 'tuck': .42 * max(0, S_(u, .02)) + 1e-3}, flap=6 + 36 * S_(u, .25), tip=-.45 * S_(u, .02)); p.move('hips', 0, 0, .5 - .07 * S_(u, -.02)); p.rot('hips', 3 * S_(u, .2)); b.necks(p, 20, 18, 6, -36); p.rot('jaw', 6); b.tails(p, u, 4, -8, pitch=4); ears(p, u, 4, -10); [(p.rot('th' + s, 78), p.rot('sh' + s, -20), p.rot('ft' + s, 48), p.rot('to' + s, 30)) for s in 'LR']
b.clip('fly', .90, fly)
def hit(u, p): g = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); p.move('hips', .03 * g, .09 * g, -.07 * g); p.rot('hips', -6 * g, 7 * g); p.rot('chest', -5 * g, -8 * g, 5 * g); b.necks(p, -14 * g, -12 * g, 6 * g, 14 * g, -40 * g, 14 * g); p.rot('jaw', 24 * g); b.tails(p, u, 5, 20 * g); b.wings(p, {'fold': 1 - .5 * g, 'half': .5 * g}, flap=14 * g); ears(p, u, 2, -26 * g); lids(p, g); p.move('shell', 0, 0, .12 * bump(u, .1, .4, .8)); b.feet(p, {'L': (0, 0, 0, 0), 'R': (0, .12 * g, .05 * bump(u, 0, .12, .24), 0)})
b.clip('hit', .55, hit, False)
def death(u, p):
    """his legs go from under him; he sinks on his breast, the neck along the ground; the shell rolls off last"""
    r = bump(u, 0, .14, .34); a = key(u, (0, 0), (.12, 0), (.42, .92), (.48, .86), (.56, 1), (1, 1)); n = key(u, (0, 0), (.22, 0), (.58, 1.05), (.64, .96), (.70, 1), (1, 1)); w = key(u, (0, 0), (.62, 0), (.86, 1), (1, 1)); drop = 1.06 - .22; p.move('hips', .05 * a, -.04 * a, -drop * a); p.rot('hips', -9 * r + 5 * a, 8 * a, 9 * a); p.rot('chest', -8 * r + 4 * a, 8 * a, -2 * a); b.necks(p, -16 * r + 62 * n, -16 * r + 40 * n, 4 * n, 10 * r - 88 * n, 50 * n, 22 * n); p.rot('jaw', 26 * r + 9 * n); b.tails(p, u, 6 * (1 - a), -6 * a, side=60 * a); v = max(0, 1 - a)
    b.w.pose(p, {'fold': v + 1e-3, 'down': a}, flap=20 * r - 2 * a, only=1); b.w.pose(p, {'fold': v + .35 * a + 1e-3, 'half': .25 * a, 'down': .40 * a}, flap=14 * r - 8 * a, only=-1); lids(p, max(.8 * r, n)); ears(p, u, 2 * (1 - a), -24 * a); p.rot('shell', 30 * w, 0, 96 * w); p.move('shell', .30 * w, -.05 * w, -.02 * w + .10 * bump(u, .60, .72, .86)); b.feet(p, {'L': (.20 * a, -.16 * a, 0, 0), 'R': (-.20 * a, .06 * a, 0, 30 * a)})
b.clip('death', 2.3, death, False); b.ground('death', 'hips', .0, only=lambda u: u > .30, both=False); b.save(OUT)
