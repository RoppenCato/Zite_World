"""sea_serpent: long and splendid, and it knows. A neck three metres out of the ground, behind it the loops of the rest of it sliding round and round through the earth as if that were water; a coral fin with sun-yellow rays all the way down, a crown of ribbons, a pearl on the brow."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coast import *
OUT = args()[0]; DP, TQ, AQ, LT, BE, BE2, RAY = '#0f5fa0', '#12b5b9', '#25dcc8', '#a8ffe2', '#fff0b8', '#ffc65a', '#ffd84a'
NP = [V(0, .10, -.45), V(0, .20, .08), V(0, .46, .55), V(0, .70, 1.02), V(0, .72, 1.52), V(0, .48, 1.98), V(0, .16, 2.34), V(0, -.12, 2.66)]; NN = 7; HD = V(0, -.24, 2.76); NR = [.33, .32, .30, .275, .240, .210, .185, .170]; HK = 1.30
HB = lambda x, y, z: HD + V(x, y, z) * HK
REST = [math.degrees(math.atan2(-(b - a)[1], (b - a)[2])) for a, b in zip(NP, NP[1:])]      # how far each piece of the neck leans forward as it is made
B = {'root': (None, (0, 0, 0))}
for i in range(NN): B['n%d' % i] = ('root' if i == 0 else 'n%d' % (i - 1), NP[i], NP[i + 1], NR[i])
B['head'] = ('n%d' % (NN - 1), NP[NN], HB(0, -.6, -.03), .15); B['jaw'] = ('head', HB(0, -.10, -.075), HB(0, -.55, -.14), .05); B['cr0'] = ('head', HB(0, .02, .15), HB(0, .30, .55), .02); B['cr1'] = ('cr0', HB(0, .30, .55), HB(0, .75, .60), .02)
RG = {'ra': (V(.62, 1.02, -.06), .66, .235, 30, 1.0), 'rb': (V(-.60, 1.35, -.10), .50, .175, -28, -1.0)}      # the loops: middle, half width, how thick, which way they stand
for n, (c, *_ ) in RG.items(): B[n] = ('root', c, None, .05)
TL = [V(.18, 1.95, -.30), V(.20, 2.02, .22), V(.12, 1.98, .66), V(.0, 1.80, .98), V(-.04, 1.55, 1.10)]
for i in range(4): B['t%d' % i] = ('root' if i == 0 else 't%d' % (i - 1), TL[i], TL[i + 1], .10)
r = Rig(B)
r.pair('ear', 'head', HB(.13, .06, .03), HB(.42, .22, .12), .03); r.pair('wh', 'head', HB(.075, -.56, .0), HB(.30, -.70, -.25), .015); r.pair('wj', 'wh', HB(.30, -.70, -.25), HB(.42, -.40, -.75), .015); r.pair('fl', 't3', TL[4], TL[4] + V(.45, -.25, .1), .03)
L = []; add = lambda s, w: L.append((s, r.share(s, w) if isinstance(w, dict) else w)); Xx = V(1, 0, 0)
CN = np.array([spline(np.array(NP), t) for t in np.linspace(0, 1, 97)]); DN = unit(np.gradient(CN, axis=0)); FW = unit(np.cross(DN, Xx)); FW = np.where((FW[:, 1:2] > 0), -FW, FW)      # what lies before the neck: its belly
def nw(t):
    """weights of the neck by the part of its length"""
    q = np.asarray(t) * NN - .5; W = {}; [W.__setitem__('n%d' % i, np.clip(1 - np.abs(np.clip(q, 0, NN - 1) - i), 0, 1)) for i in range(NN)]; h = ss(.93, 1.0, np.asarray(t)); W = {k: v * (1 - h) for k, v in W.items()}; W['head'] = h + 1e-6; return W
def skin_(s, u, fr, k=1.0):
    """the colours of the hide: u how far along in metres, fr -1 (back) .. 1 (belly)"""
    a = np.arccos(np.clip(fr, -1, 1)); dye(s, DP, ss(-.35, -.95, fr) * .9); dye(s, AQ, ss(-.3, .2, fr) * .65); sc = np.sin(u * 40 / k + 2.4 * np.abs(np.sin(a * 5))); dye(s, LT, ss(.55, .95, sc) * ss(.25, .05, fr) * ss(-.95, -.6, fr) * .7); dye(s, '#0c7f9c', ss(-.55, -.95, sc) * ss(.25, .05, fr) * .55)
    be = ss(.40, .52, fr); dye(s, BE, be); dye(s, BE2, be * ss(.3, .85, np.sin(u * 42 / k)) * .85); glow(s, '#fff6b0', .35, np.exp(-((fr - .22) / .055) ** 2) * ss(.55, .85, np.sin(u * 14 / k)))
T_ = np.linspace(0, 1, 34); nk = pipe([CN[int(t * 96)] for t in T_], np.interp(T_, np.linspace(0, 1, len(NR)), NR) * (1 + .018 * np.cos(np.arange(34) * math.pi)), 14, 33, TQ, ends=(None, 'round')); j = ((nk.p[:, None] - CN[None]) ** 2).sum(2).argmin(1); q = nk.p - CN[j]; fr = (unit(q) * FW[j]).sum(1); skin_(nk, j / 96 * 3.6, fr); add(nk, r.share(nk, nw(j / 96)))
def fin(C_, up, hs, w, n_ray=9, jag=.35, cols=(CORAL, '#ff8a3a', RAY), lean=.35, sub=3, close=False):
    """a fin along a line: rays that stand out of it, a skin between them that hangs a little lower; hs: how high (a function of 0..1)"""
    C_ = np.asarray(C_, float); m_ = n_ray * sub + 1; net = []; D = unit(np.gradient(C_, axis=0))
    for i in range(m_):
        t = i / (m_ - 1); k = int(round(t * (len(C_) - 1))); h = hs(t) * (1.0 if i % sub == 0 else 1 - jag); u_ = unit(up[k] + D[k] * lean); net.append([C_[k] + u_ * h * v - D[k] * h * .25 * v * v for v in (0, .35, .70, 1.0)])
    s = cloth(np.array(net), cols[0], .012); t = np.tile(np.array([0, .35, .70, 1.0]), len(s.p) // 4 + 1)[:len(s.p)]; k = ((s.p[:, None] - C_[None]) ** 2).sum(2).argmin(1); d = np.linalg.norm(s.p - C_[k], axis=1); h = np.array([hs(x / (len(C_) - 1)) for x in k]) + 1e-3; v = np.clip(d / h, 0, 1); dye(s, cols[1], ss(.35, .7, v)); dye(s, cols[2], ss(.68, 1.0, v)); s.a = 1 - .25 * ss(.4, .9, v); s.far = k; add(s, w(s))
    ry_ = [];
    for i in range(0, m_, sub): t = i / (m_ - 1); k = int(round(t * (len(C_) - 1))); h = hs(t) * 1.10; u_ = unit(up[k] + D[k] * lean); q = lock([C_[k] - u_ * .02, C_[k] + u_ * h * .5, C_[k] + u_ * h - D[k] * h * .26], [.018, .014, .003], [.016, .012, .002], D[k], '#e0324a', RAY, 3, .2, 5); q.far = np.full(len(q.p), k); add(q, w(q))
fin(CN[26:95] - FW[26:95] * np.interp(np.linspace(.27, .98, 69), np.linspace(0, 1, 8), NR)[:, None] * .93, -FW[26:95], lambda t: .10 + .32 * math.sin(math.pi * min(1, .12 + .88 * t) ** .9) ** .8, lambda s: r.share(s, nw((s.far + 26) / 96)), 10, .30)
# ---- the loops: whole rings, half of them in the ground, that turn and turn
for n, (c, R_, w_, yaw, _) in RG.items():
    M = rz(yaw); A = np.linspace(0, TAU, 61); C_ = np.array([c + M @ V(0, math.cos(a) * R_, math.sin(a) * R_) for a in A]); ot = np.array([M @ V(0, math.cos(a), math.sin(a)) for a in A]); m_, k_ = 32, 12; P = np.array([[c + M @ (V(0, math.cos(a), math.sin(a)) * (R_ + math.cos(b) * w_ * (1 + .018 * math.cos(i * math.pi))) + V(math.sin(b) * w_ * .94, 0, 0)) for b in np.arange(k_) / k_ * TAU] for i, a in enumerate(np.arange(m_) / m_ * TAU)]); f = []
    for i in range(m_):
        for b in range(k_): a0, a1 = i * k_ + b, i * k_ + (b + 1) % k_; b0, b1 = ((i + 1) % m_) * k_ + b, ((i + 1) % m_) * k_ + (b + 1) % k_; f += [(a0, a1, b1), (a0, b1, b0)]
    s = Skin(P.reshape(-1, 3), np.array(f)); s = paint_(s, TQ); s.n = None; nn = s.normals(); cen = np.repeat(np.array([c + M @ V(0, math.cos(a) * R_, math.sin(a) * R_) for a in np.arange(m_) / m_ * TAU]), k_, 0)
    if (nn * (s.p - cen)).sum() < 0: s.f = s.f[:, ::-1]; s.n = None
    q = (s.p - c) @ M; an = np.arctan2(q[:, 2], q[:, 1]); rad = np.hypot(q[:, 1], q[:, 2]) - R_; fr = -np.clip(rad / w_, -1, 1); nt = round(R_ * TAU * 42 / TAU); u = an * R_ * (nt / (42 * R_)); skin_(s, u, fr); add(s, n); g = rng(3)
    fin(C_ + ot * w_ * .93, ot, lambda t, w_=w_: w_ * (1.05 + .22 * math.sin(t * TAU * 4)), lambda s, n=n: n, 16 if n == 'ra' else 13, .30, sub=2)
# ---- the tail, and its fan
CT = np.array([spline(np.array(TL), t) for t in np.linspace(0, 1, 41)]); tp = pipe([CT[i] for i in range(0, 41, 4)], np.linspace(.135, .040, 11), 10, 14, TQ, ends=(None, 'round')); j = ((tp.p[:, None] - CT[None]) ** 2).sum(2).argmin(1); DT = unit(np.gradient(CT, axis=0)); FT = unit(np.cross(DT, Xx)); FT = FT * np.sign((FT @ V(0, -1, -1)))[:, None]; q = tp.p - CT[j]; skin_(tp, j / 40 * 1.9, (unit(q) * FT[j]).sum(1), .8)
def tw(j): t = np.asarray(j) / 40 * 4 - .5; return {'t%d' % i: np.clip(1 - np.abs(np.clip(t, 0, 3) - i), 0, 1) + 1e-9 for i in range(4)}
add(tp, r.share(tp, tw(j)))
def fan(O, D, U, n_, l, spread, w, cols=(CORAL, '#ff9a3a', RAY), cup=.25, sub=2, jag=.22, a0=0.0):
    """rays from one place with a skin between them: an ear, a tail's fluke"""
    D, U = unit(np.asarray(D, float)), np.asarray(U, float); U = unit(U - D * (U @ D)); N_ = np.cross(D, U); m_ = (n_ - 1) * sub + 1; net = []; ends = []
    for i in range(m_):
        t = i / (m_ - 1) * 2 - 1; a = math.radians(a0 + spread * t); d = D * math.cos(a) + U * math.sin(a); h = l * (1 - .30 * abs(t) ** 1.6) * (1 if i % sub == 0 else 1 - jag); net.append([O + d * h * v + N_ * cup * h * v * v for v in (.04, .36, .70, 1.0)]); i % sub == 0 and ends.append(net[-1])
    s = cloth(np.array(net), cols[0], .012); v = np.clip(np.linalg.norm(s.p - O, axis=1) / l, 0, 1); dye(s, cols[1], ss(.35, .65, v)); dye(s, cols[2], ss(.62, .95, v)); s.a = 1 - .25 * ss(.4, .9, v); add(s, w)
    for e in ends: add(lock([e[0], e[1] * .5 + e[2] * .5, O + (e[3] - O) * 1.10], [.018, .013, .002], [.016, .011, .002], N_, '#e0324a', RAY, 3, .2, 5), w)
