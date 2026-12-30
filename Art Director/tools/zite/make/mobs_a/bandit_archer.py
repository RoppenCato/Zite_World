"""bandit_archer, Goldsands: a small one with a large opinion, on soles as thick as a loaf, with a bow taller than she is; the mask of a falcon, and on her hood sits the falcon, masked as a bandit.   bandit_archer.py out.glb"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dune import *
OUT = args()[0]
m = Man(S=.80, leg=.94, torso=.94, arm=1.06, shoulder=.92, hip=.96, neck=.9, head=1.40, thick=.95, hand=1.45); RZ = .105; raised(m, RZ); J, S = m.J, m.S; HD = J['Head']; Z = lambda x, y, z: HD + V(x, y, z); HP, S1, S2, NK = J['Hips'], J['Spine1'], J['Spine2'], J['Neck']
SKIN, CO, CO2, WH, TU, TU2, GO, VI, DK = '#a8674e', '#ff6248', '#c93a56', '#fff0d6', '#22c4bf', '#0f7fa6', '#ffc83a', '#5a3498', '#3a1f5c'
QO, QD = S2 + V(.15, .158, -.27), unit(V(-.44, .10, .92)); AR = arrow(.70, CO)
bow = Bow(m, [(.0, 0), (.022, .12), (.070, .34), (.052, .56), (-.050, .74), (-.120, .83), (-.115, .90)], [.020, .023, .027, .024, .019, .015, .011], -.120, AR, (QO + QD * .02, QD, 'Spine2'), '#c8fff4')
for x in ('L', 'R'): sd = 1 if x == 'L' else -1; P0 = Z(.125 * sd, -.120, .02); chain_on(m, ['pl%s1' % x, 'pl%s2' % x], 'Head', [P0, P0 + V(.05 * sd, -.055, -.15), P0 + V(.065 * sd, -.050, -.34)])
TK = Z(0, .215, .27); chain_on(m, ['ho1', 'ho2', 'ho3'], 'Head', [TK, TK + V(0, .13, -.10), TK + V(0, .19, -.28), TK + V(0, .18, -.46)]); KN = HP + V(-.10, -.115, .02); chain_on(m, ['sa1', 'sa2'], 'Hips', [KN, KN + V(-.03, -.03, -.17), KN + V(-.05, -.02, -.36)])
FA = Z(0, .045, .392); FC = FA + V(0, .012, .175); m.bone('fal', 'Head', FA, FA + V(0, 0, .15), .05); FH = FC + V(0, -.045, .115); m.bone('falH', 'fal', FH, FH + V(0, 0, .09), .05); TA = FC + V(0, .075, -.115); m.bone('falT', 'fal', TA, TA + V(0, .12, -.13), .03)
WO = [FC + V(.072 * s, .005, .055) for s in (1, -1)]
for s, o in ((1, WO[0]), (-1, WO[1])): k = 'L' if s > 0 else 'R'; m.bone('w%s1' % k, 'fal', o, o + V(.16 * s, 0, 0), .03); m.bone('w%s2' % k, 'w%s1' % k, o + V(.16 * s, 0, 0), o + V(.36 * s, 0, 0), .03)
spot(m, 'tip', 'LeftHand', J['LeftHand'] + V(.09, -.06, -.03)); m.noskin |= set(m.order[len(PAR):]); parts = list(bow.make())
# ---- the bow: turquoise horn, gold where it bends, coral where it is held
w_ = bow.wood; zb = np.abs(bow.zb); dye(w_, TU, 1.0); dye(w_, TU2, ss(.30, .10, zb)); dye(w_, CO, ss(.085, .070, zb)); [dye(w_, GO, ss(.016, .008, np.abs(zb - q))) for q in (.10, .33, .60)]; dye(w_, WH, ss(.70, .82, zb))
for e in (bow.h, -bow.h): parts.append((spark(bow.P(-.118, e), .020, '#9ffff0', .06, 7, 5), 'bowA' if e > 0 else 'bowB'))
body = m.flesh(600, SKIN, chest=.92, belly=.95, arms=.90, legs=.92, vox=.013); parts.append((body, m.wear(body)))
# ---- breeches, and the boots
for s, x in (('Left', 1), ('Right', -1)):
    U, K_, F_ = J[s + 'UpLeg'], J[s + 'Leg'], J[s + 'Foot']; f = Field(np.minimum(U, F_) - .20, np.maximum(U, K_) + .18, .013); f.chain([U + V(.006 * x, 0, .02), lerp(U, K_, .5) + V(.022 * x, 0, 0), K_ + V(.010 * x, 0, .02)], [.082, .084, .076], .04); br = blob(f, 180, CO, 1); streaks(br, CO2, 2, 2, 12, .5); parts.append((br, m.weigh(br.p, ['Hips', s + 'UpLeg', s + 'Leg'], .02)))
    o_ = F_; f = Field(o_ + V(-.15, -.27, -o_[2] - .02), np.maximum(K_, o_) + V(.15, .16, .12), .0105); f.chain([K_ + V(0, .0, .035), lerp(K_, F_, .35) + V(.004 * x, .008, 0), F_ + V(0, .006, .03), F_ + V(0, .012, -.02)], [.086, .070, .052, .058], .03); f.chain([F_ + V(0, .01, -.03), F_ + V(.004 * x, -.09, -.036), F_ + V(.006 * x, -.150, -.030)], [.062, .066, .060], .03); f.halve(2, F_[2] - .083 * S + .012, 1); f.halve(2, K_[2] + .050, -1); bt = blob(f, 320, VI); q = bt.p; dye(bt, DK, ss(F_[2] + .05, F_[2] - .05, q[:, 2]) * .5); dye(bt, GO, ss(.012, .007, np.abs(q[:, 2] - K_[2] - .012)) * .0); parts.append((bt, m.weigh(q, [s + 'Leg', s + 'Foot', s + 'ToeBase'], .012)))
    cu = turn([(.066, -.030), (.094, -.034), (.104, -.006), (.102, .024), (.088, .030), (.070, .020)], 12, WH, (1, 1.04)); parts.append((at(cu, K_ + V(.002 * x, 0, .035), aim(U - K_)), s + 'Leg'))
    for i in range(6): a = i / 6 * TAU; pt = K_ + V(.002 * x, 0, .012) + V(math.sin(a) * .100, -math.cos(a) * .104, 0); parts.append((at(slab([(-.036, 0), (.036, 0), (0, -.062)], .010, .002, (TU, GO)[i % 2]), pt, R(0, 0, math.degrees(a))), s + 'Leg'))
    z0 = F_[2] - .083 * S + .014; ol = [(math.sin(t) * (.060 + .006 * math.cos(t)), -.052 - math.cos(t) * .122) for t in np.arange(12) / 12 * TAU]; so = []
    for zz, k_, c_ in ((z0, .96, WH), (z0 - .004, 1.06, WH), (z0 - .034, 1.06, WH), (z0 - .038, 1.03, CO), (z0 - .072, 1.06, CO), (z0 - .076, 1.10, WH), (.012, 1.12, WH), (.0, 1.06, WH)): so.append((zz, k_, c_))
    ring_ = np.array([[(F_[0] + X_ * k_, F_[1] - .052 + (Y_ + .052) * k_ + .0, zz) for X_, Y_ in ol] for zz, k_, _ in so]); sl = crisp(loft(ring_, WH), 30); dye(sl, CO, ss(z0 - .033, z0 - .039, sl.p[:, 2]) * ss(z0 - .077, z0 - .071, sl.p[:, 2])); dye(sl, GO, ss(.020, .010, sl.p[:, 2])); parts.append((sl, s + 'Foot')); parts.append((metal(at(turn([(0, -.006), (.022, -.005), (.024, .004), (0, .012)], 7, GO), F_ + V(.0, -.066, .052), (50, 0, 0)), 'gold'), s + 'Foot'))
    A1, E_, H_ = J[s + 'Arm'], J[s + 'ForeArm'], J[s + 'Hand']; f = Field(np.minimum(A1, H_) - .13, np.maximum(A1, H_) + .13, .0115); f.chain([A1, lerp(A1, E_, .6) + V(0, 0, -.008), E_ + V(.02 * x, 0, -.012), lerp(E_, H_, .35) + V(0, 0, -.006)], [.052, .062, .060, .040], .03); sl = blob(f, 200, WH, 1); parts.append((sl, m.weigh(sl.p, [s + 'Arm', s + 'ForeArm', s + 'Shoulder'], .02))); br = at(turn([(.030, -.085), (.046, -.080), (.050, -.02), (.044, .060), (.030, .066)], 9, VI), lerp(E_, H_, .72), aim(H_ - E_)); dye(br, GO, ss(.012, .006, np.abs((br.p - lerp(E_, H_, .72)) @ unit(H_ - E_) + .055))); parts.append((br, s + 'ForeArm')); parts.append((m.hand(s, SKIN, True, 3, 1.0, None, 300), s + 'Hand'))
# ---- coat, sash, short skirt with a zigzag, the cape
f = Field(V(-.26, -.22, HP[2] - .12), V(.26, .22, NK[2] + .05), .012); f.ell(S1 + V(0, 0, -.02), (.118, .096, .17)); f.ell(S2 + V(0, .004, .01), (.135, .100, .13), .05); f.chain([S1 + V(0, 0, -.06), HP + V(0, .004, -.05)], [.096, .118], .05); f.halve(2, HP[2] - .06, 1); co = blob(f, 300, WH, 1); parts.append((co, m.wear(co, .025)))
sk, WS = skirt(m, HP[2] + .02, HP[2] - .235, .150, .275, -180, 180, 24, 5, TU, TU2, .013, .010, 8, 1.0, legs=.98, rear=.5, seed=5, flare=.75); th = np.arctan2(sk.p[:, 0], -sk.p[:, 1]); zg = np.abs(((th / TAU * 13) % 1) - .5) * 2; dye(sk, WH, ss(.10, .06, np.abs(sk.v - .48 - .20 * zg))); dye(sk, CO, ss(.86, .90, sk.v)); parts.append((sk, WS)); parts += flags(sk, WS, h=.05, cols=(GO, CO), every=2)
parts.append((sash(m, HP[2] + .055, .124, .105, CO, .84, tilt=-8, col2=CO2), 'Hips')); parts.append((ball(KN + V(0, 0, .02), (.040, .034, .036), CO, 8, 6, .08), 'Hips')); a_, wa = hanging(m, ['sa1', 'sa2'], [KN, KN + V(-.03, -.03, -.17), KN + V(-.05, -.02, -.36)], [.05, .072, .088], CO, GO); parts.append((a_, wa))
net = []; NZ = 6
for v in np.linspace(0, 1, NZ): net.append([(math.sin(a) * lerp(.080, .285, v ** .75), .012 - math.cos(a) * lerp(.078, .215, v ** .75), lerp(NK[2] + .030, S2[2] - .07 - .045 * math.cos(a), v ** 1.4) + .010 * math.sin(a * 9) * v) for a in np.linspace(-math.pi, math.pi, 25)])
cp = cloth(np.array(net), WH, .013, TU2); cp.net = np.array(net); q = cp.p; vv = np.array([np.argmin(((cp.net - r_) ** 2).sum(2).min(1)) for r_ in q]) / (NZ - 1); an = np.arctan2(q[:, 0], -q[:, 1]); dye(cp, TU, ss(.70, .85, vv)); dye(cp, CO, ss(.10, .0, np.abs(vv - .6)) * .9); WP = m.smooth(cp, m.weigh(q, ['Spine2', 'Neck', 'LeftArm', 'RightArm', 'LeftShoulder', 'RightShoulder'], .045), 4); parts.append((cp, WP)); parts += flags(cp, WP, h=.050, cols=(GO, CO, WH), every=2)
# ---- the quiver, full
qv = turn([(0, -.005), (.040, .0), (.050, .10), (.054, .30), (.066, .36), (.066, .40), (.050, .40), (.046, .34), (0, .33)], 10, VI); dye(qv, GO, ss(.345, .355, qv.p[:, 2])); dye(qv, GO, ss(.05, .04, qv.p[:, 2])); dye(qv, CO, ss(.022, .014, np.abs(qv.p[:, 2] - .20))); QB = QO - QD * .18; parts.append((at(qv, QB, aim(QD)), 'Spine2'))
for i, (dx, dy, l_, c_) in enumerate(((.022, .010, .02, TU), (-.020, .016, -.015, WH), (.004, -.024, .035, CO))): a_ = at(arrow(.5, c_), (0, 0, .5), (180, 0, 40 * i)); parts.append((at(a_, QB + aim(QD) @ V(dx, dy, .06 + l_), aim(QD)), 'Spine2'))
bs = [V(math.sin(a) * .145, -math.cos(a) * .115 + .004, S2[2] - .06 - .13 * math.sin(a)) for a in np.linspace(-2.5, 2.5, 9)]; st = lock(bs, [.036] * 9, [.010] * 9, lambda p: p * [1, 1, 0], DK, None, 12, .1, 6); parts.append((st, m.wear(st, .03)))
# ---- the hood, deep and pointed, its end hanging down behind; the plaits; the mask of a falcon
f = Field(HD + V(-.27, -.27, -.17), HD + V(.27, .33, .47), .0115); f.ell(Z(0, .012, .140), (.208, .222, .240)); f.ell(Z(0, .040, -.050), (.165, .150, .095), .06); f.chain([Z(0, .06, .30), Z(0, .16, .33), TK], [.130, .095, .060], .06); f.ell(Z(0, -.215, .088), (.148, .165, .158), .02, cut=True); hd = blob(f, 760, TU, 2); q = hd.p - HD; e_ = np.sqrt((((q - V(0, -.215, .088)) / V(.148, .165, .158)) ** 2).sum(1)); dye(hd, TU2, ss(.02, -.12, q[:, 2]) * .6); dye(hd, GO, ss(1.26, 1.20, e_)); dye(hd, CO2, ss(1.10, 1.05, e_)); dye(hd, DK, ss(1.10, 1.05, e_) * ss(-.12, -.05, q[:, 1]) * .8); parts.append((hd, m.share(hd, {'Head': ss(-.10, -.03, q[:, 2]) + .001, 'Neck': 1 - ss(-.10, -.03, q[:, 2])})))
a_, wa = hanging(m, ['ho1', 'ho2', 'ho3'], [TK + V(0, -.05, .01), TK + V(0, .13, -.10), TK + V(0, .19, -.28), TK + V(0, .18, -.46)], [.115, .095, .070, .035], TU, TU2, .042, 8, (0, 1, .4)); parts.append((a_, wa)); ta = at(fuse([ball((0, 0, 0), .030, GO, 7, 5), horn([(0, 0, -.01), (0, 0, -.06), (0, 0, -.11)], .034, 6, CO, 2)]), TK + V(0, .18, -.47)); parts.append((ta, 'ho3'))
for x in ('L', 'R'):
    sd = 1 if x == 'L' else -1; P0 = Z(.115 * sd, -.115, .06); pts = [P0, P0 + V(.035 * sd, -.045, -.08), P0 + V(.055 * sd, -.060, -.20), P0 + V(.070 * sd, -.050, -.36)]; kk = []
    for i, t in enumerate(np.linspace(.08, .92, 7)): r_ = .033 * (1 - .35 * t); kk.append((at(ball((0, 0, 0), (r_ * 1.05, r_ * .9, r_ * 1.25), DK if i % 2 else VI, 6, 4), spline(np.array(pts), t), (0, (18 if i % 2 else -18), 0)), t))
    for k_, t in kk: parts.append((k_, m.share(k_, {'pl%s1' % x: max(0, 1 - t * 1.3), 'pl%s2' % x: min(1, t * 1.3)})))
    e_ = spline(np.array(pts), .97); parts.append((metal(at(turn([(.012, -.012), (.024, -.012), (.026, .0), (.024, .012), (.012, .012)], 8, GO), e_), 'gold'), 'pl%s2' % x)); parts.append((horn([e_, e_ + V(.004 * sd, .004, -.03), e_ + V(.004 * sd, .012, -.075)], .022, 6, CO, 3), 'pl%s2' % x))
MC = Z(0, -.010, .095); MW, MH = .150, .155
def msk(u, v, d=0.0):      # a falcon's brow: broad above with two points, narrow at the beak
    w = MW * (1 - .30 * max(0, -v) ** 1.6 - .06 * max(0, v) ** 3); a = u * 1.15; return MC + V(math.sin(a) * w * 1.08, -math.cos(a) * (.142 + d) * (1 - .12 * v * v), v * MH + .055 * max(0, v) * abs(u) ** 2.2)
U_, V_ = np.linspace(-1, 1, 11), np.linspace(-1, 1, 8); mk = cloth(np.array([[msk(u, v) for u in U_] for v in V_[::-1]]), WH, .014); q = mk.p - MC; u_, v_ = q[:, 0] / MW, q[:, 2] / MH; dye(mk, TU, ss(.30, .62, v_ - .30 * np.abs(u_))); dye(mk, TU, ss(.72, .92, np.abs(u_))); dye(mk, '#ffd2a8', ss(-.2, -1, v_) * .5); parts.append((mk, 'Head'))
def on(s_, u, v, d=.0045, **k): p0 = msk(u, v); r = sign_on(mk, s_, p0 + V(0, -.02, 0), unit(V(math.sin(u * 1.15) * .8, -1, 0)), lift=d, **k); parts.append((r, 'Head')) if r is not None else print('   a sign fell off', u, v)
for x in (1, -1):      # great round eyes, half shut by a lid: not impressed
    on(dot(.052, DK, 1.0, 16), .47 * x, .10); on(dot(.043, '#ffb62e', .10, 16), .47 * x, .10, .0070); on(dot(.020, '#2a1040', 1.0, 10), .42 * x, .06, .0095); on(dot(.008, 'white', .1, 6), .49 * x, .16, .0115); g_ = np.linspace(0, math.pi, 9); on(fan_([(math.cos(a) * .054, math.sin(a) * .050 + (.004 + .30 * x * math.cos(a) * .054)) for a in g_], TU2, 1.0, 1), .47 * x, .17, .0115); on(stroke([(-.058 * x, -.018), (0, -.002), (.066 * x, .022), (.096 * x, .052)], [.010, .016, .014, .004], DK, 1.0, 8), .47 * x, .19, .0125)
    on(stroke([(0, .030), (.004 * x, 0), (-.012 * x, -.045)], [.018, .016, .002], CO, 1.0, 6), .56 * x, -.42)
bk = lock([msk(0, .26, -.004), msk(0, .10, .040), msk(0, -.16, .078), msk(0, -.52, .072), msk(0, -.72, .044)], [.036, .064, .066, .040, .008], [.020, .046, .054, .036, .008], lambda p: V(0, -1, .2), GO, '#8a4a2a', 9, .15, 7); parts.append((metal(bk, 'gold'), 'Head')); [parts.append((ball(msk(.115 * x, -.02, .052), (.007, .010, .007), DK, 5, 4), 'Head')) for x in (1, -1)]
# ---- the falcon on the hood, masked itself
AX = unit(V(0, .52, -.85)); NB = unit(V(0, .85, .52)); f = Field(FC + V(-.13, -.15, -.19), FC + V(.13, .16, .15), .0085); f.ell(FC, (.082, .080, .125), .0, R(-24, 0, 0)); f.ell(FC + V(0, -.022, .02), (.074, .066, .085), .03); f.limb(FC + V(0, -.02, .06), FH, .060, .052, .03); fb = blob(f, 340, '#8a5a78'); q = fb.p - FC; fr = ss(.0, -.045, q[:, 1]); dye(fb, WH, fr); sp = ss(.55, .8, np.cos(q[:, 0] * 190) * np.cos(q[:, 2] * 150)) * fr; dye(fb, '#b06a5a', sp); parts.append((fb, 'fal'))
f = Field(FH + V(-.10, -.12, -.08), FH + V(.10, .10, .13), .0075); f.ell(FH + V(0, -.006, .040), (.062, .064, .058)); hh = blob(f, 200, '#8a5a78'); q = hh.p - FH; dye(hh, WH, ss(-.02, -.05, q[:, 1]) * ss(.045, .02, q[:, 2])); parts.append((hh, 'falH'))
kc = FH + V(0, -.006, .028); kr = turn([(.050, -.040), (.066, -.030), (.0685, .0), (.064, .020), (.052, .022)], 14, CO); parts.append((at(kr, kc, (8, 0, 0)), 'falH')); parts.append((slab([(-.040, 0), (.040, 0), (0, -.066)], .012, .002, CO), 'falH')); tri = parts.pop()[0]; parts.append((at(tri, kc + V(0, -.066, -.022), (-12, 0, 0)), 'falH')); bb = lock([kc + V(0, -.062, .020), kc + V(0, -.092, .012), kc + V(0, -.100, -.012)], [.030, .024, .004], [.022, .020, .004], lambda p: V(0, -1, .5), GO, DK, 7, .1, 4); parts.append((bb, 'falH'))
for x in (1, -1): parts.append((gem_eye(FH + V(.032 * x, -.046, .058), .0185, V(.55 * x, -.83, .05), '#ffb62e', DK, .08), 'falH')); parts.append((lock([FH + V(.008 * x, -.070, .068), FH + V(.034 * x, -.062, .078), FH + V(.066 * x, -.030, .096)], [.014, .018, .004], [.010, .012, .004], lambda p: V(0, -1, .6), DK, None, 5, .1, 3), 'falH')); parts.append((pipe([FC + V(.034 * x, -.01, -.10), FC + V(.040 * x, -.016, -.170)], [.024, .012], 6, 2, WH), 'fal')); [parts.append((horn([FA + V(.042 * x, -.012, .016), FA + V(.042 * x + d_ * .5, -.050, .016), FA + V(.042 * x + d_, -.072, -.008)], .010, 4, GO, 2), 'fal')) for d_ in (-.018, 0, .018)]
parts += [(horn([kc + V(.0, .062, .0), kc + V(.030 * x, .095, .012), kc + V(.044 * x, .13, -.006)], .016, 5, CO, 2), 'falH') for x in (1, -1)]
for i, x_ in enumerate((-1, 0, 1)): parts.append((at(leaf(.19, .050, '#7a4a6a', .1, .15, 5, DK, .75, 0, .006), TA + V(0, -.012, .012), lie(V(.16 * x_, .52, -.85), NB)), 'falT'))
def wing(s):
    k = 'L' if s > 0 else 'R'; o = WO[0 if s > 0 else 1]; r_ = []
    for i in range(6): t = i / 5; root = o + V(s * lerp(.02, .30, t), 0, 0) + AX * lerp(.02, -.02, t); d = unit(AX * lerp(1.0, .22, t) + V(s, 0, 0) * lerp(.75, 1.0, t)); l_ = lerp(.13, .24, t); lf = at(leaf(l_, .066, lerp(C('#8a5a78'), C('#6a3a72'), t), .06, .10, 5, DK, .70, 0, .006), root + NB * .004 * i, lie(d, NB)); r_.append((lf, m.share(lf, {'w%s1' % k: 1 if t < .5 else .3, 'w%s2' % k: 0 if t < .5 else .7})))
    arm_ = pipe([o + V(-s * .012, 0, 0), o + V(s * .10, 0, 0) - AX * .010, o + V(s * .20, 0, 0) - AX * .006, o + V(s * .32, 0, 0) - AX * .02], [.026, .026, .020, .010], 6, 9, '#8a5a78'); dye(arm_, GO, ss(.012, .006, np.abs((arm_.p[:, 0] - o[0]) * s - .16))); t = ss(.12, .20, (arm_.p[:, 0] - o[0]) * s); r_.append((arm_, m.share(arm_, {'w%s1' % k: 1 - t, 'w%s2' % k: t}))); return r_
parts += wing(1) + wing(-1)
tot = sum(len(k.f) for k, _ in parts); print('   parts by size', sorted([(len(k.f), i) for i, (k, _) in enumerate(parts)], reverse=True)[:16], tot, len(parts)); m.one(parts, reach=.09)
# ================================================================ movements
def falcon(p, u, open_=0.0, flap=0.0, turns=1, look=(0, 0, 0), lean=0.0, n=1, lift=0.0):
    """open_ 0 folded .. 1 spread; flap: degrees up and down, turns a clip"""
    c = S_(u * turns); 
    for k, s in (('L', 1), ('R', -1)): p.turn('w%s1' % k, NB, -s * -66 * (1 - open_)); p.turn('w%s1' % k, AX, s * (flap * c + 8 * open_)); p.turn('w%s2' % k, NB, -s * -14 * (1 - open_)); p.turn('w%s2' % k, AX, s * flap * .7 * S_(u * turns, -.12))
    p.rot('fal', lean + 2 * S_(u * n), 0, 3 * S_(u * n, .2)); p.move('fal', 0, 0, lift); p.rot('falH', *(V(*look) - V(lean * .7, 0, 0))); p.rot('falT', -6 * open_ + 4 * S_(u * n, .3), 0, 0)
def cloths(u, p, turns=1, k=1.0, wind=0.0):
    dangle(p, ['ho1', 'ho2', 'ho3'], u, 4 * k, turns, .12, wind); dangle(p, ['sa1', 'sa2'], u, 5 * k, turns, .14, -wind * .4); [dangle(p, ['pl%s1' % x, 'pl%s2' % x], u, 5 * k, turns, .14, -wind * .35) for x in 'LR']
def lefthand(p, off, d, e=(1, 0, 0), k=1.0, pole=(.7, .4, -.5)): G, P = foe.fk(p); reach(p, ('LeftArm', 'LeftForeArm', 'LeftHand'), P['LeftArm'] + V(*off) * S, grip('Left', d, e), pole, k)
def righthand(p, off, M=None, k=1.0, pole=(-.7, .4, -.5)): G, P = foe.fk(p); reach(p, ('RightArm', 'RightForeArm', 'RightHand'), P['RightArm'] + V(*off) * S, M, pole, k)
m.nature = dict(crouch=.02, wide=.03, lean={'Spine1': 3, 'Spine2': 3, 'Neck': -3, 'Head': -3}, out=4)
step = lambda u, *a: key(u, *a)
def idle(u, p, s):      # she leans on one hip and drums on the bow; the bird looks about in jerks and looks down at her
    p.move('Hips', .018, 0, .003 * S_(u * 2)); p.rot('Hips', 0, 0, 4); p.rot('Spine1', 0, 6, -5); p.rot('Head', 3 * S_(u), 7 * S_(u, .15), 5); lefthand(p, (.12, -.40, -.16 + .01 * S_(u * 2)), (.06, -.12, 1), (0, -1, 0)); righthand(p, (-.12, -.02, -.52 + .006 * S_(u * 2)), None, .9)
    y = step(u, (0, 0), (.10, 0), (.13, 34), (.30, 34), (.33, -30), (.52, -30), (.55, 0), (.94, 0), (1, 0)); d = step(u, (0, 0), (.55, 0), (.59, 52), (.80, 52), (.84, 0), (1, 0)); w = bump(u, .84, .90, .97); falcon(p, u, .75 * w, 18 * w, 9, (d, y, step(u, (0, 0), (.30, 12), (.52, -12), (.60, 0), (1, 0))), .35 * d, 1); cloths(u, p, 2, .8); bow(p)
m.lend('idle', 'idle', slow=.42, also=idle, loop=True)
def go(turns, wind, op, fl):
    def f(u, p, s): lefthand(p, (.30, -.02 - .06 * S_(u), -.42), (.22, -.80, .42), (.3, -.4, -1)); falcon(p, u, op, fl, turns * 1, (6, 0, 0), 10 if op else 5, turns); cloths(u, p, turns, 1.2, wind); bow(p)
    return f
m.lend('walk', 'walk', slow=.80, also=go(2, 8, 0, 0)); m.lend('run', 'run', slow=.86, also=go(2, 38, .85, 26), lean={'Spine1': 6, 'Spine2': 5, 'Neck': -5, 'Head': -5})
def shot(t_grab, t_nock, t_rel, tot):
    def f(u, p, s): bow.shot(p, s, t_grab, t_nock, t_rel); k = bump(u, t_nock / tot, t_rel / tot, min(1, t_rel / tot + .25)); w = bump(u, t_rel / tot - .02, t_rel / tot + .05, min(1, t_rel / tot + .35)); falcon(p, u, .9 * w, 20 * w, 5, (10 * k, 0, 16 * k), 20 * k); cloths(u, p, 1, 1.5)
    return f
A_ = dict(lean={'Spine1': 3, 'Spine2': 3, 'Neck': -4, 'Head': -2}, crouch=.02); SH = [('bow_draw', .10, .62, .34), ('bow_draw', .62, 1.05, .22), ('bow_shoot', .04, .70, .56)]
chained(m, 'shoot', SH, .05, also=shot(.14, .33, .54, 1.12), **A_)
m.lend('arrow_rain', 'bow_volley', slow=1.10, also=lambda u, p, s: (bow.shot(p, s, .22, .52, 1.08), falcon(p, u, key(u, (0, 0), (.25, .2), (.5, 1), (.8, 1), (1, 0)), 34 * key(u, (0, 0), (.3, 1), (.8, 1), (1, 0)), 6, (-30 * bump(u, .2, .55, .9), 0, 0), 0, 1, .10 * key(u, (0, 0), (.3, 0), (.5, 1), (.75, 1), (1, 0))), cloths(u, p, 2, 1.5)))
def stab(u, p, s): w = bump(u, .2, .35, .7); falcon(p, u, .9 * w, 24 * w, 4, (0, 0, 0), 16 * w); cloths(u, p, 1, 1.8); bow(p, 0, 0, 1.0 if .10 < u < .88 else 0.0, unit(V(.05, -1, -.12) + V(-.3, .9, 1.2) * (1 - ss(.10, .24, u)) + V(-.3, .9, 1.2) * ss(.70, .88, u)))
m.lend('attack', 'stab', slow=1.10, also=stab)
def sweep(u, p, s):      # the bow itself, swung by one end of its grip
    w = bump(u, .2, .4, .8); falcon(p, u, .9 * w, 24 * w, 4, (0, 0, 0), 12 * w); cloths(u, p, 1, 2.0); bow(p)
m.lend('attack2', 'swing_1h_a', mirror=True, slow=1.10, also=sweep)
def whistle(u, p, s):      # two fingers in the beak; the bird rises, beats its wings, and comes down again
    g = key(u, (0, 0), (.16, 1), (.55, 1), (.75, 0), (1, 0)); w = key(u, (0, 0), (.22, 0), (.36, 1), (.78, 1), (.94, 0), (1, 0)); p.rot('Spine1', -5 * g); p.rot('Head', -10 * g); lefthand(p, (.12, -.40, -.16), (.06, -.12, 1), (0, -1, 0)); G, P = foe.fk(p); to = P['Head'] + G['Head'] @ V(-.055, -.265, .0); reach(p, ('RightArm', 'RightForeArm', 'RightHand'), lerp(P['RightArm'] + V(-.12, -.02, -.52) * S, to, g), None, (-.7, .2, -.6)); falcon(p, u, w, 38 * w, 6, (0, 0, 0), 6 * w, 1, .20 * w * (1 + .12 * S_(u * 6, .25))); cloths(u, p, 2, 1.0 + .8 * w); bow(p)
m.lend('cast', 'idle', cut=(0, 1.5), loop=False, also=whistle)
m.lend('hit', 'flinch', also=lambda u, p, s: (falcon(p, u, bump(u, 0, .25, .9), 40 * bump(u, 0, .3, 1), 3, (0, 0, 0), -10 * bump(u, 0, .3, 1)), cloths(u, p, 2, 2.0), bow(p)))
def dead(u, p, s):      # she falls; the bird stays up, comes down on her and hangs its head
    cloths(u, p, 1, 1 - u); w = key(u, (0, 0), (.15, 1), (.72, 1), (.86, 0), (1, 0)); G, P = foe.fk(p); falcon(p, u, w, 38 * w, 6, (46 * ss(.84, .96, u), 0, 0), 0)
    k = ss(.10, .40, u); p.R['fal'] = foe._slerp(np.eye(3), G['Head'].T, float(k)) @ p.R.get('fal', np.eye(3)); up_ = .16 * bump(u, .1, .5, .86); p.t['fal'] = p.t.get('fal', 0) + G['Head'].T @ V(0, 0, up_)
m.lend('death', 'fall_dead', also=lambda u, p, s: (dead(u, p, s), bow(p))); foe.lay(m, 'death', 'Hips', .04, .35, .6)
tip = bow.P(-.1, bow.h); foe.when(m, 'attack', 'RightHand', bow.pinch + V(0, -.5, 0)); foe.when(m, 'attack2', 'LeftHand', tip)
m.save(OUT)
