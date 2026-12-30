"""isolde: the Rime Queen, who froze the hour. A gown grown of ice, roses caught in its hem on her wedding day, a crown of candles whose flames stand still, and behind her the hour itself: a clock of ice, its gold hands stopped at five to twelve, its twelve hours twelve lances. Over one shoulder her king's red travelling cloak, much too large; in her hand a mirror she looks for him in; in her breast the piece of the light. Her great gesture: the hours turn, and point at you.   isolde.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cold import *
import man as _m
OUT = args()[0]; g = rng(47); HC = V(0, -.03, 2.60); CC = V(0, .34, 2.66); SK = 8; SZ = (1.44, .98, .50, .02); RZ, RR = (0, .2, .5, .8, 1.05, 1.25, 1.38, 1.48, 1.56), (1.02, .97, .87, .76, .64, .50, .35, .215, .17)
RAD = lambda z: np.interp(z, RZ, RR); DIR = lambda a: V(math.sin(a), -math.cos(a), 0); GOWN = ('#ffe3f6', '#c49bff', '#5f7dff', '#2fc4f5', '#6dffc8')
B = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, 0, 1.50), (0, 0, 1.70), .1), 'waist': ('hips', (0, 0, 1.72), (0, 0, 1.94), .1), 'chest': ('waist', (0, 0, 1.96), (0, 0, 2.24), .12), 'heart': ('chest', (0, -.13, 2.02), (0, -.2, 2.02), .02), 'neck': ('chest', (0, .01, 2.26), (0, 0, 2.38), .05), 'head': ('neck', (0, 0, 2.40), (0, 0, 2.80), .15), 'crown': ('head', (0, .01, 2.80), (0, .01, 3.0), .05), 'flames': ('crown', (0, .01, 3.0), (0, .01, 3.1), .03),
     'clock': ('chest', CC, CC + V(0, 0, .3), .1), 'hour': ('clock', CC, CC + V(0, 0, .3), .03), 'minute': ('clock', CC, CC + V(0, 0, .3), .03)}
for i in range(12): a = TAU * i / 12; o = CC + V(math.sin(a) * .80, 0, math.cos(a) * .96); B['l%d' % i] = ('clock', o, o + V(math.sin(a), 0, math.cos(a)) * .4, .03)
for x, s in ((1, 'Left'), (-1, 'Right')):
    B[s + 'Arm'] = ('chest', (.205 * x, .0, 2.16), (.60 * x, 0, 2.16), .04); B[s + 'ForeArm'] = (s + 'Arm', (.62 * x, .0, 2.16), (1.00 * x, 0, 2.16), .035); B[s + 'Hand'] = (s + 'ForeArm', (1.02 * x, .0, 2.16), (1.25 * x, 0, 2.16), .03)
    for i, z in enumerate((2.13, 1.78)): B['%s%d' % ('sl' if x > 0 else 'sr', i)] = (s + 'ForeArm' if i == 0 else 'sl0' if x > 0 else 'sr0', (.84 * x, .0, z), (.84 * x, .0, z - .33), .04)
AN = [TAU * (i + .5) / SK for i in range(SK)]
for i, a in enumerate(AN):
    for j in range(3): B['k%d%d' % (i, j)] = ('hips' if j == 0 else 'k%d%d' % (i, j - 1), DIR(a) * RAD(SZ[j]) + V(0, 0, SZ[j]), DIR(a) * RAD(SZ[j + 1]) + V(0, 0, SZ[j + 1]), .08)
TP = [V(0, .24, 1.50), V(0, .72, .86), V(0, 1.12, .30), V(0, 1.75, .12), V(0, 2.45, .10)]; HP = [V(0, .13, 2.66), V(0, .36, 2.36), V(0, .52, 1.98), V(0, .60, 1.55), V(0, .74, 1.12)]; KP = [V(.27, .06, 2.24), V(.46, .22, 1.84), V(.66, .34, 1.30), V(.84, .44, .72), V(.98, .56, .12)]
for i in range(4): B['t%d' % i] = ('hips' if i == 0 else 't%d' % (i - 1), TP[i], TP[i + 1], .1); B['k_%d' % i] = ('chest' if i == 0 else 'k_%d' % (i - 1), KP[i], KP[i + 1], .08)
for c, x in (('a', -1), ('b', 0), ('c', 1)):
    for i in range(4): B['h%s%d' % (c, i)] = ('head' if i == 0 else 'h%s%d' % (c, i - 1), HP[i] + V(x * (.11 + .10 * i), -.03 * abs(x), 0), HP[i + 1] + V(x * (.21 + .10 * i), -.03 * abs(x), 0), .05)
LH = V(1.02, 0, 2.16); MO = LH + V(.085, -.015, -.030); B['mirror'] = ('LeftHand', MO, MO + V(0, -.3, 0), .03); r = Rig(B); parts = []; put = lambda s, b: parts.append((s, b))
def skw(s, top0=1.50):
    p = s.p; a = np.arctan2(p[:, 0], -p[:, 1]) % TAU; x = (a / TAU * SK - .5) % SK; i0 = np.floor(x).astype(int) % SK; f = x - np.floor(x); f = f * f * (3 - 2 * f); i1 = (i0 + 1) % SK; y = np.clip(np.interp(p[:, 2], SZ[::-1], (3, 2, 1, 0)) - .5, 0, 2); j0 = np.minimum(np.floor(y).astype(int), 1); h = y - j0; W = np.zeros((len(r.order), len(p))); I = np.arange(len(p)); top = ss(1.36, top0, p[:, 2]); ix = np.array([[r.ix('k%d%d' % (i, j)) for j in range(3)] for i in range(SK)])
    for ii, wi in ((i0, 1 - f), (i1, f)):
        for jj, wj in ((j0, 1 - h), (j0 + 1, h)): np.add.at(W, (ix[ii, jj], I), wi * wj * (1 - top))
    W[r.ix('hips')] += top; return W
def rigid(s, o):
    """a hard piece goes whole, as the gown goes at the place o"""
    w = skw(Skin(np.array([o], float), np.zeros((0, 3), int))); return np.repeat(w, len(s.p), 1)
def veil(net, cols, th=.012, t=None, a=(.85, .40)):
    P = np.asarray(net, float); m, n = P.shape[:2]; s = cloth(P, cols[0], th); q = np.tile(np.repeat(np.linspace(0, 1, m), n) if t is None else np.asarray(t, float).ravel(), 2); c = np.tile(np.tile(np.linspace(0, 1, n), m), 2); aurora(s, np.clip(q + .07 * np.sin(c * 17 + q * 5), 0, 1), cols, a); s.n = None; return s
# ---- the gown: a bell of dark ice, and four tiers of broken plates over it like the feathers of a bird
nu = 33; net = [np.stack([np.sin(t) * (RAD(z) - .05) * (1 + .03 * np.cos(t * 8)), -np.cos(t) * (RAD(z) - .05) * (1 + .03 * np.cos(t * 8)), np.full(nu, z)], 1) for z in (1.56, 1.44, 1.28, 1.05, .75, .40, .06) for t in [np.linspace(0, TAU, nu)]]; s = veil(net, ('#b98cff', '#6a4fe8', '#3a44d0', '#2f7cf0', '#35d8e8'), .02, a=(.9, .5)); put(s, skw(s))
def plate(L, w, z, a, cols, seed, tilt_=0.0, out=.0, fl=.34):
    """one plate hanging on the bell at the height z and the angle a"""
    zb = max(.03, z - L * .85); o0, o1 = DIR(a) * (RAD(z) + out) + V(0, 0, z), DIR(a) * (RAD(zb) + out + .03) + V(0, 0, zb); d = unit(o1 - o0); s = splinter(L, w, cols, 6, (.86, .42), .16, seed, 0, fl); s = at(s, o0 + d * L * .16, aim(d, DIR(a))); return s, o0 + d * L * .45
for tr, (z, n_, L, w, cols, out) in enumerate(((.62, 17, .70, .19, ('#3f6cf5', '#2fb4f5', '#43f5c4', '#d8fff0'), .02), (.98, 15, .66, .185, ('#6a5cf5', '#4a8cff', '#35d8f0', '#9dffe0'), .035), (1.26, 13, .56, .165, ('#a06cff', '#7a7cff', '#5ab8ff', '#a8f5ff'), .05), (1.47, 11, .44, .135, ('#ffd0f0', '#e39bff', '#a88cff', '#a8d8ff'), .05))):
    for i in range(n_): a = TAU * (i + .5 * (tr % 2)) / n_ + g.uniform(-.05, .05); q, o = plate(L * g.uniform(.86, 1.14), w * g.uniform(.9, 1.1), z + g.uniform(-.03, .03), a, cols if (i + tr) % 5 else ('#ff7cc9', '#ff9ede', '#ffc9ea', '#fff0fa'), 100 * tr + i, 0, out); put(q, rigid(q, o))
for i in range(19): a = TAU * i / 19 + .1; z = .24 + .05 * (i % 3); q = icicle(DIR(a) * (RAD(z) + .0) + V(0, 0, z), DIR(a) * .25 + V(0, 0, -1), .26 + .05 * (i % 2), .032, n=5); put(q, rigid(q, DIR(a) * RAD(z) + V(0, 0, z)))
# ---- the roses of that day, caught in the hem
def rose(k=1.0):
    o = [ball((0, 0, .03), (.050, .050, .045), '#c8143c', 7, 5)]
    for ly, (n_, rr, cup, col) in enumerate(((3, .040, 68, '#e0204a'), (5, .062, 46, '#f03a5c'), (6, .088, 22, '#ff5a78'))): o += [at(leaf(.105, .100, col, -.35, .25, 3, '#ff9ab0', .62, 0, .008), V(math.sin(b) * rr * .45, -math.cos(b) * rr * .45, .012 - .006 * ly), R(0, 0, math.degrees(b)) @ R(cup, 0, 0)) for b in (np.arange(n_) / n_ * TAU + ly * .5)]
    o += [at(leaf(.15, .075, 'pine', .2, .3, 3, 'leaf2', .45, 0, .008), (math.sin(b) * .07, -math.cos(b) * .07, -.03), R(0, 0, math.degrees(b)) @ R(8, 0, 0)) for b in (.6, 2.8, 4.7)]; return at(fuse(o), (0, 0, 0), (0, 0, 0), k)
for i, (a, z) in enumerate(((-.42, .40), (.30, .58), (1.15, .36), (2.1, .55), (-1.25, .56), (-2.15, .36), (3.1, .72), (.02, .20))): o = DIR(a) * (RAD(z) + .115) + V(0, 0, z); M = aim(unit(DIR(a) + V(0, 0, .35))); q = at(rose(1.45 if i != 7 else 1.1), o, M); put(q, rigid(q, o)); [put((k_ := at(splinter(.30, .050, ('#8ad8ff', '#c8fff0', 'white'), 4, (.6, .3), .3, 300 + 9 * i + j), o - DIR(a) * .03, aim(unit(DIR(a) * .55 + R(0, 0, math.degrees(a)) @ V(math.sin(b), 0, math.cos(b)))))), rigid(k_, o)) for j, b in enumerate((.4, 2.2, 4.1))]
# ---- the train, long as a wedding
n_, m_ = 11, 12; net, T = np.zeros((m_, n_, 3)), np.zeros((m_, n_)); C_ = curve(TP, m_)
for i in range(m_): t = i / (m_ - 1); u = np.linspace(-1, 1, n_); hw = lerp(.16, 1.05, t ** .75); net[i] = C_[i] + np.stack([u * hw, .05 * np.sin(u * 9 + t * 4) * t - .28 * np.abs(u) ** 2 * (1 - t) + .16 * (np.arange(n_) % 2) * (i == m_ - 1), .035 * np.cos(u * 14) * (.3 + t) - .10 * np.abs(u) ** 2 * (1 - t)], 1); T[i] = t
s = veil(net, ('#ffe3f6', '#d0a8ff', '#7f8cff', '#4fd0f5', '#8dffd8'), .016, T, (.85, .38)); put(s, chainw(r, ['t%d' % i for i in range(4)], s, first='hips'))
for i, (t, u, L) in enumerate(((.55, -.8, .24), (.68, .75, .28), (.80, -.55, .26), (.90, .45, .32), (.97, -.85, .36), (.99, .9, .36), (1.0, .05, .40), (.86, .95, .22), (.76, -.95, .24))): k = min(m_ - 1, int(round(t * (m_ - 1)))); o = net[k, int(round((u + 1) / 2 * (n_ - 1)))]; q = at(splinter(L, .060, AUR if i % 2 else ('#ff7cc9', '#ffb0e4', '#e0fff5'), 5, (.8, .35), .25, 400 + i), o, R(-52, 0, 18 * u)); w = chainw(r, ['t%d' % i for i in range(4)], Skin(np.array([o]), np.zeros((0, 3), int))); put(q, np.repeat(w, len(q.p), 1))
# ---- the bodice, laced with gold; the piece of the light in her breast
rg = lambda z, w, d, y=0.0: [(math.cos(q) * w, y + math.sin(q) * d, z) for q in np.arange(18) / 18 * TAU]; ZZ = (1.46, 1.56, 1.68, 1.80, 1.93, 2.04, 2.13, 2.20, 2.26, 2.36, 2.46); WW, DD, YY = (.20, .170, .118, .112, .150, .182, .192, .158, .070, .049, .050), (.18, .150, .100, .094, .124, .142, .128, .096, .062, .050, .054), (0, 0, 0, -.004, -.014, -.018, -.008, .004, .010, .008, .0)
bo = loft([rg(z, w, d, y) for z, w, d, y in zip(ZZ, WW, DD, YY)], '#8a6cf5'); q = bo.p; grade(bo, [(1.46, '#7a5cf0'), (1.80, '#4a48d8'), (2.05, '#7f6cff'), (2.12, '#cfc0ff'), (2.18, '#e9e8ff'), (2.46, '#eef2ff')], q[:, 2]); bo.a[:] = .85; W0 = lambda s, L=('hips', 'waist', 'chest', 'neck', 'head'): r.weigh(s, list(L)); put(bo, W0(bo))
BD = lambda x, z, o=.008: V(x, np.interp(z, ZZ, YY) - (np.interp(z, ZZ, DD) + o) * math.sqrt(max(0, 1 - (x / np.interp(z, ZZ, WW)) ** 2)), z)
for x in (1, -1):
    k = metal(pipe([BD(.0, 1.52), BD(.045 * x, 1.66), BD(.020 * x, 1.78), BD(.070 * x, 1.90), BD(.125 * x, 2.02), BD(.105 * x, 2.10), BD(.055 * x, 2.10), BD(.050 * x, 2.05)], .0085, 6, 22, 'gold'), 'gold'); put(k, W0(k, ('hips', 'waist', 'chest'))); [put((k := metal(pipe([BD(.0, z), BD(.035 * x, z + .035), BD(.075 * x, z + .015)], .006, 5, 6, 'gold'), 'gold')), W0(k, ('hips', 'waist', 'chest'))) for z in (1.62, 1.74, 1.86)]
    for i in range(4): a = math.radians(38 + 24 * i) * x; q = splinter(.30 + .10 * i - .02 * i * i, .040, ('#b98cff', '#8ad8ff', '#d8fff5') if i % 2 else ('#ff7cc9', '#ffb0e4', 'white'), 5, (.8, .35), .2, 500 + i, flat=.4); d = unit(V(math.sin(a) * .9, .42, .62 + .12 * i)); put(at(q, V(math.sin(a) * .165, .04 - math.cos(a) * .06, 2.185) + d * .03, aim(d, (0, -1, 0))), 'chest')
hc = BD(0, 2.02, .020); q = at(gem(.17, .062, 7, '#ffd04a', a=.10), hc + V(0, 0, .0), (180, 0, 0)); grade(q, [(0, '#ff8a3a'), (.5, '#ffd04a'), (1, '#fff6c8')], np.clip((q.p[:, 2] - hc[2]) / .17 + .5, 0, 1)); q.a[:] = .06; q.p[:, 2] += .075; put(q, 'heart'); [put(metal(at(horn([(0, 0, .055), (0, 0, .085), (0, 0, .135 if i % 2 else .105)], .010, 4, 'gold', 2), hc + V(0, .014, 0), R(90, 0, 0) @ R(0, 0, i * 30) @ R(90, 0, 0)), 'gold'), 'chest') for i in range(12)]
# ---- arms, hands; sleeves that are fringes of ice
SKI = '#e2e9ff'
for x, sd, sl in ((1, 'Left', 'sl'), (-1, 'Right', 'sr')):
    A, E, H_ = V(.175 * x, .0, 2.16), V(.62 * x, 0, 2.16), V(1.02 * x, 0, 2.16); s = pipe([A, lerp(A, E, .12), lerp(A, E, .5), E, lerp(E, H_, .3), lerp(E, H_, .8), H_], [.058, .062, .046, .040, .042, .029, .028], 10, 14, SKI); dye(s, '#6a5cf5', ss(.60, .72, np.abs(s.p[:, 0])) * .9); dye(s, '#8ad8ff', ss(.82, 1.0, np.abs(s.p[:, 0]))); s.a[:] = .9; put(s, r.weigh(s, [sd + 'Arm', sd + 'ForeArm'], .035))
    k = metal(at(turn([(.034, -.03), (.044, -.022), (.044, .022), (.034, .03)], 12, 'gold'), H_ - V(.045 * x, 0, 0), (0, 90, 0)), 'gold'); put(k, sd + 'ForeArm'); h = [ball(H_ + V(.055 * x, 0, -.002), (.066, .046, .023), SKI, 10, 7)]; F_ = ((-.036, .150, .010), (-.013, .172, .004), (.011, .164, .0), (.033, .135, .006))
    for y, L, up in F_:
        b0 = H_ + V(.098 * x, y, 0); h.append(horn([b0, b0 + V(L * .42 * x, y * .25, .016 + up), b0 + V(L * .78 * x, y * .5, .002), b0 + V(L * x, y * .7, -.030)] if x < 0 else [b0, b0 + V(.048, 0, .002), b0 + V(.060, 0, -.040), b0 + V(.022, 0, -.066), b0 + V(-.018, 0, -.056)], .0165, 6, SKI, 8, .35))
    h.append(horn([H_ + V(.035 * x, -.034, 0), H_ + V(.085 * x, -.076, -.012), H_ + V(.135 * x, -.088, -.030)] if x < 0 else [H_ + V(.035, -.034, 0), H_ + V(.070, -.070, -.030), H_ + V(.105, -.056, -.068)], .017, 6, SKI, 6, .35)); h = fuse(h); dye(h, '#ff9ede', ss(1.16, 1.28, np.abs(h.p[:, 0])) * .6); put(h, sd + 'Hand')
    for i in range(8): u = i / 7; X = lerp(.64, .98, u); L = (.42, .56, .68, .76, .70, .58, .46, .34)[i]; q = splinter(L, .048, AUR if i % 3 else ('#b98cff', '#ff9ede', '#ffe3f6'), 5, (.8, .35), .08, 600 + i, flat=.5); q = at(q, V(X * x, .018 * (-1) ** i, 2.115 - L * .06), (180, 0, 90)); w = chainw(r, [sl + '0', sl + '1'], q); k = ss(.02, .10, 2.12 - q.p[:, 2]); put(q, w * k + r.solid(q, sd + 'ForeArm') * (1 - k))
    q = drift(V(.215 * x, .0, 2.185), (.115, .10, .075), 90, 7 + x, '#f4ecff'); put(q, sd + 'Arm')
# ---- the mirror: clear ice in a gold frame; a small warm light is in it
gl = ball((0, 0, 0), (.026, .150, .180), '#7ff0f5', 18, 7); grade(gl, [(0, '#fff0b0'), (.30, '#ffb8d8'), (.6, '#7fd8ff'), (1, '#4a6cf5')], np.hypot(gl.p[:, 1] / .150, (gl.p[:, 2] + .02) / .180)); gl.a[:] = .18; fr = metal(pipe([(0, math.sin(a) * .158, math.cos(a) * .188) for a in np.linspace(0, TAU, 25)], .020, 7, 30, 'gold', bump=lambda t, a: .16 * np.sin(t * 75)), 'gold'); hd = metal(pipe([(0, 0, -.20), (0, 0, -.27), (0, 0, -.42), (0, 0, -.47)], [.024, .016, .019, .026], 8, 7, 'gold'), 'gold'); tp = [metal(at(splinter(.13, .030, ('gold', 'gold'), 4, (1, 1), .3, 5), (0, 0, .20)), 'gold')] + [icicle(V(0, y, -.13 - .02 * (1 - abs(y) * 8)), (0, y, -1), l, .013, n=4) for y, l in ((-.10, .10), (-.05, .14), (.06, .12), (.11, .09))]
mi = at(fuse([gl, fr, hd, *tp]), (0, 0, .37)); mi = at(mi, MO, aim((0, -1, 0), (1, 0, 0))); put(mi, 'mirror')
MIR0 = mi.p.mean(0)
# ---- her face
f = Field(HC - V(.24, .30, .30), HC + V(.24, .26, .28), .0098); f.ell(HC + V(0, .0, .045), (.163, .172, .185)); f.limb(HC + V(0, -.045, -.04), HC + V(0, -.082, -.178), .118, .046, .06); [f.ell(HC + V(.074 * x, -.105, -.045), (.052, .050, .050), .03) for x in (1, -1)]; [f.ell(HC + V(.066 * x, -.168, .040), (.043, .030, .028), .012, cut=True) for x in (1, -1)]; f.limb(HC + V(0, -.158, .070), HC + V(0, -.198, -.026), .013, .022, .026); f.ell(HC + V(0, -.166, -.086), (.036, .022, .014), .012); f.ell(HC + V(0, -.160, -.110), (.028, .022, .013), .012); [f.limb(HC + V(.026 * x, -.166, .092), HC + V(.110 * x, -.128, .104), .013, .010, .02) for x in (1, -1)]
hd = blob(f, 1500, SKI); q = hd.p - HC; ax = np.abs(q[:, 0]); dye(hd, '#aeb8ff', ss(.02, .10, q[:, 1]) * .6); dye(hd, '#c0b4ff', ss(-.12, -.19, q[:, 2]) * .4); dye(hd, '#ff8fc0', np.exp(-(((ax - .088) / .036) ** 2 + ((q[:, 2] + .040) / .030) ** 2)) * (q[:, 1] < -.05) * .75); dye(hd, '#7a5cf0', np.exp(-(((ax - .066) / .050) ** 2 + ((q[:, 2] - .050) / .034) ** 2) ** 2) * (q[:, 1] < -.08) * .75); dye(hd, '#c8184a', np.exp(-((ax / .034) ** 2 + ((q[:, 2] + .097) / .020) ** 2) ** 2) * (q[:, 1] < -.13) * 1.1); dye(hd, '#5a1a6a', np.exp(-((q[:, 2] + .0975) / .0030) ** 2) * (ax < .030) * (q[:, 1] < -.13) * .9); hd.a[:] = .92; put(hd, 'head')
for x in (1, -1):
    put(eye(HC + V(.066 * x, -.150, .040), .034, (x * .10, -1, -.06), '#5ff0ff', '#f4fbff', .36, 1.0, .25, '#8a6cf0', .36, size=.86), 'head'); put(lock([HC + V(.020 * x, -.186, .098), HC + V(.066 * x, -.178, .122), HC + V(.128 * x, -.128, .100)], [.012, .016, .004], [.010, .010, .004], (0, -1, .3), '#7a5cf0', None, 6, .2, 5), 'head'); [put(horn([HC + V((.088 + .008 * i) * x, -.176 + .008 * i, .056 - .006 * i), HC + V((.112 + .012 * i) * x, -.180 + .012 * i, .070 - .004 * i)], .006, 4, '#4a2fb0', 2), 'head') for i in range(3)]
    put(at(gem(.040, .013, 5, '#6df0ff', a=.12), HC + V(.078 * x, -.158, -.010 - .012 * (x > 0)), (172, 0, 0)), 'head'); put(at(gem(.095, .022, 5, '#ffd04a', a=.25), HC + V(.166 * x, -.010, -.055), (180, 0, 0)), 'head')
# ---- her hair, which floats as if the hall stood under water
cap = ball(HC + V(0, .030, .065), (.182, .185, .190), '#f2ecff', 18, 12); q = cap.p - HC; cut = (q[:, 1] < -.03) & (q[:, 2] < .17); cap.p[cut, 1] = HC[1] - .03 + (cap.p[cut, 1] - HC[1] + .03) * .12; dye(cap, '#b8a4ff', ss(.4, 1, np.abs(np.sin(np.arctan2(q[:, 0], q[:, 1] + .02) * 9))) * .55); put(cap, 'head')
for x in (1, -1):
    put(lock([HC + V(.012 * x, -.120, .228), HC + V(.105 * x, -.150, .165), HC + V(.172 * x, -.085, .050), HC + V(.186 * x, -.050, -.10), HC + V(.165 * x, -.060, -.24), HC + V(.190 * x, -.085, -.38)], [.050, .085, .080, .066, .050, .006], [.036, .040, .038, .034, .026, .005], (.7 * x, -.7, .3), '#f8f2ff', '#a88cff', 12, .3, 6), 'head')
HN = {c: ['h%s%d' % (c, i) for i in range(4)] for c in 'abc'}
for i in range(17):
    u = (i - 8) / 8; c = 'a' if u < -.34 else 'c' if u > .34 else 'b'; xc = {'a': -1, 'b': 0, 'c': 1}[c]; L = 1 - .22 * abs(u) + .10 * (i % 3 - 1); P = [HP[0] + V(u * .150, -.02 - .05 * abs(u), .06 - .10 * abs(u))]
    for j in range(1, 5): P.append(lerp(HP[0], HP[j], L if j == 4 else 1) + V(xc * (.11 + .10 * j) * .6 + u * (.12 + .10 * j) + .05 * math.sin(i * 2.1 + j * 1.7), .06 * math.cos(i * 1.7 + j * 1.3), 0))
    s = lock(P, [.075, .125, .120, .085, .006], [.040, .050, .044, .030, .005], (u * .8, .9, .3), '#f8f2ff', None, 13, .3, 5); grade(s, [(0, '#f8f2ff'), (.45, '#dcc8ff'), (.8, ('#ff9ede', '#8ab8ff', '#a88cff')[i % 3]), (1, ('#ffd0ee', '#8dffe0', '#8ad8ff')[i % 3])], along(s)); s.a = np.minimum(s.a, 1 - .5 * ss(.6, 1, along(s))); put(s, chainw(r, HN[c], s, first='head'))
# ---- the crown of candles: the flames stand still
CR = HC + V(0, .015, .185); cw = lambda a, rr=.158: CR + V(math.sin(a) * rr, -math.cos(a) * rr, 0); rg_ = metal(lock([cw(a) for a in np.linspace(0, TAU, 27)], [.045] * 27, [.020] * 27, lambda q: (q - CR) * [1, 1, 0], 'gold', None, 28, .1, 5), 'gold'); put(rg_, 'crown')
for i, a in enumerate(np.linspace(-2.3, 2.3, 9)):
    h_ = (.10, .13, .16, .21, .30, .21, .16, .13, .10)[i]; o = cw(a, .160) + V(0, 0, .015); w = pipe([o, o + V(0, 0, h_)], [.027, .025], 8, 3, '#fff2d8', ends=(None, 'round')); dye(w, '#ffc9a0', ss(o[2] + h_ - .05, o[2] + h_, w.p[:, 2]) * .7); put(w, 'crown'); put(metal(at(turn([(.024, .0), (.040, .006), (.042, .018), (.030, .012)], 9, 'gold'), o), 'gold'), 'crown'); fl = splinter(.135, .030, ('#ff6a3a', '#ffb02a', '#ffe86a', '#fffbe0'), 6, (.10, .04), .28, 700 + i); put(at(fl, o + V(0, 0, h_ + .040)), 'flames'); [put(icicle(o + V(math.sin(b) * .026, -math.cos(b) * .026, h_ * k_), (0, 0, -1), l, .010, ('#fff2d8', '#cfe8ff', '#8dffe0'), n=4), 'crown') for b, k_, l in ((a + .4, .95, .07), (a - .7, .8, .05), (a + 2.6, .9, .06))]
# ---- the hour: a clock of ice behind her
def hoop(rad, w, t, cols, n=49):
    P = [CC + V(math.sin(a) * rad, 0, math.cos(a) * rad) for a in np.linspace(0, TAU, n)]; s = lock(P, [w] * n, [t] * n, (0, -1, 0), cols[0], None, n - 1, .25, 6); an = np.arctan2(s.p[:, 0] - CC[0], s.p[:, 2] - CC[2]); grade(s, [(i / (len(cols) - 1), c) for i, c in enumerate(cols)], .5 + .5 * np.sin(an * 2 + .6)); s.a = np.minimum(s.a, .55); return crisp(s, 30)
put(hoop(.96, .095, .055, ('#7a5cf0', '#4a9cff', '#43f5c4', '#ff9ede')), 'clock'); put(metal(hoop(.885, .022, .026, ('gold', 'gold')), 'gold'), 'clock'); put(hoop(.62, .030, .026, ('#8ad8ff', '#d8c0ff')), 'clock'); [put(at(splinter(.27, .014, ('#c8fff0', '#8ad8ff'), 4, (.5, .4), .5, 760 + i), CC + V(math.sin(a) * .755, 0, math.cos(a) * .755), (0, math.degrees(a), 0)), 'clock') for i, a in enumerate(np.arange(12) / 12 * TAU + TAU / 24)]
for i in range(12): a = TAU * i / 12; big = i % 3 == 0; L = .72 if big else .50; q = splinter(L, .070 if big else .052, ('#ff5ab0', '#ff9ede', '#ffe0f6') if big else AUR, 5, (.80, .30), .22, 780 + i, flat=.55); d = V(math.sin(a), 0, math.cos(a)); put(at(q, CC + d * .98, aim(d, (0, -1, 0))), 'l%d' % i)
def pointer(L, w): return metal(slab([(-w * .4, -.10), (w * .4, -.10), (w * .5, L * .45), (w * 1.5, L * .62), (w * .5, L * .80), (0, L), (-w * .5, L * .80), (-w * 1.5, L * .62), (-w * .5, L * .45)], .022, .006, 'gold', 0, True, 0), 'gold')
AM, AH = -30, -2.5; put(at(pointer(.93, .040), CC - V(0, .035, 0), (0, AM, 0)), 'minute'); put(at(pointer(.74, .062), CC - V(0, .060, 0), (0, AH, 0)), 'hour')
# ---- his cloak: red, too large, mended at the hem, brown fur at the neck
n_, m_ = 11, 11; C_ = curve(KP, m_); net, T = np.zeros((m_, n_, 3)), np.zeros((m_, n_)); nrm = unit(V(.86, .10, .0))
for i in range(m_): t = i / (m_ - 1); u = np.linspace(-1, 1, n_); hw = lerp(.24, .56, t ** .8); ang = u * lerp(1.5, 1.15, t); net[i] = C_[i] + np.stack([np.cos(ang) * hw * .45 - hw * .30, np.sin(ang) * hw, .030 * np.sin(u * 5) * t + .05 * (np.arange(n_) % 2) * (i == m_ - 1)], 1) + np.stack([.025 * np.sin(u * 13), 0 * u, 0 * u], 1) * (.3 + t); T[i] = t
kl = cloth(net, '#d8264e', .018, '#7a1a4a'); t = np.tile(T.ravel(), 2); u = np.tile(np.tile(np.linspace(-1, 1, n_), m_), 2); dye(kl, '#ff6a6a', ss(.25, .95, np.sin(u * 13)) * .5); dye(kl, '#f2a52c', ((np.abs(t - .90) < .03) | (np.abs(np.abs(u) - .98) < .05)) * .9); dye(kl, '#a03a7a', ((np.abs(t - .7) < .08) & (np.abs(u - .4) < .22)) * .8); dye(kl, '#c8e8ff', ss(.93, 1, t) * .8); put(kl, chainw(r, ['k_%d' % i for i in range(4)], kl, first='chest'))
for i, a in enumerate(np.linspace(-150, 120, 11)): q_ = math.radians(a); d = V(math.cos(q_) * .75 + .25, math.sin(q_), .1); o = V(.215, .02, 2.255) + d * V(.10, .13, 0); put(lock([o - d * .02 + V(0, 0, .035), o + d * .075 + V(0, 0, .02), o + d * .115 - V(0, 0, .10)], [.080, .105, .012], [.034, .042, .008], d + V(0, 0, .5), '#8a4a3a', '#ffc98a', 5, .3, 5), 'chest')
put(rope([BD(.17, 2.17, .03), BD(.09, 2.145, .02), BD(-.03, 2.150, .02), BD(-.13, 2.19, .02), V(-.155, .02, 2.225)], .013, 'gold', 5), 'chest'); put(metal(at(crisp(turn([(.0, .02), (.034, .02), (.046, .008), (.044, 0)], 10, 'gold'), 30), BD(.155, 2.165, .03), (78, 0, 20)), 'gold'), 'chest')
r.marks['hand_r'] = ('RightHand', V(-1.14, 0, 2.15)); r.marks['mouth'] = ('head', HC + V(0, -.19, -.09)); r.marks['tip'] = ('RightHand', V(-1.25, 0, 2.15)); r.marks['chest'] = ('chest', V(0, -.15, 2.02))
if 'COUNT' in os.environ: [print('%6d %s' % (len(k_.f), np.round(k_.p.mean(0), 2))) for k_, w in sorted(parts, key=lambda q: -len(q[0].f))[:24]]
r.one(parts, reach=.22, ground=None, ao=.6, low=.40)
# ================================================================ movements: slow, upright; nothing about her hurries
def trail(p, M, low=.13):
    """the train, which never goes under the floor"""
    h = place(p, 't0'); o = []
    for j in range(4):
        d = M[j] @ (TP[j + 1] - TP[j]); z = max(h[2] + d[2], low)
        if h[2] + d[2] < low: L = np.linalg.norm(d); dz = np.clip(z - h[2], -L * .98, L * .98); k = math.sqrt(max(1e-6, L * L - dz * dz)) / max(1e-6, math.hypot(d[0], d[1])); e = V(d[0] * k, d[1] * k, dz); M[j] = least(d, e) @ M[j]; d = e
        o.append(M[j]); h = h + d
    turns(p, ['t%d' % j for j in range(4)], o)
def dress(p, u, wind=(0, 0), flare=0.0, n=1, amp=1.0, twirl=0.0, hw=None, ha=1.0, train=None, cl=None):
    for i, a in enumerate(AN):
        M = []
        for j in range(3): w = (.35, .8, 1.0)[j]; q = amp * (1.2 + 1.4 * j) * S_(u * n, -.12 * j + i / SK * 2) + flare * (.45, .9, 1.15)[j]; M.append(ry(wind[1] * w) @ rx(wind[0] * w) @ rz(twirl * w) @ about(V(math.cos(a), math.sin(a), 0), -q))
        turns(p, ['k%d%d' % (i, j) for j in range(3)], M)
    h = wind if hw is None else hw
    for c, x in (('a', -1), ('b', 0), ('c', 1)): turns(p, HN[c], [ry(h[1] * w - ha * x * 5 * S_(u * n, .1 * j) + ha * 5 * S_(u * n, -.14 * j + .2 * x)) @ rx(h[0] * w + ha * (7 * S_(u * n, -.14 * j + .27 * x) + 6 * j)) for j, w in enumerate((.3, .7, .95, 1.1))])
    tw = (wind[0] * .25, wind[1]) if train is None else train; trail(p, [rz(tw[1] * w) @ rx(tw[0] * w * (j > 0) + amp * 3.2 * S_(u * n, -.16 * j)) for j, w in enumerate((.2, .6, 1, 1.3))])
    k = (wind[0] * .7, wind[1] - .75 * max(0, flare) - .30 * abs(twirl)) if cl is None else cl; turns(p, ['k_%d' % j for j in range(4)], [ry(k[1] * w - amp * 2.0 * S_(u * n, -.12 * j + .1)) @ rx(k[0] * w + amp * 2.5 * S_(u * n, -.12 * j)) for j, w in enumerate((.3, .7, 1, 1.15))])
def arms(p, u, L, R_, n=1, amp=1.0, wind=0.0, two=None):
    """left: (place from the chest's joint, along the mirror's handle, palm, elbow); right: (place, fingers, palm, elbow)"""
    c = place(p, 'chest'); grip(p, 'Left', c + np.asarray(L[0], float), unit(L[1]), unit(L[2]), tuple(L[3])); reach(p, 'Right', c + np.asarray(R_[0], float), unit(R_[1]), unit(R_[2]), tuple(R_[3])); G, _ = p.solve()
    for x, s, q in ((1, 'Left', 'sl'), (-1, 'Right', 'sr')):
        F = G[s + 'ForeArm']; a = F @ V(1, 0, 0); hz = unit(V(a[0], a[1], 0)) if math.hypot(a[0], a[1]) > .25 else unit(V(1, .3, 0)); g_ = F
        for j in range(2): M = rx(wind * (.6, 1)[j] + amp * 4 * S_(u * n, -.12 * j)) @ ry(amp * 4 * S_(u * n, .2 - .12 * j)) @ frame2(hz, (0, 0, 1)) @ frame2((1, 0, 0), (0, 0, 1)).T; p.R['%s%d' % (q, j)] = g_.T @ M; g_ = M
def mixa(A, B, k): D = least(unit(A[1]), unit(B[1])); return (lerp(np.asarray(A[0], float), np.asarray(B[0], float), k), _m._part(D, k) @ unit(A[1]), unit(lerp(unit(A[2]), unit(B[2]), k) + 1e-6), lerp(np.asarray(A[3], float), np.asarray(B[3], float), k))
def path(u, pts):
    for (a, A), (b, C2) in zip(pts, pts[1:]):
        if u <= b: return mixa(A, C2, float(ss(a, b, u)))
    return pts[-1][1]
def body(p, x=0, y=0, z=0, lean=0, roll=0, yaw=0, arch=0, head=(0, 0, 0)): p.move('hips', x, y, z); p.rot('hips', lean * .4, yaw, roll * .4); p.rot('waist', lean * .3 + arch * .5, yaw * .3, roll * .5); p.rot('chest', lean * .3 + arch * .5, yaw * .3, roll * .5); p.rot('neck', -arch * .4 + head[0] * .3, head[1] * .3, head[2] * .35); p.rot('head', -arch * .3 + head[0] * .7, head[1] * .7, head[2] * .65)
def clock(p, u, face=None, turn_=0.0, spread=0.0, aim_=0.0, shoot=0.0, tick=0.0, sway=1.0, fwd=0.0):
    """the hour stands upright behind her whatever she does; turn_: degrees it turns; aim_: the lances swing round and point ahead; shoot: metres they fly; tick: degrees the hands go on"""
    G = glob(p, 'clock'); M = rx(1.5 * S_(u, .1) * sway + fwd) @ ry(1.5 * S_(u, .35) * sway); tilt(p, 'clock', _m._part((M @ G.T), .8)); p.R['clock'] = p.R['clock'] @ ry(turn_); p.rot('minute', 0, 0, 0); p.R['minute'] = ry(tick * 12); p.R['hour'] = ry(tick)
    for i in range(12):
        a = TAU * i / 12; d = V(math.sin(a), 0, math.cos(a)); q = spread + .018 * S_(u * 2, i * .29) * sway; p.move('l%d' % i, *(d * q))
        if aim_ > 0: lag = np.clip(aim_ * 1.35 - .35 * ((i * 5) % 12) / 11, 0, 1); lag = lag * lag * (3 - 2 * lag); p.R['l%d' % i] = _m._part(least(d, unit(V(-d[0] * .10, -1, -d[2] * .10 - .12))), lag); p.move('l%d' % i, *(d * .10 * lag + V(0, -.42 * lag - shoot * (1 + .10 * (i % 3)), -.25 * shoot * .3)))
def quiet(p, u, amp=1.0, pulse=0.0): p.move('flames', 0, 0, .004 * S_(u * 2)); p.move('heart', 0, -.012 * (.5 + .5 * S_(u * 3)) - .02 * pulse, 0)
LOOK = ((.16, -.44, .20), (-.10, -.12, 1), (-1, .1, 0), (1, .5, -.4)); LOWM = ((.40, -.30, -.18), (.10, -.55, .82), (-1, .1, .0), (1, .7, -.2)); REST = ((-.30, -.32, -.30), (.55, -.60, -.35), (-.2, .55, -.8), (-1, .6, -.2)); TOUCH = ((-.10, -.36, .16), (.62, -.10, .78), (.1, .95, .1), (-1, .2, -.6))
def idle(u, p):
    """she looks into the mirror, for somebody; does not find him; lets it sink, and looks at you instead"""
    k = float(ss(.02, .12, u) * ss(.60, .48, u)); y = float(ss(.60, .68, u) * ss(.98, .90, u)); w = S_(u); body(p, .02 * w, 0, .035 * S_(u * 2, .1), 1 + 3 * k, 2.5 * w, 6 * w - 5 * k, -3 * y, (12 * k - 7 * y, 12 * k - 8 * w * (1 - k), 9 * k - 6 * y)); dress(p, u, (0, 0), 1.5 * S_(u * 2), 2, 1.0, 3 * w); clock(p, u); arms(p, u, mixa(LOWM, LOOK, k), mixa(REST, TOUCH, float(ss(.14, .24, u) * ss(.56, .44, u))), 2); quiet(p, u)
r.clip('idle', 7.0, idle)
def walk(u, p): w = S_(u); body(p, .03 * w, 0, .03 * S_(u * 2), 5, 3 * w, 5 * w, 0, (-4, -4 * w, 2 * w)); dress(p, u, (12, -3 * w), 0, 2, 1.3, 3 * w, (20, 0)); clock(p, u); arms(p, u, LOWM, mixa(REST, ((-.44, -.20, -.26), (-.20, -.75, -.40), (.2, .4, -.9), (-1, .6, -.2)), .5 + .5 * w), 2, 1, 10); quiet(p, u)
r.clip('walk', 2.4, walk); print('    walk: floats; made for 1.4 m/s')
def run(u, p): w = S_(u); body(p, .03 * w, 0, .04 * S_(u * 2), 20, 3 * w, 4 * w, -4, (-14, 0, 2 * w)); dress(p, u, (34, -3 * w), -3, 2, 1.8, 0, (58, 0), 1.6, (3, 0), (40, 0)); clock(p, u, fwd=10); arms(p, u, ((.46, .05, -.22), (.25, -.35, .9), (-1, .1, .2), (1, .7, -.2)), ((-.52, .16, -.20), (-.45, .55, -.55), (.2, -.3, -.9), (-1, .3, -.2)), 2, 1.5, 40); quiet(p, u)
r.clip('run', 1.3, run); print('    run: floats; made for 5.0 m/s')
UPR = ((-.42, -.16, .72), (-.15, -.10, .98), (.1, -.98, -.1), (-1, .1, -.1)); FWD = ((-.12, -.82, .16), (.05, -.98, -.10), (0, -.1, -1), (-1, .2, -.2)); ASIDE = ((.46, .02, -.10), (.45, -.35, .80), (-1, .2, .3), (1, .7, -.2))
def lances(u, p):
    """THE great gesture: one hand goes up, and the twelve hours swing round and point at you; the hand comes down, and they go"""
    a = key(u, (0, 0), (.24, 1), (.39, 1), (LAND, 0), (1, 0)); s = key(u, (0, 0), (.39, 0), (LAND, 1), (.66, 1), (.86, 0), (1, 0)); im = float(ss(.08, .34, u)) if u < .62 else float(ss(.98, .72, u)); sh = 0 if u < .40 else 3.4 * float(ss(.40, .52, u)) if u < .62 else 3.4 * float(ss(.92, .62, u)); body(p, 0, .06 * a - .16 * s, .12 * a - .05 * s, -5 * a + 13 * s, 0, -8 * a + 8 * s, -8 * a + 3 * s, (2 * a + 3 * s, 8 * a - 8 * s, 0)); dress(p, u, (-3 * a + 12 * s, 0), 2 * a + 7 * s, 2, 1, 8 * a - 6 * s, (24 * s - 6 * a, 0), 1.2); clock(p, u, turn_=30 * float(ss(.05, .36, u)) if u < .7 else 30, spread=.10 * a, aim_=im, shoot=sh); arms(p, u, mixa(LOWM, ASIDE, max(a, s)), path(u, ((0, REST), (.24, UPR), (.39, UPR), (LAND, FWD), (.66, FWD), (1, REST))), 2, 1, 14 * s); quiet(p, u, 1, a)
r.clip('frost_lances', 2.9, lances, False); r.clip('attack', 2.0, lances, False)
def sweep(u, p):
    """the back of the hand, as one sends a servant from the room; gown and cloak go with it"""
    a = key(u, (0, 0), (.28, 1), (.37, 1), (.50, -1), (.64, -1.05), (1, 0)); s = bump(u, .36, .46, .86); IN_ = ((.12, -.46, .12), (.85, -.35, .30), (0, .4, -.9), (-.8, -.2, -.8)); OUT_ = ((-.70, -.42, .16), (-.86, -.42, .20), (.2, -.3, -.9), (-1, .3, -.3)); body(p, .05 * a, -.10 * s, .05 * s, 2 + 6 * s, -4 * a, 24 * a, 0, (0, -12 * a, 3 * a)); dress(p, u, (6 * s, 14 * a * s), 13 * s, 1, 1, 26 * a, (12 * s, 16 * a), 1, (0, -16 * a), (6 * s, 20 * a)); clock(p, u, spread=.12 * s); arms(p, u, mixa(LOWM, ASIDE, s), path(u, ((0, REST), (.28, IN_), (.37, IN_), (LAND + .02, mixa(IN_, OUT_, .75)), (.56, OUT_), (.66, OUT_), (1, REST))), 1, 1, 10 * s); quiet(p, u)
r.clip('attack2', 1.8, sweep, False)
def floor(u, p):
    """rises, gathers her gown; sinks, and lays the winter on the floor with one flat hand: the plates of the gown open like a flower"""
    a = key(u, (0, 0), (.27, 1), (.385, 1.05), (LAND, 0), (1, 0)); s = key(u, (0, 0), (.39, 0), (LAND, 1), (.72, 1), (.95, 0), (1, 0)); DN = ((-.40, -.62, -.62), (-.10, -.90, -.18), (0, .15, -1), (-1, .3, .3)); TOP = ((-.36, -.34, .62), (-.05, -.40, .90), (0, -.95, -.35), (-1, .1, .0)); body(p, 0, .04 * a - .10 * s, .26 * a - .34 * s, -4 * a + 24 * s, 3 * s, 0, -7 * a + 6 * s, (-2 * a - 12 * s, 0, 5 * s)); dress(p, u, (0, 0), -7 * a + 40 * s + 1.5 * S_(u * 24) * bump(u, .45, .48, .62), 1, 1, -14 * a + 14 * s, (-8 * a + 26 * s, 0), 1.4, (6 * a, 0), (12 * s, -30 * s)); clock(p, u, turn_=-60 * float(ss(.30, .55, u)), spread=.05 * a + .16 * s); arms(p, u, mixa(mixa(LOWM, ((.52, -.10, .10), (.35, -.30, .88), (-1, .2, .3), (1, .7, -.2)), max(0, min(1, a))), ((.58, -.20, .02), (.55, -.45, .70), (-1, .2, .3), (1, .7, -.2)), s), path(u, ((0, REST), (.27, TOP), (.385, TOP), (LAND, DN), (.72, DN), (1, REST))), 1, 1.2); quiet(p, u, 1, s)
r.clip('ice_floor', 2.7, floor, False)
SHOW = ((.26, -.86, .20), (.0, -.10, 1), (1, .12, 0), (1, .3, -.5)); KEEP = ((.06, -.34, .04), (-.25, -.10, .96), (-1, -.3, 0), (1, .4, -.5))
def tomb(u, p):
    """holds the mirror out to you at arm's length: look. Then she takes it to her breast, and you are in it"""
    a = float(ss(.06, .28, u)) if u < .39 else float(ss(LAND + .01, .39, u)); s = float(ss(.40, LAND, u) * ss(.98, .84, u)); sh = S_(u * 22) * .4 * bump(u, .24, .36, .42); body(p, 0, -.12 * a + .08 * s, .05 * a - .03 * s, 9 * a + 2 * s, 0, -9 * a, -3 * a + 7 * s, (-4 * a + 16 * s, 9 * a, 13 * s)); dress(p, u, (10 * a - 8 * s, 0), -3 * a - 5 * s, 2, 1, -8 * a, (16 * a - 10 * s, 0), 1.2); clock(p, u, turn_=90 * float(ss(.38, .50, u)), spread=.08 * a - .10 * s); arms(p, u, path(u, ((0, LOWM), (.28, SHOW), (.39, SHOW), (LAND, KEEP), (.82, KEEP), (1, LOWM))), path(u, ((0, REST), (.28, ((-.44, -.36, .20), (-.35, -.70, .60), (.3, -.7, -.6), (-1, .4, -.3))), (.39, ((-.44, -.36, .20), (-.35, -.70, .60), (.3, -.7, -.6), (-1, .4, -.3))), (LAND, ((-.02, -.38, .06), (.80, -.25, .50), (.1, .95, .2), (-1, .3, -.6))), (.82, ((-.02, -.38, .06), (.80, -.25, .50), (.1, .95, .2), (-1, .3, -.6))), (1, REST))), 2); quiet(p, u, 1, s)