for x, c in ((1, 'L'), (-1, 'R')): fan(TL[4] + V(.01 * x, 0, 0), V(.85 * x, -.55, .20), V(0, -.8, -.5), 5, .56, 40, 'fl' + c, cup=.18 * x)
# ---- the head
f = Field(HD + V(-.30, -.92, -.30), HD + V(.30, .30, .30), .0115); f.ell(HD, (.155, .200, .150)); f.chain([HD + V(0, -.08, .0), HD + V(0, -.34, -.005), HD + V(0, -.60, .0), HD + V(0, -.70, -.005)], [.128, .098, .088, .062], .05); f.ell(HD + V(0, .14, -.06), (.155, .16, .15), .06)
for x in (1, -1): f.chain([HD + V(.075 * x, -.42, .055), HD + V(.105 * x, -.20, .115), HD + V(.125 * x, .02, .115), HD + V(.13 * x, .16, .06)], [.016, .034, .042, .020], .025); f.ell(HD + V(.052 * x, -.645, .050), (.040, .050, .038), .02); f.ell(HD + V(.150 * x, -.13, .040), (.060, .055, .050), .02, cut=True)
f.box(HD + V(0, -.52, -.105), (.20, .44, .050), rd=.01, k=.02, cut=True)
he = blob(f, 1250, TQ, 1); q = he.p - HD; n = he.normals(); dye(he, DP, ss(.3, .9, n[:, 2]) * ss(-.02, .06, q[:, 2]) * .75); dye(he, LT, ss(.02, -.05, q[:, 2]) * .55); dye(he, '#ff7f8e', ss(-.55, -.9, n[:, 2]) * ss(-.02, -.05, q[:, 2]) * ss(.08, -.02, q[:, 1])); dye(he, BE, ss(-.10, -.16, q[:, 2]) * ss(.0, .1, q[:, 1])); sc = np.sin(q[:, 1] * 44) * np.sin(q[:, 0] * 44); dye(he, AQ, ss(.45, .8, sc) * ss(-.30, -.10, q[:, 1]) * ss(.0, .06, q[:, 2]) * .6); dye(he, '#0b3f78', np.exp(-((np.abs(q[:, 0]) - .050) ** 2 + (q[:, 1] + .690) ** 2 + (q[:, 2] - .062) ** 2) / .00030)); add(he, 'head')
f = Field(HD + V(-.2, -.80, -.30), HD + V(.2, .12, .02), .0115); f.chain([HD + V(0, .0, -.115), HD + V(0, -.30, -.120), HD + V(0, -.60, -.105)], [.100, .080, .066], .04, flat=1.15); f.box(HD + V(0, -.42, -.030), (.13, .30, .040), rd=.02, k=.02, cut=True); ja = blob(f, 460, AQ, 1); q = ja.p - HD; dye(ja, BE, ss(-.13, -.17, q[:, 2])); dye(ja, '#ff6f86', ss(.4, .8, ja.normals()[:, 2]) * ss(-.62, -.56, q[:, 1])); add(ja, 'jaw'); to = lock([HD + V(0, -.10, -.075), HD + V(0, -.34, -.072), HD + V(0, -.52, -.052), HD + V(0, -.60, -.030)], [.045, .050, .040, .008], [.014, .014, .012, .004], (0, 0, 1), '#ff4f7a', '#ff8aa0', 5); add(to, 'jaw')
for x, c in ((1, 'L'), (-1, 'R')):
    te = [horn([HD + V(xx * x, y, -.052), HD + V(xx * x, y - .006, -.052 - l * .6), HD + V(xx * x, y + .004, -.052 - l)], .015, 5, '#fffbe8', 3) for xx, y, l in ((.076, -.36, .045), (.074, -.45, .055), (.066, -.54, .070), (.050, -.63, .085))]; add(fuse(te), 'head'); add(fuse([horn([HD + V(xx * x, y, -.080), HD + V(xx * x, y - .004, -.080 + l)], .013, 5, '#fffbe8', 2) for xx, y, l in ((.072, -.41, .045), (.068, -.50, .055), (.050, -.60, .065))]), 'jaw')
    e = eye(HD + V(.128 * x, -.150, .050), .062, (.80 * x, -.62, .05), '#ffb81e', '#fff6dc', .44, 1.45, .30, None, 0, True, .86); add(e, 'head'); b = lock([HD + V(.066 * x, -.33, .080), HD + V(.128 * x, -.215, .125), HD + V(.190 * x, -.08, .150), HD + V(.225 * x, .08, .185)], [.012, .030, .028, .003], [.012, .022, .018, .003], (0, 0, 1), CORAL, RAY, 6, sides=6); add(b, 'head')
    fan(HD + V(.115 * x, .07, .02), V(.80 * x, .55, .22), V(0, .35, 1), 6, .44, 52, 'ear' + c, cup=-.10 * x); fan(HD + V(.125 * x, .10, -.05), V(.65 * x, .70, -.45), V(0, .55, .6), 4, .27, 34, 'ear' + c, (AQ, LT, BE), cup=-.10 * x)
    P = [HD + V(.070 * x, -.60, .01), HD + V(.20 * x, -.72, .00), HD + V(.31 * x, -.70, -.22), HD + V(.36 * x, -.56, -.48), HD + V(.44 * x, -.42, -.70), HD + V(.40 * x, -.32, -.90)]; s = lock(P, [.024, .020, .016, .013, .018, .003], [.022, .018, .014, .011, .008, .002], (0, 0, 1), CORAL, RAY, 11, sides=6); d = ss(-.12, -.36, s.p[:, 2] - HD[2]); s.headed = 1; add(s, {'wh' + c: 1 - d, 'wj' + c: d})
