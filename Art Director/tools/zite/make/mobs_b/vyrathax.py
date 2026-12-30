"""vyrathax, the Stormwing, mother of all wyverns, the Stormnest: broad as a barn, storm blue and copper, molten in the seams, bull's horns. She walks on the wrists of her wings; the storm hangs about her neck like a ruff. On one horn turns the weathercock of a tower she once flew too near. 5 m high, 14 m from wing to wing."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wyvern import *; from wyvern import _fr
OUT = args()[0]; BL, ID, SK, CO, CP, MO, YE, CY, VI = '#2f6be0', '#2b2f9c', '#6fa8ff', '#ff9a4e', '#c9562f', '#ff7a1e', '#ffd84a', '#8ff2ff', '#6a3fc0'
b = Wyvern(dict(hips=(0, 1.40, 2.12), spine=(0, .40, 2.42), chest=(0, -.75, 2.70), neck1=(0, -1.50, 3.02), neck2=(0, -2.05, 3.46), neck3=(0, -2.42, 3.92), head=(0, -2.72, 4.18)),
    [(0, 2.05, 2.06), (0, 2.85, 1.92), (0, 3.65, 1.68), (0, 4.42, 1.44), (0, 5.15, 1.26), (0, 5.85, 1.16), (0, 6.50, 1.16), (0, 7.10, 1.24)], [(.66, 1.30, 1.98), (.98, .42, 1.30), (.92, 1.36, .66), (.95, .74, .15), (.95, .26, .08)],
    dict(S=(.74, -.72, 2.96), E=(2.10, -.10, 3.46), W=(3.72, -1.02, 3.62), F1=(7.10, -1.30, 3.30), M1=(5.50, -1.55, 3.72), F2=(6.75, 1.15, 3.12), M2=(5.35, -.05, 3.62), F3=(5.65, 2.95, 2.96), M3=(4.80, .95, 3.48), F4=(3.95, 3.70, 2.80), M4=(4.00, 1.35, 3.34)), 4, .32, 2.4)
J = b.J; HD = J['head']; d = 1.22; Z = lambda x, y, z: HD + V(x, y, z) * d; parts = []; add = lambda s, w: parts.append((s, w))
b.bone('jaw', 'head', Z(0, -.02, -.10), Z(0, -.80, -.20), .15); b.pair('lid', 'head', Z(.262, -.300, .150), None); HV = Z(1.02, .02, .50); b.bone('vane', 'head', HV, HV + V(0, 0, .6), None)
NC = J['neck1'] + V(0, .28, .16); CA = [(-34, .62), (12, .74), (52, .66), (90, .70), (128, .66), (168, .74), (214, .62)]; CC = [NC + V(math.cos(math.radians(a)) * 1.02, .10 * math.cos(i * 2.1) + .16 * math.sin(math.radians(a)), math.sin(math.radians(a)) * .74) for i, (a, r) in enumerate(CA)]
for i, c in enumerate(CC): b.bone('cloud%d' % i, 'chest' if i in (0, 1, 5, 6) else 'neck1', c, None)
for i in range(len(CC)): b.bone('bolt%d' % i, 'cloud%d' % i, CC[i], None)
b.poses(); q = b.w
# ---- flesh
v_ = .046; f = Field((-1.6, -3.3, .0), (1.6, 7.3, 4.6), v_); f.ell((0, -.62, 2.66), (.98, 1.05, .90)); f.ell((0, -.85, 2.50), (.78, .80, .80), .25); f.ell((0, .45, 2.40), (.86, 1.05, .80), .35); f.ell((0, 1.35, 2.12), (.82, .85, .72), .35); f.chain([(0, -1.05, 2.86), J['neck1'], J['neck2'], J['neck3'], HD + V(0, .05, -.02)], [.80, .62, .47, .40, .42], .25); f.chain([(0, 1.6, 2.1), *b.T[:-1], b.T[-1]], [.66, .58, .46, .37, .30, .24, .18, .13, .08], .20); f.ell((0, -.35, 3.30), (.62, .80, .34), .25)
for x in (1, -1): X = V(x, 1, 1); L = [k * X for k in b.L]; f.ell(b.w.pts['S'] * X + V(-.04 * x, .06, -.06), (.50, .62, .50), .20); f.chain([L[0] + V(0, .05, .02), lerp(L[0], L[1], .5) + V(.05 * x, .06, 0), L[1]], [.62, .50, .30], .20); f.chain([L[1], lerp(L[1], L[2], .4) + V(0, .06, 0), L[2]], [.29, .25, .155], .10); f.chain([L[2], L[3] + V(0, .02, .08)], [.155, .17], .06)
body = blob(f, 9800, BL, 1); p_, n = body.p, body.normals(); ax = np.abs(p_[:, 0]); low = ss(-.12, -.62, n[:, 2] + .50 * np.minimum(0, n[:, 1] + .1)) * ss(.80, .55, ax) * ss(1.15, 1.45, p_[:, 2]); s_ = np.where(p_[:, 1] < -1.2, p_[:, 1] * .7 - p_[:, 2] * .8, p_[:, 1] - 1.0)
bars = .5 + .5 * np.sin(s_ * 10.5); spots(body, ID, 4, 1.5, .34, .08, ss(-.3, .5, n[:, 2]) * .8); dye(body, ID, ss(.35, .95, n[:, 2]) * .6); dye(body, SK, ss(.25, -.35, n[:, 2]) * (1 - low) * .45); dye(body, CO, low); dye(body, CP, low * ss(.55, .20, bars)); mo = low * ss(.16, .05, bars); dye(body, YE, mo); body.a = np.minimum(body.a, 1 - .72 * mo); dye(body, CP, ss(1.05, .35, p_[:, 2]) * (ax > .5) * .9); dye(body, CP, ss(5.2, 6.8, p_[:, 1]) * .9)
W = b.smooth(body, b.weigh(body, but=('jaw', 'head', 'vane', 'lidL', 'lidR', *['cloud%d' % i for i in range(7)], *['bolt%d' % i for i in range(7)], *b.wb), tau=.13), 4); hw = ss(HD[1] + .35, HD[1] + .05, p_[:, 1]) * (p_[:, 2] > 3.2); W = W * (1 - hw); W[b.ix('head')] += hw; add(body, W); TR = BVHTree.FromPolygons(body.p.tolist(), body.f.tolist())
def ray(c, dr, far=2.4): dr = unit(dr); h_ = TR.ray_cast(Vec(np.asarray(c, float) + dr * far), Vec(-dr), far * 1.2); return np.array(h_[0]) if h_[0] is not None else np.asarray(c, float) + dr * .5
def on_(s): return W[:, near(body, s.p)]
# seams in which she is still molten
g = rng(3)
for x in (1, -1):
    for (y, z), P in (((-.75, 2.95), [(-.5, .10), (-.2, -.06), (.05, .08), (.35, -.10), (.55, .02)]), ((-.35, 2.45), [(-.45, -.15), (-.15, .05), (.1, -.10), (.45, .12)]), ((.55, 2.65), [(-.5, .05), (-.2, -.12), (.15, .06), (.5, -.08)]), ((1.35, 2.25), [(-.4, .22), (-.15, .02), (.12, .14), (.42, -.12)]), ((1.0, 1.75), [(-.2, .25), (.0, .02), (-.08, -.2)]), ((-1.75, 3.35), [(-.3, .14), (0, -.02), (.3, .10)]), ((2.7, 2.0), [(-.5, .05), (-.1, -.07), (.25, .05), (.6, -.04)])):
        P2 = [(px * (1 if x < 0 else -1), pz) for px, pz in P]; st = stroke(P2, [.01, .075, .055, .07, .01], MO, .22, 9); dye(st, YE, (np.arange(len(st.p)) % 4 < 2) * .7); o = lay(body, st, (0, y, z), (x, 0, .12), lift=.012, far=2.2); add(o, on_(o)) if o is not None else None
# ---- the head: a bull, a forge, a queen
f = Field(Z(-.75, -1.40, -.40), Z(.75, .60, .72), .030); f.ell(Z(0, .06, .08), V(.40, .38, .28) * d); f.chain([Z(0, -.18, .06), Z(0, -.62, .01), Z(0, -1.00, -.01)], [.32 * d, .255 * d, .235 * d], .14 * d, flat=.78); f.ell(Z(0, -1.06, .08), V(.215, .14, .11) * d, .07 * d); f.limb(Z(0, -.30, .22), Z(0, -.92, .13), .09 * d, .07 * d, .08 * d)
for x in (1, -1): f.limb(Z(.13 * x, -.52, .22), Z(.42 * x, -.02, .33), .062 * d, .115 * d, .05 * d); f.ell(Z(.31 * x, .02, -.03), V(.16, .26, .18) * d, .10 * d); f.ell(Z(.262 * x, -.300, .145), V(.095, .115, .085) * d, .03 * d, cut=True); f.ell(Z(.110 * x, -1.175, .115), V(.042, .06, .036) * d, .02 * d, cut=True)
f.halve(2, HD[2] - .085 * d, 1); hd = blob(f, 2000, BL); k = (hd.p - HD) / d; n = hd.normals(); spots(hd, ID, 7, 3.0, .32, .07, ss(.0, .15, k[:, 2]) * .8); dye(hd, ID, ss(.4, .95, n[:, 2]) * .5); dye(hd, CO, ss(.02, -.07, k[:, 2]) * .8); dye(hd, CP, np.exp(-((k - V(0, -1.12, .08)) ** 2).sum(1) / .035) * .85); dye(hd, '#7a1f5a', ss(-.6, -.95, n[:, 2]) * ss(-.05, -.075, k[:, 2])); add(hd, 'head')
f = Field(Z(-.60, -1.32, -.60), Z(.60, .30, .02), .028); f.chain([Z(0, .04, -.16), Z(0, -.50, -.21), Z(0, -.98, -.19)], [.33 * d, .245 * d, .205 * d], .12 * d, flat=.60); [f.limb(Z(.22 * x, -.05, -.16), Z(.17 * x, -.85, -.19), .11 * d, .08 * d, .06 * d) for x in (1, -1)]; f.halve(2, HD[2] - .110 * d, -1); jw = blob(f, 760, CO); k = (jw.p - HD) / d; dye(jw, '#b8306a', ss(-.135, -.115, k[:, 2])); mt = ss(-.135, -.115, k[:, 2]) * np.exp(-((k[:, 0] / .14) ** 2)) * ss(.0, -.3, k[:, 1]) * ss(-1.0, -.7, k[:, 1]); dye(jw, YE, mt); jw.a = np.minimum(jw.a, 1 - .65 * mt); dye(jw, CP, ss(-.20, -.32, k[:, 2]) * .8); dye(jw, BL, ss(-.5, .05, k[:, 1]) * ss(-.13, -.17, k[:, 2]) * .9); add(jw, 'jaw')
add(lock([Z(0, -.10, -.130), Z(0, -.45, -.105), Z(0, -.80, -.125), Z(0, -.96, -.100)], [.16 * d, .20 * d, .13 * d, .02], [.05 * d, .055 * d, .04 * d, .01], (0, 0, 1), '#ff6f8f', None, 7, .25, 6), 'jaw')
for x in (1, -1):
    for j, (y, l, w) in enumerate(((-1.12, .10, .115), (-1.02, .24, .185), (-.86, .11, .215), (-.72, .16, .235), (-.58, .11, .255), (-.45, .13, .275), (-.32, .09, .29))): add(horn([Z(w * x, y, -.055), Z(w * x * 1.06, y - .01, -.055 - l * .6), Z(w * x * .97, y - .03, -.055 - l)], .034 * d * (1 + l * 1.3), 6, '#fff0d8', 3), 'head')
    for j, (y, l, w) in enumerate(((-1.06, .22, .120), (-.94, .10, .165), (-.79, .13, .19), (-.65, .10, .21), (-.51, .11, .235), (-.38, .08, .25))): add(horn([Z(w * x, y, -.135), Z(w * x * 1.10, y - .02, -.135 + l * .6), Z(w * x * 1.04, y - .02, -.135 + l)], .030 * d * (1 + l * 1.3), 6, '#fff0d8', 3), 'jaw')
    c = Z(.262 * x, -.300, .150); add(eye(c, .098 * d, (.75 * x, -1, .02), '#7ff0ff', '#eafcff', .30, 2.6, .10, ID, .36, True, .95), 'head'); l_ = ball((0, 0, 0), .106 * d, ID, 11, 7); l_.f = l_.f[(l_.p[l_.f][:, :, 2] > -.002).all(1)]; l_.n = None; add(at(l_, c, R(0, 0, 30 * x) @ R(-14, 0, 0)), 'lid' + ('L' if x > 0 else 'R'))
    h_ = horn([Z(.30 * x, .06, .26), Z(.70 * x, .20, .36), Z(1.12 * x, .02, .46), Z(1.34 * x, -.46, .74), Z(1.24 * x, -.84, 1.08)], .165 * d, 11, CO, 18, .04, 7); t = np.clip((np.abs(h_.p[:, 0] - HD[0]) / d - .3) / .95, 0, 1); t2 = ss(.50, 1.05, (h_.p[:, 2] - HD[2]) / d); h_ = metal(h_, 'copper'); dye(h_, CP, ss(.35, .0, t) * .7); dye(h_, YE, t2 * .95); h_.a = 1 - .60 * t2; add(h_, 'head')
    h_ = horn([Z(.26 * x, .24, .20), Z(.46 * x, .62, .38), Z(.54 * x, 1.02, .44), Z(.44 * x, 1.40, .70)], .100 * d, 9, CP, 11, .05, 5); dye(h_, CO, ss(.5, 1.4, (h_.p[:, 1] - HD[1]) / d)); add(h_, 'head')
    for j, (y, z, l, r_) in enumerate(((.16, -.02, .44, .072), (.05, -.15, .38, .064), (-.12, -.24, .28, .052))): o = Z(.36 * x - .02 * j * x, y, z); dr = unit(V(.55 * x, 1, -.15 - .25 * j)); add(horn([o, o + dr * l * .5 * d + V(0, 0, .02), o + dr * l * d + V(0, 0, .07 * d)], r_ * d, 7, CO, 6), 'jaw' if j == 2 else 'head')
add(horn([Z(0, -1.02, .15), Z(0, -1.16, .34), Z(0, -1.10, .56)], .090 * d, 9, CO, 9, .05, 3), 'head'); add(horn([Z(0, -.80, .19), Z(0, -.86, .29), Z(0, -.82, .38)], .055 * d, 7, CO, 5), 'head')
# ---- the weathercock
CK = [(-.30, .30), (-.36, .52), (-.27, .66), (-.13, .62), (-.10, .44), (.02, .40), (.10, .52), (.10, .70), (.16, .80), (.27, .78), (.38, .70), (.28, .67), (.27, .50), (.22, .30), (.10, .20), (.03, .19), (-.12, .20)]; ck = metal(slab([(-x, z) for x, z in CK][::-1], .045, .014, 'gold'), 'gold'); cb = slab([(-.14, .80), (-.17, .90), (-.21, .84), (-.25, .90), (-.28, .81), (-.27, .76)], .05, .010, 'red'); ar = metal(fuse([pipe([(-.46, 0, .12), (.40, 0, .12)], .018, 5, 1, 'gold'), slab([(-.62, .12), (-.44, .03), (-.44, .21)], .04, .008, 'gold'), slab([(.52, .02), (.42, .12), (.52, .22), (.36, .22), (.28, .12), (.36, .02)], .03, .006, 'gold')]), 'gold'); po = metal(pipe([(0, 0, -.24), (0, 0, .24)], .024, 6, 2, 'copper'), 'copper'); eyk = ball((-.21, -.03, .73), .022, 'ink', 6, 4)
for s in (ck, cb, ar, eyk): add(at(s, HV, k=1.15), 'vane')
add(at(po, HV, R(0, -6, 0), 1.15), 'head')
# ---- two rows of plates, copper to the edge and there aglow
LN = [HD + V(0, .30, .05), J['neck3'], J['neck2'], J['neck1'], J['chest'], J['spine'], J['hips'], *b.T]; BN = ['neck3', 'neck3', 'neck2', 'neck1', 'chest', 'spine', 'hips'] + ['tail%d' % (i + 1) for i in range(b.nt)]; Ls = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(LN), axis=0), axis=1))])
def along(t): dd = t * Ls[-1]; k = min(len(LN) - 2, int(np.searchsorted(Ls, dd, 'right') - 1)); u = (dd - Ls[k]) / (Ls[k + 1] - Ls[k]); return lerp(LN[k], LN[k + 1], u), unit(LN[k + 1] - LN[k]), BN[k]
for i, t in enumerate(np.linspace(.03, .92, 19)):
    c, al, bn = along(t); size = .30 + .62 * math.exp(-((t - .30) / .17) ** 2) + .10 * (1 - t)
    for x in (1, -1):
        if i % 2 == (x > 0) and t > .62: continue
        up_ = V(.46 * x * (1 if t < .75 else .5), 0, 1); up_ = unit(up_ - al * (up_ @ al)); o = ray(c, up_); s = slab([(-.30, 0), (.26, 0), (.40, .42), (.62, 1.0), (.12, .72), (-.20, .40)], .16, .05, CP, detail=1); hh = s.p[:, 2].copy(); s = metal(s, 'copper'); dye(s, CP, ss(.45, .0, hh) * .6); e = ss(.70, .98, hh); dye(s, YE, e); s.a = 1 - .55 * e; y_ = al; z_ = up_; x_ = np.cross(y_, z_); add(at(s, o - up_ * .07, np.stack([y_, np.cross(z_, y_), z_], 1), size), bn)
# ---- the tail's end: three tines, the spark between them
e = b.T[-1]; tl = 'tail%d' % b.nt
for a, l in ((0, .95), (34, .80), (-34, .80)): dr = V(math.sin(math.radians(a)), math.cos(math.radians(a)), .10); h_ = metal(horn([e - V(0, .12, 0), e + dr * l * .5 + V(math.sin(math.radians(a)) * .12, 0, .02), e + V(dr[0] * .72, dr[1], .16) * l], .110, 8, CO, 8, .05, 3), 'copper'); t = ss(.45, 1.0, np.linalg.norm(h_.p - e, axis=1) / l); dye(h_, YE, t); h_.a = 1 - .55 * t; add(h_, tl)
add(shine(e + V(0, .62, .10), .085, CY, .06, 8, 6), tl)
# ---- wings: a storm sky with lightning standing in it
def paint(s): dye(s, ID, 1); dye(s, VI, ss(.0, .5, s.u) * .75); dye(s, '#c46ae8', ss(.45, .95, s.u) * .75); dye(s, CO, ss(.80, 1.0, s.u) * .85); dye(s, BL, ss(.55, 1.0, s.rib) * ss(.95, .3, s.u) * .7); s.a[:] = .90
parts += b.sheets(V(.55, 1.30, 2.30), 3.3, nu=7, nv=4, scallop=.17, sag=.035, paint=paint); parts += b.ribs(BL, .115, CO, 9, CO, claws=0, seg=11)
P = b.w.pts
for i, (v, us, w) in enumerate((((1, .5), (.10, .30, .46, .64, .86), .085), ((2, .45), (.08, .26, .44, .66, .88), .085), ((3, .5), (.10, .30, .50, .68, .86), .080))):      # lightning on the skin, above and below
    k_, v0 = v; c = [lerp(b.fpt(k_, u), b.fpt(k_ + 1, u), v0 + (.17 if j % 2 else -.17)) - V(0, 0, .035 * 3.3 * math.sin(math.pi * v0) * math.sin(math.pi * min(1, u * .8 + .1)) * .7) for j, u in enumerate(us)]
    for sg in (1, -1):
        S, F_, wt = [], [], []
        for j, (c_, u) in enumerate(zip(c, us)): dr = unit(c[min(j + 1, len(c) - 1)] - c[max(j - 1, 0)]); sd = np.cross(dr, V(0, 0, 1)); ww = w * (.25 if j in (0, len(c) - 1) else 1); S += [c_ - sd * ww + V(0, 0, .035 * sg), c_ + sd * ww + V(0, 0, .035 * sg)]; vv = v0 + (.17 if j % 2 else -.17); dd = {}; [dd.__setitem__(a, dd.get(a, 0) + q_ * z) for D, z in ((b._fw(k_, u), 1 - vv), (b._fw(k_ + 1, u), vv)) for a, q_ in D.items()]; wt += [dd, dd]
        for j in range(len(c) - 1): a = 2 * j; F_ += [(a, a + 1, a + 3), (a, a + 3, a + 2)]
        s = Skin(np.array(S), np.array(F_) if sg > 0 else np.array(F_)[:, ::-1]); s = paint_(s, CY); s.a[:] = .10; s.f = s.f if s.normals()[:, 2].mean() * sg > 0 else s.f[:, ::-1]; s.n = None; X = np.zeros((len(b.order), len(s.p)))
        for j, dd in enumerate(wt):
            for nm, z in dd.items(): X[b.ix(nm), j] += z
        b.both_(parts, s, X)
WR = P['W']; Dw = unit(P['W'] - P['E'])
for j, a in enumerate((-26, 0, 26)):      # the wrists are her forefeet
    o = WR + Dw * .10 + V(0, 0, .11 * (j - 1)); dr = unit(V(-.10, -1, .55 * (j - 1))); k_ = pipe([WR, o + dr * .26, o + dr * .50 + Dw * .02], [.19, .16, .115], 8, 3, CP, ends=('round', 'round')); b.both_(parts, k_, 'foreL'); b.both_(parts, horn([o + dr * .44, o + dr * .68 + Dw * .02, o + dr * .86 + Dw * .20], .105, 7, '#ffe2b8', 5), 'foreL')
b.both_(parts, horn([WR - Dw * .10 + V(0, .05, 0), WR - Dw * .30 + V(.12, .22, .18), WR - Dw * .62 + V(.2, .26, .30)], .12, 8, CO, 8, .05, 3), 'foreL')
for u, sz in ((.22, .52), (.48, .62), (.74, .50)): o = lerp(P['E'], P['W'], u) + V(0, 0, .12); s = slab([(-.42, 0), (.42, 0), (.30, .30), (.0, .46), (-.30, .30)], .18, .06, CP, detail=1); hh = s.p[:, 2].copy(); s = metal(s, 'copper'); dye(s, CO, ss(.2, .45, hh) * .8); b.both_(parts, at(s, o, np.stack([Dw, np.cross(V(0, 0, 1), Dw), V(0, 0, 1)], 1), sz), 'foreL')
b.both_(parts, metal(horn([P['E'] + V(0, .10, .02), P['E'] + V(.10, .42, .14), P['E'] + V(.10, .80, .10)], .15, 8, CO, 7, .05, 2), 'copper'), {'wingL': .5, 'foreL': .5})
# ---- hind feet
for x, s in ((1, 'L'), (-1, 'R')):
    o = b.head['to' + s]; f = Field(o - V(.55, .85, .20), o + V(.55, .50, .40), .034); f.ell(o + V(0, .02, .05), (.25, .27, .18)); C_ = []
    for a in (-27, 0, 27): dr = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); e = o + dr * .56 - V(0, 0, .035); f.chain([o + dr * .14, o + dr * .36 + V(0, 0, .055), e], [.155, .145, .125], .07); C_.append((e, dr))
    f.halve(2, .006, 1); ft = blob(f, 460, CP); dye(ft, BL, ss(.15, .42, ft.p[:, 2]) * .7); add(ft, b.share(ft, {'to' + s: ss(.08, -.08, ft.p[:, 1] - o[1]) + 1e-6, 'ft' + s: ss(-.08, .08, ft.p[:, 1] - o[1])})); [add(horn([e - dr * .02 + V(0, 0, .04), e + dr * .15 + V(0, 0, .05), e + dr * .28 - V(0, 0, .085)], .080, 7, '#ffe2b8', 5), 'to' + s) for e, dr in C_]; k_ = o + V(0, .26, -.01); add(horn([k_, k_ + V(0, .14, .06), k_ + V(0, .27, -.09)], .075, 7, '#ffe2b8', 4), 'ft' + s)
# ---- the storm she carries in with her
for i, (c, (a, r_)) in enumerate(zip(CC, CA)):
    g = rng(40 + i); f = Field(c - r_ * 1.75, c + r_ * 1.75, .052); f.ell(c, V(1, .82, .80) * r_ * .86)
    for j in range(6): t = j / 6 * TAU + g.uniform(-.4, .4); o = c + V(math.cos(t) * .62, g.uniform(-.5, .5), math.sin(t) * .50) * r_; f.ell(o, np.full(3, r_ * g.uniform(.42, .60)), .06)
    s = blob(f, 330, '#b9b2f4', 1); nn = s.normals(); h_ = (s.p[:, 2] - c[2]) / r_; dye(s, '#fbf6ff', ss(.1, .9, nn[:, 2]) * .95); dye(s, '#5a4cc4', ss(.0, -.9, nn[:, 2]) * .85); gl = np.exp(-(((s.p - c - V(0, -.3, -.5) * r_) / r_) ** 2).sum(1) / .20) * (i % 2 == 0); dye(s, CY, gl * .8); s.a = np.minimum(s.a, 1 - .45 * gl); add(s, 'cloud%d' % i)
    zz = [(0, 0), (.16, -.30), (-.02, -.34), (.18, -.78), (-.10, -.44), (.06, -.40), (-.12, -.04)]; zf = fan_([(x * 1.3, z * 1.25) for x, z in zz], '#f4feff', .03, 1); dye(zf, CY, ss(-.2, -.9, zf.p[:, 2]) * .7); zb = copy(zf); zb.f = zb.f[:, ::-1]; bo = fuse([zf, zb]); bo.n = None; bo.normals(); add(at(bo, c + V(0, 0, .40), k=.85), 'bolt%d' % i)
cost(parts, 12); b.one(parts, reach=.50, rays=14); b.marks['mouth'] = ('head', tuple(Z(0, -1.10, -.10)))
# ================================================================ movements
Wq = b.w; L1, L2 = np.linalg.norm(P['E'] - P['S']), np.linalg.norm(P['W'] - P['E']); GR = {'L': V(2.02, -1.42, .20), 'R': V(-2.02, -1.42, .20)}
FOLD = {1: ((.30, .60, .74), (1, -.15, -.2)), 2: ((.22, .72, .66), (1, -.15, -.2)), 3: ((.14, .84, .52), (1, -.10, -.1)), 4: ((.02, .95, .30), (1, 0, 0))}
def arms(p, at_=None, air=None, k=0.0, fold=1.0, **kw):
    """the wings: their wrists on the ground at GR + at_[side] = (x, y, z), or, k (one number or by side) of the way, in a pose of the air"""
    kk = k if isinstance(k, dict) else {'L': k, 'R': k}; Wq.pose(p, air or 'mantle', **kw); A = {n: p.R[n].copy() for n in b.wb}; G, P_ = where(b, p); g = G['chest']
    for s, x in (('L', 1), ('R', -1)):
        if kk[s] >= .999: continue
        X = np.diag([x, 1, 1]).astype(float); H = P_['wing' + s]; t = GR[s] + V(*(at_ or {}).get(s, (0, 0, 0))); D = t - H; l = min(np.linalg.norm(D), (L1 + L2) * .995); dn = unit(D); a = (L1 ** 2 - L2 ** 2 + l * l) / (2 * l); h = math.sqrt(max(0, L1 ** 2 - a * a)); po = V(.75 * x, .70, .25); po = unit(po - dn * (po @ dn)); E = H + dn * a + po * h; W_ = H + dn * l; loc = lambda v: X @ (g.T @ v); d1, d2 = loc(unit(E - H)), loc(unit(W_ - E)); n1 = loc(V(x, .1, .75)); n2 = loc(V(x, 0, .10)); M = {'wing': _fr(d1, n1), 'fore': _fr(d2, n2)}; b.reach_w = max(getattr(b, 'reach_w', 0), np.linalg.norm(D) - L1 - L2)
        for i in range(1, 5): fd, fn = FOLD[i]; M['fin%d' % i] = M['tin%d' % i] = _fr(loc(V(fd[0] * x, fd[1], fd[2])), loc(V(fn[0] * x, fn[1], fn[2])))
        par = {'chest': np.eye(3)}
        for n, pr, *_ in Wq.B: q_ = X @ (M[n] @ Wq.rest[n].T) @ X; par[n] = q_; R_ = par[pr].T @ q_; U_, _, Vt = np.linalg.svd(R_ * (1 - kk[s]) + A[n + s] * kk[s]); p.R[n + s] = U_ @ Vt
def lids(p, a): p.rot('lidL', 70 * a); p.rot('lidR', 70 * a)
def storm(p, u, n=1, a=1.0, wild=0.0, out=0.0, flash=None, spin=None):
    """the ruff of cloud rolls about her neck; wild: it swells and boils; flash: a list of moments (0..1) at which bolts stand out of it; the weathercock turns with it"""
    for i, (c, (an, r_)) in enumerate(zip(CC, CA)):
        dr = unit((c - NC) * [1, .3, 1]); w = .05 * a * S_(u * n, i * .29) + .30 * wild + .10 * wild * S_(u * n * 3, i * .37) - out; p.move('cloud%d' % i, *(dr * w + V(0, .06 * a * S_(u * n, i * .41), .04 * a * S_(u * n, .2 + i * .17)))); p.rot('cloud%d' % i, 0, 8 * a * S_(u * n, i * .23), 5 * a * S_(u * n, i * .31))
        z = max([bump(u, t - .025, t, t + .05) for j, t in enumerate(flash or ()) if (j * 3 + i) % 3 == 0] + [0]); p.move('bolt%d' % i, *(V(dr[0] * .9, -.35, -.75 if dr[2] < .5 else .25) * z)); p.rot('bolt%d' % i, 0, 0, 25 * dr[0])
    p.rot('vane', 0, spin if spin is not None else 26 * S_(u * n) + 12 * S_(u * n * 2, .2))
def neck(p, a1=0, a2=0, a3=0, hd=0, yaw=0, roll=0): b.necks(p, a1, a2, a3, hd, yaw, roll)
def idle(u, p):
    """she breathes like a bellows; looks one way, then the other; the weathercock screeches round in the wind of it, and she squints up at it"""
    lk = key(u, (0, 0), (.10, 0), (.20, 1), (.32, 1), (.42, 0), (.56, 0), (.66, -1), (.80, -.9), (.90, 0), (1, 0)); sq = bump(u, .60, .70, .84); br = S_(u * 2); p.move('hips', .06 * S_(u), 0, .02 * br); p.rot('hips', .8 * br, 0, -1.2 * S_(u)); p.rot('chest', -1.6 * S_(u * 2, .06)); neck(p, 3 * S_(u * 2, .12) - 4 * sq, -3 * S_(u * 2, .16), 2 * S_(u * 2, .2), 2 * S_(u * 2, .24) - 6 * sq, 42 * lk, 5 * lk - 9 * sq); p.rot('jaw', 3 + 2 * br + 9 * bump(u, .44, .50, .58)); b.tails(p, u, 9, 4); arms(p); b.feet(p); lids(p, .10 + .9 * max(bump(u, .05, .07, .09), bump(u, .47, .49, .51), bump(u, .88, .90, .92)) + .35 * sq); storm(p, u, 1, 1, .1 + .1 * br, 0, (.335, .355, .93), 120 * float(ss(.58, .70, u)) + 240 * float(ss(.70, .96, u)) + 20 * S_(u * 2) * (1 - bump(u, .55, .75, .98)))
b.clip('idle', 7.2, idle)
def step4(u, stride, lift, duty, ph=(.0, .5, .28, .78)):
    F_ = {}; A_ = {}
    for s, q_ in (('L', ph[0]), ('R', ph[1])): fw, up_, pi = step(u, q_, stride, lift, duty, 26, -10); F_[s] = (0, -fw, up_, pi)
    for s, q_ in (('L', ph[2]), ('R', ph[3])): fw, up_, _ = step(u, q_, stride, lift * 1.15, duty, 0, 0); A_[s] = (.10 * (1 if s == 'L' else -1) * up_, -fw, up_)
    return F_, A_
def walk(u, p): F_, A_ = step4(u, 1.75, .46, .64); p.move('hips', .07 * S_(u, .05), 0, .04 * S_(u * 2, .1) - .06); p.rot('hips', 1.4 * S_(u * 2, .2), 3 * S_(u, .2), 3 * S_(u, .05)); p.rot('spine', 0, -4 * S_(u, .2), -2 * S_(u)); p.rot('chest', -1.5 * S_(u * 2, .3), -4 * S_(u, .28), -4 * S_(u, .30)); neck(p, 4 * S_(u * 2, .1), -3 * S_(u * 2, .16), 0, 2 * S_(u * 2, .2), 6 * S_(u, .45)); p.rot('jaw', 5 + 2 * S_(u * 2)); b.tails(p, u, 12, 5); arms(p, A_); b.feet(p, F_); storm(p, u, 1, 1.5, .1); lids(p, .1)
b.clip('walk', 1.6, walk)
def run(u, p): F_, A_ = step4(u, 3.3, .80, .42, (.0, .10, .50, .60)); p.move('hips', 0, 0, .16 * S_(u, .1) - .10); p.rot('hips', 7 * S_(u, .30)); p.rot('spine', -5 * S_(u, .28)); p.rot('chest', -8 * S_(u, .22)); neck(p, 10 + 5 * S_(u, .1), 6 - 4 * S_(u, .16), 0, -12 + 3 * S_(u, .2)); p.rot('jaw', 14 + 4 * S_(u * 2)); b.tails(p, u, 6, 8, pitch=5); arms(p, A_); b.feet(p, F_); storm(p, u, 1, 2.2, .25, 0, (.3, .8)); lids(p, .2)
b.clip('run', .90, run)
def gore(u, p):
    """head down, and up with both horns"""
    g = key(u, (0, 0), (.30, 1), (.38, .95), (.46, 0), (1, 0)); t = key(u, (0, 0), (.34, 0), (.46, 1), (.58, .85), (1, 0)); p.move('hips', 0, .30 * g - .50 * t, -.12 * g + .02 * t); p.rot('hips', 5 * g - 5 * t); p.rot('chest', 9 * g - 11 * t, 8 * g - 10 * t); neck(p, 30 * g - 12 * t, 24 * g - 14 * t, 4 * g - 4 * t, -14 * g - 10 * t, 22 * g - 34 * t, 24 * g - 22 * t); p.rot('jaw', 6 + 26 * bump(u, .34, .48, .74)); b.tails(p, u, 6, 6 * g + 14 * t, side=-26 * g + 30 * t); arms(p, {'L': (0, -.10 * t, 0), 'R': (0, -.55 * t, .42 * bump(u, .36, .42, .47))}); b.feet(p, {'L': (0, -.2 * t, 0, 0), 'R': (0, 0, 0, 18 * t)}); storm(p, u, 1, 1.4, .3 * t, 0, (.45, .50)); lids(p, .25 * g)
b.clip('attack', 1.4, gore, False)
def rear(p, u, a, wing='mantle', k=None, flap=0.0, jaw=6, look=0.0, **kw):
    """up on her hind legs, a of the way, the wings above her"""
    p.move('hips', 0, .25 * a, .38 * a); p.rot('hips', -30 * a); p.rot('spine', -8 * a); p.rot('chest', -8 * a); neck(p, 4 * a, 14 * a, 8 * a, 16 * a + look, **kw); p.rot('jaw', jaw); arms(p, None, wing, a if k is None else k, flap=flap); b.feet(p, {'L': (.10 * a, -.25 * a, 0, 0), 'R': (-.10 * a, .20 * a, 0, 0)})
def pound(u, p):
    """up, and both wrists down on the ground: the blow that shakes the nest"""
    a = key(u, (0, 0), (.30, 1.0), (.37, 1.0), (.455, -.10), (.54, 0), (1, 0)); t = key(u, (0, 0), (.36, 0), (.455, 1), (.62, .8), (1, 0)); rear(p, u, a, 'mantle', max(0, a) ** .7, 20 * a, 8 + 30 * bump(u, .30, .46, .72)); p.move('hips', 0, -.35 * t, -.22 * t); p.rot('chest', 10 * t); p.rot('neck1', 12 * t); p.rot('head', -8 * t); w = max(0, a) ** .7; arms(p, {'L': (.15 * t, -.75 * t, 0), 'R': (-.15 * t, -.75 * t, 0)}, 'mantle', w, flap=20 * a); b.tails(p, u, 6, -14 * a + 18 * t); storm(p, u, 1, 1.6, .5 * a + .7 * bump(u, .42, .50, .75), 0, (.44, .47, .52)); lids(p, .2)
b.clip('attack2', 2.2, pound, False)
def call(u, p): t = S_(u * 14); rear(p, u, .94 + .03 * S_(u), {'mantle': .75, 'half': .25}, 1, 7 * S_(u * 2) + 1.2 * t, 34 + 2 * t, -30 + 1.5 * t, yaw=10 * S_(u)); b.tails(p, u, 8, -10); storm(p, u, 1, 2.2, 1.0, 0, (.10, .30, .38, .60, .85), 360 * u); lids(p, .35)
b.clip('cast', 2.2, call)
def rings(u, p):
    """she calls it down: up, wings high; at 0.45 one beat, and it strikes"""
    a = key(u, (0, 0), (.24, .95), (.72, .95), (1, 0)); c = key(u, (0, 0), (.36, 0), (.45, 1), (.60, .4), (.78, 0), (1, 0)); t = S_(u * 22) * bump(u, .30, .45, .80); w = min(1, max(0, a) * 1.05) ** .7; rear(p, u, a, {'mantle': 1 - .8 * c, 'down': .8 * c + 1e-3}, w, 26 * bump(u, .10, .34, .44), 8 + 32 * bump(u, .2, .45, .85), -30 * a + 1.5 * t); b.tails(p, u, 6, -12 * a); storm(p, u, 1, 2.0, 1.1 * a, 0, (.18, .27, .36, .45, .47, .56, .66), 720 * float(ss(.05, .95, u))); lids(p, .35 * a)
b.clip('lightning_rings', 2.7, rings, False)
def breath(u, p):
    """the storm goes in through the nose, and comes out again (0.45 to 0.95), from her right to her left"""
    g = key(u, (0, 0), (.36, 1), (.42, 1), (.47, 0), (1, 0)); h = key(u, (0, 0), (.42, 0), (.48, 1), (.92, 1), (1, 0)); y = 30 * key(u, (0, 0), (.36, -.9), (.45, -1), (.93, 1), (1, 0)); t = S_(u * 40) * h; w = .9 * max(g, .75 * h); p.move('hips', 0, .35 * g - .20 * h, .10 * g - .14 * h); p.rot('hips', -12 * g + 3 * h, .10 * y); p.rot('chest', -10 * g + 5 * h, .18 * y); neck(p, -16 * g + 22 * h, -10 * g + 16 * h, 0, 24 * g - 26 * h + t, 1.75 * y); p.rot('jaw', 4 + 36 * h + 1.5 * t); b.tails(p, u, 6, -6 * g + 12 * h, side=-.8 * y); arms(p, {'L': (0, -.2 * h, 0), 'R': (0, -.2 * h, 0)}, 'mantle', 0, flap=0); b.feet(p, {'L': (0, 0, 0, 0), 'R': (0, .25 * h, 0, 0)}); storm(p, u, 1, 1.6, .8 * g + .3 * h, .30 * h, (.12, .24, .34, .55, .7, .85), 40 * S_(u * 5) * h); lids(p, .3 * h + .4 * g)
b.clip('storm_breath', 3.4, breath, False)
def legs_back(p, k=1.0, sw=0.0): [(p.rot('th' + s, 62 * k + sw * x), p.rot('sh' + s, -26 * k), p.rot('ft' + s, 52 * k), p.rot('to' + s, 26 * k)) for s, x in (('L', 1), ('R', -1))]
def fly(u, p): up_ = max(0, S_(u, .02)); arms(p, None, {'spread': 1 - .42 * up_, 'tuck': .42 * up_ + 1e-3}, 1, flap=5 + 32 * S_(u, .25), tip=-.45 * S_(u, .02)); p.move('hips', 0, 0, .9 - .28 * S_(u, -.02)); p.rot('hips', 3 * S_(u, .2)); p.rot('chest', -3 * S_(u, .25)); neck(p, 16, 14, 4, -30 + 3 * S_(u, .3)); p.rot('jaw', 8); b.tails(p, u, 5, -6, pitch=5); legs_back(p, 1, 3 * S_(u)); storm(p, u, 1, 1.8, .2, 0, (.45,), 14 * S_(u * 2)); lids(p, .1)
b.clip('fly', 1.5, fly)
def dive(u, p): t = S_(u * 6); arms(p, None, {'tuck': .85, 'spread': .15}, 1, flap=-6 + 2 * t, tip=.1 * t); p.move('hips', 0, 0, 1.0); p.rot('hips', 24); neck(p, 14, 10, 4, -24 + t); p.rot('jaw', 22 + 2 * t); b.tails(p, u * 2, 4, 14); legs_back(p, 1.1); storm(p, u, 2, 2.4, .1, .1, (.2, .5, .8), 8 * t); lids(p, .35)
b.clip('dive', 1.0, dive)
def hit(u, p): g = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); p.move('hips', 0, .18 * g, -.10 * g); p.rot('hips', -2 * g, 4 * g); p.rot('chest', -5 * g, -7 * g, 5 * g); neck(p, -12 * g, -8 * g, 4 * g, 10 * g, -34 * g, 14 * g); p.rot('jaw', 4 + 24 * g); b.tails(p, u, 5, 12 * g); arms(p); b.feet(p); storm(p, u, 1, 1, .7 * g, 0, (.15, .25), 60 * g * math.sin(u * 14)); lids(p, .9 * g)
b.clip('hit', .75, hit, False)
def death(u, p):
    """she rears against the sky once more; the wings give; she comes down along her whole length, and the storm goes out"""
    r = key(u, (0, 0), (.14, 1), (.24, .9), (.40, 0), (1, 0)); a = key(u, (0, 0), (.22, 0), (.42, 1.0), (.47, .93), (.53, 1), (1, 1)); n_ = key(u, (0, 0), (.26, 0), (.54, 1.04), (.59, .97), (.65, 1), (1, 1)); sp = max(r * .95, a); dr = 1.34; p.move('hips', .10 * a, .25 * r - .10 * a, .36 * r - dr * a); p.rot('hips', -26 * r + 3 * a, 5 * a, 6 * a); p.rot('spine', -7 * r + 2 * a); p.rot('chest', -8 * r + 6 * a, 6 * a, -3 * a); neck(p, 4 * r + 39 * n_, 12 * r + 24 * n_, 6 * r + 2 * n_, -20 * r - 58 * n_, 34 * n_, 10 * n_); p.rot('jaw', 34 * bump(u, .02, .15, .42) + 7 * n_); b.tails(p, u, 7 * (1 - a), -10 * r - 8 * a, side=46 * a)
    w = float(np.clip(sp, 0, 1)); arms(p, None, {'mantle': max(0, 1 - a) + 1e-3, 'down': .55 * a, 'spread': .45 * a}, w, flap=16 * r + 6 * a); b.feet(p, {'L': (.35 * a, -.30 * a, 0, 0), 'R': (-.35 * a, .15 * a, 0, 30 * a)}); lids(p, max(.3 * r, n_)); f = float(ss(.45, .85, u)); storm(p, u, 1, 1.6 * (1 - f), .8 * r, .78 * f, (.08, .13, .20, .43), 500 * (1 - math.exp(-u * 3.0)))
def lie_down():
    """her belly on the ground, not her wingtips; and each wing turned at the shoulder until it lies there too"""
    Q, T = b.clips['death']; n = len(Q); top = np.concatenate([W_ for _, _k, W_ in b.parts], 1).argmax(0); own = {s: np.isin(top, [b.ix(q + s) for q, *_ in b.w.B]) for s in 'LR'}; rest = ~(own['L'] | own['R']); hi = b.ix('hips')
    for f in range(n):
        k = float(ss(.26, .46, f / (n - 1)))
        if k <= 0: continue
        z = np.partition(b.posed('death', f)[rest, 2], 8)[8]; T[f, hi, 2] += -z if k > .6 else max(0, -z)
        G, P_ = world_of(b, 'death', f); W_ = b.posed('death', f)
        for s, x in (('L', 1), ('R', -1)):
            H = P_['wing' + s]; D = W_[own[s]] - H; lo, hi_ = -50., 50.      # + lifts the wing
            for _ in range(18):
                a = (lo + hi_) / 2; q = R(0, -a * x, 0); m_ = np.partition((D @ q.T)[:, 2], 6)[6] + H[2]
                if m_ > .02: hi_ = a
                else: lo = a
            i_ = b.ix('wing' + s); g = G['chest']; Q[f, i_] = g.T @ R(0, -a * x * k, 0) @ g @ Q[f, i_]
b.clip('death', 3.4, death, False); lie_down(); print('   wrists out of reach by', round(b.reach_w, 2)); b.save(OUT)
