"""goblin_hunter, Moonwhisper Woods: a lean goblin under a hood made of one great leaf, a cloak of leaves, a bow as tall as he is. About 1.35 m."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zw import *; from rig import *; from man import *; from many import where; from aid import *
OUT = args()[0]
m = Man(S=.76, leg=.86, torso=.90, arm=1.16, shoulder=.92, neck=.55, head=1.5, thick=1.02, hand=1.40); J, S_z = m.J, m.S; HD = J['Head']; Z = lambda x, y, z: HD + V(x, y, z)
SK, DK, TE, TL, VI, MG, GL = 'goblin', '#4f9a4a', '#159a8c', '#5fe0b0', '#5b3fb0', '#d94fb0', '#ff9ae0'
sp2 = J['Spine2']
m.bone('jaw', 'Head', Z(0, -.02, .02), Z(0, -.15, -.01), .03); m.pair('ear', 'Head', Z(.115, .015, .14), Z(.30, .16, .30), .025); m.bone('stalk', 'Head', Z(0, .17, .27), Z(0, .27, .40), .02)
m.bone('cape1', 'Spine2', sp2 + V(0, .10, .10), sp2 + V(0, .20, -.18), .06); m.bone('cape2', 'cape1', sp2 + V(0, .20, -.18), sp2 + V(0, .27, -.52), .06)
bo = m.hold(ball((0, 0, 0), .001), 'Left').p.mean(0); X_, Y_, Zb = V(1, 0, 0), V(0, 0, 1), V(0, -1, 0); P_ = lambda x, z, y=0: bo + X_ * x + Zb * z + Y_ * y; h_ = .60; st = -.150
m.bone('bowA', 'LeftHand', P_(.0, .10), P_(-.05, .5), .02); m.bone('bowB', 'LeftHand', P_(.0, -.10), P_(-.05, -.5), .02); m.bone('nock', 'LeftHand', P_(st, 0), P_(st + .05, 0), .01); m.bone('arrow', 'LeftHand', P_(st, 0, .018), P_(st + .66, 0, .018), .01)
# ---- the head: long, narrow, a nose like a hook, one eye shut to aim
f = Field(HD - .30, HD + .42, .0092); f.ell(Z(0, .02, .160), (.128, .142, .135)); f.ell(Z(0, -.055, .085), (.112, .098, .080), .05); f.ell(Z(0, -.105, .008), (.050, .055, .040), .045); f.ell(Z(0, -.135, -.022), (.024, .028, .022), .02)
for x in (1, -1): f.limb(Z(.016 * x, -.138, .160), Z(.108 * x, -.080, .212), .024, .018, .02); f.ell(Z(.092 * x, -.085, .092), (.036, .042, .030), .03); f.ell(Z(.056 * x, -.132, .140), (.038, .036, .036), .015, cut=True)
f.chain([Z(0, -.130, .155), Z(0, -.200, .150), Z(0, -.262, .100), Z(0, -.272, .042)], [.024, .031, .029, .013], .02); f.ell(Z(.024, -.185, .108), (.018, .020, .014), .012); f.ell(Z(-.024, -.185, .108), (.018, .020, .014), .012)
f.chain([Z(-.080, -.115, .056), Z(-.02, -.165, .034), Z(.040, -.155, .040), Z(.090, -.108, .070)], [.009, .011, .011, .008], .012, cut=True)
head = blob(f, 1300, SK); q = head.p - HD; dye(head, '#d8d05a', ss(.08, .0, q[:, 2]) * ss(0, -.1, q[:, 1]) * .5); dye(head, '#ff8a5a', np.exp(-((q - V(0, -.262, .06)) ** 2).sum(1) / .0020) * .7); dye(head, '#4c2a4a', ((np.abs(q[:, 2] - (.040 + np.abs(q[:, 0] + .01) * .24)) < .009) & (q[:, 1] < -.095) & (np.abs(q[:, 0]) < .09)).astype(float) * .85)
paint = [k for x in (1, -1) for k in (lay(head, stroke([(-.026, .010), (.0, .0), (.026, .012)], [.004, .014, .005], '#ff9ae0', .75, 4), Z(.080 * x, -.10, zz), (x * .8, -1, 0), lift=.003, roll=-16 * x) for zz in (.088, .062)) if k is not None]      # his paint
eyes = [eye(Z(.056, -.115, .140), .034, (.12, -1, .02), 'amber', '#fff2c0', .36, 1.5, .30, DK, .16), eye(Z(-.056, -.115, .138), .033, (-.12, -1, .0), 'amber', '#fff2c0', .36, 1.5, .30, DK, .62)]
teeth = [horn([Z(x, -.140 + abs(x) * .3, .022), Z(x, -.150 + abs(x) * .3, .052), Z(x * 1.02, -.146 + abs(x) * .3, .076)], .009, 5, 'cream', 3) for x in (.052, -.034)]
ear = leaf(.40, .125, SK, -.16, .40, 6, '#ff9a7a', .34, 0, .011); ear = at(ear, Z(.105, .0, .135), R(0, 0, 118) @ R(-36, 0, 0) @ R(0, 40, 0)); notch = at(leaf(.075, .06, 'gold', .1, .3, 3), Z(.17, .05, .155), (70, 0, 100)); earR = mirror(ear)
# ---- the hood: one great leaf, its tip a beak over his brow, its stalk curling up behind
f = Field(HD - .40, HD + .60, .012); f.ell(Z(0, .040, .165), (.158, .165, .162)); f.chain([Z(0, -.06, .275), Z(0, -.17, .285), Z(0, -.255, .240), Z(0, -.295, .195)], [.085, .060, .030, .008], .07, flat=.55, up=(0, 0, 1)); f.chain([Z(0, .12, .25), Z(0, .20, .29)], [.10, .035], .06); f.ell(Z(0, .025, -.035), (.185, .155, .085), .05); f.ell(Z(0, -.155, .100), (.118, .165, .150), .02, cut=True); [f.limb(Z(.09 * x, .0, .135), Z(.24 * x, .10, .20), .036, .046, .01, cut=True) for x in (1, -1)]
hood = crisp(blob(f, 1000, TE, 1), 60); q = hood.p - HD; dye(hood, VI, ss(.05, -.07, q[:, 2]) * .85); dye(hood, MG, ss(-.17, -.28, q[:, 1]) * .8); dye(hood, TL, np.exp(-(q[:, 0] / .013) ** 2) * ss(.18, .24, q[:, 2]) * .9); dye(hood, TL, ss(.30, .40, np.sin((q[:, 1] * 1.0 + np.abs(q[:, 0]) * 1.1) * 52)) * ss(.02, .05, np.abs(q[:, 0])) * ss(.10, .2, q[:, 2]) * .45)
stalk = pipe([Z(0, .16, .265), Z(0, .235, .325), Z(.01, .255, .400), Z(.03, .215, .440), Z(.045, .185, .415)], [.030, .020, .015, .013, .015], 7, 9, TE); dye(stalk, MG, ss(.36, .44, stalk.p[:, 2] - HD[2]))
# a snail lives on the hood
sn = Z(.075, .020, .325); body_ = pipe([sn + V(-.01, .055, -.012), sn + V(.004, .0, -.004), sn + V(.012, -.048, .000), sn + V(.018, -.070, .030)], [.007, .017, .015, .014], 7, 7, '#ffd9a0'); sh = [at(turn([(.004, -.020), (.030, -.012), (.036, 0), (.030, .012), (.004, .020)], 11, MG), sn + V(.006, .010, .034), (0, 90, 8))]; dye(sh[0], '#ffe0f4', (np.sin(np.arctan2(sh[0].p[:, 2] - sn[2] - .034, sh[0].p[:, 1] - sn[1] - .01) * 2 + np.linalg.norm(sh[0].p - sn - V(.006, .01, .034), axis=1) * 160) > .2).astype(float)); sh[0].a[:] = .30; horns_ = [pipe([sn + V(.018, -.074, .036), sn + V(.018 + .014 * x, -.092, .062)], [.0045, .0055], 5, 2, '#ffd9a0') for x in (1, -1)]; snail = fuse([body_, *sh, *horns_])
body = m.flesh(1690, SK, chest=.92, belly=.92, arms=.90, legs=.92, muscle=.95, hunch=.5, vox=.0122); dye(body, '#d8d05a', ss(-.03, -.12, body.p[:, 1]) * ss(.1, 0, np.abs(body.p[:, 0])) * .5)
# ---- a short tunic of violet hide, a rope for a belt, a skirt of leaves
B = J['Spine']; f = Field(B - .42, B + .52, .0125); f.ell(B + V(0, -.004, .02), (.142, .118, .16)); f.ell(sp2 + V(0, .010, .015), (.158, .125, .145), .06); f.chain([B + V(0, 0, -.05), J['Hips'] + V(0, 0, -.09)], [.132, .155], .05); f.halve(2, J['Hips'][2] - .08, 1)
for x in (1, -1): f.limb(J['LeftArm'] * [x, 1, 1] + V(-.04 * x, 0, 0), J['LeftArm'] * [x, 1, 1] + V(.07 * x, 0, -.004), .062, .062, .03)
tun = crisp(blob(f, 850, '#6a3f86', 1), 55); q = tun.p; dye(tun, '#8f58a8', ss(B[2] + .05, B[2] + .32, q[:, 2]) * .8); dye(tun, 'amber', ss(.020, .006, np.abs(q[:, 0] - .02 - (q[:, 2] - B[2]) * .15)) * (q[:, 1] < 0) * ss(B[2], B[2] + .05, q[:, 2]) * .9)
belt = at(rope([(.146 * math.cos(a), .124 * math.sin(a), 0) for a in np.linspace(0, TAU, 13)], .017, 'rope', 6), B + V(0, -.004, -.045)); knot = fuse([ball(B + V(.05, -.128, -.045), .026, 'rope', 7, 5), pipe([B + V(.05, -.135, -.05), B + V(.062, -.150, -.12), B + V(.055, -.148, -.17)], [.012, .011, .014], 5, 4, 'rope')]); parts = []
skirt = []
for i in range(11): a = i / 11 * 360 + 8; d = V(math.sin(math.radians(a)), -math.cos(math.radians(a)) * .88, 0); g_ = (i * 7) % 3; s = leaf(.20 + .02 * g_, .125, (TE, '#1f7fa0', VI)[g_], .12, .25, 4, (TL, TL, MG)[g_], .5, 0, .008); y = -unit(d * .34 + V(0, 0, -1)); z = unit(d + V(0, 0, .34)); z = unit(z - y * (z @ y)); skirt.append(at(s, B + d * .128 + V(0, 0, -.035), np.stack([np.cross(y, z), y, z], 1)))
skirt = fuse(skirt)
# ---- the cloak: four rows of leaves from the shoulders to the knees, no two of one colour
cl = []; COL = [(TE, TL), ('#1b7f9c', TL), (VI, MG), ('#2ab58a', '#d8f57a'), ('#7a45c0', '#ff9ad8')]; g = rng(4)
for r_, (z0, y0, n, wide, L, W_) in enumerate(((-.44, .235, 5, .19, .30, .20), (-.26, .195, 6, .205, .30, .20), (-.08, .150, 6, .200, .29, .19), (.10, .085, 7, .178, .27, .17))):
    for i in range(n):
        u = (i + .5) / n * 2 - 1; an = u * (88 + 6 * r_); d = V(math.sin(math.radians(an)), math.cos(math.radians(an)), 0); at_ = sp2 + V(d[0] * wide, d[1] * (y0 - .02) + .02, z0 - .02 * abs(u) + g.uniform(-.015, .015)); c = COL[(i * 2 + r_ * 3 + int(g.rand() * 2)) % 5]; s = leaf(L * g.uniform(.92, 1.1), W_, c[0], -.10, .30, 5, c[1], .48, 0, .009); sl = .30 + .10 * r_; y = -unit(d * sl + V(0, 0, -1)); z = unit(d + V(0, 0, sl)); z = unit(z - y * (z @ y)); cl.append((at(s, at_, np.stack([np.cross(y, z), y, z], 1)), r_, u))
for s, r_, u in cl:
    if r_ == 3: parts.append((s, m.share(s, {'Spine2': .75, 'cape1': .25}) if abs(u) < .7 else m.share(s, {'Spine2': .6, ('Left' if u > 0 else 'Right') + 'Shoulder': .4})))
    else: k = [.0, .25, .9][r_]; parts.append((s, m.share(s, {'cape2': 1 - k, 'cape1': k})))
clasp = shine(sp2 + V(0, -.135, .165), .026, '#ffe08a', .15, 8, 6); parts.append((clasp, 'Spine2'))
# ---- the quiver over his right shoulder: arrows with leaf feathers, and somebody's spoon
QD = unit(V(-.42, .12, 1)); QO = sp2 + V(.04, .165, -.12); Mq = aim(QD); qv = at(turn([(.040, -.16), (.054, -.12), (.058, .08), (.066, .16), (.056, .17), (.050, .10)], 10, 'leather'), QO, Mq); dye(qv, 'amber', ss(.02, .008, np.abs((qv.p - QO) @ QD - .13)) * .8); dye(qv, 'darkleather', ss(-.08, -.16, (qv.p - QO) @ QD)); parts.append((qv, 'Spine2'))
def arrow(L=.66, col='#ff7ad0', tip='#fff0a0'):
    """tail at the nought, along +z"""
    sh_ = pipe([(0, 0, 0), (0, 0, L)], .0085, 5, 2, 'palewood', ends=('flat', 'flat')); hd_ = crisp(turn([(.004, L - .02), (.026, L), (.0, L + .085)], 4, tip, (1, .5)), 20); hd_.a[:] = .22; fe = [at(leaf(.135, .062, col, -.05, .1, 3, 'white', .5, 0, .004), (0, 0, .150), R(0, 0, 120 * i) @ R(90, 0, 0)) for i in range(3)]; fe = [at(leaf(.13, .055, col, 0, .05, 3, 'white', .4), (0, 0, 0), R(0, 0, 120 * i) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float).T) for i in range(3)]
    for q_ in fe: q_.p[:, 2] = -q_.p[:, 2] if q_.p[:, 2].mean() < 0 else q_.p[:, 2]; q_.p[:, 2] += .015
    return fuse([sh_, hd_, *fe])
AR = arrow()
for i, (x, y, z, c) in enumerate(((.026, .012, .02, '#ffb53a'), (-.024, .018, .04, '#ff7ad0'), (.0, -.026, -.01, '#7af0e0'))): a = arrow(.36, c); a = at(a, (0, 0, .46 + z), (180, 0, 40 * i)); a = at(a, (x, y, -.15)); parts.append((at(a, QO, Mq), 'Spine2'))
spoon = fuse([pipe([(0, 0, -.1), (0, 0, .24)], .009, 5, 2, 'silver'), ball((0, 0, .285), (.032, .012, .046), 'silver', 8, 6)]); parts.append((at(metal(spoon, 'silver'), QO + QD * .06, Mq @ R(6, -10, 60)), 'Spine2')); strap = lock([QO + QD * .10, sp2 + V(-.135, .02, .175), sp2 + V(-.06, -.135, .06), B + V(.10, -.120, .02), B + V(.150, .02, -.02), QO - QD * .12], [.018] * 6, [.008] * 6, lambda p: p - (sp2 + V(0, .02, -.05)), 'darkleather', None, 9, .1, 6); parts.append((strap, m.wear(strap)))
# ---- the bow: a living branch, its string a thread of light
line_ = [(st, h_), (-.10, .565), (-.012, .47), (.030, .28), (.010, .10), (0, 0), (.010, -.10), (.030, -.28), (-.012, -.47), (-.10, -.565), (st, -h_)]; bw = pipe([P_(x, z) for x, z in line_], [.012, .017, .022, .029, .026, .023, .026, .029, .022, .017, .012], 7, 26, 'barkviolet', ends=('round', 'round')); zb = (bw.p - bo) @ Zb; streaks(bw, '#b08ac8', 3, 1, 9, .4, .1, .8); dye(bw, 'rope', ss(.075, .055, np.abs(zb)) * .95); dye(bw, TL, ss(.44, .56, np.abs(zb)) * .8)
def limbs(k): z_ = (k.p - bo) @ Zb; a = ss(.05, .20, z_); b_ = ss(-.05, -.20, z_); return m.share(k, {'LeftHand': 1 - a - b_, 'bowA': a, 'bowB': b_})
tw = [at(leaf(.13, .062, TE, .2, .3, 4, TL, .45, 0, .005), P_(.03, z0), R(rx_, 0, 90 + rz_)) for z0, rx_, rz_ in ((.33, 20, 40), (-.30, -10, -40), (.40, -30, -10))]; tc = [shine(P_(x, z), .017, GL, .06, 7, 5) for x, z in ((st, h_), (st, -h_))]
parts += [(bw, limbs(bw)), *[(k, limbs(k)) for k in tw + tc]]
for e, bn in ((h_, 'bowA'), (-h_, 'bowB')): s = pipe([P_(st, e), P_(st, 0)], .0055, 4, 8, '#ffd0f4', ends=(None, None)); s.a[:] = .10; t = np.abs((s.p - bo) @ Zb) / h_; parts.append((s, m.share(s, {bn: t, 'nock': 1 - t})))
A0 = P_(st, 0, .018); ar = at(AR, A0, aim(X_, Y_)); parts.append((ar, 'arrow'))
# ---- all of it together
q = head.p - HD; ja = ss(.040, .022, q[:, 2]) * ss(-.02, -.09, q[:, 1])
parts = [(body, m.wear(body)), (head, m.share(head, {'Head': 1 - ja, 'jaw': ja})), (tun, m.wear(tun, .03)), *[(e, 'Head') for e in eyes], (hood, 'Head'), (stalk, 'stalk'), (snail, 'Head'), *[(k, 'Head') for k in paint], *[(t, 'jaw') for t in teeth], (ear, 'earL'), (notch, 'earL'), (earR, 'earR'), (belt, 'Spine'), (knot, 'Spine'), (skirt, m.wear(skirt, .05)), *parts]
wrap = [(at(turn([(.040 * w, -.07), (.050 * w, -.03), (.046 * w, 0), (.053 * w, .035), (.042 * w, .07)], 9, c), p, aim(d)), b) for w, c, p, d, b in [(1.0, 'darkleather', lerp(J[s + 'ForeArm'], J[s + 'Hand'], .66), J[s + 'Hand'] - J[s + 'ForeArm'], s + 'ForeArm') for s in ('Left', 'Right')] + [(1.2, VI, lerp(J[s + 'Leg'], J[s + 'Foot'], .60), V(0, 0, 1), s + 'Leg') for s in ('Left', 'Right')]]; parts += wrap
for s in ('Left', 'Right'): h = m.hand(s, SK, True, 3, 1.0, '#5a4a6a', 360); parts.append((h, s + 'Hand')); F_ = m.foot(s, SK, 1.22, 3, '#5a4a6a', 320, long=1.1); parts.append((F_, m.weigh(F_.p, [s + 'Foot', s + 'ToeBase'], .012)))
m.one(parts, reach=.09, rays=14)
# ------------------------------------------------------------ movements
S_ = lambda u, a=0: math.sin(TAU * (u + a)); CH = ['Hips', 'Spine', 'Spine1', 'Spine2', 'LeftShoulder', 'LeftArm', 'LeftForeArm', 'LeftHand', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand']; pinch = J['RightHand'] + V(-.098, -.020, -.030) * S_z * m.big
def bow(p, draw=0.0, arrow_=0.0, grab=0.0):
    """draw 0..1: how far the string follows the right hand; arrow_: 1 it lies on the string, 0 in the quiver; grab 1: it hangs in the right hand"""
    G, P = where(m, p, CH); L, R_ = G['LeftHand'], G['RightHand']; H0, HR = m.head['LeftHand'], m.head['RightHand']; hand = L.T @ (P['RightHand'] + R_ @ (pinch - HR) - P['LeftHand']) + H0; n = lerp(m.head['nock'], hand, draw); p.t['nock'] = n - m.head['nock']; b_ = 11 * min(1, np.linalg.norm(n - m.head['nock']) / .35); p.turn('bowA', (0, 0, 1), -b_); p.turn('bowB', (0, 0, 1), b_)
    # the arrow lies on the string and over the grip
    d0 = V(1, 0, 0); on = n + V(0, 0, .018); dr = unit(P_(.02, .012, .026) - on); M1 = least(d0, dr); S2 = G['Spine2']; T_ = P['Spine2'] + S2 @ (QO - QD * .13 - m.head['Spine2']); q0 = L.T @ (T_ + S2 @ QD * .73 - P['LeftHand']) + H0; M0 = L.T @ S2 @ least(d0, -QD); e1 = L.T @ (P['RightHand'] + R_ @ (pinch - HR) - P['LeftHand']) + H0; dirh = L.T @ R_ @ V(.25, -.95, 0)
    if arrow_ <= 0 and grab <= 0: p.R['arrow'] = M0; p.t['arrow'] = q0 - A0; return
    Mh = least(d0, unit(lerp(unit(L.T @ V(0, 0, -1) * 1.0), dr, grab_mix(arrow_)))); w = grab_mix(arrow_); at_ = lerp(e1, on, w); M_ = M1 if w >= 1 else Mh; p.R['arrow'] = M_; p.t['arrow'] = at_ - A0
grab_mix = lambda a: float(np.clip(a, 0, 1))
def life(k=1.0, w=0.0, n=1, tilt=0):
    def f(u, p, s): p.lift('LeftArm', tilt * .4); p.turn('LeftHand', (1, 0, 0), tilt); p.rot('earL', 0, 6 * S_(u * n) * k); p.rot('earR', 0, -6 * S_(u * n, .1) * k); p.rot('stalk', 6 * S_(u * n * 2, .2) * k, 0, 5 * S_(u * n)); G_, _ = where(m, p, CH[:4]); ln = math.degrees(math.atan2(-G_['Spine2'][1, 2], G_['Spine2'][2, 2])); p.rot('cape1', float(np.clip(8 + 40 * w - .85 * max(ln, 0) - .3 * min(ln, 0), -46, 60)) + (2 + 4 * w) * S_(u * n * 2, -.1), 0, 2 * S_(u * n)); p.rot('cape2', -4 + 22 * w + (2 + 5 * w) * S_(u * n * 2, -.25)); bow(p)
    return f
m.nature = dict(crouch=.045, wide=.02, lean={'Spine1': 8, 'Spine2': 8, 'Neck': -10, 'Head': -6}, out=5)
def idle_(u, p, s): life(tilt=34)(u, p, s); g = bump(u, .28, .36, .56); g2 = bump(u, .62, .70, .88); p.rot('Head', 5 * g2, 26 * g - 22 * g2, 6 * g); p.rot('earL', 0, -22 * bump(u, .36, .39, .44)); p.rot('earR', 0, 22 * bump(u, .70, .73, .78))
m.lend('idle', 'ready', also=idle_); m.lend('walk', 'sneak_walk', slow=.82, also=life(1.4, .25)); m.lend('run', 'run', slow=.85, also=life(1.6, 1.1))
def shot(t_grab, t_nock, t_rel, tot, shake=0.0):
    def f(u, p, s):
        life(.5, .1)(u, p, s); a = 0.0 if s < t_grab else 1.0; w = float(ss(t_nock - .10, t_nock, np.array(s))); d = float(ss(t_nock - .02, t_nock + .05, np.array(s))) if s < t_rel else 0.0; hold = bump(s / tot, (t_nock + .2) / tot, (t_rel - .05) / tot, t_rel / tot) if shake else 0
        if shake: p.rot('RightForeArm', 0, 1.2 * S_(s * 9) * hold); p.rot('Head', 0, 0, -9 * hold); p.rot('stalk', 5 * S_(s * 11) * hold)
        for k in ('nock', 'arrow', 'bowA', 'bowB'): p.R.pop(k, None); p.t.pop(k, None)
        if s >= t_rel: r_ = (s - t_rel); p.R.pop('nock', None); bow(p); p.t['nock'] = V(-.05 * math.exp(-r_ * 14) * math.cos(r_ * 70), 0, 0)
        elif s < t_grab: bow(p)
        else: bow(p, d, w, a)
        p.rot('Spine2', 0, 0, 0)
    return f
A_ = dict(lean={'Spine1': 3, 'Spine2': 3, 'Neck': -4, 'Head': -2}, crouch=.03)
chained(m, 'attack', [('bow_draw', .10, .62, .36), ('bow_draw', .62, 1.05, .24), ('bow_shoot', .04, .70, .55)], .05, also=shot(.15, .36, .62, 1.15), **A_)
chained(m, 'aim', [('bow_draw', .02, .62, .50), ('bow_draw', .62, 1.05, .50), ('bow_draw', 1.05, 1.05, .85), ('bow_shoot', .04, .70, .60)], .08, also=shot(.24, .50, 1.88, 2.45, 1.0), **{**A_, 'crouch': .07})
m.lend('attack2', 'swing_1h_a', mirror=True, slow=1.05, also=life(1.2, .5)); m.lend('cast', 'shout', also=life(1.5, .5)); m.lend('hit', 'flinch', also=life(2, .3))
def dead(u, p, s): life(1 - u, .2 * (1 - u))(u, p, s); p.rot('cape1', -14 * u); p.rot('cape2', -10 * u)
m.lend('death', 'fall_dead', also=dead); m.ground('death', 'Hips', only=lambda u: u > .45); beats(m, attack=.62, attack2=.38, aim=1.88); m.save(OUT)