pe = ball(HD + V(0, -.135, .150), (.052, .058, .050), '#fdf4ff', 11, 8); dye(pe, '#ffc4e8', ss(.2, -.9, pe.normals()[:, 2]) * .7); pe.a[:] = .35; add(pe, 'head'); add(at(metal(hollow(turn([(.046, -.010), (.062, -.004), (.062, .010), (.046, .014)], 12, 'gold'), .6), 'gold'), HD + V(0, -.130, .128), (14, 0, 0)), 'head')
for i, (dx, l, y) in enumerate(((0, 1.05, -.03), (.055, .92, .02), (-.055, .92, .02), (.085, .72, .07), (-.085, .72, .07))):
    q = HD + V(dx, y, .145 - .02 * (i > 2)); P = [q, q + V(dx * 1.0, .02, .20 * l), q + V(dx * 2.4, .20 * l, .44 * l), q + V(dx * 3.6, .48 * l, .52 * l), q + V(dx * 4.4, .74 * l, .42 * l), q + V(dx * 4.6, .92 * l, .30 * l)]; s = lock(P, [.024, .020, .018, .018, .050, .004], [.020, .014, .011, .010, .012, .002], (0, -.4, 1), CORAL, RAY, 11, sides=5); d = ss(.16, .46, s.p[:, 1] - HD[1]); up_ = ss(.0, .05, s.p[:, 2] - q[2]) + 1e-3; s.headed = 1; add(s, {'cr0': (1 - d), 'cr1': d})