r.clip('ice_tomb', 3.5, tomb, False)
RAISE = lambda x, q: ((.56 * x, -.24, .56 + q), (.20 * x, -.20, .96), (-1 * x if x > 0 else .5, -.6, 0), (1 * x, .4, -.2))
def cast(u, p):      # the wheel swings to and fro like a clock's balance: so the clip goes round without a jump
    w = S_(u); body(p, 0, 0, .12 + .03 * w, -4, 0, 2 * w, -7, (-10, 0, 3 * w)); dress(p, u, (0, 0), 8 + 2 * w, 1, 1.5, 8, (14, 0), 2.0, (4, 0)); clock(p, u, turn_=40 * S_(u), spread=.10 + .04 * w); arms(p, u, RAISE(1, .03 * w), RAISE(-1, -.03 * w), 1, 1.6); quiet(p, u, 1, 1)
r.clip('cast', 2.0, cast)
def go(u, p): s = key(u, (0, 0), (.32, 1), (1, 0)); body(p, 0, -.12 * s, .12 * (1 - u), -4 + 14 * s, 0, 0, -7 + 7 * s, (-10 + 8 * s, 0, 0)); dress(p, u, (8 * s, 0), 8 * (1 - u) + 8 * s, 1, 1, 0, (14, 0)); clock(p, u, spread=.10 * (1 - u) + .12 * s); arms(p, u, mixa(RAISE(1, 0), ASIDE, s), mixa(RAISE(-1, 0), FWD, s), 1, 1, 12 * s); quiet(p, u, 1, s)
r.clip('cast_go', .5, go, False)
def enter(u, p):
    """she has her back half turned, and the mirror up. Somebody warm has come in. She lowers it, turns, and bows her head a very little"""
    k = float(ss(.52, .26, u)); w = float(ss(.42, .66, u) * ss(.98, .84, u)); b = bump(u, .60, .76, .96); body(p, 0, 0, .03 * S_(u * 2), 2 * k + 5 * b, 0, -46 * k, 0, (11 * k + 12 * b, -10 * k, 8 * k - 5 * b)); dress(p, u, (0, 0), 3 * w, 2, 1, -12 * float(ss(.70, .34, u)), (6 * w, 0), 1.2, (0, 30 * float(ss(.8, .4, u)))); clock(p, u, spread=.05 * w); arms(p, u, mixa(LOWM, LOOK, k), mixa(mixa(REST, TOUCH, k), ((-.58, -.34, -.06), (-.55, -.70, .10), (.2, -.35, .9), (-1, .6, -.2)), w), 2); quiet(p, u, 1, w)
