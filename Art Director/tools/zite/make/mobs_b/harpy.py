"""harpy, the Feather Crags: a great bird of prey in the colours of an evening sky, gold at the breast, violet at the wingtips; a proud painted face in a sun of feathers, a stolen crown, and in her right claw the hand mirror she never puts down. 1.75 m high, 3 m from tip to tip; her claws hang at the nought (the game lifts her)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from many import where; from aid import *
OUT = args()[0]; GO, OR, CO, MG, VI, DV, TQ, PE = '#ffd257', '#ff9e3d', '#ff6a55', '#e5469e', '#8b3fd8', '#4c2aa0', '#27d3c4', '#ffd9b0'; EVE = [GO, OR, CO, MG, VI, DV]
def dusk(t): t = float(np.clip(t, 0, 1)) * (len(EVE) - 1); i = min(int(t), len(EVE) - 2); return mix(EVE[i], EVE[i + 1], t - i)
SH, EL, WR, HT_ = V(.125, .045, 1.155), V(.400, .165, 1.235), V(.700, .060, 1.335), V(.960, .040, 1.405); CR = V(0, .80, -.60); NO = V(0, .60, .80)
HD = V(0, -.115, 1.475)
r = Rig({'root': (None, (0, 0, 0)), 'body': ('root', (0, .06, .90), (0, .10, .76), .15), 'chest': ('body', (0, .04, .98), (0, -.04, 1.12), .15), 'neck1': ('chest', (0, -.045, 1.24), (0, -.075, 1.36), .07), 'neck2': ('neck1', (0, -.075, 1.36), (0, -.10, 1.455), .065), 'head': ('neck2', HD, HD + V(0, -.02, .16), .10), 'jaw': ('head', HD + V(0, -.075, .058), HD + V(0, -.17, .035), .02),
    'crest': ('head', HD + V(0, .02, .20), HD + V(0, .20, .42), .02), 'tail': ('body', (0, .20, .73), (0, .46, .48), .06), 'tailT': ('tail', (0, .46, .48), (0, .74, .22), .05)})
r.pair('tl', 'tail', V(.03, .22, .72), V(.24, .52, .44), .04)
for n, par, a, b, q in (('wing', 'chest', SH, EL, .05), ('fore', 'wing', EL, WR, .04), ('hand', 'fore', WR, HT_, .035), ('tipw', 'hand', HT_, HT_ + V(.30, .08, .04), .03), ('th', 'body', V(.085, .075, .74), V(.125, -.045, .50), .085), ('sh', 'th', V(.125, -.045, .50), V(.125, .085, .235), .030), ('ft', 'sh', V(.125, .085, .235), V(.125, .02, .10), .030), ('toe', 'ft', V(.125, .02, .10), V(.125, -.10, .04), .03), ('bk', 'ft', V(.125, .035, .10), V(.125, .10, .04), .02)): r.pair(n, par, a, b, q)
MP_ = V(-.125, -.030, .055); r.bone('mirror', 'toeR', MP_, MP_ + V(0, -.2, .05), .02); r.pair('lid', 'head', HD + V(.050, -.092, .118), None)
parts = []
# ---- the body: a proud breast, narrow behind, a swan's turn in the neck
f = Field((-.30, -.36, .40), (.30, .42, 1.62), .0135); f.ell((0, -.045, 1.085), (.182, .185, .195), .02, rx(-16)); f.ell((0, .045, .90), (.158, .165, .20), .09); f.ell((0, .135, .765), (.115, .130, .110), .08); f.chain([(0, -.03, 1.20), (0, -.052, 1.30), (0, -.082, 1.39), HD + V(0, .01, .04)], [.135, .085, .068, .072], .07)
for x in (1, -1): f.chain([(.080 * x, .070, .755), (.108 * x, .005, .62), (.126 * x, -.045, .505)], [.105, .092, .050], .05); f.ell(SH * [x, 1, 1], (.085, .085, .075), .06)
body = blob(f, 1300, GO); n = body.normals(); q = body.p; back = ss(-.15, .55, n[:, 1] + .3 * n[:, 2]); dye(body, PE, ss(-.3, -.9, n[:, 1]) * ss(.8, .95, q[:, 2]) * .7); dye(body, OR, ss(1.0, .75, q[:, 2]) * .8); dye(body, CO, ss(.80, .55, q[:, 2]) * .85); dye(body, MG, back * .85); dye(body, VI, back * ss(1.15, 1.35, q[:, 2]) * .6); dye(body, MG, ss(1.24, 1.36, q[:, 2]) * .9)
W = r.smooth(body, r.weigh(body, only=['body', 'chest', 'neck1', 'neck2', 'head', 'thL', 'thR', 'wingL', 'wingR'], tau=.028), 3); parts.append((body, W))
def plume(n_, ln, wd, where_, tip, seed, flow=None, lift=.22, col=None):
    u = fur_on(body, n_, ln, wd, flow or (lambda P_, N_: np.stack([P_[:, 0] * .5, np.full(len(P_), .25), np.full(len(P_), -1.0)], 1)), col, tip, where_, seed, lift, 2); parts.append((u, W[:, u.root])); return u
plume(74, .105, .078, lambda P_, N_: ss(.1, -.5, N_[:, 1]) * ss(.80, .92, P_[:, 2]) * ss(1.30, 1.22, P_[:, 2]), '#fff1c4', 2); plume(46, .115, .074, lambda P_, N_: ss(.74, .60, P_[:, 2]) * ss(.46, .52, P_[:, 2]), '#ffb84a', 3); plume(34, .125, .085, lambda P_, N_: ss(.1, .6, N_[:, 1]) * ss(.74, .9, P_[:, 2]) * ss(1.3, 1.2, P_[:, 2]), '#ff8f6a', 4)
# ---- a collar like a queen's: two rings of feathers standing off her neck
def feath(L, w, c, tip=None, bar=None, n=4, bend_=.12, wide=.70, fold=.12):
    s = leaf(L, w, c, bend_, fold, n, None, wide, .6, 0); y = -s.p[:, 1] / L
    if tip is not None: dye(s, tip, ss(.45, 1.0, y) * .95)
    if bar is not None: dye(s, bar, np.exp(-((y - .72) / .11) ** 2) * .95)
    return s
def put(s, a, d, face): y = -unit(d); z = np.asarray(face, float); z = unit(z - y * (z @ y)); return at(s, a, np.stack([np.cross(y, z), y, z], 1))
for ring_, (m_, L, w, z0, up_, c, t) in enumerate(((15, .205, .100, 1.300, .42, MG, VI), (13, .150, .085, 1.322, .16, CO, GO))):
    for i in range(m_):
        a = (i + .5 * ring_) / m_ * TAU; d = V(math.sin(a), -math.cos(a), 0); o = V(0, -.055, z0) + d * V(.070, .075, 0) + V(0, 0, .035 * max(0, d[1])); s = put(feath(L * (1 + .25 * max(0, d[1])), w, c, t, bend_=.22), o, d + V(0, 0, up_ + .35 * max(0, d[1])), V(0, 0, 1) - d * up_); parts.append((s, r.share(s, {'neck1': .7, 'chest': .3})))
# ---- the head: a heart of a face, painted; a small beak of gold; the sun of feathers about it
Z = lambda x, y, z: HD + V(x, y, z); f = Field(HD - .20, HD + V(.22, .22, .34), .0082); f.ell(Z(0, .015, .115), (.112, .120, .122)); f.ell(Z(0, -.030, .070), (.085, .085, .070), .04); f.ell(Z(0, -.050, .022), (.040, .045, .030), .035)
for x in (1, -1): f.limb(Z(.014 * x, -.108, .150), Z(.088 * x, -.070, .182), .016, .012, .018); f.ell(Z(.064 * x, -.066, .070), (.034, .034, .028), .025); f.ell(Z(.050 * x, -.104, .118), (.032, .024, .028), .012, cut=True)
hd = blob(f, 900, '#ffc9a0'); q = hd.p - HD; edge_ = (q[:, 0] / .098) ** 2 + ((q[:, 2] - .095) / .108) ** 2; dye(hd, MG, np.maximum(ss(.75, 1.05, edge_), ss(-.04, .0, q[:, 1]))); dye(hd, VI, np.exp(-(((np.abs(q[:, 0]) - .060) / .036) ** 2 + ((q[:, 2] - .138) / .022) ** 2)) * ss(-.05, -.09, q[:, 1]) * .95); dye(hd, TQ, np.exp(-(((np.abs(q[:, 0]) - .078) / .022) ** 2 + ((q[:, 2] - .160) / .010) ** 2)) * ss(-.04, -.08, q[:, 1]) * .8); dye(hd, '#ff6f7a', np.exp(-(((np.abs(q[:, 0]) - .066) / .022) ** 2 + ((q[:, 2] - .066) / .018) ** 2)) * ss(-.05, -.08, q[:, 1]) * .65); parts.append((hd, r.share(hd, {'head': ss(-.05, .0, q[:, 2]) + 1e-6, 'neck2': ss(.0, -.05, q[:, 2])})))
f = Field(Z(-.06, -.24, -.06), Z(.06, -.03, .15), .0052); f.chain([Z(0, -.090, .102), Z(0, -.140, .092), Z(0, -.178, .060), Z(0, -.176, .022)], [.030, .029, .019, .005], .015); f.halve(2, HD[2] + .012, 1); bk = blob(f, 230, GO); dye(bk, OR, ss(-.15, -.18, bk.p[:, 1] - HD[1]) * .8); dye(bk, '#fff0b0', ss(.085, .11, bk.p[:, 2] - HD[2]) * .5); parts.append((bk, 'head')); jw = horn([Z(0, -.085, .052), Z(0, -.125, .040), Z(0, -.158, .034)], .024, 7, OR, 4, .2, 0, (1, .55)); dye(jw, '#d8405a', ss(.2, .8, jw.normals()[:, 2]) * .8); parts.append((jw, 'jaw'))
for x in (1, -1):
    c = Z(.050 * x, -.096, .116); parts.append((eye(c, .033, (.22 * x, -1, .0), 'turquoise', '#fff6e0', .42, 1.2, .25, VI, .22, True, .80), 'head')); lid = ball((0, 0, 0), .0365, VI, 10, 7); lid.f = lid.f[(lid.p[lid.f][:, :, 2] > -.002).all(1)]; lid.n = None; lid = at(lid, c, R(-20, 0, 0)); parts.append((lid, 'lid' + ('L' if x > 0 else 'R')))      # shut: turned forward
    for j, (a, l) in enumerate(((22, .085), (42, .075), (64, .055))): d = V(math.cos(math.radians(a)) * x, -.30, math.sin(math.radians(a))); parts.append((put(feath(l, .020, DV, MG, n=3), Z(.074 * x, -.106, .130 + .008 * j), d, (0, -1, .2)), 'head'))      # her lashes
for i in range(17):
    a = math.radians(-138 + 276 * i / 16); L = (.165 if i % 2 else .125) * (1.12 - .25 * abs(i - 8) / 8); d = V(math.sin(a), .42, math.cos(a)); o = Z(math.sin(a) * .094, -.015, .100 + math.cos(a) * .098); parts.append((put(feath(L, .058, OR if i % 2 else CO, GO if i % 2 else MG, wide=.62), o, d, (0, -1, 0)), 'head'))
# her crest: five long plumes with eyes in them, and a stolen crown a little askew
for i, (a, L) in enumerate(((0, .44), (-17, .38), (17, .38), (-34, .29), (34, .29))):
    d = V(math.sin(math.radians(a)), .62, .95); o = Z(math.sin(math.radians(a)) * .06, .045, .205); s = put(feath(L, .070, MG, VI, bend_=.30, n=6, wide=.86), o, d, V(0, -1, .6)); parts.append((s, 'crest')); k_ = put(feath(.075, .058, TQ, None, n=3, wide=.5), (0, 0, 0), (0, -1, 0), (0, 0, 1)); tip_ = s.p[np.argmax((s.p - o) @ unit(d))]; ax = unit(tip_ - o); e_ = put(feath(.088, .064, TQ, n=3, wide=.5), tip_ - ax * .098 + V(0, -.010, .008), ax, V(0, -1, .6)); e2 = put(feath(.050, .034, GO, n=3, wide=.5), tip_ - ax * .080 + V(0, -.016, .013), ax, V(0, -1, .6)); e_.a[:] = .55; e2.a[:] = .45; parts += [(e_, 'crest'), (e2, 'crest')]
cr = turn([(.058, .0), (.066, .004), (.064, .030), (.058, .030), (.054, .004)], 14, 'gold'); hollow_ = np.linalg.norm(cr.p[:, :2], axis=1); cr.f = cr.f[(hollow_[cr.f] > .03).all(1)]; cr.n = None; sp_ = [horn([(math.cos(a) * .060, math.sin(a) * .060, .024), (math.cos(a) * .068, math.sin(a) * .068, .056), (math.cos(a) * .072, math.sin(a) * .072, .086)], .015, 5, 'gold', 3) for a in np.arange(5) / 5 * TAU + .3]; ge = [ball((math.cos(a) * .067, math.sin(a) * .067, .016), .010, c, 6, 4) for a, c in ((-1.57, TQ), (-.5, 'rose'), (-2.6, 'rose'))]
for q_ in ge: q_.a[:] = .3
crown_ = fuse([metal(cr, 'gold'), *[metal(k, 'gold') for k in sp_], *ge]); parts.append((at(crown_, Z(.022, -.012, .222), R(-14, 13, 0)), 'head'))
# ---- the wings
arm = pipe([SH - V(.03, 0, .01), lerp(SH, EL, .5), EL, lerp(EL, WR, .5) + V(0, -.01, .006), WR, lerp(WR, HT_, .6), HT_ + V(.05, .01, .01)], [.082, .072, .058, .050, .044, .032, .014], 8, 14, GO, (1, .8), NO); ux = arm.p[:, 0]; [arm.c.__setitem__(i, dusk((ux[i] - .1) / 1.0)) for i in range(len(ux))]
def along(L): Q = np.array([SH, EL, WR, HT_]); return lerp(Q[min(int(L), 2)], Q[min(int(L), 2) + 1], L - min(int(L), 2))
def wbone(L): return {'wing': float(ss(1.08, .92, L)), 'fore': float(ss(.92, 1.08, L) * ss(2.08, 1.92, L)), 'hand': float(ss(1.92, 2.08, L))}
wing = [(arm, r.weigh(arm.p, ['chest', 'wingL', 'foreL', 'handL', 'tipwL'], .02))]
def flight(L, ang, ln, w, col, tip, bar, off, bone=None, n=4, bend_=.10):
    """one feather: L where on the arm (0 shoulder .. 3 end), ang: 0 straight back, 90 straight out"""
    a = math.radians(ang); X = unit(HT_ - SH); d = CR * math.cos(a) + unit(X + V(0, .10, .02)) * math.sin(a); o = along(min(L, 3)) + CR * .012 + NO * off; s = put(feath(ln, w, col, tip, bar, n, bend_, .80, .10), o, d, NO); wing.append((s, r.share(s, {k + 'L': v for k, v in (bone or wbone(L)).items() if v > .01})))
for i in range(4): t = i / 3; flight(.20 + .75 * t, -8 + 10 * t, lerp(.32, .40, t), .125, dusk(.06 + .12 * t), dusk(.26 + .12 * t), None, 0)      # by the body
for i in range(7): t = i / 6; flight(1.02 + .95 * t, 4 + 14 * t, lerp(.44, .53, t), .125, dusk(.26 + .18 * t), dusk(.52 + .15 * t), TQ, .002 * (i % 2))      # the middle ones carry a bar of turquoise
for i in range(8): t = i / 7; flight(2.02 + .98 * min(1, t * 1.25), 22 + 62 * t, [.58, .64, .69, .72, .72, .69, .62, .52][i], .115 - .02 * t, dusk(.50 + .16 * t), dusk(.80 + .2 * t), None, .002 * (i % 2), None if i < 4 else {'hand': 1 - ss(3, 5.5, i) * .999, 'tipw': float(ss(3, 5.5, i))}, 5, .14)
for sd in (1, -1):      # small ones over their roots, above and below
    for i in range(13): t = i / 12; flight(.15 + 2.8 * t, -4 + 30 * t + 26 * max(0, t - .7) / .3, .215 + .03 * math.sin(t * 3), .120, dusk(.02 + .62 * t), dusk(.14 + .66 * t), None, .034 * sd, None, 3, .08 * sd)
    for i in range(10): t = i / 9; flight(.10 + 2.7 * t, 0 + 26 * t, .115, .095, dusk(.0 + .5 * t), dusk(.10 + .55 * t), None, .050 * sd, None, 2, .05)
for s, w in wing:
    parts.append((s, w)); X = np.zeros_like(w)
    for i, b in enumerate(r.order): X[r.ix(b[:-1] + 'R') if b.endswith('L') and b[:-1] + 'R' in r.bones else i] += w[i]
    parts.append((mirror(s), X))
# ---- the tail: nine plumes, the five in the middle with eyes
TO = V(0, .185, .745)
for i, a in enumerate((-52, -39, -26, -13, 0, 13, 26, 39, 52)):
    mid = abs(i - 4); L = (.98, .92, .80, .64, .52)[mid]; d = unit(V(math.sin(math.radians(a)) * .85, .72, -.60 + .10 * mid)); s = put(feath(L, .135 - .01 * mid, dusk(.18 + .08 * mid), dusk(.86), None, 6, .12, .82), TO + V(.012 * (i - 4), .01 * mid, 0) + V(0, 0, -.004 * mid), d, V(0, .6, .72)); y = (s.p - TO) @ d / L
    bn = {'tail': 1 - ss(.35, .55, y), 'tailT': ss(.35, .55, y)} if mid < 2 else {'tail': (1 - ss(.1, .5, y)) * .5 + 1e-6, 'tl' + ('L' if a > 0 else 'R'): .5 + ss(.1, .5, y) * .5}; parts.append((s, r.share(s, bn)))
    if mid < 3:
        c = s.p[np.argsort(-y)[:4]].mean(0) - d * .105
        for sd in (1, -1):
            for L2, w2, col, k in ((.150, .105, TQ, .006), (.088, .062, DV, .012), (.044, .036, GO, .017)): e_ = put(feath(L2, w2, col, n=3, wide=.5, bend_=0, fold=0), c - d * L2 * .5 + V(0, .6, .72) * k * sd, d, V(0, .6, .72)); e_.a[:] = .7 if col != DV else 1; parts.append((e_, 'tailT' if mid < 2 else 'tl' + ('L' if a > 0 else 'R')))
# ---- the legs: gold and scaled, four great claws
for x, s in ((1, 'L'), (-1, 'R')):
    J = r.head; sp = pipe([lerp(J['th' + s], J['sh' + s], .85), J['sh' + s], lerp(J['sh' + s], J['ft' + s], .5), J['ft' + s], J['toe' + s]], [.046, .036, .025, .027, .032], 7, 12, GO); dye(sp, OR, (np.sin(sp.p[:, 2] * 150) > .2) * .55); parts.append((sp, r.weigh(sp.p, ['th' + s, 'sh' + s, 'ft' + s], .01)))
    for a, l, b in ((-34, 1.0, 'toe'), (0, 1.16, 'toe'), (34, 1.0, 'toe'), (180, .80, 'bk')): d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0); o = J['toe' + s] + V(0, 0, -.006); P = [o, o + d * .055 * l + V(0, 0, .010), o + d * .110 * l - V(0, 0, .022)]; t_ = pipe(P, [.027, .024, .020], 6, 5, GO); dye(t_, OR, (np.sin((t_.p @ d) * 190) > .3) * .5); cl = horn([P[2] - d * .010, P[2] + d * .040 + V(0, 0, .010), P[2] + d * .072 - V(0, 0, .042)], .0195, 6, DV, 4); parts += [(t_, b + s), (cl, b + s)]
# ---- the mirror
mo = [metal(pipe([MP_ + V(0, .055, -.010), MP_ + V(0, -.02, .0), MP_ + V(0, -.115, .020)], [.016, .011, .014], 6, 5, 'gold'), 'gold')]; mc = MP_ + V(0, -.215, .042); fr = turn([(.070, -.012), (.100, -.010), (.108, .0), (.100, .010), (.070, .012)], 14, 'gold'); gl = turn([(.0, .013), (.076, .009), (.076, -.009), (.0, -.013)], 14, '#7fb4ea'); dye(gl, '#e2f4ff', ss(.030, .012, np.abs(gl.p[:, 0] + gl.p[:, 1] * .8 - .018))); gl.a[:] = .72; M_ = R(11, 0, 0) @ np.diag([1, 1.18, 1]); fr.p = fr.p @ M_.T + mc; gl.p = gl.p @ M_.T + mc; fr.n = gl.n = None; jw_ = [ball(mc + V(math.cos(a) * .108, math.sin(a) * .125, .19 * math.sin(a) * .11), .014, TQ, 6, 4) for a in (1.57 * 3, .6, 2.54)]; [j.a.__setitem__(slice(None), .3) for j in jw_]; parts += [(k, 'mirror') for k in (*mo, metal(fr, 'gold'), gl, *jw_)]
r.one(parts, reach=.10, rays=14, ground=None)
r.marks['mouth'] = ('head', tuple(HD + V(0, -.18, .05)))
# ================================================================ movements
S_ = lambda u, a=0: math.sin(TAU * (u + a)); FEET = ('th', 'sh', 'ft', 'toe', 'bk')
def beat(p, u, k=1.0, up=6, fwd=0, tw=0, half=0.0, both=None):
    """one stroke of the wings a round: down with the fingers spread, up with the wrists drawn in. half: how far folded"""
    for s, x in (('L', 1), ('R', -1)):
        a = S_(u); dn = S_(u, .25); rise = max(0, dn); p.rot('wing' + s, tw - 10 * k * dn); p.lift('wing' + s, up + 40 * k * a + 26 * half); p.swing('wing' + s, fwd - 16 * k * dn - 34 * half); p.lift('fore' + s, 6 + 24 * k * S_(u, -.11) - 12 * half); p.swing('fore' + s, 10 - 22 * k * rise - 0 * half + 40 * half * -1); p.lift('hand' + s, 4 + 20 * k * S_(u, -.20)); p.swing('hand' + s, -26 * k * rise - 46 * half); p.lift('tipw' + s, 14 * k * S_(u, -.28))
def legs(p, th=0, sh=0, ft=0, toe=0, s='LR', out=0):
    for q in s: p.rot('th' + q, th); p.rot('sh' + q, sh); p.rot('ft' + q, ft); p.rot('toe' + q, -toe); p.rot('bk' + q, toe); p.lift('th' + q, out)
    if 'R' in s: p.rot('mirror', -24)      # held clear of the ground
def lids(p, a=0): p.rot('lidL', 74 * a); p.rot('lidR', 74 * a)
def tail(p, up=0, spread=0, u=0, k=3): p.rot('tail', -up + k * S_(u, -.1)); p.rot('tailT', -up * .5 + k * 1.4 * S_(u, -.25)); p.rot('tlL', 0, spread); p.rot('tlR', 0, -spread)
def neck(p, pitch=0, yaw=0, roll=0): p.rot('neck1', pitch * .35, yaw * .3, roll * .3); p.rot('neck2', pitch * .3, yaw * .3, roll * .3); p.rot('head', pitch * .35, yaw * .4, roll * .4)
def lean(p, a, nk=.85): p.rot('body', a); neck(p, -a * nk)
def bob(p, u, k=.06): p.move('body', 0, 0, k * S_(u, -.32) + .05)
def idle(u, p):
    b = u * 4; beat(p, b); bob(p, b); g = bump(u, .34, .46, .80); lk = bump(u, .05, .13, .26); lean(p, 3 + 2 * S_(u)); neck(p, -5 + 15 * g, 26 * lk - 16 * g, 9 * g - 4 * lk); p.rot('crest', 5 * S_(b, .2) - 16 * bump(u, .50, .56, .74)); tail(p, 4, 5 + 5 * g, b); legs(p, -8, 14, 6 + 4 * S_(b, .1), -8, 'L')
    legs(p, -8 - 98 * g, 14 + 30 * g, 6 - 18 * g, -8 + 10 * g, 'R'); p.rot('mirror', -34 * g, 0, 0); lids(p, .0 + .5 * bump(u, .52, .58, .72) + bump(u, .28, .30, .32) + bump(u, .88, .90, .92))
def fly(n, a, k, half, leg):
    def f(u, p): beat(p, u, k, 4, -6, a * .30, half); bob(p, u, .05 * k); lean(p, a, .92); p.rot('crest', 14 + 5 * S_(u, .1)); tail(p, -a * .25, -2, u, 4); legs(p, leg, leg * .35, 20, -14); p.rot('mirror', 10 * S_(u)); lids(p, .1)
    return f
r.clip('idle', 4.8, idle); r.clip('walk', 1.0, fly(1, 16, .9, 0, 14)); r.clip('run', .72, fly(1, 40, 1.05, 0, 36)); r.clip('fly', .60, lambda u, p: (fly(1, 58, .62, .20, 0)(u, p), legs(p, -64, 34, -18, 22, out=8), p.rot('jaw', 20)))
def windup(u, p):
    """up on beating wings, higher and higher over the head, the claws opened before her"""
    g = key(u, (0, 0), (.55, .8), (1, 1)); b = u * 2; beat(p, b * (1 - .0), .9 * (1 - g), 6 + 52 * g, -26 * g, -16 * g); p.move('body', 0, .16 * g, .05 + .22 * g + .03 * S_(b)); lean(p, -24 * g, .9); neck(p, 14 * g); p.rot('jaw', 24 * bump(u, .3, .6, .98)); p.rot('crest', -24 * g); tail(p, -22 * g, 9 * g, b); legs(p, -8 - 66 * g, 14 + 22 * g, 6 - 24 * g, 30 * g, out=6 * g); lids(p, .15 * g)
r.clip('windup', 1.2, windup, False)
def swoop(u, p):
    g = key(u, (0, 0), (.30, 1), (.40, 1), (.50, 0), (1, 0)); d = key(u, (0, 0), (.38, 0), (.50, 1), (.62, .85), (.84, 0), (1, 0)); b = u * 3; beat(p, b, .85 * (1 - g) * (1 - d), 6 + 50 * g + 16 * d, -24 * g - 8 * d, -14 * g + 18 * d, .35 * d); p.move('body', 0, .16 * g - .34 * d, .05 + .22 * g - .30 * d); lean(p, -24 * g + 44 * d, .9); neck(p, 10 * g - 6 * d); p.rot('jaw', 24 * max(g, d)); p.rot('crest', -22 * g + 20 * d); tail(p, -22 * g + 8 * d, 9 * g, b); legs(p, -8 - 62 * g - 118 * d, 14 + 22 * g + 6 * d, 6 - 22 * g - 26 * d, 30 * g + key(u, (.44, 0), (.52, -34), (.66, -20), (.8, 0)), out=7 * max(g, d))
r.clip('swoop', 1.6, swoop, False)
def rake(u, p):
    """a kick: back, up, and the left claw drawn down through him"""
    g = key(u, (0, 0), (.26, 1), (.36, 1), (.46, 0), (1, 0)); d = key(u, (0, 0), (.34, 0), (.46, 1), (.58, .8), (.86, 0), (1, 0)); b = u * 2; beat(p, b, .8, 14 + 22 * g, -14 * g + 6 * d, -8 * g); p.move('body', 0, .10 * g - .22 * d, .05 + .10 * g + .03 * S_(b)); lean(p, -10 * g - 16 * d, .9); p.rot('body', 0, -16 * d + 10 * g); neck(p, 8 * d, 14 * d - 10 * g); p.rot('jaw', 22 * d); p.rot('crest', -14 * max(g, d)); tail(p, -10 * d, 6 * d, b); legs(p, -8 - 40 * g - 82 * d, 14 + 62 * g - 4 * d, 6 - 30 * g - 10 * d, 30 * g - 26 * key(u, (.42, 0), (.50, 1), (.8, 0)), 'L'); legs(p, -8 + 14 * d, 14 + 16 * g, 6, -8, 'R')
r.clip('attack', .97, rake, False)
def buffet(u, p):
    """both wings thrown forward together"""
    g = key(u, (0, 0), (.32, 1), (.38, 1), (.48, 0), (1, 0)); d = key(u, (0, 0), (.38, 0), (.50, 1), (.60, .9), (.90, 0), (1, 0)); b = u * 2
    beat(p, b, .7 * (1 - max(g, d)), 6 + 40 * g - 2 * d, -38 * g + 74 * d, -10 * g); [(p.swing('fore' + s, -16 * g + 26 * d), p.swing('hand' + s, -14 * g + 26 * d)) for s in 'LR']; p.move('body', 0, .16 * g - .12 * d, .05 + .06 * g); lean(p, -20 * g + 16 * d, .9); p.rot('jaw', 24 * max(g, d)); p.rot('crest', -18 * g + 10 * d); tail(p, -16 * g + 10 * d, 8 * g, b); legs(p, -8 - 20 * g + 24 * d, 14 + 18 * g, 6, 10 * g)
r.clip('attack2', 1.13, buffet, False)
def scream(u, p): b = u * 2; g = .9 + .1 * S_(b); beat(p, b, .35, 30, -12, -12); bob(p, b, .03); lean(p, -8, .9); neck(p, -14 + 3 * S_(u * 8), 5 * S_(u)); p.rot('jaw', 30 + 3 * S_(u * 8)); p.rot('crest', -28 + 4 * S_(u * 8)); tail(p, -14, 10, b); legs(p, -20, 26, 0, 10 + 6 * S_(b)); lids(p, .35)
r.clip('cast', 1.6, scream)
def hit(u, p): g = key(u, (0, 0), (.22, 1), (.5, .5), (1, 0)); beat(p, u, .6, 10 + 22 * g, -20 * g, -12 * g); p.move('body', .02 * g, .12 * g, .05 - .05 * g); lean(p, -20 * g, .4); p.rot('body', 0, 12 * g, 8 * g); neck(p, -8 * g, -26 * g, 12 * g); p.rot('jaw', 24 * g); p.rot('crest', 26 * g); tail(p, 10 * g, 8 * g, u); legs(p, -8 - 24 * g, 14 + 34 * g, 6, -20 * g); lids(p, g)
r.clip('hit', .55, hit, False)
def death(u, p):
    """a wing fails her, she turns over once like a thrown shawl and lies on her breast with her wings about her; the mirror last"""
    a = key(u, (0, 0), (.16, 1), (.34, .5), (.60, 0), (1, 0)); d = key(u, (0, 0), (.14, 0), (.62, 1), (.70, .95), (.78, 1), (1, 1)); beat(p, u * 2, .5 * (1 - d), 10 + 30 * a - 8 * d, 4 * d, 26 * d); p.rot('body', -14 * a + 82 * d, 24 * a, 34 * bump(u, .12, .34, .60)); p.move('body', 0, .10 * a, -.62 * d + .10 * a); neck(p, -16 * a - 26 * d, 30 * d, 16 * d); p.rot('jaw', 26 * a + 8 * d); p.rot('crest', 26 * d); tail(p, 24 * d, 8 * d, 0, 0); legs(p, 34 * d - 20 * a, 20 * d + 20 * a, 40 * d, -24 * d); [(p.lift('fore' + s, -4 * d), p.swing('hand' + s, -20 * d)) for s in 'LR']; lids(p, d)
    p.lift('wingL', -10 * bump(u, .1, .3, .6)); p.rot('mirror', 20 * d)
r.clip('death', 1.7, death, False); r.ground('death', 'body', .006, only=lambda u: u > .58); beats(r, attack=.46, attack2=.52, swoop=.79); r.save(OUT)