r.marks['mouth'] = ('head', tuple(HB(0, -.60, -.05)))
# foam where it leaves the ground
g = rng(12)
for (cx, cy, R_, n_) in ((0, .19, .40, 9), (.62 + math.sin(math.radians(-30)) * .60, 1.02 + math.cos(math.radians(30)) * .60, .30, 6), (.62 - math.sin(math.radians(-30)) * .60, 1.02 - math.cos(math.radians(30)) * .60, .30, 6), (.18, 1.98, .20, 5)): s = fuse([ball((cx + math.cos(a) * R_, cy + math.sin(a) * R_, .02), np.array([1, 1, .75]) * g.uniform(.055, .095), FOAM, 6, 4) for a in np.arange(n_) / n_ * TAU]); dye(s, '#8fe8f0', ss(.2, -.6, s.normals()[:, 2]) * .8); add(s, 'root')
HP = {'head', 'jaw', 'cr0', 'cr1', 'earL', 'earR', 'whL', 'whR', 'wjL', 'wjR'}
for s, w in L:
    if (isinstance(w, str) and w in HP) or getattr(s, 'headed', 0): s.p = HD + (s.p - HD) * HK; s.n = None
r.one(L, reach=.16, sun=.36, low=.32, ground=None)
# ---------------------------------------------------------------- movements
RS = tuple(REST); G0 = dict(at=(0, 0, 0), a=RS, y=(0,) * 7, b=(0,) * 7, hp=0, hd=(0, 0, 0), jaw=0, ear=0, cr=0, wh=0, w=1, ring=0, sink=0, tail=0)
def poise(p, d, u, s, n, waves=1, spin=1, shake=0.0):
    """a: how far each piece of the neck leans forward (0 straight up, 90 along the ground); hp: the same for the head (0 level); y: turned about itself, b: bent to its left"""
    w = (lambda q, a=0: S(u * q * n, a)) if n else (lambda q, a=0: S(s * .42 * q, a)); v = lambda q: float(d[q]); k = v('w'); sk = v('sink'); p.move('root', *np.asarray(d['at'], float)); o = 0.0
    for i in range(NN): e = float(d['a'][i]) - RS[i]; p.rot('n%d' % i, e - o + (1.0 + .25 * i) * k * w(waves, -.08 * i) * (i > 0), float(d['y'][i]), float(d['b'][i]) + (0, 2.6, 3.4, 2.4, -2.2, -3.6, -3.4)[i] * k * w(waves, .25 - .07 * i) + shake * S((u if n else s) * 9, i * .2)); o = e
    h = d['hd']; p.rot('head', v('hp') - o + h[0] + 2 * k * w(waves, -.6), h[1], h[2] + 3.0 * k * w(waves, -.35)); p.rot('jaw', 4 + 32 * v('jaw') + 2 * k * w(1, .2)); p.rot('cr0', 6 * k * w(waves, -.62) + v('cr'), 0, 4 * k * w(waves, .1)); p.rot('cr1', 12 * k * w(waves, -.78) + v('cr') * .7, 0, 6 * k * w(waves, -.05))
    for x, c in ((1, 'L'), (-1, 'R')): p.swing('ear' + c, 6 * k * w(2, .1) - v('ear')); p.lift('ear' + c, 4 * k * w(1, .3)); p.rot('wh' + c, 7 * k * w(waves, -.5) + v('wh'), 0, 5 * k * w(waves, .3 + .1 * x)); p.rot('wj' + c, 11 * k * w(waves, -.65) + v('wh') * .8, 0, 8 * k * w(waves, .15 + .1 * x)); p.lift('fl' + c, 12 * k * w(waves, .4)); p.rot('fl' + c, 10 * k * w(waves, .3))
    for n_, (c, R_, w_, yaw, sg) in RG.items(): p.move(n_, 0, 0, .06 * k * w(1, .2 if n_ == 'ra' else .65) - sk * (R_ + w_ * 2.3)); p.turn(n_, rz(yaw) @ V(1, 0, 0), sg * (90 * spin * (u if n else s * .42) + v('ring')))
    p.move('t0', 0, 0, -1.6 * sk); [p.rot('t%d' % i, 5 * k * w(waves, -.1 * i) + v('tail'), 0, 6 * k * w(waves, .2 - .1 * i)) for i in range(4)]