r.clip('enter', 2.4, enter, False)
def roar(u, p):
    """Then stay! The arms fly open, every plate and every hour stands on end"""
    c = bump(u, 0, .20, .36); s = float(ss(.24, .42, u) * ss(1, .82, u)); sh = S_(u * 22) * s; body(p, .006 * sh, .04 * c - .10 * s, -.10 * c + .22 * s, 12 * c + 4 * s, .4 * sh, 0, 6 * c - 12 * s, (14 * c - 12 * s, 0, 0)); dress(p, u, (0, 0), -8 * c + 30 * s + sh, 3, 1.4, 14 * s, (40 * s, 0), 2.4, (8 * s, 0), (24 * s, -20 * s)); clock(p, u, turn_=120 * float(ss(.2, .8, u)), spread=-.06 * c + .34 * s); O_ = ((.74, -.22, .34), (.40, -.20, .90), (-1, -.3, .3), (1, .5, -.2)); arms(p, u, mixa(LOWM, O_, s), mixa(REST, ((-.76, -.24, .32), (-.75, -.30, .58), (.3, -.9, .2), (-1, .5, -.2)), s), 3, 2, 16 * s); quiet(p, u, 1, s)
r.clip('roar', 1.6, roar, False)
def hit(u, p): q = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); body(p, 0, .10 * q, .02 * q, -9 * q, 3 * q, 12 * q, 0, (8 * q, 14 * q, 10 * q)); dress(p, u, (-10 * q, 0), 3 * q, 1, 1, 6 * q, (-14 * q, 0)); clock(p, u, spread=.12 * q); arms(p, u, mixa(LOWM, KEEP, q), mixa(REST, ((-.34, -.52, .30), (.10, -.60, .75), (.2, -.8, -.5), (-1, .4, -.2)), q), 1, 1); quiet(p, u)
r.clip('hit', .55, hit, False)
def death(u, p):
    """It thaws. The hands of the clock go on; the hours drop one by one; she lifts a hand to her ear, sinks into her gown, and listens"""
    th = float(ss(.04, .9, u)); s = float(ss(.26, .78, u)); lis = float(ss(.10, .28, u)); nod = float(ss(.74, .96, u)); body(p, 0, .05 * s, -1.20 * s, 5 * s, 3 * lis, 0, 4 * s, (5 * s + 10 * nod, -12 * lis, 15 * lis + 6 * nod)); fl = float(ss(.24, .80, u))
    for i, a in enumerate(AN):
        M = [];
        for j in range(3): f_ = float(ss(.22 + .05 * j, .72 + .05 * j, u)); M.append(rz(12 * f_) @ about(V(math.cos(a), math.sin(a), 0), -(36, 68, 71)[j] * f_))
        turns(p, ['k%d%d' % (i, j) for j in range(3)], M)
    for c, x in (('a', -1), ('b', 0), ('c', 1)): turns(p, HN[c], [rz(-10 * x * s) @ rx((0, 22, 48, 58)[j] * s + 5 * S_(u * 2, -.14 * j + .27 * x) * (1 - s)) for j in range(4)])
    trail(p, [rx((40, 42, 8, 6)[j] * s) for j in range(4)], .10); turns(p, ['k_%d' % j for j in range(4)], [ry(-(4, 14, 40, 52)[j] * s) @ rx((8, 16, 20, 20)[j] * s) for j in range(4)])
    G = glob(p, 'clock'); cz = place(p, 'clock'); dn = float(ss(.48, .74, u)); tilt(p, 'clock', _m._part(G.T, .9)); setw(p, 'clock', lerp(cz, V(.0, 1.10, .14), dn), orth(np.eye(3) * (1 - dn) + rx(-84) * dn)); p.R['minute'] = ry(30 * min(1, th * 1.6) + 330 * th); p.R['hour'] = ry(2.5 + 28 * th)
    for i in range(12):
        t0 = .12 + .030 * ((i * 5) % 12); k = float(np.clip((u - t0) / .16, 0, 1))
        if k <= 0: continue
        a = TAU * i / 12; d = V(math.sin(a), 0, math.cos(a)); P0 = CC + d * .98; h = .07 * math.sin(math.pi * float(np.clip((u - t0 - .16) / .09, 0, 1))); E_ = V(P0[0] * 1.45 + .12 * math.sin(i * 3.1), .95 + .35 * math.cos(i * 2.3), .06); m_ = float(ss(0, 1, k)); setw(p, 'l%d' % i, V(lerp(P0[0], E_[0], k), lerp(P0[1], E_[1], k), lerp(P0[2], E_[2], k * k) + h), orth(np.eye(3) * (1 - m_) + least(d, unit(V(math.sin(i * 2.4), math.cos(i * 2.4), .05))) * m_))
    EAR = ((-.30, -.16, .52), (.10, -.10, .98), (.95, .1, .1), (-1, .1, -.6)); arms(p, u, mixa(LOWM, ((.26, -.42, -.10), (-.1, -.85, .35), (-.3, .2, 1), (1, .5, -.1)), s), mixa(REST, EAR, lis), 1, 1 - s); p.move('flames', 0, 0, .012 * S_(u * 7) * th); p.move('heart', 0, -.02 * th, 0)
r.clip('death', 3.0, death, False)
lands(r, 'attack', 'attack2', 'frost_lances', 'ice_floor', 'ice_tomb'); q = r.posed('idle', 0); print('    in idle: from %.2f to %.2f m high' % (q[:, 2].min(), q[:, 2].max())); q = r.posed('death', len(r.clips['death'][0]) - 1); lo_ = np.argsort(q[:, 2])[:400:40]; print('    lowest', np.round(q[lo_], 2).tolist()); print('    dead: from %.2f to %.2f' % (q[:, 2].min(), q[:, 2].max())); r.save(OUT)