do = acting(r, poise, G0); A_ = lambda *q: tuple(a + b for a, b in zip(RS, q))
r.clip('idle', 5.0, lambda u, p: poise(p, {**G0, 'a': A_(0, 2 * S(u), 0, -2 * S(u), 0, 2 * S(u, .1), 0), 'y': (0, 0, 3 * S(u, .2), 4 * S(u, .2), 5 * S(u, .15), 6 * S(u, .1), 6 * S(u, .05)), 'hd': (3 - 4 * bump(u, .5, .62, .8), 10 * S(u), 8 * bump(u, .5, .62, .8)), 'jaw': .10 + .25 * bump(u, .5, .62, .8), 'ear': 10 * bump(u, .5, .60, .8)}, u, 0, 1, 2, 1))
r.clip('walk', 2.0, lambda u, p: poise(p, {**G0, 'a': A_(2, 8, 12, 12, 8, 4, 0), 'w': 1.5}, u, 0, 1, 1, 1))
r.clip('run', 1.1, lambda u, p: poise(p, {**G0, 'a': (8, 6, 14, 34, 58, 66, 48), 'hp': 2, 'w': 1.9, 'ear': 18, 'jaw': .3, 'cr': 8}, u, 0, 1, 1, 1))
REAR = (-14, -36, -44, -26, 18, 58, 74)
# the bite: it draws the S tight and lets it go; the teeth are in front of it at .45
do('attack', 1.2, [(0, G0), (.28, dict(a=REAR, hp=12, at=(0, .06, 0), jaw=.2, ear=24, cr=-8, ring=-14)), (.38, dict(jaw=1.05, a=(-6, -20, -14, 10, 44, 66, 74))), (.45, dict(a=(4, 26, 54, 80, 98, 102, 88), hp=14, at=(0, -.10, 0), jaw=1.0, ear=-10, cr=16, wh=20, ring=30)), (.50, dict(jaw=.05, a=(4, 28, 57, 82, 98, 100, 84))), (.64, dict(a=(2, 14, 36, 60, 76, 74, 62), at=(0, -.05, 0), hp=6, ring=36)), (1, {**G0, 'ring': 90})])
# the sweep: the neck laid low to its right and drawn across to its left
do('attack2', 1.6, [(0, G0), (.28, dict(a=(6, 14, 30, 58, 72, 66, 50), y=(-26, -20, -10, 0, 0, 0, 0), b=(0, 0, -4, -10, -14, -12, -8), hp=0, hd=(0, -16, -14), jaw=.2, ear=20)), (.45, dict(a=(10, 38, 68, 88, 92, 84, 70), y=(4, 4, 2, 0, 0, 0, 0), b=(0, 0, 4, 8, 8, 4, 0), hp=6, hd=(0, 10, -8), jaw=.7, ring=30, wh=16)), (.58, dict(a=(8, 30, 56, 78, 84, 74, 60), y=(26, 20, 10, 0, 0, 0, 0), b=(0, 0, 4, 12, 16, 14, 10), hp=2, hd=(0, 20, 12), jaw=.4, ring=50)), (1, {**G0, 'ring': 90})])
JET = dict(a=(0, -8, 2, 28, 54, 62, 44), hp=0, at=(0, -.05, 0), jaw=1.05, ear=-14, cr=18, wh=22, w=.35)
do('cast', 1.9, [(0, G0), (.30, dict(a=(-12, -38, -46, -30, 12, 52, 76), hp=8, at=(0, .06, .04), jaw=.05, ear=30, cr=-14, ring=-20)), (.58, dict(a=(-13, -42, -54, -36, 14, 64, 92), hp=16, at=(0, .08, .06), ear=36, cr=-20, w=.4, ring=-30)), (.70, {**JET, 'ring': 14}), (.80, {**JET, 'a': (0, -9, 0, 25, 51, 60, 44)}), (1, {**G0, 'ring': 90})])
r.clip('water_jet', 1.2, lambda u, p: poise(p, {**G0, **JET, 'a': np.array(JET['a']) + np.array((0, 1, 0, 1, 0, 1, 0)) * 1.2 * S(u * 2), 'jaw': 1.0 + .06 * S(u * 6), 'wh': 26 + 5 * S(u * 6, .2), 'cr': 20 + 4 * S(u * 5)}, u, 0, 1, 1, 1, .5))
do('hit', .6, [(0, G0), (.25, dict(a=A_(-2, -8, -16, -20, -16, -8, -4), y=(0, 6, 8, 6, 0, -6, -6), hp=-8, hd=(0, -14, 14), jaw=.8, ear=24, cr=-10, at=(0, .06, 0), ring=-20)), (1, G0)])
# it rears once more to its whole height, sways, and comes down its whole length upon the ground; the loops go under
FL = dict(a=(34, 70, 90, 92, 91, 90, 90), b=(0, 4, 10, 6, -12, -18, -10), hp=4, hd=(0, 0, -26))
do('death', 2.8, [(0, G0), (.18, dict(a=(0, -10, -8, 2, 14, 12, 2), hp=-24, hd=(0, 0, 8), at=(0, 0, .12), jaw=1, ear=26, cr=-14, ring=20)), (.34, dict(a=(0, -4, 6, 18, 30, 36, 34), b=(0, 2, 6, 6, 4, 0, 0), hp=16, hd=(0, 0, -14), jaw=.5, at=(0, 0, .06), sink=.05)), (.55, {**FL, 'at': (0, .10, .08), 'jaw': .9, 'sink': .5, 'ring': 60, 'cr': 20, 'w': .5}), (.61, dict(a=(34, 64, 80, 88, 94, 98, 94), jaw=.5)), (.68, dict(a=FL['a'], ear=-20)), (.86, dict(jaw=.28, sink=1, w=.10, cr=30, wh=-20, ear=-26, ring=80)), (1, dict(w=0, jaw=.22, sink=1.05))])
r.save(OUT)
